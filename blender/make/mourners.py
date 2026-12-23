"""mourners: the dead, built on real statues: three mourners of about 1400 to 1445 from the tombs of the dukes of Burgundy, scanned by
the Cleveland Museum of Art and given away as CC0 (1958.66, 1940.128, 1940.129). Hands, forearms and legs: the CC0 base body of MakeHuman.

    python3 blender/tools/base.py get mourner_1958_66 mourner_1940_128 mourner_1940_129          (the base body is fetched by itself)
    blender --background --factory-startup --python-exit-code 1 --python blender/make/mourners.py -- diver_d grappler_d hatchling_d
    ... -- look:diver_d          only clay pictures, quickly

Kept from the statues: their folds, the weight of the cloth, the deep hood. Each is stretched, bent and cut into what the game needs; the
faces are gone, a black hollow is left. What few triangles cannot carry lies in work/bases/<name>/folds.npz: the way each spot of the
cloth looks (its normal), how deep it lies, how rubbed and how pale it is. tools/dress.py lays it under the finish.

The build says for each arm and leg from how many ways one sees its cut end: it has to be 0. It is a draft for a look round: no bones yet.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import numpy as np
import clay
from clay import KINDS, Piece, hand, join, smooth, statue


def noise(p, size, seed=0):
    import surface
    q = np.asarray(p, dtype=np.float32) / size
    return surface.cloud(q[:, 0] + 13.1 * seed, q[:, 1] - 7.7 * seed, q[:, 2] + 3.3 * seed, seed=seed, octaves=3)


def right_wall(piece, thick, front, back, low, high, middle, wide):
    """All that lies on the figure's right of a line `thick` inside the marble's outside there: the part of a hood that has to stay when it is hollowed.
    `middle` and `wide`: the hollow's. A look from the right that passes before the right flap meets the chin or the left flap: that does not count."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree, far = BVHTree.FromPolygons(piece.v.tolist(), piece.f.tolist()), piece.v[:, 0].min() - 0.02
    ys, zs = np.linspace(front, back, 130), np.linspace(low, high, 100)
    x = np.full((len(ys), len(zs)), far + 0.005)
    for b, z in enumerate(zs):
        most = None
        for a, y in enumerate(ys):                               # from the front to the back
            hit = tree.ray_cast(Vector((far, y, z)), Vector((1.0, 0.0, 0.0)), 1.0)[0]
            if hit is not None and hit[0] < middle + 0.6 * wide and (most is not None or hit[0] < middle - 0.3 * wide):
                most = hit[0] if most is None else max(most, hit[0])         # behind the narrowest place it does not swing back: that would leave a slot
            if most is not None:
                x[a, b] = most + thick
    n, many = x.size, len(zs)
    y, z = np.meshgrid(ys, zs, indexing="ij")
    v = np.concatenate([np.stack([x, y, z], -1).reshape(-1, 3), np.stack([np.full_like(x, far), y, z], -1).reshape(-1, 3)])
    f = []
    for a in range(len(ys) - 1):
        for b in range(many - 1):
            p, q = a * many + b, (a + 1) * many + b
            f += [(p, q, p + 1), (p + 1, q, q + 1), (n + p, n + p + 1, n + q), (n + p + 1, n + q + 1, n + q)]
    edge = [a * many for a in range(len(ys))] + [(len(ys) - 1) * many + b for b in range(1, many)] + [a * many + many - 1 for a in range(len(ys) - 2, -1, -1)] + list(range(many - 2, 0, -1))
    for p, q in zip(edge, edge[1:] + edge[:1]):
        f += [(p, n + p, q), (q, n + p, n + q)]
    return outward(Piece(v, f, "dead_dark"))


def outward(piece):
    """The faces of a closed piece, turned so that they look out."""
    c = piece.v[piece.f] - piece.v.mean(0)
    if np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() < 0:
        piece.f = piece.f[:, ::-1].copy()
    return piece


def hollow(piece, middle, wide, high, rim, deep, power=2.5, lean=0.0, wall=0.0045):
    """Cuts the face out until only the dark of the hood is left: a rounded opening `wide` and `high`, at its edge as far back as `rim`, `deep` in its middle.
    `lean`: how far it slants (x by z). It is cut out as a body, not pressed in: so its edge is clean. On the figure's right, where the hood is narrow,
    a `wall` of it stays: else the flap there loses its hold and one sees the sky under it."""
    around_, rings = 72, 18
    v, f = [], []
    for j in range(rings + 1):
        s = (j / rings) ** 0.7
        for k in range(around_):
            a = 2.0 * math.pi * k / around_
            x, z = (math.copysign(abs(q) ** (2.0 / power), q) * s for q in (math.cos(a), math.sin(a)))
            v.append((middle[0] + lean * z * high + x * wide, rim + deep * max(0.0, 1.0 - s ** power) ** 0.4, middle[1] + z * high))
    last = rings * around_
    v += [(x, piece.v[:, 1].min() - 0.02, z) for x, _y, z in v[last:last + around_]]          # its open end, well before the statue
    front = last + around_
    v.append((middle[0], piece.v[:, 1].min() - 0.02, middle[1]))
    for j in range(rings + 1):
        for k in range(around_):
            p, q = j * around_ + k, j * around_ + (k + 1) % around_
            f += [(p, q, p + around_), (q, q + around_, p + around_)]
    for k in range(around_):
        f.append((front + k, front + (k + 1) % around_, len(v) - 1))
    tool = Piece(v, f, "dead_dark")
    tool.v, back = np.unique(np.round(tool.v, 7), axis=0, return_inverse=True)                  # the innermost ring is one corner
    tool.f = back.reshape(-1)[tool.f].astype(np.int32)
    good = (tool.f[:, 0] != tool.f[:, 1]) & (tool.f[:, 1] != tool.f[:, 2]) & (tool.f[:, 2] != tool.f[:, 0])
    tool.f, tool.k = tool.f[good], tool.k[good]
    stays = right_wall(piece, wall, tool.v[:, 1].min() - 0.01, rim + deep + 0.01, middle[1] - 1.2 * high, middle[1] + 1.2 * high, middle[0], wide)
    tool = clay.one_skin(outward(tool), stays, how="DIFFERENCE").largest()
    made = clay.one_skin(piece, tool, how="DIFFERENCE").largest()
    piece.v, piece.f, piece.k = made.v, made.f, made.k
    return piece


def stretch(z, *points):
    a, b = zip(*points)
    return np.interp(z, a, b)


def squeeze(value, edge, share):
    """What stands out beyond the edge is pressed flat to this share: an arm that is not wanted, a book."""
    over = np.abs(value) - np.abs(edge)
    return np.where((np.sign(value) == np.sign(edge)) & (over > 0), np.sign(edge) * (np.abs(edge) + over * share), value)


def even(piece, high=0.0):
    """The fringe under the hood's front edge, which is beard in the statue, is eased away."""
    x, y, z = piece.v.T
    clay.ease(piece, 16, only=((y < -0.012) * smooth(0.324, 0.329, z) * (1 - smooth(0.338, 0.346, z))))
    return piece


def hollowed():
    """1958.66 with nothing but the dark in its hood."""
    whole = clay.one_skin(even(statue("1958_66")), dark_neck(plug=True).move(0.004, 0.008, 0.330))
    return hollow(whole, (-0.006, 0.359), 0.0170, 0.0255, -0.050, 0.050, lean=0.10)


def deep_hood():
    """The hood of 1958.66 with its collar and its long tail, the face gone. Its neck stands on (0, 0, 0)."""
    p = hollowed()
    p.cut((0, 0, 0.326), (0, 0, -1)).largest()
    return p.move(-0.004, -0.008, -0.330)


def dark_neck(plug=False):
    """What is under deep_hood(): a thin dark neck, a closed body. It begins in the marble under the floor of the hollow, touches the lower edge of the hood
    from behind and runs down into the collar: so nobody sees the sky between the two. `plug`: a little thicker and higher, to be put into the statue
    before it is hollowed: it fills the undercut below the chin, so that the hollow gets a whole floor."""
    round_it = 40
    #         height  front    back    half as wide, middle: at 0.012 the marble is only 2.5 wide there
    lines = ((-0.050, -0.0100, 0.0040, 0.0080, 0.000), (-0.030, -0.0120, 0.0040, 0.0085, 0.000), (-0.012, -0.0190, 0.0040, 0.0092, 0.001), (0.000, -0.0245, 0.0030, 0.0095, 0.002),
             (0.0065, -0.0258, 0.0020, 0.0095, 0.003))
    if plug:
        lines = tuple((h, y - 0.0006, z + 0.0006, w + 0.0006, m) for h, y, z, w, m in lines) + ((0.0130, -0.0264, 0.0020, 0.0095, 0.003), (0.0190, -0.0200, -0.0020, 0.0050, 0.003))
    else:                                                       # its top stays 3 mm behind the floor of the hollow(): higher up it would stand in the opening like a tongue
        lines = lines[:4] + ((0.0030, -0.0250, 0.0022, 0.0095, 0.003), (0.0055, -0.0215, 0.0015, 0.0088, 0.003), (0.0080, -0.0130, 0.0005, 0.0070, 0.003), (0.0110, -0.0060, -0.0010, 0.0040, 0.003))
    levels = np.unique(np.concatenate([np.linspace(lines[0][0], lines[-1][0], 30), [q[0] for q in lines]]))
    front, back, wide, middle = (np.interp(levels, [q[0] for q in lines], [q[k] for q in lines]) for k in (1, 2, 3, 4))
    a = 2.0 * np.pi * np.arange(round_it) / round_it
    v = np.concatenate([np.stack([m + w * np.sin(a), 0.5 * (y + z) - 0.5 * (z - y) * np.cos(a), np.full(round_it, h)], 1) for h, y, z, w, m in zip(levels, front, back, wide, middle)]
                       + [[(middle[0], 0.5 * (front[0] + back[0]), levels[0]), (middle[-1], 0.5 * (front[-1] + back[-1]), levels[-1])]])
    f, n = [], len(levels)
    for j in range(n - 1):
        for k in range(round_it):
            p, q = j * round_it + k, j * round_it + (k + 1) % round_it
            f += [(p, p + round_it, q), (q, p + round_it, q + round_it)]
    for k in range(round_it):
        q = (k + 1) % round_it
        f += [(k, q, n * round_it), ((n - 1) * round_it + q, (n - 1) * round_it + k, n * round_it + 1)]
    return outward(Piece(v, f, "dead_dark"))


def mouth():
    """Spots spread over the opening of deep_hood(), a finger's breadth behind its edge. What is done to the hood is done to them: build() asks from them
    whether one can see through."""
    spots = [(-0.010 + 0.0165 * x, -0.040, 0.029 + 0.0250 * z) for x in np.linspace(-0.9, 0.9, 13) for z in np.linspace(-0.95, 0.9, 17) if x * x + z * z < 0.92]
    return Piece(spots, np.zeros((0, 3), dtype=int))


def right_hand(where, fingers, palm, size=1.0, **pose):
    """A right hand: a left one for the mirrored place, turned over."""
    over = np.array([-1.0, 1.0, 1.0])
    return clay.aim(hand(**pose).grow(size), np.array(fingers) * over, np.array(palm) * over).mirror().move(*where)


LOW = ((-0.45, -0.28, -0.85), (-0.10, 0.95, -0.30), (0.125, -0.150, 1.150))      # the lower hand: fingers, palm, wrist


def diver(quick):
    """2 m, tall and narrow: the statue 1958.66 nearly as it is, drawn out in length; both hands hold the robe shut."""
    p = hollowed()
    x, y, z = p.v.T                                             # the short fingers in the cuff go back into the cloth: longer ones come out of it
    past = 0.849 * (x - 0.0122) + 0.527 * (z - 0.3132) > 0.0004
    chest = np.interp(z, (0.283, 0.300, 0.312, 0.318, 0.327), (-0.0405, -0.036, -0.025, -0.019, -0.013))
    fingers = past & (x < 0.0425) & (x > 0.008) & (z > 0.284) & (z < 0.326) & (y < chest)
    p.v[fingers, 1] = chest[fingers]
    clay.ease(p, 6, only=fingers.astype(float))
    dark, lips = dark_neck().move(0.004, 0.008, 0.330), mouth().move(0.004, 0.008, 0.330)
    for q in (p, dark, lips):
        z = q.v[:, 2].copy()
        q.v[:, 2] = stretch(z, (0.0, 0.0), (0.02, 0.07), (0.20, 1.10), (0.325, 1.655), (0.41, 2.035))
        side = stretch(z, (0.0, 4.1), (0.05, 4.0), (0.20, 3.75), (0.30, 3.75), (0.33, 4.0), (0.41, 4.0))
        q.v[:, 0], q.v[:, 1] = (q.v[:, 0] - 0.004) * side, q.v[:, 1] * side
    high = right_hand((0.045, -0.150, 1.548), (0.80, 0.26, 0.54), (-0.30, 0.95, 0.0), 1.12, curl=(10, 14, 10), thumb=(4, 8, 8), long=1.36, thin=0.86, spread=4.0, arm=0.20, wrist=0.62, cock=-14)
    low = clay.aim(hand(curl=(38, 48, 30), thumb=(10, 14, 10), long=1.30, thin=0.88, spread=2.0, arm=0.45, wrist=0.85).grow(1.10), LOW[0], LOW[1]).move(*LOW[2])
    cloth = join(p, dark) if quick else clay.one_skin(p, dark)
    cloth.mouth = lips
    return cloth, [high, low]


def sleeve(inner=0.50):
    """The hanging sleeve of 1940.129, its shoulder at the origin, 0.10 long. The statue shows only its outer half: the inner one is the same,
    flatter and shifted, so that no fold meets its own picture. Its top is round, to vanish in the shoulder."""
    p = statue("1940_129")
    p.cut((0.0625, 0, 0), (-1, 0, 0)).cut((0, 0.0225, 0), (0, 1, 0)).cut((0, 0, 0.312), (0, 0, 1)).cut((0, 0, 0.2085), (0, 0, -1), deep=0.012).largest()
    p.move(-0.0635, 0.010, -0.306)
    other = p.copy().mirror().grow(inner, 0.93, 1.13).move(0.0006, 0.0035, 0.0045)
    both = clay.one_skin(p, other).move(-0.0110, 0, 0)
    t = np.clip((both.v[:, 2] + 0.042) / 0.050, 0.0, 1.0)
    both.v[:, :2] *= np.sqrt(1.0 - 0.95 * t ** 2)[:, None]
    return both


def rags(piece, foot, high, most, seed=0.0):
    """A hem that is torn: hanging down here, gone there."""
    angle = np.arctan2(piece.v[:, 0], -piece.v[:, 1])
    rag = 0.5 + 0.5 * np.sin(angle * 5.0 + 1.3 * np.sin(angle * 2.0 + 1.0 + seed)) * np.cos(angle * 3.0 + 0.4 + seed)
    fine = 0.5 + 0.5 * np.sin(angle * 17.0 + 2.0 * np.sin(angle * 7.0 + seed))
    piece.v[:, 2] -= (0.1 * most + most * (0.78 * rag ** 1.6 + 0.22 * fine)) * (1 - smooth(foot, high, piece.v[:, 2]))
    return piece


def grappler(quick):
    """1.6 m, bent forward, arms down to the knees: body and sleeves of 1940.129, the hood of 1958.66, hands and shins of the base mesh."""
    size = 4.0
    body = statue("1940_129")
    body.cut((0, 0, 0.350), (0, 0, 1), deep=0.006).largest()
    x, y, z = body.v.T
    middle = smooth(0.12, 0.17, z) * (1 - smooth(0.300, 0.318, z))
    body.v[:, 0] = x + (squeeze(squeeze(x, 0.058, 0.12), -0.062, 0.12) - x) * middle
    body.cut((0, 0, 0.108), (0, 0, -1), deep=0.03).largest()
    rags(body, 0.108, 0.175, 0.038)
    spots = Piece([[0.004, 0.014, 0.338], [0.069, 0.006, 0.306], [-0.058, 0.009, 0.303]], np.zeros((0, 3), dtype=int))
    for p in (body, spots):
        p.bend("X", 41, 0.125, 0.235, (0, 0.004, 0.170))
        p.move(0, 0.0555, 0).grow(size)
    hood = deep_hood()
    dark, lips = dark_neck(), mouth()
    for p in (hood, dark, lips):
        p.grow(1.16, 1.02, 1.12).grow(size).turn("X", 20).turn("Z", 7).move(*spots.v[0])
    parts, hands, legs = [body, hood, dark], [], []
    for k, (mirror, swing, out, turn) in enumerate(((False, 4, 3, 10), (True, 12, 4, 4))):
        arm = sleeve().grow(size * 1.05, size * 0.95, size * 1.28)
        paw = hand(curl=(26, 34, 22) if k == 0 else (12, 22, 16), thumb=(8, 16, 14), long=1.26, thin=0.88, spread=3.0, arm=0.72).grow(1.30)
        paw.move(0.0, 0.0, -0.640)
        for p in (arm, paw):
            p.turn("Z", turn).turn("X", swing).turn("Y", -out)
            if mirror:
                p.mirror()
            p.move(*spots.v[1 + k])
        parts.append(arm)
        hands.append(paw)
    for k, (x, y, turn, lean) in enumerate(((0.130, 0.05, 10, 7), (-0.120, 0.22, -14, 6))):          # both thighs run on under the coat, up to where the body is
        leg = clay.leg(above=0.31, lean=lean)
        if k:
            leg.mirror()
        end = leg.end
        legs.append(leg.turn("Z", turn).move(x, y, 0.0))
        legs[-1].end = end
    cloth = join(*parts) if quick else clay.one_skin(*parts)
    cloth.mouth = lips
    return cloth, hands + legs


def hatchling(quick):
    """A low bundle on hands and feet: 1940.128, folded over at the hips, its cloak on the ground, a wide hood close over the hands."""
    size = 3.30
    body = statue("1940_128")
    body.cut((0, 0, 0.335), (0, 0, 1), deep=0.024).largest()      # the hood comes out of the dark of the cloak
    x, y, z = body.v.T
    middle = smooth(0.08, 0.13, z) * (1 - smooth(0.300, 0.325, z))                              # its hands and the chain in them: gone
    body.v[:, 1] = y + (squeeze(y, -0.026, 0.12) - y) * middle
    body.v[:, 2] = np.where(z < 0.165, 0.165 - (0.165 - z) * 0.93, z)
    spots = Piece([[0.006, 0.000, 0.322]], np.zeros((0, 3), dtype=int))
    for p in (body, spots):
        p.bend("X", 95, 0.105, 0.235, (0, 0.010, 0.158))
        p.move(0, 0.050, 0).grow(size)
    x, y, z = body.v.T                                          # the cloak hangs down to the ground round the arms, and is narrower on top
    front = smooth(0.06, -0.14, y)
    body.v[:, 2] = np.where(z < 0.52, 0.52 - (0.52 - z) * (1.0 + front * 1.20), z)
    x, y, z = body.v.T
    body.v[:, 2] = np.maximum(z, 0.045 + 0.030 * np.sin(x * 31.0) * np.sin(y * 23.0 + 1.0))
    keep = front < 0.001
    body.v[keep, 2] = z[keep]
    body.v[:, 0] = x * (1.12 - 0.42 * smooth(0.40, 0.74, z) * (0.55 + 0.45 * front) + 0.10 * front * (1 - smooth(0.1, 0.4, z)))
    body.v[:, 1] = y - 0.06 * front * (1 - smooth(0.10, 0.45, z)) * np.sin(x * 23.0)
    under = []                                                  # what hangs under the belly: the foot of another robe, twice
    for (sx, sy, sz), turn, (px, py) in (((3.6, 3.4, 2.75), 78.0, (0.02, 0.050)), ((3.4, 2.9, 2.0), 8.0, (-0.02, -0.225))):
        fold = statue("1958_66").cut((0, 0, 0.17), (0, 0, 1)).cut((0, 0, 0.013), (0, 0, -1)).largest().move(0, 0, -0.012)
        fold.turn("Z", turn).grow(sx, sy, sz).move(px, py, 0.002)
        under.append(fold)
    hood = deep_hood()
    dark, lips = dark_neck(), mouth()
    hood.cut((0, 0, 0.0005), (0, 0, -1)).cut((0.012, 0, 0), (0.7, 0, -0.7)).cut((-0.032, 0, 0), (-0.7, 0, -0.7)).largest()       # the whole lower lip, but no collar that sticks out beside it
    for p in (hood, dark, lips):
        p.mirror().grow(1.36, 1.04, 1.04).grow(size).turn("X", 12).turn("Z", 9).move(*(spots.v[0] + (0.0, 0.004, -0.105)))
    middle, spot = dark.v.mean(0), body.v[body.f].mean(1)       # what one sees of the bundle under the hood is as black as its hollow
    body.k[(np.linalg.norm(spot - middle, axis=1) < 0.19) & (spot[:, 1] < middle[1] + 0.09) & (spot[:, 2] < middle[2] + 0.03)] = KINDS.index("dead_dark")
    parts, hands = [body, hood, dark, *under], []
    for k, (mirror, reach, wide, turn) in enumerate(((False, -0.450, 0.195, -8), (True, -0.350, 0.172, -5))):
        paw = hand(curl=(24, 24, 16), thumb=(14, 10, 8), long=1.38, thin=0.86, spread=7.0, arm=0.74, cock=52).grow(1.10)
        end = np.argsort(-np.linalg.norm(paw.v * (paw.v[:, 2:] > 0), axis=1))[:12]                   # the forearm's upper end
        clay.aim(paw, (0, -1, -0.12), (0, 0, -1)).turn("Z", turn)
        wrist = np.array([wide, reach, -paw.v[:, 2].min()])
        paw.move(*wrist)
        way = wrist - paw.v[end].mean(0)
        way /= np.linalg.norm(way)
        over = sleeve(0.75).grow(size * 0.92, size * 0.85, size * 0.86)                              # and a sleeve over it, its mouth just above the wrist
        clay.aim(over, way, (-1.0, 0.0, 0.0)).move(*(wrist - way * (0.055 - over.v @ way).max() - way * 0.0))
        over.move(*(way * ((wrist - way * 0.055) @ way - (over.v @ way).max())))
        for p in (paw, over):
            if mirror:
                p.mirror()
        hands.append(paw)
        parts.append(over)
    cloth = join(*parts) if quick else clay.one_skin(*parts)
    cloth.mouth = lips
    return cloth, hands


FIGURES = {"diver_d": (diver, 5760, (600, 600), 0.0065), "grappler_d": (grappler, 4930, (610, 610, 410, 410), 0.0065), "hatchling_d": (hatchling, 2480, (500, 500), 0.007)}      # triangles of the cloth, of each hand and foot; how fine the skin is


def marks(name, cloth, limbs):
    """What each corner of the clay knows: its ridges and valleys, how pale it is, and where the hollow of the hood is."""
    whole = join(cloth, *limbs)
    n, tall = len(cloth.v), whole.v[:, 2].max()
    stand = np.concatenate([clay.ridges(p) for p in (cloth, *limbs)])
    z = whole.v[:, 2] / tall
    pale = 0.5 * np.ones(len(whole.v))
    cloud = noise(whole.v, 0.16, 3)
    if name == "diver_d":                                       # the shoulders and the hood are bleached: he comes from above
        pale[:n] += 0.36 * smooth(0.60, 0.80, z[:n] + 0.16 * (cloud[:n] - 0.5)) - 0.20 * (1 - smooth(0.02, 0.45, z[:n] + 0.2 * (cloud[:n] - 0.5)))
    elif name == "grappler_d":
        pale[:n] += 0.20 * smooth(0.62, 0.92, z[:n] + 0.2 * (cloud[:n] - 0.5)) - 0.16 * (1 - smooth(0.30, 0.60, z[:n] + 0.2 * (cloud[:n] - 0.5)))
    else:
        pale[:n] += 0.12 * smooth(0.55, 0.95, z[:n] + 0.3 * (cloud[:n] - 0.5)) - 0.20 * (1 - smooth(0.05, 0.55, z[:n] + 0.3 * (cloud[:n] - 0.5)))
    if name == "diver_d":
        wrist = np.linalg.norm(whole.v[:n] - (0.045, -0.165, 1.525), axis=1)                        # its cuff is wet: the hand stands out from it
        pale[:n] -= 0.30 * (1 - smooth(0.05, 0.13, wrist))
    dark = np.zeros(len(whole.v))
    dark[whole.f[whole.k == KINDS.index("dead_dark")].ravel()] = 1.0
    a, b = clay.neighbours(whole)                                # a soft edge
    count = np.maximum(np.bincount(a, minlength=len(dark)), 1)
    for _k in range(5):
        dark = np.bincount(a, weights=dark[b], minlength=len(dark)) / count
    return whole, np.stack([np.clip(0.5 + stand / 0.012, 0, 1), np.clip(pale, 0, 1), dark], 1)


def thin(name, cloth, limbs):
    """The few triangles of the model: one skin of the cloth, its hands and feet. Says what one must not see of it."""
    _make, many, each, voxel = FIGURES[name]
    everything = join(cloth, *limbs)
    for k, limb in enumerate(limbs):                             # no arm and no leg may end where one sees it
        share, ways = clay.seen(limb.v[limb.end], everything)
        print("mourners: %s: limb %d: its cut end is seen from %.1f %% of all ways%s" % (name, k + 1, share * 100, "" if not ways else ": " + ", ".join("%d/%.1f" % w for w in sorted(ways, key=lambda w: -ways[w])[:8])))
    skin = clay.outside(cloth, voxel)
    if name == "grappler_d":                                    # more of them where one looks: hood, shoulders, sleeves
        fine = smooth(0.85, 1.15, skin.v[:, 2]) * (1.0 - 0.6 * smooth(0.0, 0.25, skin.v[:, 1]))
    elif name == "hatchling_d":
        fine = 1.0 - smooth(-0.30, -0.05, skin.v[:, 1])
    else:
        fine = smooth(1.45, 1.70, skin.v[:, 2]) * 0.8
    tries = []
    for less in (0, 12, 26, 42, 60):                            # thinning out may fold a sliver over its neighbour: it is taken out, or a few triangles less are tried
        few = clay.unfold(clay.unfold(clay.fewer(skin, many - less, fine).largest()))
        way = clay.faces(few)
        a, b = clay.pairs(few)
        tries.append((int(((way[a] * way[b]).sum(1) < -0.985).sum()), less, few))
        if tries[-1][0] == 0:
            break
    folds, less, few = min(tries, key=lambda t: t[:2])
    print("mourners: %s: %d slivers folded over, %d triangles less" % (name, folds, less))
    top = skin.v[:, 2].max() - (0.33 if name != "hatchling_d" else 0.25)
    print("mourners: %s: %d triangles of cloth, %d of them in the hood" % (name, len(few.f), (few.v[few.f].mean(1)[:, 2] > top).sum()))
    few.k[:] = KINDS.index("dead_cloth")                       # the dark of the hollow lies in the folds' own map: a soft edge
    low = join(few, *[clay.fewer(p, n) for p, n in zip(limbs, each)])
    free, all_, ways = clay.through(cloth.mouth, low, sides=range(-75, 76, 5), heights=(-1.0, -0.7, -0.5, -0.35, -0.2, -0.1, 0.0, 0.1, 0.2, 0.35, 0.5, 0.7))
    print("mourners: %s: %d of %d looks into the hood go out again behind%s" % (name, free, all_, "" if not free else ": %s" % sorted(ways.items(), key=lambda w: -w[1])[:5]))
    return low


def build(name):
    collection = kit.start(name, reference=False)
    cloth, limbs = FIGURES[name][0](False)
    whole, facts = marks(name, cloth, limbs)
    low = thin(name, cloth, limbs)
    thing = clay.item(low, name)
    bpy.context.scene.collection.objects.unlink(thing)
    collection.objects.link(thing)
    used = [k for k in range(len(KINDS)) if (low.k == k).any()]
    thing.data.materials.clear()
    for k in used:
        thing.data.materials.append(kit.material(KINDS[k]))
    thing.data.polygons.foreach_set("material_index", np.searchsorted(used, low.k).astype(np.int32))
    clay.flatten(thing)
    clay.carry(name, whole, thing, facts)
    for o in [o for o in bpy.data.objects if o.name != name and o.type == "MESH"]:
        bpy.data.objects.remove(o)
    kit.export(name)
    return kit.check(name)


if __name__ == "__main__":
    good = True
    for word in sys.argv[sys.argv.index("--") + 1:]:
        what, _colon, name = word.rpartition(":")
        if what == "look":
            bpy.ops.wm.read_factory_settings(use_empty=True)
            cloth, limbs = FIGURES[name][0](True)
            p = join(cloth, *limbs)
            h, wide = p.v[:, 2].max(), 420 if name != "hatchling_d" else 1160
            clay.look([p], pathlib.Path(__file__).resolve().parent.parent.parent / ("ink/out/m/%s.jpg" % name), tall=640, wide=wide, high=h * 1.03, low=-h * 0.02, sides=("front", "half", "right", "back", "left"))
        else:
            good = build(name) and good
    sys.exit(0 if good else 1)
