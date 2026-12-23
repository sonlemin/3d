"""town_yard: what people left between the gate and the houses. Here the bridge's planks and ropes come from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/town_yard.py -- town_yard

What it does in the game: it is seen through the gate, left and right of the path, by the gate's lamp, and it says that
people live here and work for the bridge. On the left, seen from the bridge, the carpenter's side: spare planks with laths
between them, so that the air dries them, two side beams on blocks, a chopping block, split wood. On the right a rack with
coils of rope and a saw under a small roof, a bench under them, a hand cart with new rail posts on it, a trough, barrels.

The lamp hangs at (0, -3.1, 2.9) and reaches to y -10 or so. What is rich stands before y -9; farther back there are only
outlines. Everything nearer to the path than 2.7 m stays lower than 1.1 m, so that it never stands before a window.

Local axes are the game's: the origin is the deck level at y 0; the ground lies at z -0.2 here and falls a little.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape
from mathutils import Matrix, Vector
from town import OUT, UP, Town

ACROSS = Vector((1.0, 0.0, 0.0))


def ground(y):
    return -0.21 - 0.022 * max(0.0, -6.0 - y)


class Yard(Town):
    def put_on(self, x, y, turn=0.0):
        """What is built from here on stands there on the ground."""
        self.stand(x, y, ground(y), turn)

    def round(self, profile, sides, material, move=None, start=0.5, rough=0.0, grain="z"):
        """Something turned; `rough` makes it grown instead."""
        solid = shape.lathe(profile, sides, start=start)
        for v in solid.verts:
            v.co += Vector([self.chance.uniform(-rough, rough) for _k in range(3)])
        return self.add(solid, material, grain, move)

    def line(self, path, radius, sides=5, material="rope"):
        """A rope along a path."""
        item = self.add(shape.tube([Vector(p) for p in path], radius, sides), material)
        kit.crisp(item, 70.0)
        return item


# ------------------------------------------------------------------------------------------------ the carpenter's side

def planks(yard):
    """Spare planks, as long as the bridge's. The upper ones are new and still yellow, and one was pulled half out."""
    some, x0, near = yard.chance.uniform, 3.20, -6.30
    yard.stand()
    for y in (near - .55, near - 2.5, near - 4.4):
        yard.timber((x0 - .12, y, -.165), (x0 + 1.20, y + some(-.05, .05), -.165), .17, .13, "wood_beam", UP, .02, .01)
    z = -.10
    for layer in range(5):
        for k in range(2):
            x, y, turn = x0 + .27 + k * .535 + some(-.012, .012), near + some(-.10, .10), some(-.0025, .0025)
            if layer == 4 and k == 0:
                y, turn = near + .52, -.040
            plank(yard, x, y, z + .04, turn, "wood_new" if layer > 2 else "wood_deck", split=layer in (1, 3) and k == 1)
        z += .08
        if layer < 4:
            for y in (near - .5, near - 2.5, near - 4.4):
                yard.timber((x0 - some(0, .08), y + some(-.04, .04), z + .014), (x0 + 1.08 + some(0, .08), y + some(-.04, .04), z + .014), .045, .034, "wood_new", UP, rough=.002)
            z += .028


def plank(yard, x, y, z, turn, material, split=False):
    """One plank, 5.0 x 0.5 x 0.08 m, a little bent, its near end toward the bridge; `split`: a corner of it is gone."""
    some, rings = yard.chance.uniform, []
    line = [(-.246, -.032), (-.238, -.040), (.238, -.040), (.246, -.032), (.246, .030), (.236, .040), (-.236, .040), (-.246, .030)]
    for share, bend in ((0.0, 0.0), (.34, .010), (.68, .012), (1.0, 0.0)):
        rings.append([Vector((x + a - math.sin(turn) * 5.0 * share + some(-.003, .003), y - 5.0 * share, z + b - bend + some(-.002, .002))) for a, b in line])
    if split:
        for k, back in ((3, .16), (4, .20), (5, .26)):
            rings[0][k] = rings[0][k] + Vector((-.13 if k < 5 else -.10, 0, 0))
            rings[0][k].y -= back * .1
        rings.insert(1, [v + Vector((0, -.42, 0)) for v in rings[0]])
        for k in (3, 4, 5):
            rings[1][k].x += .125
    yard.add(shape.solid(rings), material, "y")


def beams(yard):
    """Two side beams for the bridge, on blocks, off the wet ground; one has its joint cut already."""
    yard.stand()
    for x, near, material in ((4.62, -6.95, "wood_beam"), (5.06, -7.25, "wood_new")):
        yard.timber((x, near, .055), (x + .06, near - 5.0, .02), .25, .30, material, UP, .025, .006)
    for y in (-7.9, -11.2):
        for x in (4.66, 5.10):
            block = shape.hewn((x - .20, y - .17, ground(y) - .06), (x + .20, y + .17, -.105), yard.chance, edge=(.02, .05), lean=3.0, corners=.8)
            yard.add(block, "stone_landing")
    yard.timber((5.06, -7.24, .245), (5.06, -7.62, .240), .115, .10, "wood_new", UP, .008)  # the tenon


def chopping(yard):
    """A stump, on it a log with a wedge in it; around it what was split today."""
    some = yard.chance.uniform
    yard.put_on(2.62, -6.45)
    yard.round([(.285, -.05), (.262, .03), (.232, .13), (.226, .33), (.238, .43), (.205, .452)], 10, "wood_board", rough=.012)
    yard.round([(.212, .43), (.206, .462), (.12, .468)], 10, "wood_new", rough=.004, grain="x")
    for side in (-1, 1):  # the two halves of the log, held apart by the wedge
        line = [(side * math.sin(a) * .098, math.cos(a) * .098) for a in (.12, .75, 1.55, 2.35, 3.02)]
        move = Matrix.Translation((.03, .03, .46)) @ Matrix.Rotation(side * .13, 4, "Y") @ Matrix.Translation((side * .012, 0, 0))
        yard.add(shape.prism(line, 0.0, .33 + side * .008), "wood_board", "z", move)
        yard.add(shape.prism([(side * -.004, .088), (side * .010, .092), (side * .010, -.092), (side * -.004, -.088)], .012, .322 + side * .008), "wood_new", "z", move)
    yard.add(shape.solid([[Vector((.03 + a * w, .02 + b * d, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((.66, .004, .030), (.80, .022, .028), (.84, .025, .031))]), "iron", "z")
    for x, y, turn, tip in ((-.54, .30, 20, 0), (-.46, -.42, 100, 1), (.50, .50, -30, 0), (.14, .64, 75, 2), (.36, -.62, 160, 1), (-.18, .52, -15, 0)):
        billet(yard, x, y, turn, tip)
    for _k in range(16):  # chips; none flew as far as the path
        a, far = some(0, math.tau), some(.33, .85)
        size, move = some(.035, .075), shape.at(min(max(far * math.cos(a), -.64), .52), far * math.sin(a), .012, (some(-14, 14), some(-14, 14), some(0, 360)))
        yard.add(shape.prism([(-size, -size * .35), (size * .9, -size * .5), (size * .5, size * .5)], 0.0, some(.012, .022)), "wood_new", "x", move)


def billet(yard, x, y, turn, tip):
    """A quarter of a log on the ground: two pale faces and the bark."""
    r, long = yard.chance.uniform(.10, .13), yard.chance.uniform(.30, .36)
    line = [(0.0, 0.0), (r, 0.0), (r * .74, r * .70), (0.0, r)]
    move = shape.at(x, y, .0, (0, 0, turn)) @ Matrix.Rotation((0.0, -math.pi / 2.0, math.pi * .75)[tip], 4, "X") @ Matrix.Translation((0, (0, -.07, -.05)[tip], (0, .0, -.07)[tip]))
    yard.add(shape.prism(line, -long / 2.0, long / 2.0, "x"), "wood_new", "x", move)
    bark = [(r * 1.01, .004), (r * 1.10, .008), (r * .80, r * .78), (.004, r * 1.10), (.004, r * 1.01), (r * .75, r * .71)]
    yard.add(shape.prism(bark, -long / 2.0 + .012, long / 2.0 - .014, "x"), "wood_board", "x", move)


def woodpile(yard):
    """Split wood between stakes, as high as the knee, its ends toward the lamp."""
    yard.put_on(2.54, -8.45)
    for x in (-.56, .56):
        yard.timber((x, -.06, -.1), (x * 1.09, -.06, 1.02 + x * .06), .075, .07, "wood_board", OUT, .014, .008)
        yard.timber((x * .98, -.42, -.1), (x * 1.05, -.42, .95), .07, .07, "wood_board", OUT, .0, .008)
    for y in (-.12, -.40):
        yard.timber((-.58, y, .03), (.58, y, .03), .08, .08, "wood_beam", UP, .01)
    z = .08
    for row, count in enumerate((4, 5, 4, 5, 4)):
        x, tall = -.51 + .03 * (row % 2), .175
        for k in range(count):
            wide = 1.0 / count - .012
            split_log(yard, x + wide / 2.0, z, wide, tall, k + row, row)
            x += wide + .012
        z += tall * .97


def split_log(yard, x, z, wide, tall, kind, row):
    """One log of the pile: its end is pale, the bark round it dark. Halves, quarters and whole ones by turns."""
    some, y = yard.chance.uniform, yard.chance.uniform(-.05, .05)
    lay, slant = (-1 if row == 4 else yard.chance.choice((-1, 1))), Vector((some(-.22, .22), some(-.18, .30)))
    if kind % 4 == 3:
        line = [Vector((math.cos(math.tau * k / 8.0) * tall * .49, math.sin(math.tau * k / 8.0) * tall * .49)) for k in range(8)]
    elif kind % 2 == 0:
        line = [Vector((math.cos(a) * wide * .50, (math.sin(a) * .98 - .48) * tall * -lay)) for a in (0.0, .7, 1.45, 2.3, math.pi)]
    else:
        line = [Vector((a * wide, b * tall * -lay)) for a, b in ((-.47, -.47), (.47, -.47), (.40, .02), (.12, .36), (-.30, .49))]
    at = Vector((x, z + tall / 2.0))
    ring = lambda grow, deep, tilt: [Vector((at.x + p.x * grow, deep + (p.dot(slant) if tilt else 0.0), at.y + p.y * grow)) for p in line]
    yard.add(shape.solid([ring(1.0, y - .42, False), ring(1.0, y, True)]), "wood_board" if kind % 3 else "wood_tool", "y")
    yard.add(shape.solid([ring(.86, y - .03, True), ring(.86, y + .008, True)]), "wood_new" if (kind + row) % 3 else "wood_beam", "x")


# ------------------------------------------------------------------------------------------------ the rope maker's side

def barrel(yard, x, y, high=.86, open_top=False):
    """Staves, each its own board; two iron hoops above and below, one of them slipped."""
    some, count, half = yard.chance.uniform, 12, high / 2.0
    yard.put_on(x, y, some(0, 30))
    swell = lambda z: .255 + .062 * (1.0 - ((z - half) / half) ** 2)
    for k in range(count):
        a, w = math.tau * k / count, math.pi / count * .985
        off, top = some(-.004, .005), high + some(-.012, .012) - (.17 if open_top and k == 4 else 0.0)
        rings = []
        for z in (.0, high * .28, high * .62, top):
            r = swell(z) + off
            rings.append([Vector((q * math.cos(a + t * w), q * math.sin(a + t * w), z)) for q, t in ((r / math.cos(w), -1), (r / math.cos(w), 1), (r - .035, 1), (r - .035, -1))])
        yard.add(shape.solid(rings), "wood_beam" if k % 7 != 3 else "wood_board", "z")
    for z, tall in ((.055, .055), (high * .27, .042), (high * .74 - (.05 if open_top else 0), .042), (high - .075, .05)):
        ring = [(math.cos(math.tau * (k + .5) / count), math.sin(math.tau * (k + .5) / count)) for k in range(count)]
        r = max(swell(z), swell(z + tall)) + .004
        yard.add(shape.band([(p * r / math.cos(math.pi / count), q * r / math.cos(math.pi / count)) for p, q in ring], .009, z, z + tall), "iron")
    if open_top:  # rain stands in it, black
        yard.round([(.20, high * .5), (.262, high * .60), (.10, high * .602)], 12, "iron", grain="x")
    else:
        for k, w in ((-1, .155), (0, .17), (1, .15)):
            reach = .235 if k == 0 else .165
            yard.timber((-reach, k * .165, high - .035 + k * .003), (reach, k * .165, high - .034), w, .03, "wood_deck", UP, .004, .002)
        yard.timber((-.17, .03, high - .008), (.18, -.02, high - .008), .07, .028, "wood_tool", UP, .004)


def trough(yard):
    """A hollowed log on two stones; the animals that pull the carts drink here."""
    yard.put_on(-2.26, -9.98, 4.0)
    log = shape.put(yard.collection, shape.hewn((-.225, -.86, .10), (.225, .86, .50), yard.chance, edge=(.055, .10), lean=(1.0, .6, .8), corners=.3), "trough", "wood_beam")
    tool = shape.solid([[Vector((a * w, b * d, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((.22, .095, .60), (.40, .150, .67), (.62, .19, .74))])
    kit.cut(log, shape.put(yard.collection, tool, "hollow", "wood_beam"), .5)
    kit.unwrap(log, "y")
    log.data.transform(yard.place)
    yard.parts.append(log)
    yard.add(shape.prism([(-.150, -.68), (.150, -.68), (.150, .68), (-.150, .68)], .30, .395), "iron", "y")
    for y in (-.55, .52):
        yard.add(shape.hewn((-.24, y - .12, -.07), (.25, y + .13, .125), yard.chance, edge=(.02, .05), lean=4.0, corners=.8), "stone_landing")


def coil(yard, x, z, wide, tall, turns, radius, tail=.3):
    """Rope on a peg: one long line that goes round and round and ends in a tail."""
    some, path, count = yard.chance.uniform, [], 10
    for k in range(int(turns * count) + 1):
        a, turn = math.tau * k / count, k / count
        grow = 1.0 + .10 * math.sin(turn * 2.4) + some(-.02, .02)
        half = tall * grow / 2.0
        path.append((x + wide / 2.0 * grow * math.sin(a), -.30 + .10 * (turn / turns) + .012 * math.sin(3 * a), z - half + half * math.cos(a)))
    x0, y0, z0 = path[-1]
    path += [(x0 + .02, y0 + .03, z0 - tail * .4), (x0 - .01, y0 + .035, z0 - tail)]
    yard.line(path, radius)
    tie = [(x + .055 * math.cos(math.tau * k / 6.0), -.25 + .085 * math.sin(math.tau * k / 6.0), z - .10 + .02 * (k / 6.0)) for k in range(13)]
    yard.line(tie, radius * .8, 4)


def rack(yard):
    """The peg rail: ropes and a saw under a small roof that slants toward the lamp, stones on it, a bench below."""
    some = yard.chance.uniform
    yard.put_on(-4.85, -7.65, -42.0)
    for x in (-1.22, 1.20):
        yard.timber((x, -.42, -.32), (x + some(-.03, .03), -.42, 2.12), .13, .13, "wood_beam", OUT, .025, .008)
        yard.timber((x, .46, -.32), (x + some(-.03, .03), .46, 1.62), .12, .12, "wood_beam", OUT, .025, .008)
        yard.timber((x, -.60, 2.14), (x, .66, 1.54), .10, .13, "wood_beam", Vector((0, .43, .9)), .02, .008)
        yard.timber((x, -.36, .95), (x, .40, 1.47), .080, .068, "wood_beam", ACROSS if x > 0 else -ACROSS, .015)
    yard.timber((-1.36, .47, 1.60), (1.36, .47, 1.585), .12, .11, "wood_beam", OUT, .02, .008)
    edges = [-1.18 + k * .264 for k in range(10)]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):  # the back
        yard.timber(((a + b) / 2.0, -.505, .06 + some(-.04, .08)), ((a + b) / 2.0 + some(-.012, .012), -.505, 2.05), .250, .032, "wood_board" if k % 3 else "wood_beam", OUT, .004, .004)
    roof(yard)
    yard.timber((-1.30, -.46, 1.50), (1.30, -.46, 1.49), .13, .07, "wood_beam", OUT, .015, .006)
    for x in (-.92, -.38, .20, .78, 1.04):
        yard.timber((x, -.46, 1.49), (x + some(-.01, .01), -.22, 1.565), .036, .036, "wood_tool", UP, .008, .002)
    coil(yard, -.92, 1.555, .40, .64, 3.6, .031, .34)
    coil(yard, -.38, 1.555, .34, .50, 2.6, .026, .24)
    coil(yard, .78, 1.555, .42, .70, 3.6, .031, .28)
    saw(yard, .20, 1.545)
    yard.timber((-.98, -.17, .44), (.96, -.15, .445), .34, .06, "wood_deck", UP, .012, .008)
    for x in (-.74, .70):
        yard.timber((x, -.16, -.08), (x, -.16, .42), .27, .07, "wood_beam", ACROSS if x > 0 else -ACROSS, .01)
    big = [(1.62 + .30 * (1 + .05 * math.sin(k)) * math.cos(math.tau * k / 12.0), .52 + .30 * (1 + .04 * math.cos(2 * k)) * math.sin(math.tau * k / 12.0), .035 + .056 * (k // 12) + .05 * (k % 12) / 12.0) for k in range(37)]
    yard.line(big, .030)


def roof(yard):
    """Boards lying like scales, a pole across them, stones that hold it."""
    some, down = yard.chance.uniform, Vector((0.0, 1.30, -.62)) / 4.0
    for k in range(4):
        top, cut = Vector((0, -.66, 2.245)) + down * k, some(-.5, .5)
        for a, b in ((-1.44 + some(-.05, .03), cut - .006), (cut + .006, 1.44 + some(-.03, .05))):
            rings = []
            for x in (a, b):
                lift = some(-.006, .008)
                rings.append([Vector((x, p.y, p.z)) for p in (top + UP * (.000 + lift), top + UP * (.030 + lift), top + down * 1.28 + UP * (.075 + lift), top + down * 1.28 + UP * (.042 + lift))])
            yard.add(shape.solid(rings), "wood_board" if (k * 2 + (a > -1)) % 3 else "wood_beam")
    yard.timber((-1.30, .30, 1.88), (1.34, .33, 1.87), .07, .07, "wood_tool", UP, .015, .012)
    for x, y in ((-.98, .16), (-.25, .18), (.62, .15), (1.12, -.36)):
        z = 2.245 - .62 / 1.30 * (y + .66) + .075
        yard.add(shape.hewn((x - .13, y - .11, z), (x + .14, y + .11, z + some(.13, .18)), yard.chance, edge=(.025, .055), lean=9.0, corners=1.0), "stone_landing")


def saw(yard, x, z):
    """A frame saw: two arms, a stretcher between them, the blade below, a twisted cord above."""
    for side in (-1, 1):
        yard.timber((x + side * .27, -.36, z - .60), (x + side * .285, -.36, z - .13), .045, .034, "wood_deck", OUT, .008, .003)
    yard.timber((x - .27, -.36, z - .36), (x + .27, -.36, z - .355), .040, .026, "wood_deck", OUT, .006, .002)
    yard.timber((x - .29, -.345, z - .575), (x + .29, -.345, z - .575), .055, .007, "iron", OUT, rough=.001)
    yard.line([(x - .28, -.36, z - .155), (x - .08, -.355, z - .135), (x, -.33, z - .02), (x + .08, -.355, z - .135), (x + .28, -.36, z - .155)], .010, 4)


def cart(yard):
    """The hand cart, tipped forward on its shafts. New rail posts lie on it."""
    some = yard.chance.uniform
    yard.put_on(-2.78, -8.25, 12.0)
    stand, high = yard.place, .44
    for side in (-1, 1):
        wheel(yard, stand @ Matrix.Translation((side * .52, 0, high - .015)) @ Matrix.Rotation(side * .05, 4, "Y"), side)
    yard.place = stand
    yard.timber((-.60, 0, high), (.60, 0, high), .085, .085, "wood_beam", UP, .012)
    yard.place = stand @ Matrix.Translation((0, 0, high + .05)) @ Matrix.Rotation(math.radians(-15.5), 4, "X")
    for side in (-1, 1):
        yard.timber((side * .335, -.78, .045), (side * .335, .62, .045), .07, .09, "wood_tool", UP, .012, .003)
        yard.timber((side * .335, .60, .046), (side * .275, 1.66, .035), .060, .070, "wood_tool", UP, .016, .004)
        for y in (-.68, -.05, .55):
            yard.timber((side * .375, y, .0), (side * .425, y, .40), .055, .045, "wood_tool", side * ACROSS, .008, .003)
        for z, w in ((.19, .10), (.34, .085)):
            yard.timber((side * (.352 + z * .12), -.80, z), (side * (.352 + z * .12), .66, z + some(-.01, .01)), w, .026, "wood_deck", side * ACROSS, .006, .002)
    yard.timber((-.33, 1.44, .04), (.33, 1.46, .04), .045, .045, "wood_tool", UP, .012)
    for k in range(6):
        y = -.70 + k * .245
        yard.timber((-.36, y, .105), (.36, y + some(-.01, .01), .105), .225, .026, "wood_deck", UP, rough=.004)
    for x, z, turn in ((-.215, .169, .012), (-.070, .1735, -.008), (.085, .178, .010), (-.150, .2785, .035), (.025, .284, -.012)):
        yard.timber((x, -.94 + some(-.05, .05), z), (x + turn, .50 + some(-.04, .04), z), .100, .100, "wood_new", UP, .010, .002)


def wheel(yard, place, side):
    """Eight spokes between a hub and a rim; an iron tyre on it."""
    yard.place, r = place, .43
    ring = lambda q: [(q * math.cos(math.tau * k / 14.0), q * math.sin(math.tau * k / 14.0)) for k in range(14)]
    yard.add(shape.band(ring(r - .062), .056, -.030, .030, "x"), "wood_beam")
    yard.add(shape.band(ring(r - .008), .012, -.034, .034, "x"), "iron")
    yard.round([(.035, -.10), (.060, -.09), (.072, -.02), (.072, .04), (.050, .10), (.022, .115)], 8, "wood_beam", Matrix.Rotation(side * math.pi / 2.0, 4, "Y"))
    for k in range(8):
        a = math.tau * (k + .3) / 8.0
        way = Vector((0.0, math.cos(a), math.sin(a)))
        yard.timber(way * .055 + ACROSS * side * .02, way * (r - .050), .050, .032, "wood_beam", ACROSS * side, rough=.002)


def build(name="town_yard"):
    yard = Yard(name)
    planks(yard)
    beams(yard)
    chopping(yard)
    woodpile(yard)
    rack(yard)
    barrel(yard, -2.88, -5.98)
    barrel(yard, -3.52, -6.22, .78, True)
    trough(yard)
    cart(yard)
    return kit.join(yard.parts, name)


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    build()
    sys.exit(0 if kit.finish("town_yard") else 1)
