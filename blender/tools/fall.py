"""fall.py: what falls from the sky, for the living scene (tools/ink.py): rain in straight strokes, its splashes, drips from an edge, snow.

    fall.rain(scene, eye)                  strokes that one sees where a light reaches them, and hardly anywhere else
    fall.splashes(scene, spots)            a small crown on each spot where a drop can land; land() finds the spots
    fall.snow(scene, eye)

Every stroke is one thin leaf. A geometry node puts it where it is at this moment, turned to the eye and never thinner than a pixel; the cloud of
drops goes along with the eye, but each drop falls through a world that stands still.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import ink
from ink import Net, Wire
from mathutils import Vector


def _leaves(name, count, box, corners, seed, spots=None, whole=False):
    """`count` leaves of len(corners) points each. Every point knows its drop's place ("home"), its own corner ("corner") and a number of its drop ("mine")."""
    chance = random.Random(seed)
    points, faces, homes, own, mine = [], [], [], [], []
    many = len(corners)
    for k in range(count):
        home = spots[k] if spots else [chance.uniform(-b, b) for b in box]
        number = [chance.random() for _ in range(3)]
        first = len(points)
        points += [tuple(home)] * many
        homes += [c for _ in range(many) for c in home]
        mine += [c for _ in range(many) for c in number]
        own += [c for corner in corners for c in corner]
        faces += [tuple(range(first, first + many))] if whole else [tuple(first + n for n in range(a, a + 4)) for a in range(0, many, 4)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    for word, values in (("home", homes), ("corner", own), ("mine", mine)):
        mesh.attributes.new(word, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", values)
    return mesh


def _moved(mesh, scene, eye, tree_name, work):
    """An object whose points go where `work(net, take, clock, look)` says."""
    tree = bpy.data.node_groups.new(tree_name, "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    net = Net(tree)
    start, end, move = net.node("NodeGroupInput"), net.node("NodeGroupOutput"), net.node("GeometryNodeSetPosition")

    def take(name):
        node = net.node("GeometryNodeInputNamedAttribute", data_type="FLOAT_VECTOR")
        node.inputs["Name"].default_value = name
        return Wire(net, node.outputs[0], True)

    clock = Wire(net, net.node("GeometryNodeInputSceneTime").outputs["Seconds"])
    info = net.node("GeometryNodeObjectInfo", transform_space="ORIGINAL")
    info.inputs["Object"].default_value = eye
    place = work(net, take, clock, Wire(net, info.outputs["Location"], True))
    tree.links.new(start.outputs["Geometry"], move.inputs["Geometry"])
    net.join(place, move.inputs["Position"])
    tree.links.new(move.outputs[0], end.inputs[0])
    thing = bpy.data.objects.new(mesh.name, mesh)
    thing.visible_shadow = False
    thing.modifiers.new("falls", "NODES").node_group = tree
    scene.collection.objects.link(thing)
    return thing


def _lit(net, n, point, gain, even):
    """How light a drop is: every lamp near it, the far light, the even light of the night. Water throws a lamp's light on, so it is seen from all sides."""
    seen = n["mist"] * even
    for name in ink.Night.one.lamps:
        far = net.high(net.length(n[name + " place"] - point), 0.35)
        end = net.clip(1.0 - (far / (n[name + " reach"] * 1.5)) ** 4.0)
        seen = seen + n[name + " energy"] * gain * end * end / (far ** 1.35) * Vector(ink.WARM)
    if ink.Night.one.far:
        seen = seen + n["far light"] * (0.05 * gain / 0.16) + n["far above"] * 0.5
    return seen


def wet_light(name, much, gain=0.16, even=1.4, dark=0.0):
    """The material of water in the air."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material, net = ink._empty(name)
    material.use_backface_culling = False
    n = net.call(ink.Night.one.tree)
    point, see, far = ink._spot(net)
    air = net.call(ink.Night.one.air, point=point, see=see, far=far)
    seen = _lit(net, n, point, gain, even)
    bright = net.most(seen)
    share = net.clip(much * net.step(0.004, 0.20, bright) + dark) * (1.0 - 0.85 * air["veil"]) * net.step(0.25, 0.9, far)
    return ink._soft(material, net, seen * (1.0 - air["veil"]) + air["air"], share)


def rain(scene, eye, count=5200, box=(9.0, 9.0, 5.5), speed=8.5, wind=(1.1, 0.35), long=0.34, wide=0.0016, pixels=1.15, much=0.85, seed=3, name="rain", **about):
    """`box`: half its sides. `long`: metres of a stroke, `wide`: its width near by; farther off it is never thinner than `pixels` of a picture 1080 high."""
    falls = Vector((*wind, -speed))
    along = falls.normalized()
    corners = [(-1, 0, 0), (1, 0, 0), (1, 1, 0), (-1, 1, 0)]
    mesh = _leaves(name, count, box, corners, seed)
    mesh.materials.append(wet_light("ink " + name, much, **about))

    def work(net, take, clock, look):
        home, corner, mine = take("home"), take("corner"), take("mine")
        side, end, _z = net.split(corner)
        a, _b, _c = net.split(mine)
        size = Vector(box) * 2.0
        off = net.three("WRAP", home + clock * (0.90 + 0.2 * a) * falls - look, Vector(box), -1.0 * Vector(box))
        place = look + off
        view = net.length(off)
        across = net.unit(net.cross(Vector(along), off))
        width = net.high(wide, view * ink.PIXEL * pixels)
        return place + ((end - 0.5) * long * (0.7 + 0.6 * a)) * Vector(along) + across * (side * width * 0.5)

    return _moved(mesh, scene, eye, name, work)


def land(scene, count, box, seed=7, top=9.0, keep=None):
    """Spots where a drop lands: a ray straight down from `top` onto whatever is there. box: (x low, x high, y low, y high)."""
    bpy.context.view_layer.update()
    depths, chance, spots = bpy.context.evaluated_depsgraph_get(), random.Random(seed), []
    for _ in range(count):
        x, y = chance.uniform(box[0], box[1]), chance.uniform(box[2], box[3])
        hit, place, normal, _face, item, _m = scene.ray_cast(depths, Vector((x, y, top)), Vector((0, 0, -1)), distance=top + 6.0)
        if hit and normal.z > 0.35 and (keep is None or keep(item, place)):
            spots.append(tuple(place))
    return spots


def splashes(scene, eye, spots, high=0.045, beat=0.55, life=0.13, much=0.95, name="splashes", **about):
    """On each spot, every `beat` seconds or so, a small crown for `life` seconds: four strokes that fly out, and a flat ring."""
    corners = []
    for k in range(4):                                           # a stroke: (its way round, how far along it, which side); z tells strokes from the ring
        turn = k * math.tau / 4 + 0.6
        corners += [(turn, 0.0, -1), (turn, 0.0, 1), (turn, 1.0, 1), (turn, 1.0, -1)]
    for k in range(14):                                          # the ring, in pieces
        one, two = k * math.tau / 14, (k + 1) * math.tau / 14
        corners += [(one, 0.0, 2), (two, 0.0, 2), (two, 1.0, 2), (one, 1.0, 2)]
    mesh = _leaves(name, len(spots), None, corners, 5, spots)
    mesh.materials.append(wet_light("ink " + name, much, **about))

    def work(net, take, clock, look):
        home, corner, mine = take("home"), take("corner"), take("mine")
        turn, end, kind = net.split(corner)
        a, b, c = net.split(mine)
        t = clock / (beat * (0.7 + 0.6 * b)) + a
        age = (t - net.floor(t)) * beat * (0.7 + 0.6 * b) / life                              # 0 to 1 while it is there
        there = (age < 1.0) * 1.0
        jump = net.floor(t)
        shift = net.pack(net.one("SINE", jump * 12.9 + a * 40.0), net.one("SINE", jump * 78.2 + b * 40.0), 0.0) * 0.035
        size = (0.6 + 0.8 * c) * high
        round_ = net.pack(net.one("COSINE", turn), net.one("SINE", turn), 0.0)
        near = net.length(look - home)
        thin = net.high(0.0011, near * ink.PIXEL * 1.0)
        out = size * (0.25 + 1.0 * age)
        foot = round_ * (out * 0.75) + net.pack(0.0, 0.0, size * 1.1 * age * (1.0 - age) * 2.2)
        tip = round_ * (out * 1.25) + net.pack(0.0, 0.0, size * (0.45 + 2.6 * age * (1.0 - age)))
        across = net.unit(net.cross(tip - foot, look - home))
        stroke = net.mix(foot, tip, end) + across * (kind * thin * 0.5)
        ring = round_ * (size * (0.30 + 0.95 * age) + end * thin * 1.5 * (1.0 - age)) + net.pack(0.0, 0.0, 0.004)      # it thins out as it widens
        spot = net.mix(stroke, ring, (kind > 1.5) * 1.0)
        return home + shift + spot * there + net.pack(0.0, 0.0, (there - 1.0) * 30.0)

    return _moved(mesh, scene, eye, name, work)


def drips(scene, eye, spots, fall=3.2, beat=1.7, name="drips", much=0.95, **about):
    """From each spot a drop comes loose every `beat` seconds or so and falls, faster and faster."""
    corners = [(-1, 0, 0), (1, 0, 0), (1, 1, 0), (-1, 1, 0)]
    mesh = _leaves(name, len(spots), None, corners, 9, spots)
    mesh.materials.append(wet_light("ink " + name, much, **about))

    def work(net, take, clock, look):
        home, corner, mine = take("home"), take("corner"), take("mine")
        side, end, _z = net.split(corner)
        a, b, _c = net.split(mine)
        every = beat * (0.5 + b)
        t = clock / every + a
        age = (t - net.floor(t)) * every
        down = 4.905 * age * age
        there = (down < fall) * 1.0
        long = net.high(0.02, 9.81 * age / 40.0)
        place = home - net.pack(0.0, 0.0, down)
        off = place - look
        across = net.unit(net.cross(Vector((0, 0, 1)), off))
        return place + net.pack(0.0, 0.0, end * long) + across * (side * 0.5 * net.high(0.003, net.length(off) * ink.PIXEL * 1.2)) + net.pack(0.0, 0.0, (there - 1.0) * 60.0)

    return _moved(mesh, scene, eye, name, work)


def snow(scene, eye, count=16000, box=(9.0, 9.0, 5.0), speed=0.9, wind=(0.35, 0.12), size=0.0062, much=0.95, seed=4, name="snow", **about):
    """Flakes that sail down and swing a little from side to side. Each is a clump with seven uneven corners, never a square."""
    corners = [(math.cos(k * math.tau / 7) * r, math.sin(k * math.tau / 7) * r, 0) for k, r in enumerate((1.05, 0.82, 1.0, 0.74, 1.1, 0.86, 0.95))]
    mesh = _leaves(name, count, box, corners, seed, whole=True)
    mesh.materials.append(wet_light("ink " + name, much, **about))

    def work(net, take, clock, look):
        home, corner, mine = take("home"), take("corner"), take("mine")
        x, y, _z = net.split(corner)
        a, b, c = net.split(mine)
        swing = net.pack(net.one("SINE", clock * (1.1 + a) + b * 40.0), net.one("SINE", clock * (0.9 + b) + c * 40.0), 0.0) * 0.16
        off = net.three("WRAP", home + clock * (0.75 + 0.5 * a) * Vector((*wind, -speed)) + swing - look, Vector(box), -1.0 * Vector(box))
        right = net.unit(net.cross(off, Vector((0, 0, 1))))
        up = net.unit(net.cross(right, off))
        half = net.high(size * (0.45 + 0.75 * c), net.length(off) * ink.PIXEL * 0.9)
        turn = clock * (b - 0.5) * 2.0 + a * 6.0
        co, si = net.one("COSINE", turn), net.one("SINE", turn)
        return look + off + right * ((x * co - y * si) * half * 0.75) + up * ((x * si + y * co) * half * 0.75)

    return _moved(mesh, scene, eye, name, work)


def snowfall(scene, eye, about):
    """Three depths of snow, so that the air is full of it: a few flakes close by, the many round the lanterns, and the grain of the far ones before the dark."""
    fallen = (("snow", {"count": 9000, "box": (5.0, 5.0, 3.4), "size": 0.0052}),
              ("snow behind it", {"count": 26000, "box": (13.0, 13.0, 7.0), "size": 0.0080, "seed": 9, "much": 0.9}),
              ("snow far off", {"count": 24000, "box": (42.0, 42.0, 15.0), "size": 0.0130, "seed": 14, "much": 0.75, "speed": 1.1}))
    for name, plain in fallen:
        snow(scene, eye, **{"name": name, "gain": 0.30, "even": 5.5, **plain, **about.get(name, {})})
