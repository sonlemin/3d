"""The skies and the weather over the bridge, in finish C: moon and sun with real shadows, clouds with depth, rain, thunderstorm, mist, smog, snow, a rainbow.

    python3 tools/skies.py get                                       first: the real skies and the moon's real face
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/weather.py -- still:rain:home
    ... -- try:rain:home[:second]                                    small, and only the near end of the bridge: for a quick look
    ... -- seen:rain                                                 five of the dead, 4 to 26 metres away, with and without them: how far does one see? (tools/how_far.py)
    ... -- clip:rain:home:0:5[:2]                                    pictures of a film, from second 0 to 5 (every second one): work/weather/clip_rain_home/0001.png ...

Each entry of SKIES is one weather: what the air is like ("mist"), which light comes from far off ("far"), what stands in the sky ("heaven"), what falls
("falls") and whether things are wet. A SKY of the pack is only a picture and a trial: which of them the game has is Sonlm's to say, and none of it
goes into game/ before gate 2.
"""
import json
import math
import pathlib
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import fall
import fog
import hands
import heaven
import ink
import kit
import night
from mathutils import Vector

OUT = kit.WORK / "weather"
SMALL = ("cliff_town", "cliff_far", "far_crest", "old_bridge", "yard_things")
SKIES = json.loads((pathlib.Path(__file__).resolve().parent / "weather.json").read_text())


def about(kind):
    """The settings of a sky; "like" takes over another one's, and changes only what is named."""
    own = SKIES[kind]
    if "like" not in own:
        return own
    return _over(about(own["like"]), {k: v for k, v in own.items() if k != "like"})


def _over(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return {k: _over(a[k], b[k]) if k in a and k in b else b.get(k, a.get(k)) for k in {**a, **b}}
    return b


def make(kind, view, quick=False):
    sky = about(kind)
    gone = {"home": (1, 2, 3), "gate": (1, 2, 3, 4)}.get(view, ()) if quick else ()
    world = night.World(weather=sky, fallen=gone, without=SMALL if quick else ())
    night.alive(world)
    night.look(world, view)
    if sky.get("carry", True):
        hands.take(world, "arms", pose=hands.POSES["idle"])
    fallen_things(world, sky, quick)
    if "bolt" in sky:
        world.bolt = bolt(world.scene, sky["bolt"], world.eye.location)
    return world, sky


def bolt(scene, b, eye):
    """The lightning itself, behind the ridge: a photographed bolt (tools/plates.py) on a leaf that is turned to the eye. It burns with mist["flash"]."""
    way = heaven.way(*b["at"])
    side, foot = Vector((way.y, -way.x, 0.0)).normalized() * b["high"] * b["wide"] / 2, Vector((eye.x, eye.y, 0.0)) + way * b["far"]
    high = Vector((0.0, 0.0, b["high"]))
    material, net = ink._empty("ink bolt")
    material.use_backface_culling = False
    n = net.call(ink.Night.one.tree)
    uv = ink.Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True)
    seen, _g, _b = net.split(heaven.picture(net, heaven.SKIES / "plates" / "bolt.png", uv, data=True))
    x, y, _z = net.split((uv - (0.5, 0.55, 0.0)) * Vector((2.6, 1.7, 0.0)))
    glow = net.exp(-4.0 * (x * x + y * y)) * 0.055                                          # the rain and the air round it glow too
    leaf = ink.card("bolt", (foot - side, foot + side, foot + side + high, foot - side + high), ink._soft(material, net, net.pack(0.86, 0.91, 1.0) * 1.0, net.clip(seen * 1.1 + glow) * n["flash"]))
    leaf.visible_shadow = False
    scene.collection.objects.link(leaf)
    return leaf


def fallen_things(world, sky, quick=False):
    falls, eye, scene = sky.get("falls", {}), world.eye, world.scene
    if "rain" in falls:
        r = falls["rain"]
        fall.rain(scene, eye, **{**{"count": 5200}, **r.get("near", {})})
        fall.rain(scene, eye, **{**{"name": "rain far off", "count": 7000, "box": (34.0, 34.0, 13.0), "long": 0.75, "seed": 8, "much": 0.5, "pixels": 0.9}, **r.get("far", {})})
        feet = eye.location
        spots = fall.land(scene, r.get("splashes", 5200), (feet.x - 7.0, feet.x + 7.0, feet.y - 13.0, feet.y + 13.0))
        fall.splashes(scene, eye, spots)
        under = arch(scene)
        if under:
            fall.drips(scene, eye, under)
        print("weather: %d splashes, %d drips" % (len(spots), len(under)))
    if "snow" in falls:
        fall.snowfall(scene, eye, falls["snow"])


def arch(scene, many=70):
    """Spots under the gate's arch and along its edge, where water gathers and drips: rays straight up from the landing."""
    import random
    chance, depths, spots = random.Random(4), bpy.context.evaluated_depsgraph_get(), []
    for _ in range(many * 6):
        x, y = chance.uniform(-2.9, 2.9), chance.choice((-3.18, -4.22)) + chance.uniform(-0.10, 0.10)
        hit, place, normal, _f, item, _m = scene.ray_cast(depths, Vector((x, y, 2.0)), Vector((0, 0, 1)), distance=4.0)
        if hit and place.z > 2.4 and item.name.startswith("gate"):
            spots.append(tuple(place))
    return spots[:many]


def settle(world, sky, size, more):
    scene = world.scene
    ink.ready(scene, (size * more, size * 9 // 16 * more))
    world.night.mist["finer"] = 1080.0 / (size * 9 // 16 * more)
    if hasattr(world, "held"):
        world.held.mist["finer"] = world.night.mist["finer"]
    e = scene.eevee
    e.use_shadows = "far" in sky
    if "far" in sky:
        e.shadow_ray_count, e.shadow_step_count = 1, sky.get("steps", 6)
    if "fog" in sky:
        fog.settle(scene, sky["fog"])
    if sky.get("water") and sky.get("mirrors", True):
        e.use_raytracing = True
        e.ray_tracing_method = "SCREEN"
        o = e.ray_tracing_options
        o.resolution_scale, o.trace_max_roughness, o.use_denoise = sky.get("mirror_scale", "2"), 0.5, True
        o.screen_trace_quality, o.screen_trace_thickness = 0.35, 0.25
        e.fast_gi_method, e.use_fast_gi = "AMBIENT_OCCLUSION_ONLY", False
        world.dome.hide_probe_volume = True


def still(kind, view, size=1280, more=2, second=None, quick=False, tag=""):
    began = time.time()
    world, sky = make(kind, view, quick)
    settle(world, sky, size, more)
    world.scene.frame_set(int(night.frame(second if second is not None else sky.get("second", 2.0))))
    OUT.mkdir(parents=True, exist_ok=True)
    file = OUT / ("%s%s_%s.png" % (tag, kind, view))
    world.scene.render.filepath = str(file)
    built = time.time()
    bpy.ops.render.render(write_still=True)
    print("weather: %s built in %.0f s, drawn in %.0f s" % (file.name, built - began, time.time() - built), flush=True)


# ------------------------------------------------------------------------------------------------------ how far one sees the dead
PACE = {"grappler_d": 1.2, "diver_d": 1.0}                       # metres a second
ROW = (("grappler_d", 1.25, 4.0, -8), ("diver_d", -1.15, 8.0, 6), ("grappler_d", 1.0, 13.0, -5), ("diver_d", -0.5, 19.0, 1), ("grappler_d", 0.5, 26.0, -1))      # who, how far right, how far away, turned (0: toward the town)


def placed(world, row, walks=0.0):
    """The dead on the bridge before the warden: standing in the middle of a step, or walking home for `walks` seconds."""
    feet, made = night.VIEWS["watch"][0], []
    for k, (name, x, far, turn) in enumerate(row):
        one = night.Figure(world.scene.collection, name, turn=turn)
        step = "walk" if "walk" in one.clips else next(iter(one.clips))
        one.root.location = (x, feet[1] + far, 0.0)
        if walks:
            one.play(-0.37 * (k + 1), ("walk-loop", walks + 0.37 * (k + 1) + 0.5))
            one.go((0.0, (x, feet[1] + far, 0.0), turn), (walks, (x, feet[1] + far - PACE.get(name, 0.8) * walks, 0.0), turn))
        else:
            one.hold(step, 0.31 * one.length(step) * (1 + k % 3))
        one.shadows(world.night)
        made.append(one)
    return made


def seen(kind, size=1920, tag="", only=""):
    """The warden stands on the first section and looks to the far pier; five of the dead come. Three pictures: with them, without them, and only where they are."""
    began = time.time()
    world, sky = make(kind, "watch")
    row = placed(world, ROW)
    settle(world, sky, size, 1)
    scene = world.scene
    scene.frame_set(int(night.frame(sky.get("second", 2.0))))
    OUT.mkdir(parents=True, exist_ok=True)
    print("weather: seen %s built in %.0f s" % (kind, time.time() - began), flush=True)
    bodies = [b for one in row for b in one.body]
    for word in ([only] if only else ["with", "without"]):       # one picture in a run takes less memory than both
        began = time.time()
        for b in bodies:
            b.hide_render = word == "without"
        scene.render.filepath = str(OUT / ("%sseen_%s_%s.png" % (tag, kind, word)))
        bpy.ops.render.render(write_still=True)
        print("weather: seen_%s_%s.png drawn in %.0f s" % (kind, word, time.time() - began), flush=True)
    where = OUT / "seen_where.png"
    if not where.exists():                                       # the same for every sky: each figure in a gray of its own
        for b in bodies:
            b.hide_render = False
        scene.render.engine = "BLENDER_WORKBENCH"
        shade = scene.display.shading
        shade.light, shade.color_type, shade.show_object_outline, shade.show_cavity = "FLAT", "OBJECT", False, False
        scene.display.render_aa = "OFF"
        scene.view_settings.view_transform = "Raw"
        for item in scene.objects:
            item.color = (0.0, 0.0, 0.0, 1.0)
        for k, one in enumerate(row):
            for b in one.body:
                b.color = ((k + 1) * 0.15, (k + 1) * 0.15, (k + 1) * 0.15, 1.0)
        for item in scene.objects:                               # rain, mist and the lantern in the hand are not in the way here
            if item.type == "MESH" and any(word in item.name for word in ("rain", "snow", "splash", "drips", "fog", "wisp", "sky", "dome", "bolt", "halo")):
                item.hide_render = True
        scene.render.use_compositing = False
        scene.render.filepath = str(where)
        bpy.ops.render.render(write_still=True)
        print("weather: seen_where.png", flush=True)


# ------------------------------------------------------------------------------------------------------ what moves
def strikes(world, *beats):
    """Lightning: each beat is (second, how strong, how strong the bolt itself is). The light swells within a tenth of a second and dies slowly, one breath for each
    stroke and never two within a second: the game forbids anything that flickers faster than three times a second, and a flash over the whole picture."""
    flash, last = [(0.0, 0.0)], 0.0
    for at, much, _bolt in beats:
        flash += [(at - 0.06, last), (at + 0.04, much), (at + 0.16, much * 0.80), (at + 0.42, much * 0.34), (at + 0.95, much * 0.07), (at + 1.35, 0.0)]
    night.key(world.night.mist, '["flash"]', flash, "BEZIER")
    power = world.night.sun["power"]
    night.key(world.night.sun, '["power"]', [(s, v * power) for s, v in flash], "BEZIER")
    if hasattr(world, "bolt"):
        shown = [(0.0, True)]
        for at, _much, bolt in beats:
            shown += [(at - 0.10, not bolt), (at + 0.75, True)]
        night.key(world.bolt, "hide_render", shown, "CONSTANT")


def rises(world, start, seconds, frm=-2.0, to=9.0, way=(12.0, 15.0), dim=0.16):
    """The sun comes up, much faster than it does: the light of the sky first, then the sun itself, red and then gold."""
    sun, mist = world.night.sun, world.night.mist
    power, steps = sun["power"], 14
    colour = [sun["colour_" + k] for k in ("red", "green", "blue")]
    places, powers, tints = [], [], {k: [] for k in ("red", "green", "blue")}
    for k in range(steps + 1):
        share = k / steps
        soft = share * share * (3.0 - 2.0 * share)
        high, second = frm + (to - frm) * soft, start + seconds * share
        places.append((second, heaven.way(way[0] + (way[1] - way[0]) * soft, high) * 10.0))
        up = min(1.0, max(0.0, (high + 0.4) / 5.0))
        powers.append((second, power * up))
        for name, own, low in zip(("red", "green", "blue"), colour, (1.0, 0.40, 0.16)):
            tints[name].append((second, low + (own - low) * min(1.0, max(0.0, high / to))))
    night.key(sun, "location", places)
    night.key(sun, '["power"]', powers)
    for name, keys in tints.items():
        night.key(sun, '["colour_%s"]' % name, keys)
    for name in ("above", "below"):
        for part in ("red", "green", "blue"):
            word = '["%s_%s"]' % (name, part)
            night.key(sun, word, [(start, sun[word[2:-2]] * dim), (start + seconds, sun[word[2:-2]])])
    night.key(mist, '["sky"]', [(start, dim * 1.3), (start + seconds, 1.0)])


MOVES = {
    "storm": lambda world: strikes(world, (1.3, 0.75, False), (3.6, 1.0, True)),
    "dawn": lambda world: rises(world, 0.0, 6.0),
}
COME = tuple((name, x, far + 3.8, turn) for name, x, far, turn in ROW)
WALK = {"storm": COME, "full": COME, "fog": (("grappler_d", 0.55, 9.0, -4),)}      # who comes in these clips, seen from "watch"
FAST = {"half": {"heaven": {"clouds": {"speed": 0.12, "boil": 0.05}}}, "full": {"heaven": {"clouds": {"speed": 0.12, "boil": 0.05}}, "mist": {"wind_x": 1.3, "wind_y": 0.5}},
        "sea": {"heaven": {"clouds": {"speed": 0.10, "boil": 0.05}}, "mist": {"wind_x": 1.6, "wind_y": 0.6}}, "fog": {"mist": {"wind_x": 0.8, "wind_y": 0.35}},
        "smog": {"mist": {"wind_x": 0.7, "wind_y": 0.3}}}


def clip(kind, view, first, last, step=1, many=0, size=1280):
    """The pictures of a film, one after another; what is there already is not drawn again. `step` 2: every second one only, as ink films are often made ("on twos").
    `many`: only so many of them in this turn."""
    folder = OUT / ("clip_%s_%s" % (kind, view))
    folder.mkdir(parents=True, exist_ok=True)
    wanted = [k for k in range(int(first * night.FPS) + 1, int(last * night.FPS) + 1, step) if not (folder / ("%04d.png" % k)).exists()]
    wanted = wanted[:many] if many else wanted
    if not wanted:
        return
    if kind in FAST:
        SKIES[kind] = {"like": kind + " as it is", **FAST[kind]}
    began = time.time()
    world, sky = make(kind, view)
    settle(world, sky, size, 1)
    if kind in MOVES:
        MOVES[kind](world)
    if view == "watch" and kind in WALK:
        placed(world, WALK[kind], last)
    print("weather: clip of %s from %s, %d pictures, built in %.0f s" % (kind, view, len(wanted), time.time() - began), flush=True)
    began = time.time()
    for done, k in enumerate(wanted):
        world.scene.frame_set(k)
        world.scene.render.filepath = str(folder / ("%04d.png" % k))
        bpy.ops.render.render(write_still=True)
        if done in (0, 4) or done == len(wanted) - 1:
            print("weather: picture %d, %.1f s each" % (k, (time.time() - began) / (done + 1)), flush=True)


for _name in FAST:
    SKIES[_name + " as it is"] = SKIES[_name]

if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        what, kind, view, *rest = word.split(":") + [""] * (word.count(":") < 2)
        if what == "still":
            still(kind, view, 1920, 1, second=float(rest[0]) if rest else None)
        elif what == "try":
            still(kind, view, 960, 1, float(rest[0]) if rest else None, True, "try_")
        elif what == "seen":
            seen(kind, only=view)
        elif what == "clip":
            clip(kind, view, float(rest[0]), float(rest[1]), int(rest[2]) if len(rest) > 2 else 1, int(rest[3]) if len(rest) > 3 else 0)
    print("weather: at most %.1f GB" % (__import__("resource").getrusage(__import__("resource").RUSAGE_SELF).ru_maxrss / 1e6), flush=True)
