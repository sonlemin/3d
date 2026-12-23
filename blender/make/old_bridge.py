"""old_bridge: what is left of the long bridge behind the far pier.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/old_bridge.py -- old_bridge

What it does in the game: over the right rail the player sees that this bridge once went on, how far, and how it ended.
It is never lit: a black shape before the fog, 55 to 160 m away, so everything here is made for its outline.

What happened to it, and in this order. The fourth pier broke off below its deck. The deck that lay on it came down on
that side and hangs from the third pier like a ladder. That weight pulls the third pier over; it leans toward the gap,
and the deck behind it, which is nearly whole, sags and twists with it. Over the gap, 72 m wide, one rope still goes to
the fifth pier, which nobody can reach. The first deck of all was taken up for its planks; its ropes are still there.

How it is held together: as ours is. Two side beams and eight planks to a section, a post at each end, ropes for a rail;
the piers are big stones laid dry on needles of rock. The bridge bends because the needles stand in a bend. Its deck
climbs, 8 m in 100: else the fog behind it would be too dark to show it.
Places on a pier: x across the bridge to the right, y along it, z up from its own deck.
"""
import math
import pathlib
import random
import sys

from mathutils import Matrix, Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import cliff_town as cliff
import kit
import shape

SEED = 11
RADIUS = 85.0
DECK = [(-1.0, 0.0), (4.0, 0.0), (36.0, 3.4), (72.0, 6.2), (108.0, 8.0), (144.0, 8.6), (220.0, 8.6)]  # metres along the line, the deck's height
SECTION = 5.33
Z = Vector((0.0, 0.0, 1.0))


def level(s):
    """The deck's height after s metres."""
    for a, b in zip(DECK, DECK[1:]):
        if s <= b[0]:
            return a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0])
    return DECK[-1][1]


def frame(s, z=None):
    """Where the bridge is after s metres: x across it to the right, y along it, z up from its deck."""
    a = s / RADIUS
    return Matrix.Translation((RADIUS * (1.0 - math.cos(a)), RADIUS * math.sin(a), level(s) if z is None else z)) @ Matrix.Rotation(-a, 4, "Z")


def tilt(degrees, axis):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def under(line):
    """Whether something at (a, z) is still there: below a broken line of (a, z)."""
    def left(a, z):
        for (a0, z0), (a1, z1) in zip(line, line[1:]):
            if a <= a1:
                return z < z0 + (z1 - z0) * max(0.0, a - a0) / (a1 - a0)
        return z < line[-1][1]
    return left


class Works:
    """What is built: solids by material, each put where a frame says."""

    def __init__(self, collection):
        self.collection, self.parts = collection, []

    def add(self, made, material, move=None):
        self.parts.append(shape.put(self.collection, made, material, material, move))


# ---- timber and rope


def timber(chance, a, b, wide, high, up=Z, split=(0.0, 0.0)):
    """A squared piece from a to b. split: how far its two ends are torn, in metres."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.cross(up).normalized()
    top, some, rings = side.cross(way), chance.uniform, []
    for end, torn, out in ((a, split[0], -1.0), (b, split[1], 1.0)):
        rings.append([end + side * (i * wide / 2.0 * some(0.9, 1.0)) + top * (j * high / 2.0 * some(0.9, 1.0)) - way * out * (some(0.0, 1.0) * torn) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return shape.solid(rings)


def section(works, chance, move, long=SECTION, gone=(), short=(), beams=(True, True), posts=(True, True), wood="wood_beam", askew=()):
    """One section, built as ours are: two side beams, eight planks across, a post at the near end of each side."""
    some, askew = chance.uniform, dict(askew)
    for side, there in zip((-1, 1), beams):
        if there:
            works.add(timber(chance, (side * 2.375, -0.05, -0.36), (side * 2.375, long + 0.05, -0.36), 0.30, 0.46), "wood_beam", move)
    for k in range(8):
        if k in gone:
            continue
        y, slope = long * (k + 0.5) / 8.0, math.tan(math.radians(some(-1.5, 1.5) + askew.get(k, 0.0)))
        left, right = -2.5 + some(-0.12, 0.12), 2.5 + some(-0.12, 0.12)
        if k in short:
            left, right = chance.choice(((left, some(-0.6, 1.0)), (some(-1.0, 0.6), right)))
        works.add(timber(chance, (left, y + slope * left, -0.05 + some(-0.02, 0.02)), (right, y + slope * right, -0.05 + some(-0.02, 0.02)), 0.50, 0.14, split=(0.35, 0.35) if k in short else (0.0, 0.0)), wood, move)
    for side, there in zip((-1, 1), posts):
        if there:
            works.add(timber(chance, (side * 2.5, 0.10, -0.55), (side * (2.5 + some(-0.06, 0.06)), 0.10 + some(-0.10, 0.10), 1.15), 0.18, 0.18, up=Vector((0, 1, 0))), "wood_beam", move)


def rope(works, points, thick=0.07, step=1.8, sides=4, material="wood_beam"):
    works.add(shape.tube(shape.smooth(points, step), thick, sides), material)


def hang(a, b, deep, count=6):
    """The points of a rope from a to b that hangs `deep` metres through in its middle."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, k / count) - Z * (4.0 * deep * (k / count) * (1.0 - k / count)) for k in range(count + 1)]


# ---- stone


def shaft(works, chance, move, foot, top=-0.62, keep=None, half=(3.5, 2.0), batter=0.035, plain=9.0, small=False):
    """The body of a pier from `foot` up to `top`: courses of stones that go right through, big ones where nobody sees.
    keep(x, y, z): which stones are still there. small: more of them, for a pier that broke."""
    z, k, some = top, 0, chance.uniform
    while z > foot:
        near = top - z < plain
        high = some(0.80, 1.20) if near else some(1.5, 2.2)
        a, b = (h + batter * (top - z) for h in half)
        inner = [some(-0.18, 0.18)] if k % 2 == 0 or a < 1.6 else [some(-0.45, -0.25), some(0.22, 0.48)]
        inner = [some(-0.6, -0.4), some(-0.1, 0.1), some(0.4, 0.6)] if small and near else inner
        cuts = [-a, *(share * a for share in inner), a]
        for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            y = some(-0.3, 0.3) * b
            for j, (y0, y1) in enumerate(((-b, y), (y, b)) if (i + k) % 2 or (small and near) else ((-b, b),)):
                if keep and not keep((x0 + x1) / 2.0, (y0 + y1) / 2.0, z - high / 2.0):
                    continue
                over = 0.008 + 0.009 * ((2 * i + j) % 4) + some(0.0, 0.005)  # no two neighbours end in one plane
                low = (x0 - (some(0.0, 0.18) if i == 0 else 0.02), y0 - some(0.02, 0.16), z - high - over)
                works.add(cliff.block(chance, low, (x1 + (some(0.0, 0.18) if x1 == a else 0.02), y1 + some(0.02, 0.16), z + over)), "stone_dark", move)
        z, k = z - high, k + 1


def ledge(works, chance, move, out=0.42, high=0.62, gone=()):
    """The course the deck lies on: long stones that stand out all round."""
    some = chance.uniform
    cuts = [-3.5 - out, some(-2.4, -1.6), some(-0.6, 0.4), some(1.5, 2.3), 3.5 + out]
    for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        if k not in gone:
            works.add(cliff.block(chance, (x0 - 0.02, -2.0 - out - some(0.0, 0.16), -high), (x1 + 0.02, 2.0 + out + some(0.0, 0.16), some(-0.03, 0.02))), "stone_dark", move)


def wall(works, chance, move, x, y, left, along="x", high=(0.74, 1.02), most=8.0, long=1.5):
    """A wall of big stones: x and y its extent; left(a, z): which of them still stand, a being the place along it."""
    z, k, some = 0.0, 0, chance.uniform
    axis = "xy".index(along)
    while z < most:
        tall = some(*high)
        a0, a1 = (x, y)[axis]
        cuts, a = [a0], a0 + some(0.45, 1.0) * long * (0.6 if k % 2 else 1.0)
        while a < a1 - 0.35 * long:
            cuts.append(a)
            a += some(0.7, 1.15) * long
        for b0, b1 in zip(cuts, cuts[1:] + [a1]):
            if not left((b0 + b1) / 2.0, z + tall / 2.0):
                continue
            low, top = [x[0] - some(0, 0.09), y[0] - some(0, 0.09), z - 0.02], [x[1] + some(0, 0.09), y[1] + some(0, 0.09), z + tall + 0.02]
            low[axis], top[axis] = b0 - 0.015, b1 + 0.015
            works.add(cliff.block(chance, low, top, 1.8, 2), "stone_dark", move)
        z, k = z + tall, k + 1


def gate(works, chance, move, left, arch=range(9), spring=3.6, top=8.4, half=2.4, deep=1.1, ring=0.80):
    """A gate over the deck: two jambs, an arch of nine wedge stones, a wall above it. left(x, z): what still stands of
    the wall; arch: which of the wedge stones, from the left."""
    z, k, some = 0.0, 0, chance.uniform
    while z < top - 0.2:
        high = min(some(0.72, 0.98), top - z)
        over = z + high / 2.0 - spring
        inner = half if over < 0.0 else math.sqrt(max(0.0, (half + 0.42) ** 2 - over ** 2))
        for side in (-1.0, 1.0):
            cuts = [inner, 3.5] if k % 2 or 3.5 - inner < 1.5 else [inner, (inner + 3.5) / 2.0 + some(-0.3, 0.3), 3.5]
            for x0, x1 in zip(cuts, cuts[1:]):
                if left(side * (x0 + x1) / 2.0, z + high / 2.0):
                    a, b = sorted((side * (x0 - 0.01), side * (x1 + (some(0.0, 0.14) if x1 == 3.5 else 0.02))))
                    works.add(cliff.block(chance, (a, -deep - some(0.0, 0.10), z - 0.02), (b, deep + some(0.0, 0.10), z + high + 0.02), 1.8, 2), "stone_dark", move)
        z, k = z + high, k + 1
    for k in arch:
        a, b, low, high = math.pi * k / 9.0, math.pi * (k + 1) / 9.0, half - some(0.0, 0.07), half + ring * some(0.90, 1.16)
        points = [(-r * math.cos(t), spring + r * math.sin(t)) for r, t in ((low, a - 0.01), (low, b + 0.01), (high, b + 0.01), (high, a - 0.01))]
        works.add(shape.prism(points, -deep - 0.10 - some(0.0, 0.10), deep + 0.10 + some(0.0, 0.10), "y"), "stone_dark", move)


def needle(works, luck, s, lean=None):
    """The rock a pier stands on, from the black up to where the masonry begins: a head over a neck, and a horn of rock
    that comes up beside the stones. lean: what moves its head, if it broke off its neck."""
    foot, out, slim, drop, flip = NEEDLES[s]
    here, key = frame(s, 0.0), "needle %d" % s

    def place(plan, wide=1.0):
        return [tuple((here @ Vector((x * wide, y * flip * wide, 0.0))).xy) for x, y in plan[::flip]]

    head = [(-4.9, -2.6), (0.8, -3.6), (5.0, -2.3), (4.6, 2.9), (-0.8, 3.7), (-4.5, 2.6)]
    horn = [(2.9, -2.2), (5.3, -1.4), (5.1, 1.9), (3.1, 2.4)]
    neck = [(-3.2, -2.0), (0.4, -2.9), (3.3, -1.6), (3.0, 2.2), (-0.9, 2.8), (-3.0, 1.8)]
    for part, plan, low, high, over, kind in (("head", place(head), foot - drop, foot + 1.0, out, cliff.BLOCKS), ("horn", place(horn), foot - 5.0, foot + 3.6, 0.7 * out, cliff.PILLARS), ("neck", place(neck, slim), -31.1, foot - drop + 2.0, -5.0, cliff.SLABS)):
        chance = luck(key + part)
        for piece in cliff.crack(cliff.mass(plan, low, high, over), chance, lambda place: 3.1, kind):
            works.add(cliff.chipped(piece, chance), "stone_dark", lean if part != "neck" else None)
    # a plain solid deep inside each: no crack is open to the other side
    works.add(cliff.done(cliff.mass(place(head, 0.62), foot - drop + 0.5, foot + 0.4, out)), "stone_dark", lean)
    works.add(cliff.done(cliff.mass(place(neck, 0.58 * slim), -30.8, foot - drop + 1.4, -5.0)), "stone_dark")


# ---- the bridge, pier by pier and span by span

# The rock under each pier: how high the masonry begins, how many degrees its head leans out, how thick its neck is, how
# far its head goes down, which way round it stands.
NEEDLES = {36: (-15.5, 4.0, 1.30, 9.0, 1), 72: (-10.5, 13.0, 0.85, 8.0, -1), 108: (-13.5, 9.0, 0.95, 7.0, 1), 144: (-18.5, 3.0, 1.15, 5.0, -1), 180: (-7.0, 11.0, 0.72, 10.0, 1)}
LEAN = 8.0  # degrees the third pier leans, half toward the gap, half toward its right


def piers(works, luck):
    """The five piers. Returns where the deck of each one is."""
    moves = {s: frame(s) for s in NEEDLES}
    turn = Matrix.Rotation(math.radians(LEAN), 4, Vector((-math.cos(math.radians(48)), math.sin(math.radians(48)), 0.0)))
    moves[108] = moves[108] @ Matrix.Translation((0, 0, -28)) @ turn @ Matrix.Translation((0, 0, 28))
    for s in NEEDLES:
        needle(works, luck, s, moves[108] @ frame(108).inverted() if s == 108 else None)
    deep = {s: NEEDLES[s][0] - level(s) for s in NEEDLES}
    # the first: its gate still stands, and where its wall fell the arch lies bare
    shaft(works, luck("shaft 1"), moves[36], deep[36])
    ledge(works, luck("ledge 1"), moves[36])
    gate(works, luck("gate 1"), moves[36], under([(-3.5, 9.3), (-2.4, 9.3), (-2.2, 8.4), (-0.7, 8.3), (0.1, 6.9), (1.6, 6.0), (2.4, 5.3), (3.5, 5.0)]), top=9.2)
    # the second: half an arch, and a bite out of its neck
    shaft(works, luck("shaft 2"), moves[72], deep[72], keep=lambda x, y, z: not (x < -1.7 and -4.2 < z < -1.2))
    shaft(works, luck("foot 2"), moves[72] @ Matrix.Translation((4.1, 0.2, 0)), deep[72] + 1.0, top=-3.1, half=(1.0, 1.5), batter=0.07)
    ledge(works, luck("ledge 2"), moves[72], gone=(0,))
    gate(works, luck("gate 2"), moves[72], under([(-3.5, 7.8), (-2.9, 7.8), (-2.7, 6.9), (-1.9, 6.8), (-1.7, 0.0), (2.39, 0.0), (2.4, 1.7), (2.96, 1.8), (3.0, 3.4), (3.5, 3.4)]), arch=range(4), top=7.8)
    # the third leans
    shaft(works, luck("shaft 3"), moves[108], deep[108], keep=lambda x, y, z: not (x > 1.7 and y < 0.0 and -5.5 < z < -3.0))
    ledge(works, luck("ledge 3"), moves[108], gone=(1,))
    wall(works, luck("wall 3 right"), moves[108], (2.1, 3.6), (-1.6, 1.5), under([(-1.6, 2.7), (-0.8, 3.0), (-0.7, 4.3), (-0.2, 5.8), (0.8, 5.9), (0.9, 4.9), (1.5, 4.8)]), "y", long=1.2)
    wall(works, luck("wall 3 left"), moves[108], (-3.6, -2.5), (-1.5, 1.4), under([(-1.5, 1.4), (0.1, 1.5), (0.2, 2.8), (1.4, 2.8)]), "y", long=1.2)
    # the fourth broke off below the deck, deepest where the deck pulled; one corner still stands up
    left = under([(-4.0, -9.0), (-1.7, -8.0), (-1.6, -5.5), (0.6, -5.1), (0.7, -4.3), (1.9, -4.2), (2.0, -0.9), (4.0, -0.8)])
    shaft(works, luck("shaft 4"), moves[144], deep[144], keep=lambda x, y, z: left(0.59 * x + 0.81 * y, z), small=True)  # as one sees it from our bridge
    # the fifth: what is left of a tower
    shaft(works, luck("shaft 5"), moves[180], deep[180], half=(3.2, 1.9))
    ledge(works, luck("ledge 5"), moves[180], gone=(3,))
    wall(works, luck("wall 5 left"), moves[180], (-3.4, -2.3), (-1.9, 2.0), under([(-1.9, 2.4), (0.2, 2.4), (0.3, 1.4), (2.0, 1.4)]), "y", most=5.2, long=1.3)
    wall(works, luck("wall 5 right"), moves[180], (2.3, 3.4), (-1.9, 2.0), under([(-1.9, 1.0), (-0.6, 1.1), (-0.5, 2.4), (0.3, 2.6), (0.4, 5.3), (1.2, 5.4), (1.3, 4.4), (2.0, 4.3)]), "y", most=5.3, long=1.1)
    return moves


def first_deck(works, luck, moves):
    """A few metres right behind the far pier, and then only ropes."""
    chance = luck("A")
    section(works, chance, frame(0.0), gone=(5, 6, 7), short=(4,), wood="wood_deck", beams=(False, False), askew={3: -4.0, 4: 7.0})
    works.add(timber(chance, (-2.375, -0.05, -0.36), (-2.375, 3.9, -0.40), 0.30, 0.46, split=(0.0, 0.9)), "wood_beam")
    works.add(timber(chance, (2.375, -0.05, -0.36), (2.36, 7.4, -0.62), 0.30, 0.46, split=(0.0, 1.5)), "wood_beam")
    works.add(timber(chance, (-2.40, 3.5, -0.42), (-2.05, 6.0, -2.3), 0.26, 0.40, split=(0.8, 1.0)), "wood_beam")  # it broke, and hangs in its rope
    for x, end in ((-2.5, (-2.7, 5.4, -1.9)), (2.5, (2.9, 3.4, -2.6))):
        rope(works, [Vector((x, -0.3, 1.0)), Vector((x, 0.2, 1.0)), Vector((x * 1.02, 1.6, 0.4)), Vector(end)], step=0.8, material="rope")
    a, b = moves[36], moves[72]
    for x, z, deep in ((-2.6, 1.0, 2.4), (2.6, 1.0, 3.9), (0.0, -0.1, 5.4)):
        rope(works, hang(a @ Vector((x, 1.6, z)), b @ Vector((x, -1.8, z)), deep))


def second_deck(works, luck, moves):
    """Nearly whole: it sags, and it twists with the pier that leans."""
    chance, count = luck("D"), 6
    start, end = moves[72] @ Vector((0.0, 1.9, 0.0)), moves[108] @ Vector((0.0, -1.9, 0.0))
    straight, nodes = frame(106.0).translation, []
    for k in range(count + 1):
        t = k / count
        on = frame(74.0 + 32.0 * t).translation + (end - straight) * t * t
        on.z = start.z + (end.z - start.z) * t - 4.0 * 3.4 * t * (1.0 - t)
        nodes.append(on)
    rolls, gone = (2, 10, 19, 25, 21, 13, 7), ((3,), (1, 2, 6), (0, 4, 5, 6), (2,), (3, 4, 5), (6,))
    rails = {-1: [moves[72] @ Vector((-2.6, 1.0, 1.0))], 1: [moves[72] @ Vector((2.6, 1.0, 1.0))]}
    for k in range(count):
        way = nodes[k + 1] - nodes[k]
        along = way.normalized()
        across = along.cross(Z).normalized()
        move = Matrix.Translation(nodes[k]) @ Matrix((across, along, across.cross(along))).transposed().to_4x4() @ tilt((rolls[k] + rolls[k + 1]) / 2.0, "Y")
        section(works, chance, move, long=way.length, gone=gone[k])
        for side in rails:
            rails[side].append(move @ Vector((side * 2.5, 0.1, 1.05)))
    for side in rails:
        rope(works, rails[side] + [moves[108] @ Vector((side * 2.6, -1.0, 1.05))])


def third_deck(works, luck, moves):
    """It lost its hold at the far end: two sections are still held up by the ropes, three hang down from them."""
    chance = luck("C")
    one = moves[108] @ Matrix.Translation((0.0, 2.0, 0.0)) @ tilt(-2, "X")
    section(works, chance, one, gone=(5,))
    two = one @ Matrix.Translation((0.0, SECTION, 0.0)) @ tilt(-6, "X")
    section(works, chance, two, gone=(2, 3))
    knot = two @ Matrix.Translation((0.0, SECTION, 0.0))
    down = -Z                                              # it hangs as a plumb line hangs, whatever the pier does
    across = (knot.to_3x3() @ Vector((1, 0, 0))).normalized()
    across = (across - down * across.dot(down)).normalized()
    here = Matrix.Translation(knot.translation) @ Matrix((across, down, across.cross(down))).transposed().to_4x4() @ tilt(6, "X") @ tilt(3, "Z")
    for k, gone in enumerate(((1, 4, 5), (0, 2, 3, 6), (1, 2, 5, 6))):
        section(works, chance, here, gone=gone, posts=(k == 0, True), askew={k + 3: 9.0, 7: -12.0})
        here = here @ Matrix.Translation((0.0, SECTION, 0.0)) @ tilt(-3, "X")
    for side, foot in ((-1, 2.0), (1, 5.0)):  # what holds it: from the walls of the pier to its outer end
        rope(works, hang(moves[108] @ Vector((side * 2.9, 1.1, foot)), knot @ Vector((side * 2.5, -0.1, 0.9)), 0.35, 4), 0.085)


def last_rope(works, luck, moves):
    """Over the gap goes one rope."""
    rope(works, hang(moves[108] @ Vector((2.9, 0.6, 3.6)), moves[180] @ Vector((-2.8, -1.5, 0.9)), 5.6, 12), 0.09, 3.0)


def loose_ends(works, luck, moves):
    """Beams that stick out into nothing."""
    chance = luck("E")
    works.add(timber(chance, (-2.375, -0.5, -0.36), (-2.375, -6.6, -1.35), 0.30, 0.46, split=(0.0, 1.3)), "wood_beam", moves[180])
    works.add(timber(chance, (2.2, -0.8, -0.40), (2.2, -3.9, -0.75), 0.30, 0.46, split=(0.0, 0.9)), "wood_beam", moves[180])
    works.add(timber(chance, (-3.0, -4.9, -7.6), (1.4, 2.4, -3.9), 0.32, 0.46, split=(0.6, 1.0)), "wood_beam", moves[144])


def build(name):
    collection = kit.start(name, reference=False)
    works = Works(collection)

    def luck(key):
        """Each part has its own chance, so that one can be changed alone."""
        return random.Random("%d %s" % (SEED, key))

    moves = piers(works, luck)
    for part in (first_deck, second_deck, third_deck, last_rope, loose_ends):
        part(works, luck, moves)
    cliff.apart(works.parts)
    whole = kit.join(works.parts, name)
    kit.unwrap(whole, grain="y")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["old_bridge"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
