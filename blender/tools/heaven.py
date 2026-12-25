"""heaven.py: a sky with depth for the living scene (tools/ink.py): clouds that one looks into, the real moon in any phase, stars, a sun, lightning
inside the clouds, a rainbow, and photographs of real skies behind it all.

    sky = heaven.sky(scene, {"moon": {"at": (azimuth, height), "phase": 90}, "clouds": {"cover": 0.5}, ...})

Everything is one material on the dome of 600 m that ink.sky() uses too. The clouds are not a picture: the eye's ray is followed through a layer
of air, step by step, and at each step the way to the moon (or the sun, or a flash) is followed too. So a cloud has a bright rim and a dark belly,
and it changes when the light moves. Godot's sky shader can do the same thing the same way.

Azimuth in degrees: 0 is straight ahead over the bridge (+y, the far side), 90 is to the warden's right (+x), 180 is home.
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import ink
from ink import Net, Wire
from mathutils import Vector

SKIES = pathlib.Path(__file__).resolve().parent.parent / "work" / "skies"


def way(azimuth, height):
    """The direction of a spot in the sky."""
    a, h = math.radians(azimuth), math.radians(height)
    return Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))


def picture(net, file, vector, data=False, sky=False, how="Cubic"):
    image = bpy.data.images.load(str(file), check_existing=True)
    if data:
        image.colorspace_settings.name = "Non-Color"
    node = net.node("ShaderNodeTexEnvironment" if sky else "ShaderNodeTexImage", image=image, interpolation=how)
    net.join(vector, node.inputs["Vector"])
    return Wire(net, node.outputs["Color"], True)


def turned(net, v, degrees):
    """A direction turned about the upright, so that a photograph's sun can stand where we want it."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, y, z = net.split(v)
    return net.pack(x * c - y * s, x * s + y * c, z)


class Loop:
    """A repeat zone: `takes` are {name: start value}; inside, read self[name] and write with done({name: wire})."""

    def __init__(self, net, times, takes):
        self.net = net
        self.start, self.end = net.node("GeometryNodeRepeatInput"), net.node("GeometryNodeRepeatOutput")
        self.start.pair_with_output(self.end)
        self.end.repeat_items.clear()
        self.names = list(takes)
        for name, value in takes.items():
            self.end.repeat_items.new("VECTOR" if ink._wide(value) else "FLOAT", name)
        self.start.inputs["Iterations"].default_value = times
        for name, value in takes.items():
            net.join(value, self.start.inputs[name])
        self.now = {name: Wire(net, self.start.outputs[name], ink._wide(value)) for name, value in takes.items()}
        self.count = Wire(net, self.start.outputs["Iteration"]) if "Iteration" in self.start.outputs else None

    def __getitem__(self, name):
        return self.now[name]

    def done(self, gives):
        for name in self.names:
            self.net.join(gives[name], self.end.inputs[name])
        return {name: Wire(self.net, self.end.outputs[name], self.now[name].wide) for name in self.names}


def noise(net, place, fine, rough=0.5):
    """Plain fractal noise, 0 to 1, its middle at 0.5."""
    node = net.node("ShaderNodeTexNoise")
    net.join(place, node.inputs["Vector"])
    node.inputs["Scale"].default_value, node.inputs["Detail"].default_value, node.inputs["Roughness"].default_value = 1.0, fine, rough
    return Wire(net, node.outputs[0])


def moon(net, look, at, size, face="full", tilt=0.0):
    """(how much of the moon covers this spot, its brightness here). `size`: its radius in degrees (the real one: 0.26). `face`: "full", "first" or "last",
    the plates that Claude Mellan engraved in 1635 (tools/plates.py). `tilt`: how it leans, in degrees."""
    right = at.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(at)
    lean, r = math.radians(tilt), math.sin(math.radians(size))
    right, up = right * math.cos(lean) + up * math.sin(lean), up * math.cos(lean) - right * math.sin(lean)
    x, y = net.dot(look, right) / r, net.dot(look, up) / r
    inside = net.step(1.02, 0.97, net.root(x * x + y * y)) * (net.dot(look, at) > 0.0)
    seen, _g, _b = net.split(picture(net, SKIES / "plates" / ("moon_%s_small.png" % face), net.pack(0.5 + x * 0.5, 0.5 + y * 0.5, 0.0), data=True))
    return inside, seen


def clouds(net, look, lamp, about, n, flash=None):
    """Follows the eye's ray through a layer of cloud. Gives (how much of the sky behind stays open, the light that the clouds send, how thick they are).
    `lamp`: the direction of moon or sun. `flash`: {"at": Vector in km, "wide": km, "much": Wire}."""
    steps, low, high = about.get("steps", 22), about.get("low", 1.0), about.get("high", 2.1)
    size, cover, soft, thick = about.get("size", 0.95), about.get("cover", 0.50), about.get("soft", 0.13), about.get("thick", 5.0)
    drift = n["time"] * about.get("speed", 0.010) * Vector((*about.get("wind", (1.0, 0.35)), 0.0))
    boil = n["time"] * about.get("boil", 0.010)
    _x, _y, up = net.split(look)
    rise = net.high(up, 0.035)
    first, last = low / rise, net.low(high / rise, low / rise + about.get("far", 9.0))
    pace = (last - first) / steps
    shake = Wire(net, net.node("ShaderNodeTexWhiteNoise").outputs["Value"])
    net.join(look * 977.0, shake.socket.node.inputs["Vector"])

    def density(p, fine):
        _px, _py, pz = net.split(p)
        h = net.clip((pz - low) / (high - low))
        shape = noise(net, (p - drift) * (1.0 / size) + net.pack(0.0, 0.0, boil), fine, 0.56)
        towers = net.step(0.0, 0.16, h) * net.step(1.0, 0.42, h)                             # flat below, round above
        return net.step(cover, cover + soft, shape - (1.0 - towers) * 0.16) * towers

    loop = Loop(net, steps, {"t": first + pace * shake, "open": 1.0, "light": (0.0, 0.0, 0.0) if False else 0.0, "glow": 0.0})
    p = look * loop["t"]
    d = density(p, 4.0)
    ahead = density(p + lamp * 0.22, 2.0) * 0.24 + density(p + lamp * 0.62, 1.0) * 0.55
    _px, _py, pz = net.split(p)
    beam = net.exp(-1.0 * thick * ahead) * 0.86 + net.exp(-0.22 * thick * ahead) * 0.14      # light also seeps round
    keeps = net.exp(-1.0 * thick * d * pace)
    here = loop["open"] * (1.0 - keeps)
    glow = loop["glow"]
    if flash:
        off = p - flash["at"]
        glow = glow + here * net.exp(-1.0 * net.dot(off, off) / flash["wide"] ** 2)
    got = loop.done({"t": loop["t"] + pace, "open": loop["open"] * keeps, "light": loop["light"] + here * beam, "glow": glow})
    return got["open"], got["light"], got["glow"]


def bow(net, look, sun):
    """A rainbow's colours at this spot of the sky: 42 degrees round the point opposite the sun, red outside; the second one 51 degrees, red inside."""
    off = net.one("DEGREES", net.one("ARCCOSINE", net.clip(net.dot(look, -1.0 * sun), -1.0, 1.0)))
    band = lambda middle, wide: net.exp(-1.0 * ((off - middle) / wide) ** 2.0)
    first = net.pack(band(42.15, 0.62) + 0.16 * band(40.6, 0.5), band(41.45, 0.62), band(40.75, 0.62))
    second = net.pack(band(50.6, 0.95), band(51.6, 0.95), band(52.7, 0.95)) * 0.24
    inside = net.step(42.6, 41.0, off) * 0.055                                                # lighter inside the first
    return first + second + net.pack(inside, inside, inside), net.step(42.5, 43.2, off) * net.step(50.2, 49.4, off)      # and dark between the two


def stars(net, look, much=1.0):
    node = net.node("ShaderNodeTexVoronoi")
    net.join(look, node.inputs["Vector"])
    node.inputs["Scale"].default_value = 95.0
    far, tint = Wire(net, node.outputs["Distance"]), Wire(net, node.outputs["Color"], True)
    r, _g, _b = net.split(tint)
    return net.step(0.055, 0.0, far) * r ** 9.0 * much


def dome(scene, material, around=600.0):
    import bmesh
    mesh, shape = bpy.data.meshes.new("sky"), bmesh.new()
    bmesh.ops.create_uvsphere(shape, u_segments=48, v_segments=24, radius=around)
    shape.to_mesh(mesh)
    shape.free()
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(material)
    thing = bpy.data.objects.new("sky", mesh)
    thing.visible_shadow = False
    scene.collection.objects.link(thing)
    return thing


def sky(scene, about):
    """The dome. `about`: "back" (the empty sky's colour low and high), "photo" {"name", "turn", "gain", "low", "high", "colour"}, "moon" or "sun"
    {"at": (azimuth, height), "size", "face", "tilt", "power", "colour"}, "clouds" (see clouds()), "stars", "bow", "flash"."""
    material, net = ink._empty("ink heaven")
    material.use_backface_culling = False
    n = net.call(ink.Night.one.tree)
    point, see, far = ink._spot(net)
    look = net.unit(-1.0 * see)
    _x, _y, up = net.split(look)
    high = net.step(0.0, about.get("fades", 0.55), up)
    back = about.get("back", ((0.020, 0.022, 0.027), (0.0028, 0.0031, 0.0040)))
    seen = net.mix(Vector(back[0]), Vector(back[1]), high)
    if about.get("photo"):
        p = about["photo"]
        shot = picture(net, SKIES / p["name"] / (p["name"] + ".exr"), turned(net, look, p.get("turn", 0.0)), sky=True)
        shot = shot * p.get("gain", 1.0)
        shot = shot * (1.0 / (1.0 + net.most(shot) / p.get("white", 1.0)))                    # a soft shoulder: near the sun it stays gold and does not burn out
        light = net.dot(shot, Vector((0.2126, 0.7152, 0.0722)))
        tone = net.step(p.get("low", 0.0), p.get("high", 1.0), light)
        grey = net.pack(light, light, light)
        seen = seen * (1.0 - p.get("share", 1.0)) + net.mix(grey, shot, p.get("colour", 0.0)) * Vector(p.get("tint", (1, 1, 1))) * (p.get("floor", 0.25) + tone) * p.get("share", 1.0)
    if about.get("stars"):
        spark = stars(net, look, about["stars"]) * net.step(0.02, 0.30, up)
        seen = seen + net.pack(spark * 0.86, spark * 0.92, spark)
    lamp = about.get("moon") or about.get("sun")
    opens, flash = 1.0, about.get("flash")
    if lamp:
        at, power, tint = way(*lamp["at"]), lamp.get("power", 1.0), Vector(lamp.get("colour", (0.80, 0.88, 1.0)))
        near = net.one("DEGREES", net.one("ARCCOSINE", net.clip(net.dot(look, at), -1.0, 1.0)))
        if "moon" in about:
            covers, face = moon(net, look, at, lamp.get("size", 1.5), lamp.get("face", "full"), lamp.get("tilt", 0.0))
            day = face * lamp.get("bright", 0.85)                                             # its dark side hides the stars, and nothing else is seen of it
            seen = net.mix(seen, seen * 0.55 + net.pack(day, day * 0.975, day * 0.90), covers)
        else:
            seen = seen + net.step(lamp.get("size", 1.2) * 1.04, lamp.get("size", 1.2) * 0.96, near) * lamp.get("bright", 1.0) * Vector((1.0, 0.86, 0.60))
        ring = net.exp(-1.0 * near / lamp.get("ring", 5.0)) * lamp.get("rings", 0.10) + net.exp(-1.0 * near / lamp.get("wide", 22.0)) * lamp.get("wides", 0.020)
        seen = seen + ring * power * tint
    else:
        at, power, tint, near = way(0.0, 60.0), 0.4, Vector((0.8, 0.88, 1.0)), None
    if "clouds" in about:
        c = about["clouds"]
        opens, lit, glow = clouds(net, look, at, c, n, flash and {"at": Vector(flash["at"]), "wide": flash.get("wide", 0.9)})
        haze = net.step(c.get("ends", 0.03), c.get("clear", 0.20), up)                       # far away the layer goes over into the haze
        ahead = 1.0 if near is None else 0.55 + c.get("through", 5.0) * net.exp(-1.0 * near / 9.0) + 1.4 * net.exp(-1.0 * near / 28.0)      # light goes on straight through thin cloud
        body = Vector(c.get("belly", (0.0052, 0.0058, 0.0074)))
        whole = lit * ahead * c.get("shine", 0.055) * power * tint + (1.0 - opens) * body
        if flash:
            whole = whole + glow * n["flash"] * Vector(flash.get("colour", (0.78, 0.84, 1.0))) * flash.get("much", 1.0)
        seen = net.mix(seen, seen * opens + whole, haze)
    if about.get("bow"):
        ring, dark = bow(net, look, way(*about["bow"]["sun"]))
        shows = about["bow"].get("much", 0.10) * (0.35 + 0.65 * net.step(0.30, 0.62, noise(net, look * 3.2, 2.0))) * net.step(-0.06, 0.03, up)
        seen = seen * (1.0 - 0.10 * dark) + ring * shows
    seen = seen * n["sky"]
    under = net.step(-0.085, 0.006, up)                                                      # under the horizon: the gorge, black or a pale sea
    seen = net.mix(n["mist"] * n["sea"], seen, under)
    air = net.call(ink.Night.one.air, point=point, see=see, far=far)                          # (its own mist is left out: 600 m of it are only speckles)
    ink._shown(net, seen + air["lamps"], seen, 0.0)
    return dome(scene, material)
