"""real_things.py: real things of Poly Haven (CC0) made ready to stand among the pack's models: thinned out, put down, leaned, their
photographs kept. Used by landing_things.py and yard_real.py. Not run by itself.

    things = Things(collection, seed)
    tub = things.real("wooden_bucket_02", 900, drop=things.small(0.02))      # one object, standing on z 0 over the origin
    things.stand(tub, 1.70, -0.98, 0.0, turn=25)                              # put down; lean=(degrees, toward which compass direction)
"""
import json
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import kit
import numpy as np
import shape
from mathutils import Matrix, Vector


def move(item, matrix):
    """Moves the points, and the maker's own shading with them."""
    item.data.transform(matrix)
    keep = item.data.attributes.get("keep")
    if keep is not None:
        ways = np.empty(len(item.data.loops) * 3, dtype=np.float32)
        keep.data.foreach_get("vector", ways)
        turn = np.linalg.inv(np.array(matrix.to_3x3())).T
        ways = ways.reshape(-1, 3) @ turn.T
        ways /= np.maximum(np.linalg.norm(ways, axis=1, keepdims=True), 1e-9)
        keep.data.foreach_set("vector", ways.astype(np.float32).ravel())
    if matrix.determinant() < 0:
        item.data.flip_normals()


def bounds(item):
    spots = np.array([v.co for v in item.data.vertices])
    return spots.min(0), spots.max(0)


# how much of its own hue a wood keeps: fresh from the maker these are orange, and what stands out in the wet turns gray-brown
WEATHERED = {"wooden_barrels_01": .40, "wooden_crate_01": .40, "wooden_bucket_01": .40, "wooden_bucket_02": .40, "spinning_wheel_01": .50, "wooden_ladder": .60, "wooden_stool_01": .70}


def weather():
    """Takes most of the red out of the photographs of WEATHERED: new pictures beside the downloaded ones, and photographs.json points at them."""
    for name, keep in WEATHERED.items():
        file = base.HERE / name / "photographs.json"
        if not file.exists():
            continue
        about = json.loads(file.read_text())
        for one in about.values():
            old = file.parent / one["colour"]
            if old.stem.endswith("_aged"):
                continue
            new = old.with_name(old.stem + "_aged.png")
            image = bpy.data.images.load(str(old))
            wide, high = image.size
            seen = np.empty(wide * high * 4, dtype=np.float32)
            image.pixels.foreach_get(seen)
            seen = seen.reshape(-1, 4)
            gray = seen[:, :3] @ np.array([.30, .59, .11], dtype=np.float32)
            seen[:, :3] = np.clip(gray[:, None] * np.array([1.06, 1.0, .90], dtype=np.float32) * (1.0 - keep) + seen[:, :3] * keep, 0.0, 1.0)
            made = bpy.data.images.new(new.stem, wide, high, alpha=False)
            made.pixels.foreach_set(seen.ravel())
            made.filepath_raw, made.file_format = str(new), "PNG"
            made.save()
            bpy.data.images.remove(image)
            bpy.data.images.remove(made)
            one["colour"] = str(new.relative_to(file.parent))
            print("weathered: %s" % new.name)
        file.write_text(json.dumps(about, indent=1) + "\n")


def fewer(item, triangles):
    """Thins a mesh out. The photograph's own bumps carry what goes lost. The maker's shading is worked out anew: it no longer fits."""
    count = sum(len(p.vertices) - 2 for p in item.data.polygons)
    if count <= triangles:
        return item
    shape_ = bmesh.new()
    shape_.from_mesh(item.data)
    bmesh.ops.triangulate(shape_, faces=shape_.faces)
    shape_.to_mesh(item.data)
    shape_.free()
    if "keep" in item.data.attributes:
        item.data.attributes.remove(item.data.attributes["keep"])
    thin = item.modifiers.new("fewer", "DECIMATE")
    thin.ratio, thin.use_collapse_triangulate = triangles / count, True
    graph = bpy.context.evaluated_depsgraph_get()
    fresh = bpy.data.meshes.new_from_object(item.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
    item.modifiers.clear()
    item.data = fresh
    shape_ = bmesh.new()                                         # what the thinning folded flat
    shape_.from_mesh(item.data)
    bmesh.ops.dissolve_degenerate(shape_, edges=shape_.edges, dist=1e-5)
    bmesh.ops.triangulate(shape_, faces=shape_.faces)
    for _round in range(4):                                      # what lies folded back on its neighbour, or looks in beside one that looks out: it goes, if it is tiny
        shape_.normal_update()
        pairs = [e.link_faces for e in shape_.edges if len(e.link_faces) == 2 and (not e.is_contiguous or e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.94)]
        gone = {f for f in (min(p, key=lambda f: f.calc_area()) for p in pairs) if f.calc_area() < 4e-4}
        if not gone:
            break
        bmesh.ops.delete(shape_, geom=list(gone), context="FACES")
    shape_.to_mesh(item.data)
    shape_.free()
    kit.crisp(item, 38.0)
    return item


def strip(item, hidden):
    """Takes away the faces that hidden(middles, normals) says yes to."""
    count = len(item.data.polygons)
    middles, ways = np.empty(count * 3, dtype=np.float32), np.empty(count * 3, dtype=np.float32)
    item.data.polygons.foreach_get("center", middles)
    item.data.polygons.foreach_get("normal", ways)
    gone = np.flatnonzero(hidden(middles.reshape(-1, 3), ways.reshape(-1, 3)))
    shape_ = bmesh.new()
    shape_.from_mesh(item.data)
    shape_.faces.ensure_lookup_table()
    bmesh.ops.delete(shape_, geom=[shape_.faces[int(k)] for k in gone], context="FACES")
    shape_.to_mesh(item.data)
    shape_.free()
    print("strip: %s: %d of %d faces were hidden" % (item.name, len(gone), count))


def shut_barrel(middle, normal):
    """The inside of a barrel with its lid on, its underside, and the backs of its hoops."""
    far = np.hypot(middle[:, 0], middle[:, 1])
    out = (normal[:, 0] * middle[:, 0] + normal[:, 1] * middle[:, 1]) / np.maximum(far, 1e-6)
    top = middle[:, 2].max()
    return ((out < -0.25) & (middle[:, 2] < top * 0.93) & (far > 0.12)) | ((normal[:, 2] < -0.6) & ((middle[:, 2] < 0.05) | (far < 0.80 * far.max())))


def under(middle, normal):
    """What lies on the ground."""
    return (normal[:, 2] < -0.6) & (middle[:, 2] < 0.03)


class Things:
    def __init__(self, collection, seed, dense=1.0):
        """`dense`: 0.5 writes the UVs half as large, so that dress.py gives the thing half as many texels a metre."""
        self.home, self.chance, self.parts, self.dense, self.metres = collection, random.Random(seed), [], dense, {}

    def real(self, name, triangles, parts=None, drop=None, scale=1.0, foot=True, form=None, hidden=None):
        """The model `name` as one object, its middle over the origin and standing on z 0. `parts`: only the objects whose name holds
        one of these; `drop(low, high, material)`: loose pieces that go; `hidden(middle, normal)`: faces nobody can see, (n, 3) each in."""
        got = base.bring(self.home, name, scale=scale, form=form)
        for word, item in list(got.items()):
            if parts and not any(p in word for p in parts):
                bpy.data.objects.remove(item)
                del got[word]
        items = list(got.values())
        if drop:
            for item in items:
                base.drop(item, drop)
        for item in [i for i in items if not i.data.polygons]:       # nothing is left of it
            items.remove(item)
            bpy.data.objects.remove(item)
        whole = kit.join(items, name) if len(items) > 1 else items[0]
        low, high = bounds(whole)
        if foot:
            move(whole, Matrix.Translation((-(low[0] + high[0]) / 2, -(low[1] + high[1]) / 2, -low[2])))
        if hidden:
            strip(whole, hidden)
        fewer(whole, triangles)
        if self.dense != 1.0:
            for slot in whole.data.materials:
                if slot.name.startswith("scan_") and slot.name not in self.metres:
                    slot["metres"] = self.metres[slot.name] = float(slot["metres"]) * self.dense
            for corner in whole.data.uv_layers[0].data:
                corner.uv = corner.uv * self.dense
        self.parts.append(whole)
        return whole

    def stand(self, item, x, y, z=0.0, turn=0.0, lean=None):
        """Puts it down there. `lean`: (degrees, direction in degrees): tips it over that way about its foot, before nothing else."""
        place = Matrix.Translation((x, y, z))
        if lean:
            angle, way = math.radians(lean[0]), math.radians(lean[1])
            place = place @ Matrix.Rotation(angle, 4, Vector((-math.sin(way), math.cos(way), 0.0)))
        move(item, place @ Matrix.Rotation(math.radians(turn), 4, "Z"))
        return item

    def on(self, item, z):
        """Lifts or lowers it so that its lowest point lies at z."""
        move(item, Matrix.Translation((0.0, 0.0, z - float(bounds(item)[0][2]))))
        return item

    def own(self, solid, material, grain="z", place=None, crease=30.0):
        """A piece of our own beside the real ones."""
        item = shape.put(self.home, solid, "piece", material)
        kit.crisp(item, crease)
        kit.unwrap(item, grain)
        if place is not None:
            item.data.transform(place)
        self.parts.append(item)
        return item

    def line(self, path, radius, sides=6, step=None):
        """A rope along a path, its strands painted: u runs along it, v round it, in metres."""
        path = shape.smooth(path, step) if step else [Vector(p) for p in path]
        item = shape.put(self.home, shape.tube(path, radius, sides), "line", "rope")
        run = [0.0]
        for a, b in zip(path, path[1:]):
            run.append(run[-1] + (b - a).length)
        mesh, layer = item.data, item.data.uv_layers.new(name="UVMap")
        rings = len(path)
        # A long line would want a picture many metres wide. It is cut every 0.8 m, where the painted yarns come round again (95 to a metre along, 170 round).
        cut = lambda r: int(run[min(r, rings - 2)] / 0.8)
        joint = {}
        for r in range(rings - 1):
            joint[r] = cut(r)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        for face in mesh.polygons:
            spots = [(v // sides, v % sides) for v in face.vertices]
            cap = len({r for r, _s in spots}) == 1
            high = max(s for _r, s in spots)
            for loop, (r, s) in zip(face.loop_indices, spots):
                if cap:
                    c = mesh.vertices[mesh.loops[loop].vertex_index].co
                    layer.data[loop].uv = (run[min(r, rings - 1)] + c.x * 0.3, c.y)
                else:
                    n = joint[min(q for q, _s in spots)]             # both ends of a face lie in the same piece
                    layer.data[loop].uv = (run[min(r, rings - 1)] - 0.8 * n, (s + (sides if high == sides - 1 and s == 0 else 0)) / sides * math.tau * radius + 0.2 * n)
        item.data.set_sharp_from_angle(angle=math.radians(75.0))
        self.parts.append(item)
        return item

    def coil(self, x, y, z, radius, thick, turns, rows, tail=()):
        """Rope laid down in a ring, round after round, row upon row; its end runs off along `tail`."""
        path, count, gone = [], 14, 0
        for row in range(rows):
            for k in range(turns):
                inward, last = k if row % 2 == 0 else turns - 1 - k, k == turns - 1
                r = radius - thick * (0.9 + 1.86 * inward)
                for j in range(count):
                    a, t, whole = math.tau * j / count, j / count, gone + j / count
                    n = r - (0.0 if last else thick * 1.86 * t * (1 if row % 2 == 0 else -1))
                    squash = 1.0 + 0.035 * math.sin(whole * 1.9 + x * 7.0)
                    high = z + thick * (1.0 + 1.74 * row) + 0.10 * thick * math.sin(whole * 5.0) + (thick * 1.74 * max(0.0, t - .7) / .3 if last and row < rows - 1 else 0.0)
                    path.append((x + n * squash * math.cos(a), y + n / squash * math.sin(a), max(high, z + thick)))
                gone += 1
        for spot in tail:
            path.append(tuple(spot))
        return self.line(path, thick, 6)

    def done(self, name):
        whole = kit.join(self.parts, name)
        base.settle(whole)
        return whole


def small(size):
    """For real(..., drop=): every loose piece smaller than this in all directions (screws, nail heads)."""
    return lambda low, high, _stuff: float((high - low).max()) < size
