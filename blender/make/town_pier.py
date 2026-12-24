"""town_pier: the near end of the bridge, the last thing that stands fast.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/town_pier.py -- town_pier

What it does in the game: it carries the paving and the gate. Its face is seen from under the deck, by whoever hangs or climbs over a gap; its top shows as a
bare metre left and right of the paving, in the gate's light. The wall is cut from the same measured castle wall as the far pier, from other parts of it
(make/scanwall.py). On it lies a course of big dressed blocks, 37 cm high, that go from the paving to the edge. Two stones stand out 5 cm under the ends of
the side beams. Where the paving lies, the top is a plain bed, half a millimetre under the deck: it shows as a dark line in the paving's joints.
"""
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import landing
import scanwall
from scanwall import smooth
from far_pier import grown

BOX = scanwall.Box(7.0, 2.0, -2.0)
MIDDLE = BOX.side + 3.5                                          # u of the face's middle; one looks at it from the bridge, so its left is x +3.5: u = MIDDLE - x
BED = 0.622                                                      # the wall ends here, the big blocks lie on it
B = [(1.72, .619), (2.96, .619), (2.94, .322), (1.75, .306)]     # x and z of the stones under the side beams
D = [(-2.78, .619), (-1.73, .619), (-1.70, .02), (-2.76, -.012)]
PIECES = [(0.0, 2.2, 0.4), (3.9, 4.6, 1.75), (7.9, 1.9, 3.9), (11.2, 0.2, 2.55)]
# The big blocks: from where to where along y on the bare metre (the tally board has a leg at -0.1 to 0 on the left side: no joint there).
EAST = [2.0, 1.02, .31, -.72, -1.30, -2.0]
WEST = [2.0, 1.21, .16, -.41, -1.38, -2.0]
FRONT = [-2.47, -1.39, -.57, .38, 1.31, 2.47]                    # and along x under the end of the deck
GAP = 0.009


def at(corners):
    return [(MIDDLE - x, z) for x, z in corners]


def looked(u, t):
    s = np.asarray(u, dtype=float) - MIDDLE
    return smooth(3.62, 3.56, np.abs(s)) * (0.45 + 0.2 * smooth(3.0, 1.6, np.abs(s)))


def loose(u, t):
    return 0.070 if float(looked(u, t)) <= 0 else 0.026


def wall():
    side = np.arange(0.0, BOX.side - 0.08, 0.030)
    u = np.concatenate([side, np.arange(BOX.side - 0.08, BOX.side + 7.0 + 0.08, 0.0125), BOX.long - side[::-1]])
    face, exact = scanwall.Face(u, np.linspace(-1.0, BED, 131), PIECES), []
    s = face.uu - MIDDLE
    face.level(-0.014 + 0.012 * smooth(0.1, -0.7, face.tt))
    face.h = np.maximum(face.h, -0.105)
    face.keep_back(np.ones(s.shape), 0.042)
    face.h = np.where(np.abs(s) > 3.46, face.h - 0.030, face.h)
    for corners, seed in ((B, 5), (D, 8)):
        exact.append((face.lay(at(corners), 0.040, seed, skin=0.5, rim=(0.010, 0.05)), grown(at(corners), 0.006)))
    face.ready()
    joint = lambda u, t: 0.040 + 0.022 * scanwall.noise(u, t, 0.4, 9)
    made = scanwall.carve(face, 3050, looked, loose, joint=joint, snap=exact, least=0.026)
    return (*scanwall.solid(face, BOX, made), face, made[2])


def build(name):
    collection = kit.start(name, reference=False)
    v, f, face, what = wall()
    parts = [scanwall.put(collection, v, f, "wall", face, BOX, what)]
    low, inner = BED - 0.004, 2.47

    def lay(a, b, seed, triangles, **how):
        parts.append(scanwall.put(collection, *scanwall.slab(a, b, seed, triangles, **how), "block%d" % len(parts)))
    for side, ends, first in ((1.0, EAST, 20), (-1.0, WEST, 40)):
        out, back = ("+x", "-x") if side > 0 else ("-x", "+x")
        for k, (far, near) in enumerate(zip(ends, ends[1:])):
            x0, x1 = sorted((side * (inner + 0.004), side * (3.5 + 0.012 * (-1) ** k)))
            hidden = ["-z", back] + ([] if k == 0 else ["+y"]) + ["-y"]
            lay((x0, near + GAP, low), (x1, far - GAP + (0.014 if k == 0 else 0.0), 1.0), first + k, 176 if k == 0 else 128, skin={back: 0.0, "+z": .10, out: .45}, plain=hidden)
    for k, (a, b) in enumerate(zip(FRONT, FRONT[1:])):           # their tops are the paving's bed
        lay((a + GAP, 1.10, low), (b - GAP, 2.0 + 0.012 * (-1) ** k, 0.9995), 60 + k, 74, skin={"+z": 0.0, "-y": 0.0, "-x": .2, "+x": .2, "+y": .5}, rim=(0.006, 0.022), plain=("-z", "-y", "-x", "+x"))
    for k, (a, b) in enumerate(landing.round_a_hole((-inner, -1.995), (inner, 1.105), *landing.hole(), slit=0.0011)):      # round the hole of the town's nest (make/nests.py)
        v = np.array([(x, y, z) for z in (low, 0.9995) for y in (a[1], b[1]) for x in (a[0], b[0])])
        f = scanwall.upright(v, np.array([(0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5)]))
        parts.append(scanwall.put(collection, v, f, "bed%d" % k))
    return kit.join(parts, name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["town_pier"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
