"""far_pier: the wall at the end of the world, cut from a real one.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/far_pier.py -- far_pier

What it does in the game: it ends the bridge. The warden walks up to 30 cm from it and holds a lantern against it; a nest sobs inside it, and dust falls from
its top. Its stones are those of an old castle's wall, measured one by one (make/scanwall.py). Dressed blocks are set into it where the bridge asks for them:
N, the nest's stone, 1.3 x 0.86 m, its middle at (0, the face, 1.2 m over the deck), and T, the long one over it, that takes the weight off it; B and D, which
stand out 5 cm under the ends of the side beams and carry them; along the top a ledge, from which the dust falls. The beds have sunk 5 cm in the middle, and
the face has come forward there, most at N, where the nest sits.

The nest's stone is the part "nest_stone": when the nest sobs for the first time the game hides it and shows make/nests.py's nest_crack in the hole.
The rail posts, the ropes and the side beams all end at the plane of the wall, so the stones behind them keep back.
"""
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import scanwall
from scanwall import smooth

BOX = scanwall.Box(7.0, -2.0, 2.0)
MIDDLE = BOX.side + 3.5                                          # u of the front's middle: u = MIDDLE + x
N = [(-.60, 1.138), (.05, 1.131), (.681, 1.122), (.684, .70), (.679, .277), (0.0, .272), (-.655, .274), (-.632, .72)]
T = [(-1.035, 1.415), (-.18, 1.424), (.735, 1.400), (.742, 1.146), (0.0, 1.158), (-1.050, 1.166)]
B = [(-2.775, -.875), (-1.785, -.875), (-1.768, -1.20), (-1.772, -1.515), (-2.755, -1.520), (-2.781, -1.17)]
D = [(1.610, -.875), (2.664, -.875), (2.676, -1.18), (2.668, -1.480), (1.690, -1.490), (1.640, -1.20)]
# The ledge the dust falls from: where each slab begins, how far it stands out of the wall, how high its upper edge lies.
LEDGE = [(-3.62, .034, 2.47), (-2.31, .040, 2.41), (-1.27, .030, 2.46), (-.02, .036, 2.39), (1.18, .032, 2.47), (2.47, .042, 2.43), (3.62, 0, 0)]
UNDER = 2.215                                                    # the ledge's lower edge
# Pieces of the real wall, side by side: where each begins (u), and how far it is shifted along and up.
PIECES = [(0.0, 0.35, 2.9), (4.35, 1.10, 3.35), (7.75, 3.55, 0.70), (11.3, 0.9, 4.4)]


def sag(u, t):
    """The beds hang in the middle, less toward the foot."""
    s = u - MIDDLE
    return -0.055 * np.maximum(0.0, 1.0 - (s / 3.5) ** 2) * smooth(-2.2, -0.4, t) * (1.0 - 0.4 * smooth(1.5, 2.5, t))


def belly(s, t):
    """The face comes forward at N, goes back under the ledge, and forward again at the foot."""
    return 0.036 * np.exp(-(s / 1.7) ** 2 - ((t - 0.7) / 1.1) ** 2) - 0.062 * smooth(1.3, 2.15, t) + 0.010 * smooth(-0.6, -1.3, t)


def at(corners):
    return [(MIDDLE + x, z) for x, z in corners]


def grown(corners, by):
    """An outline moved outward."""
    c = np.asarray(corners, dtype=float)
    if np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]) < 0:
        c = c[::-1]
    return scanwall._inward(c, -by)


HOLE = -99


def field(hole=False):
    side = np.arange(0.0, BOX.side - 0.08, 0.030)
    u = np.concatenate([side, np.arange(BOX.side - 0.08, BOX.side + 7.0 + 0.08, 0.0125), BOX.long - side[::-1]])
    face, exact = scanwall.Face(u, np.linspace(-2.5, 2.5, 401), PIECES, sag), []
    s = face.uu - MIDDLE
    face.level(-0.012 + belly(s, face.tt) * smooth(3.5, 3.1, np.abs(s)))
    face.h = np.maximum(face.h, -0.105)
    behind = np.zeros(s.shape)                                   # a rail post, a rope or a side beam ends in front of the wall here
    for x in (-2.5, -2.3, 2.3, 2.5):
        behind = np.maximum(behind, smooth(0.13, 0.07, np.abs(s - x)) * smooth(-0.95, -0.85, face.tt) * smooth(0.72, 0.62, face.tt))
    face.keep_back(behind, 0.0)
    face.keep_back(np.ones(s.shape), 0.042)
    face.h = np.where(np.abs(s) > 3.46, face.h - 0.030, face.h)  # the corners stay in their box

    def lay(corners, *how, **more):
        exact.append((face.lay(at(corners), *how, **more), grown(at(corners), 0.006)))
    lay(T, 0.018, 3, lean=(0.012, -0.05), skin=0.8)
    lay(B, 0.047, 4, skin=0.55, rim=(0.010, 0.05))
    lay(D, 0.047, 7, skin=0.55, rim=(0.010, 0.05))
    ends = [k[0] for k in LEDGE]
    for k, (start, out, _high) in enumerate(LEDGE[:-1]):
        stop = ends[k + 1]
        a, b = max(start, -3.6), min(stop, 3.6)
        low = UNDER + 0.018 * np.sin(5.1 * k + 1.0)
        lay([(a + 0.008, 2.62), (b - 0.008, 2.62), (b - 0.010, low + 0.012), (a + 0.010, low)], out, 11 + k, skin=0.7, rim=(0.012, 0.09), deep=0.06, lean=(0.01 * (-1) ** k, 0.0))
    if hole:
        d = face.inside(at(N))
        face.h = np.where(d > -0.012, -0.19, face.h)
        face.stone = np.where(d > -0.012, HOLE, face.stone)
        exact.append((HOLE, grown(at(N), 0.012)))
    face.ready()
    return face, exact


def looked(u, t):
    """Where the warden's lantern comes near: most at the nest, less high up. 0 under the deck and round the corners, where nobody stands."""
    s = np.asarray(u, dtype=float) - MIDDLE
    return smooth(3.62, 3.56, np.abs(s)) * smooth(-1.02, -0.96, t) * (0.3 + 0.7 * smooth(3.0, 1.6, np.abs(s)) * smooth(2.3, 1.7, t))


def loose(u, t):
    """How far a joint of the model may lie beside the true one."""
    w = float(looked(u, t))
    return 0.060 if w <= 0 else 0.030 - 0.014 * w


def nest_block(collection, name="N"):
    """The nest's stone alone, in its place."""
    v, f = scanwall.block(field()[0], BOX, at(N), 0.011, 2, skin=0.95, rim=(0.014, 0.085), lean=(-0.030, 0.026))
    v, f = scanwall.fewer(v, f, 420, np.where(v[:, 1] < -1.95, 1.0, 0.1))
    return scanwall.put(collection, v, f, name)


def build(name, without=""):
    """The whole wall. `without="N"`: a hole where the nest's stone sits."""
    collection = kit.start(name, reference=False)
    face, exact = field(hole=True)
    joint = lambda u, t: 0.040 + 0.022 * scanwall.noise(u, t, 0.4, 5)
    wall = scanwall.carve(face, 8400, looked, loose, joint=joint, hole=HOLE, snap=exact, least=0.024)
    top = lambda u: np.interp(u - MIDDLE, *zip(*[(a + d, h) for (a, _o, h), (b, _p, _q) in zip(LEDGE, LEDGE[1:]) for d in (0.03, b - a - 0.03)]))
    v, f = scanwall.solid(face, BOX, wall, top)
    whole = scanwall.put(collection, v, f, name, face, BOX, wall[2])
    if "N" not in without.split():
        nest_block(collection, "nest_stone")                     # a part of its own: the game takes it away when the nest breaks it, and shows nest_crack
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["far_pier"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
