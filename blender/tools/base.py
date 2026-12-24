"""Real things to start from: models of Poly Haven (all CC0), brought into this pack's order.

    python3 <folder>/tools/base.py get wooden_lantern_01:2k wooden_axe_03:2k        downloads them into work/bases/<id>/
    python3 <folder>/tools/base.py credits            lines for CREDITS.md: every model and photograph of Poly Haven that a script here uses

In a make script, inside Blender:
    parts = base.bring(collection, "wooden_lantern_01", scale=0.66)       # {"wooden_lantern_01_door": object, ...}

Every part comes with its place and size applied, its photographs as the material "scan_<material of the model>", and its
UVs in metres of the finished thing, like all others here. tools/dress.py finds the photographs again and gives the thing
the same finish as the rest: dirt in the corners, rubbed edges, ink lines that follow the grain in the photograph.
"""
import concurrent.futures
import json
import math
import pathlib
import re
import struct
import sys
import urllib.request
import zlib

HERE = pathlib.Path(__file__).resolve().parent.parent / "work" / "bases"


def get(word):
    """Downloads one model with its photographs. "<id>:<1k|2k|4k>" from Poly Haven; "mourner_1958_66" from the Cleveland Museum of Art
    (four mourners of about 1400 to 1445, scanned by the museum: 1940_128, 1940_129, 1958_66, 1958_67; and 1946_82, Saint Jerome of about 1495). Both give them away as CC0."""
    name, _colon, size = word.partition(":")
    head = {"User-Agent": "model-reference-fetcher/1.0"}
    take = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=180).read()
    folder = HERE / name
    if name == "xr_hand":                                       # the right hand of Godot XR Tools: by Miodrag Sejic, CC0; bones, but no material
        there = "https://raw.githubusercontent.com/GodotVR/godot-xr-tools/master/addons/godot-xr-tools/hands/"
        wanted = {"xr_hand.gltf": there + "model/Hand_Nails_R.gltf", "LICENSE.md": there + "License.md", "textures/colour.png": there + "textures/caucasian_realistic_baseColor.png",
                  "textures/normal.png": there + "textures/hands_normal.png", "textures/arm.png": there + "textures/hands_occlusionRoughnessMetallic.png"}
    elif name.startswith("mourner_"):
        number = name[8:].replace("_", ".")
        wanted = {name + ".glb": "https://3d.clevelandart.org/%s/mobile/%s.glb" % (number, number)}
    else:
        size = size or "2k"
        about = json.loads(take("https://api.polyhaven.com/files/" + name))["gltf"][size]["gltf"]
        wanted = {name + ".gltf": about["url"], **{k: v["url"] for k, v in about["include"].items()}}
    for inside, url in wanted.items():
        file = (folder / inside).resolve()
        if folder.resolve() not in file.parents:
            raise ValueError("a file that wants to lie outside its folder: " + inside)
        if not file.exists() or inside.endswith(".gltf"):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(take(url))
    index(folder)
    return "%-28s %s  %5.1f MB" % (name, size or "", sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) / 1e6)


def credits():
    """Who made what is used here: every name of Poly Haven's that stands in quotes in a script of make/ or in tools/photo.py."""
    root = HERE.parent.parent
    scripts = {f.name: f.read_text() for f in [*sorted(root.glob("make/*.py")), root / "tools" / "photo.py"]}
    lines = []
    for kind in ("models", "textures"):
        asked = urllib.request.Request("https://api.polyhaven.com/assets?type=" + kind, headers={"User-Agent": "model-reference-fetcher/1.0"})
        for name, about in sorted(json.loads(urllib.request.urlopen(asked, timeout=120).read()).items()):
            here = [script for script, words in scripts.items() if re.search(r"[\"'](scan_)?%s([\"':#]|__)" % re.escape(name), words)]
            if here:
                lines.append("| %s | %s | %s | CC0 1.0 | https://polyhaven.com/a/%s |" % (", ".join("`%s`" % h for h in here), about["name"], ", ".join(about["authors"]), name))
    return "\n".join(lines)


def plain(name):
    """The name of a material without what our file names cannot carry: "1958.66 Mats" is "1958_66_Mats"."""
    return re.sub(r"[^A-Za-z0-9]+", "_", re.sub(r"\.\d{3}$", "", name)).strip("_")


def index(folder):
    """Notes which photograph belongs to which material, in photographs.json. Pictures inside a .glb are written out first."""
    file = next(f for f in (folder / (folder.name + ".gltf"), folder / (folder.name + ".glb")) if f.exists())
    if folder.name == "xr_hand":
        (folder / "photographs.json").write_text(json.dumps({"xr_hand": {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}, indent=1))
        return
    if file.suffix == ".gltf":
        about = json.loads(file.read_text())
        places = [i["uri"] for i in about.get("images", [])]
    else:
        data = file.read_bytes()
        long = struct.unpack("<I", data[12:16])[0]
        about, rest = json.loads(data[20:20 + long]), data[20 + long + 8:]
        places = []
        (folder / "textures").mkdir(exist_ok=True)
        for k, image in enumerate(about.get("images", [])):
            view = about["bufferViews"][image["bufferView"]]
            place = "textures/%d%s" % (k, ".png" if "png" in image.get("mimeType", "") else ".jpg")
            (folder / place).write_bytes(rest[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]])
            places.append(place)
    found = {}
    for material in about.get("materials", []):
        skin = material.get("pbrMetallicRoughness", {})
        uses = {"colour": skin.get("baseColorTexture"), "arm": skin.get("metallicRoughnessTexture"), "normal": material.get("normalTexture")}
        found[plain(material["name"])] = {k: places[about["textures"][v["index"]]["source"]] for k, v in uses.items() if v}
    (folder / "photographs.json").write_text(json.dumps(found, indent=1))


def photographs(scan):
    """{"colour": file, "normal": file, "arm": file (shade, roughness, metal)} of the material `scan` ("wooden_lantern_01") of any base that is here.
    What stands after "__" only tells two uses of the same photographs apart ("wooden_lantern_01__tin")."""
    for note in sorted(HERE.glob("*/photographs.json")):
        found = json.loads(note.read_text())
        if scan.split("__")[0] in found:
            return {k: note.parent / v for k, v in found[scan.split("__")[0]].items()}
    raise KeyError("no base here with the material %r: python3 tools/base.py get <id>" % scan)


def known(scan):
    """The name of the material for these photographs. Each has a colour of its own in the files: the painter tells them apart by it."""
    import kit
    name = "scan_" + scan
    if name not in kit.SPEC["materials"]:
        mark = zlib.crc32(name.encode())
        kit.SPEC["materials"][name] = {"color": "#%02x%02x%02x" % (70 + mark % 90, 60 + mark // 97 % 80, 50 + mark // 9001 % 70), "roughness": 0.8, "scan": scan}
    return name


def line(x, xs, ys):
    """A bent line through these points, for a form: like numpy's interp, but beyond its ends it runs on instead of standing still."""
    import numpy as np
    low, high = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return np.interp(x, xs, ys) + np.minimum(x - xs[0], 0.0) * low + np.maximum(x - xs[-1], 0.0) * high


def bring(collection, name, scale=1.0, swap=None, form=None, triangles=None):
    """The parts of a downloaded model in `collection`: {its name: object}. `scale`: how large in the end; `form`: a function that
    bends it, (n, 3) places in, the same out; `swap`: {material of the model: one of ours}. Corners that lie on one spot become
    one, so that split() can tell its pieces; the maker's own shading waits in "keep" until settle() puts it back. `triangles`: a
    scan has far too many; so many are left of the whole model."""
    import bmesh
    import bpy
    import kit
    import numpy as np
    from mathutils import Matrix
    before = set(bpy.data.objects)
    file = next(f for f in (HERE / name / (name + ".gltf"), HERE / name / (name + ".glb")) if f.exists())
    bpy.ops.import_scene.gltf(filepath=str(file))
    new = [o for o in bpy.data.objects if o not in before]
    parts, area, flat = {}, {}, {}
    if triangles:
        whole = sum(len(p.vertices) - 2 for o in new if o.type == "MESH" for p in o.data.polygons)
        for item in [o for o in new if o.type == "MESH" and whole > triangles]:
            fewer = item.modifiers.new("fewer", "DECIMATE")
            fewer.ratio = triangles / whole
            fresh = bpy.data.meshes.new_from_object(item.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
            item.modifiers.clear()
            item.data = fresh
    for item in [o for o in new if o.type == "MESH"]:
        mesh, world = item.data, np.array(item.matrix_world)
        normals = np.empty(len(mesh.loops) * 3, dtype=np.float32)
        mesh.corner_normals.foreach_get("vector", normals)
        spots = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", spots)
        spots, normals = spots.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3], normals.reshape(-1, 3) @ np.linalg.inv(world[:3, :3])
        placed = form(spots.copy()) if form else spots
        if form:                                                # normals turn the other way than the form is stretched
            of = np.empty(len(mesh.loops), dtype=np.int32)
            mesh.loops.foreach_get("vertex_index", of)
            tiny, at = 1e-3, spots[of]
            steep = np.stack([(form(at + tiny * np.eye(3, dtype=np.float32)[k]) - form(at.copy())) / tiny for k in range(3)], 2)      # (n, 3, 3): d place / d spot
            normals = np.einsum("nji,nj->ni", np.linalg.inv(steep), normals)
        placed = placed * scale
        normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
        keep = mesh.attributes.new("keep", "FLOAT_VECTOR", "CORNER")
        keep.data.foreach_set("vector", normals.astype(np.float32).ravel())
        if "custom_normal" in mesh.attributes:
            mesh.attributes.remove(mesh.attributes["custom_normal"])
        mesh.vertices.foreach_set("co", placed.astype(np.float32).ravel())
        shape = bmesh.new()
        shape.from_mesh(mesh)
        bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=2e-5)
        made = bpy.data.meshes.new(item.name)
        shape.to_mesh(made)
        shape.free()
        for material_ in mesh.materials:
            old = plain(material_.name)
            made.materials.append(kit.material((swap or {}).get(old) or known(old)))
        made.uv_layers[0].name = "UVMap"
        fresh = bpy.data.objects.new(item.name, made)
        collection.objects.link(fresh)
        parts[item.name] = fresh
        made.calc_loop_triangles()
        uv = np.empty(len(made.loops) * 2, dtype=np.float32)
        made.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        for t in made.loop_triangles:
            a, b, c = (uv[k] for k in t.loops)
            own = made.materials[t.material_index].name
            area[own] = area.get(own, 0.0) + t.area
            flat[own] = flat.get(own, 0.0) + abs(float((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))) / 2.0
    for own in area:
        if own.startswith("scan_"):
            bpy.data.materials[own]["metres"] = math.sqrt(area[own] / max(flat[own], 1e-12))
            print("base: %s: its photograph covers %.3f m of the finished thing" % (own, bpy.data.materials[own]["metres"]))
    for item in parts.values():
        mesh, layer = item.data, item.data.uv_layers[0]
        for face in mesh.polygons:
            wide = mesh.materials[face.material_index].get("metres", 1.0)
            for loop in face.loop_indices:
                layer.data[loop].uv = layer.data[loop].uv * wide
    for item in new:
        bpy.data.objects.remove(item)
    return parts


def split(item, wanted, name):
    """Takes the loose pieces of `item` that wanted(low corner, high corner, material's name) says yes to out of it, as the object `name`."""
    import bmesh
    import bpy
    import numpy as np
    shape = bmesh.new()
    shape.from_mesh(item.data)
    shape.faces.ensure_lookup_table()
    seen, chosen = set(), []
    for face in shape.faces:
        if face.index in seen:
            continue
        piece, open_ = [], [face]
        seen.add(face.index)
        while open_:
            f = open_.pop()
            piece.append(f)
            for edge in f.edges:
                for other in edge.link_faces:
                    if other.index not in seen and other.material_index == f.material_index:
                        seen.add(other.index)
                        open_.append(other)
        spots = np.array([v.co for f in piece for v in f.verts])
        if wanted(spots.min(0), spots.max(0), item.data.materials[piece[0].material_index].name.split(".")[0]):
            chosen += [f.index for f in piece]
    taken = shape.copy()
    for one, gone in ((shape, set(chosen)), (taken, set(range(len(shape.faces))) - set(chosen))):
        one.faces.ensure_lookup_table()
        bmesh.ops.delete(one, geom=[one.faces[k] for k in gone], context="FACES")
    made = bpy.data.meshes.new(name)
    taken.to_mesh(made)
    shape.to_mesh(item.data)
    taken.free()
    shape.free()
    for material in item.data.materials:
        made.materials.append(material)
    fresh = bpy.data.objects.new(name, made)
    item.users_collection[0].objects.link(fresh)
    return fresh


def split_seen(item, areas, name):
    """Takes the faces out of `item` that lie in these areas of its photograph, [(u from, v from, u to, v to), ...], as the object `name`."""
    import bmesh
    import bpy
    fresh = bpy.data.objects.new(name, item.data.copy())
    item.users_collection[0].objects.link(fresh)
    for one, keep in ((item, False), (fresh, True)):
        shape = bmesh.new()
        shape.from_mesh(one.data)
        layer = shape.loops.layers.uv[0]
        gone = []
        for face in shape.faces:
            wide = one.data.materials[face.material_index].get("metres", 1.0)
            u, v = (sum(loop[layer].uv[k] for loop in face.loops) / len(face.loops) / wide for k in (0, 1))
            if any(a <= u <= c and b <= v <= d for a, b, c, d in areas) != keep:
                gone.append(face)
        bmesh.ops.delete(shape, geom=gone, context="FACES")
        shape.to_mesh(one.data)
        shape.free()
    return fresh


def drop(item, wanted):
    """Throws away the loose pieces of `item` that wanted(low, high, material) says yes to."""
    import bpy
    bpy.data.objects.remove(split(item, wanted, "_gone"))


def settle(item):
    """Puts the maker's own shading back, after the last change of the form. What is not from a base keeps its creases."""
    import numpy as np
    mesh = item.data
    keep = mesh.attributes.get("keep")
    if keep is None:
        return
    normals = np.empty(len(mesh.loops) * 3, dtype=np.float32)
    keep.data.foreach_get("vector", normals)
    mesh.attributes.remove(keep)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.normals_split_custom_set(normals.reshape(-1, 3).tolist())      # (0, 0, 0): as its creases say


def use(name, metres):
    """The material for a second use of photographs that are already here: use("wooden_lantern_01__tin", 0.95)."""
    import kit
    made = kit.material(known(name))
    made["metres"] = float(metres)
    return made


if __name__ == "__main__" and sys.argv[1:2] == ["get"]:
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for line in pool.map(get, sys.argv[2:]):
            print(line, flush=True)
if __name__ == "__main__" and sys.argv[1:] == ["credits"]:
    print(credits())
