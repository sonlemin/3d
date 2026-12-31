"""Puts the surface on the model itself: what tools/surface.py paints is written into textures inside the .glb.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/dress.py -- hammer_b plank_a

Reads out/<name>.glb and writes work/scanned/<name>.glb: the same parts and names, one material "<name>" with three
textures (colour with the dirt in it, normal, roughness and metal) in place of the shared ones. What glows, burns or is
clear keeps its own material. The first UV set is the textures' own; the second is the old one, in metres along the grain.
"hammer_b:2" gives hammer_b_2, the same model with other grain in it (any whole number). What is covered with
photographs of its own ("scan_..."), as planks, beams and ropes are, stays the same.

What is too big for textures of its own (WIDE) keeps the shared materials, which tools/sheet.py paints as sheets that
repeat; it gets a "shade" for each corner instead: 1 in the open, 0 deep in a corner.

Beside it lies <name>_lines.exr, half as fine, for ink lines that are drawn live (tools/ink.py): red counts the lines (one
runs wherever it is a whole number), green says how many metres lie between two of them (below 0: count the slant of the
surface any way, not only across the grain), blue how strong they are.
"""
import concurrent.futures
import math
import os
import pathlib
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "make"))
import bpy
import kit
import look_finish
import numpy as np
import photo
import surface

OWN = {"flame", "seam_glow", "window_lit", "glass", "oil"}                                  # these keep their material
DENSE = {"hammer": 3000, "lantern": 2200, "hook": 3000, "plank": 819, "grappler": 700, "diver": 700, "hatchling": 900,
         "rail_rope": 780, "gap_rope": 780, "side_beam": 780, "name_timber": 700, "warden_hand": 2600, "branch": 600, "landing": 512, "gate": 265,
         "lantern_pole": 600, "trap_ready": 400, "trap_spent": 400, "sweep_ready": 400, "sweep_spent": 400, "pole": 600,
         "swing_beam": 400,
         "trapdoor": 384, "practice_pin": 840,
         "ribs": 600, "beam_stub": 780, "section_break": 400,
         "arms": 2600, "oil_flask": 1200, "wedge": 1200, "ally": 700, "bell": 700,
         "landing_things": 2000, "yard_things": 1700}      # texels to a metre
THIN = {"hammer", "lantern", "hook"}
WIDE = {"cliff_town": 3.0, "cliff_far": 3.0, "ridge": 40.0, "old_bridge": 1.5, "far_pier": 0.8, "far_crest": 0.8, "town_pier": 0.8, "town": 0.35, "town_yard": 0.4, "nest_crack": 0.8, "nest_slab": 0.6}  # metres that the shade looks out
PAD = 5
PART = 250000                # texels painted in one go


def charts(items, flat=False):
    """Pieces of the surface that lie flat and in one: [(item, faces, low corner, size, 1 or -1)], in metres. `flat`: all of them do already."""
    found = []
    for item in items:
        mesh = item.data
        uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
        mesh.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        root = list(range(len(mesh.polygons)))

        def top(k):
            while root[k] != k:
                root[k] = root[root[k]]
                k = root[k]
            return k
        rope = [flat or m is not None and (m.name.split(".")[0] == "rope" or m.name.startswith("scan_")) for m in mesh.materials]     # these lie flat already
        facing, first = [], {}
        for face in mesh.polygons:
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            facing.append((axis, face.normal[axis] > 0))
        for face in mesh.polygons:
            loops = list(face.loop_indices)
            for a, b in zip(loops, loops[1:] + loops[:1]):
                va, vb = mesh.loops[a].vertex_index, mesh.loops[b].vertex_index
                ends = (uv[a], uv[b]) if va < vb else (uv[b], uv[a])
                for other, far in first.setdefault((min(va, vb), max(va, vb)), []):
                    same = facing[other] == facing[face.index] or (rope[face.material_index] and rope[mesh.polygons[other].material_index])
                    if same and max(np.abs(ends[0] - far[0]).max(), np.abs(ends[1] - far[1]).max()) < 1e-5:
                        root[top(other)] = top(face.index)
                first[(min(va, vb), max(va, vb))].append((face.index, ends))
        groups = {}
        for face in mesh.polygons:
            if mesh.materials[face.material_index].name.split(".")[0] not in OWN:
                groups.setdefault(top(face.index), []).append(face)
        for faces in groups.values():
            spots = np.concatenate([uv[list(f.loop_indices)] for f in faces])
            area = sum(float(np.cross(uv[f.loop_indices[1]] - uv[f.loop_indices[0]], uv[f.loop_indices[2]] - uv[f.loop_indices[0]])) for f in faces)
            low = spots.min(0)
            found.append((item, faces, low, spots.max(0) - low, 1.0 if area >= 0 else -1.0))
    return found


def pack(found, dense):
    """Lays the pieces on shelves: (width, height, the lower left texel of each)."""
    sizes = [np.ceil(size * dense).astype(int) + 1 + 2 * PAD for _i, _f, _l, size, _s in found]
    total = sum(int(a[0]) * int(a[1]) for a in sizes)
    width = max(2 ** math.ceil(math.log2(max(a[0] for a in sizes))), 2 ** math.ceil(math.log2(math.sqrt(total))))
    places, x, y, shelf = [None] * len(found), 0, 0, 0
    for k in sorted(range(len(found)), key=lambda k: -sizes[k][1]):
        if x + sizes[k][0] > width:
            x, y, shelf = 0, y + shelf, 0
        places[k] = (x, y)
        x, shelf = x + int(sizes[k][0]), max(shelf, int(sizes[k][1]))
    height = 2 ** math.ceil(math.log2(y + shelf))
    print("%d pieces, %d x %d texels, %.0f %% of them used" % (len(found), width, height, 100.0 * total / (width * height)))
    return width, height, places


def bake(items, kind, width, height):
    """One pass, written into the layout "bake" instead of a picture of the scene."""
    image = bpy.data.images.new("pass_" + kind, width, height, alpha=True, float_buffer=True, is_data=True)
    image.generated_color = (0, 0, 0, 0)
    before, made = {}, {}
    for item in items:
        before[item.name] = [slot.material for slot in item.material_slots]
        for slot in item.material_slots:
            key = slot.material.name if kind == "colour" else kind
            if key not in made:
                made[key] = kit._pass_material(kind, slot.material)
                node = made[key].node_tree.nodes.new("ShaderNodeTexImage")
                node.image = image
                made[key].node_tree.nodes.active = node
            slot.material = made[key]
    bpy.ops.object.select_all(action="DESELECT")
    for item in items:
        item.select_set(True)
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
    for item in items:
        for slot, material in zip(item.material_slots, before[item.name]):
            slot.material = material
    out = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(out)
    bpy.data.images.remove(image)
    return out.reshape(height, width, 4)


def spread(image, there, times):
    """Lets the colours run over the edges of their pieces, so that small and far pictures show no seams."""
    image, there = image.copy(), there.copy()
    for _k in range(times):
        for axis, way in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near, has = np.roll(image, way, axis), np.roll(there, way, axis)
            fill = has & ~there
            image[fill] = near[fill]
            there = there | fill
    image[~there] = image[there].mean(0)
    return image


def picture(name, values, colour):
    height, width = values.shape[:2]
    image = bpy.data.images.new(name, width, height, alpha=False, float_buffer=False, is_data=not colour)
    full = np.ones((height, width, 4), dtype=np.float32)
    full[..., :3] = np.clip(values, 0.0, 1.0)
    image.pixels.foreach_set(full.ravel())
    image.filepath_raw, image.file_format = str(kit.DRESSED / (name + ".png")), "PNG"
    image.save()
    image.pack()
    return image


def dress(word):
    source, _colon, other = word.partition(":")
    name = source + "_" * bool(other) + other
    kind = source.rsplit("_", 1)[0] if source[-2] == "_" else source
    dense = DENSE.get(kind, 1000) * float(os.environ.get("COARSE", 1.0))      # COARSE=0.3: a quick trial, a tenth of the memory
    stage = kit.Stage()
    stage.scene.render.fps = kit.FPS
    there = kit.OUT / (source + ".glb")
    model = kit._import(there if there.exists() else kit.WORK / (source + ".glb"))      # a stand-in that is no asset lies in work/
    rigs = [o for o in model if o.type == "ARMATURE"]
    for rig in rigs:                                             # painted as it was built, not in a step
        rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    items = [o for o in model if o.type == "MESH" and any(s.material.name.split(".")[0] not in OWN for s in o.material_slots)]
    for scan in {s.material for o in items for s in o.material_slots if s.material.name.startswith("scan_")}:       # pieces of base models (tools/base.py)
        photo.SCANS[scan.name.split(".")[0]] = float(scan["metres"])
        base_ = next(n for n in scan.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value
        kit.SPEC["materials"][scan.name.split(".")[0]] = {"color": "#%02x%02x%02x" % tuple(int(round(float(x) * 255)) for x in surface.display(np.array(base_[:3]))), "scan": True}
    for item in items:
        item.data = item.data.copy()
        item.color = (*(look_finish.NEAR_TOOL if kind in THIN else look_finish.NEAR), 0.0, 1.0)
        item.pass_index = 1 + zlib.crc32(name.encode()) % 4000      # each model its own grain
    carried = photo.folds(source)                                # a figure after a statue brings its folds (make/clay.py)
    surface.STATUE = carried is not None
    found = charts(items, carried is not None)
    width, height, places = pack(found, dense)
    sign = np.ones((height, width), dtype=np.float32)
    for item in items:
        item.data.uv_layers.new(name="bake")
        spread_out = item.data.uv_layers["bake"].data
        for loop in range(len(item.data.loops)):                # what keeps its own material: out of the way
            spread_out[loop].uv = (-1.0, -1.0)
    for (item, faces, low, size, way), (x, y) in zip(found, places):
        old, new = item.data.uv_layers[0].data, item.data.uv_layers["bake"].data
        for face in faces:
            for loop in face.loop_indices:
                spot = (np.array(old[loop].uv) - low) * dense + PAD + 0.5
                new[loop].uv = ((x + spot[0]) / width, (y + spot[1]) / height)
        wide = np.ceil(size * dense).astype(int) + 1 + 2 * PAD
        sign[y:y + wide[1], x:x + wide[0]] = way
    for item in items:
        layers = item.data.uv_layers
        layers[0].active_render = True
        layers.active = layers["bake"]
    stage.scene.render.engine, stage.scene.cycles.samples = "CYCLES", 1
    raw = {}
    for wanted in look_finish.KINDS:
        if wanted != "place":
            raw[wanted] = bake(items, wanted, width, height)[..., :3].copy()
    there = raw["normal"][..., :3].max(-1) > 0.05                # nothing baked here: black, and no direction is black
    passes = raw
    passes["normal"] = surface.unit(passes["normal"] * 2.0 - 1.0)
    passes["uv"], passes["local"], passes["tangent"] = (passes["uv"] - 0.5) * 20.0, (passes["local"] - 0.5) * 20.0, surface.unit(passes["tangent"] * 2.0 - 1.0)
    passes["place"] = passes["local"]
    passes["fine"] = np.full((height, width, 2), 1.0 / dense, dtype=np.float32)
    passes["grain"] = np.tile(np.float32([1.0, 0.0, 0.0]), (height, width, 1))
    for (item, faces, low, size, way), (x, y) in zip(found, places):
        name_ = item.data.materials[faces[0].material_index].name.split(".")[0]
        if name_ in photo.SCANS:
            wide = np.ceil(size * dense).astype(int) + 1 + 2 * PAD
            spot = np.s_[y:y + wide[1], x:x + wide[0]]
            passes["grain"][spot] = photo.grain(name_, passes["uv"][spot][..., 0], passes["uv"][spot][..., 1], there[spot], 1.0 / dense)
    passes["frame"] = passes["normal"]
    if carried is not None:
        passes["normal"] = passes["normal"].copy()
        photo.fold(carried, passes, there, 1.0 / dense)
    base, bumps, rough, lines = (np.zeros((height, width, 3), dtype=np.float32) for _k in range(4))
    names = {m.name.split(".")[0] for item in items for m in item.data.materials} - OWN
    left = there.copy()
    todo = []
    for wanted in sorted(names):
        colour = surface.tint(kit.SPEC["materials"][wanted]["color"])
        chosen = there & (np.abs(passes["colour"] - colour).max(-1) < 3e-3)
        left &= ~chosen
        spots = np.flatnonzero(chosen)
        todo += [(wanted, spots[k:k + PART]) for k in range(0, len(spots), PART)]
    flat = {k: v.reshape(-1, v.shape[-1]) for k, v in passes.items()}

    def paint(job):
        wanted, spots = job
        s = surface.Spot(flat, spots, np.array([0.0, 0.0, 1e3]), 1e-6)
        s.fine = np.full(len(s.u), 1.0 / dense, dtype=np.float32)
        made = surface.recipe(wanted, s, True)
        if carried is not None:
            made = photo.woven(wanted, s, made, flat["tone"][spots])
        n, t = flat["frame"][spots], flat["tangent"][spots]
        t = surface.unit(t - n * (t * n).sum(-1, keepdims=True))
        b = np.cross(n, t) * sign.ravel()[spots][:, None]
        bent = s.normal
        if "slope" in made:
            a, c = (np.clip(x, -1.2, 1.2) for x in made["slope"])
            bent = surface.unit(bent - t * a[:, None] - b * c[:, None])
        if "solid" in made:
            way = np.clip(made["solid"], -1.2, 1.2)
            bent = surface.unit(bent - (way - bent * (way * bent).sum(-1, keepdims=True)))
        shut = 0.25 + 0.75 * np.clip(s.open, 0, 1) ** 1.3
        base.reshape(-1, 3)[spots] = made["base"] * shut[:, None]
        bumps.reshape(-1, 3)[spots] = np.stack([(bent * t).sum(-1), (bent * b).sum(-1), (bent * n).sum(-1)], -1) * 0.5 + 0.5
        apart = made["size"] * 8.0 / made.get("apart", 8.0) * (1.0 if made["way"] == "v" else -1.0)
        lines.reshape(-1, 3)[spots] = np.stack([np.round(made["line"] * 256.0) / 256.0, np.full(len(s.u), apart), np.full(len(s.u), made.get("ink", 1.0))], -1)
        rough.reshape(-1, 3)[spots] = np.stack([np.ones(len(s.u)), np.clip(made["rough"], 0, 1), np.clip(0.55 * np.broadcast_to(made["metal"], len(s.u)) + made.get("void", 0.0), 0, 1)], -1)     # full metal would be black by one small lamp: so the hollow of a hood is made of it
    with concurrent.futures.ThreadPoolExecutor(3) as pool:        # small parts: a big texture would not fit into memory at once
        list(pool.map(paint, todo))
    print("texels without a recipe: %d of %d" % (left.sum(), there.sum()))
    there &= ~left
    kit.DRESSED.mkdir(parents=True, exist_ok=True)
    most = kit.SPEC["assets"].get(name, {}).get("palest")          # fresh wood in the lantern's light burns out to yellow: no colour lighter than this (0 to 1, linear)
    if most:
        light = np.maximum(base[..., :3] @ np.array((0.21, 0.72, 0.07)), 1e-5)
        base[..., :3] *= np.where(light > most * 0.6, (most * 0.6 + (light - most * 0.6) * 0.4) / light, 1.0)[..., None]
    images = [picture(name + "_colour", surface.display(spread(base, there, 6)), True),
              picture(name + "_normal", spread(bumps, there, 6), False), picture(name + "_rough", spread(rough, there, 6), False)]
    exact(name + "_lines", spread(lines, there, 8)[1::2, 1::2], stage.scene)
    material = bpy.data.materials.new(name)
    if material.node_tree is None:
        material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    skin = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    colour, normal, rough_ = (nodes.new("ShaderNodeTexImage") for _k in range(3))
    colour.image, normal.image, rough_.image = images
    bend, parts = nodes.new("ShaderNodeNormalMap"), nodes.new("ShaderNodeSeparateColor")
    links.new(colour.outputs["Color"], skin.inputs["Base Color"])
    links.new(normal.outputs["Color"], bend.inputs["Color"])
    links.new(bend.outputs["Normal"], skin.inputs["Normal"])
    links.new(rough_.outputs["Color"], parts.inputs[0])
    links.new(parts.outputs[1], skin.inputs["Roughness"])
    links.new(parts.outputs[2], skin.inputs["Metallic"])
    material.use_backface_culling = True
    for item in items:
        layers, count = item.data.uv_layers, len(item.data.loops)
        one, two = np.empty(count * 2, dtype=np.float32), np.empty(count * 2, dtype=np.float32)
        layers[0].data.foreach_get("uv", one)
        layers["bake"].data.foreach_get("uv", two)
        layers[0].data.foreach_set("uv", two)
        layers["bake"].data.foreach_set("uv", one)
        layers["bake"].name = "metres"
        for slot in item.material_slots:
            if slot.material.name.split(".")[0] not in OWN:
                slot.material = material
        layers.active = layers[0]
    for clear, alpha in (("glass", 0.14), ("oil", 0.88)):           # one looks through these, in Blender too
        for other in [m for m in bpy.data.materials if m.name.split(".")[0] == clear and m.node_tree is not None]:
            next(n for n in other.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = alpha
            other.surface_render_method = "BLENDED"
    bpy.ops.object.select_all(action="DESELECT")
    for item in model:
        item.select_set(True)
    for rig in rigs:
        rig.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    out = kit.DRESSED / (name + ".glb")
    moves = dict(export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1, export_anim_slide_to_zero=True,
                 export_skins=True, export_influence_nb=4, export_all_influences=False, export_def_bones=True, export_leaf_bone=False) if rigs else {}
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, **moves,
                              export_normals=True, export_tangents=False, export_materials="EXPORT", export_image_format="JPEG", export_image_quality=93, export_extras=True)
    print("dressed: %s, %.1f MB" % (out, out.stat().st_size / 1e6))


def wide(name):
    """How far the shade of a big model looks out; None for one that gets textures of its own. A draft (town_a) counts as its asset."""
    return WIDE.get(name) or WIDE.get(name[:-2] if name[-2:-1] == "_" else name)


def shade(name):
    """How open each corner of a big model lies, as a colour on its corners. The materials stay the shared ones."""
    stage = kit.Stage()
    there = kit.OUT / (name + ".glb")
    model = kit._import(there if there.exists() else kit.WORK / (name + ".glb"))
    items = [o for o in model if o.type == "MESH"]
    stage.scene.render.engine, stage.scene.cycles.samples = "CYCLES", 24
    for item in items:
        item.data = item.data.copy()
        item.color = (0.01, wide(name), 0.0, 1.0)
        item.pass_index = 1
        made = item.data.color_attributes.new("shade", "FLOAT_COLOR", "CORNER")
        item.data.color_attributes.active_color = made
        kept = [slot.material for slot in item.material_slots]
        mask = kit._pass_material("mask", None)
        for slot in item.material_slots:
            slot.material = mask
        bpy.ops.object.select_all(action="DESELECT")
        item.select_set(True)
        bpy.context.view_layer.objects.active = item
        bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS", margin=0, use_clear=True)
        got = np.empty(len(made.data) * 4, dtype=np.float32)
        made.data.foreach_get("color", got)
        got = got.reshape(-1, 4)
        got[:, 0], got[:, 2], got[:, 3] = got[:, 1], got[:, 1], 1.0
        made.data.foreach_set("color", got.ravel())
        for slot, material in zip(item.material_slots, kept):
            slot.material = material
        print("%s: shade %.2f on the whole, a tenth of it under %.2f" % (item.name, got[:, 1].mean(), np.quantile(got[:, 1], 0.1)))
    bpy.ops.object.select_all(action="DESELECT")
    for item in model:
        item.select_set(True)
    kit.DRESSED.mkdir(parents=True, exist_ok=True)
    out = kit.DRESSED / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_vertex_color="ACTIVE", export_extras=True)
    print("dressed: %s, %.1f MB" % (out, out.stat().st_size / 1e6))


def exact(name, values, scene):
    """Numbers that must stay what they are: 32 bits each, not a picture to look at."""
    height, width = values.shape[:2]
    image = bpy.data.images.new(name, width, height, alpha=False, float_buffer=True, is_data=True)
    full = np.ones((height, width, 4), dtype=np.float32)
    full[..., :3] = values
    image.pixels.foreach_set(full.ravel())
    kept = scene.render.image_settings
    kept.file_format, kept.color_mode, kept.color_depth, kept.exr_codec = "OPEN_EXR", "RGB", "32", "ZIP"
    image.save_render(str(kit.DRESSED / (name + ".exr")), scene=scene)
    bpy.data.images.remove(image)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        shade(word) if wide(word) else dress(word)
