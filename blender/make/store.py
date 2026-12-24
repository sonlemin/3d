"""store.py: the game's icon, and pictures for its page in a shop. Drawn from the finished models, so they show the game and nothing else.

    ../ink/light.sh BIG ... --python make/store.py -- icon                 work/store/icon.png, 1024 x 1024: the lantern in the dark
    ../ink/turn.sh  ... --python make/store.py -- cover banner             the whole scene: work/store/cover.png (1260 x 1000), banner.png (1920 x 640)
    uv run -q --no-project --with pillow python tools/store_files.py       store/: the sizes a shop and the engine ask for, and the cover with the name on it

cover    one of the dead walks home, toward the lit gate and the windows of the town. The eye follows close behind, lower than a man's.
banner   the whole bridge from the side, over the drop.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import ink
import kit
from mathutils import Vector

STORE = kit.WORK / "store"


def shoot(scene, name, size, finer):
    """Drawn at twice the size of the 1080p game, so that the ink lines stay as thin as they are there."""
    ink.Night.one.mist["finer"] = finer
    scene.frame_set(37)
    ink.ready(scene, size)
    STORE.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(STORE / (name + ".png"))
    bpy.ops.render.render(write_still=True)
    print("store: %s" % scene.render.filepath, flush=True)


def look(camera, eye, at, tall):
    """tall: how much one sees up and down, in degrees."""
    camera.location, camera.rotation_euler = eye, (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    camera.data.sensor_fit, camera.data.angle, camera.data.shift_x, camera.data.shift_y = "VERTICAL", math.radians(tall), 0.0, 0.0


def icon():
    """Nothing but the light one carries: it has to be known at the size of a finger nail."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    ink.Night(scene, {"flame": {"at": (0.0, 0.0, -0.235), "reach": 1.6, "energy": 0.42, "decay": 0.8, "halo": 0.0},
                      "back": {"at": (-0.42, -0.50, 0.16), "reach": 1.9, "energy": 0.16, "decay": 0.5, "halo": 0.0}}, {"floor": 1.0, "thin": 0.0, "low": 0.0, "glow": 0.0})
    for item in ink.bring("lantern"):
        if item.name.startswith("seams"):
            bpy.data.objects.remove(item)
    camera = scene.camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    scene.collection.objects.link(camera)
    camera.data.clip_start = 0.02
    look(camera, (0.34, -0.80, -0.06), (0.0, 0.0, -0.188), 27.0)
    for size, off, strong in ((0.34, -0.30, 0.34), (0.075, 0.10, 0.26)):      # a wide one behind it, so that its dark frame stands before light; a small one round the flame
        glow = ink.card("glow of the flame", [(x * size, y * size, off) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ink.halo(strong, "ink halo %.2f" % size, False))
        scene.collection.objects.link(glow)
        glow.location, glow.rotation_euler = (0.0, 0.0, -0.235), camera.rotation_euler
    ink.outlines(scene)
    shoot(scene, "icon", (1024, 1024), 1.0)


def cover():
    """Close behind one of the dead: head and shoulders stand in the gate's opening, before the lit windows. The light comes from the lantern of whoever looks."""
    import night
    world = night.World()
    one = night.Figure(world.scene.collection, "grappler", 3.0)
    one.hold("walk-loop", 0.42)
    one.root.location = (-0.10, 2.75, 0.0)
    look(world.eye, (0.72, 6.35, 1.02), (0.02, -2.0, 2.02), 54.0)
    world.night.lamps["lantern"].location = (1.55, 5.7, 1.05)
    shoot(world.scene, "cover", (1260, 1000), 1080.0 / 1000.0)


def banner():
    import night
    world = night.World(hung=(1, 3, 5))
    for k, (x, y, turn, clip, second) in enumerate(((0.5, 11.0, 0.0, "walk-loop", 0.2), (-0.6, 18.5, 4.0, "walk-loop", 0.7))):
        one = night.Figure(world.scene.collection, "grappler", turn)
        one.hold(clip, second)
        one.root.location = (x, y, 0.0)
    look(world.eye, (-21.0, 9.5, 3.2), (3.0, 10.5, 1.2), 32.0)
    world.night.lamps["lantern"].location = (0.0, 60.0, 1.15)
    shoot(world.scene, "banner", (1920, 640), 1080.0 / 640.0)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        {"icon": icon, "cover": cover, "banner": banner}[word]()
