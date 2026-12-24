"""fx_night.py: the effects of out/fx/ in the night scene, on cards, with a material that reads the six-way pictures (make/fx.py) and the night's lamps. Group "fx" of
make/look_night.py calls at_night(). Everything it needs to know stands in out/fx/fx.json, the same file that the game reads.

    ../ink/night_new.sh fx:d:1        work/night/fx_d.png: the swirl over section 5 from (0.2, 11.5); :2 the same half a second later; :3 dust falls at the far pier;
                                      :4 the nest there breaks open; :5 the swirl over section 3 with the lantern shut, faintly lit by itself
Made after what the pictures of make/fx.py are made after; the light is _lit_mist() of tools/ink.py, but told apart by where it comes from.
"""
import json
import math
import pathlib

import bpy
import ink
import kit
import numpy as np
from mathutils import Matrix, Vector

FX = kit.OUT / "fx"
BURST_AT = 0.60                                                      # seconds after the stone gave: the moment of the picture fx:d:4
FACTS = json.loads((FX / "fx.json").read_text()) if (FX / "fx.json").exists() else {}


def sheet(name, which):
    image = bpy.data.images.load(str(FX / ("%s_%s.png" % (name, which))), check_existing=True)
    image.colorspace_settings.name = "Non-Color"
    return image


def pictures(name):
    """The material of an effect. Its card has the properties `second`, `much` (0 to 1: how much of it is there) and `glow` (its own faint light)."""
    if "fx " + name in bpy.data.materials:
        return bpy.data.materials["fx " + name]
    about = FACTS["effects"][name]
    material, net = ink._empty("fx " + name)
    material.use_backface_culling = False
    n = net.call(ink.Night.one.tree)
    point, see, far = ink._spot(net)
    air = net.call(ink.Night.one.air, point=point, see=see, far=far)
    own = lambda word: ink.Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=word).outputs["Fac"])
    x, y, _z = net.split(ink.Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True))
    many, across, down, rim = about["pictures"], about["across"], about["down"], about["border"]
    wide, high = (1.0 - 2.0 * rim / c for c in about["cell"])
    count = net.high(own("second") * about["fps"], 0.0)
    if not about["loops"]:
        count = net.low(count, many - 1.001)
    first = net.floor(count)
    share = count - first

    def spot(k, u, v):
        """Where in the sheet a spot of picture k lies."""
        row = net.floor(k / across + 0.001)
        return net.pack((k - row * across + rim / about["cell"][0] + net.clip(u) * wide) / across, 1.0 - (row + rim / about["cell"][1] + (1.0 - net.clip(v)) * high) / down, 0.0)

    def seen(which, at):
        node = net.node("ShaderNodeTexImage", image=sheet(name, which), interpolation="Linear", extension="EXTEND")
        net.join(at, node.inputs["Vector"])
        return ink.Wire(net, node.outputs["Color"], True)
    got = []
    for k, before in ((first, 1), (net.one("MODULO", first + 1.0, float(many)) if about["loops"] else net.low(first + 1.0, many - 1.0), 0)):
        slide = [about["move"] / about["fps"] / m for m in about["metres"]]
        right, up, _deep = net.split((seen("move", spot(k, x, y)) * 255.0 - 128.0) / 127.0)
        way = -1.0 * share if before else 1.0 - share
        at = spot(k, x + right * slide[0] * way, y + up * slide[1] * way)
        got.append([seen(which, at) for which in ("thick", "light_a", "light_b")])
    thick, a, b = (net.mix(one, two, share) for one, two in zip(*got))
    thick = net.split(thick)[0]
    right, left, above = net.split(a)
    below, front, back = net.split(b)
    much = own("much")
    gone = (1.0 - much) * 0.35
    hides = net.clip((thick - gone) / (1.0 - gone)) * (1.0 - (1.0 - much) * (1.0 - much))

    def here(way):
        node = net.node("ShaderNodeVectorTransform", vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")
        net.join(way, node.inputs[0])
        return net.unit(ink.Wire(net, node.outputs[0], True))
    even = (right + left + above + below + front + back) / 6.0
    light = (0.35 + 0.65 * even) * about["even"] * Vector((0.0215, 0.0222, 0.0240))
    for lamp in ink.Night.one.lamps:
        to = n[lamp + " place"] - point
        away = net.high(net.length(to), 0.15)
        i, j, k = net.split(here(to))
        if about.get("sharp", 2.0) == 2.0:
            a, b, c = i * i, j * j, k * k
        else:                                                       # weighed by |way| ^ sharp: the lamp's side shows more
            a, b, c = (net.high(w, -1.0 * w) ** about["sharp"] for w in (i, j, k))
            whole = a + b + c
            a, b, c = a / whole, b / whole, c / whole
        side = a * net.mix(left, right, i > 0.0) + b * net.mix(below, above, j > 0.0) + c * net.mix(back, front, k > 0.0)
        end = net.clip(1.0 - (away / (n[lamp + " reach"] * about["reach"])) ** 4.0)
        light = light + n[lamp + " energy"] * about["white"] * end * end * away ** (-1.0 * n[lamp + " decay"]) * side * Vector(ink.WARM)
    light = light * Vector(about.get("tint", (1.0, 1.0, 1.0)))      # dust has its stone's colour
    light = light + own("glow") * (0.35 + 0.65 * front) * Vector(ink.PALE)
    return ink._soft(material, net, light * (1.0 - air["veil"]) + air["air"], hides)


def upright(name, foot, faces, second, high=None, much=1.0, glow=0.0, mirror=False, middle=None):
    """A card that stands: foot, the middle of its lower edge (or the spot `foot` of fx.json), faces: the way it looks. Or its middle."""
    about = FACTS["effects"][name]
    w, h = about["metres"]
    size = (high / h) if high else 1.0
    fx, fy = (0.5, 0.5) if middle is not None else about.get("foot", (0.5, 0.0))
    spots = [((u - fx) * w * size * (-1 if mirror else 1), (v - fy) * h * size, 0.0) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
    item = ink.card("fx " + name, spots, pictures(name))
    front = Vector((faces[0], faces[1], 0.0)).normalized() if middle is None else Vector(faces).normalized()
    side = Vector((0.0, 0.0, 1.0)).cross(front).normalized()
    top = front.cross(side)
    item.matrix_world = Matrix.Translation(Vector(middle if middle is not None else foot)) @ Matrix((side, top, front)).transposed().to_4x4()
    return laid(item, second, much, glow)


def laid(item, second, much, glow):
    item["second"], item["much"], item["glow"] = float(second), float(much), float(glow)
    bpy.context.scene.collection.objects.link(item)
    return item


def heave(about, x, y):
    """How much higher than its middle a spot of the swirl's card hangs, by its width. x is the picture's right, y up; they turn over when it looks down, so y counts the other way."""
    q, a = min(x * x + y * y, 0.32), math.atan2(-y, x)
    return q * (about["bowl"] + about["heaves"] * (math.cos(a - about["heaves_at"]) + 0.5 * math.cos(2.0 * a + 1.0)))


def swirl(section_y, second, much=1.0, glow=0.0, cards=None):
    """The turning fog over a section: each card is a flat bowl, seen from below, and turns."""
    about, made = FACTS["effects"]["swirl"], []
    for card in about["cards"][:cards]:
        wide = about["metres"][0] * card["size"]
        rows = 24
        u = np.linspace(0.0, 1.0, rows + 1)
        spots = [((a - 0.5) * wide, (b - 0.5) * wide, -wide * heave(about, a - 0.5, b - 0.5)) for b in u for a in u]
        mesh = bpy.data.meshes.new("fx swirl")
        mesh.from_pydata(spots, [], [(r * (rows + 1) + c, r * (rows + 1) + c + 1, (r + 1) * (rows + 1) + c + 1, (r + 1) * (rows + 1) + c) for r in range(rows) for c in range(rows)])
        mesh.uv_layers.new(name="card").data.foreach_set("uv", [w for face in mesh.polygons for v in face.vertices for w in (spots[v][0] / wide + 0.5, spots[v][1] / wide + 0.5)])
        mesh.materials.append(pictures("swirl"))
        item = bpy.data.objects.new("fx swirl", mesh)
        turn = card["turned"] + 2.0 * math.pi * about["turns"] * card["pace"] * second
        item.matrix_world = Matrix.Translation((0.0, section_y, card["up"])) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(math.pi, 4, "X")
        made.append(laid(item, second * card["pace"] + card["second"], much, glow))
    return made


def dust_fall(place, second, much=1.0, glow=0.0, cards=None):
    about = FACTS["effects"]["dust_fall"]
    where = about["places"][place]
    size = where["high"] / about["metres"][1]
    for card, own, at in list(zip(about["cards"], where["sizes"], where["at"]))[:cards]:
        foot = (where["foot"][0] + at, where["foot"][1], where["foot"][2])
        upright("dust_fall", foot, where["faces"], second * where["pace"] * card["pace"] + card["second"], where["high"] * own, much * card.get("much", 1.0), glow, card["mirror"])


def dust_burst(place, what, second, eye, much=1.0, glow=0.0):
    """place: the spot that breaks. The window stands on the floor under it, `before` metres nearer to the eye, and turns to the eye about the upright."""
    about = FACTS["effects"]["dust_burst"]
    size = about["sizes"][what]
    to = Vector((eye[0] - place[0], eye[1] - place[1], 0.0))
    foot = Vector(place) - Vector((0.0, 0.0, about["under"][what] * size)) + to.normalized() * min(about["before"] * size, about["nearest"] * to.length)
    return upright("dust_burst", foot, to, second / math.sqrt(size), about["metres"][1] * size, much, glow)


_ready = ink.ready


def before_the_lines(scene):
    """tools/ink.py draws its outlines over the finished picture, so the edges of the wall would stand on a cloud that is before it. The clouds are drawn once more
    by themselves, in a scene of their own, and where they hide the wall they hide its lines. (In the game: the outlines before what one sees through.)"""
    tree = scene.compositing_node_group                                          # night.World() has made it already
    cover = bpy.data.scenes.new("fx cover")
    for item in scene.objects:
        if item.name.startswith("fx "):
            cover.collection.objects.link(item)
    net = ink.Net(tree)
    seen = net.node("CompositorNodeRLayers")
    seen.scene = cover
    mixed = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeMix" and n.data_type == "RGBA" and n.inputs[0].is_linked)
    drawn = ink.Wire(net, mixed.inputs[0].links[0].from_socket)
    net.join(drawn * (1.0 - ink.Wire(net, seen.outputs["Alpha"])), mixed.inputs[0])

    def ready(which, *size, **more):
        _ready(which, *size, **more)
        if which == scene:
            _ready(cover, *size, **more)
            cover.camera, cover.render.film_transparent, cover.render.use_compositing = scene.camera, True, False
    ink.ready = ready


def at_night(k):
    """The pictures of the group "fx" in make/look_night.py."""
    import night
    bpy.context.preferences.system.gl_texture_limit = "CLAMP_2048"      # no picture here shows a stone from nearer than that: it saves the computer's memory
    if k in (0, 1):
        swirl(7.5, (1.0, 1.5)[k])
    elif k == 2:
        dust_fall("far pier", 1.0)
    elif k == 3:
        import nests
        nests.awake("nest_crack", "burst", 1.20 + BURST_AT)              # the clip breaks open at 1.20 s
        dust_burst((0.0, 30.0, 1.2), "nest", BURST_AT, (0.85, 26.9, 1.6))
    else:
        for lamp in ("lantern",):
            ink.Night.one.lamps[lamp]["energy"] = 0.0
        swirl(17.5, 1.0, glow=FACTS["effects"]["swirl"].get("everywhere", {"glow": 0.02})["glow"])
    before_the_lines(bpy.context.scene)
