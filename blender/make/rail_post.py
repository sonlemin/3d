"""rail_post_a and rail_post_b: the posts that carry the rail rope, one just inside each end of a section on both sides.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/rail_post.py -- rail_post_a rail_post_b

What it does in the game: it holds the rope at hip height, hooks and climbing bodies hang on it, and when the rope is
gone it still has to say "a rope was here". How it is held: below the deck its inner half sits in the outer face of the
side beam. The beam's own iron spike goes right through both and is hammered flat over a square washer on the outside;
a wooden peg beside it keeps the post from turning.

How it holds the rope: the rope lies in a saddle it has worn itself, deepest where it bends down over the two edges.
  a, the squared one: corners taken off between head and deck; behind the rope a wall goes on up, and an iron strap,
     nailed on toward the deck, goes over the rope into that wall. Without a rope it stands there as an empty eye.
  b, the crooked one, a timber that was something else before (an old housing, a branch): the half toward the abyss
     goes on up as an ear, so that a pull from outside presses the rope into the wood; a peg across keeps it down.

Local axes: -x looks at the deck, +x at the abyss, z 0 is 0.55 m above the deck. Both work turned half round as well:
the fastenings are on both sides. Cut like side_beam: few, deep, steep cuts out of one squared log. Below the deck the
two sides toward the neighbours stand back 9 mm, or they would lie in one plane with the beam's end and flicker.
"""
import math
import pathlib
import random
import sys

from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

HALF = 0.05                          # metres: half the post's thickness
FOOT, DECK, TOP = -0.93, -0.55, 0.55
ROPE, THICK = 0.45, 0.040            # the rope's middle, and half its thickness
SPIKE, PEG = -0.688, -0.838          # where side_beam's spike comes through, and the wooden peg below it
SIDES = {"deck": (-1, 0), "abyss": (1, 0), "low": (0, -1), "high": (0, 1)}  # "low", "high": toward smaller or larger y

VARIANTS = {
    # every cut by hand: places are heights in metres, then depths; leans in degrees
    "rail_post_a": {
        "seed": 3,
        "top": 0.550,
        "sides": {"deck": [(-.60, -.0005), (-.18, .004), (.12, .001), (.34, .005), (.50, .002)], "abyss": [(-.60, -.0005), (-.10, .005), (.30, .001), (.50, .004)],
                  "low": [(-.55, .001), (-.05, .005), (.33, .001), (.50, .003)], "high": [(-.55, .001), (.10, .001), (.28, .006), (.50, .002)]},
        # the corners taken off: which one, the lower stop, how deep there, half way and above, the upper stop
        "corners": {("deck", "low"): (-.455, .0165, .0215, .0170, .318), ("deck", "high"): (-.425, .0185, .0160, .0205, .345),
                    ("abyss", "low"): (-.440, .0160, .0185, .0150, .330), ("abyss", "high"): (-.470, .0150, .0180, .0190, .302)},
        # what the axe left: the side, where the score is, how far the chip ran, depth, lean, deeper across
        "scores": [("deck", .055, -.25, .016, 10, .06), ("low", -.250, .28, .016, -12, -.05), ("high", .150, -.30, .017, 9, .06), ("abyss", -.08, .30, .013, -7, 0)],
        "crack": ("deck", [(.50, .012, .0065, .034), (.40, .010, .0060, .032), (.27, .004, .0045, .022), (.13, .008, 0, 0)]),
        "foot": [((.05, 0, -.930), (-.45, .08, -1))],
        "washer": (17, .024), "peg": (.0150, .3),
    },
    "rail_post_b": {
        "seed": 8,
        "top": 0.550,
        "sides": {"deck": [(-.62, -.0005), (-.36, .013), (-.135, .002), (-.055, .001), (.10, .015), (.36, .004), (.46, .003)], "abyss": [(-.60, .001), (-.25, .001), (-.02, .010), (.22, .003), (.60, .001)],
                  "low": [(-.55, .001), (-.10, .006), (.20, .002), (.60, .004)], "high": [(-.50, -.0005), (-.30, .013), (.02, .016), (.20, .003), (.60, .001)]},
        "corners": {("deck", "high"): (-.500, .0110, .0210, .0150, .300), ("abyss", "low"): (-.380, .0060, .0120, .0070, .420),
                    ("deck", "low"): (-.300, .0050, .0080, .0050, .360)},
        "scores": [("low", .215, -.24, .016, 11, .07), ("abyss", .02, -.30, .013, 8, 0)],
        "crack": ("deck", [(-.47, -.014, 0, 0), (-.40, -.010, .0050, .024), (-.27, .002, .0060, .028), (-.17, .004, 0, 0)]),
        "foot": [((0, -.012, -.930), (0, -.62, -1)), ((0, -.012, -.930), (.15, .50, -1))],
        "washer": (-24, .023), "peg": (.0140, .9),
    },
}


def side(name):
    x, y = SIDES[name]
    return shape.Face((x * HALF, y * HALF, 0.0), out=(x, y, 0.0), along=(0.0, 0.0, 1.0))


def trough(stations):
    """What the rope has worn out of the head: sections (x, z) at places along y, from edge to edge."""
    return shape.solid([[Vector((x, y, z)) for x, z in line] for y, line in stations])


def stick(points, sides, turn, slant=0.0):
    """A peg cut with a knife or an axe: `points` (x, y, z, radius) from end to end, no two of its edges alike.
    `slant`: how much higher its last end is on one side, as a share of its radius."""
    chance, rings = random.Random(int(turn * 100)), []
    path = [Vector(p[:3]) for p in points]
    way = (path[-1] - path[0]).normalized()
    one = way.orthogonal().normalized()
    two = way.cross(one)
    corners = [(math.tau * (k + chance.uniform(-.09, .09)) / sides + turn, chance.uniform(.92, 1.06)) for k in range(sides)]
    for n, (place, (_x, _y, _z, radius)) in enumerate(zip(path, points)):
        tilt = slant if n == len(points) - 1 else 0.0
        rings.append([place + (one * math.cos(a) + two * math.sin(a) + way * (tilt * (math.cos(a) - 1.0))) * radius * r for a, r in corners])
    return shape.solid(rings)


def build(name):
    about = VARIANTS[name]
    chance = random.Random(about["seed"])
    collection = kit.start(name)
    post = shape.put(collection, shape.prism(shape.outline(HALF, HALF, .006), FOOT, about["top"]), name, "wood_beam")

    def cut(solid, what):
        kit.cut(post, shape.put(collection, solid, what, "wood_beam"))

    # hewn: the end cut to a drip, the long planes, the corners, then what the axe left
    for point, out in about["foot"]:
        face = shape.Face(point, out, (0, 1, 0) if abs(out[0]) > .3 else (1, 0, 0))
        cut(face.scoop([(-.12, 0), (.12, 0)], half=.12), "foot")
    for which, line in about["sides"].items():
        cut(side(which).scoop([(z, d - .0004) for z, d in line], half=.09), "side")
    for (one, two), (low, first, middle, last, high) in about["corners"].items():
        (x, _), (_, y) = SIDES[one], SIDES[two]
        edge = shape.Face((x * HALF, y * HALF, 0.0), out=(x, y, 0.0), along=(0.0, 0.0, 1.0))
        cut(edge.scoop([(low - .022, -.001), (low, first), ((low + high) / 2.0 + chance.uniform(-.08, .08), middle), (high, last), (high + .019, -.001)], half=.09), "corner")
    for which, at, run, deep, lean, cross in about["scores"]:
        line = [(at - math.copysign(deep * .7, run), -.001), (at, deep), (at + run, -.001)]
        cut(side(which).scoop(line if run > 0 else line[::-1], lean, cross, half=.09), "score")

    # the head
    low, sunk = ROPE - THICK, .007  # the rope lies a little sunk in on the crown; from there the wood falls away to both edges
    if name.endswith("a"):  # a cradle: the lip toward the deck worn low, a wall behind the rope
        def line(drop, wide):
            return [(-.08, .440 - drop * .7), (-.052, .435 - drop * .7), (-.037, .429 - drop * .7), (-.020 - wide, low - drop), (.018 + wide, low - drop), (.030 + wide, .433 - drop * .5), (.034 + wide, .472), (.040, .60), (-.08, .60)]
        cut(trough([(-.075, line(.040, .004)), (-.013, line(-sunk, 0)), (.015, line(-sunk, 0)), (.075, line(.036, .002))]), "saddle")
        tops = [((.05, 0, .537), (.55, .10, 1)), ((0, .050, .507), (.10, 1, 1.25)), ((0, -.050, .530), (.15, -1, 1.7))]
    else:  # a notch open to the deck; the ear leans in over the rope
        def line(drop, back):
            return [(-.08, .447 - drop * .6), (-.047, .443 - drop * .6), (-.035, .437 - drop * .6), (-.019, low - drop), (.017, low - drop + .002), (.027 + back, .437 - drop * .3), (.026 + back, .478), (.004, .565), (-.08, .565)]
        cut(trough([(-.075, line(.040, .006)), (-.011, line(-sunk, 0)), (.017, line(-sunk, 0)), (.075, line(.034, .006))]), "notch")
        tops = [((0, -.050, .484), (.10, -1, .82)), ((0, .050, .541), (.25, 1, 1.5)), ((.05, 0, .528), (.55, .10, 1))]
    for point, out in tops:  # what stands up above the rope sheds the rain
        face = shape.Face(point, out, (1, 0, 0) if abs(out[1]) > .5 else (0, 1, 0))
        cut(face.scoop([(-.12, 0), (.12, 0)], half=.12), "top")
    if name.endswith("b"):
        housing = [(-.268, -.001), (-.262, .023), (-.176, .025), (-.169, -.001)]  # what this timber once held
        cut(side("low").scoop(housing, -3, .06, half=.09), "housing")

    which, points = about["crack"]
    cut(side(which).split(points), "crack")

    # below the deck: let in between the beam and the neighbour, a flat seat for the washer
    shape.tidy(post)  # once in between, so that the cuts below meet clean faces
    for which in ("low", "high"):
        cut(side(which).scoop([(-.96, .009), (-.612, .009), (-.603, -.001)], chance.uniform(-4, 4), half=.09), "beside")
    for which in ("deck", "abyss"):
        cut(side(which).scoop([(SPIKE - .036, -.001), (SPIKE - .031, .009), (SPIKE + .031, .009), (SPIKE + .036, -.001)], chance.uniform(-3, 3), half=.09), "seat")
    shape.tidy(post)

    parts = [post]
    for which in ("deck", "abyss"):  # the washer, and the spike's end hammered over it
        face, (turn, half) = side(which), about["washer"]
        parts.append(shape.put(collection, face.cone(.002, SPIKE, half * 1.42, half * 1.30, .012, .003, 4, math.radians(turn)), "washer", "iron"))
        parts.append(shape.put(collection, face.cone(.003, SPIKE + .001, .0125, .0070, .006, -.0055, 5, math.radians(turn) + .5), "spike", "iron"))
    radius, turn = about["peg"]
    parts.append(shape.put(collection, stick([(-.0575, .003, PEG + .004, radius * .92), (.0570, -.002, PEG - .003, radius)], 6, turn), "peg", "wood_beam"))
    if name.endswith("a"):  # over the rope: a strap, bent round it, with a nail in each foot
        arch = [(.0535 * math.cos(math.radians(a)), ROPE + .0535 * math.sin(math.radians(a))) for a in (196, 168, 140, 112, 84, 56, 42)]
        parts.append(shape.put(collection, strap([(-.0462, .366), (-.0475, .405)] + arch + [(.0460, .4780)], .0240, .0040, .004), "strap", "iron"))
        parts.append(shape.put(collection, side("deck").cone(.004, .382, .0085, .0055, .002, -.0085, 5, .4), "nail", "iron"))
    else:  # across, from the deck's side into the ear, a little downhill toward the deck
        line = [(.0570, .009, .5150, .0125), (-.034, .006, .5080, .0165), (-.0540, .005, .5065, .0145)]
        parts.append(shape.put(collection, stick(line, 4, 1.05, .30), "rope peg", "wood_beam"))
        parts.append(shape.put(collection, knot(side("deck"), -.012, -.095), "knot", "wood_beam"))
    kit.join(parts, name)
    kit.unwrap(post, grain="z")
    return kit.finish(name)


def strap(line, wide, thick, skew):
    """A flat iron strap along `line`, points (x, z) of its inner side, `wide` along y. `skew`: how far askew it was nailed on."""
    path, rings = [Vector((x, 0.0, z)) for x, z in line], []
    for n, place in enumerate(path):
        way = (path[min(n + 1, len(path) - 1)] - path[max(n - 1, 0)]).normalized()
        out = Vector((-way.z, 0.0, way.x))
        y = skew * (2.0 * n / (len(path) - 1) - 1.0)
        rings.append([place + Vector((0.0, y + s * wide / 2.0, 0.0)) + out * (h * thick) for s, h in ((-1, 0), (-1, 1), (1, 1), (1, 0))])
    return shape.solid(rings)


def knot(face, across, along):
    """A branch chopped off with the axe: an uneven oval along the grain, high at one end."""
    ring = [(math.cos(a) * r, math.sin(a) * r * 1.6) for a, r in ((.2, .95), (1.0, 1.15), (1.9, .85), (2.9, 1.0), (3.9, 1.12), (4.7, .92), (5.5, 1.08))]
    rings = [[face.at(across + .021 * grow * c, along + .021 * grow * s, deep - rise * s) for c, s in ring] for grow, deep, rise in ((1.35, .010, 0.0), (1.0, -.0035, .0025))]
    return shape.solid(rings)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or list(VARIANTS)]
    sys.exit(0 if all(good) else 1)
