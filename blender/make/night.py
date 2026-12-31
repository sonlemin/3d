"""The night, alive: the whole bridge with everything round it, in finish C, drawn by Blender itself while it moves.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/night.py -- still:ahead still:home
    ... -- still:ahead:sea        the same in another mood (MOODS)
    ... -- save                   writes work/night.blend: open it and press Space

Everything comes from work/scanned/ (tools/dress.py and tools/sheet.py make it); what is not there is left out and named.
Where a look is not picked yet, idea A or the pack's recommendation stands in.
"""
import json
import math
import pathlib
import random
import struct
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import ink
import kit
import look_span
from mathutils import Matrix, Vector

FPS = 24
NIGHT = kit.WORK / "night"
PLANKS = {"a": ["plank_a", "plank_d"], "b": ["plank_b", "plank_e"], "c": ["plank_c", "plank_f"]}   # six real boards
AROUND = {"landing_things": (0, -2, 0), "gate": (0, -3.7, 0), "town": (0, -24, 0), "town_yard": (0, 0, 0), "yard_things": (0, 0, 0), "cliff_town": (0, 0, 0), "cliff_far": None, "far_crest": (0, 30, 0), "old_bridge": None, "ridge": None}
CARRIED = {"at": (0.0, 13.0, 1.15), "reach": 4.1620307, "energy": 1.6, "decay": 0.5, "halo": 0.0}
GATE = {"at": (0.0, -3.1, 2.9), "reach": 8.603488, "energy": 4.0, "decay": 1.0, "halo": 0.24}      # its flame is shaded toward the bridge: its glow in the mist must not wash out the windows
HUNG = {"reach": 5.2, "energy": 1.6, "decay": 0.5, "halo": 0.5}      # a lantern on its pole
HOOK = Vector((0.0, 2.5, 2.30))                                      # where it hangs, from the near end of its section
POLES = {1: "lantern_pole_a", 2: "lantern_pole_c", 3: "lantern_pole_b", 4: "lantern_pole_a", 5: "lantern_pole_c", 6: "lantern_pole_b"}      # no two neighbours alike
SMOKE = [(3.27, -2.58, 6.62, 0.36), (-7.42, -6.15, 15.10, 0.68), (9.96, -5.86, 15.21, 0.46)]  # the chimneys of the lit houses, in the town: x, y, where it comes out under the slab, half its width
PANE = 1.2                                                         # how strongly a lit window shines on its own house
MOODS = {  # what the gorge and the air are like
    "black": {},
    "sea": {"sea": 1.0, "low": 0.16, "top": -5.0, "soft": 2.6, "thin": 0.010, "red": 0.030, "green": 0.033, "blue": 0.040},
    "dawn": {"dawn": 0.30, "sky": 1.25, "floor": 2.6, "thin": 0.011, "sea": 0.5, "low": 0.09},
}
VIEWS = {  # feet (x, y), what is looked at (x, y, z), eye height, and how much one sees up and down, if it is not the game's 75 degrees
    "edge": ((-0.35, 14.0), (2.3, 15.6, 0.55), 1.6),
    "town": ((0.2, -5.0), (0.0, -24.0, 4.6), 1.6, 34.0),
    "ahead": ((0.25, 13.3), (-0.15, 17.5, 0.35), 1.6),
    "far": ((0.0, 15.0), (0.0, 30.0, 1.2), 1.6),
    "nest": ((0.75, 28.1), (-0.05, 30.0, 1.12), 1.6),
    "under": ((3.6, 5.2), (0.6, 0.0, -0.75), 0.2),
    "home": ((0.5, 7.0), (0.0, -3.0, 1.4), 1.6),
    "gate": ((0.3, -0.6), (0.0, -24.0, 4.6), 1.6),
    "yard": ((0.0, -2.2), (0.0, -20.0, 2.0), 1.6),
    "right": ((0.6, 15.0), (12.0, 27.0, 1.2), 1.6),
    "left": ((-0.4, 15.0), (-13.0, 23.0, 0.6), 1.6),
    "rail": ((1.75, 10.9), (2.75, 13.1, 0.62), 1.6),
    "down": ((2.15, 16.6), (4.6, 20.2, -3.2), 1.6),
    "start": ((0.3, -1.6), (0.0, 30.0, 1.2), 1.6),
    "watch": ((0.0, 2.0), (0.0, 30.0, 1.35), 1.6),
    "over": ((-34.0, -6.0), (6.0, 16.0, -2.0), 13.0),
}


class Finished(look_span.Bridge):
    """The bridge of make/look_span.py, put together from the dressed models."""

    def __init__(self, scene, gone=None, fallen=()):
        self.chance, self.home, self.boxed = random.Random(11), scene.collection, {}     # boxed: {the gray box it stands for: its objects}
        self.parts = {}                                    # {model: [its objects, one list for each place it stands in]}
        stage = type("Stage", (), {"scene": scene})()
        super().__init__(stage, gone or {}, list(fallen))
        for section, name in POLES.items():
            if section not in fallen and made(name):
                self.boxed["S%d_Pole" % section] = stand(self.home, name, Matrix.Translation((2.375, look_span.base(section) + 2.5, -0.08)))
        for box in self.boxes:
            bpy.data.objects.remove(box)

    def place(self, names, where, boxes, roll=0):
        name = names[0]
        if name.startswith("plank_"):
            name = self.chance.choice([n for n in PLANKS[name[-1]] if made(n)] or ["plank_a"])
        if not made(name):
            missing.add(name)
            return
        x, y, z, turn = where
        at = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
        new = stand(self.home, name, at)
        self.parts.setdefault(name, []).append(new)
        self.boxed[boxes[0] if boxes else name] = new


kept, missing = {}, set()
# what is built on a real thing (BRIEF.md, section 13) stands in for the older draft of it, wherever it is there with its surface
REAL = {"warden_hand": "real_hand", "lantern_a": "lantern", "hook_b": "hook",
        "gate": "gate_d", "town_yard": "town_yard_d", "cliff_town": "cliff_town_d", "cliff_far": "cliff_far_d", "grappler": "grappler_d", "diver": "diver_d", "hatchling": "hatchling_d"}
MOVING = {"grappler", "diver", "hatchling"}                      # these stand in only when they have learned to move
as_it_is = ink.bring


def made(name):
    return (ink.DRESSED / (name + ".glb")).exists()


def clips(name):
    """The names of the moves in a dressed model."""
    file = ink.DRESSED / (name + ".glb")
    if not file.exists():
        return []
    with open(file, "rb") as data:
        head = struct.unpack("<5I", data.read(20))
        return [a["name"] for a in json.loads(data.read(head[3])).get("animations", [])]


def bring(name, pale=False, file=None):
    if file is None and name in REAL and made(REAL[name]) and (name not in MOVING or clips(REAL[name])):
        name = REAL[name]
    return as_it_is(name, pale, file)


ink.bring = bring


def stand(home, name, at, pale=False):
    """Puts a model there. The second and all later ones share the first one's mesh."""
    if name not in kept:
        items = [o for o in ink.bring(name, pale) if o.type == "MESH"]
        bpy.context.view_layer.update()
        kept[name] = [(o.data, o.matrix_world.copy(), o.name.split(".")[0]) for o in items]
        for item in list(items):
            bpy.data.objects.remove(item)
    new = []
    for data, own, word in kept[name]:
        item = bpy.data.objects.new(word, data)
        item.matrix_world = at @ own
        home.objects.link(item)
        new.append(item)
    return new


def folder(scene, name):
    new = bpy.data.collections.new(name)
    scene.collection.children.link(new)
    return new


class World:
    """Everything that stands still, the lamps, the sky and the mist."""

    def __init__(self, mood="black", gone=None, fallen=(), bodies=0, hung=(), weather=None, without=()):
        """`weather`: a sky of make/weather.py: {"mist", "far", "water", "heaven", "lamps"}. `without`: what is left out of AROUND, to try something fast."""
        weather = weather or {}
        self.wisps = weather.get("wisps", True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kept.clear()
        self.scene = scene = bpy.context.scene
        scene.render.fps, scene.frame_start, scene.frame_end = FPS, 1, 240
        lamps = {"lantern": CARRIED, "gate": {**GATE, "shadows": True}}
        for section in hung:                                     # a lit lantern hangs over the middle of these sections
            lamps["hung%d" % section] = {**HUNG, "at": tuple(HOOK + Vector((0.0, look_span.base(section), -0.22)))}
        for name, about in weather.get("lamps", {}).items():
            lamps[name] = {**lamps[name], **about}
        self.night = ink.Night(scene, lamps, weather.get("mist", MOODS[mood]), bodies, weather.get("far"), bool(weather.get("water")))
        self.bridge = Finished(scene, gone, fallen)
        self.around, self.panes, home = {}, {}, folder(scene, "around")
        for name, at in AROUND.items():
            if name in without:
                continue
            if not made(name):
                missing.add(name)
                continue
            if at is None:
                x, y, z, turn = kit.spec(name)["game"]["places"][0]
            else:
                x, y, z, turn = (*at, 0)
            self.around[name] = stand(home, name, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
        if "heaven" in weather:
            import heaven
            self.dome = heaven.sky(scene, weather["heaven"])
        else:
            self.dome = ink.sky(scene)
        self.air(folder(scene, "mist"))
        camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        scene.collection.objects.link(camera)
        scene.camera = self.eye = camera
        camera.data.sensor_fit, camera.data.angle, camera.data.clip_start, camera.data.clip_end = "VERTICAL", kit.VIEW_ANGLE, 0.03, 1500.0
        self.hung = {section: self.hang(section) for section in hung}
        if "fog" in weather:
            import fog
            fog.fill(scene, self.night, weather["fog"])
        ink.outlines(scene, fog="fog" in weather)
        if missing:
            print("night: not made yet: %s" % ", ".join(sorted(missing)))

    def loop(self, section):
        """Where a lantern hangs on this section's pole: in its rope loop (the pole's own `hang_point`). Each has it a little elsewhere."""
        spot = HOOK + Vector((0.0, look_span.base(section), 0.0))
        near = [p for o in self.bridge.boxed["S%d_Pole" % section] if o.type == "MESH" and o.name.startswith("lantern_pole")
                for p in (o.matrix_world @ v.co for v in o.data.vertices) if (p.xy - spot.xy).length < 0.15 and p.z > spot.z - 0.1]
        if not near:
            return spot
        low = min(p.z for p in near)
        under = [p for p in near if p.z < low + 0.012]
        return Vector((sum(p.x for p in under) / len(under), sum(p.y for p in under) / len(under), low + 0.018))    # the wire runs over the cord

    def hang(self, section):
        """The lantern on a section's pole, its lamp and its glow: one thing with the pole, wherever that goes."""
        home, pole = folder(self.scene, "hung lantern"), self.bridge.boxed["S%d_Pole" % section][0]
        root = bpy.data.objects.new("hung lantern", None)
        root.empty_display_size = 0.1
        home.objects.link(root)
        bpy.context.view_layer.update()
        spot = self.loop(section)
        self.night.lamps["hung%d" % section].location += spot - HOOK - Vector((0.0, look_span.base(section), 0.0))
        root.matrix_world = Matrix.Translation(spot) @ Matrix.Rotation(math.radians(24.0), 4, "Z")
        for item in ink.bring("lantern_a"):
            if item.name.startswith("seams"):
                bpy.data.objects.remove(item)
                continue
            for old in list(item.users_collection):
                old.objects.unlink(item)
            home.objects.link(item)
            if item.parent is None:
                item.parent = root
        bpy.context.view_layer.update()
        lamp = self.night.lamps["hung%d" % section]
        for item in (root, lamp):
            at = item.matrix_world.copy()
            item.parent = pole
            item.matrix_parent_inverse = pole.matrix_world.inverted()
            item.matrix_world = at
        glow = ink.card("glow", [(x * 0.42, y * 0.42, 0.17) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ink.halo(0.42, "ink halo of a lantern"))
        home.objects.link(glow)                                  # always turned to the eye, a hand's breadth before the lantern
        glow["burns"] = 1.0
        for kind, goal in (("COPY_LOCATION", lamp), ("DAMPED_TRACK", self.eye)):
            made = glow.constraints.new(kind)
            made.target = goal
        made.track_axis = "TRACK_Z"
        self.glow = {**getattr(self, "glow", {}), section: glow}
        return root

    def air(self, home):
        """Wisps that drift over the deck and in the gorge, smoke over the roofs, a glow round each lit window."""
        chance = random.Random(5)
        for k in range(16 if self.wisps else 0):                                      # over the bridge: thin, tall as a man, across the way
            y, x = -2.0 + 2.2 * k + chance.uniform(-0.7, 0.7), chance.uniform(-1.5, 1.5)
            wide, high, turn = chance.uniform(3.6, 6.0), chance.uniform(1.8, 2.8), chance.uniform(-0.35, 0.35)
            side = Vector((math.cos(turn), math.sin(turn), 0.0)) * wide / 2
            foot = Vector((x, y, chance.uniform(0.0, 0.3)))              # never under the deck: the gaps between the planks stay black
            home.objects.link(ink.card("wisp", (foot - side, foot + side, foot + side + Vector((0, 0, high)), foot - side + Vector((0, 0, high))), ink.wisp()))
        for x, y, top, half in SMOKE if self.around.get("town") else ():
            foot = Vector((x, y - 24.0, top - 0.10))
            high, lean = 5.5 + 3.0 * half, 1.5
            home.objects.link(ink.card("smoke", (foot + Vector((half * 1.7, 0, 0)), foot - Vector((half * 1.7, 0, 0)), foot + Vector((lean - 1.9, 0, high)), foot + Vector((lean + 1.9, 0, high))), ink.smoke()))
        windows = [o for o in self.around.get("town", []) if o.name.startswith("window_")]
        for item in windows:
            low, high = kit._bounds([item])
            middle, wide = Vector([(a + b) / 2 for a, b in zip(low, high)]), 1.35
            middle.y = high[1] + 0.35
            corners = [middle + Vector((a * wide, 0, b * wide)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            glow = ink.card("glow", corners, ink.halo())
            home.objects.link(glow)
            number = int(item.name.split(".")[0][-2:])
            item["burns"] = glow["burns"] = 1.0
            self.panes[number] = (item, glow, self.night.window(number, (middle.x, high[1] + 0.6, middle.z), PANE))


# ------------------------------------------------------------------------------------------------------ movement
def frame(second):
    return 1.0 + second * FPS


def key(item, path, points, how="LINEAR"):
    """Keys for one property: [(second, value or values)]. `how`: LINEAR, BEZIER or CONSTANT."""
    for second, value in points:
        if path.startswith('["'):
            item[path[2:-2]] = value
        else:
            setattr(item, path, value)
        item.keyframe_insert(data_path=path, frame=frame(second))
    for curve in curves(item, path):
        for point in curve.keyframe_points:
            point.interpolation = how


def curves(item, path):
    from bpy_extras import anim_utils
    there = item.animation_data
    bag = anim_utils.action_get_channelbag_for_slot(there.action, there.action_slot)
    return [c for c in bag.fcurves if c.data_path == path]


def restless(item, path, much, slow, axis=0, seed=0):
    """Never quite still: noise on a property, `much` either way, about one swing in `slow` seconds."""
    if item.animation_data is None or not (item.animation_data.action and curves(item, path)):
        item.keyframe_insert(data_path=path, frame=1.0)
    for curve in curves(item, path):
        if curve.array_index == axis:
            noise = curve.modifiers.new("NOISE")
            noise.strength, noise.scale, noise.phase, noise.depth = 2.0 * much, slow * FPS * 0.5, 13.7 * seed + 1.0, 1


def swaying():
    """A rope that moves between its two tied ends (they lie on y): sideways by a sine along it, as GAME.md asks, a little up and down."""
    if "sway" in bpy.data.node_groups:
        return bpy.data.node_groups["sway"]
    tree = bpy.data.node_groups.new("sway", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for name, value in (("Much", 0.0), ("Seed", 0.0), ("Length", 5.0), ("Speed", 2.5), ("Limp", 0.0)):
        tree.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat").default_value = value
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    net = ink.Net(tree)
    start, end, move = net.node("NodeGroupInput"), net.node("NodeGroupOutput"), net.node("GeometryNodeSetPosition")
    take = lambda name: ink.Wire(net, start.outputs[name])
    clock = ink.Wire(net, net.node("GeometryNodeInputSceneTime").outputs["Seconds"])
    _x, y, _z = net.split(ink.Wire(net, net.node("GeometryNodeInputPosition").outputs[0], True))
    along = net.clip(y / take("Length") + 0.5)
    bow = net.one("SINE", along * math.pi)
    beat = (clock * take("Speed") + take("Seed") * 0.37) * math.tau
    side = net.one("SINE", beat) * (0.8 + 0.2 * net.one("SINE", clock * 0.7 * math.tau)) + 0.22 * net.one("SINE", beat + along * math.tau)
    push = net.pack(side * bow * take("Much"), 0.0, net.one("SINE", beat * 0.5 + 1.0) * bow * take("Much") * 0.35)
    limp, snake = take("Limp"), net.one("SINE", along * math.tau * 1.4 + clock * 3.0 + take("Seed"))                      # torn loose: it bows and snakes
    push = push + net.pack(limp * bow * snake * 0.55, limp * (0.5 - along) * 0.9, limp * (0.42 * net.one("SINE", along * math.tau * 1.1 + 0.6 + take("Seed")) - 0.75 * bow))
    tree.links.new(start.outputs["Geometry"], move.inputs["Geometry"])
    net.join(push, move.inputs["Offset"])
    tree.links.new(move.outputs[0], end.inputs[0])
    return tree


SHAKE = 0.06, 2.5                                                    # a rope that shakes: metres to each side, times a second (cue_views.gd)


def sway(item, much, seed=0, length=5.0, speed=SHAKE[1], limp=0.0):
    """Lets a rope move. `much`: metres, or keys for it: [(second, metres)]. `limp`, a number or keys: it is torn loose and hangs in the air."""
    made = item.modifiers.new("sway", "NODES")
    made.node_group = swaying()
    keyed = {"Much": much, "Limp": limp}
    values = {**{name: v if isinstance(v, (int, float)) else 0.0 for name, v in keyed.items()}, "Seed": seed, "Length": length, "Speed": speed}
    for socket in made.node_group.interface.items_tree:
        if socket.item_type == "SOCKET" and socket.in_out == "INPUT" and socket.name in values:
            slot = getattr(made.properties.inputs, socket.identifier)
            slot.value = float(values[socket.name])
            if socket.name in keyed and not isinstance(keyed[socket.name], (int, float)):
                for second, value in keyed[socket.name]:
                    slot.value = float(value)
                    slot.keyframe_insert(data_path="value", frame=frame(second))


RODS = {  # what of each kind throws a shadow
    "grappler": [("hips", "head", .165), ("foot.L", "thigh.L", .065), ("foot.R", "thigh.R", .065), ("hand.L", "arm.L", .055), ("hand.R", "arm.R", .055)],
    "diver": [("hips", "head", .15), ("foot.L", "thigh.L", .065), ("foot.R", "thigh.R", .065), ("hand.L", "arm.L", .05), ("hand.R", "arm.R", .05)],
    "hatchling": [("hips", "head", .15)]}


class Figure:
    """Whatever has clips: one of the dead, or a trap (`pale=False`: in its own colours). It plays them one after another, and is carried along as they need it."""

    def __init__(self, home, name, turn=0.0, pale=True):
        items = ink.bring(name, pale=pale)
        self.rig = next(o for o in items if o.type == "ARMATURE")
        self.body = [o for o in items if o.type == "MESH"]
        there = self.rig.animation_data
        self.clips = {t.name.split(".")[0]: t.strips[0].action for t in there.nla_tracks if t.strips}
        if there.action:
            self.clips.setdefault(there.action.name.split(".")[0], there.action)
        for track in list(there.nla_tracks):
            there.nla_tracks.remove(track)
        there.action = None
        self.track = there.nla_tracks.new()
        self.root = bpy.data.objects.new("the " + name, None)
        self.root.empty_display_size = 0.3
        home.objects.link(self.root)
        for item in items:
            for old in list(item.users_collection):
                old.objects.unlink(item)
            home.objects.link(item)
            if item.parent is None:
                item.parent = self.root
        self.root.rotation_euler.z = math.radians(turn)

    def shadows(self, night, *parts):
        """parts: (bone at one end, bone at the other, how thick); see Night.cast(). Does nothing where no shadows are drawn."""
        if not night.blocked:
            return
        for foot, head, wide in parts or RODS[self.root.name.split(".")[0].split()[-1]]:
            night.cast(self.rig, foot, head, wide)

    def length(self, clip):
        low, high = self.clips[clip].frame_range
        return (high - low) / FPS

    def play(self, start, *clips, into=0.0):
        """clips: (name, how many seconds; None: once through). Gives the second at which the last one ends. `into`: seconds in which the first of
        them takes over from what is being played: a walk that turns into a fall."""
        if into:
            self.track = self.rig.animation_data.nla_tracks.new(prev=self.track)
        for name, seconds in clips:
            action, whole = self.clips[name], self.length(name)
            strip = self.track.strips.new(name, int(math.ceil(frame(start))) + 2, action)      # clear of the strip before; moved to its place below
            if into:
                strip.blend_in, strip.extrapolation, into = into * FPS, "HOLD_FORWARD", 0.0
                strip.frame_start_ui = frame(start)
                if seconds is not None:
                    strip.repeat = seconds / whole
                start += whole if seconds is None else seconds
                continue
            strip.extrapolation = "HOLD"
            if seconds is not None:
                strip.repeat = seconds / whole
            strip.frame_start_ui = frame(start)
            start += whole if seconds is None else seconds
        return start

    def hold(self, clip, second):
        """Stands still in one moment of a clip."""
        action = self.clips[clip]
        low, high = action.frame_range
        strip = self.track.strips.new(clip, 1, action)
        strip.action_frame_start = min(low + second * FPS, high - 0.01)
        strip.action_frame_end = strip.action_frame_start + 0.01
        strip.extrapolation = "HOLD"
        strip.frame_start_ui = 1

    def go(self, *points):
        """[(second, (x, y, z), degrees, and, if it tips over, by how many degrees to the right)]: where it is, in straight lines between."""
        key(self.root, "location", [(p[0], p[1]) for p in points])
        key(self.root, "rotation_euler", [(p[0], (0.0, math.radians(p[3]) if len(p) > 3 else 0.0, math.radians(p[2]))) for p in points])


def alive(world):
    """What moves by itself, all night: clouds, mist and smoke (tools/ink.py), and very little the lamps. The ropes hang still and the
    lantern burns evenly: a rope that shakes, fog that swirls, dust that falls and a flame that leans or dips are the game's signs
    (packages/7_around.md). film.py has them."""
    restless(world.night.lamps["lantern"], '["energy"]', 0.04, 1.4, seed=1)
    restless(world.night.lamps["gate"], '["energy"]', 0.16, 1.7, seed=2)
    restless(world.night.mist, '["windows"]', 0.05, 2.0, seed=3)
    for item in world.around.get("gate", []):
        if item.name.startswith("lamp"):
            item.rotation_mode = "XYZ"
            restless(item, "rotation_euler", 0.016, 3.0, axis=0, seed=4)
            restless(item, "rotation_euler", 0.012, 3.6, axis=1, seed=5)


RING = Vector((0.585, 0.60, -0.03))                                  # where the hand holds the lantern: right, ahead, up from the eye


def carry(world):
    """The warden's lantern and the hand round its ring, fixed to the eye. They have a light of their own: the flame beside them,
    and a floor, for a hand must be readable in any dark."""
    main, scene = ink.Night.one, world.scene
    home = folder(scene, "in the hand")
    hold = bpy.data.objects.new("hand", None)
    hold.empty_display_size = 0.05
    home.objects.link(hold)
    hold.parent = world.eye
    hold.matrix_local = Matrix(((1, 0, 0, RING.x), (0, 0, 1, RING.z), (0, -1, 0, -RING.y), (0, 0, 0, 1)))       # a camera looks down its own z
    held = ink.Night(scene, {"flame": {"at": (0, 0, -0.235), "reach": 1.6, "energy": 0.30, "decay": 0.8, "halo": 0.0},
                             "back": {"at": (-0.30, -0.25, 0.40), "reach": 1.6, "energy": 0.13, "decay": 0.5, "halo": 0.0}}, {"floor": 2.0, "thin": 0.0, "low": 0.0, "glow": 0.0})
    swing = bpy.data.objects.new("lantern swings", None)
    swing.empty_display_size = 0.05
    home.objects.link(swing)
    swing.parent, swing.rotation_mode = hold, "ZYX"
    swing.rotation_euler = (0.0, 0.0, math.radians(17.0))                                                       # TURN of make/look_hand.py
    held.lamps["flame"].parent, held.lamps["back"].parent = swing, hold                                         # "back": what the bright planks throw back, warm too
    for name, onto in (("warden_hand", hold), ("lantern_a", swing)):
        for item in ink.bring(name):
            if item.name.startswith("seams"):                      # the light round its closed shutter: this one is open
                bpy.data.objects.remove(item)
                continue
            for old in list(item.users_collection):
                old.objects.unlink(item)
            home.objects.link(item)
            if item.parent is None:
                item.parent = onto
            if item.name.startswith("flame"):
                world.flame = item                                 # its origin is its foot: film.py leans it
    toward = (-RING - Vector((0, 0, -0.262))).normalized()             # a soft glow round the flame, turned to the eye
    side, middle = toward.cross(Vector((0, 0, 1))).normalized() * 0.15, Vector((0, 0, -0.258)) + toward * 0.17        # before the whole lantern, or its card would cut through the roof
    up = side.cross(toward).normalized() * 0.15
    up = up if up.z > 0 else -up
    glow = ink.card("glow of the flame", [middle + side * a + up * b for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ink.halo(0.34, "ink halo of the flame", False))
    home.objects.link(glow)
    glow.parent = hold
    ink.Night.one, world.held, world.swing, world.hold = main, held, swing, hold
    for axis, much, slow in ((0, 0.022, 1.4), (1, 0.016, 1.8)):      # little: the lean of its flame has to be seen
        restless(swing, "rotation_euler", much, slow, axis=axis, seed=7 + axis)
    restless(hold, "location", 0.004, 3.2, axis=1, seed=9)
    restless(held.lamps["flame"], '["energy"]', 0.012, 1.4, seed=1)
    return hold


def haul(world):
    """A trial: one Grappler comes over the edge on the right, another walks up the middle."""
    one, two = Figure(folder(world.scene, "the dead"), "grappler"), Figure(world.scene.collection.children["the dead"], "grappler")
    end = one.play(0.0, ("haul", None), ("walk-loop", 6.6))
    one.shadows(world.night)
    two.shadows(world.night)
    one.go((0.0, (2.05, 15.6, 0.0), -90.0), (6.0, (2.05, 15.6, 0.0), -90.0), (end, (2.05 - 6.6 * 1.2, 15.6, 0.0), -90.0))
    two.play(0.0, ("walk-loop", 11.0))
    two.go((0.0, (-0.9, 18.5, 0.0), 0.0), (11.0, (-0.9, 18.5 - 13.2, 0.0), 0.0))


CASTS = {"haul": haul}


def look(world, name):
    feet, at, up, angle = (*VIEWS[name], 75.0)[:4]
    world.eye.data.angle = math.radians(angle)
    eye = Vector((*feet, up))
    world.eye.location = eye
    world.eye.rotation_euler = (Vector(at) - eye).to_track_quat("-Z", "Y").to_euler()
    if up < 3.0:
        world.night.lamps["lantern"].location = (*feet, 1.15)


def still(name, mood="black", size=1280, more=2, cast=None, second=0.0):
    """One picture, drawn `more` times as wide and shrunk by whoever shows it."""
    world = World(mood)
    alive(world)
    if cast:
        cast(world)
    look(world, name)
    carry(world)
    world.scene.frame_set(int(frame(second)))
    scene = world.scene
    ink.ready(scene, (size * more, size * 9 // 16 * more))
    world.night.mist["finer"] = 1080.0 / (size * 9 // 16 * more)
    NIGHT.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(NIGHT / ("%s_%s.png" % (name, mood)))
    began = time.time()
    bpy.ops.render.render(write_still=True)
    print("pictures: %s, %.0f s" % (scene.render.filepath, time.time() - began))


def trial(cast, view, seconds, size=640):
    """Small pictures of a cast at some moments, one file each: work/night/try_<cast>_<n>.png."""
    world = World()
    alive(world)
    CASTS[cast](world)
    look(world, view)
    ink.ready(world.scene, (size, size * 9 // 16))
    world.night.mist["finer"] = 1080.0 / (size * 9 // 16)
    NIGHT.mkdir(parents=True, exist_ok=True)
    for k, second in enumerate(seconds):
        world.scene.frame_set(int(round(frame(second))))
        world.scene.render.filepath = str(NIGHT / ("try_%s_%d.png" % (cast, k)))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        what, *rest = word.split(":")
        if what == "still":
            still(*rest[:2], cast=CASTS.get((rest + [None] * 3)[2]), second=float((rest + ["", "", "", "0"])[3] or 0) if len(rest) > 3 else 0.0)
        elif what == "draft":
            still(*rest[:2], size=960, more=1)
        elif what == "try":                                      # try:<cast>:<view>:<second>,<second>...   small pictures side by side
            trial(rest[0], rest[1], [float(t) for t in rest[2].split(",")])
        elif what == "save":
            world = World(*rest[:1])
            look(world, "ahead")
            bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / "night.blend"), compress=True)
