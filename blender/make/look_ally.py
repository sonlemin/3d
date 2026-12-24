"""look_ally.py: is one of the three ideas for the ally ever taken for one of the dead? Their outlines alone, as small as the game shows them.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_ally.py -- outlines
    ... -- call          the same for the moment in which they call

Black on gray, 60 and 25 pixels to a person of 1.8 m (12 m and 27 m away at 1080 lines and 75 degrees of view), enlarged without softening, beside the three
dead in the middle of a step. Rows: as the warden sees the ally on the way home, from the far end of the bridge, and from the side.
Writes work/ally/ally_outlines.png or ally_outlines_call.png. A name is looked up in out/, else in work/ (its .blend).
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import bpy
import kit
import numpy as np
from mathutils import Vector

WHO = {"ally_a": ("idle-loop", 0.0), "ally_b": ("idle-loop", 0.0), kit.named("ally", "c"): ("idle-loop", 0.0), "grappler_d": ("walk-loop", 0.5), "diver_d": ("walk-loop", 0.5), "hatchling_d": ("run-loop", 0.25)}
WAYS = {"from the bridge, near": 4.5, "from the bridge, far": -21.0, "from the side": 90.0}          # degrees round the figure, from its front to its left
SPAN, BASE, GRAY = 2.304, -0.10, 0.42


def load(name):
    """(bones, all its objects) of a model, from out/ or, while it is still being built, from work/."""
    glb = kit.OUT / (name + ".glb")
    blend = kit.WORK / (name + ".blend")
    before = set(bpy.data.objects)
    if blend.exists() and (not glb.exists() or blend.stat().st_mtime > glb.stat().st_mtime) and name.startswith("ally"):
        with bpy.data.libraries.load(str(blend)) as (src, dst):
            dst.objects = [o for o in src.objects if not o.startswith(("GUIDE", "REF_"))]
            dst.actions = src.actions
        new = [o for o in dst.objects if o is not None and o.type in ("MESH", "ARMATURE")]
        for o in new:
            bpy.context.scene.collection.objects.link(o)
        rig = next(o for o in new if o.type == "ARMATURE")
        new = [o for o in new if o == rig or o.parent == rig]
    else:
        bpy.ops.import_scene.gltf(filepath=str(glb))
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
    return rig, new


def outline(degrees, pixels, fine=8):
    """The figure as a black form, (h, w) with 0 for the figure and 1 for the ground, `pixels` to 1.8 m."""
    scene = bpy.context.scene
    size = int(round(SPAN / 1.8 * pixels))
    r = scene.render
    r.resolution_x = r.resolution_y = size * fine
    a = math.radians(degrees)
    way = Vector((math.sin(a), -math.cos(a), 0.0))
    eye = scene.camera
    eye.data.ortho_scale = SPAN
    eye.location = way * 10 + Vector((0, 0, SPAN / 2 + BASE))
    eye.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(kit.WORK / "ally" / "_tile.png")
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(r.filepath, check_existing=False)
    seen = np.array(image.pixels[:], dtype=np.float32).reshape(size * fine, size * fine, 4)[::-1, :, 3]
    bpy.data.images.remove(image)
    return 1.0 - seen.reshape(size, fine, size, fine).mean((1, 3))


MOMENTS = (("idle-loop", 0.0), ("call", 0.70), ("chalk", 0.80), ("idle-loop", 0.0), ("call", 0.70), ("idle-loop", 0.0))


def at_night(name, k):
    """Puts the ally beside the slate at the town pier, for make/look_night.py: from section 6 on the way home, k = 0 at rest, 1 while it calls; 2 from the landing
    while it draws a stroke; from section 4, 12 m away, 3 at rest, 4 while it calls; 5 from the landing, at rest."""
    import dressed
    import night
    figure = night.Figure(bpy.context.scene.collection, name, dressed.PLACE[2], pale=False)
    figure.hold(*MOMENTS[k])
    figure.root.location = (*dressed.PLACE[:2], 0.0)


def main(calling):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    r = scene.render
    r.engine, r.film_transparent, r.resolution_percentage, r.fps = "BLENDER_WORKBENCH", True, 100, 30
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    scene.display.render_aa = "OFF"
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    eye.data.type = "ORTHO"
    scene.collection.objects.link(eye)
    scene.camera = eye
    (kit.WORK / "ally").mkdir(parents=True, exist_ok=True)
    columns = []
    for name, (clip, second) in WHO.items():
        if calling and name.startswith("ally"):
            clip, second = "call", 0.70
        rig, things = load(name)
        action = next((x for x in bpy.data.actions if x.name.split(".")[0] == clip and _fits(x, rig)), None)
        rig.animation_data_create()
        for track in list(rig.animation_data.nla_tracks):
            rig.animation_data.nla_tracks.remove(track)
        rig.animation_data.action = action
        if action.slots:
            rig.animation_data.action_slot = action.slots[0]
        scene.frame_set(int(round(second * 30)))
        cells = []
        for degrees in WAYS.values():
            big, small = outline(degrees, 60), outline(degrees, 25)
            big, small = np.kron(big, np.ones((5, 5))), np.kron(small, np.ones((5, 5)))
            cell = np.ones((big.shape[0], big.shape[1] + small.shape[1]))
            cell[:, :big.shape[1]] = big
            cell[-small.shape[0]:, big.shape[1]:] = small
            cells.append(np.pad(cell, 6, constant_values=1.0))
        columns.append(np.concatenate(cells, 0))
        for o in things:
            bpy.data.objects.remove(o)
        for x in list(bpy.data.actions):
            bpy.data.actions.remove(x)
    whole = np.concatenate(columns, 1)
    value = 0.02 + (GRAY - 0.02) * whole
    picture = np.dstack([value, value, value, np.ones_like(value)]).astype(np.float32)
    made = bpy.data.images.new("sheet", picture.shape[1], picture.shape[0], alpha=False)
    made.colorspace_settings.name = "sRGB"
    made.pixels.foreach_set(picture[::-1].ravel())
    made.filepath_raw, made.file_format = str(kit.WORK / "ally" / ("ally_outlines%s.png" % ("_call" if calling else ""))), "PNG"
    made.save()
    print("look_ally:", made.filepath_raw, picture.shape, "columns:", list(WHO), "rows:", list(WAYS))


def _fits(action, rig):
    """Does this action move bones that this skeleton has?"""
    names = {b.name for b in rig.data.bones}
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if '"' in curve.data_path:
                        return curve.data_path.split('"')[1] in names
    return False


if __name__ == "__main__":
    main("call" in sys.argv[sys.argv.index("--") + 1:])
