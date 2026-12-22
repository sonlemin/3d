"""name_timber: the one planed board of the bridge, under plank place 1 of a section, where a name will be carved.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/name_timber.py -- name_timber

What it does in the game: it lies unseen until the plank over it is gone; then the lantern shows, less than 2 m away and
steeply below, that somebody took more care here than anywhere else. It is blank: the names are not written yet. The sunk
field is 1.92 x 0.245 m, its floor 1.86 x 0.20 m, flat at z 0.042: room for one line of letters 12 cm high.
How it is held: a tenon at each end goes into the side beam, tightened with a wedge that was renewed not long ago.
What happened to it: it is one slab of a big tree, just wide enough, so the round of the trunk is left at one corner. Its top
is planed and its edges are bevelled, below it is hewn like every other timber. It began to split from one end; before
the crack came near the field somebody let a key across it, of new wood. Those who knelt to read held on to its near edge
and wore it down.

Local axes: x along, z up, -y towards the reader. The lantern stands on the reader's side: the field's far wall is steep and
bright, the near one leans at 30 degrees only, so that it is seen at all, and dark.
"""
import math
import pathlib
import sys

from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

HALF_WIDE, HALF_HIGH, DEEP = 0.25, 0.06, 0.018  # metres; how deep the field lies
RIGHTWARD, UPWARD = Vector((1, 0, 0)), Vector((0, 0, 1))


def section(x, y0, y1, z0, z1):
    return [Vector((x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]


def edge(side, up, slope):
    """The flat side that lies on one long edge: `side` -1 near, 1 far; `up` 1 above, -1 below; `slope` degrees off the level."""
    a = math.radians(slope)
    return shape.Face((0, side * HALF_WIDE, up * HALF_HIGH), (0, side * math.sin(a), up * math.cos(a)), RIGHTWARD)


def crack(points):
    """A crack in the top along x: `points` are (x, y of its near lip, width, depth). It runs down away from the reader,
    under its far lip: so they look on the wall that the lantern does not reach, and it is dark. A crack straight down
    would show its lit far wall, and look like a light line."""
    rings, above, run = [], .012, 1.0 / math.tan(math.radians(37))
    for x, y, wide, deep in points:
        foot = y + deep * run
        lean = (foot - y - wide) / deep
        rings.append([Vector((x, y - above * run, HALF_HIGH + above)), Vector((x, y + wide - above * lean, HALF_HIGH + above)), Vector((x, foot, HALF_HIGH - deep))])
    return shape.solid(rings)


def build(name="name_timber"):
    collection = kit.start(name)
    whole, tenon, right_tenon = (-HALF_WIDE, HALF_WIDE, -HALF_HIGH, HALF_HIGH), (-.155, .130, -.052, .020), (-.140, .150, -.054, .017)
    timber = shape.put(collection, shape.solid([section(-2.279, *tenon), section(-2.192, *tenon), section(-2.190, *whole), section(2.200, *whole), section(2.202, *right_tenon), section(2.280, *right_tenon)]), name, "wood_beam")

    def cut(what, called):
        kit.cut(timber, shape.put(collection, what, called, "wood_beam"))

    # hewn below: the lower edges, then chips out of the two sides
    for side, slope, line in ((-1, 50, [(-2.4, .030), (-1.5, .012), (-.7, .034), (.4, .014), (1.3, .036), (2.4, .018)]), (1, 42, [(-2.4, .014), (-1.0, .040), (.2, .016), (1.4, .034), (2.4, .020)])):
        cut(edge(side, -1, slope).scoop(line, half=.12), "hewn edge")
    for side, z, lean, line in ((-1, -.030, 10, [(-1.72, -.001), (-1.60, .017), (-1.22, -.001)]), (-1, -.034, -14, [(-.62, -.001), (-.40, .018), (-.30, -.001)]), (-1, -.030, 12, [(.98, -.001), (1.08, .018), (1.50, -.001)]),
                                (1, -.030, -12, [(-.30, -.001), (.10, .016), (.24, -.001)]), (1, -.030, 9, [(1.30, -.001), (1.42, .018), (1.86, -.001)])):
        cut(shape.Face((0, side * HALF_WIDE, z), (0, side, 0), RIGHTWARD).scoop(line, lean, half=.05), "chip")

    # the round of the trunk at the far left corner, in two planes
    cut(edge(1, 1, 38).scoop([(-2.4, .040), (-1.92, .047), (-1.52, .026), (-1.22, .031), (-.90, -.001)], half=.14), "wane")
    cut(edge(1, 1, 66).scoop([(-2.4, .046), (-1.80, .052), (-1.44, .030), (-1.08, -.001)], half=.14), "wane")
    # the bevels, each with a stop before the end; the near one worn down where hands lay
    cut(edge(-1, 1, 45).scoop([(-2.075, -.001), (-2.035, .017), (2.040, .017), (2.085, -.001)], half=.06), "bevel")
    cut(edge(1, 1, 45).scoop([(-.845, -.001), (-.800, .017), (2.045, .017), (2.085, -.001)], half=.06), "bevel")
    cut(edge(-1, 1, 27).scoop([(-.70, .008), (-.30, .024), (.12, .027), (.62, .008)], half=.12), "worn")

    # the field for the letters, and the crack that ran towards it
    cut(shape.solid([[Vector((x, y, z)) for x, y in ((a, c), (b, c), (b, d), (a, d))] for z, a, b, c, d in ((HALF_HIGH + .02, -.989, .989, -.159, .138), (HALF_HIGH - DEEP, -.930, .930, -.097, .102))]), "field")
    cut(crack([(1.47, .036, .001, .002), (1.56, .037, .006, .016), (1.72, .027, .010, .024), (1.93, .040, .013, .029), (2.10, .031, .017, .033), (2.32, .036, .021, .036)]), "crack")
    shape.tidy(timber)

    # the key across the crack, and the wedges on the tenons: new wood
    parts = [timber]
    key = [(-.034, -.062), (.031, -.060), (.015, -.004), (.034, .055), (-.030, .059), (-.017, .001)]
    parts.append(shape.put(collection, shape.prism([(1.560 + x + y * .10, .040 + y) for x, y in key], .020, HALF_HIGH + .003), "key", "wood_new"))
    for side, y, wide, low, high in ((-1, .020, .105, .046, .058), (1, -.045, .090, .036, .051)):
        rings = [[Vector((side * x, y + s * wide * w / 2.0, z)) for s, z in ((-1, .008), (1, .008), (1, top), (-1, top))] for x, top, w in ((2.206, low, .84), (2.262, high, 1.0))]
        parts.append(shape.put(collection, shape.solid(rings), "wedge", "wood_new"))
    for part in parts[1:]:
        kit.unwrap(part, grain="y")
    kit.unwrap(timber, grain="x")
    kit.join(parts, name)
    return kit.finish(name)


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    sys.exit(0 if build() else 1)
