"""town_pier: the near end of the bridge, the last thing that stands fast.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/town_pier.py -- town_pier

What it does in the game: it carries the paving and the gate. Its face is seen from under the deck, by whoever hangs or
climbs over a gap; its top shows as a bare metre left and right of the paving, in the gate's light. How it is held
together: like the far pier, by weight. Its top course is made of the biggest blocks, 37 cm high; they go right through
from the paving to the edge, by turns with pairs of smaller ones. Two stones stand out 5 cm under the ends of the side
beams. Where the paving lies, the top is a plain bed, half a millimetre under the deck: it shows as a dark line in the
paving's joints.

One stone can show in three drawings: a capital letter is the same stone wherever it stands.
How a wall is made from a drawing: masonry.py.
"""
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import masonry
import shape

SEED = 5
UP = [1.00, 0.625, 0.30, -0.025, -0.35, -0.675, -1.00]
ACROSS = [-3.5 + 0.25 * k for k in range(29)]
# How far toward the bridge the rows of TOP end. The tally board has a leg at -0.1 to 0: no joint runs there.
AWAY = [2.0, 1.75, 1.5, 1.25, 1.0, 0.75, 0.5, 0.27, 0.15, -0.25, -0.5, -0.75, -1.0, -1.25, -1.5, -1.75, -2.0]
# As one looks at it from the bridge, so its left is x +3.5. B and D carry the side beams.
FRONT = """
EEEEaaaaaabbbccccccdddddFFFF
GGBBBBBeeeeeffffgggggDDDDHHH
IIIIIhheeeeeiiiiikkkkDDDDHHH
IIIIIllllmmmiiiiinnnnnKKKKKK
JJJpppppqqqqqqrrrnnnnnttLLLL
MMMMMuuuqqqqqqwwwwwxxxxNNNNN
"""
# The two sides, from the gate to the bridge and from the bridge to the gate.
EAST = """
TTTSSRRRQQQPPPEE
aaaabbbcccccGGGG
ddddddeeeffffIII
ddddddggggghhIII
iiiijjjjjjJJJJJJ
kkkkkklllllllMMM
"""
WEST = """
FFFUUUUVVWWWXXYY
HHHHaaaabbbbbccc
HHHHddddddeeeeee
KKfffffggggghhhh
LLLLLiiiiijjjjjj
NNNkkkkklllllmmm
"""
# From above, the bridge at the top. The dots are the paving.
TOP = """
FFFF....................EEEE
FFFF....................EEEE
FFFF....................aaPP
UUff....................aaPP
UUff....................aaPP
UUgg....................QQQQ
UUgg....................QQQQ
VVVV....................QQQQ
VVVV....................bRRR
WWWh....................bRRR
WWWh....................bRRR
WWWh....................SSSS
XXXX....................SSSS
XXXX....................ddTT
YYii....................ddTT
YYii....................ddTT
"""
# Where one drawing goes on in another.
MEETS = {"top": {"up": "front", "left": "west", "right": "east"}, "front": {"left": "east", "right": "west", "up": "top"},
         "east": {"right": "front", "up": "top"}, "west": {"left": "front", "up": "top"}}
# Dressed by hand: metres out, degrees it looks right and up, strokes (toward which side, how wide, how steep).
DRESS = {"B": (0.060, (0.0, -2.0), [(270, .08, 46), (340, .11, 40)]), "D": (0.060, (0.0, -2.0), [(270, .07, 46), (205, .10, 42)])}
# Flakes that broke off a rim: side, where along it, how wide, how far in, how deep, lean. In TOP "up" is the bridge.
CHIPS = {
    "front e": [("up", .30, .34, .16, .050, 12)], "front i": [("down", .30, .40, .15, .050, 10)], "front q": [("up", .62, .44, .18, .055, -12)],
    "front n": [("up", .35, -.30, .12, .045, 8)], "front g": [("down", .55, .28, .10, .045, 8)], "front l": [("up", .60, .26, .10, .040, -8)],
    "front a": [("down", .30, .34, .12, .050, 10)], "front c": [("down", .62, -.30, .10, .045, 8)], "K": [("down", .40, .30, .11, .045, 10)],
    "E": [("down", .30, .30, .10, .045, 8)], "Q": [("right", .40, .30, .17, .060, 12)], "R": [("down", .45, -.30, .13, .050, -8)],
    "S": [("right", .55, -.26, .20, .060, 10)], "P": [("up", .60, .22, .09, .040, 6)], "F": [("left", .40, .34, .16, .060, -10)],
    "U": [("left", .30, .40, .13, .055, 10)], "V": [("up", .35, .32, .11, .045, 8)], "W": [("left", .60, -.34, .18, .060, -12)],
    "X": [("down", .40, .36, .14, .050, 10)],
}


def ripple(s, t):
    """No bed lies quite level, but the top does."""
    return 0.016 * (1.0 - t) * (0.9 * (s / 3.5) ** 2 - 0.5)


def lean_out(s, t):
    """The foot stands a hand forward of the head."""
    return 0.022 * (0.4 - t)


def trodden(chance, wide, high):
    """The top of a block: level to a few millimetres, its rims broken by what was set down on it."""
    some = chance.uniform
    rims = [0.0, 90.0, 180.0, 270.0]
    chance.shuffle(rims)
    made = [(rims[k] + some(-2.5, 2.5), some(0.016, 0.040), some(38.0, 54.0)) for k in range(3)]
    corners = [45.0, 135.0, 225.0, 315.0]
    chance.shuffle(corners)
    made += [(corners[0] + some(-14.0, 14.0), some(0.08, 0.15), some(34.0, 48.0)), (corners[1] + some(-14.0, 14.0), some(0.04, 0.08), some(40.0, 52.0))]
    return some(-0.007, 0.003), (some(-0.2, 0.2), some(-0.2, 0.2)), made


def stones(collection):
    """Every stone as an object in its place: {name: object}."""
    chance = lambda key: random.Random("%d %s" % (SEED, key))  # each stone its own, so that one can be changed alone
    edge = {(0, 4): (-2.52, None), (1, 4): (-2.52, None), (0, 24): (2.52, None), (1, 24): (2.52, None)}
    bearing = {(1, c): (None, 0.625) for c in (2, 3, 5, 6, 7, 21, 22, 23, 25)}
    front = masonry.Wall(FRONT, ACROSS, UP, ((0, 2, 0), (-1, 0, 0), (0, 1, 0)), chance("front"), ripple, lean_out, hold={**edge, **bearing})
    east = masonry.Wall(EAST, AWAY[::-1], UP, ((3.5, 0, 0), (0, 1, 0), (1, 0, 0)), chance("east"), hold={(r, 16): (None, front.t[r][0]) for r in range(7)})
    west = masonry.Wall(WEST, [-y for y in AWAY], UP, ((-3.5, 0, 0), (0, -1, 0), (-1, 0, 0)), chance("west"), hold={(r, 0): (None, front.t[r][28]) for r in range(7)})
    hold = {**{(r, 28): (None, east.s[0][16 - r]) for r in range(17)}, **{(r, 0): (None, -west.s[0][r]) for r in range(17)}}
    top = masonry.Wall(TOP, ACROSS, AWAY, ((0, 0, 1), (1, 0, 0), (0, 0, 1)), chance("top"), hold=hold, heave=0.05)
    walls, faces = {"top": top, "front": front, "east": east, "west": west}, {}
    for where, wall in walls.items():
        for key, place in wall.stones.items():
            faces.setdefault(key if key[0].isupper() else where + " " + key, {})[where] = place

    out = {}
    for name, seen in faces.items():
        luck, views = chance(name), []
        some = luck.uniform
        for where, place in seen.items():
            wall, bare = walls[where], walls[where].bare(*place)
            turns = [side for side in bare if MEETS[where].get(side) in seen]
            back = 2.0 * some(0.985, 1.01)
            ends = {"top": {"left": 2.535, "right": -2.535, "down": -back}, "front": {"up": 0.965}, "east": {"left": -back}, "west": {"right": back}}[where]
            ends = {side: ends.get(side, -1.0 + some(-0.03, 0.12)) for side in bare if side not in turns}
            dressed, most = DRESS.get(name), 0.030
            if where == "top":
                dressed, most = trodden(luck, *wall.middle(*place)[1:]), 0.004
            elif name in "BD":
                most = masonry.MOST
            elif where == "front" and place[0] == 0 and "top" not in seen:
                most = -0.028  # the paving's edge stands out over these
            views.append(masonry.View(wall, place, dressed, turns, ends, most))
        made = out[name] = shape.put(collection, masonry.block(views, luck), "stone", "stone_dark")
        home = views[0].wall
        for one in CHIPS.get(name, []):
            masonry.chip(made, home, name.split()[-1], *one)
        made.data.transform(home.frame)
    return out


def build(name):
    collection = kit.start(name, reference=False)
    parts = list(stones(collection).values())
    parts.append(shape.put(collection, masonry.core((-3.31, -1.94, -0.80), (3.31, 1.81, 0.80)), "core", "stone_dark"))
    parts.append(shape.put(collection, masonry.core((-2.47, -1.95, 0.70), (2.47, 1.84, 0.9995)), "bed", "stone_dark"))
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["town_pier"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
