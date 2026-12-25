"""film_new.py: short shots of what was built last, each as the warden sees it. The words are those of make/film.py (plain, at, sheet, frames, sound):

    ARMS=arms blender --background --factory-startup --python-exit-code 1 --python <folder>/make/film_new.py -- plain:bell:0.5,1.6,2.0
    ... -- frames:bell:1:120                     draws the pictures; then  tools/cut_film.py new fill chalk bell slab ...

fill    the lantern is held under the flask: the tap turns, oil runs, its level falls
chalk   the ally draws the fourth stroke on the slate
bell    the rope is pulled, and the bell swings and strikes
slab    the nest under the town's landing: a slab breaks from below, stands up and sobs; then it bursts, and what climbs out runs home
broken  a section creaks, groans and falls under the warden; he catches the edge, climbs back and looks at the gap
away    the bell calls a name: one of the dead stops, lays a hand on its chest, and its coat sinks down empty
sinks   the first light: three of them kneel and run through between the planks
"""
import math
import os
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
os.environ.setdefault("ARMS", "arms")
import bpy
import film
import ink
import kit
import night
from film import G, Shot, frame, smooth
from mathutils import Matrix, Vector

LOOK = {name: about.get("look", 0.0) for name, about in kit.spec("arms")["animations"].items()}       # how far the view is tilted for a clip
TOWN = -21.0                                                       # there the first houses stand


def shown(items, spans, last):
    """These things are only there in the spans of seconds."""
    for item in items:
        for f in range(1, int(frame(last)) + 2):
            there = any(a <= (f - 1) / film.FPS < b for a, b in spans)
            if f == 1 or there != before:
                item.hide_render = item.hide_viewport = not there
                item.keyframe_insert(data_path="hide_render", frame=f)
                item.keyframe_insert(data_path="hide_viewport", frame=f)
            before = there


def moved(item, path, points, axis):
    """Keys on one number of a property: [(second, value)], in straight lines."""
    for second, value in points:
        getattr(item, path)[axis] = value
        item.keyframe_insert(data_path=path, index=axis, frame=frame(second))
    for curve in night.curves(item, path):
        if curve.array_index == axis:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"


def shapes(one, *moves):
    """The shape keys of a figure go with its clips: moves are [(second, clip)], and after each its last picture stays. night.Figure moves only bones."""
    for item in one.body:
        keys = item.data.shape_keys
        if keys is None:
            continue
        acts, there = {}, keys.animation_data
        for track in there.nla_tracks if there else ():
            if track.strips:
                acts[track.name.split(".")[0]] = (track.strips[0].action, track.strips[0].action_slot)
        if there and there.action:
            acts.setdefault(there.action.name.split(".")[0], (there.action, there.action_slot))
        runs = {}                                                      # {clip: {key: its values, one a picture}}
        for clip in {m[1] for m in moves} & set(acts):
            action, slot = acts[clip]
            long = int(math.ceil(one.length(clip) * film.FPS)) + 1
            runs[clip] = {c.data_path: [c.evaluate(k) for k in range(long)] for c in action.layers[0].strips[0].channelbag(slot).fcurves}
        if there:
            keys.animation_data_clear()
        for key in keys.key_blocks[1:]:
            path = 'key_blocks["%s"].value' % key.name
            key.value = 0.0
            key.keyframe_insert(data_path="value", frame=1)
            for second, clip in moves:
                first = int(round(frame(second)))
                for k, value in enumerate(runs.get(clip, {}).get(path) or [0.0]):
                    key.value = value
                    key.keyframe_insert(data_path="value", frame=first + k)


def fill():
    """The one spare filling: the lantern's little door opens, its cap comes under the spout, the tap turns. 4 s, and the glass is empty."""
    shot = Shot(6.6)
    begin, x, y = 1.55, -2.034, -1.665
    shot.eye((0.0, -0.95, -0.95, 58.0, -6.0), (1.35, x, y, 90.0, LOOK["flask_fill"]), (begin + 4.1, x, y, 90.0, LOOK["flask_fill"]), (6.6, x + 0.06, y + 0.05, 78.0, -22.0))
    shot.hands((begin - 0.25, "flask_ready", "flask_fill"))
    import look_flask
    glass, oil = look_flask.through(ink)
    items = {o.name.split(".")[0]: o for o in night.stand(shot.dead, "oil_flask", look_flask.PLACE)}
    for word, item in items.items():
        if word in ("glass", "oil"):
            item.data = item.data.copy()
            for slot in item.material_slots:
                if slot.material.name.startswith(("ink glass", "ink oil")):
                    slot.material = glass if word == "glass" else oil
    shown([items["stream"]], [(begin + 0.30, begin + 3.70)], shot.seconds)
    moved(items["oil"], "scale", [(begin + 0.35, 1.0), (begin + 3.70, 0.05)], 2)
    shown([items["oil"]], [(0.0, begin + 3.70)], shot.seconds)
    tap = items["tap"]
    tap.rotation_mode = "QUATERNION"
    rest = tap.rotation_quaternion.copy()
    for second, much in ((0.0, 0.0), (0.30, 1.0), (3.70, 1.0), (4.0, 0.0)):      # the file's own clip, 26 degrees
        tap.rotation_quaternion = rest @ Matrix.Rotation(math.radians(-26.0 * much), 4, "X").to_quaternion()
        tap.keyframe_insert(data_path="rotation_quaternion", frame=frame(begin + second))
    import lantern
    for item in shot.world.hands.things.get("grip.R", []):
        if item.name.startswith("door"):
            item.rotation_mode = "XYZ"
            moved(item, "rotation_euler", [(begin - 0.25, 0.0), (begin, math.radians(lantern.OPEN)), (begin + 4.02, math.radians(lantern.OPEN)), (begin + 4.27, 0.0)], 2)
    shot.sound("peg", begin + 0.12, (-2.7, -1.7), -14.0)
    shot.sound("latch", begin - 0.22, (-2.5, -1.7), 0.0)
    shot.sound("trickle", begin + 0.32, (-2.6, -1.7), 0.0)
    shot.sound("latch", begin + 4.24, (-2.5, -1.7), -2.0)
    shot.give()
    return shot


def chalk():
    """A wave more: the fourth stroke. The pole's foot carries the chalk."""
    shot = Shot(4.6)
    begin = 1.3
    shot.eye((0.0, 0.10, 1.00, -146.0, -2.0), (1.6, 0.55, -0.10, -143.0, -3.0), (4.6, 0.72, -0.32, -139.0, -2.0))
    import dressed
    ally = night.Figure(shot.dead, "ally", dressed.PLACE[2], pale=False)
    ally.root.location = (*dressed.PLACE[:2], 0.0)
    breath = ally.length("idle-loop")
    ally.play(begin - breath, ("idle-loop", breath), ("chalk", None), ("idle-loop", breath))
    for k, stroke in enumerate(shot.world.bridge.parts.get("chalk_stroke_a", [])[1:]):       # the letter that comes twice: the fourth
        for item in stroke:
            top = max((item.matrix_world @ v.co).z for v in item.data.vertices)
            at = item.matrix_world.copy()
            for f in range(int(frame(begin + 0.5)), int(frame(begin + 1.0)) + 1):
                much = min(1.0, max(0.0, ((f - 1) / film.FPS - begin - 0.62) / 0.26))        # drawn from its upper end down
                item.hide_render = item.hide_viewport = much <= 0.02
                item.matrix_world = Matrix.Translation((0, 0, top)) @ Matrix.Scale(max(much, 0.02), 4, (0, 0, 1)) @ Matrix.Translation((0, 0, -top)) @ at
                for path in ("location", "scale", "hide_render", "hide_viewport"):
                    item.keyframe_insert(data_path=path, frame=f)
    shot.sound("chalk", begin + 0.61, (2.8, -1.4), 2.0)
    shot.give()
    return shot


def bell():
    """One pull, a second long; the bell strikes when the arm is down."""
    shot = Shot(5.4)
    import look_bell
    x, y, turn = look_bell.PLACES["a"]
    begin = 1.7
    feet, at, _screen = look_bell.ringer("a")
    away = math.degrees(math.atan2(-(at[0] - feet[0]), at[1] - feet[1]))
    shot.eye((0.0, feet[0] + 0.75, feet[1] + 1.05, away - 20.0, 5.0), (begin - 0.3, *feet, away, 0.0), (begin + 1.0, *feet, away, 0.0), (begin + 1.9, *feet, away, 13.0), (5.4, feet[0], feet[1], away, 12.0))
    one = night.Figure(shot.dead, "bell", turn, pale=False)
    one.root.location = (x, y, 0.0)
    one.play(begin, ("pull", None))
    shot.hands((begin - 0.25, "bell_ready", "bell_pull"))
    shot.sound("town/placeholder_bell_1.wav", begin + 0.45, (x, y), 2.0)
    shot.sound("creak0", begin + 0.05, (x, y), -14.0)
    shot.give()
    return shot


def slab():
    """The town has a nest too. An old cracked slab is pushed up from below and sobs; when nobody closes it, it bursts, and the small ones run into the town."""
    import nests
    shot = Shot(10.0)
    x, y, z = nests.SPOT["nest_slab"]
    heave, burst = 1.1, 5.2
    out = burst + nests.OPEN
    shot.eye((0.0, 0.15, 2.10, 168.0, -4.0), (1.0, 0.10, 1.70, 166.0, -14.0), (2.6, 0.02, 0.62, 160.0, -27.0), (4.9, 0.05, 0.35, 159.0, -30.0), (5.7, 0.20, 0.75, 162.0, -26.0), (7.0, 0.22, 0.85, 167.0, -16.0), (10.0, 0.18, 0.55, 176.0, -4.0))
    for item in shot.world.bridge.boxed["Landing"]:                # the whole slab makes room for the one that breaks: they look the same
        if item.name.startswith("nest_stone"):
            shown([item], [(0.0, heave)], shot.seconds)
    one = night.Figure(shot.dead, "nest_slab", pale=False)
    one.root.location = (x, y, z)
    sob = one.length("sob")
    end = one.play(heave, ("heave", None))
    one.play(end, ("sob", burst - end))
    one.play(burst, ("burst", None))
    shown(one.body, [(heave, shot.seconds + 1.0)], shot.seconds)
    shot.lean((0.2, burst, (x, y)))
    shot.sound("cries/inside/172738_alucardsbride_2.wav", 0.5, (x, y), 1.0)
    shot.sound("stone", heave + 0.15, (x, y), -3.0)
    shot.sound("stone", burst + 0.60, (x, y), 6.0)
    for late, loud in ((0.10, -8.0), (0.65, -3.0)):
        shot.sound("thump", burst + late, (x, y), loud)
    shot.puff((x, y), burst + 0.70, many=9, seed=5, high=0.12, size=0.75)
    child = night.REAL["hatchling"] if "burst_up" in night.clips(night.REAL["hatchling"]) else None
    if child:
        for k, (side, late, to) in enumerate(((-0.05, 0.05, 0.15), (0.06, 0.55, 0.75), (0.00, 1.15, -0.55), (0.04, 1.70, 0.35))):
            who = shot.one("hatchling")
            start = out + late
            free = who.play(start, ("burst_up", None))
            shapes(who, (start, "burst_up"), (free, "run-loop"))
            who.play(free, ("run-loop", shot.seconds + 0.8 - free))
            foot = y - 1.0                                          # burst_up ends a metre nearer to the town
            gone = free + (foot - TOWN) / 3.0
            way = [(0.0, x + side, foot, 0.0), (free, x + side, foot, 0.0), (free + 0.9, x + to, foot - 2.7, math.degrees(math.atan2(to - side, 2.7))), (gone, 0.0, TOWN, 0.0)]
            shot.way(who, way, weight=0.004)
            shown(who.body, [(start, shot.seconds + 1.0)], shot.seconds)
            shot.steps_of(way, free, shot.seconds, beat=0.2, loud=-10.0)
    shot.give()
    return shot


CLIMB = [  # what hands, hammer and lantern do in the clip "climb_back": the sound, seconds after they catch the edge, where, how loud
    ("peg", 0.10, -0.35, 14.5, -12.0), ("latch", 0.30, 0.35, 14.6, 0.0), ("latch", 0.41, 0.35, 14.6, -5.0), ("knock3", 2.06, -0.13, 13.9, -8.0), ("creak1", 2.60, 0.0, 14.6, -9.0), ("latch", 3.10, 0.35, 14.5, -3.0),
    ("knock1", 3.13, 0.20, 14.5, -7.0), ("knock4", 3.92, -0.38, 14.4, -12.0), ("latch", 4.48, 0.33, 14.6, -5.0), ("knock2", 4.52, 0.26, 14.6, -6.0),
    ("knock0", 5.42, 0.1, 14.4, -9.0), ("knock3", 6.00, 0.2, 14.2, -10.5), ("knock1", 6.55, 0.3, 14.1, -9.0), ("knock4", 7.10, 0.3, 14.1, -10.5)]      # the last four: he stands up and turns round


def broken():
    """A section bears no more: it creaks, it groans for two seconds, and it falls while the warden still runs, who catches the edge, climbs back, and turns round."""
    import section_break
    shot = Shot(12.0, fallen=(3,))
    bridge, scene = shot.world.bridge, shot.world.scene
    middle, groans = 17.5, 1.7
    falls, caught = groans + 2.0, groans + 2.32
    climbed = caught + 5.0
    shot.eye((0.0, 0.10, 19.6, 180.0, -3.0), (1.2, 0.08, 18.3, 180.0, -10.0), (1.9, 0.05, 17.9, 181.0, -38.0), (2.4, 0.05, 17.5, 181.0, -24.0), (3.0, 0.03, 16.5, 180.0, -9.0), (falls, 0.0, 15.35, 180.0, -5.0),
             (caught, 0.0, 15.0, 180.0, 7.0), (caught + 0.9, 0.0, 15.0, 180.0, -2.0), (climbed - 0.6, 0.0, 15.0, 180.0, -2.0), (climbed + 0.5, 0.05, 14.35, 180.0, -7.0), (climbed + 1.5, 0.30, 14.1, 60.0, -14.0),
             (climbed + 2.2, 0.32, 14.1, 4.0, -23.0), (12.0, 0.32, 14.15, 2.0, -25.0))
    # how high the eye is over the deck: it sinks with the bow, drops, hangs at 0.2 m, and stands up again
    heights = [(0.0, 1.6), (1.0, 1.58), (groans, 1.55), (2.6, 1.50), (3.2, 1.50), (falls, 1.52), (caught, 0.16), (caught + 0.22, 0.24), (caught + 0.5, 0.2), (climbed - 0.5, 0.2), (climbed + 0.45, 1.6), (12.0, 1.6)]
    lamp, last = shot.world.night.lamps["lantern"], int(round(shot.seconds * film.FPS)) + 1
    for f in range(1, last + 1):
        t = (f - 1) / film.FPS
        k = max(i for i, (s, _h) in enumerate(heights) if s <= t)
        (a, low), (b, high) = heights[k], heights[min(k + 1, len(heights) - 1)]
        much = 0.0 if b <= a else (t - a) / (b - a)
        z = low + (high - low) * (much ** 2 if (a, b) == (falls, caught) else much * much * (3.0 - 2.0 * much))
        shot.world.eye.location.z = z
        shot.world.eye.keyframe_insert(data_path="location", index=2, frame=f)
        lamp.location.z = night.CARRIED["at"][2] + z - film.EYE
        lamp.keyframe_insert(data_path="location", index=2, frame=f)
    shot.hands((caught, "climb_back"))
    # the lantern lies on the planks while he climbs: its flame stands upright, and the scene's light goes with it
    flame, held = shot.world.flame, shot.world.held.lamps["flame"]
    upright = flame.constraints.new("COPY_ROTATION")
    upright.target = shot.world.hold
    follow = lamp.constraints.new("COPY_LOCATION")
    over = bpy.data.objects.new("light of the lantern", None)
    scene.collection.objects.link(over)
    over.location = (0.0, 0.0, 0.22)
    rise = over.constraints.new("COPY_LOCATION")
    rise.target, rise.use_offset, follow.target = held, True, over
    for made in (upright, follow):
        for second, value in ((0.0, 0.0), (caught - 0.1, 0.0), (caught + 0.15, 1.0), (climbed - 0.15, 1.0), (climbed + 0.35, 0.0)):
            made.influence = value
            made.keyframe_insert(data_path="influence", frame=frame(second))
    # the section itself, with the lantern's pole and the timber with the name on its bones
    one = night.Figure(shot.dead, "section_break", pale=False)
    one.root.location = (0.0, middle, 0.0)
    one.play(0.0, ("creak-loop", groans), ("groan", None), ("fall", None))
    down = section_break.Fall()
    states = [section_break.creak(f / film.FPS % 2.0).moves for f in range(int(round(groans * film.FPS)))]
    states += [section_break.groan(f / film.FPS).moves for f in range(int(2.0 * film.FPS))]
    fine = [down.state(f) for f in range(int(2.0 * section_break.FPS) + 1)]
    states += [fine[min(len(fine) - 1, int(round(f * section_break.FPS / film.FPS)))] for f in range(int(2.0 * film.FPS) + 1)]
    for name, bone, spot in ((night.POLES[3], "pole", (2.375, 0.0, -0.08)), ("name_timber", "timber", (0.0, 2.1875, -0.21))):
        if not night.made(name):
            continue
        for item in night.stand(shot.dead, name, Matrix.Identity(4)):
            own, item.rotation_mode = item.matrix_world.copy(), "QUATERNION"
            for f, moves in enumerate(states):
                item.matrix_world = Matrix.Translation((0.0, middle, 0.0)) @ Matrix(moves[bone].tolist()) @ Matrix.Translation(spot) @ own
                item.keyframe_insert(data_path="location", frame=f + 1)
                item.keyframe_insert(data_path="rotation_quaternion", frame=f + 1)
            shown([item], [(0.0, falls + 1.95)], shot.seconds)
    for k, item in enumerate([o for o in scene.objects if o.name.startswith("gap_rope") and abs(o.matrix_world.translation.y - middle) < 0.1]):
        night.sway(item, [(0.0, 0.0), (falls, 0.16), (falls + 1.5, 0.10), (shot.seconds, 0.03)], k, speed=0.7)
        shown([item], [(falls, shot.seconds + 1.0)], shot.seconds)       # the two ropes under it stay
    shot.dust((0.0, middle), falls)
    shot.sound("bridge/placeholder_strain_1.wav", 0.15, (0.0, middle), -7.0)
    shot.sound("crack", groans + 0.40, (1.9, middle), -9.0)
    shot.sound("crack", groans + 0.97, (-1.9, middle), -6.0)
    shot.sound("bridge/placeholder_strain_1.wav", groans + 0.3, (0.0, middle), 0.0)
    shot.sound("crack", groans + 1.42, (1.9, middle), 0.0)
    shot.sound("crack", falls + 0.05, (0.0, middle), 9.0)
    shot.sound("thump", caught, (0.0, 14.9), 0.0)
    for k, (late, x, loud) in enumerate(((0.7, -1.4, -6.0), (1.0, 1.2, -9.0), (1.5, 0.2, -12.0), (2.1, -0.6, -16.0))):
        shot.sound("knock%d" % k, falls + late, (x, middle), loud)
    for name, late, x, y, loud in CLIMB:
        shot.sound(name, caught + late, (x, y), loud)
    shot.give()
    return shot


def away():
    """The bell calls a name, and the one who bears it hears it: it stops, straightens, lays a hand on its chest, and is gone. Its coat sinks down empty."""
    shot = Shot(10.2)
    one, x, y, hears = shot.one("grappler"), 0.40, 6.50, 2.2
    end = one.play(0.0, ("walk-loop", hears), ("pass", None))
    shapes(one, (hears, "pass"))
    way = [(0.0, x, y + 1.2 * hears, 0.0), (hears, x, y, 0.0), (shot.seconds + 0.5, x, y, 0.0)]
    shot.way(one, way)
    shot.eye((0.0, 0.05, 2.70, -2.0, 1.0), (1.4, 0.05, 3.15, -5.0, 0.0), (hears + 1.8, 0.06, 3.30, -6.0, 1.0), (hears + 3.6, 0.06, 3.45, -6.0, -3.0), (hears + 5.0, 0.06, 3.70, -7.0, -17.0), (shot.seconds, 0.06, 3.95, -7.0, -21.0))
    shot.sound("town/placeholder_bell_1.wav", 1.1, (-2.0, -1.9), 0.0)
    shot.steps_of([p[:3] for p in way[:2]], 0.2, hears, loud=-8.0)
    shot.sound("cloth", hears + 3.80, (x, y), 2.0)
    print("away: it is gone at %.1f s" % end)
    shot.give()
    return shot


def sinks():
    """The first light: whoever is still on the bridge kneels, lays the forehead down and runs through between two planks."""
    import farewell
    shot = Shot(7.4, mood="dawn")
    for kind, pace, start, rounds in (("grappler", 1.2, 0.0, 2), ("diver", 1.0, 0.0, 2), ("hatchling", 3.0, 1.0, 5)):
        (x, y, _z), _turn = farewell.DEAD[kind]
        one, clip = shot.one(kind), "run-loop" if kind == "hatchling" else "walk-loop"
        kneels = start + rounds * one.length(clip)
        one.play(start, (clip, kneels - start), ("sink", None))
        shapes(one, (kneels, "sink"))
        far = y + pace * (kneels - start)
        shot.way(one, [(0.0, x, far, 0.0), (start + 0.001, x, far, 0.0), (kneels, x, y, 0.0), (shot.seconds + 0.5, x, y, 0.0)], weight=0.006)
        shown(one.body, [(0.0, kneels + one.length("sink"))], shot.seconds)
        if kind != "hatchling":
            shot.sound("knock%d" % len(kind), kneels + 0.95, (x, y), -10.0)
        shot.sound("cloth", kneels + 1.40, (x, y), -4.0 if kind != "hatchling" else -9.0)
        print("sinks: %s kneels at %.2f s" % (kind, kneels))
    shot.eye((0.0, 0.12, 2.60, 0.0, -3.0), (2.0, 0.14, 3.05, 0.0, -9.0), (3.4, 0.15, 3.35, 0.0, -21.0), (5.6, 0.15, 3.60, 0.0, -25.0), (6.4, 0.15, 3.62, 0.0, -14.0), (shot.seconds, 0.15, 3.62, 0.0, -2.0))
    shot.give()
    return shot


film.SHOTS = {"fill": fill, "chalk": chalk, "bell": bell, "slab": slab, "broken": broken, "away": away, "sinks": sinks}
if __name__ == "__main__":
    film.main(sys.argv[sys.argv.index("--") + 1:])
