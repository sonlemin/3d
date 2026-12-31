"""landing_things: what the warden and the carpenter left standing at the bridge's end. Real things of Poly Haven (CC0).

    python3 tools/base.py get wooden_barrels_01:2k wooden_bucket_01:1k wooden_crate_01:1k wooden_stool_01:1k rusted_spade_01:1k crowbar_01:1k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/landing_things.py -- landing_things

What it does in the game: nothing, and that is the point: the landing is where somebody works. By the end of the rail on the
board's side stand the water barrel with a spade leaning on it and a bucket. By the gate stands the chest with the wooden pegs and
the nails, open. Across from it a stool, where one sits until dusk. On the bare stone beside the practice pin lie the cut-off ends
of three planks, a coil of line on them and the iron bar that lifts planks.

Free stay: the middle 3 m, the ground before the board (the ally chalks there), before the pin, the flask and the bell. Nothing
stands higher than 0.97 m: the slate begins there. No part of it is a supply: the game knows nothing to be picked up here.

Local axes: those of the landing: x the warden's right, y toward the bridge (its edge at y 2), z 0 the paving's top.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import boards
import kit
import shape
from mathutils import Matrix, Vector
from real_things import Things, bounds, move, shut_barrel, small, strip, under, weather

ENTRY = {"package": "2_landing", "sizes": "a proposal of this pack: keep to it so that things fit, and say so if it hinders a good form",
         "origin": "the middle of the landing, at deck level", "box": [[-3.5, -2, -0.02], [3.5, 2, 1.0]], "fit": "inside", "tolerance": 0.02,
         "triangles": 17500, "groups": 0, "closed": False,
         "materials": ["scan_wooden_barrels_01_barrel01", "scan_wooden_bucket_01", "scan_wooden_crate_01", "scan_wooden_stool_01", "scan_rusted_spade_01",
                       "scan_crowbar_01", "wood_deck", "wood_new", "iron", "scan_pier_rope", "scan_pier_rope__small"],
         "game": {"eye": [0, 3], "at": [0, -2.4, 0.5], "places": [[0, -2, 0, 0]]}}
UP = Vector((0, 0, 1))
DENSE = 0.30                                                     # with 2000 texels a metre (tools/dress.py): 600 on the real thing, an ink line every 14 mm and eight texels from one to the next.
                                                                 # Before it was 4 texels from line to line: the lines broke into blocks, and so did the picture


def offcut(things, x, y, z, long, turn, kind="wood_deck"):
    """The end of one of the bridge's planks: 0.5 m wide, 8 cm thick, sawn at one end, broken or adzed at the other."""
    some = things.chance.uniform
    line = [(-.246, .012), (-.236, .0), (.238, .0), (.247, .010), (.246, .070), (.236, .080), (-.236, .080), (-.247, .072)]
    rings = []
    for share, rough in ((0.0, .002), (.30, .002), (.72, .003), (1.0, .010)):
        rings.append([Vector((long * (share - .5) + some(-rough, rough) * 2.0, a + some(-.002, .002), b + some(-.0015, .0015))) for a, b in line])
    item = things.own(shape.solid(rings), kind, "x", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
    strip(item, lambda m, n: n[:, 2] < -.9)
    for k, side in ((0, -.13), (1, .14)):                        # the old nails, still in it
        things.own(shape.prism(shape.outline(.011, .010, .003), .076, .087), "iron", "x", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ shape.at(-long * .28 + some(-.01, .01), side, 0, (some(-4, 4), some(-4, 4), some(0, 90))))
    return item


def peg(things, place, long=.13, thick=.012):
    """A wooden peg, eight-sided, thinner at its foot."""
    things.own(shape.lathe([(thick * .62, 0.0), (thick * .95, long * .25), (thick, long * .92), (thick * .8, long)], 6), "wood_new", "z", place @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -long / 2)), 45.0)


def nail(things, place, long=.10):
    """A hand-made nail: square, a pointed foot, a broad head."""
    things.own(shape.solid([[Vector((x * w, y * w, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w in ((0.0, .0008), (long * .92, .0042), (long * .921, .0100), (long, .0075))]), "iron", "z",
               place @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -long / 2)))


def barrel(things):
    """The water barrel: its middle lies at (2.04, -0.56) on the bridge."""
    x, y, tub = 2.04, 1.44, things.real("wooden_barrels_01", 2300, parts=["barrel01"], scale=.90, hidden=shut_barrel)
    things.stand(tub, x, y, 0.0, turn=35)
    way = math.radians(-52.0)                                    # the spade leans on its rim from there
    spade = things.real("rusted_spade_01", 1100, scale=.88)
    things.stand(spade, x + math.cos(way) * .605, y + math.sin(way) * .605, 0.0, turn=-52 - 90, lean=(17.0, 180 - 52))
    things.on(spade, 0.0)


def bucket(things):
    """Its bail has fallen to the side and lies on the rim."""
    x, y = 1.665, 1.05                                           # close to the barrel: before the slate the ally chalks
    tub = things.real("wooden_bucket_01", 1250, scale=.92, drop=lambda low, high, stuff: high[2] > .42, hidden=under)
    bail = things.real("wooden_bucket_01", 260, parts=["handle"], scale=.92, foot=False)
    low, high = bounds(bail)
    pivot = Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2] + .012))
    along = Vector((1, 0, 0)) if high[0] - low[0] > high[1] - low[1] else Vector((0, 1, 0))
    move(bail, Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(81.0), 4, along) @ Matrix.Translation(-pivot))
    for item in (tub, bail):
        things.stand(item, x, y, 0.0, turn=70)


def chest(things):
    """Pegs and nails. Its lid is off and leans on the side of the gate."""
    x, y, turn = 1.98, -1.00, -14.0
    there = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    box = things.real("wooden_crate_01", 2300, parts=["wooden_crate_01"], drop=lambda low, high, stuff: low[2] > .235 and (high - low).max() > .5 or (low[2] > .23 and high[2] > .30 and (high - low).max() < .12), scale=.86, hidden=lambda m, n: under(m, n) | ((m[:, 2] < .10) & (n[:, 2] > .8)))
    low, high = bounds(box)
    print("chest: %s to %s" % (low.round(3), high.round(3)))
    things.stand(box, x, y, 0.0, turn=turn)
    lid = things.real("wooden_crate_01", 260, parts=["lid"], drop=small(.05), scale=.86)
    low, high = bounds(lid)
    wide = float(high[1] - low[1])
    move(lid, Matrix.Translation((0, wide / 2, 0)))
    move(lid, there @ Matrix.Translation((.05, -.262, 0.0)) @ Matrix.Rotation(math.radians(-4.0), 4, "Y") @ Matrix.Rotation(math.radians(76.0), 4, "X"))
    things.on(lid, 0.0)
    bed = things.own(shape.prism([(-.285, -.137), (.285, -.137), (.285, .137), (-.285, .137)], .012, .130), "wood_new", "x", there)     # what lies deeper is only a floor
    strip(bed, lambda m, n: n[:, 2] < .9)
    some = things.chance.uniform
    for k in range(24):
        spot = there @ Matrix.Translation((some(-.215, .02), some(-.085, .085), .135 + some(0.0, .030))) @ shape.at(turn=(some(0, 60), some(-13, 13), some(-38, 38)))
        peg(things, spot, some(.11, .15), some(.010, .013))
    for k in range(22):
        spot = there @ Matrix.Translation((some(.09, .225), some(-.09, .09), .134 + some(0.0, .022))) @ shape.at(turn=(some(0, 90), some(-12, 12), some(0, 180)))
        nail(things, spot, some(.085, .115))
    for x_, y_, turn_ in ((-.52, -.05, 30), (-.47, -.20, -65), (.10, -.33, 12)):          # two pegs and a nail beside it
        (peg if turn_ != 12 else nail)(things, there @ Matrix.Translation((x_, y_, .012)) @ Matrix.Rotation(math.radians(turn_), 4, "Z"))


def stool(things):
    seat = things.real("wooden_stool_01", 1700, scale=.95)
    things.stand(seat, -1.96, -.94, 0.0, turn=22)


def cut(item, long=1.3):
    """A long rope's strip of photograph in lengths, or its picture grows sixteen thousand texels wide. Each length wears the same place of the photograph, once round further."""
    layer, metres = item.data.uv_layers[0].data, float(item.data.materials[0]["metres"])
    for face in item.data.polygons:
        piece = int(min(layer[k].uv[0] for k in face.loop_indices) / long + 1e-4)
        for k in face.loop_indices:
            layer[k].uv[0] += piece * metres
    return item


def line(things):
    """A coil of the bridge's own rope, thrown down by hand: no two turns lie alike. Its end hangs over the stack's edge on to the paving, whipped with thread, its three strands loose."""
    x, y, z, half, many, some, path = -3.10, 1.70, .245, .0150, 26, things.chance.uniform, []
    for turn in range(9):
        row, k = divmod(turn, 3)
        inward, last = k if row % 2 == 0 else 2 - k, k == 2
        off, bent, up = some(0, math.tau), some(0, math.tau), some(0, math.tau)
        r = .185 - half * (.9 + 1.80 * inward)
        for j in range(many):
            a, share = math.tau * j / many, j / many
            calm = math.sin(math.pi * share) ** .5                # where one turn goes over into the next they agree
            n = r - (0.0 if last else half * 1.80 * share * (1 if row % 2 == 0 else -1)) + calm * (.0065 * math.sin(a + off) + .0035 * math.sin(2 * a + bent))
            high = z + half * (1.0 + 1.66 * row) + calm * .0030 * math.sin(2 * a + up) + (half * 1.66 * max(0.0, share - .7) / .3 if last and row < 2 else 0.0)
            path.append((x + n * math.cos(a), y + n * math.sin(a) * .96, max(high, z + half)))
    tail = [path[-2], path[-1], (-2.925, 1.655, .296), (-2.865, 1.590, .270), (-2.780, 1.568, .2605), (-2.690, 1.590, .2600), (-2.622, 1.612, .2590), (-2.572, 1.622, .236), (-2.550, 1.622, .178), (-2.546, 1.612, .110),
            (-2.528, 1.596, .050), (-2.478, 1.572, .0200), (-2.400, 1.548, .0155), (-2.310, 1.560, .0155), (-2.235, 1.610, .0155), (-2.190, 1.690, .0155), (-2.180, 1.775, .0155)]
    tail = shape.smooth(tail, .022)
    things.parts.append(cut(boards.rope(things.home, "line", [Vector(q) for q in path[:-2]] + tail, 2 * half, 7)))
    end, way = tail[-1], (tail[-1] - tail[-3]).normalized()
    side = way.cross(UP).normalized()
    things.parts.append(boards.rope(things.home, "whipping", [end - way * .030, end - way * .020, end - way * .010, end + way * .004], 2 * half + .0045, 8, number=2))
    for k, (out, up) in enumerate(((-.016, .0), (.004, .010), (.019, -.004))):                # the strands beyond it
        things.parts.append(boards.rope(things.home, "strand", [end - way * (.008 + .004 * k), end + way * .012 + side * out * .35 + UP * up * .4, end + way * .034 + side * out + UP * (up * .5 - .005),
                                                               end + way * (.052 + .006 * k) + side * out * 1.7 - UP * .0085], .0105, 5, start=.1 * k, number=k + 1))


def ends(things):
    """On the bare stone outside the paving: cut-off plank ends, the line on them, the bar."""
    offcut(things, -2.99, 1.66, .0, .93, 1.5)
    offcut(things, -3.03, 1.665, .082, .84, -3.0)
    offcut(things, -2.96, 1.68, .164, .78, 5.0, "wood_new")
    line(things)
    bar = things.real("crowbar_01", 420)
    low, high = bounds(bar)
    move(bar, Matrix.Translation((0, 0, -(low[2] + high[2]) / 2)))
    move(bar, Matrix.Translation((-2.86, 1.80, .245)) @ Matrix.Rotation(math.radians(9.0), 4, "Z") @ Matrix.Rotation(math.radians(90.0), 4, "Y") @ Matrix.Rotation(math.radians(90.0), 4, "Z"))
    things.on(bar, .2445)


def chips(things):
    """What the adze and the saw left, swept to the sides by feet."""
    some = things.chance.uniform
    for k in range(34):
        side = -1 if k % 3 else 1
        x, y = (some(-2.46, -1.95), some(1.15, 1.92)) if side < 0 else (some(1.55, 2.4), some(-.55, .62))
        size = some(.016, .042)
        things.own(shape.prism([(-size, -size * .35), (size * .9, -size * .5), (size * .5, size * .5)], 0.0, some(.004, .009)), "wood_new", "x",
                   shape.at(x, y, .0015, (some(-7, 7), some(-7, 7), some(0, 360))))


def build(name="landing_things"):
    kit.SPEC["assets"].setdefault(name, ENTRY)
    weather()
    for word in ENTRY["materials"]:
        if word.startswith("scan_"):
            base.known(word[5:])
    things = Things(kit.start(name, reference=False), 21, dense=DENSE)
    for part in (barrel, bucket, chest, stool, ends, chips):
        before = len(things.parts)
        part(things)
        print("part: %s, %d triangles" % (part.__name__, sum(len(p.vertices) - 2 for i in things.parts[before:] for p in i.data.polygons)))
    for item in things.parts:                                    # our own pieces and the ropes: drawn with the same pen as the real ones
        for stuff in item.data.materials:
            if stuff.name.startswith("scan_") and stuff.name not in things.metres:
                stuff["metres"] = things.metres[stuff.name] = float(stuff["metres"]) * (0.45 if stuff.name.startswith("scan_pier_rope") else DENSE)
        name_ = item.data.materials[0].name
        if name_.startswith("scan_pier_rope") or not name_.startswith("scan_"):
            for corner in item.data.uv_layers[0].data:
                corner.uv = corner.uv * 0.45
    things.done(name)
    return kit.export(name) and kit.check(name)


if __name__ == "__main__":
    sys.exit(0 if build() else 1)
