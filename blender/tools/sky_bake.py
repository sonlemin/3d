"""sky_bake.py: draws the skies of make/weather.json as flat maps of the whole sky, for make/sky_files.py, which makes the game's files out of them.

    blender --background --factory-startup --python-exit-code 1 --python tools/sky_bake.py -- [night dusk ...] [wide=8192] [samples=4]

Nothing is invented here: the sky is tools/heaven.py itself, with the settings of make/weather.json. Only the way a spot of the sky is found is another
one: instead of a dome round an eye there is a flat sheet, and each spot of the sheet knows its direction (its place from left to right is the way round,
its height is the height over the horizon). So the map has no seams of a cube and no blurred corners.

A sheet shows the sky from the horizon up, 0 to 90 degrees; from left to right 0 to 360 degrees round, where 0 is the far side, 90 the warden's right, 180 the
town. That is how Godot 4.7 reads a panorama: its left edge is -z (tried: its middle is +z).

What moves is not in the maps: moon, stars, bow and bolt are left out, their light on the clouds stays. Maps, in work/skyfiles/:

    <sky>_sky_<k>.exr      the sky, k = 0 to 3 from left to right
    <sky>_open_<k>.exr     1 where moon, stars and bow are seen whole, 0 where cloud hides them (only for skies that have one of them)
    <sky>_flash_<k>.exr    the light that a stroke of lightning lays into the clouds (storm)
    settings.json          every sky's settings, "like" worked out
"""
import copy
import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import bpy
import heaven
import ink
import kit
from ink import Wire

OUT = kit.WORK / "skyfiles"
SKIES = json.loads((HERE / "make" / "weather.json").read_text())
LOW = math.radians(0.30)                                          # the lowest spot that is asked for: everything under it is its colour, going to black (sky_files.py)


def about(kind):
    """The settings of a sky, with those of the sky it is "like" (as in make/weather.py)."""
    own = SKIES[kind]
    return own if "like" not in own else _over(about(own["like"]), {k: v for k, v in own.items() if k != "like"})


def _over(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return {k: _over(a[k], b[k]) if k in a and k in b else b.get(k, a.get(k)) for k in {**a, **b}}
    return b


def flat_spot(net):
    """In place of ink._spot(): where on the sheet, and so in which direction of the sky."""
    place = Wire(net, net.node("ShaderNodeNewGeometry").outputs["Position"], True)
    round_, high, _z = net.split(place)
    high = net.high(high, LOW)
    flat = net.one("COSINE", high)
    look = net.pack(net.one("SINE", round_) * flat, net.one("COSINE", round_) * flat, net.one("SINE", high))
    return look * 600.0, look * -1.0, 600.0


def sheet(scene, material, around=600.0):
    """In place of heaven.dome(): a sheet as wide as the way round (in radians) and as high as from the horizon to the zenith."""
    mesh = bpy.data.meshes.new("sheet")
    mesh.from_pydata([(-0.1, -0.1, 0), (math.tau + 0.1, -0.1, 0), (math.tau + 0.1, math.pi / 2 + 0.1, 0), (-0.1, math.pi / 2 + 0.1, 0)], [], [(0, 1, 2, 3)])
    mesh.materials.append(material)
    thing = bpy.data.objects.new("sheet", mesh)
    scene.collection.objects.link(thing)
    return thing


def without_what_moves(h):
    h = copy.deepcopy(h)
    h.pop("stars", None), h.pop("bow", None)
    if "moon" in h:                                               # its light stays, its disc goes: a "sun" that is not bright
        h["sun"] = {**h.pop("moon"), "size": 1e-4, "bright": 0.0}
    return h


def only_open(h):
    h = without_what_moves(h)
    h.pop("photo", None), h.pop("flash", None)
    h["back"] = [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]
    if "sun" in h:
        h["sun"].update({"rings": 0.0, "wides": 0.0})
    if "clouds" in h:
        h["clouds"].update({"belly": [0.0, 0.0, 0.0], "shine": 0.0})
    return h


def only_flash(h):
    h = only_open(h)
    h["back"], h["flash"] = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], SKIES["storm"]["heaven"]["flash"]
    return h


def passes(sky):
    """{pass: (the settings of heaven, what the "mist" says)}"""
    h = sky["heaven"]
    made = {"sky": (without_what_moves(h), {})}
    if "moon" in h or "stars" in h:
        made["open"] = (only_open(h), {})
    if "bow" in h:                                                # the bow comes and goes along its way: the same patches as in the picture
        made["open"] = ({"back": [[0.0] * 3, [0.0] * 3], "bow": {"sun": h["bow"]["sun"], "much": 1.0}}, {"patches": True})
    if "flash" in h:
        made["flash"] = (only_flash(h), {"flash": 1.0})
    return made


def draw(kind, wide, samples):
    sky = about(kind)
    for word, (settings, says) in passes(sky).items():
        began = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.fps = 24
        ink.Night(scene, {}, {**sky["mist"], "sky": 1.0, "sea": 0.0, "flash": says.get("flash", 0.0)}, 0, sky.get("far"))
        bow = heaven.bow
        if says.get("patches"):
            heaven.bow = lambda net, look, sun: (net.pack(1.0, 1.0, 1.0), 0.0)
        heaven.sky(scene, settings)
        heaven.bow = bow
        eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        scene.collection.objects.link(eye)
        scene.camera = eye
        eye.data.type, eye.data.ortho_scale = "ORTHO", math.pi / 2
        part = wide // 4
        ink.ready(scene, (part, part), samples)
        scene.render.use_compositing = False
        scene.render.filter_size = 1.0
        scene.render.image_settings.file_format, scene.render.image_settings.color_depth = "OPEN_EXR", "16"
        scene.frame_set(int(1.0 + sky.get("second", 2.0) * 24))
        for k in range(4):
            eye.location = ((k + 0.5) * math.pi / 2, math.pi / 4, 5.0)
            scene.render.filepath = str(OUT / ("%s_%s_%d.exr" % (kind, word, k)))
            bpy.ops.render.render(write_still=True)
        print("sky_bake: %s %s, %.0f s" % (kind, word, time.time() - began), flush=True)


if __name__ == "__main__":
    ink._spot, heaven.dome = flat_spot, sheet
    words = sys.argv[sys.argv.index("--") + 1:]
    given = dict(w.split("=") for w in words if "=" in w)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "settings.json").write_text(json.dumps({k: about(k) for k in SKIES}, indent=1))
    for kind in [w for w in words if "=" not in w] or list(SKIES):
        draw(kind, int(given.get("wide", 8192)), int(given.get("samples", 4)))
