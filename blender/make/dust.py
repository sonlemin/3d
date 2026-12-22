"""dust: what falls from the far pier while a nest sobs in it. Three chips of stone, letters a, b and c.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/dust.py -- dust_a dust_b dust_c

What it does in the game: for 40 s chips drop from the ledge of the wall, 2.2 s down to the deck, and say where the nest
sits. How it is held together: not at all, that is the point. Each is a flake, 18 cm long, as it splits off a block: one
large flat face, where it broke loose, that flashes when it turns to the lantern; a back in a few steep planes that
stays darker; and an edge all round with no thickness. a is a splinter, broken off askew at the top (with a point there
it looked like a small flame as it fell), b a broad piece whose back broke off in two
layers, c has a hollow side where another chip sat. They stand on edge, the flat face toward -y.
"""
import pathlib
import sys

import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools")]
import kit
import shape

# Centimetres. edge: the outline as one looks at the flat face, counter-clockwise: x, z, and how far a corner is bent
# back: a small plane beside the large one, where the corner broke off later. Only a corner that stands out can bend.
# back: points of the back: x, z, and how thick the chip is there; lines: the ridges between them.
CHIPS = {
    "a": {"edge": [(-2.9, -8.9, 0), (1.6, -8.1, 0), (4.0, -2.4, 1.1), (2.9, 2.0, 0), (3.7, 8.9, 0), (0.1, 7.1, 0), (-1.2, 3.2, 0), (-3.7, -1.2, 0)],
          "back": [(-0.7, -5.2, 1.9), (0.4, -0.9, 2.8), (0.9, 4.1, 1.5)], "lines": [(0, 1), (1, 2)]},
    "b": {"edge": [(-6.8, -6.9, 1.4), (-1.2, -8.7, 0), (6.9, -5.0, 0), (7.6, 2.1, 0), (2.9, 3.9, 0), (3.3, 8.6, 0), (-4.6, 7.2, 0), (-7.9, 1.0, 0)],
          "back": [(-2.2, -5.3, 2.5), (2.6, -0.9, 3.0), (5.2, -1.0, 2.2), (-3.5, -4.1, 1.2), (1.5, 0.5, 1.5), (-1.3, 4.2, 1.2)], "lines": [(0, 1), (1, 2), (3, 4), (4, 5)]},
    "c": {"edge": [(-6.7, -8.8, 0), (0.8, -7.3, 0), (6.5, -5.8, 0), (6.9, -0.9, 1.3), (3.9, 3.2, 0), (2.7, 8.8, 0), (-0.6, 6.0, 0), (-1.6, 0.6, 0), (-3.7, -3.6, 0)],
          "back": [(1.2, 4.6, 1.6), (2.6, -1.6, 2.8), (-1.2, -5.3, 1.7)], "lines": [(0, 1), (1, 2)]},
}


def flake(edge, back, lines):
    """The closed solid between a flat face and a back; both end in the same edge."""
    chip, count = bmesh.new(), len(edge)
    rim = [chip.verts.new((x, bent, z)) for x, z, bent in edge]
    bends = [((i - 1) % count, (i + 1) % count) for i in range(count) if edge[i][2]]  # where a bent corner's plane begins
    rise = [(i, count + min(range(len(back)), key=lambda k: (x - back[k][0]) ** 2 + (z - back[k][1]) ** 2)) for i, (x, z, _bent) in enumerate(edge)]
    for deep, cuts in (([], bends), (back, [(count + i, count + j) for i, j in lines] + rise)):  # the back rises from every corner
        spots = [Vector((x, z)) for x, z, _y in list(edge) + list(deep)]
        made = rim + [chip.verts.new((x, y, z)) for x, z, y in deep]
        points, _edges, faces, *_from = delaunay_2d_cdt(spots, cuts, [list(range(count))], 1, 1e-4)
        if len(points) != len(spots):
            raise RuntimeError("two lines of a chip cross")
        for face in faces:
            chip.faces.new([made[i] for i in face])
    middle = [(min(v.co[k] for v in chip.verts) + max(v.co[k] for v in chip.verts)) / 2.0 for k in range(3)]
    for v in chip.verts:
        v.co = (v.co - Vector(middle)) / 100.0
    return chip


def build(name):
    collection = kit.start(name, reference=False)
    whole = shape.put(collection, flake(**CHIPS[name[-1]]), name, "stone_dust")
    kit.unwrap(whole, grain="z")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["dust_a", "dust_b", "dust_c"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
