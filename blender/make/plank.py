"""plank_a, plank_b and plank_c: the deck, which the warden looks at all night.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/plank.py -- plank_a plank_b plank_c

What it does in the game: eight of them lie across the two side beams of a section, and the black slots between them are
the count of its strength, so nothing reaches out into a slot. How it is held: by its weight and by hand-made nails, two
or three over each side beam, square heads, driven home.

How it got its shape: hewn along the grain with few long strokes, then trodden for years. The feet come and go along the
bridge, so they wore the middle of each plank: its strokes are gone there and both edges are trodden down into broad slopes.

Why the strokes run along the plank: the lantern hangs right under the eye, so a plane that turns toward or away from the
warden is told from the flat wood, and one that turns to the left or right is not, there in the middle of the deck. A
slope of 25 to 38 degrees that looks away from the lantern goes black 2 to 3 m ahead: every stroke and every trodden
edge is a bright plane from one side and a dark one from the other. The game turns every second plank half round.

Why the long sides are dark: from the height of the eye the black between two planks is hidden after the third slot, and
what one sees in the slot is the next plank's side. In the deck's pale wood it was brighter than the deck, and the slots
ended there. In the beams' dark wood every slot goes on being a dark line. The same holds for cracks and torn edges.

Local axes: x along the plank, y across, z up. "Near" is -y and "far" is +y.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

HALF_LONG, HALF_WIDE, HALF_HIGH = 2.5, 0.25, 0.04  # metres: x, y, z
NEAR, FAR, LEFT, RIGHT = -1, 1, -1, 1
TOP = shape.Face((0, 0, HALF_HIGH), (0, 0, 1), (1, 0, 0))      # across it: toward -y
UNDER = shape.Face((0, 0, -HALF_HIGH), (0, 0, -1), (1, 0, 0))  # across it: toward +y

VARIANTS = {
    # Every cut by hand. Places are (x, y) in metres on the top, depths in metres, slopes in degrees.
    # arris, wane, trodden, low: cuts along an edge: side, slope, [(x, depth) ...].
    # cracks: [(x, y, half width, depth) ...], closed at both ends; what stands beyond x 2.5 opens the plank's end.
    # under: strokes across the underside: x, depth, how far the chip ran, to which side, lean, deeper to the far side.
    "plank_a": {  # the split one: a drying crack runs from its left end through a nail to a knot, and the tongue beside it broke off short
        "seed": 3,
        "outline": [(-2.5, .000, .004), (-1.5, .008, .000), (-.2, .002, .007), (1.2, .009, .003), (2.5, .002, .000)],  # x, how far the near and the far edge wander in
        "skew": ((.000, .000), (.000, .007)),  # how far the near and the far corner of the left and the right end are sawn in
        "arris": [(NEAR, 42, [(-2.6, .007), (-1.2, .010), (.9, .007), (2.6, .010)]), (FAR, 40, [(-2.6, .010), (-.6, .007), (1.0, .010), (2.6, .006)])],
        # trodden down by feet, gently and at the very edge steeply
        "trodden": [(NEAR, 19, [(-.72, -.001), (-.27, .022), (.20, .029), (.64, -.001)]), (NEAR, 38, [(-.55, -.001), (-.18, .026), (.16, .033), (.48, -.001)]),
                    (FAR, 21, [(-.62, -.001), (-.14, .028), (.30, .024), (.76, -.001)]), (FAR, 40, [(-.42, -.001), (-.05, .032), (.27, .026), (.54, -.001)])],
        "low": [(NEAR, 48, [(-2.6, .008), (-1.55, .015), (-.70, .006), (.45, .013), (1.30, .005), (2.0, .017), (2.6, .009)]), (FAR, 52, [(-2.6, .012), (-1.9, .006), (-.95, .016), (.20, .007), (1.55, .015), (2.6, .006)])],
        "worn": (-.02, .74, .008, 4),  # the hollow the feet left: middle, half length, depth, lean
        # long strokes along an edge: side, where it ran in, where the chip broke off, depth there, slope, slope of the end
        "hewn": [(NEAR, -2.12, -.98, .034, 21, 48), (NEAR, 2.28, 1.44, .027, 27, 55), (FAR, -.92, -1.68, .029, 25, 50)],
        # strokes that left the wood over an edge: ran in, ran out, depth there, the slopes to the left and to the right of its way
        "strokes": [((.86, -.08), (1.80, .27), .031, 24, 44)],
        "under": [(-1.35, .012, .34, 1, 8, .02), (.55, .014, .42, -1, -11, -.03), (1.55, .010, .30, 1, 6, 0)],
        "cracks": [[(-.72, .040, 0, 0), (-.96, .047, .006, .018), (-1.12, .072, .008, .028), (-1.25, .085, .009, .030), (-1.42, .054, .007, .026), (-1.74, .046, .008, .038), (-2.10, .060, .011, .070), (-2.375, .070, .015, .100), (-2.56, .080, .021, .110), (-2.62, .080, 0, 0)],
                   [(-1.29, -.012, 0, 0), (-1.19, -.019, .007, .016), (-1.08, -.002, .006, .014), (-.86, .008, 0, 0)],
                   [(1.92, -.104, 0, 0), (2.16, -.092, .008, .032), (2.365, -.100, .011, .060), (2.56, -.094, .015, .100), (2.62, -.094, 0, 0)]],
        # what broke off, two outlines in plan: at the top and at the underside
        "breaks": [([(-2.60, .080), (-2.462, .080), (-2.432, .118), (-2.388, .132), (-2.376, .206), (-2.424, .222), (-2.446, .30), (-2.60, .30)],
                    [(-2.60, .080), (-2.486, .080), (-2.468, .118), (-2.440, .132), (-2.424, .206), (-2.460, .222), (-2.478, .30), (-2.60, .30)])],
        "nails": [(-2.375, .070), (-2.345, -.120), (-2.325, .175), (2.380, .125), (2.365, -.100)],
        # a knot: its middle, its rim, how deep its face lies and how much deeper for each metre to the far side
        "knots": [((-1.24, .036), [(-.066, .002), (-.048, .031), (-.006, .044), (.041, .036), (.069, .009), (.050, -.023), (.006, -.037), (-.043, -.026)], .0085, .26)],
    },
    "plank_b": {  # the one from the outside of the tree: along its far edge the round of the trunk is left
        "seed": 11,
        "outline": [(-2.5, .003, .000), (-1.1, .000, .008), (.4, .007, .002), (1.6, .001, .006), (2.5, .006, .000)],
        "skew": ((.006, .000), (.000, .000)),
        "arris": [(NEAR, 42, [(-2.6, .007), (-1.1, .010), (.8, .008), (2.6, .011)]), (FAR, 40, [(-2.6, .008), (-.7, .010), (2.6, .008)])],
        "trodden": [(NEAR, 20, [(-.58, -.001), (-.12, .029), (.33, .023), (.78, -.001)]), (NEAR, 39, [(-.40, -.001), (-.03, .033), (.31, .026), (.60, -.001)]),
                    (FAR, 18, [(-.76, -.001), (-.26, .022), (.12, .027), (.54, -.001)]), (FAR, 37, [(-.54, -.001), (-.13, .027), (.13, .032), (.43, -.001)])],
        "low": [(NEAR, 50, [(-2.6, .006), (-1.75, .016), (-.60, .007), (.10, .012), (1.10, .006), (1.75, .016), (2.6, .008)]), (FAR, 47, [(-2.6, .010), (-1.35, .005), (-.45, .014), (.85, .006), (2.6, .010)])],
        "wane": [(FAR, 28, [(.50, -.002), (1.12, .026), (1.90, .036), (2.6, .041)]), (FAR, 54, [(.74, -.002), (1.34, .027), (2.05, .032), (2.6, .039)])],
        "worn": (.04, .72, .008, -5),
        "hewn": [(NEAR, -.98, -2.04, .031, 24, 50), (FAR, -2.24, -1.10, .033, 19, 45)],
        "under": [(-1.45, .011, .36, -1, -7, .02), (-.35, .013, .38, 1, 10, 0), (1.35, .012, .40, -1, 9, -.03)],
        "cracks": [[(2.00, .040, 0, 0), (2.20, .052, .008, .035), (2.375, .042, .012, .070), (2.56, .048, .016, .105), (2.62, .048, 0, 0)],
                   [(-1.02, .058, 0, 0), (-.70, .064, .008, .026), (-.30, .046, .009, .030), (.10, .058, .006, .020), (.36, .052, 0, 0)],
                   [(-1.93, -.026, 0, 0), (-1.72, -.045, .008, .024), (-1.61, -.052, .009, .026), (-1.50, -.036, .006, .018), (-1.20, -.022, 0, 0)]],
        # slivers torn out along a crack: ran in, broke off, depth, the slopes to the left and to the right of its way
        "slivers": [((-.80, .068), (.02, .052), .017, 27, 78)],
        # an end's upper layers, broken away one after the other: end, (y, how far in), depth
        "flakes": [(LEFT, [(-.30, -2.13), (-.212, -2.165), (-.196, -2.315), (-.112, -2.335), (-.096, -2.445), (.016, -2.462), (.030, -2.56)], .018),
                   (LEFT, [(-.30, -2.350), (-.232, -2.366), (-.158, -2.436), (-.140, -2.56)], .045)],
        "nails": [(-2.345, -.085), (-2.385, .120), (2.375, .044), (2.345, -.140)],
        "knots": [((-1.61, -.014), [(-.050, -.004), (-.037, .022), (.002, .030), (.038, .019), (.054, -.008), (.030, -.031), (-.014, -.037)], .0070, -.24)],
    },
    "plank_c": {  # the one a nail burst: its near left corner broke off along the grain; its right end was cut with the axe, not sawn
        "seed": 27,
        "outline": [(-2.5, .000, .000), (-1.7, .006, .003), (-.4, .000, .008), (.9, .008, .000), (2.5, .002, .004)],
        "skew": ((.000, .008), (.000, .000)),
        "arris": [(NEAR, 41, [(-2.6, .009), (-1.2, .007), (.7, .010), (2.6, .008)]), (FAR, 43, [(-2.6, .008), (-1.0, .010), (1.1, .007), (2.6, .010)])],
        "trodden": [(NEAR, 18, [(-.68, -.001), (-.21, .027), (.23, .024), (.74, -.001)]), (NEAR, 36, [(-.50, -.001), (-.15, .032), (.20, .028), (.57, -.001)]),
                    (FAR, 20, [(-.74, -.001), (-.32, .024), (.13, .028), (.58, -.001)]), (FAR, 38, [(-.57, -.001), (-.22, .029), (.14, .032), (.45, -.001)])],
        "low": [(NEAR, 46, [(-2.6, .006), (-1.60, .013), (-.95, .005), (.05, .013), (.80, .006), (1.60, .016), (2.6, .006)]), (FAR, 51, [(-2.6, .007), (-1.70, .015), (-.55, .006), (.50, .014), (1.20, .006), (2.6, .012)])],
        "worn": (.0, .76, .009, 6),
        "hewn": [(NEAR, 1.00, 2.06, .033, 20, 50), (FAR, -.96, -2.08, .034, 22, 46), (FAR, 2.22, 1.34, .026, 28, 52)],
        "strokes": [((-1.40, -.130), (-1.83, -.262), .024, 29, 47)],
        "cups": [((.93, .262), [(-.082, .012), (-.074, -.022), (-.038, -.052), (.012, -.058), (.055, -.040), (.090, -.008), (.080, .03), (-.05, .03)], .052, .66)],  # a knot that fell out of the edge: middle, rim, depth, share of the rim at its foot
        "under": [(-1.15, .013, .40, 1, 9, -.02), (.25, .011, .34, -1, -8, .02), (1.60, .013, .32, 1, -10, 0)],
        "cracks": [[(-1.76, .030, 0, 0), (-1.38, .040, .008, .030), (-1.02, .030, .010, .034), (-.62, .052, .007, .024), (-.26, .046, 0, 0)],
                   [(.97, .214, 0, 0), (1.05, .205, .008, .030), (1.20, .190, .007, .022), (1.46, .176, 0, 0)]],
        "slivers": [((-.60, .050), (-1.40, .036), .018, 26, 78)],
        "breaks": [([(-2.60, -.125), (-2.42, -.158), (-2.33, -.168), (-2.27, -.200), (-2.12, -.212), (-2.00, -.262), (-2.00, -.30), (-2.60, -.30)],
                    [(-2.60, -.158), (-2.44, -.186), (-2.36, -.190), (-2.31, -.226), (-2.20, -.236), (-2.12, -.268), (-2.12, -.30), (-2.60, -.30)])],
        "axed": [((2.500, .045, -.040), (1.0, -.13, .52)), ((2.498, .045, -.036), (1.0, .17, .36)), ((2.470, .000, .030), (.62, .03, 1.0))],  # a point of each blow's plane, and the way it looks
        "nails": [(-2.365, -.115), (-2.390, .130), (2.330, -.135), (2.355, .110)],
    },
}


def edge(side, slope):
    """The upper edge at the near (-1) or the far side (1): a face through the corner that falls outward by `slope` degrees."""
    turn = math.radians(slope)
    return shape.Face((0, side * HALF_WIDE, HALF_HIGH), (0, side * math.sin(turn), math.cos(turn)), (1, 0, 0))


def low_edge(side, slope):
    """The lower edge at one side, where the black of the slot begins: a face that looks outward and down."""
    turn = math.radians(slope)
    return shape.Face((0, side * HALF_WIDE, -HALF_HIGH), (0, side * math.sin(turn), -math.cos(turn)), (1, 0, 0))


def sawn(rows, skew):
    """The plank before it was hewn: its long edges wander in by up to 1 cm, never out, and its ends are not quite square."""
    rings = []
    for k, (x, near, far) in enumerate(rows):
        ends = skew[0] if k == 0 else [-s for s in skew[1]] if k == len(rows) - 1 else (0.0, 0.0)
        a, b = -HALF_WIDE + near, HALF_WIDE - far
        ring = [(a, -HALF_HIGH + .011), (a + .008, -HALF_HIGH), (b - .012, -HALF_HIGH), (b, -HALF_HIGH + .008), (b, HALF_HIGH), (a, HALF_HIGH)]
        rings.append([Vector((x + ends[0] + (ends[1] - ends[0]) * (y - a) / (b - a), y, z)) for y, z in ring])
    return shape.solid(rings)


def stroke(tip, end, deep, left, right, stop):
    """One stroke along the grain, three flat planes: it runs in at `tip` and is `deep` where the chip broke off. `left`,
    `right` and `stop`: the slopes of its two sides, seen the way it runs, and of its end."""
    tip, end = Vector(tip), Vector(end)
    way = (end - tip).normalized()
    side, on = Vector((-way.y, way.x)), way * (deep / math.tan(math.radians(stop)))
    lid = (tip, end + on + side * (deep / math.tan(math.radians(left))), end + on - side * (deep / math.tan(math.radians(right))))
    foot = Vector((end.x, end.y, HALF_HIGH - deep))
    made = bmesh.new()
    low = made.verts.new(foot)
    high = [made.verts.new(foot + (Vector((p.x, p.y, HALF_HIGH)) - foot) * 1.2) for p in lid]  # a little out of the wood
    made.faces.new(high)
    for k in range(3):
        made.faces.new((low, high[k], high[(k + 1) % 3]))
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return made


def hewn(side, tip, end, deep, slope, stop):
    """A long stroke along an edge: one broad plane that falls outward, from nothing at `tip` to where the chip broke off."""
    inner, outer = (slope, 60) if (end - tip) * side < 0 else (60, slope)  # which hand the wood lies on, on the tool's way
    return stroke((tip, side * HALF_WIDE), (end, side * (HALF_WIDE + .004)), deep, inner, outer, stop)


def broken(over, under):
    """What broke off, between two outlines in plan: at the top and at the underside."""
    rings = []
    for z in (-HALF_HIGH - .02, HALF_HIGH + .02):
        share = (z + HALF_HIGH) / (2.0 * HALF_HIGH)
        rings.append([Vector((a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share, z)) for a, b in zip(under, over)])
    return shape.solid(rings)


def flaked(end, line, deep):
    """An upper layer of an end, broken away along the grain: `line` are (y, x), how far in it goes."""
    rings = []
    for y, x in line:
        rings.append([Vector(p) for p in ((end * (HALF_LONG + .15), y, HALF_HIGH - deep - .006), (x + end * .03, y, HALF_HIGH - deep), (x, y, HALF_HIGH - deep * .72), (x - end * .016, y, HALF_HIGH + .01), (end * (HALF_LONG + .15), y, HALF_HIGH + .01))])
    return shape.solid(rings)


def level(plank, x, y):
    """How deep the wood lies under the top at this place, felt from above."""
    bpy.context.view_layer.update()
    hit, place, _normal, _face = plank.ray_cast(Vector((x, y, .2)), Vector((0, 0, -1)))
    return HALF_HIGH - place.z if hit else 0.0


def pit(middle, rim, high, deep, lean=0.0, foot=1.0):
    """What is cut where a knot sits or sat: a flat floor `deep` under `high`, askew by `lean` for each metre to the far
    side, inside the outline `rim` round `middle`; `foot`: the share of the rim that the floor keeps."""
    x, y = middle
    floor = [Vector((x + a * foot, y + b * foot, high - deep - lean * b)) for a, b in rim]
    return shape.solid([floor, [p + Vector((a * (1.0 - foot) * 1.3, b * (1.0 - foot) * 1.3, high + .012 - p.z)) for p, (a, b) in zip(floor, rim)]])


def dark_sides(plank):
    """What looks along the bridge and stands steep gets the beams' dark wood: both long sides, cracks, torn edges."""
    plank.data.materials.append(kit.material("wood_beam"))
    for face in plank.data.polygons:
        if abs(face.normal.y) > .70 and face.normal.z < .45:
            face.material_index = 1


def build(name):
    about = VARIANTS[name]
    chance = random.Random(about["seed"])
    collection = kit.start(name)
    plank = shape.put(collection, sawn(about["outline"], about["skew"]), name, "wood_deck")

    def cut(what, called):
        kit.cut(plank, shape.put(collection, what, called, "wood_deck"))

    # hewn, then trodden: the long planes first
    for side, slope, line in about["arris"] + about.get("wane", []):
        cut(edge(side, slope).scoop(line), "arris")
    for side, tip, end, deep, slope, stop in about["hewn"]:
        cut(hewn(side, tip, end, deep, slope, stop), "hewn")
    for tip, end, deep, left, right in about.get("strokes", []):
        cut(stroke(tip, end, deep, left, right, 60), "stroke")
    for side, slope, line in about["low"]:
        cut(low_edge(side, slope).scoop(line), "low")
    middle, half, deep, lean = about["worn"]
    cut(TOP.scoop([(middle - half, -.0005), (middle - half * .4, deep * .9), (middle + half * .35, deep), (middle + half, -.0005)], lean), "worn")
    for side, slope, line in about["trodden"]:
        cut(edge(side, slope).scoop(line), "trodden")
    for x, deep, run, steep, lean, cross in about["under"]:
        cut(UNDER.scoop([(x - deep, -.001), (x, deep), (x + run, -.001)] if steep > 0 else [(x - run, -.001), (x, deep), (x + deep, -.001)], lean, cross), "under")

    # the ends: sawn ones lose their arris, then what broke off
    for end in (LEFT, RIGHT):
        turn = math.radians(chance.uniform(38, 50))
        rim = shape.Face((end * HALF_LONG, 0, HALF_HIGH), (end * math.sin(turn), 0, math.cos(turn)), (0, 1, 0))
        cut(rim.scoop([(-.3, chance.uniform(.004, .009)), (chance.uniform(-.1, .1), chance.uniform(.007, .012)), (.3, chance.uniform(.004, .009))], half=.12), "rim")
    for point, normal in about.get("axed", []):
        cut(shape.Face(point, normal, (0, 1, 0)).scoop([(-.40, 0), (.40, 0)], half=.09), "axed")
    for end, line, deep in about.get("flakes", []):
        cut(flaked(end, line, deep), "flake")
    for over, under in about.get("breaks", []):
        cut(broken(over, under), "broken")
    for line in about["cracks"]:
        cut(TOP.split([(x, -y, half, deep) for x, y, half, deep in line]), "crack")
    for tip, end, deep, left, right in about.get("slivers", []):
        cut(stroke(tip, end, deep, left, right, 40), "sliver")
    for middle, rim, deep, lean in about.get("knots", []):
        cut(pit(middle, rim, HALF_HIGH - level(plank, middle[0], middle[1]), deep, lean, .94), "knot")
    for middle, rim, deep, foot in about.get("cups", []):
        cut(pit(middle, rim, HALF_HIGH, deep, .10, foot), "cup")
    shape.tidy(plank)
    dark_sides(plank)

    parts = [plank]
    for x, y in about["nails"]:
        size, turn = chance.uniform(.023, .027), chance.uniform(0, 1.5)
        deep = min(level(plank, x + size * .8 * math.cos(a), y + size * .8 * math.sin(a)) for a in (.4, 2.0, 3.5, 5.1))  # it may stand in its own split
        parts.append(shape.put(collection, TOP.cone(-y, x, size, size * .5, deep + .012, deep - .0075, turn=turn), "nail", "iron"))
    kit.join(parts, name)
    kit.unwrap(plank, grain="x")
    return kit.finish(name)


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    names = sys.argv[sys.argv.index("--") + 1:]
    good = [build(name) for name in names or list(VARIANTS)]
    sys.exit(0 if all(good) else 1)
