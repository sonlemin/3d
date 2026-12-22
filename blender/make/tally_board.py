"""tally_board: the slate on which the ally chalks one stroke for every wave.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/tally_board.py -- tally_board

What it does in the game: it stands beside the paving in the gate's light and is read from the landing, and as far as
section 5: how many waves are over. So the slate is bare where the strokes stand, and all character is round it.
How it is held: the slab stands on the lower rail; three iron hooks, and a wooden cleat where the fourth got lost, clamp
its edges to two posts. The posts go up through the top rail and down into holes in the pier's stone, wedged there.
The left one rotted on the wet stone and stands in a new shoe, which an iron band keeps from splitting. A crooked brace
stops the frame from racking, and a dug-out trough lies over it for the chalk, where a hand finds it. Once a blow took
the slate's upper right corner: the crack behind it is stitched with two irons.

Size, place and angle are Sonlm's pick. The slate is the game's 1.5 x 1.05 m; only the hooks' tips cover it, and from
x -0.6 to 0.4 its front is one flat face at y -0.015.

Local axes: the board looks to -y; x to the right of the one who reads it; the ground is z -1.5. The gate's lamp shines
from the reader's upper right: a cut that turns right or up by 15 degrees is two to three times as bright as one that
turns left or down. So the marks are short hollows across the timbers, each with a bright and a dark side.
"""
import math
import pathlib
import random
import sys

from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

GROUND, SLATE, BACK = -1.5, -0.015, 0.018  # metres: the ground's z; the slate's front and back, y
RIGHTWARD, UPWARD, OUTWARD = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))
FRONT = shape.Face((0, SLATE, 0), OUTWARD, UPWARD)  # the slate's front: along it z, across it x


def post(rows):
    """An upright: `rows` are (z, left, right, front, back), its corners broken by flat cuts, each a little different."""
    rings = []
    for k, (z, a, b, c, d) in enumerate(rows):
        e = [.008 + .003 * math.sin(k * 2.1 + n) for n in range(4)]
        rings.append([Vector((x, y, z)) for x, y in ((a + e[0], c), (b - e[1], c), (b, c + e[1]), (b, d - e[2]), (b - e[2], d), (a + e[3], d), (a, d - e[3]), (a, c + e[0]))])
    return shape.solid(rings)


def flat(line, front, back):
    """A timber or a plate that lies across: `line` is its outline seen from the front, (x, z)."""
    return shape.prism(line, front, back, axis="y")


def strut(path, wide, front, back):
    """A brace along `path`, points (x, z), `wide` across it."""
    rings, path = [], [Vector((x, 0, z)) for x, z in path]
    for k, point in enumerate(path):
        way = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        side, half, e = Vector((-way.z, 0, way.x)), wide[k] / 2.0, .009
        rings.append([point + side * s + Vector((0, y, 0)) for s, y in ((-half + e, front), (half - e, front), (half, front + e), (half, back - e), (half - e, back), (-half + e, back), (-half, back - e), (-half, front + e))])
    return shape.solid(rings)


def lopped(point, out):
    """One flat blow of the axe: all that stands above the plane through `point`, which looks `out`, goes."""
    plane = shape.Face(point, out, (0, 1, 0))
    return shape.solid([[plane.at(s, t, deep) for s, t in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2))] for deep in (0.0, -.3)])


def wedge(x, y, away, wide, thick, high, tilt):
    """Driven down beside a post whose face stands at (x, y) and looks `away`: thin at the ground, its head beaten broad and askew."""
    away, rings = Vector((*away, 0.0)), []
    side = Vector((-away.y, away.x, 0.0))
    for z, share, w in ((GROUND - .0035, .30, .80), (GROUND + high * .80, .92, .92), (GROUND + high * .88, 1.12, 1.10), (GROUND + high, .84, .88)):
        lean = tilt * (z - GROUND) / high
        rings.append([Vector((x, y, z + lean * s * .5)) + away * d + side * (s * wide * w / 2.0) for d, s in ((-.007, -1), (thick * share, -1), (thick * share, 1), (-.007, 1))])
    return shape.solid(rings)


def staple(x, z, turn, long):
    """An iron over the crack: its two points go into the slate, its back stands before it."""
    a, half, rings = math.radians(turn), long / 2.0, []
    for u, w, front in ((-half, .0055, .004), (-half + .017, .0092, -.0095), (half - .024, .0078, -.0080), (half, .0050, .004)):
        rings.append([Vector((x + u * math.cos(a) - v * math.sin(a), SLATE + y, z + u * math.sin(a) + v * math.cos(a))) for v, y in ((-w, front), (w, front), (w, .009), (-w, .009))])
    return shape.solid(rings)


def build(name="tally_board"):
    chance = random.Random(6)
    collection, parts = kit.start(name), []

    def add(what, called, material="wood_board", grain="x"):
        made = shape.put(collection, what, called, material)
        parts.append(made)
        made["grain"] = grain
        return made

    def cut(item, what):
        kit.cut(item, shape.put(collection, what, "cut", "wood_board"))

    # ---- the slab: its upper right corner is gone, the break slopes to the front; a crack behind it runs to the edge
    front = [(-.747, -.523), (-.35, -.526), (.20, -.523), (.744, -.526), (.750, -.20), (.746, .10), (.749, .340), (.716, .372), (.700, .428), (.640, .441), (.612, .522), (.20, .525), (-.40, .522), (-.748, .525), (-.751, .10)]
    back = front[:7] + [(.734, .389), (.716, .447), (.657, .461), (.629, .523)] + front[11:]
    slab = add(shape.solid([[Vector((x, y, z)) for x, z in line] for y, line in ((SLATE, front), (BACK, back))]), "slate", "slate")
    cut(slab, FRONT.split([(.57, .455, 0, 0), (.535, .458, .008, .020), (.405, .512, .0065, .016), (.330, .520, .005, .013), (.175, .618, .0045, .012), (.080, .640, .0055, .013), (-.025, .738, .0035, .010), (-.07, .775, 0, 0)]))
    # flakes sprung off its edges, none where the strokes stand: a point of the edge, the way it runs and looks, (along, depth)
    for point, out, along, line in (((-.750, SLATE, 0), (-.48, -.88, 0), UPWARD, [(.20, -.002), (.31, .013), (.36, .016), (.40, -.002)]), ((-.750, SLATE, 0), (-.55, -.84, 0), UPWARD, [(-.16, -.002), (-.12, .014), (.02, -.002)]),
                                    ((-.750, SLATE, 0), (-.42, -.91, 0), UPWARD, [(-.55, .018), (-.45, .013), (-.38, -.002)]), ((.750, SLATE, 0), (.46, -.89, 0), UPWARD, [(-.42, -.002), (-.37, .015), (-.26, .008), (-.20, -.002)]),
                                    ((0, SLATE, -.524), (0, -.88, -.48), RIGHTWARD, [(.44, -.002), (.48, .014), (.60, .010), (.66, -.002)]), ((0, SLATE, .524), (0, -.86, .50), RIGHTWARD, [(-.76, .010), (-.70, .015), (-.62, -.002)])):
        cut(slab, shape.Face(point, out, along).scoop(line, half=.06))

    # ---- two posts. Behind the slate they are cut back, so that beside it they stand 1.5 cm before it; their tenons show on top
    left = add(post([(-1.24, -.778, -.688, -.014, .062), (-1.02, -.768, -.675, -.019, .064), (-.80, -.787, -.690, -.024, .066), (-.56, -.798, -.697, -.030, .066), (.02, -.803, -.700, -.032, .064), (.552, -.795, -.698, -.028, .064), (.553, -.787, -.712, -.018, .048), (.62, -.783, -.716, -.014, .044)]), "left post", grain="z")
    right = add(post([(GROUND, .668, .765, -.018, .070), (-1.02, .688, .786, -.022, .068), (-.56, .700, .801, -.029, .066), (.06, .696, .796, -.032, .066), (.552, .702, .804, -.029, .064), (.553, .712, .792, -.018, .048), (.62, .716, .787, -.013, .044)]), "right post", grain="z")
    shoe = add(post([(GROUND, -.790, -.668, -.027, .078), (-1.32, -.802, -.664, -.031, .081), (-.96, -.797, -.660, -.030, .079)]), "shoe", grain="z")
    cut(left, flat([(-.758, -.545), (-.5, -.545), (-.5, .535), (-.760, .535)], -.10, .012))
    cut(right, flat([(.759, -.545), (.5, -.545), (.5, .535), (.757, .535)], -.10, .012))
    for item, point, out in ((left, (-.750, .015, .588), (.32, -.20, .92)), (right, (.752, .015, .585), (.05, -.42, .90)), (shoe, (-.732, -.030, -1.10), (.45, -.45, .77))):
        cut(item, lopped(point, out))
    # their long edges, hewn off unevenly: which post and side, a point of the edge, slope, (z, depth)
    for item, side, x, y, slope, line in ((left, -1, -.800, -.031, 42, [(-.62, .004), (-.30, .014), (.05, .004), (.36, .018), (.60, .006)]), (right, 1, .800, -.031, 44, [(-.62, .004), (-.36, .005), (.0, .018), (.30, .005), (.60, .013)]),
                                          (left, 1, -.758, -.031, 45, [(-.54, .004), (-.22, .012), (.04, .003), (.33, .011), (.54, .005)]),
                                          (left, -1, -.778, -.021, 40, [(-1.3, .006), (-.94, .017), (-.80, .005), (-.60, .013)]), (right, 1, .782, -.021, 42, [(-1.6, .020), (-1.22, .006), (-.90, .021), (-.60, .004)]),
                                          (left, 1, -.684, -.021, 45, [(-1.3, .012), (-.94, .004), (-.62, .019)]),
                                          (shoe, -1, -.800, -.030, 40, [(-1.6, .006), (-1.36, .020), (-1.0, .007)]), (shoe, 1, -.666, -.029, 46, [(-1.6, .022), (-1.40, .006), (-1.0, .012)]), (right, -1, .688, -.021, 42, [(-1.6, .005), (-1.12, .015), (-.60, .006)])):
        turn = math.radians(slope)
        cut(item, shape.Face((x, y, 0), (side * math.cos(turn), -math.sin(turn), 0), UPWARD).scoop(line, half=.06))
    for item, y, lean, line in ((left, -.0215, 13, [(-1.000, -.001), (-.930, .021), (-.860, -.001)]), (left, -.0255, -8, [(-.790, -.001), (-.745, .015), (-.655, -.001)]), (shoe, -.0300, -12, [(-1.465, -.001), (-1.405, .018), (-1.300, -.001)]),
                                (right, -.0205, -11, [(-1.180, -.001), (-1.095, .021), (-1.030, -.001)]), (right, -.0255, 9, [(-.715, -.001), (-.665, .017), (-.615, -.001)])):
        cut(item, shape.Face((0, y, 0), OUTWARD, UPWARD).scoop(line, lean, half=.82))

    # ---- the rails: the lower one carries the slab, the upper one is a crooked stick on the posts' tenons, split at one end
    low = add(flat([(-.807, -.597), (-.42, -.606), (-.10, -.590), (.36, -.604), (.802, -.592), (.797, -.521), (.10, -.518), (-.801, -.520)], -.048, .057), "low rail")
    top = add(flat([(-.806, .531), (-.34, .538), (.22, .530), (.807, .534), (.801, .563), (.585, .592), (.12, .575), (-.40, .593), (-.791, .559)], -.050, .072), "top rail")
    for item, y, z, slope, line in ((low, -.048, -.519, 44, [(-.9, .013), (-.42, .004), (-.08, .017), (.30, .005), (.60, .016), (.9, .004)]), (low, -.048, -.598, -48, [(-.9, .006), (-.52, .020), (-.16, .006), (.44, .018), (.9, .006)]),
                                    (top, -.050, .533, -42, [(-.9, .015), (-.36, .004), (.24, .016), (.9, .005)]), (top, -.050, .584, 38, [(-.9, .005), (-.40, .018), (.05, .004), (.52, .017), (.9, .002)])):
        turn = math.radians(slope)
        cut(item, shape.Face((0, y, z), (0, -math.cos(turn), math.sin(turn)), RIGHTWARD).scoop(line, half=.07))
    for item, z, y, lean, line in ((low, -.56, -.048, 16, [(-.655, -.001), (-.590, .020), (-.515, -.001)]), (low, -.56, -.048, -12, [(-.345, -.001), (-.250, .023), (-.200, .007), (-.130, .015), (.010, -.001)]), (low, -.56, -.048, 11, [(.420, -.001), (.470, .021), (.610, -.001)]),
                                   (top, .56, -.050, -15, [(-.665, -.001), (-.615, .020), (-.430, -.001)]), (top, .56, -.050, 13, [(.030, -.001), (.150, .023), (.205, -.001)])):
        cut(item, shape.Face((0, y, z), OUTWARD, RIGHTWARD).scoop(line, lean, half=.09))
    cut(top, shape.Face((0, -.050, .554), OUTWARD, RIGHTWARD).split([(.44, .006, 0, 0), (.58, .000, .006, .014), (.72, .006, .008, .024), (.83, .001, .013, .034), (.88, .001, 0, 0)]))

    # ---- the brace, a crooked stick from the right post's foot to the lower rail, and the trough that lies over it
    add(strut([(.722, -1.300), (.470, -1.010), (.262, -.745), (.180, -.560)], (.080, .070, .076, .086), -.014, .042), "brace")
    trough = add(flat([(.250, -.838), (.520, -.850), (.736, -.836), (.742, -.768), (.262, -.760), (.244, -.790)], -.047, .054), "trough")
    cut(trough, shape.solid([[Vector((x, y, z)) for x, y in ((a, c), (b, c), (b, d), (a, d))] for z, a, b, c, d in ((-.752, .372, .672, -.087, .044), (-.808, .424, .624, -.029, .006))]))
    cut(trough, shape.Face((0, -.047, -.846), (0, -.71, -.71), RIGHTWARD).scoop([(.22, .010), (.40, .024), (.56, .008), (.76, .020)], half=.05))
    cut(trough, shape.Face((.250, -.047, 0), (-.80, -.60, 0), UPWARD).scoop([(-.86, .016), (-.74, .009)], half=.05))

    # a stump of chalk lies in it, worn askew as the strokes show it
    stump = [Vector((x, y, z)) for x, y, z in ((.505, -.024, -.8095), (.505, -.001, -.8095), (.505, .000, -.7880), (.505, -.022, -.7865))]
    turn = [Vector((.047, .006, .001)), Vector((.057, .007, .000)), Vector((.052, .007, .000)), Vector((.041, .005, .001))]
    add(shape.solid([stump, [p + t for p, t in zip(stump, turn)]]), "stump", "chalk")

    # ---- the feet: a band round the shoe, wedges in the holes
    band = [(-.7965, -.0355), (-.671, -.0365), (-.6595, -.026), (-.660, .076), (-.669, .0855), (-.795, .0855), (-.8065, .077), (-.8060, -.026)]
    add(shape.solid([[Vector((x, y, z + (x + .73) * .12)) for x, y in band] for z in (-1.232, -1.197)]), "band", "iron")
    add(wedge(-.6655, .026, (1, 0), .066, .044, .142, .020), "wedge", grain="z")
    add(wedge(.668, .024, (-1, 0), .060, .046, .172, -.022), "wedge", grain="z")
    add(wedge(.728, -.018, (0, -1), .056, .026, .088, -.018), "wedge", grain="z")

    # ---- pegs through every lap; three hooks and a cleat on the slab's edges, two irons over the crack
    for x, z, y in ((-.768, .548, -.050), (.742, .566, -.050), (-.768, -.543, -.048), (-.726, -.576, -.048), (.752, -.560, -.048), (.196, -.552, -.048), (.715, -1.262, -.019), (.716, -.800, -.047), (.302, -.806, -.047)):
        size = chance.uniform(.0125, .0155)
        add(shape.Face((x, y, z), OUTWARD, UPWARD).cone(0, 0, size, size * .72, .012, -.0085, sides=5, turn=chance.uniform(0, 1.2)), "peg")
    for side, z, tall, reach, tip in ((-1, .225, .027, .708, .005), (1, .215, .031, .716, -.003), (1, -.120, .024, .704, .006)):
        line = [(.792, -.028), (.794, -.041), (.766, -.0415), (.749, -.0265), (reach + .003, -.0250), (reach, -.0135), (.752, -.0135), (.768, -.028)]
        add(shape.solid([[Vector((side * x, y, z + s * tall / 2.0 * (1.0 if x > .75 else .70) + (tip if x < .74 else 0.0))) for x, y in line] for s in (-1, 1)]), "hook", "iron")
        add(shape.Face((side * .780, -.0410, z), OUTWARD, UPWARD).cone(0, 0, .0095, .0045, .004, -.0070, turn=chance.uniform(0, 1.5)), "hook nail", "iron")
    a, line = math.radians(24), [(-.032, -.012), (-.010, -.019), (.052, -.017), (.078, -.006), (.074, .010), (.030, .017), (-.028, .013)]
    cleat = add(flat([(-.772 + u * math.cos(a) - v * math.sin(a), -.315 + u * math.sin(a) + v * math.cos(a)) for u, v in line], -.049, -.009), "cleat")
    cut(cleat, shape.Face((-.728, -.049, 0), (.42, -.91, 0), UPWARD).scoop([(-.40, .009), (-.20, .009)], half=.08))
    add(shape.Face((-.773, -.049, -.315), OUTWARD, UPWARD).cone(0, 0, .0125, .0090, .007, -.0085, sides=5), "peg")
    add(staple(.533, .335, 19, .135), "staple", "iron")
    add(staple(.640, .112, -13, .105), "staple", "iron")

    for item in parts:
        shape.tidy(item)
        kit.unwrap(item, grain=item["grain"])
        del item["grain"]
    kit.join(parts, name)
    return kit.finish(name)


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    sys.exit(0 if build() else 1)
