"""yard_things and town_yard_d: the yard of town_yard.py, with real things of Poly Haven (CC0) where that one had made-up ones.

    python3 tools/base.py get wooden_barrels_01:2k wooden_bucket_02:1k wooden_crate_01:1k wooden_stool_01:1k wooden_ladder:1k picke_dirty_01:1k wooden_axe:1k
                              spinning_wheel_01:1k dead_tree_trunk:1k wooden_hammer_01:1k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/yard_real.py -- yard_things town_yard_d

Two models that belong together, because they get their surface in two ways: `yard_things` are the real ones, with textures of their own;
`town_yard_d` is what was good in town_yard.py (planks, beams, wood pile, rack, trough, cart), with the sheets that repeat.

What it does in the game: it is seen through the gate, by the gate's lamp, and says that people live here and work for the bridge.
Right behind the gate, where the light is best, lies on the left a trunk that the carpenter is hewing into a beam: a third of it is flat and pale already,
the axe sticks in the block beside it. On the right stand the barrels, a tub and two chests; a ladder leans on the rope maker's roof, under it
stand the spinning wheel for the yarn and a stool. Behind the finished beams lie the trunks that come next.

The places, the free path and the free view are those of town_yard.py: nothing within 1.9 m of the path's middle, nothing higher than 1.1 m within 2.7 m.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import boards
import kit
import landing_things
import numpy as np
import shape
import town_yard
from mathutils import Matrix, Vector
from real_things import Things, bounds, move, shut_barrel, under, weather
from town_yard import ground

COMMON = {"package": "7_around", "sizes": "a proposal of this pack: keep to it so that things fit, and say so if it hinders a good form",
          "origin": "deck level, on the bridge's middle line, at the landing's bridge end (y 0); its ground is z -0.2 at y -6 and -0.35 at y -13",
          "box": [[-6.6, -13.5, -0.6], [6.6, -5.3, 2.4]], "fit": "inside", "tolerance": 0.1, "groups": 0, "game": {"eye": [0, 4], "at": [0, -8, 0.6], "places": [[0, 0, 0, 0]]}}
SCANS = ["wooden_barrels_01_barrel01", "wooden_barrels_01_barrel02", "wooden_bucket_02", "wooden_crate_01", "wooden_stool_01", "wooden_ladder", "picke_dirty_01", "wooden_axe",
         "spinning_wheel_01", "dead_tree_trunk", "wooden_hammer_01"]
ENTRIES = {"yard_things": {**COMMON, "box": [[-6.6, -13.5, -0.6], [6.6, -5.1, 2.35]], "triangles": 27000, "closed": False, "materials": ["scan_" + s for s in SCANS] + ["scan_pier_rope", "scan_pier_rope__small", "wood_new", "wood_beam"]},
           "town_yard_d": {**COMMON, "triangles": 9000, "materials": ["wood_beam", "wood_deck", "wood_board", "wood_tool", "wood_new", "iron", "rope", "stone_landing"]}}
RACK = Matrix.Translation((-4.85, -7.65, ground(-7.65))) @ Matrix.Rotation(math.radians(-42.0), 4, "Z")          # as in town_yard.rack()
BLOCK = (2.62, -6.45)
DENSE = 0.20                                                     # with 1700 texels a metre (tools/dress.py): 340 on the real thing, an ink line every 21 mm; see make/landing_things.py


# ------------------------------------------------------------------------------------------------ the real ones
def barrels(things):
    for word, x, y, turn, scale in (("barrel01", -2.90, -5.98, 100, .93), ("barrel02", -3.62, -6.24, 10, .88)):
        one = things.real("wooden_barrels_01", 1900, parts=[word], scale=scale, hidden=shut_barrel)
        things.stand(one, x, y, ground(y) - .012, turn)
    tub = things.real("wooden_bucket_02", 1500, hidden=under, scale=.95)
    things.stand(tub, -2.27, -5.62, ground(-5.62) - .004, 40)


def chests(things):
    for x, y, z, turn in ((-4.02, -5.62, ground(-5.6), 17.0), (-3.99, -5.66, ground(-5.6) + .312, -9.0)):
        one = things.real("wooden_crate_01", 1150, scale=1.0, hidden=under)
        things.stand(one, x, y, z, turn)


def hewn(things):
    """A trunk on two blocks. From its thick end to the middle its top is hewn flat; the chips lie where they fell."""
    log = things.real("dead_tree_trunk", 2100, scale=1.16)
    low, high = bounds(log)
    flat, start = float(low[2] + (high[2] - low[2]) * .60), -.35
    solid = bmesh.new()
    solid.from_mesh(log.data)
    bmesh.ops.bisect_plane(solid, geom=solid.verts[:] + solid.edges[:] + solid.faces[:], dist=1e-5, plane_co=(start, 0, 0), plane_no=(1, 0, 0))
    part = [f for f in solid.faces if f.calc_center_median().x > start]
    bmesh.ops.bisect_plane(solid, geom=list({v for f in part for v in f.verts}) + list({e for f in part for e in f.edges}) + part, dist=1e-5, plane_co=(0, 0, flat), plane_no=(0, 0, 1))
    bmesh.ops.delete(solid, geom=[f for f in solid.faces if f.calc_center_median().x > start and f.calc_center_median().z > flat], context="FACES")
    rim = np.array([v.co for v in solid.verts if abs(v.co.z - flat) < 2e-3 and v.co.x >= start - 1e-4])
    step = np.array([v.co for v in solid.verts if abs(v.co.x - start) < 1e-4 and v.co.z > flat - 1e-3])
    solid.to_mesh(log.data)
    solid.free()
    kit.crisp(log, 38.0)
    edges, some = np.linspace(start, float(rim[:, 0].max()), 11), things.chance.uniform
    left, right = [], []
    for a, b in zip(edges, edges[1:]):
        near = rim[(rim[:, 0] >= a - .03) & (rim[:, 0] <= b + .03)]
        if len(near) > 1:
            left.append(((a + b) / 2 if left else a, float(near[:, 1].max()) - .004))
            right.append(((a + b) / 2 if right else a, float(near[:, 1].min()) + .004))
    left[-1], right[-1] = (float(edges[-1]) - .02, left[-1][1]), (float(edges[-1]) - .02, right[-1][1])
    face = [things.own(shape.prism(right + left[::-1], flat - .03, flat + .004), "wood_new", "x")]
    for k in range(3):                                           # the axe's last strokes: shallow cuts across the new face
        x = start + .30 + .42 * k + some(-.05, .05)
        face.append(things.own(shape.prism([(-.012, -.10), (.014, -.095), (.011, .10), (-.010, .095)], flat + .0035, flat + .006), "wood_beam", "y", Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(some(-.2, .2), 4, "Z")))
    ys, order = step[:, 1], np.argsort(step[:, 1])
    top = [(float(ys[i]), float(step[i, 2])) for i in order[:: max(1, len(order) // 7)]]
    wall = [(top[0][0], flat - .01)] + [p for p in top if p[1] > flat + .005] + [(top[-1][0], flat - .01)]
    if len(wall) > 3:
        face.append(things.own(shape.prism(wall, start - .012, start + .003, "x"), "wood_new", "z"))
    lift = ground(-5.72) + .150
    for item in [log] + face:
        move(item, Matrix.Translation((4.72, -5.76, lift)) @ Matrix.Rotation(math.radians(178.0), 4, "Z"))
    for x in (3.55, 5.70):                                       # what it lies on
        things.own(shape.hewn((-.115, -.29, -.06), (.115, .27, .185), things.chance, edge=(.01, .03), lean=3.0), "wood_beam", "y", Matrix.Translation((x, -5.72, ground(-5.72))) @ Matrix.Rotation(math.radians(some(-6, 6)), 4, "Z"))
    for k in range(46):
        x, y = 4.0 + some(-.95, 1.5), -5.76 + (1 if k % 4 else -1) * some(.20, .52)
        size = some(.025, .065)
        things.own(shape.prism([(-size, -size * .30), (size * .9, -size * .42), (size * .6, size * .40), (-size * .5, size * .36)], 0.0, some(.006, .014)), "wood_new", "x",
                   shape.at(x, max(y, -6.02), ground(y) + .006, (some(-13, 13), some(-13, 13), some(0, 360))))


def axe(things):
    """It sticks in the block; its handle points at the path."""
    one = things.real("wooden_axe", 900, foot=False)
    low, high = bounds(one)
    move(one, Matrix.Translation((-(low[0] + high[0]) / 2, 0, -high[2])))
    move(one, Matrix.Rotation(math.radians(112.0), 4, "X"))
    spots = np.array([v.co for v in one.data.vertices])
    edge = spots[spots[:, 2].argmin()]
    move(one, Matrix.Translation((BLOCK[0] + .02, BLOCK[1] - .01, ground(BLOCK[1]) + .468 - .042)) @ Matrix.Rotation(math.radians(-58.0), 4, "Z") @ Matrix.Rotation(math.radians(5.0), 4, "Y") @ Matrix.Translation(-Vector(edge)))


def trunks(things):
    """What becomes a beam next: three trunks behind the finished ones."""
    for x, y, z, turn, roll, scale in ((5.80, -9.55, .0, 91.5, 40, 1.22), (6.17, -9.35, .0, -88.0, 170, 1.12), (5.99, -9.60, .275, 89.0, 260, 1.05)):
        one = things.real("dead_tree_trunk", 1000, scale=scale)
        low, high = bounds(one)
        middle = Matrix.Translation((0, 0, -(low[2] + high[2]) / 2))
        move(one, Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "X") @ middle)
        things.on(one, ground(y) - .02 + z)
        move(one, Matrix.Translation((x, y, 0)))


def ladder(things):
    """Two lengths of a real one, lashed together, against the roof: its stones want looking after."""
    screws = lambda low, high, stuff: float((high - low).max()) < .20 and float((high - low)[2]) < .20
    parts = []
    for k in range(2):
        one = things.real("wooden_ladder", 480, parts=["steps"], drop=screws, foot=False)
        low, high = bounds(one)
        spots = np.array([v.co for v in one.data.vertices])
        foot, top = spots[spots[:, 2] < low[2] + .05].mean(0), spots[spots[:, 2] > high[2] - .05].mean(0)
        lean = math.atan2(float(top[0] - foot[0]), float(top[2] - foot[2]))
        move(one, Matrix.Rotation(-lean, 4, "Y") @ Matrix.Translation((-float(foot[0]), 0, -float(low[2]))))
        low, high = bounds(one)
        move(one, Matrix.Translation((0, 0, k * (float(high[2]) - .13) - float(low[2]) * (1 - k))) @ Matrix.Diagonal((1, .92 if k else 1, 1, 1)))
        parts.append(one)
    foot, head = Vector((-1.02, 1.30, .0)), Vector((-1.02, .60, 1.66))                                       # on the rack: x along it, y its front
    lean = math.atan2(foot.y - head.y, head.z)
    place = RACK @ Matrix.Translation(foot) @ Matrix.Rotation(lean, 4, "X") @ Matrix.Rotation(math.radians(90.0), 4, "Z")
    for one in parts:
        move(one, place)


def under_the_roof(things):
    wheel = things.real("spinning_wheel_01", 4200, scale=.98)
    things.stand(wheel, 0, 0, 0, 0)
    move(wheel, RACK @ Matrix.Translation((.72, .46, -.005)) @ Matrix.Rotation(math.radians(74.0), 4, "Z"))
    seat = things.real("wooden_stool_01", 900, scale=1.0)
    move(seat, RACK @ Matrix.Translation((.02, .62, -.005)) @ Matrix.Rotation(math.radians(20.0), 4, "Z"))
    mallet = things.real("wooden_hammer_01", 500)
    low, high = bounds(mallet)
    print("mallet: %s" % (high - low).round(3))
    move(mallet, Matrix.Rotation(math.radians(90.0), 4, "X"))
    things.on(mallet, 0.0)
    move(mallet, RACK @ Matrix.Translation((-.30, -.02, .4705)) @ Matrix.Rotation(math.radians(64.0), 4, "Z"))


def pick(things):
    one = things.real("picke_dirty_01", 650)
    low, high = bounds(one)
    move(one, Matrix.Translation((0, 0, -low[2])))
    things.stand(one, 3.98, -6.05, ground(-6.0), turn=96, lean=(17.0, -84.0))


def ropes(things):
    """Three coils of the pier's rope on the pegs of the rack, one on the ground; they hang there as town_yard.coil() winds them, but round and in the real rope's photograph."""
    some = things.chance.uniform
    for number, (x, z, wide, tall, turns, thick, tail) in enumerate(((-.92, 1.555, .40, .64, 3.6, .052, .34), (-.38, 1.555, .34, .50, 2.6, .044, .24), (.78, 1.555, .42, .70, 3.6, .052, .28))):
        path, count, off = [], 14, 1.3 + 2.1 * number
        for k in range(int(turns * count) + 1):
            a, turn = math.tau * k / count, k / count
            grow = 1.0 + .07 * math.sin(turn * 2.4 + off) + .02 * math.sin(a * 2 + off)
            half = tall * grow / 2.0
            path.append(Vector((x + wide / 2.0 * grow * math.sin(a), -.30 + thick * .98 * turn + .010 * math.sin(3 * a), z - half + half * math.cos(a))))
        end = path[-1]
        on = path[-1] - path[-2]                                 # its end swings on out of the turn and then hangs
        path += [end + on * .7 + Vector((0, .02, -.03)), end + on * 1.0 + Vector((0, .03, -.03 - tail * .45)), end + on * .9 + Vector((0, .032, -.03 - tail))]
        tie = [Vector((x + .060 * math.cos(math.tau * k / 8.0), -.25 + (.020 + thick * turns * .62) * math.sin(math.tau * k / 8.0), z - .10 + .034 * (k / 8.0))) for k in range(23)]
        for item in (boards.rope(things.home, "coil", path, thick, 8, number=number), boards.rope(things.home, "tie", tie, thick * .55, 6, number=3)):
            hang(things, item)
    big = []                                                     # and the big one that lies beside the rack, laid down turn upon turn
    for k in range(3 * 20 + 6):
        a, turn = math.tau * k / 20, k / 20
        wide = .30 + .020 * math.sin(a * 2 + turn * 1.7) + .012 * math.sin(turn * 5.0)
        big.append(Vector((1.62 + wide * math.cos(a), .52 + wide * math.sin(a), .030 + .052 * turn)))
    hang(things, boards.rope(things.home, "big", big, .056, 8, number=2))


def hang(things, item):
    landing_things.cut(item, 1.6)
    move(item, RACK)
    things.parts.append(item)


# ------------------------------------------------------------------------------------------------ what was good already
def block(yard):
    """The chopping block without the log and the wedge; round it what was split today."""
    yard.put_on(*BLOCK)
    yard.round([(.285, -.05), (.262, .03), (.232, .13), (.226, .33), (.238, .43), (.205, .452)], 10, "wood_board", rough=.012)
    yard.round([(.212, .43), (.206, .462), (.12, .468)], 10, "wood_new", rough=.004, grain="x")
    for x, y, turn, tip in ((-.54, .30, 20, 0), (-.46, -.42, 100, 1), (.14, .46, 75, 2), (-.18, -.62, 160, 1), (-.62, -.05, -15, 0)):
        town_yard.billet(yard, x, y, turn, tip)


def old_part(name):
    kit.SPEC["assets"].setdefault(name, ENTRIES[name])
    yard = town_yard.Yard(name)
    town_yard.coil = lambda *_a, **_k: None                      # its ropes are real ones now: ropes(), in yard_things
    thin = yard.line
    yard.line = lambda path, radius, *rest: thin(path, radius, *rest) if radius < .02 else None
    for part in (town_yard.planks, town_yard.beams, block, town_yard.woodpile, town_yard.rack, town_yard.trough, town_yard.cart):
        part(yard)
    kit.join(yard.parts, name)
    return kit.export(name) and kit.check(name)


def real_part(name):
    kit.SPEC["assets"].setdefault(name, ENTRIES[name])
    weather()
    for word in SCANS:
        base.known(word)
    things = Things(kit.start(name, reference=False), 8, dense=DENSE)
    for part in (barrels, chests, hewn, axe, trunks, ladder, under_the_roof, pick, ropes):
        before = len(things.parts)
        part(things)
        print("part: %s, %d triangles" % (part.__name__, sum(len(p.vertices) - 2 for i in things.parts[before:] for p in i.data.polygons)))
    for item in things.parts:                                    # our own pieces: a little coarser too, nobody comes nearer than 2 m
        if not item.data.materials[0].name.startswith("scan_"):
            for corner in item.data.uv_layers[0].data:
                corner.uv = corner.uv * .32
        elif item.data.materials[0].name.startswith("scan_pier_rope"):
            for corner in item.data.uv_layers[0].data:
                corner.uv = corner.uv * .32
            for stuff in item.data.materials:
                if stuff.name not in things.metres:
                    stuff["metres"] = things.metres[stuff.name] = float(stuff["metres"]) * .32
    things.done(name)
    return kit.export(name) and kit.check(name)


if __name__ == "__main__":
    words = [w for w in sys.argv[sys.argv.index("--") + 1:] if not w.startswith("-")]
    good = [real_part(w) if w == "yard_things" else old_part(w) for w in words]
    sys.exit(0 if all(good) else 1)
