"""town: home. Twelve warm windows, and round them the shape of a whole small town.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/town.py -- town

What it does in the game: its windows are the score. Twelve are lit at dusk, and the game darkens them one after the other,
in the order of their numbers. So each can be seen whole from the bridge (look_home.py -- seen), and they are counted at a
glance: four houses, three windows in each, one in the gable above two. 01 to 03 are the high house on the left, seen from
the bridge, 04 to 06 the high one on the right, 07 to 09 and 10 to 12 the two near ones between them, which the gate frames.

At night a house is what its windows light. A small warm lamp has to stand before each of them (BEFORE, and `lamps` in
look_home.py); what lies within its reach is built, the rest is only an outline. The four houses are built after four real ones,
in houses.py, where their drawings and photographs are named: shingles, black logs, dry stone, logs under lime.

Round them stand twelve houses where nobody is awake (DARK). They are outlines before the sky, so their outlines are taken from
real ones too, and stand as in a real village on a slope: nearly all gables look down the valley, the roofs lie over each other
like steps, a barn or a storehouse stands between the houses. After E. Gladbach, Der schweizer Holzstyl,
https://archive.org/details/gri_33125016374106 (first series: plates of Steinen, Flueelen, Meiringen, Haldenstein) and
.../gri_33125016374163 (second series: Heremence, a storehouse on stilts, Waltenschwil), and after R. Zinggeler's photographs
https://commons.wikimedia.org/wiki/File:CH-NB_Archive_Rudolf_Zinggeler_EAD-ZING-5731.tif and ...-15716.tif.
No light but the windows is part of the model, and nothing on it can be read: no sign, no clock, no tower.

Local axes: y looks at the bridge, z 0 is the floor of the near houses, x > 0 is on the left when one looks from the bridge.
"""
import heapq
import math
import pathlib
import sys

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape
from houses import OUT, UP, Town, axes, chimney, dry_stone, lying_logs, mix, settled, shingled, skirted

MOST = 21600                 # triangles; what the houses leave over goes to finer()
BEFORE, REACH = 0.6, 4.5     # the small warm lamp that has to stand before each lit window: how far before it, how far it reaches
SHADE = 0.35                 # so far off, in metres, things shade each other in the finish


def terrace(town):
    """What the near houses stand on: a dry wall with flat stones on it, steps up from the path, a bench, a barrel under the
    gutter between the two roofs, and beside the log house a shed."""
    some = town.chance.uniform
    town.stand()
    for x0, x1, count in ((-6.3, -1.04, 5), (1.05, 5.6, 4)):
        top = [(mix(x0, x1, k / 4.0), -.075 + some(-.02, .02)) for k in range(5)]
        town.add(shape.prism([(x0, -1.3), (x1, -1.3)] + top[::-1], -.4, 1.24, "y"), "town_stone", "x")
        cuts = [x0 - .04] + sorted(mix(x0, x1, (k + some(-.2, .2)) / count) for k in range(1, count)) + [x1 + .04]
        for a, b in zip(cuts, cuts[1:]):
            near = 1.30 + some(-.05, .05)
            town.add(shape.solid([[Vector((x + some(-.015, .015), y + some(-.02, .02), z + some(-.012, .012))) for x, y in ((a + .01, -.35), (b - .01, -.35), (b - .012, near), (mix(a, b, .5), near + some(.0, .05)), (a + .012, near))] for z in (-.10, -.012)]), "stone_landing")
    for near, high, low in ((1.92, -.42, -1.2), (1.63, -.23, -1.1), (1.34, -.035, -1.0)):
        town.add(shape.solid([[Vector((x + some(-.03, .03), y + some(-.02, .02), z + some(-.012, .012))) for x, y in ((-1.02 - some(0, .06), -.47), (1.02 + some(0, .06), -.47), (1.0, near), (.2, near + some(.0, .05)), (-1.0, near))] for z in (low, high)]), "stone_landing")
    # a slab on two stones before the stone house, a board on two logs before the other
    town.add(shape.solid([[Vector((x + some(-.03, .03), y + some(-.02, .02), z + some(-.008, .008))) for x, y in ((1.42, .25), (2.92, .24), (2.95, .60), (2.1, .66), (1.40, .62))] for z in (.36, .435)]), "stone_landing")
    for x in (1.68, 2.62):
        town.stone(x - .15, x + .15, -.03, .37, .26, .55, "stone_gate", .02)
    town.crooked((-2.62, .42, .43), (-.62, .42, .425), .30, .055, "wood_beam", UP, 1, .012, .010)
    for x in (-2.34, -.92):
        town.add(shape.tube([Vector((x, .30, .20)), Vector((x + .02, .56, .20))], .19, 7), "wood_board", "y")
    town.add(shape.lathe([(.205, -.03), (.250, .20), (.262, .40), (.240, .64), (.215, .74), (.0, .70)], 8, start=.3), "wood_beam", "z", Matrix.Translation((-.02, .40, 0)))
    for z, r in ((.12, .250), (.57, .262)):
        town.add(shape.lathe([(r, z), (r + .006, z + .055)], 8, start=.3), "wood_board", "z", Matrix.Translation((-.02, .40, 0)))
    town.crooked((.10, -5.0, 2.16), (.02, 1.02, 2.02), .17, .13, "wood_beam", UP, 2, .02, .012)
    # the shed: a roof of long shingles on posts, a few logs left in it
    for x, high in ((-4.62, 2.42), (-5.95, 1.98)):
        town.timber((x, .16, -.05), (x + some(-.03, .03), .16, high), .13, .12, "wood_board", OUT, .02)
    town.crooked((-6.2, .16, 1.93), (-4.5, .16, 2.50), .12, .13, "wood_beam", OUT, 1, .012)
    town.cover(axes((-6.32, 0.0, 1.95), (0, -1, 0), (1.9, 0, .62)), -.56, 3.2, [0.0, .48, .98, 1.46, 1.98], (1,), .035, .14, "town_roof", .03)
    town.mass([(-6.1, -.2), (-4.52, -.2), (-4.52, 2.46), (-6.1, 1.95)], -3.0, -.72)
    town.split_wood(-5.80, -4.75, -.05, .42, -.08, size=(.24, .36))


# The houses where nobody is awake: how the roof is made (ROOFS), where the middle of the gable stands and its turn, half its width,
# how deep, base, eave, ridge, then the chimneys (x, y, top, kind) and what else there is (more_*).
ROOFS = {   # how far it stands out at the sides and at the front, how thick it lies, courses, how ragged, its stuff, stones on it, a hood over the gable
    "slabs": (.30, .38, .070, 3, .045, "stone_gate", 0, 0.0),
    "stones": (.85, .95, .070, 3, .035, "town_roof", 2, 0.0),
    "shingles": (.45, .70, .050, 3, .025, "town_roof", 0, .26),
    "skirt": (.42, .45, .045, 3, .030, "town_roof", 0, 0.0),
}
DARK = [
    ("stones", (8.55, .45, 7), 1.75, 3.2, -1.2, 5.0, 5.95, [], "loft"),                                          # the front row, below the two high ones: a hay barn
    ("slabs", (-9.3, .75, -9), 1.85, 3.4, -1.2, 4.6, 5.95, [(-.7, -1.9, 7.0, "pointed")], None),                   # and a stone house
    ("stones", (12.9, -1.4, 8), 1.75, 4.2, -1.2, 5.3, 6.15, [(.6, -1.8, 6.9, "slabs")], "gallery"),              # tall and narrow, of logs
    ("shingles", (-14.3, -.6, -8), 1.45, 3.0, .75, 3.3, 4.75, [], "stilts"),                                    # the storehouse
    ("slabs", (.9, -6.9, 90), 2.3, 6.0, -1.0, 6.3, 8.05, [(.55, -1.5, 9.3, "pointed"), (-.5, -4.6, 9.0, "slabs")], None),        # behind them, up the slope
    ("skirt", (5.3, -4.0, -4), 1.55, 3.8, -1.0, 5.0, 7.35, [], None),
    ("stones", (-4.3, -4.6, 5), 1.95, 4.6, -1.0, 6.3, 7.25, [(-.6, -2.0, 8.1, "slabs")], None),
    ("slabs", (17.0, -6.6, -86), 1.8, 3.7, -2.0, 5.6, 6.95, [(-.4, -2.6, 8.2, "pointed")], None),
    ("stones", (-13.2, -7.2, -5), 2.35, 4.6, -2.0, 7.7, 8.85, [(-.9, -2.0, 9.9, "slabs")], "gallery"),
    ("shingles", (13.3, -9.6, 5), 2.05, 4.4, -2.0, 8.3, 10.55, [(-.9, -2.0, 11.2, "boards")], None),
    ("skirt", (-4.9, -11.0, -78), 1.9, 4.2, -2.0, 7.9, 10.4, [(.5, -2.9, 11.4, "slabs")], None),
    ("slabs", (2.7, -11.6, -3), 1.8, 3.8, -2.0, 9.0, 10.55, [(-.7, -1.6, 11.9, "pointed")], None),
]


def dark(town, kind, place, half, deep, base, eave, ridge, chimneys, more):
    """A house where nobody is awake: a body, a roof that is true to its kind, and what breaks its outline."""
    some, (aside, before, thick, courses, rough, stuff, stones, hood) = town.chance.uniform, ROOFS[kind]
    town.stand(place[0], place[1], 0.0, place[2])
    town.settle = settled([(99.0, 99.0, 0.0, 0.0)], place[0], .045)
    top, steep = some(-.12, .12), []
    base -= .012 * len(town.parts) / 100.0                                              # no two stand on one plane
    town.mass([(-half, base), (half, base), (half, eave), (top, ridge - .06), (-half, eave)], -deep, 0.0)
    tip = ridge - (ridge - eave) * hood
    for side in (1, -1):
        run = abs(side * half - top)
        pitch = (ridge - eave) / run
        far = run + aside
        foot = Vector((top + side * far, 0.0, ridge - far * pitch))
        long = math.hypot(far, far * pitch)
        front = lambda t: before if not hood else before * min(1.0, max(.05, (ridge - foot.z - t / long * far * pitch) / (ridge - tip)))
        ends = (-deep - .3, front) if side > 0 else (lambda t: -front(t), deep + .3)
        rows = 1 if abs(place[2]) > 45 and side * place[2] < 0 else courses              # the slope that looks away
        town.cover(axes(foot, (0, side, 0), (-side, 0, pitch)), *ends, [long * k / rows for k in range(rows + 1)], 1, thick, long / courses * .3, stuff, rough, "x", .5)
        for k in range(stones):
            x, y = far * (.30 + .58 * k / max(stones - 1, 1)) + some(-.15, .15), before - .25
            town.boulder(top + side * x, y, ridge - x * pitch + thick, some(.32, .5), some(.28, .4), some(.13, .2), "stone_gate", 5, some(0, 1), False)
        if before > .6:                                                                 # beams under the roof
            for share in (.55, 1.0) if place[1] > -3.0 else (1.0,):
                z = ridge - run * share * pitch - .05
                town.head(top + side * run * share, [(-.1, z - .24), (before - .14, z - .22), (before - .08, z), (-.1, z)], .18, "wood_board")
        steep.append(pitch)
    if hood:
        wide, back = (ridge - tip) / min(steep), before + .04
        town.cover(axes((top + wide, back, tip), (-1, 0, 0), (0, -back, ridge - tip)), lambda t: wide * .94 * t / math.hypot(back, ridge - tip), lambda t: wide * (2.0 - .94 * t / math.hypot(back, ridge - tip)),
                   [0.0, math.hypot(back, ridge - tip)], 1, thick, .02, stuff, .0)
    if kind == "skirt":
        low = eave - aside * min(steep) + .02
        town.cover(axes((half + aside, .62, low), (-1, 0, 0), (0, -.6, .52)), lambda t: t * .4, lambda t: 2.0 * (half + aside) - t * .4, [0.0, .40, .80], 1, .045, .1, stuff, .02)
    town.timber((top, before - .08, ridge + .05), (top + some(-.08, .08), -deep - .25, ridge + .02), .24, .10, stuff, UP, .0, .03)
    for x, y, high, cap in chimneys:
        chimney(town, x, y, eave - .3, high, .54, .50, "town_wall" if cap == "pointed" else "stone_gate", cap, False)
    if more == "loft":                                                                   # an open gable, hay behind three posts
        town.mass([(-half - .1, eave - 1.0), (half + .1, eave - 1.0), (half + .1, eave - .86), (-half - .1, eave - .86)], -.2, .42, "wood_board")
        for x in (-half, 0.0, half):
            town.timber((x, .34, eave - 1.0), (x, .34, eave + (.0 if x else .55)), .13, .13, "wood_board")
        town.timber((-half - .05, .36, eave - .42), (half + .05, .36, eave - .40), .10, .08, "wood_board")
    if more == "gallery":
        side = -1 if place[0] > 0 else 1                                                  # toward the middle of the town
        x = side * (half + .72)
        for y in (.0, -deep * .55):
            town.timber((x, y, eave - 2.4), (x, y, eave - .30), .12, .12, "wood_board")
        for z in (eave - 2.0, eave - 1.15):
            town.timber((x, .15, z + .035), (x, -deep * .7, z + .03), .11, .10, "wood_board", UP)
            town.timber((side * half * .9, .02, z), (x + side * .12, .02, z), .11, .10, "wood_board")
    if more == "stilts":                                                                  # on four posts, a flat stone on each against the mice
        for x in (-half + .25, half - .25):
            for y in (-.25, -deep + .3):
                town.timber((x, y, -1.2), (x, y, base - .10), .26, .26, "wood_board")
                town.boulder(x, y, base - .12, .85, .80, .13, "stone_gate", 6, some(0, 1), False)
        town.mass([(-half - .55, base + .02), (half + .55, base + .02), (half + .55, base + .16), (-half - .55, base + .16)], -.3, .62, "wood_board")


class Shade:
    """How much of the windows' light falls on a point of the houses, and how open the point lies."""

    def __init__(self, items, lamps):
        points, faces = [], []
        for item in items:
            faces += [[len(points) + k for k in face.vertices] for face in item.data.polygons]
            points += [item.matrix_basis @ v.co for v in item.data.vertices]
        self.tree, self.lamps, self.known, self.ways = BVHTree.FromPolygons(points, faces), [Vector(p) for p in lamps], {}, []
        for k in range(16):  # evenly over half a ball, more of them near its top
            up, turn = math.sqrt(1.0 - (k + .5) / 16.0), k * 2.39996
            self.ways.append(Vector((math.cos(turn) * math.sqrt(1.0 - up * up), math.sin(turn) * math.sqrt(1.0 - up * up), up)))

    def light(self, place, normal):
        total = 0.0
        for lamp in self.lamps:
            way = lamp - place
            far = max(way.length, .05)
            if far < REACH:
                total += max(way.dot(normal) / far, 0.0) * (1.0 - (far / REACH) ** 4) ** 2 / far
        return total

    def open(self, place, normal):
        key = tuple(round(v, 3) for v in place) + tuple(round(v, 2) for v in normal)
        if key not in self.known:
            turn = normal.to_track_quat("Z", "Y")
            shut = sum(self.tree.ray_cast(place + normal * .004, turn @ way, SHADE)[0] is not None for way in self.ways)
            self.known[key] = 1.0 - shut / len(self.ways)
        return self.known[key]

    def wrong(self, face, a, b):
        """How wrong the shade is between the points a and b of a face, if only these two know it: times the light there."""
        n = face.normal
        lit = [self.light(a.lerp(b, t), n) for t in (.25, .5, .75)]
        if max(lit) < .04:
            return 0.0
        start, end = self.open(a, n), self.open(b, n)
        return max(light * abs(self.open(a.lerp(b, t), n) - mix(start, end, t)) for light, t in zip(lit, (.25, .5, .75)))


def finer(item, panes, lamps, most):
    """Cuts edges in two where the shade between their ends would be most wrong, up to `most` triangles. The finish keeps the
    shade on the points of the model (tools/dress.py): a plastered panel with points only behind its beams would be dark all
    over. No form changes."""
    net = bmesh.new()
    net.from_mesh(item.data)
    net.normal_update()
    shade, heap, count, eye = Shade([item] + panes, lamps), [], 0, Vector((0.0, 22.0, 1.6))

    def weigh(edge):
        nonlocal count
        (a, b), wrong = [v.co for v in edge.verts], 0.0
        long = (a - b).length
        if long > .12 and len(edge.link_faces) == 2 and min(face.calc_area() for face in edge.link_faces) > .004 * long:
            for face in edge.link_faces:
                facing = face.normal.dot((eye - a).normalized())  # only what one at the gate can see
                if facing > .02:
                    wrong += facing * face.calc_area() * shade.wrong(face, a, b)
        if wrong > .0002:
            count += 1
            heapq.heappush(heap, (-wrong, count, long, edge))

    for edge in net.edges:
        weigh(edge)
    whole = len(net.faces)
    print("finer: %d triangles are built, %d are left to cut with" % (whole, most - whole))
    while heap and whole < most:
        _wrong, _count, long, edge = heapq.heappop(heap)
        if not edge.is_valid or abs(edge.calc_length() - long) > 1e-6:
            continue  # it was cut before
        faces = list(edge.link_faces)
        normals = [face.normal.copy() for face in faces]
        ends = [next(v for v in face.verts if v not in edge.verts) for face in faces]
        _half, point = bmesh.utils.edge_split(edge, edge.verts[0], .5)
        for face, end, normal in zip(faces, ends, normals):
            other, _loop = bmesh.utils.face_split(face, point, end)
            face.normal = other.normal = normal
        whole += 2
        for made in point.link_edges:
            weigh(made)
    print("finer: %d triangles, %d edges could still be cut, the worst %.4f" % (whole, len(heap), -heap[0][0] if heap else 0.0))
    net.to_mesh(item.data)
    net.free()


def build(name="town"):
    town, counted = Town(name), 0
    for part, *more in [(shingled,), (lying_logs,), (dry_stone,), (skirted,), (terrace,)] + [(dark, *house) for house in DARK]:
        part(town, *more)
        whole = sum(len(item.data.polygons) for item in town.parts)
        print("%-12s %5d triangles" % (part.__name__ if part is not dark else more[0], whole - counted))
        counted = whole
    whole, lamps = kit.join(town.parts, name), []
    for number, pane in enumerate(town.windows):
        pane.name = pane.data.name = "window_%02d" % (number + 1)
        low, high = kit._bounds([pane])
        middle = Vector((low + high) / 2.0)
        lamps.append((middle.x, high[1] + BEFORE, middle.z))
        pane.data.transform(Matrix.Translation(-middle))
        pane.location = middle
    finer(whole, town.windows, lamps, MOST - 12 * len(town.windows))
    return whole


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    build()
    sys.exit(0 if (kit.finish("town") if "--quick" not in sys.argv else kit.export("town") and kit.check("town")) else 1)
