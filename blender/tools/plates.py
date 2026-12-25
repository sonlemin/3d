"""plates.py: makes the moon's face and the lightning's bolt from their pictures (tools/skies.py brings them), into work/skies/plates/.

    uv run --no-project --with pillow --with numpy --with scipy python tools/plates.py

The moon: three plates that Claude Mellan engraved in 1635 from what he saw through a telescope: full, first and last quarter. The disc is found by
itself (the circle with the greatest step from light to dark along its lit edge), cut out, and its ink brought to 0 and its paper to 1.
The bolt: whatever is thin and bright in the photograph; clouds and sky are wide, and fall away.
"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

Image.MAX_IMAGE_PIXELS = None
SKIES = pathlib.Path(__file__).resolve().parent.parent / "work" / "skies"
OUT = SKIES / "plates"


def light(file, small=1.0):
    image = Image.open(file).convert("L")
    if small != 1.0:
        image = image.resize((round(image.width * small), round(image.height * small)), Image.LANCZOS)
    return np.asarray(image, dtype=np.float32) / 255.0


def disc(name, lit, first, night=None):
    """`lit`: the angles (degrees, 0 is right, 90 is down) along which the moon's own edge can be seen. `first`: a guess, as shares of the plate's width: middle and radius."""
    a = ndimage.gaussian_filter(light(SKIES / "engraved" / ("moon_%s.jpg" % name), 0.25), 2.2)
    high, wide = a.shape
    turn = np.radians(np.arange(lit[0], lit[1], 1.0))

    def step(p):
        x, y, r = p
        if not 0.88 * first[2] * wide < r < 1.12 * first[2] * wide or np.hypot(x - first[0] * wide, y - first[1] * wide) > 0.12 * wide:
            return 1.0
        inside = [ndimage.map_coordinates(a, [y + (r - d) * np.sin(turn), x + (r - d) * np.cos(turn)], order=1, mode="nearest") for d in (4, 7, 10)]
        beyond = [ndimage.map_coordinates(a, [y + (r + d) * np.sin(turn), x + (r + d) * np.cos(turn)], order=1, mode="nearest") for d in (4, 7, 10)]
        return -float(np.mean(inside) - np.mean(beyond))

    best = None
    guess = [v * wide for v in first]
    for dx in (-12, 12):
        for dy in (-12, 12):
            for dr in (-10, 10):
                got = optimize.minimize(step, [guess[0] + dx, guess[1] + dy, guess[2] + dr], method="Nelder-Mead", options={"xatol": 0.1, "fatol": 1e-5, "maxiter": 220})
                if best is None or got.fun < best.fun:
                    best = got
    x, y, r = (v * 4.0 for v in best.x)
    whole = Image.open(SKIES / "engraved" / ("moon_%s.jpg" % name)).convert("L").crop((round(x - r), round(y - r), round(x + r), round(y + r)))
    face = np.asarray(whole.resize((768, 768), Image.LANCZOS), dtype=np.float32) / 255.0
    soft = ndimage.gaussian_filter(face, 3.0)
    v, u = np.mgrid[-1:1:768j, -1:1:768j]
    out = np.hypot(u, v)
    if night:                                                    # the side that lies in the dark: hatched on the plate, black in the sky; beyond it the plate ends
        low, high = night
        dark, pale = np.median(soft[(u > low) & (u < high) & (out < 0.9)]), np.percentile(soft[out < 0.97], 95.0)
        day = (soft - dark) / (pale - dark)
        face = np.clip((face - dark) / (pale - dark), 0.0, 1.15) * np.clip((day - 0.24) / 0.20, 0.0, 1.0) * ((u > low + 0.20) if low < 0 else (u < high - 0.015))
    else:
        dark, pale = np.percentile(soft[out < 0.97], (2.0, 97.0))
        face = np.clip((face - dark) / (pale - dark), 0.0, 1.15)
    print("%-6s middle %.0f, %.0f, radius %.0f, step %.3f, ink %.2f, paper %.2f" % (name, x, y, r, -best.fun, dark, pale))
    return face * (out < 1.0)


def moons():
    full = disc("full", (0, 360), (0.506, 0.545, 0.466))
    first = disc("first", (-68, 62), (0.403, 0.613, 0.543), (-0.62, -0.38))
    last = disc("last", (118, 242), (0.823, 0.874, 0.7175), (0.10, 0.17))
    for name, face in (("full", full), ("first", first), ("last", last)):
        whole = Image.fromarray((np.clip(face, 0, 1) * 255).astype(np.uint8))
        whole.save(OUT / ("moon_%s.png" % name))
        rim = Image.new("L", (800, 800))                         # small as it stands in the sky, its lines are finer than a pixel: they become its greys
        rim.paste(whole, (16, 16))
        rim.resize((200, 200), Image.LANCZOS).save(OUT / ("moon_%s_small.png" % name))


def bolt():
    a = light(SKIES / "bolt" / "noaa.jpg")[330:1100, 1290:1790]
    thin = a - ndimage.grey_opening(ndimage.gaussian_filter(a, 0.8), size=(23, 23))
    seen = np.clip((ndimage.gaussian_filter(thin, 0.7) - 0.10) / 0.40, 0.0, 1.0)
    near = ndimage.maximum_filter((a > 0.80) & (seen > 0.5), size=5)
    marks, _n = ndimage.label(ndimage.maximum_filter(seen, size=5) > 0.18)                   # only what hangs together with the bolt itself
    sizes = ndimage.sum(np.ones_like(seen), marks, range(1, _n + 1))
    keep = marks == (1 + int(np.argmax(sizes)))
    seen = np.where(keep, seen, 0.0)
    seen = np.maximum(seen, np.where(keep & near, 1.0, 0.0))
    seen *= np.clip(np.arange(seen.shape[0]) / 30.0, 0, 1)[:, None]
    Image.fromarray((ndimage.gaussian_filter(seen, 0.6) * 255).astype(np.uint8)).save(OUT / "bolt.png")
    print("bolt   %d x %d" % seen.shape[::-1])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    moons()
    bolt()
