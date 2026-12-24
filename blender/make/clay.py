"""clay: pieces of real statues as plain numbers, to be cut, bent, turned and put together. For make/mourners.py.

A Piece is corners (n, 3), triangles (m, 3) and a material number for each triangle. All of it runs in numpy; Blender is asked only
for what it does better: a clean cut with a closed end, one skin round everything, fewer triangles, and pictures.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

BASES = pathlib.Path(__file__).resolve().parent.parent / "work" / "bases"
KINDS = ["dead_cloth", "dead_linen", "dead_dark", "dead_skin"]
GREY = {"dead_cloth": 0.36, "dead_linen": 0.62, "dead_dark": 0.12, "dead_skin": 0.72}


def smooth(low, high, x):
    t = np.clip((np.asarray(x, dtype=float) - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def around(axis, degrees):
    return np.array(Matrix.Rotation(math.radians(degrees), 3, axis))


class Piece:
    def __init__(self, v, f, kind=0):
        self.v, self.f = np.asarray(v, dtype=float), np.asarray(f, dtype=np.int32)
        self.k = np.full(len(self.f), KINDS.index(kind) if isinstance(kind, str) else kind, dtype=np.int32) if np.ndim(kind) == 0 else np.asarray(kind)

    def copy(self):
        return Piece(self.v.copy(), self.f.copy(), self.k.copy())

    def move(self, x=0.0, y=0.0, z=0.0):
        self.v = self.v + (x, y, z)
        return self

    def grow(self, x, y=None, z=None, about=(0, 0, 0)):
        self.v = (self.v - about) * (x, x if y is None else y, x if z is None else z) + about
        return self

    def turn(self, axis, degrees, about=(0, 0, 0)):
        self.v = (self.v - about) @ around(axis, degrees).T + about
        return self

    def mirror(self):
        self.v, self.f = self.v * (-1, 1, 1), self.f[:, ::-1].copy()
        return self

    def bend(self, axis, degrees, low, high, about, along=2):
        """Turns everything beyond `high` (measured along x, y or z) by so much, and what lies between `low` and `high` by its share, like a spine."""
        share = smooth(low, high, self.v[:, along])
        about = np.asarray(about, dtype=float)
        a = np.radians(degrees) * share
        way = np.array([axis == "X", axis == "Y", axis == "Z"], dtype=float)
        p = self.v - about
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        self.v = p * c + np.cross(way, p) * s + way * (p @ way)[:, None] * (1 - c) + about
        return self

    def mesh(self, name="clay"):
        made = bpy.data.meshes.new(name)
        made.vertices.add(len(self.v))
        made.vertices.foreach_set("co", self.v.astype(np.float32).ravel())
        made.loops.add(len(self.f) * 3)
        made.loops.foreach_set("vertex_index", self.f.astype(np.int32).ravel())
        made.polygons.add(len(self.f))
        made.polygons.foreach_set("loop_start", np.arange(0, len(self.f) * 3, 3, dtype=np.int32))
        for kind in KINDS:
            made.materials.append(_grey(kind))
        made.polygons.foreach_set("material_index", self.k.astype(np.int32))
        made.polygons.foreach_set("use_smooth", [True] * len(self.f))
        made.update(calc_edges=True)
        return made

    def cut(self, point, normal, close="dead_dark", deep=0.0):
        """Keeps what lies behind the plane (against its normal) and closes the end; `deep`: the lid lies so far inside, like the lining of a sleeve."""
        shape = bmesh.new()
        shape.from_mesh(self.mesh())
        got = bmesh.ops.bisect_plane(shape, geom=shape.verts[:] + shape.edges[:] + shape.faces[:], plane_co=point, plane_no=normal, clear_outer=True, dist=1e-7)
        rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        if close and rim:
            new = bmesh.ops.holes_fill(shape, edges=rim, sides=0)["faces"]
            for face in new:
                face.material_index = KINDS.index(close)
            if deep:
                for step in (0.3, 0.7):
                    for face in new:
                        middle = face.calc_center_median()
                        bmesh.ops.inset_individual(shape, faces=[face], thickness=0.0015, depth=0.0)
                        for v in face.verts:
                            v.co = middle + (v.co - middle) * 0.94 - Vector(normal).normalized() * deep * step
            bmesh.ops.triangulate(shape, faces=[f for f in shape.faces if len(f.verts) > 3])
        return self._from(shape)

    def _from(self, shape):
        bmesh.ops.triangulate(shape, faces=[f for f in shape.faces if len(f.verts) > 3])
        shape.verts.index_update()
        self.v = np.array([v.co for v in shape.verts], dtype=float).reshape(-1, 3)
        self.f = np.array([[v.index for v in f.verts] for f in shape.faces], dtype=np.int32).reshape(-1, 3)
        self.k = np.array([f.material_index for f in shape.faces], dtype=np.int32)
        shape.free()
        return self

    def largest(self, many=1):
        """Only the biggest pieces that hang together."""
        root = np.arange(len(self.v))
        while True:                                             # the smallest number runs along the edges until nothing changes
            low = root[self.f].min(1)
            new = root.copy()
            for k in range(3):
                np.minimum.at(new, self.f[:, k], low)
            new = new[new]
            if (new == root).all():
                break
            root = new
        names, count = np.unique(root[self.f[:, 0]], return_counts=True)
        keep = np.isin(root[self.f[:, 0]], names[np.argsort(-count)[:many]])
        return self.only(keep)

    def only(self, keep):
        used = np.unique(self.f[keep])
        new = np.full(len(self.v), -1)
        new[used] = np.arange(len(used))
        self.v, self.f, self.k = self.v[used], new[self.f[keep]], self.k[keep]
        return self


def _grey(kind):
    made = bpy.data.materials.get("clay_" + kind) or bpy.data.materials.new("clay_" + kind)
    g = GREY[kind]
    made.diffuse_color = (g, g, g, 1.0)
    return made


def statue(number, scale=1.0):
    """The scan as plain numbers, in metres (a mourner is 0.41 m tall), standing on z 0. The first time it is made from the museum's file."""
    folder = BASES / ("mourner_" + number)
    if not (folder / "clay.npz").exists():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(folder / ("mourner_%s.glb" % number)))
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in before]
        scan = next(o for o in new if o.type == "MESH")
        shape = bmesh.new()
        shape.from_mesh(scan.data)
        shape.transform(scan.matrix_world)
        bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=1e-6)
        bmesh.ops.triangulate(shape, faces=shape.faces)
        shape.verts.index_update()
        v = np.array([x.co for x in shape.verts], dtype=np.float64)
        f = np.array([[y.index for y in x.verts] for x in shape.faces], dtype=np.int32)
        shape.free()
        for o in new:
            bpy.data.objects.remove(o)
        np.savez(folder / "clay.npz", v=v - (0, 0, v[:, 2].min()), f=f)
    got = np.load(folder / "clay.npz")
    return Piece(got["v"] * scale, got["f"], "dead_cloth")


def join(*pieces):
    v, f, k, at = [], [], [], 0
    for p in pieces:
        v.append(p.v); f.append(p.f + at); k.append(p.k); at += len(p.v)
    return Piece(np.concatenate(v), np.concatenate(f), np.concatenate(k))


def look(rows, out, tall=760, wide=None, high=2.1, low=-0.05, sides=("front", "right", "back", "left"), size=None):
    """Clay pictures: each row a Piece, each column a side. "eye": as the warden sees it 2.6 m away; "above" from over the shoulder."""
    scene = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r, look_ = scene.render, scene.display.shading
    r.engine, r.film_transparent = "BLENDER_WORKBENCH", False
    look_.light, look_.color_type, look_.show_cavity, look_.cavity_type, look_.show_shadows = "STUDIO", "MATERIAL", True, "BOTH", True
    look_.background_type = "VIEWPORT"
    look_.background_color = (0.20, 0.22, 0.25)
    camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    span = high - low
    wide = wide or int(tall * 0.62)
    r.resolution_x, r.resolution_y, r.resolution_percentage = wide, tall, 100
    tiles = []
    ways = {"front": (0, -1), "right": (1, 0), "back": (0, 1), "left": (-1, 0), "half": (0.7071, -0.7071), "other": (-0.7071, -0.7071)}
    for piece in rows:
        item = bpy.data.objects.new("clay", piece.mesh())
        scene.collection.objects.link(item)
        line = []
        for side in sides:
            if not isinstance(side, tuple) and side in ways:
                x, y = ways[side]
                camera.data.type, camera.data.ortho_scale = "ORTHO", max(span, span * wide / tall)
                camera.location = (x * 10, y * 10, (high + low) / 2)
                camera.rotation_euler = Vector((-x, -y, 0)).to_track_quat("-Z", "Y").to_euler()
            else:
                eye, at = side if isinstance(side, tuple) else {"eye": ((0.25, -2.6, 1.6), (0, 0, 0.75)), "above": ((0.5, -1.5, 1.9), (0, 0, 0.8)), "near": ((-0.6, -1.4, 1.5), (0, -0.1, 0.9))}[side]
                camera.data.type, camera.data.angle = "PERSP", math.radians(48)
                camera.location = eye
                camera.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
            r.filepath = str(pathlib.Path(out).with_suffix("")) + "_tile.png"
            r.image_settings.file_format = "PNG"
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(r.filepath, check_existing=False)
            line.append(np.array(image.pixels[:], dtype=np.float32).reshape(tall, wide, 4)[::-1])
            bpy.data.images.remove(image)
        tiles.append(np.concatenate(line, 1))
        bpy.data.objects.remove(item)
    whole = np.concatenate(tiles, 0)
    made = bpy.data.images.new("sheet", whole.shape[1], whole.shape[0], alpha=False)
    made.colorspace_settings.name = "sRGB"
    made.pixels.foreach_set(whole[::-1].astype(np.float32).ravel())
    made.filepath_raw, made.file_format = str(out), "JPEG"
    made.save(quality=90)
    pathlib.Path(r.filepath).unlink()
    print("look:", out, whole.shape)


# ------------------------------------------------------------------------------------------------ from many triangles to few
def item(piece, name):
    made = bpy.data.objects.new(name, piece.mesh(name))
    bpy.context.scene.collection.objects.link(made)
    return made


def taken(thing):
    """A Blender object's evaluated mesh as a Piece."""
    seen = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    seen.calc_loop_triangles()
    v = np.empty(len(seen.vertices) * 3, dtype=np.float32)
    seen.vertices.foreach_get("co", v)
    f = np.empty(len(seen.loop_triangles) * 3, dtype=np.int32)
    seen.loop_triangles.foreach_get("vertices", f)
    k = np.empty(len(seen.loop_triangles), dtype=np.int32)
    seen.loop_triangles.foreach_get("material_index", k)
    return Piece(v.reshape(-1, 3), f.reshape(-1, 3), k)


def one_skin(first, *others, how="UNION"):
    """The outside of closed pieces that go into each other, as one closed skin. `how`: "DIFFERENCE" cuts the others out of the first."""
    whole = item(first, "whole")
    for k, other in enumerate(others):
        tool = item(other, "tool%d" % k)
        step = whole.modifiers.new("union%d" % k, "BOOLEAN")
        step.operation, step.object, step.solver = how, tool, "MANIFOLD"
    bpy.context.view_layer.update()
    made = taken(whole)
    for o in [o for o in bpy.data.objects if o.name.startswith(("whole", "tool"))]:
        bpy.data.objects.remove(o)
    return made


def fewer(piece, triangles, fine=None, pull=1.0):
    """So many triangles are left. `fine`: a number from 0 to 1 for each corner: where more of them are to stay."""
    if len(piece.f) <= triangles:
        return piece
    thing = item(piece, "whole")
    step = thing.modifiers.new("fewer", "DECIMATE")
    if fine is not None:                                        # Blender takes away more where the number is higher
        group, away = thing.vertex_groups.new(name="fine"), np.round(1.0 - 0.6 * np.asarray(fine), 1)
        for share in np.unique(away):
            group.add([int(i) for i in np.flatnonzero(away == share)], float(share), "REPLACE")
        step.vertex_group, step.invert_vertex_group, step.vertex_group_factor = "fine", False, pull
    step.ratio = triangles / len(piece.f)
    bpy.context.view_layer.update()
    made = taken(thing)
    bpy.data.objects.remove(thing)
    return made


def unfold(piece, most=400):
    """Thinning out can leave slivers that lie folded back on their neighbour. One edge of each goes, and with it the sliver: an edge whose going leaves the
    skin closed, and the place for the corner that is left at which fewest triangles fold. What cannot be mended so stays."""
    v, f, k = piece.v.copy(), [tuple(int(i) for i in t) for t in piece.f], list(piece.k)
    at = [set() for _ in v]
    for n, t in enumerate(f):
        for i in t:
            at[i].add(n)

    def way(t):
        a, b, c = v[t[0]], v[t[1]], v[t[2]]
        w = np.array([(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])])
        size = float(np.sqrt(w @ w))
        return w / max(size, 1e-15), size / 2.0

    def folds(some):
        """The pairs of neighbours among these triangles, and round them, that lie folded on each other."""
        found, ways = [], {}
        for n in some:
            for i in range(3):
                a, b = f[n][i], f[n][(i + 1) % 3]
                for m in at[a] & at[b]:
                    if m > n or (m != n and m not in some):
                        for q in (n, m):
                            if q not in ways:
                                ways[q] = way(f[q])
                        if ways[n][0] @ ways[m][0] < -0.985 or min(ways[n][1], ways[m][1]) < 1e-9:
                            found.append((n, m))
        return found

    todo, tried = folds(set(range(len(f)))), 0
    while todo and tried < most:
        n, m = todo.pop()
        tried += 1
        if f[n] is None or f[m] is None or not folds({n, m}):
            continue
        best = None
        small, big = sorted((n, m), key=lambda q: way(f[q])[1])
        for t in (small, big):
            for i in range(3):
                a, b = f[t][i], f[t][(i + 1) % 3]
                ring_a, ring_b = ({i for q in at[x] for i in f[q]} - {x} for x in (a, b))
                if len(ring_a & ring_b) != 2:                   # else the skin would not stay closed
                    continue
                near = (at[a] | at[b])
                before, both, old = len(folds(near)), at[a] & at[b], (v[a].copy(), v[b].copy())
                keep_f, keep_at = {q: f[q] for q in near}, {x: set(at[x]) for x in ring_a | ring_b | {a, b}}
                for q in both:
                    for x in f[q]:
                        at[x].discard(q)
                for q in at[b]:
                    f[q] = tuple(a if x == b else x for x in f[q])
                at[a] |= at[b]
                for spot in (old[0], old[1], (old[0] + old[1]) / 2):
                    v[a] = spot
                    left, moved = len(folds(at[a])), float(np.linalg.norm(old[0] - old[1]))
                    if best is None or (left, moved) < best[0]:
                        best = ((left, moved), a, b, spot.copy())
                v[a], v[b] = old
                f_back = [f.__setitem__(q, t_) for q, t_ in keep_f.items()]
                for x, had in keep_at.items():
                    at[x] = had
                best = best if best[0][0] < before or best[1:3] != (a, b) else None
        if best is None:
            continue
        _score, a, b, spot = best
        both = at[a] & at[b]
        for q in both:
            for x in f[q]:
                at[x].discard(q)
            f[q] = None
        for q in at[b]:
            f[q] = tuple(a if x == b else x for x in f[q])
        at[a] |= at[b]
        at[b] = set()
        v[a] = spot
        todo += folds(set(at[a]))
    keep = [n for n, t in enumerate(f) if t is not None]
    piece.v, piece.f, piece.k = v, np.array([f[n] for n in keep], dtype=np.int32), np.array([k[n] for n in keep], dtype=np.int32)
    return piece.only(np.ones(len(keep), dtype=bool))


def neighbours(piece):
    e = np.concatenate([piece.f[:, [0, 1]], piece.f[:, [1, 2]], piece.f[:, [2, 0]]])
    return np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]])


def ease(piece, times, only=None, strength=0.6):
    """Smooths; `only`: a share for each corner."""
    a, b = neighbours(piece)
    count = np.maximum(np.bincount(a, minlength=len(piece.v)), 1)[:, None]
    share = strength if only is None else strength * only[:, None]
    for _k in range(times):
        mean = np.stack([np.bincount(a, weights=piece.v[b, k], minlength=len(piece.v)) for k in range(3)], 1) / count
        piece.v = piece.v + (mean - piece.v) * share
    return piece


def normals(piece):
    a, b, c = (piece.v[piece.f[:, k]] for k in range(3))
    way = np.cross(b - a, c - a)
    out = np.zeros_like(piece.v)
    for k in range(3):
        np.add.at(out, piece.f[:, k], way)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def faces(piece):
    """The way each triangle looks."""
    a, b, c = (piece.v[piece.f[:, k]] for k in range(3))
    way = np.cross(b - a, c - a)
    return way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-15)


def pairs(piece):
    """(first, second): the two triangles at each edge of a closed skin."""
    e = np.sort(np.concatenate([piece.f[:, [0, 1]], piece.f[:, [1, 2]], piece.f[:, [2, 0]]]), axis=1)
    order = np.lexsort((e[:, 1], e[:, 0]))
    same = (e[order[1:]] == e[order[:-1]]).all(1)
    n = len(piece.f)
    return order[:-1][same] % n, order[1:][same] % n


def ridges(piece, times=24):
    """Above 0 on a fold's back, below 0 in its valley, in metres: how far a corner stands off from the smoothed form."""
    soft = ease(piece.copy(), times, strength=0.9)
    return ((piece.v - soft.v) * normals(piece)).sum(1)


def relief(piece, fold=0.022, wide=0.060, deep=0.0055):
    """Where a fold's back is (toward 1) and where its valley (toward 0), softly; 0.5 is neither. An arm is round all along: that is no fold, so
    what is the same over `wide` metres does not count. `fold`: how broad a fold is; `deep`: metres that make a clear one."""
    a, b = neighbours(piece)
    count = np.maximum(np.bincount(a, minlength=len(piece.v)), 1)
    edge = float(np.median(np.linalg.norm(piece.v[a] - piece.v[b], axis=1)))
    off = ridges(piece, int(np.clip((fold / edge) ** 2, 4, 60)))
    mean = off
    for _k in range(int(np.clip((wide / edge) ** 2, 8, 260))):
        mean = 0.5 * mean + 0.5 * np.bincount(a, weights=mean[b], minlength=len(off)) / count
    return 0.5 + 0.5 * np.tanh((off - mean) / deep)


# ------------------------------------------------------------------------------------------------ hands and feet of the CC0 base mesh
BODY = "https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/src/mpfb/data/3dobjs/base.obj"      # its assets are CC0 1.0: LICENSE.md there


def human_from(file):
    """(corners in metres, triangles, {joint: place}) of the base body in base.obj: 1 unit is 1 dm, y is up, it looks along +z."""
    corners, groups, group = [], {}, ""
    for line in file.read_text().splitlines():
        word, _space, rest = line.partition(" ")
        if word == "v":
            corners.append([float(x) for x in rest.split()[:3]])
        elif word in ("g", "o"):
            group = rest.strip()
        elif word == "f":
            groups.setdefault(group, []).append([int(x.split("/")[0]) - 1 for x in rest.split()])
    v = np.array(corners)[:, [0, 2, 1]] * (0.1, -0.1, 0.1)
    f = np.array([t for q in groups["body"] for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]])[:len(q) - 2]], dtype=np.int32)
    used = np.unique(f)
    new = np.full(len(v), -1)
    new[used] = np.arange(len(used))
    ground = (0, 0, v[used, 2].min())
    joints = {name[6:]: v[np.unique(np.concatenate(rows))].mean(0) - ground for name, rows in groups.items() if name.startswith("joint-")}
    return v[used] - ground, new[f], joints


def human():
    """The base body of MakeHuman / MPFB (CC0), facing -y, feet on z 0, and its joints by name. The first time it is fetched."""
    folder = BASES / "human"
    if not (folder / "clay.npz").exists():
        folder.mkdir(parents=True, exist_ok=True)
        if not (folder / "base.obj").exists():
            import urllib.request
            ask = urllib.request.Request(BODY, headers={"User-Agent": "model-reference-fetcher/1.0"})
            (folder / "base.obj").write_bytes(urllib.request.urlopen(ask, timeout=120).read())
        v, f, joints = human_from(folder / "base.obj")
        np.savez(folder / "clay.npz", v=v, f=f, names=np.array(list(joints)), spots=np.array(list(joints.values())))
    got = np.load(folder / "clay.npz", allow_pickle=False)
    return Piece(got["v"], got["f"], "dead_skin"), dict(zip(got["names"].tolist(), got["spots"]))


def frame(down, back):
    """The turn that brings `down` to -z and `back` as near to +y as it can."""
    z = -np.asarray(down) / np.linalg.norm(down)
    y = back - z * (back @ z)
    y /= np.linalg.norm(y)
    return np.stack([np.cross(y, z), y, z])


def hand(curl=(20, 30, 20), thumb=(10, 15, 10), long=1.0, thin=1.0, spread=0.0, arm=0.6, fan=(0.0, 0.0, 0.0, 0.0), cock=0.0, wrist=1.0):
    """The left hand with a part of its forearm, hanging down: wrist at the origin, fingers along -z, thumb to the front (-y), palm to -x.
    `curl`: how far the three joints of the fingers bend, `long`: how long the fingers are, `arm`: how much of the forearm is left, `cock`: how far
    the hand is bent back, as when one leans on it, `wrist`: how thick the forearm is."""
    body, joint = human()
    narrow, wrist = wrist, joint["l-hand"]
    row = [joint["l-finger-%d-1" % k] for k in (2, 3, 4, 5)]
    turn = frame(np.mean(row, 0) - wrist, row[3] - row[0])
    p = Piece((body.v - wrist) @ turn.T, body.f, body.k)
    spot = {k: turn @ (j - wrist) for k, j in joint.items() if k.startswith(("l-finger", "l-elbow"))}
    up = spot["l-elbow"] / np.linalg.norm(spot["l-elbow"])
    far = np.linalg.norm(spot["l-elbow"])
    p.only((np.linalg.norm(p.v, axis=1) < far * 1.05)[p.f].all(1))
    p.largest()
    p.cut(tuple(up * far * arm), tuple(up), close="dead_skin")
    end = np.flatnonzero(np.abs(p.v @ up - far * arm) < 2e-5)
    chains = {k: [spot["l-finger-%d-%d" % (k, j)] for j in (1, 2, 3, 4)] for k in (1, 2, 3, 4, 5)}

    def near(points, a, b):
        t = np.clip(((points - a) @ (b - a)) / ((b - a) @ (b - a)), 0.0, 1.0)
        return np.linalg.norm(points - a - t[:, None] * (b - a), axis=1)
    reach = np.stack([np.min([near(p.v, chains[k][j], chains[k][j + 1]) for j in range(3)], 0) for k in chains], 1)
    palm = np.stack([near(p.v, np.zeros(3), chains[k][0] * 0.96) for k in chains], 1)
    own = np.argmin(reach, 1)
    for n, k in enumerate(chains):
        mine = own == n
        bones = [np.array(c, dtype=float) for c in chains[k]]
        bends = thumb if k == 1 else curl
        across = np.array([0.0, 1.0, 0.0]) if k != 1 else None
        # longer first, along the finger's own way
        for j in range(3):
            way = bones[j + 1] - bones[j]
            size = np.linalg.norm(way)
            way /= size
            t = (p.v - bones[j]) @ way
            free = mine * (smooth(-0.006, 0.006, t))
            more = np.clip(t, 0.0, size) * (long - 1.0)
            p.v = p.v + (free * more)[:, None] * way
            for i in range(j + 1, 4):
                bones[i] = bones[i] + way * size * (long - 1.0)
        for j in range(3):
            way = (bones[j + 1] - bones[j]) / np.linalg.norm(bones[j + 1] - bones[j])
            axis = across if across is not None else np.cross(way, np.array([-1.0, 0.0, 0.0]))
            axis = axis - way * (axis @ way)
            axis = axis / np.linalg.norm(axis)
            t = (p.v - bones[j]) @ way
            free = mine * smooth(-0.007, 0.007, t)
            angle = math.radians(bends[j]) * (1.0 + (0.12 * (k - 3) if k != 1 else 0.0))
            turn_ = lambda q, a, about, ax: about + (q - about) * np.cos(a)[:, None] + np.cross(ax, q - about) * np.sin(a)[:, None] + ax * ((q - about) @ ax)[:, None] * (1 - np.cos(a))[:, None]
            p.v = turn_(p.v, angle * free, bones[j], axis)
            for i in range(j + 1, 4):
                bones[i] = turn_(bones[i][None], np.array([angle]), bones[j], axis)[0]
            if j == 0 and k != 1 and (spread or any(fan)):
                side = np.array([1.0, 0.0, 0.0])
                a = math.radians(spread * (3.5 - k) + fan[k - 2])
                t2 = (p.v - bones[0]) @ (chains[k][1] - chains[k][0]) / np.linalg.norm(chains[k][1] - chains[k][0])
                p.v = turn_(p.v, a * mine * smooth(-0.007, 0.007, t2), bones[0], side)
                for i in range(1, 4):
                    bones[i] = turn_(bones[i][None], np.array([a]), bones[0], side)[0]
    if narrow != 1.0:                                           # the forearm alone, so that it stays inside its cuff
        p.v[:, :2] *= (1.0 - (1.0 - narrow) * smooth(-0.012, 0.018, p.v[:, 2]))[:, None]
    if cock:
        p.bend("Y", cock, -0.018, 0.022, (0.0, 0.0, 0.0))
    if thin != 1.0:                                             # bonier: the flesh goes, the knuckles stay
        p.v = p.v * (thin, 1.0, 1.0)
    p.end = end
    return p


def aim(piece, fingers, palm):
    """Turns a hand as hand() gives it: where the fingers point, where the palm looks."""
    f = np.asarray(fingers, dtype=float) / np.linalg.norm(fingers)
    q = np.asarray(palm, dtype=float) - f * (np.asarray(palm, dtype=float) @ f)
    q /= np.linalg.norm(q)
    piece.v = piece.v @ (-np.stack([q, np.cross(q, f), f], 1)).T
    return piece


def leg(above=0.27, lean=0.0, thigh=0.62):
    """The left leg, bare and bony, its ankle over (0, 0): foot and shin, and so much of the thigh (`above` the knee, in metres) that its end lies
    inside the robe. `lean`: how far the thigh leans back from the knee, in degrees; `thigh`: how thick it is, against the base mesh."""
    body, joint = human()
    knee, ankle = joint["l-knee"], joint["l-ankle"]
    p = body.copy()
    p.cut((0, 0, knee[2] + above), (0, 0, 1), close="dead_skin")
    p.cut((0, 0, 0), (-1, 0, 0), close="dead_skin").largest()    # the left half alone
    way = knee - ankle                                          # straight up
    p.v = p.v - ankle * (1, 1, 0)
    z = p.v[:, 2]
    p.end = np.flatnonzero(np.abs(z - knee[2] - above) < 2e-5)
    p.v[:, 0] -= way[0] * np.clip((z - ankle[2]) / way[2], 0, 2)
    line = np.array([[np.ptp(p.v[near], axis=0)[k] / 2 + p.v[near].min(0)[k] for k in (0, 1)] for h in np.arange(0.0, knee[2] + above + 0.02, 0.02) for near in (np.abs(z - h) < 0.02,)])
    middle = np.stack([np.interp(z, np.arange(len(line)) * 0.02, line[:, k]) for k in (0, 1)], 1)
    thin = 1.0 - 0.22 * smooth(0.12, 0.24, z) * (1 - 0.6 * smooth(0.34, 0.44, z))                      # no calf; the knee stays
    thin = thin * (1.0 - (1.0 - thigh) * smooth(knee[2] + 0.02, knee[2] + 0.12, z))
    p.v[:, :2] = middle + (p.v[:, :2] - middle) * thin[:, None]
    if lean:
        p.bend("X", -lean, knee[2] - 0.05, knee[2] + 0.05, (0.0, middle[np.argmin(np.abs(z - knee[2])), 1], knee[2]))
    return p


def through(spots, whole, sides=range(-60, 61, 15), heights=(-0.7, -0.35, -0.1, 0.1, 0.35, 0.7)):
    """How many looks into an opening go out again behind: (free ways, all ways that see a spot, {(degrees, height): free ways})."""
    from mathutils.bvhtree import BVHTree
    tree, free, all_, ways = BVHTree.FromPolygons(whole.v.tolist(), whole.f.tolist()), 0, 0, {}
    for side in sides:
        for h in heights:
            way = Vector((math.sin(math.radians(side)), -math.cos(math.radians(side)), h)).normalized()
            for spot in spots.v:
                spot = Vector(spot)
                if tree.ray_cast(spot, way, 9.0)[0] is None:
                    all_ += 1
                    if tree.ray_cast(spot, -way, 9.0)[0] is None:
                        free += 1
                        ways[(side, h)] = ways.get((side, h), 0) + 1
    return free, all_, ways


def seen(end, whole, heights=(-0.35, 0.0, 0.35, 0.8), round_it=48):
    """From how many ways one sees the cut end of a limb: rays go from its corners (n, 3) to viewers all round, a little below, level with it, above and
    far above. Returns (share of the corners and ways that are free, the free ways as (degrees from the front to its left, height))."""
    from mathutils.bvhtree import BVHTree
    tree, free, ways = BVHTree.FromPolygons(whole.v.tolist(), whole.f.tolist()), 0, {}
    some = end[:: max(1, len(end) // 12)]
    middle = end.mean(0)
    for h in heights:
        for k in range(round_it):
            a = 2 * math.pi * k / round_it
            way = Vector((math.sin(a), -math.cos(a), h)).normalized()
            for spot in some:
                start = Vector(middle + (spot - middle) * 0.9) + way * 0.002
                if tree.ray_cast(start, way, 9.0)[0] is None:
                    free += 1
                    ways[(round(math.degrees(a)), h)] = ways.get((round(math.degrees(a)), h), 0) + 1
    return free / (len(some) * len(heights) * round_it), ways


# ------------------------------------------------------------------------------------------------ what few triangles cannot carry
FINE = 2048                                                     # texels to a side of folds.npz


def _plain_material(name, image=None, colour=None):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    if colour:
        nodes.clear()
        give, light, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        give.attribute_name = colour
        links.new(give.outputs["Color"], light.inputs["Color"])
        links.new(light.outputs[0], out.inputs[0])
    if image is not None:
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        nodes.active = node
    return made


def _open_material(far=0.22, samples=24):
    """Shines as bright as a spot lies open. It asks only its own mesh: Blender's own bake of this also sees the thin model that is baked to, which lies
    in the same place, and wherever that one is a hair above the fine one the spot came out black (until 2026-12-23 half of each of the dead was)."""
    made = bpy.data.materials.new("open")
    if made.node_tree is None:
        made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    nodes.clear()
    out, shine, look = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeAmbientOcclusion")
    look.samples, look.only_local, look.inside = samples, True, False
    look.inputs["Distance"].default_value = far
    links.new(look.outputs["AO"], shine.inputs["Color"])
    links.new(shine.outputs[0], out.inputs["Surface"])
    return made


def carry(name, high, low, facts, reach=0.03, samples=20):
    """Lays the many triangles of `high` on the few of `low` (an object with UVs from 0 to 1): the way each spot looks, how open it lies, and the three
    `facts` of each corner of `high`. Writes work/bases/<name>/folds.npz and turns the UVs of `low` into metres."""
    import time
    scene, began = bpy.context.scene, time.time()
    scene.render.engine, scene.cycles.device = "CYCLES", "CPU"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("w")
    scene.world.light_settings.distance = 0.22
    source = item(high, "high")
    paint = source.data.color_attributes.new("facts", "FLOAT_COLOR", "POINT")
    paint.data.foreach_set("color", np.concatenate([facts, np.ones((len(facts), 1))], 1).astype(np.float32).ravel())
    source.data.materials.clear()
    source.data.materials.append(_plain_material("facts", colour="facts"))
    source.data.polygons.foreach_set("material_index", np.zeros(len(source.data.polygons), dtype=np.int32))
    own = [slot.material for slot in low.material_slots]
    got = {}
    bpy.ops.object.select_all(action="DESELECT")
    source.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for kind, how, many in (("normal", dict(type="NORMAL", normal_space="OBJECT"), 1), ("facts", dict(type="EMIT"), 1), ("open", dict(type="EMIT"), max(1, samples // 8))):
        image = bpy.data.images.new("carry_" + kind, FINE, FINE, alpha=True, float_buffer=True, is_data=True)
        image.generated_color = (0, 0, 0, 0)
        mark = _plain_material("mark_" + kind, image)
        for slot in low.material_slots:
            slot.material = mark
        if kind == "open":
            source.data.materials[0] = _open_material()
        scene.cycles.samples = many
        bpy.ops.object.bake(use_selected_to_active=True, cage_extrusion=reach * 0.5, max_ray_distance=reach, margin=0, use_clear=True, **how)
        out = np.empty(FINE * FINE * 4, dtype=np.float32)
        image.pixels.foreach_get(out)
        got[kind] = out.reshape(FINE, FINE, 4)
        bpy.data.images.remove(image)
    for slot, material in zip(low.material_slots, own):
        slot.material = material
    bpy.data.objects.remove(source)
    there = got["normal"][..., 3] > 0.5
    missed = there & (np.abs(got["normal"][..., :3]).sum(-1) < 0.05)                                 # the ray met nothing
    whole = np.concatenate([got["normal"][..., :3] * 2.0 - 1.0, got["open"][..., :1], got["facts"][..., :3]], -1)
    there &= ~missed
    found = int(there.sum())
    for _k in range(8):                                         # over the edges, so that no sample mixes with nothing
        for axis, way in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near, has = np.roll(whole, way, axis), np.roll(there, way, axis)
            fill = has & ~there
            whole[fill] = near[fill]
            there = there | fill
    mesh = low.data
    mesh.calc_loop_triangles()
    uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    loops = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    size = np.empty(len(mesh.loop_triangles), dtype=np.float32)
    mesh.loop_triangles.foreach_get("area", size)
    a, b, c = (uv[loops.reshape(-1, 3)[:, k]] for k in range(3))
    flat = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])).sum() / 2.0
    metres = math.sqrt(float(size.sum()) / float(flat))
    mesh.uv_layers[0].data.foreach_set("uv", (uv * metres).ravel())
    folder = BASES / name
    folder.mkdir(parents=True, exist_ok=True)
    np.savez(folder / "folds.npz", metres=metres, normal=whole[..., :3].astype(np.float16), rest=np.clip(whole[..., 3:] * 255.0 + 0.5, 0, 255).astype(np.uint8))
    print("carry: %s: %.2f square metres, %.2f m to a side, %.0f %% of it used, %.1f %% missed, %.0f s" % (name, size.sum(), metres, 100.0 * flat, max(0.0, 100.0 * (1.0 - found / (FINE * FINE * float(flat)))), time.time() - began))


def flatten(thing):
    """UVs from 0 to 1, in islands that lie apart."""
    bpy.ops.object.select_all(action="DESELECT")
    thing.select_set(True)
    bpy.context.view_layer.objects.active = thing
    if not thing.data.uv_layers:
        thing.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(64.0), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def outside(piece, voxel):
    """The outer skin alone, evenly meshed: what lies inside, and folds that went through each other while bending, are gone. Its materials come from the nearest corner."""
    from mathutils.kdtree import KDTree
    thing = item(piece, "whole")
    step = thing.modifiers.new("skin", "REMESH")
    step.mode, step.voxel_size, step.adaptivity = "VOXEL", voxel, 0.0
    bpy.context.view_layer.update()
    made = taken(thing)
    bpy.data.objects.remove(thing)
    made.largest()
    tree = KDTree(len(piece.f))
    for k, spot in enumerate(piece.v[piece.f].mean(1)):
        tree.insert(spot, k)
    tree.balance()
    own = piece.k
    if (own != own[0]).any():
        made.k = np.array([own[tree.find(spot)[1]] for spot in made.v[made.f].mean(1)], dtype=np.int32)
    else:
        made.k[:] = own[0]
    return made


def egg(middle, radii, kind="dead_dark"):
    """A closed egg: the dark that fills a hood."""
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=4, radius=1.0)
    made = Piece(np.zeros((0, 3)), np.zeros((0, 3), dtype=int))._from(shape)
    made.k[:] = KINDS.index(kind)
    return made.grow(*radii).move(*middle)
