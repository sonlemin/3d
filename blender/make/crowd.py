"""crowd.py: the variants of the three kinds of the dead, so that many of them on one bridge are not one coat copied: grappler_e, grappler_f, diver_e,
hatchling_e, hatchling_f, hatchling_g. Each has the skeleton of its kind (make/grappler_d.py, diver_d.py, hatchling_d.py): the same bones in the same
places, so the game plays the clips of the letter d on them. Their own files carry no clips.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/crowd.py -- grappler_e
    ... -- grappler_e quick      body and weights only, saved as work/grappler_e.blend        ... -- grappler_e folds      only the folds, for tools/dress.py

After real things. The mourners of the tombs of Dijon are forty people in the same mourning coat, and no two are alike: what differs is the hood and what is
thrown over the shoulders. That is taken over here, from five scans of the Cleveland Museum of Art (all CC0):
    1940.129, 1940.128, 1958.66, 1958.67   four mourners, 1404 to 1445      https://www.clevelandart.org/art/1940.128 and so on
    1946.82    Saint Jerome and the Lion, about 1495: a cloak drawn over the head      https://www.clevelandart.org/art/1946.82
hands, arms, feet and legs of MakeHuman's base body (CC0, https://github.com/makehumancommunity/mpfb2). Looked at, not put in: the mourners in Dijon
(photographs on Wikimedia Commons, CC0), a porter with a load of rope, his coat tied up with a cloth (etching, Metropolitan Museum), the beggars of Callot
and Hollar, a coat torn to strips among them (Metropolitan Museum, public domain).
"""
import json
import math
import pathlib
import struct
import sys
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import bmesh
import bpy
import clay
import diver_d as D
import drapery
import figure
import grappler_d as G
import hatchling_d as H
import kit
import mourners
import numpy as np
import robed
from clay import KINDS, Piece, smooth
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

CLOTH, LINEN, DARK = (KINDS.index(k) for k in ("dead_cloth", "dead_linen", "dead_dark"))
noise = mourners.noise


def unit(v):
    return np.asarray(v, dtype=float) / np.linalg.norm(v)


def tree_of(piece):
    return BVHTree.FromPolygons(piece.v.tolist(), piece.f.tolist())


def whole_(piece, voxel=None):
    """A piece without holes, that a cut may have left where it did not go through; `voxel`: and meshed anew that evenly."""
    shape = bmesh.new()
    shape.from_mesh(piece.mesh())
    bmesh.ops.holes_fill(shape, edges=[e for e in shape.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(shape, faces=shape.faces)
    made = piece._from(shape)
    if voxel:
        got = clay.outside(made, voxel)
        made.v, made.f, made.k = got.v, got.f, got.k
    return made


def empty(piece, middle, wide, high, rim, deep, power=2.4, lean=0.0):
    """mourners.hollow without the thin wall that only the hood of 1958.66 needs on its right."""
    kept = mourners.right_wall
    mourners.right_wall = lambda *_a: clay.egg((0, 0, -9.0), (.01, .01, .01), "dead_dark")
    try:
        return mourners.hollow(piece, middle, wide, high, rim, deep, power=power, lean=lean)
    finally:
        mourners.right_wall = kept


# ------------------------------------------------------------------------------------------------ what they wear on their heads
def chaperon(ring=1.24):
    """The head of 1940.128: a hood under a padded ring, `ring` times as wide as the statue's. The face gone, its neck on (0, 0, 0), looking level."""
    p = clay.statue("1940_128")
    off = p.v[:, 2] - (0.4015 - 0.30 * (p.v[:, 1] + 0.035))
    r = np.hypot(p.v[:, 0] - 0.002, p.v[:, 1] + 0.004)
    share = np.exp(-(off / 0.0115) ** 4) * smooth(0.0235, 0.0275, r)
    p.v[:, :2] = np.array([0.002, -0.004]) + (p.v[:, :2] - (0.002, -0.004)) * (1.0 + (ring - 1.0) * share)[:, None]
    p.v[:, 2] += off * 0.35 * share
    p.cut((0, -0.010, 0.3305), (0.0, 0.35, -0.94), close="dead_cloth").largest()
    p.move(0.0, -0.002, -0.345).turn("Z", 14).move(-0.004, -0.010, 0).turn("X", -19)      # it looks a little to its right
    x, z = p.v[:, 0], p.v[:, 2]
    p.v[:, 0] = np.where(np.abs(x) > 0.024, np.sign(x) * (0.024 + (np.abs(x) - 0.024) * np.interp(z, (-0.010, 0.010), (0.15, 1.0))), x)      # no shoulders, only a neck
    return empty(p, (0.0, 0.0265), 0.0180, 0.0245, -0.0330, 0.045, lean=0.0, power=2.3)


def beak(much=1.0):
    """The hood of 1958.66 drawn far over the face, as several in Dijon wear it: its front hangs down like a peak."""
    p = mourners.deep_hood()
    y, z = p.v[:, 1].copy(), p.v[:, 2].copy()
    front = smooth(-0.006, -0.046, y) * smooth(0.012, 0.050, z)
    p.v[:, 1] = y - 0.0165 * much * front
    p.v[:, 2] = z - 0.0150 * front * smooth(0.030, 0.062, z) + 0.004 * smooth(0.02, -0.03, y) * smooth(0.05, 0.075, z)
    return p


def shawl(wide=1.0, low=0.236, slope=0.94, near=1.0):
    """The cloak that Saint Jerome (1946.82) has drawn over his head: it falls to the shoulders on both sides of the face and in a long point down the back. His
    face is gone. Its neck stands on (0, 0, 0). `wide`: how much its left side is drawn out: there his arm is not under it. `low`, `slope`: where it is cut off, and how much deeper behind.
    `near`: how much of its width is left below the chin, where it must not hang in the way of two running hands."""
    p = clay.statue("1946_82")
    p.cut((0.0, -0.010, low), (0.0, -slope, -1.0), close="dead_cloth").largest()
    p.move(0.002, -0.034, -0.299)
    x, y, z = p.v.T
    x = np.where(x > 0, x * (1.0 + (wide - 1.0) * smooth(0.030, -0.030, z)), x)
    over = np.maximum(np.abs(x) - 0.036, 0.0) * (1.0 - near) * smooth(0.040, 0.005, z)
    p.v[:, 0] = x - np.sign(x) * over
    return empty(p, (-0.0030, 0.0195), 0.0238, 0.0375, -0.0300, 0.031, power=2.3)      # deeper it would come out at the crown


# ------------------------------------------------------------------------------------------------ rope and cloth laid round a body
def loop_on(piece, one, two, front, off, many=160, slack=0.0, reach=9.0):
    """A closed line that lies tight round a piece, in the plane through the points `one` and `two` and the way `front`: `off` metres outside the cloth."""
    a, b = np.asarray(one, dtype=float), np.asarray(two, dtype=float)
    middle, u = (a + b) / 2, unit(b - a)
    w = unit(np.asarray(front, dtype=float) - u * (np.asarray(front, dtype=float) @ u))
    tree, flat = tree_of(piece), []
    for k in range(many):
        t = 2 * math.pi * k / many
        way = u * math.cos(t) + w * math.sin(t)
        far = 0.0
        for side in (-0.03, 0.0, 0.03):                          # the rope is thick: what stands out beside the plane counts too
            start = middle + way * 0.8 + np.cross(u, w) * side
            hit = tree.ray_cast(Vector(start), Vector(-way), 0.8)
            far = max(far, 0.8 - hit[3]) if hit[0] is not None else far
        flat.append(((far + off) * math.cos(t), (far + off) * math.sin(t)))
    flat = np.array(flat)
    r, angle = np.hypot(*flat.T), np.linspace(0, 2 * np.pi, many, endpoint=False)
    wide = max(1, round(reach / 360.0 * many))                   # taut over a hollow narrower than `reach` degrees, not into it
    r = np.max([np.roll(r, k) for k in range(-wide, wide + 1)], axis=0)
    for _k in range(wide * 3):
        r = 0.25 * np.roll(r, 1) + 0.5 * r + 0.25 * np.roll(r, -1)
    line = np.stack([r * np.cos(angle), r * np.sin(angle)], 1)
    out = middle + np.outer(line[:, 0], u) + np.outer(line[:, 1], w)
    out[:, 2] -= slack * smooth(0.25, 1.0, (middle[2] - out[:, 2]) / np.ptp(out[:, 2]) * 2)          # and it hangs a little below
    return out


def frames(line, closed=True):
    """(along, side, up) for each point of a line, without a twist."""
    along = (np.roll(line, -1, 0) - np.roll(line, 1, 0)) if closed else np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = [unit(np.cross(along[0], (0.31, 0.22, 0.93)))]
    for k in range(1, len(line)):
        s = side[-1] - along[k] * (side[-1] @ along[k])
        side.append(unit(s))
    side = np.array(side)
    up = np.cross(along, side)
    if closed:
        a = math.atan2(side[-1] @ up[0], side[-1] @ side[0])
        t = -a * np.arange(len(line)) / len(line)
        side = side * np.cos(t)[:, None] + up * np.sin(t)[:, None]
        up = np.cross(along, side)
    return along, side, up


def tube(line, radius, closed=True, lobes=0, lay=0.0, round_it=12, flat=None, kind="dead_linen", level=None):
    """A closed skin round a line. `lobes`: strands of a laid rope, `lay`: metres for one turn of them. `radius`: one number, or one for each point. `flat`: how much
    thinner it is across: a band."""
    line = np.asarray(line, dtype=float)
    along, side, up = frames(line, closed)
    if level is not None:                                        # a band that stands on its edge: `level` is the way across it
        side = np.asarray(level, dtype=float) - along * (along @ np.asarray(level, dtype=float))[:, None]
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(along, side)
    n = len(line)
    radius = np.broadcast_to(np.asarray(radius, dtype=float), (n,))
    step = np.linalg.norm(np.roll(line, -1, 0) - line, axis=1)
    s = np.r_[0.0, np.cumsum(step)][:n]
    a = 2 * np.pi * np.arange(round_it) / round_it
    turns = round(s[-1] / lay) if lay else 0
    twist = 2 * np.pi * turns * s / max(s[-1] + step[-1], 1e-9) if lay else np.zeros(n)
    r = radius[:, None] * (1.0 if not lobes else 0.78 + 0.26 * np.abs(np.cos(0.5 * lobes * (a[None] - twist[:, None]))))
    c, d = r * np.cos(a)[None], r * np.sin(a)[None] * (1.0 if flat is None else np.broadcast_to(np.asarray(flat, dtype=float), (n,))[:, None])
    v = (line[:, None] + c[..., None] * side[:, None] + d[..., None] * up[:, None]).reshape(-1, 3)
    f = []
    for j in range(n if closed else n - 1):
        i = (j + 1) % n
        k = np.arange(round_it)
        m = (k + 1) % round_it
        f += [np.stack([j * round_it + k, i * round_it + k, j * round_it + m], 1), np.stack([j * round_it + m, i * round_it + k, i * round_it + m], 1)]
    if not closed:
        v = np.vstack([v, line[0], line[-1]])
        k = np.arange(round_it)
        m = (k + 1) % round_it
        f += [np.stack([k, m, np.full(round_it, n * round_it)], 1), np.stack([(n - 1) * round_it + m, (n - 1) * round_it + k, np.full(round_it, n * round_it + 1)], 1)]
    made = Piece(v, np.concatenate(f), kind)
    q = made.v[made.f]
    if np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() < 0:
        made.f = made.f[:, ::-1].copy()
    return made


def finely(line, step):
    """More points on a closed line."""
    line = np.vstack([line, line[:1]])
    way = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    s = np.linspace(0, way[-1], int(way[-1] / step), endpoint=False)
    return np.stack([np.interp(s, way, line[:, k]) for k in range(3)], 1)


def coil(line, rope=0.0115, turns=7, seed=3):
    """Rope laid up in a coil: `turns` of it side by side round the closed line, tied together in two places."""
    chance = np.random.default_rng(seed)
    line = finely(line, 0.010)
    n = len(line)
    _along, side, up = frames(line)
    s = 2 * np.pi * np.arange(n) / n
    spots = [(0.0, 0.0)] + [(1.86 * rope * math.cos(k * math.pi / 3), 1.86 * rope * math.sin(k * math.pi / 3)) for k in range(6)]
    parts = []
    for x, y in spots[:turns]:
        turn = 0.7 * np.sin(s + 1.0) + 0.35 * np.sin(2 * s + 2.0)          # the turns wander over each other
        loose = 1.0 + 0.30 * np.sin(s * 2 + chance.uniform(0, 6)) * chance.uniform(0.3, 1.0)
        c, d = (x * np.cos(turn) - y * np.sin(turn)) * loose, (x * np.sin(turn) + y * np.cos(turn)) * loose
        parts.append(tube(line + side * c[:, None] + up * d[:, None], rope, lobes=3, lay=0.085))
    for where in (0.12, 0.60):                                   # the lashings
        i = int(where * n)
        a = np.linspace(0, 2 * np.pi * 4, 90)
        wide = np.linspace(-0.020, 0.020, 90)
        along = _along[i]
        ring = line[i] + np.outer(np.cos(a), side[i]) * 3.15 * rope + np.outer(np.sin(a), up[i]) * 3.15 * rope + np.outer(wide, along)
        parts.append(tube(ring, 0.0062, closed=False, round_it=8))
    return clay.join(*parts)


# ------------------------------------------------------------------------------------------------ bare arms
def straight_arm(curl, thumb, grow, long, thin=0.88, above=0.76, spread=3.0):
    """MakeHuman's own left arm, thin, its elbow made straight, hanging from the upper arm to the fingers, the wrist on (0, 0, 0). Gives (it, where its elbow is)."""
    paw = clay.hand(curl=curl, thumb=thumb, long=long, thin=thin, spread=spread, arm=0.80).grow(grow)
    body, joint = clay.human()
    row = [joint["l-finger-%d-1" % k] for k in (2, 3, 4, 5)]
    turn = clay.frame(np.mean(row, 0) - joint["l-hand"], row[3] - row[0])
    p = Piece((body.v - joint["l-hand"]) @ turn.T, body.f, "dead_skin")
    elbow, shoulder = (turn @ (joint[k] - joint["l-hand"]) for k in ("l-elbow", "l-shoulder"))
    up, over = unit(elbow), unit(shoulder - elbow)
    long_ = np.linalg.norm(shoulder - elbow)
    off = p.v - elbow
    p.only(((off @ up > -np.linalg.norm(elbow) * 0.75) & (np.linalg.norm(off, axis=1) < long_ * 1.02) & (np.linalg.norm(off - np.outer(off @ over, over), axis=1) < np.where(off @ over > 0, 0.085, 9.0)))[p.f].all(1)).largest()
    p.cut(tuple(elbow - up * np.linalg.norm(elbow) * 0.70), tuple(-up), close="dead_skin").cut(tuple(elbow + over * long_ * above), tuple(over), close="dead_skin").largest()
    p = whole_(p, 0.0032)
    q = Vector(over).rotation_difference(Vector(up))
    share = smooth(-0.035, 0.035, (p.v - elbow) @ unit(up + over))
    axis, angle = np.array(q.axis), q.angle * share
    off = p.v - elbow
    p.v = elbow + off * np.cos(angle)[:, None] + np.cross(axis, off) * np.sin(angle)[:, None] + np.outer(off @ axis, axis) * (1 - np.cos(angle))[:, None]
    far = p.v @ up
    line = np.array([[(lambda r: (r.min(0) + r.max(0)) / 2)(p.v[np.abs(far - h) < 0.012][:, :2]) for h in np.linspace(far.min() + .01, far.max() - .01, 24)]])[0]
    middle = np.stack([np.interp(far, np.linspace(far.min() + .01, far.max() - .01, 24), line[:, k]) for k in (0, 1)], 1)
    slim = 1.0 - 0.20 * smooth(np.linalg.norm(elbow) + 0.03, np.linalg.norm(elbow) + 0.10, far)       # an old arm: the elbow stays, the flesh goes
    slim = slim * (1.0 - 0.50 * smooth(far.max() - 0.09, far.max(), far))                               # its end lies hidden in the sleeve or under the coat
    p.v[:, :2] = middle + (p.v[:, :2] - middle) * slim[:, None]
    p.v[:, 0] *= thin
    p.grow(grow)
    whole, elbow = clay.one_skin(paw, p), elbow * grow
    up = np.maximum(whole.v[:, 2], 0.0)                          # and it stands upright over its wrist: only so does it come to lie on its bone
    whole.v[:, 0] -= elbow[0] / elbow[2] * up
    whole.v[:, 1] -= elbow[1] / elbow[2] * up
    return whole, np.array([0.0, 0.0, elbow[2]])


def bare_arm(joints, curl, thumb, grow=1.30, long=1.26, palm=(-.92, 0.0, -.39)):
    """The left arm of a Grappler without a sleeve, laid along the bones."""
    s, e, w = (np.array(joints[k]) for k in ("shoulder", "elbow", "wrist"))
    whole, elbow = straight_arm(curl, thumb, grow, long, above=0.90)
    fore = w - e
    clay.aim(whole, unit(fore), palm)
    size = np.linalg.norm(fore) / np.linalg.norm(elbow)          # its forearm is as long as the bone
    along = whole.v @ unit(fore)
    whole.v = whole.v + np.outer(np.where(along < 0, along * (size - 1.0), 0.0), unit(fore))
    whole.v += w
    a, b = unit(s - e), -unit(fore)                              # and the upper arm bends back on to its bone
    q = Vector(b).rotation_difference(Vector(a))
    share = smooth(-0.04, 0.04, (whole.v - e) @ unit(a + b))
    axis, angle = np.array(q.axis), q.angle * share
    off = whole.v - e
    whole.v = e + off * np.cos(angle)[:, None] + np.cross(axis, off) * np.sin(angle)[:, None] + np.outer(off @ axis, axis) * (1 - np.cos(angle))[:, None]
    return whole


def bare_foreleg():
    """The left arm of a hatchling without a sleeve: hatchling_d.arm() for the whole arm."""
    p, elbow = straight_arm((-10, 20, 14), (-22, 8, 8), H.HAND, 1.38, thin=0.86, above=0.86, spread=7.0)
    p.v[:, 2] = np.where(p.v[:, 2] > 0, np.interp(p.v[:, 2], (0, elbow[2], elbow[2] + 1), (0, H.FORE, H.FORE + 1)), p.v[:, 2])
    down, fore, palm = H.ELBOW - H.SHOULDER, H.WRIST - H.ELBOW, np.array(H.JOINTS["knuckles"]) - H.WRIST
    return H.along(p.turn("Z", -90).move(0, 0, -(H.UPPER + H.FORE)), H.SHOULDER, [(H.UPPER, H.axes(down)), (H.FORE, H.axes(fore)), (0.2, H.axes(palm))], (0.045, 0.026))


# ------------------------------------------------------------------------------------------------ the body on its bones
class Worn:
    """For robed.Robed and its children: a shell may be of another cloth (`stuff`), and may hang as the cloth does on which it lies (`on`: that shell)."""

    def _carry(self, whole, *more, **words):
        shell = np.empty(len(whole.data.polygons), dtype=np.int32)
        whole.data.attributes["shell"].data.foreach_get("value", shell)
        kinds = np.empty(len(shell), dtype=np.int32)
        whole.data.polygons.foreach_get("material_index", kinds)
        slots = [m.name.split(".")[0] for m in whole.data.materials]
        own = np.array([KINDS.index(slots[k]) for k in kinds])
        for k, s in enumerate(self.shells):
            if getattr(s, "stuff", None):
                own[(shell == k) & (own == CLOTH)] = KINDS.index(s.stuff)
        used = sorted(set(own.tolist()))
        whole.data.materials.clear()
        for k in used:
            whole.data.materials.append(kit.material(KINDS[k]))
        whole.data.polygons.foreach_set("material_index", np.searchsorted(used, own).astype(np.int32))
        return super()._carry(whole, *more, **words)


class Robed(Worn, robed.Robed):
    pass


def lies_on(under, times=6):
    """For Robed.shell(hang=...): what lies on a coat hangs on the same bones as the coat under it. `under`: {} that the coat's own hang() has filled."""
    from mathutils.kdtree import KDTree

    def hang(points, names, weight, few):
        spots, names_, much = under["points"], under["names"], under["weight"]
        tree = KDTree(len(spots))
        for k, spot in enumerate(spots):
            tree.insert(spot, k)
        tree.balance()
        got = np.zeros((len(points), len(names_)))
        for k, q in enumerate(points):
            for _spot, i, far in tree.find_n(tuple(q), 5):
                got[k] += much[i] / (far + 0.01)
        return list(names_), robed.settle(few, got / got.sum(1, keepdims=True), times)
    return hang


def remember(under, hang):
    def also(points, names, weight, few):
        names, weight = hang(points, names, weight, few)
        under.update(points=points.copy(), names=list(names), weight=weight.copy())
        return names, weight
    return also


# ------------------------------------------------------------------------------------------------ the Grapplers
LEAN = np.array([0.0, -np.sin(np.radians(20.0)), np.cos(np.radians(20.0))])
REAR = np.array([0.0, np.cos(np.radians(20.0)), np.sin(np.radians(20.0))])


def slant(piece, slope):
    piece.v[:, 2] += slope * piece.v[:, 0]
    return piece


def hem_of(body, low, slope, torn, seed):
    """The coat cut off `low` (statue), slanting by `slope` toward its left, open below, torn."""
    slant(body, slope)
    drapery.hem(body, low).largest()
    mourners.rags(body, low, low + 0.067, torn, seed=seed)
    return slant(body, -slope)


def bent(*pieces):
    """The statue's coat as the Grappler stoops: G.coat()."""
    for p in pieces:
        p.bend("X", 41, 0.125, 0.235, (0, 0.004, 0.170)).move(0, 0.0555, 0).grow(G.SIZE).move(-.018, 0, G.UP)


def round_arm(sleeve, s, way, much=1.0):
    """A statue's sleeve hangs beside the arm; here it is laid round it: the middle of each of its rings comes on to the bone. `s`, `way`: from the shoulder down the arm."""
    down = (sleeve.v - s) @ way
    at = np.linspace(down.min() + 0.02, down.max() - 0.03, 12)
    off = sleeve.v - s - np.outer(down, way)
    middle = np.array([(lambda q: (q.min(0) + q.max(0)) / 2)(off[np.abs(down - h) < 0.02]) for h in at])
    for k in range(3):
        sleeve.v[:, k] -= much * np.interp(down, at, np.convolve(np.pad(middle[:, k], 1, "edge"), (.25, .5, .25), "valid"))
    return sleeve


def coat_e():
    """The coat of 1940.129 tied up at the waist, without its cape and hood: shoulders like a shirt's. On it the hood of 1958.66, narrower and drawn far over the face."""
    body = G.cloth()
    body.cut((0, 0, 0.350), (0, 0, 1), deep=0.006).largest()
    x, y, z = body.v.T
    edge = np.interp(z, (0.225, 0.240, 0.285, 0.300, 0.318, 0.332, 0.345), (0.130, 0.098, 0.092, 0.080, 0.062, 0.038, 0.026))      # what stood on its shoulders is pressed flat
    angle, r = np.arctan2(x - 0.004, -(y - 0.010)), np.hypot(x - 0.004, (y - 0.010) * 1.35)
    share = np.where((r > edge) & (z > 0.225), (edge + 0.10 * (r - edge)) / np.maximum(r, 1e-6), 1.0)
    body.v[:, 0], body.v[:, 1] = 0.004 + (x - 0.004) * share, 0.010 + (y - 0.010) * share
    clay.ease(body, 10, only=smooth(0.228, 0.250, z) * smooth(0.045, 0.065, np.abs(x)) + smooth(0.288, 0.302, z) * smooth(0.065, 0.045, np.abs(x)))
    x, y, z = body.v.T
    slim = 1.0 - 0.30 * smooth(0.12, 0.17, z) * (1 - smooth(0.300, 0.322, z))
    tied = 1.0 - 0.17 * np.exp(-((z - 0.196) / 0.013) ** 2)       # drawn together by the cloth round its waist
    full = 1.0 + 0.07 * np.exp(-((z - 0.226) / 0.016) ** 2)       # and it bags over it
    body.v[:, 0] = 0.002 + (x * slim - 0.002) * tied * full
    body.v[:, 1] = 0.006 + (y - 0.006) * tied * full
    hem_of(body, 0.112, 0.0, 0.034, 1.3)
    neck = Piece([[0.004, 0.014, 0.338]], np.zeros((0, 3), dtype=int))
    bent(body, neck)
    for space in (.045, .050, .055):
        robed.room(body, G.JOINTS, space=space)
    n = neck.v[0]
    hood, dark = beak(0.5), mourners.dark_neck()
    low = 1.0 - 0.40 * smooth(0.010, -0.004, hood.v[:, 2])        # its cut edge stays inside the collar
    hood.v[:, 0], hood.v[:, 1] = hood.v[:, 0] * low, hood.v[:, 1] * low
    for p in (hood, dark):
        p.grow(1.10, 0.98, 1.17).grow(G.SIZE).turn("X", 20).turn("Z", -7).move(*n)
    behind = robed.nape(n, LEAN, (.150, .125, .100, .080, .060, .040, .000, -.040), (.040, .050, .062, .076, .090, .100, .112, .118), deep=0.008, seed=2.0)
    return clay.one_skin(body, hood, dark, behind), clay.one_skin(hood, behind), body, n


def coat_f():
    """The same coat the other way round, long at its left side, and Saint Jerome's cloak over head and shoulders in one piece with it."""
    body = G.cloth().mirror()
    body.cut((0, 0, 0.336), (0, 0, 1), close="dead_cloth", deep=0.004).largest()       # it shows a little in the cloak's back
    x, y, z = body.v.T
    slim = 1.0 - 0.27 * smooth(0.12, 0.17, z) * (1 - smooth(0.270, 0.300, z)) - 0.30 * smooth(0.270, 0.300, z)
    body.v[:, 0] = x * slim
    hem_of(body, 0.098, 0.24, 0.026, 2.1)
    over = shawl(wide=1.55).grow(1.13, 1.08, 1.10).move(0.004, 0.014, 0.338)
    over.v[:, 1] += 0.010 * smooth(0.330, 0.290, over.v[:, 2])
    turn = Piece([[0.004, 0.014, 0.338]], np.zeros((0, 3), dtype=int))
    over.bend("X", -19, 0.322, 0.352, (0.004, 0.014, 0.338))
    whole = clay.one_skin(body, over).largest()
    bent(whole, body, over, turn)
    robed.room(whole, G.JOINTS)
    s = np.array(G.JOINTS["shoulder"])
    whole = clay.one_skin(whole, clay.egg(s + (-.045, .010, -.005), (.080, .072, .078), "dead_cloth"))              # its left shoulder, on which the cloak lies
    clay.ease(whole, 14, only=smooth(0.135, 0.090, np.linalg.norm(whole.v - s - (-.045, .010, -.005), axis=1)))
    return whole, over, body, turn.v[0]


def grappler_tone(low, high, mid=0.5, seed=3):
    def pale(v):
        z, cloud = v[:, 2] / 1.74, noise(v, 0.16, seed)
        return mid + high * smooth(0.62, 0.92, z + 0.2 * (cloud - 0.5)) - low * (1 - smooth(0.36, 0.64, z + 0.2 * (cloud - 0.5)))
    return pale


def grappler(name):
    """Coat with its headgear, sleeves, hands and legs on the bones of grappler_d."""
    j = G.JOINTS
    e = name[-1] == "e"
    cloth, hood, body, neck = coat_e() if e else coat_f()
    w = Robed(name, j, G.THICK, G.SKIRT, more=robed.cuffs(j, G.MOUTH))
    under = {}

    def hang(points, names, weight, few):
        """As on grappler_d: what is over the collar goes with the head, the shoulders a little with the arms."""
        far = (points - neck) @ LEAN
        if e:
            share = (robed.nearest(points, hood, body) == 0) * smooth(-0.03, 0.07, far)
        else:
            share = smooth(-0.10, 0.10, far) * smooth(0.36, 0.20, np.linalg.norm(points - neck - LEAN * 0.10, axis=1))      # one cloth: it gives way more slowly
        names, weight = robed.thighs(weight, names, points, j, .90, most=0.85)
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            weight = robed.limb(weight, names, points, np.array(j["shoulder"]) * (flip, 1, 1), "arm" + side, 0.22, 0.55 if e else 0.62, up=(0.3 * flip, 0, 1.0), above=-0.03 if e else -0.12)
        return names + ["head"], np.concatenate([weight * (1.0 - share)[:, None], share[:, None]], 1)

    def bends(v):
        return 1.0 - smooth(0.10, 0.24, np.linalg.norm(v - neck, axis=1))

    def pale(v):
        base = grappler_tone(*((0.12, 0.05, 0.43) if e else (0.20, 0.20, 0.40)), seed=3 if e else 8)(v)
        if e:                                                    # another hood than the coat: dark, and the coat's shoulders are bleached
            return base - 0.20 * (robed.nearest(v, hood, body) == 0)
        return base + 0.13 * smooth(-0.32, -0.12, (v - neck) @ LEAN)
    fine = lambda v: smooth(1.00, 1.30, v[:, 2]) * (1.0 - 0.6 * smooth(0.0, 0.25, v[:, 1]))
    coat = w.shell(cloth, 2960 if e else 3480, voxel=0.0065, fine=fine, hems=True, hang=remember(under, hang), pale=pale, rounds=bends)
    if e:
        coat.stuff = "dead_linen"
        trunk = unit(np.array(j["neck"]) - np.array(j["hips"]))
        ahead = np.array([0.0, -trunk[2], trunk[1]])
        band = loop_on(body, (.0, .100, .985), (.20, .100, .985), ahead, 0.007, reach=5.0)      # round its waist, two turns of a cloth
        t = 2 * np.pi * np.arange(len(band)) / len(band)
        sash = [tube(band + trunk * (off + 0.010 * np.sin(k * t + off * 99))[:, None], wide + 0.004 * np.sin(5 * t + k), flat=0.42 + 0.08 * np.sin(4 * t + k), round_it=16, kind="dead_cloth", level=trunk)
                for off, wide, k in ((-.024, .026, 2), (.022, .028, 3), (.0, .021, 1))]
        tree, rear = tree_of(body), np.where(band[:, 1] > np.median(band[:, 1]), np.abs(band[:, 0] + .11), 9.0)
        knot = band[rear.argmin()] + (0, .016, 0)
        sash.append(clay.egg(knot, (.040, .030, .046), "dead_cloth"))
        for lean, long in ((-.16, .30), (.10, .22)):             # its two ends hang down behind
            line = []
            for s in np.linspace(0, 1, 26):
                x, z = knot[0] + lean * s * long + 0.010 * math.sin(7 * s + lean * 9), knot[2] - s * long
                hit = tree.ray_cast(Vector((x, .9, z)), Vector((0, -1, 0)), 1.0)[0]
                line.append((x, (hit[1] if hit is not None else knot[1]) + .016, z))
            line = np.array(line)
            for _k in range(6):
                line[1:-1, 1] = np.maximum(line[1:-1, 1], 0.25 * line[:-2, 1] + 0.5 * line[1:-1, 1] + 0.25 * line[2:, 1])
            sash.append(tube(line, np.interp(np.linspace(0, 1, 26), (0, .15, .9, 1), (.016, .036, .046, .030)), closed=False, flat=np.full(26, .26), round_it=14, kind="dead_cloth"))
        tie = clay.one_skin(*sash)
        slung = loop_on(clay.one_skin(body, clay.egg(np.array(j["shoulder"]) * (-1, 1, 1), (.06, .06, .07), "dead_cloth")), (-.135, -.085, 1.350), (.205, .055, 1.030), ahead, 0.026, slack=0.015, reach=7.0)
        w.shell(coil(slung), 620, voxel=0.0042, bones=robed.TRUNK, soft=0.10, hang=lies_on(under, 12), pale=lambda v: 0.36 + 0.14 * noise(v, 0.05, 6), rounds=2).stuff = "dead_linen"
        w.shell(tie, 360, voxel=0.0050, bones=robed.TRUNK, soft=0.05, hang=lies_on(under, 2), pale=lambda v: np.full(len(v), 0.30), rounds=1)
    paw = G.arm()[1]
    shin = G.leg()
    shin.cut((0, 0, 0.72), (0, 0, 1), close="dead_skin").largest()          # these coats lie nearer: no room there for the end of a thigh
    tone = grappler_tone(*((0.10, 0.10, 0.50) if e else (0.20, 0.10, 0.40)), seed=5)
    s, way = np.array(j["shoulder"]), unit(np.array(j["wrist"]) - np.array(j["shoulder"]))
    if e:
        short = G.open_sleeve()                                  # torn off at the shoulder: a stump of it is left
        drapery.hem(short, -0.046, wall=0.0022, deep=0.012).largest()
        mourners.rags(short, -0.046, 0.0, 0.007, seed=1.0)
        short.grow(G.SIZE * 0.94, G.SIZE * 0.86, G.SIZE * 1.20).turn("Z", 6)
        round_arm(clay.aim(short, way, (-1.0, 0.0, 0.0)).move(*(s + (0.0, 0.0, 0.020))), s, way)
        long = G.open_sleeve().grow(G.SIZE * 0.80, G.SIZE * 0.74, G.SIZE * 1.52).turn("Z", 6)
        clay.aim(long, way, (-1.0, 0.0, 0.0)).move(*(s + (0.0, 0.0, 0.035)))
        arm = bare_arm(j, curl=(12, 20, 16), thumb=(8, 16, 14))
        w.shell(short, 260, voxel=0.0065, bones=("arm.L",), soft=0.05, pale=lambda v: tone(v) + 0.16).stuff = "dead_linen"
        w.shell(arm, 840, bones=("arm.L", "forearm.L", "hand.L", "fingers.L"), soft=0.020, rounds=1)
        long, right = long.mirror(), paw.copy().mirror()
        long.v[:, 0] += 0.045 * smooth(0.98, 1.24, long.v[:, 2])
        w.shell(long, 560, voxel=0.0065, bones=("arm.R", "forearm.R"), soft=0.05, pale=tone, hang=robed.in_cuff(j, ".R", G.MOUTH)).stuff = "dead_linen"
        w.shell(right, 600, bones=("forearm.R", "hand.R", "fingers.R"), soft=0.012, rounds=1)
    else:
        # its left sleeve is torn off above the elbow's height, the right one hangs over the wrist
        for side, flip in ((".R", -1.0), (".L", 1.0)):
            one = G.open_sleeve()
            if flip > 0:
                drapery.hem(one, -0.062, wall=0.0022, deep=0.009).largest()
                mourners.rags(one, -0.062, 0.0, 0.006, seed=1.0)
            one.grow(G.SIZE * 1.00, G.SIZE * 0.90, G.SIZE * (1.28 if flip > 0 else 1.45)).turn("Z", 6)
            clay.aim(one, way, (-1.0, 0.0, 0.0)).move(*(s + (0.0, 0.0, 0.020)))
            if flip > 0:
                round_arm(one, s, way)
            if flip < 0:
                one.mirror()
                one.v[:, 0] += 0.045 * smooth(0.98, 1.24, one.v[:, 2])
            w.shell(one, 620 if flip < 0 else 420, voxel=0.0065, bones=("arm" + side, "forearm" + side), soft=0.05, pale=lambda v, more=0.12 * (flip > 0): tone(v) + more, hang=robed.in_cuff(j, side, G.MOUTH))
            if flip > 0:
                w.shell(bare_arm(j, curl=(18, 26, 20), thumb=(10, 14, 12)), 800, bones=("arm" + side, "forearm" + side, "hand" + side, "fingers" + side), soft=0.020, rounds=1)
            else:
                w.shell(paw.copy().mirror(), 600, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1)
    for side in (".L", ".R"):
        w.shell(shin, 405, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.03, rounds=1, dim=lambda v: smooth(0.57, 0.66, v[:, 2]))
        shin = shin.copy().mirror()
    return w


# ------------------------------------------------------------------------------------------------ the Diver
SPLIT = -103.0                                                   # one more slit, at its right side, between the chains 4 and 5 of the robe: in the dive this wing is torn, the other whole


class Strips(D.Skirt):
    """The Diver's robe slit at its right side too: what lies before that slit goes with the chain before it, what lies behind it with the one behind it."""

    def weights(self, points, near=None):
        much, out = super().weights(points, near)
        near = points if near is None else near
        turned = np.degrees(np.arctan2(near[:, 0], -near[:, 1]))
        open_ = 1.0 - smooth(.40, .62, points[:, 2])
        for where, ahead, behind in ((SPLIT, 4, 3),):
            off = np.abs(turned) - abs(where)
            zone = open_ * (1.0 - smooth(18.0, 40.0, np.abs(off))) * (np.sign(turned) == np.sign(where))
            for j in range(self.parts):
                both = out[:, ahead, j] + out[:, behind, j]
                out[:, ahead, j] += (both * (off < 0) - out[:, ahead, j]) * zone
                out[:, behind, j] += (both * (off >= 0) - out[:, behind, j]) * zone
        return much, out


def tatters(p):
    """The hem torn: wedges out of it, no two alike, one of them long. In the dive the robe must stay two wings, so none goes higher than the knee."""
    cuts = [(98, .17, .045), (SPLIT, .46, .030), (20, .20, .070), (60, .26, .050), (130, .24, .070), (156, .17, .050), (-150, .21, .060), (-124, .15, .045), (-74, .27, .055), (-12, .17, .055)]
    tools = [D.blade(lambda z, a=a, h=h: a + 5.0 * math.sin(z * 17.0 + a), -0.1, h, (w * 1.25, .012)) for a, h, w in cuts]
    p = clay.one_skin(p, *tools, how="DIFFERENCE").largest()
    p = clay.outside(p, 0.0050)                                  # evenly meshed: the slivers along the cuts would fold over when it is thinned out
    return clay.ease(p, 2, only=smooth(0.62, 0.50, p.v[:, 2]))


def mantle():
    """The short cloak of 1958.67, thrown over both shoulders, its edge deep at its left and short at its right; the head cut off and the hands under it."""
    p = clay.statue("1958_67")
    p.cut((0, 0, 0.3375), (0, 0, 1), close="dead_cloth").largest()
    slope, rise = 0.42, 0.95                                     # and shorter before than behind: his hand lies on his breast
    p.cut((0, 0, 0.2800), (-slope, -rise, -1.0), close="dead_dark", deep=0.006).largest()
    x, y, z = p.v.T
    edge = 0.2800 - slope * x - rise * y
    p.v[:, 2] -= (0.004 * np.sin(x * 210.0 + 1.0) + 0.0035 * np.sin(np.arctan2(x, -y) * 9.0)) * (1.0 - smooth(0.0, 0.018, z - edge))
    p.v[:, 0] = (p.v[:, 0] + 0.002) * (0.95 + 0.22 * smooth(0.330, 0.285, p.v[:, 2])) + 0.002
    p.v[:, 1] = p.v[:, 1] * np.where(p.v[:, 1] < 0, 0.80, 1.04) - 0.001
    p = D.drawn_out(p)
    x, y, z = p.v.T
    top, low = z.max(), z.max() - 0.13                           # where the statue's head was cut off its shoulders are flat: they fall away from the neck again, and the cloth stands up round it
    off = np.hypot(x, 1.25 * (y - 0.01))
    falls = top + 0.045 * smooth(0.115, 0.060, off) - 0.62 * np.maximum(off - 0.085, 0.0)
    p.v[:, 2] = np.where(z > low, low + (z - low) * np.maximum(falls - low, 0.03) / (top - low), z)
    print("crowd: the mantle's upper edge at %.3f m" % top)
    return clay.ease(p, 6, only=smooth(low, low + 0.05, p.v[:, 2]))


def drawn_hood(p):
    """The hood of the statue drawn far over the face: beak() for the whole statue of 1958.66."""
    y, z = p.v[:, 1].copy() - 0.008, p.v[:, 2].copy() - 0.330
    front = smooth(-0.006, -0.046, y) * smooth(0.012, 0.050, z)
    p.v[:, 1] -= 0.0165 * front
    p.v[:, 2] += -0.0150 * front * smooth(0.030, 0.062, z)
    return p


def robe_e():
    p = D.drawn_out(drawn_hood(D.without_arms(D.without_tail(mourners.hollowed()))))
    p = D.lined(D.room(D.nape(D.shoulders(p))).largest())
    p = clay.one_skin(p, D.blade(D._slit, -0.1, D.CEILING + 0.02, (0.022, 0.013)), D.blade(lambda z: D.VENT, -0.1, 0.68, (0.022, 0.013)), how="DIFFERENCE").largest()
    p = tatters(mourners.rags(p, D.HEM, 0.30, 0.030, 2.4))
    p.v[:, 2] = np.maximum(p.v[:, 2], 0.030)
    return p


def veil(coat, high=1.800, low=0.60):
    """Instead of the hood's long thin tail a wide old cloth, sewn to the crown behind: it hangs over the back down to the knees, wider than he is, and in the dive it flies.
    In folds along its length, its end torn in two."""
    tree = tree_of(coat)
    many, rows = 72, 84
    z = np.linspace(high, low, rows)
    t = np.linspace(-1.0, 1.0, many)
    middle = np.interp(z, (low, 1.24, 1.70, high), (0.010, 0.012, 0.018, 0.022))
    wide = np.interp(z, (low, .80, 1.10, 1.45, 1.62, 1.74, high), (.165, .185, .180, .150, .100, .072, .058))
    far = smooth(0.05, 0.45, high - z)
    x = middle[:, None] + wide[:, None] * t[None] * (1.0 + 0.05 * np.sin(z * 14.0))[:, None] + (0.012 * np.sin((high - z) * 9.0) * far)[:, None]
    y = np.empty_like(x)
    for i in range(rows):
        for k in range(many):
            hit = tree.ray_cast(Vector((x[i, k], 0.6, z[i])), Vector((0.0, -1.0, 0.0)), 0.62)[0]
            y[i, k] = hit[1] if hit is not None else np.nan
    y = np.where(np.isnan(y), np.nanmin(y, axis=1, keepdims=True), y)
    lies = np.maximum.accumulate(y, axis=0)                      # from the crown down it never falls back under the shoulders
    for _k in range(24):
        lies = np.maximum(lies, y)
        for axis in (0, 1):
            n = lies.shape[axis]
            up, down = (np.take(lies, np.clip(np.arange(n) + d, 0, n - 1), axis=axis) for d in (-1, 1))
            lies = 0.25 * up + 0.5 * lies + 0.25 * down
    lies = np.maximum(lies, y) + 0.001 + 0.011 * smooth(0.02, 0.14, high - z)[:, None]      # its upper edge is sewn on: it goes into the hood
    way = t + 0.22 * np.sin(2.3 * t + 0.8) + 0.10 * np.sin(5.1 * t)      # few folds, no two alike: evenly pleated it looked like a fish's tail
    folds = 0.0120 * np.cos(way[None] * 7.5 + 1.6 * np.sin(z * 3.1)[:, None] + 0.6) + 0.0055 * np.sin(way[None] * 17.0 + z[:, None] * 4.0) * (0.5 + 0.5 * np.sin(z[:, None] * 5.3 + 2.0 * t[None]))
    lies = lies + (folds + 0.012) * far[:, None] + (0.016 * (1.0 + np.sin((high - z) * 11.0)) * far)[:, None]
    drop = np.minimum(np.abs(t - 0.18) / 0.30, 1.0)              # the tear in its end, and the rags beside it
    slit = np.minimum(np.abs(t + 0.42) / 0.13, 1.0)
    long = 1.0 - (0.36 * (1.0 - drop) + 0.20 * (1.0 - slit) + 0.07 * (0.5 + 0.5 * np.sin(t * 19.0)) + 0.24 * smooth(0.3, 1.0, t) + 0.12 * smooth(-0.35, -0.50, t))
    fall = (high - z[:, None]) * (1.0 + (long[None] - 1.0) * smooth(0.55, 1.0, (high - z) / (high - low))[:, None])
    front = np.stack([x, lies - 0.0045, high - fall], -1)
    back = np.stack([x, lies + 0.0045, high - fall], -1)
    v = np.concatenate([front.reshape(-1, 3), back.reshape(-1, 3)])
    n, f = rows * many, []
    for i in range(rows - 1):
        for k in range(many - 1):
            p, q = i * many + k, (i + 1) * many + k
            f += [(p, q, p + 1), (p + 1, q, q + 1), (n + p, n + p + 1, n + q), (n + p + 1, n + q + 1, n + q)]
    edge = [k for k in range(many)] + [i * many + many - 1 for i in range(1, rows)] + [(rows - 1) * many + k for k in range(many - 2, -1, -1)] + [i * many for i in range(rows - 2, 0, -1)]
    for p, q in zip(edge, edge[1:] + edge[:1]):
        f += [(p, q, n + p), (q, n + q, n + p)]
    return mourners.outward(Piece(v, f, "dead_cloth"))


def torn(piece):
    """How much of a skin is out of order after thinning: (edges that have not two sides and triangles that are there twice, slivers folded over)."""
    edges = np.sort(np.concatenate([piece.f[:, [0, 1]], piece.f[:, [1, 2]], piece.f[:, [2, 0]]]), 1)
    count = np.unique(edges, axis=0, return_counts=True)[1]
    double = len(piece.f) - len(np.unique(np.sort(piece.f, 1), axis=0))
    way, (a, b) = clay.faces(piece), clay.pairs(piece)
    return int((count != 2).sum()) + double, int(((way[a] * way[b]).sum(1) < -0.985).sum())


def without_fins(piece):
    """Two triangles on the same three corners, back to back, are a fin without thickness: both go, and what is beside them stays closed."""
    for _k in range(4):
        _u, which, count = np.unique(np.sort(piece.f, 1), axis=0, return_inverse=True, return_counts=True)
        keep = count[which.reshape(-1)] == 1
        if keep.all():
            break
        piece.f, piece.k = piece.f[keep], piece.k[keep]
    return piece.largest()


class Open(Worn, D.Open):
    """With many tears in the hem the thinning folds slivers over: several numbers of triangles are tried, and the cleanest is kept."""

    def _few(self, s):
        full, tries = s.triangles, []
        for less in (0, 24, 60, 96, 140, 190) if full > 1000 else (0, 10, 24):
            s.triangles = full - less
            few = without_fins(super()._few(s))
            tries.append((*torn(few), less, few))
            if tries[-1][:2] == (0, 0):
                break
        s.triangles = full
        best = min(tries, key=lambda t: t[:3])
        print("crowd: %s: open edges and doubles, folded slivers, triangles left out: %s of %s" % (self.name, best[:3], [t[:3] for t in tries]))
        return best[3]


def two_sleeves(coat, left, right):
    """D.sewn() for two sleeves that are not alike."""
    made = clay.one_skin(coat, left, right).largest()
    body, arms = D.Near(coat.v), D.Near(np.concatenate([left.v, right.v]))

    def where(points):
        off, far = body(points)[1], arms(points)[1]
        return 1.0 - smooth(0.012, 0.060, np.maximum(off, far)), off / np.maximum(off + far, 1e-6)
    clay.ease(made, 26, only=where(made.v)[0])
    return made, where


def hung(much):
    """The Diver's left sleeve that hangs so deep at its mouth."""
    kept, D.HANG = D.HANG, much
    try:
        return D.sleeve()
    finally:
        D.HANG = kept


def diver(name):
    """Robe torn to strips, mantle, a wide veil, one sleeve deep and one narrow, on the bones of diver_d."""
    skirt = Strips("robe", "hips", [[(math.cos(math.radians(a)) * r * wide, math.sin(math.radians(a)) * r * deep, z) for z, r in ((.985, .92), (.545, 1.0), (.115, 1.02))]
                                    for a, wide, deep in ((250, .150, .130), (303, .150, .130), (417, .160, .130), (483, .160, .130), (577, .150, .130))],
                   D.LEGS, [(0, 1, .165), (1, 2, .52), (2, 3, .36), (3, 4, .50)], form=9.0, calm=2.4, bend=85.0, open_=[(.10, -1, 0)] * 5, flat=.064, beyond=.050)      # its places are SKIRT's
    w = Open(name, D.JOINTS, D.THICK, skirt, *D.CLOTHS[1:])
    left, goes_left = hung(0.225)
    right, goes_right = hung(0.085)
    right.mirror()
    goes = np.concatenate([goes_left, goes_right])
    bare = robe_e()
    over = mantle()
    dressed = clay.one_skin(bare, over).largest()
    coat, where = two_sleeves(dressed, left, right)
    tubes, cape = D.Near(np.concatenate([left.v, right.v])), D.Near(over.v)
    robe_ = D.Near(bare.v)
    neck, S = np.array(D.JOINTS["neck"]), D.S

    def caped(points):
        """How much of a corner is mantle."""
        a, b = cape(points)[1], robe_(points)[1]
        return b / np.maximum(a + b, 1e-6) * smooth(1.20, 1.26, points[:, 2]) * smooth(1.70, 1.66, points[:, 2])

    def pale(v):
        z, cloud = v[:, 2] / 2.0, noise(v, 0.16, 5)
        base = 0.46 + 0.20 * smooth(0.60, 0.80, z + 0.16 * (cloud - 0.5)) - 0.22 * (1 - smooth(0.02, 0.45, z + 0.2 * (cloud - 0.5)))
        return base + 0.24 * caped(v) * smooth(0.35, 0.65, cloud + 0.25) - 0.20 * smooth(1.70, 1.76, v[:, 2])      # the mantle bleached, the hood dark

    def hang(points, names, weight, few):
        """diver_d's own, with the mantle: it lies on the shoulders and goes with the upper arms."""
        inner = robed.settle(few, points.copy(), 5, 0.8)
        much, share = skirt.weights(points, inner)
        much = much * (1.0 - (1.0 - smooth(0.05, 0.10, np.hypot(points[:, 0], points[:, 1]))) * smooth(0.90, 0.97, points[:, 2]))
        turned = np.degrees(np.arctan2(points[:, 0], -points[:, 1])) - D._slit(points[:, 2])
        much = much * (1.0 - 0.85 * (1.0 - smooth(8.0, 34.0, np.abs(turned))) * smooth(0.80, 0.97, points[:, 2]))
        weight = np.concatenate([weight * (1.0 - much)[:, None], share.reshape(len(points), -1) * much[:, None]], 1)
        names = names + [skirt.bone(k, j) for k in range(skirt.count) for j in range(skirt.parts)]
        cloak = caped(points)
        chest = names.index("chest")
        weight = weight * (1.0 - cloak)[:, None]
        weight[:, chest] += cloak
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            plain = robed.limb(weight.copy(), names, points, S * (flip, 1, 1), "arm" + side, 0.20, 0.50, up=(0.4 * flip, 0, 1.0))
            weight = plain if weight.shape[1] == plain.shape[1] else np.concatenate([weight, np.zeros((len(points), 1))], 1)
            covers = robed.limb(weight.copy(), names, points, S * (flip, 1, 1) + (0.02 * flip, 0, -0.05), "arm" + side, 0.34, 0.72, up=(1.0 * flip, 0, 0.35), above=-0.13)
            weight = plain * (1.0 - cloak)[:, None] + covers * cloak[:, None]
        front = smooth(0.02, -0.05, points[:, 1])
        up = points[:, 2] - (neck[2] + 0.055 - 0.050 * front)
        head = smooth(-0.045, 0.045, up)
        weight = np.concatenate([weight * (1.0 - head)[:, None], head[:, None]], 1)
        names = names + ["head"]
        arm = where(points)[1]
        own = goes[tubes(points)[0] % len(goes)]
        weight = weight * (1.0 - arm)[:, None]
        for bone, column in (("chest", 0), ("arm", 1), ("forearm", 2), ("bag", 3)):
            for side, here in ((".L", points[:, 0] > 0), (".R", points[:, 0] <= 0)):
                one = bone if bone == "chest" else bone + side
                if one not in names:
                    names, weight = names + [one], np.concatenate([weight, np.zeros((len(points), 1))], 1)
                weight[:, names.index(one)] += own[:, column] * arm * here
        return names, weight

    def bends(v):
        return np.maximum(where(v)[0], (1.0 - smooth(0.03, 0.10, np.abs(v[:, 2] - neck[2] - 0.03))) * (np.hypot(v[:, 0], v[:, 1]) < 0.17))

    def fine(v):
        inner = np.hypot(v[:, 0], v[:, 1]) < 0.105
        return np.clip(0.45 + 0.55 * smooth(1.45, 1.70, v[:, 2]) - 0.45 * (v[:, 2] < D.CEILING + 0.01) * inner, 0.0, 1.0)

    w.shell(coat, 5000, fine=fine, bones=robed.TRUNK, soft=0.045, hang=hang, pale=pale, rounds=bends).lined = True
    hand, shin, strip = D.paw(), D.leg(), veil(coat)
    for side in (".L", ".R"):
        w.shell(hand, 480, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1).lined = False
        w.shell(shin, 300, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.03, rounds=1).lined = False
        hand, shin = (p.copy().mirror() for p in (hand, shin))

    def flies(points, names, weight, few):
        much, share = D.TAIL.weights(points)
        return ["head"] + [D.TAIL.bone(0, j) for j in range(2)], np.concatenate([1.0 - much[:, None], share[:, 0] * much[:, None]], 1)
    cloth = w.shell(strip, 420, bones=(), hang=flies, pale=lambda v: 0.20 + 0.16 * noise(v, 0.12, 2), rounds=1)
    cloth.lined = False
    return w


# ------------------------------------------------------------------------------------------------ the hatchlings
class Cloaked(Worn, H.Cloaked):
    pass


def torn_hem(long, tears, waves, seed):
    """How far down the slope behind the rump the cloth ends (hatchling_d.hem). `long`: ((x, metres), ...); `tears`: (where, how deep, half as wide)."""
    def hem(x):
        worn = waves * (.5 + .5 * np.sin(x * 37.0 + seed)) + .4 * waves * np.sin(x * 88.0 + 2.0 * seed)
        for off, deep, wide in tears:
            worn = np.maximum(worn, deep * (1.0 - np.abs(x - off) / wide))
        return np.interp(x, *zip(*long)) - worn
    return hem


def cloak(body, hem, left, right, front=-.322, sway=0.0, full=0.10, stream=1.2):
    """hatchling_d.cloak() for other cloth: `body`: a statue without head and hands, about as wide as 1940.128. `left`, `right`: how high the edge hangs at its sides,
    from y -.34 to .80 (as in hatchling_d); `front`: where it ends before the breast; `stream`: how much longer than the statue's its skirt is behind."""
    neck = Piece([[0.006, 0.000, 0.322]], np.zeros((0, 3), dtype=int))
    x, y, z = body.v.T
    middle = smooth(0.08, 0.13, z) * (1 - smooth(0.300, 0.325, z))
    body.v[:, 1] = y + (mourners.squeeze(y, -0.026, 0.12) - y) * middle
    for p in (body, neck):
        z = p.v[:, 2]
        p.v[:, 2] = np.where(z < 0.165, 0.165 - (0.165 - z) * stream, np.where(z > 0.235, 0.235 + (z - 0.235) * 0.80, z))
        p.bend("X", 50, 0.105, 0.235, (0, 0.010, 0.158)).turn("X", 44, (0, 0.010, 0.158)).grow(H.SIZE).move(-.030, 1.1623 - 1.0, .015)
    x, y, z = body.v.T
    sides = smooth(.40, .22, y)
    body.v[:, 2] = np.where(z < .47, .47 - (.47 - z) * (1.0 + (.75 + .40 * smooth(.17, -.03, y)) * sides), z)
    body.v[:, 0] = x * (1.02 + full * smooth(.45, .25, body.v[:, 2]) * sides)
    for s in (1.0, -1.0):                                        # its shoulders and the upper arms fill it out
        a, b = H.SHOULDER * (s, 1, 1), H.ELBOW * (s, 1, 1)
        way = (b - a) / H.UPPER
        share = np.clip((body.v - a) @ way, 0.0, .13)
        off = body.v - a - share[:, None] * way
        far_ = np.linalg.norm(off, axis=1)
        push = .014 * np.logaddexp(0.0, (.088 - far_) / .014) * smooth(.05, .10, s * body.v[:, 0])
        body.v += off / np.maximum(far_, 1e-6)[:, None] * push[:, None]
    field = H.Field((-.36, -.48, .02), (.36, .86, .80), .006)
    x, y, z = field.axes()
    far = field.of(body)
    half = smooth(-.05, .05, x)
    wave_ = .010 * np.sin(y * 47.0 + 2.0 * half + sway) + .006 * np.sin(y * 103.0 + 1.0 + sway)
    ys = (-.34, -.20, -.05, .07, .18, .28, .41, .54, .65, .80)
    low = wave_ + half * np.interp(y, ys, left) + (1 - half) * np.interp(y, ys, right)
    roof = np.interp(y, (-.215, -.185, -.10, .10, .25, .44, .90), (1.0, .440, .420, .400, .405, .595, 1.2)) + .9 * x * x
    inside = np.maximum(np.maximum(H.blur(far, 8) + .022, far + .013), z - roof)
    inside = np.minimum.accumulate(inside[:, :, ::-1], axis=2)[:, :, ::-1]
    edge = front + .014 * np.sin(x * 21.0 + .5 + sway) + .006 * np.sin(x * 60.0) - .05 * smooth(.48, .30, z)
    tool = np.minimum(np.minimum(inside, z - low), np.minimum(y - edge, hem(x) - H.behind(x, y, z)))
    a, b = np.array([0.0, -.12, .50]), np.array([-.006, -.298, .398])
    t = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1] + (z - a[2]) * (b - a)[2]) / ((b - a) @ (b - a)), 0.0, 1.0)
    neck_ = np.sqrt((x - a[0] - t * (b - a)[0]) ** 2 + (y - a[1] - t * (b - a)[1]) ** 2 + (z - a[2] - t * (b - a)[2]) ** 2) - .055
    tool = np.maximum(tool, -neck_)
    return clay.one_skin(body, field.skin(tool), how="DIFFERENCE").largest(), neck.v[0]


def as_wide(p, low=-0.060, high=0.074):
    """Another statue made as wide at the shoulders as 1940.128, whose cloak lies well on the bones."""
    v = p.v[(p.v[:, 2] > 0.15) & (p.v[:, 2] < 0.31), 0]
    a, b = np.percentile(v, (1, 99))
    p.v[:, 0] = low + (p.v[:, 0] - a) * (high - low) / (b - a)
    return p


def calm(p, most=0.0025):
    """The edges of the scapular of 1940.129 stand out from its back like boards: what reaches farther out than the cloth round it is drawn in, up to `most`."""
    own = drapery.unroll(p, 0.045, 0.330)
    limit = drapery._soft(own.far, 16.0) + most
    a, r, mx, my = own.place(p.v)
    rim = own.at(a, p.v[:, 2], limit)
    new = np.where((r > rim) & (np.abs(a) > 70), rim + 0.15 * (r - rim), r) / np.maximum(r, 1e-6)
    p.v[:, 0], p.v[:, 1] = mx + (p.v[:, 0] - mx) * new, my + (p.v[:, 1] - my) * new
    return clay.ease(p, 4)


def sack(cloth, at, size, seed=2.0):
    """What it carried away from its house, tied up in a cloth and roped to its back."""
    a, h = np.meshgrid(np.linspace(0, 2 * np.pi, 96, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, 50)[1:-1])
    r = 1.0 + 0.055 * np.sin(5 * a + 1.5 * np.sin(2 * h + seed)) * np.cos(h) + 0.045 * np.sin(3 * a + 4 * h + seed) + 0.030 * np.sin(11 * a + 3 * h)
    r = r * (1.0 - 0.17 * np.exp(-((a - np.pi / 2 + 0.2 * h) / 0.10) ** 2) - 0.17 * np.exp(-((a - 3 * np.pi / 2 - 0.2 * h) / 0.10) ** 2) - 0.13 * np.exp(-(h / 0.11) ** 2))      # the rope cuts in
    v = np.stack([np.cos(h) * np.cos(a) * r, np.cos(h) * np.sin(a) * r, np.sin(h) * r], -1).reshape(-1, 3)
    v = np.vstack([v, [0, 0, -1.0], [0, 0, 1.0]])
    n, many = h.shape
    f = [(j * many + k, j * many + (k + 1) % many, (j + 1) * many + k) for j in range(n - 1) for k in range(many)]
    f += [(j * many + (k + 1) % many, (j + 1) * many + (k + 1) % many, (j + 1) * many + k) for j in range(n - 1) for k in range(many)]
    f += [(k, n * many, (k + 1) % many) for k in range(many)] + [((n - 1) * many + k, (n - 1) * many + (k + 1) % many, n * many + 1) for k in range(many)]
    ball = mourners.outward(Piece(v, f, "dead_cloth"))
    s = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    rope = [tube(np.stack([np.cos(s), np.zeros(120), np.sin(s)], 1) * 0.90, 0.052, lobes=3, lay=0.42), tube(np.stack([np.cos(s), np.sin(s), 0.06 * np.sin(2 * s)], 1) * 0.95, 0.052, lobes=3, lay=0.42)]
    ears = [clay.egg((0.24 * k, -0.10 * k, 0.98), (.30, .13, .20), "dead_cloth").turn("Y", 20.0 * k, (0, 0, 1.0)) for k in (-1, 1)]
    made = clay.one_skin(ball, *rope, *ears)
    made.v *= np.asarray(size, dtype=float)
    return made.turn("Z", 17).turn("X", -9).move(*at)


def tie_down(cloth, at, wide):
    """The rope that holds it: from the back round under the breast."""
    ring = loop_on(cloth, np.array(at) + (-.05, .0, -.12), np.array(at) + (.05, .0, -.12), (0, 0, 1), 0.004, reach=7.0)
    return tube(finely(ring, 0.010), wide, lobes=3, lay=0.07, kind="dead_linen")


SMALL = {
    # name: statue, head and how it is set, edge of the cloak at its left and right, its hem behind
    "hatchling_e": dict(head="shawl", grow=(1.18, 1.02, 1.06), turn=(10, -7), put=(-.004, .012, -.105),
                        left=(.250, .190, .165, .165, .190, .210, .200, .130, .030, -.05), right=(.360, .345, .355, .385, .400, .375, .320, .230, .130, .03),
                        hem=((( -.30, .33), (-.10, .40), (.08, .52), (.25, .60)), ((-.13, .09, .022), (.03, .16, .018), (.16, .10, .016)), .026, 2.2), front=-.300, cloth=0.33, up=0.06, seed=11),
    "hatchling_f": dict(head="chaperon", grow=(1.22, 1.10, 1.10), turn=(13, 12), put=(.008, -.004, -.108),
                        left=(.345, .330, .345, .375, .380, .340, .270, .170, .060, -.05), right=(.320, .285, .280, .300, .310, .300, .250, .150, .040, -.05),
                        hem=(((-.30, .50), (-.12, .58), (.02, .50), (.16, .60), (.30, .50)), ((.015, .46, .060), (-.19, .10, .020), (.20, .12, .022)), .022, 4.0), front=-.330, cloth=0.62, up=0.14, seed=5),
    "hatchling_g": dict(head="beak", grow=(1.32, 1.04, 1.04), turn=(8, -10), put=(.004, .004, -.115),
                        left=(.335, .325, .345, .375, .395, .385, .350, .290, .220, .12), right=(.315, .300, .325, .365, .395, .390, .360, .300, .230, .14),
                        hem=(((-.30, .29), (0, .33), (.30, .27)), ((-.17, .10, .030), (-.05, .15, .026), (.06, .09, .020), (.16, .14, .028)), .034, 1.1), front=-.322, cloth=0.47, up=0.02, seed=7),
}


def pulled(cloth):
    """The cloak drawn to one side: the even pleats along its back are gone, a few broad folds run slantwise from its right shoulder. On four in a row the pleats of
    hatchling_d are what one knows again."""
    x, y, z = cloth.v.T
    back = smooth(-.20, -.08, y)
    clay.ease(cloth, 60, only=back)
    x, y, z = cloth.v.T
    out = cloth.v - np.stack([np.zeros(len(x)), y, np.full(len(x), .36)], 1)                   # away from the line along the inside of the trunk
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
    over = x * 1.0 - (y + .10) * .62
    fold = sum(high * np.exp(-((over - at + .012 * np.sin(y * 9.0)) / wide) ** 2) for at, wide, high in ((.13, .020, .015), (.03, .026, .020), (-.10, .022, .017), (-.21, .034, .023), (-.36, .026, .018)))
    cloth.v += out * (fold * back * smooth(.20, .34, z))[:, None]
    return cloth


def hatchling(name):
    """A cloak of its own on the bones of hatchling_d: other folds, another edge, another head."""
    how, letter = SMALL[name], name[-1]
    if letter == "e":
        body = clay.statue("1940_128").mirror().move(0.014, 0, 0)
        body.cut((0, 0, 0.335), (0, 0, 1)).largest()
    elif letter == "f":
        body = G.cloth()
        body.cut((0, 0, 0.330), (0, 0, 1)).largest()
        as_wide(calm(body))
    else:
        body = D.without_arms(D.without_tail(mourners.hollowed()))
        body.cut((0, 0, 0.325), (0, 0, 1)).largest()
        as_wide(body).mirror().move(0.014, 0, 0)
    cloth, neck = cloak(body, torn_hem(*how["hem"]), how["left"], how["right"], how["front"], sway=how["seed"])
    if letter == "e":
        pulled(cloth)
    head = {"shawl": lambda: shawl(low=0.289, slope=0.42, near=0.30), "chaperon": lambda: chaperon(ring=1.42), "beak": beak}[how["head"]]()
    if letter == "g":
        head.cut((0, 0, 0.0005), (0, 0, -1)).cut((0.012, 0, 0), (0.7, 0, -0.7)).cut((-0.032, 0, 0), (-0.7, 0, -0.7)).largest()
    under = [mourners.dark_neck().cut((0, 0, -0.006), (0, 0, -1), close="dead_dark")] if letter == "g" else []
    for p in (head, *under):
        p.grow(*how["grow"]).grow(H.SIZE).turn("X", how["turn"][0]).turn("Z", how["turn"][1]).move(*(neck + how["put"]))
    lip = [H.pad(np.array(H.PAD[0]), np.array(H.PAD[1]))] if letter == "g" else []
    round_ = [H.pad(H.SHOULDER * (s, 1, 1) + (.006 * s, .012, -.012), np.array((.074, .080, .080)), "dead_cloth") for s in (1.0, -1.0)]
    made = clay.one_skin(cloth, head, *under, *lip, *round_)
    w, lies = Cloaked(name, H.JOINTS, H.THICK, H.TAILS, H.FLAPS), {}

    def hang(points, names, weight, few):
        """As on hatchling_d."""
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            weight = robed.limb(weight, names, points, H.SHOULDER * (flip, 1, 1), "arm" + side, 0.20, 0.34, up=(0.5 * flip, 0, 1.0), above=-0.20)
        share = (robed.nearest(points, head, cloth) == 0) * smooth(-.175, -.235, points[:, 1])
        return names + ["head"], np.concatenate([weight * (1.0 - share)[:, None], share[:, None]], 1)

    def pale(v):
        cloud = noise(v, 0.16, how["seed"])
        z, down = v[:, 2] / 0.72 + 0.3 * (cloud - 0.5), H.behind(*v.T) + .10 * (cloud - .5)
        base = how["cloth"] + how["up"] * smooth(0.55, 0.95, z) - 0.20 * (1 - smooth(0.30, 0.68, z)) * smooth(.30, .15, v[:, 1]) - 0.22 * smooth(.20, .46, down)
        return base + {"e": 0.16, "f": -0.30, "g": 0.0}[letter] * (robed.nearest(v, head, cloth) == 0)

    def dirt(v):
        return 0.45 - 0.5 * smooth(.30, .12, v[:, 1] + .10 * (noise(v, 0.10, 5) - .5))

    def fine(v):
        return np.clip(0.55 + 0.45 * smooth(-.16, -.24, v[:, 1]), 0, 1)
    w.shell(made, 1700 if letter != "g" else 1420, voxel=0.0065, fine=fine, hems=True, hang=remember(lies, hang), pale=pale)
    if letter == "g":
        tree, x, y = tree_of(cloth), -.030, .035
        top = tree.ray_cast(Vector((x, y, 1.5)), Vector((0, 0, -1)), 2.0)[0][2]
        load = sack(cloth, (x, y, top + .028), (.150, .108, .072))
        rope = tie_down(cloth, (x, y, top), .0085)
        w.shell(clay.one_skin(load, rope), 290, voxel=0.0050, bones=robed.TRUNK, soft=0.08, hang=lies_on(lies, 12), pale=lambda v: 0.56 + 0.12 * noise(v, 0.06, 4), rounds=2).stuff = "dead_linen"
    sleeve, paw = H.arm()
    shin = H.leg()
    if letter == "f":                                            # its sleeves are gone
        paw = bare_foreleg()
    for side in (".L", ".R"):
        if letter == "f":
            w.shell(paw, 600, bones=("arm" + side, "forearm" + side, "hand" + side, "fingers" + side), soft=0.014, rounds=1, fine=lambda v: smooth(-.24, -.33, v[:, 1]), pale=lambda v: 0.5 - 0.16 * smooth(.30, .55, v[:, 2]))
        else:
            w.shell(sleeve, 170, voxel=0.0065, bones=("arm" + side, "forearm" + side), soft=0.045, pale=lambda v: pale(v) - .06)
            w.shell(paw, 440, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1, fine=lambda v: smooth(-.24, -.33, v[:, 1]))
        w.shell(shin, 280, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.022, rounds=1, fine=lambda v: smooth(.20, .10, v[:, 2]) * smooth(.30, .40, v[:, 1]), pale=dirt, dim=H.lost)
        sleeve, paw, shin = (p.copy().mirror() for p in (sleeve, paw, shin))
    return w


# ------------------------------------------------------------------------------------------------ at night, for make/look_night.py: the group "crowd"
SCENES = (
    # (who, x, y, turned, clip, second, height). 1: three Grapplers on sections 5 and 4, at 4, 7 and 11 m from an eye at (0.1, 3.2)
    (("grappler_e", -.45, 7.2, 6, "walk-loop", .30), ("grappler_d", .75, 10.2, -5, "walk-loop", .95), ("grappler_f", -.55, 14.2, 3, "walk-loop", .62)),
    # 2: four hatchlings out of the nest in the far pier, past an eye at (1.6, 26.6)
    (("hatchling_f", .05, 29.00, 0, "burst", .34, .20), ("hatchling_d", -.55, 28.65, -4, "run-loop", .06), ("hatchling_e", .30, 28.10, 6, "run-loop", .21), ("hatchling_g", -.35, 27.45, -3, "run-loop", .33)),
    # 3: two Divers that have just landed, 4 and 8 m away
    (("diver_e", -.35, 7.2, 8, "land", .75), ("diver_d", .70, 11.2, -6, "land", 1.15)),
    # 4: the sixth wave from the landing: twelve
    (("hatchling_e", -.75, 5.2, 4, "run-loop", .06), ("hatchling_d", .50, 6.1, -6, "run-loop", .24), ("grappler_f", -.95, 8.4, 6, "walk-loop", .30), ("hatchling_g", 1.15, 8.0, -8, "run-loop", .33),
     ("grappler_d", .75, 10.6, -4, "walk-loop", .80), ("hatchling_f", -.20, 10.3, 2, "run-loop", .15), ("diver_e", -1.15, 12.2, 7, "walk-loop", .40), ("diver_d", .15, 14.6, 0, "walk-loop", .95),
     ("grappler_e", 1.20, 15.4, -5, "walk-loop", .15), ("hatchling_d", -.80, 16.3, 5, "run-loop", .36), ("grappler_f", -.35, 19.0, 0, "walk-loop", 1.05), ("diver_d", 1.00, 20.2, -4, "walk-loop", .20)),
)


def lent(kind):
    """The clips of the letter d, for its variants: {name: action}. What came with them goes again."""
    if kind not in LENT:
        before, acts = set(bpy.data.objects), set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(kit.OUT / (kind + "_d.glb")))
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
        LENT[kind] = {t.name.split(".")[0]: t.strips[0].action for t in rig.animation_data.nla_tracks if t.strips}
        if rig.animation_data.action:
            LENT[kind].setdefault(rig.animation_data.action.name.split(".")[0], rig.animation_data.action)
        for action in set(bpy.data.actions) - acts:
            action.use_fake_user = True
        for item in new:
            bpy.data.objects.remove(item)
    return LENT[kind]


LENT = {}


def one(name, x, y, turn, clip, second, z=0.0, idea=lambda name: name):
    """One of them on the bridge, in a moment of a clip of its kind."""
    import ink
    import night
    bring = ink.bring

    def dressed(name_, pale=False, file=None):
        items = bring(name_, pale, file)
        if name_ in ENTRIES:
            rig = next(o for o in items if o.type == "ARMATURE")
            rig.animation_data_create()
            for word, action in lent(name_[:-2]).items():
                track = rig.animation_data.nla_tracks.new()
                track.name = word
                track.strips.new(word, 1, action)
        return items
    ink.bring = dressed
    try:
        figure_ = night.Figure(bpy.context.scene.collection, idea(name), turn)
    finally:
        ink.bring = bring
    figure_.hold(clip, second)
    for strip in figure_.track.strips:
        if strip.action.slots:
            strip.action_slot = strip.action.slots[0]
    figure_.root.location = (x, y, z)
    return figure_


def at_night(k, idea):
    LENT.clear()                                                 # each picture has a scene of its own
    if k == 1:
        import nests
        nests.awake("nest_crack", "burst", 1.48)                 # the stone is open
    for row in SCENES[min(k, len(SCENES) - 1)]:
        one(*row, idea=idea)


# ------------------------------------------------------------------------------------------------ building one
ENTRIES = {name: {**{k: v for k, v in kit.SPEC["assets"][name[:-2]].items() if k in ("package", "origin", "box", "fit", "triangles", "bones", "materials")}, "clips_of": name[:-2] + "_d",
                  "sizes": "those of its kind", "game": {k: v for k, v in kit.SPEC["assets"][name[:-2]]["game"].items() if k != "pose"}}
           for name in ("grappler_e", "grappler_f", "diver_e", "hatchling_e", "hatchling_f", "hatchling_g")}
for name_, entry_ in ENTRIES.items():
    if name_.startswith("hatchling"):
        entry_["materials"] = ["dead_skin", "dead_linen", "dead_cloth", "dead_dark"]
    kit.SPEC["assets"].setdefault(name_, entry_)
BUILD = {"grappler_e": grappler, "grappler_f": grappler, "diver_e": diver, "hatchling_e": hatchling, "hatchling_f": hatchling, "hatchling_g": hatchling}


def sinks(name):
    """The clip "sink" of the letter d ends in five shapes of its own mesh ("sink1" ...). farewell.follow() makes the same five for this body; the clip itself stays in the file of the letter d.
    Without work/farewell/sink_<...>.npz (made when make/<kind>_d.py is built) the variant only kneels down and stays on the deck."""
    import farewell
    kept = [p for p in sorted([*farewell.KEPT.glob("sink_*.npz"), *(kit.WORK / "crowd" / "sink").glob("sink_*.npz")], key=lambda p: p.stat().st_mtime) if str(np.load(p)["name"]).startswith(name[:-2])]
    if not kept:
        print("crowd: %s: no shapes for the clip sink: build %s_d first" % (name, name[:-2]))
        return
    body = next(o for o in bpy.data.collections[name].all_objects if o.type == "MESH" and o.parent and o.parent.type == "ARMATURE")
    laid = farewell.lay
    if name.startswith("hatchling"):                             # folded up, some of its corners hang on bones that turn against each other: there a shape must not grow without end
        farewell.lay = lambda *a, **k: laid(*a, **{**k, "firm": 2e-3})
    off = farewell.follow(body, kept[-1])
    farewell.lay = laid
    for key in body.data.shape_keys.key_blocks[1:]:
        key.value = 0.0
    for held in (body, body.data.shape_keys, body.parent):       # no clip in this file
        held.animation_data_clear()
    for bone in body.parent.pose.bones:
        bone.matrix_basis.identity()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    print("crowd: %s: %d shapes for the clip sink, off by %.1f mm on the mean" % (name, len(body.data.shape_keys.key_blocks) - 1, 1000 * off))


def moment(file, clip, second):
    """How the bones of a .glb have moved from their rest at a moment of one of its clips: {bone: 4 x 4}, in Blender's axes. Read from the file itself."""
    raw = pathlib.Path(file).read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    g, data = json.loads(raw[20:20 + size]), raw[28 + size:]
    wide = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def numbers(k):
        a = g["accessors"][k]
        at = g["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(data, "<f4", a["count"] * wide[a["type"]], at).reshape(a["count"], -1).astype(float)
    own = {k: {p: np.array(n.get(p, d), dtype=float) for p, d in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1)))} for k, n in enumerate(g["nodes"])}
    played = next(a for a in g["animations"] if a["name"] == clip)
    for c in played["channels"]:
        path, how = c["target"]["path"], played["samplers"][c["sampler"]]
        if path not in ("translation", "rotation", "scale"):
            continue
        times, keys = numbers(how["input"])[:, 0], numbers(how["output"])
        k = int(np.clip(np.searchsorted(times, second + 1e-4, side="right") - 1, 0, len(times) - 1))
        n = min(k + 1, len(times) - 1)
        share = 0.0 if n == k or how.get("interpolation") == "STEP" else float(np.clip((second - times[k]) / (times[n] - times[k]), 0.0, 1.0))
        a, b = keys[k], keys[n]
        value = (1.0 - share) * a + share * (b if path != "rotation" or a @ b >= 0 else -b)
        own[c["target"]["node"]][path] = value / np.linalg.norm(value) if path == "rotation" else value
    up = {c: k for k, n in enumerate(g["nodes"]) for c in n.get("children", [])}

    def world(k):
        t, (x, y, z, w), r = own[k]["translation"], own[k]["rotation"], np.eye(4)
        r[:3, :3] = np.array(Quaternion((w, x, y, z)).to_matrix()) * own[k]["scale"]
        r[:3, 3] = t
        return world(up[k]) @ r if k in up else r
    skin = g["skins"][0]
    back = numbers(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    axes = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # y up -> z up
    return {g["nodes"][n]["name"]: axes @ world(n) @ back[k] @ axes.T for k, n in enumerate(skin["joints"])}


def squeezed(name):
    """The shape "burst_up1" for a hatchling: cloak and arms pressed together while it comes through the hole in the landing. Reckoned as farewell.burst_up() does it for the letter d."""
    import farewell
    item = next(o for o in bpy.data.collections[name].all_objects if o.type == "MESH" and o.parent and o.parent.type == "ARMATURE")
    body = farewell.Body(item.parent)
    moved = moment(kit.OUT / (name[:-2] + "_d.glb"), "burst_up", 6 / kit.FPS)
    at, turned, hands = np.zeros_like(body.v), np.zeros((len(body.v), 3, 3)), np.zeros(len(body.v))
    for k, bone in enumerate(body.names):
        share, m = body.w[:, k], moved.get(bone)
        if m is not None:
            at += share[:, None] * (body.v @ m[:3, :3].T + m[:3, 3])
            turned += share[:, None, None] * m[:3, :3]
        if bone.startswith(("forearm", "hand", "fingers")):
            hands += share
    thin = at.copy()
    thin[:, 0] = .235 * np.tanh(at[:, 0] / .235)
    for side in (".L", ".R"):                                    # the hands keep their hold; a bare arm is one skin with its hand
        own = body.piece["hand" + side]
        thin[own] = at[own] + (thin[own] - at[own]) * (1.0 - hands[own])[:, None]
    farewell.lay(SimpleNamespace(rig=item.parent), body, "burst_up", 0, at, turned, np.ones((1, 1)), thin[None], firm=1e-2)
    print("crowd: %s: burst_up1: from %.0f mm to %.0f mm wide, hands left out" % (name, 1000 * np.ptp(at[:, 0]), 1000 * np.ptp(thin[:, 0])))


def main():
    words = sys.argv[sys.argv.index("--") + 1:]
    name = next(x for x in words if x in BUILD)
    w = BUILD[name](name)
    w.body(folds="quick" not in words)
    if "folds" in words:
        sys.exit(0)
    if "quick" in words:
        bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / (name + ".blend")))
        sys.exit(0)
    sinks(name)
    if name.startswith("hatchling"):
        squeezed(name)
    sys.exit(0 if kit.finish(name) else 1)


if __name__ == "__main__":
    main()
