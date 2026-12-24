"""Joins the shots of make/film.py to one film, with sound: work/film/<shot>/%04d.png and work/film/<shot>.json become work/film/<name>.mp4.

    uv run --no-project --with numpy --with imageio-ffmpeg python tools/cut_film.py bridge town climb bait nest home the whole film
    ... tools/cut_film.py climb climb                                                                                     one shot
    ... tools/cut_film.py scene: climb nest        only the sound, scene/<shot>.flac: make/film.py -- give:climb puts it into the .blend

The sounds are the game's own (game/audio/watch/: every cry is a CC0 recording of a person; wind, bell and rope are its stand-ins) and four
made here, "crack", "stone", "thump" and "knock". Each one comes from its place: louder on its side, a little later at the far ear, 0.6 dB less for
each metre along the bridge and 2 dB less behind the warden (GDD, Game Mechanics 1). It is a film, not the game's own mix.
"""
import json
import math
import pathlib
import subprocess
import sys
import wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent
FILM = HERE / "work" / "film"
RATE, FPS, FADE = 44100, 24, 0.35


def sounds():
    """The game's sound folder: beside this pack in the repository, or named in work/sounds.txt."""
    told = HERE / "work" / "sounds.txt"
    return pathlib.Path(told.read_text().strip()) if told.exists() else HERE.parent / "game" / "audio" / "watch"


def read(name):
    if name == "crack":                                            # planks that break: a dozen dry snaps, close together, then a few late ones
        chance, out = np.random.default_rng(5), np.zeros(int(1.6 * RATE))
        for at in np.concatenate([chance.uniform(0.0, 0.32, 13), chance.uniform(0.3, 1.2, 6)]):
            long = int(chance.uniform(0.02, 0.07) * RATE)
            snap = chance.normal(size=long) * np.exp(-np.linspace(0.0, 9.0, long))
            for _k in range(2):                                    # duller: wood, not glass
                snap = np.convolve(snap, np.ones(int(chance.integers(5, 14))) / 9.0, "same")
            k = int(at * RATE)
            out[k:k + long] += snap[:len(out) - k] * chance.uniform(0.4, 1.0)
        return out / np.abs(out).max() * 0.5
    if name == "stone":                                            # a block that breaks out of a wall: a dull blow, lumps that knock together, grit that runs after them
        chance, out = np.random.default_rng(9), np.zeros(int(2.2 * RATE))
        long = int(0.7 * RATE)
        blow = np.convolve(chance.normal(size=long), np.hanning(260), "same") * np.exp(-np.arange(long) / RATE * 8.0)
        out[:long] += blow / np.abs(blow).max()
        for at in np.concatenate([chance.uniform(0.0, 0.14, 5), chance.uniform(0.34, 0.60, 7), chance.uniform(0.6, 1.1, 4)]):
            long, low = int(0.09 * RATE), chance.uniform(170.0, 390.0)
            t = np.arange(long) / RATE
            lump = (np.sin(math.tau * low * t) + 0.6 * np.sin(math.tau * low * 2.63 * t + 1.0)) * np.exp(-t * 75.0) + 0.5 * np.convolve(chance.normal(size=long), np.ones(11) / 4.0, "same") * np.exp(-t * 110.0)
            k = int(at * RATE)
            out[k:k + long] += lump * chance.uniform(0.12, 0.45)
        for at in chance.uniform(0.25, 2.0, 190):
            long, k = int(chance.uniform(0.002, 0.007) * RATE), int(at * RATE)
            out[k:k + long] += chance.normal(size=long)[:len(out) - k] * np.hanning(long)[:len(out) - k] * 0.10 * chance.uniform(0.2, 1.0) * (2.2 - at)
        return out / np.abs(out).max() * 0.6
    if name == "thump":                                            # a weight on the deck
        t = np.arange(int(0.7 * RATE)) / RATE
        out = np.sin(math.tau * (46.0 * t + 9.0 * (1.0 - np.exp(-t * 18.0)))) * np.exp(-t * 9.0)
        return out * 0.7
    if name.startswith("knock"):                                   # a foot or a hand on a plank; "knock3" is another plank than "knock4"
        chance = np.random.default_rng(int(name[5:] or 0))
        t, low = np.arange(int(0.22 * RATE)) / RATE, chance.uniform(105.0, 150.0)
        out = sum(share * np.sin(math.tau * low * k * t + k) * np.exp(-t * fast) for share, k, fast in ((1.0, 1.0, 26.0), (0.45, 2.31, 42.0), (0.22, 4.12, 75.0)))
        out += 0.25 * np.convolve(chance.normal(size=len(t)), np.ones(9) / 9.0, "same") * np.exp(-t * 130.0)
        return out * np.minimum(1.0, t / 0.002) * 0.5
    with wave.open(str(sounds() / name)) as file:
        assert file.getframerate() == RATE and file.getsampwidth() == 2, name
        return np.frombuffer(file.readframes(file.getnframes()), dtype=np.int16).reshape(-1, file.getnchannels()).mean(1) / 32768.0


def dull(sound, share):
    """Less treble, `share` 0 to 1 for each sample: what is behind one's head."""
    soft = np.convolve(sound, np.hanning(26) / np.hanning(26).sum(), "same")
    return sound * (1.0 - share) + soft * share


def placed(sound, start, place, loud, eye, out):
    """Adds a sound to the two ears: it comes from `place` while the eye goes its way."""
    first = int(round(start * RATE))
    skip = max(0, -first)
    sound = sound[skip:]
    first = max(0, first)
    sound = sound[:max(0, out.shape[1] - first)]
    if not len(sound):
        return
    if skip:                                                       # it began before the shot: let it in softly
        ramp = np.minimum(1.0, np.arange(len(sound)) / (0.25 * RATE))
        sound = sound * ramp
    t = (first + np.arange(len(sound))) / RATE * FPS
    x, y, turn = (np.interp(t, np.arange(len(eye)), eye[:, k]) for k in range(3))
    dx, dy = place[0] - x, place[1] - y
    a = np.radians(turn)
    right, ahead = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    far = np.maximum(1e-3, np.hypot(right, ahead))
    side = right / np.maximum(far, 1.2)                            # what is very near is not all on one side
    behind = np.clip(-ahead / far, 0.0, 1.0)
    gain = 10.0 ** ((loud - 0.6 * np.abs(dy) - 2.0 * behind) / 20.0)
    sound = dull(sound, 0.7 * behind) * gain
    k = np.arange(len(sound))
    for ear, sign in ((0, -1.0), (1, 1.0)):
        late = np.maximum(0.0, -sign * side) * 0.00063 * RATE
        out[ear, first:first + len(sound)] += np.interp(k - late, k, sound) * np.sqrt(0.5 * (1.0 + 0.82 * sign * side))


def track(shot, many):
    about = json.loads((FILM / (shot + ".json")).read_text())
    out, eye = np.zeros((2, int(round(many / FPS * RATE)))), np.array(about["eye"], dtype=float)
    for name, start, place, loud in about["sounds"]:
        placed(read(name), start, place, loud, eye, out)
    return out


def wind(whole):
    """The wind blows through everything."""
    blow, k = read("ambience/placeholder_wind_1.wav"), np.arange(whole.shape[1])
    return whole + np.stack([blow[(k + off) % len(blow)] for off in (0, 7 * RATE)]) * 10.0 ** (-19.0 / 20.0)


def written(sound, file):
    with wave.open(str(file), "wb") as out:
        out.setnchannels(2), out.setsampwidth(2), out.setframerate(RATE)
        out.writeframes((np.clip(sound.T, -1.0, 1.0) * 32767.0).astype("<i2").tobytes())


def for_scene(shot):
    whole = wind(track(shot, len(json.loads((FILM / (shot + ".json")).read_text())["eye"])))
    whole *= min(1.0, 0.89 / np.abs(whole).max())
    raw, out = FILM / (shot + "_scene.wav"), HERE / "scene" / (shot + ".flac")
    out.parent.mkdir(exist_ok=True)
    written(whole, raw)
    subprocess.run([encoder(), "-y", "-loglevel", "error", "-i", str(raw), "-c:a", "flac", "-map_metadata", "-1", str(out)], check=True)
    raw.unlink()
    print("sound: %s, %.1f s, %.1f MB" % (out, whole.shape[1] / RATE, out.stat().st_size / 1e6))


def encoder():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def cut(name, shots, wide=1280, crf=20):
    """Hard cuts between the shots; black at both ends. The wind blows through all of it. The pictures are drawn at 1920 and shrunk: with
    one sample a pixel, thin ink lines break into dots that crawl when the eye moves. Most of the picture is nearly black, so the encoder is
    told to spend more there (aq-mode 3), or the fog turns into blocks."""
    lists, parts = [], []
    for shot in shots:
        files = sorted((FILM / shot).glob("*.png"))
        assert files and [int(f.stem) for f in files] == list(range(1, len(files) + 1)), "%s: pictures are missing" % shot
        lists += files
        parts.append(track(shot, len(files)))
    whole = wind(np.concatenate(parts, 1))
    k = np.arange(whole.shape[1])
    ends = np.minimum(1.0, np.minimum(k, k[::-1]) / (FADE * RATE))
    whole *= ends
    most = np.abs(whole).max()
    whole *= min(1.0, 0.89 / most)
    sound, order = FILM / (name + ".wav"), FILM / (name + ".txt")
    written(whole, sound)
    order.write_text("".join("file '%s'\nduration %.6f\n" % (f, 1.0 / FPS) for f in lists))
    seconds = len(lists) / FPS                                     # the outermost row of a picture is not quite right: two rows are cut away
    looks = "crop=iw-8:ih-4:4:2,scale=%d:-2:flags=lanczos,fade=in:0:%d,fade=out:%d:%d,format=yuv420p" % (wide, round(FADE * FPS), len(lists) - round(FADE * FPS), round(FADE * FPS))
    out = FILM / (name + ".mp4")
    subprocess.run([encoder(), "-y", "-loglevel", "error", "-r", str(FPS), "-f", "concat", "-safe", "0", "-i", str(order), "-i", str(sound), "-vf", looks, "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-tune", "animation", "-aq-mode", "3", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", "%.3f" % seconds, str(out)], check=True)
    print("film: %s, %.1f s, %.1f MB, loudest sample %.2f before it was held to 0.89" % (out, seconds, out.stat().st_size / 1e6, most))


if __name__ == "__main__":
    if sys.argv[1] == "scene:":
        for name in sys.argv[2:]:
            for_scene(name)
    else:
        cut(sys.argv[1], sys.argv[2:])
