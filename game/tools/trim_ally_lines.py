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

Run it through uv: the header above brings numpy, which is not a system package here.

The ally's lines are spoken, each as long as it takes to say, so the cry cutter (tools/cut_cries.py,
fixed 4.3 s stretches) does not fit them (The Mourning Watch, story 2.6 D15). The six lines are
the rows of game/watch/content/ally_lines.gd, read from that file: for each line id it reads
`<source>/<line id>.wav` (any rate, mono or stereo, any WAV the cry cutter reads) and

  folds it to mono and resamples it to 44.1 kHz;
  trims the quiet before and after the line: the line runs from the first to the last stretch of
  30 ms or more that is within 35 dB of the recording's loudest 10 ms (so a click in the quiet is
  not taken for the line), and 20 ms are kept on each side, with a 5 ms fade at each end;
  levels it to -18 dBFS RMS over its sounding part (as every clip of the game is levelled), with
  peaks kept under -1 dBFS, so the six are even with each other before the game's own measurement;
  writes `<out>/<line id>_1.wav`, mono, 16-bit, 44.1 kHz.

It then removes the six stand-in tones (`placeholder_<line id>_1.wav` and their `.import` files)
from the folder it writes to, rewrites that folder's CREDITS.md (each clip recorded by Sonlm, a
stand-in voice until epic 6, DW-9), and prints each line's length in ticks (60 a second), beside
the length ally_lines.gd has for it.

All six at once, or nothing: a folder that holds a stand-in beside a real clip is a setup problem
of the game, so the tool stops, writing nothing, when a recording is missing, is not a WAV it can
read, or holds no sound. Everything is made in memory first.

Afterwards (game/WATCH.md, "When the ally's recordings arrive", has the whole list): take the six
ally rows out of tools/make_watch_stand_ins.py, run the Godot import, set the six new `.import`
files to `compress/mode=0` and import again, write the printed ticks into ally_lines.gd, and run
tools/measure_watch_loudness.gd (-- --write, then -- --verify).

No AI anywhere: these are recordings of a person.
"""

import argparse
import io
import os
import re
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_cries import RATE, read_wav, resample  # noqa: E402  (the one WAV reader and resampler)

TICKS_PER_SECOND = 60
TRIM_FRAME_S = 0.01
TRIM_BELOW_PEAK_DB = 35.0  # a 10 ms frame counts as the line when within this much of the loudest
TRIM_RUN_FRAMES = 3  # and only as part of a run of this many (30 ms): a click is shorter
KEEP_S = 0.02  # quiet kept before and after the line
FADE_S = 0.005
LEVEL_FRAME_S = 0.05
SOUNDING_BELOW_PEAK_DB = 30.0  # as tools/cut_cries.py and tools/make_watch_stand_ins.py count a clip's sounding part
TARGET_RMS_DBFS = -18.0
PEAK_LIMIT_DBFS = -1.0
SILENT_BELOW_DBFS = -60.0  # a recording whose loudest 10 ms are under this holds no sound
PLACEHOLDER_PREFIX = "placeholder_"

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
    """The level of each whole frame of `x`, in dBFS RMS."""
    hop = int(frame_s * RATE)
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    return 20.0 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-12)


def line_span(x):
    """(first sample, one past the last sample) of the spoken line in `x`, before any quiet is kept;
    None when the recording holds no sound."""
    db = frame_levels(x, TRIM_FRAME_S)
    if len(db) == 0 or db.max() < SILENT_BELOW_DBFS:
        return None
    sounding = db > db.max() - TRIM_BELOW_PEAK_DB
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
    if not runs:
        return None
    hop = int(TRIM_FRAME_S * RATE)
    return runs[0][0] * hop, runs[-1][1] * hop


def trim_and_level(x):
    """The line cut out of `x` with KEEP_S of quiet on each side, levelled and faded; None when `x`
    holds no sound."""
    x = x - x.mean()
    span = line_span(x)
    if span is None:
        return None
    keep = int(KEEP_S * RATE)
    clip = x[max(0, span[0] - keep): min(len(x), span[1] + keep)].copy()
    db = frame_levels(clip, LEVEL_FRAME_S)
    hop = int(LEVEL_FRAME_S * RATE)
    frames = clip[: len(clip) // hop * hop].reshape(-1, hop)[db > db.max() - SOUNDING_BELOW_PEAK_DB]
    gain = 10 ** (TARGET_RMS_DBFS / 20.0) / max(np.sqrt((frames ** 2).mean()), 1e-9)
    peak = np.abs(clip).max() * gain
    if peak > 10 ** (PEAK_LIMIT_DBFS / 20.0):
        gain *= 10 ** (PEAK_LIMIT_DBFS / 20.0) / peak
    clip *= gain
    fade = int(FADE_S * RATE)
    clip[:fade] *= np.linspace(0.0, 1.0, fade)
    clip[-fade:] *= np.linspace(1.0, 0.0, fade)
    return clip


def sounding_rms_dbfs(clip):
    """The level of a clip's sounding part, in dBFS RMS: what trim_and_level() brings to the target."""
    db = frame_levels(clip, LEVEL_FRAME_S)
    hop = int(LEVEL_FRAME_S * RATE)
    frames = clip[: len(clip) // hop * hop].reshape(-1, hop)[db > db.max() - SOUNDING_BELOW_PEAK_DB]
    return 20.0 * np.log10(np.sqrt((frames ** 2).mean()) + 1e-12)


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


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="do all of it in memory and print it; write nothing")
    parser.add_argument("--source", default=SOURCE_DIR, help="the folder of the six recordings (default: source_audio/ally/)")
    parser.add_argument("--out", default=OUT_DIR, help="the folder the six clips are written into (default: game/audio/watch/ally/)")
    args = parser.parse_args()
    rows = lines_of_the_ally()
    made = []
    problems = []
    for line_id, _caption, table_ticks in rows:
        path = os.path.join(args.source, line_id + ".wav")
        if not os.path.isfile(path):
            problems.append("%s is missing" % path)
            continue
        try:
            samples, rate = read_wav(path)
        except ValueError as error:
            problems.append("%s cannot be read: %s" % (path, error))
            continue
        clip = trim_and_level(resample(samples, rate))
        if clip is None:
            problems.append("%s holds no sound" % path)
            continue
        made.append([line_id, clip, len(samples) / rate, table_ticks])
    if problems:
        sys.exit("nothing written: all six recordings are needed at once (a stand-in never sits beside a "
                 "real clip).\n  " + "\n  ".join(problems))
    for line_id, clip, before_s, table_ticks in made:
        ticks = int(round(len(clip) * TICKS_PER_SECOND / RATE))
        note = "as ally_lines.gd has it" if ticks == table_ticks else "ally_lines.gd has %d: write %d there" % (table_ticks, ticks)
        print("%-13s %6.2f s recorded -> %5.2f s, %3d ticks (%s); %.1f dBFS RMS, peak %.1f dBFS"
              % (line_id, before_s, len(clip) / RATE, ticks, note, sounding_rms_dbfs(clip),
                 20.0 * np.log10(np.abs(clip).max() + 1e-12)))
    if args.check:
        print("check: nothing was written")
        return
    os.makedirs(args.out, exist_ok=True)
    for line_id, clip, _before_s, _table_ticks in made:
        with open(os.path.join(args.out, line_id + "_1.wav"), "wb") as f:
            f.write(wav_bytes(clip))
        for gone in [PLACEHOLDER_PREFIX + line_id + "_1.wav", PLACEHOLDER_PREFIX + line_id + "_1.wav.import"]:
            if os.path.exists(os.path.join(args.out, gone)):
                os.remove(os.path.join(args.out, gone))
    with open(os.path.join(args.out, "CREDITS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(credits_text(rows))
    print("wrote 6 clips and CREDITS.md into %s; the stand-in tones are removed" % args.out)


if __name__ == "__main__":
    main()
