"""Joins the clips of make/weather.py to one film with sound: work/weather/clip_<sky>_<view>/%04d.png -> work/film/sky.mp4, and says where each part begins.

    uv run --no-project --with numpy --with imageio-ffmpeg python tools/cut_sky.py full:watch storm:watch ... [crf=22]

The sounds are real recordings of the US National Park Service (tools/skies.py get) and the wind of the game's gray-box night. Every part has its own bed,
and the beds cross over into each other for half a second. Thunder follows its light: 1.1 s later for the bolt behind the ridge, about 370 m.
"""
import json
import pathlib
import subprocess
import sys
import wave

import imageio_ffmpeg
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent
W, FILM, SOUNDS = HERE / "work" / "weather", HERE / "work" / "film", HERE / "work" / "weather_sounds"
FF, RATE, FPS, CROSS = imageio_ffmpeg.get_ffmpeg_exe(), 44100, 24, 0.5
STORM, ROLL, DAWN = SOUNDS / "thunder" / "yell-Thunderandbirds140704.mp3", SOUNDS / "thunder2" / "nri-Thunder.mp3", SOUNDS / "dawn" / "yell-YELLDawnChorus.mp3"
# sky: [(file or "wind", from which second of it, how loud in dB, at which second of the part it starts, how long it swells)]
BEDS = {
    "full": [("wind", 0.0, -14, 0.0, 0.0)],
    "sea": [("wind", 4.0, -15, 0.0, 0.0)],
    "storm": [(STORM, 41.0, -9, 0.0, 0.0), (ROLL, 10.0, -13, 1.9, 1.0), (ROLL, 4.2, 0, 4.7, 0.15)],
    "rain": [(STORM, 47.0, -7, 0.0, 0.0), (ROLL, 12.0, -16, 0.0, 0.8)],
    "fog": [("wind", 9.0, -22, 0.0, 0.0)],
    "snow": [("wind", 14.0, -20, 0.0, 0.0)],
    "smog": [("wind", 14.0, -20, 0.0, 0.0)],
    "dawn": [("wind", 2.0, -24, 0.0, 0.0), (DAWN, 8.0, -9, 1.0, 3.5)],
    "rainbow": [(DAWN, 16.0, -9, 0.0, 0.0), (STORM, 52.0, -20, 0.0, 0.0)],
}


def heard(file, start, seconds):
    if file == "wind":
        told = HERE / "work" / "sounds.txt"
        file = (pathlib.Path(told.read_text().strip()) if told.exists() else HERE.parent / "game" / "audio" / "watch") / "ambience" / "placeholder_wind_1.wav"
        loop = ["-stream_loop", "-1"]
    else:
        loop = []
    raw = subprocess.run([FF, "-loglevel", "error", *loop, "-ss", str(start), "-t", str(seconds), "-i", str(file), "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def level(a):
    """Brings a piece to a measure of its own: the loudest half second at -14 dB."""
    if not len(a):
        return a
    n = RATE // 2
    power = [float(np.sqrt((a[k:k + n] ** 2).mean())) for k in range(0, max(1, len(a) - n), n // 2)]
    return a * (10 ** (-14 / 20) / max(max(power), 1e-5))


words = [w for w in sys.argv[1:] if "=" not in w]
crf = next((w[4:] for w in sys.argv[1:] if w.startswith("crf=")), "21")
parts, at = [], 0.0
for word in words:
    sky, view = word.split(":")[:2]
    there = {int(f.stem): f for f in (W / ("clip_%s_%s" % (sky, view))).glob("*.png")}
    files, last = [], None                                       # drawn on twos: each picture stands until the next one comes
    for k in range(min(there), max(there) + 1 + (max(there) % 2)):
        last = there.get(k, last)
        files.append(last)
    parts.append((sky, files, at, len(files) / FPS))
    at += len(files) / FPS
whole = np.zeros((int(at * RATE) + 1, 2), np.float32)
for sky, files, start, long in parts:
    for file, frm, loud, begin, swell in BEDS[sky]:
        last = long - begin + CROSS                              # it runs on under the next part, and dies there
        piece = level(heard(file, frm, max(last, 0.2))) * 10 ** (loud / 20)
        if file == ROLL and loud > -6:                           # the last thunder rolls on
            last = long - begin + 1.3                            # and is over soon: what comes next is quiet
            piece = level(heard(file, frm, last)) * 10 ** (loud / 20)
            rolls = True
        else:
            rolls = False
        n = len(piece)
        rise = np.clip(np.arange(n) / RATE / max(swell, CROSS if start + begin > 0 and begin == 0 else 0.02), 0, 1) if (swell or begin == 0) else np.clip(np.arange(n) / RATE / 0.02, 0, 1)
        fall = np.clip((n - np.arange(n)) / RATE / (1.8 if rolls else CROSS), 0, 1)
        piece *= (rise * fall)[:, None]
        k = int((start + begin) * RATE)
        n = min(n, len(whole) - k)
        whole[k:k + n] += piece[:n]
edge = int(0.4 * RATE)
whole[-edge:] *= np.linspace(1, 0, edge)[:, None]
top = float(np.abs(whole).max())
if top > 0.89:
    whole = np.tanh(whole / 0.89) * 0.89
FILM.mkdir(parents=True, exist_ok=True)
with wave.open(str(FILM / "sky.wav"), "wb") as out:
    out.setnchannels(2), out.setsampwidth(2), out.setframerate(RATE)
    out.writeframes((whole * 32767).astype("<i2").tobytes())
told = FILM / "sky.txt"
told.write_text("".join("file '%s'\nduration %.6f\n" % (f, 1 / FPS) for _s, files, _a, _l in parts for f in files))
end = at - 0.6
subprocess.run([FF, "-y", "-loglevel", "error", "-r", str(FPS), "-f", "concat", "-safe", "0", "-i", str(told), "-i", str(FILM / "sky.wav"), "-vf", "fade=in:st=0:d=0.4,fade=out:st=%.2f:d=0.6,format=yuv420p" % end,
                "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", crf, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(FILM / "sky.mp4")], check=True)
print("sky: %.1f s, %.1f MB, loudest %.2f" % (at, (FILM / "sky.mp4").stat().st_size / 1e6, top))
print(json.dumps([[round(a, 2), s] for s, _f, a, _l in parts]))
