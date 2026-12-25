"""Finish C, live: the real surfaces of tools/dress.py under black ink lines, lit as the game lights them. Blender's own
renderer (EEVEE, Blender 5) draws it, so a whole scene can move in it: in the viewport, or as a film.

    import ink
    night = ink.Night(scene, {"lantern": {"at": (0, 13, 1.15), "reach": 4.162, "energy": 1.6, "decay": 0.5}, ...})
    plank = ink.bring("plank_a")                  # work/scanned/plank_a.glb; its objects, with the live material on them
    ink.outlines(scene)                           # the thin black outlines (in the compositor)

Each lamp becomes an empty called "lamp <name>": move it, or change "energy" among its custom properties, and every
surface follows. The mist is on the empty "mist". No light of Blender's own is needed, and none would do anything.

The light is Godot's own formula for an omni light (as in tools/surface.py), so what is bright here is bright in the game.
Lines are measured in pixels of a picture that is 1080 high, and grow thicker as the light fades.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
from mathutils import Vector

DRESSED = kit.DRESSED
PIXEL = 2.0 * math.tan(math.radians(37.5)) / 1080.0             # the angle of one pixel in the game's view, at 1080p
WARM = (1.0, 0.57112, 0.21404)
PALE = (0.93, 0.95, 1.0)
FLOOR = (0.0191, 0.0191, 0.0228)                                # the light that is everywhere, at night
MIST = {"red": 0.020, "green": 0.022, "blue": 0.027,            # the mist's own colour: also the sky's, where it meets the ground
        "thin": 0.008, "low": 0.060, "top": -4.0, "soft": 6.0,  # how much of a thing one metre of it hides: everywhere; and, more with depth, in the gorge
        "sea": 0.0,                                             # how light the gorge's mist is: 0, and the gorge is black; 1, and a pale sea lies in it
        "glow": 0.012,                                          # how much of a lamp's light a metre of mist throws back
        "floor": 1.0, "finer": 1.0,                             # the even light, times this; 1080 / the picture's height
        "sky": 1.0, "dawn": 0.0,                                # how light the sky is; 1: the sky pales, as in wave 6
        "windows": 1.0,                                         # how bright the town's lit windows burn
        "wet": 0.0, "rain": 0.0, "flash": 0.0, "snow": 0.0,     # water on everything; rings on the puddles; lightning, 0 to 1; snow that lies
        "wind_x": 0.22, "wind_y": 0.10}                         # metres a second: how the mist drifts
DAWN = (0.30, 0.31, 0.33)


# ------------------------------------------------------------------------------------------------------ sums as nodes
class Wire:
    """A number (or three: a way, a place, a colour) on its way through a node tree. Reckon with it as with any number."""

    def __init__(self, net, socket, wide=False):
        self.net, self.socket, self.wide = net, socket, wide

    def __add__(self, other): return self.net.sum("ADD", self, other)
    def __radd__(self, other): return self.net.sum("ADD", other, self)
    def __sub__(self, other): return self.net.sum("SUBTRACT", self, other)
    def __rsub__(self, other): return self.net.sum("SUBTRACT", other, self)
    def __mul__(self, other): return self.net.sum("MULTIPLY", self, other)
    def __rmul__(self, other): return self.net.sum("MULTIPLY", other, self)
    def __truediv__(self, other): return self.net.sum("DIVIDE", self, other)
    def __rtruediv__(self, other): return self.net.sum("DIVIDE", other, self)
    def __neg__(self): return self.net.sum("MULTIPLY", self, -1.0)
    def __pow__(self, other): return self.net.one("POWER", self, other)
    def __gt__(self, other): return self.net.one("GREATER_THAN", self, other)
    def __lt__(self, other): return self.net.one("LESS_THAN", self, other)


def _wide(value):
    return value.wide if isinstance(value, Wire) else not isinstance(value, (int, float))


class Net:
    def __init__(self, tree):
        self.tree, self.made = tree, 0

    def node(self, kind, **about):
        node = self.tree.nodes.new(kind)
        for key, value in about.items():
            setattr(node, key, value)
        node.location = (190.0 * (self.made % 16), -170.0 * (self.made // 16))
        self.made += 1
        return node

    def join(self, value, socket):
        if isinstance(value, Wire):
            self.tree.links.new(value.socket, socket)
        elif isinstance(value, (int, float)) and hasattr(socket.default_value, "__len__"):
            socket.default_value = (value,) * len(socket.default_value)
        elif not isinstance(value, (int, float)) and len(socket.default_value) == 4:
            socket.default_value = (*value, 1.0)[:4]
        else:
            socket.default_value = value

    def one(self, what, *values):
        node = self.node("ShaderNodeMath", operation=what)
        for value, socket in zip(values, node.inputs):
            self.join(value, socket)
        return Wire(self, node.outputs[0])

    def three(self, what, *values, number=False):
        node = self.node("ShaderNodeVectorMath", operation=what)
        for value, socket in zip(values, node.inputs):
            self.join(value, socket)
        return Wire(self, node.outputs["Value" if number else "Vector"], not number)

    def sum(self, what, a, b):
        if not (_wide(a) or _wide(b)):
            return self.one(what, a, b)
        if what == "MULTIPLY" and _wide(a) != _wide(b):
            way, much = (a, b) if _wide(a) else (b, a)
            node = self.node("ShaderNodeVectorMath", operation="SCALE")
            self.join(way, node.inputs[0])
            self.join(much, node.inputs["Scale"])
            return Wire(self, node.outputs["Vector"], True)
        if what == "DIVIDE" and not _wide(b):
            return self.sum("MULTIPLY", a, 1.0 / b)
        return self.three(what, a, b)

    def dot(self, a, b): return self.three("DOT_PRODUCT", a, b, number=True)
    def length(self, a): return self.three("LENGTH", a, number=True)
    def unit(self, a): return self.three("NORMALIZE", a)
    def cross(self, a, b): return self.three("CROSS_PRODUCT", a, b)
    def low(self, a, b): return self.one("MINIMUM", a, b)
    def high(self, a, b): return self.one("MAXIMUM", a, b)
    def floor(self, a): return self.one("FLOOR", a)
    def root(self, a): return self.one("SQRT", a)
    def exp(self, a): return self.one("EXPONENT", a)
    def size(self, a): return self.one("ABSOLUTE", a)

    def clip(self, a, low=0.0, high=1.0):
        node = self.node("ShaderNodeClamp")
        for value, socket in zip((a, low, high), node.inputs):
            self.join(value, socket)
        return Wire(self, node.outputs[0])

    def step(self, low, high, a):
        node = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for value, socket in zip((a, low, high, 0.0, 1.0), node.inputs):
            self.join(value, socket)
        return Wire(self, node.outputs[0])

    def mix(self, a, b, share):
        wide = _wide(a) or _wide(b)
        node = self.node("ShaderNodeMix", data_type="VECTOR" if wide else "FLOAT")
        first = 4 if wide else 2
        self.join(share, node.inputs[0])
        self.join(a, node.inputs[first])
        self.join(b, node.inputs[first + 1])
        return Wire(self, node.outputs[1 if wide else 0], wide)

    def pack(self, x, y, z):
        node = self.node("ShaderNodeCombineXYZ")
        for value, socket in zip((x, y, z), node.inputs):
            self.join(value, socket)
        return Wire(self, node.outputs[0], True)

    def split(self, a):
        node = self.node("ShaderNodeSeparateXYZ")
        self.join(a, node.inputs[0])
        return [Wire(self, s) for s in node.outputs]

    def most(self, a):
        x, y, z = self.split(a)
        return self.high(self.high(x, y), z)

    def noise(self, place, fine=0.0):
        """About 0 to 1, one hill to a metre of `place`."""
        node = self.node("ShaderNodeTexNoise")
        self.join(place, node.inputs["Vector"])
        node.inputs["Scale"].default_value, node.inputs["Detail"].default_value = 1.0, fine
        return self.clip((Wire(self, node.outputs[0]) - 0.5) * 1.7 + 0.5)

    def named(self, wire, label):
        """Writes a name on the node that a wire comes from, for whoever opens the tree."""
        wire.socket.node.label = label
        return wire

    def display(self, a):
        return self.high(a, 0.0031) ** (1.0 / 2.4) * 1.055 - 0.055

    def call(self, tree, **takes):
        node = self.node("ShaderNodeGroup", node_tree=tree)
        for name, value in takes.items():
            self.join(value, node.inputs[name])
        return {s.name: Wire(self, s, s.type != "VALUE") for s in node.outputs}


def group(name, takes, gives, work, kind="ShaderNodeTree"):
    """A node group: takes and gives are "name" for a number and "name*" for three. `work(net, {name: wire})` gives {name: wire}."""
    tree = bpy.data.node_groups.new(name, kind)
    for way, words in (("INPUT", takes), ("OUTPUT", gives)):
        for word in words:
            tree.interface.new_socket(word.rstrip("*"), in_out=way, socket_type="NodeSocketVector" if word.endswith("*") else "NodeSocketFloat")
    net = Net(tree)
    start, end = net.node("NodeGroupInput"), net.node("NodeGroupOutput")
    made = work(net, {w.rstrip("*"): Wire(net, start.outputs[w.rstrip("*")], w.endswith("*")) for w in takes})
    for word in gives:
        net.join(made[word.rstrip("*")], end.inputs[word.rstrip("*")])
    end.location = (190.0 * 17, 0.0)
    return tree


# ------------------------------------------------------------------------------------------------------ the light
def _lamp(net, w):
    """Godot's omni light on a rough surface: what is scattered, what shines (for light of the lamp's own strength)."""
    way = w["place"] - w["point"]
    far = net.high(net.length(way), 1e-3)
    way = way / far
    normal, see, rough, metal = w["normal"], w["see"], w["rough"], w["metal"]
    half = net.unit(way + see)
    n_l, n_v = net.clip(net.dot(normal, way)), net.clip(net.dot(normal, see), 1e-3, 1.0)
    l_h, n_h = net.clip(net.dot(way, half)), net.clip(net.dot(normal, half))
    ninety = 2.0 * l_h * l_h * rough - 0.5
    burley = (1.0 + ninety * (1.0 - n_v) ** 5.0) * (1.0 + ninety * (1.0 - n_l) ** 5.0)
    end = net.clip(1.0 - (far / w["reach"]) ** 4.0)
    fall = end * end * far ** (-1.0 * w["decay"]) * w["energy"]
    a = net.high(rough * rough, 0.03)
    under = n_h * n_h * (a * a - 1.0) + 1.0
    d = a * a / net.high(math.pi * under * under, 1e-6)
    v = 0.5 / net.high(n_l * (n_v * (1.0 - a) + a) + n_v * (n_l * (1.0 - a) + a), 1e-4)
    f0 = 0.04 * (1.0 - metal) + w["body"] * metal
    f = f0 + (1.0 - f0) * (1.0 - l_h) ** 5.0
    scatter = n_l * burley * fall
    return {"scatter": scatter, "shine": net.low(d * v * f * n_l * fall * 0.5 * math.pi, 4.0)}


def _body(net, w):
    """How much of a lamp a body leaves open to a point: it is a rod with round ends, `wide` metres thick to each side. The shadow is
    crisp where the body stands near and softer far from it, as a flame a few centimetres wide throws it."""
    to, up, off = w["place"] - w["point"], w["head"] - w["foot"], w["point"] - w["foot"]
    a, e, b = net.high(net.dot(to, to), 1e-4), net.high(net.dot(up, up), 1e-4), net.dot(to, up)
    c, f = net.dot(to, off), net.dot(up, off)
    s = net.clip((b * f - c * e) / net.high(a * e - b * b, 1e-5))
    t = net.clip((b * s + f) / e)
    s = net.clip((b * t - c) / a)
    soft = 0.012 + 0.10 * s
    return {"open": net.step(w["wide"] - soft, w["wide"] + soft, net.length(off + to * s - up * t))}


class Night:
    """The lamps and the mist of a scene. `lamps`: {name: {"at", "reach", "energy", "decay", "halo"}}; halo is how much of its
    light the mist round it throws back (0 for a lantern in the hand: it would only lay a haze over what one looks at).
    `bodies`: how many rods may throw shadows; cast() ties them to the bones of whoever walks there. Only a lamp with "shadows"
    set is held off by them, for they take time to draw. The lantern in the warden's hand needs none: they would fall straight
    behind whatever the warden looks at."""
    one = None                       # the night that materials are made for

    def __init__(self, scene, lamps, mist=None, bodies=0, far=None, water=False):
        """`far`: the moon, the sun, or lightning: {"at": (azimuth, height), "power", "colour", "above", "below"}: a light that comes from one side over
        everything and throws real shadows (Blender's own sun lamp is asked for them); "above" and "below": the light of the whole sky and of the ground.
        `water`: things can be wet (mist["wet"]) and mirror what is lit."""
        self.scene, self.lamps, self.bodies, self.cast_by = scene, {}, bodies, 0
        self.far, self.water, self.sun = far, water, None
        home = bpy.data.collections.new("light")
        scene.collection.children.link(home)
        self.blocked = {name for name, about in lamps.items() if bodies and about.get("shadows")}
        for name, about in lamps.items():
            empty = bpy.data.objects.new("lamp " + name, None)
            empty.empty_display_type, empty.empty_display_size, empty.location = "SPHERE", 0.05, about["at"]
            for key in ("reach", "energy", "decay", "halo"):
                empty[key] = float(about.get(key, 1.0))
            home.objects.link(empty)
            self.lamps[name] = empty
        self.mist = bpy.data.objects.new("mist", None)
        self.mist.empty_display_size = 0.2
        for key, value in {**MIST, **(mist or {})}.items():
            self.mist[key] = float(value)
        home.objects.link(self.mist)
        if far:
            self._far(home, far)
        gives = [n + " " + k for n in lamps for k in ("place*", "reach", "energy", "decay", "halo")] + ["mist*", "floor*", "thin", "low", "top", "soft", "sea", "glow", "finer", "sky", "dawn", "windows", "drift*", "time", "wet", "rain", "flash", "snow"]
        gives += ["far way*", "far light*", "far above*", "far below*"] if far else []
        self.tree = group("Night", [], gives, self._values)
        self.lamp = group("Lamp", ["place*", "reach", "energy", "decay", "point*", "normal*", "see*", "rough", "metal", "body"], ["scatter", "shine"], _lamp)
        self.panes = group("Windows", ["point*", "normal*"], ["warm"], self._panes)
        if self.blocked:
            self.body = group("Body", ["place*", "point*", "foot*", "head*", "wide"], ["open"], _body)
            self.shadow = group("Shadow", ["place*", "point*"], ["open"], self._shadow)
        self.air = group("Air", ["point*", "see*", "far"], ["veil", "air*", "dim", "lamps*"], self._air)
        self.ink = group("Ink", ["colour*", "bent*", "rough", "metal", "line", "apart", "strength", "pale", "lines", "warm"], ["picture*", "air*", "lit"] + ["mirror*", "gloss", "smooth"] * bool(water), self._ink)
        Night.one = self

    def _far(self, home, about):
        """The empty "far light" stands where the light comes from, 10 m off; move it, and the shadows turn. Its "power", and its colours, are among its properties."""
        a, h = (math.radians(d) for d in about["at"])
        spot = bpy.data.objects.new("far light", None)
        spot.empty_display_type, spot.empty_display_size = "SPHERE", 0.4
        spot.location = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))) * 10.0
        spot["power"] = float(about.get("power", 1.0))
        for name, plain in (("colour", (0.62, 0.74, 1.0)), ("above", (0.0, 0.0, 0.0)), ("below", (0.0, 0.0, 0.0))):
            for key, value in zip(("red", "green", "blue"), about.get(name, plain)):
                spot[name + "_" + key] = float(value)
        home.objects.link(spot)
        middle = bpy.data.objects.new("what the far light looks at", None)
        middle.empty_display_size = 0.2
        home.objects.link(middle)
        data = bpy.data.lights.new("far light", "SUN")
        data.energy, data.angle, data.use_shadow = math.pi, math.radians(about.get("soft", 0.8)), True      # on a white sheet that faces it: 1.0
        data.specular_factor = 0.0                                                           # its glint is reckoned with its true strength, in _ink
        for key, value in {"shadow_maximum_resolution": about.get("fine", 0.012), "use_shadow_jitter": False}.items():
            if hasattr(data, key):
                setattr(data, key, value)
        lamp = bpy.data.objects.new("far light's shadows", data)
        home.objects.link(lamp)
        for kind, goal in (("COPY_LOCATION", spot), ("DAMPED_TRACK", middle)):
            made = lamp.constraints.new(kind)
            made.target = goal
        made.track_axis = "TRACK_NEGATIVE_Z"
        self.sun = spot

    def _follow(self, node, k, item, path=None, axis=None, bone=""):
        """Socket k of a node takes its value from an empty: one of its custom properties, or where it is."""
        curve = node.inputs[k].driver_add("default_value")
        var = curve.driver.variables.new()
        if path:
            var.type = "SINGLE_PROP"
            var.targets[0].id, var.targets[0].data_path = item, '["%s"]' % path
        else:
            var.type = "TRANSFORMS"
            var.targets[0].id, var.targets[0].transform_type, var.targets[0].transform_space, var.targets[0].bone_target = item, "LOC_" + axis, "WORLD_SPACE", bone
        curve.driver.type = "SUM"

    def _values(self, net, _w):
        out = {}
        for name, empty in self.lamps.items():
            node = net.node("ShaderNodeCombineXYZ", label=name + " is here")
            for k, axis in enumerate("XYZ"):
                self._follow(node, k, empty, axis=axis)
            out[name + " place"] = Wire(net, node.outputs[0], True)
            for key in ("reach", "energy", "decay", "halo"):
                node = net.node("ShaderNodeMath", operation="ADD", label=name + " " + key)
                node.inputs[1].default_value = 0.0
                self._follow(node, 0, empty, path=key)
                out[name + " " + key] = Wire(net, node.outputs[0])
        node = net.node("ShaderNodeCombineXYZ", label="mist colour")
        for k, key in enumerate(("red", "green", "blue")):
            self._follow(node, k, self.mist, path=key)
        out["mist"] = Wire(net, node.outputs[0], True)
        for key in ("thin", "low", "top", "soft", "sea", "glow", "finer", "floor", "sky", "dawn", "windows", "wind_x", "wind_y", "wet", "rain", "flash", "snow"):
            node = net.node("ShaderNodeMath", operation="ADD", label=key)
            node.inputs[1].default_value = 0.0
            self._follow(node, 0, self.mist, path=key)
            out[key] = Wire(net, node.outputs[0])
        spread = net.node("ShaderNodeVectorMath", operation="SCALE")
        spread.inputs[0].default_value = FLOOR
        net.join(out["floor"], spread.inputs["Scale"])
        out["floor"] = Wire(net, spread.outputs["Vector"], True)
        clock = net.node("ShaderNodeMath", operation="ADD", label="seconds")
        clock.inputs[1].default_value = 0.0
        clock.inputs[0].driver_add("default_value").driver.expression = "frame / %d" % self.scene.render.fps
        out["time"] = Wire(net, clock.outputs[0])
        out["drift"] = net.pack(out["wind_x"], out["wind_y"], 0.03) * out["time"]
        out["mist"] = net.mix(out["mist"], DAWN, out["dawn"])
        if self.far:
            node = net.node("ShaderNodeCombineXYZ", label="where the far light stands")
            for k, axis in enumerate("XYZ"):
                self._follow(node, k, self.sun, axis=axis)
            out["far way"] = net.unit(Wire(net, node.outputs[0], True))
            power = net.node("ShaderNodeMath", operation="ADD", label="how strong the far light is")
            power.inputs[1].default_value = 0.0
            self._follow(power, 0, self.sun, path="power")
            for name in ("colour", "above", "below"):
                node = net.node("ShaderNodeCombineXYZ", label="far light: " + name)
                for k, key in enumerate(("red", "green", "blue")):
                    self._follow(node, k, self.sun, path=name + "_" + key)
                out["far " + {"colour": "light"}.get(name, name)] = Wire(net, node.outputs[0], True)
            out["far light"] = out["far light"] * Wire(net, power.outputs[0])
        return out

    def _shadow(self, net, w):
        open_ = 1.0
        for k in range(self.bodies):
            ends = [net.node("ShaderNodeCombineXYZ", name="body %d %s" % (k, end)) for end in ("foot", "head")]
            for node in ends:
                node.inputs[2].default_value = -1000.0                                   # nobody there yet
            wide = net.node("ShaderNodeMath", operation="ADD", name="body %d wide" % k)
            wide.inputs[0].default_value = wide.inputs[1].default_value = 0.0
            got = net.call(self.body, place=w["place"], point=w["point"], foot=Wire(net, ends[0].outputs[0], True), head=Wire(net, ends[1].outputs[0], True), wide=Wire(net, wide.outputs[0]))
            open_ = got["open"] * open_
        return {"open": open_}

    def cast(self, rig, foot, head, wide):
        """The part of a body from the bone `foot` to the bone `head` throws a shadow from now on."""
        if self.cast_by >= self.bodies:
            raise ValueError("this night was made for %d bodies that throw shadows" % self.bodies)
        for end, bone in (("foot", foot), ("head", head)):
            node = self.shadow.nodes["body %d %s" % (self.cast_by, end)]
            for k, axis in enumerate("XYZ"):
                self._follow(node, k, rig, axis=axis, bone=bone)
        self.shadow.nodes["body %d wide" % self.cast_by].inputs[0].default_value = wide
        self.cast_by += 1

    def _panes(self, net, w):
        """The town's twelve lit windows: a small lamp before each. window() says where they are."""
        n, warm = net.call(self.tree), 0.0
        for k in range(12):
            place, burns = net.node("ShaderNodeCombineXYZ", name="window %d" % (k + 1)), net.node("ShaderNodeMath", operation="ADD", name="window %d burns" % (k + 1))
            burns.inputs[0].default_value = burns.inputs[1].default_value = 0.0
            way = Wire(net, place.outputs[0], True) - w["point"]
            far = net.high(net.length(way), 0.05)
            end = net.clip(1.0 - (far / 4.5) ** 4.0)
            warm = warm + net.clip(net.dot(way, w["normal"]) / far) * end * end / far * Wire(net, burns.outputs[0])
        return {"warm": warm * n["windows"]}

    def window(self, number, place, energy=0.7):
        """Lights one of the twelve windows. Gives the socket that says how strongly it burns, to be animated."""
        node, burns = self.panes.nodes["window %d" % number], self.panes.nodes["window %d burns" % number].inputs[0]
        for socket, value in zip(node.inputs, place):
            socket.default_value = value
        burns.default_value = energy
        return burns

    def _air(self, net, w):
        """What lies between the eye and a point: how much of it is veiled, and the light that the mist adds. Mist is thin
        everywhere, and thicker the deeper it lies in the gorge, where no light comes (both parts have an exact sum along the
        way); round each lamp it shines, less with the third power of the distance, which has an exact sum too."""
        n = net.call(self.tree)
        eye = w["point"] + w["see"] * w["far"]
        _x, _y, up = net.split(eye)
        _x, _y, down = net.split(w["point"])
        fall, level = up - down, net.size(up - down) < 0.10
        deep = lambda z: net.exp(net.low((n["top"] - z) / n["soft"], 12.0))
        below = net.mix(n["soft"] * (deep(down) - deep(up)) / net.mix(fall, 1.0, level), deep((up + down) * 0.5), level)
        patches = 0.45 + 1.10 * net.noise(w["point"] * 0.11 - n["drift"] * 0.11, 1.0)
        low = net.low(n["low"] * w["far"] * below * patches, 60.0)
        thin = n["thin"] * w["far"]
        veil = 1.0 - net.exp(-1.0 * (thin + low))
        bright = (thin + low * n["sea"]) / net.high(thin + low, 1e-5)                             # of the mist on the way: the deep one is dark
        air, lamps = n["mist"] * (veil * bright), 0.0
        for name in self.lamps:
            to = n[name + " place"] - eye
            along = -1.0 * net.dot(to, w["see"])
            aside = net.high(net.dot(to, to) - along * along, 0.0) + 0.09                    # how far the lamp lies from the line of sight, squared
            part = lambda s: s / net.root(s * s + aside)
            lit = (part(w["far"] - along) + part(along)) / aside
            lamps = lamps + n[name + " energy"] * n[name + " halo"] * n["glow"] * lit * Vector(WARM)
        return {"veil": veil, "air": air + lamps, "dim": 1.0 - veil * (1.0 - bright), "lamps": lamps}

    def _open(self, net, way):
        """1 where the far light reaches a surface, 0 where something stands in its way. Blender itself reckons it: a white sheet that is turned to the light."""
        white, seen = net.node("ShaderNodeBsdfDiffuse"), net.node("ShaderNodeShaderToRGB")
        white.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        net.join(way, white.inputs["Normal"])
        net.tree.links.new(white.outputs[0], seen.inputs[0])
        return net.clip(net.split(Wire(net, seen.outputs["Color"], True))[0])

    def _nook(self, net, bent):
        """How much of the sky a spot sees: little in a corner and under the deck."""
        if not self.far.get("nooks", True):
            return 1.0
        node = net.node("ShaderNodeAmbientOcclusion", samples=8)
        node.inputs["Distance"].default_value = self.far.get("near", 1.6)
        net.join(bent, node.inputs["Normal"])
        return 0.22 + 0.78 * Wire(net, node.outputs["AO"])

    def _wetted(self, net, n, point, normal, base, bent, rough):
        """Water on a surface: a film that makes it darker and smooth, puddles where it lies flat, and rings where drops fall into them."""
        _x, _y, flat = net.split(normal)
        wet, level = n["wet"], net.step(0.90, 0.995, flat)
        lies = net.noise(point * Vector((0.85, 0.42, 1.0)) + 3.7, 2.0) * 0.72 + net.noise(point * Vector((3.1, 1.7, 1.0)), 1.0) * 0.28
        pools = wet * level * net.step(0.60, 0.68, lies)
        film = wet * net.mix(0.55, 1.0, net.clip(flat))
        rings = net.node("ShaderNodeTexVoronoi", voronoi_dimensions="3D")
        rings.inputs["Scale"].default_value = 1.0
        beat = n["time"] * 1.15
        net.join(point * 7.5 * Vector((1.0, 1.0, 0.0)) + net.pack(0.0, 0.0, net.floor(beat) * 7.3), rings.inputs["Vector"])
        away = point * 7.5 * Vector((1.0, 1.0, 0.0)) + net.pack(0.0, 0.0, net.floor(beat) * 7.3) - Wire(net, rings.outputs["Position"], True)
        off = net.length(away * Vector((1.0, 1.0, 0.0)))
        age = beat - net.floor(beat)
        wave = net.one("SINE", (off - age * 0.62) * 34.0) * net.exp(-1.0 * ((off - age * 0.62) / 0.085) ** 2.0) * (1.0 - age) * n["rain"]
        up = net.unit(normal + away * Vector((1.0, 1.0, 0.0)) * (wave * 0.55 / net.high(off, 0.02)))
        smooth = net.unit(net.mix(bent, normal, film * 0.45))
        return base * (1.0 - 0.44 * film) * (1.0 - 0.30 * pools), net.unit(net.mix(smooth, up, pools)), net.mix(net.mix(rough, 0.21, film * 0.86), 0.10, pools), pools

    def _ink(self, net, w):
        """The surface in this light, and the lines in it. See _inked() in tools/surface.py: the same rules, but here a stroke
        keeps its width where every line becomes two ("even"): there it is halved, and in a still picture that shows as a seam."""
        n = net.call(self.tree)
        space, view = net.node("ShaderNodeNewGeometry"), net.node("ShaderNodeCameraData")
        point, normal, see = (Wire(net, space.outputs[k], True) for k in ("Position", "Normal", "Incoming"))
        far = Wire(net, view.outputs["View Distance"])
        base, bent, metal, rough = w["colour"], w["bent"], w["metal"], w["rough"]
        pools = 0.0
        if self.water:
            base, bent, rough, pools = self._wetted(net, n, point, normal, base, bent, rough)
            lies = net.step(0.52, 0.80, net.split(normal)[2] + 0.34 * (net.noise(point * 2.3, 2.0) - 0.5)) * n["snow"]
            base = net.mix(base, (0.72, 0.75, 0.80), lies)
            rough, bent = net.mix(rough, 0.85, lies), net.unit(net.mix(bent, normal, lies * 0.8))
        body = net.most(base)
        scatter, shine = w["warm"], 0.0                                                      # light from elsewhere: the town's windows
        for name in self.lamps:
            got = net.call(self.lamp, place=n[name + " place"], reach=n[name + " reach"], energy=n[name + " energy"], decay=n[name + " decay"],
                           point=point, normal=bent, see=see, rough=rough, metal=metal, body=body)
            open_ = 1.0
            if name in self.blocked:                                                     # the dead throw shadows, but not on themselves
                open_ = net.high(net.call(self.shadow, place=n[name + " place"], point=point)["open"], w["pale"])
            scatter, shine = scatter + got["scatter"] * open_, shine + got["shine"] * open_
        seen = base * n["floor"] * (1.0 - 0.5 * metal)
        seen = seen + base * (scatter * (1.0 - 0.55 * metal)) * Vector(WARM) + (base * (0.4 / net.high(body, 1e-4)) + 0.6) * shine * Vector(WARM)
        every = 0.0                                                                          # what the far light and the sky add to the drawing's own light
        if self.far:
            got = net.call(self.lamp, place=point + n["far way"] * 10.0, reach=1.0e5, energy=1.0, decay=0.0, point=point, normal=bent, see=see, rough=rough, metal=metal, body=body)
            open_ = self._open(net, n["far way"])
            _x, _y, up = net.split(bent)
            sky_ = net.mix(n["far below"], n["far above"], up * 0.5 + 0.5) * self._nook(net, bent)
            seen = seen + base * (1.0 - 0.55 * metal) * (n["far light"] * (got["scatter"] * open_) + sky_) + n["far light"] * (got["shine"] * open_)
            every = net.most(n["far light"]) * open_ * (got["scatter"] + 0.8 * got["shine"]) + net.most(sky_)
        seen = net.mix(seen, net.most(seen) * Vector(PALE), w["pale"])                      # the dead take no colour from a lantern
        # how the surface lies: metres to a pixel across the grain, and lines to a pixel
        metres = net.node("ShaderNodeUVMap", uv_map="metres")
        uv = Wire(net, metres.outputs[0], True)
        slant = net.high(net.size(net.dot(normal, see)), 0.06)
        flat = lambda way: way - normal * (net.dot(way, see) / net.dot(normal, see))
        grain = net.node("ShaderNodeTangent", direction_type="UV_MAP", uv_map="metres")
        across = net.length(flat(net.cross(normal, Wire(net, grain.outputs[0], True))))
        anyway = w["apart"] < 0.0
        pixel = far * PIXEL * net.mix(across, 1.0 / net.high(slant, 0.12), anyway)
        bump = net.node("ShaderNodeBump")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1.0, 0.01
        net.join(w["line"], bump.inputs["Height"])
        net.join(normal, bump.inputs["Normal"])
        tilted = Wire(net, bump.outputs[0], True)
        climbs = normal - tilted / net.high(net.dot(tilted, normal), 1e-3)                  # how the lines' count climbs: a way on the surface
        steep = net.named(net.high(far * PIXEL * net.length(flat(climbs)) * 100.0, 1e-5), "lines to a pixel")
        # as many lines as the picture can carry: every other one thins out on the way to the next level
        level = net.clip(net.one("LOGARITHM", 8.0 * pixel / net.high(net.size(w["apart"]), 1e-5), 2.0), -3.0, 9.0)
        low = net.floor(level)
        share, two = level - low, net.one("POWER", 2.0, low)
        line = (w["line"] + 0.30 * (net.noise(uv * 55.0) - 0.5)) / two
        between = net.named(two / steep, "pixels from line to line")
        light = net.named(net.display(scatter + 0.8 * shine + net.most(n["floor"]) + every), "light")
        soft = net.noise(net.mix(uv * Vector((7.0, 95.0, 0.0)), uv * 38.0, anyway))
        tone = net.named(net.clip(light * (0.62 + 0.42 * net.display(body))) + 0.075 * (soft - 0.5), "tone")
        swell = 0.70 + 0.60 * net.noise(uv * 26.0)
        cut = net.clip(1.16 - 1.42 * tone) * swell * 0.85 * w["strength"] * net.step(0.15, 0.40, tone)
        # a surface seen flat (the deck ahead) has its lines foreshortened too: as heavy as from above, they looked like the gaps between the planks
        # `even`: a line that goes on keeps its width where new ones begin between the old; counted from `between` alone it halved there, and that edge crawled over the planks
        even = between * net.one("POWER", 2.0, share) * 0.72
        thick = net.low(net.low(cut, 0.80) * even, 3.6) * net.mix(0.36, 1.0, net.step(0.14, 0.62, slant))
        whole = net.one("ROUND", line)
        odd = net.size(net.one("MODULO", whole, 2.0)) > 0.5
        near = net.size(line - whole) * between
        dark = net.named(net.clip((0.5 * thick * (1.0 - odd * share * 0.9) - near) / n["finer"] + 0.5) * (between > 2.0) * (thick > 0.05) * w["lines"] * (1.0 - 0.85 * pools) * ((1.0 - 0.8 * lies) if self.water else 1.0), "ink")
        seen = seen * (1.0 + 0.55 * net.step(0.16, 0.45, tone))
        seen = net.mix(seen, (0.0016,) * 3, dark)
        air = net.call(self.air, point=point, see=see, far=far)
        mirror = {}
        if self.water:
            glance = (1.0 - net.clip(net.dot(bent, see))) ** 5.0
            mirror = {"mirror": bent, "gloss": (0.02 + 0.98 * glance) * n["wet"] * (1.0 - lies) * net.mix(0.62, 1.0, pools) * (1.0 - air["veil"]) * (1.0 - 0.7 * dark), "smooth": net.mix(0.20, 0.06, pools)}
        return {**mirror, "picture": seen * (1.0 - air["veil"]) + air["air"], "air": air["air"] + 0.0010 * (1.0 - air["veil"]),
                "lit": net.step(0.05, 0.16, net.display(scatter + 0.8 * shine + 0.7 * every))}             # a lamp's light, not the night's own glow: far walls got ragged black nets


# ------------------------------------------------------------------------------------------------------ materials
def _shown(net, picture, air, lit, mirror=None):
    """The end of every material: what is seen, and what the outlines need to know of it. `mirror`: a wet thing mirrors what the picture shows round it:
    {"mirror": which way it lies, "gloss": how much, "smooth": how rough the water is}."""
    shine, out = net.node("ShaderNodeEmission"), net.node("ShaderNodeOutputMaterial")
    net.join(picture, shine.inputs["Color"])
    last = shine
    if mirror and "gloss" in mirror:
        glass, last = net.node("ShaderNodeBsdfAnisotropic"), net.node("ShaderNodeAddShader")
        net.join(net.pack(mirror["gloss"], mirror["gloss"], mirror["gloss"]), glass.inputs["Color"])
        net.join(mirror["smooth"], glass.inputs["Roughness"])
        net.join(mirror["mirror"], glass.inputs["Normal"])
        net.tree.links.new(shine.outputs[0], last.inputs[0])
        net.tree.links.new(glass.outputs[0], last.inputs[1])
    net.tree.links.new(last.outputs[0], out.inputs["Surface"])
    space, view = net.node("ShaderNodeNewGeometry"), net.node("ShaderNodeCameraData")
    for name, value in (("ink_far", Wire(net, view.outputs["View Distance"])), ("ink_way", Wire(net, space.outputs["Normal"], True) * 0.5 + 0.5),
                        ("ink_air", air), ("ink_lit", lit)):
        note = net.node("ShaderNodeOutputAOV", aov_name=name)
        net.join(value, note.inputs["Color" if _wide(value) else "Value"])
    return out


def _empty(name):
    material = bpy.data.materials.new(name)
    if material.node_tree is None:
        material.use_nodes = True
    material.node_tree.nodes.clear()
    material.use_backface_culling = True
    return material, Net(material.node_tree)


def dressed(name, pale=False, lines=True):
    """The live material for the textures of work/scanned/<name>."""
    if "ink " + name in bpy.data.materials:
        return bpy.data.materials["ink " + name]
    material, net = _empty("ink " + name)
    pictures = {}
    for key, ending, data in (("colour", "_colour.png", False), ("normal", "_normal.png", True), ("rough", "_rough.png", True), ("lines", "_lines.exr", True)):
        there, half = DRESSED / (name + ending), DRESSED / "half" / (name + ending)               # tools/half.py: a quarter of the memory
        fresh = half.exists() and not (there.exists() and half.stat().st_mtime < there.stat().st_mtime)      # older than the model's own: from a form that is gone
        image = bpy.data.images.load(str(half if fresh else there), check_existing=True)
        if data:
            image.colorspace_settings.name = "Non-Color"
        node = net.node("ShaderNodeTexImage", image=image, label=key)
        pictures[key] = Wire(net, node.outputs["Color"], True)
    bend = net.node("ShaderNodeNormalMap", uv_map="UVMap")
    net.join(pictures["normal"], bend.inputs["Color"])
    _one, rough, metal = net.split(pictures["rough"])
    line, apart, strength = net.split(pictures["lines"])
    got = net.call(Night.one.ink, colour=pictures["colour"], bent=Wire(net, bend.outputs[0], True), rough=rough, metal=metal, line=line, apart=apart,
                   strength=strength, pale=1.0 if pale else 0.0, lines=1.0 if lines else 0.0, warm=0.0)
    _shown(net, got["picture"], got["air"], got["lit"], got)
    return material


def glowing(name, colour, strength=1.0):
    """Something that burns: it is as bright as it is, whatever shines on it."""
    if "ink " + name in bpy.data.materials:
        return bpy.data.materials["ink " + name]
    material, net = _empty("ink " + name)
    space, view = net.node("ShaderNodeNewGeometry"), net.node("ShaderNodeCameraData")
    air = net.call(Night.one.air, point=Wire(net, space.outputs["Position"], True), see=Wire(net, space.outputs["Incoming"], True), far=Wire(net, view.outputs["View Distance"]))
    power = strength
    if name == "window_lit":                                     # each window has a property "burns", 0 to 1: they go out one by one
        power = strength * net.call(Night.one.tree)["windows"] * Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="burns").outputs["Fac"])
    seen = power * Vector(colour[:3]) if isinstance(power, Wire) else net.sum("MULTIPLY", power, Vector(colour[:3]))
    _shown(net, seen * (1.0 - air["veil"]) + air["air"], air["air"], 0.0)
    return material


def clear(name, colour, alpha):
    """Glass, or oil in it: one looks through."""
    if "ink " + name in bpy.data.materials:
        return bpy.data.materials["ink " + name]
    material, net = _empty("ink " + name)
    material.surface_render_method = "BLENDED"
    shine, through, both, out = (net.node(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    edge = Wire(net, net.node("ShaderNodeLayerWeight").outputs["Facing"])
    net.join(tuple(colour[:3]), shine.inputs["Color"])
    net.join(alpha + (1.0 - alpha) * 0.35 * edge * edge, both.inputs[0])
    links = net.tree.links
    links.new(through.outputs[0], both.inputs[1])
    links.new(shine.outputs[0], both.inputs[2])
    links.new(both.outputs[0], out.inputs["Surface"])
    return material


# what is too big for textures of its own: the sheet's size in metres (tools/sheet.py), how far apart its lines run and how strong
SHEETS = {"stone_dark": (8.0, 8.0, "rock", 0.016, 1.0), "stone_gate": (4.0, 4.0, "rock", 0.018, 1.0), "stone_landing": (4.0, 4.0, "rock", 0.018, 1.0),
          "town_wall": (5.04, 5.10, "wall", 0.024, 0.75), "town_dark": (5.04, 5.10, "wall", 0.024, 0.75), "town_roof": (4.5, 4.2, "rows", 0.0525, 1.0),
          "stone_pier": (5.4, 5.4, "stones", 0.0155, 1.0), "stone_path": (3.612, 3.612, "stones", 0.020, 0.6),
          "stone_break": (2.6, 2.6, "rock", 0.014, 0.45),
          "town_stone": (2.2, 2.2, "rows", 0.020, 0.45), "town_shingle": (3.0, 3.0, "rows", 0.0577, 0.8),
          "wood_board": (4.0, 1.0, "wood", 0.0085, 1.0), "wood_beam": (4.0, 1.0, "wood", 0.0085, 1.0), "wood_deck": (4.0, 1.0, "wood", 0.0072, 1.0),
          "slate": (4.0, 1.0, "rock", 0.011, 0.6)}


def tiled(kind, windows=False):
    """The live material for a shared one: a sheet that repeats, darker where the model's "shade" says so (dress.py bakes it).
    `windows`: the town's windows shine on it."""
    name = "ink sheet " + kind + " by the windows" * windows
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material, net = _empty(name)
    wide, high, run, apart, strength = SHEETS.get(kind, (1.0, 1.0, "rock", 0.012, 0.5))
    uv = Wire(net, net.node("ShaderNodeUVMap", uv_map="metres").outputs[0], True)
    space = net.node("ShaderNodeNewGeometry")
    point, bent = Wire(net, space.outputs["Position"], True), Wire(net, space.outputs["Normal"], True)
    if kind in SHEETS:
        spot, seen = uv * Vector((1.0 / wide, 1.0 / high, 0.0)), {}
        for key in ("colour", "normal", "rough"):
            image = bpy.data.images.load(str(DRESSED / ("sheet_%s_%s.jpg" % (kind, key))), check_existing=True)
            if key != "colour":
                image.colorspace_settings.name = "Non-Color"
            node = net.node("ShaderNodeTexImage", image=image, label=key)
            net.join(spot, node.inputs["Vector"])
            seen[key] = Wire(net, node.outputs["Color"], True)
        bend = net.node("ShaderNodeNormalMap", uv_map="metres")
        net.join(seen["normal"], bend.inputs["Color"])
        colour, bent = seen["colour"], Wire(net, bend.outputs[0], True)
        _one, rough, metal = net.split(seen["rough"])
    else:
        about = kit.SPEC["materials"][kind]
        colour, rough, metal = tuple(kit.linear([int(about["color"][k:k + 2], 16) / 255.0 for k in (1, 3, 5)])), about["roughness"], 0.4 if "iron" in kind else 0.0
    shade = Wire(net, net.node("ShaderNodeAttribute", attribute_name="shade").outputs["Fac"])
    warm = net.call(Night.one.panes, point=point, normal=bent)["warm"] if windows else 0.0
    patches = (0.35 + 0.65 * net.clip(shade)) * (0.72 + 0.56 * net.noise(point * 0.23, 2.0))
    colour = patches * (colour if isinstance(colour, Wire) else Vector(colour))
    if run == "rock":                                            # lines lie in the rock as its layers do, and wander
        line = net.dot(point, Vector((0.30, 0.35, 1.0))) / apart + 1.4 * net.noise(point * 4.0) + 26.0 * net.noise(point * 0.17)
        apart = -apart
    elif run == "stones":                                        # every stone has lines of its own way, and they bend over it
        image = bpy.data.images.load(str(DRESSED / ("sheet_%s_stones.png" % kind)), check_existing=True)
        image.colorspace_settings.name = "Non-Color"
        node = net.node("ShaderNodeTexImage", image=image, interpolation="Closest", label="stones")
        net.join(spot, node.inputs["Vector"])
        turn, first, near = net.split(Wire(net, node.outputs["Color"], True))
        turn, apart = (turn - 0.5) * 2.0944, apart * (0.86 + 0.34 * near)
        line = net.dot(uv, net.pack(net.one("SINE", -turn), net.one("COSINE", turn), 0.0)) / apart + first + 1.1 * net.noise(point * 4.0) + net.dot(point, Vector((0.0, 0.45, 0.0))) / apart
        apart = -apart
    elif run == "wood":
        line = net.dot(uv, Vector((0.0, 1.0, 0.0))) / apart + 2.4 * net.noise(uv * Vector((0.9, 5.0, 0.0)))
    else:
        line = net.dot(uv, Vector((0.16 if run == "wall" else 0.0, 1.0, 0.0))) / apart + 0.5 * net.noise(uv * 3.0)
        apart = -apart
    got = net.call(Night.one.ink, colour=colour, bent=bent, rough=rough, metal=metal, line=line, apart=apart, strength=strength, pale=0.0, lines=1.0, warm=warm)
    _shown(net, got["picture"], got["air"], got["lit"], got)
    return material


# ------------------------------------------------------------------------------------------------------ air to look at
def _spot(net):
    space, view = net.node("ShaderNodeNewGeometry"), net.node("ShaderNodeCameraData")
    return Wire(net, space.outputs["Position"], True), Wire(net, space.outputs["Incoming"], True), Wire(net, view.outputs["View Distance"])


def _soft(material, net, colour, share):
    """The end of a material one looks through: `colour` over `share` of what is behind."""
    material.surface_render_method = "BLENDED"
    shine, through, both, out = (net.node(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    net.join(colour, shine.inputs["Color"])
    net.join(share, both.inputs[0])
    links = net.tree.links
    links.new(through.outputs[0], both.inputs[1])
    links.new(shine.outputs[0], both.inputs[2])
    links.new(both.outputs[0], out.inputs["Surface"])
    return material


def _lit_mist(net, n, point, least=0.0):
    """How bright a wisp of mist is at a point: the even light, and every lamp that reaches it (from any side). `least`: how much a
    lamp without a halo of its own does (the one in the warden's hand lights dust, but lays no haze over the view)."""
    seen = n["mist"] * 1.0
    for name in Night.one.lamps:
        far = net.high(net.length(n[name + " place"] - point), 0.15)
        end = net.clip(1.0 - (far / (n[name + " reach"] * 1.4)) ** 4.0)
        seen = seen + n[name + " energy"] * net.high(n[name + " halo"], least) * 0.16 * end * end / (0.35 + far) * Vector(WARM)
    return seen


def sky(scene, around=600.0):
    """A dome round everything: as dark as the mist where it meets the ground, darker above, with slow clouds."""
    material, net = _empty("ink sky")
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    point, see, far = _spot(net)
    way = -1.0 * see
    _x, _y, up = net.split(way)
    high = net.step(0.0, 0.55, up)
    clouds = net.noise(way * Vector((2.2, 2.2, 5.5)) / (net.size(up) + 0.35) + n["drift"] * 0.02, 4.0)
    seen = n["mist"] * net.mix(1.0, 0.13, high) * (0.45 + 1.10 * net.step(0.22, 0.86, clouds) * net.mix(0.8, 1.0, high)) * n["sky"]
    seen = seen * net.mix(n["sea"], 1.0, net.step(-0.10, 0.015, up))                       # under the horizon: the gorge
    air = net.call(Night.one.air, point=point, see=see, far=far)
    _shown(net, seen * air["dim"] + air["lamps"], seen, 0.0)                                  # it is as bright as the mist already: the deep mist only darkens it
    mesh = bpy.data.meshes.new("sky")
    shape = __import__("bmesh").new()
    __import__("bmesh").ops.create_uvsphere(shape, u_segments=32, v_segments=16, radius=around)
    shape.to_mesh(mesh)
    shape.free()
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(material)
    dome = bpy.data.objects.new("sky", mesh)
    scene.collection.objects.link(dome)
    return dome


def card(name, corners, material):
    """A flat picture in the air: four corners, u along the first side, v up."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(c) for c in corners], [], [(0, 1, 2, 3)])
    mesh.uv_layers.new(name="card").data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1))
    mesh.materials.append(material)
    return bpy.data.objects.new(name, mesh)


def halo(strength=0.30, name="ink halo", windows=True):
    """The glow round a lit window, or a flame: added to what is behind it."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material, net = _empty(name)
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    uv = Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True)
    off = net.length((uv - (0.5, 0.5, 0.0)) * Vector((2.0, 2.0, 0.0)))
    share = net.clip(1.0 - off)
    seen = strength * share * share * share * Vector(WARM)
    if windows:
        seen = seen * n["windows"] * Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="burns").outputs["Fac"])
    material.surface_render_method = "BLENDED"
    shine, through, both, out = (net.node(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    net.join(seen, shine.inputs["Color"])
    net.tree.links.new(shine.outputs[0], both.inputs[0])
    net.tree.links.new(through.outputs[0], both.inputs[1])
    net.tree.links.new(both.outputs[0], out.inputs["Surface"])
    return material


def wisp(thick=0.30, size=1.0, rise=0.0, name="ink wisp"):
    """Drifting mist on a card: soft at its edges, torn by noise that the wind moves. `rise`: metres a second upward (smoke)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material, net = _empty(name)
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    point, _see, far = _spot(net)
    uv = Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True)
    x, y, _z = net.split(uv)
    edge = net.step(0.0, 0.42, net.low(x, 1.0 - x)) * net.step(0.0, 0.42, net.low(y, 1.0 - y))
    move = n["drift"] * 1.0 + net.pack(0.0, 0.0, n["time"] * rise)
    torn = net.step(0.38, 0.80, net.noise((point - move) * Vector((0.42 / size, 0.42 / size, 0.85 / size)), 3.0))
    near = net.step(0.5, 2.5, far)                                                            # never a wall before the eye
    if name == "ink dust":                                                                    # it comes and goes: each card has a property "fades"
        thick = thick * Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fades").outputs["Fac"])
        return _soft(material, net, _lit_mist(net, n, point, 1.0) * 1.2, thick * edge * torn * near)
    return _soft(material, net, _lit_mist(net, n, point), thick * edge * torn * near)


def swirl(thick=0.62):
    """Fog that turns in a ring overhead, on a flat disc, seen from under it: long arcs, drawn out by the turning, round a dark hole.
    Each disc has "seed", "speed" (turns a second) and "fades" among its properties."""
    if "ink swirl" in bpy.data.materials:
        return bpy.data.materials["ink swirl"]
    material, net = _empty("ink swirl")
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    point, _see, _far = _spot(net)
    mine = lambda name: Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name).outputs["Fac"])
    x, y, _z = net.split((Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True) - (0.5, 0.5, 0.0)) * 2.0)
    out = net.high(net.length(net.pack(x, y, 0.0)), 0.001)                                       # 0 in the middle, 1 at the rim
    turned = n["time"] * mine("speed") * math.tau + 1.9 * net.one("LOGARITHM", out + 0.12, math.e)       # the inside is ahead: a spiral
    c, s = net.one("COSINE", turned), net.one("SINE", turned)
    east, north = (x * c - y * s) / out, (x * s + y * c) / out
    arcs = net.step(0.40, 0.74, net.noise(net.pack(east * 1.35, north * 1.35, out * 4.6 + mine("seed")), 3.0))      # short across, long round the ring
    ring = net.step(0.08, 0.50, out) * net.step(0.0, 0.52, 1.0 - out)
    return _soft(material, net, _lit_mist(net, n, point, 1.0) * 0.85, thick * ring * arcs * mine("fades"))


def trickle(high=3.0, thick=0.62):
    """Dust that runs down from a joint in the stones, on a card `high` metres tall: a thin veil with threads in it, that falls in bursts, spreads and
    thins out, and rolls a little where it lands. Each card has "seed" and "fades" among its properties."""
    if "ink trickle" in bpy.data.materials:
        return bpy.data.materials["ink trickle"]
    material, net = _empty("ink trickle")
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    point, _see, _far = _spot(net)
    mine = lambda name: Wire(net, net.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name).outputs["Fac"])
    x, y, _z = net.split(Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True))
    seed, fell = mine("seed"), 1.0 - y
    run = y * high + n["time"] * 1.36                                                        # 3 m in 2.2 s, as in the game
    sway = 0.16 * (net.noise(net.pack(seed * 2.3, run * 0.9, 9.0), 1.0) - 0.5) * fell        # no two threads fall quite straight
    side = (x - 0.5 + sway) / (0.22 + 0.60 * fell)                                           # narrow above, wider below
    edge = net.step(0.0, 0.42, 0.5 - net.size(side)) * net.step(0.0, 0.04, fell) * net.step(0.0, 0.06, y)
    veil = net.step(0.30, 0.80, net.noise(net.pack(side * 2.4 + seed * 1.7, run * 1.5, seed + 5.0), 3.0))
    threads = net.step(0.38, 0.86, net.noise(net.pack(side * 13.0 + seed * 3.1, run * 1.0, seed), 2.0))
    bursts = net.step(0.32, 0.66, net.noise(net.pack(seed * 5.7, run * 0.62, 4.0), 1.0))
    rolls = net.step(0.36, 0.76, net.noise(point * Vector((3.2, 3.2, 5.0)) - net.pack(n["time"] * 0.5, 0.0, 0.0), 3.0)) * net.step(0.82, 0.99, fell)
    falls = edge * bursts * veil * (0.34 + 0.66 * threads) * (1.0 - 0.55 * fell)
    return _soft(material, net, _lit_mist(net, n, point, 1.0) * 1.45, thick * (falls + 0.30 * rolls * net.step(0.0, 0.30, 0.5 - net.size(x - 0.5))) * mine("fades"))


def smoke(thick=0.62, rise=0.55, name="ink smoke"):
    """Smoke over a chimney, on a card that is narrow below and wide above: thick where it leaves, torn and thin at the top."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material, net = _empty(name)
    material.use_backface_culling = False
    n = net.call(Night.one.tree)
    point, see, far = _spot(net)
    air = net.call(Night.one.air, point=point, see=see, far=far)                                 # the haze before it: without it, smoke is a blue hole in the gate's glow
    x, y, _z = net.split(Wire(net, net.node("ShaderNodeUVMap", uv_map="card").outputs[0], True))
    move = n["drift"] * 0.6 + net.pack(0.0, 0.0, n["time"] * rise)
    grown = net.low(y * 3.0, 1.0)                                                                # nothing sways in the chimney's mouth
    curl = net.noise((point - move) * Vector((0.50, 0.50, 0.38)), 1.0) - 0.5                     # the whole plume bends
    puff = net.noise((point - move) * Vector((1.5, 1.5, 1.15)), 2.0) - 0.5                       # and it rolls: its sides are lumps, not two straight lines
    middle = 0.5 + (curl * 0.85 + puff * 0.35) * grown
    edge = net.step(0.0, 0.30, 0.33 + puff * 0.55 * grown - net.size(x - middle)) * net.step(0.0, 0.05, y)
    torn = net.step(0.30, 0.74, net.noise((point - move) * Vector((1.25, 1.25, 0.95)), 3.0) + 0.34 * (1.0 - y) ** 2.0)
    return _soft(material, net, _lit_mist(net, n, point) * 2.1 * (1.0 - air["veil"]) + air["air"], thick * edge * torn * (1.0 - y) ** 0.8)


GLOWS = {"flame": ((1.0, 0.62, 0.22), 1.0), "seam_glow": ((1.0, 0.42, 0.10), 0.8), "window_lit": ((1.0, 0.55, 0.20), 0.75)}
CLEARS = {"glass": ((0.10, 0.075, 0.045), 0.14), "oil": ((0.35, 0.17, 0.045), 0.80)}


def bring(name, pale=False, file=None):
    """Reads a dressed model and gives it the live materials. All its objects, armatures and actions come with it."""
    new = kit._import(file or DRESSED / (name + ".glb"))
    for item in new:
        if item.type != "MESH":
            continue
        layers, colours = item.data.uv_layers, item.data.color_attributes
        if len(layers) > 1:
            layers[0].name, layers[1].name = "UVMap", "metres"
        elif len(layers):
            layers[0].name = "metres"
        if len(colours):
            colours[0].name = "shade"
        else:
            made = colours.new("shade", "BYTE_COLOR", "CORNER")
            made.data.foreach_set("color", [1.0] * (4 * len(made.data)))
        for slot in item.material_slots:
            old = slot.material.name.split(".")[0]
            if old in GLOWS:
                slot.material = glowing(old, *GLOWS[old])
            elif old in CLEARS:
                slot.material = clear(old, *CLEARS[old])
            else:
                slot.material = tiled(old, name in ("town", "town_a", "town_b", "town_c")) if old in kit.SPEC["materials"] else dressed(name, pale)
    return new


# ------------------------------------------------------------------------------------------------------ outlines
def outlines(scene, wide=2, fog=False):
    """Thin black lines round everything that stands before something else, and along sharp folds that light falls on:
    outlines() of tools/surface.py, in the compositor. `wide`: pixels (render at twice the size and shrink the picture). `fog`: there is real fog (tools/fog.py): a far line is as light as the
    fog before it."""
    layer = scene.view_layers[0]
    layer.eevee.use_pass_volume_direct = fog
    for name, kind in (("ink_far", "VALUE"), ("ink_way", "COLOR"), ("ink_air", "COLOR"), ("ink_lit", "VALUE")):
        if name not in layer.aovs:
            note = layer.aovs.add()
            note.name, note.type = name, kind
    tree = bpy.data.node_groups.new("Ink outlines", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = tree
    net = Net(tree)
    passes, out = net.node("CompositorNodeRLayers"), net.node("NodeGroupOutput")
    get = lambda name, many=False: Wire(net, passes.outputs[name], many)

    def beside(value, x, y):
        node = net.node("CompositorNodeTranslate")
        net.tree.links.new(value.socket, node.inputs[0])
        node.inputs["X"].default_value, node.inputs["Y"].default_value = x, y
        return value * 0.0 + Wire(net, node.outputs[0], value.wide)                     # on the picture's own ground: 0 beyond its edge

    far = get("ink_far")
    far = far + (far < 0.001) * 1000.0
    least = far
    for x, y in ((wide, 0), (-wide, 0), (0, wide), (0, -wide), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        there = beside(far, x, y)
        least = net.low(least, there + (there < 0.001) * 1000.0)
    behind = far > least * 1.012 + 0.006 * (wide + 1)
    way, fold = get("ink_way", True) * 2.0 - 1.0, 0.0
    for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        there, turned = beside(far, x, y), net.dot(way, beside(way, x, y))
        fold = net.high(fold, (turned < 0.74) * (net.size(there - far) < least * 0.035) * (there > 0.001))
    drawn = net.high(behind, fold * get("ink_lit"))
    mixed = net.node("ShaderNodeMix", data_type="RGBA")
    net.join(drawn, mixed.inputs[0])
    net.tree.links.new(passes.outputs["Image"], mixed.inputs[6])
    air = get("ink_air", True) + get("Volume Direct", True) if fog else get("ink_air", True)
    net.tree.links.new(air.socket, mixed.inputs[7])
    net.tree.links.new(mixed.outputs[2], out.inputs[0])
    return tree


def ready(scene, size=(1280, 720), samples=1):
    """The renderer set for this: no lights, no shadows, nothing between the numbers and the screen."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = size[0], size[1], 100
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = False
    scene.eevee.use_raytracing = False
    scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.gamma = "Standard", "None", 1.0
    scene.view_settings.exposure = 0.0
    scene.render.use_compositing = True
    scene.render.use_motion_blur = False
