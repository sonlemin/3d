"""The look round for the Grappler's hook: three ideas (hook_a, _b, _c) and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_hook.py -- hook_a
    ... -- hook_b      ... -- hook_c      side by side; when all three are done:      ... -- board

The hook comes from below and outside (+x). The rail's rope (8 cm thick) runs along y under the origin; the line goes
down outside, and the point looks down into the bridge, where the warden strikes it.
A  "Three claws" (a grapnel): forged iron; one holds, two stand out over the rope.
B  "Bones": a rib over the rope, bound to a thigh bone, a third bone across so that it cannot slip.
C  "The bridge's own nail": a square spike as long as a forearm, bent by hand in three blows, the line behind its head.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import look_span
import shape
from mathutils import Matrix, Vector

OUT = 0.058  # how far outside the rope's middle the shank hangs


def add(collection, made, material="iron", name="piece", crease=35.0, move=None):
    item = shape.put(collection, made, name, material, move)
    kit.crisp(item, crease)
    return item


def taper(path, start, end, sides=8, power=1.0):
    """A rod along `path` that runs from the size `start` to `end` (a number, or a pair: sideways, upward)."""
    start, end = (v if isinstance(v, tuple) else (v, v) for v in (start, end))
    share = [(k / (len(path) - 1)) ** power for k in range(len(path))]
    return shape.tube(path, [tuple(a + (b - a) * s for a, b in zip(start, end)) for s in share], sides)


def line(collection, top, low=-0.355, radius=0.011):
    """The Grappler's line from `top` down to the end of the box; hook_line goes on from there."""
    path = shape.smooth([top, Vector((top[0] + 0.004, top[1], (top[2] + low) / 2)), (top[0], top[1], low)], 0.0095)
    return add(collection, shape.rope(path, radius), "rope", "line", 60.0)


def lashing(collection, half, turns, thick, move, step=0.014, sides=6):
    return add(collection, shape.tube(shape.wind(half[0], half[1], thick, turns, corner=min(half) * 0.6, step=step), thick, sides), "rope", "lashing", 60.0, move)


def grapnel(collection):
    parts = []
    claw = [(0.0, -0.085), (0.0, -0.045), (0.014, 0.000), (0.052, 0.017), (0.094, 0.002), (0.112, -0.042), (0.118, -0.085), (0.140, -0.118)]  # (from the shank, z)
    for turn in (180.0, 62.0, -62.0):
        way = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0.0))
        grow = 1.0 if turn == 180.0 else 0.82
        path = shape.smooth([Vector((OUT, 0, z)) + way * (r * grow) for r, z in claw], 0.017)
        parts.append(add(collection, taper(path, (0.0105, 0.0125), (0.0012, 0.0016), 6, 1.6), crease=28.0))
        tip = [path[k] for k in range(len(path) - 3, len(path))]
        parts.append(add(collection, taper([tip[0].lerp(tip[1], 0.5), tip[1], tip[2] + (tip[2] - tip[1]) * 0.12], (0.0066, 0.0080), 0.0008, 6), "iron_bright" if "iron_bright" in kit.spec("hook")["materials"] else "iron", crease=28.0))
    parts.append(add(collection, shape.lathe([(0.0150, -0.100), (0.0205, -0.094), (0.0205, -0.078), (0.0150, -0.070)], 8), move=shape.at(OUT)))      # the collar that holds the claws
    parts.append(add(collection, shape.lathe([(0.0085, -0.262), (0.0100, -0.200), (0.0115, -0.095)], 8), move=shape.at(OUT)))                        # the shank
    ring = [Vector((OUT + 0.0235 * math.cos(a), 0.0, -0.281 + 0.0235 * math.sin(a))) for a in (math.tau * k / 14 for k in range(14))]
    parts.append(add(collection, shape.tube(ring, 0.0062, 6, closed=True)))
    parts.append(line(collection, (OUT, 0.0, -0.300)))
    parts.append(lashing(collection, (0.0085, 0.0085), 3.2, 0.0065, shape.at(OUT, 0, -0.336)))
    loop = shape.smooth([(OUT, 0.014, -0.322), (OUT, 0.017, -0.305), (OUT, 0.0, -0.291), (OUT, -0.017, -0.305), (OUT, -0.014, -0.322)], 0.012)
    parts.append(add(collection, shape.tube(loop, 0.0078, 7), "rope", crease=60.0))
    return parts


def bone(length, thin, knob, sides=8):
    """A long bone along z, its middle at 0: a thin shaft, a pair of knobs at each end."""
    half = length / 2
    return shape.lathe([(0.0, -half), (knob * 0.75, -half + knob * 0.16), (knob, -half + knob * 0.75), (knob * 0.80, -half + knob * 1.5), (thin, -half + knob * 3.4),
                        (thin * 0.90, 0.0), (thin * 1.05, half - knob * 3.4), (knob * 0.72, half - knob * 1.5), (knob * 0.88, half - knob * 0.75), (knob * 0.62, half - knob * 0.12), (0.0, half)], sides, stretch=0.80)


def bones(collection):
    parts = [add(collection, bone(0.335, 0.0125, 0.0245), "dead_skin", "thigh", 50.0, shape.at(OUT + 0.012, 0, -0.142, turn=(0, 5, 0))),
             add(collection, bone(0.215, 0.0085, 0.0165), "dead_skin", "across", 50.0, shape.at(OUT + 0.034, 0, -0.062, turn=(84, 0, 6)))]
    rib = shape.smooth([(0.118, 0.004, -0.030), (0.086, 0.002, -0.004), (0.045, 0, 0.0125), (0.0, 0, 0.0145), (-0.046, 0, -0.004), (-0.080, 0, -0.050), (-0.093, 0, -0.112), (-0.086, 0, -0.175), (-0.066, 0, -0.222)], 0.024)
    parts.append(add(collection, taper(rib, (0.0165, 0.0095), (0.0015, 0.0012), 8, 1.9), "dead_skin", "rib", 50.0))
    parts.append(lashing(collection, (0.0245, 0.0215), 2.7, 0.0070, shape.at(OUT + 0.012, 0, -0.050, turn=(0, 38, 0)), 0.021, 5))
    parts.append(lashing(collection, (0.0252, 0.0221), 2.7, 0.0070, shape.at(OUT + 0.018, 0.0007, -0.0507, turn=(0, -41, 0)), 0.021, 5))
    parts.append(lashing(collection, (0.0150, 0.0125), 3.2, 0.0080, shape.at(OUT + 0.006, 0, -0.262), 0.019, 5))
    parts.append(line(collection, (OUT + 0.020, 0.0, -0.250)))
    return parts


def nail(collection):
    path = [Vector(p) for p in ((OUT + 0.002, 0.0, -0.318), (OUT + 0.004, 0.0, -0.20), (OUT + 0.001, 0.0, -0.045), (OUT - 0.018, 0.002, 0.006), (0.004, 0.0, 0.0185), (-0.040, -0.002, 0.004),
                                (-0.062, -0.002, -0.040), (-0.078, 0.0, -0.120), (-0.084, 0.0, -0.195))]
    size = [0.0185, 0.0180, 0.0172, 0.0168, 0.0160, 0.0150, 0.0138, 0.0092, 0.0008]
    spike = add(collection, shape.tube(path, size, 4), crease=20.0)
    head = add(collection, shape.lathe([(0.0200, -0.012), (0.0370, -0.008), (0.0400, 0.004), (0.0300, 0.014)], 4, start=0.5), crease=20.0, move=shape.at(OUT + 0.002, 0, -0.330, turn=(4, 3, 8)))
    for item, seed in ((head, 1),):  # beaten out of shape
        for k, v in enumerate(item.data.vertices):
            v.co.x += 0.0030 * math.sin(k * 2.4 + seed)
            v.co.y += 0.0030 * math.cos(k * 1.7 + seed)
    parts = [spike, head, lashing(collection, (0.0150, 0.0150), 3.4, 0.0085, shape.at(OUT + 0.003, 0, -0.298))]
    parts.append(line(collection, (OUT + 0.034, 0.010, -0.262)))
    return parts


IDEAS = {"hook_a": grapnel, "hook_b": bones, "hook_c": nail}


def build(name):
    collection = kit.start(name)
    made = kit.join(IDEAS[name](collection), name)
    kit.unwrap(made, grain="z")
    return kit.finish(name)


def on_the_rope(name):
    """On the finished rail rope, as the warden sees it from 2 m away."""
    game, stage = kit.spec(name)["game"], kit.Stage()
    look_span.Bridge(stage, {}, [])
    x, y, z, turn = game["places"][0]
    for item in kit._import(kit.OUT / (name + ".glb")):
        if item.parent is None:
            item.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ item.matrix_world
    stage.look((*game["eye"], kit.EYE_UP), game["at"])
    bpy.context.view_layer.update()
    stage.window = (0.36, 0.33, 0.60, 0.665)
    image, _p = kit._seen(stage, 1750, 985, lambda p: kit.game_light(p, stage.eye, (*game["eye"], 0.0)))
    return kit._smaller(image[:660, :840], 2)


def views(name):
    kit.column(name, [
        on_the_rope(name),
        kit.view(name, "own", ((-1.15, -0.62, 0.42), (0.01, 0.0, -0.14)), (420, 420)),                       # from inside the bridge
        kit.view(name, "own", ((0.95, -1.0, 0.18), (0.01, 0.0, -0.14)), (420, 420)),                         # from outside
        kit.view(name, "outline", ((0.0, -1.35, -0.10), (0.01, 0.0, -0.14)), (420, 420))])                   # its outline


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_hook.png")
        elif word.startswith("views:"):
            views(word[6:])
        else:
            build(word)
            views(word)
