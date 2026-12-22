"""The look round for the lantern: three ideas (lantern_a, _b, _c) and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/look_lantern.py -- lantern_a
    ... -- lantern_b      ... -- lantern_c      side by side; when all three are done:      ... -- board

All three show the flame from every side in a window 12 cm wide, and each darkens in another way. The eye looks down on
the lantern: through the window of a wide tank it would see the oil's top, orange at every level. So in A and B a dark
core fills the tank, and the oil stands only 1 cm deep in front of it.
A  "The house": roof and walls hang above the light and slide down over it (0.106 m down along z).
B  "The miner's lamp": round, three thin rods; an iron sleeve round the chimney slides down (0.104 m along z).
C  "Oil on top": the oil stands in a glass dome above the flame, a cup rises from the foot (0.106 m up along z).
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape
from mathutils import Matrix

IRON = "lantern_iron"
SHUT = {"lantern_a": -0.106, "lantern_b": -0.104, "lantern_c": 0.106}  # how far the shutter slides along z
ROOT2 = math.sqrt(2.0)


def add(collection, made, name="iron", material=IRON, move=None):
    return shape.put(collection, made, name, material, move)


def round_iron(collection, profile, sides=18, material=IRON, name="iron"):
    made = add(collection, shape.lathe(profile, sides), name, material)
    kit.crisp(made, 34.0)
    return made


def flame(collection, z, high=0.074, wide=0.0140):
    """A tall flame with a clear tip; the origin of its object is its foot."""
    made = add(collection, shape.lathe([(0.0, 0.0), (wide * 0.60, high * 0.09), (wide, high * 0.28), (wide * 0.82, high * 0.50), (wide * 0.38, high * 0.76), (0.0, high)], 10), "flame", "flame")
    made.location.z = z
    kit.crisp(made, 60.0)
    return made


def bail(collection, feet, wide, foot, thick=0.0042):
    """The hoop on top. Its highest point is the origin; its feet are at x +-feet, z foot."""
    half = [(-feet, 0, foot), (-wide * 0.92, 0, foot * 0.62), (-wide, 0, foot * 0.36), (-wide * 0.62, 0, -thick - 0.004), (0, 0, -thick)]
    path = shape.smooth(half + [(-x, y, z) for x, y, z in reversed(half[:-1])], 0.009)
    made = add(collection, shape.tube(path, thick, 7), "bail")
    kit.crisp(made, 50.0)
    return made


def burner(collection, floor, top):
    return round_iron(collection, [(0.017, floor - 0.001), (0.016, floor + 0.003), (0.0095, floor + 0.0045), (0.0085, top - 0.002), (0.0055, top + 0.0008)], 10, name="burner")


def slits(collection, places):
    """The glowing seams, one part. `places`: (size x, y, z, matrix)."""
    return kit.join([add(collection, shape.prism(shape.outline(x / 2, y / 2), -z / 2, z / 2), "slit", "seam_glow", move) for x, y, z, move in places], "seams")


def done(name, body, rest):
    whole = kit.join(body, name)
    for item in [whole, *rest]:
        kit.unwrap(item)
    return kit.finish(name)


def turned(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, "Z")


# ---------------------------------------------------------------------------------- A: the house


def house(name):
    chance, out = random.Random(8), shape.outline
    collection = kit.start(name, reference=False)
    body = [bail(collection, 0.0185, 0.037, -0.041)]
    body.append(add(collection, shape.band(out(0.0125, 0.0125), 0.0045, -0.196, -0.0305), "chimney"))
    body.append(add(collection, shape.prism(out(0.0655, 0.0655, 0.004), -0.2005, -0.1945), "ceiling"))
    for x in (-1, 1):
        for y in (-1, 1):
            body.append(add(collection, shape.hewn((-0.0045, -0.0045, -0.3045), (0.0045, 0.0045, -0.1985), chance, edge=(0.0008, 0.0018), lean=0.15), "post", move=shape.at(x * 0.0615, y * 0.0615)))
            body.append(add(collection, shape.hewn((-0.0075, -0.0075, -0.3515), (0.0075, 0.0075, -0.3065), chance, edge=(0.0015, 0.003), lean=0.8), "leg", move=shape.at(x * 0.0635, y * 0.0635)))
    body.append(add(collection, shape.hewn((-0.0765, -0.0765, -0.3105), (0.0765, 0.0765, -0.3020), chance, edge=(0.002, 0.004), lean=(0.4, 0.4, 0.1)), "floor"))
    body.append(add(collection, shape.hewn((-0.0835, -0.0835, -0.3600), (0.0835, 0.0835, -0.3485), chance, edge=(0.003, 0.006), lean=(0.8, 0.8, 0.1)), "foot"))
    body.append(burner(collection, -0.3025, -0.2950))
    body.append(add(collection, shape.prism(out(0.0450, 0.0450, 0.003), -0.3490, -0.3090), "core"))
    glass = kit.join([add(collection, shape.band(out(0.0560, 0.0560), 0.002, -0.3030, -0.1990), "pane", "glass"),
                      add(collection, shape.band(out(0.0560, 0.0560), 0.002, -0.3495, -0.3095), "tank", "glass")], "glass")
    oil = add(collection, shape.prism(out(0.0548, 0.0548), 0.0, 0.034), "oil", "oil")
    oil.location.z = -0.3482
    # the hood: a roof in three rows of beaten plates, walls with blind shutters, a hem to pull it by
    rows = [(0.0880, -0.0880), (0.0870, -0.0835), (0.0665, -0.0705), (0.0690, -0.0690), (0.0670, -0.0655), (0.0470, -0.0535), (0.0495, -0.0518), (0.0475, -0.0485), (0.0235, -0.0350), (0.0200, -0.0350)]
    hood = [add(collection, shape.lathe([(r * ROOT2, z) for r, z in rows], 4, start=0.5), "roof")]
    hood.append(add(collection, shape.band(out(0.0675, 0.0675, 0.002), 0.0032, -0.1955, -0.0865), "walls"))
    hood.append(add(collection, shape.band(out(0.0690, 0.0690, 0.003), 0.0045, -0.1960, -0.1868), "hem"))
    glow = []
    for turn in (0, 90, 180, 270):
        side = turned(turn)
        for x in (-1, 1):  # two leaves of a blind window, a little crooked
            tilt = chance.uniform(-1.2, 1.2)
            hood.append(add(collection, shape.hewn((-0.0120, -0.0030, -0.0320), (0.0120, 0.0020, 0.0320), chance, edge=(0.0008, 0.002), lean=(1.2, 0.2, 1.5)), "leaf", move=side @ shape.at(x * 0.0134, -0.0715, -0.1385, (0, tilt, 0))))
            for z in (-0.018, 0.018):
                hood.append(add(collection, shape.hewn((-0.0085, -0.0022, -0.0024), (0.0085, 0.0014, 0.0024), chance, edge=(0.0005, 0.001), lean=0.5), "hinge", move=side @ shape.at(x * 0.0178, -0.0746, -0.1385 + z, (0, tilt, 0))))
        middle = -0.1385 + SHUT[name]  # light round the closed leaves
        glow.append((0.0026, 0.0020, 0.0600, side @ shape.at(0, -0.0722, middle)))
        for x in (-1, 1):
            glow.append((0.0022, 0.0020, 0.0650, side @ shape.at(x * 0.0270, -0.0713, middle)))
        for z in (-1, 1):
            glow.append((0.0520, 0.0020, 0.0022, side @ shape.at(0, -0.0713, middle + z * 0.0340)))
        glow.append((0.1300, 0.0016, 0.0020, side @ shape.at(0, -0.0745, -0.3015)))
    for x in (-1, 1):
        hood.append(add(collection, shape.tube(shape.smooth([(x * 0.0715, -0.015, -0.1915), (x * 0.0835, -0.012, -0.1915), (x * 0.0860, 0.0, -0.1915), (x * 0.0835, 0.012, -0.1915), (x * 0.0715, 0.015, -0.1915)], 0.006), 0.0026, 6), "grip"))
    return done(name, body, [glass, oil, kit.join(hood, "shutter"), slits(collection, glow), flame(collection, -0.2950)])


# --------------------------------------------------------------------------- B: the miner's lamp


def miner(name):
    out = shape.outline
    collection = kit.start(name, reference=False)
    ring = add(collection, shape.tube(shape.smooth([(0.0235 * math.sin(a), 0, -0.0275 + 0.0235 * math.cos(a)) for a in [math.tau * k / 8 for k in range(8)]], 0.010, closed=True), 0.0040, 7, closed=True), "ring")
    kit.crisp(ring, 50.0)
    body = [ring, round_iron(collection, [(0.0085, -0.0740), (0.0085, -0.0600), (0.0060, -0.0580), (0.0060, -0.0530), (0.0080, -0.0515), (0.0080, -0.0460), (0.0040, -0.0440)], 10, name="swivel")]
    body.append(round_iron(collection, [(0.0500, -0.0835), (0.0525, -0.0820), (0.0500, -0.0795), (0.0330, -0.0705), (0.0120, -0.0650), (0.0070, -0.0650)], name="bonnet"))
    body.append(round_iron(collection, [(0.0340, -0.2060), (0.0340, -0.1500), (0.0365, -0.1485), (0.0365, -0.1455), (0.0340, -0.1440), (0.0340, -0.0815)], name="chimney"))
    body.append(round_iron(collection, [(0.0760, -0.0990), (0.0785, -0.0970), (0.0785, -0.0945), (0.0740, -0.0925), (0.0360, -0.0900), (0.0330, -0.0900)], name="top plate"))
    body.append(round_iron(collection, [(0.0615, -0.2095), (0.0630, -0.2085), (0.0630, -0.2050), (0.0400, -0.2036), (0.0330, -0.2036)], name="collar"))
    body.append(round_iron(collection, [(0.0760, -0.3130), (0.0790, -0.3110), (0.0790, -0.3075), (0.0765, -0.3050), (0.0200, -0.3050)], name="floor"))
    body.append(round_iron(collection, [(0.0860, -0.3600), (0.0875, -0.3580), (0.0860, -0.3545), (0.0740, -0.3485), (0.0300, -0.3485)], name="foot"))
    for angle in (90, 210, 330):  # none stands before the flame; the one behind it is the upright the flame leans from
        rod = round_iron(collection, [(0.0038, -0.3560), (0.0038, -0.3150), (0.0056, -0.3140), (0.0056, -0.3040), (0.0036, -0.3030), (0.0036, -0.1000), (0.0054, -0.0995), (0.0054, -0.0905), (0.0030, -0.0880)], 7, name="rod")
        rod.matrix_world = turned(angle) @ Matrix.Translation((0.0735, 0, 0))
        body.append(rod)
    body.append(burner(collection, -0.3055, -0.2985))
    body.append(round_iron(collection, [(0.0520, -0.3490), (0.0520, -0.3120)], name="core"))
    glass = kit.join([add(collection, shape.band(out(0.0585, 0.0585, sides=18), 0.002, -0.3058, -0.2078), "pane", "glass"),
                      add(collection, shape.band(out(0.0630, 0.0630, sides=18), 0.002, -0.3495, -0.3120), "tank", "glass")], "glass")
    kit.crisp(glass, 34.0)
    oil = add(collection, shape.lathe([(0.0618, 0.0), (0.0618, 0.032)], 18), "oil", "oil")
    kit.crisp(oil, 34.0)
    oil.location.z = -0.3482
    sleeve = [add(collection, shape.band(out(0.0642, 0.0642, sides=18), 0.0022, -0.2030, -0.1005), "sleeve"),
              add(collection, shape.band(out(0.0655, 0.0655, sides=18), 0.0032, -0.2035, -0.1965), "hem"),
              add(collection, shape.band(out(0.0655, 0.0655, sides=18), 0.0032, -0.1055, -0.0998), "hem"),
              add(collection, shape.band(out(0.0348, 0.0348, sides=18), 0.0300, -0.1035, -0.1010), "crown")]
    for angle in (150, 30):
        sleeve.append(add(collection, shape.tube(shape.smooth([(0.0670, -0.012, 0.0), (0.0770, -0.009, 0.0), (0.0790, 0.0, 0.0), (0.0770, 0.009, 0.0), (0.0670, 0.012, 0.0)], 0.006), 0.0024, 6), "grip", move=turned(angle) @ Matrix.Translation((0, 0, -0.2000))))
    glow = [(0.0024, 0.0020, 0.0230, turned(20 * k + 10) @ shape.at(0, -0.0668, -0.2560 + (0.017 if k % 2 else -0.017), (0, 24 if k % 2 else -24, 0))) for k in range(18)]
    shutter = kit.join(sleeve, "shutter")
    kit.crisp(shutter, 34.0)
    return done(name, body, [glass, oil, shutter, slits(collection, glow), flame(collection, -0.2985)])


# --------------------------------------------------------------------------------- C: oil on top


def dome(collection, name=None):
    out = shape.outline
    name = name or "lantern_c"
    collection = kit.start(name, reference=False)
    body = [bail(collection, 0.0560, 0.0590, -0.1130, 0.0040)]
    body.append(round_iron(collection, [(0.0140, -0.0420), (0.0150, -0.0400), (0.0150, -0.0350), (0.0090, -0.0320), (0.0090, -0.0270), (0.0110, -0.0250), (0.0060, -0.0225)], 10, name="stopper"))
    body.append(round_iron(collection, [(0.0590, -0.1260), (0.0660, -0.1235), (0.0680, -0.1140), (0.0665, -0.1100), (0.0600, -0.1115), (0.0300, -0.1125)], name="dish"))
    for angle in (45, 135, 225, 315):  # claws that hold the glass, and the posts of the window
        claw = shape.smooth([(0.0635, 0, -0.1130), (0.0640, 0, -0.1000), (0.0585, 0, -0.0830), (0.0515, 0, -0.0730)], 0.012)
        body.append(add(collection, shape.tube(claw, [0.0036 - 0.0016 * k / (len(claw) - 1) for k in range(len(claw))], 6), "claw", move=turned(angle)))
        rod = round_iron(collection, [(0.0032, -0.2400), (0.0032, -0.1150)], 6, name="post")
        rod.matrix_world = turned(angle) @ Matrix.Translation((0.0615, 0, 0))
        body.append(rod)
    body.append(round_iron(collection, [(0.0655, -0.3500), (0.0655, -0.2330), (0.0640, -0.2290), (0.0200, -0.2290)], name="core"))
    body.append(round_iron(collection, [(0.0860, -0.3600), (0.0880, -0.3575), (0.0865, -0.3520), (0.0780, -0.3460), (0.0300, -0.3455)], name="foot"))
    pipe = shape.smooth([(0, 0.0500, -0.1180), (0, 0.0535, -0.1330), (0, 0.0535, -0.2180), (0, 0.0440, -0.2285), (0, 0.0100, -0.2265)], 0.010)
    body.append(add(collection, shape.tube(pipe, 0.0034, 7), "feed pipe"))
    kit.crisp(body[-1], 50.0)
    body.append(burner(collection, -0.2295, -0.2220))
    dome_line = [(0.0570, 0.0), (0.0590, 0.0060), (0.0575, 0.0220), (0.0500, 0.0420), (0.0360, 0.0590), (0.0180, 0.0690), (0.0120, 0.0735)]
    glass = kit.join([round_iron(collection, [(r, z - 0.1120) for r, z in dome_line], material="glass", name="bulb"),
                      add(collection, shape.band(out(0.0555, 0.0555, sides=18), 0.002, -0.2298, -0.1250), "pane", "glass")], "glass")
    kit.crisp(glass, 34.0)
    oil = add(collection, shape.lathe([(r * 0.955, z * 0.90) for r, z in dome_line[:-1]], 18), "oil", "oil")
    kit.crisp(oil, 34.0)
    oil.location.z = -0.1098
    cup = [add(collection, shape.band(out(0.0670, 0.0670, sides=18), 0.0026, -0.3440, -0.2370), "cup"),
           add(collection, shape.band(out(0.0686, 0.0686, sides=18), 0.0046, -0.2440, -0.2365), "lip"),
           add(collection, shape.band(out(0.0686, 0.0686, sides=18), 0.0036, -0.2930, -0.2880), "band"),
           add(collection, shape.band(out(0.0686, 0.0686, sides=18), 0.0046, -0.3445, -0.3380), "band")]
    for x in (-1, 1):
        ear = shape.smooth([(x * 0.0705, -0.013, -0.2400), (x * 0.0830, -0.010, -0.2390), (x * 0.0862, 0.0, -0.2385), (x * 0.0830, 0.010, -0.2390), (x * 0.0705, 0.013, -0.2400)], 0.006)
        cup.append(add(collection, shape.tube(ear, 0.0028, 6), "ear"))
    lift = SHUT["lantern_c"]
    glow = [(0.0024, 0.0020, 0.0300, turned(30 * k + 15) @ shape.at(0, -0.0700, -0.2690 + lift)) for k in range(12)]
    glow += [(0.0024, 0.0020, 0.0220, turned(30 * k) @ shape.at(0, -0.0700, -0.3155 + lift)) for k in range(12)]
    shutter = kit.join(cup, "shutter")
    kit.crisp(shutter, 34.0)
    return done(name, body, [glass, oil, shutter, slits(collection, glow), flame(collection, -0.2220)])


BUILD = {"lantern_a": house, "lantern_b": miner, "lantern_c": lambda name: dome(None, name)}


def views(name):
    """In the hand; the flame leaning, a quarter of the oil left; shut; its form; on a pole 1.6 m away."""
    hand = {"where": "hand", "place": (0.585, 0.60, -0.03), "turn": (0, 0, -44), "size": (420, 440), "crop": (0.65, 0.348, 1.0, 1.0)}  # turned so that its front looks at the eye
    lean, low, shut = shape.at(turn=(0, -35, 0)), Matrix.Diagonal((1.0, 1.0, 0.25, 1.0)), shape.at(z=SHUT[name])
    kit.column(name, [kit.view(name, **hand),
                      kit.view(name, move={"flame": lean, "oil": low}, **hand),
                      kit.view(name, move={"shutter": shut}, hide=["flame"], lantern=False, **hand),
                      kit.view(name, "own", ((-0.55, -1.0, 0.30), (0, 0, -0.18)), (420, 400)),
                      kit.view(name, size=(420, 330), crop=(0.40, 0.335, 0.60, 0.6144))])


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = []
    for word in words:
        if word in BUILD:
            good.append(BUILD[word](word))
            views(word)
        elif word.startswith("views:"):  # the column again, without building
            views(word[6:])
        elif word == "board":
            kit.board(list(BUILD), "look_lantern.png")
    sys.exit(0 if all(good) else 1)
