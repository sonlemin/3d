"""cliff_town: the town's side of the gorge, and what the town pier stands on.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/cliff_town.py -- cliff_town

What it does in the game: from the bridge two rocks stand black before the fog, left and right of the gate, and the
lamp between them is the only way home. Close to the gate the lamp shows what people did here: a path trodden hollow, a
low wall along the edge that has half fallen, the foot of the pier let into the rock. Farther down all of it is black.

How it got its shape: it is one mountain with one grain. It breaks in three directions only: along beds that fall toward
+x, and along two sets of upright cracks, one that looks into the gorge and one across it. mass() sets a piece of the
mountain by hand; crack() breaks it along the grain until the pieces are small enough, and at each break one half slips
back a little. So every crack is also a step, a ledge always lies on a bed, and where a piece fell out there is a hole.
The pieces are small round the pier and grow with every metre from it. What no eye can reach is left out.

The tables are the design. WALL: what is under the edge, from the great wall over its cave to the stair of ledges and the
nose the pier stands on. PASS: the two rocks. CRUST: the ground, level where the yard's things stand (ground() says how
high). TEETH and FOOT: rock and masonry under the pier. PARAPET, FALLEN, PATH: what people laid.
cliff_far and old_bridge are of the same mountain and take their rock from here.
"""
import math
import pathlib
import random
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import masonry
import shape

SEED = 7
Z = Vector((0.0, 0.0, 1.0))


# ---- the grain of the mountain: every crack runs along one of three directions


def upright(turn, lean=0.0):
    """A direction in plan, `turn` degrees about z from +y, that looks `lean` degrees down (over 0: the plane overhangs)."""
    a, b = math.radians(turn), math.radians(lean)
    return Vector((-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b)))


def slope(x, y):
    """The way a plane looks that rises x degrees toward +x and y degrees toward +y."""
    return Vector((-math.tan(math.radians(x)), -math.tan(math.radians(y)), 1.0)).normalized()


FACE, SIDE, BED = upright(-14.0), upright(-84.0), slope(-12.0, 4.0)  # toward the gorge, to the right, up


def off(stone, look, point):
    """Takes off a convex solid what lies beyond a plane: (the way it looks, a point of it)."""
    found = bmesh.ops.bisect_plane(stone, geom=stone.verts[:] + stone.edges[:] + stone.faces[:], dist=1e-4, plane_co=point, plane_no=look, clear_outer=True)
    rim = [e for e in found["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if rim:
        bmesh.ops.edgeloop_fill(stone, edges=rim)


def solid(planes, far=70.0):
    """The convex solid inside all planes, still with whole faces."""
    middle = sum((Vector(point) for _look, point in planes), Vector()) / len(planes)
    stone = bmesh.new()
    bmesh.ops.create_cube(stone, size=2.0 * far, matrix=Matrix.Translation(middle))
    for look, point in planes:
        off(stone, Vector(look).normalized(), Vector(point))
    return stone


def reach(stone, look):
    """From where to where a solid goes in a direction."""
    all_of_it = [v.co.dot(look) for v in stone.verts]
    return min(all_of_it), max(all_of_it)


def span(stone, look):
    low, high = reach(stone, look)
    return high - low


def centre(stone):
    return sum((v.co for v in stone.verts), Vector()) / len(stone.verts)


def stroke(stone, look, deep):
    """Takes the outermost `deep` metres off in a direction."""
    look = Vector(look).normalized()
    off(stone, look, look * (reach(stone, look)[1] - deep))


def done(stone):
    """The solid as the kit wants it: small edges closed up, triangles, everything looking outward."""
    bmesh.ops.remove_doubles(stone, verts=stone.verts, dist=0.02)
    bmesh.ops.dissolve_degenerate(stone, edges=stone.edges, dist=0.01)
    bmesh.ops.triangulate(stone, faces=stone.faces)
    if not all(e.is_manifold for e in stone.edges):  # it is convex, so its corners say everything
        corners = [v.co.copy() for v in stone.verts]
        stone.clear()
        made = bmesh.ops.convex_hull(stone, input=[stone.verts.new(c) for c in corners])
        bmesh.ops.delete(stone, geom=[v for v in made["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(stone, faces=stone.faces)
    return stone


def broken(planes, strokes=(), far=70.0):
    """A finished solid: what lies inside all planes, with the strokes (look, metres) taken off it."""
    stone = solid(planes, far)
    for look, deep in strokes:
        stroke(stone, look, deep)
    return done(stone)


def mass(plan, low, high, lean=0.0, head=None):
    """A piece of the mountain, still whole. plan: its corners (x, y) at the height `high`, against the clock; lean:
    degrees each side leans out as it goes up (one number, or one for each side from the first corner on); head: degrees
    its top rises toward +x and +y (None: along the beds), in its middle at `high`."""
    count = len(plan)
    leans = [lean] * count if isinstance(lean, (int, float)) else lean
    middle = Vector((sum(p[0] for p in plan) / count, sum(p[1] for p in plan) / count, high))
    wide = max(abs(p[0] - middle.x) + abs(p[1] - middle.y) for p in plan)
    planes = [(BED if head is None else slope(*head), middle), ((0.12 / wide, 0.08 / wide, -1.0), (middle.x, middle.y, low))]
    for k in range(count):
        a, b, down = plan[k], plan[(k + 1) % count], math.radians(leans[k])
        out = Vector((b[1] - a[1], a[0] - b[0], 0.0)).normalized()
        planes.append((out * math.cos(down) - Z * math.sin(down), (a[0], a[1], high)))
    return solid(planes)


def astray(chance, look, wild):
    """A direction, up to `wild` degrees off."""
    a = Vector([chance.uniform(-1.0, 1.0) for _k in range(3)]) * math.tan(math.radians(wild))
    return (look + a - look * a.dot(look)).normalized()


def crack(stone, chance, size, asks=(1.0, 1.45, 1.7), slip=0.05, wild=7.0, fall=0.06, first=2):
    """Breaks a mass along the grain, again and again, until no piece is much larger than size(its middle): `asks` times
    so wide, high and deep. One half slips back into the mountain at each break, mostly a hand, now and then a step. After
    the `first` breaks some pieces stay whole, and some fall out. Returns the pieces."""
    goal, some = size(centre(stone)), chance.uniform
    spans = [span(stone, look) / (goal * much) for look, much in zip((SIDE, BED, FACE), asks)]
    most = max(spans)
    if most < 1.0 or (first < 1 and most < 2.6 and chance.random() < 0.15):
        return [] if first < 1 and chance.random() < fall and span(stone, FACE) < 2.2 * goal else [stone]
    look = astray(chance, (SIDE, BED, FACE)[spans.index(most)], wild)
    low, high = reach(stone, look)
    point, wide = look * (low + (high - low) * some(0.25, 0.75)), some(0.006, 0.02) if chance.random() < 0.7 else some(0.03, 0.09)
    other = stone.copy()
    off(stone, look, point - look * wide)
    off(other, -look, point + look * wide)
    back, down = (4.0 * slip * goal * chance.random() ** 3 for _k in range(2))
    moved, least = chance.choice((stone, other)), some(0.003, 0.007)  # a hair to every side, or two faces lie in one plane
    bmesh.ops.translate(moved, verts=moved.verts, vec=-FACE * (back + least) - BED * (down * 0.6 + least) + SIDE * least * chance.choice((-1.0, 1.0)))
    more = (chance, size, asks, slip, wild, fall, first - 1)
    return crack(stone, *more) + crack(other, *more)


def chipped(stone, chance, count=3, much=1.0, face=FACE):
    """A piece with its arrises broken: `count` strokes, most of them where the light and the eye come from (`face`)."""
    some, thin = chance.uniform, min(span(stone, look) for look in (FACE, SIDE, BED))
    for _k in range(count):
        side = SIDE * chance.choice((-1.0, 1.0))
        looks = [face * some(0.5, 1.5) + BED, face * some(0.5, 1.5) + BED, face * some(0.6, 1.6) + side, face * some(0.7, 1.6) - BED, face * some(0.5, 1.5) + side * some(0.6, 1.4) + BED * some(0.5, 1.4), face + side * some(0.6, 1.4) + BED * some(-1.4, 1.4)]
        kind = chance.randrange(6)
        stroke(stone, looks[kind], much * thin * some(0.04, 0.12) * (1.8 if kind > 3 else 1.0))
    return done(stone)


def only_seen(stones, eyes):
    """Leaves out the finished pieces of which no eye sees a corner or the middle of a face."""
    points, faces = [], []
    for stone in stones:
        start = len(points)
        stone.verts.index_update()
        points += [v.co.copy() for v in stone.verts]
        faces += [[start + v.index for v in f.verts] for f in stone.faces]
    tree = BVHTree.FromPolygons(points, faces)

    def seen(stone):
        for face in stone.faces:
            middle = face.calc_center_median()
            for spot in (middle, *(v.co.lerp(middle, 0.15) for v in face.verts)):
                for eye in eyes:
                    way = eye - spot
                    if way.dot(face.normal) > 0.0 and tree.ray_cast(spot + face.normal * 0.01, way.normalized())[0] is None:
                        return True
        return False

    return [stone for stone in stones if seen(stone)]


EYES = [Vector(p) for p in ((-70, 30, 5), (-35, 55, -20), (-20, 40, 12), (0, 60, 2), (0, 25, -25), (0, 20, 1.6), (25, 45, -15), (40, 50, 10), (70, 25, -5), (0, 6, 1.6), (-3, 3, -9), (4, 3, -8),
                            (0, -12, 70), (-50, -30, 40), (50, -30, 40), (0, -70, 25), (-60, -50, -8), (60, -50, -8), (0.5, -4.5, 1.6), (0, -70, -20))]


def flicker(one, two):
    """Whether two pieces, as triangles (n, 3, 3), have faces in one plane, whichever corner one measures from."""
    low, high = np.maximum(one.min(axis=(0, 1)), two.min(axis=(0, 1))) - 0.001, np.minimum(one.max(axis=(0, 1)), two.max(axis=(0, 1))) + 0.001
    one, two = (c[(c.max(axis=1) >= low).all(axis=1) & (c.min(axis=1) <= high).all(axis=1)] for c in (one, two))
    if not len(one) or not len(two):
        return False
    return any(kit._on_each_other(a, np.roll(b, k, axis=1))[0] > 5e-6 for a, b in ((one, two), (two, one)) for k in range(3))


def apart(parts):
    """Moves a piece by 4 mm where one of its faces lies in one plane with a neighbour's: there the two would flicker."""
    corners = []
    for part in parts:
        part.data.calc_loop_triangles()
        corners.append(np.array([v.co[:] for v in part.data.vertices])[np.array([t.vertices[:] for t in part.data.loop_triangles])])
    for _pass in range(5):
        low, high = (np.array([way(c, axis=(0, 1)) for c in corners]) for way in (np.min, np.max))
        moved = 0
        for i in range(len(parts)):
            for j in np.nonzero((low[i] < high).all(axis=1) & (high[i] > low).all(axis=1))[0]:
                if j > i and flicker(corners[i], corners[j]):
                    way = np.array([0.0041, 0.0037, 0.0045]) * (1.0 if (i + j) % 2 else -1.0)
                    corners[j] = corners[j] + way
                    parts[j].data.transform(Matrix.Translation(way))
                    moved += 1
        if not moved:
            return


# ---- the wall under the edge


def ground(y):
    """How high the ground lies: level with the gate's sill, and down toward the houses."""
    return -0.2 if y > -6.0 else -0.2 - 0.15 * (-6.0 - y) / 7.0 if y > -13.0 else -0.35 - 0.25 * min(1.0, (-13.0 - y) / 11.0)


def fine(place):
    """How large the pieces are there: small round the pier, where the lamp reaches, and larger with every metre."""
    return min(4.6, 1.30 + 0.21 * max(0.0, (place - Vector((0.0, -3.0, -1.0))).length - 4.0))


BLOCKS, BEDS, PILLARS, SLABS = (1.0, 1.45, 1.7), (1.9, 0.8, 1.7), (0.75, 3.4, 1.4), (1.6, 2.2, 0.9)  # so wide, high, deep
# Plan at the top, foot, top, lean of its sides, slope of its head, how it breaks, how large its pieces are.
WALL = {
    # the edge, from the left: a hollow, the great wall over its cave, a cleft, a stair of ledges
    "left end": ([(-25.3, -3.6), (-25.3, -15), (-19.0, -15), (-19.3, -4.2)], -14.0, -0.45, (0, 0, 0, 6), (0, 0), BLOCKS, 1.0),
    "great wall": ([(-19.6, -3.7), (-19.6, -15), (-11.3, -15), (-11.2, -6.6), (-14.2, -4.3)], -17.0, -0.45, (-3, 0, 4, 8, 6), (0, 0), SLABS, 2.3),
    "stair 1": ([(-9.9, -6.1), (-9.9, -13), (-3.9, -13), (-3.7, -4.2), (-5.8, -4.5)], -5.5, -0.5, (3, 0, 0, 2, 2), (0, 0), BLOCKS, 1.0),
    # right of the pier: pillars, a narrower cleft, the wall that looks at the bridge, the roof
    "pillars": ([(3.7, -4.2), (4.0, -13), (9.4, -13), (9.2, -5.0), (6.4, -4.5)], -12.5, -0.5, (0, 0, 3, 5, 3), (0, 0), PILLARS, 1.0),
    "right wall": ([(10.4, -4.4), (10.3, -14), (17.4, -14), (17.2, -0.6), (13.4, -2.0)], -12.0, -0.45, (6, 0, 0, 9, 8), (0, 0), SLABS, 1.5),
    "roof": ([(17.5, -0.5), (17.5, -14), (25.6, -14), (25.6, 2.3), (21.8, 1.7)], -7.5, -0.45, (4, 0, 0, 12, 10), (0, 0), BLOCKS, 0.9),
    # what the pier stands on, and the hole under it
    "nose": ([(-4.9, -7.0), (5.0, -7.0), (4.4, -1.3), (2.6, -0.62), (-1.2, -0.52), (-4.2, -1.1)], -11.5, -3.0, (0, 9, 11, 13, 10, 7), (0, -2), BLOCKS, 1.5),
    # the middle: what stood out goes back, what stood back comes forward
    "2 left end": ([(-25.2, -3.0), (-25.2, -15), (-18.6, -15), (-18.4, -2.2)], -24.0, -13.4, (0, 0, 0, -4), None, BLOCKS, 1.2),
    "2 cave": ([(-19.6, -8.4), (-19.6, -16), (-10.6, -16), (-10.8, -9.6)], -24.0, -15.5, (0, 0, 0, -6), None, BEDS, 1.3),
    "stair 2": ([(-10.4, -4.2), (-10.2, -13), (-4.4, -13), (-4.8, -2.9), (-8.0, -2.6)], -13.0, -5.3, (6, 0, 0, 0, -2), None, BLOCKS, 1.1),
    "2 throat": ([(-5.2, -4.8), (-5.2, -13), (5.6, -13), (5.4, -5.2)], -19.0, -9.0, (0, 0, 0, 2), None, BLOCKS, 1.3),
    "2 pillars": ([(4.2, -4.4), (4.2, -13), (10.6, -13), (10.4, -4.0), (7.6, -2.9)], -21.0, -11.6, (0, 0, 0, -3, 4), None, PILLARS, 1.5),
    "2 right wall": ([(10.2, -6.4), (10.2, -14), (18.8, -14), (18.6, -3.6)], -22.0, -11.2, (0, 0, 0, -5), None, BLOCKS, 1.2),
    "2 under the roof": ([(17.8, -2.6), (17.8, -14), (25.5, -14), (25.5, -1.6)], -20.0, -7.0, (0, 0, 0, 4), None, SLABS, 1.2),
    # the foot, which goes on into the black
    "3 left end": ([(-25.1, 0.2), (-25.1, -15), (-16.8, -15), (-16.4, -1.6), (-21.0, 1.0)], -31.7, -22.5, (0, 0, 0, -8, -9), None, SLABS, 1.3),
    "3 cave": ([(-17.4, -4.6), (-17.4, -15), (-8.0, -15), (-8.2, -5.6)], -31.7, -21.5, (0, 0, 0, -7), None, BLOCKS, 1.4),
    "stair 3": ([(-9.6, -1.6), (-9.2, -13), (-2.6, -13), (-3.4, -1.0), (-7.0, 0.1)], -31.7, -12.2, (4, 0, 0, -3, -4), None, SLABS, 1.3),
    "3 throat": ([(-3.8, -4.2), (-3.8, -13), (6.2, -13), (6.2, -3.6)], -31.7, -17.6, (0, 0, 0, -4), None, BLOCKS, 1.5),
    "3 pillars": ([(5.4, -2.0), (5.4, -13), (12.4, -13), (12.0, -2.6), (8.6, -0.6)], -31.7, -20.0, (4, 0, 0, -5, -3), None, SLABS, 1.4),
    "3 right": ([(11.4, -3.8), (11.4, -14), (25.4, -14), (25.4, 0.8), (19.0, -0.4)], -31.7, -19.0, (0, 0, 0, -7, -5), None, BLOCKS, 1.5),
}
# The back. No player ever sees it, but whoever turns the model round shall find a mountain there and not a box.
BACK = {
    "back 1 left": ([(-25.1, -28.9), (-13.4, -28.3), (-13.2, -14), (-25.1, -14)], -12.6, -1.05, (3, 0, 0, 0), (0, 0), BLOCKS, 1.35),
    "back 1 middle": ([(-13.8, -27.7), (2.9, -29.0), (3.1, -14), (-13.6, -14)], -9.4, -1.05, (-2, 0, 0, 0), (0, 0), SLABS, 1.45),
    "back 1 right": ([(2.5, -28.4), (14.8, -27.6), (14.6, -14), (2.7, -14)], -14.2, -1.05, (4, 0, 0, 0), (0, 0), PILLARS, 1.60),
    "back 1 end": ([(14.4, -28.9), (25.1, -28.2), (25.1, -14), (14.6, -14)], -10.8, -1.05, (0, 0, 0, 0), (0, 0), BLOCKS, 1.35),
    "back 2 left": ([(-25.0, -26.6), (-10.4, -28.6), (-10.4, -14), (-25.0, -14)], -23.4, -11.6, (4, 0, 0, 0), None, SLABS, 1.45),
    "back 2 middle": ([(-10.9, -25.8), (6.6, -26.8), (6.4, -14), (-10.9, -14)], -21.2, -8.6, (-5, 0, 0, 0), None, BLOCKS, 1.55),
    "back 2 right": ([(6.2, -28.8), (25.0, -26.2), (25.0, -14), (6.2, -14)], -24.0, -11.2, (5, 0, 0, 0), None, BLOCKS, 1.50),
    "back 3 left": ([(-25.1, -27.7), (-5.8, -28.5), (-5.8, -14), (-25.1, -14)], -31.7, -21.8, (-7, 0, 0, 0), None, BLOCKS, 1.55),
    "back 3 right": ([(-6.3, -27.2), (25.1, -28.9), (25.1, -14), (-6.1, -14)], -31.7, -20.6, (-4, 0, 0, 0), None, SLABS, 1.60),
}
# The two rocks of the pass. Their beds are the mountain's: what falls toward the gate on the left rises toward it on the right.
PASS = {
    "left over the gate": ([(-8.6, -12.4), (-7.6, -7.6), (-8.5, -6.3), (-11.9, -6.9), (-11.9, -12.8)], -1.0, 3.8, (9, 11, 5, 0, -8), (-19, 5), BLOCKS, 0.95),
    "left summit": ([(-11.5, -12.2), (-11.1, -7.6), (-12.3, -6.3), (-15.0, -6.5), (-15.2, -12.4)], -1.0, 5.45, (6, 6, 6, 3, -8), (-17, 5), SLABS, 1.0),
    "left flake": ([(-15.0, -10.8), (-14.9, -6.2), (-16.1, -5.8), (-16.4, -10.2)], -1.0, 4.05, (0, 5, 9, -6), (-24, 5), SLABS, 1.5),
    "left cap": ([(-11.0, -11.4), (-9.0, -10.6), (-8.9, -7.0), (-11.0, -6.6)], 3.15, 4.55, (-14, 10, 12, -4), (-15, 5), BEDS, 2.2),
    "left step": ([(-14.7, -12.0), (-14.6, -5.7), (-17.7, -5.0), (-18.0, -11.4)], -1.0, 2.4, (0, 4, 5, -8), (-14, 4), BLOCKS, 1.0),
    "left foot": ([(-17.6, -10.8), (-17.4, -4.7), (-21.4, -4.2), (-21.8, -9.8)], -1.0, 0.9, (0, 3, -6, -8), (-10, 3), BEDS, 1.0),
    "right over the gate": ([(9.7, -12.2), (11.4, -12.8), (10.8, -5.6), (8.6, -5.1), (7.95, -6.5)], -1.0, 3.7, (-8, 0, 5, 9, 8), (-16, 5), SLABS, 1.0),
    "right cap": ([(10.7, -10.4), (12.9, -10.6), (12.0, -5.3), (9.4, -4.9), (8.15, -6.2)], 2.7, 4.2, (-12, -14, 12, 16, 16), (-21, 6), BEDS, 2.6),  # its back corner hides behind the front one: a prow
    "right step": ([(10.6, -11.8), (14.0, -10.8), (13.6, -4.2), (10.9, -4.9)], -1.0, 2.35, (-8, 0, 4, 0), (-14, 4), BLOCKS, 1.0),
    "right tooth": ([(14.7, -8.2), (16.5, -7.6), (16.2, -5.0), (15.0, -4.8)], -1.0, 3.05, (-6, 5, 5, -7), (-30, 6), PILLARS, 2.0),
    "right foot": ([(13.8, -11.0), (18.4, -9.4), (17.8, -2.6), (14.2, -3.6)], -1.0, 1.1, (-8, -5, 3, 0), (-11, 3), BEDS, 1.0),
}
# The ground: a crust of flat rock over everything, cracked upright only.
CRUST = {
    "middle": ([(-7.8, -14.2), (7.9, -14.2), (7.7, -4.9), (5.6, -4.45), (3.55, -4.05), (-3.55, -4.05), (-5.7, -4.4), (-7.8, -5.3)], 2.1),
    "left": ([(-25.3, -14.2), (-7.7, -14.2), (-7.7, -5.3), (-10.4, -6.1), (-14.4, -4.5), (-19.6, -3.6), (-25.3, -3.6)], 4.4),
    "right": ([(7.8, -14.2), (25.3, -14.2), (25.3, 2.1), (21.6, 1.5), (17.4, -0.7), (13.4, -2.2), (10.2, -4.6), (7.6, -4.9)], 4.4),
    "back": ([(-25.3, -29.3), (25.3, -29.3), (25.3, -14.1), (-25.3, -14.1)], 6.5),
}
# Where the rock comes up beside the pier and between the stones of its foot.
TEETH = {
    "left tooth": ([(-5.9, -6.2), (-3.57, -6.2), (-3.57, -2.9), (-4.2, -1.9), (-5.4, -3.0)], -4.5, -0.95, (0, 0, -2, -7, -8), (-10, -6), BLOCKS, 0.75),
    "right tooth": ([(3.57, -6.2), (5.7, -6.2), (5.3, -3.6), (4.4, -2.5), (3.57, -3.1)], -4.5, -0.55, (0, -6, -8, -4, 0), (-14, -8), BLOCKS, 0.75),
    "left corner": ([(-5.2, -4.4), (-2.9, -4.4), (-2.6, -0.74), (-4.3, -0.98)], -7.0, -2.40, (-4, 0, 4, 2), (8, -4), PILLARS, 1.3),
}
# The foot of the pier, two courses, as one sees them from the bridge (left is +x): half their width, their front, top
# and bottom. The dots are left to the rock.
FOOT = [("aaabbbccccddeeee", 3.9, -0.62, -1.90, -2.53), ("aabbbbcccddddd..", 4.3, -0.50, -2.51, -3.14)]
# The parapet along the edge, dry-laid, from the gate to the rocks: its line, and how high it still stands along it.
PARAPET = {
    "left": ([(-3.75, -4.62), (-5.7, -4.95), (-7.8, -5.85)], [(0.0, 0.76), (0.38, 0.74), (0.50, 0.24), (0.74, 0.20), (0.84, 0.50), (1.0, 0.66)]),
    "right": ([(3.75, -4.58), (5.8, -4.86), (7.9, -5.45)], [(0.0, 0.50), (0.12, 0.74), (0.55, 0.76), (0.68, 0.46), (1.0, 0.22)]),
}
# What fell off it: where it lies, how it is turned and tilted.
FALLEN = [(-5.15, -5.45, 35, 12), (-5.75, -5.62, -20, -7), (-6.35, -5.0, 80, 16), (6.9, -5.95, 15, -9), (7.35, -5.0, -40, 14), (-6.75, -5.95, 5, 24)]
PATH = [(0.0, -4.0), (0.12, -6.5), (0.42, -10.0), (0.36, -14.0), (-0.25, -18.5), (-0.9, -22.6)]  # its middle; a little bent
WIDE = 2.4


def rock(luck):
    """Every piece of rock."""
    pieces = []
    for key, (plan, low, high, lean, head, kind, large) in {**WALL, **PASS, **TEETH}.items():
        chance = luck(key)
        made = crack(mass(plan, low, high, lean, head), chance, lambda place: large * fine(place), kind)
        pieces += [chipped(piece, chance) for piece in made]
    for key, (plan, low, high, lean, head, kind, large) in BACK.items():
        chance = luck(key)
        made = crack(mass(plan, low, high, lean, head), chance, lambda place: large * fine(place), kind, 0.015, 5.0, 0.0)
        pieces += [chipped(piece, chance, 2, 1.0, -FACE) for piece in made]
    for key, (plan, large) in CRUST.items():
        chance = luck("crust " + key)
        for piece in crack(mass(plan, -1.2 - 0.05 * len(plan), 0.5, 0.0, (0, 0)), chance, lambda place: large, (1.0, 9.0, 1.0), 0.01, 16.0, 0.0):
            here = centre(piece)
            off(piece, slope(chance.uniform(-0.5, 0.5), 0.8 + chance.uniform(-0.5, 0.5)), Vector((here.x, here.y, ground(here.y) + chance.uniform(-0.03, 0.01))))
            pieces.append(chipped(piece, chance, 2, 0.12))
    chance = luck("foot of the rock")
    for piece in pieces:
        if min(v.co.z for v in piece.verts) < -31.9:
            off(piece, -Z, Vector((0.0, 0.0, -31.9 - chance.uniform(0.0, 0.2))))
            done(piece)
    return pieces


# ---- what people built


def block(chance, low, high, wild=1.3, chips=1):
    """One hewn stone, big and plain: six planes that are never quite square, and a broken corner."""
    some, lean = chance.uniform, lambda: math.tan(math.radians(chance.uniform(-wild, wild)))
    middle, planes, strokes = [(a + b) / 2.0 for a, b in zip(low, high)], [], []
    for axis in range(3):
        for sign, side in ((-1.0, low), (1.0, high)):
            look, point = [lean(), lean(), lean()], list(middle)
            look[axis], point[axis] = sign, side[axis]
            planes.append((look, point))
    for _k in range(chips):
        look = Vector((chance.choice((-1, 1)) * some(0.5, 1.3), chance.choice((-1, 1)) * some(0.5, 1.3), chance.choice((-1, 0, 1)) * some(0.5, 1.2)))
        strokes.append((look, min(b - a for a, b in zip(low, high)) * some(0.12, 0.30)))
    return broken(planes, strokes, 30.0)


def course(luck, row, half, front, top, low, back=-4.6, most=0.05):
    """One course of a pier's foot, cut as the pier is: [(stone, where it goes)]. It looks toward +y; `row` is what one
    sees of it from there, in letters, `back` how far its sides go. Its corner stones, a and e, reach round."""
    chance, count, tall = luck("course %.2f" % top), len(row), top - low
    cells = max(4, round((front - back) / 0.66))
    sides = "".join(chr(ord("m") + k // 2) for k in range(cells - 1))
    deep = [back + (front - back) * k / cells for k in range(cells + 1)]
    face = masonry.Wall(row, [-half + 2.0 * half * k / count for k in range(count + 1)], [0.0, -tall], ((0, front, top), (-1, 0, 0), (0, 1, 0)), chance)
    east = masonry.Wall(sides + ".", deep, [0.0, -tall], ((half, 0, top), (0, 1, 0), (1, 0, 0)), chance)
    west = masonry.Wall("." + sides[::-1], [-y for y in deep[::-1]], [0.0, -tall], ((-half, 0, top), (0, -1, 0), (-1, 0, 0)), chance)
    made = []
    for wall in (face, east, west):
        for name, place in wall.stones.items():
            turns = [side for side in wall.bare(*place) if wall is face and (side, name) in (("left", "a"), ("right", "e"))]
            ends = {"up": chance.uniform(-0.01, 0.0), "down": -tall - chance.uniform(0.0, 0.05), "left": wall.s[0][place[2]] + 0.02, "right": wall.s[0][place[3]] - 0.02}
            ends = {side: ends[side] for side in wall.bare(*place) if side not in turns}
            views = [masonry.View(wall, place, None, turns, ends, most)]
            if turns:  # round the corner it is one cell deep
                other, cell, away = (east, (0, 1, cells - 1, cells), "right") if name == "a" else (west, (0, 1, 0, 1), "left")
                views.append(masonry.View(other, cell, None, (away,), {side: ends[side] for side in ("up", "down")}, 0.03))
            made.append((masonry.block(views, chance, 0.45), wall.frame))
    return made


def along(line, share):
    """The point of a broken line after a share of its length, and the way it runs there."""
    line = [Vector((*p, 0.0)) for p in line]
    left = share * sum((b - a).length for a, b in zip(line, line[1:]))
    for a, b in zip(line, line[1:]):
        if left <= (b - a).length or b is line[-1]:
            return a + (b - a).normalized() * left, (b - a).normalized()
        left -= (b - a).length


def parapet(chance, line, heights):
    """A low wall of stones laid dry, as high as is left of it: [(stone, where it goes)]."""
    long, made, z, some = sum(math.dist(a, b) for a, b in zip(line, line[1:])), [], -0.04, chance.uniform
    while z < 0.7:
        tall, s = some(0.19, 0.27), some(-0.25, 0.0)
        while s < long - 0.15:
            wide = some(0.34, 0.80)
            share = min(1.0, max(0.0, (s + wide / 2.0) / long))
            left = next(h0 + (h1 - h0) * (share - a) / (b - a) for (a, h0), (b, h1) in zip(heights, heights[1:]) if share <= b)
            if z + tall * 0.6 < left:
                here, way = along(line, share)
                deep = some(0.21, 0.27)
                stone = block(chance, (-wide / 2.0 + 0.008, -deep, 0.0), (wide / 2.0 - 0.008, deep, tall - 0.006), 3.5, 2)
                made.append((stone, Matrix.Translation((here.x, here.y, ground(here.y) + z)) @ Matrix.Rotation(math.atan2(way.y, way.x) + math.radians(some(-4, 4)), 4, "Z") @ Matrix.Rotation(math.radians(some(-1.5, 1.5)), 4, "X")))
            s += wide
        z += tall
    return made


def fallen(chance):
    """The stones that fell off it, half sunk into the dirt of the cracks."""
    made = []
    for x, y, turn, tilt in FALLEN:
        wide, deep, tall = chance.uniform(0.2, 0.36), chance.uniform(0.16, 0.24), chance.uniform(0.19, 0.27)
        made.append((block(chance, (-wide, -deep, 0.0), (wide, deep, tall), 4.0, 2), Matrix.Translation((x, y, ground(y) - 0.05)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")))
    return made


def flag(chance, corners, worn, top):
    """A flat stone of the path: its corners in plan, against the clock. worn: 0 as it was laid, 1 trodden hollow."""
    some, middle = chance.uniform, sum((Vector((*c, 0.0)) for c in corners), Vector()) / len(corners)
    at = [Vector((*c, 0.0)) - middle for c in corners]
    wide, high = max(p.x for p in at) - min(p.x for p in at), max(p.y for p in at) - min(p.y for p in at)
    planes = [(-Z + Vector((some(-0.05, 0.05), some(-0.05, 0.05), 0.0)), Vector((0.0, 0.0, -0.16 - some(0.0, 0.05))))]
    for a, b in zip(at, at[1:] + at[:1]):
        out = Vector((b.y - a.y, a.x - b.x, 0.0)).normalized()
        planes.append((out + Z * some(0.10, 0.25), a - out * some(0.010, 0.022)))
    rims = [chance.uniform(0.0, 360.0) for _k in range(2)]
    strokes = [(rim, some(0.05, 0.10) if worn > 0.5 else some(0.03, 0.06), some(10.0, 18.0) if worn > 0.5 else some(34.0, 48.0)) for rim in rims]
    strokes.append((chance.choice((45, 135, 225, 315)) + some(-12, 12), some(0.08, 0.16), some(34.0, 46.0)))
    lean = (some(-1.6, 1.6) * (1.3 - worn), some(-1.6, 1.6) * (1.3 - worn))
    side = masonry.Side((0.0, 0.0, 0.0), Vector((1, 0, 0)), Vector((0, 1, 0)), Z, wide, high)
    planes += side.dress(some(-0.006, 0.006) - 0.018 * worn, lean, strokes, 0.02)
    return masonry.split_off(planes), Matrix.Translation(middle + Z * top)


def path(chance):
    """The path from the gate to the houses, trodden hollow in its middle: rows of flat stones, two to four in each."""
    line = [Vector(p) for p in shape.smooth([(x, y, 0.0) for x, y in PATH], 0.3)]
    made, some, k = [], chance.uniform, 0
    rail = lambda n, side: line[n] + Vector((side * (WIDE / 2.0 + some(-0.16, 0.14)), some(-0.10, 0.10), 0.0))
    near = [rail(0, -1.0), rail(0, 1.0)]
    near[0].y = near[1].y = -4.02                                    # the first ones lie against the pier's back
    while k < len(line) - 2:
        step = chance.choice((2, 2, 3, 3)) if k else 2
        k = min(len(line) - 1, k + step)
        far = [rail(k, -1.0), rail(k, 1.0)]
        count = chance.choice((2, 3, 3, 4))
        cuts = [0.0] + [(j + some(-0.22, 0.22)) / count for j in range(1, count)] + [1.0]
        for a, b in zip(cuts, cuts[1:]):
            worn = max(0.0, 1.0 - abs(a + b - 1.0) * 1.6)
            if worn < 0.3 and chance.random() < 0.10:
                continue                                             # one is gone, and the rock shows
            skew = some(-0.03, 0.03)
            corners = [far[0].lerp(far[1], a + skew), far[0].lerp(far[1], b + skew), near[0].lerp(near[1], b), near[0].lerp(near[1], a)]
            y = sum(c.y for c in corners) / 4.0
            made.append(flag(chance, [(c.x, c.y) for c in corners], worn, ground(y) + 0.045 + (0.06 if y > -4.6 else 0.0)))
        near = far
    return made


def build(name):
    collection = kit.start(name, reference=False)
    parts = []

    def luck(key):
        """Each part has its own chance, so that one can be changed alone."""
        return random.Random("%d %s" % (SEED, key))

    def add(made, material="stone_dark", move=None):
        parts.append(shape.put(collection, made, "rock", material, move))

    # a plain solid deep inside: no crack is open to the other side
    core = broken([((0, 1, 0), (0, -10.5, 0)), ((0, -1, 0), (0, -24.6, 0)), ((-1, 0, 0), (-24.2, 0, 0)), ((1, 0, 0), (24.2, 0, 0)), ((0, 0, 1), (0, -14, -1.6)), ((0, 0, -1), (0, 0, -31.0))])
    for piece in only_seen(rock(luck) + [core], EYES):
        add(piece)
    for one in FOOT:
        for stone, move in course(luck, *one):
            add(stone, "stone_dark", move)
    add(masonry.core((-3.6, -4.6, -3.5), (3.6, -0.85, -2.03)))
    for key, (line, heights) in PARAPET.items():
        for stone, move in parapet(luck("parapet " + key), line, heights):
            add(stone, "stone_dark", move)
    for stone, move in fallen(luck("fallen")):
        add(stone, "stone_dark", move)
    for stone, move in path(luck("path")):
        add(stone, "stone_landing", move)
    apart(parts)
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["cliff_town"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
