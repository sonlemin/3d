"""nests.py: the two nests, finished, and they move: the cracked stone in the far pier, and the old cracked slab of the town's landing.

    ../ink/light.sh timeout 900 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/nests.py -- nest_crack nest_slab
    ... -- try nest_slab      only the stones and their fall, no export: numbers, and work/nests/<name>.blend to look at

What they do in the game: a nest sobs for 40 s inside a pier. Whoever hears it has to come and hammer a wedge into the stone, six blows in 3 s; or it bursts, and
four hatchlings come out. The far pier's stone is letter c of make/look_wedge.py, picked on 2026-12-24: its face has flaked off in a shell and lies open, fresh and pale.
The town's nest lies under the landing's slab number 8 (make/landing.py): the one that always had an old crack, left of the way, nearest to where the sobbing comes from.
Until it sobs for the first time the game shows the whole stone (part "nest_stone" of far_pier and of landing); then it hides that one and shows the model made here.

Clips, 30 pictures a second:
  heave   1.2 s  (only the slab) it breaks from below, and its pieces stand up round the hole
  sob     2.0 s  one breath behind the stone: the pieces lift a few millimetres and lie down again
  shut    3.0 s  six blows, one each half second, as in the hands' "wedge_drive" and "wedge_down"; the bone "wedge" goes in with each, 25 cm in all: hang the wedge on it
  burst   2.6 s  pushed from inside at 0.10 and at 0.65 s, broken open at 1.20 s; the stones fly, fall and lie. The hatchlings start at 1.20 s
  burst_gap      the same for the far pier when the planks before it are gone: nothing holds the stones, they go down into the dark

How the stones fall is not drawn by hand: Blender's own sums for solid bodies (Bullet) let each piece fly with its weight, strike the others, the planks or the paving, and come to rest.

Real things: the shell and the bed joint as in make/look_wedge.py (benchmark stone in Hamilton Street, the broken abutment HAER PA-500-8); for the slab: pavement lifted and broken by roots
and frost, looked at only: https://commons.wikimedia.org/wiki/Category:Pavement_damaged_by_tree_roots .
Local axes. nest_crack: x right, y into the wall, z up, from the middle of the stone's face (0, 30, 1.2 on the bridge). nest_slab: x right, y toward the bridge, z up, from the middle of the slab.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bmesh
import bpy
import figure
import kit
import landing
import look_wedge as first
import numpy as np
import scanwall
from arms_moves import BLOWS
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.geometry import tessellate_polygon

FPS = kit.FPS
CUT = 8                                                          # the landing's slab over the nest
OPEN = 1.20                                                      # when it breaks open
PUSHES = ((0.10, 0.45), (0.65, 0.75), (OPEN, 0.0))               # when it is pushed from inside before that, and how strongly
FLAT = Matrix.Rotation(math.radians(-90.0), 4, "X")              # a stone in a wall, laid on its back in the floor


def soft(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------------------------------------------------------ the town's slab
def slab_corners():
    """The outline of the landing's slab 8 as one stone, and its old crack, in the landing's axes."""
    one, two = [(part, photo) for n, _k, part, _kinds, photo in landing.laid() if n == CUT]
    a, b = one[0], two[0]
    return np.concatenate([a[:6], b[1:9]]), np.array([a[5], a[6], a[7], a[0]]), one[1]


class Slab(first.Slab):
    """The landing's slab 8: x to the right, z toward the bridge, y downward."""

    def __init__(self, seed):
        self.chance, self.seed = random.Random(seed), seed
        self.corners, line, self.photo = slab_corners()
        self.middle = (self.corners.min(0) + self.corners.max(0)) / 2
        half = np.ptp(self.corners, axis=0) / 2 + 0.01
        self.xs, self.zs = np.arange(-half[0], half[0], first.STEP), np.arange(-half[1], half[1], first.STEP)
        self.x, self.z = np.meshgrid(self.xs, self.zs)
        self.whole = first.outline([tuple(c - self.middle) for c in self.corners], self.x, self.z)
        self.gap, self.old = np.full(self.x.shape, 9.0), np.zeros(self.x.shape, dtype=int)
        self.line = line - self.middle

    def rock(self, p):
        p = np.asarray(p, dtype=float).reshape(-1, 2)
        return 0.0090 + 0.0014 * (scanwall.noise(p[:, 0], p[:, 1], 0.22, self.seed) - 0.5)


def hollow(stone, home, ring, rings, dark, seed, uv_up=0.7):
    """What is behind the stone: a rough hole. `ring`: its mouth (x, z); `rings`: (how deep, how wide of the mouth, how rough) one after the other; from number `dark` on it is black."""
    made, chance = bmesh.new(), random.Random(seed)
    kinds, ring = made.faces.layers.int.new("kind"), np.array(ring, dtype=float)
    middle = ring.mean(0)
    many = []
    for deep, wide, rough in rings:
        row = []
        for k, (x, z) in enumerate(ring):
            off = 1.0 + rough * (2.0 * scanwall.noise(np.array([x * 1.7 + deep * 3.1]), np.array([z * 1.7 - deep * 2.3]), 0.13, seed)[0] - 1.0)
            spot = middle + (np.array((x, z)) - middle) * wide * off
            row.append(made.verts.new((spot[0], deep + chance.uniform(-0.25, 0.25) * rough * 0.2, spot[1])))
        many.append(row)
    n = len(ring)
    for r, (a, b) in enumerate(zip(many, many[1:])):
        for k in range(n):
            made.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))[kinds] = 2 if r >= dark else 0
    for t in tessellate_polygon([[Vector((v.co.x, v.co.z, 0)) for v in many[-1]]]):
        made.faces.new([many[-1][k] for k in t])[kinds] = 2
    thing = first.Stone.item(stone, home, made, uv_up)
    mesh = thing.data
    inward = sum((Vector(p.normal).dot(Vector((middle[0], 0.3, middle[1])) - p.center)) * p.area for p in mesh.polygons)
    if inward < 0:                                                 # one looks at it from inside
        mesh.flip_normals()
    for slot, name in enumerate(stone.skins):
        mesh.materials[slot] = kit.material("stone_dark" if slot == 0 else name)
    return thing


# ------------------------------------------------------------------------------------------------------------------ stones that fall
def fly(pieces, floors, pushers, seconds, seed, weight=2400.0, size=0.93):
    """Lets the pieces fly as solid bodies. `floors`: boxes (low, high) that hold them; `pushers`: (half sizes, [(second, place), ...]), what strikes them from behind.
    Returns for each piece where it is at each picture, as a matrix that moves it from where it lay."""
    scene, count = bpy.context.scene, int(round(seconds * FPS)) + 1
    hold = bpy.data.collections.new("fall")
    scene.collection.children.link(hold)
    if scene.rigidbody_world:
        bpy.ops.rigidbody.world_remove()
    bpy.ops.rigidbody.world_add()
    world = scene.rigidbody_world
    world.substeps_per_frame, world.solver_iterations = 40, 40
    world.point_cache.frame_start, world.point_cache.frame_end = 1, count + 2
    chance = random.Random(seed)

    def body(name, mesh, at, kind, shape_, **how):
        thing = bpy.data.objects.new(name, mesh)
        thing.location = at
        hold.objects.link(thing)
        bpy.context.view_layer.update()
        with bpy.context.temp_override(object=thing, active_object=thing, selected_objects=[thing]):
            bpy.context.view_layer.objects.active = thing
            bpy.ops.rigidbody.object_add(type=kind)
        b = thing.rigid_body
        b.collision_shape, b.use_margin, b.collision_margin = shape_, True, 0.001
        for key, value in how.items():
            setattr(b, key, value)
        return thing

    def box(name, half):
        shape_ = bmesh.new()
        bmesh.ops.create_cube(shape_, size=2.0)
        bmesh.ops.scale(shape_, vec=half, verts=shape_.verts)
        mesh = bpy.data.meshes.new(name)
        shape_.to_mesh(mesh)
        shape_.free()
        return mesh

    def back(name, half):
        """A bent back that pushes: round, so that what lies on it slides off outward."""
        shape_ = bmesh.new()
        bmesh.ops.create_icosphere(shape_, subdivisions=2, radius=1.0)
        bmesh.ops.scale(shape_, vec=half, verts=shape_.verts)
        mesh = bpy.data.meshes.new(name)
        shape_.to_mesh(mesh)
        shape_.free()
        return mesh
    for k, (low, high) in enumerate(floors):
        low, high = Vector(low), Vector(high)
        body("floor%d" % k, box("floor", (high - low) / 2), (low + high) / 2, "PASSIVE", "BOX", friction=0.85, restitution=0.12)
    for k, (half, way) in enumerate(pushers):
        thing = body("push%d" % k, back("push", half), way[0][1], "PASSIVE", "CONVEX_HULL", friction=0.3, restitution=0.0, kinematic=True)
        for t, place in way:
            thing.location = place
            thing.keyframe_insert("location", frame=1 + t * FPS)
        for curve in (c for layer in thing.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves):
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
    bodies = []
    for k, piece in enumerate(pieces):
        points = np.array([piece.matrix_world @ v.co for v in piece.data.vertices])
        middle = Vector((points.min(0) + points.max(0)) / 2)
        hull = bmesh.new()
        for p in points:
            hull.verts.new((Vector(p) - middle) * size)
        found = bmesh.ops.convex_hull(hull, input=hull.verts)
        bmesh.ops.delete(hull, geom=list({v for v in found["geom_interior"] + found["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
        mesh = bpy.data.meshes.new("hull")
        hull.to_mesh(mesh)
        mass = max(0.15, hull.calc_volume(signed=False) * weight)
        hull.free()
        bodies.append((body("stone%d" % k, mesh, middle, "ACTIVE", "CONVEX_HULL", mass=mass, friction=0.8, restitution=0.10, linear_damping=0.04, angular_damping=0.10 + 0.05 * chance.random()), middle))
    out = [[] for _p in pieces]
    for f in range(1, count + 1):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        for k, (thing, middle) in enumerate(bodies):
            now = thing.evaluated_get(graph).matrix_world.copy()
            out[k].append(now @ Matrix.Translation(-middle))
    scene.frame_set(1)
    bpy.ops.rigidbody.world_remove()
    for thing in list(hold.objects):
        bpy.data.objects.remove(thing)
    bpy.data.collections.remove(hold)
    return out


def best(hows, run, loose, good, word):
    """Tries every push and keeps the fall that lies best at the end."""
    kept = None
    for how in hows:
        flown = run(how)
        ends = [tuple(way[-1] @ middle_of(p)) for way, p in zip(flown, loose)]
        value = good(ends) - 0.5 * max(0.0, max((way[-1].to_translation() - way[-4].to_translation()).length for way in flown) * FPS / 3 - 0.15)
        if kept is None or value > kept[0]:
            kept = (value, how, flown)
    best.how = kept[1]
    print("%s: %d pushes tried, the best is %s with %.2f" % (word, len(hows), kept[1], kept[0]))
    return kept[2]


# ------------------------------------------------------------------------------------------------------------------ bones and clips
def skeleton(home, heads):
    """One bone for each head, all pointing along y with roll 0, so that a turn of the bone is a turn of the world."""
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    home.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head in {"base": Vector((0, 0, 0)), **heads}.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail, bone.roll = head, Vector(head) + Vector((0.0, 0.2 if name == "base" else 0.06, 0.0)), 0.0
        if name != "base":
            bone.parent = data.edit_bones["base"]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def write(rig, heads, name, seconds, at):
    """A clip. at(second) -> {bone: Matrix that moves it from where it rests}."""
    figure._action(rig, name)
    last = {}
    for f in range(int(round(seconds * FPS)) + 1):
        for bone, move in at(f / FPS).items():
            p, head = rig.pose.bones[bone], Vector(heads[bone])
            q = move.to_quaternion()
            if bone in last and last[bone].dot(q) < 0:
                q.negate()
            last[bone] = q
            p.location, p.rotation_quaternion = (move @ head) - head, q
            p.keyframe_insert("location", frame=f)
            p.keyframe_insert("rotation_quaternion", frame=f)


def between(a, b, t):
    """From one matrix to another; turns the short way."""
    t = max(0.0, min(1.0, t))
    qa, qb = a.to_quaternion(), b.to_quaternion()
    if qa.dot(qb) < 0:
        qb.negate()
    return Matrix.Translation(a.to_translation().lerp(b.to_translation(), t)) @ qa.slerp(qb, t).to_matrix().to_4x4()


def about(spot, turn, push=(0, 0, 0)):
    spot = Vector(spot)
    return Matrix.Translation(spot + Vector(push)) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4() @ Matrix.Translation(-spot)


def driven(t):
    """How far the wedge is in at a second: a step with each blow, and it takes two pictures for it."""
    return sum(step * soft((t - 0.5 * (n + 1) + 0.034) / 0.067) for n, step in enumerate(BLOWS))


def finish(name, home, rest, loose, heads, rig, clips):
    """Joins, weighs, exports and checks."""
    for k, piece in enumerate(loose):
        group = piece.vertex_groups.new(name="stone_%d" % (k + 1))
        group.add(range(len(piece.data.vertices)), 1.0, "REPLACE")
    whole, moving = kit.join(rest, name), kit.join(loose, "loose")
    moving.modifiers.new("rig", "ARMATURE").object = rig
    moving.parent = rig
    for clip, (seconds, at) in clips.items():
        write(rig, heads, clip, seconds, at)
    for bone in rig.pose.bones:
        bone.location, bone.rotation_quaternion = (0, 0, 0), Quaternion()
    count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("%s: %d triangles, %d of them loose in %d stones, %d bones" % (name, count(whole) + count(moving), count(moving), len(loose), len(heads) + 1))
    if "try" in sys.argv:
        (kit.WORK / "nests").mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / "nests" / (name + ".blend")), copy=True)
        return True
    kit.export(name)
    return kit.check(name)


def middle_of(piece):
    spots = np.array([piece.matrix_world @ v.co for v in piece.data.vertices])
    return Vector((spots.min(0) + spots.max(0)) / 2)


# ------------------------------------------------------------------------------------------------------------------ the far pier
def nest_crack():
    name = "nest_crack"
    home = kit.start(name, reference=False)
    s, rest, loose, (x, z) = first.stone_c(home)
    loose, rest = loose + rest[-2:], rest[:-2]                    # the masons' two old wedges drop out with the stones
    mouth = [(-0.335, -0.425), (-0.355, -0.34), (-0.312, -0.24), (-0.362, -0.10), (-0.315, 0.035), (-0.205, 0.100), (-0.135, 0.192), (-0.010, 0.175), (0.065, 0.085), (0.180, 0.098), (0.260, 0.015),
             (0.232, -0.10), (0.310, -0.19), (0.286, -0.31), (0.345, -0.38), (0.325, -0.425), (0.16, -0.430), (0.0, -0.432), (-0.17, -0.430)]
    rest.append(hollow(s, home, mouth, [(0.050, 1.02, 0.03), (0.140, 1.05, 0.10), (0.250, 0.98, 0.16), (0.360, 0.86, 0.20), (0.470, 0.70, 0.20), (0.570, 0.48, 0.15)], 3, 3))
    heads = {"stone_%d" % (k + 1): middle_of(p) for k, p in enumerate(loose)}
    heads["wedge"] = Vector((x, first.SET - first.FACE, z))
    rig = skeleton(home, heads)
    planks = [((-2.5, y - 0.25, -1.28), (2.5, y + 0.25, -1.2)) for y in (-0.3125, -0.9375, -1.5625, -2.1875, -2.8125, -3.4375, -4.0625, -4.6875)]      # those of section 1; the wall is y 0
    wall = [((-3.0, 0.02, -1.6), (3.0, 0.5, first.BED)), ((-3.0, 0.02, 0.23), (3.0, 0.5, 1.2)), ((-3.0, 0.02, first.BED), (-0.40, 0.5, 0.23)), ((0.38, 0.02, first.BED), (3.0, 0.5, 0.23))]

    def strikes(fast, wide, lift):
        """Three shoves from behind, one after the other: how fast (m/s), how wide apart, how much of it goes up."""
        out = []
        for x, z, late, half in ((-0.17, -0.25, 0.0, (0.15, 0.08, 0.13)), (0.15, -0.20, 0.03, (0.15, 0.08, 0.15)), (-0.04, 0.04, 0.015, (0.13, 0.07, 0.09))):
            start, end = 0.33 + late * fast, -0.24
            there = (start - end) / fast
            out.append((half, [(0.0, (x, start, z)), (there, (x * wide, end, z + lift)), (there + 0.10, (x * wide, 0.9, z + lift))]))
        return out

    def good(ends):
        """The stones should lie on the deck, not far, and leave the middle free, where the hatchlings come."""
        on = [e for e in ends if e[1] < -0.35]
        far = max(-e[1] for e in ends)
        way = sum(1 for e in on if abs(e[0]) < 0.40)
        return len(on) - 1.0 * way - 2.0 * max(0.0, far - 2.3) - 2.0 * max(0.0, max(abs(e[0]) for e in ends) - 1.9)
    hows = [(fast, wide, lift) for fast in (2.6, 3.2, 3.8) for wide in (1.0, 1.6, 2.2) for lift in (0.02, 0.07)]
    falls = {"burst": best(hows, lambda how: fly(loose, planks + wall, strikes(*how), 2.6 - OPEN, 5), loose, good, "crack")}
    falls["burst_gap"] = fly(loose, wall, strikes(*best.how), 2.6 - OPEN, 5)
    return finish(name, home, rest, loose, heads, rig, moves(loose, heads, falls, {k: Matrix() for k in heads}, outward=Vector((0, -1, 0)), wedge_way=Vector((0, 1, 0))))


# ------------------------------------------------------------------------------------------------------------------ the town's landing
def nest_slab():
    name = "nest_slab"
    home = kit.start(name, reference=False)
    s = Slab(6)
    half = np.ptp(s.corners, axis=0) / 2
    w, d = half + 0.02
    line = [(*p, 0.0045) for p in s.line]
    s.crack([(line[0][0] * 1.03, line[0][1], 0.004)] + line[1:-1] + [(line[-1][0] * 1.03, line[-1][1], 0.004)], rough=0.006, step=0.040, old=1)
    s.crack([(0.0, 0.0, 0.0100), (-0.11, 0.045, 0.0085), (-0.21, 0.015, 0.0070), (-w, 0.09, 0.0060)], rough=0.011)
    s.crack([(0.0, 0.0, 0.0100), (0.12, 0.060, 0.0085), (0.20, 0.045, 0.0070), (w, 0.15, 0.0060)], rough=0.011)
    s.crack([(0.02, 0.01, 0.0090), (-0.03, 0.17, 0.0075), (0.045, 0.35, 0.0060), (-0.02, 0.50, 0.0052), (0.04, d, 0.0050)], rough=0.012)
    s.crack([(0.0, 0.0, 0.0100), (0.065, -0.15, 0.0080), (0.030, -0.29, 0.0070), (0.115, -0.44, 0.0060), (0.08, -d, 0.0050)], rough=0.012)
    s.crack([(0.050, -0.19, 0.0070), (-0.10, -0.25, 0.0062), (-0.19, -0.215, 0.0055), (-w, -0.31, 0.0050)], rough=0.011)
    s.crack([(0.035, 0.31, 0.0065), (0.14, 0.36, 0.0058), (w, 0.33, 0.0050)], rough=0.010)
    long, wide = first.SLOT["c"]
    s.hole([(-long / 2, -wide / 2), (long / 2, -wide / 2), (long / 2 - 0.004, wide / 2), (-long / 2 + 0.003, wide / 2)])
    flakes = ((0.0, 0.0, 0.14, 0.030), (-0.21, 0.015, 0.06, 0.026), (0.045, 0.35, 0.07, 0.028), (0.20, 0.045, 0.06, 0.026), (0.035, -0.29, 0.07, 0.030))
    loose, up = [], {}
    for k, (mask, (x, z)) in enumerate(s.broken()):
        piece = s.piece(home, mask, deep=0.052 + 0.0013 * (k * 7 % 10), apart=0.10, off=0.0034, flakes=flakes, bare=0.012)
        far = math.hypot(x, z)
        over = min(2.2, 0.9 * min(half[0] / max(abs(x), 1e-3), half[1] / max(abs(z), 1e-3)))      # it leans on the slab's edge, there
        lift = s.chance.uniform(20.0, 26.0) if far < 0.36 else s.chance.uniform(9.0, 12.0)
        # said in the floor's own axes: x right, y toward the bridge, z up
        up["stone_%d" % (k + 1)] = about((x * over, z * over, -0.03), (lift * z / far, -lift * x / far, s.chance.uniform(-2.5, 2.5)), (0, 0, 0.004))
        piece.data.transform(FLAT)
        loose.append(piece)
    ring = [tuple(c - s.middle) for c in s.corners]              # the sides of the slabs round it, the ledge on which it lay, and below that the rough hole
    pit = hollow(s, home, ring, [(0.0030, 1.006, 0.0), (0.066, 1.002, 0.0), (0.072, 0.955, 0.02), (0.118, 0.940, 0.06), (0.190, 0.955, 0.10), (0.270, 0.92, 0.12), (0.365, 0.85, 0.12)], 4, 8)
    pit.data.transform(FLAT)
    heads = {"stone_%d" % (k + 1): middle_of(p) for k, p in enumerate(loose)}
    heads["wedge"] = Vector((0.0, 0.0, 0.07))
    rig = skeleton(home, heads)
    def floors(room):
        """The paving round it: a little wider than the hole, or the leaning pieces would be stuck in it at the start; and the pit's bottom."""
        r = half + room
        return [((-3.0, -3.0, -0.45), (-r[0], 3.0, 0.0)), ((r[0], -3.0, -0.45), (3.0, 3.0, 0.0)), ((-r[0], r[1], -0.45), (r[0], 3.0, 0.0)), ((-r[0], -3.0, -0.45), (r[0], -r[1], 0.0)),
                ((-1.0, -1.0, -0.42), (1.0, 1.0, -0.36))]

    def strikes(fast, wide, over):
        """Two backs that come up one after the other: how fast (m/s), how wide, how far over the floor."""
        out = []
        for x, y, late in ((0.03, -0.24, 0.0), (-0.03, 0.22, 0.04)):
            low = -0.30 - late * fast
            top = low + 0.02
            up_ = late + (over - top) / fast
            out.append(((wide, wide * 1.35, 0.18), [(0.0, (x, y, low)), (up_, (x, y, over)), (up_ + 0.12, (x, y, over - 0.02)), (up_ + 0.65, (x, y, -0.66))]))
        return out
    for piece, key in zip(loose, heads):                         # they fly from where they stand, heaved
        piece.matrix_world = up[key]
    bpy.context.view_layer.update()

    def good(ends):
        """The more stones lie beside the hole the better; none far away, and few in the hatchlings' way, which goes to the town."""
        beside = [e for e in ends if e[2] > -0.03 and (abs(e[0]) > half[0] - 0.05 or abs(e[1]) > half[1] - 0.05)]
        far = max(math.hypot(e[0], e[1]) for e in ends)
        way = sum(1 for e in beside if abs(e[0]) < 0.34 and e[1] < 0)
        return len(beside) - 1.5 * way - 3.0 * max(0.0, far - 1.35)
    still = fly(loose, floors(0.045), [], 0.2, 9, size=0.62)
    print("slab: without a push the quickest piece moves at %.2f m/s after 0.1 s (falling alone gives 1.0)" % max((w[3] @ middle_of(q) - w[2] @ middle_of(q)).length * FPS for w, q in zip(still, loose)))
    hows = [(fast, wide, over, seed, size, room) for fast in (2.2, 2.6, 3.0) for wide in (0.13, 0.17, 0.21) for over in (0.05, 0.11) for seed in (9, 10) for size in (0.56, 0.64) for room in (0.045, 0.09)]
    flown = best(hows, lambda how: fly(loose, floors(how[5]), strikes(*how[:3]), 2.6 - OPEN, how[3], size=how[4]), loose, good, "slab")
    for piece in loose:
        piece.matrix_world = Matrix()
    bpy.context.view_layer.update()
    falls = {"burst": [[m @ up["stone_%d" % (k + 1)] for m in way] for k, way in enumerate(flown)]}
    return finish(name, home, [pit], loose, heads, rig, moves(loose, heads, falls, {**up, "wedge": Matrix()}, outward=Vector((0, 0, 1)), wedge_way=Vector((0, 0, -1)), heave=True))


def moves(loose, heads, falls, waits, outward, wedge_way, heave=False):
    """The clips of a nest. `falls`: how the stones fly from the moment it opens; `waits`: how each stands while the nest sobs; `outward`: out of the pier."""
    chance = random.Random(21)
    names = ["stone_%d" % (k + 1) for k in range(len(loose))]
    how = {n: (chance.uniform(0.6, 1.3), chance.uniform(-0.05, 0.05), Vector([chance.uniform(-1, 1) for _i in range(3)])) for n in names}      # how much of a push it gets, how late, how it tilts

    def pushed(n, much, tilt=1.0):
        """Moved outward by so many metres, and tilted a little about its own middle."""
        share, _late, axis = how[n]
        spot = waits[n] @ heads[n]
        return about(spot, axis * (much * share * 110.0 * tilt), outward * (much * share)) @ waits[n]

    def sob(t):
        out = {}
        for n in names:
            late = how[n][1]
            breath = soft((t - 0.10 - late) / 0.55) * (1.0 - soft((t - 0.95 - late) / 0.90))
            out[n] = pushed(n, 0.0050 * breath)
        return out

    def rise(t):
        """The slab breaks from below: a knock, and then all of it stands up, the middle first."""
        out = {}
        for n in names:
            late = 0.18 + 0.5 * math.hypot(heads[n][0], heads[n][1]) + abs(how[n][1])
            knock = 0.10 * soft(t / 0.05) * (1.0 - 0.6 * soft((t - 0.05) / 0.10))
            now = max(knock, soft((t - late) / 0.42) * 1.10 - 0.10 * soft((t - late - 0.42) / 0.16))
            out[n] = between(Matrix(), waits[n], min(1.0, now)) if now <= 1.0 else pushed(n, 0.004 * (now - 1.0) / 0.10)
        return out

    def shut(t):
        """The wedge goes in: with each blow the stones jump, and jam. The heaved ones are driven down a part of the way."""
        far = driven(t) / sum(BLOWS)
        out = {"wedge": Matrix.Translation(wedge_way * driven(t))}
        for n in names:
            beat = sum(math.exp(-max(0.0, t - 0.5 * (k + 1)) / 0.050) * (1.0 if t >= 0.5 * (k + 1) - 1e-6 else 0.0) for k in range(len(BLOWS)))
            jump = pushed(n, 0.0045 * beat - 0.0015 * far)
            out[n] = between(jump, Matrix(), 0.42 * far) if heave else jump
        return out

    def broken(flown):
        def at(t):
            out = {}
            for k, n in enumerate(names):
                if t >= OPEN - 1e-6:
                    now = (t - OPEN) * FPS
                    a = min(len(flown[k]) - 1, int(now + 1e-6))
                    b = min(len(flown[k]) - 1, a + 1)
                    out[n] = between(flown[k][a], flown[k][b], min(1.0, now - a) if b > a else 0.0)
                else:
                    much = 0.0
                    for start, strong in PUSHES[:-1]:
                        much += strong * soft((t - start - max(0.0, how[n][1])) / 0.07) * (1.0 - 0.75 * soft((t - start - 0.09) / 0.30))
                    out[n] = pushed(n, 0.011 * much)
            return out
        return at
    clips = {"heave": (1.2, rise)} if heave else {}
    clips.update({"sob": (2.0, sob), "shut": (3.0, shut)}, **{key: (2.6, broken(flown)) for key, flown in falls.items()})
    for key, flown in falls.items():
        spots = np.array([[tuple(m @ Vector(heads[n])) for m in flown[k]] for k, n in enumerate(names)])
        speed = np.linalg.norm(np.diff(spots, axis=1), axis=2) * FPS
        print("%s: the fastest %.1f m/s, at rest at the end below %.2f m/s, highest %.2f m, farthest %.2f m from the middle" % (key, speed.max(), speed[:, -3:].max(), spots[:, :, 2].max(), np.hypot(spots[:, -1, 0], spots[:, -1, 1]).max()))
        print("    they end at " + ", ".join("(%.2f %.2f %.2f)" % tuple(e) for e in spots[:, -1]))
    return clips


# ------------------------------------------------------------------------------------------------------------------ at night
def places():
    """Where the two nests stand on the bridge."""
    corners = slab_corners()[0]
    return {"nest_crack": (0.0, 30.0, 1.2), "nest_slab": (*((corners.min(0) + corners.max(0)) / 2 - (0.0, 2.0)), 0.0)}


SPOT = places()


def awake(name, clip, second, wedge=None):
    """A nest in its place on the bridge, in a moment of a clip; the whole stone that lay there is gone. `wedge`: the model that stands in it."""
    import night
    home = bpy.context.scene.collection
    for item in [o for o in bpy.data.objects if o.name.startswith("nest_stone") and (o.matrix_world.translation.y > 10) == (name == "nest_crack")]:
        bpy.data.objects.remove(item)
    nest = night.Figure(home, name, 0.0, pale=False)
    nest.hold(clip, second)
    nest.root.location = SPOT[name]
    if wedge:
        gone = driven(second) if clip == "shut" else 0.0
        x, z = first.WHERE["c"]
        if name == "nest_crack":
            at = Matrix.Translation((x, first.SET + gone, z))
        else:
            at = Matrix.Translation(Vector(SPOT[name]) + Vector((0.0, 0.008 - first.SLOT["c"][1] / 2, 0.07 - gone))) @ FLAT
        night.stand(home, wedge, at)
    return nest


def at_night(k):
    """The pictures of the group "nests" in make/look_night.py."""
    import night
    if k == 0:                                                   # the far pier breaks open, and they come
        awake("nest_crack", "burst", 1.48)
        child(night, (0.05, 29.0, 0.20), "burst", 0.34)          # the clip comes out of a wall 1 m behind where it ends
    elif k in (1, 2):                                            # the town's nest sobs: from the bridge's end, and with the wedge half in
        awake("nest_slab", *(("sob", 0.65), ("shut", 1.60))[k - 1], wedge=("wedge" if k == 2 else None))
    else:
        awake("nest_slab", "burst", 1.50)
        if "burst_up" in night.clips("hatchling_d"):
            for x, y, late in ((-0.13, 0.20, 0.62), (0.12, -0.15, 0.40)):
                child(night, (SPOT["nest_slab"][0] + x, SPOT["nest_slab"][1] + y - 1.0, 0.0), "burst_up", late)


def child(night, spot, clip, second):
    figure_ = night.Figure(bpy.context.scene.collection, "hatchling", 0.0)
    figure_.hold(clip, second)
    figure_.root.location = spot


if __name__ == "__main__":
    words = [w for w in sys.argv[sys.argv.index("--") + 1:] if w != "try"]
    good = True
    for word in words or ["nest_crack", "nest_slab"]:
        good = {"nest_crack": nest_crack, "nest_slab": nest_slab}[word]() and good
    sys.exit(0 if good else 1)
