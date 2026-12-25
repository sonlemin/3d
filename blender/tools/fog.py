"""fog.py: real fog for the living scene: a body of air that light goes into, with shadows in it, so that a gate throws beams and a lantern has a glow round it.

    fog.fill(scene, night, {"bank": 0.04, "gorge": 0.25, ...})        then fog.settle(scene, about) after ink.ready()

It is Blender's own volume, drawn as Godot's volumetric fog is: a grid of small boxes before the eye. The mist of tools/ink.py is a sum along the way
instead: cheaper, the same everywhere, without shadows. A sky that uses this one sets the other's "thin" and "low" to 0.

    thin           how thick the air is everywhere (a metre of 0.05 hides 5 %)
    bank           fog that lies on the bridge and thins out upward: how thick at `bank_foot`; `bank_high`: metres until a third is left
    gorge          the sea in the gorge: how thick under `gorge_top` metres; `gorge_soft`: metres from nothing to full
    town           smoke that is pressed down on the town: how thick, behind y = -6
    size, torn     metres of one swirl; 0 even, 1 torn into rags
    billows        0 an even veil, 1 light and dark billows of `billow` metres; the deep of the gorge is darker than the top
    even           the light it has of its own, from the whole sky; lamps, far: how much the lamps and the far light shine into it
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import ink
from ink import Net, Wire
from mathutils import Vector

PLAIN = {"thin": 0.004, "bank": 0.0, "bank_foot": -0.5, "bank_high": 2.2, "gorge": 0.0, "gorge_top": -5.0, "gorge_soft": 3.0, "town": 0.0, "size": 4.5, "torn": 0.75, "fine": 3.0, "billows": 0.0, "billow": 9.0,
         "colour": (0.92, 0.94, 1.0), "even": (0.0, 0.0, 0.0), "along": 0.45, "lamps": 1.0, "carried": 0.25, "far": 1.0, "rise": 0.03, "lamp_shadows": False,
         "middle": (0.0, 8.0, -4.0), "wide": (150.0, 150.0, 56.0), "start": 0.4, "end": 80.0, "steps": 96, "tile": 4, "shadows": 16}


def fill(scene, night, about):
    a = {**PLAIN, **about}
    material = bpy.data.materials.new("ink fog")
    if material.node_tree is None:
        material.use_nodes = True
    material.node_tree.nodes.clear()
    net = Net(material.node_tree)
    n = net.call(night.tree)
    place = Wire(net, net.node("ShaderNodeNewGeometry").outputs["Position"], True)
    _x, y, z = net.split(place)
    size = 1.0 / a["size"]
    moved = place - n["drift"] * 1.0 - net.pack(0.0, 0.0, n["time"] * a["rise"])
    swirls = net.node("ShaderNodeTexNoise")
    net.join(moved * Vector((size, size, size * 1.7)), swirls.inputs["Vector"])
    swirls.inputs["Scale"].default_value, swirls.inputs["Detail"].default_value, swirls.inputs["Roughness"].default_value = 1.0, a["fine"], 0.52
    rags = net.step(0.36, 0.66, Wire(net, swirls.outputs[0])) * 1.75
    torn = 1.0 - a["torn"] + a["torn"] * rags
    thick = a["thin"] * 1.0
    if a["bank"]:
        thick = thick + a["bank"] * torn * net.exp(-1.0 * net.high(z - a["bank_foot"], 0.0) / a["bank_high"])
    if a["gorge"]:                                                # its top heaves: the swirls lift it
        thick = thick + a["gorge"] * net.step(a["gorge_top"] + a["gorge_soft"] * 0.5, a["gorge_top"] - a["gorge_soft"] * 0.5, z - (rags - 0.85) * a["gorge_soft"] * 0.9)
    if a["town"]:
        thick = thick + a["town"] * torn * net.step(-2.0, -14.0, y) * net.exp(-1.0 * net.high(z - 2.0, 0.0) / 9.0) * net.step(-12.0, 0.0, z)
    thick = net.named(thick if isinstance(thick, Wire) else net.sum("ADD", thick, 0.0), "how thick")
    fog, out = net.node("ShaderNodeVolumePrincipled"), net.node("ShaderNodeOutputMaterial")
    net.join(thick, fog.inputs["Density"])
    fog.inputs["Color"].default_value = (*a["colour"], 1.0)
    fog.inputs["Anisotropy"].default_value = a["along"]
    if any(a["even"]):
        fog.inputs["Emission Color"].default_value = (*a["even"], 1.0)
        light = thick * 1.0
        if a["billows"]:                                         # where fog is thick its colour is the same everywhere; what the eye sees as shape is light and dark
            heaps = net.node("ShaderNodeTexNoise")
            wide_ = 1.0 / a["billow"]
            net.join((place - n["drift"] * 1.6 + Vector((31.0, 7.0, 3.0))) * Vector((wide_, wide_, wide_ * 2.0)), heaps.inputs["Vector"])
            heaps.inputs["Scale"].default_value, heaps.inputs["Detail"].default_value, heaps.inputs["Roughness"].default_value = 1.0, 2.0, 0.5
            shape = net.step(0.36, 0.64, Wire(net, heaps.outputs[0]))
            light = light * (1.0 - a["billows"] + a["billows"] * (0.18 + 1.72 * shape)) * (0.40 + 0.60 * net.step(-16.0, 2.0, z))
        net.join(light, fog.inputs["Emission Strength"])
    net.tree.links.new(fog.outputs[0], out.inputs["Volume"])
    mesh = bpy.data.meshes.new("fog")
    w = [v / 2 for v in a["wide"]]
    corners = [(x * w[0], y_ * w[1], z_ * w[2]) for x in (-1, 1) for y_ in (-1, 1) for z_ in (-1, 1)]
    mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    mesh.materials.append(material)
    body = bpy.data.objects.new("fog", mesh)
    body.location, body.visible_shadow = a["middle"], False
    scene.collection.objects.link(body)
    for name, empty in night.lamps.items():                      # each lamp shines into the fog, and into nothing else
        data = bpy.data.lights.new("in the fog: " + name, "POINT")
        data.color, data.shadow_soft_size, data.use_shadow = ink.WARM, 0.06, a["lamp_shadows"]      # with shadows the lantern's own frame puts the glow out
        data.energy = 1.0
        curve = data.driver_add("energy").driver
        var = curve.variables.new()
        var.targets[0].id, var.targets[0].data_path = empty, '["energy"]'
        curve.expression = "var * %.4f" % (26.0 * (a["carried"] if name == "lantern" else a["lamps"]))
        data.diffuse_factor = data.specular_factor = data.transmission_factor = 0.0
        lamp = bpy.data.objects.new("in the fog: " + name, data)
        scene.collection.objects.link(lamp)
        made = lamp.constraints.new("COPY_LOCATION")
        made.target = empty
    if night.sun:
        for item in scene.objects:
            if item.type == "LIGHT" and item.data.type == "SUN":
                red, green, blue = (float(night.sun["colour_" + k]) for k in ("red", "green", "blue"))
                item.data.color = (1.0, green / max(red, 1e-3), blue / max(red, 1e-3))      # its red is the measure of the shadows (ink.py, _open): it stays 1
                curve = item.data.driver_add("volume_factor").driver
                var = curve.variables.new()
                var.targets[0].id, var.targets[0].data_path = night.sun, '["power"]'
                curve.expression = "var * %.5f" % (red * a["far"])
    return body


def settle(scene, about):
    a, e = {**PLAIN, **about}, scene.eevee
    e.use_shadows = e.use_volumetric_shadows = e.use_volume_custom_range = True
    e.volumetric_start, e.volumetric_end, e.volumetric_samples, e.volumetric_shadow_samples = a["start"], a["end"], a["steps"], a["shadows"]
    big = scene.render.resolution_y >= 1000
    e.volumetric_tile_size = str(min(16, a["tile"] * (2 if big else 1)))
    e.volumetric_light_clamp, e.volumetric_sample_distribution = 0.0, 0.82
    scene.view_layers[0].eevee.use_pass_volume_direct = True
