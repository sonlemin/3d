"""landing: the paving behind the gate, the one safe place.

    python3 blender/make/landing.py get                                    its photographs (needs numpy and pillow): once
    blender --background --factory-startup --python-exit-code 1 --python blender/make/landing.py -- landing

Made after a real floor: Poly Haven's "Red Sandstone Pavement" by Amal Kumar (CC0), 2.15 x 2.15 m of an old street in five courses. Its eleven slabs were traced
stone by stone, from the colour and the measured height (make/landing_slab_stones.png says which spot of the photograph is which slab), and are laid anew here, 1.68 times
as big, in seven courses that run from the bridge to the gate. Across the way they looked like more planks of the bridge. The course of the biggest stones is the
one the feet go on. Some lie turned half round, as a paver turns a stone until it fits; at the ends they are cut. Each keeps its own layers; its colour is grayer
than in the photograph, or it would pass for wood by lamplight, and a little darker than the first paving: the lamp and the town's windows stay brighter.

What it does in the game: the warden sets out from here and comes back here, by the gate's lamp. What feet did to it is in the form, 1 cm high in all. A trodden
way winds from the gate to the bridge, 6 mm deep; where everyone steps off onto the first plank the edge is trodden round. What nobody treads on still stands
high. One slab has cracked; three have settled.

It lies on the pier's top, which must be between -1 mm and 0: then every surface lies above it, and only in the joints the dark stone shows as a line.
(The gray pier ends at 0, town_pier's bed at -0.5 mm.)
"""
import json
import math
import pathlib
import random
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
PHOTO, SIDE, BIG = "red_sandstone_pavement", 2.15, 1.68          # the real floor, its metres to a side, how much bigger it lies here
WIDE, NAME = SIDE * BIG, "landing_slab"
SEED = 4
# The outlines in shares of the photograph, x to the right, y up; it repeats, so a slab may run on beyond 1.
STONES = {
    "a1": [(1.0791, 0.8332), (1.1084, 0.8277), (1.1396, 0.8308), (1.1644, 0.8525), (1.1610, 0.8818), (1.1615, 0.9502), (1.1494, 0.9876), (1.1162, 0.9956), (1.0518, 0.9928), (0.7510, 0.9886), (0.7207, 0.9955), (0.6709, 0.9956), (0.5791, 0.9896), (0.5661, 0.8623), (0.5732, 0.8330), (0.7617, 0.8267), (0.8096, 0.8331), (0.8770, 0.8270), (1.0205, 0.8270)],
    "a2": [(0.4229, 0.8392), (0.4502, 0.8325), (0.5195, 0.8326), (0.5529, 0.8471), (0.5579, 0.9014), (0.5462, 0.9258), (0.5591, 0.9531), (0.5492, 0.9934), (0.1865, 0.9942), (0.1783, 0.9619), (0.1855, 0.8396), (0.2891, 0.8280)],
    "b1": [(0.8320, 0.5625), (0.8367, 0.6689), (0.8480, 0.7148), (0.8463, 0.7490), (0.8221, 0.7949), (0.7588, 0.8100), (0.6514, 0.8100), (0.6230, 0.7973), (0.5908, 0.8050), (0.5645, 0.7902), (0.5137, 0.8100), (0.4175, 0.8063), (0.4000, 0.7744), (0.4000, 0.6680), (0.4170, 0.5869), (0.4463, 0.5588), (0.5479, 0.5602), (0.6079, 0.5606), (0.6533, 0.5553), (0.6797, 0.5632), (0.7061, 0.5552), (0.7637, 0.5602), (0.8037, 0.5556)],
    "b2": [(1.0693, 0.5608), (1.1738, 0.5581), (1.3174, 0.5644), (1.3673, 0.5723), (1.3769, 0.5977), (1.3774, 0.6582), (1.3672, 0.7921), (1.3232, 0.8063), (1.2910, 0.7929), (1.2529, 0.7880), (1.2178, 0.7922), (1.1953, 0.8053), (1.1680, 0.7966), (1.0547, 0.8100), (0.8728, 0.7930), (0.8698, 0.7559), (0.8825, 0.7305), (0.8687, 0.6289), (0.8799, 0.5589), (1.0420, 0.5556)],
    "c1": [(0.5547, 0.3991), (0.5947, 0.3869), (0.6264, 0.4102), (0.6262, 0.5260), (0.5625, 0.5395), (0.5312, 0.5324), (0.4764, 0.5364), (0.4597, 0.4131), (0.5000, 0.3828)],
    "c2": [(1.4395, 0.3911), (1.4411, 0.5151), (1.2822, 0.5395), (1.2383, 0.5237), (1.1675, 0.5365), (1.1299, 0.5189), (1.0791, 0.5395), (0.7949, 0.5334), (0.7598, 0.5185), (0.7266, 0.5305), (0.6895, 0.5306), (0.6507, 0.5024), (0.6439, 0.4111), (0.6826, 0.3904), (0.7373, 0.3886), (0.7734, 0.3934), (0.8047, 0.3849), (0.8389, 0.3958), (0.8945, 0.3844), (1.0137, 0.3843), (1.0654, 0.3956), (1.1035, 0.3846), (1.1885, 0.3898), (1.2285, 0.3843), (1.3945, 0.3847)],
    "d1": [(0.7150, 0.2686), (0.7086, 0.3538), (0.5693, 0.3677), (0.5430, 0.3612), (0.5156, 0.3677), (0.4902, 0.3621), (0.4531, 0.3676), (0.4238, 0.3560), (0.3840, 0.3537), (0.3677, 0.3145), (0.3659, 0.2474), (0.7039, 0.2295)],
    "d2": [(0.9614, 0.2281), (0.9735, 0.2773), (0.9658, 0.3519), (0.9404, 0.3625), (0.8984, 0.3507), (0.8652, 0.3647), (0.7340, 0.3604), (0.7244, 0.3066), (0.7252, 0.2529), (0.7378, 0.2282), (0.8506, 0.2245)],
    "d3": [(1.1787, 0.2290), (1.2607, 0.2251), (1.2988, 0.2348), (1.3389, 0.2333), (1.3506, 0.2822), (1.3365, 0.3640), (1.0371, 0.3672), (0.9908, 0.3486), (0.9829, 0.2705), (0.9893, 0.2310), (1.0195, 0.2223), (1.1250, 0.2226)],
    "e1": [(0.6128, 0.2027), (0.4062, 0.2124), (0.3716, 0.2095), (0.2089, 0.2078), (0.1958, 0.0332), (0.2168, 0.0099), (0.6100, 0.0143)],
    "e2": [(1.1574, 0.0283), (1.1581, 0.0684), (1.1780, 0.1162), (1.1658, 0.1990), (1.1357, 0.2124), (0.8140, 0.2100), (0.6379, 0.2073), (0.6300, 0.0625), (0.6390, 0.0143), (1.1289, 0.0077)],
}
# Course by course from the left to the right, each from the bridge to the gate; "-": turned half round. Then the y where the first stone begins (the bridge's end is 2).
COURSES = [(("e2", "e1", "e2-"), 2.35), (("d3", "d1", "d2", "d3-"), 2.15), (("a1", "a2", "a1-"), 2.75), (("b1", "b2-", "b1-"), 2.02),
           (("c2", "c1", "c2-"), 3.00), (("e1-", "e2-", "e1"), 2.10), (("b2", "b1-", "b2-"), 2.70)]
GAP, FAR = 0.005, -2.508                                         # between two slabs where they come nearest; where the first course begins
HIGH, TROD = (0.0084, 0.0098), 0.0034                            # the surface, where nobody treads and where all do
BED, FOOT = -0.0036, -0.0046                                     # what lies in the joints, and how deep a slab's broken edge goes
SETTLED = {2: 0.0056, 4: 0.0062, 18: 0.0052}                     # by their number, course after course: the height of their surface
CRACK = (8, 0.40, [(0.03, 0.34), (-0.035, 0.63)], 0.55)          # which slab, where it starts on one long side, two turns, where it ends on the other, in shares of the slab
# The trodden way from the gate to the bridge: y, the x of its middle, half its width.
WAY = [(-2.2, 0.16, 0.47), (-1.1, 0.02, 0.42), (-0.2, -0.13, 0.40), (0.6, -0.16, 0.37), (1.3, -0.27, 0.35), (2.2, -0.16, 0.33)]


# ------------------------------------------------------------------------------------------------ its photographs (plain Python, outside Blender)
def get():
    """Downloads the real floor and writes work/bases/landing_slab/: colour, normal, arm. The mortar between the slabs is covered with what lies beside it.
    The same as work/photos/landing_slab/, for the sheet of the path behind the gate (tools/sheet.py stone_path, make/cliffs_real.py)."""
    import urllib.request
    from PIL import Image
    from surface import display, linear
    folder, size = ROOT / "work" / "bases" / NAME, 2048
    (folder / "fine").mkdir(parents=True, exist_ok=True)
    (folder / "textures").mkdir(exist_ok=True)
    seen = {}
    for part in ("diff", "nor_gl", "arm"):
        file = folder / "fine" / ("%s_%s_4k.jpg" % (PHOTO, part))
        if not file.exists():
            asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Textures/jpg/4k/%s/%s" % (PHOTO, file.name), headers={"User-Agent": "model-reference-fetcher/1.0"})
            file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())
        seen[part] = np.asarray(Image.open(file).convert("RGB").resize((size, size), Image.BOX), dtype=np.float32)
    which = np.asarray(Image.open(ROOT / "make" / "landing_slab_stones.png")).astype(np.int16)
    n = which.shape[0]
    # Every spot of the mortar learns the nearest spot of a slab, step by step, and takes what lies just as far on the other side of that edge.
    inside = which > 0
    for _k in range(3):                                          # the rim itself is still half mortar
        inside = inside & np.roll(inside, 1, 0) & np.roll(inside, -1, 0) & np.roll(inside, 1, 1) & np.roll(inside, -1, 1)
    y, x = np.mgrid[0:n, 0:n]
    from_y, from_x, near = np.where(inside, 0, 9999).astype(np.int32), np.where(inside, 0, 9999).astype(np.int32), np.where(inside, 0.0, 1e9)
    for _k in range(44):
        for step, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            a, b = np.roll(from_y, step, axis) - (step if axis == 0 else 0), np.roll(from_x, step, axis) - (step if axis == 1 else 0)
            far = np.where(np.roll(near, step, axis) < 1e8, a.astype(np.float64) ** 2 + b.astype(np.float64) ** 2, 1e9)
            closer = far < near
            from_y, from_x, near = np.where(closer, a, from_y), np.where(closer, b, from_x), np.where(closer, far, near)
    known = near < 1e8
    more = size // n
    grown = lambda a: np.repeat(np.repeat(a, more, 0), more, 1)
    yy, xx = np.mgrid[0:size, 0:size]
    there = grown(known & ~inside)
    yy = np.where(there, yy + 2 * more * grown(from_y), yy) % size
    xx = np.where(there, xx + 2 * more * grown(from_x), xx) % size
    colour = linear(seen["diff"][yy, xx] / 255.0).astype(np.float32)
    owner = grown(which)
    owner = owner[yy, xx]
    light, rest = colour.mean(-1), owner > 0
    whole, hue_whole = light[rest].mean(), colour[rest].mean(0)
    made = colour.copy()
    for k in range(1, which.max() + 1):                          # each slab nearer to the others in brightness, its own grain clearer
        own = owner == k
        mean = light[own].mean()
        tone = np.minimum(light[own] / mean, 1.45) ** 1.35 * (mean / whole) ** 0.80
        hue = colour[own] / np.maximum(light[own], 1e-4)[:, None]
        hue = 0.22 * hue + 0.18 * hue_whole / hue_whole.mean() + 0.60
        made[own] = tone[:, None] * hue
    made[~rest] = 0.35
    made = np.clip(made / made[rest].mean() * linear(np.float32([0x75, 0x70, 0x66]) / 255.0), 0.0, 0.85)
    arm = seen["arm"][yy, xx]
    arm[..., 2] = 0
    for name, picture in (("colour", display(made) * 255.0), ("normal", seen["nor_gl"][yy, xx]), ("arm", arm)):
        new = folder / "textures" / ("_new_%s.png" % name)       # in one step: another job may be reading it
        Image.fromarray(np.clip(picture + 0.5, 0, 255).astype(np.uint8)).save(new)
        new.replace(folder / "textures" / (name + ".png"))
    sheet = ROOT / "work" / "photos" / NAME
    sheet.mkdir(parents=True, exist_ok=True)
    for name, picture in (("rough", np.repeat(arm[..., 1:2], 3, 2)), ("normal", seen["nor_gl"][yy, xx]), ("colour", display(made) * 255.0)):
        new = sheet / ("_new_%s.jpg" % name)
        Image.fromarray(np.clip(picture + 0.5, 0, 255).astype(np.uint8)).save(new, quality=94, subsampling=0)
        new.replace(sheet / (name + ".jpg"))
    new = folder / "_new_photographs.json"
    new.write_text(json.dumps({NAME: {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
    new.replace(folder / "photographs.json")
    print("landing: work/bases/%s, %d texels to a side" % (NAME, size))


# ------------------------------------------------------------------------------------------------ where the slabs lie
def cut(corners, box):
    """What of a polygon lies in the box (left, low, right, high)."""
    for axis, end, side in ((0, box[0], 1), (0, box[2], -1), (1, box[1], 1), (1, box[3], -1)):
        out = []
        for a, b in zip(corners, np.roll(corners, -1, 0)):
            da, db = side * (a[axis] - end), side * (b[axis] - end)
            if da >= 0:
                out.append(a)
            if (da >= 0) != (db >= 0):
                out.append(a + (b - a) * da / (da - db))
        corners = np.array(out)
    return corners


def merged(corners, least=0.030):
    """Without corners that lie closer together than that."""
    corners = list(corners)
    while True:
        far = [np.hypot(*(corners[i] - corners[i - 1])) for i in range(len(corners))]
        i = int(np.argmin(far))
        if far[i] >= least:
            return np.array(corners)
        corners.pop(i)


def split(corners, crack):
    """A slab in two, along a line from its upper to its lower side: the corners of each, and which sides run along the crack."""
    low, size = corners.min(0), np.ptp(corners, axis=0)
    _which, first, turns, last = crack
    count = len(corners)

    def crossing(x, upper):
        best = None
        for i in range(count):
            a, b = corners[i], corners[(i + 1) % count]
            if (a[0] - x) * (b[0] - x) < 0:
                spot = a + (b - a) * (x - a[0]) / (b[0] - a[0])
                if best is None or (spot[1] > best[1][1]) == upper:
                    best = (i, spot)
        return best
    (i, start), (j, end) = crossing(low[0] + first * size[0], True), crossing(low[0] + last * size[0], False)
    between_ = [start + (end - start) * down + np.array([aside * size[0], 0.0]) for aside, down in turns]
    round_it = lambda a, b: [corners[k % count] for k in range(a + 1, (b if b > a else b + count) + 1)]
    left = [start, *round_it(i, j), end, *between_[::-1]]        # against the clock: from above down the left side
    apart = np.array([0.0045, 0.0])                              # a hair of a crack would be drawn as a dotted line: one pixel falls into it, the next does not
    right = [end + apart, *round_it(j, i), start + apart, *(spot + apart for spot in between_)]
    return [(np.array(side), {len(side) - 3, len(side) - 2, len(side) - 1}) for side in (left, right)]


def laid():
    """Every slab where it lies: its number, its corners against the clock, what each side is, and the place on the photograph for a place on the floor."""
    left, number = FAR, 0
    for words, y in COURSES:
        outlines = [np.array(STONES[w[:2]]) * WIDE for w in words]
        broad = max(np.ptp(p[:, 1]) for p in outlines)
        for word, p in zip(words, outlines):
            way = -1.0 if word.endswith("-") else 1.0            # the photograph's right points to the gate, or turned half round to the bridge
            middle, half = 0.5 * (p.min(0) + p.max(0)), 0.5 * np.ptp(p[:, 0])
            centre = np.array([left + broad / 2, y - half])
            y -= 2 * half + GAP
            back = 0.0008 + 0.0005 * (number * 7 % 11)           # so its outer sides keep out of its neighbours' planes
            box = (-2.5 + back, -2.0 + back, 2.5 - back, 2.0 - back)
            floor = lambda q, c=centre, w=way, m=middle: np.stack([(q[:, 1] - m[1]) * w, (m[0] - q[:, 0]) * w], 1) + c
            photo = lambda spot, c=centre, w=way, m=middle: np.array([m[0] - (spot[1] - c[1]) * w, m[1] + (spot[0] - c[0]) * w])
            pieces = split(p, CRACK) if number == CRACK[0] else [(p, set())]
            for k, (part, cracked) in enumerate(pieces):
                part = floor(part) if cracked else merged(cut(floor(part), box))
                kinds = []
                for i, (a, b) in enumerate(zip(part, np.roll(part, -1, 0))):
                    on = lambda axis, end: abs(a[axis] - end) < 1e-6 and abs(b[axis] - end) < 1e-6
                    kinds.append("crack" if i in cracked else "lip" if on(1, box[3]) else "edge" if on(1, box[1]) or on(0, box[0]) or on(0, box[2]) else "joint")
                yield number, k, part, kinds, photo
            number += 1
        left += broad + GAP


def hole():
    """The hole for the nest under the loose slab: its low and its high corner, a little wider than the slab."""
    spots = np.concatenate([part for number, _k, part, _kinds, _photo in laid() if number == CRACK[0]])
    return tuple(spots.min(0) - 0.006), tuple(spots.max(0) + 0.006)


def round_a_hole(low, high, a, b, slit=0.0008):
    """Four fields that leave a hole from a to b free; a hair apart, so that no two sides lie in each other."""
    return [(low, (a[0], high[1])), ((b[0], low[1]), high), ((a[0] + slit, low[1]), (b[0] - slit, a[1])), ((a[0] + slit, b[1]), (b[0] - slit, high[1]))]


def between(points, y, k):
    """The k-th value at y of a line through points sorted by their first value."""
    for a, b in zip(points, points[1:]):
        if y <= b[0] or b is points[-1]:
            return a[k] + (b[k] - a[k]) * (y - a[0]) / (b[0] - a[0])


class Slab:
    """One slab: its foot (corners with their height), the rim of its surface, and the triangles between."""

    def __init__(self, number, piece, corners, kinds, photo):
        self.number, self.photo, self.kinds = number, photo, kinds
        chance = random.Random("%d %d" % (SEED, number))
        some = chance.uniform
        self.high = SETTLED.get(number) or some(*HIGH)
        self.high -= 0.0016 * piece
        self.trod = min(self.high - 0.001, TROD + 0.00012 * (number * 5 % 7 - 3))
        self.bottom, self.low = -0.0415 - 0.0004 * (number + 30 * piece) / 1.6, -0.0062 - 0.0001 * number - 0.0011 * piece
        low, top = corners[:, 1].min(), corners[:, 1].max()
        self.way, soft = [], chance.choice((0, 1))               # (y, left outside, left inside, right inside, right outside): each slab has worn in its own way
        for y in (low - 0.1, low + (top - low) * some(0.35, 0.65), top + 0.1):
            x, half = between(WAY, y, 1), between(WAY, y, 2)
            left, right = x - half + some(-0.045, 0.045), x + half + some(-0.045, 0.045)
            runs = [some(0.090, 0.170) if side == soft else some(0.018, 0.030) for side in (0, 1)]
            self.way.append((y, left - runs[0], left, right, right + runs[1]))
        self.outline(corners, kinds, chance)

    def wear(self, p):
        """0 where nobody treads, 1 on the trodden way."""
        lo, li, ri, ro = (between(self.way, p[1], k) for k in (1, 2, 3, 4))
        return max(0.0, min(1.0, (p[0] - lo) / (li - lo), (ro - p[0]) / (ro - ri)))

    def surface(self, p):
        return self.high + (self.trod - self.high) * self.wear(p)

    def outline(self, corners, kinds, chance):
        some, spots, of = chance.uniform, [], []
        for a, b, kind in zip(corners, np.roll(corners, -1, 0), kinds):
            long = float(np.hypot(*(b - a)))
            parts = max(1, int(round(long / 0.085))) if kind == "lip" and max(self.wear(a + (b - a) * t) for t in np.linspace(0, 1, 41)) > 0 else 1
            for k in range(parts):                               # the edge toward the bridge is trodden round, in small steps
                spots.append(a + (b - a) * k / parts)
                of.append(kind)
        count = len(spots)
        self.foot, self.kind = np.array(spots), of
        inward, wide = [], []
        for i in range(count):
            way = self.foot[(i + 1) % count] - self.foot[i]
            way = way / np.hypot(*way)
            inward.append(np.array([-way[1], way[0]]))
            worn = self.wear(0.5 * (self.foot[i] + self.foot[(i + 1) % count]))
            wide.append({"joint": some(0.0045, 0.0080) + 0.003 * worn, "crack": 0.0080, "edge": some(0.009, 0.013), "lip": some(0.010, 0.014) + 0.045 * worn}[of[i]])
        self.inward, rim = inward, []
        self.height, self.below = [], []
        for i in range(count):
            n, m, a, b = inward[i - 1], inward[i], wide[i - 1], wide[i]
            cross = n[0] * m[1] - n[1] * m[0]
            if abs(cross) < 0.25:                                # nearly one line: along the middle
                rim.append(self.foot[i] + (n + m) / np.hypot(*(n + m)) * 0.5 * (a + b))
            else:                                                # where the two lines meet, drawn inwards: every corner is broken a little
                x = np.linalg.solve(np.array([n, m]), np.array([a, b]))
                x = x * min(1.0, 2.2 * max(a, b) / max(np.hypot(*x), 1e-9))
                turn = math.degrees(math.asin(min(1.0, abs(cross))))
                broken = some(0.006, 0.026) if turn > 40 and cross > 0 and "crack" not in (of[i], of[i - 1]) else 0.0
                rim.append(self.foot[i] + x + (n + m) / np.hypot(*(n + m)) * broken)
            sides = (of[i - 1], of[i])
            p = self.foot[i]
            outer = [s for s in sides if s in ("edge", "lip")]
            if "lip" in sides:
                worn = self.wear(p)
                self.height.append(self.surface(p) - 0.010 - 0.012 * worn)
            else:
                self.height.append(self.surface(p) - 0.011 if len(outer) == 2 else FOOT if "crack" not in sides else FOOT + 0.0003)
            self.below.append(self.bottom if outer else self.low)
        self.rim = np.array(rim)

    def put(self, collection, name, material):
        """The slab as an object, with its place on the photograph in metres."""
        import bmesh
        import bpy
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        count = len(self.foot)
        points = [Vector(p) for p in self.foot] + [Vector(p) for p in self.rim]
        edges = [(count + i, count + (i + 1) % count) for i in range(count)]
        for k in (1, 2, 3, 4):                                   # the borders of the trodden way
            edges += [(len(points) + i, len(points) + i + 1) for i in range(len(self.way) - 1)]
            points += [Vector((spot[k], spot[0])) for spot in self.way]
        flat, _edges, faces, _verts, _lines, mine = delaunay_2d_cdt(points, edges, [list(range(count))], 1, 1e-5)
        slab = bmesh.new()
        layer = slab.loops.layers.uv.new("UVMap")
        made = [slab.verts.new((p.x, p.y, self.lift(np.array(p)))) for p in flat]
        for face, of in zip(faces, mine):
            if of:                                               # the way's lines run on beyond the slab; what lies there is not its own
                new = slab.faces.new([made[i] for i in face])
                for loop in new.loops:
                    loop[layer].uv = self.photo(loop.vert.co[:2])
        for v in [v for v in slab.verts if not v.link_faces]:
            slab.verts.remove(v)
        after = {e.link_loops[0].vert: e.link_loops[0].link_loop_next.vert for e in slab.edges if e.is_boundary}
        round_it = [min(after, key=lambda v: (v.co - Vector((*self.foot[0], self.height[0]))).length)]
        while after[round_it[-1]] is not round_it[0]:
            round_it.append(after[round_it[-1]])
        share = lambda v: self.along(np.array(v.co[:2]))
        under = []
        for v in round_it:
            i, t = share(v)
            under.append(slab.verts.new((v.co.x, v.co.y, self.below[i] + (self.below[(i + 1) % count] - self.below[i]) * t)))
        for i in range(len(under)):
            a, b, c, d = round_it[i - 1], round_it[i], under[i], under[i - 1]
            way = np.array((b.co - a.co)[:2])
            inner = np.array([-way[1], way[0]]) / max(np.hypot(*way), 1e-9)
            new = slab.faces.new((b, a, d, c))
            for loop in new.loops:                               # a side shows the stone just behind its edge
                p = np.array(loop.vert.co[:2])
                deep = 0.0 if loop.vert in (a, b) else (a.co.z - d.co.z if loop.vert is d else b.co.z - c.co.z)
                loop[layer].uv = self.photo(p + inner * (0.012 + deep))
        bmesh.ops.triangulate(slab, faces=slab.faces)
        ring = [Vector(v.co[:2]) for v in under]                 # its underside in the same way: an outline with notches folds over itself otherwise
        spots, _edges, faces, _verts, _lines, _mine = delaunay_2d_cdt(ring, [], [list(range(len(ring)))], 1, 1e-6)
        assert len(spots) == len(ring), "the outline of slab %d crosses itself" % self.number
        for face in faces:
            new = slab.faces.new([under[i] for i in reversed(face)])
            for loop in new.loops:                               # nobody sees it: no texture for it
                loop[layer].uv = self.photo(self.foot.mean(0) + (np.array(loop.vert.co[:2]) - self.foot.mean(0)) * 0.004)
        slab.normal_update()
        mesh = bpy.data.meshes.new(name)
        slab.to_mesh(mesh)
        slab.free()
        mesh.materials.append(material)
        thing = bpy.data.objects.new(name, mesh)
        collection.objects.link(thing)
        return thing

    def along(self, p):
        """Which side of the foot a place lies on, and how far along it."""
        best = None
        for i in range(len(self.foot)):
            a, b = self.foot[i], self.foot[(i + 1) % len(self.foot)]
            t = float(np.clip(np.dot(p - a, b - a) / max(np.dot(b - a, b - a), 1e-12), 0.0, 1.0))
            far = float(np.hypot(*(a + (b - a) * t - p)))
            if best is None or far < best[0]:
                best = (far, i, t)
        return best[1], best[2]

    def lift(self, p):
        i, t = self.along(p)
        a, b = self.foot[i], self.foot[(i + 1) % len(self.foot)]
        if np.hypot(*(a + (b - a) * t - p)) < 2e-5:
            return self.height[i] + (self.height[(i + 1) % len(self.foot)] - self.height[i]) * t
        return self.surface(p)


def build(name):
    import base
    import bpy
    import kit
    import masonry
    import shape
    collection = kit.start(name, reference=False)
    stone = base.use(NAME, WIDE)
    parts, loose = [], []
    for number, piece, corners, kinds, photo in laid():
        (loose if number == CRACK[0] else parts).append(Slab(number, piece, corners, kinds, photo).put(collection, "slab", stone))
    kit.join(loose, "nest_stone")                                # the old cracked slab lies there by itself: under it is the town's nest (make/nests.py)
    print("landing: %d slabs, and the loose one" % len(parts))
    for k, (low, high) in enumerate(round_a_hole((-2.485, -1.985), (2.485, 1.965), *hole())):
        bed = shape.put(collection, masonry.core((*low, -0.0495), (*high, BED)), "bed%d" % k, "stone_dark")
        layer = bed.data.uv_layers.new(name="UVMap").data
        for loop in bed.data.loops:                              # only a dark line in the joints: one small spot of the stone is enough
            layer[loop.index].uv = [0.01 * c for c in bed.data.vertices[loop.vertex_index].co[:2]]
        parts.append(bed)
    return kit.join(parts, name)


if __name__ == "__main__" and sys.argv[1:] == ["get"]:
    get()
elif __name__ == "__main__":
    import kit
    names = [w for w in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if not w.startswith("--")]
    good = True
    for name in names or ["landing"]:
        build(name)
        good = (kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)) and good
    sys.exit(0 if good else 1)
