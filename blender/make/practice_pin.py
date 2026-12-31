"""practice_pin: the trapdoor's own toggle to strike once before the night, in a frame a carpenter nails together out of two plank ends.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/practice_pin.py -- build

Two ends of the trapdoor's tarred boards lie on the landing with an open slot between them, as wide as the slot before the trapdoor (12.5 cm). Two short battens hold them.
From each batten comes a tarred rope along the slot, and the two eyes lie one on the other round the pin: it joins the two ropes, here as there. So the blow
learned here is the blow used later: the same pale head with the same red band (make/strike_head.py), its struck end 20 cm above the ground, in the same eyes.

What the game does: it drives the part `pin` 12 cm down (the red band is gone then and the head stands 2 cm over the boards) and lifts it again. The boards are 6 cm thick, so the
foot goes on into the ground: at (-2.75, -0.8) there is a joint between two courses of the pier's stones, 38 cm deep.

After real things. A peg that is struck and holds a rope: "Wooden stake holding guy rope", public domain
(https://commons.wikimedia.org/wiki/File:Wooden_stake_holding_guy_rope.jpg): the loop lies low, its end is knotted; the bare wood of the head is beaten to
threads. Ropes held by loose pins: "Knotted-sheets" (https://commons.wikimedia.org/wiki/File:Knotted-sheets.jpg) and the schooner
C. A. Thayer (https://commons.wikimedia.org/wiki/File:Ropes,_C.A._Thayer_(ship,_1895)_-_Hyde_Street_Pier_-_San_Francisco,_CA_-_DSC02189.jpg), both CC0.
Wood and rope: "Modular Wooden Pier" by Rico Cilliers (https://polyhaven.com/a/modular_wooden_pier), iron: "Rust Coarse 01"
(https://polyhaven.com/a/rust_coarse_01), Poly Haven, CC0.

Local axes: x along the slot, y away from the one who strikes, z 0 the ground; the pin stands at x 0, y 0.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import boards
import bpy
import kit
import numpy as np
import real_traps
import shape
import strike_head
import trapdoor
from mathutils import Matrix, Vector

NAME = "practice_pin"
LEFT, RIGHT, SLOT, WIDE, THICK = -0.50, 0.182, 0.0625, 0.200, 0.060      # the boards: from x to x, half the slot, how wide and thick one is
FOOT = -0.015                                                             # the pin's foot, its origin: as in the trapdoor
LOOPS = (0.0155, 0.0425)                                                  # how high the two eyes lie: in the slot, one on the other, below the red wool
TOP, NECK, BATTENS = 0.200, 0.118, (-0.325, 0.150)                        # the struck end; where an eye is bound together; the battens


def splinters(chance, y0, y1):
    """The end where the board broke, to cut away: it tore along its grain, in steps, with one long tongue; above and below not at the same places."""
    spots, y = [], y0 - 0.03
    while y < y1 + 0.03:
        spots.append(y)
        y += chance.choice((0.007, 0.012, 0.024, 0.036)) * chance.uniform(0.8, 1.2)
    spots.append(y1 + 0.03)
    tongue, now, ends = chance.uniform(y0 + 0.05, y1 - 0.05), 0.05, []
    for k, y in enumerate(spots):
        now = min(0.105, max(0.012, now + chance.uniform(-0.034, 0.034)))
        ends.append(LEFT + now - 0.055 * max(0.0, 1.0 - abs(y - tongue) / 0.045))
    rows = [[(LEFT - 0.14, y1 + 0.03, z), (LEFT - 0.14, y0 - 0.03, z)] + [(x + lean * chance.uniform(0.0, 1.6), y + chance.uniform(-0.002, 0.002) * (0 < k < len(spots) - 1), z) for k, (x, y) in enumerate(zip(ends, spots))]
            for z, lean in ((-0.03, 0.030), (THICK + 0.03, -0.012))]
    made = shape.solid([[Vector(p) for p in row] for row in rows])
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    material, u0, u1, v0, v1 = real_traps.patch("deck", 6, 0.6)
    layer = made.loops.layers.uv.new("UVMap")
    for face in made.faces:
        for loop in face.loops:
            _x, y, z = loop.vert.co
            loop[layer].uv = (u0 + 0.05 + z, v0 + (v1 - v0) * 0.5 + (y - y0) * 0.4)
    mesh = bpy.data.meshes.new("splinters")
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(material)
    tool = bpy.data.objects.new("splinters", mesh)
    bpy.context.scene.collection.objects.link(tool)
    return tool


def folded(item):
    """The scan has little photograph for the long sides of a board: pressed to 8 cm and seen from 1 m they showed upright streaks. The top's photograph is folded over the edge on to them,
    mirrored, so the grain runs along them and meets the top's at the edge."""
    made = bmesh.new()
    made.from_mesh(item.data)
    layer, place = made.loops.layers.uv.active, item.matrix_world
    turn = place.to_3x3()
    spots, marks, much = [], [], []
    for face in made.faces:
        if (turn @ face.normal).normalized().z > 0.9:
            for loop in face.loops:
                x, y, _z = place @ loop.vert.co
                spots.append((x, y, 1.0))
                marks.append(tuple(loop[layer].uv))
                much.append(math.sqrt(face.calc_area()))
    much = np.array(much)[:, None]
    flat = np.linalg.lstsq(np.array(spots) * much, np.array(marks) * much, rcond=None)[0]
    high = max((place @ v.co).z for v in made.verts)
    for face in made.faces:
        way = (turn @ face.normal).normalized().y
        if abs(way) > 0.6:
            for loop in face.loops:
                x, y, z = place @ loop.vert.co
                loop[layer].uv = np.array((x, y - math.copysign(high - z, way), 1.0)) @ flat
    made.to_mesh(item.data)
    made.free()


def build():
    collection = kit.start(NAME, reference=False)
    m, chance = real_traps.Made(5, collection), random.Random(7)
    move = real_traps.move
    # the two ends of deck boards, the slot between them
    for k, s in enumerate((-1.0, 1.0)):
        y = s * (SLOT + WIDE / 2.0)
        long = RIGHT - LEFT + 0.02 * (k == 0)
        item = m.board((2, 7)[k], long, WIDE + 0.006 * k, THICK, move((LEFT + RIGHT) / 2.0 - 0.01 * (k == 0), y, THICK / 2.0), triangles=205)
        item.vertex_groups.clear()
        folded(item)
        kit.cut(item, splinters(chance, y - WIDE / 2.0, y + WIDE / 2.0), 0.35)
    # the battens that hold them, nailed
    for k, (x, turn) in enumerate(((BATTENS[0], 2.0), (BATTENS[1], -1.5))):
        by = move(x, 0.0, 0.0) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        half = SLOT + WIDE - (0.018, 0.030)[k]
        m.beam((0.0, -half, THICK + 0.0205), (0.0, half - 0.012, THICK + 0.0205), 0.056, 0.043, (1, 4)[k], triangles=84, by=by)
        for y in (-0.196, -0.098, 0.090, 0.188):
            m.nail(by @ Vector((chance.uniform(-0.012, 0.012), y + chance.uniform(-0.01, 0.01), THICK + 0.0425)), (0.0, 0.0, 1.0), 0.024, 14)
    # the two ropes: made fast round a batten over the slot, down into it, an eye round the pin, drawn long by the pull; a loose end
    for k, (x, z) in enumerate(((BATTENS[0], LOOPS[0]), (BATTENS[1], LOOPS[1]))):
        s = -1.0 if k == 0 else 1.0
        m.wound((x, 0.0, THICK + 0.0205), (0.0, 1.0, 0.0), (0.029, 0.0225), 0.026, 2 if k else 3, corner=0.016, step=0.045, roll=0.0)
        neck = s * (NECK if k == 0 else 0.100)
        half = lambda w: [(neck, w * 0.004, z), (neck * 0.75, w * 0.020, z), (s * 0.045, w * 0.034, z), (0.0, w * 0.0395, z), (-s * 0.028, w * 0.028, z)]
        m.rope([*half(1.0), (-s * 0.0395, 0.0, z), *half(-1.0)[::-1]], 0.026)
        m.wound((neck + s * 0.004, 0.0, z), (1.0, 0.0, 0.0), (0.013, 0.017), 0.011, 3, step=0.028, sides=4)
        start = x - s * 0.036
        m.rope([(start, 0.004 * s, THICK + 0.030), (start - s * 0.006, 0.002, THICK - 0.004), (start - s * 0.045, 0.0, z + 0.004), (neck, 0.0, z)] if k == 0 else [(x - 0.036, 0.004, THICK + 0.026), (x - 0.034, 0.002, THICK - 0.006), (neck, 0.0, z)], 0.028, 0.03)
    # their ends: one lies on the near board and over its edge on the ground, one is thrown over the far board; each has a knot, so that it does not come apart
    one = [(-0.352, -0.036, 0.118), (-0.395, -0.060, 0.096), (-0.440, -0.120, 0.0945), (-0.400, -0.190, 0.0945), (-0.315, -0.212, 0.0945), (-0.235, -0.205, 0.0945), (-0.180, -0.228, 0.093), (-0.155, -0.262, 0.066),
           (-0.150, -0.274, 0.030), (-0.128, -0.292, 0.0145), (-0.080, -0.318, 0.0145), (-0.010, -0.322, 0.0145)]
    two = [(0.121, 0.034, 0.118), (0.094, 0.080, 0.0955), (0.020, 0.150, 0.0945), (-0.070, 0.178, 0.0945), (-0.150, 0.150, 0.0945), (-0.205, 0.170, 0.0945), (-0.232, 0.220, 0.094), (-0.240, 0.256, 0.070), (-0.243, 0.270, 0.032),
           (-0.262, 0.292, 0.0145), (-0.300, 0.318, 0.0145)]
    for path in (one, two):
        path[:] = [(x, y + math.copysign(0.0165 if abs(y) > 0.05 else 0.0, y), z - (0.020 if z > 0.05 else 0.008 if z > 0.02 else 0.0)) for x, y, z in path]
        m.rope(path, 0.027, 0.040, sides=6)
        a, b = Vector(path[-2]), Vector(path[-1])
        way = (b - a).normalized()
        m.wound(b - way * 0.012 + Vector((0.0, 0.0, 0.004)), way, (0.011, 0.011), 0.021, 2, step=0.03)
    for item in m.items:
        trapdoor.tarred(item)
    whole = kit.join(m.items, NAME)
    base.settle(whole)
    trapdoor.calm(whole)
    # the pin itself: the trapdoor's
    place, neck = Matrix.Translation, TOP - strike_head.HEAD - strike_head.WOOL
    peg = kit.join([*strike_head.peg(collection, zoom=1.5, by=place((0.0, 0.0, TOP))),
                    strike_head.shank(collection, [(neck + 0.006, 0.038), (neck - 0.006, 0.0265), (0.005, 0.0250), (FOOT, 0.0215)], zoom=1.5, by=place((0.0, 0.0, 0.0)))], "pin")
    base.settle(peg)
    peg.data.transform(Matrix.Translation((0.0, 0.0, -FOOT)))
    peg.location = (0.0, 0.0, FOOT)
    for item in (whole, peg):
        for old in list(item.users_collection):
            old.objects.unlink(item)
        collection.objects.link(item)
    print("practice_pin: %d and %d triangles" % tuple(sum(len(f.vertices) - 2 for f in item.data.polygons) for item in (whole, peg)))
    kit.export(NAME)
    return kit.check(NAME)


if __name__ == "__main__" and "--" in sys.argv:
    sys.exit(0 if build() else 1)
