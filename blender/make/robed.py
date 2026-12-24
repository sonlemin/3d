"""robed.py: a figure after a statue that can move. What the three dead built on the mourners of Dijon have in common (make/grappler_d.py is the worked example).

    w = Robed("grappler_d", JOINTS, THICK, SKIRT)               # the collection and the skeleton; SKIRT: moves.Hems or another cloth on chains of bones
    w.shell(coat, 3300, voxel=.0065, bones=TRUNK, hems=True, hang=hood_and_cape)
    w.shell(sleeve, 700, voxel=.0065, bones=("arm.L", "forearm.L"))
    w.shell(paw, 610, bones=("forearm.L", "hand.L", "fingers.L"))
    w.body()                                                    # one mesh on the bones, with the statue's folds beside it (folds.npz)
    m = moves.Moves(w.rig, SKIRT) ...                           # then the clips, as in every other figure

A shell is a closed skin of its own: the coat with its hood, each sleeve, each hand and leg. A sleeve goes into the coat's shoulder as a sewn one does, so
an arm can be lifted without pulling the coat along like a web between the fingers. Every shell brings its own folds, its own dirt and its own shade:
nothing is baked from one on to the other, because they part when it moves.
"""
import math
import sys
import time

import bmesh
import bpy
import clay
import figure
import kit
import moves
import numpy as np
from clay import KINDS, Piece, smooth

TRUNK = ("hips", "spine", "chest")
DARK, CLOTH = KINDS.index("dead_dark"), KINDS.index("dead_cloth")


def rings(piece, heights, inside=0.88, near=0.02):
    """The rings of moves.Hems for a skirt that is there already: at each height the middle and the half sizes of the cloth, a little inside it."""
    out = []
    for z in heights:
        v = piece.v[np.abs(piece.v[:, 2] - z) < near]
        low, high = np.percentile(v[:, :2], 2, axis=0), np.percentile(v[:, :2], 98, axis=0)
        out.append((float(z), tuple(((low + high) / 2).round(4)), tuple(((high - low) / 2 * inside).round(4))))
    return out


def nearest(spots, *pieces):
    """For each spot the number of the piece whose surface is nearest: from which part of the statue it came."""
    from mathutils.bvhtree import BVHTree
    far = []
    for p in pieces:
        tree = BVHTree.FromPolygons(p.v.tolist(), p.f.tolist())
        far.append([tree.find_nearest(tuple(s))[3] for s in spots])
    return np.argmin(np.array(far), axis=0)


def read(item):
    """(names, (n, names) weights) of an object's vertex groups."""
    names = [g.name for g in item.vertex_groups]
    out = np.zeros((len(item.data.vertices), len(names)))
    for v in item.data.vertices:
        for g in v.groups:
            out[v.index, g.group] = g.weight
    return names, out


def write(item, names, weight, most=4):
    """Puts weights back: at most four bones for a corner, together one."""
    order = np.argsort(-weight, axis=1)
    keep = np.zeros_like(weight)
    rows = np.arange(len(weight))[:, None]
    keep[rows, order[:, :most]] = weight[rows, order[:, :most]]
    keep[keep < 0.015] = 0.0
    keep /= np.maximum(keep.sum(1, keepdims=True), 1e-9)
    item.vertex_groups.clear()
    for i, name in enumerate(names):
        spots = np.flatnonzero(keep[:, i])
        if len(spots):
            group = item.vertex_groups.new(name=name)
            for v in spots.tolist():
                group.add([v], float(keep[v, i]), "REPLACE")


def settle(piece, weight, times=3, strength=0.5, only=None):
    """Evens weights out over the cloth, so that no crease shows where one bone's part ends. `only`: a share for each corner."""
    a, b = clay.neighbours(piece)
    count = np.maximum(np.bincount(a, minlength=len(piece.v)), 1)[:, None]
    share = strength if only is None else strength * np.asarray(only, dtype=float)[:, None]
    for _k in range(times):
        mean = np.stack([np.bincount(a, weights=weight[b, i], minlength=len(piece.v)) for i in range(weight.shape[1])], 1) / count
        weight = weight + (mean - weight) * share
    return weight


def lid(piece, weight, times=60):
    """The dark lid that closes a hem from below hangs on what is round it: its inner corners take the mean of their neighbours until all is calm."""
    dark = np.zeros(len(piece.v), dtype=bool)
    dark[piece.f[piece.k == DARK].ravel()] = True
    light = np.zeros(len(piece.v), dtype=bool)
    light[piece.f[piece.k != DARK].ravel()] = True
    return settle(piece, weight, times, 1.0, only=(dark & ~light).astype(float))


def limb(weight, names, points, joint, bone, reach, most, up=(0.0, 0.0, 1.0), above=-0.03):
    """A part of the coat's shoulder goes with the arm: up to `most` of it, `reach` metres round `joint`, only what lies above it."""
    if bone not in names:
        names.append(bone)
        weight = np.concatenate([weight, np.zeros((len(weight), 1))], 1)
    far = np.linalg.norm(points - np.asarray(joint), axis=1)
    share = most * (1.0 - smooth(0.25 * reach, reach, far)) * smooth(above, above + 0.06, (points - np.asarray(joint)) @ np.asarray(up))
    weight = weight * (1.0 - share)[:, None]
    weight[:, names.index(bone)] += share
    return weight


def thighs(weight, names, points, joints, top, most=0.65, wide=(0.10, 0.22)):
    """The front of a skirt goes with the thigh behind it, up to `most` of it: else the knee comes through the cloth between two chains. `top`: where it begins."""
    share = {}
    for side, flip in ((".L", 1.0), (".R", -1.0)):
        hip, knee = (np.array(figure.spot(joints, k, side)) for k in ("hip", "knee"))
        t = np.clip((points[:, 2] - hip[2]) / (knee[2] - hip[2]), 0.0, 1.2)
        axis = hip + t[:, None] * (knee - hip)
        off = points - axis
        share["thigh" + side] = most * smooth(0.02, -0.07, off[:, 1]) * (1.0 - smooth(*wide, np.abs(off[:, 0]))) * smooth(top, top - 0.14, points[:, 2])
    whole = sum(share.values())
    for name, part in share.items():
        if name not in names:
            names.append(name)
            weight = np.concatenate([weight, np.zeros((len(weight), 1))], 1)
        share[name] = part * np.minimum(1.0, most / np.maximum(whole, 1e-9))
    weight = weight * (1.0 - sum(share.values()))[:, None]
    for name, part in share.items():
        weight[:, names.index(name)] += part
    return names, weight


def room(piece, joints, thick=(0.066, 0.052), space=0.045, wide=0.16, cell=0.01):
    """The front of a coat makes room for the thighs behind it, like cloth with a leg in it: about `space` lies between them. `thick`: of the thigh at hip and
    knee. Cloth that touches the thigh in rest has it outside as soon as the leg swings forward. All folds stay: whole places move, not single corners."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(piece.v.tolist(), piece.f.tolist())
    hip, knee = (np.array(figure.spot(joints, k, ".L")) for k in ("hip", "knee"))
    xs, zs = np.arange(-0.45, 0.4501, cell), np.arange(knee[2] - 0.12, hip[2] + 0.16, cell)
    need = np.zeros((len(zs), len(xs)))
    for i, z in enumerate(zs):
        t = np.clip((z - hip[2]) / (knee[2] - hip[2]), -0.3, 1.2)
        axis = hip + t * (knee - hip)
        for j, x in enumerate(xs):
            side = abs(abs(x) - axis[0]) / wide
            if side < 1.0:
                hit = tree.ray_cast((x, -2.0, z), (0.0, 1.0, 0.0), 2.0 + axis[1])
                if hit[0] is not None:
                    front = axis[1] - np.interp(t, (0, 1), thick) - space + 0.10 * side ** 2
                    need[i, j] = max(0.0, hit[0][1] - front) * smooth(-0.30, 0.0, t)
    grown = np.max([np.roll(np.roll(need, k, 0), m, 1) for k in (-2, -1, 0, 1, 2) for m in (-2, -1, 0, 1, 2)], axis=0)
    for _k in range(14):
        for axis_ in (0, 1):
            grown = 0.25 * np.roll(grown, 1, axis_) + 0.5 * grown + 0.25 * np.roll(grown, -1, axis_)
    c, d = (np.clip((piece.v[:, k] - s[0]) / cell, 0, len(s) - 1.001) for k, s in ((0, xs), (2, zs)))
    j, i = c.astype(int), d.astype(int)
    fj, fi = c - j, d - i
    push = (grown[i, j] * (1 - fj) + grown[i, j + 1] * fj) * (1 - fi) + (grown[i + 1, j] * (1 - fj) + grown[i + 1, j + 1] * fj) * fi
    piece.v[:, 1] -= push * smooth(hip[1] + 0.07, hip[1] - 0.03, piece.v[:, 1])
    print("robed: the front of the coat moves up to %.3f m for the thighs" % push.max())
    return piece


def cuffs(joints, mouth, long=0.06):
    """Two more bones, "cuff.L" and "cuff.R", for figure.skeleton: each lies in a wide sleeve's mouth, `mouth` metres past the elbow. Moves lets them slide."""
    out = []
    for side in (".L", ".R"):
        elbow, wrist = figure.spot(joints, "elbow", side), figure.spot(joints, "wrist", side)
        way = (wrist - elbow).normalized()
        out.append(("cuff" + side, tuple(elbow + way * mouth), tuple(elbow + way * (mouth + long)), "forearm" + side))
    return out


def in_cuff(joints, side, mouth, start=0.02):
    """For Robed.shell(hang=...): what of a sleeve lies past the elbow goes over into the cuff, more and more down to the mouth."""
    elbow, wrist = (np.array(figure.spot(joints, k, side)) for k in ("elbow", "wrist"))
    way = (wrist - elbow) / np.linalg.norm(wrist - elbow)

    def hang(points, names, weight, few):
        share = smooth(start, mouth, (points - elbow) @ way)
        return names + ["cuff" + side], np.concatenate([weight * (1.0 - share)[:, None], share[:, None]], 1)
    return hang


class Moves(moves.Moves):
    """moves.Moves for a figure in wide sleeves: when a forearm points up, its sleeve slides down to the elbow and the bare arm shows. `slide`: how far, in metres;
    `palm`: (deep, off) that this figure's hands need more than those the clips were made for, before the palm lies on a thing and not in it."""

    def __init__(self, rig, *hems, slide=0.11, palm=(0.0, 0.0), **more):
        super().__init__(rig, *hems, **more)
        self.slide, self.palm = slide, palm

    def hand(self, side, spot, point, back, deep=0.10, off=0.035):
        return super().hand(side, spot, point, back, deep + self.palm[0], off + self.palm[1])

    def _keep(self, name, *rest, **more):
        action = super()._keep(name, *rest, **more)
        for side in (".L", ".R"):
            bone = self.rig.pose.bones.get("cuff" + side)
            if bone is None:
                continue
            for frame, (_turn, place) in enumerate(self.solved[name]):
                way = (place["hand" + side] - place["forearm" + side]).normalized()
                bone.location = (0.0, -self.slide * float(smooth(-0.05, 0.75, np.array(way.z))), 0.0)       # along the bone. No delay: so clips still join
                bone.keyframe_insert("location", frame=frame)
        return action


def nape(neck, lean, heights, back, side=1.22, pleats=9, deep=0.010, middle=None, seed=0.0):
    """The cloth that runs from a hood's back down into the collar, a closed piece to be made one skin with both: without it a hood that was cut off a statue
    stands on the shoulders like a pot, and one looks in under it. `heights` along `lean` from `neck` (metres), `back`: how far behind the neck the cloth lies
    there; at the sides it lies `side` times as far, in front it stays inside the neck. `deep`: of the folds, which run together towards the top."""
    lean = np.asarray(lean, dtype=float) / np.linalg.norm(lean)
    left = np.array([1.0, 0.0, 0.0])
    rear = np.cross(lean, left)
    rear /= np.linalg.norm(rear)
    rear = rear if rear[1] > 0 else -rear
    round_it, rows = 144, 60
    h = np.linspace(heights[0], heights[-1], rows)
    order = np.argsort(heights)
    r = np.interp(h, np.asarray(heights)[order], np.asarray(back)[order])
    for _k in range(6):
        r[1:-1] = 0.25 * r[:-2] + 0.5 * r[1:-1] + 0.25 * r[2:]
    a = np.linspace(-np.pi, np.pi, round_it, endpoint=False)     # 0 is behind, + to the figure's left
    turned = np.abs(np.degrees(a))
    wide = (1.0 + (side - 1.0) * smooth(15, 85, turned)) * (1.0 - 0.62 * smooth(88, 128, turned))
    wave = a * pleats + 0.9 * np.sin(a * 2.0 + seed) + 0.5 * np.sin(a * 5.0 + 1.7 + seed)
    fold = 1.0 - 1.7 * np.abs(np.sin(0.5 * wave)) ** 0.8          # round ridges, sharp valleys between them
    low = (max(heights) - h) / (max(heights) - min(heights))     # 0 at the top
    v = []
    for k in range(rows):
        q = r[k] * wide + deep * fold * smooth(0.10, 0.55, low[k]) * (1.0 - smooth(80, 110, turned))
        v.append(np.asarray(neck) + lean * h[k] + np.outer(q * np.cos(a), rear) + np.outer(q * np.sin(a), left))
    v = np.concatenate(v + [np.stack([np.asarray(neck) + lean * h[0], np.asarray(neck) + lean * h[-1]])])
    f = []
    for j in range(rows - 1):
        for k in range(round_it):
            p, q = j * round_it + k, j * round_it + (k + 1) % round_it
            f += [(p, p + round_it, q), (q, p + round_it, q + round_it)]
    for k in range(round_it):
        q = (k + 1) % round_it
        f += [(k, q, rows * round_it), ((rows - 1) * round_it + q, (rows - 1) * round_it + k, rows * round_it + 1)]
    made = Piece(v, f, "dead_cloth")
    a_, b_, c_ = (made.v[made.f[:, k]] for k in range(3))
    if (np.cross(b_ - a_, c_ - a_) * (a_ - made.v.mean(0))).sum() < 0:
        made.f = made.f[:, ::-1].copy()
    return made


class Shell:
    pass


class Robed:
    def __init__(self, name, joints, thick, *hems, more=()):
        """`more`: further bones, as figure.skeleton takes them: cuffs(...)."""
        self.name, self.joints, self.thick, self.hems, self.shells = name, joints, thick, hems, []
        self.collection = kit.start(name, reference=False)
        self.rig = figure.skeleton(self.collection, joints, [b for h in hems for b in h.bones()] + list(more))

    def shell(self, piece, triangles, voxel=None, fine=None, bones=TRUNK, soft=0.035, hems=(), robe=False, hang=None, pale=None, rounds=3, thick=None, dim=None):
        """`piece`: a closed skin of many triangles. `voxel`: it is meshed anew that evenly first (cloth made of several pieces); `fine(points)`: 0 to 1, where
        more triangles stay. `rounds`: how often the weights are evened out, or a function(points): 0 to 1, where much. `bones`: what it may hang on (moves.weigh); `hems`: the cloth on chains it hangs on too; `hang(points, names, weights, few)`: a last
        word on the weights, gives (names, weights); `pale(points)`: how bleached each spot is, 0 to 1 (0.5: as it is); `dim(points)`: 1 where it is
        black as the hollow of a hood: a thigh under a coat, so that no pale skin shows where it comes through."""
        s = Shell()
        s.high, s.triangles, s.voxel, s.fine, s.bones, s.soft, s.robe, s.hang, s.pale, s.rounds, s.thick = piece, triangles, voxel, fine, bones, soft, robe, hang, pale, rounds, {**self.thick, **(thick or {})}
        s.hems, s.dim = self.hems if hems is True else hems, dim
        self.shells.append(s)
        return s

    def _few(self, s):
        skin = clay.outside(s.high, s.voxel) if s.voxel else s.high
        fine = None if s.fine is None else np.clip(s.fine(skin.v), 0.0, 1.0)
        if fine is not None and (skin.k != DARK).any():           # few triangles for what is dark anyway
            light = np.zeros(len(skin.v), dtype=bool)
            light[skin.f[skin.k != DARK].ravel()] = True
            fine = fine * light
        tries = []
        for less in (0, 12, 26, 42):                             # thinning out may fold a sliver over its neighbour
            few = clay.fewer(skin, s.triangles - less, fine)
            few = clay.unfold(clay.unfold(few.largest())) if s.voxel else few
            way = clay.faces(few)
            a, b = clay.pairs(few)
            tries.append((int(((way[a] * way[b]).sum(1) < -0.985).sum()), less, few))
            if tries[-1][0] == 0 or not s.voxel:
                break
        folds, _less, few = min(tries, key=lambda t: t[:2])
        if folds:
            print("robed: %s: %d slivers folded over in a shell of %d" % (self.name, folds, s.triangles))
        return few

    def _facts(self, s):
        """What each corner of the clay knows: ridge or valley, how pale it is, and where the hollow of the hood is."""
        p = s.high
        pale = 0.5 * np.ones(len(p.v)) if s.pale is None else np.clip(s.pale(p.v), 0.0, 1.0)
        dark = np.zeros(len(p.v))
        dark[p.f[p.k == DARK].ravel()] = 1.0
        a, b = clay.neighbours(p)
        count = np.maximum(np.bincount(a, minlength=len(dark)), 1)
        for _k in range(5):                                      # a soft edge
            dark = np.bincount(a, weights=dark[b], minlength=len(dark)) / count
        if s.dim is not None:
            dark = np.maximum(dark, np.clip(s.dim(p.v), 0.0, 1.0))
        bare = np.zeros(len(p.v), dtype=bool)                    # on bare skin much less: it is no cloth
        bare[p.f[p.k == KINDS.index("dead_skin")].ravel()] = True
        fold = clay.relief(p)
        return np.stack([np.where(bare, 0.5 + 0.35 * (fold - 0.5), fold), pale, dark], 1)

    def body(self, folds=True):
        """One mesh of all shells, on the bones. `folds=False`: quickly, without the folds, while you work on the weights."""
        items, began = [], time.time()
        for k, s in enumerate(self.shells):
            few = self._few(s)
            item = clay.item(few, "shell%d" % k)
            moves.weigh(item, self.rig, s.bones, s.thick, s.soft, s.hems, s.robe)
            names, weight = read(item)
            weight = weight / np.maximum(weight.sum(1, keepdims=True), 1e-9)
            if s.hang:
                names, weight = s.hang(few.v, list(names), weight, few)
            if (few.k == DARK).any() and (few.k != DARK).any():
                weight = lid(few, weight)
            if callable(s.rounds):                               # more of it where a neck or a shoulder bends
                weight = settle(few, settle(few, weight, 2), 12, only=np.clip(s.rounds(few.v), 0.0, 1.0))
            else:
                weight = settle(few, weight, s.rounds)
            write(item, names, weight)
            if (few.k == CLOTH).any():                           # the dark of a hollow lies in the folds' own map: a soft edge
                few.k[:] = CLOTH
            item.data.polygons.foreach_set("material_index", few.k.astype(np.int32))
            mark = item.data.attributes.new("shell", "INT", "FACE")
            mark.data.foreach_set("value", np.full(len(few.f), k, dtype=np.int32))
            items.append(item)
        whole = kit.join(items, self.name)
        for c in list(whole.users_collection):
            c.objects.unlink(whole)
        self.collection.objects.link(whole)
        kinds = np.empty(len(whole.data.polygons), dtype=np.int32)
        whole.data.polygons.foreach_get("material_index", kinds)
        slots = [m.name.replace("clay_", "") for m in whole.data.materials]
        own = np.array([KINDS.index(slots[k]) for k in kinds])
        used = sorted(set(own.tolist()))
        whole.data.materials.clear()
        for k in used:
            whole.data.materials.append(kit.material(KINDS[k]))
        whole.data.polygons.foreach_set("material_index", np.searchsorted(used, own).astype(np.int32))
        clay.flatten(whole)
        if folds:
            self._carry(whole)
        else:
            _metres(whole)
        whole.data.attributes.remove(whole.data.attributes["shell"])
        moves.fasten(whole, self.rig)
        print("robed: %s: %d triangles, %d bones, %.0f s" % (self.name, sum(len(p.vertices) - 2 for p in whole.data.polygons), len(self.rig.data.bones), time.time() - began))
        return whole

    def _carry(self, whole, reach=0.03, samples=16):
        """Lays the many triangles of each shell on its own few, and writes work/bases/<name>/folds.npz (see clay.carry)."""
        scene, fine = bpy.context.scene, clay.FINE
        scene.render.engine, scene.cycles.device = "CYCLES", "CPU"
        scene.world = scene.world or bpy.data.worlds.new("w")
        scene.world.light_settings.distance = 0.22
        shell = np.empty(len(whole.data.polygons), dtype=np.int32)
        whole.data.attributes["shell"].data.foreach_get("value", shell)
        got = np.zeros((fine, fine, 7), dtype=np.float32)
        there = np.zeros((fine, fine), dtype=bool)
        for k, s in enumerate(self.shells):
            source = clay.item(s.high, "high")
            facts = self._facts(s)
            paint = source.data.color_attributes.new("facts", "FLOAT_COLOR", "POINT")
            paint.data.foreach_set("color", np.concatenate([facts, np.ones((len(facts), 1))], 1).astype(np.float32).ravel())
            source.data.materials.clear()
            source.data.materials.append(clay._plain_material("facts", colour="facts"))
            source.data.polygons.foreach_set("material_index", np.zeros(len(source.data.polygons), dtype=np.int32))
            low = bpy.data.objects.new("low", whole.data.copy())
            scene.collection.objects.link(low)
            shape = bmesh.new()
            shape.from_mesh(low.data)
            shape.faces.ensure_lookup_table()
            bmesh.ops.delete(shape, geom=[shape.faces[i] for i in np.flatnonzero(shell != k)], context="FACES")
            shape.to_mesh(low.data)
            shape.free()
            bpy.ops.object.select_all(action="DESELECT")
            source.select_set(True)
            low.select_set(True)
            bpy.context.view_layer.objects.active = low
            part = {}
            for kind, how, many in (("normal", dict(type="NORMAL", normal_space="OBJECT"), 1), ("facts", dict(type="EMIT"), 1), ("open", dict(type="EMIT"), max(1, samples // 8))):
                image = bpy.data.images.new("carry_" + kind, fine, fine, alpha=True, float_buffer=True, is_data=True)
                image.generated_color = (0, 0, 0, 0)
                mark = clay._plain_material("mark_" + kind, image)
                low.data.materials.clear()
                low.data.materials.append(mark)
                low.data.polygons.foreach_set("material_index", np.zeros(len(low.data.polygons), dtype=np.int32))
                if kind == "open":                               # not Blender's own bake of it: that one sees the thin model too (clay._open_material)
                    source.data.materials[0] = clay._open_material()
                scene.cycles.samples = many
                bpy.ops.object.bake(use_selected_to_active=True, cage_extrusion=reach * 0.5, max_ray_distance=reach, margin=0, use_clear=True, **how)
                out = np.empty(fine * fine * 4, dtype=np.float32)
                image.pixels.foreach_get(out)
                part[kind] = out.reshape(fine, fine, 4)
                bpy.data.images.remove(image)
            bpy.data.objects.remove(source)
            bpy.data.objects.remove(low)
            hit = (part["normal"][..., 3] > 0.5) & (np.abs(part["normal"][..., :3]).sum(-1) > 0.05) & ~there
            got[hit] = np.concatenate([part["normal"][..., :3] * 2.0 - 1.0, part["open"][..., :1], part["facts"][..., :3]], -1)[hit]
            there |= hit
        found = int(there.sum())
        for _k in range(8):                                      # over the edges, so that no sample mixes with nothing
            for axis, way in ((0, 1), (0, -1), (1, 1), (1, -1)):
                near, has = np.roll(got, way, axis), np.roll(there, way, axis)
                fill = has & ~there
                got[fill] = near[fill]
                there = there | fill
        size, metres, flat = _metres(whole)
        folder = clay.BASES / self.name
        folder.mkdir(parents=True, exist_ok=True)
        np.savez(folder / "folds.npz", metres=metres, normal=got[..., :3].astype(np.float16), rest=np.clip(got[..., 3:] * 255.0 + 0.5, 0, 255).astype(np.uint8))
        print("robed: %s: folds of %.2f square metres, %.2f m to a side, %.0f %% of it used, %.1f %% missed" % (self.name, size, metres, 100.0 * flat, max(0.0, 100.0 * (1.0 - found / (fine * fine * flat)))))


def _metres(whole):
    """The UVs of 0 to 1 in metres of the figure. Returns (its size in square metres, metres to a side, the share of the square that is used)."""
    mesh = whole.data
    mesh.calc_loop_triangles()
    uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    loops = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    size = np.empty(len(mesh.loop_triangles), dtype=np.float32)
    mesh.loop_triangles.foreach_get("area", size)
    a, b, c = (uv[loops.reshape(-1, 3)[:, k]] for k in range(3))
    flat = float(np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])).sum() / 2.0)
    metres = math.sqrt(float(size.sum()) / flat)
    mesh.uv_layers[0].data.foreach_set("uv", (uv * metres).ravel())
    return float(size.sum()), metres, flat


def main(name, build, clips):
    """What every script of a robed figure does with its words: <name>: all of it; "quick": body and weights without folds, saved as work/<name>.blend for
    tools/try_clip.py; "folds": only the statue's folds, for tools/dress.py after a fresh clone; <name> walk-loop ...: only the strips of these clips."""
    words = sys.argv[sys.argv.index("--") + 1:]
    w = build()
    w.body(folds="quick" not in words)
    if "folds" in words:
        sys.exit(0)
    clips(w.rig)
    if "quick" in words:
        bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / (name + ".blend")))
        sys.exit(0)
    good = kit.finish(name, [x for x in words if x not in (name,)] or None)
    sys.exit(0 if good else 1)
