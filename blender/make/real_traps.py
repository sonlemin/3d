"""real_traps: what the trapdoors and the swing-beams are made of. look_trapdoor.py and look_swingbeam.py say how it goes together.

Wood, poles and rope are pieces of the same real pier as the bridge (make/boards.py: "Modular Wooden Pier" by Rico Cilliers, Poly Haven, CC0,
https://polyhaven.com/a/modular_wooden_pier), iron is boards.iron ("Rust Coarse 01", Poly Haven, CC0). Forms of my own (forged straps, half-moon ledges,
bowed ways, pegs) take their grain from the same photographs.

    m = Made(11)                                        metres of the section: x to the right, y from its near edge (0) to its far edge (5), z up from the deck
    m.board(3, 4.4, 0.49, 0.08, move)                   a real board; m.pole(a, b, 0.08), m.beam(a, b, 0.09, 0.12): from place to place
    m.sweep(path, section, "deck")                      a hewn piece of my own along a path; "iron" too: a strap, a hook
    m.block(low, high, "beam")                          a hewn block; m.solid(shape, wood): any bmesh of tools/shape.py
    m.rope(points, 0.03), m.ring(...), m.coil(...)      rope
    m.write("trap_ready_a")                             work/trap_ready_a.glb, in one step, with the photographs' sizes in it
"""
import math
import os
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import boards
import bpy
import kit
import numpy as np
import shape
from mathutils import Matrix, Vector

BEAM = -0.08                                             # z of the side beams' top: the planks lie on it. Their inner faces stand at x = 2.25, they are 0.25 wide and 0.30 high
SEATS = [0.3125 + 0.625 * k for k in range(8)]           # y of the planks' middles, from the town on
POST = 2.5                                               # x of the rail's posts, 0.10 thick, 1.10 high, at y 0.05 and 4.95
_strips = {}


def move(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def turned(axis, degrees, spot=(0.0, 0.0, 0.0)):
    """A turn about an axis through `spot`."""
    return Matrix.Translation(spot) @ Matrix.Rotation(math.radians(degrees), 4, axis) @ Matrix.Translation(-Vector(spot))


def lay(item, by):
    """Moves a piece; its maker's own shading goes with it."""
    item.data.transform(by)
    keep = item.data.attributes.get("keep")
    if keep is not None:
        got = np.empty(len(item.data.loops) * 3, dtype=np.float32)
        keep.data.foreach_get("vector", got)
        keep.data.foreach_set("vector", (got.reshape(-1, 3) @ np.array(by.to_3x3().normalized()).T).astype(np.float32).ravel())
    return item


def lying(a, b, up=(0.0, 0.0, 1.0)):
    """The move that brings a piece along x to between a and b, its z as near to `up` as that goes."""
    a, b = Vector(a), Vector(b)
    x = (b - a).normalized()
    y = Vector(up).cross(x).normalized()
    made = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    made.translation = (a + b) / 2
    return made


def standing(a, b, roll=0.0):
    """The same for a piece that stands along z."""
    a, b = Vector(a), Vector(b)
    made = (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
    made.translation = (a + b) / 2
    return made


def patch(wood, number, long):
    """Where in its photograph a piece of my own may take its grain: (material, u from, u to, v from, v to) in metres, u along the grain."""
    large = long > (2.9 if wood == "pole" else 1.9)
    material, metres = boards.stuff(wood, 2.0 if large else 1.0)
    if wood == "pole":                                   # almost one piece of wood
        spot = [(0.03, 0.62, 0.54, 0.86), (0.03, 0.62, 0.22, 0.47)][number % 2]
    else:                                                # ten boards one above the other: the trodden side of one of them
        if not _strips:
            for k, key in enumerate(boards.BOARDS):
                piece = boards.pieces()[key]
                a = piece.spots[piece.corners]
                way = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
                up = way[:, 2] / np.maximum(np.linalg.norm(way, axis=1), 1e-12) > 0.8
                seen = piece.uv[up].reshape(-1, 2)
                low, high = np.percentile(seen, 4, axis=0), np.percentile(seen, 96, axis=0)
                _strips[k] = (low[0] + 0.02, high[0] - 0.02, low[1] + 0.004, high[1] - 0.004)
        spot = _strips[number % 10]
    return material, *(v * metres for v in spot)


class Made:
    """The pieces of one trap."""

    def __init__(self, seed=11, home=None):
        self.home, self.items, self.chance = home or bpy.context.scene.collection, [], random.Random(seed)

    def add(self, item, by=None):
        if by is not None:
            lay(item, by)
        self.items.append(item)
        return item

    # ------------------------------------------------------------------------------------------------ pieces of the pier
    def board(self, which, long, wide, thick, by=None, wood="deck", triangles=220, bow=0.3):
        """Lies along x, its worn side up, its middle at the origin before `by`."""
        return self.add(boards.board(self.home, "board", which % 10, long, wide, thick, wood, bow, triangles), by)

    def beam(self, a, b, wide, high, which=0, wood="beam", up=(0.0, 0.0, 1.0), triangles=110, by=None):
        """A squared timber from a to b, `high` towards `up`."""
        item = boards.timber(self.home, "beam", which % 6, (Vector(b) - Vector(a)).length, wide, high, wood, triangles)
        lay(item, lying(a, b, up))
        return self.add(item, by)

    def pole(self, a, b, thick, which=0, wood="pole", triangles=170, bow=0.2, roll=0.0, by=None, sawn=True):
        """A round pole from a to b; `sawn`: cut off straight at both ends (its own ends run out in a crumpled tip)."""
        long = (Vector(b) - Vector(a)).length
        make = lambda many: boards.pole(self.home, "pole", which % 11, long + (0.30 if sawn else 0.0), thick, wood, many, bow)
        try:
            item = make(triangles)
        except TypeError:                                # boards.pole with `triangles` did not run in one state of that script
            item = boards.fewer(make(None), triangles)
        for s in (1.0, -1.0) if sawn else ():
            if max(v.co.z * s for v in item.data.vertices) > long / 2 + 1e-4:
                boards.cut(item, (0, 0, s * long / 2), (0, 0, s))
        lay(item, standing(a, b, roll))
        return self.add(item, by)

    def nail(self, spot, out=(0.0, 0.0, 1.0), wide=0.03, triangles=14, by=None):
        item = boards.nail(self.home, "nail", self.chance.randrange(22), wide, triangles)
        lay(item, Matrix.Translation(spot) @ Vector(out).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(self.chance.uniform(0, 6.28), 4, "Z"))
        return self.add(item, by)

    def bolt(self, spot, out=(0.0, 0.0, 1.0), wide=0.05, plate=0.0, triangles=36, by=None):
        item = boards.bolt(self.home, "bolt", self.chance.randrange(22), wide, plate, triangles)
        lay(item, Matrix.Translation(spot) @ Vector(out).to_track_quat("Z", "Y").to_matrix().to_4x4())
        return self.add(item, by)

    # ------------------------------------------------------------------------------------------------ forms of my own
    def _object(self, made, material, crease, name):
        mesh = bpy.data.meshes.new(name)
        made.to_mesh(mesh)
        made.free()
        mesh.materials.append(material)
        item = bpy.data.objects.new(name, mesh)
        self.home.objects.link(item)
        kit.crisp(item, crease)
        return item

    def solid(self, made, wood="deck", grain="z", by=None, crease=40.0, number=None):
        """A bmesh in real wood, its grain along that axis; or in "iron"; or in a material of the game ("iron_bright")."""
        number = self.chance.randrange(10) if number is None else number
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        made.normal_update()
        layer, axis = made.loops.layers.uv.new("UVMap"), "xyz".index(grain)
        spots = np.array([v.co for v in made.verts])
        low, size = spots.min(0), spots.max(0) - spots.min(0)
        if wood in ("iron", "iron_bright"):
            material = boards.stuff("iron", 1.0)[0] if wood == "iron" else kit.material(wood)
            for face in made.faces:
                for loop, uv in zip(face.loops, boards.onto(np.array([[l.vert.co for l in face.loops]], dtype=float), number)[0]):
                    loop[layer].uv = uv
        else:
            material, u0, u1, v0, v1 = patch(wood, number, size[axis])
            start = u0 + self.chance.random() * max(0.0, u1 - u0 - size[axis])
            for face in made.faces:
                rest = [k for k in range(3) if k != axis]
                if abs(face.normal[axis]) > 0.75:                                # sawn across the grain
                    u, v, from_ = rest[0], rest[1], u0
                else:
                    facing = max(rest, key=lambda k: abs(face.normal[k]))
                    u, v, from_ = axis, next(k for k in rest if k != facing), start
                room = min(1.0, (v1 - v0) / max(size[v], 1e-6))
                shift = (v1 - v0 - size[v] * room) * (0.5 if room < 1.0 else (max(range(3), key=lambda k: abs(face.normal[k])) * 0.37) % 1.0)
                for loop in face.loops:
                    co = loop.vert.co
                    loop[layer].uv = (from_ + min(co[u] - low[u], u1 - u0), v0 + shift + (co[v] - low[v]) * room)
        return self.add(self._object(made, material, crease, wood), by)

    def block(self, low, high, wood="beam", grain=None, edge=(0.006, 0.014), lean=0.6, by=None, number=None):
        """A hewn block: not quite square, its edges struck off."""
        size = [b - a for a, b in zip(low, high)]
        return self.solid(shape.hewn(low, high, self.chance, edge=edge, lean=lean), wood, grain or "xyz"[int(np.argmax(size))], by, 30.0, number)

    def sweep(self, path, section, wood="deck", up=(0.0, 0.0, 1.0), by=None, crease=40.0, number=None, taper=None, rough=0.0):
        """A piece along a path: `section`: (across, up) points round its middle line; `taper`: how large the section is at each point; `rough`: hewn by hand, in metres."""
        path = [Vector(p) for p in path]
        number = self.chance.randrange(10) if number is None else number
        rings, runs = [], [0.0]
        for k, p in enumerate(path):
            one = (p - path[k - 1]).normalized() if k else (path[1] - p).normalized()
            two = (path[k + 1] - p).normalized() if k + 1 < len(path) else one
            way = (one + two).normalized()
            across = way.cross(Vector(up)).normalized()
            over = across.cross(way)
            much, open_ = (taper[k] if taper else 1.0), 1.0 / max(0.5, one.dot(way))      # a mitre at a bend
            rings.append([p + across * (a * much + self.chance.uniform(-rough, rough)) + over * (b * much * open_ + self.chance.uniform(-rough, rough)) for a, b in section])
            if k:
                runs.append(runs[-1] + (p - path[k - 1]).length)
        count, made = len(section), bmesh.new()
        rows = [[made.verts.new(v) for v in ring] for ring in rings]
        layer = made.loops.layers.uv.new("UVMap")
        round_ = [0.0]
        for k in range(count):
            round_.append(round_[-1] + (Vector(section[(k + 1) % count]) - Vector(section[k])).length)
        if wood in ("iron", "iron_bright"):
            material, u0, v0, room = boards.stuff("iron", 1.0)[0] if wood == "iron" else kit.material(wood), 0.13 * number, 0.09 * number, 1.0
        else:
            material, u0, u1, v0, v1 = patch(wood, number, runs[-1])
            u0 += self.chance.random() * max(0.0, u1 - u0 - runs[-1])
            room = min(1.0, (v1 - v0) / round_[-1])
        for k in range(len(rows) - 1):
            for i in range(count):
                j = (i + 1) % count
                face = made.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]))
                for loop, (r, a) in zip(face.loops, ((runs[k], round_[i]), (runs[k], round_[i + 1]), (runs[k + 1], round_[i + 1]), (runs[k + 1], round_[i]))):
                    loop[layer].uv = (u0 + r, v0 + a * room)
        for row, ring in ((rows[0][::-1], section[::-1]), (rows[-1], section)):
            face = made.faces.new(row)
            for loop, (a, b) in zip(face.loops, ring):
                loop[layer].uv = (u0 + 0.05 + a, v0 + 0.05 + b)
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        return self.add(self._object(made, material, crease, wood), by)

    def strap(self, path, wide, thick=0.007, up=(0.0, 0.0, 1.0), by=None, taper=None, side=None):
        """Flat iron bent along `path`, which is its under side; `side`: the way its width lies (for a strap that goes round a corner)."""
        if side is None:
            return self.sweep(path, [(-wide / 2, 0.0), (wide / 2, 0.0), (wide / 2, thick), (-wide / 2, thick)], "iron", up, by, 30.0, taper=taper)
        path, side, made = [Vector(p) for p in path], Vector(side).normalized(), []
        for k, p in enumerate(path):
            one = (p - path[k - 1]).normalized() if k else (path[1] - p).normalized()
            two = (path[k + 1] - p).normalized() if k + 1 < len(path) else one
            out = (side.cross(one) + side.cross(two)).normalized()
            out *= thick / max(0.5, out.dot(side.cross(one)))
            half = side * wide / 2 * (taper[k] if taper else 1.0)
            made.append([p - half, p + half, p + half + out, p - half + out])
        return self.solid(shape.solid(made), "iron", by=by, crease=30.0)

    def rod(self, a, b, thick, wood="iron", sides=8, by=None, tip=None):
        """A round bar or peg from a to b; `tip`: how thick it is at b."""
        long = (Vector(b) - Vector(a)).length
        made = shape.cone(thick / 2, (thick if tip is None else tip) / 2, long, sides)
        bmesh.ops.transform(made, matrix=Matrix.Translation((0, 0, -long / 2)), verts=made.verts)
        if wood in ("iron", "iron_bright"):
            return self.solid(made, wood, by=(by or Matrix()) @ standing(a, b))
        return self.solid(made, wood, "z", (by or Matrix()) @ standing(a, b), 50.0)

    def hoop(self, spot, way, radius, thick, wide=None, sides=12, wood="iron", stretch=1.0, by=None):
        """An iron ring round `way`; with `wide` a flat band."""
        if wide:
            made = shape.band(shape.outline(radius, radius * stretch, sides=sides), thick, -wide / 2, wide / 2)
        else:
            made = shape.tube([Vector((radius * math.cos(math.tau * k / sides), radius * stretch * math.sin(math.tau * k / sides), 0.0)) for k in range(sides)], thick / 2, 6, closed=True)
        return self.solid(made, wood, by=(by or Matrix()) @ Matrix.Translation(spot) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4(), crease=50.0)

    # ------------------------------------------------------------------------------------------------ rope
    def rope(self, points, thick=0.028, step=None, sides=6, by=None, closed=False):
        """Rope along these points; `step`: made smooth first, with a point about every `step` metres."""
        path = shape.smooth(points, step, closed) if step else [Vector(p) for p in points]
        return self.add(boards.rope(self.home, "rope", path, thick, sides, self.chance.random(), closed, self.chance.randrange(4)), by)

    def eye(self, spot, way, radius, thick=0.028, stretch=1.0, turn=0.0, sides=6, many=11, by=None):
        """A loop of rope round `way`."""
        ring = [Vector((radius * math.cos(math.tau * k / many), radius * stretch * math.sin(math.tau * k / many), 0.0)) for k in range(many)]
        at = Matrix.Translation(spot) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, "Z")
        return self.rope([at @ p for p in ring], thick, closed=True, sides=sides, by=by)

    def wound(self, spot, way, half, thick=0.028, turns=3, pitch=None, corner=0.01, step=0.05, sides=5, roll=0.0, by=None):
        """A lashing round a piece of these half sizes that runs along `way`; its middle at `spot`."""
        path = shape.wind(half[0], half[1], thick / 2, turns, pitch, corner, step)
        middle = (path[0].z + path[-1].z) / 2
        at = Matrix.Translation(spot) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z") @ Matrix.Translation((0, 0, -middle))
        return self.rope([at @ p for p in path], thick, sides=sides, by=by)

    def coil(self, spot, radius, turns, thick=0.028, many=13, start=0.0, lead=(), tail=(), flat=1.0, sides=6, by=None):
        """Loops of line laid down one on the other, as a hand lays them. `lead`, `tail`: where the line comes from and goes to."""
        points = []
        for k in range(int(turns * many) + 1):
            a, t = math.tau * k / many + start, k / many
            r = radius * (1.0 + 0.10 * math.sin(2.3 * t + 0.7) + 0.05 * math.sin(a * 2.0 + t))
            points.append(Vector((spot[0] + r * math.cos(a) + 0.012 * math.sin(4.1 * t), spot[1] + r * flat * math.sin(a), spot[2] + thick * (0.5 + 0.42 * t))))
        return self.rope([*[Vector(p) for p in lead], *points, *[Vector(p) for p in tail]], thick, sides=sides, by=by)

    # ------------------------------------------------------------------------------------------------ the end
    def triangles(self):
        """How many each kind of piece costs."""
        found = {}
        for item in self.items:
            kind = item.name.split(".")[0]
            found[kind] = found.get(kind, 0) + sum(len(p.vertices) - 2 for p in item.data.polygons)
        return found

    def write(self, name):
        cost = self.triangles()
        whole = kit.join(self.items, name)
        base.settle(whole)
        low, high = kit._bounds([whole])
        bpy.ops.object.select_all(action="DESELECT")
        whole.select_set(True)
        kit.WORK.mkdir(parents=True, exist_ok=True)
        new, out = kit.WORK / ("_new_" + name + ".glb"), kit.WORK / (name + ".glb")
        bpy.ops.export_scene.gltf(filepath=str(new), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT",
                                  export_extras=True)
        os.replace(new, out)
        print("part: %s, %d triangles (%s), x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f, %s" % (
            name, sum(cost.values()), ", ".join("%s %d" % one for one in sorted(cost.items(), key=lambda c: -c[1])), low[0], high[0], low[1], high[1], low[2], high[2],
            " ".join(sorted(m.name for m in whole.data.materials))))
        return whole


def fresh(seed=11):
    """An empty Blender and nothing in it."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _strips.clear()
    return Made(seed)
