"""landing_floor.py: the paving behind the gate as one floor: flags of a real one, bedded in earth, grit and moss. make/landing.py builds it and says what it is for.

    python3 blender/make/landing.py get           its photographs (needs numpy and pillow): once

Made after a real floor: Poly Haven's "Monastery Stone Floor" by Amal Kumar (CC0), 1.8 x 1.8 m of an old yard. Its stones were traced by eye (make/landing_stones.py) and lie here
as they lie there, 1.9 times as big. Each has grown a little toward its neighbours, as a paver sets them closer, so that the joints are two or three centimetres wide and nowhere black:
they are filled to just under the edge with trodden earth and grit, from "Stony Dirt Path" by eye-candy.xyz (Poly Haven, CC0), and moss where nobody walks.
Where the floor would repeat, the stones wear the faces of others, turned round. Toward the bridge lies a row of long kerb stones.
Under the biggest flag, left of the way, is the town's nest (make/nests.py): that one is a part of its own, and wears the face of the first paving's sandstone (Red Sandstone
Pavement, Amal Kumar, CC0: work/photos/landing_slab), because the broken flag of make/nests.py is painted with that shared sheet, and the two must look the same.

Local axes: those of the landing: x the warden's right, y toward the bridge (its edge at y 2), z 0 the pier's top.
"""
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
from landing_stones import STONES

NAME, SOURCE, GRIT = "landing_slab", "monastery_stone_floor", "stony_dirt_path"
SIDE = 5.12                                                      # metres to a side of the picture; the floor's middle is its middle
BIG = 3.42                                                       # metres that the real floor's 1.8 m are here
AT, NEST = np.array((-0.93, -0.105)), np.array((0.632, 0.640))   # the middle of the nest's flag: on the floor, and in the photograph (y down)
KERB = 1.715                                                     # the kerb stones begin here
JOINT, GROW = 0.017, 0.115                                       # how wide a joint is, how far a stone may grow
TOP, FILL = (0.0066, 0.0098), 0.0014                             # how high the stones stand, and what lies between them
WAY = [(-2.2, 0.16, 0.47), (-1.1, 0.04, 0.42), (-0.2, 0.02, 0.40), (0.6, -0.06, 0.40), (1.3, -0.16, 0.40), (2.2, -0.12, 0.42)]      # the trodden way: y, its middle, half its width
OTHERS = {"nest": ("m", 200), "zb": ("n", 170), "za": ("ab", 90), "ai": ("d", 185), "l": ("ao", 100), "m": ("al", 160), "j": ("f", 180), "d": ("w", 60), "am": ("an", 120), "an": ("t", 20),
          "ao": ("l", 80), "k": ("ac", 200), "e": ("i", 90), "ah": ("af", 0), "c": ("aj", 40), "y": ("a", 0)}      # what the stones of the second round wear: whose face, turned by how much


def rough(i, j, seed):
    a = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
    return a - np.floor(a)


def noise(x, y, size, seed=0, octaves=2):
    """Clouds from 0 to 1, `size` metres wide."""
    out, whole = 0.0, 0.0
    for k in range(octaves):
        p, q, share = x / size * 2 ** k, y / size * 2 ** k, 0.6 ** k
        i, j = np.floor(p), np.floor(q)
        a, b = p - i, q - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        out = out + share * ((rough(i, j, seed) * (1 - a) + rough(i + 1, j, seed) * a) * (1 - b) + (rough(i, j + 1, seed) * (1 - a) + rough(i + 1, j + 1, seed) * a) * b)
        whole += share
    return out / whole


def step(low, high, a):
    t = np.clip((a - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def far(points, x, y):
    """Metres from an outline, less than 0 inside."""
    out, inside = np.full(x.shape, 1e9), np.zeros(x.shape, dtype=bool)
    for (x0, y0), (x1, y1) in zip(points, np.roll(points, -1, 0)):
        t = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        out = np.minimum(out, (x - x0 - t * (x1 - x0)) ** 2 + (y - y0 - t * (y1 - y0)) ** 2)
        if y0 != y1:
            inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    out = np.sqrt(out)
    return np.where(inside, -out, out)


def laid():
    """Every stone where it lies: (word, its corners on the floor, whose face it wears, turned by how many degrees)."""
    out = []
    for row in (-1, 0, 1):
        for column in (-1, 0, 1):
            for word, points in STONES.items():
                p = np.array(points, dtype=float) / 1000.0 + (column, row)
                q = np.stack([AT[0] + (p[:, 0] - NEST[0]) * BIG, AT[1] - (p[:, 1] - NEST[1]) * BIG], 1)
                low, high = q.min(0), q.max(0)
                if high[0] < -2.5 or low[0] > 2.5 or high[1] < -2.0 or low[1] > KERB - 0.03 or (np.clip(high, None, (2.5, KERB)) - np.clip(low, (-2.5, -2.0), None)).min() < 0.05:
                    continue
                second = column > 0 or row != 0 and word in OTHERS and column == 0 and row > 0
                face, turn = OTHERS.get(word, (word, 180)) if second else (word, 0)
                out.append((word if not second else word + "'", q, face, turn))
    edges = [-2.5, -1.62, -0.93, 0.21, 1.02, 1.71, 2.5]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        out.append(("kerb%d" % k, np.array([(a + 0.006, KERB + 0.004 * (k % 3)), (b - 0.006, KERB + 0.005 * ((k + 1) % 3)), (b - 0.006 + 0.008 * (k % 2), 2.012), (a + 0.006 + 0.008 * ((k + 1) % 2), 2.012)]), ("m", "d", "nest", "ao", "n", "f")[k], (0, 180, 90, 0, 90, 180)[k]))
    return out


def cells(x, y):
    """For places on the floor: how far inside its stone each lies (0 at the edge, less in the joint), and which stone it is (its number in laid())."""
    crooked = 0.0065 * (noise(x, y, 0.055, 3) - 0.5) + 0.010 * (noise(x, y, 0.16, 4) - 0.5)
    one, two, which, grow = np.full(x.shape, 9.0), np.full(x.shape, 9.0), np.zeros(x.shape, dtype=np.int16), np.full(x.shape, GROW)
    for k, (word, p, _face, _turn) in enumerate(laid()):
        low, high = p.min(0) - 0.4, p.max(0) + 0.4
        rows, columns = np.flatnonzero((y[:, 0] > low[1]) & (y[:, 0] < high[1])), np.flatnonzero((x[0] > low[0]) & (x[0] < high[0]))
        if not len(rows) or not len(columns):
            continue
        part = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
        d = far(p, x[part], y[part]) + crooked[part] * (0.35 if word.startswith("kerb") else 1.0) + 0.0011 * ((k * 7) % 5 - 2)
        if not word.startswith("kerb"):                          # the kerb was laid first, the others were cut to it
            d = np.maximum(d, y[part] - KERB + 0.35 * crooked[part])
        nearer = d < one[part]
        two[part] = np.where(nearer, one[part], np.minimum(two[part], d))
        one[part] = np.where(nearer, d, one[part])
        which[part] = np.where(nearer, k, which[part])
        small = 0.30 * math.sqrt(np.prod(np.ptp(p, axis=0)))
        grow[part] = np.where(nearer, min(GROW, small), grow[part])
    wide = JOINT * (0.70 + 0.75 * noise(x, y, 0.5, 9))
    f = np.minimum(grow - one, 0.5 * (two - one - wide))
    side = np.minimum(np.minimum(2.5 - np.abs(x), y + 2.0) - 0.004 - 0.4 * np.abs(crooked), 9.0)
    return np.minimum(f, side), which


def between(y, k):
    return np.interp(y, [w[0] for w in WAY], [w[k] for w in WAY])


def trodden(x, y):
    """1 where all walk, 0 where nobody does."""
    return step(1.25, 0.45, np.abs(x - between(y, 1)) / between(y, 2) + 0.35 * (noise(x, y, 0.45, 21) - 0.5))


def sandstone(p):
    """Where the nest's flag is cut from the first paving's photograph (SHEET metres to a side), for places on the floor."""
    return np.array((0.256, 0.689)) * SHEET + (np.asarray(p, dtype=float) - AT) / 1.38


SHEET = 3.612


def height(number):
    """How high a stone stands, and how it leans: (height, to the right, toward the bridge)."""
    some = lambda k: float(rough(np.float64(number), np.float64(k), 5))
    return TOP[0] + (TOP[1] - TOP[0]) * some(1), 0.004 * (some(2) - 0.5), 0.004 * (some(3) - 0.5)


def surface(x, y, f, which):
    """The floor's height at places where cells() has been asked."""
    out = np.zeros(np.shape(x))
    stones = laid()
    for k in np.unique(which):
        on = which == k
        high, right, up = height(int(k))
        middle = np.clip(stones[k][1].mean(0), (-2.4, -1.9), (2.4, 1.9))
        out[on] = high + right * (x[on] - middle[0]) + up * (y[on] - middle[1])
    out = np.clip(out - 0.0022 * trodden(x, y), 0.0042, 0.0104)
    return FILL + (out - FILL) * step(-0.001, 0.015, f)


# ------------------------------------------------------------------------------------------------ its photographs (plain Python, outside Blender)
def get():
    """Downloads the two real floors and writes work/bases/landing_floor/: colour, normal, arm."""
    import urllib.request
    from PIL import Image
    from surface import display, linear
    Image.MAX_IMAGE_PIXELS = None
    folder, size = ROOT / "work" / "bases" / NAME, 2624                      # 512 texels to a metre, and a little over
    (folder / "fine").mkdir(parents=True, exist_ok=True)
    (folder / "textures").mkdir(exist_ok=True)

    def photo(name, part, wide):
        file = folder / "fine" / ("%s_%s_4k.jpg" % (name, part))
        if not file.exists():
            asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Textures/jpg/4k/%s/%s" % (name, file.name), headers={"User-Agent": "model-reference-fetcher/1.0"})
            file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())
        return np.asarray(Image.open(file).convert("RGB").resize((wide, wide), Image.BOX), dtype=np.float32) / 255.0

    def pick(picture, u, v):
        """The photograph at u, v (shares, v down); it repeats."""
        h, w = picture.shape[:2]
        a, b = (u % 1.0) * w - 0.5, (v % 1.0) * h - 0.5
        i, j = np.floor(b).astype(int), np.floor(a).astype(int)
        s, t = (a - j)[..., None].astype(np.float32), (b - i)[..., None].astype(np.float32)
        return (picture[i % h, j % w] * (1 - s) + picture[i % h, (j + 1) % w] * s) * (1 - t) + (picture[(i + 1) % h, j % w] * (1 - s) + picture[(i + 1) % h, (j + 1) % w] * s) * t
    spots = ((np.arange(size) + 0.5) / size - 0.5) * SIDE
    x, y = np.meshgrid(spots, spots[::-1])                       # row 0 lies toward the bridge
    f, which = cells(x, -(-y))
    stones, metre = laid(), SIDE / size
    colour, bent, dull = linear(photo(SOURCE, "diff", 2048)).astype(np.float32), photo(SOURCE, "nor_gl", 2048) * 2.0 - 1.0, photo(SOURCE, "rough", 2048)[..., :1]
    slope = np.concatenate([-bent[..., :1], -bent[..., 1:2]], -1) / np.maximum(bent[..., 2:3], 0.3)
    made, lean, high = np.zeros((size, size, 3), np.float32), np.zeros((size, size, 2), np.float32), np.full((size, size), 0.8, np.float32)
    sheet = [np.asarray(Image.open(ROOT / "work" / "photos" / NAME / (n + ".jpg")).convert("RGB"), dtype=np.float32) / 255.0 for n in ("colour", "normal")]
    red, bent = linear(sheet[0]).astype(np.float32), sheet[1] * 2.0 - 1.0
    red_slope = np.concatenate([-bent[..., :1], -bent[..., 1:2]], -1) / np.maximum(bent[..., 2:3], 0.3)
    turns = np.linspace(-math.pi, math.pi, 73)[:-1]
    for k, (word, p, face, turn) in enumerate(stones):
        on = (which == k) & (f > -0.004)
        if on.sum() < 50:
            continue
        rows, columns = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
        part = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
        on = on[part]
        q = np.array(STONES[face], dtype=float) / 1000.0
        q = np.stack([q[:, 0], -q[:, 1]], 1) * BIG               # the face it wears, in metres, y up
        core, middle = q.mean(0), p.mean(0)
        a, b = x[part][on] - middle[0], y[part][on] - middle[1]
        way, long = np.arctan2(b, a), np.hypot(a, b)

        def reach(corners, centre, angles):
            """How far it is from the centre to an outline, that way."""
            best = np.full(len(angles), 0.02)
            for one, two in zip(corners - centre, np.roll(corners, -1, 0) - centre):
                side = two - one
                under = np.cos(angles) * side[1] - np.sin(angles) * side[0]
                under = np.where(np.abs(under) < 1e-9, 1e-9, under)
                r, t = (one[0] * side[1] - one[1] * side[0]) / under, (one[0] * np.sin(angles) - one[1] * np.cos(angles)) / under
                best = np.where((r > 0) & (t >= -1e-6) & (t <= 1 + 1e-6), np.maximum(best, r), best)
            return best
        old = reach(p, middle, turns)
        bins = np.clip(((way + math.pi) / math.tau * 72).round().astype(int) % 72, 0, 71)
        new = old.copy()
        np.maximum.at(new, bins, np.minimum(long, old[bins] + GROW * 1.4))
        new = np.maximum(new, 0.5 * (np.roll(new, 1) + np.roll(new, -1)))
        whose = reach(q, core, turns + math.radians(turn))
        for _k in range(2):
            whose, new = (np.roll(whose, 1) + 2 * whose + np.roll(whose, -1)) / 4, np.maximum(new, (np.roll(new, 1) + 2 * new + np.roll(new, -1)) / 4)
        around = lambda row: np.interp(way, np.append(turns, math.pi), np.append(row, row[0]))
        r = np.clip(long / around(new), 0, 1.0) * around(whose) * 0.972
        if word.startswith("kerb"):                              # cut out of the middle of a big one, as large as it is there
            r = long
        u, v = core[0] + r * np.cos(way + math.radians(turn)), core[1] + r * np.sin(way + math.radians(turn))
        seen, tilt = pick(colour, u / BIG, -v / BIG), pick(slope, u / BIG, -v / BIG)
        if word == "nest":
            place = sandstone(np.stack([x[part][on], y[part][on]], 1)) / SHEET
            seen, tilt = pick(red, place[:, 0], 1 - place[:, 1]), pick(red_slope, place[:, 0], 1 - place[:, 1])
        inside = f[part][on] > 0.02
        light = seen.mean(-1)
        mean = light[inside].mean() if inside.any() else light.mean()
        some = float(rough(np.float64(k), np.float64(9), 2))
        tone = np.clip(light / mean, 0.25, 2.2) ** 1.25 * (0.86 + 0.30 * some) * (mean / 0.075) ** 0.22           # nearer to each other than they are, each with its own grain
        hue = seen / np.maximum(light, 1e-4)[:, None]
        hue = 0.34 * hue + 0.66 * np.float32([1.07, 1.0, 0.90])
        made[part][on] = tone[:, None] * hue if word != "nest" else seen / 0.165
        c, s = math.cos(math.radians(-turn)), math.sin(math.radians(-turn))
        lean[part][on] = np.stack([tilt[:, 0] * c - tilt[:, 1] * s, tilt[:, 0] * s + tilt[:, 1] * c], 1)
        high[part][on] = pick(dull, u / BIG, -v / BIG)[:, 0]
    walked = trodden(x, y).astype(np.float32)
    # what lies in the joints
    grit, grit_bent = linear(photo(GRIT, "diff", 2048)).astype(np.float32), photo(GRIT, "nor_gl", 2048) * 2.0 - 1.0
    u, v = x / 1.55 + 0.31, -y / 1.55 + 0.17
    earth, earth_bent = pick(grit, u, v), pick(grit_bent, u, v)
    light = earth.mean(-1, keepdims=True)
    earth = np.clip(light / light.mean(), 0.2, 3.0) ** 0.75 * (0.4 * earth / np.maximum(light, 1e-4) + 0.6 * np.float32([1.12, 1.0, 0.80])) * 0.74
    moss = (step(0.50, 0.64, noise(x, y, 0.42, 31) + 0.18 * (noise(x, y, 0.045, 32) - 0.5)) * (1.0 - 0.9 * walked)).astype(np.float32)[..., None]
    tuft = (0.45 + 0.85 * noise(x, y, 0.011, 33, 3)).astype(np.float32)[..., None]
    earth = earth * (1 - moss) + tuft * np.float32([0.74, 0.72, 0.34]) * 0.80 * moss
    share = step(-0.0035, 0.0015, f + 0.004 * (noise(x, y, 0.012, 41) - 0.5)).astype(np.float32)[..., None]            # 1 on a stone; the earth's edge is ragged
    share = share * (made.sum(-1, keepdims=True) > 0)
    crept = (moss[..., 0] * step(0.030, 0.0, f + 0.022 * noise(x, y, 0.03, 34)) * 0.75).astype(np.float32)[..., None]                   # moss creeps over the edges
    dirty = (step(0.055, 0.0, f + 0.03 * (noise(x, y, 0.07, 35) - 0.5)) * (1.0 - 0.45 * walked)).astype(np.float32)[..., None]           # earth is trodden on to the rims
    stone = made * (1.0 + 0.20 * walked[..., None]) * (1.0 - 0.26 * dirty) * (0.88 + 0.24 * noise(x, y, 0.9, 36).astype(np.float32)[..., None])
    stone = stone * (1 - crept) + tuft * np.float32([0.76, 0.74, 0.38]) * 0.85 * crept
    whole = stone * share + earth * (1 - share)
    # the drawn line: on the side of a stone that turns from the bridge's light it is broad, on the other a hair; it thins out and stops
    down, right = np.gradient(f, metre)
    turned = np.clip(0.55 + 0.45 * (-0.75 * down + 0.45 * right) / np.maximum(np.hypot(down, right), 1e-3), 0, 1)
    pen = (0.0002 + 0.0030 * turned) * np.clip(1.9 * noise(x, y, 0.20, 51) - 0.35, 0.0, 1.2)
    line = step(1.0, 0.0, (np.abs(f + 0.0012) - pen) / (1.1 * metre)) * step(0.0005, 0.0013, pen)
    whole = whole * (1.0 - 0.74 * line.astype(np.float32)[..., None])
    level = whole[(f > 0.01)].mean()
    whole = np.clip(whole / level * linear(np.float32([0x7a, 0x74, 0x69]) / 255.0).mean(), 0.004, 0.62)
    # how it bends: the photograph's own relief a little deeper than it is, a rounded rim, hollows trodden in the way
    lump = 0.0055 * step(-0.004, 0.012, f) + 0.0040 * (noise(x, y, 0.34, 61) - 0.5) + 0.0011 * (noise(x, y, 0.05, 62) - 0.5)
    down, right = np.gradient(lump, metre)
    a = lean[..., 0] * 1.45 * (1 - 0.35 * walked) * share[..., 0] + 1.1 * (1 - share[..., 0]) * -earth_bent[..., 0] / np.maximum(earth_bent[..., 2], 0.3) + right
    b = lean[..., 1] * 1.45 * (1 - 0.35 * walked) * share[..., 0] + 1.1 * (1 - share[..., 0]) * -earth_bent[..., 1] / np.maximum(earth_bent[..., 2], 0.3) - down
    a, b = np.clip(a, -1.1, 1.1), np.clip(b, -1.1, 1.1)
    long = np.sqrt(a * a + b * b + 1.0)
    normal = np.stack([-a / long, -b / long, 1.0 / long], -1) * 0.5 + 0.5
    dullness = np.where(share[..., 0] > 0.5, np.clip(high * (1.0 - 0.16 * walked), 0.45, 1.0), 0.97)
    arm = np.stack([np.ones_like(dullness), dullness, np.zeros_like(dullness)], -1)
    for name, picture in (("colour", display(whole)), ("normal", normal), ("arm", arm)):
        new = folder / "textures" / ("_new_%s.png" % name)       # in one step: another job may be reading it
        Image.fromarray(np.clip(picture * 255.0 + 0.5, 0, 255).astype(np.uint8)).save(new)
        new.replace(folder / "textures" / (name + ".png"))
    new = folder / "_new_photographs.json"
    new.write_text(json.dumps({NAME: {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
    new.replace(folder / "photographs.json")
    print("landing: work/bases/%s, %d texels to a side, %d stones; joints %.0f %% of the floor; stone %s, joint %s" % (NAME, size, len(stones), 100 * (f[np.abs(y) < 2][:] < 0).mean(),
          display(whole[f > 0.01].mean(0)).round(2), display(whole[(f < -0.004) & (np.abs(y) < 1.9) & (np.abs(x) < 2.4)].mean(0)).round(2)))


# ------------------------------------------------------------------------------------------------ the form
STEP = 0.005
_KEPT = {}


def field():
    """cells() on a fine grid over the floor: (xs, ys, how far inside, which stone)."""
    if not _KEPT:
        xs, ys = np.arange(-2.5, 2.5 + STEP / 2, STEP), np.arange(-2.0, 2.0 + STEP / 2, STEP)
        x, y = np.meshgrid(xs, ys)
        _KEPT["it"] = (xs, ys, *cells(x, y))
    return _KEPT["it"]


def ring(number, level, off):
    """The outline of a stone where it lies `level` inside its edge, against the clock, with as few corners as `off` metres allow."""
    from look_wedge import fewer, loops
    xs, ys, f, which = field()
    on = which == number
    rows = loops(np.where(on, f - level, np.minimum(-1e-4, -np.abs(f - level))), xs, ys)
    if not rows:
        return None
    row = max(rows, key=len)
    size = np.ptp(row, axis=0)
    if len(row) < 16 or size.min() < 0.03:
        return None
    row = fewer(row, off)
    area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(row, np.roll(row, -1, 0)))
    return row if area > 0 else row[::-1]


def flag():
    """The nest's flag: its outline on the floor, against the clock."""
    number = next(k for k, s in enumerate(laid()) if s[0] == "nest")
    return ring(number, -0.002, 0.006)


def uv(p):
    return (p[0] + SIDE / 2, p[1] + SIDE / 2)


def skirt(made, layer, row, low, outward):
    """Sides down from a closed row of corners; they show the stone that lies just behind the edge."""
    under = [made.verts.new((v.co.x, v.co.y, low)) for v in row]
    middle = sum((v.co for v in row), row[0].co * 0) / len(row)
    for k in range(len(row)):
        a, b, c, d = row[k - 1], row[k], under[k], under[k - 1]
        face = made.faces.new((b, a, d, c))
        for loop in face.loops:
            p = loop.vert.co
            deep = (0.004 if loop.vert in (a, b) else 0.045) * (1 if outward else -1)
            way = (middle - p).to_2d()
            way.normalize()
            loop[layer].uv = uv((p.x + way.x * deep, p.y + way.y * deep))


def form(home, words, name, border, hole=None):
    """The floor (or the one flag) as one skin: earth, and the stones standing out of it."""
    import base
    import bmesh
    import bpy
    import kit
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    xs, ys, f, which = field()
    points, heights, edges = [], [], []

    def add(row, level):
        first = len(points)
        points.extend(Vector(p) for p in row)
        heights.extend(level)
        edges.extend((first + k, first + (k + 1) % len(row)) for k in range(len(row)))
    add(border, [FILL] * len(border))
    if hole is not None:
        add(hole, [FILL] * len(hole))
    top = lambda p, k: surface(np.array([p[0]]), np.array([p[1]]), np.array([1.0]), np.array([k]))[0]
    chance = np.random.default_rng(4)
    for k, (word, *_rest) in enumerate(laid()):
        if (word == "nest") != (words == "nest"):
            continue
        low, high = (None if word == "nest" else ring(k, 0.0005, 0.0060)), ring(k, 0.0105, 0.0058)
        if low is not None:
            add(low, [FILL + 0.0003] * len(low))
        if high is not None:
            add(high, [top(p, k) - 0.0009 for p in high])
    for x in np.arange(-2.3, 2.4, 0.31):
        for y in np.arange(-1.85, 1.9, 0.31):
            p = np.array((x, y)) + chance.uniform(-0.05, 0.05, 2)
            i, j = int(round((p[1] - ys[0]) / STEP)), int(round((p[0] - xs[0]) / STEP))
            if f[i, j] > 0.07 and (laid_word(which[i, j]) == "nest") == (words == "nest"):
                points.append(Vector(p))
                heights.append(top(p, which[i, j]))
    flat, _e, faces, came, _oe, mine = delaunay_2d_cdt(points, edges, [], 1, 1e-6)
    from look_wedge import outline
    inside = lambda row, p: outline([tuple(q) for q in row], np.array([p[0]]), np.array([p[1]]))[0] > 0
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    verts = []
    for p, of in zip(flat, came):
        i, j = min(len(ys) - 1, max(0, int(round((p[1] - ys[0]) / STEP)))), min(len(xs) - 1, max(0, int(round((p[0] - xs[0]) / STEP))))
        verts.append(made.verts.new((p[0], p[1], max(heights[q] for q in of) if of else float(surface(np.array([p[0]]), np.array([p[1]]), f[i:i + 1, j], which[i:i + 1, j])[0]))))
    for t in faces:
        middle = np.mean([flat[q] for q in t], 0)
        if not inside(border, middle) or hole is not None and inside(hole, middle):
            continue
        for loop in made.faces.new([verts[q] for q in t]).loops:
            loop[layer].uv = uv(loop.vert.co)
    for v in [v for v in verts if not v.link_faces]:
        made.verts.remove(v)
    made.verts.ensure_lookup_table()
    made.normal_update()
    for face in made.faces:
        if face.normal.z < 0:
            face.normal_flip()
    # its sides
    follow = {}
    for e in made.edges:
        if len(e.link_loops) == 1:
            loop = e.link_loops[0]
            follow[loop.vert] = loop.link_loop_next.vert
    while follow:
        first = here = next(iter(follow))
        row = []
        while here in follow:
            row.append(here)
            here = follow.pop(here)
        area = sum(a.co.x * b.co.y - a.co.y * b.co.x for a, b in zip(row, row[1:] + row[:1]))
        if area > 0:
            skirt(made, layer, row, -0.0415 if words != "nest" else -0.0396, True)
        else:                                                     # the hole: its sides look into it
            skirt(made, layer, row, -0.0405, False)
    bmesh.ops.triangulate(made, faces=made.faces)
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(base.use(NAME, SIDE))
    item = bpy.data.objects.new(name, mesh)
    home.objects.link(item)
    kit.crisp(item, 50.0)
    return item


def laid_word(number):
    if "words" not in _KEPT:
        field()
        _KEPT["words"] = [s[0] for s in laid()]
    return _KEPT["words"][number]


def build(name):
    """The model "landing": the floor, and by itself the flag that lies over the nest (part "nest_stone")."""
    import kit
    home = kit.start(name, reference=False)
    around = flag()
    middle = np.array(AT)
    away = lambda much: np.array([p + (p - middle) / np.hypot(*(p - middle)) * much for p in around])
    edge = []
    for a, b in zip([(-2.5, -2.0), (2.5, -2.0), (2.5, 2.0), (-2.5, 2.0)], [(2.5, -2.0), (2.5, 2.0), (-2.5, 2.0), (-2.5, -2.0)]):
        edge += [(a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12) for k in range(12)]
    floor = form(home, "floor", name, np.array(edge), away(0.003))
    one = form(home, "nest", "nest_stone", around)
    count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("landing: floor %d triangles, the nest's flag %d; the flag from %s to %s" % (count(floor), count(one), around.min(0).round(3), around.max(0).round(3)))
    return floor


if __name__ == "__main__" and sys.argv[1:] == ["get"]:
    get()
