"""A film of the bridge at night, as the warden sees it: some shots of a few seconds, drawn by Blender from make/night.py.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/film.py -- plain:climb:1.0,4.2,9.0
                                     moments of a shot as plain shapes, in half a minute: do they move, does the eye follow. Begin here
    ... -- plain:bait:2.9,3.4:-7.5,14.5,1.6>0,17.6,1      the same from beside: from where to where one looks
    ... -- at:climb:1.0,4.2          moments in full, with the finish, in work/film/at_climb/; sheet:climb:12 gives twelve small ones
    ... -- frames:climb:1:379        draws the pictures of a shot into work/film/climb/, 5 s each; then tools/cut_film.py joins them
    ... -- sound:climb               only the list of its sounds, for tools/cut_film.py, when a sound was moved and no picture
    ... -- give:climb                scene/climb.blend with small textures beside it, to be opened by hand (tools/small.py first)

The shots are in SHOTS: town, climb, bait, drop, log, nest, home. 24 pictures a second. The eye never bobs, as in the game. Every move of the dead is a clip of their model. Each of them is announced as
the game does it (GDD, Game Mechanics 1), with the sizes of game/watch/night/cue_views.gd: a rail's rope shakes for one from below, the
fog overhead swirls for one from above, dust falls from a pier's stones for one inside, and the lantern's flame leans toward the cry.
"""
import bisect
import json
import math
import os
import pathlib
import random
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import ink
import kit
import night
from mathutils import Matrix, Vector
from night import FPS, Figure, folder, frame

FILM = kit.WORK / "film"
EYE = 1.6
G = 9.81


def smooth(points, t):
    """A calm run through [(second, number, number, ...)] : it has the mean speed at each point and stands still at both ends."""
    times = [p[0] for p in points]
    if t <= times[0]:
        return list(points[0][1:])
    if t >= times[-1]:
        return list(points[-1][1:])
    k = bisect.bisect_right(times, t) - 1
    a, b = points[k], points[k + 1]
    wide = b[0] - a[0]
    u, out = (t - a[0]) / wide, []
    for i in range(1, len(a)):
        def speed(j):
            if j == 0 or j == len(points) - 1:
                return 0.0
            before, after = (points[j][i] - points[j - 1][i]) / (points[j][0] - points[j - 1][0]), (points[j + 1][i] - points[j][i]) / (points[j + 1][0] - points[j][0])
            return 0.0 if before * after <= 0.0 else 2.0 * before * after / (before + after)      # never runs past a point
        m, n = speed(k) * wide, speed(k + 1) * wide
        out.append((2 * u ** 3 - 3 * u * u + 1) * a[i] + (u ** 3 - 2 * u * u + u) * m + (3 * u * u - 2 * u ** 3) * b[i] + (u ** 3 - u * u) * n)
    return out


class Shot:
    """A world, the eye's way through it, and who else is there."""

    def __init__(self, seconds, mood="black", **about):
        self.world, self.seconds, self.steps, self.sounds = night.World(mood, **about), seconds, [], []
        night.alive(self.world)
        self.world.scene.frame_end = int(round(seconds * FPS))
        self.dead = folder(self.world.scene, "the dead")

    def eye(self, *points):
        """points: (second, x, y, turn, tilt): the feet; turn 0 looks at the far pier, 90 to the left; tilt is up. Metres and degrees."""
        world, last = self.world, int(round(self.seconds * FPS)) + 1
        lamp = world.night.lamps["lantern"]
        world.eye.rotation_mode = "XYZ"
        for f in range(1, last + 1):
            x, y, turn, tilt = smooth(points, (f - 1) / FPS)
            world.eye.location, world.eye.rotation_euler = (x, y, EYE), (math.radians(90.0 + tilt), 0.0, math.radians(turn))
            lamp.location = (x, y, night.CARRIED["at"][2])
            for item, path in ((world.eye, "location"), (world.eye, "rotation_euler"), (lamp, "location")):
                item.keyframe_insert(data_path=path, frame=f)
        self.steps.append((lambda t: smooth(points, t)[1], 0.005))
        self.look = lambda t: smooth(points, t)
        night.carry(world)
        return self

    def hands(self, *moves):
        """What the warden's hands do (after eye()): (second, clip, clip ...), one clip after the other from that second on; (clip, seconds) plays only so much
        of it. Before, between and after they rest and breathe. Needs arms with clips (ARMS=<model>): with the plain hand of make/real_hand.py nothing happens."""
        both = getattr(self.world, "hands", None)
        if both is None or "idle-loop" not in both.clips:
            return
        for strip in list(both.track.strips):                      # the one moment in which hands.take() has set them
            both.track.strips.remove(strip)
        breath, free = both.length("idle-loop"), None
        for second, *clips in moves:
            clips = [clip if isinstance(clip, tuple) else (clip, None) for clip in clips]
            if free is None:                                       # breathes so that it is just at its beginning when the first move starts
                many = math.ceil(second / breath) + 1
                both.play(second - breath * many, ("idle-loop", breath * many))
                end = both.play(second, *clips)
            else:
                end = both.play(second, *clips, into=0.12)
            free = both.play(end + 0.06, ("idle-loop", breath * 8), into=0.38)

    def lead(self, last, sides, way):
        """The far ends of the hauled ropes go with the thing they are tied to: from second `last` + 0.10 to + 0.45 by `way` (metres, x outward), the middle of
        each leg half as far. The game does the same."""
        rig = next((o for o in bpy.data.objects if o.type == "ARMATURE" and "haul_far.L" in o.data.bones), None)
        if rig is None:
            return
        for side in sides:
            for part, share in (("far", 1.0), ("mid", 0.5)):
                goal = bpy.data.objects.new("lead " + part + side, None)
                bpy.context.scene.collection.objects.link(goal)
                for f in range(int(last * FPS), int((last + 0.8) * FPS) + 2):
                    go = smooth([(last, 0.0), (last + 0.10, 0.0), (last + 0.45, 1.0), (last + 2.0, 1.0)], (f - 1) / FPS)[0] * share
                    goal.location = ((-1.0 if side == ".L" else 1.0) * way[0] * go, way[1] * go, way[2] * go)
                    goal.keyframe_insert(data_path="location", frame=f)
                tie = rig.pose.bones["haul_" + part + side].constraints.new("COPY_LOCATION")
                tie.target, tie.use_offset = goal, True

    def tied_to(self, other, bone):
        """The far end of the left hauled rope is where the other's line is (a bone of its rig), the middle halfway to the hand."""
        rig = next((o for o in bpy.data.objects if o.type == "ARMATURE" and "haul_far.L" in o.data.bones), None)
        if rig is None:
            return
        for name, goal, sub, much in (("haul_far.L", other.rig, bone, 1.0), ("haul_mid.L", rig, "haul_fist.L", 1.0), ("haul_mid.L", other.rig, bone, 0.5)):
            tie = rig.pose.bones[name].constraints.new("COPY_LOCATION")
            tie.target, tie.subtarget, tie.influence = goal, sub, much
        for name, inward in (("haul_slack.L", 0.40), ("haul_end.L", 0.80)):                  # the loose end lies on the planks to the right, out of the picture
            goal = bpy.data.objects.new("inward " + name, None)
            bpy.context.scene.collection.objects.link(goal)
            goal.location = (inward, 0.0, 0.0)
            tie = rig.pose.bones[name].constraints.new("COPY_LOCATION")
            tie.target, tie.use_offset = goal, True

    def let_fall(self, second, stay, sides=(".L", ".R"), deck=0.02):
        """The hand lets go of the hauled ropes at `second`: they fall on to the planks and lie there for `stay` seconds, until the eye has left them. Without
        this they would shrink away on the way back to the resting pose."""
        rig = next((o for o in bpy.data.objects if o.type == "ARMATURE" and "haul_far.L" in o.data.bones), None)
        if rig is None:
            return
        first = int(round(frame(second)))
        bpy.context.scene.frame_set(first)
        bpy.context.view_layer.update()
        real = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
        there = {b.name: real.matrix_world @ b.matrix for b in real.pose.bones if b.name.startswith("haul_") and b.name.endswith(sides)}
        for name, matrix in there.items():
            goal = bpy.data.objects.new("falls " + name, None)
            bpy.context.scene.collection.objects.link(goal)
            goal.rotation_mode = "QUATERNION"
            spot, goal.rotation_quaternion, goal.scale = matrix.decompose()
            for f in range(first, first + int(stay * FPS) + 2):
                goal.location = (spot.x, spot.y, max(min(deck, spot.z), spot.z - 4.905 * ((f - first) / FPS) ** 2))
                goal.keyframe_insert(data_path="location", frame=f)
            tie = rig.pose.bones[name].constraints.new("COPY_TRANSFORMS")
            tie.target = goal
            for f, much in ((first - 1, 0.0), (first, 1.0)):                               # from one picture to the next
                tie.influence = much
                tie.keyframe_insert(data_path="influence", frame=f)
        for item in self.world.hands.body:
            if item.name.startswith("haul_rope"):
                for f, gone in ((first, item.hide_render), (first + int(stay * FPS), True)):
                    item.hide_render = item.hide_viewport = gone
                    item.keyframe_insert(data_path="hide_render", frame=f)
                    item.keyframe_insert(data_path="hide_viewport", frame=f)

    def sound(self, name, start, place, loud=0.0):
        """A sound of the game (game/audio/watch/) or one that tools/cut_film.py makes ("crack", "stone", "thump", "knock0" to "knock4"; for the traps "peg", "chop",
        "jerk", "swish", "creak0" and on), from `place` (x, y); `loud` in dB. cut_film.py mixes them."""
        self.sounds.append((name, start, place, loud))

    def steps_of(self, points, start, stop, beat=0.55, loud=-15.0):
        """The sound of someone's feet on the planks: points (second, x, y, ...) are their way, `beat` the time from step to step."""
        times, t, k = [p[0] for p in points], start, 0
        while t < stop:
            j = min(max(bisect.bisect_right(times, t) - 1, 0), len(points) - 2)
            a, b = points[j], points[j + 1]
            share = min(1.0, max(0.0, (t - a[0]) / (b[0] - a[0])))
            self.sound("knock%d" % (k * 7 % 5), t, (a[1] + (b[1] - a[1]) * share, a[2] + (b[2] - a[2]) * share), loud - 1.5 * (k % 2))
            t, k = t + beat, k + 1

    def told(self, name):
        """What tools/cut_film.py has to know of a shot: where the eye is in each picture, and the sounds."""
        FILM.mkdir(parents=True, exist_ok=True)
        eye = [[round(v, 4) for v in self.look((f - 1) / FPS)[:3]] for f in range(1, self.world.scene.frame_end + 1)]
        (FILM / (name + ".json")).write_text(json.dumps({"eye": eye, "sounds": self.sounds}))

    def shake(self, section, side, start, stop):
        """The rope of one rail shakes: someone below it whispers. `side`: L or R."""
        for item in self.world.bridge.boxed["S%d_Rail%s" % (section, side)]:
            night.sway(item, [(0.0, 0.0), (start, 0.0), (start + 0.35, night.SHAKE[0]), (stop - 0.6, night.SHAKE[0]), (stop, 0.0)])

    def hook(self, x, y, start):
        """A hook over a rail's rope and the line that hangs from it, from `start` on."""
        side = 1.0 if x > 0 else -1.0
        new = night.stand(self.dead, "hook_b", Matrix.Translation((x, y, 1.04)) @ Matrix.Rotation(0.0 if x > 0 else math.pi, 4, "Z"))
        for k in range(6):
            new += night.stand(self.dead, "hook_line", Matrix.Translation((x + 0.05 * side, y, 1.0 - k)))
        for item in new:
            for f, gone in ((0, True), (int(frame(start)), False)):
                item.hide_render = item.hide_viewport = gone
                item.keyframe_insert(data_path="hide_render", frame=f)
                item.keyframe_insert(data_path="hide_viewport", frame=f)

    def lean(self, *cries):
        """cries: (start, stop, (x, y)). The flame leans toward a cry inside its light for as long as it sounds."""
        flame, last = self.world.flame, int(round(self.seconds * FPS)) + 1
        flame.rotation_mode = "QUATERNION"
        now = Vector((0.0, 0.0))
        for f in range(1, last + 1):
            t = (f - 1) / FPS
            x, y, turn, _tilt = self.look(t)
            want = Vector((0.0, 0.0))
            for start, stop, spot in cries:
                if start <= t <= stop:
                    way = Vector((spot[0] - x, spot[1] - y)).normalized()
                    a = math.radians(turn + 17.0)                                       # the eye's turn, and the lantern's in the hand
                    want = Vector((way.x * math.cos(a) + way.y * math.sin(a), -way.x * math.sin(a) + way.y * math.cos(a)))
            now = now.lerp(want, 0.18)                                                   # the game eases it by 0.15 a tick
            angle = math.radians(35.0) * min(1.0, now.length)
            axis = Vector((-now.y, now.x, 0.0)).normalized() if now.length > 1e-4 else Vector((1, 0, 0))
            flame.rotation_quaternion = Matrix.Rotation(angle, 3, axis).to_quaternion()
            flame.keyframe_insert(data_path="rotation_quaternion", frame=f)

    def swirl(self, spot, start, stop, seed=2):
        """The fog over a section turns in a ring, once in five seconds, 2.4 m over the head: someone circles above it."""
        chance = random.Random(seed)
        for layer, (radius, high, speed) in enumerate(((1.55, 2.75, 0.20), (2.15, 3.25, 0.17), (2.85, 3.95, 0.14))):
            shares, many = (0.05, 0.25, 0.45, 0.65, 0.85, 1.0), 28
            points = [(math.cos(math.tau * k / many) * radius * r, math.sin(math.tau * k / many) * radius * r, 0.22 * radius * r * r) for r in shares for k in range(many)]
            mesh = bpy.data.meshes.new("swirl")
            mesh.from_pydata(points, [], [(j * many + k, j * many + (k + 1) % many, (j + 1) * many + (k + 1) % many, (j + 1) * many + k) for j in range(len(shares) - 1) for k in range(many)])
            layer_uv = mesh.uv_layers.new(name="card")
            for loop in mesh.loops:
                x, y, _z = points[loop.vertex_index]
                layer_uv.data[loop.index].uv = (x / radius * 0.5 + 0.5, y / radius * 0.5 + 0.5)
            mesh.materials.append(ink.swirl())
            disc = bpy.data.objects.new("swirl", mesh)            # its origin in its middle, or it is drawn in the wrong order
            disc.location, disc.rotation_euler = (spot[0], spot[1], high), (math.radians(chance.uniform(-5.0, 5.0)), math.radians(chance.uniform(-5.0, 5.0)), 0.0)
            self.dead.objects.link(disc)
            disc["seed"], disc["speed"], late = chance.uniform(0.0, 40.0), speed, 0.35 * layer
            keys = [(start + late, 0.0), (start + late + 1.0, 1.0), (stop, 1.0), (stop + 0.5, 0.0)]
            for second, value in ([(0.0, 0.0)] if start + late > 0.0 else []) + keys:      # fog that turns before the shot begins is there from its first picture
                disc["fades"] = value
                disc.keyframe_insert(data_path='["fades"]', frame=frame(second))

    def trickle(self, start, stop, y=29.9, top=3.0, many=12, step=0.4, seed=6):
        """Dust and crumbs fall from the top of a pier's wall: a nest sobs inside. The far pier, if nothing else is said."""
        chance = random.Random(seed)
        for k in range(many):
            x, wide = (k - (many - 1) / 2.0) * step + chance.uniform(-0.1, 0.1), chance.uniform(0.16, 0.26)
            card = ink.card("trickle", [(x - wide, y - 0.02 * (k % 3), 0.0), (x + wide, y - 0.02 * (k % 3), 0.0), (x + wide, y, top), (x - wide, y, top)], ink.trickle(top))
            self.dead.objects.link(card)
            card["seed"] = chance.uniform(0.0, 9.0)
            late = chance.uniform(0.0, 0.7)
            for second, value in ((0.0, 0.0), (start + late, 0.0), (start + late + 0.4, 1.0), (stop - 0.2, 1.0), (stop + 0.6, 0.0)) if start > 0 else ((0.0, 1.0), (stop - 0.2, 1.0), (stop + 0.6, 0.0)):
                card["fades"] = value
                card.keyframe_insert(data_path='["fades"]', frame=frame(second))
        stone = next(m for item in self.world.bridge.parts["far_pier"][0] for m in item.data.materials)
        for k in range(46):
            r = chance.uniform(0.006, 0.022)
            mesh = bpy.data.meshes.new("crumb")
            mesh.from_pydata([(r * chance.uniform(.6, 1.2) * a, r * chance.uniform(.6, 1.2) * b, r * chance.uniform(.6, 1.2) * c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [],
                             [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
            u, v = chance.uniform(0, 4), chance.uniform(0, 4)
            for name in ("UVMap", "metres"):
                layer = mesh.uv_layers.new(name=name)
                for loop in mesh.loops:
                    a, b, c = mesh.vertices[loop.vertex_index].co
                    layer.data[loop.index].uv = (u + a + c, v + b)
            mesh.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", [1.0] * 6)
            mesh.materials.append(stone)
            crumb = bpy.data.objects.new("crumb", mesh)
            self.dead.objects.link(crumb)
            t0, x, off = chance.uniform(max(0.0, start), stop), chance.uniform(-2.3, 2.3), chance.uniform(0.0, 0.10)
            fall = math.sqrt(2.0 * (top - r) / G)
            out, spin = chance.uniform(0.05, 0.45), [chance.uniform(-9, 9) for _k in range(3)]
            first = int(frame(t0))
            for f in range(first, first + int((fall + 0.42) * FPS) + 2):                    # it falls, hops once and lies
                t = (f - first) / FPS
                if t < fall:
                    at, turn = (x, y - off, top - 0.5 * G * t * t), t
                else:
                    u2 = min(t - fall, 0.40)
                    at, turn = (x + 0.10 * spin[0] / 9.0 * u2 / 0.4, y - off - out * u2 / 0.4, r * 0.7 + max(0.0, 1.96 * u2 - 0.5 * G * u2 * u2)), fall + u2
                crumb.location, crumb.rotation_euler = at, [s * turn for s in spin]
                crumb.keyframe_insert(data_path="location", frame=f)
                crumb.keyframe_insert(data_path="rotation_euler", frame=f)
            for f, gone in ((1, first > 1), (first, False)):
                crumb.hide_render = crumb.hide_viewport = gone
                crumb.keyframe_insert(data_path="hide_render", frame=f)
                crumb.keyframe_insert(data_path="hide_viewport", frame=f)

    def crumbs(self, second, spots, many=22, seed=1, y=30.0):
        """Bits of stone that fly out of a wall at `spots` [(x, z), ...], hop once and lie."""
        chance = random.Random(seed)
        stone = next(m for item in self.world.bridge.parts["far_pier"][0] for m in item.data.materials if m.name.endswith("stone_dark"))
        for k in range(many):
            r = chance.uniform(0.010, 0.040)
            mesh = bpy.data.meshes.new("stone")
            mesh.from_pydata([(r * chance.uniform(.6, 1.2) * a, r * chance.uniform(.6, 1.2) * b, r * chance.uniform(.6, 1.2) * c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [],
                             [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
            for name in ("UVMap", "metres"):
                layer = mesh.uv_layers.new(name=name)
                for loop in mesh.loops:
                    a, b, c = mesh.vertices[loop.vertex_index].co
                    layer.data[loop.index].uv = (k * 0.31 + a + c, k * 0.17 + b)
            mesh.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", [1.0] * 6)
            mesh.materials.append(stone)
            bit = bpy.data.objects.new("stone", mesh)
            self.dead.objects.link(bit)
            x, z0 = spots[k % len(spots)]
            sx, sy, sz, t0 = chance.uniform(-1.3, 1.3), -chance.uniform(0.7, 3.2), chance.uniform(-0.2, 2.2), second + chance.uniform(-0.04, 0.10)
            land = (sz + math.sqrt(sz * sz + 2.0 * G * (z0 - r))) / G
            spin, first = [chance.uniform(-13, 13) for _k in range(3)], int(frame(t0))
            for f in range(first, first + int((land + 0.35) * FPS) + 2):
                t = (f - first) / FPS
                u, v = min(t, land), min(max(0.0, t - land), 0.32)
                bit.location = (x + sx * (u + 0.35 * v), y - 0.05 + sy * (u + 0.35 * v), r * 0.7 + max(0.0, z0 - r + sz * u - 0.5 * G * u * u) + max(0.0, 1.5 * v - 0.5 * G * v * v))
                bit.rotation_euler = [s * (u + 0.5 * v) for s in spin]
                bit.keyframe_insert(data_path="location", frame=f)
                bit.keyframe_insert(data_path="rotation_euler", frame=f)
            for f, gone in ((1, True), (first, False)):
                bit.hide_render = bit.hide_viewport = gone
                bit.keyframe_insert(data_path="hide_render", frame=f)
                bit.keyframe_insert(data_path="hide_viewport", frame=f)

    def nest_stone(self, second, seed=4):
        """The nest's stone in the far pier (block N of make/far_pier.py) gives way: pushed twice from inside, then it breaks. Two holes, 60 cm wide each, and
        a shard left standing between them. How a nest looks when it opens is still open; this is the wall's own stone, broken."""
        import bmesh
        chance = random.Random(seed)
        pier = next(o for o in self.world.bridge.parts["far_pier"][0] if o.type == "MESH")
        bpy.context.view_layer.update()
        world = pier.matrix_world.copy()
        whole = bmesh.new()
        whole.from_mesh(pier.data)
        whole.faces.ensure_lookup_table()
        spot = lambda v: tuple(round(c, 4) for c in v.co)
        faces_at = {}
        for face in whole.faces:
            for v in face.verts:
                faces_at.setdefault(spot(v), []).append(face)
        middle, seen, block = Vector((0.0, 30.0, 1.2)), set(), None
        for start in sorted(whole.faces, key=lambda f: ((world @ f.calc_center_median()) - middle).length)[:40]:      # the piece in the middle that is no part of the wall
            if start.index in seen:
                continue
            piece, stack = {start.index}, [start]
            while stack:
                for v in stack.pop().verts:
                    for near in faces_at[spot(v)]:
                        if near.index not in piece:
                            piece.add(near.index)
                            stack.append(near)
            seen |= piece
            if len(piece) < 1500:
                block = piece
                break
        assert block, "the far pier has no nest stone of its own"
        stone, wall = whole.copy(), whole
        for shape, keep in ((stone, True), (wall, False)):
            shape.faces.ensure_lookup_table()
            bmesh.ops.delete(shape, geom=[f for f in shape.faces if (f.index in block) != keep], context="FACES")
        pier.data = pier.data.copy()
        wall.to_mesh(pier.data)
        wall.free()
        stone.transform(world)
        bmesh.ops.remove_doubles(stone, verts=stone.verts, dist=1e-4)
        dark = next(k for k, m in enumerate(pier.data.materials) if m.name.endswith("stone_dark"))
        cells = [(-0.50, 1.44), (-0.24, 1.49), (-0.46, 1.10), (-0.21, 0.98), (0.005, 1.13), (0.26, 1.50), (0.52, 1.40), (0.23, 1.04), (0.50, 0.99)]      # x, z; the fifth one stays
        stays = 4
        for k, (x, z) in enumerate(cells):
            piece = stone.copy()
            for j, (x2, z2) in enumerate(cells):
                if j != k:
                    way = Vector((x2 - x, chance.uniform(-0.05, 0.05) if j > k else 0.0, z2 - z))
                    at = Vector(((x + x2) / 2.0, 29.97, (z + z2) / 2.0))
                    if stays in (j, k):                          # the shard is slim: 14 cm
                        at = Vector((0.005 + math.copysign(0.07, (x2 - x) if k == stays else (x - x2)), 29.97, (z + z2) / 2.0))
                        way = Vector((x2 - x, 0.0, 0.25 * (z2 - z)))
                    bmesh.ops.bisect_plane(piece, geom=piece.verts[:] + piece.edges[:] + piece.faces[:], dist=1e-5, plane_co=at, plane_no=way.normalized(), clear_outer=True)
            before = set(piece.faces)
            bmesh.ops.holes_fill(piece, edges=[e for e in piece.edges if e.is_boundary], sides=0)
            shade = piece.verts.layers.float.get("shade")
            for face in piece.faces:
                if face not in before:
                    face.material_index = dark
                    for loop in face.loops:
                        p = loop.vert.co
                        for layer in piece.loops.layers.uv.values():
                            loop[layer].uv = (p.x + p.y * 0.8 + 0.37 * k, p.z + p.y * 0.6)
            if not piece.verts:
                continue
            low, high = [Vector([pick(v.co[i] for v in piece.verts) for i in range(3)]) for pick in (min, max)]
            home = (low + high) / 2.0
            bmesh.ops.translate(piece, verts=piece.verts[:], vec=-home)
            mesh = pier.data.copy()
            mesh.name = "nest stone"
            piece.to_mesh(mesh)
            piece.free()
            chunk = bpy.data.objects.new("nest stone", mesh)
            self.dead.objects.link(chunk)
            chunk.location = home
            if k == stays:
                night.key(chunk, "location", [(0.0, home), (second - 0.02, home), (second + 0.10, home + Vector((0.012, 0.02, -0.004)))])
                continue
            push, size = (chance.uniform(0.7, 1.3) for _k in range(2))
            keys = [(0.0, home, (0, 0, 0))]
            for t0, out in ((second - 1.15, 0.010), (second - 0.50, 0.024)):       # twice someone leans against it from inside
                at, turn = home - Vector((0, out * push, 0)), (chance.uniform(-.02, .02), chance.uniform(-.02, .02), chance.uniform(-.02, .02))
                keys += [(t0, *keys[-1][1:]), (t0 + 0.09, at, turn)]
            thick = min((high - low)[i] for i in range(3)) / 2.0
            start, first = Vector(keys[-1][1]), second + chance.uniform(0.0, 0.07)
            sx, sy, sz = chance.uniform(-0.5, 0.5) + 0.7 * math.copysign(1.0, x) * (abs(x) > 0.3), -chance.uniform(0.75, 1.5), chance.uniform(0.0, 0.9)
            spin = Vector((chance.uniform(2.0, 5.0), chance.uniform(-2.0, 2.0), chance.uniform(-2.5, 2.5)))
            drop = start.z - thick * 0.9
            land = (sz + math.sqrt(sz * sz + 2.0 * G * drop)) / G
            keys.append((first, tuple(start), keys[-1][2]))
            for n in range(1, int((land + 0.45) * FPS) + 2):
                t = n / FPS
                u, v = min(t, land), min(max(0.0, t - land), 0.40)
                slide = 0.45 * (v - v * v / 0.8)
                at = (start.x + sx * (u + slide), start.y + sy * (u + slide), start.z - drop + max(0.0, drop + sz * u - 0.5 * G * u * u) + max(0.0, 0.9 * v - 0.5 * G * v * v))
                keys.append((first + t, at, tuple(spin * (u + 0.35 * slide))))
            night.key(chunk, "location", [(t, at) for t, at, _turn in keys])
            night.key(chunk, "rotation_euler", [(t, turn) for t, _at, turn in keys])
            self.sound("thump", first + land, (start.x, 29.4), chance.uniform(-13.0, -8.0))
        stone.free()
        deep = bpy.data.meshes.new("the hole")
        deep.from_pydata([(-0.72, 30.165, 0.70), (0.75, 30.165, 0.70), (0.75, 30.165, 1.70), (-0.72, 30.165, 1.70)], [], [(0, 1, 2, 3)])
        deep.materials.append(ink.glowing("the dark inside", (0.0, 0.0, 0.0)))
        self.dead.objects.link(bpy.data.objects.new("the hole", deep))
        for t0, many in ((second - 1.12, 3), (second - 0.47, 4)):
            self.puff((0.0, 29.80), t0, many, seed + int(10 * t0), high=0.9, size=0.55)
        self.crumbs(second, [(-0.45, 1.2), (0.45, 1.2), (-0.2, 1.0), (0.25, 1.4)], 34, seed)
        self.puff((-0.35, 29.7), second, 5, seed)
        self.puff((0.40, 29.7), second + 0.05, 5, seed + 1)

    def one(self, kind):
        return Figure(self.dead, kind)

    def ground(self, x, y):
        """How high the ground lies there: 0 on the bridge and the landing, a little lower behind the gate."""
        if y > -3.9:
            return 0.0
        bpy.context.view_layer.update()
        hit, at, *_rest = self.world.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 1.2)), Vector((0.0, 0.0, -1.0)), distance=3.0)
        return at.z if hit else 0.0

    def way(self, figure, points, weight=0.012, high=None):
        """points: (second, x, y, turn) on the deck, in straight lines between; turn 0 walks home. `high`: [(second, metres)] over the deck."""
        if min(p[2] for p in points) < -3.9:                     # off the landing: a step every quarter of a metre, on what lies there
            fine = []
            for (t0, x0, y0, a0), (t1, x1, y1, a1) in zip(points, points[1:]):
                many = max(1, round(math.hypot(x1 - x0, y1 - y0) / 0.25))
                fine += [tuple(p + (q - p) * k / many for p, q in ((t0, t1), (x0, x1), (y0, y1), (a0, a1))) for k in range(many)]
            fine.append(points[-1])
            high = [self.ground(x, y) for _t, x, y, _a in fine]
            soft = [sum(high[max(0, k - 2):k + 3]) / len(high[max(0, k - 2):k + 3]) for k in range(len(high))]
            print("way: the ground runs from %.2f to %.2f" % (max(high), min(high)))
            figure.go(*((t, (x, y, z), turn) for (t, x, y, turn), z in zip(fine, soft)))
        elif high:
            def on(run, t):
                k = min(max(bisect.bisect_right([p[0] for p in run], t) - 1, 0), len(run) - 2)
                share = min(1.0, max(0.0, (t - run[k][0]) / (run[k + 1][0] - run[k][0])))
                return [p + (q - p) * share for p, q in zip(run[k][1:], run[k + 1][1:])]
            for t in sorted({p[0] for p in points} | {p[0] for p in high}):
                (x, y, turn), (z,) = on(points, t), on(high, t)
                figure.go((t, (x, y, z), turn))
        else:
            figure.go(*((t, (x, y, 0.0), turn) for t, x, y, turn in points))
        times = [p[0] for p in points]

        def along(t):
            k = min(max(bisect.bisect_right(times, t) - 1, 0), len(points) - 2)
            a, b = points[k], points[k + 1]
            return a[2] + (b[2] - a[2]) * min(1.0, max(0.0, (t - a[0]) / (b[0] - a[0])))
        if weight:
            self.steps.append((along, weight))

    def give(self, start=0.0):
        """Each plank gives a little under whoever stands on it."""
        last = int(round(self.seconds * FPS)) + 1
        for name, items in self.world.bridge.boxed.items():
            if "_Plank" not in name:
                continue
            base = items[0].location.z
            before = None
            for f in range(1, last + 1):
                t = (f - 1) / FPS
                low = sum(much * math.exp(-((items[0].location.y - y(t)) / 0.42) ** 2) for y, much in self.steps)
                low = round(low, 4)
                if low != before:
                    for item in items:
                        item.location.z = base - low
                        item.keyframe_insert(data_path="location", index=2, frame=f)
                    before = low
            for item in items:
                item.location.z = base

    def out(self, number, start, seconds=2.2):
        """One of the town's windows sinks and goes out: slowly, never in a flicker."""
        pane, glow, burns = self.world.panes[number]
        run = [(0.0, 1.0), (0.22, 0.45), (0.40, 0.70), (0.72, 0.16), (1.0, 0.0)]
        for share, value in run:
            f = frame(start + share * seconds)
            for item in (pane, glow):
                item["burns"] = value
                item.keyframe_insert(data_path='["burns"]', frame=f)
            burns.default_value = value * night.PANE
            burns.keyframe_insert(data_path="default_value", frame=f)

    def fall(self, section, spot, second, seed=3):
        """A section of the bridge breaks where something heavy lands on it: `spot` (x, y). The break runs outward from there;
        what is loose drops, turns over and is lost in the dark. The two ropes under it stay."""
        chance, bridge = random.Random(seed), self.world.bridge
        loose = [(name, items) for name, items in bridge.boxed.items() if name.startswith("S%d_" % section)]
        y, lamp = 5.0 * (6 - section), self.world.night.lamps.get("hung%d" % section)
        if lamp:                                                  # its lantern goes down with it: a light that sinks and is gone
            for item, path, whole in ((lamp, '["energy"]', lamp["energy"]), (self.world.glow[section], '["burns"]', 1.0)):
                for t, share in ((0.0, 1.0), (second + 1.15, 1.0), (second + 1.85, 0.0)):
                    item[path[2:-2]] = whole * share
                    item.keyframe_insert(data_path=path, frame=frame(t))
        loose += [("timber", items) for items in bridge.parts.get("name_timber", []) if section == 3]
        for name, items in loose:
            low, high = kit._bounds(items)
            middle = Vector([(a + b) / 2 for a, b in zip(low, high)])
            far = abs(middle.y - spot[1]) + (0.0 if "Plank" in name else 0.35)
            wait = 0.05 + far / 7.5 + chance.uniform(0.0, 0.09) + (0.16 if "Rail" in name or "Post" in name else 0.0)
            spin = Vector((chance.uniform(-1.9, 1.9), chance.uniform(-1.3, 1.3), chance.uniform(-0.5, 0.5)))
            push = Vector((chance.uniform(-0.25, 0.25), (0.5 if middle.y > spot[1] else -0.5) * chance.uniform(0.2, 1.0), chance.uniform(0.0, 0.7) if far < 1.2 else 0.0))
            tip = chance.choice((-1.0, 1.0))                      # one end lets go first
            if "Rail" in name:
                for item in items:
                    night.sway(item, 0.0, chance.uniform(0.0, 5.0), limp=[(0.0, 0.0), (second + wait, 0.0), (second + wait + 0.35, 0.45), (second + wait + 1.1, 1.25)])
            first, last = int(math.ceil(frame(second + wait))), int(frame(second + wait + 1.75))
            still = [(item, item.matrix_world.copy()) for item in items]
            for item, _at in still:
                item.rotation_mode = "QUATERNION"
            for f in range(first, last + 1):
                t = (f - 1) / FPS - second - wait
                turn = Matrix.Rotation(tip * min(0.55, 2.4 * t * t) + spin.y * t, 4, "Y") @ Matrix.Rotation(spin.x * t, 4, "X") @ Matrix.Rotation(spin.z * t, 4, "Z")
                hinge = middle + Vector((-tip * 2.3 * max(0.0, 1.0 - t / 0.35), 0.0, 0.0)) if "Plank" in name else middle       # held at the other side for a moment
                if name.endswith("_Pole"):                        # leans in over the hole, its foot still on the beam that sinks
                    hinge, push = Vector((2.375, y + 2.5, -0.08)), Vector((-0.25, 0.0, 0.0))
                    turn = Matrix.Rotation(-min(1.2, 0.10 * t + 0.75 * t * t), 4, "Y") @ Matrix.Rotation(0.25 * spin.x * t, 4, "X")
                move = Matrix.Translation(hinge + push * t - Vector((0, 0, 0.5 * G * t * t))) @ turn @ Matrix.Translation(-hinge)
                for item, at in still:
                    item.matrix_world = move @ at
                    item.keyframe_insert(data_path="location", frame=f)
                    item.keyframe_insert(data_path="rotation_quaternion", frame=f)
            for item, at in still:
                item.matrix_world = at
                item.keyframe_insert(data_path="location", frame=first - 1)
                item.keyframe_insert(data_path="rotation_quaternion", frame=first - 1)
                for each in [item] + [c for c in item.children_recursive if c.type == "MESH"]:
                    for f, gone in ((first - 1, False), (last + 1, True)):
                        each.hide_render = each.hide_viewport = gone
                        each.keyframe_insert(data_path="hide_render", frame=f)
                        each.keyframe_insert(data_path="hide_viewport", frame=f)
                    each.hide_render = each.hide_viewport = False
        ropes = night.stand(self.dead, "gap_rope", Matrix.Translation((0.0, y + 2.5, -0.1))) if night.made("gap_rope") else []
        for k, item in enumerate(ropes):
            night.sway(item, [(0.0, 0.0), (second, 0.16), (second + 1.5, 0.10), (self.seconds, 0.04)], k, speed=0.7)
            for f, gone in ((1, True), (int(frame(second)), False)):
                item.hide_render = item.hide_viewport = gone
                item.keyframe_insert(data_path="hide_render", frame=f)
                item.keyframe_insert(data_path="hide_viewport", frame=f)
        self.dust(spot, second)

    def rig(self, name, section, start, *clips, mirrored=False):
        """A trap on a section with its moves, one after the other from `start` on: [(clip, seconds or None)]. Until then it stands in the first picture of the first."""
        one = Figure(folder(self.world.scene, "the trap"), name, pale=False)
        one.root.location.y = night.look_span.base(section)
        one.root.scale.x = -1.0 if mirrored else 1.0
        one.play(start, *clips)
        return one

    def lost(self, rig, *planks):
        """These planks of a trapdoor are gone from the start."""
        for item in rig.body:
            if item.name.split(".")[0] in ["plank_%d" % p for p in planks]:
                item.hide_render = item.hide_viewport = True

    def shapes(self, rig, first, last, words=("",), bone=None):
        """What the parts of a trap whose names begin with `words` look like in each picture from second `first` to `last`: {picture: a tree to ask}.
        `bone`: only what hangs on this one bone."""
        from mathutils.bvhtree import BVHTree
        scene, trees, rig.middle, kept = self.world.scene, {}, {}, {}
        for item in rig.body:
            if bone:
                group = item.vertex_groups.get(bone)
                on = {v.index for v in item.data.vertices if group and any(g.group == group.index and g.weight > 0.5 for g in v.groups)}
                kept[item.name] = [f.index for f in item.data.polygons if all(v in on for v in f.vertices)]
        for f in range(int(frame(first)), int(frame(last)) + 2):
            scene.frame_set(f)
            graph, points, faces = bpy.context.evaluated_depsgraph_get(), [], []
            for item in rig.body:
                if item.name.startswith(tuple(words)) and not item.hide_render:
                    seen, start = item.evaluated_get(graph), len(points)
                    mesh, to = seen.to_mesh(), seen.matrix_world
                    points += [to @ v.co for v in mesh.vertices]
                    faces += [[start + i for i in mesh.polygons[p].vertices] for p in (kept[item.name] if bone else range(len(mesh.polygons)))]
                    seen.to_mesh_clear()
            trees[f] = BVHTree.FromPolygons(points, faces)
            used = {i for face in faces for i in face}
            rig.middle[f] = sum((points[i] for i in used), Vector()) / len(used)
        return trees

    def moment(self, rig, what):
        """After shapes(): the second in which its parts are "caught" (they fall, and the ropes jerk tight), go over the "middle" of the deck, or "stop" at the right."""
        at, frames = rig.middle, sorted(rig.middle)
        if what == "caught":
            f = max(frames[1:-1], key=lambda k: at[k + 1].z - 2.0 * at[k].z + at[k - 1].z)
        elif what == "middle":
            f = next(k for k in frames if at[k].x > 0.0)
        else:
            f = next(k for k, after in zip(frames, frames[1:]) if at[k].x > 1.0 and at[after].x <= at[k].x + 0.002)
        return (f - 1) / FPS

    def hauled(self, start, pulls, places, loud=-7.0):
        """The sound of hauling: wood creaks at every pull (0.75 s each, the rope comes in from 0.10 to 0.50 s), the last one is the heavy one that locks."""
        for k in range(pulls):
            self.sound("creak%d" % k, start + 0.75 * k + 0.10, places[k % len(places)], loud + (4.0 if k == pulls - 1 else -1.0 * (k % 2)))

    def dropped(self, one, spot, second, floors, speed=(0.0, 0.0), turn=0.0, fine=6, stay=2.6):
        """One of the dead on a floor that goes (`floors`: shapes() of its planks). It stands on it while it carries: once that hangs steeper than 35 degrees
        it slides off, and what falls faster than a body does is no longer under it. Gives the points for Figure.go(), and the second in which it lost its hold."""
        at, fast, keys, free, dt = Vector((*spot, 0.0)), Vector((*speed, 0.0)), [], None, 1.0 / FPS / fine
        under = lambda f: floors[min(max(f, min(floors)), max(floors))].ray_cast(Vector((at.x, at.y, at.z + 0.45)), Vector((0, 0, -1)), 1.6)
        first = int(round(frame(second)))
        for f in range(first, int(frame(second + stay)) + 1):
            keys.append(((f - 1) / FPS, tuple(at), turn))
            now, then = under(f), under(f + 1)
            for n in range(1, fine + 1):
                fast.z -= G * dt
                at += fast * dt
                if now[0] is None or then[0] is None:
                    continue
                high = now[0].z + (then[0].z - now[0].z) * n / fine
                if at.z <= high:
                    way = now[1] if now[1].z > 0 else -now[1]
                    steep = way.z < math.cos(math.radians(35.0))
                    at.z, fast.z = high, max(fast.z, (then[0].z - now[0].z) * FPS)
                    if steep:
                        fast += Vector((way.x, way.y, 0.0)) * G * dt
                    elif free is None or n:
                        fast.x, fast.y = fast.x * (1.0 - 3.0 * dt), fast.y * (1.0 - 3.0 * dt)
                elif free is None and at.z < high + 0.60 and at.z > high + 0.04:
                    free = (f - 1) / FPS
        return keys, free or second

    def thrown(self, one, spot, second, logs, turn=0.0, wide=0.17, stay=3.2, fine=6, heavy=0.92, tips=1.0):
        """One of the dead before a log that comes from the left (`logs`: shapes() of it). It is taken at the hips, folds over the log, is carried to the rail,
        tips over the rope and falls. Gives the points for Figure.go(), the second in which it is hit, and the second in which it leaves the deck."""
        at, fast, tip, spin, keys, hit, off, dt = Vector((*spot, 0.0)), Vector(), 0.0, 0.0, [], None, None, 1.0 / FPS / fine

        def front(f):                                            # how far right the log reaches at the height of the hips
            tree, far = logs[min(max(f, min(logs)), max(logs))], None
            for z in (0.45, 0.62, 0.80, 0.98):
                spot_ = tree.ray_cast(Vector((at.x + 1.6, at.y, z)), Vector((-1, 0, 0)), 4.0)[0]
                if spot_ is not None and (far is None or spot_.x > far):
                    far = spot_.x
            return far
        for f in range(int(round(frame(second))), int(frame(second + stay)) + 1):
            keys.append(((f - 1) / FPS, tuple(at), turn, tip))
            now, then = front(f), front(f + 1)
            for n in range(1, fine + 1):
                if now is not None and then is not None and at.z > -0.7:
                    edge, speed = now + (then - now) * n / fine + wide, (then - now) * FPS
                    if edge > at.x and speed > 0.0:
                        if hit is None:
                            hit = (f - 1) / FPS
                            fast.z, spin = 0.55, 150.0 * tips
                        at.x, fast.x = edge, max(fast.x, speed * (1.08 if heavy < 1 else 1.0))
                if hit is None:
                    continue
                fast.z -= G * dt
                at += fast * dt
                tip += spin * dt
                if abs(at.x) < 2.45:
                    if at.z < 0.0:
                        at.z, fast.z = 0.0, max(0.0, fast.z)
                        fast.x *= 1.0 - 1.2 * dt
                    spin = min(spin, max(0.0, (78.0 * tips - tip) * 6.0))           # it lies over the log
                elif off is None:
                    off, fast.z, spin = (f - 1) / FPS, max(fast.z, 0.5), 190.0 * tips
        return keys, hit, off

    def puff(self, spot, second, many=9, seed=8, high=0.18, size=1.0):
        """A cloud of dust that opens and sinks, `high` metres up."""
        chance = random.Random(seed)
        for k in range(many):
            way = math.tau * (k + chance.uniform(-0.3, 0.3)) / many
            out, broad = Vector((math.cos(way), math.sin(way), 0.0)) * size, size * chance.uniform(0.55, 0.95)
            card = ink.card("dust", [(-broad, 0, -broad * 0.55), (broad, 0, -broad * 0.55), (broad, 0, broad * 0.75), (-broad, 0, broad * 0.75)], ink.wisp(0.62, 0.30, 0.0, "ink dust"))
            self.dead.objects.link(card)
            card.rotation_euler.z = chance.uniform(-0.5, 0.5)
            card["fades"] = 0.0
            for t, far, wide, much in ((-0.02, 0.05, 0.10, 0.0), (0.06, 0.25, 0.45, 1.0), (0.45, 0.85, 1.0, 0.75), (1.4, 1.35, 1.5, 0.35), (3.2, 1.7, 1.9, 0.0)):
                f = frame(second + t)
                card.location = Vector((spot[0], spot[1], high + 0.22 * t)) + out * far
                card.scale = (wide,) * 3
                card["fades"] = much
                for path in ("location", "scale", '["fades"]'):
                    card.keyframe_insert(data_path=path, frame=f)

    def dust(self, spot, second, many=9, seed=8):
        """Dust and splinters where something struck the planks."""
        self.puff(spot, second, many, seed)
        chance = random.Random(seed + 1)
        plank = self.world.bridge.boxed["S1_Plank4"][0].data.materials[0]
        for k in range(26):
            long, wide = chance.uniform(0.05, 0.22), chance.uniform(0.008, 0.03)
            mesh = bpy.data.meshes.new("splinter")
            mesh.from_pydata([(-long, -wide, 0), (-long * 0.6, wide, 0), (long, 0, 0), (0, 0, wide)], [], [(0, 2, 1), (0, 3, 2), (2, 3, 1), (1, 3, 0)])
            u, v = chance.uniform(0.2, 0.8), chance.uniform(0.2, 0.8)
            for name in ("UVMap", "metres"):
                layer = mesh.uv_layers.new(name=name)
                for loop in mesh.loops:
                    x, y, _z = mesh.vertices[loop.vertex_index].co
                    layer.data[loop.index].uv = (u + x * 0.2, v + y * 0.2)
            mesh.materials.append(plank)
            chip = bpy.data.objects.new("splinter", mesh)
            self.dead.objects.link(chip)
            way, fast, up = chance.uniform(0, math.tau), chance.uniform(0.6, 2.8), chance.uniform(1.6, 4.6)
            spin = [chance.uniform(-14, 14) for _k in range(3)]
            start = int(frame(second))
            for f in range(start, start + 34):
                t = (f - start) / FPS
                chip.location = (spot[0] + math.cos(way) * (0.15 + fast * t), spot[1] + math.sin(way) * (0.15 + fast * t), 0.03 + up * t - 0.5 * G * t * t)
                chip.rotation_euler = [s * t for s in spin]
                chip.keyframe_insert(data_path="location", frame=f)
                chip.keyframe_insert(data_path="rotation_euler", frame=f)
            for f, gone in ((1, True), (start, False), (start + 34, True)):
                chip.hide_render = chip.hide_viewport = gone
                chip.keyframe_insert(data_path="hide_render", frame=f)
                chip.keyframe_insert(data_path="hide_viewport", frame=f)


# ------------------------------------------------------------------------------------------------------ the shots
def town():
    """Home first: twelve lit windows behind the gate. Then past the tally board, and out on to the bridge."""
    shot = Shot(9.5)
    shot.eye((0.0, 0.25, -0.70, -180.0, 6.5), (1.9, 0.25, -0.75, -178.0, 6.5), (3.9, 0.30, -0.95, -98.0, -3.0), (5.0, 0.28, -0.85, -40.0, -6.0), (6.1, 0.20, 0.10, -2.0, -8.0), (7.4, 0.08, 3.9, 3.0, -7.0),
             (9.5, -0.05, 10.2, -1.0, -5.0))
    for k in range(4):                                           # the town's bell: as many strokes as on the board, the fourth wave
        shot.sound("town/placeholder_bell_1.wav", 0.4 + 1.5 * k, (0.0, -24.0), 4.0)
    shot.give()
    return shot


def climb():
    """A Grappler hauls itself over the edge, gets up, walks past the warden and on toward the lit gate: it wants to go home."""
    late = 2.8                                                   # first the warning
    shot = Shot(13.0 + late)
    one = shot.one("grappler")
    begin, up = late - 2.0, late + 4.0                           # the haul lasts 6 s; its first hand slaps on the planks after 2.8
    one.play(begin, ("haul", None), ("walk-loop", 9.9))
    way = [(0.0, 2.05, 15.6, -90.0), (up, 2.05, 15.6, -90.0)]
    for k in range(1, 7):                                        # a quarter turn, 0.8 m wide, at its own pace
        a = math.radians(15.0 * k)
        way.append((up + 0.8 * a / 1.2, 2.05 - 0.8 * math.sin(a), 14.8 + 0.8 * math.cos(a), -90.0 + 15.0 * k))
    end = late + 13.2
    way.append((end, 0.75, 14.8 - 1.2 * (end - way[-1][0]), 3.0))
    shot.way(one, way)
    shot.eye((0.0, 0.00, 13.20, 0.0, -9.0), (0.9, 0.02, 13.75, -6.0, -10.0), (2.3, 0.12, 14.10, -52.0, -18.0), (late + 1.0, 0.25, 14.25, -60.0, -23.0), (late + 3.2, 0.10, 14.30, -66.0, -20.0),
             (late + 4.7, -0.35, 14.15, -78.0, -16.0), (late + 6.0, -0.60, 13.80, -116.0, -14.0), (late + 7.6, -0.55, 12.80, -166.0, -11.0), (late + 10.0, -0.40, 10.40, -180.0, -9.0),
             (late + 13.0, -0.20, 6.90, -180.0, -6.0))
    shot.hook(2.5, 15.6, 0.5)
    shot.sound("cries/below/832739_evamusik_1.wav", 0.35, (2.5, 15.9), -1.0)
    shot.sound("bridge/placeholder_strain_1.wav", 0.9, (2.5, 15.6), -13.0)
    shot.sound("bridge/placeholder_strain_1.wav", 4.3, (2.4, 15.6), -11.0)
    for k, (t, loud) in enumerate(((3.58, -9.0), (4.16, -9.0), (5.32, -12.0), (5.64, -12.0), (4.98, -10.0), (6.48, -10.0))):      # its hands and feet on the planks
        shot.sound("knock%d" % k, t, (2.0, 15.6), loud)
    shot.steps_of(way, up + 0.3, shot.seconds)
    shot.shake(3, "R", 0.4, 4.2)
    shot.lean((0.4, 3.6, (2.4, 16.2)))
    shot.give()
    return shot


def bait():
    """The plan that works: a lantern hangs over a section with four planks. A Diver comes to the light, the section breaks under it, and
    the lantern goes down with them (GDD, Game Mechanics 3 and 6; one of its three "clip moments")."""
    shot = Shot(7.5, gone={3: [3, 7, 5, 1]}, hung=(3,))
    spot, land = (-0.62, 17.80), 3.0
    shot.eye((0.0, 0.10, 13.3, -1.0, 3.0), (1.2, 0.10, 14.00, 0.0, 8.0), (2.1, 0.10, 14.25, 2.0, 16.0), (2.9, 0.10, 14.30, 5.0, -4.0), (3.3, 0.10, 14.30, 5.0, -13.0), (3.9, 0.10, 14.10, 3.0, -34.0), (4.7, 0.08, 13.85, 0.0, -46.0),
             (5.7, 0.05, 13.75, 0.0, -38.0), (7.5, 0.05, 13.80, 0.0, -17.0))
    shot.swirl((-0.2, 17.6), -2.0, land - 0.35)
    shot.lean((-1.0, land - 0.5, spot))
    if night.made(night.REAL.get("diver", "diver")) or night.made("diver"):
        one = shot.one("diver")
        first, still = land - 1.0, land + 0.36                   # it drops for a second, and stands for a blink
        one.play(first - 0.5, ("dive-loop", 1.5), ("land", None), ("fall-loop", 3.0))
        high = lambda t: 4.2 * (land - t) + 0.5 * G * (land - t) * (2.0 - (land - t))
        keys = [(first - 0.5 + 0.05 * k, (spot[0], spot[1] + 0.25 * max(0.0, land - (first - 0.5 + 0.05 * k)), max(0.0, high(first - 0.5 + 0.05 * k))), 0.0) for k in range(31)]
        keys += [(still, (spot[0], spot[1], 0.0), 0.0)] + [(still + t, (spot[0], spot[1] - 0.10 * t, -0.5 * G * t * t), 25.0 * t) for t in (0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.25, 1.5, 1.8)]
        one.go(*keys)
    shot.fall(3, spot, land + 0.26)
    shot.sound("cries/above/384213_vidrik_2.wav", -0.6, (-0.2, 17.6), -4.0)
    shot.sound("bridge/placeholder_strain_1.wav", 0.6, (0.0, 17.5), -8.0)
    shot.sound("thump", land, spot, 1.0)
    shot.sound("crack", land + 0.24, spot, 11.0)                   # a whole section goes: the loudest thing of the night
    shot.sound("crack", land + 0.50, (1.1, 18.6), 5.0)
    shot.sound("thump", land + 0.60, (1.0, 18.5), -5.0)
    for k, (late, x, loud) in enumerate(((0.95, -1.4, -6.0), (1.20, 1.2, -9.0), (1.62, 0.2, -12.0), (2.15, -0.6, -16.0))):      # what knocks together on its way down
        shot.sound("knock%d" % k, land + late, (x, 17.5), loud)
    shot.give()
    return shot


def nest():
    """A nest opens in the far pier. Dust has run from its stones while it sobbed; its stone is pushed from inside, twice, and breaks. Four small ones come
    out of the two holes, hands first, and run past the warden toward the town: three metres a second, too fast to follow."""
    shot = Shot(9.0)
    open_, wall = 2.6, 30.0
    shot.eye((0.0, 1.45, 26.6, 13.0, 6.0), (1.1, 1.52, 26.95, 22.0, 0.0), (2.6, 1.60, 26.95, 25.0, -8.0), (3.4, 1.72, 26.70, 29.0, -15.0), (4.0, 1.75, 26.60, 46.0, -19.0), (4.4, 1.75, 26.55, 66.0, -20.0),
             (4.8, 1.74, 26.50, 93.0, -19.0), (5.3, 1.70, 26.40, 122.0, -15.0), (5.8, 1.62, 26.25, 140.0, -11.0), (6.6, 1.45, 25.9, 153.0, -8.0), (9.0, 1.20, 25.4, 168.0, -5.0))
    shot.trickle(-1.0, open_ + 0.1)
    shot.lean((-1.0, open_, (0.2, wall)))
    shot.sound("cries/inside/172738_alucardsbride_2.wav", -1.7, (0.0, wall), 0.0)
    shot.nest_stone(open_)
    for late, loud in ((-1.15, -14.0), (-0.50, -9.0)):
        shot.sound("thump", open_ + late, (0.0, wall), loud)
    shot.sound("stone", open_ - 0.02, (0.0, wall), 7.5)            # loud, but a section that breaks is louder
    # The clip comes out of a hole half a metre up; the nest's holes begin 28 cm higher, so it is carried down as it leaps.
    high = ((0.0, .28), (.46, .28), (.54, .25), (.62, .19), (.71, .12), (.79, .06), (.90, .015), (1.0, 0.0))
    for x, late, to in ((-0.375, 0.13, -1.25), (0.375, 0.22, 0.15), (0.375, 0.72, 0.40), (-0.375, 0.84, -0.70)):
        one = shot.one("hatchling")
        start = open_ + late
        out = one.play(start, ("burst", None))                   # the clip itself travels 1 m, out of a wall at its y 1.0
        one.play(out, ("run-loop", shot.seconds + 0.8 - out))
        gone = out + 26.0 / 3.0
        turn = math.degrees(math.atan2(to - x, 3.0))
        way = [(0.0, x, wall - 1.0, 0.0), (out, x, wall - 1.0, 0.0), (out + 1.0, to, wall - 4.0, turn), (gone, to * 0.8, wall - 27.0, 0.0)]
        shot.way(one, way, weight=0.006, high=[(start + t, z) for t, z in high])
        for item in one.body:
            for f, hidden in ((1, True), (int(frame(start)), False)):
                item.hide_render = item.hide_viewport = hidden
                item.keyframe_insert(data_path="hide_render", frame=f)
                item.keyframe_insert(data_path="hide_viewport", frame=f)
        shot.steps_of(way, out, 6.8, beat=0.2, loud=-10.0)
    shot.give()
    return shot


def home():
    """One of them gets through. It wants nothing but to go home; and the first of the twelve windows goes out."""
    shot = Shot(9.5)
    one = shot.one("grappler")
    one.play(0.0, ("walk-loop", 9.9))
    shot.way(one, [(0.0, 0.25, 0.2, -3.0), (4.0, 0.0, -4.6, -3.0), (9.9, -0.30, -11.7, -3.0)])
    shot.eye((0.0, 0.05, 5.0, -180.0, -3.0), (3.6, 0.05, 1.5, -180.0, 1.0), (6.0, 0.08, -0.2, -179.0, 5.5), (9.5, 0.10, -0.5, -179.0, 7.5))
    shot.out(1, 7.1)                                             # from here on the top window stands clear of the arch
    shot.sound("thump", 7.25, (-6.0, -26.0), 4.0)                  # one small sound from the town
    shot.steps_of([(0.0, 0.25, 0.2), (4.0, 0.0, -4.6), (9.9, -0.30, -11.7)], 0.3, 8.5, loud=-4.0)
    shot.give()
    return shot


def drop():
    """The trapdoor works. Two of them come out of the fog and walk on to the section; the pin goes, the floor falls flat, and they are gone into the black.
    One plank broke. Then the warden hauls the rest up again, and the bridge is whole but for one gap."""
    section, blow = 4, 87 / FPS                                       # on a picture: the hammer moves 30 cm between two of them
    shot = Shot(14.6, gone={section: list(range(1, 9))})
    near = night.look_span.base(section)
    trap = shot.rig("trapdoor", section, blow, ("drop_8", None), ("haul_7", None))
    floors = shot.shapes(trap, blow, blow + 1.6, ("plank_",))
    for kind, x, y, speed, late in (("grappler", -0.55, near + 2.15, 1.2, 0.0), ("diver", 0.75, near + 3.35, 1.0, 0.05)):
        one = shot.one(kind)
        keys, free = shot.dropped(one, (x, y), blow, floors, (0.0, -speed))
        print("drop: %s loses its hold %.2f s after the blow" % (kind, free - blow))
        one.play(late, ("walk-loop", free + 0.6 - late))
        one.play(free + 0.04 + late, ("fall-loop", 3.4), into=0.30)                         # the arms fly up when the floor is gone, not before
        way = [(0.0, x, y + speed * blow, 0.0), (blow, x, y, 0.0)]
        shot.way(one, way)
        one.go(*keys)
        shot.steps_of(way, 0.3, blow)
    # one looks at the pin when one strikes it, then up at them, then down after them
    shot.eye((0.0, 0.12, near - 1.75, 0.0, -5.0), (1.8, 0.14, near - 1.15, 0.0, -12.0), (2.55, 0.15, near - 1.05, 2.0, -20.0), (3.15, 0.15, near - 1.05, 7.0, -46.0), (blow, 0.15, near - 1.05, 8.0, -50.0),
             (3.98, 0.15, near - 1.05, 3.0, -33.0), (4.5, 0.15, near - 1.05, 0.0, -36.0), (6.2, 0.15, near - 1.05, 0.0, -39.0), (12.4, 0.15, near - 1.05, 0.0, -38.0), (13.4, 0.15, near - 1.05, 0.0, -14.0), (14.6, 0.14, near - 1.0, 0.0, -9.0))
    up = blow + trap.length("drop_8")
    shot.hands((blow - 0.75, "hammer_ready", "hammer_strike"), (up - 0.25, "haul_ready", "rope_haul"))
    shot.lead(up + 0.02 + 5.25, (".L", ".R"), (0.39, 0.122, -0.03))                          # the last pull: the levers rise and the ropes go out with them
    shot.let_fall(up + 0.02 + 6.0, 0.85)
    caught = shot.moment(trap, "caught")
    print("drop: the ropes jerk tight %.2f s after the blow" % (caught - blow))
    shot.sound("peg", blow, (0.0, near), 3.0)
    shot.sound("jerk", caught, (0.0, near + 4.2), 6.0)
    shot.sound("crack", caught, (0.0, near + 3.4), 1.0)                                      # one old board; a whole section is louder
    for k, (late, loud) in enumerate(((0.45, -7.0), (0.95, -11.0), (1.55, -16.0))):          # what is left swings and knocks together
        shot.sound("knock%d" % k, caught + late, (0.3 - 0.3 * k, near + 4.8), loud)
    shot.hauled(up, 8, ((-1.3, near), (1.3, near)))
    shot.sound("peg", up + trap.length("haul_7") - 0.25, (0.0, near), -7.0)
    shot.give()
    return shot


def log():
    """The swing-beam works. Three come at once: the rope is cut, the log goes through and throws them over the rail. Then it is hauled back."""
    section, blow, back = 4, 77 / FPS, 7.2                                 # one looks after them before one goes to the tackle
    shot = Shot(17.8)
    near = night.look_span.base(section)
    trap = shot.rig("swing_beam", section, blow, ("sweep", None))
    trap.play(back, ("rehang", None))
    logs = shot.shapes(trap, blow, blow + 2.4, ("swing_beam",), bone="log")
    for kind, x, y, speed, late, tips in (("grappler", 0.35, near + 2.0, 1.2, 0.0, 1.0), ("diver", -0.75, near + 3.4, 1.0, 0.05, 0.9), ("hatchling", 1.10, near + 2.9, 3.0, 0.0, 1.2)):
        one = shot.one(kind)
        walk = "run-loop" if kind == "hatchling" else "walk-loop"
        ahead = {"grappler": 0.30, "diver": 0.22, "hatchling": 0.42}[kind]                  # how long after the blow the log is there: until then it walks on
        keys, hit, off = shot.thrown(one, (x, y), blow + ahead, logs, tips=tips)
        print("log: %s is hit after %s s, leaves the deck after %s s" % (kind, hit and round(hit - blow, 2), off and round(off - blow, 2)))
        hit = hit or blow + 0.9
        shot.sound("thump", hit, (x, y), {"grappler": -1.0, "diver": -3.0, "hatchling": -9.0}[kind])
        one.play(late, (walk, hit + 0.3 - late))
        one.play(hit, ("fall-loop", 3.6), into=0.18)
        way = [(0.0, x, y + speed * (blow + ahead), 0.0), (blow + ahead, x, y, 0.0)]
        shot.way(one, way)
        one.go(*keys)
        shot.steps_of(way, 0.3, blow, beat=0.2 if kind == "hatchling" else 0.55)
    # up to the left post, for the rope is cut there (2.5 m left, 1.15 m high); then one's eyes go with the log; then to the tackle beside the post
    shot.eye((0.0, -0.60, near - 2.1, 0.0, -4.0), (1.3, -1.25, near - 1.5, 3.0, -7.0), (2.4, -1.85, near - 1.05, 24.0, -16.0), (2.85, -1.90, near - 1.0, 31.0, -20.0), (blow, -1.90, near - 1.0, 31.0, -20.0),
             (3.55, -1.88, near - 1.0, 8.0, -14.0), (3.9, -1.85, near - 1.0, -14.0, -10.0), (4.35, -1.80, near - 1.0, -37.0, -11.0), (4.95, -1.75, near - 1.02, -49.0, -16.0), (6.0, -1.72, near - 1.02, -47.0, -18.0),
             (6.7, -1.45, near - 1.04, -12.0, -20.0), (back, -1.29, near - 1.045, 0.0, -30.0), (15.6, -1.29, near - 1.045, 0.0, -30.0), (16.4, -1.29, near - 1.045, 3.0, -14.0), (17.8, -1.29, near - 1.045, 0.0, -9.0))
    middle, stop = shot.moment(trap, "middle"), shot.moment(trap, "stop")
    print("log: over the middle %.2f s, at the right %.2f s after the blow" % (middle - blow, stop - blow))
    shot.hands((blow - 0.75, "hammer_ready", "hammer_strike"), (back - 0.02, "haul_ready", ("rope_haul", 3.75), "rope_haul"))      # thirteen pulls
    shot.tied_to(trap, "fall.2")
    for item in getattr(getattr(shot.world, "hands", None), "body", []):
        if item.name.startswith("haul_rope_right"):                    # one rope here, the tackle's; the trapdoor has two
            item.hide_render = item.hide_viewport = True
    shot.let_fall(back - 0.02 + 8 / 30.0 + 3.75 + 6.0, 1.0, (".L",))
    shot.sound("chop", blow, (-2.4, near), 4.0)
    shot.sound("swish", middle - 0.55, (0.0, near + 2.4), 7.0)
    shot.sound("jerk", stop - 0.04, (2.3, near + 2.5), 3.0)                                  # the check ropes, and the frame takes the weight
    shot.sound("creak3", stop + 0.35, (2.3, near + 2.5), -8.0)
    shot.hauled(back, 13, ((-2.3, near), (-2.3, near + 0.6)))
    shot.sound("peg", back + trap.length("rehang") - 0.25, (-2.4, near), -9.0)
    shot.give()
    return shot


if os.environ.get("ARMS"):                                          # ARMS=arms_a: both arms, hammer and lantern (make/hands.py) in place of the one hand
    import hands
    hands.instead(os.environ["ARMS"])
SHOTS = {"town": town, "climb": climb, "bait": bait, "drop": drop, "log": log, "nest": nest, "home": home}


# ------------------------------------------------------------------------------------------------------ drawing
def draw(shot, name, frames, size, folder_name=None):
    scene, where = shot.world.scene, FILM / (folder_name or name)
    where.mkdir(parents=True, exist_ok=True)
    ink.ready(scene, (size, size * 9 // 16))
    shot.world.night.mist["finer"] = shot.world.held.mist["finer"] = 1080.0 / (size * 9 // 16)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.compression = 20
    began = time.time()
    for k, f in enumerate(frames):
        out = where / ("%04d.png" % f)
        scene.frame_set(f)
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        if k in (0, 1) or k % 24 == 0:
            held = next(line.split()[1] for line in open("/proc/self/status") if line.startswith("VmRSS")) if pathlib.Path("/proc/self/status").exists() else "0"
            print("film: %s %d, %.0f s so far, %.1f GB" % (name, f, time.time() - began, int(held) / 1e6), flush=True)


AIRY = ("wisp", "smoke", "glow", "dust", "swirl", "trickle", "sky", "ridge")


def plain(shot, name, times, spot=None, size=640, columns=4):
    """Moments of a shot as plain coloured shapes on black, in seconds instead of minutes: whether everybody moves, and whether the eye
    follows. `spot`: "x,y,z>x,y,z", from where to where one looks; without it one sees with the warden's eye."""
    import numpy as np
    scene, r = shot.world.scene, shot.world.scene.render
    for item in scene.objects:
        if item.type == "MESH" and (item.name.startswith(AIRY) or (spot and any(c.name.startswith("in the hand") for c in item.users_collection))):
            if item.name.startswith(AIRY):
                item.animation_data_clear()
            item.hide_render = True
    if spot:
        a, b = [Vector([float(v) for v in place.split(",")]) for place in spot.split(">")]
        scene.camera = bpy.data.objects.new("beside", bpy.data.cameras.new("beside"))
        scene.collection.objects.link(scene.camera)
        scene.camera.location, scene.camera.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
        scene.camera.data.sensor_fit, scene.camera.data.angle, scene.camera.data.clip_end = "VERTICAL", math.radians(50.0), 300.0
    r.engine, r.use_compositing, r.resolution_x, r.resolution_y, r.resolution_percentage = "BLENDER_WORKBENCH", False, size, size * 9 // 16, 100
    look = scene.display.shading
    look.light, look.color_type, look.show_cavity, look.cavity_type, look.show_object_outline = "STUDIO", "RANDOM", True, "BOTH", True
    r.image_settings.file_format = "PNG"
    FILM.mkdir(parents=True, exist_ok=True)
    out, tiles = FILM / ("plain_%s.png" % name), []
    for t in times:
        scene.frame_set(int(round(frame(t))))
        r.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(out), check_existing=False)
        tile = np.empty(len(image.pixels), np.float32)
        image.pixels.foreach_get(tile)
        tiles.append(tile.reshape(image.size[1], image.size[0], 4)[::-1])
        bpy.data.images.remove(image)
    high, wide = tiles[0].shape[:2]
    whole = np.zeros(((len(tiles) + columns - 1) // columns * high, min(columns, len(tiles)) * wide, 4), np.float32)
    for k, tile in enumerate(tiles):
        y, x = k // columns * high, k % columns * wide
        whole[y + 2:y + high, x + 2:x + wide] = tile[2:, 2:]
    whole[..., 3] = 1.0
    image = bpy.data.images.new("plain", whole.shape[1], whole.shape[0])
    image.pixels.foreach_set(whole[::-1].ravel())
    image.filepath_raw, image.file_format = str(out), "PNG"
    image.save()
    print("plain: %s, %d moments" % (out, len(tiles)))


def nameless(path, used):
    """Takes the paths of this machine out of a saved .blend: Blender leaves the end of a longer path standing behind a shorter one, and keeps
    the folder its file browser was in. Only what is exactly such a path, or its end from one zero to the next, becomes zeros."""
    import zstandard                                                              # comes with Blender
    with open(path, "rb") as file:
        raw = bytearray(zstandard.ZstdDecompressor().stream_reader(file, read_across_frames=True).read())
    found = 0
    for whole in {str(w).encode() for w in (pathlib.Path.home(), path, "%s/" % path.parent, *used)}:
        at = raw.find(whole + b"\0")
        while at >= 0:                                                             # the path itself
            raw[at:at + len(whole)] = b"//".ljust(len(whole), b"\0")
            found, at = found + 1, raw.find(whole + b"\0", at + 1)
        name = b"/" + whole.rstrip(b"/").rpartition(b"/")[2]
        at = raw.find(name)
        while at >= 0:                                                             # its end
            first, last = raw.rfind(b"\0", 0, at) + 1, raw.find(b"\0", at)
            if last - first > 5 and whole.endswith(bytes(raw[first:last])):
                raw[first:last] = bytes(last - first)
                found += 1
            at = raw.find(name, at + 1)
    new = path.with_suffix(".new")
    new.write_bytes(zstandard.ZstdCompressor(level=12).compress(bytes(raw)))
    new.replace(path)
    return found


def give(shot, name):
    """scene/<name>.blend, to be opened by hand: camera view, finish and ink lines on, small textures beside it (tools/small.py)."""
    scene, small = shot.world.scene, kit.ROOT / "scene" / "textures"
    ink.ready(scene, (1920, 1080))
    small.mkdir(parents=True, exist_ok=True)
    out, used, before = kit.ROOT / "scene" / (name + ".blend"), 0, []
    bpy.data.orphans_purge(do_recursive=True)                     # what came with the .glb files and has a live twin now
    bpy.context.preferences.filepaths.save_version = 0            # no .blend1 beside it
    bpy.ops.wm.save_as_mainfile(filepath=str(out))                # so that "//" means its folder
    for image in list(bpy.data.images):
        if image.source != "FILE" or not image.filepath:
            print("give: no file for the image %r, users %d, packed %s" % (image.name, image.users, bool(image.packed_file)))
            continue
        there = pathlib.Path(bpy.path.abspath(image.filepath))
        new = small / (there.stem + (".exr" if there.suffix == ".exr" else ".png" if there.stem.endswith("_stones") else ".jpg"))
        assert new.exists(), "run tools/small.py first: %s" % new
        before.append(there.resolve())
        image.filepath = "//textures/" + new.name
        used += new.stat().st_size
    sound = kit.ROOT / "scene" / (name + ".flac")                 # tools/cut_film.py scene: <name>
    if sound.exists():
        scene.sequence_editor_create()
        strip = scene.sequence_editor.strips.new_sound(name, str(sound), 1, 1)
        strip.sound.filepath = "//" + sound.name
        scene.render.use_sequencer = False
    scene.sync_mode = "AUDIO_SYNC"                               # at the right speed, whatever pictures it takes
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"//"               # nothing about the machine it was made on
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.type, space.shading.use_compositor = "MATERIAL", "ALWAYS"      # not "RENDERED": Blender turns that into plain gray when it opens a file
                space.shading.use_scene_lights = space.shading.use_scene_world = True        # so it is lit by its own lanterns, by the same engine
                space.region_3d.view_perspective, space.overlay.show_overlays, space.show_gizmo = "CAMERA", False, False
                space.region_3d.view_camera_zoom = 28.0                                      # the camera's picture is as wide as the view
    bpy.ops.wm.save_mainfile(compress=True, relative_remap=False)
    gone = nameless(out, [sound, *before])
    print("given: %s, %.1f MB, with textures of %.1f MB (%d ends of old paths taken out)" % (out, out.stat().st_size / 1e6, used / 1e6, gone))


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        what, name, *rest = word.split(":")
        shot = SHOTS[name]()
        last = shot.world.scene.frame_end
        if what == "sheet":
            many = int(rest[0]) if rest else 12
            draw(shot, name, [1 + round(k * (last - 1) / max(1, many - 1)) for k in range(many)], int(rest[1]) if len(rest) > 1 else 640, "sheet_" + name)
        elif what == "frames":
            first, final = int(rest[0]), min(int(rest[1]), last)
            shot.told(name)
            draw(shot, name, range(first, final + 1), int(rest[2]) if len(rest) > 2 else 1920)
        elif what == "at":                                       # at:climb:1.0,5.5   some seconds of a shot in full
            draw(shot, name, [int(round(frame(float(t)))) for t in rest[0].split(",")], int(rest[1]) if len(rest) > 1 else 1920, "at_" + name)
        elif what == "plain":                                    # plain:climb:1.0,5.5   or, from beside:   plain:bait:2.9,3.4:-7.5,14.5,1.6>0,17.6,1
            plain(shot, name, [float(t) for t in rest[0].split(",")], rest[1] if len(rest) > 1 else None)
        elif what == "give":                                     # give:climb   a .blend to open by hand, with small textures beside it
            give(shot, name)
        elif what == "sound":                                    # sound:climb   only what the sound needs, no pictures
            shot.told(name)
        elif what == "save":
            ink.ready(shot.world.scene, (1920, 1080))
            bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / ("film_%s.blend" % name)), compress=True)
