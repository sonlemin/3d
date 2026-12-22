"""Worked example 1: deck planks, from an empty scene to a checked file and its pictures.

    blender --background --factory-startup --python blender/examples/make_plank.py -- plank_a plank_b plank_c

It shows the way of working the brief asks for. The shape comes from a few named numbers and a seed for each
variant. Big forms first (hewn faces, a wandering edge), then the few marks that tell its story (splits, a
broken corner, a knot, hand-made nails). Marks are deep and wide on purpose: they must survive a dim lantern
from 1.6 m up and lines drawn over them. Every part is a closed solid.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit

LONG, WIDE, THICK = 5.0, 0.5, 0.08  # metres: x, y, z
BITES = 17          # adze bites along the plank: each leaves a shallow hollow with a ridge at either side
HOLLOW = 0.013      # how deep a bite goes: 13 mm, about four times a real one, so its faces take light apart
VARIANTS = {
    # seed; splits (end, y, length, width); the broken corner (end, side); knots (x, y, radius)
    "plank_a": {"seed": 3, "splits": [(-1, 0.07, 0.70, 0.030), (1, -0.11, 0.42, 0.022)], "corner": (1, 1), "knots": [(0.85, -0.06, 0.035)]},
    "plank_b": {"seed": 11, "splits": [(1, 0.05, 1.05, 0.034)], "corner": (-1, 1), "knots": [(-1.40, 0.09, 0.045), (-1.22, -0.10, 0.022)]},
    "plank_c": {"seed": 27, "splits": [(-1, -0.12, 0.50, 0.026), (-1, 0.13, 0.28, 0.020), (1, 0.02, 0.36, 0.024)], "corner": (1, -1), "knots": []},
}


def sections(chance):
    """The plank's cross-sections, end to end: rings of ten points, each inside the box."""
    half, top = WIDE / 2.0, THICK / 2.0
    step = LONG / BITES
    spots, rings = [], []
    for bite in range(BITES):  # a ridge, then the bottom of the hollow, a little off its middle
        start = -LONG / 2.0 + bite * step
        spots.append((start if bite == 0 else start + chance.uniform(-0.05, 0.05), 0.0))
        spots.append((start + step * chance.uniform(0.38, 0.62), chance.uniform(0.6, 1.0) * HOLLOW))
    spots.append((LONG / 2.0, 0.0))
    spots[0], spots[-1] = (-LONG / 2.0, 0.003), (LONG / 2.0, 0.003)  # never a row of points on one straight line
    left, right, ridge = 0.0, 0.0, chance.uniform(-0.07, 0.07)
    for x, deep in spots:
        left = min(0.030, max(0.0, left + chance.uniform(-0.012, 0.012)))  # the edges wander in, never out
        right = min(0.030, max(0.0, right + chance.uniform(-0.012, 0.012)))
        ridge = min(0.10, max(-0.10, ridge + chance.uniform(-0.03, 0.03)))
        if abs(x) == LONG / 2.0:
            left = right = 0.0
        a, b, edge = -half + left, half - right, chance.uniform(0.014, 0.026)
        other = deep * chance.uniform(0.2, 0.9)  # the two rows of bites do not match
        rings.append([Vector((x, a, -top + 0.012)), Vector((x, a + 0.012, -top)), Vector((x, b - 0.012, -top)), Vector((x, b, -top + 0.012)),
                      Vector((x, b, top - edge)), Vector((x, b - edge * 0.9, top - other * 0.6)), Vector((x, (ridge + b) / 2.0, top - other)),
                      Vector((x, ridge, top - min(deep, other) * 0.35)), Vector((x, (a + ridge) / 2.0, top - deep)),
                      Vector((x, a + edge * 0.9, top - deep * 0.6)), Vector((x, a, top - edge))])
    return rings


def solid(rings):
    """A closed solid through the rings."""
    shape = bmesh.new()
    made = [[shape.verts.new(p) for p in ring] for ring in rings]
    count = len(rings[0])
    for a, b in zip(made, made[1:]):
        for k in range(count):
            shape.faces.new((a[k], b[k], b[(k + 1) % count], a[(k + 1) % count]))
    shape.faces.new(made[0])
    shape.faces.new(list(reversed(made[-1])))
    bmesh.ops.triangulate(shape, faces=shape.faces)  # bent faces make a boolean leave fins with no thickness
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def prism(points, low, high):
    """An upright solid over an outline given as (x, y) points."""
    shape = bmesh.new()
    under, over = [shape.verts.new((x, y, low)) for x, y in points], [shape.verts.new((x, y, high)) for x, y in points]
    shape.faces.new(under)
    shape.faces.new(over)
    for k in range(len(points)):
        n = (k + 1) % len(points)
        shape.faces.new((under[k], under[n], over[n], over[k]))
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def as_object(shape, name, collection, material):
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    made = bpy.data.objects.new(name, mesh)
    mesh.materials.append(kit.material(material))
    collection.objects.link(made)
    return made


def build(name):
    about = VARIANTS[name]
    chance = random.Random(about["seed"])
    collection = kit.start(name)
    plank = as_object(solid(sections(chance)), name, collection, "wood_deck")
    for end, y, long, wide in about["splits"]:  # a split runs in from the end and closes to nothing, with a kink
        x0, x1, x2 = end * (LONG / 2.0 + 0.03), end * (LONG / 2.0 - long * 0.55), end * (LONG / 2.0 - long)
        lean = chance.uniform(-0.03, 0.03)
        kit.cut(plank, as_object(prism([(x0, y - wide / 2), (x1, y - wide * 0.3 + lean), (x2, y + lean * 1.6), (x1, y + wide * 0.35 + lean), (x0, y + wide / 2)], -0.1, 0.1),
                                  "split", collection, "wood_deck"))
    end, side = about["corner"]
    bite = as_object(prism([(-0.15, -0.09), (0.02, -0.12), (0.13, -0.02), (0.15, 0.12), (-0.12, 0.14)], -0.1, 0.1), "corner", collection, "wood_deck")
    bite.matrix_world = Matrix.Translation((end * (LONG / 2.0 + 0.02), side * (WIDE / 2.0 + 0.05), 0.03)) @ Matrix.Rotation(math.radians(24.0 * side), 4, "X") @ Matrix.Rotation(math.radians(38.0), 4, "Z")
    kit.cut(plank, bite)
    for x, y, radius in about["knots"]:  # a knot that fell out: a six-sided hole
        ring = [(x + radius * 1.3 * math.cos(math.tau * k / 6 + 0.3), y + radius * math.sin(math.tau * k / 6 + 0.3)) for k in range(6)]
        kit.cut(plank, as_object(prism(ring, -0.1, 0.1), "knot", collection, "wood_deck"))
    kit.unwrap(plank, grain="x")
    parts = [plank]
    for x in (-2.375, 2.375):  # over each side beam: two hand-made nails, square and a little turned, driven flush
        for y in (-0.14, 0.12):
            nail = bmesh.new()
            bmesh.ops.create_cone(nail, cap_ends=True, segments=4, radius1=0.024, radius2=0.017, depth=0.016)
            turn = Matrix.Translation((x + chance.uniform(-0.04, 0.04), y, THICK / 2.0 - 0.0085)) @ Matrix.Rotation(chance.uniform(0.0, 1.5), 4, "Z")
            bmesh.ops.transform(nail, matrix=turn, verts=nail.verts)
            parts.append(as_object(nail, "nail", collection, "iron"))
            kit.unwrap(parts[-1], grain="x")
    kit.join(parts, name)
    return kit.finish(name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or ["plank_a"]]
    sys.exit(0 if all(good) else 1)
