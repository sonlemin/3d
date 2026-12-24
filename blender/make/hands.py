"""hands.py: both arms of the warden in the living scene of make/night.py, in place of night.carry(), which has only a right hand.

    import hands
    both = hands.take(world, "arms_a")                          the first pose of the night: hammer low at the left, lantern low at the right
    both = hands.take(world, "arms_a", pose=arms_base.READ)     any other pose of make/arms_base.py
    both = hands.take(world, "arms_a", "rope_haul", 1.2)        a moment of one of the clips that are in the file
    both.play(0.0, ("hammer_ready", None), ("hammer_strike", None), ("idle-loop", 4.0))         clips one after another, as night.Figure plays them
    hands.instead("arms_a")                                     from now on night.carry() brings these arms: for make/film.py and everything else that calls it

The arms hang on the eye, as the camera carries them in the game. The hammer is tied to the bone grip.L, the lantern to grip.R by its wire,
and it swings a little about it. They have the small lights of night.carry(): the flame beside them, what the bright planks throw back, and
a floor, for a hand must be readable in any dark.

    ../ink/light.sh ... --python make/hands.py -- plain:arms_base:idle        work/night/plain_hands_arms_base_idle.png, in seconds
    ../ink/turn.sh  ... --python make/hands.py -- draw:arms_a:idle,read       work/night/hands_arms_a_idle.png ... : idle, read, or <clip>@<second>
"""
import math
import os
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bmesh
import bpy
import arms_base
import boards
import ink
import kit
import night
import numpy as np
from mathutils import Matrix, Vector

FLAME = Vector((0.0, 0.0, -0.235))                                    # below the top of the lantern's ring
BACK = Vector((0.26, 0.295, 0.37))                                    # what the bright planks throw back: a lamp above the lantern, nearer to the eye
POSES = {"idle": arms_base.IDLE, "read": arms_base.READ}


def file_of(name):
    """A model without its surface yet comes as it is, out of out/."""
    if night.made(name):
        return None
    return next(f for f in (kit.OUT / (name + ".glb"), kit.WORK / (name + ".glb")) if f.exists())


def surfaces():
    """The hauled ropes and the strap of make/arms_moves.py keep their shared materials, which tools/ink.py would paint in one plain colour: a grey hose.
    Their photographs become sheets as it knows them, once: the old pier's rope (make/boards.py) and Brown Leather (Poly Haven, CC0)."""
    for kind, metres, folder, files in (("scan_pier_rope__small", boards.ONE["rope"] * 1.2, kit.WORK / "bases" / "pier_rope" / "textures", ("colour.png", "normal.png", "arm.png")),
                                        ("leather", 0.30, kit.WORK / "photos" / "brown_leather", ("colour.jpg", "normal.jpg", "rough.jpg"))):
        for ending, file in zip(("colour", "normal", "rough"), files):
            sheet = kit.DRESSED / ("sheet_%s_%s.jpg" % (kind, ending))
            if not sheet.exists():
                image = bpy.data.images.load(str(folder / file))
                image.scale(1024, 1024)
                if ending == "rough":                                 # red is not read, green is the roughness, blue the metal: here is none
                    seen = np.empty(4 * 1024 * 1024, dtype=np.float32)
                    image.pixels.foreach_get(seen)
                    seen[2::4] = 0.0
                    image.pixels.foreach_set(seen)
                image.file_format, image.filepath_raw = "JPEG", str(sheet)
                image.save(quality=92)
                bpy.data.images.remove(image)
        ink.SHEETS.setdefault(kind, (metres, metres, "rows", 0.01, 0.0))


def whole(item):
    """One skin again. A .glb parts a mesh wherever its picture has a seam, and Blender works out the light on a bent mesh for each part alone: a
    turned wrist then showed a hard edge all round it that the game will not have. The parts are joined, each corner keeps its light."""
    mesh = item.data
    light = [tuple(n.vector) for n in mesh.corner_normals]
    one = bmesh.new()
    one.from_mesh(mesh)
    bmesh.ops.remove_doubles(one, verts=one.verts, dist=1e-6)
    if sum(len(f.verts) for f in one.faces) == len(light):
        one.to_mesh(mesh)
        mesh.normals_split_custom_set(light)
    one.free()


def own(name):
    """Reads a model with materials of its own: the same thing out there, on a pole or on the planks, has the light of the scene."""
    kept = [bpy.data.materials.get(n) for n in ("ink " + name, "ink outside " + name)]
    if kept[0]:
        kept[0].name = "ink outside " + name
    return ink.bring(name, file=file_of(name))


class Hands(night.Figure):
    """The arms in the scene. play() and length() are night.Figure's. `rig`; `hold`: what carries them, on the eye; `swing`: what the lantern
    hangs on; `hammer`: what the hammer hangs on; `things`: {bone: the objects tied to it}."""

    def __init__(self, world, name):
        self.world, self.name, self.things = world, name, {}
        self.home = night.folder(world.scene, "in the hand")
        self.hold = self.empty("hands")
        self.hold.parent = world.eye
        self.hold.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))                  # a camera looks down its own z
        surfaces()
        items = ink.bring(name, file=file_of(name))
        self.rig = next(o for o in items if o.type == "ARMATURE")
        self.body = [o for o in items if o.type == "MESH"]
        for item in self.body:
            whole(item)
        self.take_in(items, self.hold)
        there = self.rig.animation_data or self.rig.animation_data_create()
        self.clips = {t.name.split(".")[0]: t.strips[0].action for t in there.nla_tracks if t.strips}
        if there.action:
            self.clips.setdefault(there.action.name.split(".")[0], there.action)
        for track in list(there.nla_tracks):
            there.nla_tracks.remove(track)
        there.action = None
        self.track, self.root, self.still = there.nla_tracks.new(), self.hold, False

    def empty(self, name, size=0.05):
        made = bpy.data.objects.new(name, None)
        made.empty_display_size = size
        self.home.objects.link(made)
        return made

    def take_in(self, items, onto):
        """Into the folder of the hand, and what has no parent on to `onto`."""
        for item in items:
            for old in list(item.users_collection):
                old.objects.unlink(item)
            self.home.objects.link(item)
            if item.parent is None:
                item.parent = onto

    def tie(self, item, bone):
        """Ties an object to a grip: with its own place and turn zero it lies as in its file, its origin where the hand holds it."""
        rest = self.rig.data.bones[bone]
        item.parent, item.parent_type, item.parent_bone = self.rig, "BONE", bone
        item.matrix_parent_inverse = Matrix.Translation((0.0, -rest.length, 0.0)) @ rest.matrix_local.inverted() @ Matrix.Translation(rest.matrix_local.translation)

    def give(self, name, bone, word=None):
        """Puts a model into a hand. Gives the empty it hangs on, to be turned, moved or hidden."""
        onto = self.empty(word or name + " held")
        onto.rotation_mode = "ZYX"
        self.tie(onto, bone)
        items = []
        for item in own(name):
            if item.name.startswith("seams"):                         # the light round its closed shutter: this one is open
                bpy.data.objects.remove(item)
            else:
                items.append(item)
        self.take_in(items, onto)
        self.things[bone] = items
        return onto

    def door(self, open_=True):
        """The lantern's door, for the clips at the flask."""
        import lantern
        for item in self.things.get("grip.R", []):
            if item.name.startswith("door"):
                item.rotation_mode = "XYZ"
                item.rotation_euler.z = math.radians(lantern.OPEN if open_ else 0.0)

    def stand(self, pose):
        """Stands still in a pose of make/arms_base.py. Arms with clips: the strap and the ropes lie as at the beginning of "idle-loop", the ropes out of sight."""
        more = {}
        if "idle-loop" in self.clips:
            self.hold_at("idle-loop", 0.0)
            bpy.context.view_layer.update()
            seen = self.rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            more = {b.name: b.matrix_basis.copy() for b in seen.pose.bones if b.name[:-2] not in arms_base.BONES + ["grip"]}
            self.free()
        arms_base.stand(self.rig, pose)
        for name, basis in more.items():
            self.rig.pose.bones[name].matrix_basis = basis
        bpy.context.view_layer.update()

    def hold_at(self, clip, second):
        """Stands still in one moment of a clip: night.Figure.hold(); `hold` is the empty on the eye here, as night.carry() calls it."""
        self.free()
        night.Figure.hold(self, clip, second)
        self.door(clip == "flask_fill")
        self.still = True

    def play(self, start, *clips, into=0.0):
        """night.Figure.play(); the first call takes away the moment in which hold_at() left them."""
        if self.still:
            self.free()
        return night.Figure.play(self, start, *clips, into=into)

    def free(self):
        """Nothing on the track any more: there is room for one strip at a time only."""
        for strip in list(self.track.strips):
            self.track.strips.remove(strip)
        self.still = False


def take(world, name, clip=None, second=0.0, pose=None, left="hammer", right="lantern"):
    """`world` needs only .scene and .eye. Gives it .hands, .held, .hold, .swing and .flame, as night.carry() does."""
    main, scene = ink.Night.one, world.scene
    held = ink.Night(scene, {"flame": {"at": tuple(FLAME), "reach": 1.6, "energy": 0.30, "decay": 0.8, "halo": 0.0},
                             "back": {"at": tuple(BACK), "reach": 1.6, "energy": 0.13, "decay": 0.5, "halo": 0.0}}, {"floor": 2.0, "thin": 0.0, "low": 0.0, "glow": 0.0})
    both = Hands(world, name)
    if left:
        both.hammer = both.give(left, "grip.L")
    both.swing = both.give(right, "grip.R", "lantern swings") if right else both.empty("lantern swings")
    if not right:
        both.tie(both.swing, "grip.R")
    held.lamps["flame"].parent, held.lamps["back"].parent = both.swing, both.hold
    for item in both.things.get("grip.R", []):
        if item.name.startswith("flame"):
            world.flame = item                                        # its origin is its foot: make/film.py leans it
    glow = ink.card("glow of the flame", [(x * 0.15, y * 0.15, 0.17) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ink.halo(0.34, "ink halo of the flame", False))
    both.home.objects.link(glow)                                      # always turned to the eye, and before the whole lantern
    for kind, goal in (("COPY_LOCATION", held.lamps["flame"]), ("DAMPED_TRACK", world.eye)):
        made = glow.constraints.new(kind)
        made.target = goal
    made.track_axis = "TRACK_Z"
    both.glow = glow
    ink.Night.one, world.held, world.swing, world.hold, world.hands = main, held, both.swing, both.hold, both
    for axis, much, slow in ((0, 0.022, 1.4), (1, 0.016, 1.8)):      # little: the lean of its flame has to be seen
        night.restless(both.swing, "rotation_euler", much, slow, axis=axis, seed=7 + axis)
    night.restless(both.hold, "location", 0.004, 3.2, axis=1, seed=9)
    night.restless(held.lamps["flame"], '["energy"]', 0.012, 1.4, seed=1)
    lit_outside(both.body, "scan_pier_rope__small")
    if clip:
        both.hold_at(clip, second)
    elif pose or "idle-loop" not in both.clips:
        both.stand(pose or arms_base.IDLE)
    else:
        both.hold_at("idle-loop", second)
    return both


def lit_outside(items, kind):
    """The hauled ropes belong to the trap: they get the light of the scene. By the small lamp at the hand, which shines from below, they were dark grey
    beside the trap's own golden ones. Called after the scene's lamps are the ruling ones again."""
    old = bpy.data.materials.get("ink sheet " + kind)
    if old:
        old.name = "ink sheet in the hand " + kind
        new = ink.tiled(kind)
        for item in items:
            for slot in item.material_slots:
                if slot.material == old:
                    slot.material = new


def instead(name, **about):
    """From now on night.carry() brings these arms."""
    def carry(world):
        return take(world, name, **about).hold
    night.carry = carry


def moment(word):
    """"idle", "read" or "<clip>@<second>" as words for take()."""
    if word in POSES:
        return {"pose": POSES[word]}
    clip, _at, second = word.partition("@")
    return {"clip": clip, "second": float(second or 0.0)}


if __name__ == "__main__":
    import look_night
    for word in sys.argv[sys.argv.index("--") + 1:]:
        how, name, what = word.split(":")
        for one in what.split(","):                                  # work/<name>.glb will do too
            look_night.OTHER.clear()
            world = night.World()
            finer = look_night.aim(world, (0.25, 13.3), (-0.02, 16.6, 0.42))
            take(world, name, **moment(one))
            world.held.mist["finer"] = finer
            look_night.shoot(world, finer, "hands_%s_%s" % (name, one.replace("@", "_")), how == "plain")
