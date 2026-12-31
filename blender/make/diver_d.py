"""The Diver built on real things, able to move: robe and hood of the mourner 1958.66, folds of 1958.67 where its arms were and of 1940.128 on its wings
(Cleveland Museum of Art, CC0, https://3d.clevelandart.org/1958.66/mobile/1958.66.glb, and so on), hands and legs of MakeHuman's base body (CC0,
https://github.com/makehumancommunity/mpfb2). Looked at for the shape, nothing taken from them: photographs of gannets in flight, of Loie Fuller dancing with
cloth on her arms, of a standing marabou (work/refs/r6_birds, r6_perch: public domain and CC0). Its clips have the names and times of make/diver.py.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/diver_d.py -- diver_d
    ... -- diver_d walk-loop land        draws only the strips of these clips        ... -- quick     body and weights only, for tools/try_clip.py

The statue is one block, its right hand on the breast, the left one at the robe. Here its arms are planed off, the robe is hollow up to the belly, slit in
front along one of its own folds and behind, lined dark, and two thin legs stand in it. Coat and narrow sleeves are one skin. Over each arm lies a wide torn
cloth, from the nape to the wrist, that hangs to the shin: folded wings when he stands, two swept wings when he dives.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import bmesh
import bpy
import clay
import diver as first
import drapery
import farewell
import figure
import kit
import mourners
import moves
import numpy as np
import robed
from clay import KINDS, Piece, smooth
from dead_body import made, wave
from mathutils import Vector
from mathutils.bvhtree import BVHTree

NAME = "diver_d"
TALL = ((0.0, 0.0), (0.02, 0.07), (0.20, 1.06), (0.325, 1.605), (0.41, 1.985))           # heights of the statue, and of the figure
WIDE = ((0.0, 4.1), (0.05, 4.0), (0.20, 3.75), (0.30, 3.75), (0.33, 4.0), (0.41, 4.0))   # how far it is enlarged sideways at each height


# ------------------------------------------------------------------------------------------ the statue's cloth


def _spot(column, row):
    """A place on the picture of the unrolled statue (4 dots for a degree, 2000 for a metre, its top at 0.41 m) as (direction, height)."""
    return column / 4 - 180, 0.41 - row / 2000


def _levels(rows, close="dead_cloth"):
    """A closed body from rings of the same number of corners, one over the other."""
    many, n = len(rows[0]), len(rows)
    v = np.concatenate([np.asarray(r, dtype=float) for r in rows] + [[np.mean(rows[0], 0), np.mean(rows[-1], 0)]])
    f = []
    for j in range(n - 1):
        for k in range(many):
            p, q = j * many + k, j * many + (k + 1) % many
            f += [(p, p + many, q), (q, p + many, q + many)]
    for k in range(many):
        q = (k + 1) % many
        f += [(k, q, n * many), ((n - 1) * many + q, (n - 1) * many + k, n * many + 1)]
    return mourners.outward(Piece(v, f, close))


def without_tail(p, low=0.105, high=0.3655, left=0.0030, right=0.0176):
    """The long tail of the hood is a strip of its own, 9 mm wide: it is planed off down to the cloth beside it. Ours hangs free, on bones."""
    tree = BVHTree.FromPolygons(p.v.tolist(), p.f.tolist())

    def back(x, z):
        hit = tree.ray_cast(Vector((x, 0.2, z)), Vector((0.0, -1.0, 0.0)), 0.4)[0]
        return hit[1] if hit is not None else 0.0
    levels = np.arange(low, high + 1e-6, 0.0025)
    beside = np.array([[min(back(x, z) for x in xs) for xs in ((left - 0.0015, left - 0.0005), (right + 0.0005, right + 0.0015))] for z in levels])
    for _k in range(2):
        beside[1:-1] = 0.25 * beside[:-2] + 0.5 * beside[1:-1] + 0.25 * beside[2:]
    beside += (0.0004 + 0.0026 * smooth(0.322, 0.332, levels) + 0.006 * (1 - smooth(low, low + 0.012, levels)))[:, None]      # behind the neck it stands free: there the round neck stays whole
    rows = [[(left, b[0], z), (right, b[1], z), (right, 0.08, z), (left, 0.08, z)] for z, b in zip(levels, beside)]
    return clay.one_skin(p, _levels(rows), how="DIFFERENCE").largest()


def without_arms(p):
    """Its two arms with sleeves and hand are covered: with the long folds of 1958.67 on the breast, and of the back of 1940.128 at the sides. And the scar
    of the tail, with the folds beside it."""
    own = drapery.unroll(p, 0.045, 0.345)
    side, breast = drapery.unroll(clay.statue("1940_128")), drapery.unroll(clay.statue("1958_67"))
    angle, z = np.meshgrid(np.arange(drapery.AROUND) - 180.0, own.z)
    top = drapery._soft(np.max([np.roll(own.far, k, 1) for k in range(-7, 8)], axis=0), 2.0)              # at its left the new cloth begins on the next fold's back, not in the groove before it
    share = smooth(113, 118, angle) * (1.0 - smooth(124, 134, angle)) * smooth(0.165, 0.180, z) * (1.0 - smooth(0.318, 0.326, z))
    own.far = own.far + (np.maximum(top - 0.001, own.far) - own.far) * share
    folds = {id(m): drapery.folds(m) for m in (side, breast)}
    pick = lambda m, a, h: m.at(a, h, folds[id(m)])
    right, left = 1.0 - smooth(-82, -58, angle), smooth(52, 76, angle)
    mixed = (right * pick(side, -180.0 + (angle + 155.0) * 0.78, z) + left * pick(side, -180.0 + (125.0 - angle) * 0.9, z - 0.012)
             + (1.0 - right - left) * pick(breast, angle + 8.0, 0.222 - (0.318 - z) * 1.05))
    mixed = drapery._soft(mixed, 1.7)                            # steep flanks jump from one column of the map to the next: they would show as steps
    arms = drapery.area([_spot(*q) for q in ((238, 172), (330, 172), (480, 182), (620, 186), (760, 184), (800, 168), (930, 164), (1080, 162), (1192, 172), (1204, 300), (1204, 420), (1130, 470),
                                             (1035, 505), (960, 470), (880, 425), (780, 372), (700, 372), (600, 374), (440, 372), (400, 370), (240, 374), (104, 380), (100, 300), (150, 230))])
    tail = drapery.area([(153, 0.3245), (179.5, 0.3245), (179.5, 0.112), (153, 0.112)])
    p = drapery.mend(p, own, [(arms, drapery.Map(own.z, own.middle, mixed), lambda a, h: (a, h), dict(strength=1.2, bow=BOW)),
                              (tail, own, lambda a, h: (a - 27.0, h), dict(strength=0.8))])[0]
    a, _r, _mx, _my = own.place(p.v)                             # where the new cloth meets the old at its left, no steps
    h = p.v[:, 2]
    seam = smooth(92, 104, a) * (1 - smooth(122, 130, a)) * smooth(0.165, 0.178, h) * (1 - smooth(0.318, 0.326, h))
    seam = np.maximum(seam, smooth(25, 40, a) * (1 - smooth(100, 125, a)) * smooth(0.296, 0.304, h) * (1 - smooth(0.324, 0.330, h)))
    clay.ease(p, 9, only=arms(a, h).astype(float))
    return clay.ease(p, 30, only=seam)


BOW = 0.010
HEM, CEILING, WALL = 0.170, 1.000, 0.012                          # where the robe is cut off below, how far up one looks into it, how thick it is
FLAP = -58.0                                                     # the statue's own flap ends there, on its right; it is drawn round to the front
TURN = 23.0
SLIT = ((0.05, -34.0), (0.25, -33.0), (0.34, -28.0), (0.50, -25.5), (0.65, -25.5), (0.75, -27.5), (0.90, -32.0), (1.00, -38.0))      # (height, direction): along that edge


def _slit(z):
    """The direction of the slit at each height, in degrees from the front to its left."""
    return np.interp(z, *zip(*SLIT))


def drawn_out(p):
    """From the statue's 0.41 m to the figure's two metres."""
    z = p.v[:, 2].copy()
    wide = mourners.stretch(z, *WIDE)
    p.v = np.stack([(p.v[:, 0] - 0.004) * wide, p.v[:, 1] * wide, mourners.stretch(z, *TALL)], 1)
    return p


def shoulders(p):
    """The statue's shoulders were its arms' too. Without them they slope down from the neck to where a sleeve is sewn in."""
    x, z = np.abs(p.v[:, 0]), p.v[:, 2]
    slope = 1.688 - 1.10 * np.maximum(x - 0.070, 0.0)
    over = np.maximum(z - slope, 0.0) * smooth(0.075, 0.10, x) * (1.0 - smooth(1.655, 1.668, z))
    p.v[:, 2] = z - 0.88 * over
    edge = np.interp(p.v[:, 2], (1.38, 1.50, 1.56, 1.62), (0.200, 0.152, 0.142, 0.120))
    p.v[:, 0] = np.where((x > edge) & (p.v[:, 2] > 1.38) & (p.v[:, 2] < 1.655), np.sign(p.v[:, 0]) * (edge + 0.15 * (x - edge)), p.v[:, 0])
    return clay.ease(p, 14, only=smooth(0.075, 0.105, x) * smooth(1.50, 1.55, z) * (1.0 - smooth(1.650, 1.664, z)))


def thrust(p):
    """The hood goes down between the shoulders and ahead of them, as the head of a heron at rest."""
    up = smooth(1.575, 1.690, p.v[:, 2])
    p.v[:, 2] -= 0.070 * up
    p.v[:, 1] -= 0.035 * up
    return p


def nape(p):
    """What the cut of the tail left at the nape, a little spike, is smoothed away: when he crouches one sees it."""
    x, y, z = p.v.T
    return clay.ease(p, 60, only=(1.0 - smooth(0.030, 0.060, np.abs(x - 0.022))) * smooth(0.02, 0.05, y) * smooth(1.575, 1.61, z) * (1.0 - smooth(1.735, 1.765, z)))


def room(p):
    """Below the belt: the robe comes to stand over the feet, its flap is drawn to the front, and it gets room for two legs: valleys that reach in to them are filled."""
    h = np.arange(0.0, 1.30, 0.02)
    middle = np.array([(np.percentile(q, 2, axis=0) + np.percentile(q, 98, axis=0)) / 2 for z in h for q in (p.v[np.abs(p.v[:, 2] - z) < 0.02][:, :2],)])
    middle = np.stack([np.polyval(np.polyfit(h, middle[:, k], 3), h) for k in (0, 1)], 1)
    x, y, z = p.v.T
    below = 1.0 - smooth(0.90, 1.26, z)
    mx, my = (np.interp(z, h, middle[:, k]) for k in (0, 1))
    x, y = x - mx * below, y - (my - 0.004) * below               # the legs stand round (0, 0)
    angle, r = np.degrees(np.arctan2(x, -y)), np.hypot(x, y)
    pull = np.where(angle < FLAP, smooth(-180, FLAP, angle), 1.0 - smooth(FLAP, 75, angle))
    angle = np.radians(angle + pull * TURN * (1.0 - smooth(0.80, 1.22, z)))
    least = 1.0 / np.hypot(np.sin(angle) / 0.172, np.cos(angle) / 0.124)
    r = r + np.maximum(least - r, 0.0) * below * 0.80
    p.v = np.stack([r * np.sin(angle), -r * np.cos(angle), z], 1)
    return p


def lined(p):
    """Cuts the robe off below and opens it: a dark lining runs up inside to the hips, under the deepest valley of the folds; at the hem it follows them."""
    around = drapery.unroll(p, HEM, CEILING + 0.03, 0.01)
    tree = BVHTree.FromPolygons(p.v.tolist(), p.f.tolist())
    deep = around.far.copy()                                     # from the middle outward: there the undercut folds are met first
    for i, z in enumerate(around.z):
        for j in range(drapery.AROUND):
            a = math.radians(j - 180.0)
            hit = tree.ray_cast(Vector((*around.middle[i], z)), Vector((math.sin(a), -math.cos(a), 0.0)), 0.4)[3]
            deep[i, j] = min(deep[i, j], hit) if hit is not None else deep[i, j]

    def under(round_it, up):
        t = np.min([np.roll(deep, k, 1) for k in range(-round_it, round_it + 1)], axis=0)
        return np.min([t[np.clip(np.arange(len(t)) + k, 0, len(t) - 1)] for k in range(-up, up + 1)], axis=0)
    near, tube = under(2, 1) - 0.8 * WALL, drapery._soft(under(8, 4), 4.0) - WALL
    shape = bmesh.new()
    shape.from_mesh(p.mesh())
    got = bmesh.ops.bisect_plane(shape, geom=shape.verts[:] + shape.edges[:] + shape.faces[:], plane_co=(0, 0, HEM), plane_no=(0, 0, -1), clear_outer=True, dist=1e-7)
    rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    out = {}
    for e in rim:
        n = e.link_faces[0].normal
        for v in e.verts:
            out[v] = out.get(v, Vector()) + Vector((n.x, n.y, 0.0)).normalized() * e.calc_length()
    corners = list(out)
    angle, far, _mx, _my = around.place(np.array([v.co for v in corners]))
    rows = [{v: v for v in corners}]
    for level, (up, share) in enumerate([(0.0, 0.0), (0.040, 0.5), (0.100, 1.0)] + [(z - HEM, 1.0) for z in np.linspace(0.27, CEILING, 8)]):
        z = np.full(len(corners), HEM + up)
        mx, my = (np.interp(z, around.z, around.middle[:, k]) for k in (0, 1))
        r = np.minimum((far - WALL) * (1.0 - share) + around.at(angle, z, tube) * share, around.at(angle, z, near))
        new = {}
        for k, v in enumerate(corners):
            if level == 0:
                n = out[v].normalized() if out[v].length > 0 else Vector()
                new[v] = shape.verts.new(v.co - n * WALL * 0.8)
            else:
                a = math.radians(angle[k])
                new[v] = shape.verts.new((mx[k] + r[k] * math.sin(a), my[k] - r[k] * math.cos(a), z[k]))
        rows.append(new)
    ways = [(e.link_loops[0].link_loop_next.vert, e.link_loops[0].vert) for e in rim]
    for level in range(len(rows) - 1):
        for a, b in ways:
            shape.faces.new((rows[level][a], rows[level][b], rows[level + 1][b], rows[level + 1][a])).material_index = robed.CLOTH if level == 0 else robed.DARK
    top = [shape.edges.get((rows[-1][a], rows[-1][b])) for a, b in ways]
    for face in bmesh.ops.holes_fill(shape, edges=[e for e in top if e is not None], sides=0)["faces"]:
        face.material_index = robed.DARK
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return p._from(shape)


def blade(where, low, high, thick, inner=0.02, outer=0.34):
    """A thin wedge that slits the robe: `where(z)` its direction, `thick`: how wide the slit is at its foot and at its top."""
    rows = []
    for z in np.linspace(low, high, 26):
        a, t = math.radians(float(where(z))), float(np.interp(z, (0.0, high), thick)) / 2
        way, side = np.array([math.sin(a), -math.cos(a), 0.0]), np.array([math.cos(a), math.sin(a), 0.0])
        rows.append([way * inner - side * t, way * outer - side * t, way * outer + side * t, way * inner + side * t] + np.array([0.0, 0.0, z]))
    return _levels(rows)


def robe():
    """The whole coat: hood, body and robe in one closed skin, open from below, slit in front along its flap and behind up to the thighs, its hem torn."""
    p = lined(room(nape(thrust(shoulders(drawn_out(without_arms(without_tail(mourners.hollowed()))))))).largest())
    p = clay.one_skin(p, blade(_slit, -0.1, CEILING + 0.02, (0.018, 0.004)), blade(lambda z: VENT, -0.1, 0.68, (0.016, 0.004)), how="DIFFERENCE").largest()
    return mourners.rags(p, HEM, 0.50, 0.135, 0.7)


# ------------------------------------------------------------------------------------------ its bones and its rest pose


def _unit(v):
    return np.asarray(v, dtype=float) / np.linalg.norm(v)


def _arm():
    """The rest pose of the left arm: nearly as the statue holds it, the hand before the belly. From there it is as far to the breast as to the straight arm of the dive."""
    s, w = np.array(first.JOINTS["shoulder"]), np.array((0.225, -0.190, 1.125))
    upper, lower = (np.linalg.norm(np.subtract(first.JOINTS[a], first.JOINTS[b])) for a, b in (("shoulder", "elbow"), ("elbow", "wrist")))
    way, long = _unit(w - s), np.linalg.norm(w - s)
    along = (upper ** 2 - lower ** 2 + long ** 2) / (2 * long)
    out = np.array((0.72, 0.62, -0.32))
    out = _unit(out - way * (out @ way))
    e = s + way * along + out * math.sqrt(upper ** 2 - along ** 2)
    fore = _unit(w - e)
    return s, e, w, fore, out


S, E, W, FORE, ELBOW = _arm()
JOINTS = {**first.JOINTS, "elbow": tuple(E), "wrist": tuple(W), "knuckles": tuple(W + FORE * 0.118), "fingers": tuple(W + FORE * 0.235)}
THICK = {**first.THICK, "chest": 0.16, "arm": 0.07, "forearm": 0.07}
VENT = 179.0


def _outer():
    """For figure.like: where the elbow and the back of the hand look, in this rest pose and in that of the first Diver, whose clips drive it."""
    mine, theirs = figure.Poser._frame(Vector(FORE), Vector(ELBOW)), figure.Poser._frame(Vector(first.JOINTS["wrist"]) - Vector(first.JOINTS["elbow"]), Vector((0.0, 0.8, -0.6)))
    back = np.array(mine @ theirs.inverted() @ Vector((1.0, 0.0, 0.42)).normalized())          # the back of a hand that is not twisted on its arm
    out = {}
    for side, flip in ((".L", np.array([1.0, 1.0, 1.0])), (".R", np.array([-1.0, 1.0, 1.0]))):
        for bone in ("arm", "forearm"):
            out[bone + side] = (tuple(ELBOW * flip), tuple(np.array((0.0, 0.8, -0.6)) * flip))
        for bone in ("hand", "fingers"):
            out[bone + side] = (tuple(back * flip), tuple(np.array((1.0, 0.0, 0.42)) * flip))
    return out, back


OUTER, BACK = _outer()


class Skirt(first.Skirt):
    """The robe below the hips: as the first Diver's coat, but slit before its right leg, and with a fifth chain in the free edge there: before the right leg hang
    the edge of the wide panel (chain 1) and that of the flap (chain 5). Between chains 3 and 4 is the vent."""
    KNOTS = np.array([(258, 0), (284, 1), (345, 1), (398, 2), (425, 2), (475, 3), (505, 3), (552, 4), (597, 4)], dtype=float)
    # (direction, chain): round from the slit in front over its left, its back and its right; 270 is the front. What lies before a leg goes with one chain as a
    # whole, and so does what lies behind it: the sides stretch between them, or a stepping leg would come out beside its chain

    def weights(self, points, near=None):
        """`near`: the same points drawn a little into their own piece of cloth: so a corner on the slit's edge knows to which side it belongs."""
        near = points if near is None else near
        z = self.points[0, :, 2]
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))
        slit = 270.0 + _slit(points[:, 2])
        angle = np.degrees(np.arctan2(near[:, 1], near[:, 0])) % 360.0
        angle = np.where(angle < slit, angle + 360.0, angle)
        spot = np.interp(angle, *self.KNOTS.T)
        low = np.minimum(np.floor(spot).astype(int), 3)
        share, vent = moves._smooth(.08, .92, spot - low), 1.0 - moves._smooth(.60, .82, points[:, 2])
        share = np.where(low == 2, share + vent * ((near[:, 0] < 0.0) - share), share)
        out, rows = np.zeros((len(points), 5, self.parts)), np.arange(len(points))
        for j in range(self.parts):
            here = (moves._smooth(j - .45, j + .45, place) if j else 1.0) * (1.0 - moves._smooth(j + .55, j + 1.45, place) if j < self.parts - 1 else 1.0)
            out[rows, low, j] += here * (1.0 - share)
            out[rows, low + 1, j] += here * share
        return 1.0 - moves._smooth(z[0] - .13, z[0] + .09, points[:, 2]), out

    def _rests(self, poser, solved, turns, up):
        """Where a leg goes out to its side, its half of the robe goes with it. With "cone": (how wide it is at the knees, at the feet, against the hips): it streams
        along the legs and runs together to a point."""
        out = np.empty((len(solved), *up.shape))
        if self.air.get("cone"):
            sizes, line = (1.0, *self.air["cone"]), up.copy()
            for j in range(self.parts):
                line[:, j, :2] = self.points[:, 0, :2] * (sizes[j + 1] - sizes[j])
            out[:] = line * (np.linalg.norm(up, axis=2) / np.linalg.norm(line, axis=2))[..., None]
            return out
        for f, (_turn, place) in enumerate(solved):
            out[f] = up
            for side, right, chains in ((".L", 1, (1, 2)), (".R", -1, (3, 4))):
                for j, (top, foot, least) in enumerate((("thigh", "shin", 0.0), ("shin", "foot", -.45))):
                    leg = turns[f].T @ np.array(place[foot + side] - place[top + side])
                    far = max(least, math.asin(max(-1.0, min(1.0, leg[0] * right / np.linalg.norm(leg)))) - .01) * right
                    c, s = math.cos(far), math.sin(far)
                    for k in chains:
                        out[f, k, j] = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ up[k, j]
        return out

    def _outside(self, new, top, out, bar, thick):
        """As the first Diver's, but a leg pushes the cloth more to its front or its back than to the side, or the hem flares with every step."""
        a, way = bar[:, 0], bar[:, 1] - bar[:, 0]
        long = np.maximum((way * way).sum(1), 1e-9)
        for j in range(self.parts):
            above = top if j == 0 else new[:, j - 1]
            spot = above[:, None] + (new[:, j] - above)[:, None] * self.SHARES[None, :, None]             # chain, share
            off = spot[:, :, None] - a
            along = np.clip((off * way).sum(-1) / long, 0.0, 1.0)
            off = off - along[..., None] * way                                                            # chain, share, limb
            far, keep = np.sqrt((off * off).sum(-1)), thick[:, 0] + (thick[:, 1] - thick[:, 0]) * along
            if not (far < keep).any():
                continue
            n = off + 1.3 * keep[..., None] * out[:, None, None]
            n /= np.maximum(np.sqrt((n * n).sum(-1, keepdims=True)), 1e-9)
            b, c = (off * n).sum(-1), far * far - keep * keep
            push = (np.where(far < keep, -b + np.sqrt(np.maximum(b * b - c, 0.0)), 0.0) / self.SHARES[None, :, None]).reshape(self.count, -1)
            rows, most = np.arange(self.count), push.argmax(1)
            new[:, j] += n.reshape(self.count, -1, 3)[rows, most] * np.minimum(push[rows, most], .05)[:, None]
        return new

    def _over(self, new, top, turn, bar):
        """The cloth lies on the legs: where one steps to its side it takes along what hangs before and behind it; and what hangs before a leg stays before it, what
        hangs behind it behind it: before the right one both edges of the slit. (Not while it is bent up, not in the wind of a fall, and not where its air says "push": 0.)"""
        for leg, right, pair, front, back in ((0, 1.0, [1, 2], (1,), 2), (1, -1.0, [3, 4], (4, 0), 3)):
            hip, knee, ankle = ((bar[k, 0] - top[1]) @ turn for k in (leg, leg + 2, leg + 4))
            if hip[2] - knee[2] < .12 or knee[2] - ankle[2] < .12:
                continue
            down = (ankle[2], knee[2], hip[2])
            for j in range(self.parts):
                x, _y, z = (new[pair, j].mean(axis=0) - top[1]) @ turn
                lacks = np.interp(z, down, (ankle[0] * right, knee[0] * right, hip[0] * right)) + .060 - (x * right + .065)
                if lacks > 0.0:
                    new[pair, j] += turn[:, 0] * right * min(lacks, .05)
            if "ways" in self.air:
                continue
            much = float(moves._smooth(.12, .32, hip[2] - knee[2]) * moves._smooth(.12, .32, knee[2] - ankle[2]))
            line, most = np.array([hip[1:], knee[1:], ankle[1:]]), self.air.get("push", .05)      # the leg from its side: (y, z)
            for chain, way in [(k, 1.0) for k in front] + [(back, -1.0)]:
                for j in range(self.parts):
                    above = top[chain] if j == 0 else new[chain, j - 1]
                    for share in (.5, 1.0):
                        spot = (((above + (new[chain, j] - above) * share) - top[1]) @ turn)[1:]
                        off = self._before(spot, line, (.104, .108, .092), way)
                        if off is not None:
                            far = np.linalg.norm(off)
                            new[chain, j] += turn[:, 1:] @ off * (min(far / share, most) / far * much)
        return new

    @staticmethod
    def _before(spot, line, keep, way):
        """How a spot of cloth must move, seen from the side, to lie on a leg: on its thigh and before its shin (`way` 1), or under it and behind (-1)."""
        best = None
        for k in range(2):
            d, long = line[k + 1] - line[k], np.linalg.norm(line[k + 1] - line[k])
            d = d / long
            along = float((spot - line[k]) @ d)
            share = min(max(along / long, 0.0), 1.0)
            on, normal = line[k] + d * long * share, np.array([d[1], -d[0]]) * way
            far = np.linalg.norm(spot - on)
            if best is None or far < best[0]:
                best = (far, on, normal, keep[k] + (keep[k + 1] - keep[k]) * share, share)
        _far, on, normal, least, share = best
        stands = float((spot - on) @ normal)
        return normal * (least - stands) if stands < least else None


class Tail(first.Strands):
    """The long tail of the hood: a strip of its own cloth, sewn to the crown behind, that hangs down his back and flies in the dive. As the first Diver's hair it goes
    round the left side of a head that hangs ("hang" in its air), and from there over the shoulder back again when he gets up: before the hood it would dangle like a lure."""

    def _rests(self, poser, solved, turns, up):
        """Without "hang": down his back as he stands, and straight down where the head hangs. With "back": along his back, however he bends:
        folded forward it hung before the hood like a trunk."""
        if self.air.get("back"):
            root, *spots = self.points[0]
            at = lambda t, p, bone, spot: np.array(p[bone] + t[bone] @ (Vector(spot) - Vector(poser.head[bone])))
            out = np.empty((len(solved), *up.shape))
            for f, (t, p) in enumerate(solved):
                above = at(t, p, self.parent, root)
                for j, (bone, spot) in enumerate(zip(("chest", "hips"), spots)):              # what it lies on: the shoulders, then the small of the back
                    lies = at(t, p, bone, spot)
                    way = turns[f].T @ (lies - above)
                    out[f, 0, j] = way / np.linalg.norm(way) * np.linalg.norm(up[0, j])
                    above = above + (lies - above) * min(1.0, np.linalg.norm(up[0, j]) / np.linalg.norm(lies - above))
            return out
        if self.air.get("hang"):
            return super()._rests(poser, solved, turns, up)
        down = -turns[:, 2]                                                          # as the head sees it
        long, cut = np.linalg.norm(up, axis=2), up / np.linalg.norm(up, axis=2, keepdims=True)
        out = np.empty((len(solved), *up.shape))
        for f in range(len(solved)):
            stands = float(moves._smooth(.55, .95, turns[f][2, 2]))
            way = cut * stands + down[f] * (1.0 - stands)
            out[f] = way / np.linalg.norm(way, axis=2, keepdims=True) * long[..., None]
        return out


class Wing(first.Drape):
    """The cloth that hangs from an arm: chains of its own bones, each from a place on that arm. It hangs straight down, whatever the arm does. With "to" in its
    air it streams: for each chain the ways of its parts in the world, for the left side (or [(second, ways), ...]); how strongly is "form"."""

    def __init__(self, names, side, parent, chains, solid, **about):
        self.side, self.names = side, names
        flip = (1.0 if side == ".L" else -1.0, 1.0, 1.0)
        chains = [[tuple(np.array(q) * flip) for q in c] for c in chains]
        super().__init__("wing" + side, parent + side, chains, solid, open_=[(flip[0], 0.0, 0.0)] * len(chains), **about)

    def swing(self, poser, solved, *rest, **more):
        """"sweep": a stream of its own, [(second, (x, y, z)), ...] in the world, for the left side."""
        self.air = {**self.air, "hang": True}                    # it hangs from nothing but its own arm: no force holds it out
        if "sweep" in self.air:
            when, ways = zip(*self.air["sweep"])
            now = np.arange(len(solved)) / kit.FPS
            self.air["air"] = np.stack([np.interp(now, when, [w[i] for w in ways]) for i in range(3)], 1) * (1.0 if self.side == ".L" else -1.0, 1.0, 1.0)
        return super().swing(poser, solved, *rest, **more)

    def bone(self, chain, part):
        return (self.names[chain][part] if part < len(self.names[chain]) else "none%d%d" % (chain, part)) + self.side

    def bones(self):
        real = {n + self.side for row in self.names for n in row}
        return [b for b in super().bones() if b[0] in real]

    def _rests(self, poser, solved, turns, up):
        size, to = np.linalg.norm(up, axis=2), self.air.get("to")
        if to is None:
            return -turns[:, 2][:, None, None, :] * size[None, ..., None]
        to = to if isinstance(to, list) else [(0.0, to)]
        rows, flip = np.array([np.array(w[self.names[0][0]], dtype=float) for _s, w in to]), np.array([1.0 if self.side == ".L" else -1.0, 1.0, 1.0])
        out = np.empty((len(solved), *up.shape))
        for f in range(len(solved)):
            way = np.stack([[np.interp(f / kit.FPS, [t for t, _w in to], rows[:, k, i]) for i in range(3)] for k in range(rows.shape[1])]) * flip      # chain, xyz
            way = way / np.linalg.norm(way, axis=1, keepdims=True)
            out[f] = np.einsum("ij,kj->ki", turns[f].T, way)[:, None] * size[..., None]
        return out


LEGS = first.LEGS
SKIRT = Skirt("robe", "hips", [[(math.cos(math.radians(a)) * r * wide, math.sin(math.radians(a)) * r * deep, z) for z, r in ((.985, .92), (.545, 1.0), (.115, 1.02))]
                               for a, wide, deep in ((250, .150, .130), (303, .150, .130), (417, .160, .130), (483, .160, .130), (577, .150, .130))],
              LEGS, [(0, 1, .165), (1, 2, .52), (2, 3, .36), (3, 4, .50)], form=9.0, calm=2.4, bend=85.0,
              open_=[(.10, -1, 0), (.10, -1, 0), (.40, .90, 0), (-.40, .90, 0), (-.20, -1, 0)], flat=.064, beyond=.050)
BACKS = [("hips", .185, .178, 0, 1), ("spine", .178, .160, 0, 1), ("chest", .160, .100, 0, 1)]
TAIL = Tail("tail", "head", [[(.022, .118, 1.640), (.016, .190, 1.390), (.006, .195, 1.130)]], [("hips", .170, .160, 0, 1), ("spine", .160, .140, 0, 1), ("chest", .140, .080, 0, 1), ("head", .125, .152, .25, .92)],
            form=4.0, calm=3.0, bend=120.0, open_=[(0, 1, 0)], flat=.040, beyond=.03)
HANG = 0.075                                                     # how far a sleeve hangs down at its mouth: it is narrow, the wing hangs over it
FLANK = [("hips", .185, .185, 0, 1), ("spine", .175, .160, 0, 1), ("chest", .160, .120, 0, .9), ("thigh.L", .125, .115, 0, 1), ("thigh.R", .125, .115, 0, 1), ("shin.L", .110, .100, 0, 1), ("shin.R", .110, .100, 0, 1)]
ROOTS = {"inner": S + (E - S) * .55 + (.035, .040, -.02), "elbow": E + FORE * .02 + (.050, .025, -.02), "tip": W - FORE * .03 + (.040, 0, -.02)}
DROPS = {"inner": (.74,), "elbow": (.42, .46), "tip": (.45, .52)}     # how long the bones of each chain are


def _chain(name):
    """The points of a chain at rest: straight down from the arm, a little outward."""
    root, spots = ROOTS[name], [ROOTS[name]]
    for long in DROPS[name]:
        spots.append(spots[-1] + _unit((.10, .02, -1.0)) * long)
    if len(DROPS[name]) == 1:                                    # the second part of it is only reckoned with
        spots.append(spots[-1] + _unit((.10, .02, -1.0)) * .15)
    return [tuple(q) for q in spots]


WINGS = [w for side in (".L", ".R") for w in (
    Wing((("wing1",),), side, "arm", [_chain("inner")], FLANK, form=6.0, calm=3.0, bend=50.0, flat=.065, beyond=.02),
    Wing((("bag", "bag2"), ("tip1", "tip2")), side, "forearm", [_chain("elbow"), _chain("tip")], FLANK, tied=[(0, 1, .46)], form=5.0, calm=3.0, bend=60.0, flat=.115, beyond=.03))]
CLOTHS = (SKIRT, TAIL, *WINGS)


# ------------------------------------------------------------------------------------------ sleeves, hands, legs, tail


def _bag_folds():
    """The statue's left sleeve, seen from its side: how far each spot stands out from its smoothed form. A function of (y, z) in the statue."""
    p = clay.statue("1958_66")
    tree = BVHTree.FromPolygons(p.v.tolist(), p.f.tolist())
    ys, zs = np.linspace(-0.056, 0.030, 130), np.linspace(0.185, 0.336, 230)
    x = np.array([[(lambda hit: hit[0] if hit is not None else np.nan)(tree.ray_cast(Vector((0.15, y, z)), Vector((-1.0, 0.0, 0.0)), 0.13)[0]) for z in zs] for y in ys])
    x = np.where(np.isnan(x), np.nanmin(x), x)

    def soft(t, size):
        k = np.arange(-int(3 * size), int(3 * size) + 1)
        w = np.exp(-0.5 * (k / size) ** 2)
        for axis in (0, 1):
            n = np.arange(t.shape[axis])
            t = sum(share * np.take(t, np.clip(n + step, 0, len(n) - 1), axis=axis) for step, share in zip(k, w / w.sum()))
        return t
    fold = soft(np.maximum(x, soft(x, 14.0) - 0.012), 0.7)
    fold = fold - soft(fold, 13.0)

    def at(y, z):
        a, b = np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001), np.clip((z - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001)
        i, j = a.astype(int), b.astype(int)
        a, b = a - i, b - j
        return (fold[i, j] * (1 - b) + fold[i, j + 1] * b) * (1 - a) + (fold[i + 1, j] * (1 - b) + fold[i + 1, j + 1] * b) * a
    return at


def sleeve(long=150, round_it=144):
    """The left sleeve, wide and hanging, with the statue's own folds on both sides: a tube of cloth from the shoulder over the elbow to the wrist, open and dark at
    its mouth. Gives (the closed piece, for each corner how much it goes with arm, forearm and bag)."""
    folds, down = _bag_folds(), np.array([0.0, 0.0, -1.0])
    line = [S + (-0.060, -0.004, 0.052), S + (0.012, -0.004, 0.004), E, W - FORE * 0.020]
    reach = np.cumsum([0.0] + [np.linalg.norm(b - a) for a, b in zip(line, line[1:])])
    u = np.linspace(0.0, 1.0, long)
    path = np.stack([np.interp(u * reach[-1], reach, [p[k] for p in line]) for k in range(3)], 1)
    for _k in range(260):                                        # round at the elbow
        path[1:-1] = 0.25 * path[:-2] + 0.5 * path[1:-1] + 0.25 * path[2:]
    elbow, flat = reach[2] / reach[-1], _unit(FORE * (1, 1, 0))
    way = smooth(elbow - 0.22, elbow + 0.16, u)[:, None]         # above, a section lies level; from the elbow on it stands upright, as a mouth that hangs open
    side = (1 - way) * _unit((1.0, 0.0, 0.10)) + way * np.array([-flat[1], flat[0], 0.0])
    head = (1.0 - smooth(0.03, 0.27, u))[:, None]                # the head of the sleeve slopes on as the shoulder does
    side = side * (1 - head) + _unit((0.60, 0.0, 0.80)) * head
    under = (1 - way) * np.array([0.0, 1.0, 0.0]) + way * _unit((0.0, 0.10, -1.0))
    side, under = (q / np.linalg.norm(q, axis=1, keepdims=True) for q in (side, under))
    size = lambda *knots: np.interp(u, *zip(*knots))
    wide = size((0, .012), (.03, .042), (.10, .060), (.30, .062), (elbow, .064), (.82, .060), (1, .058))
    low = size((0, .014), (.03, .056), (.10, .080), (.30, .076), (elbow - .06, .078), (elbow + .10, .076), (.88, HANG - .006), (1, HANG))
    top = size((0, .014), (.03, .054), (.10, .058), (.30, .054), (elbow, .052), (.80, .046), (1, .044))
    a = 2 * np.pi * np.arange(round_it) / round_it
    c, s = np.cos(a), np.sin(a)
    deep = np.maximum(s, 0.0)

    def ring(k, less=0.0, fold=1.0):
        """The section `k`; `less`: so much smaller all round."""
        narrow = 1.0 - 0.42 * deep ** 1.6 * smooth(elbow - 0.1, 1.0, u[k])
        x = (max(wide[k] - less, 0.004) * narrow) * np.sign(c) * np.abs(c) ** 0.9
        y = np.where(s > 0, max(low[k] - less, 0.004) * s, max(top[k] - less, 0.004) * s)
        spot = path[k] + np.outer(x, side[k]) + np.outer(y, under[k])
        spot = spot - np.outer(np.maximum(y, 0.0) * 0.55 * smooth(elbow, 1.0, u[k]), flat)        # the lower lip hangs far back, as on every wide sleeve
        if fold:
            sy, sz = 0.004 + 0.036 * np.tanh((spot[:, 1] - S[1]) * 0.238 / 0.036), 0.318 + (spot[:, 2] - S[2]) * 0.170       # (never as far as its outline)
            stands = np.where(c > 0, folds(sy, sz), 0.75 * folds(sy * 0.94 + 0.004, sz + 0.007)) * 4.6
            fade = smooth(0.0, 0.10, u[k])
            across = folds(-0.016 + 0.026 * c, sz + 0.004) * 3.2                                  # what looks to the front or the back does not show from the side
            spot = spot + np.outer(np.sign(c) * stands * np.abs(c) ** 0.6 * fade * fold, side[k]) + np.outer(np.sign(s) * across * np.abs(s) ** 0.8 * (1 - 0.6 * deep) * fade * fold, under[k])
        return spot
    rows = [ring(k) for k in range(long)]
    torn = 0.006 * np.sin(3.0 * a + 0.6) + 0.003 * np.sin(8.0 * a + 2.0)
    for back, k in enumerate(range(long - 1, long - 13, -1)):
        rows[k] = rows[k] + np.outer(torn * (1 - back / 12.0), FORE)
    outer = len(rows)
    inside = [(long - 1, 0.010, 1.0), (long - 5, 0.014, 0.8), (long - 12, 0.020, 0.4)] + [(k, 0.026, 0.0) for k in np.linspace(long - 22, elbow * long + 6, 6).astype(int)]
    for n, (k, less, fold) in enumerate(inside):
        rows.append(ring(k, less, fold) + (np.outer(torn, FORE) if n == 0 else 0.0))
    p = _levels(rows)
    which = np.concatenate([np.repeat(np.concatenate([np.arange(long), [k for k, _l, _f in inside]]), round_it), [0, inside[-1][0]]])
    face = np.minimum(p.f, len(rows) * round_it - 1).min(1) // round_it                                  # the ring where a triangle begins
    p.k[:] = np.where(face >= outer, robed.DARK, robed.CLOTH)
    p.k[(p.f >= len(rows) * round_it).any(1) & (p.f.max(1) == len(rows) * round_it)] = robed.CLOTH          # the end in the shoulder
    p.k[(p.f == len(rows) * round_it + 1).any(1)] = robed.DARK
    hangs = ((p.v - path[which]) * under[which]).sum(1) * smooth(elbow - 0.12, elbow + 0.10, u[which])
    bag = 0.0 * hangs                                            # (once a bone of its own; the wing has it now)
    fore = smooth(elbow - 0.13, elbow + 0.13, u[which])
    sewn = 0.55 * (1.0 - smooth(0.05, 0.20, np.linalg.norm(p.v - S, axis=1))) * (1 - fore) * (1 - bag)
    return p, np.stack([sewn, (1 - fore) * (1 - bag) - sewn, fore * (1 - bag), bag], 1)


TEARS = ((.30, .20, .030), (.47, .13, .022), (.60, .27, .034), (.79, .24, .030), (.90, .12, .020))      # where a wing's hem is torn: (along it, how deep in metres, half as wide)
LONG = ((0, .30), (.10, .44), (.20, .72), (.29, .86), (.36, .80), (.52, .86), (.66, .84), (.80, 1.00), (.95, 1.08), (1, .92))      # how far it hangs down: in points, the longest at the hand


def wing(tears=TEARS, long=LONG, seed=0.0, across=230, down=190, thick=0.0085, coat=None):
    """The left wing: one great sheet of cloth that begins behind the neck, lies over the shoulder and along the arm as the sleeve of a houppelande does, and hangs from there to
    the shin, torn in long points. Its folds are those of the back of 1940.128, as large as there. `coat`: the coat it lies on. Gives (the closed piece, for each corner (along, metres down))."""
    side = drapery.unroll(clay.statue("1940_128"))
    relief = drapery.folds(side, 18.0)
    knots = [np.array(q) for q in ((.020, .112, 1.600), (.090, .092, 1.680), S + (.034, .012, .150), S + (E - S) * .55 + (.050, .035, .105), E + (.022, .018, .066), E + (W - E) * .5 + (.012, 0, .062), W + FORE * .015 + (.004, 0, .052))]
    reach = np.cumsum([0.0] + [np.linalg.norm(b - a) for a, b in zip(knots, knots[1:])]) / sum(np.linalg.norm(b - a) for a, b in zip(knots, knots[1:]))
    s = np.linspace(0.0, 1.0, across)
    line = np.stack([np.interp(s, reach, [q[k] for q in knots]) for k in range(3)], 1)
    for _k in range(500):
        line[1:-1] = 0.25 * line[:-2] + 0.5 * line[1:-1] + 0.25 * line[2:]
    way = np.gradient(line[:, :2], axis=0)
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    out *= np.sign((out * (line[:, :2] - (0.0, 0.0))).sum(1))[:, None]
    out = out / np.linalg.norm(out, axis=1, keepdims=True)
    for _k in range(300):                                        # it turns calmly from the back to the side
        out[1:-1] = 0.25 * out[:-2] + 0.5 * out[1:-1] + 0.25 * out[2:]
    out = np.concatenate([out / np.linalg.norm(out, axis=1, keepdims=True), np.zeros((across, 1))], 1)
    drop = np.interp(s, *zip(*long))
    for _k in range(20):
        drop[1:-1] = 0.25 * drop[:-2] + 0.5 * drop[1:-1] + 0.25 * drop[2:]
    for at, deep, wide in tears:
        drop = drop - deep * np.maximum(0.0, 1.0 - np.abs(s - at) / wide) ** 0.8
    drop = drop - 0.012 * (0.5 + 0.5 * np.sin(s * 95.0 + seed)) - 0.018 * (0.5 + 0.5 * np.sin(s * 41.0 + 2.0 + seed))
    t = np.linspace(-0.16, 1.0, down)                            # below 0: over the arm and into the coat
    rows, facts = [], []
    arm = np.interp(s, (0, .12, .30, .60, 1), (.014, .052, .088, .070, .054))      # how far out the arm holds it
    for k in range(down):
        d = drop * max(t[k], 0.0)
        lip = min(t[k], 0.0) / 0.16                              # 0 to -1
        turn = np.clip(d / 0.13, 0.0, 1.0)
        over = np.interp(s, (0, .08, .20, .45, .62, 1), (.02, .095, .150, .150, .090, .066))      # over the arm to its front, as a shawl lies
        off = arm * np.sin(turn * np.pi / 2) + 0.05 * np.maximum(d - 0.13, 0.0) - over * np.sin(-lip * np.pi / 2)
        fall = np.where(d > 0, d - 0.35 * arm * np.sin(turn * np.pi), 0.0) + np.interp(s, (0, .08, .22, .45, .62, 1), (.03, .09, .21, .21, .11, .08)) * (1.0 - np.cos(-lip * np.pi / 2))
        angle, high = 112.0 + 150.0 * s + seed * 17.0, 0.300 - d * 0.205
        fold = np.clip(side.at(angle, high, relief), -0.0055, 0.0055) * 4.3 * smooth(0.02, 0.30, d)
        slow = 0.050 * np.sin(s * 25.0 + 0.8 * np.sin(d * 4.0) + seed) * smooth(0.12, 0.62, d) * smooth(0.0, 0.12, s)      # and long tubes of its own towards the hem
        rows.append(line + out * (off + fold + slow)[:, None] - np.outer(fall, (0.0, 0.0, 1.0)))
        facts.append(np.stack([s, d], 1))
    face = np.array(rows)
    if coat is not None:                                         # nothing of the coat comes through where it lies on back, shoulder and arm
        tree, lies = BVHTree.FromPolygons(coat.v.tolist(), coat.f.tolist()), np.flatnonzero((t > -0.135) & (t < 0.30))
        for _again in range(3):
            push = np.zeros(face.shape)
            for k in lies:
                for j in range(0, across, 2):
                    at, normal, _i, _far = tree.find_nearest(tuple(face[k, j]))
                    lacks = 0.014 - (Vector(face[k, j]) - at) @ normal
                    if 0.0 < lacks < 0.09:
                        push[k, j] = np.array(normal) * lacks
            push[:, 1:-1:2] = 0.5 * (push[:, 0:-2:2] + push[:, 2::2])
            for _k in range(6):                                  # as a whole, not corner by corner
                for axis in (0, 1):
                    push = 0.25 * np.roll(push, 1, axis) + 0.5 * push + 0.25 * np.roll(push, -1, axis)
            face = face + 1.15 * push
    a, b = np.gradient(face, axis=1), np.gradient(face, axis=0)
    n = np.cross(a, b)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    n *= np.sign((n * out[None]).sum(2).mean())
    v = np.concatenate([face.reshape(-1, 3), (face - n * thick).reshape(-1, 3)])
    f, one = [], across * down
    for k in range(down - 1):
        for j in range(across - 1):
            p, q, r, u = k * across + j, k * across + j + 1, (k + 1) * across + j, (k + 1) * across + j + 1
            f += [(p, q, r), (q, u, r), (one + p, one + r, one + q), (one + q, one + r, one + u)]
    rim = [j for j in range(across)] + [k * across + across - 1 for k in range(1, down)] + [(down - 1) * across + j for j in range(across - 2, -1, -1)] + [k * across for k in range(down - 2, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        f += [(p, one + p, q), (q, one + p, one + q)]
    return mourners.outward(Piece(v, f, "dead_linen")), np.concatenate([np.concatenate(facts)] * 2), reach


def on_wing(facts, reach):
    """How each corner of a wing hangs: near the arm on what it lies on, further down on the chains of that arm. Gives ([bone without its side], weights)."""
    s, d = facts.T
    names = ["chest", "arm", "forearm", "wing1", "bag", "bag2", "tip1", "tip2"]
    w = np.zeros((len(s), len(names)))
    arm = smooth(reach[1], reach[2] + .10, s)                    # what it lies on: back, upper arm, forearm
    fore = smooth(reach[4] - .10, reach[4] + .10, s)
    lies = np.stack([1 - arm, arm * (1 - fore), arm * fore], 1)
    a, b, c = reach[3], reach[4] + .02, .965                     # where the chains hang
    to_b, to_c = smooth(a, b, s), smooth(b + .02, c, s)
    inner = smooth(reach[1] - .06, reach[3], s)                  # behind the neck it stays with the back
    much = smooth(.05, .30, d) * inner
    w[:, :3] = lies * (1 - much)[:, None]
    chains = {"wing1": (1 - to_b), "bag": to_b * (1 - to_c), "tip1": to_b * to_c}
    w[:, 3] = much * chains["wing1"]
    for one, two, long in (("bag", "bag2", .42), ("tip1", "tip2", .45)):
        low = smooth(long - .13, long + .15, d)
        w[:, names.index(one)], w[:, names.index(two)] = much * chains[one] * (1 - low), much * chains[one] * low
    return names, w


class Near:
    """How far many points are from the corners of a piece, and which is the nearest."""

    def __init__(self, spots):
        from mathutils.kdtree import KDTree
        self.tree = KDTree(len(spots))
        for k, spot in enumerate(spots):
            self.tree.insert(spot, k)
        self.tree.balance()

    def __call__(self, points):
        got = [self.tree.find(tuple(q))[1:] for q in points]
        return np.array([g[0] for g in got]), np.array([g[1] for g in got])


def sewn(coat, left):
    """Coat and sleeves in one skin, and no hard edge where they meet: on the statue the cloth runs from the neck over the shoulder into the sleeve as one sheet.
    Gives (the piece, for points of it: how near they are to an armhole, which part of them is sleeve)."""
    right = left.copy().mirror()
    whole = clay.one_skin(coat, left, right).largest()
    body, arms = Near(coat.v), Near(np.concatenate([left.v, right.v]))

    def where(points):
        off, far = body(points)[1], arms(points)[1]
        return 1.0 - smooth(0.012, 0.060, np.maximum(off, far)), off / np.maximum(off + far, 1e-6)
    near = where(whole.v)[0]
    clay.ease(whole, 26, only=near)
    return whole, where


def paw():
    """The left hand with its forearm, long and thin, half open."""
    p = clay.hand(curl=(16, 24, 18), thumb=(8, 14, 12), long=1.32, thin=0.86, spread=3.0, arm=0.74, wrist=0.82).grow(1.12)
    return clay.aim(p, FORE, -BACK).move(*W)


BARE = 0.425                                                     # so far up his legs are bare


def leg():
    """The left leg up to the hip, thin; the knee of the base mesh lies at 0.447 m, ours at 0.52."""
    p = clay.leg(above=0.42)
    z = p.v[:, 2]
    p.v[:, 2] = np.where(z < 0.072, z * 0.085 / 0.072, np.interp(z, (0.072, 0.447, 0.90), (0.085, 0.520, 1.075)))
    p.turn("Z", 5)
    z = p.v[:, 2].copy()
    lean = np.interp(z, (0.085, 0.16, 0.52, 0.80, 1.03), (1.0, 0.88, 0.79, 0.72, 0.70))
    levels = np.linspace(0.085, 1.02, 24)                        # thin about their own middle
    middle = np.array([p.v[np.abs(z - h) < 0.03][:, :2].mean(0) for h in levels])
    for k in (0, 1):
        m = np.interp(z, levels, middle[:, k])
        p.v[:, k] = np.where(z > 0.085, m + (p.v[:, k] - m) * lean, p.v[:, k])
    p.move(JOINTS["ankle"][0], JOINTS["ankle"][1], 0.0)
    p.v[:, 0] += np.interp(z, (0.085, 0.520, 1.0), (0.0, -0.002, -0.006))
    p.v[:, 1] += np.interp(z, (0.085, 0.520, 1.0), (0.0, -0.014, -0.020))
    # bare to below the knee; above it wet linen, torn off there: where a knee comes out between two folds of the robe one sees cloth and no skin
    off = p.v[:, :2] - np.stack([np.interp(p.v[:, 2], levels, middle[:, k] + JOINTS["ankle"][k]) for k in (0, 1)], 1)
    turned = np.arctan2(off[:, 0], -off[:, 1])
    hem = BARE + 0.014 * np.sin(turned * 3 + 0.6) + 0.008 * np.sin(turned * 7 + 2.0)
    high = p.v[:, 2] - hem
    folds = 0.003 * np.sin(high * 60.0 + 2.2 * np.sin(turned + 0.7) + 1.3 * np.sin(turned * 2.0)) * smooth(0.0, 0.06, high)
    p.v += clay.normals(p) * (0.005 * smooth(-0.004, 0.006, high) + folds)[:, None]
    p.k[high[p.f].mean(1) > 0.0] = robed.CLOTH
    return p


def tail(coat, high=1.745, low=1.340):
    """The tail of the hood, from the end of what is left of it on the crown down his back: a flat strip, folded over on both sides as the statue's is."""
    tree = BVHTree.FromPolygons(coat.v.tolist(), coat.f.tolist())
    z = np.linspace(high, low, 90)
    x = np.interp(z, (low, 1.42, 1.63, high), (0.006, 0.016, 0.024, 0.026))
    y = np.array([max(tree.ray_cast(Vector((a + d, 0.5, h)), Vector((0.0, -1.0, 0.0)), 0.6)[0][1] for d in (-0.012, 0.0, 0.012)) for a, h in zip(x, z)])
    y = np.where(z < 1.57, y + 0.034, np.interp(z, (1.57, 1.63, 1.715, high), (0.140, 0.108, 0.072, 0.068)))
    for _k in range(30):
        y[1:-1] = 0.25 * y[:-2] + 0.5 * y[1:-1] + 0.25 * y[2:]
    far = smooth(0.06, 0.40, high - z)                           # wet cloth, not a strap: it swings to and fro and turns
    x, y = x + 0.012 * np.sin((high - z) * 13.0 + 0.4) * far, y + 0.009 * (1.0 + np.sin((high - z) * 17.0)) * far
    wide = np.interp(z, (low, low + 0.04, low + 0.10, 1.48, 1.57, 1.72, high), (0.008, 0.020, 0.029, 0.027, 0.0195, 0.0185, 0.015)) * (1.0 + 0.10 * np.sin((high - z) * 21.0) * far)
    thick = np.interp(z, (low, 1.3, 1.72, high), (0.004, 0.006, 0.009, 0.006))
    turn = np.radians(26.0 * np.sin((high - z) * 9.0 + 0.8) * far)
    outline = np.array([(-1.0, -0.2), (-0.96, 0.75), (-0.55, 1.0), (-0.16, 0.55), (0.0, 0.30), (0.16, 0.55), (0.55, 1.0), (0.96, 0.75), (1.0, -0.2), (0.5, -0.8), (0.0, -1.0), (-0.5, -0.8)])
    rows = []
    for k in range(len(z)):
        flat = np.stack([outline[:, 0] * wide[k] * (1 + 0.10 * math.sin(k * 0.9)), outline[:, 1] * thick[k]], 1)
        c, s = math.cos(turn[k]), math.sin(turn[k])
        rows.append(np.stack([x[k] + flat[:, 0] * c - flat[:, 1] * s, y[k] + flat[:, 0] * s + flat[:, 1] * c, np.full(len(outline), z[k])], 1))
    rows[-1] = rows[-1] + np.outer(np.sin(np.arange(len(outline)) * 2.1), (0.0, 0.0, 0.016))
    return _levels(rows)


# ------------------------------------------------------------------------------------------ the body on its bones


class Open(robed.Robed):
    """Robed, but a shell may say itself how it hangs (`hang` gets the few corners and gives (names, weights)), and what is lined dark below the hips stays a cloth of
    its own: only the hollow of the hood is black."""

    def _low(self, piece):
        """The triangles of a lining."""
        middle = piece.v[piece.f].mean(1)
        return (piece.k == robed.DARK) & (middle[:, 2] < LINING) & ((middle[:, 2] < 0.85) | (np.hypot(middle[:, 0], middle[:, 1]) < 0.205))      # not the hollow of a sleeve

    def _few(self, s):
        """What thinning out left folded back on its neighbour goes."""
        few = clay.unfold(clay.unfold(super()._few(s)))
        way, (a, b) = clay.faces(few), clay.pairs(few)
        print("diver_d: %d slivers left folded over" % ((way[a] * way[b]).sum(1) < -0.985).sum())
        return few

    def _facts(self, s):
        facts = super()._facts(s)
        if s.lined:
            low = np.zeros(len(s.high.v), dtype=bool)
            low[s.high.f[self._low(s.high)].ravel()] = True
            facts[low, 2] = 0.0
            facts[low, 1] = 0.5
        return facts

    def body(self, folds=True):
        import time
        items, began = [], time.time()
        for k, s in enumerate(self.shells):
            few = self._few(s)
            item = clay.item(few, "shell%d" % k)
            if s.bones:
                moves.weigh(item, self.rig, s.bones, s.thick, s.soft)
                names, weight = robed.read(item)
                weight = weight / np.maximum(weight.sum(1, keepdims=True), 1e-9)
                names = list(names)
            else:
                names, weight = [], np.zeros((len(few.v), 0))
            if s.hang:
                names, weight = s.hang(few.v, names, weight, few)
            if callable(s.rounds):
                weight = robed.settle(few, robed.settle(few, weight, 2), 14, only=np.clip(s.rounds(few.v), 0.0, 1.0))
            else:
                weight = robed.settle(few, weight, s.rounds)
            robed.write(item, names, weight)
            keep = self._low(few) if s.lined else np.zeros(len(few.f), dtype=bool)
            if (few.k == robed.CLOTH).any():
                few.k[(few.k == robed.DARK) & ~keep] = robed.CLOTH
            item.data.polygons.foreach_set("material_index", few.k.astype(np.int32))
            item.data.attributes.new("shell", "INT", "FACE").data.foreach_set("value", np.full(len(few.f), k, dtype=np.int32))
            print("diver_d: shell %d: %d triangles, %d of them lining" % (k, len(few.f), keep.sum()))
            items.append(item)
        whole = kit.join(items, self.name)
        for c in list(whole.users_collection):
            c.objects.unlink(whole)
        self.collection.objects.link(whole)
        kinds = np.empty(len(whole.data.polygons), dtype=np.int32)
        whole.data.polygons.foreach_get("material_index", kinds)
        slots = [m.name.replace("clay_", "") for m in whole.data.materials]
        own = np.array([KINDS.index(slots[k]) for k in kinds])
        used = sorted(set(own.tolist()))
        whole.data.materials.clear()
        for k in used:
            whole.data.materials.append(kit.material(KINDS[k]))
        whole.data.polygons.foreach_set("material_index", np.searchsorted(used, own).astype(np.int32))
        clay.flatten(whole)
        self._carry(whole) if folds else robed._metres(whole)
        whole.data.attributes.remove(whole.data.attributes["shell"])
        moves.fasten(whole, self.rig)
        print("diver_d: %d triangles, %d bones, %.0f s" % (sum(len(p.vertices) - 2 for p in whole.data.polygons), len(self.rig.data.bones), time.time() - began))
        return whole


LINING = 1.10


def build():
    w = Open(NAME, JOINTS, THICK, *CLOTHS)
    tube, goes = sleeve()
    bare = robe()
    coat, where = sewn(bare, tube)
    tubes = Near(np.concatenate([tube.v, tube.copy().mirror().v]))
    neck = np.array(JOINTS["neck"])

    def pale(v):
        """Bleached above, wet below: he comes from over the bridge, and at four metres the lantern leaves nothing of him but shoulders and hood."""
        z, cloud = v[:, 2] / 2.0, mourners.noise(v, 0.16, 3)
        return 0.5 + 0.36 * smooth(0.60, 0.80, z + 0.16 * (cloud - 0.5)) - 0.20 * (1 - smooth(0.02, 0.45, z + 0.2 * (cloud - 0.5)))

    def hang(points, names, weight, few):
        """The hood goes with the head, the shoulders a little with the arms, below the hips the cloth with its chains, and a sleeve with its own arm."""
        inner = robed.settle(few, points.copy(), 5, 0.8)
        much, share = SKIRT.weights(points, inner)
        much = much * (1.0 - (1.0 - smooth(0.05, 0.10, np.hypot(points[:, 0], points[:, 1]))) * smooth(0.90, 0.97, points[:, 2]))      # the ceiling stays with the hips
        turned = np.degrees(np.arctan2(points[:, 0], -points[:, 1])) - _slit(points[:, 2])
        much = much * (1.0 - 0.85 * (1.0 - smooth(8.0, 34.0, np.abs(turned))) * smooth(0.80, 0.97, points[:, 2]))      # and the slit's end too: there two chains part
        weight = np.concatenate([weight * (1.0 - much)[:, None], share.reshape(len(points), -1) * much[:, None]], 1)
        names = names + [SKIRT.bone(k, j) for k in range(SKIRT.count) for j in range(SKIRT.parts)]
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            weight = robed.limb(weight, names, points, S * (flip, 1, 1), "arm" + side, 0.20, 0.50, up=(0.4 * flip, 0, 1.0))
        front = smooth(0.02, -0.05, points[:, 1])                # the hood's lower lip hangs lower in front than its collar lies behind
        up = points[:, 2] - (neck[2] + 0.055 - 0.050 * front)
        head = smooth(-0.045, 0.045, up)
        weight = np.concatenate([weight * (1.0 - head)[:, None], head[:, None]], 1)
        names = names + ["head"]
        arm = where(points)[1]                                   # what part of a corner is sleeve
        own = goes[tubes(points)[0] % len(goes)]
        weight = weight * (1.0 - arm)[:, None]
        for bone, column in (("chest", 0), ("arm", 1), ("forearm", 2), ("bag", 3)):
            for side, here in ((".L", points[:, 0] > 0), (".R", points[:, 0] <= 0)):
                name = bone if bone == "chest" else bone + side
                if name not in names:
                    names, weight = names + [name], np.concatenate([weight, np.zeros((len(points), 1))], 1)
                weight[:, names.index(name)] += own[:, column] * arm * here
        return names, weight

    def bends(v):
        """Where the weights are evened out most: round the neck and the armholes."""
        return np.maximum(where(v)[0], (1.0 - smooth(0.03, 0.10, np.abs(v[:, 2] - neck[2] - 0.03))) * (np.hypot(v[:, 0], v[:, 1]) < 0.17))

    def fine(v):
        inner = np.hypot(v[:, 0], v[:, 1]) < 0.105
        return np.clip(0.45 + 0.55 * smooth(1.45, 1.70, v[:, 2]) - 0.45 * (v[:, 2] < CEILING + 0.01) * inner, 0.0, 1.0)

    s = w.shell(coat, 4700, fine=fine, bones=robed.TRUNK, soft=0.045, hang=hang, pale=pale, rounds=bends)
    s.lined = True
    hand, shin, strip = paw(), leg(), tail(bare)
    for side in (".L", ".R"):
        w.shell(hand, 860, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1).lined = False
        w.shell(shin, 640, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.03, rounds=1, fine=lambda v: smooth(0.16, 0.10, v[:, 2])).lined = False
        hand, shin = (p.copy().mirror() for p in (hand, shin))

    def flies(points, names, weight, few):
        much, share = TAIL.weights(points)
        return ["head"] + [TAIL.bone(0, j) for j in range(2)], np.concatenate([1.0 - much[:, None], share[:, 0] * much[:, None]], 1)
    w.shell(strip, 130, bones=(), hang=flies, pale=lambda v: np.full(len(v), 0.74), rounds=1).lined = False
    winged(w, coat)
    return w


def winged(w, over, triangles=1080, right=None, pale=0.0, **about):
    """Hangs a wing on each arm of the figure `w`: the right one is torn elsewhere. `right`: its (tears, long)."""
    tears, long = right or (tuple((1.02 - a, d * .9, h) for a, d, h in TEARS), tuple((a, d * f) for (a, d), f in zip(LONG, (1, .95, .92, 1.06, 1.12, .94, 1.04, .92, 1.0, 1.05))))
    for side, how in ((".L", {}), (".R", dict(tears=tears, long=long, seed=1.7))):
        over = over if side == ".L" else over.copy().mirror()    # each is made as a left one
        cloth, facts, reach = wing(**{**about, **how}, coat=over)
        if side == ".R":
            cloth.mirror()
        near = Near(cloth.v)

        def hang(points, names, weight, few, near=near, facts=facts, reach=reach, side=side):
            bones, much = on_wing(facts[near(points)[0]], reach)
            return [b if b == "chest" else b + side for b in bones], much

        def bleached(v, near=near, facts=facts):
            """Palest where the light and the rain fall on it, over shoulder and arm; dark and wet at its hem."""
            down = facts[near(v)[0]][:, 1] + 0.30 * (mourners.noise(v, 0.15, 7) - 0.5)
            return 0.94 + pale - 0.50 * smooth(0.45, 1.15, down)
        s = w.shell(cloth, triangles, bones=(), hang=hang, pale=bleached, rounds=1)
        s.lined = False


# ------------------------------------------------------------------------------------------ its clips: those of the first Diver, held as the statue stands

GRASP = {".L": (0, -16, 0), ".R": (0, -4, 0)}                     # the fingers of a hand that hangs
OPEN = [(1.25, -.25, 0), (.75, -.05, 0), (.28, .30, 0), (-.30, .30, 0), (-1.15, -.20, 0)]      # where the robe opens to in the air: from the vent behind to the slit's two edges, a fan to each side
WIDE_OPEN = (1.5, 2.4, 2.2, 2.4)
STOOPS = {"wing1": [(.06, .20, .98)], "bag": [(.18, .20, .96), (.40, .17, .90)]}      # how the cloth of a wing streams in the dive, on its left: the chain at the upper arm; those at elbow and hand
AIR = {                                                          # what the air does to his cloth, by clip: laid over what the first Diver's coat got
    "walk-loop": {"robe": {"deck": 0.0}, "wing": {"deck": 0.0, "gust": 1.2}, "tail": {"takes": 0.35}},
    "edge-loop": {"tail": {"takes": 0.35}},
    "shove": {"robe": {"deck": 0.0}, "wing": {"deck": 0.0, "calm": 5.0, "join": .30}, "tail": {"takes": 0.35}},
    "dive-loop": {"robe": {"blow": 0.0, "gust": 5.0, "cone": (.98, .60), "form": 110.0, "calm": 8.0, "ways": OPEN, "bend": 20.0}, "tail": {"gust": 5.0, "form": 1.5, "bend": 40.0}, "wing": {"gust": 7.0, "form": 160.0, "calm": 9.0, "bend": 25.0, "to": STOOPS}},
    "land": {"wing": {"sweep": [(0, (0, 0, 17)), (.08, (2, 2, 17)), (.13, (9, 7, 2)), (.20, (11, 8, -12)), (.5, (8, 6, -14))], "calm": [(0, 9.0), (.08, 3.0), (.5, 3.0)], "form": [(0, 160.0), (.06, 20.0), (.14, 0.0), (.5, 0.0)], "to": STOOPS},
             "robe": {"ways": OPEN, "slack": WIDE_OPEN, "air": np.stack([np.zeros(16), np.zeros(16), np.interp(np.arange(16) / 30, (0, .10, .16, .24, .5), (17.0, 17.0, 0.0, -12.0, -15.0))], 1)}, "tail": {"back": True, "gust": [(0, 7.0), (.12, 0.0), (.5, 0.0)], "form": [(0, 1.5), (.10, 20.0), (.25, 160.0), (.5, 220.0)], "calm": [(0, 4.0), (.12, 9.0), (.25, 22.0), (.5, 26.0)]}},
    "recover": {"wing": {"sweep": [(0, (6, 5, -12)), (.6, (0, 0, -4)), (.9, (0, 0, 0)), (2.0, (0, 0, 0))], "form": [(0, 0.0), (.8, 0.0), (1.4, 5.0), (2.0, 5.0)]}, "robe": {"slack": [(0, WIDE_OPEN), (.95, WIDE_OPEN), (1.55, (1, 1, 1, 1))], "push": 0.0, "join": 0.8}, "tail": {"hang": False, "back": True, "form": [(0, 220.0), (1.1, 220.0), (1.6, 40.0), (2.0, 8.0)], "calm": [(0, 26.0), (1.1, 26.0), (1.6, 11.0), (2.0, 5.0)]}},      # as he gets up it hangs behind his legs and falls to slowly: pushed before them it whipped round
    "take_off": {"wing": {}},           # else the arm that is torn from his breast throws the sleeve over its top
    "fall-loop": {"wing": {"to": {"wing1": [(.35, 0, 1)], "bag": [(.35, .1, 1), (.60, -.1, 1)]}, "form": 45.0, "calm": 6.0, "gust": 9.0, "bend": 40.0}, "robe": {"ways": [(1.1, -.2, 0), (.8, -.1, 0), (.1, .7, 0), (-.1, .7, 0), (-1, -.2, 0)], "slack": (1.5, 1.5, .7, 1.5), "takes": (1, 1, .68, .68, 1)}, "tail": {"blow": 30.0, "ways": [(1, .45, 0)], "gust": 7.0, "form": 1.5}}}      # (round the hood, not through it)


class Clips(first.Clips):
    """The clips of make/diver.py. Its right hand lies high on the breast, as the statue's does, the left one before the belly, holding the robe."""

    def __init__(self, rig, *hems):
        super().__init__(rig, *hems)
        # how it holds its arms: as a bird its folded wings, elbows out and behind, the hands hanging limp before the hips
        self.grip = {".R": super().hand(".R", (-.350, -.120, 1.075), (.10, -.24, -.96), (-.72, -.66, .10), deep=0, off=0),
                     ".L": super().hand(".L", (.330, -.155, 1.105), (-.10, -.32, -.94), (.66, -.72, .14), deep=0, off=0)}
        self.elbow = {".R": (-.80, .58, .30), ".L": (.78, .58, .34)}
        self.on = {".R": "chest", ".L": "chest"}                 # with what the place of each goes

    def hand(self, side, spot, point, back, deep=0.10, off=0.035):
        """Its hands are larger than the first Diver's: before the palm lies on a thing and not in it, the wrist is a little farther from it."""
        return super().hand(side, spot, point, back, deep + 0.012, off + 0.014)

    def blown(self, **weather):
        """The first Diver's words for the air, for this one's cloth."""
        coat = weather.get("coat", {})
        super().blown(robe={k: v for k, v in coat.items() if k in ("blow", "gust", "deck", "form", "calm", "bend")}, tail=weather.get("hair", {}),
                      wing={k: v for k, v in coat.items() if k in ("gust", "deck")})

    def play(self, name, seconds, lines, **more):
        return super().play(name, seconds, MENDED[name](self, dict(lines)) if name in MENDED else lines, **more)

    def _keep(self, name, poses, loop, late, air, after=None, before=None):
        poses = [dict(p) for p in poses]
        for p in poses:
            for side, held in GRASP.items():
                share = p.get("coat hand" + side, (0.0,))[0]
                if share > 0.0:
                    p["fingers" + side] = tuple(a * (1 - share) + b * share for a, b in zip(p.get("fingers" + side, (0, 0, 0)), held))
        own, all_ = AIR[name], {k: dict(v) for k, v in self.weather.items()}
        for cloth in ("robe", "tail", "wing"):
            all_[cloth] = {**all_.get(cloth, {}), **own.get(cloth, {})}
        all_["wing.L"] = all_["wing.R"] = all_.pop("wing")
        self.weather = all_
        return super()._keep(name, poses, loop, late, air, after, before)

    def _on_the_coat(self, p):
        """As the first Diver's, but each hand goes with its own part of the trunk."""
        if not any(p.get("coat hand" + s, (0.0,))[0] > 0.0 for s in (".L", ".R")):
            return
        turns, places = self.poser.solve({k: v for k, v in p.items() if not k.startswith("pin hand")})
        for side, (pin, face) in self.grip.items():
            share, ahead, up = p.get("coat hand" + side, (0.0, 0.0, 0.0))
            if share <= 0.0:
                continue
            bone = self.on[side]
            turn = turns[bone]
            spot = places[bone] + turn @ (Vector(pin) + Vector((0, -ahead, up)) - self.poser.head[bone])
            face, aim = turn @ face, turn @ Vector(self.elbow[side])
            held = p.get("hold hand" + side, 1.0) if "pin hand" + side in p else 0.0
            if held > 0.0:                                       # between the robe and another place it holds
                old = figure._turn(p["face hand" + side], "hand" + side, True) if "face hand" + side in p else face
                spot = Vector(p["pin hand" + side]).lerp(spot, share)
                face = old.to_quaternion().slerp(face.to_quaternion(), share).to_matrix()
                aim = Vector(p.get("aim elbow" + side, aim)).lerp(aim, share)
                share = max(held, share)
            p["pin hand" + side], p["face hand" + side], p["aim elbow" + side], p["hold hand" + side] = tuple(spot), first.angles(face, side), tuple(aim), share


def more(line, *add):
    """A line of the first Diver's with something added to each of its values."""
    return [(s, None if v is None else tuple(a + b for a, b in zip(v, add))) for s, v in line]


def _dive(m, lines):
    """A falcon's stoop (and the track of a sky diver): head, back and legs one line, a little off the plumb; the upper arms out, the forearms swept back from the elbow
    as a wing from its wrist, the cloth of both drawn out behind them; the robe streams along the legs."""
    out = {}
    for f in range(31):
        phase, now = f / 30, f / 30
        a, b, quick = wave(phase), wave(phase, .3), wave(3 * phase, .1)
        p = {"at": (.010 * a, .20, .085 + .010 * wave(2 * phase, .2)), "hips": (169 + 1.0 * b, 1.5 * a, 2.5 * b), "spine": (-3 + .8 * quick, 1.0 * wave(phase, .1), -2.0 * wave(phase, .2)),
             "chest": (-3 - .8 * wave(3 * phase, .25), -1.0 * a, -1.5 * wave(phase, .15)), "head": (-13 - 1.0 * b, -1.5 * a, 1.5 * b),
             "arm.L": (-9 + 1.5 * wave(2 * phase, .1), 37 + 2.0 * wave(2 * phase), 0), "arm.R": (-8 + 1.5 * wave(2 * phase, .45), 35 + 2.0 * wave(2 * phase, .3), 0),
             "forearm.L": (3 + 2 * wave(3 * phase, -.12), -24 + 2.0 * wave(2 * phase, -.1), 0), "forearm.R": (4 + 2 * wave(3 * phase, .28), -21 + 2.0 * wave(2 * phase, .2), 0),
             "hand.L": (0, -4 + 4 * wave(3 * phase, -.25), 0), "hand.R": (0, -4 + 4 * wave(3 * phase, .15), 0), "fingers.L": (0, 2 + 4 * wave(3 * phase, -.4), 0), "fingers.R": (0, 2 + 4 * wave(3 * phase), 0),
             "thigh.L": (2 + 1.2 * wave(2 * phase, .3), -4, 0), "thigh.R": (-2 + 1.2 * wave(2 * phase, .8), -4, 0), "shin.L": (-5 + 2 * wave(2 * phase, .1), 0, 0), "shin.R": (-3 + 2 * wave(2 * phase, .6), 0, 0),
             "foot.L": (-58 + 2 * wave(2 * phase, .2), 0, 0), "foot.R": (-55 + 2 * wave(2 * phase, .7), 0, 0)}
        for key, value in p.items():
            out.setdefault(key, []).append((now, value))
    return out


BROW, KNEEL = -13.0, 0.024                                        # its hood reaches farther ahead than the first one's head: so much less bowed, so much higher it crouches


def lifted(line, share, *add):
    """A line with something added, as much of it as `share` says for each second: [(second, 0 to 1), ...]."""
    return [(s, None if v is None else tuple(a + b * float(np.interp(s, *zip(*share))) for a, b in zip(v, add))) for s, v in line]


REST, RAISE = (0.020, 0.0, 0.028), (0.25, 0.1, 0.25)              # so its left hand, longer than the first one's, and the arm behind it lie on the planks and not in them


def _land(m, lines):
    """It has three frames from head first to standing. In each of them the legs go a third of their way, down behind him, feet and all, and the right arm a third of its
    own, out to its side: the first one's feet and hand turned over between two frames."""
    share, brow = [(.05, 0), (.10, 1), (.18, 1.3), (.21, 1.3), (.32, 1)], [(.05, 0), (.10, 1), (.16, 2.0), (.23, 2.0), (.36, 1)]      # it goes down too far first, but not into the deck
    k, one, two = first.crouched(m), 1 / 30, 2 / 30
    way = {"foot.L": ((.08, 1.06, 1.12), (.09, .68, .24)), "foot.R": ((-.10, .98, 1.32), (-.10, .74, .36)), "hand.R": ((-.70, -.06, .74), (-.60, -.38, .36))}
    aim = {"knee.L": ((.05, 0, -1), (.20, -.78, -.63)), "knee.R": ((-.05, .36, -.93), (-.20, -.60, -.79)), "elbow.R": ((0, -1, .1), (-.87, -.50, .20))}
    face = {"foot.L": ((-136, 0, 8), (-66, 0, 10)), "foot.R": ((-170, 0, 7), (-106, 0, 8))}
    arm = [Vector(v) for v in ((-.48, .07, .35), (-.52, -.17, .13), (-.42, -.18, -.31), (-.05, -.04, -.59))]      # from the shoulder to the wrist, in each frame: the hand turns with it
    step = [a.rotation_difference(b) for a, b in zip(arm, arm[1:])]
    dive, there = (m.poser.solve(m.last("dive-loop"))[0]["hand.R"] @ m.poser.over["hand.R"].inverted()).to_quaternion(), k["face hand.R"].to_quaternion()
    face["hand.R"] = [(step[0] @ dive).slerp((step[2] @ step[1]).inverted() @ there, 1 / 3).to_matrix(), (step[1] @ step[0] @ dive).slerp(step[2].inverted() @ there, 2 / 3).to_matrix()]
    quick = {}
    for limb, (a, b) in way.items():
        end = [(s, v) for s, v in lines["pin " + limb] if s >= .0999]
        quick["pin " + limb] = [(0, None), (one, a), (two, b)] + end
        quick["face " + limb] = [(one, face[limb][0]), (two, face[limb][1]), (.10, k["face " + limb]), (.5, k["face " + limb])]
    for joint, (a, b) in aim.items():
        quick["aim " + joint] = [(0, a), (one, a), (two, b), (.10, k["aim " + joint]), (.5, k["aim " + joint])]
    wide = {"arm.L": [(0, m.last("dive-loop")["arm.L"]), (.05, (-40, 62, 0)), (.12, (-46, 78, 0)), (.20, (-34, 66, 0)), (.34, (10, 30, 0)), (.5, (20, 10, 0))], "forearm.L": [(0, m.last("dive-loop")["forearm.L"]), (.08, (0, 0, 0)), (.24, (10, 0, 0)), (.36, (20, 0, 0)), (.5, (20, 0, 0))]}      # its left wing opens and brakes
    return {**lines, **quick, **wide, "pin hand.L": more(lines["pin hand.L"], *REST), "aim elbow.L": more(lines["aim elbow.L"], *RAISE), "head": lifted(lines["head"], brow, BROW, 0, 0),
            "at": lifted(lines["at"], share, 0, 0, KNEEL)}


def _recover(m, lines):
    """The left hand lies lower on this one: it comes to the robe from outside and in front, not through it."""
    k, share = tuple(a + b for a, b in zip(first.crouched(m)["pin hand.L"], REST)), [(.98, 1), (1.40, 0)]
    return {**lines, "head": lifted(lines["head"], share, BROW, 0, 0), "at": lifted(lines["at"], share, 0, 0, KNEEL), "aim elbow.L": lifted(lines["aim elbow.L"], share, *RAISE), "pin hand.L": [(.90, k), (1.02, (k[0] + .02, k[1] - .04, k[2] + .07)), (1.20, (.33, -.32, .30)), (1.42, (.32, -.36, .62)), (1.66, (.24, -.34, .92))],
            "face hand.L": [(1.00, first.crouched(m)["face hand.L"]), (1.30, (40, 0, -20))], "coat hand.L": [(0, (0, 0, 0)), (1.46, (0, 0, 0)), (1.86, (1, 0, 0))]}


def _take_off(m, lines):
    """While he bends the right hand slides down on his breast: the hood comes down there."""
    return {**lines, "coat hand.R": [(0, m.first("walk-loop")["coat hand.R"]), (.09, (1, 0, -.02)), (.20, (1, .010, -.075)), (.31, (1, .015, -.080)), (.41, (0, 0, -.05)), (1.0, (0, 0, 0))]}


def _shove(m, lines):
    """The right hand comes back to his breast from in front."""
    pin = [(s, v) for s, v in lines["pin hand.R"] if s < .5]
    there = m.first("walk-loop")["coat hand.R"]
    return {**lines, "coat hand.R": [(.04, there)] + [q for q in lines["coat hand.R"] if .04 < q[0] < .8] + [(.8, there)], "pin hand.R": pin + [(.57, (-.56, -.10, 1.24)), (.68, (-.30, -.33, 1.34))]}


def _sink(m, lines):
    """He walks with his hips a little behind his feet: from there he goes over into the lines of farewell.sink_diver()."""
    return {**lines, "at": lifted(lines["at"], [(0, 1), (.45, 0)], 0, m.first("walk-loop")["at"][1], 0)}


MENDED = {"sink": _sink, "dive-loop": _dive, "land": _land, "recover": _recover, "shove": _shove, "take_off": _take_off}


def walk_loop(m, need):
    """The walk of a heron or a marabou: long shins, small stiff steps, the shoulders high, the head thrust forward and low between them; it nods as the foot comes down. The
    wings hang from the raised elbows and swing late."""
    def stiff(phase):
        step, limp = wave(2 * phase, .06), wave(phase, .29)
        return {"at": (.006 * limp, .045, -.012 - .010 * limp), "hips": (5.0, 2.6 * wave(phase, .18), 0), "spine": (11.0 + .8 * step, -1.8 * wave(phase, .14), 0), "chest": (19.0 + 1.4 * wave(2 * phase, -.02), -2.0 * wave(phase, .08), 0),
                "head": (-13.0 + 4.0 * wave(2 * phase, -.14), 3.0 * wave(phase, -.10), 5.0 * wave(phase, .28)),
                "coat hand.L": (1, .010 * wave(phase, .1), .012 * step), "coat hand.R": (1, -.010 * wave(phase, .1), .012 * wave(2 * phase, -.1))}
    m.walk("walk-loop", 1.3, 1.0, stance=.58, lift=.050, lean=0.0, bob=.020, sway=.036, hip_twist=5.0, swing=0.0, heel=24.0, extra=stiff, late={"head": .08})


CLIPS = {**first.CLIPS, "walk-loop": walk_loop, **farewell.DIVER}
AIR["sink"] = {**farewell.AIR, "wing": farewell.AIR["bag"]}


def clips(rig, only=()):
    figure.like(rig, first.JOINTS, OUTER)
    return made(Clips(rig, *CLOTHS), CLIPS, only)


if __name__ == "__main__":
    robed.main(NAME, build, clips)
