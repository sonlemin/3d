#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy==2.5.5"]
# ///
"""Trim and level Sonlm's recordings of the ally's six lines, and put them in place of the stand-in tones.

    uv run game/tools/trim_ally_lines.py                 trim the six recordings, write the six clips
    uv run game/tools/trim_ally_lines.py --check         do all of it in memory and print it; write nothing
    uv run game/tools/trim_ally_lines.py --source DIR    read the recordings from DIR (default source_audio/ally/)
    uv run game/tools/trim_ally_lines.py --out DIR       write the clips into DIR (default game/audio/watch/ally/)
    uv run game/tools/trim_ally_lines.py --self-test     try the tool on made-up recordings; touches no file of the project

Run it through uv: the header above brings numpy, which is not a system package here.

The ally's lines are spoken, each as long as it takes to say, so the cry cutter (tools/cut_cries.py,
fixed 4.3 s stretches) does not fit them (The Mourning Watch, story 2.6 D15). The six lines are
the rows of game/watch/content/ally_lines.gd, read from that file: for each line id it reads
`<source>/<line id>.wav` (any rate, mono or stereo, any WAV the cry cutter reads: its reader folds
the channels to mono) and

  resamples it to 44.1 kHz;
  trims the quiet before and after the line: the line runs from the first to the last stretch of
  30 ms or more that is within 35 dB of the loudest level the recording holds for 30 ms on end (so
  a click, in the quiet or louder than the voice, is neither taken for the line nor sets what
  counts as quiet), and 20 ms are kept on each side, with a 5 ms fade at each end;
  levels it to -18 dBFS RMS over its sounding part (as every clip of the game is levelled), with
  peaks kept under -1 dBFS, so the six are even with each other before the game's own measurement;
  writes `<out>/<line id>_1.wav`, mono, 16-bit, 44.1 kHz.

It then removes the six stand-in tones (`placeholder_<line id>_1.wav` and their `.import` files)
from the folder it writes to, rewrites that folder's CREDITS.md (each clip recorded by Sonlm, a
stand-in voice until epic 6, DW-9), and prints each line's length in ticks (60 a second), beside
the length ally_lines.gd has for it.

All six at once, or nothing: a folder that holds a stand-in beside a real clip is a setup problem
of the game, so the tool stops, writing nothing, when a recording is missing, is not a WAV it can
read, or holds no line (no sound, or under 50 ms of it). Everything is made in memory first; the
six clips are then written beside their places under another name, and only when all six are
written are they put in place and the tones removed. A write that fails leaves the folder as it was.

Under a line's printed row it gives a NOTICE, and still writes the clip, when the recording is
clipped (samples at full scale), when almost nothing was trimmed (the room's noise is within 35 dB
of the voice, or no quiet was left around the line), or when the peak limit left the line under
-18 dBFS (a pop or a hard consonant). A notice is for the one who runs the tool to act on
(game/WATCH.md, "When the ally's recordings arrive").

Afterwards (game/WATCH.md has the whole list): take the six ally rows out of
tools/make_watch_stand_ins.py, run the Godot import, set the six new `.import` files to
`compress/mode=0` and import again, write the printed ticks into ally_lines.gd, and run
tools/measure_watch_loudness.gd (-- --write, then -- --verify).

No AI anywhere: these are recordings of a person.
"""

import argparse
import io
import os
import re
import sys
import tempfile
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_cries import RATE, read_wav, resample  # noqa: E402  (the one WAV reader and resampler)

TICKS_PER_SECOND = 60
TRIM_FRAME_S = 0.01
TRIM_BELOW_PEAK_DB = 35.0  # a 10 ms frame counts as the line when within this much of the loudest run's level
TRIM_RUN_FRAMES = 3  # and only as part of a run of this many (30 ms): a click is shorter
KEEP_S = 0.02  # quiet kept before and after the line
FADE_S = 0.005
LEVEL_FRAME_S = 0.05
SOUNDING_BELOW_PEAK_DB = 30.0  # as tools/cut_cries.py and tools/make_watch_stand_ins.py count a clip's sounding part
TARGET_RMS_DBFS = -18.0
PEAK_LIMIT_DBFS = -1.0
SILENT_BELOW_DBFS = -60.0  # a recording whose loudest 30 ms are under this holds no sound
CLIPPED_AT = 0.999  # a sample at or over this much of full scale counts as clipped
CLIPPED_SAMPLES = 8  # this many of them and the recording is called clipped
UNTRIMMED_SHARE = 0.9  # the line is this much of the recording or more: almost nothing was trimmed
PLACEHOLDER_PREFIX = "placeholder_"
PARTLY_WRITTEN = ".writing"  # a clip's name while all six are being written

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SOURCE_DIR = os.path.join(ROOT, "source_audio", "ally")
OUT_DIR = os.path.join(ROOT, "game", "audio", "watch", "ally")
LINES_FILE = os.path.join(ROOT, "game", "watch", "content", "ally_lines.gd")
LINE_ROW = re.compile(r'^\s*\[&"([a-z_]+)",\s*"(.*)",\s*(\d+)\],\s*$')


def lines_of_the_ally():
    """[[line id, caption, ticks], ...] as game/watch/content/ally_lines.gd has them, in its order."""
    rows = []
    with open(LINES_FILE, encoding="utf-8") as f:
        for text in f:
            found = LINE_ROW.match(text)
            if found:
                rows.append([found.group(1), found.group(2), int(found.group(3))])
    if len(rows) != 6:
        sys.exit("nothing written: %s has %d line rows, wanted the ally's 6" % (LINES_FILE, len(rows)))
    return rows


def frame_levels(x, frame_s):
    """The level of each whole frame of `x`, in dBFS RMS. After tools/cut_cries.py's frame_db(), with
    the frame's length as a parameter: that one's frame is fixed at 50 ms and the trimming here
    needs 10 ms (story 2.6 D15 says to reuse it; said here since its code review)."""
    hop = int(frame_s * RATE)
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    return 20.0 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-12)


def line_span(x):
    """(first sample, one past the last sample) of the spoken line in `x`, before any quiet is kept;
    None when the recording holds no sound.

    What counts as quiet is measured from the loudest level that TRIM_RUN_FRAMES frames in a row all
    reach, not from the loudest single frame: a click louder than the voice would otherwise raise
    it, and the soft ends of the line would be cut."""
    db = frame_levels(x, TRIM_FRAME_S)
    if len(db) < TRIM_RUN_FRAMES:
        return None
    held = np.min(np.stack([db[at: len(db) - TRIM_RUN_FRAMES + 1 + at] for at in range(TRIM_RUN_FRAMES)]), axis=0)
    loudest = held.max()
    if loudest < SILENT_BELOW_DBFS:
        return None
    sounding = db > loudest - TRIM_BELOW_PEAK_DB
    runs = []
    at = 0
    while at < len(sounding):
        if sounding[at]:
            end = at
            while end < len(sounding) and sounding[end]:
                end += 1
            if end - at >= TRIM_RUN_FRAMES:
                runs.append([at, end])
            at = end
        else:
            at += 1
    hop = int(TRIM_FRAME_S * RATE)
    return runs[0][0] * hop, runs[-1][1] * hop


def sounding_frames(clip):
    """The 50 ms frames of `clip` that count as its sounding part, one row each."""
    db = frame_levels(clip, LEVEL_FRAME_S)
    hop = int(LEVEL_FRAME_S * RATE)
    return clip[: len(clip) // hop * hop].reshape(-1, hop)[db > db.max() - SOUNDING_BELOW_PEAK_DB]


def trim_and_level(x):
    """(the line cut out of `x` with KEEP_S of quiet on each side, levelled and faded; its notices),
    or None when `x` holds no line: no sound, or under one 50 ms frame of it (the levelling counts
    in those)."""
    x = x - x.mean()
    span = line_span(x)
    if span is None:
        return None
    keep = int(KEEP_S * RATE)
    clip = x[max(0, span[0] - keep): min(len(x), span[1] + keep)].copy()
    if len(clip) < int(LEVEL_FRAME_S * RATE):
        return None
    notices = []
    if span[1] - span[0] >= UNTRIMMED_SHARE * len(x):
        notices.append("almost nothing was trimmed (%.2f s of %.2f s is taken for the line): the room's noise may be "
                       "within %d dB of the voice, or no quiet was left around the line; check its length"
                       % ((span[1] - span[0]) / RATE, len(x) / RATE, TRIM_BELOW_PEAK_DB))
    gain = 10 ** (TARGET_RMS_DBFS / 20.0) / max(np.sqrt((sounding_frames(clip) ** 2).mean()), 1e-9)
    peak = np.abs(clip).max() * gain
    if peak > 10 ** (PEAK_LIMIT_DBFS / 20.0):
        gain *= 10 ** (PEAK_LIMIT_DBFS / 20.0) / peak
        notices.append("its peaks are held under %.0f dBFS, which leaves it at %.1f dBFS RMS, not %.0f (a pop or a hard "
                       "consonant): the game's own measurement evens the loudness out, but look at the recording"
                       % (PEAK_LIMIT_DBFS, TARGET_RMS_DBFS + 20.0 * np.log10(10 ** (PEAK_LIMIT_DBFS / 20.0) / peak),
                          TARGET_RMS_DBFS))
    clip *= gain
    fade = int(FADE_S * RATE)
    clip[:fade] *= np.linspace(0.0, 1.0, fade)
    clip[-fade:] *= np.linspace(1.0, 0.0, fade)
    return clip, notices


def clipped_notice(samples):
    """A notice when the recording as read has CLIPPED_SAMPLES or more samples at full scale; else None."""
    count = int((np.abs(samples) >= CLIPPED_AT).sum())
    if count >= CLIPPED_SAMPLES:
        return ("the recording is clipped (%d samples at full scale): a re-take further from the microphone "
                "would be cleaner" % count)
    return None


def sounding_rms_dbfs(clip):
    """The level of a clip's sounding part, in dBFS RMS: what trim_and_level() brings to the target."""
    return 20.0 * np.log10(np.sqrt((sounding_frames(clip) ** 2).mean()) + 1e-12)


def wav_bytes(x):
    """`x` as the bytes of a mono 16-bit 44.1 kHz WAV file."""
    held = io.BytesIO()
    with wave.open(held, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).round().astype("<i2").tobytes())
    return held.getvalue()


def credits_text(rows):
    """The CREDITS.md of the ally's folder once the recordings are in: one table row per clip."""
    lines = [
        "# Ally line credits (The Mourning Watch)",
        "",
        "Every clip under `audio/watch/ally/` is named here. A test fails if one is not",
        "(`tests/watch/test_project_setup.gd`).",
        "",
        "The ally's six lines, spoken and recorded by Sonlm for this project, then trimmed and levelled by",
        "`tools/trim_ally_lines.py` (run through `uv`). The raw recordings are in `source_audio/ally/`.",
        "They are a stand-in voice until epic 6 (DW-9). No AI: these are recordings of a person.",
        "",
        "| Clip | Line | Made by | Source | Status |",
        "|---|---|---|---|---|",
    ]
    for line_id, caption, _ticks in rows:
        lines.append("| `%s_1.wav` | \"%s\" | recorded by Sonlm | `source_audio/ally/%s.wav`; no AI | "
                     "a stand-in voice until epic 6 (DW-9) |" % (line_id, caption, line_id))
    return "\n".join(lines) + "\n"


def made_from(source, rows):
    """([[line id, clip, seconds recorded, the table's ticks, notices], ...], problems) for the six
    recordings of `source`. Nothing is written."""
    made = []
    problems = []
    for line_id, _caption, table_ticks in rows:
        path = os.path.join(source, line_id + ".wav")
        if not os.path.isfile(path):
            problems.append("%s is missing" % path)
            continue
        try:
            samples, rate = read_wav(path)
        except ValueError as error:
            problems.append("%s cannot be read: %s" % (path, error))
            continue
        done = trim_and_level(resample(samples, rate))
        if done is None:
            problems.append("%s holds no line (no sound, or under 50 ms of it)" % path)
            continue
        clip, notices = done
        clipped = clipped_notice(samples)
        if clipped is not None:
            notices.insert(0, clipped)
        made.append([line_id, clip, len(samples) / rate, table_ticks, notices])
    return made, problems


def write_all(out, made, rows):
    """Puts the six clips of `made` into `out`, removes the stand-in tones and rewrites CREDITS.md.
    All six are written under another name first; a write that fails takes those away again and
    leaves the folder as it was (returns what went wrong; None when all is in place)."""
    os.makedirs(out, exist_ok=True)
    written = []
    try:
        for line_id, clip, _before_s, _table_ticks, _notices in made:
            path = os.path.join(out, line_id + "_1.wav" + PARTLY_WRITTEN)
            with open(path, "wb") as f:
                written.append(path)
                f.write(wav_bytes(clip))
    except OSError as error:
        for path in written:
            if os.path.isfile(path):
                os.remove(path)
        return str(error)
    for path in written:
        os.replace(path, path[: -len(PARTLY_WRITTEN)])
    for line_id, _clip, _before_s, _table_ticks, _notices in made:
        for gone in [PLACEHOLDER_PREFIX + line_id + "_1.wav", PLACEHOLDER_PREFIX + line_id + "_1.wav.import"]:
            if os.path.exists(os.path.join(out, gone)):
                os.remove(os.path.join(out, gone))
    with open(os.path.join(out, "CREDITS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(credits_text(rows))
    return None


def run(source, out, check, rows):
    """The whole tool on the recordings of `source`; prints what it did. Returns (exit text or None,
    how many notices it gave)."""
    made, problems = made_from(source, rows)
    if problems:
        return ("nothing written: all six recordings are needed at once (a stand-in never sits beside a "
                "real clip).\n  " + "\n  ".join(problems)), 0
    noticed = 0
    for line_id, clip, before_s, table_ticks, notices in made:
        ticks = int(round(len(clip) * TICKS_PER_SECOND / RATE))
        note = "as ally_lines.gd has it" if ticks == table_ticks else "ally_lines.gd has %d: write %d there" % (table_ticks, ticks)
        print("%-13s %6.2f s recorded -> %5.2f s, %3d ticks (%s); %.1f dBFS RMS, peak %.1f dBFS"
              % (line_id, before_s, len(clip) / RATE, ticks, note, sounding_rms_dbfs(clip),
                 20.0 * np.log10(np.abs(clip).max() + 1e-12)))
        for notice in notices:
            print("  NOTICE %s: %s" % (line_id, notice))
            noticed += 1
    if check:
        print("check: nothing was written")
        return None, noticed
    failed = write_all(out, made, rows)
    if failed is not None:
        return "nothing written: a clip could not be written, and the folder is as it was (%s)" % failed, noticed
    print("wrote 6 clips and CREDITS.md into %s; the stand-in tones are removed" % out)
    return None, noticed


# --- The self-test: made-up recordings, in memory and in a temporary folder -------------------------


def _tone(seconds, level_dbfs, hz=220.0):
    """A tone of `seconds` at `level_dbfs` RMS, with 20 ms to rise and to fall."""
    n = int(seconds * RATE)
    x = np.sin(2.0 * np.pi * hz * np.arange(n) / RATE) * 10 ** (level_dbfs / 20.0) * np.sqrt(2.0)
    ramp = int(0.02 * RATE)
    x[:ramp] *= np.linspace(0.0, 1.0, ramp)
    x[-ramp:] *= np.linspace(1.0, 0.0, ramp)
    return x


def _recording(parts, noise_dbfs=-80.0, seed=1):
    """A made-up recording: `parts` are arrays (sound) and numbers (seconds of quiet), in order, over
    room noise at `noise_dbfs` RMS."""
    pieces = [np.zeros(int(part * RATE)) if np.isscalar(part) else part for part in parts]
    x = np.concatenate(pieces)
    return x + np.random.default_rng(seed).normal(0.0, 10 ** (noise_dbfs / 20.0), len(x))


def _write_wav(path, x, rate=RATE, channels=1):
    with wave.open(path, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((np.clip(np.repeat(x, channels), -1.0, 1.0) * 32767.0).round().astype("<i2").tobytes())


def self_test():
    """Tries the tool on made-up recordings (code review of story 2.6: it had been tried once, by
    hand). Prints one line per check; returns how many failed. It reads ally_lines.gd and writes
    only into a temporary folder."""
    failed = 0

    def check(what, good, detail=""):
        nonlocal failed
        print("%s  %s%s" % ("ok  " if good else "FAIL", what, "" if good else ": %s" % (detail,)))
        failed += 0 if good else 1

    def holds_no_line(recording):
        """True when trim_and_level() refuses `recording`; what it raised when it raised (the very
        thing two of these checks are for)."""
        try:
            return trim_and_level(recording) is None
        except Exception as error:
            return "raised %r" % (error,)

    rows = lines_of_the_ally()
    # The numbers below are written out, not read from the constants above (D15): -18 dBFS RMS,
    # peaks under -1 dBFS, 20 ms kept on each side.
    # A plain line: 0.6 s of tone at -30 dBFS with half a second of quiet on each side.
    plain = _recording([0.5, _tone(0.6, -30.0), 0.5])
    span = line_span(plain - plain.mean())
    check("a line between two quiets is found to 10 ms", span is not None and abs(span[0] / RATE - 0.5) <= 0.011
          and abs(span[1] / RATE - 1.1) <= 0.011, span)
    clip, notices = trim_and_level(plain)
    check("it is trimmed to its length and 20 ms each side", abs(len(clip) / RATE - 0.64) <= 0.021, len(clip) / RATE)
    check("it is levelled to -18 dBFS RMS over its sounding part, peaks under -1 dBFS",
          abs(sounding_rms_dbfs(clip) - (-18.0)) <= 0.1 and np.abs(clip).max() < 10 ** (-1.0 / 20.0),
          sounding_rms_dbfs(clip))
    check("it starts and ends at nothing (the 5 ms fades)", abs(clip[0]) < 1e-6 and abs(clip[-1]) < 1e-6)
    check("a plain line gets no notice", notices == [] and clipped_notice(plain) is None, notices)
    # A click in the leading quiet, louder than the voice, and a soft tail 25 dB under the line: the
    # click is not the line and does not set what counts as quiet, so the tail is kept.
    click = np.zeros(int(0.002 * RATE))
    click[::2] = 0.7
    clicked = _recording([0.2, click, 0.3, _tone(0.6, -30.0), _tone(0.2, -55.0), 0.5])
    span = line_span(clicked - clicked.mean())
    check("a click louder than the voice is not taken for the line, and the line's soft tail is kept",
          span is not None and abs(span[0] / RATE - 0.502) <= 0.011 and abs(span[1] / RATE - 1.302) <= 0.021, span)
    # Refusals: silence, and a recording too short to level.
    check("a recording of room noise alone holds no line", holds_no_line(_recording([1.0])) is True)
    for seconds_long in [0.04, 0.02]:
        refused = holds_no_line(_recording([_tone(seconds_long, -20.0)]))
        check("a recording of %d ms holds no line, with no error" % round(seconds_long * 1000), refused is True, refused)
    # Notices: a pop inside the line, a clipped recording, a noisy room.
    popped = _recording([0.5, _tone(0.6, -30.0), 0.5])
    popped[int(0.8 * RATE)] = 0.9
    clip, notices = trim_and_level(popped)
    check("a pop inside the line: the peak limit leaves it under -18 dBFS, with a notice",
          len(notices) == 1 and "peaks are held" in notices[0] and sounding_rms_dbfs(clip) < -19.0
          and abs(20.0 * np.log10(np.abs(clip).max()) - (-1.0)) <= 0.01,
          "%s %.1f" % (notices, sounding_rms_dbfs(clip)))
    clipped = np.clip(_recording([0.5, _tone(0.6, 3.0), 0.5]), -1.0, 1.0)
    check("a clipped recording gets a notice", clipped_notice(clipped) is not None and "clipped" in clipped_notice(clipped))
    noisy = _recording([0.5, _tone(0.6, -30.0), 0.5], -50.0)
    done = trim_and_level(noisy)
    check("room noise 20 dB under the voice: almost nothing is trimmed, with a notice",
          done is not None and len(done[1]) == 1 and "almost nothing was trimmed" in done[1][0], done[1] if done else None)
    # The whole run, through files: six recordings of different lengths and levels, one of them
    # stereo at 48 kHz, into a folder that holds the six tones.
    with tempfile.TemporaryDirectory() as held:
        source = os.path.join(held, "source")
        out = os.path.join(held, "out")
        os.makedirs(source)
        os.makedirs(out)
        seconds = [0.5, 0.6, 1.0, 2.8, 0.4, 0.9]
        levels = [-20.0, -32.0, -26.0, -29.0, -35.0, -23.0]
        for at, row in enumerate(rows):
            recording = _recording([0.5, _tone(seconds[at], levels[at]), 0.5], -80.0, at + 2)
            if at == 2:
                stereo = np.interp(np.arange(int(len(recording) * 48000 / RATE)) * RATE / 48000.0, np.arange(len(recording)), recording)
                _write_wav(os.path.join(source, row[0] + ".wav"), stereo, 48000, 2)
            else:
                _write_wav(os.path.join(source, row[0] + ".wav"), recording)
            for name in [PLACEHOLDER_PREFIX + row[0] + "_1.wav", PLACEHOLDER_PREFIX + row[0] + "_1.wav.import"]:
                with open(os.path.join(out, name), "w") as f:
                    f.write("a stand-in")
        before = sorted(os.listdir(out))
        text, _noticed = run(source, out, True, rows)
        check("--check writes nothing", text is None and sorted(os.listdir(out)) == before, text)
        # A write that fails at the third clip: a folder sits where that clip is to be written.
        blocked = os.path.join(out, rows[2][0] + "_1.wav" + PARTLY_WRITTEN)
        os.makedirs(blocked)
        text, _noticed = run(source, out, False, rows)
        os.rmdir(blocked)
        check("a write that fails at the third clip leaves the folder as it was", text is not None
              and text.startswith("nothing written") and sorted(os.listdir(out)) == before, "%s %s" % (text, sorted(os.listdir(out))))
        # One recording missing: nothing is written.
        moved = os.path.join(held, "moved.wav")
        os.replace(os.path.join(source, rows[4][0] + ".wav"), moved)
        text, _noticed = run(source, out, False, rows)
        check("with one recording missing nothing is written, and it is named", text is not None
              and rows[4][0] + ".wav is missing" in text and sorted(os.listdir(out)) == before, text)
        # A file that is no WAV in its place.
        with open(os.path.join(source, rows[4][0] + ".wav"), "w") as f:
            f.write("not a wav")
        text, _noticed = run(source, out, False, rows)
        check("a file that is no WAV is refused by name, and nothing is written", text is not None
              and "cannot be read" in text and sorted(os.listdir(out)) == before, text)
        os.replace(moved, os.path.join(source, rows[4][0] + ".wav"))
        # All six there: six clips, no tone left, the credits name each clip.
        text, noticed = run(source, out, False, rows)
        after = sorted(os.listdir(out))
        check("with all six there, the folder holds the six clips and CREDITS.md and no tone", text is None and noticed == 0
              and after == sorted(["CREDITS.md"] + [row[0] + "_1.wav" for row in rows]), "%s %s" % (text, after))
        credits = open(os.path.join(out, "CREDITS.md"), encoding="utf-8").read()
        check("CREDITS.md names each clip", all("`%s_1.wav`" % row[0] in credits for row in rows))
        lengths = []
        levels_out = []
        formats = []
        for at, row in enumerate(rows):
            with wave.open(os.path.join(out, row[0] + "_1.wav"), "rb") as w:
                formats.append([w.getnchannels(), w.getsampwidth(), w.getframerate()])
                x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32767.0
            lengths.append(len(x) / RATE - seconds[at])
            levels_out.append(sounding_rms_dbfs(x))
        check("each clip is mono, 16-bit, 44.1 kHz", all(one == [1, 2, RATE] for one in formats), formats)
        check("each clip is its line's length and 40 ms, to 20 ms (the stereo 48 kHz one too)",
              all(abs(extra - 0.04) <= 0.021 for extra in lengths), lengths)
        check("the six are within 0.5 dB of each other, at -18 dBFS RMS", max(levels_out) - min(levels_out) <= 0.5
              and abs(sum(levels_out) / 6.0 - (-18.0)) <= 0.3, levels_out)
    print("self-test: %d failed" % failed)
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="do all of it in memory and print it; write nothing")
    parser.add_argument("--source", default=SOURCE_DIR, help="the folder of the six recordings (default: source_audio/ally/)")
    parser.add_argument("--out", default=OUT_DIR, help="the folder the six clips are written into (default: game/audio/watch/ally/)")
    parser.add_argument("--self-test", action="store_true", help="try the tool on made-up recordings; touches no file of the project")
    args = parser.parse_args()
    if args.self_test:
        sys.exit(1 if self_test() else 0)
    text, noticed = run(args.source, args.out, args.check, lines_of_the_ally())
    if text is not None:
        sys.exit(text)
    if noticed:
        print("%d NOTICE line(s) above: see game/WATCH.md, \"When the ally's recordings arrive\"" % noticed)


if __name__ == "__main__":
    main()
