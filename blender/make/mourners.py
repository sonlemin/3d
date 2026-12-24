"""mourners: the parts of the real statues that the three dead have in common, and the tools to cut them. Three mourners of about 1400 to 1445 from the
tombs of the dukes of Burgundy, scanned by the Cleveland Museum of Art and given away as CC0 (1958.66, 1940.128, 1940.129).

It is a box of parts, not a model: make/grappler_d.py, make/diver_d.py and make/hatchling_d.py take from it and build the figures.
    python3 blender/tools/base.py get mourner_1958_66 mourner_1940_128 mourner_1940_129          fetches the statues

Kept from the statues: their folds, the weight of the cloth, the deep hood. The faces are gone, a black hollow is left.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clay
import numpy as np
from clay import Piece, smooth, statue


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
