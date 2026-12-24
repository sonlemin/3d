"""ridge: the mountains round the gorge.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/ridge.py -- ridge

What it does in the game: it says that the gorge has another side, and that nobody comes from there. Two rows stand all
the way round, one about 260 m away and one about 420 m, and nothing of them is ever seen but their outline before the
fog. Left of the bridge both rows open: there the gorge goes on.

How it got its shape: the whole country is made of the beds one sees in cliff_town, tilted the same way, only steeper
here. So every mountain has a long back, which runs down along its beds toward the warden's right (+x), and a steep
broken front on the other side. Ahead of the bridge they all lean to the left, behind the town they all lean to the
right, and at the two ends of the gorge, where one looks along the beds' level line, they are blocks with flat heads.

Each mountain is one closed solid: a crest, drawn as one sees it, and a foot in front of it that comes forward under
every corner of the crest and stays back between them. That folds its face into a few large planes.

Its skyline is broken as real rock breaks: the photographed cliff of make/cliffs_real.py, read SIZE times larger than life, moves every few
metres of the crest up, down and aside. With straight lines from corner to corner the mountains looked cut out of paper.
"""
import math
import pathlib
import random
import sys

import bmesh
import numpy as np
from mathutils import Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import cliffs_real
import kit
import shape

SEED = 5
EYE = 1.6
FOOT, BOTTOM = -60.0, -45.0  # where the mountains stand; where their outline ends, far under every eye
RISE = Vector((-0.55, 0.10))  # so much the beds rise for each metre toward +x and toward +y
STEP, SIZE = 0.0135, 26.0  # a point of the skyline each so many radians (12 pixels); how much larger than life the real cliff is read
HIDDEN = -3.0  # under this height the nearer cliffs and the fog hide them from every place a warden can stand

# The mountains: degrees to the right of the far pier, metres away, degrees high, how much of its height the first
# step of its front takes, how many steps its back has, how long its back is. Few big ones, and low ones between them.
NEAR = [
    (-109, 262, 6.9, .72, 1, 1.5), (-64, 256, 5.3, .66, 1, 1.0), (-51, 268, 3.5, .60, 0, 1.0), (-37, 262, 6.5, .42, 2, 1.55), (-14, 254, 3.3, .60, 1, 0.9),
    (-3, 266, 4.3, .55, 1, 1.0), (15, 258, 3.0, .65, 1, 1.7), (36, 266, 3.7, .50, 1, 1.9), (58, 254, 3.1, .60, 0, 1.4), (73, 264, 6.4, .48, 2, 1.3),
    (91, 256, 4.1, .60, 0, 1.0), (101, 266, 5.4, .70, 1, 1.2), (124, 258, 4.4, .55, 1, 1.0), (139, 266, 6.7, .45, 2, 1.4), (158, 256, 5.1, .60, 1, 0.9),
    (177, 266, 7.0, .50, 2, 1.5), (191, 256, 5.0, .60, 1, 0.8), (211, 264, 6.6, .42, 1, 1.8), (224, 254, 4.7, .60, 0, 1.0), (238, 266, 6.9, .52, 2, 1.4),
]
FAR = [
    (-120, 420, 8.8, .60, 1, 1.4), (-100, 436, 6.4, .70, 0, 0.8), (-84, 446, 2.1, .60, 1, 1.0), (-58, 424, 7.4, .55, 1, 1.0), (-45, 414, 5.2, .60, 1, 1.0),
    (-24, 430, 8.6, .40, 2, 1.4), (0, 418, 5.3, .60, 1, 1.0), (9, 430, 6.7, .50, 1, 1.9), (34, 416, 5.0, .60, 1, 1.2), (50, 428, 7.7, .44, 2, 1.7),
    (78, 416, 5.6, .60, 1, 1.0), (89, 430, 8.4, .60, 1, 1.0), (108, 420, 6.2, .60, 1, 1.0), (128, 430, 9.0, .45, 2, 1.4), (148, 416, 7.2, .60, 1, 0.9),
    (167, 430, 10.0, .42, 2, 1.5), (183, 418, 7.6, .60, 1, 0.8), (200, 428, 9.2, .50, 1, 1.7), (217, 416, 7.0, .60, 1, 0.9), (232, 430, 9.7, .45, 2, 1.3),
]


def side(chance, size, top, steps):
    """One flank of a mountain from its top down to z -45: (metres out, metres up). steps: (how far it runs out, how
    steep it falls there) by turns with (how far it drops, how steep), as shares of the mountain's size."""
    x, z, line = 0.0, top, []
    for run, fall, drop, steep in steps:
        for far, down in ((run * size, run * size * fall), (drop * size / steep, drop * size)):
            if far < 0.5:
                continue
            if z - down < BOTTOM:
                return line + [(x + far * (z - BOTTOM) / max(down, 0.01), BOTTOM)]
            x, z = x + far, z - down
            line.append((x, z))
    return line + [(x + (z - BOTTOM) / chance.uniform(1.1, 1.6), BOTTOM)]


def crest(chance, away, high, slope, front, steps, long):
    """The outline of one mountain: (metres to the right, metres up), from its left end to its right one. slope: how much
    its beds rise to the right; under 0 they fall to the right, and its steep front is on the left."""
    some = chance.uniform
    top = EYE + away * math.tan(math.radians(high))
    size, fall = top - EYE, max(abs(slope), 0.10) * some(0.85, 1.1)
    back = side(chance, size, top, [(some(0.80, 1.25) * long, fall, some(0.16, 0.34), some(1.7, 3.2)) for _k in range(steps + 1)])
    ahead = side(chance, size, top, [(0.0, 0.0, front, some(1.7, 3.2)), (some(0.25, 0.5), some(0.15, 0.45), 0.0, 1.0)])
    way = -1.0 if slope > 0.0 else 1.0  # the side its back runs down to
    line = [(-way * x, z) for x, z in reversed(ahead)] + [(0.0, top)] + [(way * x, z) for x, z in back]
    return line if way > 0.0 else line[::-1]


def broken(chance, line, away):
    """The outline with the real cliff's relief in it: [(metres to the right, metres up, which corner of `line` it lies after)]."""
    step, start, fine = STEP * away, chance.uniform(0.0, 400.0), []
    for k, ((x, z), (x1, z1)) in enumerate(zip(line, line[1:])):
        far = math.hypot(x1 - x, z1 - z)
        cuts = [(HIDDEN - z) / (z1 - z)] if (z - HIDDEN) * (z1 - HIDDEN) < 0.0 else []  # fine only where the outline can be seen
        for a, b in zip([0.0] + cuts, cuts + [1.0]):
            n = max(1, round(far * (b - a) / step)) if z + (z1 - z) * (a + b) / 2 > HIDDEN else 1
            fine += [(x + (x1 - x) * t, z + (z1 - z) * t, k + t, start + t * far, -(z1 - z) / far, (x1 - x) / far) for t in (a + (b - a) * j / n for j in range(n))]
        start += far
    fine.append((*line[-1], len(line) - 1.0, start, 0.0, 0.0))
    x, z, corner, along, out_x, out_z = np.array(fine).T
    row = chance.uniform(0.0, 90.0)
    read = lambda u, v, size: ROCK[0].at(u / size, v / size, step / size) * size
    much = read(along, np.full_like(along, row), SIZE) + 0.6 * read(along, np.full_like(along, row + 40.0), SIZE * 0.45)
    much *= np.clip((z - HIDDEN) / 6.0, 0.0, 1.0)
    x, z = x + out_x * much, np.maximum(z + out_z * much, BOTTOM)
    for k in range(1, len(x)):  # never back over itself: an outline that leans over would fold the face behind it
        x[k] = max(x[k], x[k - 1] + 0.12 * step)
    return list(zip(x.tolist(), z.tolist(), corner.tolist()))


ROCK = []


def mountain(chance, turn, away, high, front, steps, long):
    """One closed solid: its crest on a circle round the bridge, its foot before it and behind it."""
    some, start = chance.uniform, math.radians(turn)
    slope = RISE.dot(Vector((math.cos(start), -math.sin(start))))
    line, rings, last = crest(chance, away, high, slope, front, steps, long), [], -9.0
    at = lambda angle, far, z: Vector((math.sin(angle) * far, math.cos(angle) * far, z))
    corners, before = [], 1.0
    for k, (across, up) in enumerate(line):
        out = 0.0 if k in (0, len(line) - 1) else some(0.62, 0.85) if k % 2 else some(0.25, 0.40)  # a spur, or a gully
        corners.append((out, some(-0.10, 0.10), some(0.0, 3.0), some(0.0, 3.0)))
    for across, up, corner in broken(chance, line, away):
        angle, tall = start + across / away, up - FOOT
        out, aside, low, behind = (float(np.interp(corner, range(len(corners)), [c[i] for c in corners])) for i in range(4))
        out = max(1.0, out * tall)
        last = max(last + (0.1 + 0.12 * abs(out - before)) / away, angle + aside * tall / away)  # its foot never runs back, nor straight toward the eye
        rings.append([at(angle, away, up), at(last, away - out, FOOT + low), at(last, away + 5.0 + 0.16 * tall, FOOT + behind)])
        before = out
    made = shape.solid(rings)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return made


def build(name):
    collection = kit.start(name, reference=False)
    ROCK[:] = [cliffs_real.Relief(cliffs_real.SCAN, 16.4, 5.6, 1.7)]
    parts = []
    for row, mountains in (("near", NEAR), ("far", FAR)):
        for k, one in enumerate(mountains):
            parts.append(shape.put(collection, mountain(random.Random("%d %s %d" % (SEED, row, k)), *one), "mountain", "stone_dark"))
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


class FarSighted(kit.Stage):
    """The kit's camera sees 500 m far. To take in the whole country it stands farther away than that."""

    def __init__(self):
        super().__init__()
        self.camera.data.clip_end = 5000.0


if __name__ == "__main__":
    kit.Stage = FarSighted
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["ridge"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
