"""arms_base.py: the warden's two bare arms on one skeleton: the base of arms_a, arms_b and arms_c. Real things under it:
the hand of Godot XR Tools (Miodrag Sejic, CC0, https://github.com/GodotVR/godot-xr-tools) and the arm of "Body Male - Realistic" (Dan Ulrich, in Blender
Studio's Human Base Meshes, CC0), brought to the build of somebody of fifty who has hauled rope and swung a hammer all his life (make/arms_form.py).

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/arms_base.py        writes out/arms_base.glb

    import arms_base as arms
    body, rig = arms.build(collection)                       # the skin and its bones
    arms.act(rig, "strike", 0.5, {0.0: {...}, 0.5: {...}})    # a clip from poses, as figure.act()

The space is the warden's view: the eye is the origin, x right, y ahead, z up, metres. ".L" is the warden's left (-x).
Bones of a side: arm, forearm, twist, hand, grip, index1-3, middle1-3, ring1-3, little1-3, thumb1-3.
Every bone's y runs along it. A turn about its own +x bends it the way it closes: fingers and thumb into the palm, the wrist
toward the palm, the elbow. The same sign everywhere, on both sides. Its own z looks to the palm's side.
"""
import json
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_form
import base
import bmesh
import bpy
import figure
import kit
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

FINGERS = figure.FINGERS
DIGITS = FINGERS + ("thumb",)
OLD = {"index": "Index", "middle": "Middle", "ring": "Ring", "little": "Little", "thumb": "Thumb"}
HAND = ["hand"] + [d + k for d in DIGITS for k in "123"]          # the bones of the hand alone, parents first
BONES = ["arm", "forearm", "twist", "hand"] + HAND[1:]            # those that carry skin
UP = {"arm": None, "forearm": "arm", "twist": "forearm", "hand": "forearm", "grip": "hand", **{d + "1": "hand" for d in DIGITS}, **{d + "2": d + "1" for d in DIGITS}, **{d + "3": d + "2" for d in DIGITS}}

JOINTS = {  # the skeleton at rest, RIGHT side, in the view: head, tail, and the way the bone's z looks (the palm's side). The left is its mirror. Never change it: the clips hang on it.
    "arm": ((0.188, -0.0995, -0.256), (0.27, 0.17, -0.42), (-0.50318, 0.55579, 0.66174)),
    "forearm": ((0.27, 0.17, -0.42), (0.19, 0.42, -0.34), (-0.48112, -0.40308, 0.77849)),
    "twist": ((0.23, 0.295, -0.38), (0.19, 0.42, -0.34), (-0.48112, -0.40308, 0.77849)),
    "hand": ((0.19, 0.42, -0.34), (0.18512, 0.51302, -0.31678), (-0.99067, -0.0182, -0.13504)),
    "grip": ((0.16909, 0.49692, -0.32992), (0.16909, 0.49692, -0.27992), None),
    "index1": ((0.2013, 0.50627, -0.29066), (0.19084, 0.54317, -0.2801), (-0.95252, -0.20582, -0.22438)),
    "index2": ((0.19084, 0.54317, -0.2801), (0.17296, 0.56117, -0.27757), (-0.6958, -0.64672, -0.31245)),
    "index3": ((0.17296, 0.56117, -0.27757), (0.15484, 0.57259, -0.27744), (-0.50616, -0.79944, -0.32358)),
    "middle1": ((0.20547, 0.51305, -0.31425), (0.19243, 0.55485, -0.30436), (-0.95623, -0.27395, -0.10282)),
    "middle2": ((0.19243, 0.55485, -0.30436), (0.17056, 0.57253, -0.29938), (-0.64285, -0.72834, -0.23722)),
    "middle3": ((0.17056, 0.57253, -0.29938), (0.15023, 0.58166, -0.29679), (-0.42271, -0.86303, -0.27657)),
    "ring1": ((0.20278, 0.51169, -0.33761), (0.18906, 0.55007, -0.33088), (-0.94315, -0.3253, -0.06822)),
    "ring2": ((0.18906, 0.55007, -0.33088), (0.16708, 0.5656, -0.32836), (-0.58204, -0.79953, -0.14822)),
    "ring3": ((0.16708, 0.5656, -0.32836), (0.14594, 0.57305, -0.32729), (-0.33538, -0.92702, -0.16779)),
    "little1": ((0.19501, 0.50772, -0.35903), (0.18203, 0.53858, -0.35554), (-0.9201, -0.39048, 0.03077)),
    "little2": ((0.18203, 0.53858, -0.35554), (0.16607, 0.54934, -0.35333), (-0.56091, -0.82761, -0.02086)),
    "little3": ((0.16607, 0.54934, -0.35333), (0.14826, 0.55548, -0.35225), (-0.32781, -0.94402, -0.037)),
    "thumb1": ((0.17734, 0.4281, -0.31621), (0.16018, 0.45841, -0.28554), (0.08707, 0.73248, -0.67519)),
    "thumb2": ((0.16018, 0.45841, -0.28554), (0.1441, 0.48841, -0.27046), (0.22491, 0.53102, -0.81697)),
    "thumb3": ((0.1441, 0.48841, -0.27046), (0.13383, 0.51266, -0.26736), (0.35905, 0.26653, -0.89445))}

unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
turn = lambda axis, degrees: np.array(Matrix.Rotation(math.radians(degrees), 3, Vector(axis)))
soft = lambda x: np.clip(x, 0.0, 1.0) ** 2 * (3.0 - 2.0 * np.clip(x, 0.0, 1.0))


# ------------------------------------------------------------------------------------------------ the hand, in its own axes
# x out of its back, y along the fingers, z toward the thumb: the right hand
def source():
    """The hand of XR Tools without its loose nails: points, faces, UVs of the corners, shares of the bones HAND, joints, nails."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(base.HERE / "xr_hand" / "xr_hand.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    item, frame = next(o for o in new if o.type == "MESH" and "Hand" in o.name), next(o for o in new if o.type == "ARMATURE")
    joints = {b.name[:-2]: np.array(b.head_local) for b in frame.data.bones}
    groups = [g.name[:-2] for g in item.vertex_groups]
    shape = bmesh.new()
    shape.from_mesh(item.data)
    pieces = sorted(kit.islands(shape), key=len, reverse=True)
    nails = {}
    for piece in pieces[1:]:
        middle = np.mean([v.co for v in piece], 0)
        if middle[1] < 0.0:
            continue                                                # the lid at the wrist
        digit = min(DIGITS, key=lambda d: np.linalg.norm(joints[OLD[d] + "_Tip"] - middle))
        faces = {f for v in piece for f in v.link_faces}
        number = {v: k for k, v in enumerate(piece)}
        nails[digit] = (np.array([v.co for v in piece]), [[number[v] for v in f.verts] for f in faces], unit(sum((np.array(f.normal) * f.calc_area() for f in faces), np.zeros(3))))
    bmesh.ops.delete(shape, geom=[v for piece in pieces[1:] for v in piece], context="VERTS")
    bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=1e-6)
    bmesh.ops.join_triangles(shape, faces=shape.faces, angle_face_threshold=math.radians(60), angle_shape_threshold=math.radians(60), cmp_uvs=False)
    shape.verts.index_update()
    shape.verts.ensure_lookup_table()
    deform, layer = shape.verts.layers.deform.active, shape.loops.layers.uv.active
    spots, faces = np.array([v.co for v in shape.verts]), [[v.index for v in f.verts] for f in shape.faces]
    flat = [[tuple(loop[layer].uv) for loop in f.loops] for f in shape.faces]
    share = np.zeros((len(spots), len(HAND)))
    for v in shape.verts:
        for g, w in v[deform].items():
            old = groups[g]
            digit = next((d for d in DIGITS if old.startswith(OLD[d])), None)
            part = old.split("_")[-1]
            if digit is None or (part == "Metacarpal" and digit != "thumb"):
                bone = "hand"
            else:
                bone = digit + ({"Metacarpal": "1", "Proximal": "2", "Distal": "3", "Tip": "3"} if digit == "thumb" else {"Proximal": "1", "Intermediate": "2", "Distal": "3", "Tip": "3"})[part]
            share[v.index, HAND.index(bone)] += w
    share /= share.sum(1, keepdims=True)
    shape.free()
    for old in new:
        bpy.data.objects.remove(old)
    bed = np.full(len(spots), -1)                                   # the skin under each nail comes up to the nail: one closed skin, with a groove round it
    for digit, (points, plate, looks) in nails.items():
        over = BVHTree.FromPolygons(points.tolist(), plate)
        for k in np.nonzero(np.linalg.norm(spots - points.mean(0), axis=1) < 0.016)[0]:
            hit = None
            for start in (0.0060, 0.0045):                          # from outside, down onto the nail
                got = over.ray_cast(Vector(spots[k] + looks * start), Vector(-looks), start + 0.0012)
                if got[0] is not None:
                    hit = np.array(got[0])
                    break
            if hit is not None:
                spots[k], bed[k] = hit, DIGITS.index(digit)
    chain = {d: [joints[OLD[d] + p] for p in (("_Metacarpal", "_Proximal", "_Distal", "_Tip") if d == "thumb" else ("_Proximal", "_Intermediate", "_Distal", "_Tip"))] for d in DIGITS}
    return spots, faces, flat, share, chain, nails, bed


def neighbours(faces, count):
    """For smoothing: who is joined to whom."""
    pairs = {(min(a, b), max(a, b)) for f in faces for a, b in zip(f, f[1:] + f[:1])}
    a, b = np.array(sorted(pairs)).T
    return np.concatenate([a, b]), np.concatenate([b, a]), np.bincount(np.concatenate([a, b]), minlength=count).astype(float)


def relax(spots, links, share, times=1, much=0.5):
    """Smooths the points as far as `share` says."""
    a, b, many = links
    for _k in range(times):
        middle = np.zeros_like(spots)
        np.add.at(middle, a, spots[b])
        spots = spots + (middle / many[:, None] - spots) * (much * share)[:, None]
    return spots


def normals_of(spots, faces):
    out = np.zeros_like(spots)
    for f in faces:
        p = spots[f]
        n = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        out[f] += n
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def tree_of(spots, faces):
    return BVHTree.FromPolygons(spots.tolist(), faces)


def axes(chain, nails):
    """For every finger bone its own axes as columns: x bends it (plus closes), y runs along it, z looks to the palm."""
    out = {}
    for digit in DIGITS:
        ways = [unit(b - a) for a, b in zip(chain[digit], chain[digit][1:])]
        back = nails[digit][2]                                      # the nail looks out of the finger's back
        across = unit(np.cross(ways[2], -back))
        for k, y in enumerate(ways):
            x = unit(across - y * (across @ y))
            out[digit + str(k + 1)] = np.stack([x, y, np.cross(x, y)], 1)
    return out


def skinned(spots, share, chain, frames, bends, soft_=True):
    """The hand with its bones turned: `bends` {bone: turn in the hand's axes, about its own head}. Returns the points and the chain there.
    Turns are blended as turns (dual quaternions), so nothing falls in."""
    turns, places, rest = {"hand": np.eye(3)}, {"hand": np.zeros(3)}, {"hand": np.zeros(3)}
    after = {}
    for digit in DIGITS:
        up = "hand"
        for k in range(3):
            bone = digit + str(k + 1)
            rest[bone] = chain[digit][k]
            turns[bone] = turns[up] @ bends.get(bone, np.eye(3))
            places[bone] = places[up] + turns[up] @ (rest[bone] - rest[up])
            up = bone
        after[digit] = [places[digit + k] for k in "123"] + [places[digit + "3"] + turns[digit + "3"] @ (chain[digit][3] - chain[digit][2])]
    if not soft_:
        out = np.zeros_like(spots)
        for k, bone in enumerate(HAND):
            out += share[:, k:k + 1] * ((spots - rest[bone]) @ turns[bone].T + places[bone])
        return out, after, turns
    real, dual = np.zeros((len(HAND), 4)), np.zeros((len(HAND), 4))
    for k, bone in enumerate(HAND):
        q = Matrix(turns[bone]).to_quaternion()
        q = -q if q.w < 0.0 else q
        move = places[bone] - turns[bone] @ rest[bone]
        real[k], dual[k] = q, 0.5 * np.array(Quaternion((0.0, *move)) @ q)
    a, b = share @ real, share @ dual
    long = np.linalg.norm(a, axis=1, keepdims=True)
    a, b = a / long, b / long
    w, v, wd, vd = a[:, :1], a[:, 1:], b[:, :1], b[:, 1:]
    return spots + 2.0 * np.cross(v, np.cross(v, spots) + w * spots) + 2.0 * (w * vd - wd * v + np.cross(v, vd)), after, turns


def section(spots, links, mine, origin, frame, far):
    """How wide and deep the flesh of a finger is, `far` along a bone: (across from, to, deep from, to), from the bone's line."""
    a, b, _many = links
    keep = mine[a] & mine[b] & (a < b)
    p, q = (spots[a[keep]] - origin) @ frame, (spots[b[keep]] - origin) @ frame
    through = (p[:, 1] - far) * (q[:, 1] - far) < 0.0
    p, q = p[through], q[through]
    s = ((far - p[:, 1]) / (q[:, 1] - p[:, 1]))[:, None]
    at = p + (q - p) * s
    return at[:, 0].min(), at[:, 0].max(), at[:, 2].min(), at[:, 2].max()


LONG = {"index": (39.0, 25.0, 21.0), "middle": (44.0, 28.0, 22.0), "ring": (40.5, 26.5, 22.0), "little": (33.0, 19.0, 18.5), "thumb": (45.5, 36.5, 26.0)}      # bones, in millimetres
WIDE = {  # what a man's working hand measures (millimetres), across and deep: at the middle of the first bone, the middle joint, the middle of the second, the end joint, the nail
    "index": ((21.5, 20.5), (22.5, 20.0), (20.5, 18.0), (20.5, 17.0), (19.0, 14.5)), "middle": ((21.5, 21.0), (22.5, 20.5), (20.5, 18.5), (20.5, 17.5), (19.0, 15.0)),
    "ring": ((20.0, 19.5), (21.0, 19.0), (19.0, 17.5), (19.0, 16.5), (17.8, 14.0)), "little": ((17.5, 17.5), (18.5, 17.0), (17.0, 15.5), (17.0, 14.5), (15.8, 12.5)),
    "thumb": ((27.0, 24.0), (25.5, 22.5), (23.0, 21.0), (26.0, 21.0), (24.5, 17.0))}


def broad(spots, links, share, chain, frames, tell=False):
    """The fingers in a worker's measures: each cross-section is stretched to WIDE about its own middle."""
    out = spots.copy()
    for digit in DIGITS:
        cols = [HAND.index(digit + k) for k in "123"]
        mine = share[:, cols].sum(1) > 0.5
        bones = [digit + "2", digit + "3"] if digit == "thumb" else [digit + k for k in "123"]
        knots = []
        rows = list(WIDE[digit])
        first, second, third = (digit + k for k in "123")
        heads = {digit + str(k + 1): chain[digit][k] for k in range(3)}
        size = {digit + str(k + 1): np.linalg.norm(chain[digit][k + 1] - chain[digit][k]) for k in range(3)}
        if digit == "thumb":
            marks = [(second, 0.12), (second, 0.35), (second, 0.62), (third, 0.0), (third, 0.62)]
        else:
            marks = [(first, 0.66), (second, 0.0), (second, 0.5), (third, 0.0), (third, 0.55)]
        measured = {}
        for (bone, t), (wide, deep) in zip(marks, rows):
            got = section(spots, links, mine, heads[bone], frames[bone], t * size[bone])
            measured.setdefault(bone, []).append((t, wide / 1000.0 / (got[1] - got[0]), deep / 1000.0 / (got[3] - got[2]), (got[0] + got[1]) / 2, (got[2] + got[3]) / 2))
            if tell:
                print("%-8s at %.2f: %.1f x %.1f mm, to be %.1f x %.1f" % (bone, t, 1000 * (got[1] - got[0]), 1000 * (got[3] - got[2]), wide, deep))
        order = [b for b in (first, second, third) if b in measured]
        for k, bone in enumerate(order):                            # each bone's list runs on into its neighbours
            if k + 1 < len(order):
                after = measured[order[k + 1]][0]
                if after[0] < 0.2:
                    got = section(spots, links, mine, heads[bone], frames[bone], size[bone] * 0.999)
                    measured[bone].append((1.0, after[1], after[2], (got[0] + got[1]) / 2, (got[2] + got[3]) / 2))
            if k and measured[bone][0][0] > 0.0:
                before = measured[order[k - 1]][-1]
                got = section(spots, links, mine, heads[bone], frames[bone], 1e-4)
                measured[bone].insert(0, (0.0, before[1], before[2], (got[0] + got[1]) / 2, (got[2] + got[3]) / 2))
        move = np.zeros_like(spots)
        for bone in order:
            rows_ = np.array(measured[bone])
            here = (spots - heads[bone]) @ frames[bone]
            t = here[:, 1] / size[bone]
            across, deep = np.interp(t, rows_[:, 0], rows_[:, 1]), np.interp(t, rows_[:, 0], rows_[:, 2])
            a, d = np.interp(t, rows_[:, 0], rows_[:, 3]), np.interp(t, rows_[:, 0], rows_[:, 4])
            step = np.stack([(here[:, 0] - a) * (across - 1.0), np.zeros(len(t)), (here[:, 2] - d) * (deep - 1.0)], 1)
            if bone == first and digit != "thumb":
                step *= soft((t - 0.20) / 0.40)[:, None]
            if bone == second and digit == "thumb":
                step *= soft((t + 0.35) / 0.45)[:, None]
            move += share[:, HAND.index(bone)][:, None] * (step @ frames[bone].T)
        out += move
    return out


def stretched(spots, share, chain, frames):
    """The fingers' bones in a worker's lengths (LONG)."""
    out, after = share[:, :1] * spots, {}
    for digit in DIGITS:
        place, after[digit] = chain[digit][0], [chain[digit][0]]
        for k in range(3):
            bone, y = digit + str(k + 1), frames[digit + str(k + 1)][:, 1]
            much = np.eye(3) + (LONG[digit][k] / 1000.0 / np.linalg.norm(chain[digit][k + 1] - chain[digit][k]) - 1.0) * np.outer(y, y)
            out = out + share[:, HAND.index(bone)][:, None] * ((spots - chain[digit][k]) @ much.T + place)
            place = place + much @ (chain[digit][k + 1] - chain[digit][k])
            after[digit].append(place)
    return out, after


def centred(spots, faces, chain, frames, share):
    """The joints where they lie in a real finger: 42 parts of 100 under the skin of its back. The knuckles themselves 11 mm under it."""
    tree, after = tree_of(spots, faces), {d: list(c) for d, c in chain.items()}
    for digit in DIGITS:
        for k in range(1 if digit == "thumb" else 0, 3):
            here, palm = chain[digit][k], (frames[digit + str(k + 1)][:, 2] + (frames[digit + str(k)][:, 2] if k else 0.0))
            palm = unit(palm)
            back = tree.ray_cast(Vector(here), Vector(-palm), 0.05)[3]
            front = tree.ray_cast(Vector(here), Vector(palm), 0.05)[3]
            if back is None or front is None:
                print("no skin found about", digit, k + 1)
                continue
            deep = 0.42 * (back + front) if (k or digit == "thumb") else 0.0110
            after[digit][k] = here + palm * (deep - back)
        k = 3                                                       # the end of the last bone: the middle of the finger's end
        last = frames[digit + "3"]
        here = (spots - after[digit][2]) @ last
        mine = share[:, HAND.index(digit + "3")] > 0.6
        top = here[mine][:, 1].max()
        low = here[mine & (here[:, 1] > 0.75 * top)]
        after[digit][3] = after[digit][2] + last @ np.array([(low[:, 0].min() + low[:, 0].max()) / 2, top - 0.004, (low[:, 2].min() + low[:, 2].max()) / 2])
    return after


RELAXED = {"index": (4.0, 12.0, 30.0, 14.0), "middle": (0.0, 14.0, 33.0, 15.0), "ring": (-4.0, 17.0, 35.0, 16.0), "little": (-9.0, 21.0, 33.0, 15.0)}      # spread, and how far each joint is bent at rest


def relaxed(spots, share, chain, frames):
    """The hand at rest: fingers nearly side by side and a little bent, the thumb ready to close over them."""
    bends = {}
    for digit in FINGERS:
        spread, first, second, third = RELAXED[digit]
        way = [unit(b - a) for a, b in zip(chain[digit], chain[digit][1:])]
        aside = turn((1, 0, 0), spread - math.degrees(math.atan2(way[0][2], way[0][1])))
        now = math.degrees(math.asin(-way[0][0]))
        bends[digit + "1"] = turn(aside @ frames[digit + "1"][:, 0], first - now) @ aside
        for k, to in ((1, second), (2, third)):
            x = frames[digit + str(k + 1)][:, 0]
            now = math.degrees(math.atan2(np.cross(way[k - 1], way[k]) @ x, way[k - 1] @ way[k]))
            bends[digit + str(k + 1)] = turn(x, to - now)
    bends["thumb1"] = turn((0, 1, 0), -24.0) @ turn((1, 0, 0), -6.0)
    bends["thumb2"] = turn(frames["thumb2"][:, 0], 6.0)
    bends["thumb3"] = turn(frames["thumb3"][:, 0], 10.0)
    out, after, turns = skinned(spots, share, chain, frames, bends)
    return out, after, {b: turns[b] @ f for b, f in frames.items()}, turns


def round_about(faces, some):
    """The points that share a face with `some`, without them."""
    some = set(some)
    return {k for f in faces if some & set(f) for k in f} - some


def nail(spots, faces, frames, bed):
    """Short, broad nails as part of the skin: a bowed plate, a fold of skin round it, its free edge just short of the finger's end.
    Returns the points and, for each point, 1 on the plate."""
    plate = np.zeros(len(spots))
    out = spots.copy()
    for number, digit in enumerate(DIGITS):
        mine = np.nonzero(bed == number)[0]
        edge_ = round_about(faces, mine)
        way = frames[digit + "3"]
        middle = out[mine].mean(0)
        back = unit(-way[:, 2])
        for _k in range(3):                                         # the nail's own frame: fitted to the points under it
            along = unit(way[:, 1] - back * (way[:, 1] @ back))
            across = np.cross(along, back)
            own = np.stack([across, along, back], 1)
            q = (out - middle) @ own
            high = {k for k in mine if q[k, 2] > np.median(q[mine, 2]) - 0.0002 and abs(q[k, 0]) < 0.0035}
            rim = (round_about(faces, high) | set(mine)) - high
            ring = np.array(sorted(rim))
            flat = np.linalg.lstsq(np.column_stack([q[ring, 0], q[ring, 1], np.ones(len(ring))]), q[ring, 2], rcond=None)[0]
            back = unit(own @ np.array([-flat[0], -flat[1], 1.0]))
            middle = out[ring].mean(0)
        fold = np.array(sorted(round_about(faces, set(high) | rim)))
        along = unit(way[:, 1] - back * (way[:, 1] @ back))
        across = np.cross(along, back)
        own = np.stack([across, along, back], 1)
        q = (out - middle) @ own
        inner = np.array(sorted(high))
        a, low, top = np.abs(q[ring, 0]).max(), q[ring, 1].min(), q[ring, 1].max()
        wide = {"index": 5.9, "middle": 6.1, "ring": 5.7, "little": 4.9, "thumb": 7.9}[digit] / 1000.0
        long = {"index": 11.0, "middle": 11.3, "ring": 10.8, "little": 9.2, "thumb": 13.6}[digit] / 1000.0
        bow = {"thumb": 14.0}.get(digit, 8.6) / 1000.0
        lift = 0.0009
        form = lambda x, y: lift - (bow - np.sqrt(np.maximum(bow ** 2 - x ** 2, 1e-9))) * 0.92 - 0.004 * ((y - 0.4 * long) / long) ** 2 * 0.35
        for group, over in ((inner, 0.0), (ring, 0.0), (fold, 1.0)):
            x, y = q[group, 0] / a * wide, top + (q[group, 1] - top) * (long / (top - low))
            if over:
                r = q[group]
                x = np.sign(r[:, 0]) * np.minimum(np.abs(r[:, 0]) / a * wide, wide + 0.0016)
                end = soft((r[:, 1] - top + 0.0022) / 0.003)           # before the free edge the flesh lies lower
                z = form(np.clip(x, -wide, wide), y) + 0.00035 - 0.00115 * end - np.maximum(np.abs(x) - wide, 0.0) * 0.55
                q[group] = np.stack([x, np.where(r[:, 1] > low, np.maximum(y, top - long - 0.0012), y), np.where(end > 0.6, np.minimum(r[:, 2], z), z)], 1)
            else:
                q[group] = np.stack([x, y, form(x, y) - (0.0002 if group is ring else 0.0)], 1)
        moved = np.concatenate([inner, ring, fold])
        out[moved] = q[moved] @ own.T + middle
        plate[inner], plate[ring] = 1.0, 1.0
        print("nail of the %s: %d points on it, %d round it, %d in the fold" % (digit, len(inner), len(ring), len(fold)))
    return out, plate


def even(spots, faces, links, share, times=8):
    """Takes the small dents out without taking size away (once smoother, once back)."""
    for _k in range(times):
        spots = relax(spots, links, share, 1, 0.50)
        spots = relax(spots, links, share, 1, -0.52)
    return spots


def swell(spots, faces, where, way, wide, high, along=None, long=None):
    """A soft bump of `high` metres at `where`, on the side that looks along `way`; `along`, `long`: drawn out in one direction."""
    off = spots - where
    if along is not None:
        t = off @ along
        off = off - np.outer(t, along) * (1.0 - wide / long)
    looks = np.clip(normals_of(spots, faces) @ way, 0.0, 1.0)
    return spots + np.outer(high * np.exp(-(np.linalg.norm(off, axis=1) / wide) ** 2) * soft(looks * 1.6), way)


def worker(h):
    """What work does to a hand: broad knuckles with valleys between, thick heels of the palm, no dents."""
    spots, faces, share, chain, frames, links = (h[k] for k in ("spots", "faces", "share", "chain", "frames", "links"))
    near = np.min([np.linalg.norm(spots - c[1], axis=1) for d, c in chain.items() if d != "thumb"], 0)
    calm = soft((near - 0.012) / 0.010) * soft((spots[:, 1] + 0.024) / 0.012)      # not the finger joints, not the ring where the arm begins
    calm *= 1.0 - share[:, [HAND.index(d + k) for d in FINGERS for k in "23"]].sum(1)
    calm *= 1.0 - share[:, [HAND.index("thumb3")]].sum(1)
    spots = even(spots, faces, links, calm, 14)
    out = np.array([1.0, 0.0, 0.0])
    for digit, high, wide in (("index", 3.0, 8.5), ("middle", 3.7, 9.0), ("ring", 3.0, 8.0), ("little", 2.6, 7.0)):
        at = chain[digit][0]
        spots = swell(spots, faces, at + out * 0.010, out, wide / 1000.0, high / 1000.0)
    for a, b in zip(FINGERS, FINGERS[1:]):
        spots = swell(spots, faces, (chain[a][0] + chain[b][0]) / 2 + out * 0.009 + np.array([0, 0.004, 0]), out, 0.0055, -0.0023)
    for digit in FINGERS:                                          # the middle joints
        back = unit(-(frames[digit + "1"][:, 2] + frames[digit + "2"][:, 2]))
        spots = swell(spots, faces, chain[digit][1] + back * 0.008, back, 0.0070, 0.0016)
    palm = np.array([-1.0, 0.0, 0.0])
    spots = swell(spots, faces, np.array([-0.026, 0.022, -0.028]), unit((-1, 0, -0.5)), 0.022, 0.0025)       # the heel at the little finger's side
    h["spots"] = spots
    return h


def hand():
    """The right hand at rest, in its own axes."""
    spots, faces, flat, share, chain, nails, bed = source()
    links = neighbours(faces, len(spots))
    chain = centred(spots, faces, chain, axes(chain, nails), share)
    frames = axes(chain, nails)
    spots, chain = stretched(spots, share, chain, frames)
    spots = broad(spots, links, share, chain, frames)
    spots, chain, frames, turns = relaxed(spots, share, chain, frames)
    h = worker({"spots": spots, "faces": faces, "flat": flat, "share": share, "chain": chain, "frames": frames, "links": links})
    h["spots"], h["plate"] = nail(h["spots"], faces, frames, bed)
    return rounder(h)


def rounder(h, bow=21.0, least=0.0028):
    """More points where the skin turns fast from one to the next, set out on the round form (Phong's tessellation): a finger near the eye had corners."""
    spots, faces, flat, share, plate = h["spots"], h["faces"], h["flat"], h["share"], h["plate"]
    ways = normals_of(spots, faces)
    count = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
    new, more, own, nails = {}, [], [], []
    for (a, b), times in sorted(count.items()):
        size = np.linalg.norm(spots[a] - spots[b])
        if times < 2 or size < least or max(plate[a], plate[b]) > 0.0 or ways[a] @ ways[b] > math.cos(math.radians(bow)):
            continue
        m = (spots[a] + spots[b]) / 2.0
        out = sum(m - ((m - spots[k]) @ ways[k]) * ways[k] for k in (a, b)) / 2.0
        new[(a, b)] = len(spots) + len(more)
        more.append(m + 0.75 * (out - m))
        own.append((share[a] + share[b]) / 2.0)
        nails.append(0.0)
    if not more:
        return h
    points = np.concatenate([spots, more])
    faces_, flat_ = [], []
    for f, uv in zip(faces, flat):
        ring, at = [], []
        for k in range(len(f)):
            j = (k + 1) % len(f)
            ring.append(f[k])
            at.append(uv[k])
            mid = new.get((min(f[k], f[j]), max(f[k], f[j])))
            if mid is not None:
                ring.append(mid)
                at.append(tuple((np.array(uv[k]) + uv[j]) / 2.0))
        split = len(f) == 4 and len(ring) == 6 and [i for i, v in enumerate(ring) if v >= len(spots)]
        if split and split[1] - split[0] == 3:                      # two sides that face each other: two four-cornered ones
            i, j = split
            parts = [list(range(i, j + 1)), list(range(j, 6)) + list(range(0, i + 1))]
        else:
            parts, left = [], list(range(len(ring)))
            while len(left) > 4 or (len(left) == 4 and len(ring) > 4):      # the shortest cut across comes first
                n = len(left)
                gap = [np.linalg.norm(points[ring[left[i - 1]]] - points[ring[left[(i + 1) % n]]]) + (ring[left[i]] >= len(spots)) for i in range(n)]      # never the new one itself: it lies nearly on the line between its two
                i = int(np.argmin(gap))
                parts.append([left[i - 1], left[i], left[(i + 1) % n]])
                left.pop(i)
            parts.append(left)
        for part in parts:
            faces_.append([ring[i] for i in part])
            flat_.append([at[i] for i in part])
    print("rounder: %d points more, %d triangles instead of %d" % (len(more), sum(len(f) - 2 for f in faces_), sum(len(f) - 2 for f in faces)))
    h.update(spots=points, faces=faces_, flat=flat_, share=np.concatenate([share, own]), plate=np.r_[plate, nails], links=neighbours(faces_, len(points)))
    return h


# ------------------------------------------------------------------------------------------------ the arm: from the wrist to above the elbow
SIZE = 1.02                                                       # the hand of the model, brought to 19 cm
CENTRE = np.array([-0.001, -0.014, -0.002])                       # its wrist joint, in its own axes
SHOULDER, ELBOW, WRIST = np.array([0.188, -0.0995, -0.2560]), np.array(figure.ARMS["elbow"]), np.array(figure.ARMS["wrist"])
PITCH, YAW, ROLL = 14.0, 3.0, 8.0                                 # the hand at rest: so far up, inward, and rolled toward the palm: a handle then stands upright in it
FORE, UPPER = np.linalg.norm(WRIST - ELBOW), np.linalg.norm(ELBOW - SHOULDER)
ALONG, DOWN = unit(WRIST - ELBOW), unit(ELBOW - SHOULDER)         # the ways of the forearm and of the upper arm
FRONT = unit(ALONG * (DOWN @ ALONG) - DOWN)                       # the side of the forearm to which the elbow bends it
OUTER = np.cross(ALONG, FRONT)                                    # and the side where the thumb stands when the palm looks up
HAND_WAY = np.array([-math.sin(math.radians(YAW)) * math.cos(math.radians(PITCH)), math.cos(math.radians(YAW)) * math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))])
HAND_UP = turn(HAND_WAY, -ROLL) @ unit(np.array([0.0, 0.0, 1.0]) - HAND_WAY * HAND_WAY[2])
HAND_IN_VIEW = np.stack([np.cross(HAND_WAY, HAND_UP), HAND_WAY, HAND_UP], 1)      # the hand's axes as columns: out of its back, along the fingers, to the thumb
_t = unit(HAND_UP - ALONG * (HAND_UP @ ALONG))
FORE_IN_VIEW = np.stack([np.cross(ALONG, _t), ALONG, _t], 1)      # the same three, where the forearm goes straight on
PALM_TURN = math.degrees(math.atan2(-FORE_IN_VIEW[:, 0] @ OUTER, -FORE_IN_VIEW[:, 0] @ FRONT))       # how far the palm's side is turned from the bend of the elbow
GIRTH = ((0.010, 0.030, 0.050, 0.080, 0.110, 0.150, 0.190, 0.220, 0.2745, 0.315, 0.355, 0.395, 0.445, 0.515),      # from the wrist up the arm, metres
         (0.182, 0.181, 0.189, 0.214, 0.245, 0.281, 0.300, 0.298, 0.281, 0.276, 0.290, 0.304, 0.320, 0.332))
FILLET = 0.046


def middle_line(far, wrist, elbow, shoulder, bend):
    """The middle of an arm `far` metres up from the wrist, the way there (toward the wrist), for any arm; round at the elbow."""
    fore, upper = np.linalg.norm(wrist - elbow), np.linalg.norm(elbow - shoulder)
    along, down = (wrist - elbow) / fore, (elbow - shoulder) / upper
    if far <= fore - bend:
        return wrist - along * far, along
    if far >= fore + bend:
        return elbow - down * (far - fore), down
    t = (far - fore + bend) / (2.0 * bend)
    a, b = elbow + along * bend, elbow - down * bend
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * elbow + t ** 2 * b, -unit(2 * (1 - t) * (elbow - a) + 2 * t * (b - elbow))


def spiral(far):
    """The share of the palm's turn that the skin has taken, so far up from the wrist: all at the wrist, none at the elbow."""
    return 1.0 - float(np.clip((far - 0.012) / (0.88 * FORE - 0.012), 0.0, 1.0))


def ring_length(radii, angles):
    p = np.stack([radii * np.cos(angles), radii * np.sin(angles)], 1)
    return np.linalg.norm(p - np.roll(p, -1, 0), axis=1).sum()


ROWS = (0.0170, 0.0245, 0.0330, 0.0430, 0.0540, 0.0660, 0.0790, 0.0920, 0.1050, 0.1180, 0.1310, 0.1440, 0.1570, 0.1700, 0.1830, 0.1960, 0.2090, 0.2215, 0.2335, 0.2450, 0.2560, 0.2665, 0.2765, 0.2870, 0.2985, 0.3120, 0.3290, 0.3520, 0.3850, 0.4400, 0.5100)
CALM, HARD = 0.90, 2.0                                           # how much of the real arm's own relief stays, and how high the muscles of make/arms_form.py stand on it


def low(radii, share=0.30):
    """The arm without its muscles: only what a soft pipe has (the mean, the oval, a little of the three-sided)."""
    f = np.fft.rfft(radii, axis=1)
    f[:, 3] *= share
    f[:, 4:] = 0.0
    return np.fft.irfft(f, radii.shape[1], axis=1)


def muscled(steps, around):
    """How far the skin lies from the arm's middle, at each place up it and round it: the real arm, its own relief, and the rigger's muscles."""
    seen = arms_form.real(steps, around, FORE, UPPER, spiral, middle_line, FILLET)
    soft_ = low(seen)
    hard = arms_form.relief(np.asarray(steps)[:, None], np.asarray(around)[None])
    return soft_ + CALM * (seen - soft_) + HARD * (hard - hard.mean(1, keepdims=True))


def limb(h):
    """The hand in the view, with its arm: one closed skin of the right side."""
    spots, faces = h["spots"], [list(f) for f in h["faces"]]
    q = (spots - CENTRE) * SIZE
    bent = 1.0 - soft((q[:, 1] + 0.024) / 0.044)                  # 1 where the skin lies along the forearm
    straight, whole = Matrix(HAND_IN_VIEW).to_quaternion(), Matrix(FORE_IN_VIEW).to_quaternion()
    here = np.empty_like(q)
    for k in range(len(q)):
        here[k] = q[k] @ (HAND_IN_VIEW.T if bent[k] <= 0.0 else np.array(straight.slerp(whole, float(bent[k])).to_matrix()).T)
    here += WRIST
    # the open ring at the wrist, in its order round the arm
    count = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
    after = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            if count[(min(a, b), max(a, b))] == 1:
                after[a] = b                                        # as the faces of the hand run
    start = next(iter(after))
    ring = [start]
    while after[ring[-1]] != start:
        ring.append(after[ring[-1]])
    middle, _way = middle_line(-float(q[ring, 1].mean()), WRIST, ELBOW, SHOULDER, FILLET)
    # its points as angles about the middle, from the palm's side toward the thumb's
    r = q[ring]
    angle = np.degrees(np.arctan2(r[:, 2], -r[:, 0]))
    if np.median(np.diff(np.unwrap(np.radians(angle)))) < 0.0:
        ring, angle, r, turned = ring[::-1], angle[::-1], r[::-1], True
    else:
        turned = False
    cut = int(np.argmin((angle + 105.0) % 360.0))                  # the seam of the UVs runs along the arm's under side
    ring, r = ring[cut:] + ring[:cut], np.roll(r, -cut, axis=0)
    angle = np.degrees(np.unwrap(np.radians(np.roll(angle, -cut))))
    angle -= 360.0 * round((angle[0] + 105.0) / 360.0)
    many = len(ring)
    level = angle[0] + np.arange(many) * 360.0 / many
    level += (angle - level).mean()
    steps, around = np.array(ROWS), np.linspace(0.0, 360.0, 120, endpoint=False)
    form = muscled(steps, around)
    own = np.hypot(r[:, 0], r[:, 2])
    rows, sheet = [ring], [np.stack([np.full(many, 0.0), angle], 1)]
    made = [here]
    number = len(here)
    twice = lambda a, turn_=0.0: np.stack([a, (a + np.r_[a[1:], a[0] + turn_]) / 2.0], 1).ravel()      # the hand's ring has 20 points: the arm twice as many
    angle, level, own, count_ = twice(angle, 360.0), twice(level, 360.0), twice(own), 2 * many
    for far, radii in zip(steps, form):
        radii = radii * np.interp(far, *GIRTH) / ring_length(radii, np.radians(around))
        part = soft((far - 0.010) / 0.040)
        angles = angle + (level - angle) * soft((far - 0.02) / 0.10)
        mine = np.interp(angles % 360.0, np.r_[around, 360.0], np.r_[radii, radii[0]])
        mine = own + (mine - own) * part
        at, way = middle_line(far, WRIST, ELBOW, SHOULDER, FILLET)
        ahead = np.cross(OUTER, way)
        ways = np.radians(angles + PALM_TURN * spiral(far))
        points = np.outer(np.cos(ways) * mine, ahead) + np.outer(np.sin(ways) * mine, OUTER)
        bend = float(1.0 - soft((-far + 0.024) / 0.044))
        if bend < 1.0:                                              # the wrist's own bend
            twist_ = np.array(straight.slerp(whole, bend).to_matrix()) @ FORE_IN_VIEW.T
            points = points @ twist_.T
            at = WRIST + twist_ @ (at - WRIST)
        made.append(points + at)
        rows.append(list(range(number, number + count_)))
        number += count_
        sheet.append(np.stack([np.full(count_, far), angles], 1))
    made.append(made[-1].mean(0)[None] + middle_line(ROWS[-1], WRIST, ELBOW, SHOULDER, FILLET)[1] * -0.012)
    lid = number
    new = []
    for i in range(many):                                           # from the hand's ring to the arm's first, which has twice as many points
        a, b, j = rows[0], rows[1], (i + 1) % many
        new += [[a[i], b[2 * i], b[2 * i + 1]], [a[i], b[2 * i + 1], a[j]], [a[j], b[2 * i + 1], b[2 * j]]]
    for a, b in zip(rows[1:], rows[2:]):
        for i in range(count_):
            j = (i + 1) % count_
            new.append([a[i], b[i], b[j], a[j]])
    for i in range(count_):
        new.append([rows[-1][i], lid, rows[-1][(i + 1) % count_]])
    points = np.concatenate(made)
    # the faces look outward
    f = new[0]
    out = np.cross(points[f[1]] - points[f[0]], points[f[2]] - points[f[0]])
    if out @ (points[f].mean(0) - middle) < 0.0:
        new = [f[::-1] for f in new]
    h.update(view=points, all_faces=faces + new, own_faces=len(faces), rows=rows, ways=[s[:, 1] for s in sheet], fars=np.r_[-float(q[ring, 1].mean()), steps], lid=lid, q=q)
    return h


# ------------------------------------------------------------------------------------------------ what the hand holds
HELD = np.array([0.0, 0.0625, -0.0085])                           # the middle of a handle in the closed hand, in the hand's axes; its depth is found


def handle(h, thick=0.0205, press=0.0008):
    """Where the middle line of a handle lies that rests in the palm: a point of it, and its way (up in the view). The hammer's is 19 x 24 mm."""
    way = HAND_IN_VIEW.T @ np.array([0.0, 0.0, 1.0])
    spots = h["spots"]
    palm = spots[(h["share"][:, 0] > 0.6) & (spots[:, 1] > 0.0) & (spots[:, 1] < 0.09)]
    low, high = -0.10, 0.02
    for _k in range(40):                                            # from outside toward the palm until it touches
        x = (low + high) / 2.0
        off = palm - np.array([x, HELD[1], HELD[2]])
        off = off - np.outer(off @ way, way)
        near = np.linalg.norm(off, axis=1).min()
        low, high = (x, high) if near > thick / 2.0 - press else (low, x)
    return np.array([low, HELD[1], HELD[2]]), way


LIMIT = {"1": 78.0, "2": 78.0, "3": 58.0}                         # how far each joint closes from its rest


def close(h, thick, at, way, press=0.0010, only=FINGERS):
    """Closes the fingers round a round thing: the first bone turns until its flesh touches, then the other two together, the last a little
    more. {finger: (degrees at its three joints)}"""
    spots, share, chain, frames = (h[k] for k in ("spots", "share", "chain", "frames"))
    out = {}
    for digit in only:
        cols = [HAND.index(digit + k) for k in "123"]
        near_ = share[:, cols].sum(1) > 0.4
        flesh, own = spots[near_], share[near_]

        def free(angles, parts):
            now, _after, _turns = skinned(flesh, own, chain, frames, {digit + n: turn(frames[digit + n][:, 0], a) for n, a in zip("123", angles)}, soft_=False)
            off = now[(own[:, [cols[j] for j in parts]] > 0.75).any(1)] - at
            off = off - np.outer(off @ way, way)
            return np.linalg.norm(off, axis=1).min() > thick / 2.0 - press

        def turned(make, parts, high):
            low = 0.0
            for _k in range(18):
                angle = (low + high) / 2.0
                low, high = (angle, high) if free(make(angle), parts) else (low, angle)
            return low
        a = turned(lambda x: (x, 0.0, 0.0), (0,), LIMIT["1"])
        b = turned(lambda x: (a, x, 0.55 * x), (1, 2), LIMIT["2"])
        c = turned(lambda x: (a, b, 0.55 * b + x), (2,), 14.0)
        out[digit] = (round(a, 1), round(b, 1), round(0.55 * b + c, 1))
    return out


# ------------------------------------------------------------------------------------------------ bones and shares, in the view
def to_view(p):
    return WRIST + HAND_IN_VIEW @ ((np.asarray(p) - CENTRE) * SIZE)


def hook(h, wire, half, start=(62.0, 62.0), where=0.40):
    """Hooks the fingers under a wire that hangs in the hand: `wire(z)` is its middle at the height z (toward the thumb), in the hand's axes;
    `half` its half thickness. The wire lies on the middle bone of each finger, `where` along it. {finger: degrees}"""
    spots, share, chain, frames, links = (h[k] for k in ("spots", "share", "chain", "frames", "links"))
    out = {}
    for digit in FINGERS:
        mine = share[:, [HAND.index(digit + k) for k in "123"]].sum(1) > 0.5
        size = np.linalg.norm(chain[digit][2] - chain[digit][1])
        pad = section(spots, links, mine, chain[digit][1], frames[digit + "2"], where * size)[3]

        def miss(angles):
            bends = {digit + k: turn(frames[digit + k][:, 0], a) for k, a in zip("123", (angles[0], angles[1], 0.62 * angles[1]))}
            _s, after, turns = skinned(spots[:1], share[:1], chain, frames, bends, soft_=False)
            palm = turns[digit + "2"] @ frames[digit + "2"][:, 2]
            spot = after[digit][1] + (after[digit][2] - after[digit][1]) * where + palm * (pad + half - 0.0006)
            off = spot - wire(spot[2])
            return off[:2]
        angles = np.array(start)
        for _k in range(40):
            now = miss(angles)
            steep = np.stack([(miss(angles + np.eye(2)[k]) - now) for k in range(2)], 1)
            angles = np.clip(angles - np.clip(np.linalg.lstsq(steep, now, rcond=None)[0], -6.0, 6.0), (20.0, 30.0), (82.0, 86.0))
        out[digit] = (round(angles[0], 1), round(angles[1], 1), round(0.62 * angles[1], 1))
        print("hook: %s bends %s, misses the wire by %.1f mm" % (digit, out[digit], 1000 * np.linalg.norm(miss(angles))))
    return out


def joints_of(h):
    """How JOINTS was found, once: {bone: (head, tail, the way its z looks)} of the right arm, in the view."""
    out = {"arm": (SHOULDER, ELBOW, unit(ALONG - DOWN * (ALONG @ DOWN))), "forearm": (ELBOW, WRIST, FRONT), "twist": ((ELBOW + WRIST) / 2, WRIST, FRONT)}
    out["hand"] = (WRIST, WRIST + HAND_WAY * 0.096, -HAND_IN_VIEW[:, 0])
    at, _way = handle(h)
    out["grip"] = (to_view(at), to_view(at) + np.array([0.0, 0.0, 0.05]), None)
    for digit in DIGITS:
        for k in range(3):
            bone = digit + str(k + 1)
            out[bone] = (to_view(h["chain"][digit][k]), to_view(h["chain"][digit][k + 1]), HAND_IN_VIEW @ h["frames"][bone][:, 2])
    return out


def shares_of(h):
    """How much each bone of BONES carries each point of the right arm."""
    count, own = len(h["view"]), len(h["spots"])
    out = np.zeros((count, len(BONES)))
    far = np.empty(count)                                           # up from the wrist
    out[:own, [BONES.index(b) for b in HAND]] = h["share"]
    far[:own] = -h["q"][:, 1]
    back = np.zeros(count)                                          # 1 on the side of the elbow's point, -1 in its bend
    for row, up, ways in zip(h["rows"], h["fars"], h["ways"]):
        far[row] = up
        back[row] = -np.cos(np.radians(ways + PALM_TURN * spiral(up)))
    far[h["lid"]] = ROWS[-1]
    hand_, fore, twist, arm = (BONES.index(b) for b in ("hand", "forearm", "twist", "arm"))
    rest = np.where(np.arange(count) < own, out[:, hand_], 1.0)
    on_hand = 1.0 - soft((far + 0.018) / 0.052)                     # the wrist: from 18 mm in the hand to 34 mm up the arm
    up = FORE - far                                                 # down from the elbow
    on_twist = np.clip((up - 0.035) / 0.170, 0.0, 1.0)
    on_twist = 0.5 * on_twist + 0.5 * soft(on_twist)
    half = 0.040 + 0.012 * back                                     # the elbow: wide over its point, narrow in its bend, where flesh meets flesh
    on_arm = soft((half - 0.006 * back - up) / (2.0 * half))
    out[:, hand_] = rest * on_hand
    out[:, twist] = rest * (1.0 - on_hand) * on_twist
    out[:, fore] = rest * (1.0 - on_hand) * (1.0 - on_twist) * (1.0 - on_arm)
    out[:, arm] = rest * (1.0 - on_hand) * (1.0 - on_twist) * on_arm
    fourth = np.sort(out, axis=1)[:, -4][:, None]
    out = np.where(out >= np.maximum(fourth, 0.004), out, 0.0)
    return out / out.sum(1, keepdims=True)


def diagonals(points, faces):
    """Four-cornered faces cut in two along the line that lies nearer to the smooth skin."""
    count = np.zeros(len(points))
    middle = np.zeros_like(points)
    for f in faces:
        c = points[f].mean(0)
        for v in f:
            middle[v] += c
            count[v] += 1
    smooth = 0.5 * points + 0.5 * middle / count[:, None]
    out = []
    for f in faces:
        if len(f) == 3:
            out.append((tuple(f), tuple(range(3))))
            continue
        a, b, c, d = f
        bow = ((points[f] - smooth[f]).mean(0) + points[f].mean(0))
        one, two = (points[a] + points[c]) / 2, (points[b] + points[d]) / 2
        n1, n2 = np.cross(points[b] - points[a], points[c] - points[a]), np.cross(points[c] - points[a], points[d] - points[a])
        n3, n4 = np.cross(points[b] - points[a], points[d] - points[a]), np.cross(points[c] - points[b], points[d] - points[b])
        fold = lambda p, q: 1.0 - (p @ q) / max(np.linalg.norm(p) * np.linalg.norm(q), 1e-15)
        first = fold(n1, n2) + 40.0 * np.linalg.norm(one - bow), fold(n3, n4) + 40.0 * np.linalg.norm(two - bow)
        for t in (((0, 1, 2), (0, 2, 3)) if first[0] <= first[1] else ((0, 1, 3), (1, 2, 3))):
            out.append((tuple(f[k] for k in t), t))
    return out


INK_WAY = 18.0                                                    # so far round the arm from the middle of its inner side lies what the eye sees in the middle in the pose READ


def sheet_of(h):
    """The UVs of each corner of the right arm, in metres. The hand lies as its maker laid it out; the arm is one sheet: u up the arm from
    the wrist, v round it, 0 on the middle line of the field where the ink goes; the seam runs along the under side."""
    area = flat = 0.0
    for f, uv in zip(h["faces"], h["flat"]):
        p, t = h["view"][f], np.array(uv)
        for k in range(1, len(f) - 1):
            area += np.linalg.norm(np.cross(p[k] - p[0], p[k + 1] - p[0])) / 2
            flat += abs((t[k][0] - t[0][0]) * (t[k + 1][1] - t[0][1]) - (t[k + 1][0] - t[0][0]) * (t[k][1] - t[0][1])) / 2
    size = math.sqrt(area / flat)
    out = [[(u * size, v * size + HAND_UV) for u, v in uv] for uv in h["flat"]]
    points, place = h["view"], {}
    v_of, u_of = [], []
    for j, (row, ways) in enumerate(zip(h["rows"], h["ways"])):
        p = points[row]
        steps = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(np.concatenate([p, p[:1]]), axis=0), axis=1))]
        zero = np.interp(INK_WAY, np.r_[ways, ways[0] + 360.0], steps)
        v_of.append(steps - zero)
        if j == 0:
            u_of.append(np.zeros(len(row) + 1))
        else:                                                       # measured on the skin itself, evened out round the ring
            before = points[h["rows"][j - 1]]
            if len(before) < len(row):                              # the hand's ring: half as many points
                before = np.stack([before, (before + np.roll(before, -1, 0)) / 2.0], 1).reshape(-1, 3)
                u_of[-1] = np.zeros(len(row) + 1)
            step = np.linalg.norm(points[row] - before, axis=1)
            step = 0.5 * step + 0.5 * step.mean()
            u_of.append(u_of[-1] + np.r_[step, step[0]])
    index = {v: (j, i) for j, row in enumerate(h["rows"]) for i, v in enumerate(row)}
    for f in h["all_faces"][h["own_faces"]:]:
        known = [index[v] for v in f if v in index]
        parts = [i / len(h["rows"][j]) for j, i in known]
        wrap = max(parts) - min(parts) > 0.5
        uv = []
        for v in f:
            if v in index:
                j, i = index[v]
                i = len(h["rows"][j]) if wrap and i == 0 else i
                uv.append((float(u_of[j][i]) if j else 0.0, float(v_of[j][i])))
            else:
                uv.append(None)
        lid = [p for p in uv if p]
        uv = [p or (max(q[0] for q in lid) + 0.03, sum(q[1] for q in lid) / len(lid)) for p in uv]
        out.append(uv)
    return out, size


def right():
    """The whole right arm: points, triangles, UVs, shares, joints."""
    h = limb(hand())
    h["shares"] = shares_of(h)
    uv, h["metres"] = sheet_of(h)
    cut = diagonals(h["view"], h["all_faces"])
    h["triangles"] = [t for t, _k in cut]
    whole = [k for k, f in enumerate(h["all_faces"]) for _ in range(len(f) - 2)]
    h["uv"] = [[uv[k][c] for c in corners] for k, (_t, corners) in zip(whole, cut)]
    h["is_hand"] = [k < h["own_faces"] for k in whole]
    return h


MIRROR = np.array([-1.0, 1.0, 1.0])
SIDE_UV = {".L": 0.0, ".R": 1550 / 3072 * 1.11}                              # so far along u lies each side's sheet; both together fill a square of SHEET metres
SHEET, HAND_UV = 1.11, 0.20                                       # and so far up v the hand's island lies above the arm's


def skeleton(collection, joints=None):
    """The armature "rig": the bones of both arms. y along each bone, z to the palm's side, so that a turn about +x closes it."""
    joints = joints or JOINTS
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    collection.objects.link(rig)
    rig["ahead"] = 1                                                # it looks along +y, not -y
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for side, flip in ((".L", MIRROR), (".R", np.ones(3))):
        for bone in ["arm", "forearm", "twist", "hand", "grip"] + HAND[1:]:
            head, tail, looks = joints[bone]
            made = data.edit_bones.new(bone + side)
            made.head, made.tail = Vector(np.array(head) * flip), Vector(np.array(tail) * flip)
            if looks is None:
                made.roll = 0.0
            else:
                made.align_roll(Vector(np.array(looks) * flip))
            if UP[bone]:
                made.parent = data.edit_bones[UP[bone] + side]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    return rig


def flesh(collection, h, sides=(".L", ".R"), name="arms"):
    """The skin of both arms as one mesh, with its shares in vertex groups."""
    points, faces, uvs, shares = [], [], [], []
    for side in sides:
        first = sum(len(p) for p in points)
        left = side == ".L"
        points.append(h["view"] * (MIRROR if left else 1.0))
        faces += [tuple(first + v for v in (t[::-1] if left else t)) for t in h["triangles"]]
        uvs += [[(u + SIDE_UV[side], v) for u, v in (t[::-1] if left else t)] for t in h["uv"]]
        shares.append((side, first, h["shares"]))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.concatenate(points).tolist(), [], faces)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([p for t in uvs for p in t], dtype=np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    body = bpy.data.objects.new(name, mesh)
    collection.objects.link(body)
    for side, first, own in shares:
        for k, bone in enumerate(BONES):
            group = body.vertex_groups.new(name=bone + side)
            for v in np.nonzero(own[:, k])[0]:
                group.add([int(first + v)], float(own[v, k]), "REPLACE")
    return body


def build(collection, h=None):
    """The two bare arms and their bones: (body, rig)."""
    h = h or right()
    rig = skeleton(collection)
    body = flesh(collection, h)
    body.data.materials.append(kit.material("warden_skin"))
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig
    return body, rig


# ------------------------------------------------------------------------------------------------ poses
SIDES = (".L", ".R")
CLOSING = {"1": 0.72, "2": 0.78, "3": 0.45}                        # what each joint of a finger takes of "curl"
THUMB = (0.35, 0.12, 0.23, 0.37)                                  # and of the thumb: over the palm, in toward it, its middle joint, its end joint
HALF_TURN = 0.6                                                   # the twist bone's share of the wrist's turning: a little more than half, or the wrist itself looks wrung


def facing(side, back, along):
    """The angles (forward, out, twist) for "face hand": where the back of the hand looks and where the fingers' roots point, in the view."""
    y = unit(along)
    x = unit(np.asarray(back, float) - y * (np.asarray(back, float) @ y))
    flip = 1.0 if side == ".R" else -1.0
    then = np.stack([x, y, np.cross(x, y) * flip], 1)
    rest = HAND_IN_VIEW * (np.ones(3) if side == ".R" else MIRROR)[:, None]
    e = Matrix(then @ rest.T).to_euler("XYZ")
    return math.degrees(e.x), -flip * math.degrees(e.y), -flip * math.degrees(e.z)


def leaning(look):
    """"at" for a view that is tilted by `look` degrees (down: minus): the shoulders stay with the body while the eye turns."""
    a = math.radians(-look)
    y, z = SHOULDER[1], SHOULDER[2]
    return (0.0, y * math.cos(a) - z * math.sin(a) - y, y * math.sin(a) + z * math.cos(a) - z)


class Poser(figure.Poser):
    """figure.Poser for these arms: three bones to a finger, a twist bone, a grip that can be pinned, shoulders that can reach. A pose:
    "at": (x, y, z)              both shoulders moved; see leaning(); "shoulder.L": (x, y, z) one alone
    "pin hand.L": (x, y, z)      the wrist is there; "pin grip.L": the middle of the held thing is there
    "aim elbow.L": (x, y, z)     the way the elbow points; left out: outward and down
    "face hand.L": (forward, out, twist)     how the hand is turned from its rest, in the view; facing() finds the three
    "face grip.L": (forward, out, twist)     how the held thing is turned from upright, whatever the hand does; left out: it goes with the hand
    "shift grip.L": (out of the back of the hand, along the fingers, toward the thumb)      the held thing moved in the hand, metres
    "curl hand.L": (fingers, thumb, spread)  80 closes on a handle, 110 is a fist, -15 is flat
    "curl index.L": (degrees at its three joints), added; "curl thumb.L": (over the palm, in toward it, bent), added
    "arm.L", "forearm.L", "hand.L": (forward, out, twist)     an arm that is not pinned, as in figure.py"""

    def _fingers(self, side, pose):
        """{finger bone: its own turn, in the rig's axes}"""
        out, thumbward = {}, -1.0 if side == ".R" else 1.0
        fingers, thumb, spread = pose.get("curl hand" + side, (0.0, 0.0, 0.0))
        for number, digit in enumerate(FINGERS):
            own = pose.get("curl " + digit + side, (0.0, 0.0, 0.0))
            for k, extra in zip("123", own):
                name = digit + k + side
                bend = Matrix.Rotation(math.radians(fingers * CLOSING[k] + extra), 3, "X")
                if k == "1":
                    bend = Matrix.Rotation(math.radians(thumbward * spread * (1.0, 0.25, -0.5, -1.2)[number]), 3, "Z") @ bend
                out[name] = self.rest[name] @ bend @ self.rest[name].inverted()
        over, into, bent = (thumb * s + e for s, e in zip(THUMB, pose.get("curl thumb" + side, (0.0, 0.0, 0.0))))
        end = thumb * THUMB[3] + 1.6 * pose.get("curl thumb" + side, (0.0, 0.0, 0.0))[2]
        hand_ = self.rest["hand" + side]
        roll = Matrix.Rotation(math.radians(-over if side == ".R" else over), 3, "Y")      # about the hand's length: the thumb comes round in front of the palm
        name = "thumb1" + side
        out[name] = hand_ @ roll @ hand_.inverted() @ self.rest[name] @ Matrix.Rotation(math.radians(into), 3, "X") @ self.rest[name].inverted()
        for name, bend in (("thumb2" + side, bent), ("thumb3" + side, end)):
            out[name] = self.rest[name] @ Matrix.Rotation(math.radians(bend), 3, "X") @ self.rest[name].inverted()
        return out

    def solve(self, pose):
        """{bone: its turn away from rest, in the view}, {bone: where its head is}."""
        turn, place, head = {}, {}, self.head
        for side in SIDES:
            arm, fore, wrist, grip, twist = (b + side for b in ("arm", "forearm", "hand", "grip", "twist"))
            angles = lambda bone: figure._turn(pose.get(bone, (0.0, 0.0, 0.0)), bone, True, True)
            start = head[arm] + Vector(pose.get("at", (0.0, 0.0, 0.0))) + Vector(pose.get("shoulder" + side, (0.0, 0.0, 0.0)))
            turn[arm], place[arm] = angles(arm), start
            turn[fore] = turn[arm] @ angles(fore)
            place[fore] = start + turn[arm] @ (head[fore] - head[arm])
            turn[wrist] = turn[fore] @ angles(wrist)
            place[wrist] = place[fore] + turn[fore] @ (head[wrist] - head[fore])
            shift = self.rest[wrist] @ Vector(self._in_hand(side, pose))
            pin, share, face = pose.get("pin hand" + side), pose.get("hold hand" + side, 1.0), pose.get("face hand" + side)
            faced = figure._turn(face, wrist, True, True) if face is not None else None
            if "pin grip" + side in pose:
                held = pose.get("hold grip" + side, 1.0)
                there = Vector(pose["pin grip" + side]) - (faced or Matrix.Identity(3)) @ (head[grip] + shift - head[wrist])
                pin = there if pin is None else Vector(pin).lerp(there, held)
                share = max(held, share if "pin hand" + side in pose else 0.0)
            if pin is not None and share > 0.0:
                upper, lower = (head[fore] - head[arm]).length, (head[wrist] - head[fore]).length
                way = Vector(pin) - start
                length = min(max(way.length, abs(upper - lower) * 1.01 + 1e-6), (upper + lower) * 0.9995)
                way = way.normalized()
                toward = Vector(pose.get("aim elbow" + side, (0.55 if side == ".R" else -0.55, -0.1, -0.8)))
                toward = (toward - way * toward.dot(way)).normalized()
                cosine = (upper * upper + length * length - lower * lower) / (2.0 * upper * length)
                middle = start + way * (upper * cosine) + toward * (upper * math.sqrt(max(0.0, 1.0 - cosine * cosine)))
                end, side_on = start + way * length, way.cross(toward)
                hinge = (head[wrist] - head[arm]).cross(head[fore] - head[arm])      # the elbow's own axis at rest
                now = {}
                for bone, tip, a, b in ((arm, fore, start, middle), (fore, wrist, middle, end)):
                    x, z = (b - a).normalized(), side_on.normalized()
                    then = Matrix((x, z.cross(x), z)).transposed()
                    x, z = (head[tip] - head[bone]).normalized(), hinge.normalized()
                    now[bone] = then @ Matrix((x, z.cross(x), z)).transposed().inverted()
                now[wrist] = faced if faced is not None else now[fore] @ angles(wrist)
                for bone in (arm, fore, wrist):
                    turn[bone] = now[bone] if share >= 1.0 else turn[bone].to_quaternion().slerp(now[bone].to_quaternion(), share).to_matrix()
                place[fore] = start + turn[arm] @ (head[fore] - head[arm])
                place[wrist] = place[fore] + turn[fore] @ (head[wrist] - head[fore])
            elif faced is not None:
                turn[wrist] = faced
            axis = (head[wrist] - head[fore]).normalized()
            q = (turn[fore].inverted() @ turn[wrist]).to_quaternion()
            angle = 2.0 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
            angle = (angle + math.pi) % (2.0 * math.pi) - math.pi
            turn[twist] = turn[fore] @ Matrix.Rotation(angle * HALF_TURN, 3, axis)
            place[twist] = place[fore] + turn[fore] @ (head[twist] - head[fore])
            face = pose.get("face grip" + side)
            turn[grip] = figure._turn(face, grip, True, True) if face is not None else turn[wrist] @ angles(grip)
            place[grip] = place[wrist] + turn[wrist] @ (head[grip] + shift - head[wrist])
            fingers = self._fingers(side, pose)
            for bone in (b.name for b in self.bones):
                if bone in fingers:
                    up = self.parent[bone]
                    turn[bone] = turn[up] @ fingers[bone]
                    place[bone] = place[up] + turn[up] @ (head[bone] - head[up])
        return turn, place

    @staticmethod
    def _in_hand(side, pose):
        """"shift grip" in the hand bone's own axes: x bends, y along, z to the palm."""
        out, along, up = pose.get("shift grip" + side, (0.0, 0.0, 0.0))
        return (up if side == ".R" else -up), along, -out

    def write(self, turn, pose, frame):
        for bone in self.rig.pose.bones:
            name = bone.name
            if name not in turn:                                      # the strap's and the ropes' bones of make/arms_moves.py: no pose speaks of them
                continue
            up, rest = self.parent[name], self.rest[name]
            own = (turn[up].inverted() if up else Matrix.Identity(3)) @ turn[name]
            quaternion = (rest.inverted() @ own @ rest).to_quaternion()
            if quaternion.dot(bone.rotation_quaternion) < 0.0:
                quaternion.negate()
            bone.rotation_quaternion = quaternion
            if up is None:
                bone.location = rest.inverted() @ (Vector(pose.get("at", (0.0, 0.0, 0.0))) + Vector(pose.get("shoulder" + name[-2:], (0.0, 0.0, 0.0))))
            elif name.startswith("grip"):
                bone.location = rest.inverted() @ (self.rest["hand" + name[-2:]] @ Vector(self._in_hand(name[-2:], pose)))
            if frame is not None:
                bone.keyframe_insert("rotation_quaternion", frame=frame)
                if up is None or name.startswith("grip"):
                    bone.keyframe_insert("location", frame=frame)

    def strain(self, pose):
        """What a pose asks of a real arm: {side: (reach: share of the arm's length, elbow bent, wrist turned from thumb up (plus: palm up), wrist bent to the palm)}."""
        turn, place = self.solve(pose)
        out = {}
        for side in SIDES:
            arm, fore, wrist = (b + side for b in ("arm", "forearm", "hand"))
            whole = (self.head[fore] - self.head[arm]).length + (self.head[wrist] - self.head[fore]).length
            a, b = turn[arm] @ (self.head[fore] - self.head[arm]), turn[fore] @ (self.head[wrist] - self.head[fore])
            axis = (self.head[wrist] - self.head[fore]).normalized()
            q = (turn[fore].inverted() @ turn[wrist]).to_quaternion()
            angle = (2.0 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w) + math.pi) % (2.0 * math.pi) - math.pi
            fingers, palm = turn[wrist] @ self.rest["hand" + side].col[1], turn[wrist] @ self.rest["hand" + side].col[2]
            bend = math.degrees(math.asin(max(-1.0, min(1.0, -b.normalized().dot(palm)))))
            out[side] = (round((place[wrist] - place[arm]).length / whole, 2), round(math.degrees(a.angle(b))), round(math.degrees(angle) * (1 if side == ".R" else -1)), round(bend))
        return out


# How the hands hold things: solved by close() and hook() for this skin, the thumb laid by eye. Degrees, see Poser.
HOLDS = {
    "hammer": {"index": (50.0, 47.0, 26.0), "middle": (62.5, 33.0, 32.0), "ring": (59.5, 32.5, 32.0), "little": (49.0, 37.5, 21.0), "thumb": (40.0, -10.0, 21.0)},      # a handle of 19 x 24 mm
    "handle": {"index": (45.5, 30.5, 30.5), "middle": (57.5, 14.5, 22.0), "ring": (54.5, 14.0, 21.5), "little": (43.0, 15.0, 22.5), "thumb": (40.0, -12.0, 12.0), "shift": (-0.0048, 0.0, 0.0)},      # one of 30 mm, a rope as thick
    "lantern": {"index": (50.0, 44.0, 27.0), "middle": (64.0, 74.5, 46.0), "ring": (62.0, 84.0, 50.0), "little": (32.0, 55.0, 34.0), "thumb": (40.0, -10.0, 21.0), "shift": (0.0085, 0.0155, 0.0)}}      # its wire, palm down


def holding(what, side, share=1.0):
    """The keys of a pose for a hand that holds something: holding("hammer", ".L"). `share`: 0 is the hand at rest, 1 the closed hand."""
    out = {("shift grip" if k == "shift" else "curl " + k) + side: tuple(v * share for v in values) for k, values in HOLDS[what].items()}
    if "shift" in HOLDS[what]:                                      # the thing itself does not wander in the hand while the hand closes
        out["shift grip" + side] = HOLDS[what]["shift"]
    return out


# Where both hands are all night: hammer low at the left, lantern low at the right, free of the caption's band. The first pose of "idle-loop".
IDLE = {**holding("hammer", ".L"), "pin grip.L": (-0.485, 0.475, -0.245), "face hand.L": (8.0, 22.0, 0.0), "shoulder.L": (-0.04, 0.06, 0.0), "aim elbow.L": (-0.55, -0.1, -0.8),
        **holding("lantern", ".R"), "pin grip.R": (0.560, 0.545, -0.030), "face hand.R": facing(".R", (0.10, -0.18, 1.0), (0.10, 1.0, 0.14)), "face grip.R": (0.0, 0.0, 17.0),
        "shoulder.R": (0.09, 0.14, 0.0), "aim elbow.R": (0.55, -0.1, -0.8)}
# The left forearm turned up in front of the eye, as if to be read: the last pose of "forearm_raise" (the hammer stays in the hand). It rises
# across the view, because level it would ask for more turning of the wrist than an arm has. The field for the ink is 27 cm from the eye.
READ = {**IDLE, "pin hand.L": (-0.005, 0.255, 0.044), "face hand.L": (11.0, 12.0, -74.5), "shoulder.L": (-0.034, 0.032, 0.052), "aim elbow.L": (-0.141, 0.133, 0.013)}
del READ["pin grip.L"]


def act(rig, name, seconds, poses):
    """An animation from {second: pose}, one key a frame, as figure.act() makes it, for these arms."""
    loop = name.endswith("-loop")
    if loop and poses[max(poses)] != poses[min(poses)]:
        raise ValueError("%s: a loop's last pose must be its first" % name)
    action, poser = figure._action(rig, name), Poser(rig)
    for frame in range(round(seconds * kit.FPS) + 1):
        poser.key(figure.between(poses, frame / kit.FPS, loop), frame)
    return action


def stand(rig, pose):
    """Puts the rig into one pose, for a picture; no keys."""
    poser = Poser(rig)
    if rig.animation_data:
        rig.animation_data.action = None
    turn_, _place = poser.solve(pose)
    poser.write(turn_, pose, None)
    bpy.context.view_layer.update()


def grow_out(body, rig, name):
    """Writes out/<name>.glb as kit.export() does; the base alone is not in assets.json."""
    bpy.ops.object.select_all(action="DESELECT")
    for item in (body, rig):
        item.select_set(True)
    out = kit.OUT / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials="EXPORT", export_cameras=False, export_lights=False, export_extras=True, export_animations=False, export_skins=True, export_influence_nb=4,
        export_all_influences=False, export_def_bones=True, export_leaf_bone=False)
    return out


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home_ = bpy.data.collections.new("arms_base")
    bpy.context.scene.collection.children.link(home_)
    body_, rig_ = build(home_)
    file_ = grow_out(body_, rig_, "arms_base")
    many = np.bincount([sum(1 for g in v.groups if g.weight > 0.0) for v in body_.data.vertices])
    print("built: %s, %d triangles, %d bones, at most %d bones on a point" % (file_, len(body_.data.polygons), len(rig_.data.bones), len(many) - 1))
