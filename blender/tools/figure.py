"""figure.py: a skeleton, weights and moves for anything with two arms and two legs, and for the warden's
two arms seen from their own eyes. Read ../BRIEF.md first.

    import figure
    rig = figure.skeleton(collection)                        # figure.BODY, or your own joints for another build
    figure.hang(body, rig)                                   # one closed mesh onto the bones
    figure.walk(rig, "walk-loop", seconds=1.0, speed=1.2)    # the planted foot goes back at exactly that speed
    figure.act(rig, "fall", 1.5, {0.0: {...}, 0.4: {...}, 1.5: {...}})   # any other move, from poses

The figure stands at the origin, feet on z = 0, and faces -y. Its own left is +x: the bones ending in ".L".

A pose is a dictionary. Angles are degrees away from the rest pose, always in this order:
    "spine": (forward, out, twist)
        forward  the bone's far end goes ahead, toward -y (a foot: the toes come up; a head: it looks down)
        out      the far end goes away from the body's middle (hips, spine, chest, head: toward its own left)
        twist    it turns outward about the upright axis (hips, spine, chest, head: to its own left)
    "at": (x, y, z)                 moves the whole body, in metres
    "pin hand.L": (x, y, z)         holds the wrist at that place; "pin foot.L" holds the ankle
    "aim elbow.L": (x, y, z)        the way a pinned arm's elbow points (left out: back and down); "aim knee.L" (ahead)
    "face foot.L": (forward, out, twist)   how a pinned foot or hand is turned in the world, not on its limb

The warden's arms, in the space of the view (the eye at the origin, x right, y ahead, z up):
    rig = figure.arms(collection)                            # rest pose: both arms ahead, thumbs up, palms in
    figure.act(rig, "strike", 0.5, {0.0: {"pin hand.L": (-0.25, 0.45, -0.05), "curl hand.L": (75, 50, 0)}, ...})
    There "forward" goes ahead (+y) and lifts what points ahead already, "out" is away from the middle, ".L" is
    the warden's left (-x). "curl hand.L": (fingers, thumb, spread) in degrees closes the hand; 75 to 85 grips.
    The bone "grip.L" points straight up at rest, in the closed hand: what assets.json "holds" there stands in
    the hand as it stands in its own file, here in the pictures and in Godot (a BoneAttachment3D on that bone).

What a pose does not name stays as at rest. Between poses everything eases; a hold is the same pose twice.
A two-bone limb is solved by plain geometry here: no constraints, nothing to bake, the same in every Blender.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import kit

BODY = {  # a figure 1.74 m tall, arms a little out. The right side is the mirror of the left.
    "hips": (0.0, 0.0, 0.94), "waist": (0.0, 0.0, 1.08), "chest": (0.0, 0.015, 1.28), "neck": (0.0, 0.02, 1.50), "crown": (0.0, -0.02, 1.74),
    "shoulder": (0.17, 0.02, 1.42), "elbow": (0.32, 0.04, 1.20), "wrist": (0.45, 0.0, 0.98), "fingers": (0.53, -0.02, 0.82),
    "hip": (0.095, 0.0, 0.90), "knee": (0.105, -0.015, 0.49), "ankle": (0.11, 0.03, 0.085), "toes": (0.125, -0.15, 0.0)}
CHAIN = [("hips", "hips", "waist", None), ("spine", "waist", "chest", "hips"), ("chest", "chest", "neck", "spine"), ("head", "neck", "crown", "chest"),
         ("arm", "shoulder", "elbow", "chest"), ("forearm", "elbow", "wrist", "arm"), ("hand", "wrist", "fingers", "forearm"),
         ("thigh", "hip", "knee", "hips"), ("shin", "knee", "ankle", "thigh"), ("foot", "ankle", "toes", "shin")]
MIDDLE = ("hips", "spine", "chest", "head")
FINGERS = ("index", "middle", "ring", "little")
ARMS = {  # the warden's RIGHT arm at rest, thumb up, palm toward the middle, in the space of the view; the left is its mirror
    "shoulder": (0.20, -0.06, -0.28), "elbow": (0.27, 0.17, -0.42), "wrist": (0.19, 0.42, -0.34), "knuckles": (0.185, 0.515, -0.335), "grip": (0.152, 0.507, -0.335),
    "index": ((0.184, 0.518, -0.301), (0.182, 0.565, -0.299), (0.180, 0.605, -0.299)), "middle": ((0.186, 0.523, -0.323), (0.184, 0.573, -0.322), (0.182, 0.616, -0.322)),
    "ring": ((0.186, 0.517, -0.345), (0.184, 0.563, -0.346), (0.182, 0.603, -0.347)), "little": ((0.184, 0.505, -0.365), (0.182, 0.541, -0.367), (0.180, 0.572, -0.369)),
    "thumb": ((0.168, 0.448, -0.304), (0.146, 0.487, -0.284), (0.132, 0.523, -0.276))}
LIMBS = {"hand": ("arm", "forearm", "hand", "elbow", (0.0, 0.8, -0.6)), "foot": ("thigh", "shin", "foot", "knee", (0.0, -1.0, 0.0))}


def scaled(height, joints=None):
    """The joints of a figure `height` metres tall, in the same build."""
    joints = joints or BODY
    size = height / joints["crown"][2]
    return {name: tuple(v * size for v in place) for name, place in joints.items()}


def spot(joints, name, side=""):
    """The place of a joint on one side: the right one is the mirror of the left, unless it has a place of its own, "elbow.R"."""
    if side == ".R" and name + ".R" in joints:
        return Vector(joints[name + ".R"])
    x, y, z = joints[name]
    return Vector((-x if side == ".R" else x, y, z))


def chain_of(joints):
    """The bones that these joints make: (bone, from joint, to joint, parent)."""
    if "knuckles" not in joints:
        return CHAIN
    return [c for c in CHAIN if c[0] != "hand"] + [("hand", "wrist", "knuckles", "forearm"), ("fingers", "knuckles", "fingers", "hand")]


LIKE = {}


def like(rig, joints, outer=None):
    """Clips that were made for another figure, for this rig: from now on each pose is reckoned from the rest pose of `joints` (the other's), with
    this rig's own lengths. So a body may be built in the pose that is best for building it: a statue stands as it stands. `outer`:
    {bone: (the way its outer side looks in this rig's rest pose, the same in the other's)}, where a limb is turned about itself too."""
    LIKE[rig.name] = (dict(joints), dict(outer or {}))


def skeleton(collection, joints=None, more=()):
    """The armature "rig" with sixteen bones, in `collection`. `joints`: places as in BODY; with "knuckles" among them the
    hands end there and two bones "fingers" follow. `more`: further bones, parents first: (name, start, end, parent)."""
    joints = joints or BODY
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, start, end, parent in chain_of(joints):
        for side in ("",) if bone in MIDDLE else (".L", ".R"):
            made = data.edit_bones.new(bone + side)
            made.head, made.tail = spot(joints, start, side), spot(joints, end, side)
            made.align_roll(Vector((0.0, -1.0, 0.0)) if abs(made.vector.normalized().y) < 0.8 else Vector((0.0, 0.0, 1.0)))
            if parent:
                made.parent = data.edit_bones[parent if parent in MIDDLE else parent + side]
    for bone, start, end, parent in more:
        made = data.edit_bones.new(bone)
        made.head, made.tail = Vector(start), Vector(end)
        made.align_roll(Vector((0.0, -1.0, 0.0)) if abs(made.vector.normalized().y) < 0.8 else Vector((0.0, 0.0, 1.0)))
        made.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    return rig


def arms(collection, joints=None):
    """The armature "rig" of the warden's two arms: arm, forearm, hand, grip, and two bones for each finger."""
    joints = joints or ARMS
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    collection.objects.link(rig)
    rig["ahead"] = 1  # it looks along +y, not -y
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for side, flip in ((".L", Vector((-1.0, 1.0, 1.0))), (".R", Vector((1.0, 1.0, 1.0)))):
        chain = [("arm", joints["shoulder"], joints["elbow"], None), ("forearm", joints["elbow"], joints["wrist"], "arm"), ("hand", joints["wrist"], joints["knuckles"], "forearm")]
        for finger in FINGERS + ("thumb",):
            a, b, c = joints[finger]
            chain += [(finger + "1", a, b, "hand"), (finger + "2", b, c, finger + "1")]
        for bone, start, end, parent in chain:
            made = data.edit_bones.new(bone + side)
            made.head, made.tail = Vector(start) * flip, Vector(end) * flip
            made.align_roll(Vector((0.0, 0.0, 1.0)))
            if parent:
                made.parent = data.edit_bones[parent + side]
        grip = data.edit_bones.new("grip" + side)
        grip.head = Vector(joints["grip"]) * flip
        grip.tail = grip.head + Vector((0.0, 0.0, 0.05))
        grip.roll = 0.0
        grip.parent = data.edit_bones["hand" + side]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    return rig


def hang(body, rig, soft=0.03, robe=False):
    """Hangs the mesh `body` on the bones: every point on its nearest bone, blended over `soft` metres into
    the bones joined to it. `robe`: also blend the two legs, for cloth that hangs over both. Points that are
    in a vertex group named as a bone already keep it (hard things: a mask, a hook, a buckle)."""
    mesh = body.data
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    points = points.reshape(-1, 3)
    bones = [b for b in rig.data.bones if b.use_deform and not b.name.startswith("grip")]
    names = [b.name for b in bones]
    far = np.empty((len(points), len(bones)))
    for i, bone in enumerate(bones):
        a, b = np.array(bone.head_local), np.array(bone.tail_local)
        share = np.clip(((points - a) @ (b - a)) / max(float((b - a) @ (b - a)), 1e-9), 0.0, 1.0)
        far[:, i] = np.linalg.norm(points - (a + share[:, None] * (b - a)), axis=1)
    near = far.argmin(axis=1)
    joined = np.eye(len(bones), dtype=bool)
    for i, bone in enumerate(bones):
        if bone.parent is not None and bone.parent.name in names:
            p = names.index(bone.parent.name)
            joined[i, p] = joined[p, i] = True
    if robe:
        for left in ("thigh", "shin"):
            a, b = names.index(left + ".L"), names.index(left + ".R")
            joined[a, b] = joined[b, a] = True
    weight = np.where(joined[near], np.exp(-(far - far[np.arange(len(points)), near][:, None]) / soft), 0.0)
    weight[weight < 0.02] = 0.0
    fourth = np.sort(weight, axis=1)[:, -4][:, None]
    weight = np.where(weight >= np.maximum(fourth, 1e-9), weight, 0.0)
    weight /= weight.sum(axis=1, keepdims=True)
    fixed = {g.index for g in body.vertex_groups if g.name in names}
    kept = {v.index for v in mesh.vertices if any(g.group in fixed and g.weight > 0.0 for g in v.groups)}
    for i, name in enumerate(names):
        group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        for index in np.nonzero(weight[:, i])[0].tolist():
            if index not in kept:
                group.add([index], float(weight[index, i]), "REPLACE")
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig


# ------------------------------------------------------------------------------------------- poses


def _turn(angles, bone, points_down, ahead=False):
    """(forward, out, twist) in degrees as a rotation in the figure's axes."""
    forward, out, twist = (math.radians(v) for v in angles)
    right = -1.0 if bone.endswith(".R") else 1.0
    made = (Matrix.Rotation(twist * right, 3, "Z") @ Matrix.Rotation(out * (-right if points_down else 1.0), 3, "Y")
            @ Matrix.Rotation(forward * (-1.0 if points_down else 1.0), 3, "X"))
    return HALF @ made @ HALF if ahead else made  # the same words for a rig that looks the other way


def _curled(pose):
    """The pose with every "curl hand" worked out on the finger bones."""
    out = dict(pose)
    for side in (".L", ".R"):
        fingers, thumb, spread = pose.get("curl hand" + side, (0.0, 0.0, 0.0))
        for index, finger in enumerate(FINGERS):
            for joint, share in (("1", 1.0), ("2", 1.2)):
                own = pose.get(finger + joint + side, (0.0, 0.0, 0.0))
                out[finger + joint + side] = (own[0] + (spread * (1.5 - index) / 1.5 if joint == "1" else 0.0), own[1], own[2] - fingers * share)
        for joint, share in (("1", 0.35), ("2", 0.75)):  # the thumb closes over them from above
            own = pose.get("thumb" + joint + side, (0.0, 0.0, 0.0))
            out["thumb" + joint + side] = (own[0] - thumb * share * 0.8, own[1], own[2] - thumb * share)
    return out


HALF = Matrix.Rotation(math.pi, 3, "Z")


class Poser:
    """Works out where the bones go for a pose, by plain geometry."""

    def __init__(self, rig):
        self.rig = rig
        self.bones = [b for b in rig.data.bones if b.use_deform]  # parents come first
        self.head = {b.name: b.head_local.copy() for b in self.bones}
        self.tail = {b.name: b.tail_local.copy() for b in self.bones}
        self.rest = {b.name: b.matrix_local.to_3x3() for b in self.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in self.bones}
        self.ahead = bool(rig.get("ahead", 0))
        # the rest pose that the clips mean: this rig's own, or that of another figure (like()); `over` turns the one into the other
        self.from_, self.to_, self.over, self.shift = dict(self.head), dict(self.tail), {}, Vector()
        if rig.name in LIKE:
            self._as(*LIKE[rig.name])

    def _as(self, joints, outer):
        lines = {bone + side: (spot(joints, start, side), spot(joints, end, side)) for bone, start, end, _up in chain_of(joints)
                 for side in (("",) if bone in MIDDLE else (".L", ".R"))}
        for name in (b.name for b in self.bones):
            up, over = self.parent[name], Matrix.Identity(3)
            if name in lines and not name.startswith("foot"):           # a foot is flat on the ground in both
                now, then = self.tail[name] - self.head[name], lines[name][1] - lines[name][0]
                if name in MIDDLE:
                    over = self._frame(then, Vector((1.0, 0.0, 0.0))) @ self._frame(now, Vector((1.0, 0.0, 0.0))).inverted()
                elif name in outer:
                    over = self._frame(then, Vector(outer[name][1])) @ self._frame(now, Vector(outer[name][0])).inverted()
                else:
                    over = now.rotation_difference(then).to_matrix()
            elif name not in lines and up:                               # cloth and the like go with what they hang on
                over = self.over[up]
            self.over[name] = over
            self.from_[name] = lines[name][0] if up is None else self.from_[up] + self.over[up] @ (self.head[name] - self.head[up])
            self.to_[name] = self.from_[name] + over @ (self.tail[name] - self.head[name])
            if up is None:
                self.shift = self.from_[name] - self.head[name]

    def _down(self, name):
        return name.split(".")[0] not in MIDDLE

    def solve(self, pose):
        """{bone: its turn in the figure's axes, away from the rig's own rest pose}, {bone: where its head is}."""
        turn, place = {}, {}
        head = self.from_
        if self.ahead:
            pose = _curled(pose)
        for name in (b.name for b in self.bones):
            up = self.parent[name]
            own = _turn(pose.get(name, (0.0, 0.0, 0.0)), name, self._down(name), self.ahead)
            if up is None:
                turn[name], place[name] = own, head[name] + Vector(pose.get("at", (0.0, 0.0, 0.0)))
            else:
                turn[name] = turn[up] @ own
                place[name] = place[up] + turn[up] @ (head[name] - head[up])
        for kind, (first, second, last, joint, aim) in LIMBS.items():
            for side in (".L", ".R"):
                pin = pose.get("pin " + kind + side)
                if pin is None or first + side not in turn:
                    continue
                a, b, c = first + side, second + side, last + side
                share = pose.get("hold " + kind + side, 1.0)
                if share <= 0.0:
                    continue
                free = {bone: turn[bone].copy() for bone in (a, b, c)}
                way = Vector(pin) - place[a]
                upper, lower = (head[b] - head[a]).length, (head[c] - head[b]).length
                length = min(max(way.length, abs(upper - lower) * 1.01 + 1e-6), (upper + lower) * 0.9995)
                way = way.normalized()
                aim = Vector(aim) if not self.ahead else Vector((0.55 if side == ".R" else -0.55, -0.1, -0.8))
                toward = Vector(pose.get("aim " + joint + side, aim))
                toward = (toward - way * toward.dot(way)).normalized()
                cosine = (upper * upper + length * length - lower * lower) / (2.0 * upper * length)
                middle = place[a] + way * (upper * cosine) + toward * (upper * math.sqrt(max(0.0, 1.0 - cosine * cosine)))
                end = place[a] + way * length
                side_on = way.cross(toward)  # one side for the whole limb: found by each bone's own way, it would turn over in a limb folded tight
                for bone, tip, start, stop in ((a, b, place[a], middle), (b, c, middle, end)):
                    x = (stop - start).normalized()
                    now = Matrix((x, side_on.cross(x), side_on)).transposed()
                    turn[bone] = now @ self._frame(head[tip] - head[bone], Vector(aim)).inverted()
                face = pose.get("face " + kind + side)
                turn[c] = _turn(face, c, True, self.ahead) if face is not None else free[c]
                if share < 1.0:  # taking hold or letting go: between the free limb and the pinned one
                    for bone in (a, b, c):
                        turn[bone] = free[bone].to_quaternion().slerp(turn[bone].to_quaternion(), share).to_matrix()
                    middle = place[a] + turn[a] @ (head[b] - head[a])
                    end = middle + turn[b] @ (head[c] - head[b])
                place[b], place[c] = middle, end
                for name in (b.name for b in self.bones):  # what hangs on the pinned hand comes along
                    if self.parent[name] in turn and name not in (a, b, c) and self._below(name, c):
                        up = self.parent[name]
                        turn[name] = turn[up] @ _turn(pose.get(name, (0.0, 0.0, 0.0)), name, True, self.ahead)
                        place[name] = place[up] + turn[up] @ (head[name] - head[up])
        if self.over:
            turn = {name: made @ self.over[name] for name, made in turn.items()}
        return turn, place

    def _below(self, name, top):
        while name is not None and name != top:
            name = self.parent[name]
        return name == top

    @staticmethod
    def _frame(way, toward):
        """The axes of a limb's bone: along it, and square to it toward the bend."""
        x = way.normalized()
        z = x.cross(toward).normalized()
        return Matrix((x, z.cross(x), z)).transposed()

    def key(self, pose, frame):
        self.write(self.solve(pose)[0], pose, frame)

    def write(self, turn, pose, frame):
        for bone in self.rig.pose.bones:
            if bone.name not in turn:
                continue
            up, rest = self.parent[bone.name], self.rest[bone.name]
            own = (turn[up].inverted() if up else Matrix.Identity(3)) @ turn[bone.name]
            quaternion = (rest.inverted() @ own @ rest).to_quaternion()
            if quaternion.dot(bone.rotation_quaternion) < 0.0:
                quaternion.negate()
            bone.rotation_quaternion = quaternion
            bone.keyframe_insert("rotation_quaternion", frame=frame)
            if up is None:
                bone.location = rest.inverted() @ (Vector(pose.get("at", (0.0, 0.0, 0.0))) + self.shift)
                bone.keyframe_insert("location", frame=frame)


def _action(rig, name):
    old = bpy.data.actions.get(name)
    if old is not None:
        bpy.data.actions.remove(old)
    for bone in rig.pose.bones:
        bone.rotation_mode, bone.rotation_quaternion, bone.location = "QUATERNION", Quaternion(), (0.0, 0.0, 0.0)
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = action
    return action


def _eased(times, values, now, loop):
    """A smooth line through (times, values) that never goes past a key: a key that is a turning point is flat."""
    if len(times) == 1 or now <= times[0]:
        return values[0]
    if now >= times[-1]:
        return values[-1]

    def slope(i):
        before, after = i - 1, i + 1
        if i in (0, len(times) - 1):
            if not loop:
                return 0.0
            low, high = (values[-2], times[0] - (times[-1] - times[-2])), (values[1], times[-1] + times[1] - times[0])
            left = low if i == 0 else (values[i - 1], times[i - 1])
            right = high if i else (values[1], times[1])
        else:
            left, right = (values[before], times[before]), (values[after], times[after])
        a, b = values[i] - left[0], right[0] - values[i]
        if a * b <= 0.0:
            return 0.0
        steady = (right[0] - left[0]) / (right[1] - left[1])
        limit = 3.0 * min(abs(a) / (times[i] - left[1]), abs(b) / (right[1] - times[i]))
        return math.copysign(min(abs(steady), limit), steady)

    k = max(i for i in range(len(times) - 1) if times[i] <= now)
    wide = times[k + 1] - times[k]
    s = (now - times[k]) / wide
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * values[k] + (s ** 3 - 2 * s ** 2 + s) * wide * slope(k)
            + (3 * s ** 2 - 2 * s ** 3) * values[k + 1] + (s ** 3 - s ** 2) * wide * slope(k + 1))


def between(poses, now, loop=False):
    """The pose at second `now` of {second: pose}."""
    times, out = sorted(poses), {}
    for key in {k for p in poses.values() for k in p}:
        pinned = key.startswith("pin ")
        if pinned:  # let go and take hold over the time between two poses
            held = [1.0 if key in poses[t] else 0.0 for t in times]
            out["hold " + key[4:]] = _eased(times, held, now, loop)
            spots = [t for t in times if key in poses[t]]
            rows = [poses[t][key] for t in spots]
        elif key.startswith(("aim ", "face ")):
            spots = [t for t in times if key in poses[t]]
            rows = [poses[t][key] for t in spots]
        else:
            spots, rows = times, [poses[t].get(key, (0.0, 0.0, 0.0)) for t in times]
        out[key] = tuple(_eased(spots, [r[i] for r in rows], now, loop and spots == times) for i in range(3))
    return out


def act(rig, name, seconds, poses):
    """An animation from {second: pose}, one key a frame. A name that ends in "-loop" must have the same
    pose at 0 and at `seconds`."""
    loop = name.endswith("-loop")
    if loop and poses[max(poses)] != poses[min(poses)]:
        raise ValueError("%s: a loop's last pose must be its first" % name)
    action, poser = _action(rig, name), Poser(rig)
    for frame in range(round(seconds * kit.FPS) + 1):
        poser.key(between(poses, frame / kit.FPS, loop), frame)
    return action


def walk(rig, name, seconds, speed, stance=0.62, lift=0.09, lean=6.0, bob=0.015, sway=0.02, hip_twist=6.0, swing=22.0, heel=38.0, extra=None):
    """A walk on the spot, one full cycle (two steps). `speed`: m/s the game moves it at; the planted foot goes
    back that fast. `stance`: the share of the cycle a foot is down (over 0.5 walks, under 0.5 runs). `lift`:
    how high the feet come (a dragging foot: 0.03). `extra(phase)`: a pose laid over this one, for its character:
    angles are added; phase 0 to 1, at 0 the left foot lands. The hips sink by themselves until the legs reach."""
    poses, action, poser = stride(rig, seconds, speed, stance, lift, lean, bob, sway, hip_twist, swing, heel, extra), _action(rig, name), Poser(rig)
    for frame, pose in enumerate(poses):
        poser.key(pose, frame)
    return action


def stride(rig, seconds, speed, stance=0.62, lift=0.09, lean=6.0, bob=0.015, sway=0.02, hip_twist=6.0, swing=22.0, heel=38.0, extra=None):
    """The poses of walk(), one for each frame, first to last."""
    poser = Poser(rig)
    count, down = round(seconds * kit.FPS), speed * seconds * stance
    ankle, toes = {s: poser.head["foot" + s] for s in (".L", ".R")}, {s: poser.tail["foot" + s] for s in (".L", ".R")}

    def foot(side, phase):
        """Where the ankle is and how far the toes are up. The foot turns about its heel, then its toes."""
        if phase < stance:
            share = phase / stance
            ahead, up = -down / 2.0 + down * share, 0.0
            pitch = 14.0 * max(0.0, 1.0 - share / 0.12) - heel * max(0.0, (share - 0.68) / 0.32) ** 1.5
        else:
            share = (phase - stance) / (1.0 - stance)
            smooth = share * share * (3.0 - 2.0 * share)
            ahead, up = down / 2.0 - down * smooth, lift * math.sin(math.pi * share) ** 1.2
            pitch = -heel + (heel + 14.0) * min(1.0, share * 1.15) ** 0.8
        a, t = ankle[side], toes[side]
        pivot = Vector((a.x, a.y + 0.28 * abs(t.y - a.y), 0.0)) if pitch > 0.0 else Vector((t.x, t.y, 0.0))
        place = pivot + Matrix.Rotation(math.radians(-pitch), 3, "X") @ (a - pivot)
        return place + Vector((0.0, ahead - (a.y + t.y) / 2.0, up)), pitch

    def pose(phase, sink):
        wave, now = math.cos(2.0 * math.pi * phase), 2.0 * math.pi * (phase - stance / 2.0)
        out = {"at": (sway * math.cos(now), 0.0, bob * math.cos(2.0 * now) - sink), "hips": (lean * 0.3, 0.0, -hip_twist * wave),
               "spine": (lean * 0.4, 0.0, hip_twist * wave), "chest": (lean * 0.3, 0.0, hip_twist * wave), "head": (-lean * 0.6, 0.0, -hip_twist * wave),
               "arm.L": (-swing * wave, -24.0, 0.0), "arm.R": (swing * wave, -24.0, 0.0),
               "forearm.L": (12.0 + 8.0 * (1.0 - wave), 0.0, 0.0), "forearm.R": (12.0 + 8.0 * (1.0 + wave), 0.0, 0.0)}
        for side, shift in ((".L", 0.0), (".R", 0.5)):
            place, pitch = foot(side, (phase + shift) % 1.0)
            out["pin foot" + side], out["face foot" + side] = tuple(place), (pitch, 0.0, 0.0)
        for key, value in (extra(phase) if extra else {}).items():
            out[key] = tuple(a + b for a, b in zip(out.get(key, (0.0, 0.0, 0.0)), value)) if not key.startswith(("pin ", "aim ", "face ")) else value
        return out

    leg = (poser.head["shin.L"] - poser.head["thigh.L"]).length + (poser.head["foot.L"] - poser.head["shin.L"]).length
    sink = 0.0
    while sink < 0.5 * leg:  # down until both legs reach the ground they stand on, all the way round
        worst = 0.0
        for frame in range(count):
            now = pose(frame / count, sink)
            _turned, place = poser.solve({k: v for k, v in now.items() if not k.startswith("pin ")})
            worst = max(worst, max((Vector(now["pin foot" + s]) - place["thigh" + s]).length for s in (".L", ".R")))
        if worst <= 0.997 * leg:
            break
        sink += 0.005
    return [pose((frame / count) % 1.0, sink) for frame in range(count + 1)]
