"""The two traps go off: six short plain films that show what lies between "ready" and "spent", and what the trap does to whoever stands in it. No night, no lantern: wood, rope, iron
and two plain gray figures.

    ../ink/light.sh timeout 900 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/traps_move.py -- trap_a sweep_c     work/moves/trap_a/0000.png ... 0071.png
    ... -- count sweep_a sweep_b sweep_c                                                                              no pictures: how many of ten figures each swing-beam throws off the bridge
    ... -- trap_a:0,17,20,24                                                                                          only these pictures (it runs from the blow on all the same)
    uv run -q --no-project --with imageio-ffmpeg --with pillow python make/traps_move.py trap_a sweep_c               work/moves/trap_a.mp4, and trap_a.jpg: twelve moments of it

3 s, 24 pictures a second, 960 x 540, from the warden's eye. The blow falls after 0.70 s; from then on all goes as fast as it would: the floors and the timbers move by the sums
below (weights as built), nothing is slowed down, not even by the people it strikes. The solid pieces are those of look_trapdoor.py and look_swingbeam.py, built once, "ready", and then moved in the groups in which
their makers laid them. What is loose (ropes, coils, the strung planks, the figures) is points and links that fall, hold and push each other: `Web`.
The figures have no strength of their own: they stand until the floor goes or the timber touches them.
"""
import inspect
import math
import pathlib
import random
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT = HERE / "work" / "moves"
FPS, COUNT, BLOW, SIZE = 24, 72, 0.70, (960, 540)
NAMES = ("trap_a", "trap_b", "trap_c", "sweep_a", "sweep_b", "sweep_c")


def cut(name):
    """The pictures of one trap as a film, and twelve of them on a sheet."""
    import subprocess

    import imageio_ffmpeg
    from PIL import Image
    folder, new = OUT / name, OUT / ("_new_%s.mp4" % name)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(folder / "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(new)], check=True)
    new.replace(OUT / (name + ".mp4"))
    sheet = Image.new("RGB", (4 * 484 - 4, 3 * 274 - 4), (90, 90, 90))
    for k, number in enumerate((10, 16, 18, 20, 22, 24, 28, 32, 36, 42, 52, 70)):
        sheet.paste(Image.open(folder / ("%04d.png" % number)).convert("RGB").resize((480, 270), Image.LANCZOS), (k % 4 * 484, k // 4 * 274))
    sheet.save(OUT / (name + ".jpg"), quality=90)
    print("moves: %s, %.0f KB" % (OUT / (name + ".mp4"), (OUT / (name + ".mp4")).stat().st_size / 1e3))


try:
    import bpy
except ImportError:                                                                           # not in Blender: the pictures are there, make the films
    for word in sys.argv[1:] or NAMES:
        cut(word)
    raise SystemExit

sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import kit
import look_swingbeam
import look_trapdoor
import numpy as np
import real_traps
import shape
from mathutils import Matrix, Vector
from real_traps import BEAM, POST, SEATS, lying, move, standing, turned

G = 9.81
# how it looks: each kind of stuff in one colour (linear), the bridge round the trap darker
COLOURS = {"pier_deck": (0.42, 0.27, 0.13), "pier_beam": (0.20, 0.125, 0.062), "pier_pole": (0.31, 0.20, 0.095), "pier_rope": (0.76, 0.60, 0.31), "old_iron": (0.095, 0.075, 0.070),
           "iron_bright": (0.60, 0.63, 0.67), "stone": (0.17, 0.17, 0.18), "axe": (0.36, 0.22, 0.10), "hammer": (0.42, 0.44, 0.47), "leather": (0.10, 0.06, 0.035), "figure": (0.52, 0.53, 0.55)}


# ------------------------------------------------------------------------------------------------ small things
def even(points, count):
    """The same way in `count` points, all equally far apart."""
    p = np.array([tuple(q) for q in points], dtype=float)
    run = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = np.linspace(0.0, run[-1], count)
    return np.stack([np.interp(at, run, p[:, k]) for k in range(3)], 1)


def soft(v):
    """0 to 1, begun and ended gently."""
    v = min(1.0, max(0.0, v))
    return v * v * (3.0 - 2.0 * v)


def share(v):
    return min(1.0, max(0.0, v))


def kept(advance, *start, long=2.45, dt=1e-4):
    """Runs a motion once (`advance(dt, *state)` gives the next state) and gives back state(seconds since the blow)."""
    state, rows = tuple(start), []
    for k in range(int(long / dt)):
        if k % 10 == 0:
            rows.append(state)
        state = advance(dt, *state)
    rows = np.array(rows)

    def at(s):
        k = min(len(rows) - 1.001, max(0.0, s) / (10 * dt))
        i = int(k)
        return [float(v) for v in rows[i] * (1 - k + i) + rows[i + 1] * (k - i)]
    return at


class Kept(real_traps.Made):
    """The same pieces; beside them stands with which words each was asked for, so that what belongs together can be moved together."""

    def __init__(self, seed):
        super().__init__(seed)
        self.asked, self.deep, self.laid = [], 0, None


def _keep(name):
    real = getattr(real_traps.Made, name)
    words = list(inspect.signature(real).parameters)[1:]

    def ask(self, *given, **more):
        said = {"by": None, **dict(zip(words, given)), **more}
        if name == "rope":
            self.laid = shape.smooth(said["points"], said["step"], said.get("closed", False)) if said.get("step") else [Vector(p) for p in said["points"]]
        first, self.deep = len(self.items), self.deep + 1
        got = real(self, *given, **more)
        self.deep -= 1
        if not self.deep:
            self.asked.append(types.SimpleNamespace(kind=name, items=self.items[first:], laid=self.laid, **said))
        return got
    return ask


for _name in ("board", "beam", "pole", "nail", "bolt", "solid", "block", "sweep", "strap", "rod", "hoop", "rope", "eye", "wound", "coil"):
    setattr(Kept, _name, _keep(_name))


def tint(item, colour, much=1.0):
    item.color = (*[min(1.0, v * much) for v in colour], 1.0)


def paint(items, much=1.0):
    """Each piece in the colour of its stuff."""
    for item in items:
        name = item.data.materials[0].name if item.data.materials else ""
        tint(item, next((c for key, c in COLOURS.items() if key in name), (0.3, 0.3, 0.3)), much)


def solid(name, made, colour):
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    item = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(item)
    tint(item, COLOURS[colour])
    return item


class Tube:
    """A rope that is laid anew for each picture."""

    def __init__(self, count, thick=0.028, sides=6, closed=False, colour="pier_rope"):
        self.count, self.thick, self.sides, self.closed = count, thick, sides, closed
        faces = [(k * sides + i, k * sides + (i + 1) % sides, (k + 1) % count * sides + (i + 1) % sides, (k + 1) % count * sides + i) for k in range(count - (0 if closed else 1)) for i in range(sides)]
        if not closed:
            faces += [tuple(range(sides))[::-1], tuple((count - 1) * sides + i for i in range(sides))]
        mesh = bpy.data.meshes.new("rope")
        mesh.from_pydata([(0.0, 0.0, 0.0)] * (count * sides), [], faces)
        self.item = bpy.data.objects.new("rope", mesh)
        bpy.context.scene.collection.objects.link(self.item)
        tint(self.item, COLOURS[colour])

    def lay(self, points):
        p = np.array([tuple(q) for q in points], dtype=float)
        if len(p) != self.count:
            p = even(p, self.count)
        way = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if self.closed else np.gradient(p, axis=0)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        side, rings = np.array(Vector(way[0]).orthogonal().normalized()), []
        for k in range(self.count):                                                           # carried along without a twist of its own
            side = side - way[k] * side.dot(way[k])
            side /= max(np.linalg.norm(side), 1e-9)
            over = np.cross(way[k], side)
            rings.append([p[k] + (side * math.cos(math.tau * i / self.sides) + over * math.sin(math.tau * i / self.sides)) * self.thick / 2 for i in range(self.sides)])
        self.item.data.vertices.foreach_set("co", np.array(rings, dtype=np.float32).ravel())
        self.item.data.update()


# ------------------------------------------------------------------------------------------------ what is loose
class Web:
    """Points that fall, links that hold them, walls that push them."""

    def __init__(self):
        self.p, self.q, self.v, self.free, self.r, self.keep, self.links, self.led, self.walls, self.now = [], [], [], [], [], [], [], {}, [], 0.0

    def point(self, spot, r=0.0, free=1.0, keep=0.9994):
        """`keep`: how much of its speed is left after one step: the air, and in a rope its own stiffness."""
        self.p.append([float(v) for v in spot])
        self.q.append(list(self.p[-1]))
        self.v.append([0.0, 0.0, 0.0])
        self.free.append(free)
        self.r.append(r)
        self.keep.append(keep)
        return len(self.p) - 1

    def link(self, a, b, kind=0, long=None, firm=1.0):
        """`kind` 0: a rod; 1: a rope, never longer than `long`; -1: never shorter."""
        self.links.append([a, b, math.dist(self.p[a], self.p[b]) if long is None else long, kind, firm])

    def line(self, path, count, r=0.013):
        """A rope of `count` points along a path. Gives back the numbers of its points."""
        got = [self.point(p, r, 1.0, 0.993) for p in even(path, count)]
        for a, b in zip(got, got[1:]):
            self.link(a, b, 1)
        for a, b in zip(got, got[2:]):
            self.link(a, b, -1, 0.35 * math.dist(self.p[a], self.p[b]) + 0.01, 0.3)           # it does not fold back on itself
        return got

    def step(self, dt, rounds=8):
        """`led`: points that go where something takes them, {number: place(seconds)}; `walls`: (their points, touch(x, y, z, r, seconds))."""
        self.now += dt
        p, q, v, free = self.p, self.q, self.v, self.free
        for i in range(len(p)):
            x, w = p[i], v[i]
            q[i][:] = x
            if i in self.led:
                x[:] = self.led[i](self.now)
            elif free[i]:
                w[2] -= G * dt
                x[0] += w[0] * dt
                x[1] += w[1] * dt
                x[2] += w[2] * dt
        for _k in range(rounds):
            for a, b, long, kind, firm in self.links:
                pa, pb = p[a], p[b]
                x, y, z = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
                d = x * x + y * y + z * z
                if (kind == 1 and d <= long * long) or (kind == -1 and d >= long * long):
                    continue
                fa, fb = (0.0 if a in self.led else free[a]), (0.0 if b in self.led else free[b])
                if fa + fb == 0.0:
                    continue
                d = math.sqrt(d) or 1e-9
                much = firm * (d - long) / d / (fa + fb)
                ka, kb = much * fa, much * fb
                pa[0] += x * ka
                pa[1] += y * ka
                pa[2] += z * ka
                pb[0] -= x * kb
                pb[1] -= y * kb
                pb[2] -= z * kb
            for who, touch in self.walls:
                for i in who:
                    if not free[i] or i in self.led:
                        continue
                    x = p[i]
                    hit = touch(x[0], x[1], x[2], self.r[i], self.now)
                    if hit:
                        (a, b, c), deep, (va, vb, vc), rub = hit
                        x[0] += a * deep
                        x[1] += b * deep
                        x[2] += c * deep
                        old = q[i]
                        ma, mb, mc = x[0] - old[0] - va * dt, x[1] - old[1] - vb * dt, x[2] - old[2] - vc * dt
                        s = ma * a + mb * b + mc * c
                        ma, mb, mc = ma - s * a, mb - s * b, mc - s * c
                        s = math.sqrt(ma * ma + mb * mb + mc * mc)
                        if s > 1e-9:
                            s = min(1.0, rub * deep / s)
                            x[0] -= ma * s
                            x[1] -= mb * s
                            x[2] -= mc * s
        for i in range(len(p)):
            x, o, w = p[i], q[i], v[i]
            if i in self.led:
                w[0], w[1], w[2] = (x[0] - o[0]) / dt, (x[1] - o[1]) / dt, (x[2] - o[2]) / dt
            elif free[i]:
                a, b, c = (x[0] - o[0]) / dt - w[0], (x[1] - o[1]) / dt - w[1], (x[2] - o[2]) / dt - w[2]
                d = math.sqrt(a * a + b * b + c * c)
                d = 1.4 / d if d > 1.4 else 1.0                                               # a blow changes its speed by 1.4 m/s in one step at most: nothing is catapulted
                k = self.keep[i]
                w[0], w[1], w[2] = (w[0] + a * d) * k, (w[1] + b * d) * k, (w[2] + c * d) * k


class Figure:
    """A grown person in plain gray pieces, 1.74 m, with joints and no strength."""
    HEAD, CHEST, BELLY, LS, RS, LH, RH, LE, RE, LW, RW, LK, RK, LF, RF = range(15)
    SPOTS = [((0, 0, 1.63), .10), ((0, 0, 1.34), .11), ((0, 0, .98), .11), ((-.17, 0, 1.43), .06), ((.17, 0, 1.43), .06), ((-.10, 0, .91), .07), ((.10, 0, .91), .07),
             ((-.245, .01, 1.15), .045), ((.245, .01, 1.15), .045), ((-.265, -.06, .88), .04), ((.265, -.06, .88), .04), ((-.105, -.02, .49), .055), ((.105, -.02, .49), .055),
             ((-.115, 0, .055), .055), ((.115, 0, .055), .055)]
    WEIGHTS = (.9, 2.2, 2.6, .8, .8, 1.6, 1.6, .4, .4, .3, .3, 1.4, 1.4, .6, .6)              # its middle is 0.95 m up, as in a real one
    RODS = [(1, 2), (1, 3), (1, 4), (3, 4), (2, 5), (2, 6), (5, 6), (3, 5), (4, 6), (3, 6), (4, 5), (1, 5), (1, 6), (2, 3), (2, 4), (0, 1), (0, 3), (0, 4), (3, 7), (7, 9), (4, 8), (8, 10),
            (5, 11), (11, 13), (6, 12), (12, 14)]
    APART = [(3, 9, .28), (4, 10, .28), (5, 13, .45), (6, 14, .45), (11, 12, .13), (13, 14, .12), (0, 2, .52), (1, 7, .20), (1, 8, .20), (1, 11, .42), (1, 12, .42), (2, 9, .16), (2, 10, .16), (0, 11, .60), (0, 12, .60)]
    STIFF = [(5, 13), (6, 14), (3, 9), (4, 10), (1, 11), (1, 12), (0, 2), (13, 14)]            # it bends, but not like a rag
    LIMBS = [(3, 7, .048, .040), (7, 9, .040, .034), (4, 8, .048, .040), (8, 10, .040, .034), (5, 11, .078, .058), (11, 13, .056, .044), (6, 12, .078, .058), (12, 14, .056, .044)]

    LOW = [(0, -.46, .60), (0, -.12, .52), (0, .22, .50), (-.15, -.22, .53), (.15, -.22, .53), (-.10, .32, .47), (.10, .32, .47), (-.21, -.22, .28), (.21, -.22, .28), (-.21, -.30, .045),
           (.21, -.30, .045), (-.12, .28, .06), (.12, .28, .06), (-.12, .66, .055), (.12, .66, .055)]

    def __init__(self, web, x, y, turn=0.0, low=False):
        """`low`: on hands and knees and 0.70 m high, as the hatchlings are (only for the count)."""
        self.web, self.awake = web, False
        place = move(x, y, 0.0) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        self.at = [web.point(place @ Vector(self.LOW[k] if low else spot), r, 0.0) for k, (spot, r) in enumerate(self.SPOTS)]
        for a, b in self.RODS:
            web.link(self.at[a], self.at[b])
        for a, b, long in () if low else self.APART:
            web.link(self.at[a], self.at[b], -1, long)
        for a, b in self.STIFF:
            web.link(self.at[a], self.at[b], 0, None, 0.012)
        rod = lambda low, high: shape.cone(low, high, 1.0, 10)
        self.limbs = [solid("figure", rod(low, high), "figure") for _a, _b, low, high in self.LIMBS]
        self.neck, self.head, self.body = solid("figure", rod(.055, .050), "figure"), solid("figure", shape.lathe([(.001, -.125), (.062, -.095), (.088, -.02), (.092, .05), (.066, .10), (.001, .122)], 12), "figure"), \
            solid("figure", shape.solid([[Vector((x_ * w, y_ * t, z)) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, t, z in ((.15, .085, -.40), (.17, .10, -.30), (.165, .10, -.08), (.205, .11, .16), (.17, .085, .235))]), "figure")
        self.feet = [solid("figure", shape.solid([[Vector((x_ * w, y_, z)) for x_, y_ in ((-1, -.16), (1, -.16), (1, .07), (-1, .07))] for w, z in ((.045, -.055), (.035, .02))]), "figure") for _k in range(2)]

    def wake(self):
        if not self.awake:
            self.awake = True
            for i, much in zip(self.at, self.WEIGHTS):
                self.web.free[i] = 1.0 / much

    def spot(self, k):
        return Vector(self.web.p[self.at[k]])

    def lay(self):
        s = self.spot
        for item, (a, b, _l, _h) in zip(self.limbs, self.LIMBS):
            item.matrix_world = standing(s(a), s(b)) @ Matrix.Diagonal((1, 1, (s(b) - s(a)).length, 1)) @ move(0, 0, -0.5)
        up, right = (s(1) - s(2)).normalized(), (s(4) - s(3)).normalized()
        out = up.cross(right).normalized()
        frame = Matrix((right, out, right.cross(out))).transposed().to_4x4()
        self.body.matrix_world = move(*(s(1) - Vector((0, 0, 0)))) @ frame
        nod = (s(0) - s(1)).normalized()
        side = (right - nod * right.dot(nod)).normalized()
        frame = Matrix((side, nod.cross(side), nod)).transposed().to_4x4()
        self.head.matrix_world = move(*s(0)) @ frame
        self.neck.matrix_world = standing(s(1) + (s(0) - s(1)) * 0.45, s(0)) @ Matrix.Diagonal((1, 1, (s(0) - s(1)).length * 0.5, 1)) @ move(0, 0, -0.5)
        for item, knee, foot in zip(self.feet, (11, 12), (13, 14)):
            up = (s(knee) - s(foot)).normalized()
            side = (right - up * right.dot(up)).normalized()
            item.matrix_world = move(*s(foot)) @ Matrix((side, up.cross(side), up)).transposed().to_4x4()
        dim = max(0.05, min(1.0, 1.0 + (s(2).z + 0.5) / 7.0))                                 # it goes down into the dark
        for item in (*self.limbs, self.neck, self.head, self.body, *self.feet):
            tint(item, COLOURS["figure"], dim)


# ------------------------------------------------------------------------------------------------ the bridge, the eye, the hammer
def bridge(own):
    """The sections before, behind and (for the swing-beams) under the trap: boards, posts and rails, darker than the trap."""
    m = Kept(5)
    for section, seats in ((-1, SEATS[3:]), (1, SEATS), (2, SEATS)) + (((0, SEATS),) if own else ()):
        for k, y in enumerate(seats):
            m.board(3 * k + section + 2, 5.0, 0.49, 0.08, move(0.0, y + 5.0 * section, -0.04), triangles=90)
    for s in (-1.0, 1.0):
        for a, b in ((-5.0, -0.01), (0.0, 5.0), (5.01, 14.9)):
            m.beam((s * 2.375, a, -0.23), (s * 2.375, b, -0.23), 0.25, 0.30, int(s > 0), "beam", triangles=60)
        for y in (-0.05, 0.05, 4.95, 5.05, 9.95, 10.05):
            m.beam((s * POST, y, -0.30), (s * POST, y, 1.10), 0.10, 0.10, 2, "beam", (1.0, 0.0, 0.0), 60)
        for a, b in ((-4.95, 0.0), (0.0, 5.0), (5.0, 10.0), (10.0, 14.9)):
            m.rope([(s * POST, a + (b - a) * k / 12, 1.0 - 0.10 * math.sin(math.pi * k / 12)) for k in range(13)], 0.062)
    paint(m.items, 0.34 if own else 0.50)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HERE / "work" / "real_branch_a.glb"))              # the pole on which a lantern may hang: it stays
    for item in set(bpy.data.objects) - before:
        if item.parent is None:
            item.matrix_world = move(2.375, 2.5, BEAM) @ item.matrix_world
        if item.type == "MESH":
            tint(item, COLOURS["pier_pole"], 0.40)


class Hammer:
    """The game's hammer: raised, down on the spot, and away. `face`: which way it strikes, `head`: from the hand to the head."""

    def __init__(self, spot, face, head, up=66.0, away=(0.55, -1.0, -0.25)):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(HERE / "out" / "hammer_d.glb"))
        self.items = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
        for item in list(self.items):                                                         # one piece for each stuff, so that each has its colour
            item.data.transform(item.matrix_world)
            item.parent, item.matrix_world = None, Matrix()
            bpy.context.view_layer.objects.active = item
            bpy.ops.object.select_all(action="DESELECT")
            item.select_set(True)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.separate(type="MATERIAL")
            bpy.ops.object.mode_set(mode="OBJECT")
        self.items = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
        for item in self.items:
            name = item.data.materials[item.data.polygons[0].material_index].name
            tint(item, next((c for key, c in COLOURS.items() if key in name), COLOURS["hammer"]))
        face = Vector(face).normalized()
        head = Vector(head)
        head = (head - face * head.dot(face)).normalized()
        turn = Matrix((face.cross(head), face, head)).transposed().to_4x4()
        self.spot, self.head, self.axis, self.up, self.away = Vector(spot), head, face.cross(head), up, Vector(away)
        self.down = turn @ move(0.0, -0.0675, -0.218)                                         # its striking face at the origin

    def lay(self, s, sunk=Vector()):
        """`s`: seconds since the blow; `sunk`: how far what it struck has gone."""
        turn = self.up * (1.0 - share((s + 0.30) / 0.30) ** 2.2) if s < 0 else 46.0 * soft((s - 0.12) / 0.38)
        pivot = self.spot - self.head * 0.80
        at = move(*(pivot + sunk + self.away * soft((s - 0.14) / 0.42))) @ Matrix.Rotation(math.radians(turn), 4, self.axis) @ move(*(self.head * 0.80)) @ self.down
        for item in self.items:
            item.matrix_world = at


class Stage:
    """One film: the trap's pieces, what moves them, what is loose, the eye."""

    def __init__(self, seed):
        real_traps.fresh(seed)
        self.made, self.web, self.moving, self.every, self.figures, self.step = Kept(seed), Web(), [], [], [], []
        self.gone, self.low = set(), None

    def group(self, items, how):
        """`how(seconds since the blow)` gives the move that takes these pieces from where they were built to where they are now."""
        self.moving.append((list(items), how))

    def drop(self, items):
        """Takes pieces out that are drawn in another way."""
        for item in items:
            self.gone.add(item.name)
            item.hide_render = True

    def figure(self, x, y, turn, low=False):
        self.figures.append(Figure(self.web, x, y, turn, low))
        return self.figures[-1]

    def rope(self, numbers, thick=0.028, sides=6):
        """Draws a loose rope of the web."""
        tube = Tube(len(numbers), thick, sides)
        self.every.append(lambda s: tube.lay([self.web.p[i] for i in numbers]))

    def path(self, how, count, thick=0.028, sides=6):
        """Draws a rope along `how(seconds)`."""
        tube = Tube(count, thick, sides)
        self.every.append(lambda s: tube.lay(how(s)))

    def draw(self, name, eye, at, pictures=None):
        scene = bpy.context.scene
        paint(self.made.items, 1.45 if name.startswith("sweep") else 1.0)
        r, look = scene.render, scene.display.shading
        r.engine, r.film_transparent, r.resolution_x, r.resolution_y, r.resolution_percentage = "BLENDER_WORKBENCH", False, *SIZE, 100
        r.image_settings.file_format = "PNG"
        look.light, look.color_type, look.show_cavity, look.cavity_type, look.show_object_outline = "STUDIO", "OBJECT", True, "BOTH", True
        look.object_outline_color = (0.0, 0.0, 0.0)
        look.background_type, look.background_color = "VIEWPORT", (0.006, 0.007, 0.010)
        scene.view_settings.view_transform = "Standard"
        camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.location, camera.rotation_euler = eye, (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        camera.data.sensor_fit, camera.data.angle, camera.data.clip_start = "VERTICAL", math.radians(75.0), 0.02
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        dt = 1.0 / FPS / 24
        for k in range(COUNT):
            s = k / FPS - BLOW
            while self.web.now + dt <= s:
                for do in self.step:
                    do(self.web.now)
                self.web.step(dt)
            if pictures and k not in pictures:
                continue
            for items, how in self.moving:
                where = how(max(0.0, s))
                for item in items:
                    item.matrix_world = where
            for do in self.every:
                do(s)
            for one in self.figures:
                one.lay()
            r.filepath = str(folder / ("%04d.png" % k))
            bpy.ops.render.render(write_still=True)
        print("moves: %s, %d pictures" % (folder, len(pictures or range(COUNT))), flush=True)


def seen_by(objects):
    """Where pieces stand together: their moves, in the order in which they were first used."""
    order = []
    for note in objects:
        if note.by is not None and not any(note.by is one for one in order):
            order.append(note.by)
    return order


TRAP_EYE = ((0.15, -1.05, 1.6), (0.0, 1.5, -0.10))
SWEEP_EYE = ((0.0, -2.15, 1.6), (-0.04, 2.0, 0.66))


# ------------------------------------------------------------------------------------------------ A: the tipping floor
def trap_a(s, only):
    m, web = s.made, s.web
    look_trapdoor.tipping(m, "ready")
    arm, axle, stop = 0.36, -0.04, math.radians(76.0)
    turning = 0.02137 + 0.146 ** 2                                                            # a plank's laziness about its axle, for each kg

    def fall(dt, th, w):
        w += G * 0.146 * math.cos(th) / turning * dt
        th += w * dt
        return (stop, -0.22 * w) if th > stop and w > 0 else (th, w)
    tilt = kept(fall, 0.0, 0.0)
    run = lambda t: arm * math.sin(tilt(t)[0])
    sink = lambda t: arm * (math.cos(tilt(t)[0]) - 1.0)
    own = [1.0 + random.Random(k).uniform(-0.025, 0.025) for k in range(8)]

    notes, boards = m.asked, [n for n in m.asked if n.kind == "board"]
    moves = seen_by([n for n in notes if n.kind != "board"])                                  # 0 to 7 the planks' irons, 8 and 9 the two pulleys, 10 the peg
    for k, n in enumerate(boards):
        k = max(0, k - 2)                                                                     # the first plank is three pieces, round the peg's block
        n.with_ = k
    for k in range(8):
        items = [i for n in boards if n.with_ == k for i in n.items] + [i for n in notes if n.by is moves[k] for i in n.items]
        s.group(items, lambda t, k=k: turned("X", -math.degrees(tilt(t)[0]) * own[k], (0.0, SEATS[k] - 0.146, axle)))
    pole = lambda t: move(0.0, run(t), sink(t))
    fixed, there = Vector((-2.408, 0.245, 0.18)), Vector((-2.398, 1.17, axle + arm - 0.03))
    ropes = [n for n in notes if n.kind == "rope"]                                            # three of the tackle, its two strops, the line, (in "ready" no more)
    lash = [n for n in notes if n.kind == "wound"][1]
    s.group([i for n in notes if n.kind == "pole" for i in n.items] + lash.items + ropes[4].items, pole)
    s.group([i for n in notes if n.by is moves[9] for i in n.items], pole)
    s.group([i for n in notes if n.by is moves[10] for i in n.items], lambda t: move(0.0, 0.0, -0.158 * share(t / 0.04)))
    s.drop([i for n in ropes[:3] + ropes[5:6] for i in n.items])
    for x, z in ((-0.020, 0.012), (0.020, 0.016), (0.002, -0.020)):                           # the tackle runs out
        off = Vector((x, 0.0, z))

        def strand(t, off=off):
            end = there + Vector((0.0, run(t), sink(t)))
            way = (end - fixed).normalized() * 0.055
            return [fixed + way + off, end - way + off]
        s.path(strand, 2, 0.021, 5)
    corner = [(-2.405, 0.165, 0.175), (-2.36, 0.075, 0.165)]
    line = [even([*corner, (-2.25, 0.040, 0.156), (-0.072, 0.053, 0.094)], 40), even([*corner, (-2.22, 0.045, 0.06), (-1.98, 0.030, -0.03), (-1.72, 0.033, -0.083), (-1.49, 0.030, -0.085)], 40)]
    out = lambda t: run(t) / (arm * math.sin(stop))
    s.path(lambda t: line[0] * (1 - out(t)) + line[1] * out(t), 40, 0.030)
    loop, coil = next(n for n in notes if n.kind == "eye"), next(n for n in notes if n.kind == "coil")
    a, b = Vector((-0.011, 0.055, 0.094)), Vector((-1.42, 0.034, -0.078))
    ring = lambda t: a.lerp(b, out(t)) + Vector((0.0, 0.0, 0.05 * math.sin(math.pi * out(t))))
    s.group(loop.items, lambda t: move(*ring(t)) @ Matrix.Rotation(math.radians(-16.0 * out(t)), 4, "X") @ Matrix.Diagonal((1.0, 1.0 - 0.28 * out(t), 1.0, 1.0)) @ move(*-a))
    s.drop(coil.items)
    slack = web.line(coil.laid, 72)                                                           # the coil runs after the loop
    web.led[slack[0]] = lambda t: ring(t) + Vector((0.061, 0.0, 0.0))
    web.free[slack[-1]] = 0.0
    s.rope(slack, 0.025)

    def on_plank(x, y, z, r, t):                                                              # the first plank's upper side
        th, w = tilt(t)
        c, d = math.cos(th), math.sin(th)
        a, b = y - (SEATS[0] - 0.146), z - axle
        along, over = a * c - b * d, a * d + b * c
        if -0.10 < along < 0.39 and -0.03 < over < 0.04 + r and abs(x) < 2.2:
            return (0.0, d, c), 0.04 + r - over, (0.0, w * (-along * d + over * c), w * (-along * c - over * d)), 0.3
        return None
    web.walls.append((slack, on_plank))

    def floor(x, y, z, r, t):
        th, w = tilt(t)
        c, d = math.cos(th), math.sin(th)
        for k in range(8):
            a, b = y - (SEATS[k] - 0.146), z - axle
            along, over = a * c - b * d, a * d + b * c                                        # from the axle along the plank, and up from its middle
            if -0.10 - 0.4 * r < along < 0.392 + 0.4 * r and -(0.04 + r) < over < 0.04 + r and abs(x) < 2.2:
                sign = 1.0 if over > 0 else -1.0
                return (0.0, d * sign, c * sign), 0.04 + r - abs(over), (0.0, w * (-along * d + over * c), w * (-along * c - over * d)), 0.45
        return None
    for one in (s.figure(0.34, 2.23, 12.0), s.figure(-0.92, 3.49, -28.0)):
        web.walls.append((one.at, floor))
    s.step.append(lambda t: [one.wake() for one in s.figures])
    hammer = Hammer((0.0, 0.055, 0.247), (0, 0, -1), (-0.30, 0.95, 0.0))
    s.every.append(lambda t: hammer.lay(t, Vector((0.0, 0.0, -0.158 * share(t / 0.04)))))
    bridge(False)
    s.draw("trap_a", *TRAP_EYE, only)


# ------------------------------------------------------------------------------------------------ B: the split floor
def trap_b(s, only):
    m, web = s.made, s.web
    look_trapdoor.split(m, "ready")

    def fall(dt, th, w, hard):
        w += G * 1.1 * math.cos(th) / (2.2 ** 2 / 3.0) * dt
        th += w * dt
        return (hard, -0.24 * w, hard) if th > hard and w > 0 else (th, w, hard)
    chance = random.Random(4)
    folds = [kept(fall, 0.0, 0.0, math.radians(chance.uniform(84.0, 88.5))) for _k in range(16)]
    middle = kept(fall, 0.0, 0.0, math.radians(87.0))
    low0 = -0.138
    leave = 0.30                                                                              # so long the free ends lie on the bearers

    def sinking(dt, z, v, t):
        t += dt
        if t < leave:
            new = low0 - 2.2 * math.sin(middle(t)[0])
            return new, (new - z) / dt, t
        v -= G * dt
        z += v * dt
        return (-2.25, -0.18 * v, t) if z < -2.25 and v < 0 else (z, v, t)
    low = kept(sinking, low0, 0.0, 0.0)

    notes, boards = m.asked, [n for n in m.asked if n.kind == "board"]
    moves = seen_by([n for n in notes if n.kind != "board"])
    for n in range(16):
        k, side = n // 2, (-1.0, 1.0)[n % 2]
        items = [*boards[n].items] + [i for one in notes if one.by is moves[n] for i in one.items]
        s.group(items, lambda t, n=n, k=k, side=side: turned("Y", -side * math.degrees(folds[n](t)[0]), (side * 2.226, SEATS[k], -0.090)))
    beams = [n for n in notes if n.kind == "beam"][:2]
    s.group([i for n in beams for i in n.items], lambda t: move(0.0, 0.0, low(t)[0] - low0))
    ropes = [n for n in notes if n.kind == "rope"]
    s.drop([i for n in ropes[:4] for i in n.items])
    off = lambda t: share(t / 0.05)                                                           # the ring is knocked along the hook
    open_ = lambda t: soft((t - 0.03) / 0.10)
    for side in (-1.0, 1.0):
        x = side * 0.085

        def under(t, x=x):
            z = low(t)[0]
            return [(x, 4.965, -0.02), (x, 4.955, -0.12), (x, 4.925, z - 0.02), (x, 4.88, z - 0.068), (x, 0.15, z - 0.068), (x, 0.092, z - 0.03), (x, 0.076, z + 0.05), (x, 0.074, -0.03),
                    (x + 0.012, 0.062, 0.006), (x + 0.05, 0.048, 0.016), (0.20, 0.034 + 0.012 * side, 0.030 + 0.012 * side)]
        s.path(under, 11, 0.027, 5)
    pivot = (0.236, 0.033, 0.038)
    s.group([i for n in notes if n.by is moves[16] for i in n.items], lambda t: turned("Y", -172.0 * open_(t), pivot))
    ring = next(n for n in notes if n.kind == "hoop" and n.items[0].data.materials[0].name.startswith("iron_bright"))
    at = lambda x, up: Vector((0.236 + (x - 0.236) * 1.4, 0.033, 0.038 + up * 1.4))
    s.group(ring.items, lambda t: move(*(at(0.480, 0.022).lerp(at(0.615, 0.004), off(t)))) @ Matrix.Rotation(math.radians(34.0 * off(t)), 4, "Y") @ move(*-at(0.480, 0.022)))
    drawn = lambda t: 2.0 * (low0 - low(t)[0])                                                # so much rope each bearer has pulled down: it lies in a bight
    eyes, edge = [n for n in notes if n.kind == "eye"], Vector((0.10, 0.070, 0.014))
    for n, side in zip(eyes, (-1.0, 1.0)):
        start, over = Vector(n.spot), edge + Vector((side * 0.030, 0.0, 0.0))

        def loop(t, start=start, over=over):
            far, run = (over - start).length, drawn(t)
            u = share(run / far)
            spot = start.lerp(over, u) + Vector((0.0, 0.0, 0.035 * math.sin(math.pi * u) - max(0.0, run - far)))
            return move(*spot) @ Matrix.Rotation(math.radians(85.0 * share(run / far - 0.6)), 4, "X") @ move(*-start)
        s.group(n.items, loop)
    coil = next(n for n in notes if n.kind == "coil")
    s.drop(coil.items)
    slack = web.line(coil.laid, 84)
    web.led[slack[0]] = lambda t: Vector(coil.laid[0]).lerp(edge, share(drawn(t) / 0.16))
    web.free[slack[-1]] = 0.0
    loose = list(web.links)
    lengths = [k[2] for k in loose]
    whole, left = shape_length(coil.laid), 1.03 * (edge - Vector(coil.laid[-1])).length

    def run_out(t):
        much = 1.0 - (1.0 - left / whole) * share((drawn(t) - 0.16) / 4.0)
        for one, long in zip(loose, lengths):
            one[2] = long * much
    s.step.append(run_out)
    s.rope(slack, 0.026)

    def on_leaf(x, y, z, r, t):                                                               # the first right half, and the sill before it
        if y < 0.057 + r:
            return ((0.0, 0.0, 1.0), r - 0.003 - z, (0.0, 0.0, 0.0), 0.3) if -0.05 < z < r - 0.003 else None
        f, w = folds[1](t)[:2]
        c, d = math.cos(f), math.sin(f)
        a, b = x - 2.226, z + 0.090
        along, over = -a * c - b * d, -a * d + b * c
        if 0.0 < along < 2.2 and y < 0.60 and 0.03 < over < 0.09 + r:
            return (-d, 0.0, c), 0.09 + r - over, (w * (along * d - over * c), 0.0, w * (-along * c - over * d)), 0.3
        return None
    web.walls.append((slack, on_leaf))

    def floor(x, y, z, r, t):
        side = 1.0 if x > 0 else -1.0
        f, w, _hard = middle(t)
        c, d = math.cos(f), math.sin(f)
        a, b = x - side * 2.226, z + 0.090
        along, over = -side * a * c - b * d, -side * a * d + b * c                            # from the hinge inward, and up from it
        if 0.0 < along < 2.2 + 0.5 * r and -0.16 < over - 0.09 < r and -0.1 < y < 5.1:
            return (-side * d, 0.0, c), r - over + 0.09, (w * (along * side * d - over * side * c), 0.0, w * (-along * c - over * d)), 0.40
        return None
    for one in (s.figure(0.05, 2.23, 8.0), s.figure(-1.25, 3.45, -30.0)):
        web.walls.append((one.at, floor))
    s.step.append(lambda t: [one.wake() for one in s.figures])
    hammer = Hammer(at(0.480, 0.022) + Vector((-0.03, 0.0, 0.01)), (1, 0, 0), (0.0, 0.62, -0.78), 58.0)
    s.every.append(lambda t: hammer.lay(t, Vector((0.18 * off(t), 0.0, 0.0))))
    bridge(False)
    s.draw("trap_b", *TRAP_EYE, only)


# ------------------------------------------------------------------------------------------------ C: the strung planks
def trap_c(s, only):
    m, web = s.made, s.web
    look_trapdoor.strung(m, "ready")
    axis, r, lazy, load = 2.135, 0.102, 1.25, 8 * 4.21 * 20.0 / 2                             # a ledge with its lever: kg m2; the planks lie with 337 kg on each
    lets_go, rest = math.radians(73.0), math.radians(88.0)

    def turn(dt, th, w, z, v):
        c, d = math.cos(th), math.sin(th)
        if th < lets_go:                                                                      # the planks lie on the ledge's inner edge and press it down
            w += (load * G * r * c + load * r * r * c * d * w * w) / (lazy + load * r * r * c * c) * dt
            th += w * dt
            return th, w, -r * math.sin(th), -r * math.cos(th) * w
        w += (0.0 if th < rest else 0.0) * dt
        th += w * dt
        if th > rest and w > 0:
            th, w = rest, -0.10 * w
        v -= G * dt
        return th, w, z + v * dt, v
    ledge = kept(turn, 0.0, 0.0, 0.0, 0.0)
    free_after = next(k * 1e-3 for k in range(1000) if ledge(k * 1e-3)[0] >= lets_go)
    print("moves: the ledge lets go after %.2f s; the floor is %.2f m lower after 0.1 s, %.2f m after 0.2 s, %.2f m after 0.3 s" % (free_after, *(-ledge(t)[2] for t in (0.1, 0.2, 0.3))))

    notes, boards = m.asked, [n for n in m.asked if n.kind == "board"]
    moves = seen_by([n for n in notes if n.kind != "board"])                                  # 0 and 1 the ledges with their levers, 2 the toggle
    lashes = [n for n in notes if n.kind == "wound"]
    for k, side in enumerate((-1.0, 1.0)):
        s.group([i for n in notes if n.by is moves[k] for i in n.items] + lashes[k].items, lambda t, side=side: turned("Y", -side * math.degrees(ledge(t)[0]), (side * axis, 0.0, BEAM)))
    # the planks: four points each, where the two ropes go through them
    hole, wide = 0.185, 1.32
    corners, frames = [], []
    chance = random.Random(8)
    for k, y in enumerate(SEATS):
        four = [web.point((x, y + e, -0.04), 0.0, 0.25) for x in (-wide, wide) for e in (-hole, hole)]
        for a in range(4):
            for b in range(a):
                web.link(four[a], four[b])
        corners.append(four)
    for k in range(7):
        for i in (0, 2):
            web.link(corners[k][i + 1], corners[k + 1][i], 1, 0.262)
    for i, x in ((0, -wide), (2, wide)):
        web.link(corners[7][i + 1], web.point((x, 4.965, -0.04), 0.0, 0.0), 1, 0.30)
    held = [i for four in corners for i in four]
    for i in held:
        spot = tuple(web.p[i])
        web.led[i] = lambda t, spot=spot: (spot[0], spot[1], spot[2] + ledge(t)[2])

    def let_go(t):
        if t >= free_after and held[0] in web.led:
            for i in held:
                del web.led[i]
                web.v[i][0] += chance.uniform(-0.04, 0.04)
                web.v[i][2] += chance.uniform(-0.10, 0.10)
    s.step.append(let_go)

    def frame(k):
        a, b, c, d = [Vector(web.p[i]) for i in corners[k]]
        x, y = ((c + d) - (a + b)).normalized(), ((b + d) - (a + c)).normalized()
        z = x.cross(y).normalized()
        made = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        made.translation = (a + b + c + d) / 4
        return made
    for k, n in enumerate(boards):
        s.group(n.items, lambda t, k=k: frame(k) @ move(0.0, -SEATS[k], 0.04))
    ropes, coils = [n for n in notes if n.kind == "rope"], [n for n in notes if n.kind == "coil"]
    s.drop([i for n in ropes + coils for i in n.items])
    for side, n in zip((-1.0, 1.0), coils):
        x = side * wide

        def through(t, x=x):
            path = [(x, 4.965, -0.03), (x, 4.945, -0.09)]
            for k in range(7, -1, -1):
                here = frame(k)
                path += [here @ Vector((x, a, b)) for a, b in ((0.185, -0.075), (0.168, 0.030), (0.140, 0.053), (0.0, 0.054), (-0.140, 0.053), (-0.168, 0.030), (-0.185, -0.075))]
            return path
        s.path(through, 58, 0.030, 5)
        slack = web.line([(x, SEATS[0] - 0.185, -0.115), (x, 0.078, -0.060), (x, 0.060, 0.004), *n.laid], 84)
        web.led[slack[0]] = lambda t, side=side: frame(0) @ Vector((side * wide, -0.185, -0.075))
        web.free[slack[-1]] = 0.0
        s.rope(slack, 0.028)
    # the ropes that held the levers run out through the rings
    eyes = [n for n in notes if n.kind == "eye"]
    head0 = Vector((axis, 0.030, 0.965))
    far = Vector((2.436, 0.030, 1.030))
    for side, z, n in ((-1.0, 0.040, eyes[0]), (1.0, 0.072, eyes[1])):
        def head(t, side=side):
            return turned("Y", -side * math.degrees(ledge(t)[0]), (side * axis, 0.0, BEAM)) @ Vector((side * axis, 0.030, 0.965))
        drawn = lambda t, head=head, side=side: (head(t) - Vector((side * 2.436, 0.030, 1.030))).length - (head0 - far).length

        def held_by(t, side=side, z=z, head=head, drawn=drawn):
            top, end, much = Vector((side * 2.436, 0.030, 1.030)), 0.053 + drawn(t) * 0.80, share(drawn(t) / 0.35)
            tail = [(side * (2.30 + (end - 2.30) * k / 9), 0.028 - 0.020 * much * math.sin(k * 1.3), (0.050 + (z - 0.050) * k / 9) * (1 - much) + much * (-0.03 - 0.05 * math.sin(math.pi * k / 9))) for k in range(1, 10)]
            return [head(t), top, (side * 2.428, 0.030, 0.96), (side * 2.426, 0.026, 0.080), (side * 2.36, 0.028, 0.052), *tail]
        s.path(held_by, 14, 0.030)
        start = Vector((side * 0.003, 0.027, z))
        s.group(n.items, lambda t, start=start, side=side, held_by=held_by: move(*(Vector(held_by(t)[-1]) - Vector((side * 0.050, 0.0, 0.0)))) @ Matrix.Rotation(math.radians(70.0 * soft(t / 0.2)), 4, "X") @ move(*-start))
    lies = move(0.09, 0.108, -0.36) @ Matrix.Rotation(math.radians(172.0), 4, "Y")

    def toggle(t):
        if t < 0.05:
            return move(0.0, 0.0, -0.17 * share(t / 0.04))
        u = soft((t - 0.05) / 0.30)
        place = Vector((0.0, 0.027, -0.17)).lerp(lies.translation, u)
        return move(*place) @ Matrix.Rotation(math.radians(172.0 * u), 4, "Y") @ move(0.0, -0.027, 0.0)
    s.group([i for n in notes if n.by is moves[2] for i in n.items], toggle)
    s.path(lambda t: [(0.14, 0.031, -0.184), (0.10, 0.045, -0.176), toggle(max(0.0, t)) @ Vector((0.0, 0.027, -0.012))], 3, 0.012, 4)

    now = {}

    def look(t):                                                                              # where the planks are, once for each step
        now["planks"] = [(web.p[f[0]], frame(k), (Vector(web.v[f[0]]) + Vector(web.v[f[3]])) / 2) for k, f in enumerate(corners)]
        now["planks"] = [(f.translation, f.col[1].xyz, f.col[2].xyz, v) for _p, f, v in now["planks"]]
    s.step.append(look)

    def floor(x, y, z, r, t):
        for c, u, n, v in now["planks"]:
            a, b, e = x - c.x, y - c.y, z - c.z
            if abs(b) + abs(e) > 0.6:
                continue
            along, over = a * u.x + b * u.y + e * u.z, a * n.x + b * n.y + e * n.z
            if abs(along) < 0.246 + 0.4 * r and abs(over) < 0.04 + r and abs(a) < 2.1:
                sign = 1.0 if over > 0 else -1.0
                return (n.x * sign, n.y * sign, n.z * sign), 0.04 + r - abs(over), (v.x, v.y, v.z), 0.45
        return None
    for one in (s.figure(0.34, 2.23, 12.0), s.figure(-0.92, 3.49, -28.0)):
        web.walls.append((one.at, floor))
    s.step.append(lambda t: [one.wake() for one in s.figures])
    hammer = Hammer((0.0, 0.027, 0.197), (0, 0, -1), (-0.30, 0.95, 0.0))
    s.every.append(lambda t: hammer.lay(t, Vector((0.0, 0.0, -0.17 * share(t / 0.04)))))
    bridge(False)
    s.draw("trap_c", *TRAP_EYE, only)


# ------------------------------------------------------------------------------------------------ the swing-beams: what all three have
def deck(x, y, z, r, t):
    if abs(x) < 2.5 and -0.12 < z < r and -5.0 < y < 14.9:
        return (0.0, 0.0, 1.0), r - z, (0.0, 0.0, 0.0), 0.5
    return None


def rail(x, y, z, r, t):
    """The right rail's rope, 1 m up. It gives: a grown body that runs into it with 3.5 m/s bends it out by almost half a metre."""
    out, up = x + r + 0.031 - POST, z - (1.0 - 0.10 * math.sin(math.pi * share(y / 5.0)))
    if 0.0 < out < 0.55 + r and abs(up) < r + 0.031 and 0.0 < y < 5.0:
        return (-1.0, 0.0, 0.0), out * 2.4e-5, (0.0, 0.0, 0.0), 0.3                           # a spring, 8 rounds a step: 7.9 a second
    return None


def cut_ropes(s, held_from, ends):
    """The two holding ropes: cut on the block, their outer halves stay on the post, the inner ones run after the timber. `held_from`: the number of the first rope that
    look_swingbeam.held laid; `ends`: where the timber takes each of them, place(seconds)."""
    ropes = [n for n in s.made.asked if n.kind == "rope"]
    pair = ropes[held_from:held_from + 2]
    s.drop([i for n in pair for i in n.items])
    for n, end, outer in zip(pair, ends, (4, 5)):                                             # so many points of each lie on the block and outside it
        inner, rest = n.laid[:-outer], n.laid[-outer - 1:]
        numbers = s.web.line(inner, max(18, int(shape_length(inner) / 0.085)))
        s.web.led[numbers[0]] = end
        for i in numbers[1:]:
            s.web.free[i] = 0.0
        s.web.walls.append((numbers, deck))
        s.rope(numbers, n.thick)
        s.path(lambda t, rest=rest: rest if t < 0 else [Vector(p) - Vector((0.0, 0.0, 0.0)) for p in rest[1:]], 12, n.thick)
        s.step.append(lambda t, numbers=numbers: [s.web.free.__setitem__(i, 1.0) for i in numbers[1:]] if s.web.free[numbers[-1]] == 0.0 else None)


def shape_length(path):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(path, path[1:]))


def in_the_way(s, touch):
    """Two figures: one in the middle of the deck, one near the right rail (for the count ten, all over the deck). They stand until the timber is there."""
    web, places = s.web, [(0.10, 1.62, 6.0), (1.55, 3.42, -20.0)]
    if s.low is not None:
        places = [(-1.2, 1.0, 0), (-0.8, 2.0, 30), (-0.4, 3.3, -40), (0.0, 4.0, 90), (0.3, 1.2, 180), (0.7, 2.1, 10), (1.1, 3.2, -90), (1.5, 4.1, 150), (1.9, 1.3, 20), (2.2, 3.4, -20)]
    for one in [s.figure(*place, bool(s.low)) for place in places]:
        web.walls += [(one.at, deck), (one.at, rail), (one.at, touch)]

    def met(t):
        for one in s.figures:
            if not one.awake and any(touch(*web.p[i], web.r[i], t) for i in one.at):
                one.wake()
    s.step.append(met)


def sweep(s, name, only):
    if s.low is not None:                                                                     # no pictures: how many of the ten are beyond the edge or below it, 2.6 s after the blow?
        while s.web.now < 2.6:
            for do in s.step:
                do(s.web.now)
            s.web.step(1.0 / FPS / 24)
        gone = [one.spot(2).x > 2.5 + 0.1 or one.spot(2).z < -0.1 for one in s.figures]
        print("moves: %s, ten %s figures: %d gone over the edge; still on the bridge those from x %s" % (name, "low" if s.low else "standing", sum(gone), ", ".join(
            "%.1f (now %.1f)" % (p, one.spot(2).x) for p, one, g in zip((-1.2, -.8, -.4, 0, .3, .7, 1.1, 1.5, 1.9, 2.2), s.figures, gone) if not g) or "nowhere"), flush=True)
        return
    hammer = Hammer((-POST + 0.02, 0.055, 1.245), (0, 0, -1), (-0.82, 0.57, 0.0), 62.0, (0.9, -1.1, 0.1))
    s.every.append(lambda t: hammer.lay(t))
    bridge(True)
    s.draw(name, *SWEEP_EYE, only)


# ------------------------------------------------------------------------------------------------ A: the wall on wheels
def sweep_a(s, only):
    m, web = s.made, s.web
    look_swingbeam.build(m, "a", "ready")
    stones, cart, start, stop = 119.9, 188.5, -1.80, 2.09
    rub = 0.05 * cart * G

    def roll(dt, x, v):
        a = (stones * G - rub) / (stones + cart) if x - start < 2.5 else -rub / cart * (1.0 if v > 0 else -4.0)
        v += a * dt
        x += v * dt
        if x > stop and v > 0:
            return stop, -0.12 * v
        return x, (0.0 if x < stop - 0.03 and v < 0 else v)
    at = kept(roll, start, 0.0)
    where = lambda t: move(at(t)[0] - start, 0.0, 0.0)

    notes = m.asked
    moves = seen_by([n for n in notes if n.kind == "beam"])                                   # the cart's own
    wheels = [one for one in seen_by([n for n in notes if n.kind == "strap"]) if one is not moves[0]]
    boards = [n for n in notes if n.kind == "board"]
    keys = [n for n in notes if n.kind == "rod" and n.by is None and Vector(n.a).x < -2.0 and getattr(n, "wood", "iron") == "deck"]
    s.group([i for n in notes if n.by is moves[0] for i in n.items] + [i for n in boards[:3] + keys for i in n.items], where)
    for k, side in enumerate((-1.0, 1.0)):
        hub = Vector((start - 0.330, (0.625, 4.375)[k] + side * 0.125, 0.280))
        items = [i for n in boards[3 + 3 * k:6 + 3 * k] for i in n.items] + [i for n in notes if n.by is wheels[k] for i in n.items]
        s.group(items, lambda t, hub=hub: where(t) @ turned("Y", math.degrees((at(t)[0] - start) / 0.28), hub))
    # the stones, their slings and ropes
    known = {i.name for n in notes for i in n.items}
    rocks = [i for i in m.items if i.name not in known]
    slings = [n for n in notes if n.kind == "rope" and n.__dict__.get("closed")]
    lower = lambda t: move(0.0, 0.0, -min(2.5, at(t)[0] - start))
    ropes = [n for n in notes if n.kind == "rope" and not n.__dict__.get("closed")]           # for each stone its rope and its tether; then the two that hold
    s.group(rocks + [i for n in slings for i in n.items], lower)
    s.drop([i for n in ropes[:4] for i in n.items])
    for k, y in enumerate((0.625, 4.375)):
        hang = Vector(ropes[2 * k].laid[-1])
        s.path(lambda t, y=y, hang=hang: [(at(max(0.0, t))[0] + 0.075, y, -0.036), (2.40, y, -0.030), (2.475, y, -0.044), (2.515, y, -0.10), (2.528, y, -0.22), lower(max(0.0, t)) @ hang], 6, 0.027)
        tether = Vector((2.505, y + 0.17, -0.20))

        def slack(t, tether=tether, hang=hang):
            end = lower(max(0.0, t)) @ hang
            sag = math.sqrt(max(0.0, 2.95 ** 2 - (end - tether).length ** 2)) * 0.45
            return [tether.lerp(end, u / 10) + Vector((0.05, 0.0, -sag * math.sin(math.pi * u / 10))) for u in range(11)]
        s.path(slack, 11, 0.022, 5)
    tie = [Vector(n.laid[0]) for n in ropes[4:6]]
    lashed = [n for n in notes if n.kind == "wound" and abs(Vector(n.spot).x - (start - 0.07)) < 0.05]
    s.group([i for n in lashed for i in n.items], where)
    cut_ropes(s, [n for n in notes if n.kind == "rope"].index(ropes[4]), [lambda t, p=p: where(t) @ p for p in tie])

    def touch(x, y, z, r, t):
        face, v = at(t)
        if not 0.0 < y < 5.0 or abs(x - face) > 0.6:
            return None
        front = face + 0.17                                                                   # between the boards and the points' tips; its upper edge lies 1.07 m high
        a, b = x - min(front, max(face - 0.06, x)), z - min(1.07, max(0.10, z))
        d = math.hypot(a, b)
        if d == 0.0:
            return (1.0, 0.0, 0.0), front + r - x, (v, 0.0, 0.0), 0.3
        return ((a / d, 0.0, b / d), r - d, (v, 0.0, 0.0), 0.3) if d < r else None
    in_the_way(s, touch)
    sweep(s, "sweep_a", only)


# ------------------------------------------------------------------------------------------------ B: the spiked log
def sweep_b(s, only):
    m, web = s.made, s.web
    look_swingbeam.build(m, "b", "ready")
    start, stop, radius = -2.07, 2.03, look_swingbeam.RADIUS
    xs = np.linspace(start, stop + 0.10, 1200)
    zs = np.array([look_swingbeam.seat(x)[0] for x in xs])
    way = np.r_[0.0, np.cumsum(np.hypot(np.diff(xs), np.diff(zs)))]
    slope = np.gradient(zs, way)

    def roll(dt, d, v):                                                                       # as far as the wheels' middle has gone, 0.161: what the turning costs
        v += (-G * float(np.interp(d, way, slope)) - 0.02 * G * (1.0 if v > 0 else -1.0)) / 1.161 * dt
        d += v * dt
        if d > ends and v > 0:                                                                # behind the cleat
            return ends, -0.10 * v
        return (ends - 0.02, 0.0) if d < ends - 0.02 and v < 0 and d > ends - 0.3 else (d, v)
    ends = float(np.interp(stop, xs, way))
    gone = kept(roll, 0.0, 1e-4, dt=2e-4)

    def at(t):
        d, v = gone(t)
        k = float(np.interp(d, way, slope))
        return float(np.interp(d, way, xs)), float(np.interp(d, way, zs)), v * math.sqrt(max(0.0, 1.0 - k * k)), v * k, d / radius, v / radius
    first = Vector((start, 0.0, float(zs[0])))
    here = lambda t: Vector((at(t)[0], 0.0, at(t)[1]))
    turn = lambda t: move(*here(t)) @ Matrix.Rotation(at(t)[4], 4, "Y") @ move(*-first)
    print("moves: the spiked log is in the middle after %.2f s, comes to rest after %.2f s" % (next(k * 1e-3 for k in range(2400) if at(k * 1e-3)[0] >= 0.0), next(k * 1e-3 for k in range(2400) if at(k * 1e-3)[0] >= stop - 1e-3)))

    notes = m.asked
    moves = seen_by([n for n in notes if n.kind in ("pole", "strap", "rod", "nail", "hoop")])
    near = lambda p: abs(Vector(p).x - start) < 0.10 and abs(Vector(p).z - zs[0]) < 0.10
    keys = [n for n in notes if n.kind == "rod" and n.by is None and near(n.a)]
    boards = [n for n in notes if n.kind == "board"]
    s.group([i for n in notes if n.by is not None and any(n.by is one for one in moves) and n.kind != "solid" for i in n.items] + [i for n in boards + keys for i in n.items], turn)
    rings = [n for n in notes if n.kind == "hoop" and n.by is None and near(n.spot)]
    s.group([i for n in rings for i in n.items], lambda t: move(*(here(t) - first)))
    ropes = [n for n in notes if n.kind == "rope"]
    tie = [Vector(n.laid[0]) for n in ropes[:2]]
    cut_ropes(s, 0, [lambda t, p=p: p + here(t) - first for p in tie])

    def touch(x, y, z, r, t):
        if not 0.10 < y < 4.90:
            return None
        cx, cz, vx, vz, _turn, w = at(t)
        a, b = x - cx, z - cz
        d = math.hypot(a, b)
        reach = 0.38 + r                                                                      # the spikes stand out to 0.43; a body lies on them
        if d < reach:
            d = d or 1e-6
            return (a / d, 0.0, b / d), reach - d, (vx + w * b, 0.0, vz - w * a), 0.35
        return None
    in_the_way(s, touch)
    sweep(s, "sweep_b", only)


# ------------------------------------------------------------------------------------------------ C: the hung log
def sweep_c(s, only):
    m, web, c = s.made, s.web, look_swingbeam
    look_swingbeam.build(m, "c", "ready")
    notes = m.asked
    by = next(n.by for n in notes if n.kind == "pole" and n.by is not None)                   # all that swings was laid with this one matrix: the log and what is lashed to it
    mine = [n for n in notes if n.by is by]
    px, pz, top, fast = c.PIVOT.x, c.PIVOT.z, c.LONG - c.HEAD, Vector((-0.12, 0.0, 0.14))     # `top`: the ropes down to the long sticks' heads; `fast`: the check rope on the log
    bars = [(Vector(n.a), Vector(n.b), 0.188 if n.thick > 0.3 else n.thick / 2) for n in mine if n.kind == "pole"]
    parts = [(a.lerp(b, (k + 0.5) / 6), math.pi * half * half * (b - a).length * 590.0 / 6) for a, b, half in bars for k in range(6)]
    whole, long_, off = sum(kg for _p, kg in parts), sum(kg * (c.HEAD - p.z) for p, kg in parts), sum(kg * p.x for p, kg in parts)
    lazy = sum(kg * ((c.HEAD - p.z) ** 2 + p.x ** 2) for p, kg in parts) + 0.5 * 283.0 * 0.188 ** 2
    chafe, check, rests = 0.35 * 1.2 * G * whole * 0.0775, c.CHECKED, math.radians(c.HANG["spent"][0])
    hold = c.on_leg(-1, 0.159, c.CHECK)

    def place(r, b, p):
        x, z = c.HEAD - p.z, p.x                                                              # so far below the sticks' heads, so far forward
        return px + top * math.sin(r) + x * math.sin(b) + z * math.cos(b), pz - top * math.cos(r) - x * math.cos(b) + z * math.sin(b)

    def pull(r, b, wr, wb):
        """The check ropes: how long the way is to the log, how fast it grows with each angle, and the force of both."""
        x, z = place(r, b, fast)
        dx, dy, dz = x - hold.x, 0.36, z - hold.z
        far = math.sqrt(dx * dx + dy * dy + dz * dz)
        u, v = c.HEAD - fast.z, fast.x
        by_r = (dx * top * math.cos(r) + dz * top * math.sin(r)) / far
        by_b = (dx * (u * math.cos(b) - v * math.sin(b)) + dz * (u * math.sin(b) + v * math.cos(b))) / far
        speed = by_r * wr + by_b * wb
        force = max(0.0, 6.0e4 * (far - check) + (0.35 if speed > 0 else 0.7) * math.sqrt(6.0e4 * whole) * speed) if far > check else 0.0
        return far, by_r, by_b, force

    def swing(dt, r, b, wr, wb, caught):
        """The ropes' angle and the stiff piece's below them, 0 is down. It hangs on the ropes, chafes on the ridge, runs into the check ropes and comes back on the dogs."""
        if caught:                                                                            # what is left shakes out on the dogs
            ease = 1.0 - math.exp(-dt / 0.13)
            return r + (rests - r) * ease, b + (rests - b) * ease, 0.0, 0.0, 1.0
        far, by_r, by_b, force = pull(r, b, wr, wb)
        turn, bent = 90.0 * (wb - wr), long_ * math.sin(b - r) + off * math.cos(b - r)
        one = top * wb * wb * bent - G * whole * top * math.sin(r) + turn - chafe * max(-1.0, min(1.0, wr * 20)) - force * by_r
        two = -top * wr * wr * bent - G * (long_ * math.sin(b) + off * math.cos(b)) - turn - force * by_b
        m11, m12 = whole * top * top, top * (long_ * math.cos(b - r) - off * math.sin(b - r))
        det = m11 * lazy - m12 * m12
        wr, wb = wr + (lazy * one - m12 * two) / det * dt, wb + (m11 * two - m12 * one) / det * dt
        r, b = r + wr * dt, b + wb * dt
        back = top * math.cos(r) * wr + c.HEAD * math.cos(b) * wb < 0
        return r, b, wr, wb, 1.0 if back and r + b > 0.3 and place(r, b, Vector())[0] <= px + c.LONG * math.sin(rests) else 0.0
    state = kept(swing, *[math.radians(a) for a in c.HANG["ready"]], 0.0, 0.0, 0.0)
    known = {}

    def at(t):
        """r, b, their speeds; the log's middle; the sticks' heads."""
        k = round(t, 5)
        if k not in known:
            r, b, wr, wb, _caught = state(t)
            known.clear()
            known[k] = r, b, wr, wb, place(r, b, Vector()), (px + top * math.sin(r), pz - top * math.cos(r))
        return known[k]
    s.way, s.bars = at, bars
    body = lambda t: Matrix.Translation((at(t)[4][0], 0.0, at(t)[4][1])) @ Matrix.Rotation(-at(t)[1], 4, "Y")
    first = body(0.0).inverted()
    s.group([i for n in mine for i in n.items], lambda t: body(t) @ first)

    ropes = [n for n in notes if n.kind == "rope"]
    s.drop([i for n in ropes if n.thick == 0.044 for i in n.items])
    for y in (1.10, 3.90):
        def hang(t, y=y):
            top_, knee = Vector((px, y, c.RIDGE)), Vector((at(t)[5][0], y, at(t)[5][1]))
            return [top_ + (knee - top_).normalized() * 0.075, knee, body(t) @ Vector((0.0, y, 0.175))]
        s.path(hang, 3, 0.044, 8)
    tie = [Vector(n.laid[0]) for n in ropes[-2:]]
    cut_ropes(s, len(ropes) - 2, [lambda t, p=p: body(t) @ first @ p for p in tie])

    # the check ropes: strand after strand comes off the leg, then they are tight
    strings = [n for n in notes if n.kind == "wound" and n.thick == 0.012]
    for n in [n for n in ropes if n.thick == 0.028 and n.by is None]:
        stowed, end = [np.array(p) for p in n.laid[:-1]], first @ Vector(n.laid[-1])
        runs = np.concatenate([[0.0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(stowed, stowed[1:])])])
        lies = lambda w, stowed=stowed, runs=runs: Vector([float(np.interp(w, runs, [p[i] for p in stowed])) for i in range(3)])
        left, last, own = [], runs[-1], runs[-1] + (Vector(n.laid[-1]) - Vector(n.laid[-2])).length
        for k in range(245):
            to = body(k / 100.0) @ end
            while last > 0.0 and last + (lies(last) - to).length > own:
                last -= 0.01
            left.append(max(0.0, last))

        def laid(t, stowed=stowed, runs=runs, lies=lies, left=left, end=end, own=own):
            w, to = float(np.interp(t, np.arange(245) / 100.0, left)), body(t) @ end
            off_ = lies(w)
            slack = max(0.0, own - w - (to - off_).length)
            deep = math.sqrt(0.375 * slack * (to - off_).length)
            free = [off_.lerp(to, i / 12) - Vector((0.0, 0.0, 4.0 * deep * (i / 12) * (1 - i / 12))) for i in range(13)]
            return [Vector(p) for p, far in zip(stowed, runs) if far < w - 0.005] + free
        s.drop(n.items)
        s.path(laid, 48, 0.028, 5)
        for one in [q for q in strings if abs(Vector(q.spot).y - stowed[0][1]) < 0.3]:
            far = (Vector(one.spot) - c.on_leg(-1, Vector(one.spot).y, 0.0)).length
            when = next((k / 100.0 for k in range(245) if left[k] < runs[-1] - abs(far - 2.03)), 9.0)       # it breaks when the last strand has come off as far as here
            s.group(one.items, lambda t, when=when: move(0.0, 0.0, -60.0) if t > when else Matrix())
        print("moves: a check rope of %.2f m, %.2f of it laid up along the leg" % (own, runs[-1]))

    # the dogs: the log's iron band lifts them, the withies press them down again behind it
    peg, down = c.on_leg(1, 0.0, c.DOG), (c.on_leg(1, 0.0, 0.0) - c.on_leg(1, 0.0, 1.0)).normalized()
    out, reach, band, half = Vector((-down.z, 0.0, down.x)), c.DOG - c.TIP, 0.184, 0.0275
    turns = np.radians(np.arange(0.0, 80.0, 0.5))

    def in_its_way(x, z):
        """Between which angles the dog would stand in the log (None: nowhere)."""
        p, q = x * down.x + z * down.z, x * out.x + z * out.z
        along, over = p * np.cos(turns) + q * np.sin(turns), np.abs(-p * np.sin(turns) + q * np.cos(turns))
        hit = np.hypot(np.maximum(0.0, along - reach), np.maximum(0.0, over - half)) < band - 0.001
        return (turns[hit][0], turns[hit][-1]) if hit.any() else None
    angle, speed, last, lift, behind = 0.0, 0.0, None, [], 9.0
    for k in range(2450):
        x, z = at(k * 1e-3)[4]
        speed -= (7.0 + 20.0 * angle + 2.3 * math.sin(angle + math.acos(-down.z))) / 0.05 * 1e-3   # the withy and its own weight; how lazy it is: 0.05 kg m2
        angle += speed * 1e-3
        block = in_its_way(x - peg.x, z - peg.z) if x > 0.8 else None
        if block and angle < block[1] and (angle > sum(block) / 2 or behind > 8.0 and x < 1.78):
            angle, speed = block[1], max(speed, (block[1] - last) * 1e3 if last is not None else 0.0)
        last = block[1] if block else None
        if angle < 0.0:
            angle, speed = 0.0, -0.2 * speed
        if behind > 8.0 and x > 1.78 and (block is None or angle < block[0]):
            behind = k * 1e-3
        lift.append(math.degrees(angle))
    lifted = lambda t: float(np.interp(t, np.arange(2450) * 1e-3, lift))
    for n in [n for n in notes if n.kind == "sweep" and n.wood == "deck"]:
        s.group(n.items, lambda t: turned("Y", -lifted(t), (peg.x, 0.0, peg.z)))
    s.drop([i for n in notes if n.kind == "sweep" and n.wood == "pole" for i in n.items])
    for y, side in ((0.205, 1.0), (4.795, -1.0)):
        withy = Tube(12, 0.020, 5, colour="pier_pole")

        def bent(t, y=y, side=side):
            rest = [c.on_leg(1, y + side * over, far, off) for far, over, off in c.WITHY]
            tip = turned("Y", -lifted(t), (peg.x, 0.0, peg.z)) @ rest[-1] - rest[-1]
            return shape.smooth([p + tip * share_ for p, share_ in zip(rest, (0.0, 0.0, 0.16, 0.52, 1.0))], 0.08)
        s.every.append(lambda t, withy=withy, bent=bent: withy.lay(bent(t)))

    marks = [at(k * 1e-3)[4] for k in range(2440)]
    turn = max(range(2440), key=lambda k: marks[k][0])
    stands = next((k for k in range(2440) if state(k * 1e-3)[4] > 0.5), 0)
    print("moves: the hung log, %.0f kg, is in the middle after %.2f s, at x 1.5 after %.2f s, farthest right (x %.2f) after %.2f s, on its dogs at x %.2f after %.2f s; fastest %.1f m/s; the dogs go up to %.0f degrees and are behind it after %.2f s; the check ropes hold %.1f kN" % (
        whole, next(k for k in range(2440) if marks[k][0] >= 0.0) * 1e-3, next(k for k in range(2440) if marks[k][0] >= 1.5) * 1e-3, marks[turn][0], turn * 1e-3, marks[stands][0], stands * 1e-3,
        max(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(marks, marks[1:])) * 1e3, max(lift), behind,
        max(pull(*state(k * 1e-3)[:4])[3] for k in range(2440)) / 1e3))

    def touch(x, y, z, r, t):
        _r, b, wr, wb, (cx, cz), (hx, hz) = at(t)
        sine, cosine = math.sin(b), math.cos(b)
        fore, up = (x - cx) * cosine + (z - cz) * sine, -(x - cx) * sine + (z - cz) * cosine          # in the log's own space
        if fore > 0.9 or fore < -0.5 or up < -1.0:
            return None
        spot = Vector((fore, y, up))
        for a, e, half in bars:
            way = e - a
            p = a + way * max(0.0, min(1.0, (spot - a).dot(way) / way.dot(way)))
            d = (spot - p).length
            if d < half + r:
                n = (spot - p) / max(d, 1e-6)
                wx, wz = cx + p.x * cosine - p.z * sine, cz + p.x * sine + p.z * cosine
                return (n.x * cosine - n.z * sine, n.y, n.x * sine + n.z * cosine), half + r - d, (top * math.cos(_r) * wr - (wz - hz) * wb, 0.0, top * math.sin(_r) * wr + (wx - hx) * wb), 0.35
        return None
    in_the_way(s, touch)
    sweep(s, "sweep_c", only)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    for word in [w for w in words if w != "count"] or NAMES:
        name, _, numbers = word.partition(":")
        for low in (False, True) if "count" in words else (None,):
            stage = Stage(11 if name.startswith("trap") else 17)
            stage.low = low
            globals()[name](stage, [int(n) for n in numbers.split(",")] if numbers else None)
