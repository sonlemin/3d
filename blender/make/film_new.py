"""film_new.py: short shots of what was built last, each as the warden sees it. The words are those of make/film.py (plain, at, sheet, frames, sound):

    ARMS=arms blender --background --factory-startup --python-exit-code 1 --python <folder>/make/film_new.py -- plain:bell:0.5,1.6,2.0
    ... -- frames:bell:1:120                     draws the pictures; then  tools/cut_film.py new fill chalk bell slab ...

fill    the lantern is held under the flask: the tap turns, oil runs, its level falls
chalk   the ally draws the fourth stroke on the slate
bell    the rope is pulled, and the bell swings and strikes
slab    the nest under the town's landing: a slab breaks from below, stands up and sobs; then it bursts, and what climbs out runs home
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
    shot.sound("creak1", begin + 0.60, (2.8, -1.4), -16.0)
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
            who.play(free, ("run-loop", shot.seconds + 0.8 - free))
            foot = y - 1.0                                          # burst_up ends a metre nearer to the town
            gone = free + (foot - TOWN) / 3.0
            way = [(0.0, x + side, foot, 0.0), (free, x + side, foot, 0.0), (free + 0.9, x + to, foot - 2.7, math.degrees(math.atan2(to - side, 2.7))), (gone, 0.0, TOWN, 0.0)]
            shot.way(who, way, weight=0.004)
            shown(who.body, [(start, shot.seconds + 1.0)], shot.seconds)
            shot.steps_of(way, free, shot.seconds, beat=0.2, loud=-10.0)
    shot.give()
    return shot


film.SHOTS = {"fill": fill, "chalk": chalk, "bell": bell, "slab": slab}
if __name__ == "__main__":
    film.main(sys.argv[sys.argv.index("--") + 1:])
