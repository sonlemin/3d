"""The look round for the hammer: three ideas (hammer_a, _b, _c) and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_hammer.py -- hammer_a
    ... -- hammer_b      ... -- hammer_c      side by side; when all three are done:      ... -- board

One head for four jobs: strike a pin, cut a holding rope, lever a plank up, drive a wedge.
A  "Hammer and axe" (a lath hammer): a square face; behind it an axe blade that stands along the handle, with a keyhole for nails.
B  "Hammer and broad blade" (an adze): a heavy eight-sided face; behind it a broad blade set across, bent down like a beak.
C  "The wooden block" (a beetle): a bound block with an iron face; behind it an iron claw with two prongs.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape
from mathutils import Vector


def forge(sections, corner=0.25):
    """A forging along y: `sections` are (y, z of the middle, half width in x, half height in z[, degrees it leans]).
    Each section is a rectangle with cut corners; a lean turns it about x, for a blade that bends down."""
    rings = []
    for y, z, wide, high, *lean in sections:
        turn = math.radians(lean[0]) if lean else 0.0
        cut = corner * min(wide, high)
        ring = []
        for a, b in shape.outline(wide, high, cut):
            ring.append(Vector((a, y + b * math.sin(turn), z + b * math.cos(turn))))
        rings.append(ring)
    return shape.solid(rings)


def handle(collection, top, thick=(0.0155, 0.0112), swell=(0.0205, 0.0140), bow=0.005, sides=12):
    """The handle along z, oval (longer in the way of the blow), thicker at its end so that it cannot slip."""
    path = shape.smooth([(0, 0.002, -0.137), (0, 0.004, -0.105), (0, 0.0, -0.02), (0, -bow, 0.08), (0, -bow * 0.4, 0.16), (0, 0, top)], 0.022)
    sizes = []
    for point in path:
        low = max(0.0, 1.0 - (point.z + 0.137) / 0.075)       # the swell at the end
        tip = 0.72 if point is path[0] else 1.0
        sizes.append(tuple((a + (b - a) * math.sin(low * math.pi / 2) ** 2) * tip for a, b in zip(thick, swell)))
    made = shape.put(collection, shape.tube(path, sizes, sides), "handle", "wood_tool")
    kit.crisp(made, 45.0)
    return made


def iron(collection, made, material="iron", crease=28.0):
    item = shape.put(collection, made, "iron", material)
    kit.crisp(item, crease)
    return item


def lath_hammer(collection):
    head = iron(collection, forge([(-0.0985, 0.187, 0.0010, 0.050), (-0.082, 0.189, 0.0042, 0.047), (-0.043, 0.208, 0.0075, 0.026), (-0.024, 0.2155, 0.0165, 0.021), (0.022, 0.2155, 0.0175, 0.0215),
                                   (0.036, 0.217, 0.0115, 0.0135), (0.062, 0.217, 0.0125, 0.0145), (0.071, 0.217, 0.0195, 0.0205), (0.093, 0.217, 0.0195, 0.0205)]))
    eye = [(-0.0655 + 0.0080 * math.cos(a), 0.1850 + 0.0080 * math.sin(a)) for a in (math.radians(-63.3 + 306.6 * k / 8) for k in range(9))]
    kit.cut(head, shape.put(collection, shape.prism([(-0.0691, 0.12), (-0.0619, 0.12)] + eye, -0.03, 0.03, "x"), "notch", "iron"))   # a plain notch looked like a chip
    return [head,
            iron(collection, forge([(-0.0998, 0.187, 0.0007, 0.0495), (-0.083, 0.189, 0.0051, 0.0462)]), "iron_bright"),              # the edge
            iron(collection, forge([(0.088, 0.217, 0.0178, 0.0188), (0.0965, 0.217, 0.0178, 0.0188), (0.0998, 0.217, 0.0150, 0.0160)]), "iron_bright"),  # the face
            handle(collection, 0.246),
            iron(collection, forge([(-0.0085, 0.241, 0.0022, 0.0085), (0.0085, 0.241, 0.0016, 0.0085)]))]                               # the wedge in the handle's end


def adze_hammer(collection):
    head = iron(collection, forge([(-0.0965, 0.151, 0.0335, 0.0012, 78), (-0.0915, 0.170, 0.0320, 0.0036, 66), (-0.074, 0.196, 0.0270, 0.0066, 44), (-0.046, 0.2130, 0.0190, 0.0105, 18),
                                   (-0.022, 0.2165, 0.0180, 0.0205), (0.021, 0.2165, 0.0185, 0.0215), (0.033, 0.2165, 0.0150, 0.0160), (0.048, 0.2165, 0.0215, 0.0225), (0.092, 0.2165, 0.0225, 0.0235)], corner=0.55))
    parts = [head,
             iron(collection, forge([(-0.0972, 0.1480, 0.0330, 0.0007, 78), (-0.0930, 0.1660, 0.0318, 0.0040, 69)], corner=0.4), "iron_bright"),
             iron(collection, forge([(0.087, 0.2165, 0.0205, 0.0215), (0.0955, 0.2165, 0.0205, 0.0215), (0.0998, 0.2165, 0.0165, 0.0175)], corner=0.55), "iron_bright"),
             handle(collection, 0.247, bow=0.0)]
    for side in (-1.0, 1.0):  # two iron tongues hold the head on the handle
        parts.append(iron(collection, shape.prism([(-0.0085, 0.200), (0.0085, 0.200), (0.0070, 0.128), (0.0, 0.118), (-0.0070, 0.128)], *sorted((side * 0.0098, side * 0.0142)), axis="x")))
        for z in (0.140, 0.176):
            nail = shape.Face((side * 0.0142, 0.0, z), out=(side, 0, 0), along=(0, 0, 1))
            parts.append(iron(collection, nail.cone(0.0, 0.0, 0.0042, 0.0026, 0.003, -0.0022, sides=6)))
    grip = [(0.0186 if k % 2 else 0.0170, 0.0142 if k % 2 else 0.0126) for k in range(15)]  # a strap of leather wound round it
    wrap = shape.put(collection, shape.tube([(0, 0.0015 * math.cos(k * 0.2), -0.066 + 0.009 * k) for k in range(15)], grip, 12), "wrap", "leather")
    kit.crisp(wrap, 20.0)
    return parts + [wrap]


def beetle(collection):
    chance = random.Random(8)
    block = shape.put(collection, shape.hewn((-0.034, -0.052, 0.168), (0.034, 0.086, 0.250), chance, edge=(0.006, 0.012), lean=2.0, corners=0.2), "block", "wood_tool")
    parts = [block, handle(collection, 0.262, thick=(0.0170, 0.0125), swell=(0.0215, 0.0150), bow=0.003)]
    for low, high in ((-0.047, -0.029), (0.052, 0.074)):
        parts.append(iron(collection, _hoop(low, high)))
    parts.append(iron(collection, forge([(0.080, 0.209, 0.0290, 0.0340), (0.094, 0.209, 0.0290, 0.0340), (0.0998, 0.209, 0.0245, 0.0295)]), "iron_bright"))
    parts.append(iron(collection, forge([(-0.060, 0.212, 0.0240, 0.0240), (-0.050, 0.212, 0.0250, 0.0260), (-0.040, 0.212, 0.0230, 0.0240)])))   # the claw's root
    for side in (-1.0, 1.0):
        prong = [(-0.052, 0.213, 0.0105, 0.0150, 0), (-0.072, 0.2085, 0.0095, 0.0105, 22), (-0.088, 0.194, 0.0085, 0.0070, 48), (-0.0965, 0.172, 0.0070, 0.0040, 68), (-0.0985, 0.150, 0.0045, 0.0012, 80)]
        made = forge(prong)
        for v in made.verts:
            v.co.x += side * (0.0135 + 0.05 * max(0.0, -0.06 - v.co.y))
        parts.append(iron(collection, made, "iron"))
    return parts


def _hoop(low, high):
    """An iron band round the block, a little uneven."""
    made = shape.band(shape.outline(0.0330, 0.0405, 0.007), 0.0034, low, high, "y")
    for v in made.verts:
        v.co.z += 0.209
    return made


IDEAS = {"hammer_a": lath_hammer, "hammer_b": adze_hammer, "hammer_c": beetle}


def build(name):
    collection = kit.start(name)
    made = kit.join(IDEAS[name](collection), name)
    kit.unwrap(made, grain="z")
    return kit.finish(name)


def views(name):
    arms = {"where": "arms", "size": (420, 420)}
    kit.column(name, [
        kit.view(name, crop=(0.0, 0.30, 0.39375, 1.0), **arms),                                              # at rest
        kit.view(name, "own", ((0.44, 0.68, 0.46), (0.0, 0.0, 0.165)), (420, 400)),                          # the face
        kit.view(name, "own", ((0.50, -0.68, 0.38), (0.0, 0.0, 0.165)), (420, 400)),                         # the other end
        kit.view(name, "outline", ((1.08, 0.0, 0.08), (0.0, 0.0, 0.06)), (420, 400))])                       # its outline from the side


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_hammer.png")
        elif word.startswith("views:"):
            views(word[6:])
        else:
            build(word)
            views(word)
