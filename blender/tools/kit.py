"""kit.py: the tools for The Mourning Watch's Blender models. Read ../BRIEF.md first.

One asset is one entry of ../assets.json, one work file (work/<name>.blend), one export
(out/<name>.glb) and one or more pictures (pictures/<name>*.png).

In a Blender you are connected to, once per session, with this file's own folder:
    import sys; sys.path.insert(0, r"C:\\path\\to\\3d\\blender\\tools"); import kit
Then, for each asset:
    kit.start("plank_a")     # an empty scene: guide box, shared materials, gray-box bridge
    ...build the model into the collection "plank_a"...
    kit.finish("plank_a")    # saves, exports, checks, draws the pictures. Read the answer, open the pictures.
    kit.compare(["hook_a", "hook_b", "hook_c"], "hooks.png")   # variants side by side, for Sonlm to pick from
In a terminal, one background Blender for each asset (several can run side by side):
    blender --background --factory-startup --python blender/tools/kit.py -- finish plank_a
    blender --background --factory-startup --python blender/tools/kit.py -- compare hook_a hook_b hook_c hooks.png
The check alone needs only Python and numpy:
    python blender/tools/kit.py check plank_a
    python blender/tools/kit.py check all
    python blender/tools/kit.py list          # what is made, what is not, and what Sonlm has to pick first

Axes, in Blender: x = the warden's right, y = toward the far pier (ahead), z = up. Metres.
Works with Blender 5.2 LTS and 5.3 (tested on both, 2026-12-22).
"""
import json
import math
import os
import pathlib
import struct
import subprocess
import sys
import time

import numpy as np

try:
    import bpy
except ImportError:
    bpy = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "assets.json").read_text(encoding="utf-8"))
OUT, WORK, PICTURES, REFERENCE = ROOT / "out", ROOT / "work", ROOT / "pictures", ROOT / "reference"
FPS = 30


def spec(name):
    """The entry of `name`. A variant ("hook_b", "plank_c": the name, _ and one letter a to f) has its asset's."""
    base = name if name in SPEC["assets"] else name[:-2] if name[-2:-1] == "_" and name[-1] in "abcdef" else ""
    if base not in SPEC["assets"]:
        raise KeyError("no asset called %r in assets.json. Known: %s" % (name, ", ".join(SPEC["assets"])))
    return SPEC["assets"][base]


# ---------------------------------------------------------------------------------------- colours


def linear(value):
    """An sRGB value (0 to 1) as the linear one Blender and glTF store."""
    value = np.asarray(value, dtype=np.float64)
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4)


def display(value):
    """A linear value as the sRGB one a screen shows."""
    value = np.clip(np.asarray(value, dtype=np.float64), 0.0, 1.0)
    return np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1.0 / 2.4) - 0.055)


def hex_linear(text):
    return tuple(float(linear(int(text[i:i + 2], 16) / 255.0)) for i in (1, 3, 5))


# ---------------------------------------------------------------------------- building, in Blender


def material(name):
    """The shared material `name` of assets.json, made on first use. Never make materials of your own:
    the game recolours and lights by these names."""
    entry = SPEC["materials"][name]
    found = bpy.data.materials.get(name)
    if found is not None:
        return found
    made = bpy.data.materials.new(name)
    if made.node_tree is None:
        made.use_nodes = True
    shader = next(n for n in made.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    colour = (*hex_linear(entry["color"]), 1.0)
    shader.inputs["Base Color"].default_value = colour
    shader.inputs["Roughness"].default_value = entry.get("roughness", 0.9)
    shader.inputs["Metallic"].default_value = 0.0
    if entry.get("glows"):
        shader.inputs["Emission Color"].default_value = colour
        shader.inputs["Emission Strength"].default_value = 1.0
    made.diffuse_color = colour
    made.use_backface_culling = True
    return made


def _clear():
    """Empties the open file without loading another one (that would cut a connected session)."""
    for block in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.actions,
                  bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.images):
        bpy.data.batch_remove(list(block))
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)


def start(name, reference=True):
    """Starts work on asset `name` in an emptied scene. Whatever was open is saved first, as
    work/_before_<time>.blend. Returns the collection to build in."""
    entry = spec(name)
    WORK.mkdir(exist_ok=True)
    if not bpy.app.background and len(bpy.data.objects) > 0:
        bpy.ops.wm.save_as_mainfile(filepath=str(WORK / time.strftime("_before_%Y%m%d_%H%M%S.blend")), copy=True)
    _clear()
    scene = bpy.context.scene
    scene.unit_settings.system, scene.unit_settings.scale_length = "METRIC", 1.0
    scene.render.fps, scene.render.fps_base = FPS, 1.0
    for key in entry["materials"]:
        material(key)
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    guides = bpy.data.collections.new("GUIDES")
    scene.collection.children.link(guides)
    low, high = np.array(entry["box"][0]), np.array(entry["box"][1])
    guide = bpy.data.objects.new("GUIDE_box", None)
    guide.empty_display_type, guide.empty_display_size = "CUBE", 0.5
    guide.location, guide.scale = (low + high) / 2.0, high - low
    guide.hide_select = True
    guides.objects.link(guide)
    for part, where in entry.get("parts", {}).items():
        if where is not None:
            pivot = bpy.data.objects.new("GUIDE_pivot_" + part, None)
            pivot.empty_display_type, pivot.empty_display_size, pivot.location = "ARROWS", 0.1, where
            guides.objects.link(pivot)
    for clip, about in entry.get("animations", {}).items():
        for index, (box_low, box_high) in enumerate(about.get("with", [])):
            guide = _box("GUIDE_%s_%d" % (clip, index), box_low, box_high)
            guide.rotation_euler = (math.radians(-about.get("look", 0.0)), 0.0, 0.0)
            guides.objects.link(guide)
    if reference:
        from mathutils import Matrix
        camera = entry.get("space") == "camera"
        x, y, z, turn = entry.get("game", {}).get("places", [[0.0, 0.0, 0.0, 0.0]])[0] if not camera else (0.0, 0.0, 0.0, 0.0)
        back = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")).inverted()
        for item in _import(REFERENCE / ("graybox_view.glb" if camera else "graybox_bridge.glb")):
            for old in list(item.users_collection):
                old.objects.unlink(item)
            guides.objects.link(item)
            if item.parent is None:  # the bridge moves, so that your model stands in its real place at the origin
                item.matrix_world = back @ item.matrix_world
            item.name, item.hide_select, item.display_type = "REF_" + item.name, True, "WIRE"
    guides.hide_render = True
    layer = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = layer
    print("start: %s. Build into the collection %r. Box %s to %s, origin %s, at most %d triangles, materials %s."
          % (name, name, low.tolist(), high.tolist(), entry["origin"], entry["triangles"], entry["materials"]))
    return collection


def _box(name, low, high):
    """A plain wire box object, for guides."""
    x0, y0, z0 = low
    x1, y1, z1 = high
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [],
                     [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    made = bpy.data.objects.new(name, mesh)
    made.display_type, made.hide_select = "WIRE", True
    return made


def volume(item):
    """The volume of an object's mesh, in cubic metres; under 0 when its faces look inward."""
    import bmesh
    shape = bmesh.new()
    shape.from_mesh(item.data)
    out = shape.calc_volume(signed=True)
    shape.free()
    return out


def cut(target, tool, most=0.25):
    """Cuts the closed solid `tool` out of the closed solid `target` and removes the tool. Stops with an
    error when nothing was cut or more than `most` of the target went: a boolean can fail without a word."""
    before = volume(target)
    change = target.modifiers.new("cut", "BOOLEAN")
    change.operation, change.solver, change.object = "DIFFERENCE", "MANIFOLD", tool
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=change.name)
    lost = 1.0 - volume(target) / before
    tool_name = tool.name
    bpy.data.objects.remove(tool, do_unlink=True)
    if not 0.0 < lost <= most:
        raise RuntimeError("cutting %r out of %r took %.1f %% of it (more than 0, at most %.0f, was meant): look at both solids"
                           % (tool_name, target.name, lost * 100.0, most * 100.0))
    return lost


def lump(collection, start, end, wide, deep, narrow=1.0, material_name=None, sides=8):
    """A closed barrel from `start` to `end`, the clay to build bodies from: `wide` and `deep` are its half
    sizes at the start, `narrow` the share of them left at the end. fuse() melts several into one skin."""
    import bmesh
    from mathutils import Matrix, Vector
    start, way = Vector(start), Vector(end) - Vector(start)
    shape, rings = bmesh.new(), []
    for share, size in ((-0.06, 0.55), (0.05, 1.0), (0.95, narrow), (1.06, narrow * 0.55)):
        rings.append([shape.verts.new((wide * size * math.cos(math.tau * k / sides), deep * size * math.sin(math.tau * k / sides), way.length * share)) for k in range(sides)])
    for low, high in zip(rings, rings[1:]):
        for k in range(sides):
            shape.faces.new((low[k], low[(k + 1) % sides], high[(k + 1) % sides], high[k]))
    shape.faces.new(rings[0])
    shape.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    bmesh.ops.transform(shape, matrix=Matrix.Translation(start) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4(), verts=shape.verts)
    mesh = bpy.data.meshes.new("lump")
    shape.to_mesh(mesh)
    shape.free()
    if material_name:
        mesh.materials.append(material(material_name))
    made = bpy.data.objects.new("lump", mesh)
    collection.objects.link(made)
    return made


def join(parts, name):
    """Joins the objects `parts` into one called `name` and returns it."""
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    return parts[0]


def fuse(parts, name, triangles, voxel=0.012, smooth=3, crease=32.0):
    """Melts overlapping closed solids into ONE closed skin of about `triangles` triangles: build a body from
    rough lumps, then fuse it. `voxel`: the smallest detail kept, in metres. `crease`: folds sharper than this
    many degrees stay hard edges (the woodcut draws a line there). Materials: the first part's; fuse skin and
    cloth apart and join() them."""
    item = join(parts, name)
    first = item.data.materials[0] if item.data.materials else None
    item.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    for kind, settings in (("SMOOTH", {"factor": 0.5, "iterations": smooth}), ("DECIMATE", {"ratio": 1.0}), ("TRIANGULATE", {})):
        if kind == "SMOOTH" and smooth == 0:
            continue
        change = item.modifiers.new(kind, kind)
        for key, value in settings.items():
            setattr(change, key, value)
        if kind == "DECIMATE":
            change.ratio = min(1.0, triangles / max(1, sum(len(p.vertices) - 2 for p in item.data.polygons)))
        bpy.ops.object.modifier_apply(modifier=change.name)
    item.data.materials.clear()
    if first is not None:
        item.data.materials.append(first)
    crisp(item, crease)
    return item


def crisp(item, crease=32.0):
    """Shades smooth, but keeps every fold sharper than `crease` degrees a hard edge."""
    item.data.polygons.foreach_set("use_smooth", [True] * len(item.data.polygons))
    item.data.set_sharp_from_angle(angle=math.radians(crease))


def unwrap(item, grain="z"):
    """UVs from the sides, in metres, with u along the axis `grain`: lines and ink can follow the stuff."""
    mesh, along = item.data, "xyz".index(grain)
    layer = mesh.uv_layers[0] if mesh.uv_layers else mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        facing = max(range(3), key=lambda i: abs(face.normal[i]))
        rest = [i for i in range(3) if i != facing]
        u = along if along in rest else rest[0]
        v = rest[0] if rest[0] != u else rest[1]
        for loop in face.loop_indices:
            place = mesh.vertices[mesh.loops[loop].vertex_index].co
            layer.data[loop].uv = (place[u], place[v])


def _import(path):
    """Imports a .glb and returns the objects it brought, without the importer's own bone shapes."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    helpers = bpy.data.collections.get("glTF_not_exported")
    skip = set(helpers.all_objects) if helpers is not None else set()
    return [o for o in bpy.data.objects if o not in before and o not in skip]


def export(name):
    """Writes out/<name>.glb from the collection `name`, with the settings Godot needs."""
    entry = spec(name)
    collection = bpy.data.collections.get(name)
    if collection is None or not collection.all_objects:
        raise RuntimeError("nothing to export: there is no collection %r with objects in it" % name)
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / (name + ".blend")), copy=True)
    bpy.ops.object.select_all(action="DESELECT")
    has_keys = False
    for item in collection.all_objects:
        item.hide_select = item.hide_viewport = False  # what cannot be selected would be left out without a word
        item.hide_set(False)
        item.select_set(True)
        has_keys = has_keys or (item.type == "MESH" and item.data.shape_keys is not None)
    animated = bool(entry.get("animations"))
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / (name + ".glb")), export_format="GLB", use_selection=True, export_yup=True,
        export_apply=not has_keys, export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials="EXPORT", export_cameras=False, export_lights=False, export_extras=True,
        export_animations=animated, export_animation_mode="ACTIONS", export_force_sampling=True,
        export_frame_step=1, export_anim_slide_to_zero=True, export_skins=True, export_influence_nb=4,
        export_all_influences=False, export_def_bones=True, export_leaf_bone=False, export_morph=True)
    return OUT / (name + ".glb")


# ------------------------------------------------------------------- the check, on the .glb itself

_ROWS = 360.0 / math.tan(math.radians(37.5))  # pixels for each metre at 1 m from the eye, on a 1280 x 720 picture
COMPONENTS = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    """A .glb file, read as Godot will read it. Places come back in Blender's axes."""

    def __init__(self, path):
        data = pathlib.Path(path).read_bytes()
        magic, _version, _length = struct.unpack_from("<4sII", data, 0)
        if magic != b"glTF":
            raise ValueError("%s is not a .glb" % path)
        at, self.bin = 12, b""
        while at < len(data):
            size, kind = struct.unpack_from("<II", data, at)
            if kind == 0x4E4F534A:
                self.json = json.loads(data[at + 8:at + 8 + size])
            elif kind == 0x004E4942:
                self.bin = data[at + 8:at + 8 + size]
            at += 8 + size
        self.nodes, self._read = self.json.get("nodes", []), {}
        self.world = {}
        for root in self.json["scenes"][self.json.get("scene", 0)].get("nodes", []):
            self._place(root, np.eye(4))

    def _place(self, index, parent):
        self.world[index] = parent @ self.local(self.nodes[index])
        for child in self.nodes[index].get("children", []):
            self._place(child, self.world[index])

    @staticmethod
    def local(node):
        if "matrix" in node:
            return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
        x, y, z, w = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
        turn = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        out = np.eye(4)
        out[:3, :3] = turn * np.array(node.get("scale", [1.0, 1.0, 1.0]))
        out[:3, 3] = node.get("translation", [0.0, 0.0, 0.0])
        return out

    def values(self, index):
        if index not in self._read:
            self._read[index] = self._values(index)
        return self._read[index]

    def _values(self, index):
        entry = self.json["accessors"][index]
        kind, width = COMPONENTS[entry["componentType"]], WIDTHS[entry["type"]]
        out = np.zeros((entry["count"], width), dtype=np.float64)
        if "bufferView" in entry:
            view = self.json["bufferViews"][entry["bufferView"]]
            at = view.get("byteOffset", 0) + entry.get("byteOffset", 0)
            step = view.get("byteStride", width * np.dtype(kind).itemsize)
            raw = np.frombuffer(self.bin, dtype=np.uint8, count=step * (entry["count"] - 1) + width * np.dtype(kind).itemsize, offset=at)
            rows = np.lib.stride_tricks.as_strided(raw, shape=(entry["count"], width * np.dtype(kind).itemsize), strides=(step, 1))
            out = np.frombuffer(rows.tobytes(), dtype=kind).reshape(entry["count"], width).astype(np.float64)
            if entry.get("normalized") and kind != np.float32:
                out /= np.iinfo(kind).max
        return out

    def shapes(self, world=None):
        """[(an object's name, its triangles (n, 3, 3) in Blender's axes)] of every drawn node, bones and all,
        with the nodes where `world` puts them (left out: where the file does)."""
        world, out = world or self.world, []
        for index in sorted(world):
            node = self.nodes[index]
            if "mesh" not in node:
                continue
            bones, mine = None, []
            if "skin" in node:
                skin = self.json["skins"][node["skin"]]
                rest = self.values(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
                bones = np.array([world[j] for j in skin["joints"]]) @ rest
            for primitive in self.json["meshes"][node["mesh"]]["primitives"]:
                key = primitive["attributes"]
                points = np.c_[self.values(key["POSITION"]), np.ones(self.json["accessors"][key["POSITION"]]["count"])]
                if bones is None:
                    points = points @ world[index].T
                else:
                    joints, weights = self.values(key["JOINTS_0"]).astype(int), self.values(key["WEIGHTS_0"])
                    points = np.einsum("vk,vkij,vj->vi", weights, bones[joints], points)
                order = self.values(primitive["indices"]).astype(np.int64).ravel() if "indices" in primitive else np.arange(len(points))
                mine.append(to_blender(points[:, :3])[order].reshape(-1, 3, 3))
            out.append((node.get("name", "?"), np.concatenate(mine)))
        return out

    def pose(self, clip, seconds):
        """The places of all nodes `seconds` into one of the file's animations."""
        changed = {}
        for channel in clip["channels"]:
            sampler, path = clip["samplers"][channel["sampler"]], channel["target"]["path"]
            if path == "weights":
                continue
            times, values = self.values(sampler["input"])[:, 0], self.values(sampler["output"])
            k = int(np.clip(np.searchsorted(times, seconds, side="right") - 1, 0, max(len(times) - 2, 0)))
            a, b = values[k], values[min(k + 1, len(values) - 1)]
            share = 0.0 if len(times) < 2 else float(np.clip((seconds - times[k]) / max(times[k + 1] - times[k], 1e-9), 0.0, 1.0))
            if path == "rotation" and a @ b < 0.0:
                b = -b
            value = a + (b - a) * share
            changed.setdefault(channel["target"]["node"], {})[path] = value / np.linalg.norm(value) if path == "rotation" else value
        world = {}

        def place(index, parent):
            node = self.nodes[index]
            world[index] = parent @ self.local({**{k: node[k] for k in ("translation", "rotation", "scale") if k in node}, **changed[index]} if index in changed else node)
            for child in node.get("children", []):
                place(child, world[index])

        for root in self.json["scenes"][self.json.get("scene", 0)].get("nodes", []):
            place(root, np.eye(4))
        return world


def to_blender(points):
    """glTF's axes (y up, -z ahead) to Blender's (z up, y ahead)."""
    points = np.asarray(points, dtype=np.float64)
    return np.stack([points[..., 0], -points[..., 2], points[..., 1]], axis=-1)


def _solid_facts(corners):
    """What is wrong with a surface given as triangles (n, 3, 3), as counts. Corners within 0.05 mm are one."""
    key = np.round(corners.reshape(-1, 3) / 5e-5).astype(np.int64)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    faces, places = index.reshape(-1, 3), corners.reshape(-1, 3)[first]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    point = (faces[:, 0] == faces[:, 1]) | (faces[:, 1] == faces[:, 2]) | (faces[:, 0] == faces[:, 2])
    good, solid = faces[~point], corners[~point]  # a face drawn out to a line still closes the surface; one drawn in to a point does not
    out = {"flat": int((point | (np.linalg.norm(normal, axis=1) < 1e-10)).sum()), "holes": 0, "seams": 0}
    if len(good) == 0:
        return {**out, "doubled": 0, "fins": 0, "turned": 0, "inside_out": 0, "pieces": 0}

    edges = np.concatenate([good[:, [0, 1]], good[:, [1, 2]], good[:, [2, 0]]])
    pairs, which, counts = np.unique(np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True)
    group, lone = {}, pairs[counts == 1].tolist()
    for a, b in lone:  # which open edges hang together
        joined = group.get(a, {a}) | group.get(b, {b})
        for spot in joined:
            group[spot] = joined
    for joined in {id(g): g for g in group.values()}.values():
        spot, count = places[sorted(joined)], sum(1 for a, _b in lone if a in joined)
        straight = len(spot) < 3 or np.linalg.svd(spot - spot.mean(axis=0), compute_uv=False)[1] < 1e-4
        out["seams" if straight else "holes"] += count  # all on one line: no hole, at worst a speck of light

    way = np.bincount(which.ravel(), weights=np.where(edges[:, 0] < edges[:, 1], 1.0, -1.0), minlength=len(pairs))
    out["turned"] = int(((way != 0.0) & (counts % 2 == 0)).sum())  # neighbours that run along their edge the same way

    rolled = np.array([np.roll(face, -int(face.argmin())) for face in good])
    out["doubled"] = len(good) - len(np.unique(rolled, axis=0))  # on each other, looking the same way: they flicker
    out["fins"] = len(good) - len(np.unique(np.sort(good, axis=1), axis=0)) - out["doubled"]  # back to back: no thickness

    label = np.arange(len(places))  # the pieces: each corner takes the lowest number it is joined to
    while True:
        low = label[good].min(axis=1)
        fresh = label.copy()
        for k in range(3):
            np.minimum.at(fresh, good[:, k], low)
        if (fresh == label).all():
            break
        label = fresh
    piece = label[good[:, 0]]
    whole = np.bincount(piece, weights=np.einsum("ij,ij->i", solid[:, 0], np.cross(solid[:, 1], solid[:, 2])) / 6.0)
    out["pieces"], out["inside_out"] = len(np.unique(piece)), int((whole[np.unique(piece)] < -1e-9).sum())
    return out


def _walk_facts(glb, clip, about):
    """Of an animation: the lowest point at every frame, and how fast what touches the ground slides back (+y)."""
    frames = [np.concatenate([c for _n, c in glb.shapes(glb.pose(clip, f / FPS))]).reshape(-1, 3) for f in range(round(about["seconds"] * FPS) + 1)]
    lows, slide = [float(p[:, 2].min()) for p in frames], []
    for a, b in zip(frames, frames[1:]):
        touching = (a[:, 2] < 0.02) & (b[:, 2] < 0.02)
        if touching.any():
            slide.append(float(np.median((b - a)[touching, 1])) * FPS)
    return lows, float(np.median(slide)) if slide else 0.0


def check(name, quiet=False):
    """Checks out/<name>.glb against assets.json. Returns True when nothing is wrong. WARN lines are
    for your eye and judgement; a FAIL must be mended."""
    entry = spec(name)
    path = OUT / (name + ".glb")
    lines, bad = [], 0

    def say(ok, text, warn=False):
        nonlocal bad
        lines.append("  %s %s" % ("ok  " if ok else ("WARN" if warn else "FAIL"), text))
        bad += 0 if ok or warn else 1

    if not path.exists():
        print("check: %s: FAIL, there is no %s" % (name, path))
        return False
    glb = Glb(path)
    used, no_uv, no_normal, weights_off, moved, parts = set(), 0, 0, 0, [], entry.get("parts", {})
    for index in glb.world:
        node = glb.nodes[index]
        if "mesh" not in node:
            continue
        for primitive in glb.json["meshes"][node["mesh"]]["primitives"]:
            no_uv += "TEXCOORD_0" not in primitive["attributes"]
            no_normal += "NORMAL" not in primitive["attributes"]
            used.add(glb.json["materials"][primitive["material"]]["name"] if "material" in primitive else "(none)")
            if "WEIGHTS_0" in primitive["attributes"]:
                weights_off += int((np.abs(glb.values(primitive["attributes"]["WEIGHTS_0"]).sum(axis=1) - 1.0) > 0.02).sum())
        place = glb.local(node)
        if node.get("name") in parts:
            place[:3, 3] = 0.0
        if "skin" not in node and np.abs(place - np.eye(4)).max() > 1e-3:
            moved.append(node.get("name", "?"))
    shapes = glb.shapes()
    corners = np.concatenate([c for _n, c in shapes]) if shapes else np.zeros((0, 3, 3))
    if len(corners) == 0:
        print("check: %s: FAIL, no triangles in the file" % name)
        return False

    low, high = corners.reshape(-1, 3).min(axis=0), corners.reshape(-1, 3).max(axis=0)
    want_low, want_high = np.array(entry["box"][0]), np.array(entry["box"][1])
    slack = entry.get("tolerance", 0.01)
    size_text = "it fills %s to %s; asked %s to %s" % (np.round(low, 3).tolist(), np.round(high, 3).tolist(), want_low.tolist(), want_high.tolist())
    if entry.get("fit", "exact") == "exact":
        say(np.abs(low - want_low).max() <= slack and np.abs(high - want_high).max() <= slack,
            "size and origin, within %.0f mm on every side: %s" % (slack * 1000.0, size_text))
    else:
        inside = (low >= want_low - slack).all() and (high <= want_high + slack).all()
        tall = entry.get("space") == "camera" or high[2] - low[2] >= 0.85 * (want_high[2] - want_low[2])
        say(inside and tall, "it stays inside its box%s: %s" % ("" if entry.get("space") == "camera" else " and is nearly as tall", size_text))
    say(len(corners) <= entry["triangles"], "%d triangles (at most %d)" % (len(corners), entry["triangles"]))
    say(used <= set(entry["materials"]), "materials %s (allowed: %s)" % (sorted(used), entry["materials"]))
    images = glb.json.get("images", [])
    say(len(images) <= entry.get("images", 0), "%d pictures inside the file (at most %d)" % (len(images), entry.get("images", 0)))
    say(no_uv == 0, "every surface has UVs")
    say(no_normal == 0, "every surface has normals")
    names, asked = sorted(n for n, _c in shapes), {name} | set(parts)
    say(set(names) <= asked and len(set(names)) == len(names), "mesh objects %s (asked: %s; join the rest)" % (names, sorted(asked)))
    say(not moved, "location, rotation and scale are applied%s" % ("" if not moved else ": not on %s" % moved))
    for part, where in parts.items():
        found = [i for i in glb.world if glb.nodes[i].get("name") == part]
        if not found:
            say(False, "the moving part %r is an object of its own" % part)
            continue
        origin = to_blender(glb.world[found[0]][:3, 3])
        say(where is None or np.abs(origin - np.array(where)).max() <= 0.01, "the part %r turns about %s%s"
            % (part, np.round(origin, 3).tolist(), "" if where is None else " (asked %s)" % where))
    for node_name, faces in shapes:
        facts = _solid_facts(faces)

        def none(key, good, wrong, warn=False):
            say(facts[key] == 0, "%s: %s" % (node_name, good if facts[key] == 0 else wrong % facts[key]), warn)

        none("doubled", "no two faces lie on each other", "%d faces lie on another one (they flicker)")
        none("turned", "all faces look the same way out", "%d edges between a face that looks out and one that looks in (Godot does not draw the second)")
        none("fins", "no fins without thickness", "%d fins without thickness (triangulate bent faces before a boolean)", warn=True)
        say(facts["flat"] <= 0.01 * len(faces), "%s: %d faces with no area" % (node_name, facts["flat"]), warn=True)
        if entry.get("closed", True):
            none("holes", "closed, no holes", "%d edges stand open")
            none("seams", "no open seams", "%d open edges along a straight line", warn=True)
            none("inside_out", "none of its %d pieces is inside out" % facts["pieces"], "%d pieces are inside out")
    small = 0.001 if entry.get("space") == "camera" else 0.0045  # about two pixels where the warden stands
    longest = np.max([np.linalg.norm(corners[:, i] - corners[:, i - 1], axis=1) for i in range(3)], axis=0)
    say((longest < small).mean() <= 0.15, "%.0f %% of the triangles are too small to see (under %.1f mm)" % ((longest < small).mean() * 100.0, small * 1000.0), warn=True)

    wanted = entry.get("animations", {})
    found = {a.get("name", "?"): a for a in glb.json.get("animations", [])}
    if wanted or found:
        missing, extra = sorted(set(wanted) - set(found)), sorted(set(found) - set(wanted))
        say(not missing, "all %d animations are there%s" % (len(wanted), "" if not missing else ": missing %s" % missing))
        say(not extra, "no other animations%s" % ("" if not extra else ": %s" % extra), warn=True)
        for key in sorted(set(wanted) & set(found)):
            ends, gap = 0.0, 0.0
            for sampler in found[key]["samplers"]:
                ends = max(ends, float(glb.values(sampler["input"]).max()))
                values = glb.values(sampler["output"])
                if len(values) > 1:
                    first, last = values[0], values[-1]
                    gap = max(gap, min(np.abs(first - last).max(), np.abs(first + last).max() if len(first) == 4 else np.inf))
            say(abs(ends - wanted[key]["seconds"]) <= 1.5 / FPS, "%s lasts %.2f s (asked %.2f)" % (key, ends, wanted[key]["seconds"]))
            if key.endswith("-loop"):
                say(gap <= 0.01, "%s ends in the pose it starts in" % key)
            if wanted[key].get("clear_of_caption"):
                inside, last = 0, round(wanted[key]["seconds"] * FPS)
                for f in range(last + 1) if wanted[key]["clear_of_caption"] == "all" else [last]:
                    c = np.concatenate([c for _n, c in glb.shapes(glb.pose(found[key], f / FPS))])
                    p = np.concatenate([c.reshape(-1, 3), c.mean(axis=1), (c + np.roll(c, 1, axis=1)).reshape(-1, 3) / 2.0])
                    p = p[p[:, 1] > 0.01]
                    row, col = 360.0 - p[:, 2] / p[:, 1] * _ROWS, 640.0 + p[:, 0] / p[:, 1] * _ROWS
                    inside = max(inside, int(((row > 589.0) & (row < 648.0) & (col > 256.0) & (col < 1024.0)).sum()))
                say(inside == 0, "%s: out of the caption's band (rows 589 to 648, columns 256 to 1024 of 1280 x 720; looked at: %s)" % (key, wanted[key]["clear_of_caption"]))
            ground, speed = wanted[key].get("ground"), wanted[key].get("speed")
            if ground or speed:
                lows, slide = _walk_facts(glb, found[key], wanted[key])
                ground = ground or "all"
                looked = {"all": lows, "start": lows[:1], "end": lows[-1:], "both": [lows[0], lows[-1]]}[ground]
                say(min(looked) >= -0.03, "%s: nothing goes through the ground (lowest %.0f mm; looked at: %s)" % (key, min(looked) * 1000.0, ground))
                say(max(looked) <= 0.05 or (speed or 0.0) > 2.0, "%s: something always stands on the ground (at worst %.0f mm above it)" % (key, max(looked) * 1000.0))
            if speed:
                say(abs(slide - speed) <= 0.15 * speed, "%s: the foot on the ground goes back at %.2f m/s (asked %.2f: the game walks it that fast, so it must not slide)" % (key, slide, speed))
    skins = glb.json.get("skins", [])
    if "bones" in entry:
        joints = max((len(s["joints"]) for s in skins), default=0)
        say(0 < joints <= entry["bones"], "%d bones (at most %d)" % (joints, entry["bones"]))
        say(weights_off == 0, "every point's bone weights add up to 1%s" % ("" if weights_off == 0 else ": %d do not" % weights_off))
        bones = [glb.nodes[j].get("name", "?") for s in skins for j in s["joints"]]
        for bone in entry.get("holds", {}):
            say(bone in bones, "the bone %r is there, for what the hand holds" % bone)
            if bone in bones:
                index = next(j for s in skins for j in s["joints"] if glb.nodes[j].get("name") == bone)
                say(np.abs(glb.world[index][:3, :3] - np.eye(3)).max() <= 0.02, "%s points straight up at rest, roll 0 (so a tool stands in the hand as in its own file)" % bone)
        say("neutral_bone" not in bones, "every point hangs on a bone%s" % ("" if "neutral_bone" not in bones else ": some do not (the exporter added 'neutral_bone' for them)"))
        tops = [i for i in glb.world if any(c in s["joints"] for s in skins for c in glb.nodes[i].get("children", [])) and not any(i in s["joints"] for s in skins)]
        say(all(np.abs(glb.world[i] - np.eye(4)).max() <= 1e-3 for i in tops), "the armature stands at the origin, with no turn or scale")
    print("check: %s: %s" % (name, "PASS" if bad == 0 else "%d FAIL" % bad))
    if not quiet or bad:
        print("\n".join(lines))
    return bad == 0


# ------------------------------------------------------------------------------------ the pictures
#
# Drawn from the exported file, never from the open scene, in a background Blender of their own. Three
# passes (colour, normal, place) are rendered with one sample each and the light is worked out here with
# Godot's own formula for the game's two lights, so the "game" picture is what the gray-box night
# looks like, on any machine and without a graphics card. Faces that look away are left out, as Godot does.

if bpy is not None:
    from mathutils import Matrix as _Matrix
    _TO_CAMERA = _Matrix.Rotation(math.radians(-90.0), 4, "X")  # from the view space of the files to a Blender camera's
SKY = np.array([0.0, 0.0, 0.0])
AMBIENT = linear([0.6, 0.6, 0.65]) * 0.06
WARM = linear([1.0, 0.78, 0.5])
LANTERN = {"range": 4.1620307, "energy": 1.6, "decay": 0.5, "up": 1.15}
GATE = {"at": [0.0, -3.1, 2.9], "range": 8.603488, "energy": 4.0, "decay": 1.0}
EYE_UP = 1.6
VIEW_ANGLE = math.radians(75.0)  # up and down, as the game's camera


def _pass_material(kind, source=None):
    made = bpy.data.materials.new("PASS_" + kind)
    if made.node_tree is None:
        made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    nodes.clear()
    out, mix = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeMixShader")
    shine, clear, geometry = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeNewGeometry")
    links.new(geometry.outputs["Backfacing"], mix.inputs[0])
    links.new(shine.outputs[0], mix.inputs[1])
    links.new(clear.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs["Surface"])
    if kind in ("normal", "place"):
        scale, shift = (0.5, 0.5) if kind == "normal" else (1.0 / 200.0, 0.5)
        math_node = nodes.new("ShaderNodeVectorMath")
        math_node.operation = "MULTIPLY_ADD"
        links.new(geometry.outputs["Normal" if kind == "normal" else "Position"], math_node.inputs[0])
        math_node.inputs[1].default_value, math_node.inputs[2].default_value = (scale,) * 3, (shift,) * 3
        links.new(math_node.outputs[0], shine.inputs["Color"])
    elif kind == "wire":
        wire, colour = nodes.new("ShaderNodeWireframe"), nodes.new("ShaderNodeMix")
        colour.data_type = "RGBA"
        wire.use_pixel_size = True
        wire.inputs[0].default_value = 1.6
        links.new(wire.outputs[0], colour.inputs[0])
        colour.inputs[6].default_value, colour.inputs[7].default_value = (0.8, 0.8, 0.8, 1.0), (0.0, 0.0, 0.0, 1.0)
        links.new(colour.outputs[2], shine.inputs["Color"])
    elif kind == "colour" and source is not None:
        shader = next((n for n in source.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if source.node_tree else None
        value = shader.inputs["Base Color"].default_value if shader is not None else (0.5, 0.5, 0.5, 1.0)
        glows = shader is not None and shader.inputs["Emission Strength"].default_value > 0.0 and max(shader.inputs["Emission Color"].default_value[:3]) > 0.0
        # A glowing colour is sent as itself plus 2: the light step below reads that as "lit by itself".
        shine.inputs["Color"].default_value = tuple(c + (2.0 if glows else 0.0) for c in value[:3]) + (1.0,)
    return made


class Stage:
    """A background scene the pictures are taken in."""

    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = scene = bpy.context.scene
        if scene.world is None:
            scene.world = bpy.data.worlds.new("World")
        if scene.world.node_tree is None:
            scene.world.use_nodes = True
        for node in scene.world.node_tree.nodes:
            if node.type == "BACKGROUND":
                node.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        scene.render.engine = "CYCLES"
        scene.cycles.device, scene.cycles.samples = "CPU", 1
        scene.cycles.use_denoising = scene.cycles.use_adaptive_sampling = False
        scene.cycles.pixel_filter_type, scene.cycles.filter_width = "BOX", 0.01
        scene.cycles.max_bounces, scene.cycles.transparent_max_bounces = 0, 32
        scene.render.film_transparent = True
        scene.render.resolution_percentage = 100
        scene.render.fps, scene.render.fps_base = FPS, 1.0
        settings = scene.render.image_settings
        settings.file_format, settings.color_mode, settings.color_depth = "OPEN_EXR", "RGBA", "32"
        scene.view_settings.view_transform = "Standard"
        data = bpy.data.cameras.new("eye")
        data.sensor_fit, data.clip_start, data.clip_end = "VERTICAL", 0.01, 500.0
        self.camera = bpy.data.objects.new("eye", data)
        scene.collection.objects.link(self.camera)
        scene.camera = self.camera
        self.passes = {}

    def look(self, eye, at, angle=VIEW_ANGLE, flat_width=None):
        from mathutils import Vector
        data = self.camera.data
        self.camera.location = eye
        way = Vector(at) - Vector(eye)
        self.camera.rotation_euler = way.to_track_quat("-Z", "Y" if abs(way.normalized().z) < 0.999 else "X").to_euler()
        if flat_width is None:
            data.type, data.angle = "PERSP", angle
        else:
            data.type, data.ortho_scale = "ORTHO", flat_width
        self.eye = np.array(eye, dtype=np.float64)

    def _render(self, width, height):
        scene = self.scene
        scene.render.resolution_x, scene.render.resolution_y = width, height
        file = PICTURES / ("_pass_%d.exr" % os.getpid())  # several Blenders may draw side by side
        scene.render.filepath = str(file)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(file), check_existing=False)
        image.colorspace_settings.name = "Non-Color"
        pixels = np.empty(width * height * 4, dtype=np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        file.unlink()
        return pixels.reshape(height, width, 4)[::-1].astype(np.float64)

    def buffers(self, width, height, kinds=("colour", "normal", "place"), ss=2):
        """The passes at `ss` times the size: {kind: (h, w, 3)} and the mask of what is hit."""
        layer, out = bpy.context.view_layer, {}
        for kind in kinds:
            swapped = []
            if kind == "colour":
                for item in self.scene.objects:
                    for slot in item.material_slots if item.type == "MESH" else []:
                        key = slot.material.name if slot.material else "(none)"
                        if key not in self.passes:
                            self.passes[key] = _pass_material("colour", slot.material)
                        swapped.append((slot, slot.link, slot.material))
                        slot.material = self.passes[key]
            else:
                if kind not in self.passes:
                    self.passes[kind] = _pass_material(kind)
                layer.material_override = self.passes[kind]
            raw = self._render(width * ss, height * ss)
            layer.material_override = None
            for slot, _link, original in swapped:
                slot.material = original
            hit = raw[..., 3] > 0.5
            value = raw[..., :3]
            if kind == "normal":
                value = value * 2.0 - 1.0
                value /= np.maximum(np.linalg.norm(value, axis=-1, keepdims=True), 1e-9)
            elif kind == "place":
                value = (value - 0.5) * 200.0
            out[kind], out["hit"] = np.where(hit[..., None], value, 0.0), hit
        return out


def _smaller(image, ss):
    height, width = image.shape[0] // ss, image.shape[1] // ss
    return image[:height * ss, :width * ss].reshape(height, ss, width, ss, -1).mean(axis=(1, 3))


def _lamp(buffers, eye, at, reach, energy, decay):
    """What one lamp gives each point: Godot 4.7's omni light on its default (Burley) surface, roughness 1."""
    way = np.array(at) - buffers["place"]
    far = np.maximum(np.linalg.norm(way, axis=-1), 1e-4)
    way = way / far[..., None]
    see = eye - buffers["place"]
    see = see / np.maximum(np.linalg.norm(see, axis=-1, keepdims=True), 1e-9)
    half = way + see
    half = half / np.maximum(np.linalg.norm(half, axis=-1, keepdims=True), 1e-9)
    n_l = np.clip((buffers["normal"] * way).sum(-1), 0.0, 1.0)
    n_v = np.clip(np.abs((buffers["normal"] * see).sum(-1)), 1e-4, 1.0)
    l_h = np.clip((way * half).sum(-1), 0.0, 1.0)
    ninety = 2.0 * l_h * l_h - 0.5
    burley = (1.0 + ninety * (1.0 - n_v) ** 5) * (1.0 + ninety * (1.0 - n_l) ** 5)
    fall = np.clip(1.0 - (far / reach) ** 4, 0.0, 1.0) ** 2 * far ** -decay
    return n_l * burley * fall * energy


def game_light(buffers, eye, feet=None, gate=True):
    """The linear colour of every pixel in the game's own light: the dim night, the gate's lamp, and the
    carried lantern when `feet` says where the warden stands."""
    colour, glows = buffers["colour"], buffers["colour"].max(-1) >= 2.0
    light = np.zeros(colour.shape) + AMBIENT
    if feet is not None:
        at = np.array(feet, dtype=np.float64) + [0.0, 0.0, LANTERN["up"]]
        light += _lamp(buffers, eye, at, LANTERN["range"], LANTERN["energy"], LANTERN["decay"])[..., None] * WARM
    if gate:
        light += _lamp(buffers, eye, GATE["at"], GATE["range"], GATE["energy"], GATE["decay"])[..., None] * WARM
    out = np.where(glows[..., None], colour - 2.0, colour * light)
    return np.where(buffers["hit"][..., None], out, SKY)


def hand_light(buffers, matrix=None):
    """The light on the warden's own hands, lantern and forearm: the flame in the lantern, low at the right of
    the view, and a floor under it, for they must be readable with every lantern dark. A stand-in: the
    game's own floor is not chosen yet."""
    flame = np.array([0.42, 0.60, -0.16, 1.0])
    flame = flame[:3] if matrix is None else (np.array(matrix) @ flame)[:3]
    colour, glows = buffers["colour"], buffers["colour"].max(-1) >= 2.0
    eye = np.zeros(3) if matrix is None else np.array(matrix)[:3, 3]
    light = 0.16 * (0.55 + 0.45 * np.clip(-(buffers["normal"] * _unit(buffers["place"] - eye)).sum(-1), 0.0, 1.0))[..., None] * np.ones(3)
    light = light + _lamp(buffers, eye, flame, 1.6, 0.30, 0.8)[..., None] * WARM
    return np.where(buffers["hit"][..., None], np.where(glows[..., None], colour - 2.0, colour * light), 0.0)


def _unit(ways):
    return ways / np.maximum(np.linalg.norm(ways, axis=-1, keepdims=True), 1e-9)


def _clay(buffers, eye, tint=None):
    """A bright, even light that shows the form."""
    n = buffers["normal"]
    key, fill = np.array([-0.75, -0.50, 0.45]), np.array([0.7, -0.4, 0.55])
    shade = 0.10 + 0.95 * np.clip(n @ (key / np.linalg.norm(key)), 0, 1) ** 1.3 + 0.28 * np.clip(n @ (fill / np.linalg.norm(fill)), 0, 1)
    colour = np.full(n.shape, 0.62) if tint is None else np.where(tint.max(-1, keepdims=True) >= 2.0, tint - 2.0, np.sqrt(np.clip(tint, 0, 1)) * 0.9)
    shade = np.where(_edges(buffers, eye), shade * 0.45, shade)
    return np.where(buffers["hit"][..., None], colour * shade[..., None], linear(0.30))


def _edges(buffers, eye):
    """1 where an outline or a sharp fold is: a jump in distance or a turn of the surface."""
    depth = np.where(buffers["hit"], np.linalg.norm(buffers["place"] - eye, axis=-1), 1e3)
    out = np.zeros(depth.shape, dtype=bool)
    for axis in (0, 1):
        step = np.abs(np.diff(depth, axis=axis)) > 0.04 * np.minimum(np.delete(depth, 0, axis), np.delete(depth, -1, axis))
        turn = (np.delete(buffers["normal"], 0, axis) * np.delete(buffers["normal"], -1, axis)).sum(-1) < 0.80
        both = np.delete(buffers["hit"], 0, axis) & np.delete(buffers["hit"], -1, axis)
        line = step | (turn & both)
        pad = [(0, 0), (0, 0)]
        pad[axis] = (0, 1)
        out |= np.pad(line, pad)
    return out


def _woodcut(buffers, eye, lit):
    """A rough white-line print of the lit picture, to judge whether a model reads as an engraving. It is
    NOT the game's shader (that is chosen in epic 7): lines follow the surface and swell with the light."""
    tone = display(lit.max(-1))
    place, normal = buffers["place"], np.abs(buffers["normal"])
    flat = normal.argmax(-1)
    along = np.where(flat == 2, place[..., 1], np.where(flat == 0, place[..., 2] + 0.35 * place[..., 1], place[..., 2] + 0.35 * place[..., 0]))
    far = np.maximum(np.linalg.norm(place - eye, axis=-1), 0.2)
    step = np.log2(np.maximum(far, 0.05) / 0.9)  # lines twice as far apart at twice the distance ...
    share = step - np.floor(step)                # ... where every other line thins out on the way there
    line = along / (0.010 * 2.0 ** np.floor(step))
    cut = np.clip(tone * 1.15, 0.0, 1.0)
    wide = cut / (2.0 - share)
    ink = (np.abs(line - 2.0 * np.round(line / 2.0)) < wide) | (np.abs(line - 1.0 - 2.0 * np.round((line - 1.0) / 2.0)) < wide * (1.0 - share))
    ink &= buffers["hit"]
    ink |= _edges(buffers, eye) & (tone > 0.10)
    ink |= (tone > 0.82) & buffers["hit"]
    paper = np.array([0.93, 0.89, 0.80])
    return linear(np.where(ink[..., None], paper, 0.02))


def _save(image, path):
    """Writes a linear (h, w, 3) picture as a .png."""
    PICTURES.mkdir(exist_ok=True)
    height, width = image.shape[:2]
    data = np.ones((height, width, 4), dtype=np.float32)
    data[..., :3] = display(image)
    made = bpy.data.images.new("sheet", width, height, alpha=False, float_buffer=False)
    made.colorspace_settings.name = "Non-Color"
    made.pixels.foreach_set(data[::-1].ravel())
    made.filepath_raw, made.file_format = str(path), "PNG"
    made.save()
    bpy.data.images.remove(made)


def _bounds(items):
    points = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for item in items:
        if item.type == "MESH":
            shape = item.evaluated_get(depsgraph)
            mesh = shape.to_mesh()
            flat = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", flat)
            points.append((np.array(shape.matrix_world) @ np.c_[flat.reshape(-1, 3), np.ones(len(flat) // 3)].T).T[:, :3])
            shape.to_mesh_clear()
    points = np.concatenate(points)
    return points.min(axis=0), points.max(axis=0)


def _draw(name):
    """Background only: pictures/<name>.png, <name>_game.png, and one strip for each animation."""
    entry = spec(name)
    PICTURES.mkdir(exist_ok=True)
    stage = Stage()
    model = _import(OUT / (name + ".glb"))
    if not any(o.type == "MESH" for o in model):
        print("pictures: none, there is no mesh in %s.glb" % name)
        return
    _play(model, None)
    low, high = _bounds(model)
    middle, size = (low + high) / 2.0, float(np.linalg.norm(high - low))
    width, height, tiles = 512, 384, []

    longest = int(np.argmax(high - low))
    slender = sorted(high - low)[2] > 3.0 * sorted(high - low)[1]

    def shot(way, close=False):
        way = np.array(way, dtype=np.float64)
        way /= np.linalg.norm(way)
        distance, at, box_low, box_high = size * 2.2, middle.copy(), low.copy(), high.copy()
        if close and slender:  # a long thing: only its end nearest the eye, as long as it is wide three times
            reach = 3.0 * sorted(high - low)[1]
            if way[longest] > 0:
                box_low[longest] = high[longest] - reach
            else:
                box_high[longest] = low[longest] + reach
            at = (box_low + box_high) / 2.0
        side = np.cross(way, [0.0, 0.0, 1.0])
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-6 else np.array([1.0, 0.0, 0.0])
        up = np.cross(side, way)
        corners = np.array([[x, y, z] for x in (box_low[0], box_high[0]) for y in (box_low[1], box_high[1]) for z in (box_low[2], box_high[2])]) - at
        wide, tall = np.ptp(corners @ side), np.ptp(corners @ up)
        stage.look(at + way * distance, at, flat_width=max(tall, wide * height / width) * 1.1)

    for way in ([0, -1, 0], [1, 0, 0], [0, 0, 1]):  # from the town's side, from the right, from above
        shot(way)
        passes = stage.buffers(width, height)
        tiles.append(_smaller(_clay(passes, stage.eye), 2))
    for way in ([-0.7, -1.0, 0.65], [0.8, -0.9, -0.35]):  # from above and from below, in its own colours
        shot(way, close=True)
        passes = stage.buffers(width, height)
        tiles.append(_smaller(_clay(passes, stage.eye, passes["colour"]), 2))
    shot([-0.7, -1.0, 0.65], close=True)
    wires = stage.buffers(width, height, kinds=("wire",))
    tiles.append(_smaller(np.where(wires["hit"][..., None], wires["wire"], linear(0.30)), 2))
    shot([0, -1, 0])
    shape = stage.buffers(width, height, kinds=("normal",))["hit"][..., None]
    tiles.append(_smaller(np.where(shape, np.zeros(3), linear(0.62)), 2))

    camera = entry.get("space") == "camera"
    if "pose" in entry.get("game", {}):  # [clip, second]: how it stands in the game picture
        _play(model, entry["game"]["pose"][0])
        stage.scene.frame_set(int(round(entry["game"]["pose"][1] * FPS)))
    model += _held(stage, entry, model)[1]
    game = _in_the_game(stage, entry, model)
    if game is None:  # nowhere to stand yet: the model alone by lantern light, 2 m away
        stage.look((middle[0] - 0.4, middle[1] - 2.0, max(middle[2] + 0.4, EYE_UP)), tuple(middle))
        game = stage, (middle[0] - 0.4, middle[1] - 2.0, 0.0)
    drawn = [o for o in stage.scene.objects if o.type == "MESH" and not o.hide_render]
    mine = [o for o in drawn if o in model]
    if camera:
        for item in mine:
            item.hide_render = True
    passes = stage.buffers(1280, 720)
    lit = game_light(passes, stage.eye, game[1])
    if camera:  # the hands are drawn over the world, as the game does it
        for item in drawn:
            item.hide_render = item not in mine
        over = stage.buffers(1280, 720)
        lit = np.where(over["hit"][..., None], hand_light(over, stage.camera.matrix_world @ _TO_CAMERA), lit)
        passes = {key: np.where(over["hit"] if key == "hit" else over["hit"][..., None], over[key], passes[key]) for key in passes}
    _save(_marks(_smaller(lit, 2)) if camera else _smaller(lit, 2), PICTURES / (name + "_game.png"))
    cut = _woodcut(passes, stage.eye, lit)
    _save(_smaller(cut, 2), PICTURES / (name + "_woodcut.png"))
    for picture in (lit, cut):
        tile = _smaller(picture, 5)
        frame = np.zeros((height, width, 3))
        top = (height - tile.shape[0]) // 2
        frame[top:top + tile.shape[0]] = tile[:, :width]
        tiles.append(frame)
    _save(np.concatenate([np.concatenate(tiles[i:i + 3], axis=1) for i in (0, 3, 6)]), PICTURES / (name + ".png"))
    written = [name + ".png", name + "_game.png", name + "_woodcut.png"]
    if entry.get("animations"):
        written += _strips(name, entry)
    print("pictures: " + ", ".join(str(PICTURES / f) for f in written))


def _marks(image):
    """Thin lines round the band the ally's caption sits in: hands, forearm and lantern keep out of it."""
    height, width = image.shape[:2]
    x0, x1, y0, y1 = int(width * 0.2), int(width * 0.8), int(height * 589 / 720), int(height * 648 / 720)
    out = image.copy()
    for part in (np.s_[y0, x0:x1], np.s_[y1, x0:x1], np.s_[y0:y1, x0], np.s_[y0:y1, x1]):
        out[part] = linear([0.35, 0.45, 0.6])
    return out


def _in_the_game(stage, entry, model):
    """Puts the model where the game puts it, on the gray-box bridge, and stands where the warden does.
    entry["game"]: {"eye": [x, y] of the feet, "at": [x, y, z] looked at, "places": [[x, y, z, turn], ...],
    "hide": [names of the gray boxes it takes the place of; a * at the end matches the rest], "lantern": true}."""
    from mathutils import Matrix
    view = entry.get("game")
    if view is None:
        return None
    if entry.get("space") == "camera":
        view = {"eye": [0.0, 15.0], "at": [0.0, 17.0, 0.95], **view}
    reference = _import(REFERENCE / "graybox_bridge.glb")
    for item in reference:
        for hidden in view.get("hide", []):
            if item.name == hidden or (hidden.endswith("*") and item.name.startswith(hidden[:-1])):
                item.hide_render = True
    feet = np.array([view["eye"][0], view["eye"][1], 0.0])
    eye = feet + [0.0, 0.0, EYE_UP]
    stage.look(tuple(eye), tuple(view["at"]))
    bpy.context.view_layer.update()
    roots = [o for o in model if o.parent is None]
    if entry.get("space") == "camera":
        # The file's own axes are the bridge's (y ahead, z up) with the eye at the origin.
        turn = stage.camera.matrix_world @ _TO_CAMERA
        for item in roots:
            item.matrix_world = turn @ item.matrix_world
    else:
        places = view.get("places", [[0.0, 0.0, 0.0, 0.0]])
        rest = {o: o.matrix_world.copy() for o in model}
        for index, (x, y, z, turn) in enumerate(places):
            move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
            for item in (roots if index == 0 else [o for o in model if o.type == "MESH"]):
                if index == 0:
                    item.matrix_world = move @ rest[item]
                else:
                    twin = item.copy()
                    twin.parent = None
                    stage.scene.collection.objects.link(twin)
                    twin.matrix_world = move @ rest[item]
    return stage, tuple(feet) if view.get("lantern", True) else None


def _held(stage, entry, model):
    """Imports what entry["holds"] puts into the grips ({bone: asset}, if that asset is exported already) and
    returns a function that moves it along with the bones."""
    rig = next((o for o in model if o.type == "ARMATURE"), None)
    tools = []
    for bone, asset in entry.get("holds", {}).items():
        file = OUT / (asset + ".glb")
        if rig is None or bone not in rig.pose.bones or not file.exists():
            print("pictures: nothing in %s (%s)" % (bone, "no such bone" if file.exists() else "out/%s.glb is not made yet" % asset))
            continue
        roots = [o for o in _import(file) if o.parent is None]
        tools.append((bone, [(o, o.matrix_world.copy()) for o in roots]))

    def follow():
        bpy.context.view_layer.update()
        for bone, roots in tools:
            now, rest = rig.pose.bones[bone].matrix, rig.data.bones[bone].matrix_local
            for item, own in roots:
                item.matrix_world = rig.matrix_world @ now @ rest.inverted() @ _Matrix.Translation(rest.translation) @ own
        bpy.context.view_layer.update()

    follow()
    return follow, [o for _b, roots in tools for r, _m in roots for o in (r, *r.children_recursive)]


def _play(model, clip):
    """Lets only the animation `clip` move the imported model (None: none, the rest pose)."""
    for item in model:
        if item.animation_data is None:
            continue
        for track in item.animation_data.nla_tracks:
            track.mute = track.name != clip
        item.animation_data.action = None
        if clip is None and item.type == "ARMATURE":
            for bone in item.pose.bones:
                bone.matrix_basis = _Matrix.Identity(4)


def _strips(name, entry):
    """One strip of eight moments for each animation, first to last, from entry["strip_from"]. First-person
    things: as the warden sees them, with the caption's band. The boxes of an animation's "with" are blue."""
    written, camera = [], entry.get("space") == "camera"
    for clip, about in entry["animations"].items():
        stage = Stage()
        model = _import(OUT / (name + ".glb"))
        _play(model, clip)
        follow, held = _held(stage, entry, model)
        boxes = [_box("with", low, high) for low, high in about.get("with", [])]
        tilt = np.array(_Matrix.Rotation(math.radians(-about.get("look", 0.0)), 3, "X"))  # first person: a view that looks down
        for box in boxes:
            stage.scene.collection.objects.link(box)
            box.matrix_world = _Matrix(tilt.tolist()).to_4x4()
        bpy.context.view_layer.update()
        frames = [int(round(f)) for f in np.linspace(0, about["seconds"] * FPS, 8)]
        lows, highs = [], []
        for frame in frames:
            stage.scene.frame_set(frame)
            follow()
            low, high = _bounds(model + boxes + held)
            lows.append(low)
            highs.append(high)
        low, high = np.min(lows, axis=0), np.max(highs, axis=0)
        middle, size = (low + high) / 2.0, float(np.linalg.norm(high - low))
        way = np.array(entry.get("strip_from", [-0.8, -1.0, 0.25]), dtype=np.float64)
        way /= np.linalg.norm(way)
        tiles = []
        for frame in frames:
            stage.scene.frame_set(frame)
            follow()
            if camera:
                stage.look((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
            else:
                stage.look(tuple(middle + way * size * 2.0), tuple(middle), flat_width=size * 1.02)
            passes = stage.buffers(*((448, 252) if camera else (400, 400)), kinds=("normal", "place"))
            image = _clay(passes, stage.eye)
            for box in about.get("with", []):
                level = passes["place"] @ tilt  # back into the world the box is given in
                inside = ((level > np.array(box[0]) - 2e-3) & (level < np.array(box[1]) + 2e-3)).all(-1) & passes["hit"]
                image = np.where(inside[..., None], image * np.array([0.35, 0.55, 1.0]), image)
            image = _smaller(image, 2)
            tiles.append(_marks(image) if camera else image)
        file = "%s__%s.png" % (name, clip)
        _save(np.concatenate([np.concatenate(tiles[:4], axis=1), np.concatenate(tiles[4:], axis=1)]), PICTURES / file)
        written.append(file)
    return written


FONT = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01111 10000 10000 10000 10000 10000 01111",
        "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000"}


def _compare(names, file):
    """Background only: the sheets of up to six variants side by side, lettered A, B, C ..., for Sonlm to pick from."""
    columns = []
    for index, name in enumerate(names):
        pictures_of = []
        for suffix in ("", "_game"):
            image = bpy.data.images.load(str(PICTURES / (name + suffix + ".png")), check_existing=False)
            image.colorspace_settings.name = "Non-Color"
            wide, tall = image.size
            pixels = np.empty(wide * tall * 4, dtype=np.float32)
            image.pixels.foreach_get(pixels)
            pictures_of.append(linear(pixels.reshape(tall, wide, 4)[::-1, :, :3]))
        sheet, game = pictures_of
        tiles = [sheet[:384, :512], sheet[384:768, :512], sheet[768:, :512], game[::2, 64:-64:2][:360, :512]]  # its front, from above in its own colours, its outline, the game
        tiles[3] = np.pad(tiles[3], ((12, 384 - 12 - tiles[3].shape[0]), (0, 512 - tiles[3].shape[1]), (0, 0)))
        column = np.concatenate(tiles)
        for row, bits in enumerate(FONT["ABCDEF"[index]].split()):
            for col, bit in enumerate(bits):
                if bit == "1":
                    column[14 + row * 7:21 + row * 7, 14 + col * 7:21 + col * 7] = linear([1.0, 0.82, 0.45])
        column[:, -2:] = 0.0
        columns.append(column)
    _save(np.concatenate(columns, axis=1), PICTURES / file)
    print("pictures: %s (%s)" % (PICTURES / file, ", ".join("%s = %s" % (l, n) for l, n in zip("ABCDEF", names))))


def _background(words):
    """Runs this file in a Blender of its own and prints what matters of its answer."""
    done = subprocess.run([bpy.app.binary_path, "--background", "--factory-startup", "--python", str(pathlib.Path(__file__).resolve()), "--", *words],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    print("\n".join(l for l in done.stdout.splitlines() if l.startswith(("pictures:", "Error", "Traceback"))) or (done.stdout + done.stderr)[-2000:])


def compare(names, file="compare.png"):
    """One picture with variants side by side, lettered A, B, C ..., each from its finish()ed pictures."""
    _background(["compare", *names, file])


def pictures(name):
    """Draws the pictures of out/<name>.glb in a background Blender, so an open session is not touched."""
    if bpy.app.background and "--" in sys.argv:
        _draw(name)
        return
    _background(["pictures", name])


def finish(name):
    """Saves, exports, checks and draws. Returns whether the check passed; the pictures are yours to judge.
    pictures/<name>.png, nine views. Top: from the town's side, from the right, from above. Middle: from above
    and from below in its own colours (a long thing: its near end), its wires. Bottom: its outline, in the game
    by lantern light, and a rough woodcut print. <name>_game.png and <name>_woodcut.png are the last two, large."""
    export(name)
    passed = check(name)
    pictures(name)
    return passed


def _main(words):
    if not words:
        print(__doc__)
        return 0
    task, names = words[0], words[1:]
    if names == ["all"]:
        names = [n for n in sorted(p.stem for p in OUT.glob("*.glb")) if n in SPEC["assets"] or n[:-2] in SPEC["assets"]]
    if task == "list":
        for key, entry in SPEC["assets"].items():
            wanted = [key + "_" + letter for letter in entry["variants"]] if "variants" in entry else [key]
            drafts = [key + "_" + letter for letter in "abcdef" if "variants" not in entry and (OUT / (key + "_" + letter + ".glb")).exists()]
            print("%-16s %-12s %-22s %s%s" % (key, entry["package"], "done" if all((OUT / (n + ".glb")).exists() for n in wanted) else "to make: " + ", ".join(
                n for n in wanted if not (OUT / (n + ".glb")).exists()), "Sonlm picks " + entry["ask"] if "ask" in entry else "", "; drafts: " + ", ".join(drafts) if drafts else ""))
        return 0
    if task == "compare":
        files = [n for n in names if n.endswith(".png")]
        _compare([n for n in names if n not in files], files[0] if files else "compare.png")
        return 0
    good = True
    for name in names:
        if task == "check":
            good = check(name, quiet=len(names) > 1) and good
        elif task == "pictures":
            _draw(name)
        elif task in ("export", "finish"):
            bpy.ops.wm.open_mainfile(filepath=str(WORK / (name + ".blend")))
            good = (finish(name) if task == "finish" else bool(export(name))) and good
        else:
            raise SystemExit("kit.py knows: list, check, pictures, export, finish, compare")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(_main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]))
