"""surfaced.py: a big model with its surface on it, to be looked at outside the living scene (from six sides, in a viewer, in another program).

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/surfaced.py -- town far_pier+far_crest:0,-2,-0.5 ...

"+far_crest:0,-2,-0.5" puts a second model with the first one, moved by so many metres; the file is called after the first.

The big models (the piers, the cliffs, the town) share sheets of stone and wood that repeat: tools/ink.py lays them on while it draws, so their .glb in
work/scanned/ looks bare. This writes work/scanned/whole/<name>.glb with the sheets inside and the UVs in sheets instead of metres. The shade that dress.py
found goes along as the colour of the corners. Without the ink lines: those need ink.py.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import ink
import kit
import numpy as np
from mathutils import Matrix

WHOLE = kit.DRESSED / "whole"


def surface(kind):
    """A shared material as any program understands it."""
    name = "surface " + kind
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    made = bpy.data.materials.new(name)
    if made.node_tree is None:
        made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    skin = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    if kind in ink.SHEETS:
        seen = {}
        for key in ("colour", "normal", "rough"):
            image = bpy.data.images.load(str(kit.DRESSED / ("sheet_%s_%s.jpg" % (kind, key))), check_existing=True)
            if key != "colour":
                image.colorspace_settings.name = "Non-Color"
            seen[key] = nodes.new("ShaderNodeTexImage")
            seen[key].image = image
        bend, parts = nodes.new("ShaderNodeNormalMap"), nodes.new("ShaderNodeSeparateColor")
        links.new(seen["colour"].outputs["Color"], skin.inputs["Base Color"])
        links.new(seen["normal"].outputs["Color"], bend.inputs["Color"])
        links.new(bend.outputs["Normal"], skin.inputs["Normal"])
        links.new(seen["rough"].outputs["Color"], parts.inputs[0])
        links.new(parts.outputs[1], skin.inputs["Roughness"])
        links.new(parts.outputs[2], skin.inputs["Metallic"])
    else:
        about = kit.SPEC["materials"][kind]
        skin.inputs["Base Color"].default_value = (*kit.linear([int(about["color"][k:k + 2], 16) / 255.0 for k in (1, 3, 5)]), 1.0)
        skin.inputs["Roughness"].default_value, skin.inputs["Metallic"].default_value = about["roughness"], 0.4 if "iron" in kind else 0.0
        if kind in ink.GLOWS:
            skin.inputs["Emission Color"].default_value, skin.inputs["Emission Strength"].default_value = (*ink.GLOWS[kind][0], 1.0), 1.0
    return made


def whole(word):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    items, name = [], word.split("+")[0].split(":")[0]
    for part in word.split("+"):
        file, _colon, place = part.partition(":")
        came = [o for o in kit._import(kit.DRESSED / (file + ".glb")) if o.type == "MESH"]
        for item in came if place else ():
            item.matrix_world = Matrix.Translation([float(v) for v in place.split(",")]) @ item.matrix_world
        items += came
    for item in items:
        layers = item.data.uv_layers
        metres = layers[1] if len(layers) > 1 else layers[0] if len(layers) else None
        kinds = [slot.material.name.split(".")[0] for slot in item.material_slots]
        shared = [k in kit.SPEC["materials"] for k in kinds]                     # the rest has a texture of its own, in the first layer
        if metres is not None:
            spots, first = (np.empty(len(item.data.loops) * 2, dtype=np.float32) for _k in range(2))
            metres.data.foreach_get("uv", spots)
            layers[0].data.foreach_get("uv", first)
            spots, first = spots.reshape(-1, 2), first.reshape(-1, 2)
            own = np.empty(len(item.data.polygons), dtype=np.int32)
            item.data.polygons.foreach_get("material_index", own)
            many = np.empty(len(own), dtype=np.int32)
            item.data.polygons.foreach_get("loop_total", many)
            own = np.repeat(own, many)
            for k, kind in enumerate(kinds):
                if shared[k]:
                    first[own == k] = spots[own == k] / np.array(ink.SHEETS.get(kind, (1.0, 1.0))[:2], dtype=np.float32)
            layers[0].data.foreach_set("uv", first.ravel())
            while len(layers) > 1:
                layers.remove(layers[-1])
        for slot, kind, ours in zip(item.material_slots, kinds, shared):
            if ours:
                slot.material = surface(kind)
    bpy.ops.object.select_all(action="DESELECT")
    for item in items:
        item.select_set(True)
    WHOLE.mkdir(parents=True, exist_ok=True)
    out = WHOLE / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials="EXPORT", export_image_format="JPEG", export_image_quality=88, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
    print("surfaced: %s, %.1f MB" % (out, out.stat().st_size / 1e6))


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        whole(word)
