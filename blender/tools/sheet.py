"""Paints a material as a sheet that repeats without a seam, for things too big for textures of their own (cliffs, houses).

    uv run --no-project --with numpy --with pillow python <folder>/tools/sheet.py stone_dark town_roof

Writes work/scanned/sheet_<material>_colour.jpg, _normal.jpg and _rough.jpg. A sheet is laid on by metres (SIZE says how
many it covers); the recipes are those of tools/surface.py. The first and the last bit of each side are blended over each
other, so the pattern runs on.
"""
import os
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import surface

OUT = pathlib.Path(__file__).resolve().parent.parent / "work" / os.environ.get("DRESSED", "scanned")
SIZE = {"stone_dark": (8.0, 8.0), "stone_gate": (4.0, 4.0), "stone_landing": (4.0, 4.0), "town_wall": (5.04, 5.10), "town_dark": (5.04, 5.10), "town_roof": (4.5, 4.2)}
SIZE["stone_pier"], SIZE["stone_path"] = (5.4, 5.4), (3.612, 3.612)
SIZE["stone_break"] = (2.6, 2.6)
SIZE["town_stone"], SIZE["town_shingle"] = (2.2, 2.2), (3.0, 3.0)      # each one photograph: it meets by itself
TEXELS = 2048                   # to a side; wood lies in long sheets: 4 m by 1 m
PLAIN = (4.0, 1.0)


def paint(name):
    wide, high = SIZE.get(name, PLAIN)
    across, up = TEXELS, TEXELS if wide < high * 1.5 else TEXELS // 4
    dense = across / wide
    more_x, more_y = int(across * 0.12), int(up * (0.12 if up == TEXELS else 0.2))
    if name in ("town_wall", "town_roof", "town_dark"):       # rows and bricks must meet: they do, if the sheet is a whole number of them
        more_x, more_y = int(round(dense * 0.42)), int(round(dense * 0.34 if name != "town_roof" else dense * 0.42))
    u, v = np.meshgrid((np.arange(across + more_x) + 0.5) / dense, (np.arange(up + more_y) + 0.5) / dense)
    count = u.size
    place = np.stack([u, v, np.zeros_like(u)], -1).reshape(-1, 3).astype(np.float32)
    flat = {"uv": place[:, :2], "local": place, "place": place, "normal": np.tile(np.float32([0, 0, 1]), (count, 1)), "mask": np.tile(np.float32([0.0, 1.0, 0.13]), (count, 1)),
            "fine": np.full((count, 2), 1.0 / dense, dtype=np.float32)}
    base, slope, rough = (np.zeros((count, 3), dtype=np.float32) for _k in range(3))
    for start in range(0, count, 300000):
        spots = np.arange(start, min(start + 300000, count))
        s = surface.Spot(flat, spots, np.array([0.0, 0.0, 1e3]), 1e-6)
        s.fine = np.full(len(spots), 1.0 / dense, dtype=np.float32)
        made = surface.recipe(name, s, True)
        base[spots] = made["base"]
        if "slope" in made:
            slope[spots, 0], slope[spots, 1] = (np.clip(x, -1.2, 1.2) for x in made["slope"])
        if "solid" in made:
            slope[spots, :2] += np.clip(made["solid"], -1.2, 1.2)[:, :2]
        rough[spots] = np.stack([np.ones(len(spots)), np.clip(made["rough"], 0, 1), 0.55 * np.broadcast_to(made["metal"], len(spots))], -1)

    def meet(image):
        image = image.reshape(up + more_y, across + more_x, 3)
        share = surface.step(0.0, 1.0, (np.arange(more_x) + 0.5) / more_x)[None, :, None]
        image[:, :more_x] = image[:, across:] * (1.0 - share) + image[:, :more_x] * share
        image = image[:, :across]
        share = surface.step(0.0, 1.0, (np.arange(more_y) + 0.5) / more_y)[:, None, None]
        image[:more_y] = image[up:] * (1.0 - share) + image[:more_y] * share
        return image[:up]
    base, slope, rough = meet(base), meet(slope), meet(rough)
    bumps = surface.unit(np.stack([-slope[..., 0], -slope[..., 1], np.ones(slope.shape[:2], dtype=np.float32)], -1)) * 0.5 + 0.5
    OUT.mkdir(parents=True, exist_ok=True)
    for ending, image in (("colour", surface.display(base)), ("normal", bumps), ("rough", rough)):
        Image.fromarray((np.clip(image, 0, 1) * 255 + 0.5).astype(np.uint8)[::-1]).save(OUT / ("sheet_%s_%s.jpg" % (name, ending)), quality=92, subsampling=0)
    print("%s: %d x %d texels for %.2f x %.2f m, mean colour %s" % (name, across, up, wide, high, surface.display(base.mean((0, 1))).round(3)))


def hatch(name, scan):
    """For a wall whose stones are known (tools/find_stones.py): how the ink lines lie on each. An engraver follows the stone: its long way, never quite level.
    Writes sheet_<material>_stones.png: red is the turn (0.5 level, 60 degrees to each end), green where the first line lies, blue how far apart they are."""
    stones = np.asarray(Image.open(pathlib.Path(__file__).resolve().parent.parent / "make" / (scan + "_stones.png")).convert("L")).astype(int)
    n, chance = stones.shape[0], np.random.default_rng(7)
    out = np.zeros((*stones.shape, 3), dtype=np.uint8)
    for k in np.unique(stones):
        mine = stones == k
        y, x = np.nonzero(mine)
        x, y = (np.where(q < n / 2, q + n, q) if np.ptp(q) > 0.7 * n else q for q in (x, y))      # it runs over the picture's edge
        spread = np.cov(np.stack([x, -y]).astype(float))
        value, way = np.linalg.eigh(spread)
        turn = np.degrees(np.arctan2(way[1, 1], way[0, 1]))
        turn = (turn + 90.0) % 180.0 - 90.0
        long = np.sqrt(value[1] / max(value[0], 1e-6))
        turn = np.clip(turn, -34.0, 34.0) * min(1.0, (long - 1.0) / 0.5) + chance.uniform(-15.0, 15.0)
        out[mine] = np.round([255 * (0.5 + turn / 120.0), 255 * chance.random(), 255 * chance.random()]).astype(np.uint8)
    Image.fromarray(out).save(OUT / ("sheet_%s_stones.png" % name), optimize=True)
    print("%s: lines for %d stones" % (name, len(np.unique(stones))))


HATCH = {"stone_pier": "broken_wall", "stone_path": "landing_slab"}
if __name__ == "__main__":
    for word in sys.argv[1:]:
        paint(word)
        if word in HATCH:
            hatch(word, HATCH[word])
