"""The look round for the surface: the same models, finished in different ways. This half takes from Blender what a
surface needs; make/paint_finish.py paints it with the recipes of tools/surface.py.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_finish.py -- deck
    ... -- tools      ... -- dead      side by side

For every pixel it keeps in work/_finish_<scene>.npz: colour, normal and place as the kit draws them, and besides these
uv (metres along and across the grain), local (the place in the model's own axes), tangent (which way the grain runs),
three masks: how near a convex edge is (wear), how closed in a point is (dirt), and a number for each object; and turns,
the way each of these objects is turned.
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
import kit
import look_span
import numpy as np
from mathutils import Matrix, Vector, geometry

KINDS = ("colour", "normal", "place", "uv", "local", "tangent", "mask")
NEAR = (0.009, 0.10)        # metres: how far the masks for wear and dirt look into and out of a model
NEAR_TOOL = (0.0022, 0.030)  # the same for thin things: farther than their sheets are thick, and all of it counts as edge
_plain = kit._pass_material


def _pass_material(kind, source=None):
    """The kit's passes, and the four more that a surface needs."""
    if kind not in ("uv", "local", "tangent", "mask"):
        return _plain(kind, source)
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
    if kind == "mask":
        both = nodes.new("ShaderNodeCombineColor")
        dirt, wear, item, turned = nodes.new("ShaderNodeAmbientOcclusion"), nodes.new("ShaderNodeAmbientOcclusion"), nodes.new("ShaderNodeObjectInfo"), nodes.new("ShaderNodeMath")
        dirt.samples, wear.samples, wear.inside = 24, 24, True
        dirt.only_local = wear.only_local = True      # only what can be baked into the model itself
        far = nodes.new("ShaderNodeSeparateColor")
        links.new(item.outputs["Color"], far.inputs[0])
        links.new(far.outputs[0], wear.inputs["Distance"])
        links.new(far.outputs[1], dirt.inputs["Distance"])
        turned.operation = "SUBTRACT"
        turned.inputs[0].default_value = 1.0
        links.new(wear.outputs["AO"], turned.inputs[1])
        links.new(turned.outputs[0], both.inputs[0])
        links.new(dirt.outputs["AO"], both.inputs[1])
        number = nodes.new("ShaderNodeMath")
        number.operation, number.inputs[1].default_value = "DIVIDE", 4096.0
        links.new(item.outputs["Object Index"], number.inputs[0])
        links.new(number.outputs[0], both.inputs[2])
        links.new(both.outputs[0], shine.inputs["Color"])
        return made
    scale = 0.5 if kind == "tangent" else 0.05
    if kind == "uv":
        start = nodes.new("ShaderNodeUVMap").outputs["UV"]
    elif kind == "local":
        start = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    else:
        way = nodes.new("ShaderNodeTangent")
        way.direction_type = "UV_MAP"
        start = way.outputs[0]
    move = nodes.new("ShaderNodeVectorMath")
    move.operation = "MULTIPLY_ADD"
    links.new(start, move.inputs[0])
    move.inputs[1].default_value, move.inputs[2].default_value = (scale,) * 3, (0.5,) * 3
    links.new(move.outputs[0], shine.inputs["Color"])
    return made


kit._pass_material = _pass_material


def take(stage, size, prefix, kept, thin=()):
    """All passes of what is to be seen now, at twice the size, and those of the clear glass in front of it."""
    turns = [np.eye(3, dtype=np.float32)]
    for number, item in enumerate(sorted(stage.scene.objects, key=lambda o: o.name), 1):
        item.color, item.pass_index = (*(NEAR_TOOL if item in thin else NEAR), 0.0, 1.0), number
        turns.append(np.array(item.matrix_world.to_3x3().normalized(), dtype=np.float32))
    kept[prefix + "turns"] = np.stack(turns)
    got = stage.buffers(*size, KINDS)
    got["uv"], got["local"], got["tangent"] = (got["uv"] - 0.5) * 20.0, (got["local"] - 0.5) * 20.0, got["tangent"] * 2.0 - 1.0
    for key, value in got.items():
        kept[prefix + key] = value if value.dtype == bool else value.astype(np.float32)
    if stage.glass():
        pane = stage.buffers(*size, ("normal", "place"), only_glass=True)
        for key, value in pane.items():
            kept[prefix + "pane_" + key] = value if value.dtype == bool else value.astype(np.float32)


def whole(size, window):
    return int(round(size[0] / (window[2] - window[0]))), int(round(size[1] / (window[3] - window[1])))


def deck():
    """On the bridge, at a rail post: planks, a side beam, a post with its strap, two rope ends."""
    stage, feet, size, kept = kit.Stage(), (0.95, 13.25), (1200, 675), {}
    look_span.Bridge(stage, {3: [2, 5]}, [])       # two planks are missing: 3.9 m ahead, where the light ends, and 5.8 m ahead
    stage.look((*feet, kit.EYE_UP), (2.25, 15.0, 0.42))
    stage.window = (0.17, 0.20, 0.795, 0.825)
    bpy.context.view_layer.update()
    take(stage, whole(size, stage.window), "", kept)
    return stage, {**kept, "feet": np.array((*feet, 0.0))}


def tools():
    """The lantern and the hammer laid down on the planks by a rail post. (No hands: those are not made yet.)"""
    stage, feet, size, kept = kit.Stage(), (1.02, 13.62), (1200, 675), {}
    look_span.Bridge(stage, {}, [])
    lantern, hammer = kit._import(kit.OUT / "lantern_a.glb"), kit._import(kit.OUT / "hammer_b.glb")
    bpy.context.view_layer.update()
    _lay(lantern, Matrix.Rotation(math.radians(24), 4, "Z"), (2.02, 15.33))
    _lay(hammer, rest(hammer, Matrix.Rotation(math.radians(-24), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "Y")), (1.84, 14.72))
    bpy.context.view_layer.update()
    kit.WORK.mkdir(exist_ok=True)
    (kit.WORK / "_finish_tools.json").write_text(json.dumps({n: [list(row) for row in next(o for o in m if o.name.split(".")[0] == n).matrix_world] for n, m in (("lantern_a", lantern), ("hammer_b", hammer))}))
    stage.look((1.22, 13.92, 0.94), (1.95, 14.99, 0.125), angle=math.radians(37))
    take(stage, size, "", kept, thin=lantern + hammer)
    return stage, {**kept, "feet": np.array((*feet, 0.0)), "flame": np.array(kit._flame(lantern))}


def rest(model, turn):
    """The turn in which a thing really lies still, nearest to `turn`: on a side of its hull that its weight is over."""
    shape, middle, weight = bmesh.new(), Vector(), 0.0
    for item in [o for o in model if o.type == "MESH"]:
        place = turn @ item.matrix_world
        for vertex in item.data.vertices:
            shape.verts.new(place @ vertex.co)
        for face in item.data.polygons:
            heavy = face.area * (8.0 if "iron" in item.data.materials[face.material_index].name or item.get("iron") else 1.0)
            middle, weight = middle + place @ face.center * heavy, weight + heavy
    middle /= weight
    bmesh.ops.convex_hull(shape, input=list(shape.verts))
    shape.faces.ensure_lookup_table()
    best = None
    for face in shape.faces:
        face.normal_update()
        way = face.normal if (face.verts[0].co - middle).dot(face.normal) > 0 else -face.normal
        foot = middle + way * (face.verts[0].co - middle).dot(way)
        if geometry.intersect_point_tri(foot, *(v.co for v in face.verts[:3])) is not None:
            angle = way.angle(Vector((0, 0, -1)))
            if best is None or angle < best[0]:
                best = (angle, way.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4())
    shape.free()
    print("lies still after a turn of %.1f degrees" % math.degrees(best[0]))
    return best[1] @ turn


def _lay(model, turn, at):
    """Turns a model and sets it down on the deck, its middle over `at`."""
    for item in [o for o in model if o.parent is None]:
        item.matrix_world = turn @ item.matrix_world
    bpy.context.view_layer.update()
    low, high = kit._bounds([o for o in model if o.type == "MESH"])
    move = Matrix.Translation((at[0] - (low[0] + high[0]) / 2, at[1] - (low[1] + high[1]) / 2, -0.002 - low[2]))
    for item in [o for o in model if o.parent is None]:
        item.matrix_world = move @ item.matrix_world


def dead():
    """A Grappler and a hatchling, two metres away."""
    import look_dead
    stage, size, kept = kit.Stage(), (1200, 675), {}
    look_span.Bridge(stage, {}, [])
    look_dead.bring("grappler", "a", look_dead.FEET[0] - 0.42, look_dead.FEET[1] + 1.75, look_dead.FAMILY["grappler"][2])
    look_dead.bring("hatchling", "a", look_dead.FEET[0] + 0.55, look_dead.FEET[1] + 1.55, look_dead.FAMILY["hatchling"][2])
    bpy.context.view_layer.update()
    stage.look((*look_dead.FEET, kit.EYE_UP), (look_dead.FEET[0], look_dead.FEET[1] + 1.8, 0.80))
    stage.window = (0.1875, 0.1875, 0.8125, 0.8125)
    take(stage, whole(size, stage.window), "", kept)
    return stage, {**kept, "feet": np.array((*look_dead.FEET, 0.0))}


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        stage, kept = {"deck": deck, "tools": tools, "dead": dead}[word]()
        kept["eye"] = stage.eye
        kit.WORK.mkdir(exist_ok=True)
        np.savez(kit.WORK / ("_finish_%s.npz" % word), **kept)
        print("kept: %s, %s" % (word, {k: v.shape for k, v in kept.items() if k in ("colour", "hand_colour")}))
