"""arms_cloth.py: what the warden's arms wear (make/look_arms.py): sleeves that fall by themselves, cuffs turned back over them, and bands that are
wound or strapped round a finger, a hand or a wrist.

A sleeve is a tube laid round the arm of make/arms_base.py, longer than the place it has: Blender's own cloth lets it fall and buckle against the
arm. What comes out is laid down again with few triangles; the folds that these cannot carry go into the finish, texel by texel. A band is laid on
the skin itself. Every point then moves with the skin under it, so that nothing cuts in when the elbow or a finger bends.

All of it is built on the RIGHT arm; the left one's things are mirrored. Places on the arm are (s, way): s in metres from the wrist up the arm,
way in degrees round it, 0 on the middle of the inner side, 90 on the thumb's side.

    worn = Worn(h)
    worn.sleeve(".R", "coat", ...)      worn.cuff(...)      worn.band(...)
    worn.write("arms_worn_a")           work/bases/arms_worn_a/: one square sheet of photographs for all of them
"""
import json
import math
import pathlib
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_base as base_arm
import arms_skin
import base
import bpy
import kit
import numpy as np
import photo
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from surface import noise

DENSE = arms_skin.DENSE
STEPS = 96                                                          # so many ways round a ring are kept
unit, step = arms_skin.unit, arms_skin.step
AT = kit.WORK / "arms"                                             # fallen cloth is kept here: it takes a minute to fall


def across(values, spots, round_=False):
    """Rows of values at the fractional rows `spots`, softly (Catmull and Rom)."""
    n = len(values)
    k = np.floor(spots).astype(int)
    t = (spots - k).reshape((-1,) + (1,) * (values.ndim - 1))
    pick = (lambda i: values[i % n]) if round_ else (lambda i: values[np.clip(i, 0, n - 1)])
    a, b, c, d = pick(k - 1), pick(k), pick(k + 1), pick(k + 2)
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def finer(grid, times, closed=True):
    """The same grid with `times` as many rows and columns, softly between them."""
    rows, cols = grid.shape[:2]
    out = across(grid, np.linspace(0, rows - 1, (rows - 1) * times + 1))
    spots = np.arange(cols * times) / times if closed else np.linspace(0, cols - 1, (cols - 1) * times + 1)
    return np.swapaxes(across(np.swapaxes(out, 0, 1), spots, closed), 0, 1)


class Limb:
    """The arm as a stack of rings, and its skin to ask what lies nearest."""

    def __init__(self, h):
        self.h, points = h, h["view"]
        rings = []
        for row, ways in zip(h["rows"], h["ways"]):
            p, w = points[row], np.asarray(ways, float)
            order = np.argsort(w % 360.0)
            w, p = (w % 360.0)[order], p[order]
            p, w = np.concatenate([p[-2:], p, p[:2]]), np.concatenate([w[-2:] - 360.0, w, w[:2] + 360.0])
            wanted = np.arange(STEPS) * 360.0 / STEPS
            spots = np.interp(wanted, w, np.arange(len(w)))
            rings.append(across(p, spots))
        self.rings = np.array(rings)
        middle = self.rings.mean(1)
        self.s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))]
        self.long = self.s[-1]
        self.skin = BVHTree.FromPolygons([Vector(p) for p in points], [tuple(t) for t in h["triangles"]])
        self.corners = np.array(h["triangles"])
        wrist, elbow = np.array(base_arm.WRIST), np.array(base_arm.ELBOW)
        j = int(np.argmin(np.linalg.norm(middle - elbow, axis=1)))
        self.elbow = float(self.s[j])
        ring = self.rings[3] - middle[3]
        self.flip = 1.0
        thumb = arms_skin.frame("hand")[0][:, 0]
        if (ring[STEPS // 4] @ thumb) < 0.0:                        # way 90 is the thumb's side
            self.rings = np.roll(self.rings[:, ::-1], 1, axis=1)

    def ring(self, s):
        """Middle, points and ways out (STEPS of each) at s; a list of s gives rows of them."""
        s = np.atleast_1d(np.asarray(s, float))
        spots = np.interp(s, self.s, np.arange(len(self.s)))
        points = across(self.rings, spots)
        beyond = np.maximum(s - self.long, 0.0)                     # past the end it goes on as it was
        on = unit(self.rings[-1].mean(0) - self.rings[-3].mean(0))
        points = points + beyond[:, None, None] * on
        middle = points.mean(1)
        axis = unit(across(self.rings, np.minimum(spots + 0.2, len(self.s) - 1)).mean(1) - across(self.rings, np.maximum(spots - 0.2, 0)).mean(1))
        out = points - middle[:, None]
        out = unit(out - (out * axis[:, None]).sum(-1, keepdims=True) * axis[:, None])
        return middle, points, out

    def tube(self, s, ease, cols):
        """Points (rows, cols) round the arm at the places s, `ease` metres off the skin: a number, or (rows, cols)."""
        _middle, points, out = self.ring(s)
        ways = np.arange(cols) * STEPS / cols
        swap = lambda a: np.swapaxes(across(np.swapaxes(a, 0, 1), ways, True), 0, 1)
        points, out = swap(points), unit(swap(out))
        return points + out * np.broadcast_to(np.asarray(ease, float), (len(points), 1) if np.ndim(ease) < 2 else np.shape(ease))[..., None]

    def shares(self, points):
        """What each bone has of the skin that lies next to these points."""
        flat, out = points.reshape(-1, 3), []
        spots, shares = self.h["view"], self.h["shares"]
        for p in flat:
            at, _n, k, _far = self.skin.find_nearest(Vector(p))
            tri = self.corners[k]
            a, b, c = spots[tri]
            area = np.cross(b - a, c - a)
            size = max(area @ area, 1e-18)
            q = np.array(at)
            u, v = np.cross(c - b, q - b) @ area / size, np.cross(a - c, q - c) @ area / size
            w = np.clip([u, v, 1.0 - u - v], 0.0, 1.0)
            out.append((w / w.sum()) @ shares[tri])
        return np.array(out).reshape(points.shape[:-1] + (-1,))


def quads(rows, cols, closed=True):
    """The faces of a grid whose columns run round: seen from outside they turn the right way (rows run up the arm)."""
    out = []
    for j in range(rows - 1):
        for i in range(cols if closed else cols - 1):
            k = (i + 1) % cols
            out.append((j * cols + i, j * cols + k, (j + 1) * cols + k, (j + 1) * cols + i))
    return out


def fall(name, limb, placed, rest, held, about, solids=(), fresh=False):
    """Lets a tube of cloth fall. `placed`: where it starts (rows, cols, 3); `rest`: the same tube as it was sewn; `held`: how firmly each row is
    held (0 to 1). `about`: mass, stiff, bend, thick, frames. `solids`: other things it lies on, as (points, faces). Kept in work/arms/<name>.npz."""
    file = AT / (name + ".npz")
    if file.exists() and not fresh:
        return np.load(file)["spots"]
    began, rows, cols = time.time(), *placed.shape[:2]
    scene = bpy.context.scene
    home = bpy.data.collections.new("fall")
    scene.collection.children.link(home)
    made = []

    def thing(word, points, faces):
        mesh = bpy.data.meshes.new(word)
        mesh.from_pydata(np.asarray(points).reshape(-1, 3).tolist(), [], [tuple(f) for f in faces])
        item = bpy.data.objects.new(word, mesh)
        home.objects.link(item)
        made.append(item)
        return item
    for k, (points, faces) in enumerate([(limb.h["view"], limb.h["triangles"]), *solids]):
        item = thing("solid", points, faces)
        item.modifiers.new("solid", "COLLISION")
        item.collision.thickness_outer, item.collision.thickness_inner = about["thick"] * 0.5, 0.01
        item.collision.cloth_friction = about.get("grip", 12.0)
        item.collision.damping = 0.6
    flat = placed.reshape(-1, 3) * 1000.0
    uneven = noise(flat[:, 0] * 0.035, flat[:, 1] * 0.035, flat[:, 2] * 0.035, about.get("seed", 1)).reshape(rows, cols) - 0.5
    out = unit(placed - placed.mean(1, keepdims=True))
    cloth = thing("cloth", placed + out * (uneven * 2.0 * about.get("shake", 0.003) * (1.0 - np.asarray(held))[:, None])[..., None], quads(rows, cols))
    group = cloth.vertex_groups.new(name="held")
    for j, much in enumerate(held):
        if much > 0.0:
            group.add(list(range(j * cols, (j + 1) * cols)), float(much), "REPLACE")
    cloth.shape_key_add(name="placed")
    sewn = cloth.shape_key_add(name="sewn")
    sewn.data.foreach_set("co", rest.astype(np.float32).ravel())
    sewn.value = 0.0
    made_ = cloth.modifiers.new("cloth", "CLOTH")
    s, c = made_.settings, made_.collision_settings
    s.quality, s.mass, s.vertex_group_mass, s.pin_stiffness = about.get("quality", 8), about["mass"], "held", 1.0
    s.tension_stiffness = s.compression_stiffness = about["stiff"]
    s.shear_stiffness, s.bending_stiffness = about["stiff"] * 0.35, about["bend"]
    s.tension_damping = s.compression_damping = s.shear_damping = 8.0
    s.air_damping, s.bending_damping = 3.0, 1.0
    s.rest_shape_key = sewn
    c.use_collision, c.distance_min, c.use_self_collision, c.self_distance_min, c.collision_quality = True, about["thick"], True, about["thick"], 3
    scene.gravity = (0.0, 0.0, -9.8)
    frames = about.get("frames", 60)
    made_.point_cache.frame_start, made_.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        scene.frame_set(f)
    got = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    spots = np.empty(len(got.vertices) * 3, dtype=np.float32)
    got.vertices.foreach_get("co", spots)
    spots = spots.reshape(placed.shape).astype(float)
    for _k in range(about.get("even", 1)):
        spots = 0.25 * np.roll(spots, 1, 1) + 0.5 * spots + 0.25 * np.roll(spots, -1, 1)
        spots[1:-1] = 0.25 * spots[:-2] + 0.5 * spots[1:-1] + 0.25 * spots[2:]
    for item in made:
        bpy.data.objects.remove(item)
    bpy.data.collections.remove(home)
    AT.mkdir(parents=True, exist_ok=True)
    np.savez(file, spots=spots)
    print("cloth: %s fell in %.0f s, moved %.1f mm on the mean" % (name, time.time() - began, 1000 * np.linalg.norm(spots - placed, axis=-1).mean()), flush=True)
    return spots


# ------------------------------------------------------------------------------------------------ what it is made of
def tile(name, wide, colour, contrast=1.0, deep=1.0, rough=None):
    """Cloth or leather after a photograph of Poly Haven (CC0, work/photos), in a colour of ours: a function of (u, v in metres)."""
    halves, _mean = photo.scan(name)

    def seen(u, v, _s, _way):
        got = photo.at(halves, u / wide, v / wide, wide * DENSE)
        light = got[:, :3].mean(-1, keepdims=True)
        return np.array(colour, dtype=np.float32) * np.clip(light, 0.1, 3.0) ** contrast, got[:, 3] * deep, got[:, 4] * deep, got[:, 5] if rough is None else np.full(len(u), rough, dtype=np.float32)
    return seen


def knit(colour, wide=0.0050, tall=0.0036, deep=0.0011, rib=None, seed=3):
    """Hand-knitted wool: each stitch a V of two strands. `rib`: (from, to) in metres of s where two smooth stitches stand beside two sunken ones."""
    def height(u, v, s):
        a = v / wide
        column = np.floor(a)
        x = np.abs((a - column) - 0.5) * 2.0                        # 0 in the middle of a stitch, 1 between two
        leg = 1.0 - np.abs(x - 0.5) * 2.0
        b = u / tall + 0.55 * x + 0.13 * (noise(column * 0.71, u / tall * 0.21, seed=seed) - 0.5)
        strand = np.sqrt(np.clip(1.0 - (2.0 * (b - np.floor(b)) - 1.0) ** 2, 0.0, 1.0))
        smooth = (0.30 + 0.70 * strand) * np.clip(leg * 1.6, 0.0, 1.0) ** 0.6
        if rib is None:
            return smooth
        within = step(rib[0] - 0.002, rib[0], s) * step(rib[1] + 0.002, rib[1], s)
        sunken = (np.floor(column / 2.0) % 2.0)
        c = u / tall + 0.5 * (column % 2.0)
        bump = np.sqrt(np.clip(1.0 - (2.0 * (c - np.floor(c)) - 1.0) ** 2, 0.0, 1.0)) * (1.0 - 0.6 * x)
        edge = (a / 2.0) % 2.0
        well = step(0.0, 0.18, np.abs(edge - 1.0)) * step(1.0, 0.82, np.abs(edge - 1.0))
        return smooth * (1.0 - within) + within * np.where(sunken > 0.5, 0.35 * bump - 0.75 * well, smooth + 0.3 * well)

    def seen(u, v, s, _way):
        e = 0.5 / DENSE
        here = height(u, v, s)
        along, aside = (height(u + e, v, s + e) - height(u - e, v, s - e)) / (2 * e) * deep, (height(u, v + e, s) - height(u, v - e, s)) / (2 * e) * deep
        fleck = noise(u * 900.0, v * 900.0, seed=seed + 1) * 0.5 + noise(u * 300.0, v * 300.0, seed=seed + 2) * 0.5
        light = (0.78 + 0.27 * np.clip(here, -0.7, 1.2)) * (0.76 + 0.48 * fleck)
        return np.array(colour, dtype=np.float32) * np.clip(light, 0.08, 1.5)[:, None], np.clip(along, -1.1, 1.1), np.clip(aside, -1.1, 1.1), np.full(len(u), 0.92, dtype=np.float32)
    return seen


# ------------------------------------------------------------------------------------------------ all that is worn
class Worn:
    def __init__(self, h, fresh=False):
        self.h, self.limb, self.pieces, self.fresh = h, Limb(h), [], fresh
        self.under = {".L": [], ".R": []}                            # what already lies on each arm, for the next thing to lie on
        self.next, self.shelf, self.left = [0.01, 0.01], 0.0, 0.0
        n = arms_skin.SIDE
        self.colour, self.way, self.rough = np.zeros((n, n, 3), dtype=np.float32), np.zeros((n, n, 3), dtype=np.float32), np.zeros((n, n, 1), dtype=np.float32)
        self.there = np.zeros((n, n), dtype=bool)
        self.pen = np.zeros((n, n, 2), dtype=np.float16)             # its strokes of ink, as arms_skin.Strokes gives them
        self.hidden = {".L": np.zeros(len(h["triangles"]), dtype=bool), ".R": np.zeros(len(h["triangles"]), dtype=bool)}

    def room(self, long, wide):
        """A free place on the sheet, `long` along u and `wide` along v, on shelves."""
        size = base_arm.SHEET
        if self.next[0] + long > size - 0.01:
            self.next = [0.01, self.next[1] + self.shelf + 0.008]
            self.shelf = 0.0
        spot = tuple(self.next)
        if spot[1] + wide > size - 0.005:
            raise RuntimeError("the sheet is full: %.2f of %.2f m" % (spot[1] + wide, size))
        self.next[0] += long + 0.008
        self.shelf = max(self.shelf, wide)
        return spot

    def lay(self, side, grid, cloth, few, s_of, wide=None, smooth=6, tint=None, closed=True, shares=None, fold=1.0, name="", keep_rows=(), limit=None):
        """Lays a grid (rows, cols, 3) down with few triangles: every few[0]-th row and few[1]-th column (rows in `keep_rows` stay). Its folds and `cloth` go on to
        the sheet. `s_of`: where on the arm each row lies. `wide`: metres round it. `tint(u, v, s, way)`: more colour."""
        rows, cols = grid.shape[:2]
        ring = np.concatenate([grid, grid[:, :1]], 1) if closed else grid
        along = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=-1).mean(1))]
        wide = wide or float(np.linalg.norm(np.diff(ring, axis=1), axis=-1).sum(1).mean())
        n = ring.shape[1]
        u0, v0 = self.room(along[-1], wide)
        some = sorted(set(range(0, rows, few[0])) | {0, rows - 1} | set(keep_rows))
        cols_ = list(range(0, cols, few[1])) + ([] if closed else [cols - 1] * ((cols - 1) % few[1] != 0))
        # ---- the few points: the high grid, a little evened out, so that no fold is caught at its edge
        soft = ring[:, :-1] if closed else ring
        low = soft.copy()
        kr, kc = max(1, few[0] // 2), max(1, few[1] // 2)
        if kc > 1 or kr > 1:
            for axis, k in ((1, kc), (0, kr)):
                for _t in range(k):
                    a, b = np.roll(low, 1, axis), np.roll(low, -1, axis)
                    if axis == 0:
                        a[0], b[-1] = low[0], low[-1]
                    elif not closed:
                        a[:, 0], b[:, -1] = low[:, 0], low[:, -1]
                    low = 0.25 * a + 0.5 * low + 0.25 * b
        low = low[some][:, cols_]
        m = len(cols_)
        points = low.reshape(-1, 3)
        faces, uvs = [], []
        v_at = np.array(cols_ + ([cols] if closed else [])) / (n - 1) * wide
        for j in range(len(some) - 1):
            for i in range(m if closed else m - 1):
                k = (i + 1) % m
                a, b, c, d = j * m + i, j * m + k, (j + 1) * m + k, (j + 1) * m + i
                ua, ub, va, vb = u0 + along[some[j]], u0 + along[some[j + 1]], v0 + v_at[i], v0 + v_at[i + 1]
                flat = [(ua, va), (ua, vb), (ub, vb), (ub, va)]
                if np.linalg.norm(points[a] - points[c]) <= np.linalg.norm(points[b] - points[d]):
                    faces += [(a, b, c), (a, c, d)]
                    uvs += [[flat[0], flat[1], flat[2]], [flat[0], flat[2], flat[3]]]
                else:
                    faces += [(a, b, d), (b, c, d)]
                    uvs += [[flat[0], flat[1], flat[3]], [flat[1], flat[2], flat[3]]]
        tri = points[np.array(faces)] - points.mean(0)              # it looks out: then it holds a volume above nothing. All that follows, light on the folds and their slopes, hangs on it
        if np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() < 0.0:
            faces, uvs = [f[::-1] for f in faces], [t[::-1] for t in uvs]
        # ---- its shares: those of the skin next to it, evened out
        if shares is None:
            shares = self.limb.shares(low)
            for _k in range(smooth):
                a, b = np.roll(shares, 1, 1), np.roll(shares, -1, 1)
                c, d = np.concatenate([shares[:1], shares[:-1]]), np.concatenate([shares[1:], shares[-1:]])
                shares = 0.4 * shares + 0.15 * (a + b + c + d)
        else:
            shares = shares[some][:, cols_]
        shares = shares.reshape(-1, shares.shape[-1])
        if limit is not None:                                       # only these bones may move it
            some_ = [base_arm.BONES.index(b) for b in limit]
            only = np.zeros_like(shares)
            only[:, some_] = shares[:, some_]
            shares = only
        least = np.sort(shares, 1)[:, -4][:, None]
        shares = np.where(shares >= least, shares, 0.0)
        shares /= shares.sum(1, keepdims=True)
        self.pieces.append({"side": side, "points": points, "faces": faces, "uv": uvs, "shares": shares, "name": name})
        # ---- the sheet
        px, py = int(math.ceil(along[-1] * DENSE)) + 1, int(math.ceil(wide * DENSE)) + 1
        x0, y0 = int(round(u0 * DENSE)), int(round(v0 * DENSE))
        u = np.minimum((np.arange(px) + 0.5 + x0) / DENSE - u0, along[-1])
        v = np.clip((np.arange(py) + 0.5 + y0) / DENSE - v0, 0.0, wide)
        r, c = np.interp(u, along, np.arange(rows)), v / wide * (n - 1)
        fine = across(ring[:, :-1] if closed else ring, r)
        fine = np.swapaxes(across(np.swapaxes(fine, 0, 1), c, closed), 0, 1)            # (px, py, 3)
        rr, cc = np.interp(u, along[some], np.arange(len(some))), np.interp(v, v_at, np.arange(len(v_at)))
        lowring = np.concatenate([low, low[:, :1]], 1) if closed else low
        line = lambda a, t: a[np.floor(np.minimum(t, len(a) - 1 - 1e-6)).astype(int)] * (1 - (t - np.floor(np.minimum(t, len(a) - 1 - 1e-6))))[:, None, None] + a[np.minimum(np.floor(np.minimum(t, len(a) - 1 - 1e-6)).astype(int) + 1, len(a) - 1)] * (t - np.floor(np.minimum(t, len(a) - 1 - 1e-6)))[:, None, None]
        normals = np.zeros_like(points)
        tri = np.array(faces)
        out = np.cross(points[tri[:, 1]] - points[tri[:, 0]], points[tri[:, 2]] - points[tri[:, 0]])
        for k in range(3):
            np.add.at(normals, tri[:, k], out)
        normals = unit(normals).reshape(len(some), m, 3)
        normals = np.concatenate([normals, normals[:, :1]], 1) if closed else normals
        lay = lambda grid_: np.swapaxes(line(np.swapaxes(line(grid_, rr), 0, 1), cc), 0, 1)
        flat_, up = lay(lowring), unit(lay(normals))
        du, dv = np.gradient(fine, axis=0) * DENSE, np.gradient(fine, axis=1) * DENSE
        high = unit(np.cross(dv, du))
        high = high * np.sign((high * up).sum(-1, keepdims=True) + 1e-9)
        t = np.gradient(flat_, axis=0)
        t = unit(t - up * (t * up).sum(-1, keepdims=True))
        b = np.cross(up, t)
        b = b * np.sign((b * np.gradient(flat_, axis=1)).sum(-1).mean())
        deep = np.maximum((high * up).sum(-1), 0.35)
        sx, sy = -(high * t).sum(-1) / deep * fold, -(high * b).sum(-1) / deep * fold
        lift = ((fine - flat_) * up).sum(-1)                         # over (+) or under the few faces
        s = np.interp(r, np.arange(rows), s_of)
        U, V = np.meshgrid(u, v, indexing="ij")
        S, W = np.meshgrid(s, v / wide * 360.0, indexing="ij")
        got, cx, cy, dull = cloth(U.ravel().astype(np.float32), V.ravel().astype(np.float32), S.ravel().astype(np.float32), W.ravel().astype(np.float32))
        got, cx, cy, dull = got.reshape(px, py, 3), cx.reshape(px, py), cy.reshape(px, py), dull.reshape(px, py)
        bend = np.gradient(np.gradient(fine, axis=0), axis=0) + np.gradient(np.gradient(fine, axis=1), axis=1)
        ridge = -(bend * high).sum(-1) * DENSE ** 2                  # one over the radius of the fold: plus on its back
        for axis in (0, 1):
            for _k in range(3):
                ridge = (np.roll(ridge, 2, axis) + ridge + np.roll(ridge, -2, axis)) / 3.0
        got = got * (1.0 + 0.30 * np.clip(ridge / 130.0, -1.0, 1.0) + 0.05 * np.clip(lift / 0.003, -1.0, 1.0))[..., None]
        if tint is not None:
            got = got * tint(U, V, S, W, ridge)
        rows_, cols__ = (np.arange(py) + y0), (np.arange(px) + x0)
        spot = np.ix_(rows_, cols__)
        self.colour[spot], self.rough[spot], self.there[spot] = np.clip(np.swapaxes(got, 0, 1), 0.003, 0.9), np.clip(dull.T[..., None], 0.1, 1.0), True
        if hasattr(cloth, "ink"):
            self.pen[spot] = np.swapaxes(cloth.ink(U.ravel().astype(np.float32), V.ravel().astype(np.float32), S.ravel().astype(np.float32), W.ravel().astype(np.float32)).reshape(px, py, 2), 0, 1)
        way = np.stack([-(sx + cx), -(sy + cy), np.ones_like(sx)], -1)
        self.way[spot] = np.swapaxes(unit(way), 0, 1)
        return low

    def solid(self, grid):
        rows, cols = grid.shape[:2]
        return grid.reshape(-1, 3), quads(rows, cols)

    def sleeve(self, side, name, cloth, ends, ease, longer, about, rows=32, cols=28, held=None, wide=1.0, tint=None, folds=None, trace=1.0, few=(4, 4), fine=4):
        """A sleeve from ends[0] to ends[1] (s, metres), `longer` times as long as that place, `ease` metres off the skin (a number, or a function of
        (s, way)). `folds`: a function of (s, way) too: folds that are laid before it falls (they count as its own length). `held`: how firmly each
        row is held, a function of s."""
        s = np.linspace(*ends, rows)
        ways = np.arange(cols) * 360.0 / cols
        loose = np.broadcast_to(ease(s[:, None], ways[None]) if callable(ease) else float(ease), (rows, cols))
        placed = self.limb.tube(s, loose, cols)
        ring = np.concatenate([placed, placed[:, :1]], 1)
        girth = np.linalg.norm(np.diff(ring, axis=1), axis=-1).sum(1) * wide
        if folds is not None:
            placed = self.limb.tube(s, loose + np.broadcast_to(folds(s[:, None], ways[None]), (rows, cols)), cols)
        far = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(placed, axis=0), axis=-1).mean(1))] * longer
        turn = np.radians(ways)
        rest = np.stack([girth[:, None] / math.tau * np.cos(turn), girth[:, None] / math.tau * np.sin(turn), np.broadcast_to(far[:, None], (rows, cols))], -1)
        hold = [1.0 if k < 1 or k >= rows - 2 else 0.0 for k in range(rows)] if held is None else [held(x) for x in s]
        grid = finer(fall(name, self.limb, placed, rest, hold, about, [self.solid(g) for g, _s in self.under[side]], self.fresh), fine)
        s_of = np.linspace(*ends, len(grid))
        self.under[side].append((grid, s_of))
        self.lay(side, grid, cloth, few, s_of, tint=tint, name=name, fold=trace)
        return grid, s_of

    def cuff(self, side, name, cloth, start, profile, over=None, ease=0.0, cols=56, few=(1, 2), wave=0.0010, seed=1.0, tint=None, lobes=(2, 5, 9), keep=True):
        """A band of cloth turned back round the arm: `profile`: [(metres off what lies under it, metres up the arm from `start`)], from inside out. It follows
        what lies under it: `over`, (grid, s of its rows) as a sleeve gives them, or the skin with `ease` as for a sleeve. A row whose first number is None lies
        in the skin: there the cloth ends, deep inside the sleeve."""
        far = np.array([p[1] for p in profile]) + start
        ends = np.array([p[0] is None for p in profile])
        off = np.array([p[0] or 0.0 for p in profile])
        middle, points, out = self.limb.ring(far)
        ways = np.arange(cols) * STEPS / cols
        swap = lambda a: np.swapaxes(across(np.swapaxes(a, 0, 1), ways, True), 0, 1)
        points, out = swap(points), unit(swap(out))
        base_ = np.linalg.norm(points - middle[:, None], axis=-1)
        if over is None:
            base_ = base_ + (ease(far[:, None], np.arange(cols)[None] * 360.0 / cols) if callable(ease) else ease)
        else:                                                       # how far the thing under it stands off the middle, there
            flat = over[0].reshape(-1, 3)
            for j in range(len(far)):
                there = float(np.clip(far[j], over[1][0] + 0.004, over[1][-1] - 0.004))
                axis = unit(self.limb.ring([there + 0.004])[0][0] - self.limb.ring([there - 0.004])[0][0])
                q = flat - self.limb.ring([there])[0][0]
                near = np.abs(q @ axis) < 0.012
                q = q[near] - np.outer(q[near] @ axis, axis)
                length, looks = np.linalg.norm(q, axis=1), unit(q)
                for i in range(cols):
                    hit = looks @ out[j, i] > math.cos(math.radians(9.0))
                    if hit.any():
                        base_[j, i] = max(base_[j, i], np.percentile(length[hit], 90))
            for _k in range(3):
                base_ = 0.25 * np.roll(base_, 1, 1) + 0.5 * base_ + 0.25 * np.roll(base_, -1, 1)
        angle = np.arange(cols) * math.tau / cols
        ripple = sum(a * np.sin(n * angle[None] + seed * (1.0 + 0.7 * n) + 0.25 * np.arange(len(far))[:, None] * (0.3 + 0.1 * n)) for n, a in zip(lobes, (1.0, 0.6, 0.4)))
        grid = middle[:, None] + out * (base_ + off[:, None] + wave * ripple)[..., None]
        shift = sum(a * np.sin(n * angle[None] + 2.1 * seed + n) for n, a in zip(lobes, (1.0, 0.7, 0.3))) * wave * 1.2
        axis = unit(self.limb.ring(far + 0.004)[0] - self.limb.ring(far - 0.004)[0])
        grid = grid + axis[:, None] * shift[..., None]
        grid[ends] = (points - out * 0.0025)[ends]
        if keep:
            self.under[side].append((grid, far))
        self.lay(side, grid, cloth, few, far, tint=tint, name=name)
        return grid, far

    def girdle(self, side, name, cloth, middle, half, thick, cols=40, fine=4, taut=0.6):
        """A taut band of leather round the hand, over the root of the thumb. `middle` and `half`: functions of the way round it (degrees: 0 in the palm, 90 at
        the thumb, 180 on the back): where its middle runs, in metres from the wrist toward the fingers, and half its width there. `cloth` gets the metres
        across the band in place of s. `taut`: how far it spans the hollows instead of lying in them."""
        turned, head = arms_skin.frame("hand")
        rows = ((-1.0, -0.0007), (-0.965, 0.85 * thick), (-0.6, thick), (0.0, thick), (0.6, thick), (0.965, 0.85 * thick), (1.0, -0.0007))
        many = 180
        ways = np.arange(many) * 360.0 / many
        turn = np.radians(ways)
        grid, shares = np.zeros((len(rows), cols * fine, 3)), np.zeros((len(rows), cols * fine, self.h["shares"].shape[1]))
        for j, (t, high) in enumerate(rows):
            y = middle(ways) + t * half(ways)
            far, own = np.zeros(many), np.zeros((many, shares.shape[2]))
            most = np.zeros(many)
            for i in range(many):
                way = turned[:, 0] * math.sin(turn[i]) + turned[:, 2] * math.cos(turn[i])
                for more in (0.0,) if high < 0.0 else (0.0, -0.003, 0.003):
                    start = head + turned[:, 1] * (y[i] + more)
                    at, share = self.hit(start, way, 0.075)
                    if more == 0.0:
                        far[i], own[i] = (at - start) @ way, share
                    most[i] = max(most[i], (at - start) @ way)
            if high > 0.0:
                most = np.max([np.roll(most, k) for k in (-2, -1, 0, 1, 2)], axis=0)      # the highest skin near by
                far = most.copy()                                   # and the outline that a cord pulled round it would have
                flat = np.stack([far * np.sin(turn), far * np.cos(turn)], 1)
                hull = np.array([min(max(flat @ np.array([math.sin(b), math.cos(b)])) / math.cos(b - a) for b in np.radians(np.arange(-60.0, 61.0, 6.0)) + a) for a in turn])
                far = far + taut * np.maximum(hull - far, 0.0)
                for _k in range(6):
                    far = np.maximum(0.25 * np.roll(far, 1) + 0.5 * far + 0.25 * np.roll(far, -1), most)
            points = head + turned[:, 1] * y[:, None] + (far + high)[:, None] * (turned[:, 0] * np.sin(turn)[:, None] + turned[:, 2] * np.cos(turn)[:, None])
            ring = np.concatenate([points, points[:1]])
            long = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]
            spots = np.interp(np.arange(cols * fine) / (cols * fine) * long[-1], long, np.arange(many + 1))
            grid[j], shares[j] = across(points, spots, True), across(own, spots, True)
        for _k in range(4):
            shares = 0.25 * np.roll(shares, 1, 1) + 0.5 * shares + 0.25 * np.roll(shares, -1, 1)
        shares = np.maximum(shares, 0.0) / np.maximum(shares, 0.0).sum(-1, keepdims=True)
        wide = 2.0 * half(ways).mean()
        # the skin that lies well under it is left out
        q = (self.h["view"][self.limb.corners] - head) @ turned
        way = np.degrees(np.arctan2(q[..., 0], q[..., 2])) % 360.0
        under = (np.abs(q[..., 1] - middle(way.ravel()).reshape(way.shape)) < half(way.ravel()).reshape(way.shape) - 0.0025).all(1)
        thumb = self.h["shares"][self.limb.corners][:, :, [base_arm.BONES.index("thumb2"), base_arm.BONES.index("thumb3")]].sum(2).max(1)
        self.hidden[side] |= under & np.array(self.h["is_hand"]) & (thumb < 0.3)
        self.lay(side, grid, cloth, (1, fine), np.array([(t + 1.0) / 2.0 * wide for t, _h in rows]), name=name, shares=shares)
        return grid

    def put(self, side, name, points, faces, flat, shares, cloth, deep, way):
        """Any triangles with their own places on the sheet (metres): moved to a free place there, and painted."""
        low, high = flat.reshape(-1, 2).min(0), flat.reshape(-1, 2).max(0)
        spot = np.array(self.room(*(high - low + 0.004))) + 0.002
        moved = flat - low + np.round(spot * DENSE) / DENSE
        least = np.sort(shares, 1)[:, -4][:, None]
        shares = np.where(shares >= least, shares, 0.0)
        shares = shares / shares.sum(1, keepdims=True)
        self.pieces.append({"side": side, "points": points, "faces": [tuple(f) for f in faces], "uv": [[tuple(c) for c in t] for t in moved], "shares": shares, "name": name})
        x0, y0 = np.floor(moved.reshape(-1, 2).min(0) * DENSE).astype(int) - 2
        x1, y1 = np.ceil(moved.reshape(-1, 2).max(0) * DENSE).astype(int) + 3
        wide, tall = x1 - x0, y1 - y0
        which, parts = np.full((tall, wide), -1, dtype=int), np.zeros((tall, wide, 3))
        for k, (a, b, c) in enumerate(moved * DENSE - 0.5 - np.array([x0, y0])):
            box = np.array([a, b, c])
            i0, j0 = np.maximum(np.floor(box.min(0)).astype(int), 0)
            i1, j1 = np.ceil(box.max(0)).astype(int) + 1
            x, y = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1))
            area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(area) < 1e-9 or x.size == 0:
                continue
            p = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / area
            q = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / area
            hit = (p > -0.02) & (q > -0.02) & (p + q < 1.02)
            which[y[hit], x[hit]] = k
            parts[y[hit], x[hit]] = np.stack([p[hit], q[hit], 1.0 - p[hit] - q[hit]], 1)
        rows, cols = np.nonzero(which >= 0)
        tri, part = faces[which[rows, cols]], parts[rows, cols]
        of = lambda values: (values[tri] * part).sum(1).astype(np.float32)
        got, cx, cy, dull = cloth(((cols + x0 + 0.5) / DENSE).astype(np.float32), ((rows + y0 + 0.5) / DENSE).astype(np.float32), of(deep), of(way))
        spot = (rows + y0, cols + x0)
        self.colour[spot], self.rough[spot], self.there[spot] = np.clip(got, 0.003, 0.9), np.clip(dull[:, None], 0.1, 1.0), True
        self.way[spot] = unit(np.stack([-cx, -cy, np.ones_like(cx)], -1))

    def spot(self, over, s, way):
        """A place on a cuff (grid, s of its rows), and its ways: round the arm, up the arm, out."""
        grid, rows = over
        j = float(np.interp(s, rows, np.arange(len(rows))))
        cols = grid.shape[1]
        i = way / 360.0 * cols
        at = across(grid, np.array([j]))[0]
        on = across(grid, np.array([min(j + 0.3, len(grid) - 1)]))[0] - across(grid, np.array([max(j - 0.3, 0)]))[0]
        p, aside = across(at, np.array([i]), True)[0], across(at, np.array([i + 0.5]), True)[0] - across(at, np.array([i - 0.5]), True)[0]
        up = unit(np.cross(aside, across(on, np.array([i]), True)[0]))
        up = up * np.sign(up @ (p - at.mean(0)))
        x = unit(aside)
        return p, x, np.cross(up, x), up

    def button(self, side, over, s, way, size, colour):
        """A button of horn on a cuff: `over`: (grid, s of its rows)."""
        p, x, y, up = self.spot(over, s, way)
        points, flat = [p + up * 0.0030], [(0.0, 0.0)]
        for half, high in ((0.62, 0.0025), (0.92, 0.0033), (1.0, 0.0018), (0.86, -0.0004)):
            for k in range(10):
                a = math.tau * k / 10
                points.append(p + (x * math.cos(a) + y * math.sin(a)) * size * half + up * high)
                far = {0.62: 0.62, 0.92: 0.92, 1.0: 1.12, 0.86: 1.3}[half] * size
                flat.append((math.cos(a) * far, math.sin(a) * far))
        faces = [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)]
        for ring in range(3):
            for k in range(10):
                a, b = 1 + ring * 10 + k, 1 + ring * 10 + (k + 1) % 10
                faces += [(a, a + 10, b + 10), (a, b + 10, b)]
        points, flat = np.array(points), np.array(flat)
        share = self.limb.shares(p[None])[0]
        spots = np.linalg.norm(flat, axis=1)

        def horn(u, v, d, _w):
            grain = noise(u * 700.0, v * 90.0, seed=9)
            light = (0.62 + 0.6 * grain) * (1.0 - 0.55 * step(0.0024, 0.0016, np.abs(d - 0.0030)) * (np.cos(4.0 * np.arctan2(v - v.mean(), u - u.mean())) > 0.55))
            return np.array(colour, dtype=np.float32) * light[:, None], np.zeros(len(u), dtype=np.float32), np.zeros(len(u), dtype=np.float32), np.full(len(u), 0.38, dtype=np.float32)
        self.put(side, "button", points, np.array(faces), flat[np.array(faces)], np.tile(share, (len(points), 1)), horn, spots, np.zeros(len(points)))

    def finger(self, side, name, digit, cloth, ends, off, rows=9, cols=16, lip=0.0008, tint=None, fine=6, few=None):
        """A band wound round a finger: `ends`: (bone, share of its length) twice; `off`: metres off the skin, a function of (share 0 to 1, way), or a number."""
        chain = [np.array(base_arm.JOINTS[digit + k][0]) for k in "123"] + [np.array(base_arm.JOINTS[digit + "3"][1])]
        at = lambda bone, share: chain[bone - 1] + (chain[bone] - chain[bone - 1]) * share
        a, b = ends[0][0] - 1 + ends[0][1], ends[1][0] - 1 + ends[1][1]
        many = (rows - 1) * fine + 1
        places = np.linspace(a, b, many)
        k = np.minimum(np.floor(places).astype(int), 2)
        line = np.array([chain[i] + (chain[i + 1] - chain[i]) * (p - i) for p, i in zip(places, k)])
        frames = [arms_skin.frame(digit + n)[0] for n in "123"]
        blend = lambda p: frames[int(np.clip(round(p - 0.5), 0, 2))] if abs(p - round(p)) > 0.25 or round(p) in (0, 3) else np.linalg.qr(frames[int(round(p)) - 1] + frames[min(int(round(p)), 2)])[0] * np.sign((np.linalg.qr(frames[int(round(p)) - 1] + frames[min(int(round(p)), 2)])[0] * frames[min(int(round(p)), 2)]).sum(0))
        turned = np.array([blend(p) for p in places])
        for _t in range(4):
            turned = np.concatenate([turned[:1], 0.25 * turned[:-2] + 0.5 * turned[1:-1] + 0.25 * turned[2:], turned[-1:]])
        cols_ = cols * 2
        mine = self.h["shares"][:, [base_arm.BONES.index(digit + n) for n in "123"]].sum(1)
        grid, shares = np.zeros((many, cols_, 3)), np.zeros((many, cols_, self.h["shares"].shape[1]))
        for j in range(many):
            for i in range(cols_):
                turn = math.tau * i / cols_
                way = unit(turned[j][:, 2] * math.cos(turn) + turned[j][:, 0] * math.sin(turn))
                grid[j, i], shares[j, i] = self.hit(line[j], way, 0.02, mine)
        share, ways = np.linspace(0.0, 1.0, many), np.arange(cols_) * 360.0 / cols_
        middle = grid.mean(1, keepdims=True)
        out = unit(grid - middle)
        lift = off(share[:, None], ways[None]) if callable(off) else np.full((many, cols_), float(off))
        lift = np.where((np.arange(many) == 0)[:, None] | (np.arange(many) == many - 1)[:, None], -lip, lift)
        grid = grid + out * lift[..., None]
        self.lay(side, grid, cloth, few or (fine, 2), 1.0 + share, tint=tint, name=name, shares=shares, keep_rows=(1, many - 2))
        return grid

    def hit(self, start, way, far, mine=None):
        """Where a line from inside goes out through the skin (the last wall of it), and that spot's shares."""
        spots, shares = self.h["view"], self.h["shares"]
        at, k_ = None, None
        begin = Vector(start)
        for _k in range(4):
            got, _n, k, dist = self.limb.skin.ray_cast(begin, Vector(way), far)
            if got is None:
                break
            if mine is None or mine[self.limb.corners[k]].mean() > 0.35:
                at, k_ = np.array(got), k
                break
            begin = got + Vector(way) * 0.0002
        if at is None:
            got, _n, k_, _d = self.limb.skin.find_nearest(Vector(np.asarray(start) + np.asarray(way) * 0.009))
            at = np.array(got)
        tri = self.limb.corners[k_]
        a, b, c = spots[tri]
        area = np.cross(b - a, c - a)
        size = max(area @ area, 1e-18)
        w = np.array([np.cross(c - b, at - b) @ area / size, np.cross(a - c, at - c) @ area / size, 0.0])
        w[2] = 1.0 - w[0] - w[1]
        w = np.clip(w, 0.0, 1.0)
        return at, (w / w.sum()) @ shares[tri]

    def hide(self, side, away):
        """Leaves out the skin that nobody sees: `away`: a function of the triangles' middles (n, 3) that says which."""
        self.hidden[side] |= away(self.h["view"][self.limb.corners].mean(1))

    def write(self, name):
        there = self.there
        folder = base.HERE / name
        arms_skin.keep(folder / "textures" / "colour.png", kit.display(arms_skin.spread(self.colour, there, 8)))
        np.save(folder / "textures" / "ink.npy", arms_skin.spread(self.pen, there, 4))
        way = arms_skin.spread(self.way, there, 8)
        arms_skin.keep(folder / "textures" / "normal.png", np.where(np.abs(way).sum(-1, keepdims=True) > 0, way, np.array([0.0, 0.0, 1.0], dtype=np.float32)) * 0.5 + 0.5)
        arms_skin.keep(folder / "textures" / "rough.png", np.repeat(arms_skin.spread(self.rough, there, 8), 3, axis=2))
        (folder / "photographs.json").write_text(json.dumps({name: {k: "textures/%s.png" % k for k in ("colour", "normal", "rough")}}, indent=1))
        print("worn: %s, %d pieces, %.0f %% of the sheet used, %d triangles" % (name, len(self.pieces), 100.0 * there.mean(), sum(len(p["faces"]) for p in self.pieces)))
