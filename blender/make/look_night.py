"""look_night.py: the nine look rounds once more, at night in the living scene and in finish C. Sonlm said of the flat coloured boards "All of
them still looks barebone": here each idea stands where it will stand, lit as it will be lit.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_night.py -- parts
              writes the ideas of look_pole, look_gate and look_town as work/<idea>.glb (those of look_trapdoor and look_swingbeam:
              look_trapdoor.py -- parts, look_swingbeam.py -- parts); then tools/dress.py gives them, and the drafts in out/,
              their surface:      ... -- names      lists all it needs
    ... -- plain:hook            the views of a group as plain shapes, in half a minute: work/night/plain_hook_a.png ...
    ... -- hook pole             draws work/night/hook_a.png ...; a trapdoor and a swing-beam have a second one, trapdoor_a_2.png: used up
    ... -- style                 the views of look_span, for the question whether the style of the whole bridge is right: style_ahead.png ...
    ... -- give:all:look         all that was built on real things in one scene to open by hand: scene/look.blend (tools/small.py first)
    ... -- board                 lays what is drawn side by side, with letters: pictures/night_hook.jpg ..., night_style.jpg
    ... -- board:hook,style      only these. All pictures of one board must have been drawn equally large (WIDE)

The letters a, b, c are the drafts of the look round, also where one of them is built in full already: equal chances. d is what was
built on a real thing afterwards (BRIEF.md, section 13):      ... -- lantern:d hook:d dead:d
"""
import math
import os
import pathlib
import random
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import ink
import kit
import look_dead
import look_gate
import look_pole
import look_span
import look_town
import look_trapdoor
import night
import numpy as np
from mathutils import Matrix, Vector

NEAR, FAR = look_trapdoor.NEAR, look_trapdoor.FAR
MIDDLE, WIDE = (NEAR + FAR) / 2.0, int(os.environ.get("WIDE", 1560))      # WIDE=2340 and shrunk: finer lines, twice the time
HOOK = kit.spec("hook_a")["game"]
ALONG = -1.35                                                   # the hook of the look round hangs behind a pole now: so much nearer


# ------------------------------------------------------------------------------------------------ the ideas as models
def bare(kind, seed, **about):
    """The scene a look script builds in, without its gray stage: only what the idea itself adds."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = object.__new__(kind)
    scene.where, scene.chance = bpy.context.scene.collection, random.Random(seed)
    for key, value in about.items():
        setattr(scene, key, value)
    return scene


def grain(item):
    """UVs in metres from the sides, as kit.unwrap() makes them, but along the piece's own longest way: these pieces lie at any angle."""
    mesh = item.data
    spots = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", spots)
    spots = spots.reshape(-1, 3)
    _sizes, ways = np.linalg.eigh(np.cov((spots - spots.mean(0)).T))
    own = [Vector(ways[:, k]) for k in (2, 1, 0)]                    # longest first
    own = [w * (1.0 if max(w, key=abs) > 0 else -1.0) for w in own]
    layer = mesh.uv_layers[0] if mesh.uv_layers else mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        facing = max(range(3), key=lambda i: abs(face.normal.dot(own[i])))
        u, v = [i for i in range(3) if i != facing]
        for loop in face.loop_indices:
            place = mesh.vertices[mesh.loops[loop].vertex_index].co
            layer.data[loop].uv = (place.dot(own[u]), place.dot(own[v]))


def write(name, scene, origin):
    """work/<name>.glb: one mesh, and beside it the lit panes of a town, window_01 to window_12 in the order they were made."""
    items, panes = [o for o in scene.where.objects if o.type == "MESH"], []
    for item in items:
        item.data.transform(Matrix.Translation(-Vector(origin)))
        grain(item)
        if item.data.materials[0].name.split(".")[0] == "window_lit":
            panes.append(item)
    whole = kit.join([i for i in items if i not in panes], name)
    for k, pane in enumerate(panes):
        pane.name = pane.data.name = "window_%02d" % (k + 1)
    bpy.ops.object.select_all(action="DESELECT")
    for item in [whole, *panes]:
        item.select_set(True)
    kit.WORK.mkdir(parents=True, exist_ok=True)
    out = kit.WORK / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT")
    low, high = kit._bounds([whole])
    print("part: %s, %d triangles, %s to %s, %d panes" % (name, sum(len(p.vertices) - 2 for p in whole.data.polygons), [round(v, 2) for v in low], [round(v, 2) for v in high], len(panes)))


def parts():
    for letter in "abc":
        scene = bare(look_pole.Scene, 11)
        look_pole.IDEAS["pole_" + letter](scene)
        write("pole_" + letter, scene, (2.375, MIDDLE, -0.08))
        town = dict(windows=[], lit=12, count=0)
        scene = bare(look_gate.Scene, 8, **town)
        look_gate.IDEAS["gate_" + letter](scene)
        write("gate_" + letter, scene, (0.0, -3.7, 0.0))
        scene = bare(look_town.Town, 4, **town)
        look_town.IDEAS["town_" + letter](scene)
        write("town_" + letter, scene, (0.0, -24.0, 0.0))


# --------------------------------------------------------------------------------------------------- the ideas at night
OTHER, real = {}, ink.bring                                     # {a model of the living scene: what stands in its place}


def bring(name, pale=False, file=None):
    """Like ink.bring(), but with what stands in its place; and a model without its surface yet comes as it is."""
    if name in OTHER:                                           # an idea of a round, as it is
        name, how = OTHER[name], night.as_it_is
    else:
        how = real
    if file is None and not night.made(name):
        file = next(f for f in (kit.OUT / (name + ".glb"), kit.WORK / (name + ".glb")) if f.exists())
        print("night: %s has no surface yet: tools/dress.py -- %s" % (name, name))
    return how(name, pale, file)


ink.bring = bring


def idea(name):
    OTHER[name] = name
    return name


def lying(name, spot, turn):
    """A tool on the planks, as one has laid it down."""
    idea(name)
    new = night.stand(bpy.context.scene.collection, name, Matrix.Translation(spot) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(-90.0), 4, "X"))
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in new for v in o.data.vertices)
    for item in new:
        item.matrix_world = Matrix.Translation((0.0, 0.0, 0.004 - low)) @ item.matrix_world


def on_the_rail(name):
    x, y, z, turn = HOOK["places"][0]
    home = bpy.context.scene.collection
    night.stand(home, idea(name), Matrix.Translation((x, y + ALONG, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def on_section(name):
    night.stand(bpy.context.scene.collection, idea(name), Matrix.Translation((0.0, NEAR, 0.0)))


MOMENT = {"grappler_d": ("walk-loop", 0.62), "diver_d": ("walk-loop", 0.2), "hatchling_d": ("run-loop", 0.21)}      # which moment of which move they are seen in


def one(name, x, y, turn):
    """One of the dead on the deck: in the middle of a move, if it has learned to move."""
    clip, second = MOMENT.get(name, ("", 0.0))
    if name in MOMENT and clip in night.clips(name):
        figure = night.Figure(bpy.context.scene.collection, idea(name), turn)
        figure.hold(clip, second)
        figure.root.location = (x, y, 0.0)
    else:
        night.stand(bpy.context.scene.collection, idea(name), Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(turn), 4, "Z"), pale=True)


def family(letter):
    for kind, (x, y, turn) in look_dead.FAMILY.items():
        one("%s_%s" % (kind, letter), look_dead.FEET[0] + x, look_dead.FEET[1] + y, turn)


def together(letter, k):
    """What is new, all in one picture."""
    lying("hammer_" + letter, (-0.42, 14.35, 0.0), 52.0)


def everything(letter, k):
    """All that was built on real things, in one place: the three dead round the lantern's light, the hammer on the planks, the hook on the rail."""
    family(letter)
    lying("hammer_" + letter, (-0.42, 14.35, 0.0), 52.0)
    on_the_rail("hook_" + letter)


GROUPS = {  # what is put there; instead of what; more for night.World(); and the pictures: feet (x, y), what is looked at, the share of the screen that is shown
    "lantern": {"instead": lambda l: {"lantern_a": "lantern_" + l}, "hand": True, "views": [((0.25, 13.3), (-0.15, 17.5, 0.35), (0.42, 0.42, 1.0, 1.0))]},
    "new": {"instead": lambda l: {"lantern_a": "lantern_" + l}, "put": together, "hand": True, "letters": "d", "views": [((0.25, 13.3), (-0.10, 16.4, 0.10), None)]},
    "all": {"instead": lambda l: {}, "put": everything, "world": {"hung": (2,)}, "hand": True, "letters": "d", "views": [((0.25, 13.3), (-0.02, 16.6, 0.42), None)]},
    "ahead": {"instead": lambda l: {}, "put": lambda l, k: one("grappler_" + l, 0.0, 16.3, -52.0), "hand": True, "letters": "d", "views": [(*night.VIEWS["ahead"][:2], None)]},
    "yard": {"instead": lambda l: {}, "letters": "d", "views": [(*night.VIEWS["yard"][:2], None)]},
    "home": {"instead": lambda l: {}, "hand": True, "letters": "d", "views": [((0.5, 7.0), (0.0, -3.0, 1.4), None)]},      # the way home, the lantern in the hand
    "home6": {"put": lambda l, k: __import__("home_night").at_night(k), "letters": "d", "hand": (0, 1, 2, 5),      # the way home: from sections 5, 3 and 1; the gate; the town from the landing; three windows lost
              "views": [((0.5, 7.5), (0.0, -3.0, 1.4), None), ((0.5, 17.5), (0.0, -3.0, 1.4), None), ((0.5, 27.5), (0.0, -3.0, 1.4), None),
                        ((0.4, 4.6), (0.0, -3.7, 2.05), (0.235, 0.17, 0.785, 0.72)), ((0.3, -2.4), (0.0, -24.0, 5.6), (0.2, 0.2, 0.8, 0.8)), ((0.5, 7.5), (0.0, -3.0, 1.4), None)]},
    "hammer": {"put": lambda l, k: lying("hammer_" + l, (-0.04, 13.22, 0.0), 62.0), "views": [((0.15, 12.35), (0.03, 13.42, 0.0), (0.39, 0.435, 0.56, 0.605))]},
    "hook": {"put": lambda l, k: on_the_rail("hook_" + l), "views": [((HOOK["eye"][0], HOOK["eye"][1] + ALONG), (HOOK["at"][0], HOOK["at"][1] + ALONG, HOOK["at"][2]), (0.39, 0.38, 0.63, 0.62))]},
    "trapdoor": {"put": lambda l, k: on_section("trap_%s_%s" % (("ready", "spent")[k], l)), "world": {"gone": {look_trapdoor.SECTION: list(range(1, 9))}},
                 "views": [((0.15, NEAR - 1.05), (0.0, NEAR + 1.5, -0.10), None)] * 2},      # pin, hook and levers at the town's edge are all in it
    "swingbeam": {"put": lambda l, k: on_section("sweep_%s_%s" % (("ready", "spent")[k], l)),
                  "views": [((-0.55, NEAR - 1.30), (-0.95, NEAR + 1.7, 0.72), None), ((0.45, NEAR - 1.20), (0.45, NEAR + 1.9, 0.66), None)]},      # before: the block. After: where the timber rests
    "pole": {"instead": lambda l: {} if l == "d" else {n: "pole_" + l for n in ("lantern_pole_a", "lantern_pole_b", "lantern_pole_c")}, "world": {"hung": (look_trapdoor.SECTION,)},
             "views": [((-0.5, NEAR - 0.7), (0.55, MIDDLE, 1.55), (0.22, 0.17, 0.86, 0.81))]},
    "gate": {"instead": lambda l: {} if l == "d" else {"gate": "gate_" + l, "town": "town_c"}, "poles": (1, 2, 3, 4), "views": [((0.4, 4.6), (0.0, -3.7, 2.05), (0.235, 0.17, 0.785, 0.72))]},
    "town": {"instead": lambda l: {"gate": "gate_c", "town": "town_" + l}, "poles": (1, 2, 3, 4), "views": [((0.0, 8.0), (0.0, -12.0, 2.6), (0.2, 0.1, 0.8, 0.7))]},
    "dead": {"put": lambda l, k: family(l), "views": [(look_dead.FEET, (0.05, 16.2, 0.72), (0.167, 0.155, 0.857, 0.845))]},
    "flask": {"put": lambda l, k: __import__("look_flask").at_night(idea(kit.named("oil_flask", l)), k), "hand": (2,),
              "views": [((-1.30, -1.15), (-2.58, -1.68, 0.90), (0.27, 0.14, 0.79, 0.90))] * 2 + [((-2.034, -1.665), (-3.034, -1.665, 0.761), None)]},      # full, and used up; and as the warden sees it while he fills the lantern
    "ally": {"put": lambda l, k: __import__("look_ally").at_night(idea(kit.named("ally", l)), k),
             "views": [*[((0.95, 1.25), (1.8, -2.15, 1.0), (0.27, 0.24, 0.77, 0.74))] * 2, ((0.4, -0.4), (1.8, -2.15, 1.0), (0.10, 0.06, 0.90, 0.86)),
                       *[((0.0, 10.0), (1.8, -2.15, 1.0), (0.39, 0.33, 0.65, 0.59))] * 2, ((0.4, -0.4), (1.8, -2.15, 1.0), (0.10, 0.06, 0.90, 0.86))]},      # from the bridge, 3.5 m away: at rest, while it calls; from the landing while it draws a stroke; from section 4: at rest, while it calls; from the landing, at rest
    "ally6": {"put": lambda l, k: __import__("ally_night").at_night(l, k), "letters": "d", "views": __import__("ally_night").VIEWS},      # from the landing, 3 m: at rest, calling, chalking; the face at 1.5 m; from the bridge, 10 m: at rest, calling (letter b: the old ally)
    "arms": {"put": lambda l, k: __import__("look_arms").at_night(kit.named("arms", l), k), "views": [((0.25, 13.3), (-0.02, 16.6, 0.42), None)] * 2},      # both arms as they are seen all night; the left forearm held up to be read
    "arms_work": {"put": lambda l, k: __import__("arms_night").at_night(k), "letters": "d", "views": __import__("arms_night").views()},      # the hands at work: all night; a hammer stroke; a haul; laying a plank; taking a rope from the rail
    "ribs": {"put": lambda l, k: __import__("ribs").at_night(4), "world": {"gone": {4: [1, 2, 3, 5, 6, 7, 8]}}, "hand": True, "letters": "d",      # one plank is left: from the edge, and by who stands on the ribs and looks down
             "views": [((0.25, 9.55), (0.0, 12.9, -0.25), None), ((0.35, 11.05), (0.15, 12.35, -0.35), None)]},
    "ribs_some": {"put": lambda l, k: __import__("ribs").at_night(4), "world": {"gone": {4: [3, 7, 5]}}, "hand": True, "letters": "d", "views": [((0.25, 9.55), (0.0, 12.4, -0.25), None)]},      # three planks gone
    "stub": {"put": lambda l, k: __import__("beam_stub").at_night(3), "world": {"fallen": [3]}, "hand": True, "letters": "d",      # the gap afterwards: both ends of it, then either end from nearer
             "views": [((0.15, 13.75), (0.0, 16.6, -0.25), None), ((1.05, 13.95), (2.35, 15.45, 0.0), None), ((-1.05, 13.95), (-2.35, 15.45, -0.1), None)]},
    "break": {"put": lambda l, k: __import__("section_break").at_night(*__import__("section_break").MOMENTS[k]), "world": {"fallen": [3]}, "hand": True, "letters": "d",      # section 3 gives way: the groan at its deepest, three moments of the fall
              "views": [((0.0, 12.0), (0.0, 17.5, -0.4), None)] * 4 + [((0.25, 13.9), (0.35, 16.6, -0.7), None)]},      # and once from the edge
    "break_lit": {"put": lambda l, k: __import__("section_break").at_night(*__import__("section_break").MOMENTS[k], lit=True), "world": {"hung": (3,)}, "hand": True, "letters": "d",
                  "views": [((0.0, 12.0), (0.0, 17.5, -0.4), None)] * 4},      # the same with a burning lantern on the section's pole: it takes the light down with it
    "wedge": {"put": lambda l, k: __import__("look_wedge").at_night(idea(kit.named("nest_crack", l)), idea(kit.named("wedge", l)), k), "hand": True,
              "views": [(*night.VIEWS["nest"][:2], None)] * 2},      # the wedge set, and driven home
    "nests": {"put": lambda l, k: __import__("nests").at_night(k), "letters": "c", "hand": True, "views": [((0.55, 27.6), (-0.10, 30.0, 0.66), None), ((-0.05, 0.95), (-0.85, -2.1, 0.05), None),
                                                                                                               ((-0.55, -1.02), (-0.93, -2.1, 0.0), None), ((0.35, 0.55), (-0.93, -2.2, 0.15), None)]},
    "floor": {"put": lambda l, k: __import__("floor_night").at_night(k), "letters": "d", "hand": True, "views": __import__("floor_night").VIEWS},      # the landing from the bridge's end; its crack open, wedge set, wedge driven; the same at the far pier; the wedge near; the yard
    "floor_blow": {"put": lambda l, k: __import__("floor_night").blow(k), "letters": "d", "views": __import__("floor_night").BLOW},      # the hands drive the wedge, first blow and last: in the floor, in the wall
    "bell": {"put": lambda l, k: __import__("look_bell").at_night(idea(kit.named("bell", l)), k), "hand": True,      # as one sees it on the way home; and as the one who pulls it: his place is another before each
             "views": [((0.6, 1.2), (-2.9, -2.75, 1.72), (0.25, 0.25, 0.75, 0.75)), type("Ringer", (), {"__iter__": lambda _view: iter(__import__("look_bell").ringer())})()]},
    "name": {"instead": lambda l: {"name_timber": "name_timber_1"}, "world": {"gone": {3: [1, 3, 5, 7]}}, "hand": True, "letters": "d",
             "views": [((0.35, 18.4), (0.0, 19.69, -0.2), None), ((0.35, 18.4), (0.0, 19.69, -0.2), (0.30, 0.30, 0.70, 0.70))]},      # the carved name under plank 1 of section 3 by the carried lantern; and nearer
    "ink": {"put": lambda l, k: __import__("arm_ink").at_night(k), "letters": "d",
            "views": [((0.25, 13.3), (-0.02, 16.6, 0.42), None), *[((0.25, 13.3), (-0.02, 16.6, 0.42), (0.06, 0.34, 0.50, 0.78))] * 8]},      # the raised forearm with its ink; nearer; with 48 and 12; with every lantern dark; three moments while the name comes; dark again, with more light of the arms' own; a long name
    "practice_pin": {"put": lambda l, k: night.stand(bpy.context.scene.collection, idea("practice_pin"), Matrix.Translation((-2.75, -0.8, 0.0)) @ Matrix.Rotation(math.radians(97.0), 4, "Z")), "letters": "d",
                     "views": [((-1.3, -0.3), (-2.75, -0.8, 0.1), None), ((-1.3, -0.3), (-2.75, -0.8, 0.1), (0.28, 0.28, 0.72, 0.72))]},      # on the landing, in the light of the gate; and nearer
    "falls": {"put": lambda l, k: __import__("arms_falls").at_night(l, k), "letters": "ckexw", "world": {"fallen": (3,), "gone": {2: [*range(1, 9)]}},
              "views": [type("Fallen", (), {"__iter__": lambda _view: iter(__import__("arms_falls").view())})()] * 4},      # four moments each: c climbs back, k knocked down, e along a beam, x under the rope, w the wedge in the floor
    "falls_empty": {"put": lambda l, k: __import__("arms_falls").at_night(l, k), "letters": "h", "world": {"hung": (4,)},
                    "views": [type("Fallen", (), {"__iter__": lambda _view: iter(__import__("arms_falls").view())})()] * 2},      # the lantern hangs on its pole, the right hand is empty
    "crowd": {"put": lambda l, k: __import__("crowd").at_night(k, idea), "letters": "d", "hand": True,      # the variants of the dead: three Grapplers; hatchlings out of the nest; two Divers; twelve from the landing, and nearer
              "views": [((0.1, 3.2), (0.05, 10.0, 0.95), None), ((1.6, 26.6), (-0.25, 29.0, 0.50), None), ((0.1, 3.2), (0.10, 9.0, 1.05), None), ((0.0, -0.6), (0.05, 10.0, 0.95), None), ((0.0, -0.6), (0.05, 10.0, 0.95), (0.30, 0.27, 0.70, 0.67))]},
    "fx": {"put": lambda l, k: __import__("fx_night").at_night(k), "hand": (0, 1, 2, 3), "letters": "d",
           "views": [*[((0.2, 11.5), (0.0, 7.4, 3.1), None)] * 2, (*night.VIEWS["nest"][:2], None), ((0.85, 26.9), (-0.05, 30.0, 0.62), None), ((0.2, 13.5), (0.0, 17.7, 3.1), None)]},      # the fog that turns over section 5, and half a second later; dust falls at the far pier; the nest there bursts; the fog in the dark, for "Cues everywhere"
    "farewell": {"put": lambda l, k: __import__("farewell").at_night(k, idea), "letters": "d", "hand": True,
                 "views": [*[((0.0, 2.5), (0.4, 6.5, 0.85), (0.24, 0.20, 0.76, 0.72))] * 5, *[((0.0, 2.5), (0.15, 6.5, 0.45), (0.20, 0.20, 0.80, 0.80))] * 2, *[((0.0, 2.5), (0.15, 6.5, 0.80), (0.20, 0.17, 0.80, 0.77))] * 3]},      # who passes in peace: five moments; all three sink: two; how the others stand while the bell calls the name: three
    "farewell_dawn": {"put": lambda l, k: __import__("farewell").at_dawn(k, idea), "letters": "d", "world": {"mood": "dawn"}, "views": [((0.15, 3.4), (0.15, 6.4, 0.10), (0.14, 0.14, 0.86, 0.86), 3.2)] * 3},      # the first light: they sink, from above
    "farewell_near": {"put": lambda l, k: __import__("farewell").at_near(k, idea), "letters": "d", "hand": True, "views": [((0.05, 3.6), (0.3, 6.5, 0.80), (0.24, 0.16, 0.80, 0.72)), ((0.05, 3.6), (0.3, 6.5, 0.62), (0.24, 0.20, 0.80, 0.76)), ((0.05, 3.6), (0.3, 6.5, 0.35), (0.24, 0.20, 0.80, 0.76))]},      # who passes, at three metres
    "diver6": {"put": lambda l, k: __import__("diver_night").at_night(k, idea, l), "letters": "d", "hand": True, "views": __import__("diver_night").VIEWS},      # the Diver of round 6: three moments of its dive, landing, standing, walking, two of them; letter b: as it was before
    "farewell_burst": {"put": lambda l, k: __import__("farewell").at_nest(k, idea), "letters": "d", "hand": True, "views": [((0.35, 0.55), (-0.93, -2.2, 0.15), (0.20, 0.20, 0.80, 0.80))] * 3},      # a hatchling out of the floor
}


def tile(name):
    """A drawn picture half as wide, linear. Its two outermost rows are cut away: the outlines are not right there."""
    image = bpy.data.images.load(str(night.NIGHT / (name + ".png")))
    wide, tall = image.size
    seen = np.array(image.pixels[:], dtype=np.float32).reshape(tall, wide, 4)[::-1, :, :3]
    bpy.data.images.remove(image)
    return np.pad(kit._smaller(kit.linear(seen[2:-2, 4:-4]), 2), ((3, 3), (3, 3), (0, 0)))


def board(only=()):
    """What Sonlm picks from: one picture for each group, A, B and C side by side, and the style's views in two columns."""
    sheets = {}
    for group, about in GROUPS.items():
        if only and group not in only:
            continue
        rows = [["%s_%s%s" % (group, l, "_%d" % (k + 1) if k else "") for l in "abc"] for k in range(len(about["views"]))]
        if all((night.NIGHT / (n + ".png")).exists() for row in rows for n in row):
            sheets[group] = [[tile(n) for n in row] for row in rows]
            for index, one in enumerate(sheets[group][0]):
                kit._letter(one, index)
    views = [n for n in ("style_" + v for v in [*look_span.VIEWS, "heads"]) if (night.NIGHT / (n + ".png")).exists()]
    if len(views) > 1 and (not only or "style" in only):
        sheets["style"] = [[tile(n) for n in views[k:k + 2]] for k in range(0, len(views) // 2 * 2, 2)]
    for group, rows in sheets.items():
        sheet = kit.display(np.concatenate([np.concatenate(row, axis=1) for row in rows]))
        tall, wide = sheet.shape[:2]
        made = bpy.data.images.new("board", wide, tall, alpha=False, float_buffer=False)
        made.colorspace_settings.name = "Non-Color"
        made.pixels.foreach_set(np.dstack([sheet, np.ones((tall, wide))]).astype(np.float32)[::-1].ravel())
        made.filepath_raw, made.file_format = str(kit.PICTURES / ("night_%s.jpg" % group)), "JPEG"
        made.save(quality=88)
        print("pictures: %s" % (kit.PICTURES / ("night_%s.jpg" % group)))


def names():
    small = ["%s_%s" % (n, l) for n in ("lantern", "hammer", "hook", "grappler", "diver", "hatchling") for l in "abc"]
    big = ["%s_%s" % (n, l) for n in ("trap_ready", "trap_spent", "sweep_ready", "sweep_spent", "pole", "gate", "town") for l in "abc"]
    return small + big


def aim(world, feet, at, crop=None, high=kit.EYE_UP):
    """The warden's eye, and of what it sees only `crop`: a camera that is shifted and sees less, not a picture that is cut."""
    camera, eye = world.eye.data, Vector((*feet, high))
    world.eye.location, world.eye.rotation_euler = eye, (Vector(at) - eye).to_track_quat("-Z", "Y").to_euler()
    a, b, c, d = crop or (0.0, 0.0, 1.0, 1.0)
    camera.angle = 2.0 * math.atan(math.tan(math.radians(37.5)) * (d - b))
    camera.shift_x, camera.shift_y = ((a + c) / 2 - 0.5) * 16.0 / 9.0 / (d - b), (0.5 - (b + d) / 2) / (d - b)
    world.night.lamps["lantern"].location = (*feet, high - kit.EYE_UP + 1.15)
    return 1080.0 * (d - b) / (WIDE * 9 / 16)                    # how many of the game's pixels one of these is


def shoot(world, finer, name, plain=False):
    """Draws what the eye sees into work/night/<name>.png: in finish C, or as plain shapes in a second."""
    scene, began = world.scene, time.time()
    world.night.mist["finer"] = finer
    scene.frame_set(37)
    ink.ready(scene, (WIDE, WIDE * 9 // 16 // 2 * 2))
    if plain:
        for item in scene.objects:
            if item.type == "MESH" and item.name.startswith(("wisp", "smoke", "glow", "sky", "ridge")):
                item.hide_render = True
        look, r = scene.display.shading, scene.render
        r.engine, r.use_compositing, r.resolution_percentage = "BLENDER_WORKBENCH", False, 40
        look.light, look.color_type, look.show_cavity, look.cavity_type, look.show_object_outline = "STUDIO", "RANDOM", True, "BOTH", True
        name = "plain_" + name
    night.NIGHT.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(night.NIGHT / (name + ".png"))
    bpy.ops.render.render(write_still=True)
    held = next((line.split()[1] for line in open("/proc/self/status") if line.startswith("VmRSS")), "0") if pathlib.Path("/proc/self/status").exists() else "0"
    print("night: %s, %.0f s, %.1f GB" % (name, time.time() - began, int(held) / 1e6), flush=True)


def style(words, plain=False):
    """The finished bridge from the places of look_span, and the head of a post from near."""
    OTHER.clear()
    views = {**{n: (feet, at, gone, fallen, kit.EYE_UP if high is None else high, None) for n, (feet, at, gone, fallen, high) in look_span.VIEWS.items()},
             "heads": ((1.5, 14.3), (2.5, 15.0, 0.96), {}, [], kit.EYE_UP, (0.35, 0.35, 0.65, 0.65))}
    for name in words or views:
        feet, at, gone, fallen, high, crop = views[name]
        world = night.World(gone=gone, fallen=fallen)
        shoot(world, aim(world, feet, at, crop, high), "style_" + name, plain)


def draw(group, letters=None, plain=False, give=None, only=""):
    """Draws a group's pictures; `only`: "13" draws the first and the third of each letter. `give`: writes scene/<give>.blend of the first one instead, to be opened by hand."""
    about, smoke = GROUPS[group], night.SMOKE
    letters = letters or about.get("letters", "abc")
    night.SMOKE = smoke if give else []                         # it belongs to the chimneys of the finished town
    kept = dict(night.POLES)
    if night.made("arms"):                                      # picked and finished: they hold the lantern and the hammer in every picture
        import hands
        hands.instead("arms")
    for letter in letters:
        for k, view in enumerate(about["views"]):
            if only and str(k + 1) not in only:
                continue
            OTHER.clear()
            OTHER.update(about["instead"](letter) if "instead" in about else {})
            night.POLES = {section: name for section, name in kept.items() if section in about.get("poles", kept)}   # none before the gate
            world = night.World(**about.get("world", {}))
            if "put" in about:
                about["put"](letter, k)
            finer = aim(world, *view)
            if about.get("hand") is True or k in (about.get("hand") or ()):
                night.carry(world)
                world.held.mist["finer"] = finer
            if give:
                import film
                import types
                night.alive(world)
                film.give(types.SimpleNamespace(world=world), give)
                return
            shoot(world, finer, "%s_%s%s" % (group, letter, "_%d" % (k + 1) if k else ""), plain)
    night.POLES, night.SMOKE = kept, smoke


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        what, *rest = word.split(":")
        if what == "parts":
            parts()
        elif what == "board":                                        # board   or   board:trapdoor,style
            board(rest[0].split(",") if rest else ())
        elif what == "names":
            print("names: " + " ".join(names()))
        elif what == "style":                                        # style   or   style:far,name
            style(rest[0].split(",") if rest else ())
        elif what == "give":                                         # give:all:look   scene/look.blend; tools/small.py first
            draw(rest[0], give=rest[1])
        elif what == "plain" and rest[0] == "style":
            style(rest[1].split(",") if len(rest) > 1 else (), plain=True)
        elif what == "plain":
            draw(rest[0], rest[1] if len(rest) > 1 else None, plain=True, only=rest[2] if len(rest) > 2 else "")
        else:
            draw(what, rest[0] if rest else None, only=rest[1] if len(rest) > 1 else "")
