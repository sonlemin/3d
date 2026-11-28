#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Cut the source recordings in source_audio/cries/<kind>/ into the game's cry clips.

    uv run game/tools/cut_cries.py              cut every recording, write the clips
    uv run game/tools/cut_cries.py --dry-run    cut and print, write nothing
    uv run game/tools/cut_cries.py --self-test  check the WAV reader and the naming, touch no clip

Run it through uv: the header above brings numpy, which is not a system package here.

It writes game/audio/watch/cries/<kind>/<id>_<user>_<n>.wav, the game's own clips (The Mourning
Watch). It never touches game/audio/cries/: those are the ear test's clips, frozen as cut on
2026-11-19 (a test holds their checksums).

Sources are .wav files as Freesound serves them: PCM 16, 24 or 32-bit, IEEE float 32 or 64-bit,
plain or WAVE_FORMAT_EXTENSIBLE, any rate, mono or stereo, with any other chunks before or after
the samples. (.ogg and .mp3 are still decoded through Godot first, tools/decode_audio.gd.)
For each recording it cuts rumble below 80 Hz, picks the densest CLIP_S-long stretches of voice,
mixes to mono, removes DC, normalizes (-18 dBFS RMS over the voiced part, peaks kept under
-1 dBFS), fades the edges and writes a 16-bit 44.1 kHz WAV.

Per-recording rules live in source_audio/cries/cuts.json, keyed by the Freesound ID:
  {"790475": {"range": [0.0, 14.0], "clips": 1}}   (use only 0-14 s; exactly 1 clip)
"clips" pins how many clips a recording gives, so the clip names never change; a run that would
give another number stops before writing anything. A recording with no "clips" gives up to 2 (1 if
it is short).

A folder that holds two sources with the same Freesound ID (a preview beside its original) is
refused: it is not clear which one to cut. Everything is cut in memory first; only when every
recording passed are the clips written. A clip whose name is written again keeps its .import file
(and so its Godot uid); a generated clip (<digits>_*.wav) that is no longer produced is removed
with its .import.

Afterwards: run the Godot import, then tools/measure_watch_loudness.gd (-- --write, then
-- --verify), and update the folder's CREDITS.md. See game/WATCH.md, "Sound: the cries".

Needs Godot 4.7 on PATH (or $GODOT) only for compressed sources. No AI anywhere.
"""

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

import numpy as np

RATE = 44100
CLIP_S = 4.3  # every cry clip's length; the game's warnings assume it (258 ticks)
FRAME_S = 0.05
ACTIVE_BELOW_PEAK_DB = 30.0  # a frame counts as voice when within this much of the loudest frame
SECOND_CLIP_MIN_ACTIVE = 0.6  # a second clip only if at least this much of it is voice
TARGET_RMS_DBFS = -18.0
PEAK_LIMIT_DBFS = -1.0
## Rumble cut before anything else: below this a voice has nothing, but mic drift and
## handling noise can hold most of a recording's energy and throw off the normalizing.
HIGH_PASS_HZ = 80.0
FADE_IN_S = 0.01
FADE_OUT_S = 0.06
KINDS = ["above", "inside", "below"]

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SOURCE_DIR = os.path.join(ROOT, "source_audio", "cries")
GAME_DIR = os.path.join(ROOT, "game")
## The game's clips. Never game/audio/cries: that folder is the ear test's and is frozen.
CLIPS_DIR = os.path.join(GAME_DIR, "audio", "watch", "cries")
GENERATED = re.compile(r"^\d+_.+\.wav$")

WAVE_FORMAT_PCM = 1
WAVE_FORMAT_IEEE_FLOAT = 3
WAVE_FORMAT_EXTENSIBLE = 0xFFFE


def read_wav(path):
    """Returns (mono float64 samples, rate).

    Reads the RIFF chunks itself. Python's wave module rejects IEEE float files, and a 32-bit
    file does not say by its bit depth whether it holds integers or floats: the format tag does
    (1 PCM, 3 float, 0xFFFE extensible, whose sub-format's first two bytes are 1 or 3). Chunks are
    walked by their size, padded to an even length; `data` need not be the last one.
    """
    with open(path, "rb") as f:
        raw = f.read()
    if len(raw) < 12 or raw[0:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("%s: not a RIFF WAVE file" % path)
    fmt, data = None, None
    at = 12
    while at + 8 <= len(raw):
        chunk_id = raw[at:at + 4]
        (size,) = struct.unpack_from("<I", raw, at + 4)
        if at + 8 + size > len(raw):
            # A download that was cut short would otherwise be read as a shorter recording.
            raise ValueError("%s: its %r chunk runs past the end of the file (is the file whole?)" % (path, chunk_id))
        body = raw[at + 8: at + 8 + size]
        if chunk_id == b"fmt " and fmt is None:
            fmt = body
        elif chunk_id == b"data" and data is None:
            data = body
        at += 8 + size + (size & 1)
    if fmt is None or len(fmt) < 16:
        raise ValueError("%s: no fmt chunk" % path)
    if data is None:
        raise ValueError("%s: no data chunk" % path)
    tag, channels, rate, _byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt, 0)
    if tag == WAVE_FORMAT_EXTENSIBLE:
        if len(fmt) < 40:
            raise ValueError("%s: extensible fmt chunk too short" % path)
        (tag,) = struct.unpack_from("<H", fmt, 24)  # the sub-format GUID starts with the real tag
    if channels < 1 or rate < 1 or block_align < 1:
        raise ValueError("%s: bad fmt chunk (%d channels, %d Hz)" % (path, channels, rate))
    if block_align % channels:
        raise ValueError("%s: bad fmt chunk (a block of %d bytes does not fit %d channels)" % (path, block_align, channels))
    width = block_align // channels  # bytes per sample as stored (a container may be wider than `bits`)
    data = data[: len(data) // block_align * block_align]
    if not data:
        raise ValueError("%s: its data chunk holds no samples" % path)
    if tag == WAVE_FORMAT_PCM and width == 2:
        x = np.frombuffer(data, "<i2").astype(np.float64) / 32768.0
    elif tag == WAVE_FORMAT_PCM and width == 3:
        b = np.frombuffer(data, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / float(1 << 23)
    elif tag == WAVE_FORMAT_PCM and width == 4:
        x = np.frombuffer(data, "<i4").astype(np.float64) / float(1 << 31)
    elif tag == WAVE_FORMAT_IEEE_FLOAT and width == 4:
        x = np.frombuffer(data, "<f4").astype(np.float64)
    elif tag == WAVE_FORMAT_IEEE_FLOAT and width == 8:
        x = np.frombuffer(data, "<f8").astype(np.float64)
    else:
        raise ValueError("%s: WAV format tag %d at %d bits is not supported" % (path, tag, bits))
    return x.reshape(-1, channels).mean(axis=1), rate


def resample(x, rate):
    """FFT resampling of the whole recording to RATE."""
    if rate == RATE:
        return x
    n = int(round(len(x) * RATE / rate))
    spectrum = np.fft.rfft(x)
    keep = min(len(spectrum), n // 2 + 1)
    out = np.zeros(n // 2 + 1, complex)
    out[:keep] = spectrum[:keep]
    return np.fft.irfft(out, n) * (n / len(x))


def decode_compressed(paths, workdir):
    """Decodes .ogg/.mp3 sources through Godot; returns {source: decoded wav}."""
    godot = os.environ.get("GODOT") or shutil.which("godot") or os.path.expanduser("~/.local/bin/godot")
    pairs, args = {}, []
    for path in paths:
        target = os.path.join(workdir, os.path.basename(path) + ".wav")
        pairs[path] = target
        args += [os.path.abspath(path), target]
    if args:
        result = subprocess.run([godot, "--headless", "--path", GAME_DIR, "-s", "res://tools/decode_audio.gd", "--"] + args,
                                capture_output=True, text=True)
        if result.returncode != 0:
            sys.exit("decode failed:\n" + result.stdout + result.stderr)
    return pairs


def high_pass(x):
    """Removes everything below HIGH_PASS_HZ (raised-cosine edge over the octave below it)."""
    spectrum = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / RATE)
    edge = np.clip((f - HIGH_PASS_HZ / 2.0) / (HIGH_PASS_HZ / 2.0), 0.0, 1.0)
    return np.fft.irfft(spectrum * (0.5 - 0.5 * np.cos(np.pi * edge)), len(x))


def frame_db(x):
    hop = int(FRAME_S * RATE)
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    return 20.0 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-12)


def pick_windows(x, max_clips):
    """Start samples of up to max_clips non-overlapping CLIP_S windows, densest voice first."""
    db = frame_db(x)
    active = db > db.max() - ACTIVE_BELOW_PEAK_DB
    n = int(round(CLIP_S / FRAME_S))
    if len(active) <= n:  # shorter than one clip: use it all, from the first voiced frame
        first = int(np.argmax(active))
        return [max(0, first * int(FRAME_S * RATE) - int(0.03 * RATE))], [float(active.mean())]
    taken = np.zeros(len(active), bool)
    starts, scores = [], []
    for k in range(max_clips):
        best, best_score = -1, -1.0
        for s in range(0, len(active) - n + 1):
            if taken[s:s + n].any():
                continue
            score = active[s:s + n].mean()
            if score > best_score:
                best, best_score = s, score
        if best < 0 or (k > 0 and best_score < SECOND_CLIP_MIN_ACTIVE):
            break
        # Start at the first voiced frame in the window (a clip never opens on silence).
        onset = best + int(np.argmax(active[best:best + n]))
        onset = min(onset, len(active) - n)
        if taken[onset:onset + n].any():
            onset = best
        taken[onset:onset + n] = True
        starts.append(max(0, onset * int(FRAME_S * RATE) - int(0.03 * RATE)))
        scores.append(float(active[onset:onset + n].mean()))
    return starts, scores


def finish(clip):
    clip = clip - clip.mean()
    db = frame_db(clip)
    voiced = db > db.max() - ACTIVE_BELOW_PEAK_DB
    hop = int(FRAME_S * RATE)
    frames = clip[: len(clip) // hop * hop].reshape(-1, hop)[voiced]
    rms = np.sqrt((frames ** 2).mean()) if len(frames) else np.sqrt((clip ** 2).mean())
    gain = 10 ** (TARGET_RMS_DBFS / 20.0) / max(rms, 1e-9)
    peak = np.abs(clip).max() * gain
    if peak > 10 ** (PEAK_LIMIT_DBFS / 20.0):
        gain *= 10 ** (PEAK_LIMIT_DBFS / 20.0) / peak
    clip = clip * gain
    fade_in, fade_out = int(FADE_IN_S * RATE), int(FADE_OUT_S * RATE)
    clip[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    clip[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    return clip


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).round().astype("<i2").tobytes())


def source_id_and_user(name):
    """The Freesound ID and user of a download named <id>__<user>__<title>.<ext>."""
    sid, user = (name.split("__") + ["", ""])[:2]
    return sid, user


def source_problem(name):
    """What is wrong with a source's file name, or "". A clip is named from the ID and the user,
    and only a name of that shape is one a later run can find again and remove."""
    sid, user = source_id_and_user(name)
    if not re.fullmatch(r"\d+", sid) or not re.sub(r"[^a-z0-9]+", "", user.lower()) or name.count("__") < 2:
        return "%s: not named <freesound id>__<user>__<title>, as Freesound names a download" % name
    return ""


def rule_problem(sid, rule):
    """What is wrong with one recording's rule in cuts.json, or ""."""
    if not isinstance(rule, dict):
        return "%s: its cuts.json rule is not a table" % sid
    clips = rule.get("clips", 1)
    if isinstance(clips, bool) or not isinstance(clips, int) or clips < 1:
        return "%s: cuts.json's clips must be a whole number of 1 or more, not %r" % (sid, clips)
    if "range" in rule:
        r = rule["range"]
        numbers = isinstance(r, list) and len(r) == 2 and all(
            isinstance(v, (int, float)) and not isinstance(v, bool) for v in r)
        if not numbers or r[0] < 0 or r[1] <= r[0]:
            return "%s: cuts.json's range must be [start, end] in seconds, start before end, not %r" % (sid, r)
    return ""


def unmatched_rules(cuts, source_ids):
    """The IDs cuts.json has a rule for that no source carries, sorted. A recording that is gone
    (or not yet pulled) must stop the run: write_all() would remove its clips and their .import
    files, and with them the clips' uids."""
    return sorted(sid for sid in cuts if sid not in source_ids)


def clip_name(source_name, n):
    """<id>_<user>_<n>.wav, the user in lower case with anything but a-z and 0-9 turned to '-'."""
    sid, user = source_id_and_user(source_name)
    return "%s_%s_%d.wav" % (sid, re.sub(r"[^a-z0-9]+", "-", user.lower()).strip("-"), n)


def same_id_sources(names):
    """The Freesound IDs that more than one of `names` carries, sorted."""
    seen, doubled = set(), set()
    for name in names:
        sid = source_id_and_user(name)[0]
        if sid in seen:
            doubled.add(sid)
        seen.add(sid)
    return sorted(doubled)


def count_problem(sid, rule, found):
    """What is wrong when a recording gave `found` clips and its rule pins another number; else ""."""
    if "clips" in rule and found != rule["clips"]:
        return "%s: cuts.json pins %d clip(s) but the recording gave %d" % (sid, rule["clips"], found)
    return ""


def length_problem(what, samples):
    """What is wrong when `what` holds `samples` samples at RATE and a clip needs CLIP_S of them; else "".
    The game's warnings count on every clip being CLIP_S long (story 2.1 AC 1)."""
    if samples < int(CLIP_S * RATE):
        return "%s: %.2f s of sound, and a clip is %.1f s" % (what, samples / RATE, CLIP_S)
    return ""


def cut_all(cuts, source_dir=None):
    """Cuts every recording in memory. Returns ([(kind, clip name, samples, report line)], [problems]).
    Anything wrong with a source or a rule is a problem line, and main() then writes nothing.
    `source_dir` is the recordings' folder unless the self-test hands in another."""
    source_dir = SOURCE_DIR if source_dir is None else source_dir
    sources = {k: sorted(f for f in os.listdir(os.path.join(source_dir, k))
                         if f.lower().endswith((".wav", ".ogg", ".mp3"))) for k in KINDS}
    if not any(sources.values()):
        return [], ["no sources in %s/<kind>/" % source_dir]
    problems = []
    for kind in KINDS:
        for sid in same_id_sources(sources[kind]):
            problems.append("%s/: two sources carry the Freesound ID %s; keep one (remove the preview)" % (kind, sid))
        for name in sources[kind]:
            problem = source_problem(name)
            if problem:
                problems.append("%s/%s" % (kind, problem))
    all_ids = set(source_id_and_user(name)[0] for kind in KINDS for name in sources[kind])
    for sid in unmatched_rules(cuts, all_ids):
        problems.append("%s: cuts.json has a rule for it but no source carries that ID (is a recording missing?)" % sid)
    for sid in sorted(cuts):
        problem = rule_problem(sid, cuts[sid])
        if problem:
            problems.append(problem)
    if problems:
        return [], problems
    clips = []
    with tempfile.TemporaryDirectory() as work:
        compressed = [os.path.join(source_dir, k, f) for k in KINDS for f in sources[k] if not f.lower().endswith(".wav")]
        decoded = decode_compressed(compressed, work)
        for kind in KINDS:
            for name in sources[kind]:
                path = os.path.join(source_dir, kind, name)
                sid = source_id_and_user(name)[0]
                try:
                    x, rate = read_wav(decoded.get(path, path))
                except ValueError as error:
                    problems.append(str(error))
                    continue
                x = high_pass(resample(x, rate))
                rule = cuts.get(sid, {})
                if "range" in rule:
                    a, b = rule["range"]
                    x = x[int(a * RATE): int(b * RATE)]
                problem = length_problem(sid, len(x))
                if problem:
                    problems.append(problem)
                    continue
                max_clips = rule.get("clips", 2 if len(x) >= 2.5 * CLIP_S * RATE else 1)
                starts, scores = pick_windows(x, max_clips)
                problem = count_problem(sid, rule, len(starts))
                if problem:
                    problems.append(problem)
                for i, (start, score) in enumerate(zip(starts, scores), 1):
                    cut = x[start:start + int(CLIP_S * RATE)].copy()
                    problem = length_problem("%s, clip %d" % (sid, i), len(cut))
                    if problem:
                        problems.append(problem)
                        continue
                    clip = finish(cut)
                    out = clip_name(name, i)
                    line = ("%-6s %-34s from %5.2f s  %.2f s  voiced %3d%%"
                            % (kind, out, start / RATE + rule.get("range", [0])[0], len(clip) / RATE, round(score * 100)))
                    clips.append((kind, out, clip, line))
    names = [(kind, out) for kind, out, _clip, _line in clips]
    for pair in sorted(set(p for p in names if names.count(p) > 1)):
        problems.append("%s/%s would be written twice" % pair)
    return clips, problems


def write_all(clips, clips_dir=None):
    """Writes the cut clips under `clips_dir` (the game's cry folder unless the self-test hands in
    another), and removes generated clips that are no longer produced."""
    clips_dir = CLIPS_DIR if clips_dir is None else clips_dir
    for kind in KINDS:
        folder = os.path.join(clips_dir, kind)
        os.makedirs(folder, exist_ok=True)
        keep = set(out for k, out, _clip, _line in clips if k == kind)
        for f in sorted(os.listdir(folder)):
            # A clip written again keeps its .import (its uid); one no longer produced goes with it.
            if f.endswith(".wav") and GENERATED.match(f) and f not in keep:
                os.remove(os.path.join(folder, f))
                if os.path.exists(os.path.join(folder, f + ".import")):
                    os.remove(os.path.join(folder, f + ".import"))
    for kind, out, clip, _line in clips:
        write_wav(os.path.join(clips_dir, kind, out), clip)


# ---------------------------------------------------------------------------------------- self-test

def _wav_bytes(samples, rate, tag, bits, extensible=False, before=(), after=()):
    """A WAV file's bytes: `samples` is (frames, channels) float64 in -1..1. For the self-test."""
    channels = samples.shape[1]
    flat = samples.reshape(-1)
    if tag == WAVE_FORMAT_PCM and bits == 16:
        data = (flat * 32767.0).round().astype("<i2").tobytes()
    elif tag == WAVE_FORMAT_PCM and bits == 24:
        v = (flat * 8388607.0).round().astype(np.int32)
        v = np.where(v < 0, v + (1 << 24), v).astype(np.uint32)
        data = np.stack([v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF], axis=1).astype(np.uint8).tobytes()
    elif tag == WAVE_FORMAT_PCM and bits == 32:
        data = (flat * 2147483647.0).round().astype("<i4").tobytes()
    elif tag == WAVE_FORMAT_IEEE_FLOAT and bits == 32:
        data = flat.astype("<f4").tobytes()
    elif tag == WAVE_FORMAT_IEEE_FLOAT and bits == 64:
        data = flat.astype("<f8").tobytes()
    else:
        raise ValueError("self-test cannot write tag %d at %d bits" % (tag, bits))
    block = channels * bits // 8
    fmt = struct.pack("<HHIIHH", WAVE_FORMAT_EXTENSIBLE if extensible else tag, channels, rate, rate * block, block, bits)
    if extensible:
        # cbSize 22, valid bits, channel mask, then the sub-format GUID, which starts with the tag.
        guid = struct.pack("<H", tag) + bytes.fromhex("000000001000800000aa00389b71")
        fmt += struct.pack("<HHI", 22, bits, 3 if channels == 2 else 4) + guid

    def chunk(chunk_id, body):
        return chunk_id + struct.pack("<I", len(body)) + body + (b"\x00" if len(body) & 1 else b"")

    body = b"WAVE" + b"".join(chunk(i, b) for i, b in before) + chunk(b"fmt ", fmt) + chunk(b"data", data)
    body += b"".join(chunk(i, b) for i, b in after)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def self_test():
    """Writes one short WAV of each format the originals use and reads each back. Touches no clip."""
    passed, failed = [0], []

    def check(name, ok, detail=""):
        if ok:
            passed[0] += 1
        else:
            failed.append("%s  -- %s" % (name, detail) if detail else name)

    t = np.arange(int(0.05 * 48000)) / 48000.0
    left, right = 0.5 * np.sin(2 * np.pi * 440.0 * t), 0.25 * np.sin(2 * np.pi * 660.0 * t)
    formats = [("16-bit int", WAVE_FORMAT_PCM, 16, False, 1.0 / 32767), ("24-bit int", WAVE_FORMAT_PCM, 24, False, 1.0 / 8388607),
               ("32-bit int", WAVE_FORMAT_PCM, 32, False, 1e-9), ("32-bit float", WAVE_FORMAT_IEEE_FLOAT, 32, False, 1e-7),
               ("extensible 24-bit int", WAVE_FORMAT_PCM, 24, True, 1.0 / 8388607),
               ("extensible 32-bit float", WAVE_FORMAT_IEEE_FLOAT, 32, True, 1e-7),
               ("64-bit float", WAVE_FORMAT_IEEE_FLOAT, 64, False, 1e-12)]
    # Chunks as Freesound's originals have them: a LIST before the samples, and others after
    # (iXML, an odd-sized one that needs its pad byte, smpl), so `data` is not the last chunk.
    before = [(b"LIST", b"INFOISFT\x05\x00\x00\x00Lavf\x00\x00"), (b"JUNK", b"\x00" * 7)]
    after = [(b"iXML", b"<x/>"), (b"odd ", b"\x01\x02\x03"), (b"smpl", b"\x00" * 36)]
    with tempfile.TemporaryDirectory() as work:
        for label, tag, bits, extensible, tolerance in formats:
            for channel_name, samples in [("mono", left.reshape(-1, 1)), ("stereo", np.stack([left, right], axis=1))]:
                path = os.path.join(work, "t.wav")
                with open(path, "wb") as f:
                    f.write(_wav_bytes(samples, 48000, tag, bits, extensible, before, after))
                want = samples.mean(axis=1)
                try:
                    got, rate = read_wav(path)
                    worst = float(np.abs(got - want).max()) if len(got) == len(want) else float("inf")
                    check("%s %s reads back" % (label, channel_name), rate == 48000 and worst <= tolerance,
                          "rate %d, %d of %d frames, worst error %g" % (rate, len(got), len(want), worst))
                except ValueError as error:
                    check("%s %s reads back" % (label, channel_name), False, str(error))
        # A 32-bit file is read by its format tag, never by its bit depth: the same bytes read as
        # integers would be noise near full scale.
        path = os.path.join(work, "f.wav")
        with open(path, "wb") as f:
            f.write(_wav_bytes(left.reshape(-1, 1), 44100, WAVE_FORMAT_IEEE_FLOAT, 32))
        got, _rate = read_wav(path)
        check("a 32-bit float file is not read as integers", float(np.abs(got).max()) <= 0.5 + 1e-6, str(np.abs(got).max()))
        # What it must refuse, with a message, not a crash.
        bad = {"an unknown format tag (ADPCM)": _wav_bytes(left.reshape(-1, 1), 44100, WAVE_FORMAT_PCM, 16).replace(
                   struct.pack("<HH", 1, 1), struct.pack("<HH", 2, 1), 1),
               "no data chunk": b"RIFF" + struct.pack("<I", 28) + b"WAVE" + b"fmt " + struct.pack("<I", 16)
                   + struct.pack("<HHIIHH", 1, 1, 44100, 88200, 2, 16),
               "not a WAV at all": b"OggS" + b"\x00" * 40,
               # A download cut short: the data chunk says more bytes than the file holds.
               "a file cut short inside its data chunk": _wav_bytes(left.reshape(-1, 1), 44100, WAVE_FORMAT_PCM, 16)[:-100],
               "a data chunk with no samples": _wav_bytes(left.reshape(-1, 1)[:0], 44100, WAVE_FORMAT_PCM, 16),
               # A block of 5 bytes cannot hold 2 channels. Read anyway, its 9600 bytes of samples
               # would come out as 16-bit pairs from the wrong places, with no message.
               "a block size that does not fit the channels": _wav_bytes(np.stack([left, right], axis=1), 44100,
                                                                         WAVE_FORMAT_PCM, 16).replace(
                   struct.pack("<IHH", 44100 * 4, 4, 16), struct.pack("<IHH", 44100 * 4, 5, 16), 1),
               "an 8-bit file (no original is one)": _wav_bytes(left.reshape(-1, 1), 44100, WAVE_FORMAT_PCM, 16).replace(
                   struct.pack("<IHH", 44100 * 2, 2, 16), struct.pack("<IHH", 44100, 1, 8), 1)}
        for label, content in bad.items():
            with open(path, "wb") as f:
                f.write(content)
            try:
                read_wav(path)
                check("%s is refused" % label, False, "it was read")
            except ValueError:
                check("%s is refused" % label, True)
        # The resampler: 192 kHz down to 44.1 kHz keeps a 440 Hz tone's length and level.
        tone = 0.5 * np.sin(2 * np.pi * 440.0 * np.arange(192000) / 192000.0)
        down = resample(tone, 192000)
        check("192 kHz resamples to 44100 frames a second", len(down) == 44100, str(len(down)))
        check("and keeps the tone's level", abs(np.sqrt((down ** 2).mean()) - 0.5 / np.sqrt(2.0)) < 1e-3)
    # Names: the ID and user come from the download's name, whatever the title holds.
    names = {"319258__the_sound_side__woman-screaming-of-fear.wav": "319258_the-sound-side_1.wav",
             "790475__greasyplastic__female-whisper-you-better-run-run-for-your-life-do-not-stop.wav":
                 "790475_greasyplastic_1.wav",
             "849642__iamthecomet__sobbing-_042742586.wav": "849642_iamthecomet_1.wav",
             "520285__hisoul__zisa-cry-scream-sad-weep-hysteric_7.wav": "520285_hisoul_1.wav",
             "193812__geoneo0__four_voices_whispering_6.wav": "193812_geoneo0_1.wav",
             "172738__alucardsbride__crying-woman.preview.ogg": "172738_alucardsbride_1.wav"}
    for source, want in names.items():
        check("%s is cut to %s" % (source, want), clip_name(source, 1) == want, clip_name(source, 1))
    check("a second clip is _2", clip_name("384213__vidrik__woman-scream.wav", 2) == "384213_vidrik_2.wav")
    check("a preview beside its original is two sources with one ID",
          same_id_sources(["384213__vidrik__woman-scream.preview.ogg", "384213__vidrik__woman-scream.wav",
                           "319258__the_sound_side__woman-screaming-of-fear.wav"]) == ["384213"])
    check("different IDs are not", same_id_sources(["1__a__x.wav", "2__a__x.wav"]) == [])
    check("a pinned count that is met is no problem", count_problem("1", {"clips": 2}, 2) == "")
    check("a pinned count that is missed is one", count_problem("1", {"clips": 2}, 1) != "")
    check("a pinned count that is passed is one too", count_problem("1", {"clips": 1}, 2) != "")
    check("no pinned count, no problem", count_problem("1", {"range": [0, 1]}, 1) == "")
    check("a download's name gives an ID and a user", source_problem("384213__vidrik__woman-scream.wav") == "")
    for bad_name in ["woman-scream.wav", "384213_vidrik_woman-scream.wav", "384213__vidrik.wav", "vidrik__384213__x.wav",
                     "384213____x.wav"]:
        check("a source named %s is refused" % bad_name, source_problem(bad_name) != "")
    check("a rule whose recording is there is matched", unmatched_rules({"1": {}, "2": {}}, {"1", "2", "3"}) == [])
    check("a rule whose recording is missing is not", unmatched_rules({"1": {}, "9": {}, "4": {}}, {"1"}) == ["4", "9"])
    check("a plain rule is no problem", rule_problem("1", {"clips": 2, "range": [0.0, 14.0], "note": "x"}) == ""
          and rule_problem("1", {}) == "")
    for bad_rule in [{"clips": 0}, {"clips": "2"}, {"clips": 1.5}, {"clips": True}, {"range": [3.0]}, {"range": [5.0, 5.0]},
                     {"range": [-1.0, 4.0]}, {"range": "0-14"}, {"range": [0, "14"]}, [1]]:
        check("the rule %r is refused" % (bad_rule,), rule_problem("1", bad_rule) != "")
    check("%.1f s of sound is a clip" % CLIP_S, length_problem("1", int(CLIP_S * RATE)) == "")
    check("one sample less is not", length_problem("1", int(CLIP_S * RATE) - 1) != "" and length_problem("1", 0) != "")
    # write_all() is the only code that removes files. In a temp folder: a clip that is cut again
    # is rewritten and keeps its .import (its uid); a generated clip no longer produced goes with
    # its .import; a file that is not a generated clip is left alone; other folders are not touched.
    with tempfile.TemporaryDirectory() as work:
        above = os.path.join(work, "above")
        os.makedirs(above)
        for stale_name in ["1_ann_1.wav", "1_ann_1.wav.import", "9_gone_1.wav", "9_gone_1.wav.import", "notes.wav",
                           "notes.wav.import", "CREDITS.md"]:
            with open(os.path.join(above, stale_name), "w") as f:
                f.write("old")
        tone = 0.1 * np.sin(2 * np.pi * 440.0 * np.arange(int(CLIP_S * RATE)) / RATE)
        write_all([("above", "1_ann_1.wav", tone, ""), ("below", "3_cy_1.wav", tone, "")], work)
        left_in_above = sorted(os.listdir(above))
        check("write_all keeps a rewritten clip's .import, removes a clip no longer cut with its .import, leaves other files",
              left_in_above == ["1_ann_1.wav", "1_ann_1.wav.import", "CREDITS.md", "notes.wav", "notes.wav.import"],
              str(left_in_above))
        kept_import = os.path.join(above, "1_ann_1.wav.import")
        check("the kept .import is untouched", os.path.exists(kept_import) and open(kept_import).read() == "old")
        check("the rewritten clip is a %.1f s WAV now" % CLIP_S,
              len(read_wav(os.path.join(above, "1_ann_1.wav"))[0]) == int(CLIP_S * RATE))
        check("a clip of another level is written into its own folder", os.listdir(os.path.join(work, "below")) == ["3_cy_1.wav"]
              and os.listdir(os.path.join(work, "inside")) == [])
    # cut_all() on a folder of its own: what it cuts, and what makes it say "nothing written".
    with tempfile.TemporaryDirectory() as work:
        for kind in KINDS:
            os.makedirs(os.path.join(work, kind))

        def source(kind, name, seconds, cut_short=0):
            n = np.arange(int(seconds * RATE))
            voice = 0.3 * np.sin(2 * np.pi * 440.0 * n / RATE) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.0 * n / RATE))
            content = _wav_bytes(voice.reshape(-1, 1), RATE, WAVE_FORMAT_PCM, 16)
            with open(os.path.join(work, kind, name), "wb") as f:
                f.write(content[:len(content) - cut_short])

        source("above", "1__ann__tone.wav", 6.0)
        clips, problems = cut_all({"1": {"clips": 1}}, work)
        check("cut_all cuts one %.1f s clip from a 6 s recording, with no problem" % CLIP_S, problems == []
              and [(k, out, len(clip)) for k, out, clip, _line in clips] == [("above", "1_ann_1.wav", int(CLIP_S * RATE))],
              "%s %s" % (problems, [(k, out, len(clip)) for k, out, clip, _line in clips]))
        _clips, problems = cut_all({"1": {"clips": 1}, "9": {"clips": 1}}, work)
        check("a rule with no recording is one problem naming its ID", len(problems) == 1 and problems[0].startswith("9: "),
              str(problems))
        _clips, problems = cut_all({"1": {"clips": 2}}, work)
        check("a recording that gives fewer clips than its rule pins is a problem", len(problems) == 1
              and "pins 2" in problems[0], str(problems))
        _clips, problems = cut_all({"1": {"clips": 1, "range": [0.0, 2.0]}}, work)
        check("a stretch shorter than a clip is one problem, not a short clip", len(problems) == 1
              and "2.00 s of sound" in problems[0] and _clips == [], "%s %d" % (problems, len(_clips)))
        # A stretch too short to hold even one frame of the voice search: still a problem line.
        _clips, problems = cut_all({"1": {"clips": 1, "range": [0.0, 0.005]}}, work)
        check("a stretch of 5 ms is one problem, not a traceback", len(problems) == 1 and "0.00 s of sound" in problems[0]
              and _clips == [], str(problems))
        _clips, problems = cut_all({"1": {"clips": 1, "range": [2.0]}}, work)
        check("a bad rule is one problem, not a traceback", len(problems) == 1 and "range" in problems[0], str(problems))
        source("inside", "2__bo__short.wav", 6.0, cut_short=100)
        _clips, problems = cut_all({"1": {"clips": 1}}, work)
        check("a recording cut short is one problem naming the file, not a traceback", len(problems) == 1
              and "2__bo__short.wav" in problems[0] and "past the end" in problems[0], str(problems))
        os.remove(os.path.join(work, "inside", "2__bo__short.wav"))
        source("below", "whisper.wav", 6.0)
        _clips, problems = cut_all({"1": {"clips": 1}}, work)
        check("a recording not named as a download is one problem naming it", len(problems) == 1
              and "below/whisper.wav" in problems[0], str(problems))
        os.remove(os.path.join(work, "below", "whisper.wav"))
        source("below", "1__ann__again.preview.wav", 6.0)
        _clips, problems = cut_all({"1": {"clips": 1}}, work)
        check("two recordings with one ID in two levels would be one clip name each: no problem of names",
              not any("twice" in p for p in problems), str(problems))
        os.remove(os.path.join(work, "below", "1__ann__again.preview.wav"))
        source("above", "1__ann__again.wav", 6.0)
        _clips, problems = cut_all({"1": {"clips": 1}}, work)
        check("two recordings with one ID in one level are refused before any cutting", len(problems) == 1
              and "two sources carry the Freesound ID 1" in problems[0] and _clips == [], str(problems))
    check("the tool's own folder is the game's cry folder, never the ear test's",
          os.path.relpath(CLIPS_DIR, GAME_DIR).replace(os.sep, "/") == "audio/watch/cries", CLIPS_DIR)
    for line in failed:
        print("FAIL  " + line)
    print("self-test: %d passed, %d failed" % (passed[0], len(failed)))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true",
                        help="check the WAV reader and the naming in a temp folder; touch no clip")
    parser.add_argument("--dry-run", action="store_true", help="cut and print, write nothing")
    args = parser.parse_args()
    if args.self_test:
        sys.exit(self_test())
    cuts_path = os.path.join(SOURCE_DIR, "cuts.json")
    cuts = json.load(open(cuts_path)) if os.path.exists(cuts_path) else {}
    clips, problems = cut_all(cuts)
    for _kind, _out, _clip, line in clips:
        print(line)
    if problems:
        sys.exit("nothing written:\n  " + "\n  ".join(problems))
    if args.dry_run:
        print("dry run: %d clips cut, nothing written" % len(clips))
        return
    write_all(clips)
    print("wrote %d clips under %s" % (len(clips), CLIPS_DIR))


if __name__ == "__main__":
    main()
