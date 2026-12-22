"""far_pier: the wall at the end of the world.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/far_pier.py -- far_pier

What it does in the game: it ends the bridge. The warden walks up to 30 cm from it and holds a lantern against it; a
nest sobs inside it, and dust falls from its top. How it is held together: by weight alone. Long stones lie over the
joints of the course below, corner stones reach round the corner by turns, small ones are wedged in where three meet.
Two stones stand out 5 cm under the ends of the side beams and carry them. The beds have sunk 5 cm in the middle and
the face has come forward there, most at N, where the nest sits.

N is the stone for the nest: 1.25 x 0.85 m, its middle at (0, the face, 1.2 m over the deck). To swap it later:
build(name, without="N") makes the wall with a hole; stones(collection)["N"] is the block that fits it, to be cracked.

The rail posts, the ropes and the side beams all end at the plane of the wall, so the stones behind them keep back.
How a wall is made from a drawing: masonry.py. Names of stones: the letter, then h2, h3 ... as one reads the drawing.
"""
import math
import pathlib
import random
import sys

import bpy

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import masonry
import shape

SEED = 3
UP = [2.50, 2.31, 2.03, 1.745, 1.46, 1.17, 0.89, 0.61, 0.33, 0.03, -0.27, -0.56, -0.86, -1.18, -1.50, -1.83, -2.16, -2.50]
ACROSS = [-3.50, -3.24, -3.00, -2.74, -2.50, -2.24, -2.00, -1.76, -1.52, -1.28, -1.04, -0.82, -0.61, -0.36, -0.11,
          0.14, 0.39, 0.63, 0.88, 1.14, 1.40, 1.66, 1.92, 2.18, 2.44, 2.70, 2.97, 3.24, 3.50]
DEEP = [-2.0 + 0.25 * k for k in range(17)]
# N the nest's stone, T the long one that takes the weight off it, B and D under the ends of the side beams.
FRONT = """
aaaaabbbbccccccddddeeeefffff
gggggghhiiiijjjjkkkkkllllmmm
nnnoooooiiiipppqqqqrrllllmmm
nnnsssstttuuuuuqqqqvvvwwxxxx
yyyyzzztttTTTTTTTbbvvvwwxxxx
yyyyccdddeeeNNNNNbbgggggxxxx
yyyyccdddhhhNNNNNiiijjjjjkkk
lllllmmmmhhhNNNNNiiinnnnoooo
ppqqqqqrrrrsssssssttuuuuoooo
ppqqqqqvvvwwwxxxxxttyyyzzzzz
aaaabbccccwwwdddeeeefffzzzzz
aaaabbggghhhhhiieeeefffjjkkk
lllBBBBnnhhhhhoooopppDDDDkkk
lllBBBBrrrsstttuuupppDDDDvvv
wwwwwxxxxxsstttyyyyyzzzzzvvv
wwwwwaaabbbbbccyyyyydddeeeee
fffgggggbbbbbhhhiiiidddeeeee
"""
# The two sides, as one looks at them; the corner stones of the front cover the dots. Nobody ever stands there.
LEFT = """
aaaaaabbbccccc..
aaaaaaeeeccccc..
aaaaaaeeegg.....
iiijjjjjkkk.....
lllllmmmkkknnn..
lllllmmmpppnnn..
qqqqrrrrrsssss..
ttttttuuusssss..
ttttttwwwww.....
ttttttyyyzz.....
aaaaabbbbzzccc..
eeefffffgggggg..
eeefffffhhh.....
jjjjjkkkhhh.....
jjjjjlllllmmmm..
oooopppqqqmmmm..
ooooppprrrr.....
"""
RIGHT = """
..bbbbbcccdddddd
.....fffffdddddd
.....ggghhhiiiii
..kkkkkkhhhlllll
..mmmmmnnnnlllll
..mmmmmooopppppp
.....rrrsspppppp
..uuurrrvvvvvwww
..xxxxxyyyyyywww
..xxxxxaaabbbbbb
..xxxxxaaabbbbbb
.....dddddbbbbbb
.....eeefffgghhh
.....eeejjjjjhhh
.....kkkkllmmmmm
..oooooopppmmmmm
..oooooopppmmmmm
"""
# The ledge the dust falls from: how high each slab ends, how far it stands out of the wall.
LEDGE = {"a": (2.500, .100), "b": (2.425, .115), "c": (2.470, .105), "d": (2.385, .085), "e": (2.480, .118), "f": (2.515, .095)}
# Small stones wedged in where three meet: (row, column) of the cells' corner: metres to the left, to the right, high.
PINS = {(4, 15): (.12, .08, .075), (7, 6): (.08, .13, .08), (8, 9): (.07, .12, .08), (6, 19): (.10, .06, .07), (9, 11): (.12, .09, .08),
        (3, 7): (.09, .11, .075), (8, 20): (.07, .11, .075), (10, 6): (.11, .07, .075), (3, 19): (.10, .08, .08), (10, 13): (.09, .10, .07)}
# Dressed by hand: metres out, degrees it looks right and up, strokes (toward which side, how wide, how steep).
DRESS = {
    "N": (0.034, (-2.0, 1.5), [(207, .27, 19), (14, .24, 21), (80, .05, 50), (318, .10, 44)]),
    "T": (0.022, (1.0, -5.0), [(272, .075, 46), (8, .16, 27), (135, .06, 50)]),
    "B": (0.070, (0.0, -2.0), [(270, .08, 46), (200, .10, 40)]),
    "D": (0.070, (0.0, -2.0), [(270, .07, 46), (335, .11, 40)]),
}
# Flakes that broke off a rim, where the load sits: side, where along it, how wide, how far in, how deep, lean.
CHIPS = {
    "N": [("up", .24, .46, .24, .055, 16), ("down", .22, .24, .08, .045, -8)],
    "T": [("down", .66, .40, .11, .045, -10)],
    "h2": [("up", .35, -.22, .09, .040, 10)], "i2": [("down", .60, .26, .11, .045, 6)], "e3": [("up", .55, .30, .14, .045, 10)],
    "s2": [("up", .30, .40, .10, .040, 10), ("down", .74, -.20, .08, .040, 0)], "q": [("down", .32, .34, .17, .050, 12)],
    "u": [("up", .55, -.30, .09, .040, 8)], "t": [("down", .42, .25, .13, .050, -14)], "v": [("up", .40, .30, .14, .045, 10)],
    "d2": [("up", .60, -.26, .12, .045, 9)], "g2": [("down", .35, .36, .10, .045, 8)], "m2": [("down", .40, -.28, .10, .040, -6)],
    "q2": [("up", .62, .36, .16, .050, -10)],
    "a": [("down", .30, .25, .07, .050, 8)], "b": [("down", .45, .22, .07, .050, 12)], "c": [("down", .30, .30, .08, .050, -14), ("up", .58, .26, .06, .050, 10)],
    "d": [("down", .62, -.24, .07, .050, 12)], "e": [("down", .35, .26, .08, .055, 10)],
}
# Layers that split off across a whole long stone: where, over what length, how deep, lean.
SCORES = {"j2": (.40, .46, .040, 14), "x2": (.55, -.42, .038, -12), "k": (.35, .50, .042, 16), "o": (.58, .36, .038, -12)}


def step(low, high, x):
    x = min(1.0, max(0.0, (x - low) / (high - low)))
    return x * x * (3.0 - 2.0 * x)


def sag(s, t):
    """The beds hang in the middle, less toward the foot, and no two lie quite level."""
    return -0.055 * (1.0 - (s / 3.5) ** 2) * step(-2.2, -0.4, t) * (1.0 - 0.4 * step(1.5, 2.5, t)) + 0.013 * s * math.sin(3.1 * t + 1.0) * step(-2.5, -1.5, t) * step(2.5, 2.0, t)


def belly(s, t):
    """The face comes forward at N, goes back under the ledge, and forward again at the foot."""
    return 0.040 * math.exp(-(s / 1.7) ** 2 - ((t - 0.7) / 1.1) ** 2) - 0.022 - 0.045 * step(1.4, 2.4, t) + 0.018 * step(-0.6, -1.3, t)


def behind_the_bridge(r0, r1, c0, c1):
    """Whether a rail post, a rope or a side beam ends in front of this stone."""
    return UP[r0] > -0.8 and UP[r1] < 0.6 and any(ACROSS[c0] < x + 0.06 and ACROSS[c1] > x - 0.06 for x in (-2.5, -2.3, 2.3, 2.5))


def stones(collection):
    """Every stone of the pier as an object in its place: {name: object}. The names of the sides begin with left, right."""
    chance = lambda key: random.Random("%d %s" % (SEED, key))  # each stone its own, so that one can be changed alone
    hold = {(12, c): (None, -0.875) for c in (3, 4, 5, 6, 7, 21, 22, 23, 24, 25)}  # the bearing stones' tops, 5 mm into the beams
    front = masonry.Wall(FRONT, ACROSS, UP, ((0, -2, 0), (1, 0, 0), (0, -1, 0)), chance("front"), sag, belly, PINS, hold)
    last, out = len(UP) - 1, {}
    walls = {"left": masonry.Wall(LEFT, DEEP, UP, ((-3.5, 0, 0), (0, -1, 0), (-1, 0, 0)), chance("left"), hold={(r, 16): (None, front.t[r][0]) for r in range(last + 1)}),
             "right": masonry.Wall(RIGHT, DEEP, UP, ((3.5, 0, 0), (0, 1, 0), (1, 0, 0)), chance("right"), hold={(r, 0): (None, front.t[r][28]) for r in range(last + 1)})}

    def add(key, made, wall):
        made = out[key] = shape.put(collection, made, "stone", "stone_dark")
        for one in CHIPS.get(key, []):
            masonry.chip(made, wall, key, *one)
        if key in SCORES:
            masonry.score(made, wall, key, *SCORES[key])
        made.data.transform(wall.frame)

    for key, place in front.stones.items():
        r0, r1, c0, c1 = place
        some, dressed, ends, deep = chance(key).uniform, DRESS.get(key), {}, masonry.CORE
        most = 0.0 if key not in "BD" and behind_the_bridge(*place) else masonry.MOST
        if r0 == 0:
            ends, deep = {"up": LEDGE[key][0], "down": front.t[1][(c0 + c1) // 2] + 0.006}, 0.45
            dressed = (LEDGE[key][1], (some(-1.5, 1.5), some(-6, 6)), [(90 + some(-8, 8), some(.03, .07), 45), (chance(key).choice((30, 150, 210, 330)), some(.05, .10), 48)])
        if key in "BD":
            ends = {"up": -0.875}
        if r1 == last:
            ends = {"down": UP[last] + some(-0.03, 0.05)}
        views = [masonry.View(front, place, dressed, (), ends, most)]
        if c0 == 0 or c1 == 28:  # it reaches round the corner: long where it is short in front
            side = walls["left" if c0 == 0 else "right"]
            row = side.rows[r0]
            reach = (len(row.rstrip(".")), 16) if c0 == 0 else (0, len(row) - len(row.lstrip(".")))
            _level, lean, made = masonry.strokes(chance(key + " side"), *side.middle(r0, r1, *reach)[1:])
            views[0].turns = ("left",) if c0 == 0 else ("right",)
            views.append(masonry.View(side, (r0, r1, *reach), (some(-0.075, 0.0), lean, made), ("right" if c0 == 0 else "left", *ends), None, 0.03))
        add(key, masonry.block(views, chance(key), deep), front)
    for spot in PINS:
        add("pin %d %d" % spot, front.pin(spot, chance(spot)), front)
    for side, wall in walls.items():
        for key, place in wall.stones.items():
            r0, r1, c0, c1 = place
            some, ends = chance(side + key).uniform, {}
            if r0 == 0:
                ends["up"] = UP[0] + some(-0.07, 0.0)
            if r1 == last:
                ends["down"] = UP[last] + some(-0.03, 0.03)
            if c0 == 0 or c1 == 16:  # the pier's back, toward the Far Side
                ends["left" if c0 == 0 else "right"] = (-2.0 if c0 == 0 else 2.0) * some(0.985, 1.01)
            add(side + " " + key, masonry.block([masonry.View(wall, place, None, (), ends, 0.02)], chance(side + key), 0.45 if r0 == 0 else masonry.CORE), wall)
    return out


def build(name, without=""):
    """The whole wall. `without`: the names of stones to leave out, with a blank between two."""
    collection = kit.start(name, reference=False)
    named = stones(collection)
    for key in without.split():  # out of the collection too, else the export writes it beside the wall
        bpy.data.objects.remove(named.pop(key))
    parts = list(named.values())
    parts.append(shape.put(collection, masonry.core((-3.31, -1.81, -2.42), (3.31, 1.99, 2.36)), "core", "stone_dark"))
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["far_pier"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
