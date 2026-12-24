"""drapery.py: mends the cloth of a scanned statue with the cloth of another one.

The mourners hold books, beads and their own hands before their coats, and two of them have a flat board on the back, where they stood against a tomb. A figure
that moves needs the coat alone. So the coat is unrolled like a map (how far the cloth lies from the statue's middle, for each height and direction), an area is
taken out, and the folds of another place, or of another statue, are laid in: their steepness is taken over, not their height, so no seam shows.

    a, b = unroll(clay.statue("1940_129")), unroll(clay.statue("1940_128"))
    coat = mend(clay.statue("1940_129"), a, [(area([(49, .309), (107, .309), (110, .16), (55, .155)]), b, lambda angle, z: (-angle - 62, z))])

Directions in degrees: 0 is the statue's front, + goes to its left, 180 is its back. Heights in metres of the statue (0.41 m tall).
"""
import bmesh
import bpy
import clay
import numpy as np
from clay import KINDS, Piece, smooth
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DARK, CLOTH = KINDS.index("dead_dark"), KINDS.index("dead_cloth")
AROUND = 360                                                     # columns: one for each degree


class Map:
    """far[row, column]: the distance of the cloth from the middle, in metres."""

    def __init__(self, z, middle, far):
        self.z, self.middle, self.far = z, middle, far

    def at(self, angle, z, table=None):
        """Values between the grid's points. `table`: another one of the same size."""
        t = self.far if table is None else table
        a = np.mod(np.asarray(angle, dtype=float) + 180.0, 360.0)
        r = np.clip((np.asarray(z, dtype=float) - self.z[0]) / (self.z[1] - self.z[0]), 0, len(self.z) - 1.001)
        i, j = r.astype(int), a.astype(int) % AROUND
        fi, fj = r - i, a - np.floor(a)
        k = (j + 1) % AROUND
        return (t[i, j] * (1 - fj) + t[i, k] * fj) * (1 - fi) + (t[i + 1, j] * (1 - fj) + t[i + 1, k] * fj) * fi

    def place(self, v):
        """(direction, distance from the middle, x and y of the middle) of corners."""
        mx, my = (np.interp(v[:, 2], self.z, self.middle[:, k]) for k in (0, 1))
        x, y = v[:, 0] - mx, v[:, 1] - my
        return np.degrees(np.arctan2(x, -y)), np.hypot(x, y), mx, my


def unroll(piece, low=0.085, high=0.345, step=0.0011):
    """The map of a standing figure, seen from outside: what lies under a fold does not show."""
    tree = BVHTree.FromPolygons(piece.v.tolist(), piece.f.tolist())
    z = np.arange(low, high, step)
    middle = []
    for h in z:
        q = piece.v[np.abs(piece.v[:, 2] - h) < 0.004][:, :2]
        middle.append((np.percentile(q, 2, axis=0) + np.percentile(q, 98, axis=0)) / 2)
    middle = np.array(middle)                                    # a calm line: each of its bends would show in all the folds at once
    middle = np.stack([np.polyval(np.polyfit(z - z.mean(), middle[:, k], 2), z - z.mean()) for k in (0, 1)], 1)
    far = np.zeros((len(z), AROUND))
    a = np.radians(np.arange(AROUND) - 180.0)
    ways = [Vector((np.sin(x), -np.cos(x), 0.0)) for x in a]
    for i, h in enumerate(z):
        spot = Vector((middle[i][0], middle[i][1], h))
        for j, way in enumerate(ways):
            hit = tree.ray_cast(spot + way * 0.3, -way, 0.3)
            far[i, j] = 0.3 - hit[3] if hit[0] is not None else np.nan
    hole = np.isnan(far)
    far[hole] = np.nanmean(far)
    return Map(z, middle, far)


def area(corners):
    """A test for directions and heights: inside the many-cornered area or not. An area may run past 180."""
    c = np.asarray(corners, dtype=float)

    def inside(angle, z):
        """`angle` as it comes, -180 to 180."""
        got = np.zeros(np.shape(angle), dtype=bool)
        for turn in (0.0, 360.0, -360.0):
            a, odd = angle + turn, np.zeros(np.shape(angle), dtype=bool)
            for (x1, y1), (x2, y2) in zip(c, np.roll(c, -1, axis=0)):
                with np.errstate(divide="ignore", invalid="ignore"):
                    odd ^= ((y1 > z) != (y2 > z)) & (a < (x2 - x1) * (z - y1) / (y2 - y1) + x1)
            got |= odd
        return got
    return inside


def _steps(inside, most=40):
    """How many cells deep in the area each cell lies; 0 outside."""
    deep, now = np.zeros(inside.shape), inside.copy()
    for _k in range(most):
        deep += now
        small = now & np.roll(now, 1, 1) & np.roll(now, -1, 1)
        small[1:] &= now[:-1]
        small[:-1] &= now[1:]
        small[-1] = False
        now = small
        if not now.any():
            break
    return deep


def _soft(t, size):
    """A blurred map; it runs round the figure, above and below its last row goes on."""
    k = np.arange(-int(3 * size), int(3 * size) + 1)
    w = np.exp(-0.5 * (k / size) ** 2)
    w /= w.sum()
    out = np.zeros_like(t)
    for step, share in zip(k, w):
        out += share * np.roll(t, step, 1)
    rows, done = np.arange(len(t)), np.zeros_like(t)
    for step, share in zip(k, w):
        done += share * out[np.clip(rows + step, 0, len(t) - 1)]
    return done


def folds(source, size=15.0):
    """Only the folds of a map, without the arms and the belly under them."""
    fine = _soft(source.far, 0.7)
    return fine - _soft(fine, size)


def valley(far, most=4):
    """The lowest place near each cell: there a new piece of cloth begins, and not on the tip of a finger that reaches over the edge."""
    return np.min([np.roll(far, k, 1) for k in range(-most, most + 1)], axis=0)


def clone(to, inside, source, where, strength=1.0, times=1500, bow=0.0):
    """New distances for the area: at its edge what is there, inside the steepness of the source's folds. Where the area reaches the lowest row it ends free.
    `bow`: how much the cloth stands out in the middle of the area, in metres."""
    angle, z = np.meshgrid(np.arange(AROUND) - 180.0, to.z)
    a, h = where(angle, z)
    fold = source.at(a, h, folds(source)) * strength
    if bow:
        deep = _steps(inside, 200)
        fold = fold + bow * _soft(np.sin(0.5 * np.pi * np.minimum(1.0, deep / max(1.0, deep.max()))), 4.0)
    first = int(np.argmin(inside.any(0))) if not inside.any(0).all() else 0
    turn = np.roll(np.arange(AROUND), -first)                    # so that the area lies in one piece
    columns, rows_ = np.flatnonzero(inside.any(0)[turn]), np.flatnonzero(inside.any(1))
    c0, c1, r0, r1 = max(columns[0] - 2, 0), columns[-1] + 3, max(rows_[0] - 2, 0), rows_[-1] + 3
    box = (slice(r0, r1), slice(c0, c1))
    u, fold, area_ = (t[:, turn][box] for t in (np.where(inside, to.far, valley(to.far)), fold, inside))
    wa, wz = 1.0 / (np.radians(1.0) * u[area_].mean()) ** 2, 1.0 / (to.z[1] - to.z[0]) ** 2

    def round_it(t):
        up, down = np.vstack([t[1:], t[-1:]]), np.vstack([t[:1], t[:-1]])
        left, right = np.hstack([t[:, 1:], t[:, -1:]]), np.hstack([t[:, :1], t[:, :-1]])
        return wa * (left + right) + wz * (up + down)
    whole = 2.0 * (wa + wz)
    steep = whole * fold - round_it(fold)
    u = u.copy()
    rows, columns = np.indices(u.shape)
    odd = (rows + columns) % 2 == 0
    parts = (area_ & odd, area_ & ~odd)
    for k in range(times):                                       # red-black with over-relaxation
        some = parts[k % 2]
        new = (round_it(u) + steep) / whole
        u[some] += (1.93 if k > 30 else 1.0) * (new[some] - u[some])
    out = to.far.copy()
    back = out[:, turn]
    back[box] = np.where(area_, u, back[box])
    out[:, turn] = back
    return out


def patch(to, inside, u, inner=0.55, edge=5):
    """The area as a closed piece: outside the new cloth, inside a wall deep in the statue; its edge dives under the old cloth."""
    wide = inside.copy()
    ring = np.zeros(inside.shape)
    for _k in range(edge):
        more = wide | np.roll(wide, 1, 1) | np.roll(wide, -1, 1)
        more[1:] |= wide[:-1]
        more[:-1] |= wide[1:]
        ring[more & ~wide] = _k + 1
        wide = more
    far = np.where(inside, u, valley(to.far) - 0.0016 * ring)
    a = np.radians(np.arange(AROUND) - 180.0)
    spots, number = [], -np.ones(inside.shape + (2,), dtype=int)
    ids = np.argwhere(wide)
    for layer, part in enumerate((far, inner * far)):
        r = part[wide]
        x = to.middle[ids[:, 0], 0] + r * np.sin(a[ids[:, 1]])
        y = to.middle[ids[:, 0], 1] - r * np.cos(a[ids[:, 1]])
        number[ids[:, 0], ids[:, 1], layer] = len(ids) * layer + np.arange(len(ids))
        spots.append(np.stack([x, y, to.z[ids[:, 0]]], 1))
    nxt = (np.arange(AROUND) + 1) % AROUND
    full = wide[:-1] & wide[1:] & wide[:-1][:, nxt] & wide[1:][:, nxt]
    i, j = np.nonzero(full)
    k = nxt[j]
    p, q, r, s = ((number[i + di, jj]) for di, jj in ((0, j), (0, k), (1, k), (1, j)))
    f = [np.stack([p[:, 0], q[:, 0], r[:, 0]], 1), np.stack([p[:, 0], r[:, 0], s[:, 0]], 1), np.stack([p[:, 1], r[:, 1], q[:, 1]], 1), np.stack([p[:, 1], s[:, 1], r[:, 1]], 1)]
    # the walls: where a full cell has an empty neighbour
    walls = []
    for one, two, empty in ((p, q, ~np.vstack([np.zeros((1, AROUND), bool), full[:-1]])[i, j]), (r, s, ~np.vstack([full[1:], np.zeros((1, AROUND), bool)])[i, j]),
                            (q, r, ~np.roll(full, -1, 1)[i, j]), (s, p, ~np.roll(full, 1, 1)[i, j])):
        o, t = one[empty], two[empty]
        walls += [np.stack([o[:, 0], o[:, 1], t[:, 1]], 1), np.stack([o[:, 0], t[:, 1], t[:, 0]], 1)]
    made = Piece(np.concatenate(spots), np.concatenate(f + walls), "dead_cloth")
    made.only(np.ones(len(made.f), dtype=bool))
    a_, b_, c_ = (made.v[made.f[:, m]] for m in range(3))
    if (np.cross(b_ - a_, c_ - a_) * a_).sum() < 0:
        made.f = made.f[:, ::-1].copy()
    return made


def push(piece, to, inside, u):
    """What stands in the area goes under the new cloth: the statue's own hands, books and boards."""
    deep = _steps(inside)
    angle, r, mx, my = to.place(piece.v)
    there = (piece.v[:, 2] > to.z[0]) & (piece.v[:, 2] < to.z[-1])
    d = to.at(angle, piece.v[:, 2], deep) * there
    new = np.where(d > 0.0, np.minimum(r, to.at(angle, piece.v[:, 2], u)) - np.minimum(0.0022 * d, 0.012), r)
    a = np.radians(angle)
    piece.v[:, 0], piece.v[:, 1] = mx + new * np.sin(a), my - new * np.cos(a)
    return piece


def mend(piece, to, areas):
    """`areas`: (area, the map its folds come from, where(angle, z) gives (angle, z) there[, dict(strength=, bow=)]). One after the other. Gives (one closed
    skin, the map as it is now)."""
    angle, z = np.meshgrid(np.arange(AROUND) - 180.0, to.z)
    covers, seam = [], np.zeros(angle.shape)
    for test, source, where, *more in areas:
        inside = test(angle, z)
        inside[-1:] = False
        u = clone(to, inside, source, where, **(more[0] if more else {}))
        push(piece, to, inside, u)
        covers.append(patch(to, inside, u))
        to = Map(to.z, to.middle, np.where(inside, u, to.far))
        seam = np.maximum(seam, 1.0 - smooth(1.5, 4.5, np.maximum(_steps(inside, 6), _steps(~inside, 6))))
    whole = clay.one_skin(piece, *covers)
    way, _r, _x, _y = to.place(whole.v)                          # the seams: soft valleys, no stitches
    near = to.at(way, whole.v[:, 2], seam) * (whole.v[:, 2] > to.z[0] + 0.002) * (whole.v[:, 2] < to.z[-1])
    return clay.ease(whole, 9, np.clip(near, 0.0, 1.0)), to


def hem(piece, height, wall=0.0030, deep=0.030):
    """Cuts a coat off at a height and opens it from below: the cloth is `wall` thick there, inside it is dark, and the lid lies `deep` above the hem."""
    shape = bmesh.new()
    shape.from_mesh(piece.mesh())
    got = bmesh.ops.bisect_plane(shape, geom=shape.verts[:] + shape.edges[:] + shape.faces[:], plane_co=(0, 0, height), plane_no=(0, 0, -1), clear_outer=True, dist=1e-7)
    rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    out = {}
    for e in rim:
        n = e.link_faces[0].normal
        flat = Vector((n.x, n.y, 0.0))
        for v in e.verts:
            out[v] = out.get(v, Vector()) + flat.normalized() * e.calc_length()
    corners = list(out)
    spots = np.array([v.co for v in corners])
    middle = (np.percentile(spots[:, :2], 2, axis=0) + np.percentile(spots[:, :2], 98, axis=0)) / 2
    angle, far = np.arctan2(spots[:, 0] - middle[0], spots[:, 1] - middle[1]), np.linalg.norm(spots[:, :2] - middle, axis=1)
    tube = np.full(120, np.inf)                                  # the lining is a tube inside all valleys of the folds
    np.minimum.at(tube, ((angle + np.pi) / (2 * np.pi) * 120).astype(int) % 120, far)
    for k in np.flatnonzero(np.isinf(tube)):
        tube[k] = min(tube[(k + d) % 120] for d in range(-20, 21))
    tube = np.min([np.roll(tube, d) for d in range(-3, 4)], axis=0)
    for _k in range(4):
        tube = 0.25 * np.roll(tube, 1) + 0.5 * tube + 0.25 * np.roll(tube, -1)
    steps = []
    for level, (shift, up) in enumerate(((wall, 0.0), (1.2 * wall, 0.45 * deep), (1.8 * wall, deep))):
        new = {}
        for k, v in enumerate(corners):
            if level == 0:
                n = out[v].normalized() if out[v].length > 0 else Vector()
                new[v] = shape.verts.new(v.co - n * shift)
            else:
                r = np.interp(np.degrees(angle[k]) + 180.0, np.arange(121) * 3.0, np.append(tube, tube[0])) - shift
                new[v] = shape.verts.new((middle[0] + r * np.sin(angle[k]), middle[1] + r * np.cos(angle[k]), v.co.z + up))
        steps.append(new)
    rows = [{v: v for v in corners}] + steps
    last = []
    for level in range(3):
        for e in rim:
            a, b = e.verts
            loop = next(c for c in e.link_loops if c.face in e.link_faces) if level == 0 and e.link_loops else None
            if loop is not None:                                 # against the way of the cloth's own face
                a, b = loop.link_loop_next.vert, loop.vert
                e.tag = a is e.verts[0]
            else:
                a, b = (e.verts[0], e.verts[1]) if e.tag else (e.verts[1], e.verts[0])
            face = shape.faces.new((rows[level][a], rows[level][b], rows[level + 1][b], rows[level + 1][a]))
            face.material_index = CLOTH if level == 0 else DARK
            if level == 2:
                last.append((rows[3][a], rows[3][b]))
    shape.edges.index_update()
    top = [shape.edges.get(pair) for pair in last]
    for face in bmesh.ops.holes_fill(shape, edges=[e for e in top if e is not None], sides=0)["faces"]:
        face.material_index = DARK
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return piece._from(shape)
