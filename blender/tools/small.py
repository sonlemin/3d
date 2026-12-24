"""Makes the textures of the living scene small enough to be given away: work/scanned/ becomes scene/textures/.

    uv run --no-project --with numpy --with pillow --with openexr python tools/small.py            all of them
    ... tools/small.py grappler gate:1024                                                         only these; the gate at most 1024 texels

Colour, normal and roughness become JPEG, the finest side at most 2048 texels; the sheets that repeat become half as fine. The ink lines (<name>_lines.exr) stay exact enough: their
three numbers are rounded, so that they pack well. make/film.py -- give:<shot> writes a .blend beside them that uses these files.
"""
import concurrent.futures
import os
import pathlib
import shutil
import sys

import numpy as np
import OpenEXR
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = pathlib.Path(__file__).resolve().parent.parent
DRESSED, SMALL = HERE / "work" / os.environ.get("DRESSED", "scanned"), HERE / "scene" / "textures"
MOST = 2048


def picture(path, most=MOST):
    there = DRESSED / "half" / path.name
    image = Image.open(there if there.exists() and there.stat().st_mtime >= path.stat().st_mtime else path).convert("RGB")      # an older half is from a form that is gone
    out = SMALL / (path.stem + ".jpg")
    wide = max(image.size)
    if wide > most:
        image = image.resize([max(1, s * most // wide) for s in image.size], Image.BOX)
    image.save(out, quality=90 if path.stem.endswith("_normal") else 86, subsampling=0 if path.stem.endswith("_normal") else 2, optimize=True)
    return out.stat().st_size


def sheet(path, _most):
    image = Image.open(path).convert("RGB")
    image = image.resize([s // 2 for s in image.size], Image.BOX)
    image.save(SMALL / path.name, quality=88, subsampling=0 if path.stem.endswith("_normal") else 2, optimize=True)
    return (SMALL / path.name).stat().st_size


def numbers(path, _most):
    """sheet_<material>_stones.png: which way the ink lies on each stone. Numbers, and tiny: as they are."""
    shutil.copyfile(path, SMALL / path.name)
    return (SMALL / path.name).stat().st_size


def lines(path, most=MOST):
    with OpenEXR.File(str(path)) as file:
        channels = file.channels()
        rgb = channels["RGB"].pixels if "RGB" in channels else np.stack([channels[c].pixels for c in "RGB"], -1)
    skip = max(1, max(rgb.shape) // most)                                     # numbers, not colours: leave some out, never mix them
    rgb = np.array(rgb[::skip, ::skip], dtype=np.float32)
    rgb[..., 0] = np.round(rgb[..., 0] * 64.0) / 64.0                         # which line it is: a 64th of the way to the next one
    size = 2.0 ** np.floor(np.log2(np.maximum(np.abs(rgb[..., 1]), 1e-9)))
    rgb[..., 1] = np.round(rgb[..., 1] / size * 16.0) / 16.0 * size           # how far apart: 3 %
    rgb[..., 2] = np.round(rgb[..., 2] * 16.0) / 16.0
    out = SMALL / path.name
    with OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": rgb.astype(np.float16)}) as file:
        file.write(str(out))
    return out.stat().st_size


if __name__ == "__main__":
    SMALL.mkdir(parents=True, exist_ok=True)
    names = [(n, int(m or MOST)) for n, _colon, m in (w.partition(":") for w in sys.argv[1:])] or [(n, MOST) for n in sorted({p.name[:-len("_colour.png")] for p in DRESSED.glob("*_colour.png")})]
    jobs = [(picture, DRESSED / (n + "_" + end + ".png"), m) for n, m in names for end in ("colour", "normal", "rough")] + [(lines, DRESSED / (n + "_lines.exr"), m) for n, m in names]
    jobs += [(sheet, path, 0) for path in sorted(DRESSED.glob("sheet_*.jpg"))] + [(numbers, path, 0) for path in sorted(DRESSED.glob("sheet_*_stones.png"))] if not sys.argv[1:] else []
    jobs = [job for job in jobs if job[1].exists()]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        sizes = list(pool.map(lambda job: (job[0].__name__, job[0](job[1], job[2])), jobs))
    for kind in ("picture", "sheet", "numbers", "lines"):
        print("small: %d of kind %s, %.1f MB" % (sum(k == kind for k, _s in sizes), kind, sum(s for k, s in sizes if k == kind) / 1e6))
