"""real_hand.py: the warden's right hand round the wire of the lantern, and the sleeve of a heavy coat. A stand-in for pictures and films as the
warden sees it (make/night.py), until the arms are picked and made (packages/5_warden.md). It is not in assets.json.

    python3 <folder>/tools/base.py get xr_hand
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/real_hand.py            (... -- sleeve: only lets the cloth fall anew)

The hand is the one of Godot XR Tools (by Miodrag Sejic, CC0): its form, its bones, its knuckles and nails. Its fingers are closed here round
the wire of lantern_d. The sleeve is a tube of cloth that was pushed up an arm and fell into its folds by itself (Blender's own cloth).

Writes work/real_hand.glb. The origin is the top of the lantern's wire; x right, y ahead, z up, as the warden sees it; the wire runs along
TURN degrees: turn the lantern by that much. The wire is not straight: WIRE says where its middle lies.
"""
import json
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import kit
import numpy as np
from mathutils import Matrix, Quaternion, Vector

TURN, PITCH = 17.0, 12.0                                        # the wire's turn, and how far the hand points up
ELBOW = Vector((0.125, -0.34, -0.27))                           # from the wrist
WIRE = ([-0.030, -0.020, -0.010, 0.0, 0.010, 0.020, 0.030], [-0.0101, -0.0066, -0.0052, -0.0050, -0.0062, -0.0075, -0.0128])      # along it, height
THICK = 0.0026                                                  # half the wire
FINGERS = ("Index", "Middle", "Ring", "Little")
PAD = {"Index": 0.0086, "Middle": 0.0088, "Ring": 0.0083, "Little": 0.0073}      # half as thick as the middle bone's flesh, on the palm's side


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def turn(axis, degrees):
    return np.array(Matrix.Rotation(math.radians(degrees), 3, Vector(axis)))


def between(a, b):
    """The shortest turn that takes direction a to direction b."""
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


# ------------------------------------------------------------------------------------------------ its photographs
def seen(path, side=None):
    image = bpy.data.images.load(str(path))
    if side:                                                       # the painter halves its pictures again and again: a side of 2, 4, 8, 16 ...
        image.scale(side, side)
    wide, tall = image.size
    out = np.array(image.pixels[:], dtype=np.float32).reshape(tall, wide, -1)[..., :3]
    bpy.data.images.remove(image)
    return kit.linear(out)


def keep(path, colour):
    tall, wide = colour.shape[:2]
    image = bpy.data.images.new("kept", wide, tall, alpha=False, float_buffer=False)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.dstack([kit.display(colour), np.ones((tall, wide))]).astype(np.float32).ravel())
    path.parent.mkdir(parents=True, exist_ok=True)
    image.filepath_raw, image.file_format = str(path), "PNG"
    image.save()
    bpy.data.images.remove(image)


def colour_of(name):
    text = kit.SPEC["materials"][name]["color"].lstrip("#")
    return kit.linear(np.array([int(text[k:k + 2], 16) / 255.0 for k in (0, 2, 4)]))


WORN = np.array([0.66, 0.53, 0.43])                             # weather and work: what is left of the light skin of warden_skin (linear)


def photographs():
    """The skin and the wool in the colours of our shared materials: the photographs give what lies in them, not how warm they are."""
    there = base.HERE / "xr_hand"
    photo = seen(there / "textures" / "colour.png")
    light = photo.mean(-1, keepdims=True) / float(np.median(photo.mean(-1)))
    tint = photo / np.maximum(photo.mean(-1, keepdims=True), 1e-4)
    tint = 1.0 + 0.55 * (tint / np.median(tint.reshape(-1, 3), axis=0) - 1.0)
    way = np.array(seen(there / "textures" / "normal.png"))
    dirt = np.clip(1.0 - 1.7 * np.linalg.norm(kit.display(way)[..., :2] * 2.0 - 1.0, axis=-1, keepdims=True), 0.25, 1.0)      # work lies in the creases
    keep(there / "textures" / "skin.png", np.clip(colour_of("warden_skin") * WORN * light ** 2.3 * tint * dirt, 0.0, 1.0))
    (there / "photographs.json").write_text(json.dumps({"xr_hand": {"colour": "textures/skin.png", "normal": "textures/normal.png", "arm": "textures/arm.png"}}, indent=1))
    wool, cloth = base.HERE / "coat_wool", seen(kit.WORK / "photos" / "caban" / "colour.jpg", 2048)
    light = cloth.mean(-1, keepdims=True) / float(cloth.mean())
    keep(wool / "textures" / "colour.png", np.clip(colour_of("warden_cloth") * np.clip(light, 0.05, 4.0) ** 1.25, 0.0, 1.0))
    for part in ("normal", "rough"):
        keep(wool / "textures" / (part + ".png"), seen(kit.WORK / "photos" / "caban" / (part + ".jpg"), 2048))
    (wool / "photographs.json").write_text(json.dumps({"coat_wool": {k: "textures/%s.png" % k for k in ("colour", "normal", "rough")}}, indent=1))


# ------------------------------------------------------------------------------------------------ the hand
class Hand:
    """The model's hand in its own axes: x out of the back, y along the fingers, z toward the thumb."""

    def __init__(self):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(base.HERE / "xr_hand" / "xr_hand.gltf"))
        new = [o for o in bpy.data.objects if o not in before]
        self.item = next(o for o in new if o.type == "MESH" and "Hand" in o.name)
        frame = next(o for o in new if o.type == "ARMATURE")
        self.head = {b.name[:-2]: np.array(frame.matrix_world @ b.head_local) for b in frame.data.bones}
        self.up = {b.name[:-2]: b.parent.name[:-2] if b.parent else None for b in frame.data.bones}
        names, mesh = [g.name[:-2] for g in self.item.vertex_groups], self.item.data
        self.spots = np.array([self.item.matrix_world @ v.co for v in mesh.vertices])
        self.share = np.zeros((len(self.spots), len(names)))
        for v in mesh.vertices:
            for g in v.groups:
                self.share[v.index, g.group] = g.weight
        self.share /= self.share.sum(1, keepdims=True)
        self.names, self.old = names, new
        self.turns = {n: np.eye(3) for n in self.head}          # in the hand's axes, each bone about its own head, with all before it
        self.places = dict(self.head)

    def bend(self, bone, turning):
        """Turns a bone and all that hangs on it."""
        there = self.places[bone].copy()
        for name in self.head:
            up = name
            while up is not None and up != bone:
                up = self.up[up]
            if up == bone:
                self.turns[name] = turning @ self.turns[name]
                self.places[name] = there + turning @ (self.places[name] - there)

    def flex(self, finger, knuckle, middle, end):
        """Bends a finger: degrees from its rest at its three joints. Returns where the wire lies in it."""
        for bone, degrees in zip(("_Proximal", "_Intermediate", "_Distal"), (knuckle, middle, end)):
            way = self.places[finger + {"_Proximal": "_Intermediate", "_Intermediate": "_Distal", "_Distal": "_Tip"}[bone]] - self.places[finger + bone]
            self.bend(finger + bone, turn(unit((0.0, -way[2], way[1])) if bone == "_Proximal" else self.axis, degrees))
            if bone == "_Proximal":
                self.axis = unit((0.0, -way[2], way[1]))
        a, b = self.places[finger + "_Intermediate"], self.places[finger + "_Distal"]
        inside = unit(np.cross(self.axis, b - a))                # toward the palm's side of the middle bone
        return a + (b - a) * 0.42 + inside * (PAD[finger] + THICK)

    def rest(self, finger):
        for bone in ("_Proximal", "_Intermediate", "_Distal", "_Tip"):
            self.turns[finger + bone], self.places[finger + bone] = np.eye(3), self.head[finger + bone].copy()

    def skin(self):
        """Where every corner of the skin goes: turns are blended as turns (dual quaternions), so that no knuckle falls in."""
        real, dual = np.zeros((len(self.names), 4)), np.zeros((len(self.names), 4))
        for k, name in enumerate(self.names):
            q = Matrix(self.turns[name]).to_quaternion()
            if q.w < 0.0:
                q = -q
            move = self.places[name] - self.turns[name] @ self.head[name]
            real[k], dual[k] = q, 0.5 * np.array(Quaternion((0.0, *move)) @ q)
        a, b = self.share @ real, self.share @ dual
        long = np.linalg.norm(a, axis=1, keepdims=True)
        a, b = a / long, b / long
        w, v, wd, vd = a[:, :1], a[:, 1:], b[:, :1], b[:, 1:]
        p = self.spots
        return p + 2.0 * np.cross(v, np.cross(v, p) + w * p) + 2.0 * (w * vd - wd * v + np.cross(v, vd))


def grip(hand):
    """Closes the hand round the wire. Returns the turn and the move from the hand's axes to ours."""
    along_wire = np.array([math.cos(math.radians(TURN)), math.sin(math.radians(TURN)), 0.0])
    thumb = -along_wire
    back = turn(thumb, -PITCH) @ np.array([0.0, 0.0, 1.0])
    ours = np.stack([back, np.cross(thumb, back), thumb], 1)
    if (ours @ np.array([0.0, 1.0, 0.0]))[2] < 0.0:                # the fingers' roots point up, not down
        back = turn(thumb, PITCH) @ np.array([0.0, 0.0, 1.0])
        ours = np.stack([back, np.cross(thumb, back), thumb], 1)
    sideways = turn((0, 0, 1), TURN) @ np.array([0.0, 0.0050, 0.0])       # the wire's bow lies 5 mm before the ring's middle

    def wire(far):
        return along_wire * far + sideways + np.array([0.0, 0.0, base.line(far, *WIRE)])
    first = hand.flex("Middle", 58.0, 84.0, 46.0)
    move = wire(0.004) - ours @ first                              # the middle finger carries: nearly in the middle of the wire
    for finger in ("Index", "Ring", "Little"):
        angles = np.array([58.0, 84.0])

        def miss(angles):
            hand.rest(finger)
            spot = ours @ hand.flex(finger, angles[0], angles[1], 0.55 * angles[1]) + move
            off = spot - wire(float((spot - sideways) @ along_wire))
            return np.array([off @ ours[:, 0], off @ ours[:, 1]])
        for _k in range(30):
            now = miss(angles)
            steep = np.stack([(miss(angles + np.eye(2)[k]) - now) for k in range(2)], 1)
            angles = np.clip(angles - np.clip(np.linalg.lstsq(steep, now, rcond=None)[0], -8.0, 8.0), (20.0, 40.0), (92.0, 112.0))
        if np.linalg.norm(miss(angles)) > 0.004:                    # too short to reach it there: it closes like its neighbour
            angles = np.array([52.0, 72.0])
        print("hand: %s bends %.0f, %.0f degrees, misses the wire by %.1f mm" % (finger, *angles, 1000 * np.linalg.norm(miss(angles))))
    # the thumb lies along the first finger and presses on its side
    joints = [np.array(p) for p in ((-0.0170, 0.0340, 0.0440), (-0.0165, 0.0735, 0.0545), (-0.0215, 0.1020, 0.0455))]
    for bone, after, goal in zip(("Thumb_Metacarpal", "Thumb_Proximal", "Thumb_Distal"), ("Thumb_Proximal", "Thumb_Distal", "Thumb_Tip"), joints):
        here = hand.places[bone]
        hand.bend(bone, between(hand.places[after] - here, goal - here))
        if bone != "Thumb_Metacarpal":
            axis = unit(hand.places[after] - hand.places[bone])
            hand.bend(bone, turn(axis, {"Thumb_Proximal": 8.0, "Thumb_Distal": 10.0}[bone]))
    return ours, move


def flesh(home):
    hand = Hand()
    ours, move = grip(hand)
    spots = hand.skin()
    lower = ours.T @ unit(ELBOW)                                   # the forearm, in the hand's axes
    wrist = np.array([0.0, 0.004, 0.0])
    share = np.clip((wrist[1] + 0.012 - hand.spots[:, 1]) / 0.036, 0.0, 1.0)
    share = share * share * (3.0 - 2.0 * share)
    whole = Vector((0.0, -1.0, 0.0)).rotation_difference(Vector(lower))
    for k in np.nonzero(share > 0.0)[0]:
        part = Quaternion().slerp(whole, share[k])
        spots[k] = wrist + np.array(part @ Vector(spots[k] - wrist))
    mesh = hand.item.data.copy()
    mesh.name = "hand"
    mesh.vertices.foreach_set("co", (spots @ ours.T + move).astype(np.float32).ravel())
    made = bpy.data.objects.new("hand", mesh)
    home.objects.link(made)
    if "custom_normal" in mesh.attributes:
        mesh.attributes.remove(mesh.attributes["custom_normal"])
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    for old in hand.old:
        bpy.data.objects.remove(old)
    area, flat, layer = 0.0, 0.0, mesh.uv_layers[0]
    mesh.calc_loop_triangles()
    for t in mesh.loop_triangles:
        a, b, c = (layer.data[k].uv for k in t.loops)
        area, flat = area + t.area, flat + abs((b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)) / 2.0
    wide = math.sqrt(area / flat)
    mesh.materials.clear()
    mesh.materials.append(base.use("xr_hand", wide))
    for spot in layer.data:
        spot.uv = spot.uv * wide
    return made, Vector(ours @ wrist + move)


def arm_axes():
    way = -ELBOW.normalized()                                      # from the elbow to the hand
    side = way.cross(Vector((0, 0, 1))).normalized()
    return Matrix((side, side.cross(way).normalized(), way)).transposed().to_4x4()            # z along the arm, y up


LONG = ELBOW.length - 0.030


def fall(home):
    """A coat's sleeve on the forearm: longer than the arm, pushed together, so that it falls into folds. Takes a minute; kept in work/sleeve.npz."""
    own, long, round_, rows, extra, scene = arm_axes(), LONG, 44, 62, 0.085, bpy.context.scene
    shape = bmesh.new()
    layer = shape.loops.layers.uv.new("UVMap")
    grid = []
    for j in range(rows + 1):
        far = j / rows
        z = -extra + (long + extra) * far
        half = (0.061 + (0.0455 - 0.061) * far) * (1.0 + 0.012 * math.sin(9.0 * far + 1.0))
        grid.append([shape.verts.new((half * math.cos(math.tau * i / round_), half * 0.94 * math.sin(math.tau * i / round_), z)) for i in range(round_)])
    for j in range(rows):
        for i in range(round_):
            face = shape.faces.new((grid[j][i], grid[j][(i + 1) % round_], grid[j + 1][(i + 1) % round_], grid[j + 1][i]))
            for loop, (a, b) in zip(face.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[layer].uv = (b / rows * (long + extra), a / round_ * 0.34)
    mesh = bpy.data.meshes.new("sleeve")
    shape.to_mesh(mesh)
    shape.free()
    cloth = bpy.data.objects.new("sleeve", mesh)
    home.objects.link(cloth)
    held = cloth.vertex_groups.new(name="held")
    held.add([i for i in range(2 * round_)] + [i for i in range((rows - 1) * round_, (rows + 1) * round_)], 1.0, "REPLACE")
    cloth.shape_key_add(name="rest")
    pushed = cloth.shape_key_add(name="pushed")
    for i in range(2 * round_):
        pushed.data[i].co.z += extra
    pushed.value = 0.0
    pushed.keyframe_insert("value", frame=1)
    pushed.value = 1.0
    pushed.keyframe_insert("value", frame=34)
    arm = bmesh.new()
    bmesh.ops.create_cone(arm, segments=20, radius1=0.047, radius2=0.030, depth=long + 0.10, cap_ends=True)
    solid = bpy.data.meshes.new("arm")
    arm.to_mesh(solid)
    arm.free()
    solid.transform(Matrix.Translation((0, 0, long / 2 - 0.03)))
    limb = bpy.data.objects.new("arm", solid)
    home.objects.link(limb)
    limb.modifiers.new("solid", "COLLISION")
    limb.collision.thickness_outer = 0.004
    set_ = cloth.modifiers.new("cloth", "CLOTH")
    s, c = set_.settings, set_.collision_settings
    s.quality, s.mass, s.vertex_group_mass, s.pin_stiffness = 5, 0.35, "held", 1.0
    s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = 18.0, 18.0, 6.0, 0.9
    s.air_damping, s.bending_damping = 2.0, 0.6
    c.use_collision, c.distance_min, c.use_self_collision, c.self_distance_min, c.collision_quality = True, 0.004, True, 0.0045, 2
    down = own.to_3x3().inverted() @ Vector((0, 0, -9.8))
    scene.gravity = down
    set_.point_cache.frame_start, set_.point_cache.frame_end = 1, 52
    for f in range(1, 53):
        scene.frame_set(f)
        if f % 13 == 0:
            print("sleeve: picture %d of 52" % f, flush=True)
    done = bpy.data.meshes.new_from_object(cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for old in (cloth, limb):
        bpy.data.objects.remove(old)
    np.savez(kit.WORK / "sleeve.npz", spots=np.array([v.co for v in done.vertices]), faces=np.array([p.vertices[:] for p in done.polygons]),
             uv=np.array([done.uv_layers[0].data[k].uv for p in done.polygons for k in p.loop_indices]).reshape(-1, 4, 2))


def sleeve(home, wrist):
    """The fallen sleeve on the arm, with its cuff turned back."""
    own, long = arm_axes(), LONG
    own.translation = wrist + ELBOW
    kept = np.load(kit.WORK / "sleeve.npz")
    done = bpy.data.meshes.new("sleeve")
    done.from_pydata(kept["spots"].tolist(), [], kept["faces"].tolist())
    done.uv_layers.new(name="UVMap").data.foreach_set("uv", kept["uv"].astype(np.float32).ravel())
    made = bpy.data.objects.new("sleeve", done)
    home.objects.link(made)
    smooth = made.modifiers.new("finer", "SUBSURF")
    smooth.levels = smooth.render_levels = 1
    thin = made.modifiers.new("fewer", "DECIMATE")
    thin.ratio = 0.22
    fewer = bpy.data.meshes.new_from_object(made.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    made.modifiers.clear()
    made.data = fewer
    # the cuff: the sleeve's end turned back over itself, stitched, worn at its edge; inside it is dark
    turned = bmesh.new()
    layer = turned.loops.layers.uv.new("UVMap")
    profile = [(0.0395, -0.050), (0.0430, -0.012), (0.0455, 0.004), (0.0482, 0.0085), (0.0512, 0.0060), (0.0530, -0.006), (0.0541, -0.028), (0.0538, -0.0445), (0.0522, -0.0475), (0.0470, -0.0440)]
    wave = lambda i, seed, much: much * (math.sin(math.tau * i / 40 * 2 + seed) + 0.6 * math.sin(math.tau * i / 40 * 5 + 2.3 * seed) + 0.4 * math.sin(math.tau * i / 40 * 9 + seed))
    rings, far = [], [0.0]
    for a, b in zip(profile, profile[1:]):
        far.append(far[-1] + math.dist(a, b))
    for k, (half, z) in enumerate(profile):
        rings.append([turned.verts.new(((half + wave(i, 1.0 + 0.35 * k, 0.0011)) * math.cos(math.tau * i / 40), (half * 0.95 + wave(i, 1.0 + 0.35 * k, 0.0011)) * math.sin(math.tau * i / 40),
                                        long + 0.004 + z + wave(i, 4.0 + 0.2 * k, 0.0012))) for i in range(40)])
    for k in range(len(profile) - 1):
        for i in range(40):
            face = turned.faces.new((rings[k][i], rings[k + 1][i], rings[k + 1][(i + 1) % 40], rings[k][(i + 1) % 40]))
            for loop, (a, b) in zip(face.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                loop[layer].uv = (a / 40 * 0.32, far[b] + 0.5)
    turned.normal_update()
    edge = bpy.data.meshes.new("cuff")
    turned.to_mesh(edge)
    turned.free()
    cuff = bpy.data.objects.new("cuff", edge)
    home.objects.link(cuff)
    for item in (made, cuff):
        item.data.materials.clear()
        item.data.materials.append(base.use("coat_wool", 0.42))
        item.data.transform(own)
        item.data.polygons.foreach_set("use_smooth", [True] * len(item.data.polygons))
        kit.crisp(item, 50.0)
    return made, cuff


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home = bpy.context.scene.collection
    photographs()
    hand, wrist = flesh(home)
    parts = [hand, *sleeve(home, wrist)]
    whole = kit.join(parts, "real_hand")
    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    out = kit.WORK / "real_hand.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT", export_extras=True)
    low, high = kit._bounds([whole])
    print("built: %s, %d triangles, %s to %s" % (out, sum(len(p.vertices) - 2 for p in whole.data.polygons), [round(v, 3) for v in low], [round(v, 3) for v in high]))


if __name__ == "__main__":
    if "sleeve" in sys.argv or not (kit.WORK / "sleeve.npz").exists():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        fall(bpy.context.scene.collection)
    if sys.argv[-1] != "sleeve":
        build()
