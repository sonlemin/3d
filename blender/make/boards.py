"""boards: single real boards, squared timbers, round poles, nails, pegs and rope lashings, for everything on the bridge that is built of wood.

All of them are pieces of one model, "Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0, https://polyhaven.com/a/modular_wooden_pier):
weathered boards of 2.3 to 2.5 m, each with its own broken ends, splits, bow and twist, squared beams, logs, nail heads, rope lashed round posts.

    python3 <folder>/tools/base.py get modular_wooden_pier:2k
    uv run --no-project --with numpy --with pillow python <folder>/make/boards.py get          its fine photographs, and from them ours (WOODS): once

In a make script, after kit.start():
    import base, boards
    one = boards.board(collection, "first", which=3, long=5.0, wide=0.5, thick=0.08)      it lies along x, its worn side up, its middle at the origin
    post = boards.pole(collection, "post", which=2, long=1.8, thick=0.10, triangles=300)  it stands along z, its middle at the origin
    boards.cut(post, (0, 0, 0.55), (0, 0, 1))                                             sawn off there: what lies beyond is gone, the cut shows its own end grain
    boards.place(post, (2.5, 0.05, 0.0), turn=(0, 0, 30))
    boards.drive(boards.bolt(collection, "bolt", 3), boards.skin(post), (3, 0.05, 0.2), (-1, 0, 0))      a bolt flat on the wood where that line first meets it
    whole = kit.join([one, post], name)
    base.settle(whole)                                                                    the last step, always: the maker's own shading comes back

Which ones there are: BOARDS, TIMBERS, POLES, NAILS, PEGS, LASHINGS (pictures of all: boards.py -- show, into work/span/boards_*.png). Made from the same
photographs: bolt (an iron head, with a plate if wanted), iron (a solid of your own in rusty iron) and rope (along a path of your own).
wood="deck" (pale, trodden: as bright as wood_deck was), "beam" (dark as wood_beam), "pole" (round wood, without its green): the photographs that lie on a piece.

The materials are scan_pier_deck, scan_pier_beam, scan_pier_pole, scan_pier_rope, and each with __small behind it for pieces that are not much larger than on the
pier (stuff() chooses). They stand in assets.json; a model that uses one needs it in its own list too:
    python3 <entry.py> <asset> materials='["scan_pier_deck", "scan_old_iron"]'
Iron is work/bases/old_iron, which make/hook.py mixes. A piece costs what it costs on the pier (a board 440 to 740 triangles, a pole 730 to 960, a nail 88):
`triangles` thins it out. The photograph keeps its place then: a pole is drawn anew (loft), a board or beam keeps the lines where its photograph is cut open and
so seldom gets below 250.

For a piece with a surface of its own (make/plank.py, side_beam.py, rail_post.py and rail_rope.py show how): pieces() as numbers, bent and scaled, their charts laid
out on one new sheet (Sheet) and painted there texel by texel from the pier's photographs; calm() takes light and dark spots of the old place out of them.
Straight UVs give straight ink lines, and the boards look like new decking: Grain lets the fibres wander and part round knots, in the UVs and in the painting alike.
knot() paints real knots, from two more photographs by Rob Tuytel (Poly Haven, CC0: https://polyhaven.com/a/brown_planks_09 and https://polyhaven.com/a/planks_brown_10;
get() fetches them). wedge() is a cutter for splits and chips, eased() thins a closed piece, refill() draws its top or underside anew, with points where you want them.
"""
import functools
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
HERE = ROOT / "work" / "bases"
PIER = HERE / "modular_wooden_pier"
ONE = {"deck": 5.227, "beam": 5.227, "pole": 5.20, "rope": 0.6625}      # metres that one photograph covers on the pier itself
STRIP = (7861, 8155)             # where the rope lies in the pier's picture (texels of 8192): once round. Along it lie twenty lays, that is 2.65 m of rope
LAYS, ROWS, ROUND = 5, 4, 344 / 2048      # our picture of it: five lays long, four such pieces above each other (row k from k / 5 on), once round is 344 texels high
IRON = 0.50                      # metres of the rusty iron that make/hook.py mixes: work/bases/old_iron
# where each piece lies: (part of the pier, number of the loose piece in it)
P, S1, S2, S4, S5, R = ("modular_wooden_pier_" + w for w in ("planks", "section_01", "section_02", "section_04", "section_05", "poles"))
BOARDS = [(P, k) for k in range(10)]                                                         # 0 to 9: ten boards, about 2.3 x 0.23 x 0.04 m
TIMBERS = [(S1, 11), (S1, 12), (S1, 23), (S1, 24), (S2, 10), (S2, 14), (S1, 13), (S1, 14)]        # 0 to 5: squared beams, about 2.4 x 0.13 x 0.24 m; 6, 7: braces 1.7 x 0.08 m
POLES = [(R, 0), (R, 1), (R, 2), (S1, 50), (S1, 51), (S1, 53), (S1, 54), (S1, 48), (S1, 49), (S5, 7), (S5, 9)]      # round wood, 3 to 7 m long, 0.17 to 0.26 m thick
NAILS = [(S1, k) for k in range(25, 47)]                                                     # iron heads, 2.4 cm wide
PEGS = [(S1, k) for k in range(55, 63)]                                                      # round wooden ends, 0.11 m thick, 0.20 to 0.25 m long
LASHINGS = [(S5, k) for k in range(0, 7)] + [(S1, 47)]                                       # rope round the posts, about 3.5 cm thick
# our photographs: {wood: (which of the pier's two pictures, texels to a side, mean colour, how much of its own hue stays, contrast)}
WOODS = {"deck": ("planks", 4096, "#a69a86", 0.35, 0.85), "beam": ("planks", 4096, "#574d43", 0.40, 1.00), "pole": ("poles", 4096, "#6d6254", 0.12, 0.90),
         "rope": ("planks", 2048, "#b3a27a", 0.55, 0.90)}
AREAS = {"deck": (0.02, 0.02, 0.47, 0.98), "beam": (0.02, 0.02, 0.47, 0.98), "pole": (0.02, 0.05, 0.80, 0.95)}      # where the mean is taken: u, v from, to


# ------------------------------------------------------------------------------------------------ the photographs (plain Python, outside Blender)
def get():
    """Downloads the pier's fine photographs and makes work/bases/pier_deck, pier_beam, pier_pole and pier_rope from them."""
    import urllib.request
    fine = PIER / "fine"
    fine.mkdir(parents=True, exist_ok=True)
    for which, size in (("planks", "8k"), ("poles", "4k")):
        for part in ("diff", "nor_gl", "arm"):
            file = fine / ("modular_wooden_pier_%s_%s_%s.jpg" % (which, part, size))
            if not file.exists():
                asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Models/jpg/%s/modular_wooden_pier/%s" % (size, file.name), headers={"User-Agent": "model-reference-fetcher/1.0"})
                file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())
    for photo in sorted({row[0] for row in KNOTS.values()}):
        (HERE / "bridge_knots" / photo).mkdir(parents=True, exist_ok=True)
        for part in ("diff", "nor_gl"):
            file = HERE / "bridge_knots" / photo / ("%s_%s_2k.jpg" % (photo, part))
            if not file.exists():
                asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/%s/%s" % (photo, file.name), headers={"User-Agent": "model-reference-fetcher/1.0"})
                file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())
    for wood in WOODS:
        strips() if wood == "rope" else photographs(wood)
    import plank
    import rail_post
    import rail_rope
    import side_beam
    for paint in (plank.wood, side_beam.wood, rail_rope.fibre, rail_post.wood):      # and the sheets of the bridge's own pieces
        paint()


def soft(values, wide):
    """A picture made soft over about `wide` texels: (h, w) numbers."""
    from PIL import Image
    high, across = values.shape
    small = Image.fromarray(values.astype(np.float32), "F").resize((max(1, across // wide), max(1, high // wide)), Image.BOX)
    return np.asarray(small.resize((across, high), Image.BICUBIC), dtype=np.float32)


def nails(rough, grain=1.0):
    """Where the pier's own nails lie in its photographs (1 there, 0 elsewhere): nothing else in them is as smooth. `grain`: texels here to one of the pier's finest."""
    round_ = soft(rough, max(2, int(70 * grain)))
    dip = np.clip((0.68 - rough / np.maximum(round_, 0.05)) / 0.05, 0.0, 1.0) * (round_ > 0.55)
    return np.clip(soft(soft(dip, max(1, int(9 * grain))), max(1, int(7 * grain))) * 5.0, 0.0, 1.0)


def covered(pictures, share, steps=(0.021, -0.027, 0.043, -0.057)):
    """Pictures (h, w, ...) with the wood that lies beside, along the rows, over the places where `share` is 1."""
    out, left = [p.astype(np.float32) for p in pictures], share
    for step in steps:
        move = int(step * share.shape[1])
        free = left * np.clip(1.0 - 3.0 * np.roll(share, move, 1), 0.0, 1.0)
        out = [p + (np.roll(q, move, 1) - p) * (free if p.ndim == 2 else free[..., None]) for p, q in zip(out, pictures)]
        left = left - free
    return out


def calm(light, there, grain=1.0, way=None):
    """One part of a photograph, its brightness only (h, w), its grain along the rows: white patches and the round marks of nails are covered with the wood beside them,
    big stains and pale ends come nearer to the rest; its cracks stay, and its rubbed rim. Its mean is 1 afterwards. `there`: 1 where the piece lies in the picture,
    0 where only its smeared rim is; `grain`: texels here to one of the pier's finest. With its normal picture `way`, that is mended in the same places: (light, way)."""
    there = there.astype(np.float32)
    over = lambda k: np.maximum(soft(light * there, max(1, int(k * grain))), 1e-5) / np.maximum(soft(there, max(1, int(k * grain))), 1e-2)
    fine, near, far = over(6), over(80), over(230)
    inside = np.clip((soft(there, max(1, int(28 * grain))) - 0.93) / 0.05, 0.0, 1.0)
    share = np.clip((fine / np.maximum(near, 1e-5) - 1.20) / 0.12, 0.0, 1.0)
    share = np.clip(soft(share, max(1, int(12 * grain))) * 2.2, 0.0, 1.0) * inside
    bumps = np.clip(soft(share, max(1, int(9 * grain))) * 3.0, 0.0, 1.0) * inside      # a nail's head stands out in the normals a little wider than it is white
    out = light * (np.median(far[there > 0.5]) / np.maximum(far, 1e-5)) ** 0.70
    for step in (0.083, -0.117, 0.171, -0.233, 0.31):
        move = int(step * light.shape[1])
        clean = np.roll(inside, move, 1)
        beside, free = np.roll(out, move, 1), (1.0 - np.roll(share, move, 1)) * clean
        out = out * (1.0 - share * free) + beside * share * free
        if way is not None:
            much = (bumps * (1.0 - np.roll(bumps, move, 1)) * clean)[..., None]
            way = way * (1.0 - much) + np.roll(way, move, 1) * much
            bumps = bumps * (1.0 - much[..., 0])
        share = share * (1.0 - free)
    out = np.maximum(out, 0.0) / max(out[there > 0.5].mean(), 1e-6)
    return out if way is None else (out, way)


def carved(way, height, dense):
    """A normal picture (0 to 1, as it is in the file) with a form of our own worked into it: `height` in metres at each texel, `dense`: texels to a metre."""
    down, right = np.gradient(height, 1.0 / dense)
    n = way * 2.0 - 1.0
    deep = np.maximum(n[..., 2], 0.25)
    x, y = np.clip(n[..., 0] / deep - right, -1.6, 1.6), np.clip(n[..., 1] / deep - down, -1.6, 1.6)
    long = np.sqrt(x * x + y * y + 1.0)
    return np.stack([x / long, y / long, 1.0 / long], -1).astype(np.float32) * 0.5 + 0.5


def noise(x, y, seed=0):
    """Soft blotches, 0 to 1, one to a unit: numbers that are the same on every machine."""
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    at = lambda i, j: (((i * 374761393 + j * 668265263 + seed * 144269) ^ ((i * 374761393 + j * 668265263 + seed * 144269) >> 13)) * 1274126177 % 1000003) / 1000003.0
    return ((at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy) + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy).astype(np.float32)


def graded(colour, area, wanted, keep, contrast, along):
    """The photograph in our colours: (h, w, 3) linear in and out. As bright on the whole as `wanted`; its moss and rust drawn back to the wood's own hue; its cracks
    as dark as they were. White patches, stains and the round marks of its nails are covered with the wood beside them (`along`: 1, the grain runs across the
    picture; 0, up): an eye would find them again on every second plank."""
    high, across = colour.shape[:2]
    a, b, c, d = area                                            # v runs up, the rows run down
    part = np.s_[int((1 - d) * high):int((1 - b) * high), int(a * across):int(c * across)]
    light = np.maximum(colour.mean(-1), 1e-4)
    mean = colour[part].reshape(-1, 3).mean(0)
    grain = high / 4096.0
    fine, near, far = (np.maximum(soft(light, max(1, int(k * grain))), 1e-4) for k in (4, 40, 110))
    middle = np.median(far[part])
    share = np.clip((fine / near - 1.22) / 0.12, 0.0, 1.0)         # a patch: brighter than all that lies round it, and wider than a line of the grain
    share = np.clip(soft(share, max(1, int(6 * grain))) * 2.2, 0.0, 1.0)
    calm = light * (middle / far) ** 0.62                          # big stains and pale ends come nearer to the rest
    for step in (0.031, -0.043, 0.071):
        move = int(step * high)
        there, free = np.roll(calm, move, along), 1.0 - np.roll(share, move, along)
        calm = calm * (1.0 - share * free) + there * share * free
        share = share * (1.0 - free)
    hue = colour / light[..., None]
    own = mean / mean.mean()
    hue = own * (1 - keep) + hue * keep
    tone = np.maximum(calm, 0.0) / calm[part].mean()
    tone = np.where(tone > 1.0, 1.0 + (tone - 1.0) * 0.70, tone) ** contrast
    out = wanted * (0.55 + 0.45 * hue / hue.mean(-1, keepdims=True)) * tone[..., None]
    return np.clip(out / (out[part].reshape(-1, 3).mean() / wanted.mean()), 0.0, 0.85)


def photographs(wood):
    """Writes work/bases/pier_<wood>/: colour, normal and arm, with a note that tools/base.py finds them by."""
    from PIL import Image
    from surface import display, linear
    Image.MAX_IMAGE_PIXELS = None
    which, size, colour, keep, contrast = WOODS[wood]
    fine = lambda part: Image.open(next((PIER / "fine").glob("modular_wooden_pier_%s_%s_*.jpg" % (which, part)))).convert("RGB").resize((size, size), Image.BOX)
    folder = HERE / ("pier_" + wood)
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    seen = linear(np.asarray(fine("diff"), dtype=np.float32) / 255.0).astype(np.float32)
    way, arm = np.asarray(fine("nor_gl"), dtype=np.float32), np.asarray(fine("arm"), dtype=np.float32)
    seen, way, arm = covered((seen, way, arm), nails(arm[..., 1] / 255.0, size / 8192))      # its nails lie where no beam of ours does
    wanted = np.float32([linear(np.float32(int(colour[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])
    made = graded(seen, AREAS[wood], wanted, keep, contrast, 1)
    arm[..., 2] = 0
    for name, picture in (("colour", display(made) * 255.0), ("normal", way), ("arm", arm)):
        new = folder / "textures" / ("_new_%s.png" % name)      # in one step: another job may be reading it
        Image.fromarray(np.clip(picture + 0.5, 0, 255).astype(np.uint8)).save(new)
        new.replace(folder / "textures" / (name + ".png"))
    note(folder, "pier_" + wood)
    print("boards: work/bases/pier_%s, %d texels to a side" % (wood, size))


def note(folder, name):
    """The note that tools/base.py finds a set of photographs by."""
    new = folder / "_new_photographs.json"
    new.write_text(json.dumps({name: {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
    new.replace(folder / "photographs.json")


def strips():
    """work/bases/pier_rope/: the rope of the pier's picture laid along u, in four pieces of five lays above each other, each of them joined to itself at both ends.
    The strand that was painted darker than the two others is lifted, or a rope looks like a barber's pole."""
    from PIL import Image
    from surface import display, linear
    Image.MAX_IMAGE_PIXELS = None
    size, high = 2048, int(round(ROUND * 2048))
    row, soft_ = size // (ROWS + 1), 90
    out = {}
    for part in ("diff", "nor_gl", "arm"):
        whole = Image.open(PIER / "fine" / ("modular_wooden_pier_planks_%s_8k.jpg" % part)).convert("RGB").crop((STRIP[0], 0, STRIP[1], 8192))
        seen = np.asarray(whole, dtype=np.float32)[::-1].transpose(1, 0, 2) / 255.0      # along the rope is now along the row; the first row is the strip's left side
        made = np.zeros((size, size, 3), dtype=np.float32)
        for k in range(ROWS):
            piece = np.take(seen, np.arange(k * size, (k + 1) * size + soft_) % seen.shape[1], axis=1)
            share = np.linspace(0.0, 1.0, soft_)[None, :, None]
            piece[:, :soft_] = piece[:, :soft_] * share + piece[:, size:] * (1.0 - share)
            piece = np.stack([np.asarray(Image.fromarray(piece[:, :size, c], "F").resize((size, high), Image.LANCZOS)) for c in range(3)], -1)
            for j in range(-(row - high) // 2, row - (row - high) // 2):      # round the rope the picture goes on: its rim is filled with the other side
                made[(k * row + j) % size] = piece[j % high]
        for j in range(ROWS * row + (row - high) // 2, size - (row - high) // 2):      # the last row is free: the first piece again
            made[j] = made[(j - ROWS * row) % size]
        out[part] = np.clip(made, 0.0, 1.0)
    colour = linear(out["diff"]).astype(np.float32)
    light = np.maximum(colour.mean(-1), 1e-4)
    strand = np.maximum(soft(light, 26), 1e-4)
    calm = light * (np.median(strand) / strand) ** 0.72
    _which, _size, wanted, keep, contrast = WOODS["rope"]
    wanted = np.float32([linear(np.float32(int(wanted[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])
    own = colour.reshape(-1, 3).mean(0)
    hue = own / own.mean() * (1 - keep) + colour / light[..., None] * keep
    tone = (calm / calm.mean()) ** contrast
    seen = wanted * (0.55 + 0.45 * hue / hue.mean(-1, keepdims=True)) * tone[..., None]
    seen = np.clip(seen / (seen.mean() / wanted.mean()), 0.0, 0.9)
    folder = HERE / "pier_rope"
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    save = lambda picture, name: Image.fromarray((np.clip(picture[::-1], 0, 1) * 255.0 + 0.5).astype(np.uint8)).save(folder / "textures" / (name + ".png"))      # row 0 was v = 0
    save(display(seen), "colour")
    way = out["nor_gl"]
    save(np.stack([way[..., 1], way[..., 0], way[..., 2]], -1), "normal")                  # turned over its corner: what leaned along v now leans along u
    arm = out["arm"].copy()
    arm[..., 2] = 0.0
    save(arm, "arm")
    note(folder, "pier_rope")
    print("boards: work/bases/pier_rope: four pieces of rope, %d texels to a side" % size)


# ------------------------------------------------------------------------------------------------ the pieces, as numbers
class Grain:
    """How the grain runs in one board: never along a ruler, it swings, crowds and parts round the knots. Across the board it is `wide` metres, y from -wide / 2 on.

        to(x, y)       where a place would lie if the grain were combed straight (the two long edges stay where they are): use it as UV, and the photograph
                       and the ink lines both follow the grain
        back(x, w)     the other way: which y lies there, for the painter of the sheet
    waves: (how far it swings, metres from swing to swing), one for each half wave across the board; knots: (x, y, radius) in metres."""

    def __init__(self, seed, long, wide, knots=(), waves=((0.040, 1.9), (0.020, 1.25), (0.010, 0.85))):
        self.seed, self.long, self.wide, self.knots, self.waves, self.table, self.much = seed, long, wide, knots, waves, None, 1.0
        xs, ys = np.linspace(-long / 2, long / 2, 500)[:, None], np.linspace(-wide / 2, wide / 2, 120)[None, :]
        while np.diff(self.to(xs, ys), axis=1).min() < 0.22 * wide / 119:      # it may crowd, but not fold over itself
            self.much *= 0.94

    def to(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        side = np.clip(y / self.wide + 0.5, 0.0, 1.0)
        out = y.copy()
        for k, (much, far) in enumerate(self.waves):
            swing = 2.0 * noise(x / far + 7.3 * k, np.zeros_like(x), self.seed + 17 * k) - 1.0
            out = out + self.much * much * np.clip(1.6 * swing, -1.0, 1.0) * np.sin((k + 1) * math.pi * side)
        hold = 1.0 - (2.0 * side - 1.0) ** 6
        for a, b, r in self.knots:
            dx, dy = x - a, y - b
            out = out - 0.55 * r * dy / np.sqrt(dy * dy + r * r) * np.exp(-(dx / (2.6 * r + 0.04)) ** 2) * np.exp(-(dy / (3.2 * r)) ** 2) * hold
        return out

    def back(self, x, w):
        if self.table is None:
            xs, ys = np.linspace(-self.long / 2 - 0.05, self.long / 2 + 0.05, 1100), np.linspace(-self.wide / 2, self.wide / 2, 260)
            seen = self.to(xs[:, None], ys[None, :])
            self.table = xs, ys, np.stack([np.interp(ys, row, ys) for row in seen])
        xs, ys, made = self.table
        a, b = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001), np.clip((w - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001)
        i, j = a.astype(int), b.astype(int)
        a, b = a - i, b - j
        inside = (made[i, j] * (1 - a) + made[i + 1, j] * a) * (1 - b) + (made[i, j + 1] * (1 - a) + made[i + 1, j + 1] * a) * b
        return inside + (w - np.clip(w, ys[0], ys[-1]))


KNOTS = {                         # real knots: photograph, where in it (from the left, from the top), radius, all in metres. Weathered barn boards by Rob Tuytel, Poly Haven, CC0
    "eye": ("brown_planks_09", 0.178, 0.742, 0.013), "cracked": ("brown_planks_09", 0.515, 0.748, 0.013), "black": ("brown_planks_09", 0.858, 0.830, 0.011),
    "slanted": ("brown_planks_09", 0.826, 0.846, 0.012), "small": ("brown_planks_09", 0.827, 0.772, 0.008), "tight": ("brown_planks_09", 0.978, 0.512, 0.009),
    "soft": ("brown_planks_09", 0.030, 0.755, 0.013), "star": ("brown_planks_09", 0.545, 0.985, 0.024), "pine": ("planks_brown_10", 0.9285, 0.077, 0.012),
    "ringed": ("planks_brown_10", 0.7305, 0.8125, 0.012), "bud": ("planks_brown_10", 0.5885, 0.797, 0.010), "twin": ("planks_brown_10", 0.690, 0.050, 0.012)}


@functools.lru_cache(maxsize=None)
def knotty(photo):
    """(brightness, normal) of one of the knotty photographs, row 0 on top."""
    from PIL import Image
    from surface import linear
    folder = HERE / "bridge_knots" / photo
    colour, normal = (np.asarray(Image.open(folder / ("%s_%s_2k.jpg" % (photo, part))).convert("RGB"), dtype=np.float32) / 255.0 for part in ("diff", "nor_gl"))
    return linear(colour).mean(-1).astype(np.float32), normal


def knot(name, dx, dy, radius, turned=False):
    """A real knot, `radius` metres large, seen from places dx, dy metres off its middle: (brightness round 1, climb along x and y, how much of it shows)."""
    photo, x, y, size = KNOTS[name]
    light, normal = knotty(photo)
    side, much = light.shape[0], size / radius * (-1.0 if turned else 1.0)

    def seen(picture, a, b):
        px, py = (x + a * much) * side - 0.5, (y - b * much) * side - 0.5
        i, j = np.floor(px).astype(int), np.floor(py).astype(int)
        p, q = px - i, py - j
        if picture.ndim == 3:
            p, q = p[..., None], q[..., None]
        got = lambda n, m: picture[(j + m) % side, (i + n) % side]
        return (got(0, 0) * (1 - p) + got(1, 0) * p) * (1 - q) + (got(0, 1) * (1 - p) + got(1, 1) * p) * q
    far = np.hypot(dx / 1.35, dy) / radius
    show = np.clip((3.2 - far) / 1.7, 0.0, 1.0)
    show = show * show * (3.0 - 2.0 * show)
    round_ = [seen(light, 2.6 * radius * math.cos(k), 2.6 * radius * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    way = seen(normal, dx, dy) * 2.0 - 1.0
    deep = np.maximum(way[..., 2], 0.25) * (-1.0 if turned else 1.0)
    return seen(light, dx, dy) / float(np.median(round_)), -way[..., 0] / deep, -way[..., 1] / deep, show


class Piece:
    """One loose piece: spots (n, 3), corners (m, 3) into them, normals and uv of every corner (m, 3, 3) and (m, 3, 2). Blender's axes, metres; uv 0 to 1."""

    def __init__(self, spots, corners, normals, uv, stuff):
        self.spots, self.corners, self.normals, self.uv, self.stuff = spots, corners, normals, uv, stuff

    def copy(self):
        return Piece(self.spots.copy(), self.corners.copy(), self.normals.copy(), self.uv.copy(), self.stuff)

    def bend(self, form):
        """form: (n, 3) places in, the same out. The normals turn with it."""
        tiny, at = 1e-4, self.spots
        steep = np.stack([(form(at + tiny * np.eye(3)[k]) - form(at - tiny * np.eye(3)[k])) / (2 * tiny) for k in range(3)], 2)
        back = np.linalg.inv(steep)[self.corners]
        turned = np.einsum("mcji,mcj->mci", back, self.normals)
        self.normals = turned / np.maximum(np.linalg.norm(turned, axis=-1, keepdims=True), 1e-9)
        self.spots = form(at)
        return self

    def turn(self, matrix):
        """Turns it by a 3 x 3 matrix."""
        self.spots, self.normals = self.spots @ matrix.T, self.normals @ matrix.T
        return self

    def size(self):
        return self.spots.max(0) - self.spots.min(0)

    def middle(self):
        self.spots = self.spots - (self.spots.max(0) + self.spots.min(0)) / 2
        return self


_found = {}


def pieces():
    """{(part of the pier, number): Piece}, all of them as they stand in the pier. Read once."""
    if _found:
        return _found
    about, data = json.loads((PIER / "modular_wooden_pier.gltf").read_text()), (PIER / "modular_wooden_pier.bin").read_bytes()

    def read(k):
        a = about["accessors"][k]
        view = about["bufferViews"][a["bufferView"]]
        kind, wide = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(data, kind, a["count"] * wide, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)
    for node in about["nodes"]:
        spots, corners, normals, uv, stuff, start = [], [], [], [], [], 0
        for part in about["meshes"][node["mesh"]]["primitives"]:
            p, n, t = (read(part["attributes"][w]).astype(np.float64) for w in ("POSITION", "NORMAL", "TEXCOORD_0"))
            i = read(part["indices"]).reshape(-1, 3).astype(np.int64)
            p = p + np.array(node.get("translation", (0, 0, 0)))
            spots.append(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1))
            normals.append(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1)[i])
            uv.append(np.stack([t[:, 0], 1.0 - t[:, 1]], 1)[i])
            corners.append(i + start)
            stuff += [about["materials"][part["material"]]["name"].rsplit("_", 1)[1]] * len(i)
            start += len(p)
        spots, corners, normals, uv = (np.concatenate(x) for x in (spots, corners, normals, uv))
        _keys, first, same = np.unique(np.round(spots / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        spots, corners = spots[first], same.reshape(-1)[corners]
        good = (corners[:, 0] != corners[:, 1]) & (corners[:, 1] != corners[:, 2]) & (corners[:, 2] != corners[:, 0])
        corners, normals, uv, stuff = corners[good], normals[good], uv[good], np.array(stuff)[good]
        root = np.arange(len(spots))
        while True:                                             # the lowest number of all that hang together
            low = root[corners].min(1)
            new = root.copy()
            np.minimum.at(new, corners.ravel(), np.repeat(low, 3))
            new = new[new]
            if (new == root).all():
                break
            root = new
        of, seen = root[corners[:, 0]], {}
        for k, r in enumerate(of):
            seen.setdefault(r, []).append(k)
        for number, faces in enumerate(seen.values()):           # in the order of the file
            used, own = np.unique(corners[faces], return_inverse=True)
            _found[(node["name"], number)] = Piece(spots[used], own.reshape(-1, 3), normals[faces], uv[faces], str(stuff[faces[0]]))
    return _found


class Sheet:
    """Photographs of our own for chosen pieces, as fine as the pier's come (8192 texels to 5.2 m): the parts of its pictures that lie on them, laid together.

        sheet = Sheet("bridge_plank", 4096, 729)                 name, texels to a side, texels to a metre of the finished thing
        sheet.lay(piece, faces, zoom, tag)                      moves the UVs of these faces of a Piece (one chart of charts()) into the sheet; `tag`: what paint() is told
        sheet.settle()                                          once, after the last lay(): finds the places. Inside Blender nothing more is needed
        sheet.paint(brush)                                      plain Python: writes work/bases/<name>/. brush(Part) gives (colour, normal, arm) for one part
    """

    def __init__(self, name, size, dense, which="planks"):
        self.name, self.size, self.dense, self.which, self.parts = name, size, dense, which, []
        self.metres = size / dense

    def lay(self, piece, faces, zoom=1.0, tag=None, spots=None):
        """`spots` (m, 3, 3): what paint() shall call x, y, z at these corners, where the places themselves would not do: round a pole, its angle."""
        own = spots
        spots = piece.uv[faces].reshape(-1, 2) * 8192
        low, high = np.floor(spots.min(0)) - 3, np.ceil(spots.max(0)) + 3
        self.parts.append({"piece": piece, "faces": faces, "zoom": zoom, "tag": tag, "from": low, "size": high - low, "seen": piece.uv[faces] * 8192, "spots": own})

    def settle(self, gap=6):
        x = y = shelf = 0
        for part in sorted(self.parts, key=lambda p: -p["size"][1] * p["zoom"]):
            wide, high = (int(math.ceil(v * part["zoom"])) + 2 * gap for v in part["size"])
            if x + wide > self.size:
                x, y, shelf = 0, y + shelf, 0
            part["at"] = np.array([x + gap, y + gap])
            x, shelf = x + wide, max(shelf, high)
            part["piece"].uv[part["faces"]] = (part["at"] + (part["seen"] - part["from"]) * part["zoom"]) / self.size
        if y + shelf > self.size:
            raise ValueError("%s: %d rows are needed, there are %d" % (self.name, y + shelf, self.size))
        print("sheet %s: %d parts, %d of %d rows" % (self.name, len(self.parts), y + shelf, self.size))
        return self

    def paint(self, brush, gap=6):
        """brush gets one part: tag; x, y, z of each texel on the finished thing (metres); light (its colour, linear), normal and arm as they are in the files; there: 1 where
        the piece lies in the picture; zoom; dense: texels to a metre. It gives back colour (linear), normal and arm. Row 0 is v = 0."""
        import types
        from PIL import Image, ImageDraw
        from surface import display, linear
        Image.MAX_IMAGE_PIXELS = None
        whole = {part: Image.open(next((PIER / "fine").glob("modular_wooden_pier_%s_%s_*.jpg" % (self.which, part)))).convert("RGB") for part in ("diff", "nor_gl", "arm")}
        times = whole["diff"].size[0] / 8192
        made = {part: np.zeros((self.size, self.size, 3), dtype=np.float32) for part in whole}      # row 0 is v = 0
        done = np.zeros((self.size, self.size), dtype=bool)
        for part in self.parts:
            low, high = part["from"] - gap / part["zoom"], part["from"] + part["size"] + gap / part["zoom"]
            wide, tall = (int(round(v)) for v in (high - low) * part["zoom"])
            box = tuple(float(v) for v in (low[0] * times, (8192 - high[1]) * times, high[0] * times, (8192 - low[1]) * times))
            got = {}
            for kind, picture in whole.items():
                sides = picture.size
                box_ = (max(0.0, box[0]), max(0.0, box[1]), min(float(sides[0]), box[2]), min(float(sides[1]), box[3]))
                got[kind] = np.asarray(picture.resize((wide, tall), Image.BOX if part["zoom"] * times < 0.7 else Image.BICUBIC, box=box_), dtype=np.float32)[::-1] / 255.0
            seen = part["seen"].reshape(-1, 2)
            spots = (part["piece"].spots[part["piece"].corners[part["faces"]]] if part["spots"] is None else part["spots"]).reshape(-1, 3)
            flat = np.linalg.lstsq(np.c_[seen, np.ones(len(seen))], spots, rcond=None)[0]           # from the picture back to the finished thing
            v, u = np.meshgrid((np.arange(tall) + 0.5) / part["zoom"] + low[1], (np.arange(wide) + 0.5) / part["zoom"] + low[0], indexing="ij")
            place = [u * flat[0, k] + v * flat[1, k] + flat[2, k] for k in range(3)]
            mask = Image.new("L", (wide, tall), 0)
            draw = ImageDraw.Draw(mask)
            for corner in (part["seen"] - low) * part["zoom"]:
                draw.polygon([tuple(p) for p in corner], fill=1)
            colour, normal, arm = brush(types.SimpleNamespace(tag=part["tag"], x=place[0], y=place[1], z=place[2], light=linear(got["diff"]).astype(np.float32), normal=got["nor_gl"], arm=got["arm"],
                                                              there=np.asarray(mask), zoom=part["zoom"], dense=self.dense * part["zoom"]))
            x, y = (int(v) - gap for v in part["at"])
            there = np.s_[max(0, y):y + tall, max(0, x):x + wide]
            cut_ = np.s_[max(0, -y):, max(0, -x):]
            for kind, picture in (("diff", display(np.clip(colour, 0, 1))), ("nor_gl", normal), ("arm", arm)):
                piece = picture[cut_]
                made[kind][there] = piece[:made[kind][there].shape[0], :made[kind][there].shape[1]]
            done[there] = True
        folder = HERE / self.name
        (folder / "textures").mkdir(parents=True, exist_ok=True)
        for kind, name in (("diff", "colour"), ("nor_gl", "normal"), ("arm", "arm")):
            made[kind][~done] = made[kind][done].mean(0)
            Image.fromarray((np.clip(made[kind][::-1], 0, 1) * 255.0 + 0.5).astype(np.uint8)).save(folder / "textures" / ("_new_%s.png" % name))
            (folder / "textures" / ("_new_%s.png" % name)).replace(folder / "textures" / (name + ".png"))
        note(folder, self.name)
        print("boards: work/bases/%s, %d texels to a side, %.0f %% of them used" % (self.name, self.size, 100 * done.mean()))


# ------------------------------------------------------------------------------------------------ from numbers to objects
def straight(piece, long, most=0.0, degree=3):
    """How a long piece is bent: forms for bend(). `long`: the axis it runs along (0 x, 2 z); `most`: the share of its bow and twist that stays."""
    other = [k for k in range(3) if k != long]
    run, half = piece.spots[:, long], piece.size()[long] / 2
    edges = np.linspace(run.min(), run.max(), 13)
    knots, low, high = [], [], []
    for a, b in zip(edges, edges[1:]):
        there = piece.spots[(run >= a - 0.02 * half) & (run <= b + 0.02 * half)]
        if len(there) > 3:
            knots.append((a + b) / 2 / half)
            low.append(there[:, other].min(0))
            high.append(there[:, other].max(0))
    middle = (np.array(low) + np.array(high)) / 2
    fits = [np.polynomial.Polynomial.fit(knots, middle[:, k], degree, domain=(-1, 1)) for k in (0, 1)]

    def form(p):
        q = p.copy()
        for k, fit in zip(other, fits):
            q[:, k] = p[:, k] - (1.0 - most) * fit(np.clip(p[:, long] / half, -1.02, 1.02))
        return q
    return form


def level(piece, most=0.0):
    """Takes the twist and the bow out of a board that lies along x: its upper side becomes flat but for the share `most`, what is broken or worn in it stays."""
    x, half = piece.spots[:, 0], piece.size()[0] / 2
    up = piece.normals[..., 2].mean(1) > 0.8
    top = np.unique(piece.corners[up])
    x_, y_, z_ = piece.spots[top].T
    a = x_ / half
    terms = np.stack([a ** k for k in range(4)] + [y_ * a ** k for k in range(3)], 1)
    share = np.ones(len(a))
    for _again in range(6):                                       # what is chipped off does not pull the plane down
        found = np.linalg.lstsq(terms * share[:, None], z_ * share, rcond=None)[0]
        rest = z_ - terms @ found
        share = np.where(rest < -0.004, 0.15, 1.0)

    def form(p):
        q, a = p.copy(), np.clip(p[:, 0] / half, -1.02, 1.02)
        q[:, 2] = p[:, 2] - (1.0 - most) * (np.stack([a ** k for k in range(4)] + [p[:, 1] * a ** k for k in range(3)], 1) @ found)
        return q
    return form


def stuff(wood, scale):
    """The material for this wood, and how many metres its photograph covers when the pier's piece is `scale` times as large as it was: two sizes for each,
    so that all pieces of one model can share a material (scan_pier_deck: about twice as large; scan_pier_deck__small: about as large as on the pier)."""
    import base
    if wood == "iron":
        return base.use("old_iron", IRON), IRON
    large = scale > 1.45
    metres = 1.5 if wood == "rope" and large else ONE[wood] * (2.15 if large else 1.2 if wood == "rope" else 1.0)      # a lay of 0.30 m for the rail's rope of 8 cm
    return base.use("pier_" + wood + ("" if large else "__small"), metres), metres


def onto(places, number=0):
    """UVs in metres for corners (m, 3, 3), laid on each face from the side it looks to; `number` picks another spot of the photograph."""
    across = np.cross(places[:, 1] - places[:, 0], places[:, 2] - places[:, 0])
    facing = np.abs(across).argmax(1)
    pick = np.array([[1, 2], [0, 2], [0, 1]])[facing]
    return np.take_along_axis(places, np.repeat(pick[:, None], places.shape[1], 1), 2) + np.array([0.11 + 0.137 * number % 0.3, 0.13 + 0.091 * number % 0.27])


def thing(collection, name, piece, wood, scale, number=0):
    """A Piece as an object: UVs in metres, the maker's shading in "keep" (base.settle puts it back)."""
    import bpy
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(piece.spots.tolist(), [], piece.corners.tolist())
    material, metres = stuff(wood, scale)
    mesh.materials.append(material)
    if wood == "iron":                                            # laid on from outside: the pier's own nails are plain gray
        uv = onto(piece.spots[piece.corners], number)
    elif wood == "rope":                                          # out of the pier's one long strip into ours, whose pieces repeat
        run, turn = piece.uv[..., 1] * 20 / LAYS, (piece.uv[..., 0] * 8192 - STRIP[0]) / (STRIP[1] - STRIP[0])
        row = np.floor(run.mean(1, keepdims=True))
        uv = np.stack([run - row, row % ROWS / (ROWS + 1) + turn * ROUND], -1) * metres
    else:
        uv = piece.uv * metres
        for faces in charts(piece):                               # the painter wants them within 10 m of 0: whole pictures to and fro change nothing
            uv[faces] -= np.round((uv[faces].reshape(-1, 2).max(0) + uv[faces].reshape(-1, 2).min(0)) / 2 / metres) * metres
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    mesh.attributes.new("keep", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", piece.normals.astype(np.float32).ravel())
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    if mesh.validate():
        print("boards: %s had bad faces" % name)
    closed(made)
    return made


def closed(item):
    """Closes what the pier left open where it could not be seen: the foot of a nail, the end of a rope that is stuck away."""
    import bmesh
    shape = bmesh.new()
    shape.from_mesh(item.data)
    rim = [e for e in shape.edges if e.is_boundary]
    if rim:
        layer, keep = shape.loops.layers.uv[0], shape.loops.layers.float_vector.get("keep")
        for face in bmesh.ops.triangulate(shape, faces=bmesh.ops.holes_fill(shape, edges=rim, sides=0)["faces"])["faces"]:
            face.normal_update()
            for loop in face.loops:
                beside = [l for l in loop.vert.link_loops if l.face is not face and l[layer].uv.length > 0]
                loop[layer].uv = beside[0][layer].uv if beside else (0.0, 0.0)
                loop[keep] = face.normal
        shape.to_mesh(item.data)
    shape.free()


def dressed(collection, name, piece, sheets):
    """A Piece whose UVs lie in one or more Sheets as an object. `sheets`: [(sheet, faces, material's ending or "")]."""
    import base
    import bpy
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(piece.spots.tolist(), [], piece.corners.tolist())
    uv, which = np.zeros_like(piece.uv), np.zeros(len(piece.corners), dtype=np.int32)
    for k, (sheet, faces, ending) in enumerate(sheets):
        mesh.materials.append(base.use(sheet.name + ending, sheet.metres))
        uv[faces], which[faces] = piece.uv[faces] * sheet.metres, k
    mesh.polygons.foreach_set("material_index", which)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    mesh.attributes.new("keep", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", piece.normals.astype(np.float32).ravel())
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    if mesh.validate():
        print("boards: %s had bad faces" % name)
    return made


def girth(piece, axis, at, wide=0.0, most=10):
    """What a band meets that is laid tightly round a piece: the corners [(a, b), ...] of the hull of its section through `at` on this axis (a and b: the two others),
    or of all sections over `wide` metres there. Never more than `most` corners."""
    other = [k for k in range(3) if k != axis]
    found = []
    for place in ([at] if not wide else np.linspace(at - wide / 2, at + wide / 2, 3)):
        for i, j in ((0, 1), (1, 2), (2, 0)):
            p, q = piece.spots[piece.corners[:, i]], piece.spots[piece.corners[:, j]]
            cross = (p[:, axis] - place) * (q[:, axis] - place) < 0
            share = ((place - p[cross, axis]) / (q[cross, axis] - p[cross, axis]))[:, None]
            found.append((p[cross] + (q[cross] - p[cross]) * share)[:, other])
    spots = sorted({(round(float(a), 5), round(float(b), 5)) for a, b in np.concatenate(found)})
    turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    hull = []
    for way in (spots, spots[::-1]):
        part = []
        for p in way:
            while len(part) > 1 and turn(part[-2], part[-1], p) <= 0:
                part.pop()
            part.append(p)
        hull += part[:-1]
    while len(hull) > most:                                       # the corner that matters least goes first
        k = min(range(len(hull)), key=lambda k: abs(turn(hull[k - 1], hull[k], hull[(k + 1) % len(hull)])))
        hull.pop(k)
    return hull


def looks(piece, faces):
    """Which way these faces look on the whole: a unit vector."""
    a = piece.spots[piece.corners[faces]]
    way = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]).sum(0)
    return way / max(np.linalg.norm(way), 1e-12)


def charts(piece):
    """The faces that hang together in the photograph: [array of face numbers]."""
    keys = np.round(np.concatenate([piece.uv, piece.spots[piece.corners][..., :0]], -1) / 1e-5).astype(np.int64).reshape(-1, 2)
    _same, of = np.unique(np.concatenate([piece.corners.reshape(-1, 1), keys], 1), axis=0, return_inverse=True)
    of = of.reshape(-1, 3)
    root = np.arange(of.max() + 1)
    while True:
        low = root[of].min(1)
        new = root.copy()
        np.minimum.at(new, of.ravel(), np.repeat(low, 3))
        new = new[new]
        if (new == root).all():
            break
        root = new
    mark = root[of[:, 0]]
    return [np.flatnonzero(mark == m) for m in np.unique(mark)]


def fewer(item, triangles, seams=True):
    """Leaves about so many triangles; the photograph stays where it lay: the lines where it is cut open are kept as they are (so it may stop a
    little earlier); with seams=False they go too: for small iron, where nobody sees it."""
    import bpy
    now = sum(len(p.vertices) - 2 for p in item.data.polygons)
    if triangles and now > triangles:
        mesh = item.data
        uv = np.empty(len(mesh.loops) * 2)
        mesh.uv_layers[0].data.foreach_get("uv", uv)
        uv, seen, seam = uv.reshape(-1, 2), {}, set()
        for face in mesh.polygons if seams else ():
            loops = list(face.loop_indices)
            for a, b in zip(loops, loops[1:] + loops[:1]):
                va, vb = mesh.loops[a].vertex_index, mesh.loops[b].vertex_index
                ends = (uv[a], uv[b]) if va < vb else (uv[b], uv[a])
                other = seen.setdefault((min(va, vb), max(va, vb)), ends)
                if other is not ends and max(np.abs(other[0] - ends[0]).max(), np.abs(other[1] - ends[1]).max()) > 1e-5:
                    seam.update((va, vb))
        group = item.vertex_groups.new(name="free")
        group.add([v.index for v in mesh.vertices if v.index not in seam], 1.0, "REPLACE")
        change = item.modifiers.new("fewer", "DECIMATE")
        change.ratio, change.use_collapse_triangulate = triangles / now, True
        change.vertex_group, change.vertex_group_factor = "free", 1000.0
        there = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(item.evaluated_get(there), preserve_all_data_layers=True, depsgraph=there)
        item.modifiers.clear()
        item.vertex_groups.clear()
        old, item.data = item.data, mesh
        bpy.data.meshes.remove(old)
        mesh.name = item.name
    return item


def loft(piece, heights, sides=12):
    """A round pole (a Piece along z) drawn anew with few triangles: rings at these heights, from foot to top, and its two ends. Every new corner lies on the old surface
    and has its place in the photograph, which is cut open along one line only; so nothing is smeared, however few they are."""
    parts = sorted(charts(piece), key=len)
    faces, ends = parts[-1], [f for f in parts[:-1] if abs(looks(piece, f)[2]) > 0.6]
    uv, spots, normals = piece.uv[faces], piece.spots[piece.corners[faces]], piece.normals[faces]
    across = 0 if np.corrcoef(uv[..., 0].ravel(), spots[..., 2].ravel())[0, 1] ** 2 < 0.5 else 1
    along = 1 - across
    a, b, c = uv[:, 0], uv[:, 1], uv[:, 2]
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    good = np.abs(size) > 1e-12

    def on(place):                                                # the old surface under a point of the photograph
        one = ((b[:, 0] - place[0]) * (c[:, 1] - place[1]) - (b[:, 1] - place[1]) * (c[:, 0] - place[0])) / np.where(good, size, 1)
        two = ((c[:, 0] - place[0]) * (a[:, 1] - place[1]) - (c[:, 1] - place[1]) * (a[:, 0] - place[0])) / np.where(good, size, 1)
        share = np.stack([one, two, 1.0 - one - two], 1)
        k = int(np.argmax(np.where(good, share.min(1), -9)))
        w = np.clip(share[k], 0, 1)
        w = w / w.sum()
        way = w @ normals[k]
        return w @ spots[k], way / np.linalg.norm(way)

    def span(axis, value):                                        # from where to where the photograph's piece reaches on this line
        p, q = np.concatenate([a, b, c]), np.concatenate([b, c, a])
        cross = (p[:, axis] - value) * (q[:, axis] - value) <= 0
        cross &= np.abs(q[:, axis] - p[:, axis]) > 1e-9
        found = p[cross, 1 - axis] + (q[cross, 1 - axis] - p[cross, 1 - axis]) * (value - p[cross, axis]) / (q[cross, axis] - p[cross, axis])
        return found.min(), found.max()

    order = np.argsort(spots[..., 2].ravel())                     # how the photograph runs along the pole: not evenly on every one
    steps = np.array_split(np.stack([spots[..., 2].ravel()[order], uv[..., along].ravel()[order]], 1), 60)
    known = np.array([np.median(s, 0) for s in steps])
    low, high = uv[..., along].min(), uv[..., along].max()
    places, ways, seen = [], [], []
    for z in heights:
        at = float(np.clip(np.interp(z, known[:, 0], known[:, 1]), low + 0.012 * (high - low), high - 0.012 * (high - low)))      # not on the rim itself: there the old ends are splintered
        from_, to = span(along, at)
        row = []
        for j in range(sides + 1):
            t = from_ + (to - from_) * (0.0005 + 0.999 * j / sides)
            place = np.zeros(2)
            place[across], place[along] = t, at
            spot, way = on(place)
            row.append((spot, way, place))
        row[0] = ((row[0][0] + row[-1][0]) / 2, row[0][1] + row[-1][1], row[0][2])      # the line where it is cut open: one corner, twice in the photograph
        row[-1] = (row[0][0], row[0][1], row[-1][2])
        places.append([r[0] for r in row[:-1]])
        ways.append([r[1] / np.linalg.norm(r[1]) for r in row])
        seen.append([r[2] for r in row])
    count = len(heights)
    new, corners, new_normals, new_uv = np.array(places).reshape(-1, 3), [], [], []
    outward = np.cross(new[1] - new[0], new[sides] - new[0]) @ (new[0] - new[:sides].mean(0)) > 0
    for n in range(count - 1):
        for j in range(sides):
            quad = [(n, j), (n, j + 1), (n + 1, j + 1), (n + 1, j)]
            quad = quad if outward else quad[::-1]
            for three in ((0, 1, 2), (0, 2, 3)):
                some = [quad[k] for k in three]
                corners.append([r * sides + i % sides for r, i in some])
                new_normals.append([ways[r][i] for r, i in some])
                new_uv.append([seen[r][i] for r, i in some])
    for ring, up in ((0, -1.0), (count - 1, 1.0)):                # the two ends, with the end grain that lay there
        cap = next((f for f in ends if looks(piece, f)[2] * up > 0), None)
        rim = [ring * sides + j for j in range(sides)]
        own = spots.reshape(-1, 3)[:3], uv.reshape(-1, 2)[:3]
        if cap is not None:
            own = piece.spots[piece.corners[cap]].reshape(-1, 3), piece.uv[cap].reshape(-1, 2)
        flat = np.linalg.lstsq(np.c_[own[0][:, :2], np.ones(len(own[0]))], own[1], rcond=None)[0]
        middle = new[rim].mean(0)
        flat_uv = lambda p: np.array([p[0], p[1], 1.0]) @ flat
        new = np.concatenate([new, middle[None]])
        for j in range(sides):
            some = [rim[j], rim[(j + 1) % sides], len(new) - 1]
            if np.cross(new[some[1]] - new[some[0]], new[some[2]] - new[some[0]])[2] * up < 0:
                some = [some[1], some[0], some[2]]
            corners.append(some)
            new_normals.append([[0.0, 0.0, up]] * 3)
            new_uv.append([flat_uv(new[k]) for k in some])
    return Piece(new, np.array(corners), np.array(new_normals), np.array(new_uv), np.array([piece.stuff[0]] * len(corners)))


# ------------------------------------------------------------------------------------------------ what a make script asks for
def board(collection, name, which=0, long=None, wide=None, thick=None, wood="deck", bow=0.3, triangles=None):
    """One of the ten boards (0 to 9), stretched to this size, its worn side up. Along x, its middle at the origin. `bow`: the share of its bow and twist that stays."""
    piece = pieces()[BOARDS[which]].copy().middle()
    was = piece.size()
    piece.bend(straight(piece, 0, 1.0 - 0.0) if bow >= 1 else level(piece, bow)).middle()
    now = piece.size()
    scale = np.array([(long or was[0] * 1.0) / now[0], (wide or was[1]) / now[1], (thick or was[2]) / now[2]])
    piece.bend(lambda p: p * scale)
    return fewer(thing(collection, name, piece, wood, float(scale[0])), triangles)


def timber(collection, name, which=0, long=None, wide=None, high=None, wood="beam", triangles=None):
    """One of the squared beams (0 to 5; 6 and 7: thin braces), stretched to this size. Along x, `wide` across y, `high` up z, its middle at the origin."""
    piece = pieces()[TIMBERS[which]].copy().middle()
    if which in (6, 7):                                           # the braces stand askew: laid along x first
        way = np.linalg.svd(piece.spots, full_matrices=False)[2]
        way[2] = np.cross(way[0], way[1])
        piece.turn(way).middle()
    piece.bend(straight(piece, 0)).middle()
    now = piece.size()
    scale = np.array([(long or now[0]) / now[0], (wide or now[1]) / now[1], (high or now[2]) / now[2]])
    piece.bend(lambda p: p * scale)
    return fewer(thing(collection, name, piece, wood, float(scale[0])), triangles)


def pole(collection, name, which=0, long=None, thick=None, wood="pole", triangles=None, bow=0.2):
    """One of the round poles (0 to 10), `thick` through its thickest place, `long`: that much of it, cut out of its middle, or all of it stretched when it is
    too short. It stands along z, its middle at the origin."""
    piece = pieces()[POLES[which]].copy().middle()
    axis = int(np.argmax(piece.size()))
    if axis != 2:
        piece.turn(np.array({0: [[0, 0, -1], [0, 1, 0], [1, 0, 0]], 1: [[1, 0, 0], [0, 0, -1], [0, 1, 0]]}[axis], dtype=float))
    piece.bend(straight(piece, 2, bow)).middle()
    now = piece.size()
    much = (thick or max(now[:2])) / max(now[:2])
    tall = max(much, (long or 0.0) / now[2])
    piece.bend(lambda p: p * np.array([much, much, tall]))
    whole = tall * now[2]
    if triangles and triangles < len(piece.corners) * min(1.0, (long or whole) / whole):      # fewer: drawn anew, see loft()
        sides = 12 if triangles > 170 else 10 if triangles > 90 else 8
        rings = max(3, int((triangles / 2 - sides) / sides) + 1)
        half = min(whole, long or whole) / 2
        heights = np.linspace(-half, half, rings)
        heights[0], heights[-1] = max(-whole / 2, -half - 0.05), min(whole / 2, half + 0.05)      # a little beyond the cut, when it is cut
        piece = loft(piece, heights, sides)
        have, wanted = piece.size()[2], long or whole
        if have < wanted * 1.01:                                   # nothing to cut off: as long as it was asked for
            piece.middle().bend(lambda p: p * np.array([1, 1, wanted / have]))
        whole = piece.size()[2]
    made = thing(collection, name, piece, wood, much)
    if long and whole > long * 1.001:
        cut(made, (0, 0, long / 2), (0, 0, 1))
        cut(made, (0, 0, -long / 2), (0, 0, -1))
    return made


def _upright(piece):
    """Stands a nail on its foot: the head up along z."""
    axis = int(np.argmin(piece.size()))
    if axis != 2:
        piece.turn(np.array({0: [[0, 0, -1], [0, 1, 0], [1, 0, 0]], 1: [[1, 0, 0], [0, 0, -1], [0, 1, 0]]}[axis], dtype=float))
    piece.middle()
    from_middle = np.linalg.norm(piece.spots[:, :2], axis=1)
    if piece.spots[from_middle > 0.9 * from_middle.max(), 2].mean() < 0:      # the widest ring is the head's rim
        piece.turn(np.diag([1.0, -1.0, -1.0]))
    return piece.middle()


def nail(collection, name, which=0, wide=0.024, triangles=None):
    """The round head of an iron nail (0 to 21), beaten in: its top up. What lies under z = 0, its neck, is meant to sit in the wood. 88 triangles, or fewer."""
    piece = _upright(pieces()[NAILS[which]].copy())
    piece.bend(lambda p: p * (wide / max(piece.size()[:2])))
    piece.spots[:, 2] += piece.size()[2] * 0.02
    return fewer(thing(collection, name, piece, "iron", 1.0, which), triangles, seams=False)


def bolt(collection, name, which=0, wide=0.05, plate=0.0, triangles=None):
    """The end of an iron bolt, `wide` across its head, its top up, z = 0 is the wood. `plate`: the side of the square iron plate it is riveted over (0: none)."""
    import bmesh
    import kit
    piece = _upright(pieces()[NAILS[which]].copy())
    much, high = wide / max(piece.size()[:2]), 0.006 if plate else 0.0
    piece.bend(lambda p: p * np.array([much, much, much * 0.9]))
    piece.spots[:, 2] += high + piece.size()[2] * 0.02
    item = fewer(thing(collection, name, piece, "iron", 1.0, which), triangles, seams=False)
    if not plate:
        return item
    half, shape = plate / 2, bmesh.new()
    rows = [[shape.verts.new((x * half * w, y * half * w, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w in ((-0.004, 1.0), (high * 0.6, 1.0), (high, 0.94))]
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            shape.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    shape.faces.new(rows[0][::-1])
    shape.faces.new(rows[-1])
    bmesh.ops.triangulate(shape, faces=shape.faces)
    return kit.join([item, iron(collection, shape, "plate", which)], name)


def iron(collection, shape, name="iron", number=0, turn=None):
    """A solid of your own (a bmesh, as tools/shape.py makes them: straps, plates, pins) in the same rusty iron. `number` picks another spot of the photograph."""
    import bmesh
    if turn is not None:
        bmesh.ops.transform(shape, matrix=turn, verts=shape.verts)
    bmesh.ops.triangulate(shape, faces=shape.faces)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    layer = shape.loops.layers.uv.get("UVMap") or shape.loops.layers.uv.new("UVMap")      # the name must be the others' or a join loses it
    for face in shape.faces:
        for loop, uv in zip(face.loops, onto(np.array([[l.vert.co for l in face.loops]], dtype=float), number)[0]):
            loop[layer].uv = uv
    return _solid(collection, shape, name, "iron", 1.0)


def _solid(collection, shape, name, wood, scale):
    """A bmesh with UVs in metres as an object; its shading is flat."""
    import bpy
    mesh = bpy.data.meshes.new(name)
    keep = shape.loops.layers.float_vector.new("keep")
    shape.normal_update()
    for face in shape.faces:
        for loop in face.loops:
            loop[keep] = face.normal
    shape.to_mesh(mesh)
    shape.free()
    mesh.materials.append(stuff(wood, scale)[0])
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    return made


def peg(collection, name, which=0, long=None, thick=0.04, wood="pole", triangles=None):
    """A round wooden end (0 to 7) as a peg or bolt of wood, along z, its middle at the origin."""
    piece = pieces()[PEGS[which]].copy().middle()
    axis = int(np.argmax(piece.size()))
    if axis != 2:
        piece.turn(np.array({0: [[0, 0, -1], [0, 1, 0], [1, 0, 0]], 1: [[1, 0, 0], [0, 0, -1], [0, 1, 0]]}[axis], dtype=float))
    now = piece.size()
    much = thick / max(now[:2])
    piece.bend(lambda p: p * np.array([much, much, (long / now[2]) if long else much]))
    return fewer(thing(collection, name, piece, wood, much), triangles, seams=False)


def lashing(collection, name, which=0, scale=1.0, triangles=None):
    """A real rope lashing of the pier (0 to 7) as it hangs there, `scale` times as large, its middle at the origin. Turn it with place()."""
    piece = pieces()[LASHINGS[which]].copy().middle()
    piece.bend(lambda p: p * scale)
    return fewer(thing(collection, name, piece, "rope", 1.0), triangles, seams=False)


def rope(collection, name, path, thick=0.031, sides=8, start=0.0, closed=False, number=0):
    """The pier's rope along a path of your own [(x, y, z), ...], points no farther apart than a bend needs (shape.smooth, shape.wind and shape.sag make such
    paths). Its strands lie in the photograph, not in the form: good for lashings and thin lines. u runs along it in metres from `start` on; `number` (0 to 3)
    takes another piece of rope, so that two do not look alike."""
    import bmesh
    from mathutils import Vector
    path = [Vector(p) for p in path]
    count, last = len(path), len(path) if closed else len(path) - 1
    _material, metres = stuff("rope", thick / 0.031)
    ways = [((path[(k + 1) % count] if closed or k + 1 < count else path[k]) - (path[k - 1] if closed or k else path[k])).normalized() for k in range(count)]
    side = ways[0].orthogonal().normalized()
    shape, rings, runs = bmesh.new(), [], [start]
    for k in range(count):                                        # the frame is carried along the path without a twist of its own
        side = (side - ways[k] * side.dot(ways[k])).normalized()
        over = ways[k].cross(side)
        rings.append([shape.verts.new(path[k] + (side * math.cos(math.tau * i / sides) + over * math.sin(math.tau * i / sides)) * thick / 2) for i in range(sides)])
        runs.append(runs[-1] + (path[(k + 1) % count] - path[k]).length)
    layer, keep = shape.loops.layers.uv.new("UVMap"), shape.loops.layers.float_vector.new("keep")
    v = lambda i: (number % ROWS / (ROWS + 1) + ROUND * i / sides) * metres
    for k in range(last):
        a, b = rings[k], rings[(k + 1) % count]
        for i in range(sides):
            j = (i + 1) % sides
            face = shape.faces.new((a[i], a[j], b[j], b[i]))
            for loop, (x, run) in zip(face.loops, ((i, runs[k]), (i + 1, runs[k]), (i + 1, runs[k + 1]), (i, runs[k + 1]))):
                loop[layer].uv = (run, v(x))
                loop[keep] = (loop.vert.co - (path[k] if loop.vert in a else path[(k + 1) % count])).normalized()
    if not closed:
        for ring, run, way in ((rings[0], runs[0], -1), (rings[-1], runs[count - 1], 1)):
            face = shape.faces.new(ring[::-1] if way < 0 else ring)
            for loop in face.loops:
                i = ring.index(loop.vert)
                loop[layer].uv = (run + 0.3 * thick * math.sin(math.tau * i / sides), v(sides * (0.5 + 0.3 * math.cos(math.tau * i / sides))))
                loop[keep] = ways[0 if way < 0 else -1] * way
    bmesh.ops.triangulate(shape, faces=shape.faces)
    import bpy
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    mesh.materials.append(stuff("rope", thick / 0.031)[0])
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    return made


def wedge(collection, stations, name="wedge", material=1, extra=()):
    """A closed solid to cut with: a long narrow body through these stations: (x, y from, y to, z from, z to), one after the other. material: the slot its cut faces get."""
    import bmesh
    import bpy
    shape, rows = bmesh.new(), []
    for x, a, b, low, high in stations:
        rows.append([shape.verts.new(p) for p in ((x, a, low), (x, b, low), (x, b, high), (x, a, high))])
    for one, two in zip(rows, rows[1:]):
        for k in range(4):
            shape.faces.new((one[k], one[(k + 1) % 4], two[(k + 1) % 4], two[k]))
    shape.faces.new(rows[0][::-1])
    shape.faces.new(rows[-1])
    bmesh.ops.triangulate(shape, faces=shape.faces)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    for face in shape.faces:
        face.material_index = material
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    for one in extra:
        mesh.materials.append(one)
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    return made


def eased(item, degrees=3.0):
    """Takes out the corners that bend a closed piece by less than so many degrees; the lines where its photograph is cut open stay. Best before anything is cut out of it.
    Gives back the surface as it was (a tree for refill)."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    shape = bmesh.new()
    shape.from_mesh(item.data)
    tree = BVHTree.FromBMesh(shape)
    bmesh.ops.dissolve_limit(shape, angle_limit=math.radians(degrees), verts=shape.verts[:], edges=shape.edges[:], delimit={"UV", "MATERIAL"})
    shape.normal_update()
    bmesh.ops.triangulate(shape, faces=[f for f in shape.faces if len(f.verts) > 3])
    shape.to_mesh(item.data)
    shape.free()
    return tree


def refill(item, chosen, points, seen, up=1, tree=None):
    """Draws a nearly level part of a surface anew, with corners where they are wanted. chosen: the numbers of its faces; points: [(x, y, how much higher than the old surface)];
    seen(x, y): the place in the photograph (metres); tree: the old surface, if it is another than the item has now. The rim stays as it is."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import delaunay_2d_cdt
    shape = bmesh.new()
    shape.from_mesh(item.data)
    shape.faces.ensure_lookup_table()
    old = [shape.faces[k] for k in chosen]
    mine, slot = set(old), old[0].material_index
    tree = tree or BVHTree.FromPolygons([v.co.copy() for v in shape.verts], [[v.index for v in f.verts] for f in old])
    rim = [e for f in old for e in f.edges if sum(o in mine for o in e.link_faces) == 1]
    corners = list({v: None for e in rim for v in e.verts})
    number = {v: k for k, v in enumerate(corners)}
    ends = np.array([(a.co.x, a.co.y, b.co.x, b.co.y) for a, b in (e.verts for e in rim)])

    def height(x, y):
        hit = tree.ray_cast(Vector((x, y, up * 0.5)), Vector((0, 0, -up)))[0]
        return None if hit is None else hit.z

    def free(x, y, room=0.012):                                   # far enough from the rim
        a, way = ends[:, :2], ends[:, 2:] - ends[:, :2]
        t = np.clip(((np.array([x, y]) - a) * way).sum(1) / np.maximum((way ** 2).sum(1), 1e-12), 0, 1)
        return np.hypot(*(a + way * t[:, None] - (x, y)).T).min() > room
    inside = [Vector((x, y, height(x, y) + up * lift)) for x, y, lift in points if height(x, y) is not None and free(x, y)]
    flat, _edges, faces, whose, _e, _f = delaunay_2d_cdt([Vector((v.co.x, v.co.y)) for v in corners] + [Vector((p.x, p.y)) for p in inside], [(number[e.verts[0]], number[e.verts[1]]) for e in rim], [], 1, 1e-7)
    bmesh.ops.delete(shape, geom=old, context="FACES")
    made, crossed = [], 0
    for spot, who in zip(flat, whose):
        if who and who[0] < len(corners):
            made.append(corners[who[0]])
        else:
            crossed += not who
            made.append(shape.verts.new(inside[who[0] - len(corners)] if who else (spot.x, spot.y, height(spot.x, spot.y) or 0.0)))
    if crossed:
        print("boards: the rim of %s crosses itself in %d places" % (item.name, crossed))
    layer, keep, new, smooth = shape.loops.layers.uv[0], shape.loops.layers.float_vector.get("keep"), [], {}
    for face in faces:
        there = shape.faces.get([made[k] for k in face])
        if there is not None:
            print("boards: a face of %s was left out, or two would lie double, near %s" % (item.name, tuple(round(c, 3) for c in made[face[0]].co)))
            continue
        one = shape.faces.new([made[k] for k in face])
        one.normal_update()
        if one.normal.z * up < 0:
            one.normal_flip()
        one.material_index = slot
        new.append(one)
    for face in new:
        for corner in face.verts:
            smooth[corner] = smooth.get(corner, Vector()) + face.normal * face.calc_area()
    for face in new:
        for loop in face.loops:
            loop[layer].uv = seen(loop.vert.co.x, loop.vert.co.y)
            loop[keep] = smooth[loop.vert].normalized()
    shape.to_mesh(item.data)
    shape.free()
    return item


def place(item, spot=(0, 0, 0), turn=(0, 0, 0)):
    """Turns a piece by degrees about x, y and z (or by a matrix), then moves it. Its own shading turns with it; the object itself stays at the origin."""
    from mathutils import Euler, Matrix
    turn = turn if isinstance(turn, Matrix) else Euler([math.radians(a) for a in turn]).to_matrix()
    move = Matrix.Translation(spot) @ turn.to_4x4()
    item.data.transform(move)
    keep = item.data.attributes.get("keep")
    if keep is not None:
        got = np.empty(len(item.data.loops) * 3, dtype=np.float32)
        keep.data.foreach_get("vector", got)
        keep.data.foreach_set("vector", (got.reshape(-1, 3) @ np.array(move.to_3x3()).T).astype(np.float32).ravel())
    return item


def skin(item):
    """The surface of a finished piece: a function (start, way) that gives (the place, which way it looks) where a straight line from `start` first meets it."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(item, bpy.context.evaluated_depsgraph_get())

    def meets(start, way):
        place_, normal, _face, _far = tree.ray_cast(Vector(start), Vector(way).normalized())
        if place_ is None:
            raise ValueError("boards: nothing of %s lies there: %s" % (item.name, tuple(start)))
        return place_, normal
    return meets


def drive(item, meets, start, way, spin=0.0, out=0.0):
    """Puts a nail, a bolt or a plate (its top up, z = 0 is the wood) flat on the surface that `meets` = skin(wood) finds from `start` on along `way`; `out`: metres off it."""
    from mathutils import Matrix
    spot, normal = meets(start, way)
    return place(item, spot + normal * out, normal.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(spin), 3, "Z"))


def cut(item, spot, way, grain=None):
    """Saws a piece off through `spot`: what lies beyond towards `way` is gone. The cut is closed and shows the end grain that lay on that end
    (or `grain`: (u, v from, u, v to) in metres of the photograph)."""
    import bmesh
    from mathutils import Vector
    way = Vector(way).normalized()
    one = way.orthogonal().normalized()
    two = way.cross(one)
    shape = bmesh.new()
    shape.from_mesh(item.data)
    layer, keep = shape.loops.layers.uv[0], shape.loops.layers.float_vector.get("keep")
    ends = [f for f in shape.faces if f.normal.dot(way) > 0.75]
    if ends and grain is None:                                    # where the end lies in the photograph: a flat map from place to picture
        far = max(f.calc_center_median().dot(way) for f in ends)
        ends = [f for f in ends if f.calc_center_median().dot(way) > far - 0.12]
        spots = np.array([(l.vert.co.dot(one), l.vert.co.dot(two), 1.0) for f in ends for l in f.loops])
        seen = np.array([tuple(l[layer].uv) for f in ends for l in f.loops])
        middle = np.median(seen, 0)
        near = np.abs(seen - middle).max(1) < 0.45
        flat = np.linalg.lstsq(spots[near], seen[near], rcond=None)[0]
    bmesh.ops.bisect_plane(shape, geom=shape.verts[:] + shape.edges[:] + shape.faces[:], dist=1e-5, plane_co=spot, plane_no=way, clear_outer=True)
    rim = [e for e in shape.edges if e.is_boundary]
    made = bmesh.ops.holes_fill(shape, edges=rim, sides=0)["faces"]
    made = bmesh.ops.triangulate(shape, faces=made)["faces"]
    if grain is not None or not ends:
        a, b, c, d = grain or (0.0, 0.0, 0.2, 0.2)
        spots = np.array([(l.vert.co.dot(one), l.vert.co.dot(two)) for f in made for l in f.loops])
        low, size = spots.min(0), np.maximum(spots.max(0) - spots.min(0), 1e-6)
        flat = np.array([[(c - a) / size[0], 0.0], [0.0, (d - b) / size[1]], [a - low[0] * (c - a) / size[0], b - low[1] * (d - b) / size[1]]])
    for face in made:
        if face.normal.dot(way) < 0:
            face.normal_flip()
        for loop in face.loops:
            loop[layer].uv = np.array((loop.vert.co.dot(one), loop.vert.co.dot(two), 1.0)) @ flat
            if keep is not None:
                loop[keep] = way
    shape.to_mesh(item.data)
    shape.free()
    return item


# ------------------------------------------------------------------------------------------------ pictures of all of them
def show():
    """work/span/boards_<what>.png: every piece there is, with its number, in clay and in its photograph."""
    import bpy
    import kit
    import shape
    from mathutils import Matrix, Vector
    folder = ROOT / "work" / "span"
    folder.mkdir(parents=True, exist_ok=True)
    for what, makers in (("boards", [lambda c, k=k: board(c, "b", k, 2.4) for k in range(len(BOARDS))]), ("timbers", [lambda c, k=k: timber(c, "t", k) for k in range(len(TIMBERS))]),
                         ("poles", [lambda c, k=k: place(pole(c, "p", k, 2.4), (0, 0, 0), (0, 90, 0)) for k in range(len(POLES))]), ("nails", [lambda c, k=k: nail(c, "n", k) for k in range(len(NAILS))]),
                         ("pegs", [lambda c, k=k: place(peg(c, "g", k, thick=0.11), (0, 0, 0), (0, 90, 0)) for k in range(len(PEGS))]), ("lashings", [lambda c, k=k: lashing(c, "l", k) for k in range(len(LASHINGS))]),
                         ("own", [lambda c: bolt(c, "bolt", 0, 0.05, 0.09), lambda c: bolt(c, "bolt", 7, 0.05), lambda c: rope(c, "rope", [(0.02 * k, 0, 0) for k in range(60)]),
                                  lambda c: rope(c, "wound", shape.wind(0.055, 0.055, 0.031, 4)), lambda c: rope(c, "thick", [(0.05 * k, 0, 0) for k in range(24)], 0.08, 12)])):
        kit._clear()
        collection = bpy.data.collections.new("all")
        bpy.context.scene.collection.children.link(collection)
        import base
        at, widest = 0.0, 0.0
        for maker in makers:
            item = maker(collection)
            base.settle(item)
            low = np.min([v.co for v in item.data.vertices], 0)
            high = np.max([v.co for v in item.data.vertices], 0)
            at -= (high[1] - low[1]) / 2
            item.data.transform(Matrix.Translation((0, at, 0)))
            at -= (high[1] - low[1]) / 2 + 0.12 * max(0.1, high[1] - low[1])
            widest = max(widest, high[0] - low[0])
            print(what, item.name, "%d triangles" % len(item.data.polygons), (high - low).round(3))
        for material in bpy.data.materials:                      # the photographs themselves
            if material.name.startswith("scan_"):
                nodes, links = material.node_tree.nodes, material.node_tree.links
                picture, uv, by = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeVectorMath")
                by.operation = "SCALE"
                by.inputs["Scale"].default_value = 1.0 / material["metres"]
                picture.image = bpy.data.images.load(str(base.photographs(material.name[5:])["colour"]))
                links.new(uv.outputs["UV"], by.inputs[0])
                links.new(by.outputs[0], picture.inputs["Vector"])
                links.new(picture.outputs["Color"], next(n for n in nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
        scene = bpy.context.scene
        camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        scene.collection.objects.link(camera)
        high = -at
        camera.data.type, camera.data.ortho_scale = "ORTHO", max(widest * 1.1, high * 1.05 * 1.0)
        camera.location = (0, at / 2 - 3.0 * 0.55, 6)
        camera.rotation_euler = (Vector((0, at / 2, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy, sun.rotation_euler = 4.0, (math.radians(50), math.radians(-25), 0)
        scene.collection.objects.link(sun)
        world = scene.world or bpy.data.worlds.new("w")
        scene.world = world
        world.color = (0.25, 0.25, 0.27)
        scene.render.engine = "BLENDER_WORKBENCH" if "--clay" in sys.argv else "CYCLES"
        if scene.render.engine == "CYCLES":
            scene.cycles.samples, scene.cycles.device = 16, "CPU"
        scene.view_settings.view_transform = "Standard"
        tall = high / max(widest, 1e-6)
        scene.camera, scene.render.resolution_x, scene.render.resolution_y = camera, int(1600 if tall < 1 else 1600 / tall * 1.1), int(1600 * tall * 1.02 if tall < 1 else 1600)
        scene.render.filepath = str(folder / ("boards_%s.png" % what))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and sys.argv[1:] == ["get"]:
    get()
elif __name__ == "__main__" and "show" in sys.argv:
    show()
