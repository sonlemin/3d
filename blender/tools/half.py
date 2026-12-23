"""Halves textures of work/scanned/ for scenes in which everything stands at once (make/night.py): in full they fill 9 GB of memory.

    uv run --no-project --with numpy --with pillow python tools/half.py            all that are finer than any picture shows
    ... tools/half.py plank_a_1 lantern_a                                           only these

Writes half/<name>_{colour,normal,rough}.png; tools/ink.py takes them from there. The lines stay exact: they are half as
fine already. The dead, the gate and the landing are never halved: one stands close to them, or they are coarse as it is.
"""
import concurrent.futures
import os
import pathlib
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
DRESSED = pathlib.Path(__file__).resolve().parent.parent / "work" / os.environ.get("DRESSED", "scanned")
WHOLE = ("grappler", "diver", "hatchling", "gate", "landing", "chalk_stroke")


def halve(path):
    image = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    small = (image[0::2, 0::2] + image[1::2, 0::2] + image[0::2, 1::2] + image[1::2, 1::2]) / 4.0
    if path.name.endswith("_normal.png"):                                          # directions: one long again
        way = small / 127.5 - 1.0
        small = (way / np.maximum(np.linalg.norm(way, axis=-1, keepdims=True), 1e-6) + 1.0) * 127.5
    out = path.parent / "half" / path.name
    out.parent.mkdir(exist_ok=True)
    Image.fromarray(np.clip(small + 0.5, 0, 255).astype(np.uint8)).save(out, compress_level=3)
    return out.stat().st_size


if __name__ == "__main__":
    names = sys.argv[1:] or sorted({p.name[:-len("_colour.png")] for p in DRESSED.glob("*_colour.png")})
    files = [DRESSED / (n + end) for n in names if not n.startswith(WHOLE) for end in ("_colour.png", "_normal.png", "_rough.png")]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        print("halved: %d textures, %.0f MB" % (len(files), sum(pool.map(halve, files)) / 1e6))
