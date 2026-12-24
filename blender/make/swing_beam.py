"""swing_beam: the hung log that sweeps a section when its ropes are cut, and the tackle that hauls it back. Sonlm picked it on 2026-12-24 ("Pick C"): look_swingbeam.py, hung().

    ../ink/light.sh timeout 1500 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/swing_beam.py               out/swing_beam.glb and its check
    ... -- plain            only the form, no bones move (seconds, not minutes)
    ... -- tell             the same as without a word, and it prints where everything is while it moves

The frame and the log: after the battering ram of the Irish evictions, photographed by Robert French in 1888, "The Battering Ram has done its work", National Library of Ireland, public domain,
   https://commons.wikimedia.org/wiki/File:%22The_Battering_Ram_has_done_its_work%22_(23392381204).jpg . What is of my own in it stands in look_swingbeam.py.
The tackle: two rope-stropped wooden blocks with three sheaves each and a small one that leads the line round the corner, looked at (nothing of these pictures is in the model):
   the hanging tackle in the boat shed of Beaufort, https://commons.wikimedia.org/wiki/File:Beaufort_-_Harvey_W._Smith_Watercraft_Center_-_2013-06_-_3.JPG (treble over double block, iron hook);
   a double block with rope strop and seized hook, https://commons.wikimedia.org/wiki/File:Block_-_Sj%C3%B6historiska_museet_-_O_00745.tif ;
   the squared double block of the Vasa, 1628, https://commons.wikimedia.org/wiki/File:Block_-_Vasamuseet_-_08651.jpg ; the treble block of the Batavia, https://commons.wikimedia.org/wiki/File:Batavia6.jpg
Wood, poles and rope: "Modular Wooden Pier" by Rico Cilliers, Poly Haven, CC0 (make/boards.py); iron: "Rust Coarse 01", Poly Haven, CC0.

How it is held, and how it comes back. Two ropes stay on the log for good, one at each end of the upper light pole; each ends in an eye. Through each eye the warden hitches a short new rope, over the
oak block, down outside the rail and under the lashing at the post's foot: those two are `holding_rope`, and one blow on the block cuts both. The far rope runs round a peg on the far post's head and
along the rail; the log pulls it right off that post, so that nothing bars the way; a thin cord from its eye over the same peg to the near post leads it back.
333 kg want 1.6 kN at first and 4 kN in the end. The two treble blocks stand beside the near post, the lower one on a staple in the side beam; the upper one is hauled down to it, seven parts of rope pull at it,
so 0.7 m of way are 4.8 m of rope, half a metre for each of the ten pulls. Stowed, the hook hangs beside the post.
All moves are reckoned, none is drawn by hand: the log is a pendulum of two pieces (make/traps_move.py, sweep_c), loose rope is points and links (`Web` there), and all that is tied follows.
What flies or is laid by a hand (the new ropes, the old ends, the check ropes on their way back to the leg) is laid along a line whose bends stay as wide as such rope wants them: `spread`, `Thrown`, `Check.taken_up`.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bpy
import kit
import look_swingbeam as look
import numpy as np
import shape
from look_swingbeam import CHECK, CHECKED, DOG, HANG, HEAD, LONG, PIVOT, RIDGE, TIP, WITHY, on_leg
from mathutils import Matrix, Quaternion, Vector
from real_traps import BEAM, POST, move, turned
from traps_move import Kept, Web, deck, share, soft

NAME, FPS, G = "swing_beam", kit.FPS, 9.81
SWEEP, REHANG = 2.5, 10.0
DOWN, ACROSS = Vector((0.0, 0.0, -1.0)), Vector((1.0, 0.0, 0.0))


# ------------------------------------------------------------------------------------------------ small things
def frame(spot, way, side):
    """A place and three directions as a matrix: z along `way`, x as near to `side` as that goes."""
    way = Vector(way).normalized()
    side = Vector(side) - way * Vector(side).dot(way)
    side = side.normalized() if side.length > 1e-6 else way.orthogonal().normalized()
    made = Matrix((side, way.cross(side), way)).transposed().to_4x4()
    made.translation = spot
    return made


def frames(points, side, lean=None, comes=None, goes=None, split=()):
    """A matrix for each point of a rope, z along it, carried along without a twist of its own; `side`: where x looks at its first point.
    `lean`: {ring: -1 or 1}: where the rope is bent this one looks along the piece before it, or behind it, and not between the two: so a ring next to it that follows it stays on its line. `comes`, `goes`: the point before the first and after the last, when the rope runs on in another piece. `split`: these look from the point before to the point behind, as their two rings lie."""
    points, out, before = [Vector(p) for p in points], [], None
    for k, p in enumerate(points):
        one = (p - points[k - 1]) if k else (p - comes) if comes else (points[1] - p)
        two = (points[k + 1] - p) if k + 1 < len(points) else (goes - p) if goes else one
        one, two = (v.normalized() if v.length > 1e-7 else Vector((0.0, 0.0, 0.0)) for v in (one, two))
        way = points[k + 1] - points[k - 1] if k in split else one + two if not lean or k not in lean else one if lean[k] < 0 else two
        way = way.normalized() if way.length > 1e-4 else (before or DOWN)
        if before is not None:
            side = before.rotation_difference(way) @ side
        out.append(frame(p, way, side))
        side, before = out[-1].to_3x3().col[0].copy(), way
    return out


def runs(points):
    """How far along the rope each of its points lies."""
    out = [0.0]
    for a, b in zip(points, points[1:]):
        out.append(out[-1] + (Vector(b) - Vector(a)).length)
    return out


def along(points, far):
    """The place so far along a path."""
    if far <= 0.0:
        return Vector(points[0])
    for a, b in zip(points, points[1:]):
        long = (Vector(b) - Vector(a)).length
        if far <= long and long > 0.0:
            return Vector(a).lerp(Vector(b), far / long)
        far -= long
    return Vector(points[-1])


STEP = 0.005                                                                                  # a rope that flies or falls is reckoned in pieces of this length


def looks(points, places):
    """Where the line through these points looks at these distances along it; beyond its ends it runs on straight."""
    run = runs(points)
    real = [k for k in range(len(points) - 1) if run[k + 1] - run[k] > 1e-6]
    ways = np.array([tuple((Vector(points[k + 1]) - Vector(points[k])).normalized()) for k in real])
    return ways[np.searchsorted([run[k + 1] for k in real[:-1]], places, side="right")]


def spread(ways, wide):
    """The same line with each bend spread over `wide` metres: it looks where it looks on average round each place. So it stays as long as it is, and no bend is tighter than it should be."""
    out = ways
    for n in (int(round(wide / STEP)) | 1, int(round(wide / STEP / 3)) | 1):
        if n > 1:
            added = np.concatenate([np.repeat(out[:1], n // 2 + 1, 0), out, np.repeat(out[-1:], n // 2, 0)]).cumsum(0)
            out = (added[n:] - added[:-n]) / n
    return out / np.maximum(1e-9, np.linalg.norm(out, axis=1, keepdims=True))


def line_of(ways, piece, k, spot):
    """The places along a line that looks so, one more than it has pieces; its place number k is `spot`."""
    added = np.concatenate([np.zeros((1, 3)), (ways * piece).cumsum(0)])
    return added - added[k] + np.array(spot)


def between(line, piece, far):
    """The place so far along such a line."""
    v = min(len(line) - 1.0, max(0.0, far / piece))
    k = min(len(line) - 2, int(v))
    return Vector(line[k] + (line[k + 1] - line[k]) * (v - k))


# ------------------------------------------------------------------------------------------------ the pieces and what they hang on
class Trap:
    """The pieces, each with the bones it hangs on, and the places the moves need."""

    def __init__(self, home):
        self.m = Kept(17)
        self.m.home = home
        self.spots, self.on, self.ropes, self.held = {"still": Vector((0.0, 0.0, 0.0))}, {}, {}, set()

    def bone(self, name, spot):
        self.spots[name] = Vector(spot)
        return name

    def tie(self, items, bone):
        """All of these pieces on one bone; or, with a list, each point of one piece on its own: [{bone: how much}, ...]."""
        for item in items if isinstance(items, (list, tuple)) else [items]:
            self.on[item.name] = bone
        return items

    def last(self):
        return self.m.items[-1]

    def rope(self, name, points, thick, sides, bones, held=False, back=False, lean=None, split=(), follow=None):
        """A rope with rings of its own. `bones`: {ring: a bone's name}; a new name gets its bone there. Rings between two of them follow both. `back`: its skin is laid from the last ring to the
        first: so two ropes that meet end to end have their corners in the same places. `split`: here the skin has two rings, a quarter of the way to the points before and behind, that both follow
        this point's bone: a bend is then two corners of half the size. `follow`: {ring: bone}: it goes with this one alone."""
        points = [Vector(p) for p in points]
        run, keys = runs(points), sorted(bones)
        for k in keys:
            if bones[k] not in self.spots:
                self.bone(bones[k], points[k])
        rings, shares = [], []
        for k, p in enumerate(points):
            a, b = max([i for i in keys if i <= k], default=keys[0]), min([i for i in keys if i >= k], default=keys[-1])
            v = 0.0 if a == b else (run[k] - run[a]) / max(1e-9, run[b] - run[a])
            here = [p.lerp(points[k - 1], 0.25), p.lerp(points[k + 1], 0.25)] if k in split else [p]
            rings += here
            shares += [{follow[k]: 1.0} if follow and k in follow else {bones[a]: 1.0} if v == 0.0 or bones[a] == bones[b] else {bones[a]: 1.0 - v, bones[b]: v}] * len(here)
        item = self.m.rope(rings[::-1] if back else rings, thick, sides=sides)
        self.tie(item, [q for q in (shares[::-1] if back else shares) for _i in range(sides)])
        self.ropes[name] = {"points": points, "run": run, "bones": dict(bones), "side": (points[1] - points[0]).orthogonal().normalized(), "lean": lean or {}, "split": tuple(split), "follow": follow or {}}
        if held:
            self.held.add(item.name)
        return item

    def hold(self, items):
        """These pieces belong to `holding_rope`."""
        for item in items if isinstance(items, (list, tuple)) else [items]:
            self.held.add(item.name)
        return items


def plate(half, long, corner):
    """The outline of a block's cheek: a long board with its corners struck off."""
    return [(-half + corner, -long), (half - corner, -long), (half, -long + corner * 1.3), (half, long - corner * 1.3), (half - corner, long), (-half + corner, long), (-half, long - corner * 1.3), (-half, -long + corner * 1.3)]


def pulley(t, at, sheaves, bone, half, long, wall, slot, wheel):
    """A wooden block, its line of pull along z, its pin along y: cheeks, the ends that hold them, wheels, pin, and the rope strop round it. Gives back half its thickness."""
    m, first = t.m, len(t.m.items)
    thick = sheaves * slot + (sheaves + 1) * wall
    for k in range(sheaves + 1):
        y = -thick / 2 + k * (wall + slot)
        outer = k in (0, sheaves)
        m.solid(shape.prism(plate(half * (1.0 if outer else 0.97), long * (1.0 if outer else 0.985), half * 0.42), y, y + wall, "y"), "deck", "z", at, 30.0, number=2 + k % 2)
    for s in (-1.0, 1.0):
        m.solid(shape.prism([(-half * 0.56, s * long * 0.62), (half * 0.56, s * long * 0.62), (half * 0.56, s * long * 0.955), (-half * 0.56, s * long * 0.955)][:: int(s)], -thick / 2 + wall * 0.5, thick / 2 - wall * 0.5, "y"),
                "deck", "z", at, 30.0, number=5)
    for k in range(sheaves):
        y = -thick / 2 + wall + k * (wall + slot) + slot / 2
        made = shape.lathe([(wheel, -slot * 0.42), (wheel * 0.88, 0.0), (wheel, slot * 0.42)], 9)
        m.solid(made, "beam", "x", at @ move(0.0, y, 0.0) @ Matrix.Rotation(math.radians(90.0), 4, "X"), 50.0, number=k)
    m.rod((0.0, -thick / 2 - 0.004, 0.0), (0.0, thick / 2 + 0.004, 0.0), 0.017, sides=6, by=at)
    t.tie(m.items[first:], bone)
    return thick / 2


def strop(t, at, bone, half, long, thick, eye, up=1.0):
    """The rope round a block, and the eye above it (`up` -1: below), bound at its neck with thin cord."""
    m, first, r = t.m, len(t.m.items), thick / 2
    ring = [(0.0, s * a, up * b) for s, a, b in ((1, r * 1.05, long + r + 0.012), (1, half * 0.72, long + r * 0.5), (1, half + r * 0.55, long * 0.55), (1, half + r * 0.55, -long * 0.55), (1, half * 0.72, -long - r * 0.5),
                                                 (-1, half * 0.72, -long - r * 0.5), (-1, half + r * 0.55, -long * 0.55), (-1, half + r * 0.55, long * 0.55), (-1, half * 0.72, long + r * 0.5), (-1, r * 1.05, long + r + 0.012))]
    top = long + r + 0.012
    ring += [(0.0, -eye * 0.55, up * (top + eye * 0.7)), (0.0, -eye * 0.42, up * (top + eye * 1.55)), (0.0, eye * 0.42, up * (top + eye * 1.55)), (0.0, eye * 0.55, up * (top + eye * 0.7))]
    m.rope([Vector(p) for p in ring], thick, sides=4, closed=True, by=at)
    m.wound((0.0, 0.0, up * (top + 0.003)), (0.0, 0.0, 1.0), (r * 0.95, r * 1.95), 0.012, 1, corner=0.005, step=0.022, sides=4, by=at)
    t.tie(m.items[first:], bone)
    return top + eye * 1.55 - r                                                               # so far from the block's middle does it bear


def hitched(t, neck, way, side, thick, bone, ours, eye=0.030):
    """Where a new rope is made fast to an old one: the old one's eye, bound at its neck, and through it the new one's end, brought back round itself. `way`: from the old rope to the new; `ours`: the new rope's bone."""
    m, way = t.m, Vector(way).normalized()
    at, r = frame(neck, way, side), thick / 2
    first = len(m.items)
    long = eye * 2.5
    ring = [(0.0, r * 0.95, 0.002), (0.0, eye * 0.95, long * 0.34), (0.0, eye * 0.86, long * 0.70), (0.0, eye * 0.30, long * 0.97), (0.0, -eye * 0.30, long * 0.97), (0.0, -eye * 0.86, long * 0.70), (0.0, -eye * 0.95, long * 0.34), (0.0, -r * 0.95, 0.002)]
    m.rope([Vector(p) for p in ring], thick * 0.80, sides=5, closed=True, by=at)
    m.wound((0.0, 0.0, 0.004), (0.0, 0.0, 1.0), (r * 1.02, r * 1.75), 0.020, 2, corner=0.008, step=0.040, sides=4, by=at)      # thinner cord drowns in the ink lines at night: the rope looked cut there
    t.tie(m.items[first:], bone)
    first, deep = len(m.items), long * 0.97 - thick * 0.62
    # the new rope: up through the eye, round its end, and two turns about its own standing part
    path = [(0.012, 0.004, deep + 0.115), (0.020, 0.006, deep + 0.060), (0.021, 0.002, deep + 0.012), (0.006, 0.0, deep - 0.013), (-0.014, 0.0, deep - 0.006), (-0.019, 0.0, deep + 0.030), (-0.010, 0.0, deep + 0.075)]
    m.rope([Vector(p) for p in path], thick * 0.92, sides=5, by=at)
    m.wound((0.002, 0.002, deep + 0.082), (0.0, 0.0, 1.0), (r * 1.55, r * 1.05), 0.026, 2, corner=0.010, step=0.05, sides=4, by=at)
    t.hold(t.tie(m.items[first:], ours))
    return at @ Vector((-0.004, 0.0, deep + 0.085))                                           # from here the new rope runs on alone


def model(home):
    """All of it, standing ready."""
    t = Trap(home)
    m = t.m
    look.build(m, "c", "ready")
    notes = list(m.asked)
    ropes = [n for n in notes if n.kind == "rope"]
    by = next(n.by for n in notes if n.kind == "pole" and n.by is not None)                   # all that swings was laid with this one matrix
    t.by, t.notes, t.mine = by, notes, [n for n in notes if n.by is by]
    checks = [n for n in ropes if n.thick == 0.028 and n.by is None]
    old = ropes[-2:]
    for n in [*checks, *old]:                                                                 # these are laid again, ring by ring, below
        for item in n.items:
            m.items.remove(item)
            bpy.data.objects.remove(item)
    t.tie([i for i in m.items], "still")

    # ------------------------------------------------ what swings, the dogs and what presses on them
    t.bone("log", by @ Vector((0.0, 2.5, 0.0)))
    t.tie([i for n in t.mine for i in n.items], "log")
    t.bone("hang", (PIVOT.x, 2.5, RIDGE))
    for n in [n for n in ropes if n.thick == 0.044]:
        sides = 8
        t.tie(n.items[0], [{("hang", "log", "log")[k // sides]: 1.0} for k in range(3 * sides)])
    t.peg = on_leg(1, 0.0, DOG)
    for k, (y, s) in enumerate(((0.205, 1.0), (4.795, -1.0))):
        t.bone("dog.%d" % k, (t.peg.x, y + s * 0.14, t.peg.z))
        tip = on_leg(1, y + s * WITHY[-1][1], WITHY[-1][0], WITHY[-1][2])
        t.bone("withy.%d" % k, tip)
        near = lambda n, y=y: abs(Vector(n.laid[0]).y - y) < 0.4 if n.kind == "rope" else any(abs((i.matrix_world @ i.data.vertices[0].co).y - y) < 0.4 for i in n.items)
        for n in [n for n in notes if n.kind == "sweep" and near(n)]:
            if n.wood == "deck":
                t.tie(n.items, "dog.%d" % k)
            else:                                                                             # the bent stick: five points round, five rings
                bend = (0.0, 0.0, 0.16, 0.52, 1.0)
                t.tie(n.items[0], [{"withy.%d" % k: bend[i // 5], "still": 1.0 - bend[i // 5]} for i in range(25)])
    for k, far in enumerate((2.18, 2.48)):
        t.bone("string.%d" % k, on_leg(-1, 2.5, far))
        for n in [n for n in notes if n.kind == "wound" and n.thick == 0.012]:
            if abs((Vector(n.spot) - on_leg(-1, Vector(n.spot).y, far)).length) < 0.05:
                t.tie(n.items, "string.%d" % k)

    # ------------------------------------------------ the check ropes: the same way up and down the leg, more rings on the free end
    for side, n in zip("ab", checks):
        points = [Vector(p) for p in n.laid[:-1]]
        end = Vector(n.laid[-1])
        points += [points[-1].lerp(end, (k + 1) / 5) for k in range(5)]
        t.rope("check." + side, points, 0.028, 5, {**{k: "check.%s.%d" % (side, k) for k in range(23)}, 23: "log"}, lean={18: 1}, split=(2, 3, 4, 8, 9, 10, 14, 15, 16, 19, 20, 21, 22))

    # ------------------------------------------------ the ropes that hold it
    thick = 0.036
    near, far = Vector(old[0].laid[0]), Vector(old[1].laid[0])
    a_edge, a_out, *a_foot = [Vector(p) for p in old[0].laid[1:]]                             # over the block, and down outside
    b_edge, b_top, b_in, *b_foot = [Vector(p) for p in old[1].laid[5:]]
    way = (a_edge - near).normalized()
    neck = near + way * ((a_edge - near).length - 0.285)
    t.rope("near", [near, near.lerp(neck, 0.5), neck], thick, 6, {0: "log", 1: "near.1", 2: "near.2"})
    free = hitched(t, neck, way, (0.0, 0.0, 1.0), thick, "near.2", t.bone("held.a.0", neck + way * 0.09))
    cut_a = a_edge.lerp(a_out, 0.83)

    def tail(foot):
        """What hangs down outside, in even pieces."""
        long = runs(foot)[-1]
        return [along(foot, long * k / 5) for k in range(6)]
    t.rope("a", [free, free.lerp(a_edge, 0.55), a_edge, cut_a], thick, 6, {0: "held.a.0", 2: "held.a.1", 3: "held.a.2"}, True, True, {2: -1})
    t.rope("stub.a", [cut_a, a_out, *tail(a_foot)], thick, 6, {0: "stub.a.0", **{k: "stub.a.%d" % (k - 1) for k in range(2, 8)}}, split=range(3, 7), follow={1: "stub.a.0"})

    t.pin = Vector((-2.476, 4.930, 1.103))                                                    # on the far post's head: an oak pin with a head, so that rope and cord stay on it
    reach, up = 0.018 + 0.017, 1.122
    turn = [t.pin + Vector((reach * math.cos(math.radians(a)), reach * math.sin(math.radians(a)), up - t.pin.z)) for a in (72.0, 140.0)]
    first, eye = turn[1], Vector((-POST + 0.004, 0.86, 1.188))
    along_rail = (eye - first).normalized()
    rail = [first + along_rail * v for v in np.linspace(0.0, (eye - first).length, 41)]
    inner = [far.lerp(turn[0], 1 / 3), far.lerp(turn[0], 2 / 3)]
    points = [far, *inner, *turn, *rail[1:]]
    own = {0: "log", 1: "far.1", 2: "far.2", 3: "far.3", 4: "far.4", **{k: "far.%d" % k for k in range(6, len(points), 2)}}
    t.rope("far", points, thick, 6, own, lean={3: -1, 4: 1})
    t.bend = 4                                                                                # this ring lies on the pin; from here on it runs along the rail
    last = "far.%d" % (len(points) - 1)
    free = hitched(t, eye, along_rail, (0.0, 0.0, 1.0), thick, last, t.bone("held.b.0", eye + along_rail * 0.09))
    cut_b = b_edge.lerp(b_top, 0.80)
    t.rope("b", [free, free.lerp(b_edge, 0.27), free.lerp(b_edge, 0.54), free.lerp(b_edge, 0.80), b_edge, cut_b], thick, 6, {k: "held.b.%d" % k for k in range(6)}, True, True, {4: -1}, split=(1, 2, 3))
    t.rope("stub.b", [cut_b, b_top, b_in, *tail(b_foot)], thick, 6, {0: "stub.b.0", **{k: "stub.b.%d" % (k - 1) for k in range(2, 9)}}, split=range(4, 8), follow={1: "stub.b.0"})
    m.solid(shape.lathe([(0.018, -0.030), (0.017, 0.052), (0.026, 0.064), (0.027, 0.082), (0.016, 0.092)], 8), "deck", "z", move(*t.pin), 50.0, number=6)

    # ------------------------------------------------ the thin cord that leads the far rope back: a wooden cleat on the near post's head, along the rail to the eye
    guide = Vector((-POST - 0.052, 0.136, 1.128))
    m.rod((-POST - 0.050, 0.095, 1.112), (-POST - 0.054, 0.178, 1.124), 0.022, "deck", 6)
    neck_ = eye - along_rail * 0.030 + Vector((0.0, 0.0, -0.022))
    points = [Vector((-POST - 0.112, 0.128, -0.62)), Vector((-POST - 0.104, 0.130, 0.55)), Vector((-POST - 0.082, 0.133, 1.090)), guide]
    points += [guide.lerp(neck_, (k + 1) / 9) for k in range(9)]
    t.rope("cord", points, 0.009, 3, {0: "still", 3: "still", **{3 + k: "cord.%d" % k for k in range(1, 9)}, 12: last})
    t.guide = 3
    tackle(t, notes)
    return t


# ------------------------------------------------------------------------------------------------ the tackle
STAPLE, RING = Vector((-2.290, -0.050, -0.052)), Vector((-2.372, 0.000, 1.154))               # where the lower block and the leading block hang
LOWER, UPPER = 0.078, 0.236                                                                   # their middles above the deck, hauled block to block
WHEEL, LEADS = 0.033, 0.080                                                                   # the leading block: how far the line runs from its middle, how far it hangs below its ring
LEAD, LOOP, HOOK = 0.020, 0.124, 0.056                                                        # the line's thickness; from the light pole's middle to where its loop bears; from the hook's eye to its bend


def over_wheel(path, sag=0.0):
    """The lead's rings: nine up to the wheel, one on it, five from there to the hook. So its bend is always where the wheel is, however far it has run."""
    eye, on, mid, off, hook = path[0], path[1], path[4], path[7], path[8]
    return [eye.lerp(on, k / 8) for k in range(9)] + [mid] + [off.lerp(hook, k / 4) - Vector((0.0, 0.0, sag * math.sin(math.pi * k / 4))) for k in range(5)]


class Lead:
    """The line from the upper block over the leading block to the hook: where all of it is when the hook's eye is at a place."""

    def __init__(self):
        self.arm = 0.055 + 0.005 + 0.012 + 0.030 * 1.55                                       # from the upper block's middle to its eye
        axis = (Vector((RING.x, RING.y - WHEEL, RING.z - LEADS)) - STAPLE).normalized()
        self.rest_free = 0.36
        self.whole = None
        at = self.lie(RING + DOWN * 0.5, STAPLE + axis * ((UPPER - STAPLE.z) / axis.z))
        self.rest_hook = at["off"] + DOWN * self.rest_free
        at = self.lie(self.rest_hook, STAPLE + axis * ((UPPER - STAPLE.z) / axis.z))
        self.whole = (at["on"] - at["eye"]).length + at["arc"] + self.rest_free

    def lie(self, hook, middle=None):
        """`middle`: the upper block's, when the line's length is not known yet."""
        one, two, centre = (STAPLE - RING).normalized(), DOWN, RING + DOWN * LEADS
        for _k in range(8):                                                                   # the block looks between its two parts of line, which run off its wheel
            axis = (one + two).normalized()
            across = one.cross(two) + ACROSS * 0.10
            across = (across - axis * across.dot(axis)).normalized()
            centre = RING + axis * LEADS
            on, off = centre + one.cross(across).normalized() * WHEEL, centre + across.cross(two).normalized() * WHEEL
            one, two = (STAPLE - on).normalized(), (hook - off).normalized()
        a, b = (on - centre).normalized(), (off - centre).normalized()
        angle = a.angle(b)
        if a.cross(b).dot(across) > 0.0:                                                      # the way round the back of the wheel
            angle = math.tau - angle if angle < math.radians(60.0) else angle
        arc = [centre + (Matrix.Rotation(-angle * k / 6, 3, across) @ a) * WHEEL for k in range(7)]
        if (arc[-1] - off).length > 0.02:
            arc = [centre + (Matrix.Rotation(angle * k / 6, 3, across) @ a) * WHEEL for k in range(7)]
        round_ = angle * WHEEL
        far = (hook - off).length
        eye = middle - one * self.arm if middle is not None else on + one * max(0.0, self.whole - round_ - far)
        return {"on": on, "off": off, "arc": round_, "eye": eye, "path": [eye, *arc, hook], "block": frame(centre, axis, across), "one": one, "two": two, "upper": frame(eye + one * self.arm, -one, ACROSS)}


def tackle(t, notes):
    m, line = t.m, Lead()
    t.line = line
    at = line.lie(line.rest_hook)
    axis = -at["one"]                                                                         # up along the tackle
    stand = lambda z: at["upper"] if z == UPPER else frame(STAPLE + axis * ((z - STAPLE.z) / axis.z), axis, ACROSS)       # x to the right, y along the bridge, z up
    t.line_rest, t.foreign = at, {"cord": ("far.%d" % (len(t.ropes["far"]["points"]) - 1),)}   # bones that a rope only borrows
    # the lower block, on an iron staple in the side beam's top
    half = pulley(t, stand(LOWER), 3, "still", 0.037, 0.055, 0.009, 0.015, 0.031)
    strop(t, stand(LOWER), "still", half, 0.055, 0.012, 0.026, -1.0)
    m.sweep([(STAPLE.x - 0.030, STAPLE.y, BEAM - 0.004), (STAPLE.x - 0.030, STAPLE.y, BEAM + 0.022), (STAPLE.x - 0.014, STAPLE.y, BEAM + 0.036), (STAPLE.x + 0.014, STAPLE.y, BEAM + 0.036), (STAPLE.x + 0.030, STAPLE.y, BEAM + 0.022),
             (STAPLE.x + 0.030, STAPLE.y, BEAM - 0.004)], [(0.006, 0.0), (0.0, 0.006), (-0.006, 0.0), (0.0, -0.006)], "iron", (0.0, 1.0, 0.0))
    t.tie(t.last(), "still")
    # the upper one
    t.bone("upper", at["upper"].translation)
    pulley(t, stand(UPPER), 3, "upper", 0.037, 0.055, 0.009, 0.015, 0.031)
    strop(t, stand(UPPER), "upper", half, 0.055, 0.012, 0.030)
    # six parts of line between them, and the fall
    low, high = stand(LOWER), stand(UPPER)
    for (xa, ya), (xb, yb) in (((-0.030, -0.024), (-0.030, -0.024)), ((-0.030, 0.0), (-0.030, 0.0)), ((-0.030, 0.024), (-0.030, 0.024)), ((0.030, 0.0), (0.030, 0.0)), ((0.030, 0.024), (0.030, 0.024)), ((0.030, -0.024), (0.004, -0.012))):
        m.rope([low @ Vector((xa, ya, 0.020)), high @ Vector((xb, yb, -0.020 if xb == xa else -0.052))], 0.013, sides=4)
        t.tie(t.last(), [{"still": 1.0}] * 4 + [{"upper": 1.0}] * 4)
    top, gap, end = high @ Vector((0.0315, -0.024, 0.004)), Vector((-2.224, -0.046, -0.030)), Vector((-2.222, -0.042, -0.62))
    points = [top, *[top.lerp(gap, k / 8) for k in range(1, 9)], end]
    t.rope("fall", points, 0.015, 5, {0: "upper", 2: "fall.1", 4: "fall.2", 6: "fall.3", 8: "still"})
    # the leading block on its eye bolt
    t.bone("leading", at["block"].translation)
    turn = at["block"] @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Rotation(math.radians(-90.0), 4, "Z")   # its z towards the ring, its pin along the wheel's axle
    half = pulley(t, turn, 1, "leading", 0.040, 0.046, 0.010, 0.024, 0.026)
    strop(t, turn, "leading", half, 0.046, 0.012, 0.016)
    ring = [RING + Vector((0.0, 0.0, 0.0)) + Vector((0.017 * math.cos(a), 0.0, 0.017 * math.sin(a))) for a in np.arange(8) * math.tau / 8 + 0.3]
    m.solid(shape.tube(ring, 0.005, 4, closed=True), "iron", crease=60.0)
    m.rod(RING + Vector((-0.016, 0.0, 0.0)), (-POST + 0.070, 0.0, RING.z + 0.002), 0.012, sides=6)
    t.tie(m.items[-2:], "still")
    # the line, ring by ring, and the hook
    own = {0: "upper", **{k: "lead.%d" % k for k in (2, 4, 6, 8, 9, 10, 12)}, 14: "hook"}
    t.rope("lead", over_wheel(at["path"]), LEAD, 6, own, lean={8: -1, 10: 1})
    first = len(m.items)
    hook = frame(line.rest_hook, DOWN, (0.0, 1.0, 0.0))                                       # z down along the line, x to the open side
    shank = [(0.0, 0.0, -0.004), (0.001, 0.0, 0.018), (0.000, 0.0, 0.032), (-0.017, 0.0, 0.046), (-0.019, 0.0, 0.064), (-0.004, 0.0, 0.078), (0.015, 0.0, 0.070), (0.021, 0.0, 0.052), (0.026, 0.0, 0.040)]
    m.sweep([Vector(p) for p in shank], [(0.0055 * math.cos(a), 0.0055 * math.sin(a)) for a in np.arange(5) * math.tau / 5], "iron", (0.0, 1.0, 0.0), hook, 50.0, taper=[1.0, 1.0, 1.1, 1.3, 1.45, 1.5, 1.2, 0.85, 0.35])
    m.eye(hook @ Vector((0.0, 0.0, -0.006)), hook.to_3x3() @ Vector((0.0, 1.0, 0.0)), 0.012, 0.010, 1.35, 90.0, 4, 8)
    m.wound(hook @ Vector((0.0, 0.0, -0.034)), (0.0, 0.0, 1.0), (0.010, 0.010), 0.007, 3, corner=0.004, step=0.024, sides=3)
    t.tie(m.items[first:], "hook")
    # the loop on the light pole's end, for the hook
    pole = [n for n in notes if n.kind == "pole" and n.thick == 0.104][0]
    a, b = Vector(pole.a), Vector(pole.b)
    t.loop_root, t.loop_axis = a.lerp(b, (0.548 - a.y) / (b.y - a.y)), (b - a).normalized()    # in the timber's own space
    root = t.by @ t.loop_root
    m.wound(t.loop_root, b - a, (0.050, 0.050), 0.017, 2, corner=0.045, step=0.06, sides=4, by=t.by)
    t.tie(t.last(), "log")
    t.bone("loop", root)
    ring = [(0.0, s * w, -0.054 - z) for s, w, z in ((1, 0.010, 0.0), (1, 0.019, 0.026), (1, 0.017, 0.052), (1, 0.006, 0.070), (-1, 0.006, 0.070), (-1, 0.017, 0.052), (-1, 0.019, 0.026), (-1, 0.010, 0.0))]
    m.rope([root + Vector(p) for p in ring], 0.015, sides=4, closed=True)
    t.tie(t.last(), "loop")


# ------------------------------------------------------------------------------------------------ the sums
BEATS = [(0.75 * k + 0.10, 0.75 * k + 0.50) for k in range(13)]                               # hand over hand: in pull k the rope comes in between these two moments (the shared table)


def pulls(s, first, last):
    """How much of its way a rope has come in that is hauled in equal steps from pull `first` to pull `last`."""
    return sum(soft((s - a) / (b - a)) for a, b in BEATS[first:last + 1]) / (last + 1 - first)


class Log:
    """The timber as a pendulum of two pieces: the ropes, and the stiff part below them. Weights as built; the same sums as sweep_c in make/traps_move.py."""

    def __init__(self, t):
        self.bars = [(Vector(n.a), Vector(n.b), 0.188 if n.thick > 0.3 else n.thick / 2) for n in t.mine if n.kind == "pole"]
        parts = [(a.lerp(b, (k + 0.5) / 6), math.pi * half * half * (b - a).length * 590.0 / 6) for a, b, half in self.bars for k in range(6)]
        self.whole, self.long, self.off = sum(kg for _p, kg in parts), sum(kg * (HEAD - p.z) for p, kg in parts), sum(kg * p.x for p, kg in parts)
        self.lazy = sum(kg * ((HEAD - p.z) ** 2 + p.x ** 2) for p, kg in parts) + 0.5 * 283.0 * 0.188 ** 2
        self.top, self.chafe = LONG - HEAD, 0.35 * 1.2 * G * self.whole * 0.0775
        self.ready, self.spent = [tuple(math.radians(v) for v in HANG[k]) for k in ("ready", "spent")]
        self.back = t.by.inverted()
        self.peg, self.down = on_leg(1, 0.0, DOG), (on_leg(1, 0.0, 0.0) - on_leg(1, 0.0, 1.0)).normalized()
        self.out, self.reach, self.turns = Vector((-self.down.z, 0.0, self.down.x)), DOG - TIP, np.radians(np.arange(0.0, 80.0, 0.5))
        self.root = t.loop_root

    def place(self, r, b, p):
        """Where a point of the stiff part is, x and z."""
        u, v = HEAD - p[2], p[0]
        return PIVOT.x + self.top * math.sin(r) + u * math.sin(b) + v * math.cos(b), PIVOT.z - self.top * math.cos(r) - u * math.cos(b) + v * math.sin(b)

    def body(self, r, b):
        x, z = self.place(r, b, (0.0, 0.0, 0.0))
        return Matrix.Translation((x, 0.0, z)) @ Matrix.Rotation(-b, 4, "Y")

    def rope(self, r, b, wr, wb, p, hold, dy, own, firm, give):
        """A rope from `hold` to the point p, `own` long: how far it is, and what it does to both angles."""
        x, z = self.place(r, b, p)
        dx, dz = x - hold[0], z - hold[2]
        far = math.sqrt(dx * dx + dy * dy + dz * dz)
        if far <= own:
            return far, 0.0, 0.0, 0.0
        u, v = HEAD - p[2], p[0]
        by_r = (dx * self.top * math.cos(r) + dz * self.top * math.sin(r)) / far
        by_b = (dx * (u * math.cos(b) - v * math.sin(b)) + dz * (u * math.sin(b) + v * math.cos(b))) / far
        speed = by_r * wr + by_b * wb
        force = max(0.0, firm * (far - own) + give * speed)
        return far, -force * by_r, -force * by_b, force

    def step(self, dt, r, b, wr, wb, on_r=0.0, on_b=0.0):
        turn, bent = 90.0 * (wb - wr), self.long * math.sin(b - r) + self.off * math.cos(b - r)
        one = self.top * wb * wb * bent - G * self.whole * self.top * math.sin(r) + turn - self.chafe * max(-1.0, min(1.0, wr * 20)) + on_r
        two = -self.top * wr * wr * bent - G * (self.long * math.sin(b) + self.off * math.cos(b)) - turn + on_b
        m11, m12 = self.whole * self.top * self.top, self.top * (self.long * math.cos(b - r) - self.off * math.sin(b - r))
        det = m11 * self.lazy - m12 * m12
        wr, wb = wr + (self.lazy * one - m12 * two) / det * dt, wb + (m11 * two - m12 * one) / det * dt
        return r + wr * dt, b + wb * dt, wr, wb

    def in_its_way(self, r, b):
        """Between which angles a dog would stand in the log (None: nowhere)."""
        x, z = self.place(r, b, (0.0, 0.0, 0.0))
        x, z = x - self.peg.x, z - self.peg.z
        p, q = x * self.down.x + z * self.down.z, x * self.out.x + z * self.out.z
        along_, over = p * np.cos(self.turns) + q * np.sin(self.turns), np.abs(-p * np.sin(self.turns) + q * np.cos(self.turns))
        hit = np.hypot(np.maximum(0.0, along_ - self.reach), np.maximum(0.0, over - 0.0275)) < 0.183
        return (self.turns[hit][0], self.turns[hit][-1]) if hit.any() else None

    def forth(self):
        """The blow falls: it swings to the right, into its check ropes, and comes back on the dogs."""
        (r, b), wr, wb, caught, rows = self.ready, 0.0, 0.0, False, []
        hold, fast, rests, dt = on_leg(-1, 0.159, CHECK), (-0.12, 0.0, 0.14), self.spent[0], 1e-4
        self.pull = 0.0
        for k in range(30000):
            if k % 10 == 0:
                rows.append((r, b))
            if caught:
                ease = 1.0 - math.exp(-dt / 0.13)
                r, b = r + (rests - r) * ease, b + (rests - b) * ease
                continue
            _far, on_r, on_b, force = self.rope(r, b, wr, wb, fast, hold, 0.36, CHECKED, 6.0e4, 0.35 * math.sqrt(6.0e4 * self.whole))
            self.pull = max(self.pull, force)
            r, b, wr, wb = self.step(dt, r, b, wr, wb, on_r, on_b)
            back = self.top * math.cos(r) * wr + HEAD * math.cos(b) * wb < 0
            caught = back and r + b > 0.3 and self.place(r, b, (0.0, 0.0, 0.0))[0] <= PIVOT.x + LONG * math.sin(rests)
        way = Way(self, rows)
        still = 2.35                                                                          # what is left of it fades out until all stands still
        way.rows = [(rests + (r_ - rests) * (1.0 - soft((k * 1e-3 - 1.9) / (still - 1.9))), rests + (b_ - rests) * (1.0 - soft((k * 1e-3 - 1.9) / (still - 1.9)))) for k, (r_, b_) in enumerate(way.rows)]
        angle, speed, last, lift, behind = 0.0, 0.0, None, [], 9.0
        for k in range(3000):
            r, b = way.rows[k]
            x = self.place(r, b, (0.0, 0.0, 0.0))[0]
            speed -= (7.0 + 20.0 * angle + 2.3 * math.sin(angle + math.acos(-self.down.z))) / 0.05 * 1e-3    # the withy and its own weight; how lazy it is: 0.05 kg m2
            angle += speed * 1e-3
            block = self.in_its_way(r, b) if x > 0.8 else None
            if block and angle < block[1] and (angle > sum(block) / 2 or behind > 8.0 and x < 1.78):
                angle, speed = block[1], max(speed, (block[1] - last) * 1e3 if last is not None else 0.0)
            last = block[1] if block else None
            if angle < 0.0:
                angle, speed = 0.0, -0.2 * speed
            if behind > 8.0 and x > 1.78 and (block is None or angle < block[0]):
                behind = k * 1e-3
            lift.append(angle)
        way.lift, way.behind = lift, behind
        return way

    def home(self, hold):
        """The way back: the dogs turn up and shove it over, it swings to the left by itself, the tackle holds it where it turns and hauls it in nine pulls. `hold`: the leading block's ring."""
        r, b = self.spent
        wr = wb = 0.0
        rows, lift, free, own, dt, firm = [], [], False, None, 1e-4, 2.0e5
        dy = (self.root.y - hold.y)
        ends = math.sqrt((self.place(*self.ready, self.root)[0] - hold.x) ** 2 + dy * dy + (self.place(*self.ready, self.root)[1] - hold.z) ** 2)
        angle, speed, self.turned, self.shoved, self.load, start = 0.0, 0.0, None, 0.0, [], None
        up = math.radians(50.0)
        for k in range(102000):
            s = k * dt
            if k % 10 == 0:
                if s < 0.82:
                    angle = up * soft((s - BEATS[0][0]) / 0.36)
                else:                                                                         # let go: the withy presses it down again
                    speed -= (7.0 + 20.0 * angle + 2.3 * math.sin(angle + math.acos(-self.down.z))) / 0.05 * 1e-3
                    angle += speed * 1e-3
                    if angle < 0.0:
                        angle, speed = 0.0, -0.2 * speed
                if not free:
                    while True:
                        block = self.in_its_way(r, b)
                        if block is None or not block[0] - 1e-4 < angle < block[1]:
                            break
                        r, b = r + 1e-4, b + 1e-4
                    self.shoved = max(self.shoved, r - self.spent[0])
                    free = angle > math.radians(12.0) and (block is None or angle >= block[1])
                    if free:
                        start = s
                rows.append((r, b))
                lift.append(angle)
            if not free:
                continue
            on_r = on_b = 0.0
            if own is not None:
                length = own + (ends - self.short - own) * pulls(s, 3, 11)
                _far, on_r, on_b, force = self.rope(r, b, wr, wb, self.root, hold, dy, length, firm, 4200.0)
                if k % 1000 == 0:
                    self.load.append((round(s, 1), round(force)))
            r, b, wr, wb = self.step(dt, r, b, wr, wb, on_r, on_b)
            if own is None and s > 1.0 and self.top * math.cos(r) * wr + HEAD * math.cos(b) * wb >= 0:
                x, z = self.place(r, b, self.root)
                own = math.sqrt((x - hold.x) ** 2 + dy * dy + (z - hold.z) ** 2) - 0.002
                self.turned = s
                self.turned_at = self.place(r, b, (0.0, 0.0, 0.0))
        self.start = start
        way = Way(self, rows)
        way.rows = [tuple(v + (e - v) * soft((k * 1e-3 - BEATS[12][0]) / 0.40) for v, e in zip(row, self.ready)) for k, row in enumerate(way.rows)]
        way.lift = lift
        return way


class Way:
    """A motion of the timber that has been reckoned: angles for each thousandth of a second."""

    def __init__(self, log, rows):
        self.log, self.rows, self.known = log, rows, {}

    def angles(self, s):
        k = min(len(self.rows) - 1.001, max(0.0, s) * 1e3)
        i = int(k)
        (r0, b0), (r1, b1) = self.rows[i], self.rows[i + 1]
        return r0 + (r1 - r0) * (k - i), b0 + (b1 - b0) * (k - i)

    def at(self, s):
        """(its move from where it hangs ready, its own space's matrix)"""
        key = round(s, 6)
        if key not in self.known:
            if len(self.known) > 50:
                self.known.clear()
            here = self.log.body(*self.angles(s))
            self.known[key] = here @ self.log.back, here
        return self.known[key]

    def raised(self, s):
        k = min(len(self.lift) - 1.001, max(0.0, s) * 1e3)
        return self.lift[int(k)] + (self.lift[int(k) + 1] - self.lift[int(k)]) * (k - int(k))


# ------------------------------------------------------------------------------------------------ what is loose
class Loose(Web):
    """Rope as points and links, between the walls it can meet here."""

    def __init__(self, way, t):
        super().__init__()
        self.way, self.t, self.steps, self.rate = way, t, [], 1.0 / FPS / 24

    def lay(self, name, points, stiff=0.62):
        """A rope of the model, each ring a point. Its links are as long as the rope is between its rings; `stiff`: how near to straight three of its rings must stay."""
        run, half = self.t.ropes[name]["run"], {"far": 0.018, "near": 0.018, "a": 0.018, "b": 0.018}.get(name, 0.014)
        got = [self.point(p, 0.032 if name in ("near", "far") and k >= len(points) - 2 else half, 1.0, 0.993) for k, p in enumerate(points)]
        for k, (a, b) in enumerate(zip(got, got[1:])):
            self.link(a, b, 1, run[k + 1] - run[k])
        for k, (a, b) in enumerate(zip(got, got[2:])):
            self.link(a, b, -1, stiff * (run[k + 2] - run[k]), 0.35 if stiff < 0.8 else 0.6)  # it does not fold back on itself, and bends no more than so much from ring to ring
        return got

    def go(self, s):
        while self.now + self.rate * 0.5 < s:
            for do in self.steps:
                do(self.now)
            self.step(self.rate)

    def spots(self, numbers):
        return [Vector(self.p[i]) for i in numbers]


def floor(x, y, z, r, s):
    """The deck, with the slit between two sections."""
    if abs(y) < 0.062 + 0.2 * r or abs(y - 5.0) < 0.062 + 0.2 * r:
        return None
    return deck(x, y, z, r, s)


def rod(a, b, thick):
    """A round thing that stands still, as a wall."""
    a, b = Vector(a), Vector(b)
    way = b - a
    long, low, high = way.dot(way), [min(a[k], b[k]) - thick - 0.03 for k in range(3)], [max(a[k], b[k]) + thick + 0.03 for k in range(3)]

    def touch(x, y, z, r, s):
        if not (low[0] < x < high[0] and low[1] < y < high[1] and low[2] < z < high[2]):
            return None
        p = Vector((x, y, z))
        foot = a + way * max(0.0, min(1.0, (p - a).dot(way) / long))
        d = p - foot
        far = d.length
        if far >= thick + r or far < 1e-6:
            return None
        return tuple(d / far), thick + r - far, (0.0, 0.0, 0.0), 0.35
    return touch


def chest(low, high):
    """A box that stands still, as a wall: out through the side that is nearest."""
    def touch(x, y, z, r, s):
        outs = [(x - low[0] + r, (-1.0, 0.0, 0.0)), (high[0] + r - x, (1.0, 0.0, 0.0)), (y - low[1] + r, (0.0, -1.0, 0.0)), (high[1] + r - y, (0.0, 1.0, 0.0)), (high[2] + r - z, (0.0, 0.0, 1.0))]
        deep, way = min(outs)
        return (way, deep, (0.0, 0.0, 0.0), 0.3) if deep > 0.0 else None
    return touch


def timber(way, bars):
    """The log and its light poles as a wall that moves."""
    def touch(x, y, z, r, s):
        here = way.at(s)[1]
        cx, cz, c, d = here[0][3], here[2][3], here[0][0], here[0][2]                         # its middle; its x looks along (c, .., -d)
        fore, up = (x - cx) * c - (z - cz) * d, (x - cx) * d + (z - cz) * c
        if abs(fore) > 0.62 or up > 0.30 or up < -0.75:
            return None
        spot = Vector((fore, y, up))
        for a, b, half in bars:
            line = b - a
            foot = a + line * max(0.0, min(1.0, (spot - a).dot(line) / line.dot(line)))
            off = spot - foot
            far = off.length
            if 1e-6 < far < half + r:
                n = off / far
                before = way.at(s - 1e-3)[1] @ foot
                now = here @ foot
                return (n.x * c + n.z * d, n.y, -n.x * d + n.z * c), half + r - far, tuple((now - before) * 1e3), 0.35
        return None
    return touch


# ------------------------------------------------------------------------------------------------ poses
class Poses:
    """One clip: for each picture the move of every bone from where it was built."""

    def __init__(self, t, count):
        self.t, self.count, self.rows, self.sides = t, count, [{b: Matrix() for b in t.spots} for _k in range(count + 1)], {}

    def built(self, name):
        """The frames of a rope's rings as they were built."""
        about = self.t.ropes[name]
        return about.setdefault("frames", frames(about["points"], about["side"], about["lean"], split=about["split"]))

    def rope(self, f, name, points, turn=None, calm=0.0, small=1.0, side=None, comes=None, goes=None):
        """The bones of a rope whose rings lie at these points. `turn`: what the thing it is tied to has turned since the building (none: it is loose, and is not twisted from one picture to the next);
        `calm`: how near it is to how it was built (1: exactly there); `small`: how large it is drawn, all of it or ring by ring; `side`: where its first ring's x looks; `comes`, `goes`: as in `frames`. Gives the rings' frames."""
        about = self.t.ropes[name]
        rest, split = self.built(name), about["split"]
        points = [Vector(p).lerp(q, calm) for p, q in zip(points, about["points"])]
        if turn is not None:
            side = turn @ about["side"]
        elif side is None:
            way = (points[1] - points[0]).normalized()
            old_way, side = self.sides.get(name, (way, about["side"]))
            side = old_way.rotation_difference(way) @ side
            side = (side - way * side.dot(way)).normalized()
            self.sides[name] = way, side
        got = frames(points, side, about["lean"], comes, goes, split)
        for k, (bone, now) in enumerate(zip([about["bones"].get(k) for k in range(len(points))], got)):
            if bone is None or bone in ("still", "log", "upper") or bone in self.t.foreign.get(name, ()):
                continue
            turned_ = (now.to_3x3() @ rest[k].to_3x3().transposed()).to_quaternion()
            if calm > 0.0:
                turned_ = turned_.slerp(Quaternion(), calm) if turned_.dot(Quaternion()) >= 0.0 else (-turned_).slerp(Quaternion(), calm)
            size, spot = small[k] if isinstance(small, (list, tuple)) else small, points[k]
            if k in split:                                                                    # the middle of its two rings lies beside the point, the more the sharper the bend: where it was, and where it is now
                was, now_ = ((q[k - 1] + q[k + 1]) * 0.125 - q[k] * 0.25 for q in (about["points"], points))
                spot = spot + now_ - turned_ @ was * size
            self.rows[f][bone] = Matrix.LocRotScale(spot, turned_, Vector((size, size, size))) @ Matrix.Translation(-about["points"][k])
        return got

    def put(self, f, bone, matrix):
        self.rows[f][bone] = matrix


def bodies(p, f, way, s):
    """What goes with the timber: the log, the ropes it hangs on, dogs and withies."""
    log, t = way.log, p.t
    p.put(f, "log", way.at(s)[0])
    r, _b = way.angles(s)
    lean = lambda r_: math.atan2(log.top * math.sin(r_), RIDGE - PIVOT.z + log.top * math.cos(r_))
    p.put(f, "hang", turned("Y", -math.degrees(lean(r) - lean(log.ready[0])), (PIVOT.x, 0.0, RIDGE)))
    for k, late in enumerate((0.0, 0.012)):
        turn = turned("Y", -math.degrees(way.raised(s - late)), (log.peg.x, 0.0, log.peg.z))
        p.put(f, "dog.%d" % k, turn)
        tip = t.spots["withy.%d" % k]
        p.put(f, "withy.%d" % k, Matrix.Translation(turn @ tip - tip))


def line_up(p, f, hook, calm=0.0, sag=0.0):
    """The tackle, when the hook's eye is there."""
    t, line = p.t, p.t.line
    at, rest = line.lie(hook), t.line_rest
    p.put(f, "upper", at["upper"] @ rest["upper"].inverted())
    p.put(f, "leading", at["block"] @ rest["block"].inverted())
    p.rope(f, "lead", over_wheel(at["path"], sag), (at["upper"] @ rest["upper"].inverted()).to_3x3(), calm)
    return at


def fall(p, f, much):
    """The part of the line one pulls at: from the upper block down through the slit. `much`: how far a hand draws it to itself."""
    t = p.t
    points = list(t.ropes["fall"]["points"])
    top, gap = p.rows[f]["upper"] @ points[0], points[8]
    bow = Vector((0.84, -0.52, -0.12)) * (much * (top - gap).length)
    points = [top.lerp(gap, k / 8) + bow * math.sin(math.pi * k / 8) for k in range(9)] + points[9:]
    p.rope(f, "fall", points, p.rows[f]["upper"].to_3x3())


def seat(t, here, look_):
    """Where the loop's root is when the loop looks there: it lies on the pole, on the side to which it is drawn."""
    axis = here.to_3x3() @ t.loop_axis
    side = look_ - axis * look_.dot(axis)
    return here @ t.loop_root + (side.normalized() - look_) * 0.054 if side.length > 1e-3 else here @ t.loop_root


def loop(p, f, way, s, look_):
    """The rope loop on the light pole looks there."""
    t = p.t
    look_ = Vector(look_).normalized()
    root, rest = seat(t, way.at(s)[1], look_), t.spots["loop"]
    p.put(f, "loop", Matrix.Translation(root) @ DOWN.rotation_difference(Vector(look_).normalized()).to_matrix().to_4x4() @ Matrix.Translation(-rest))


FARPOST = (-2.556, 4.899, -1.0), (-2.444, 5.103, 1.103)                                        # the bridge's own post there, and the next section's behind it
HIDE = Vector((-2.70, 0.40, -0.60))                                                           # out of sight, for what is gone


def away(p, f, bones):
    for bone in bones:
        p.put(f, bone, Matrix.Translation(HIDE) @ Matrix.Scale(0.001, 4) @ Matrix.Translation(-p.t.spots[bone]))


# ------------------------------------------------------------------------------------------------ the rail's side of the far rope, and the thin cord
class Rail:
    """Where the far rope and its cord lie between the pin and the near post."""

    def __init__(self, t):
        rope = t.ropes["far"]
        self.t, self.first, self.second = t, rope["points"][t.bend - 1], rope["points"][t.bend]
        self.arc = rope["run"][t.bend] - rope["run"][t.bend - 1]
        self.way = (rope["points"][-1] - self.second).normalized()
        self.guide = t.ropes["cord"]["points"][t.guide]

    def sunk(self, y, thick):
        """How high a rope's middle is that lies on the rail's rope."""
        return 1.018 - 0.036 * math.sin(math.pi * share(y / 5.0)) + 0.031 + thick / 2

    def spot(self, u, low):
        """`u`: so far from the pin towards the near post (under 0: round the pin); `low`: 0 tight, 1 lying on the rail."""
        if u < 0.0:
            return self.second.lerp(self.first, min(1.0, -u / self.arc))
        p = self.second + self.way * u
        p.z += (self.sunk(p.y, 0.036) - p.z) * low * soft(u / 0.45)
        return p

    def cord(self, end, beyond, low, full):
        """The cord's rings from the guide to the eye at `end`; `beyond`: the eye is not on the rail but past the pin. `full`: 0: they share the way evenly; 1: six parts as far as the pin (or the eye,
        while that is still on the rail), the others for what is beyond."""
        a, b, pin = self.guide, Vector(end), self.second + Vector((-0.012, 0.014, 0.004))
        lies = lambda p, v: Vector((p.x, p.y, p.z + (min(p.z, self.sunk(p.y, 0.009)) - p.z) * low * soft(v / 0.40) * soft((1.0 - v) / 0.40)))
        turn = pin if beyond else b
        one, two = (turn - a).length, (b - turn).length
        edge = turn.lerp(b, min(1.0, 0.08 / max(two, 0.08))).lerp(Vector((-2.436, 4.930, 1.110)), soft((two - 0.10) / 0.30))      # it leaves the post's head over its edge
        middle = edge.lerp(b, 0.5)
        middle.z = max(0.006 if middle.x > -2.40 else -1.0, middle.z - 0.55 * min(1.0, two / 1.5) * soft((1.3 - b.z) / 0.6))
        path, out = [turn, edge, middle, b], []
        three = runs(path)
        for k in range(1, 9):
            far = k / 9 * (one + three[-1])
            to = k / 6 * one if k <= 6 else one + three[k - 6]
            far += (to - far) * full
            out.append(lies(a.lerp(turn, far / one), far / one) if far <= one else along(path, far - one))
        return out


def cord(p, f, rail, end, beyond, low, full, calm=0.0):
    points = list(p.t.ropes["cord"]["points"])
    points[4:12] = rail.cord(end, beyond, low, full)
    points[12] = Vector(end)
    p.rope(f, "cord", points, Matrix.Identity(3), calm)


# ------------------------------------------------------------------------------------------------ the check ropes while they run off the legs
ENDS, ON_LOG = (0.330, 4.670), 0.204                                                         # where the log ends; how far from its middle a rope lies on it


def hanging(a, b, long, places):
    """A rope `long` metres long hangs from a to b: where it is at these distances from a."""
    flat, rise = Vector((b.x - a.x, b.y - a.y, 0.0)), b.z - a.z
    wide = max(0.02, flat.length)
    if long < 1.0002 * math.hypot(wide, rise):
        return [a.lerp(b, min(1.0, far / long)) for far in places]
    flat = flat.normalized()
    much = math.sqrt(long * long - rise * rise) / wide
    x = math.sqrt(6.0 * (much - 1.0)) if much < 3.0 else math.log(2.0 * much) + math.log(math.log(2.0 * much))
    for _k in range(30):
        x -= (math.sinh(x) - much * x) / max(1e-9, math.cosh(x) - much)
    size, first = wide / (2.0 * x), math.atanh(rise / long) - x
    out = []
    for far in places:
        u = math.asinh(math.sinh(first) + min(far, long) / size)
        out.append(a + flat * (size * (u - first)) + Vector((0.0, 0.0, size * (math.cosh(u) - math.cosh(first)))))
    return out


class Check:
    """One check rope: laid up along the leg as far as `w`, from there free to the log."""

    def __init__(self, t, side):
        self.about = t.ropes["check." + side]
        self.points, self.run, self.stowed = self.about["points"], self.about["run"], self.about["run"][18]
        self.end, self.w = self.points[-1], self.stowed

    def free(self, w, to, here):
        """The rings beyond `w`, on a line that hangs. `here`: the timber's own space; what would be inside the log lies on it, over its top."""
        off, own = along(self.points[:19], w), self.run[-1]
        far = (to - off).length
        slack = max(0.0, own - w - far)
        deep = math.sqrt(0.375 * slack * max(0.05, far))
        out = []
        for p, r in zip(self.points, self.run):
            if r <= w + 1e-6:
                out.append(Vector(p))
            else:
                v = (r - w) / (own - w)
                q = here.inverted() @ (off.lerp(to, v) - Vector((0.0, 0.0, 4.0 * deep * v * (1.0 - v))))
                if ENDS[0] < q.y < ENDS[1] and math.hypot(q.x, q.z) < ON_LOG and v < 0.99:
                    a = max(math.radians(-45.0), min(math.radians(110.0), math.atan2(q.x, q.z)))
                    q = Vector((ON_LOG * math.sin(a), q.y, ON_LOG * math.cos(a)))
                out.append(here @ q)
        return out

    def over_log(self, start, to, here, long, places):
        """From `start` to its tie, `long` metres of it: it hangs, and what would run into the log lies round on it instead. Where it is at these distances from `start`."""
        back, off = here.inverted(), ON_LOG + 0.008                                           # a little off it: between two rings it runs straight
        tie = back @ to
        angle, lean = math.atan2(tie.x, tie.z), min(0.45, 0.8 * min(tie.y - ENDS[0], ENDS[1] - tie.y) / 0.42) * (-1.0 if tie.y < 2.5 else 1.0)

        def lies(arc):
            a = angle + arc / math.hypot(1.0, lean) / off
            return here @ Vector((off * math.sin(a), tie.y + lean * arc, off * math.cos(a)))

        def clear(arc):
            for q in hanging(start, lies(arc), long - arc, [long - arc - far for far in (0.03, 0.06, 0.10, 0.15, 0.21, 0.28, 0.36) if far < long - arc]):
                q = back @ q
                if ENDS[0] < q.y < ENDS[1] and math.hypot(q.x, q.z) < off - 0.001:
                    return False
            return True
        least, most = 0.0, min(0.42, 0.8 * long)
        if clear(0.0):
            most = 0.0
        for _k in range(14 if most else 0):
            half = (least + most) / 2
            least, most = (least, half) if clear(half) else (half, most)
        loose = iter(hanging(start, lies(most), long - most, [far for far in places if far <= long - most]))
        return [next(loose) if far <= long - most else lies(max(0.0, long - far)) for far in places]

    def taken_up(self, w, to, here):
        """The rings while it is laid up again: on the leg as far as `w`, then round in a loop of a hand's width, then hanging to the log."""
        own, laid_ = self.run[-1], self.points[:19]
        if w <= 0.0:
            off, turn, before = self.points[0], 0.0, DOWN
        else:
            off, turn = along(laid_, w), min(0.27, 0.45 * (own - w)) * soft(w / 0.15)
            before = (off - along(laid_, w - 0.12)) / 0.12                                    # shorter where the rope turns on the leg: there it is the loop that counts
        grain = (self.points[0] - self.points[4]).normalized()                                # the leg's own way, upward
        aside = Vector((-grain.z, 0.35 if off.y < 2.5 else -0.35, grain.x)).normalized()
        start, bow = off, [off]
        for _k in range(6 if turn > 0.0 else 0):
            after = self.over_log(start, to, here, own - w - turn, (0.0, 0.02))
            after = (after[1] - after[0]).normalized()
            back, bow = 0.6 * (1.0 - before.dot(after)), [off]
            for j in range(27):
                v = (j + 0.5) / 27
                bow.append(bow[-1] + (before * (1.0 - v) ** 2 + aside * (2.0 * v * (1.0 - v) * back) + after * v * v).normalized() * (turn / 27))
            start = bow[-1]
        free_ = [k for k in range(len(self.run)) if self.run[k] > w + 1e-6]
        there = dict(zip(free_, self.over_log(start, to, here, own - w - turn, [max(0.0, self.run[k] - w - turn) for k in free_])))
        out = []
        for k, r in enumerate(self.run):
            q = Vector(self.points[k]) if k not in there else between(np.array(bow), turn / 27, r - w) if r < w + turn else there[k]
            if k in there and k < len(self.run) - 1:                                          # what would be inside the log lies on it
                q = here.inverted() @ q
                if ENDS[0] < q.y < ENDS[1] and math.hypot(q.x, q.z) < ON_LOG:
                    a = max(0.0, min(math.radians(125.0), math.atan2(q.x, q.z)))
                    q = Vector((ON_LOG * math.sin(a), q.y, ON_LOG * math.cos(a)))
                q = here @ q
            out.append(q)
        return out

    def torn(self, to):
        """How much of it is still laid up when the log's end of it is there."""
        while self.w > 0.0 and self.w + (along(self.points[:19], self.w) - to).length > self.run[-1] + 1e-4:
            self.w -= 0.01
        self.w = max(0.0, self.w)
        return self.w


# ------------------------------------------------------------------------------------------------ the first clip: the blow
def sweep(t, log, tell):
    way, count = log.forth(), round(SWEEP * FPS)
    p, web, rail = Poses(t, count), Loose(way, t), Rail(t)
    at_log = lambda spot: (lambda s: way.at(s)[0] @ spot)
    ropes = t.ropes
    near = web.lay("near", ropes["near"]["points"])
    web.led[near[0]] = at_log(ropes["near"]["points"][0])
    far, run = web.lay("far", ropes["far"]["points"]), ropes["far"]["run"]
    web.led[far[0]] = at_log(ropes["far"]["points"][0])
    a, b = web.lay("a", ropes["a"]["points"], 0.86), web.lay("b", ropes["b"]["points"], 0.90)
    loop_ = [web.point(way.at(0.0)[1] @ t.loop_root, 0.0), web.point(t.spots["loop"] + DOWN * 0.10, 0.008, 1.0, 0.985)]
    web.link(*loop_)
    web.led[loop_[0]] = lambda s: way.at(s)[1] @ t.loop_root

    # the far rope runs along the rail and round the pin, at first because the log draws it, then because it is on its way
    here = {"at": run[t.bend], "speed": 0.0, "low": 0.0, "off": None}

    def spool(s):
        tie = way.at(s + web.rate)[0] @ ropes["far"]["points"][0]
        need = (tie - rail.first).length + rail.arc
        here["speed"] = max(0.0, here["speed"] - 3.0 * web.rate)
        moved = here["at"] + here["speed"] * web.rate
        if need > moved:
            here["speed"], moved = min(6.0, (need - here["at"]) / web.rate), need
        here["at"], here["low"] = moved, soft(s / 0.30)
        for k, i in enumerate(far[1:], 1):
            if i in web.led and run[k] < here["at"] - rail.arc:
                del web.led[i]
        if here["off"] is None and far[-1] not in web.led:
            here["off"] = s
    for k, i in enumerate(far[1:], 1):
        if k >= t.bend - 1:
            web.led[i] = lambda s, k=k: rail.spot(run[k] - here["at"], here["low"])
    web.steps.append(spool)
    leg = [rod(on_leg(-1, y, 0.0), on_leg(-1, y, 2.6), 0.070) for y in (0.075, 4.925)]
    pin = rod(t.pin - Vector((0.0, 0.0, 0.05)), t.pin + Vector((0.0, 0.0, 0.09)), 0.017)
    web.walls += [(near, deck), (far, deck), (far, leg[1]), (far, pin), (far, chest(*FARPOST)), (a, leg[0])]
    light = timber(way, [b_ for b_ in log.bars if abs(b_[2] - 0.052) < 1e-6])
    web.walls += [(near[1:], lambda *spot: light(*spot) if spot[4] > 0.3 else None), (far[1:7], lambda *spot: light(*spot) if spot[4] > 0.3 else None)]

    # the two new ropes, cut: they spring back, slip out of the eyes and are gone: one through the slit between the sections, one over the rail
    hitch = {i: Vector(web.p[i]) for i in (a[0], b[0])}
    web.led[a[0]] = lambda s: Vector(web.p[near[-1]]) + (hitch[a[0]] - ropes["near"]["points"][-1])
    web.led[b[0]] = lambda s: Vector(web.p[far[-1]]) + (hitch[b[0]] - ropes["far"]["points"][-1])
    for i, k in zip(a, range(4)):
        web.v[i] = [0.4 + 0.75 * k, 0.1 + 0.25 * k, 0.3 + 0.45 * k]
    for i, k in zip(b, range(6)):
        web.v[i] = [-0.95, 0.7 + 0.35 * k, 0.75 + 0.18 * k]

    def fly(s):
        if s > 0.055:
            for i in (a[0], b[0]):
                if i in web.led:
                    del web.led[i]
                    web.v[i] = [0.5, 0.0, 0.4] if i == a[0] else [-0.9, 1.1, 0.8]
        for numbers, spot, firm in ((a, (-1.86, -0.030), 110.0), (b, (-2.76, None), 40.0)):
            for i in numbers:
                if i in web.led:
                    continue
                x, v = web.p[i], web.v[i]
                v[0] += (firm * (spot[0] - x[0]) - 13.0 * v[0]) * web.rate * soft((s - 0.05) / 0.1)
                if spot[1] is not None:
                    v[1] += (firm * (spot[1] - x[1]) - 13.0 * v[1]) * web.rate * soft((s - 0.05) / 0.1)
    web.steps.append(fly)
    web.walls.append((a, floor))

    checks = {side: Check(t, side) for side in "ab"}
    kept_ = {"near": [], "far": [], "a": [], "b": [], "loop": [], "at": []}
    more = round(1.6 * FPS)                                                                   # it is reckoned on until all has come to rest: there the clip ends
    for f in range(count + more + 1):
        web.go(f / FPS)
        for name, numbers in (("near", near), ("far", far), ("a", a), ("b", b), ("loop", loop_)):
            kept_[name].append(web.spots(numbers))
        kept_["at"].append((here["at"], here["low"]))
    t.far_off = here["off"]
    torn = {side: [] for side in "ab"}
    for k in range(round(SWEEP * 100) + 1):
        for side, one in checks.items():
            torn[side].append(one.torn(way.at(k / 100)[0] @ one.end))
    when = [next((k / 100 for k in range(len(torn["a"])) if torn["a"][k] < 0.62 - (0.30 if j else 0.0)), 1.2) for j in (0, 1)]  # a string is free when the rope under it is gone
    gone = {}

    def belly(name, first, points, much):
        """What hangs outside stands off the post a little, now that nothing pulls on it."""
        run_ = ropes[name]["run"]
        for k in range(first + 1, len(points) - 1):
            points[k] = points[k] + Vector((-0.012 * much * math.sin(math.pi * (run_[k] - run_[first]) / (run_[-1] - run_[first])), 0.0, 0.0))
    for f in range(1, count + 1):
        s = f / FPS
        bodies(p, f, way, s)
        settle = soft((s - 1.85) / 0.60)
        calmed = {name: [q.lerp(e, settle) for q, e in zip(kept_[name][f], kept_[name][-1])] for name in ("near", "far", "loop")}
        turn = way.at(s)[0].to_3x3()
        p.rope(f, "near", calmed["near"], turn)
        p.rope(f, "far", calmed["far"], turn)
        last = ropes["cord"]["bones"][12]
        cord(p, f, rail, p.rows[f][last] @ ropes["cord"]["points"][12], here["off"] is not None and s > here["off"], soft(s / 0.4), soft((s - (here["off"] or 9.0) + 0.45) / 0.45))
        loop(p, f, way, s, calmed["loop"][1] - calmed["loop"][0])
        for name, deepest in (("a", -0.55), ("b", -0.62)):
            if name in gone or max(q.z for q in kept_[name][f]) < deepest or s > 1.3:
                gone.setdefault(name, s)
                away(p, f, ropes[name]["bones"].values())
            else:
                p.rope(f, name, kept_[name][f])
        # the ends on the block spring back a little and lie down
        spring, down = soft(s / 0.06), soft((s - 0.04) / 0.16)
        hop = 0.030 * math.sin(math.pi * share(s / 0.20))
        points = list(ropes["stub.a"]["points"])
        points[0] = points[0] + Vector((-0.026, 0.004, 0.001)) * spring + Vector((0.0, 0.0, hop))
        points[1] = points[1] + Vector((-0.008, 0.001, 0.001)) * spring + Vector((0.0, 0.0, hop * 0.4))
        points[2] = points[2] + Vector((-0.006, 0.0, 0.004)) * spring
        belly("stub.a", 2, points, spring)
        p.rope(f, "stub.a", points, Matrix.Identity(3))
        points = list(ropes["stub.b"]["points"])
        for k, (to, high) in enumerate((((-2.524, 0.070, 1.2185), 1.3), ((-2.541, 0.050, 1.2185), 0.9), ((-2.563, 0.030, 1.2185), 0.5))):
            points[k] = points[k].lerp(Vector(to), down) + Vector((-0.010 * spring * (1.0 - down), 0.0, hop * high))
        belly("stub.b", 3, points, spring)
        p.rope(f, "stub.b", points, Matrix.Identity(3))
        for side, one in checks.items():
            p.rope(f, "check." + side, one.free(float(np.interp(s, np.arange(len(torn[side])) / 100, torn[side])), way.at(s)[0] @ one.end, way.at(s)[1]), Matrix.Identity(3))
        for k, (far_, low) in enumerate(((2.18, 0.105), (2.48, 0.140))):
            slid = min(far_ - low, 0.5 * 5.2 * max(0.0, s - when[k]) ** 2)
            p.put(f, "string.%d" % k, Matrix.Translation(on_leg(-1, 0.0, far_ - slid) - on_leg(-1, 0.0, far_)))
        # the blow shakes the stowed hook
        shiver = 0.020 * math.exp(-s / 0.45) * math.sin(math.tau * s / 1.15) * (1.0 - soft((s - 1.7) / 0.6))
        line_up(p, f, t.line.rest_hook + Vector((shiver * 0.6, shiver, 0.0)))
        fall(p, f, 0.0)
    if tell:
        marks = [way.log.place(*way.rows[k], (0.0, 0.0, 0.0)) for k in range(2500)]
        first = lambda x: next((k * 1e-3 for k in range(2500) if marks[k][0] >= x), None)
        far_right = max(range(2500), key=lambda k: marks[k][0])
        print("tell: %.0f kg; in the middle after %.2f s, at x 1.5 after %.2f, farthest right x %.2f after %.2f; the dogs go up to %.0f degrees, behind it after %.2f; check ropes %.1f kN; the far rope leaves the pin after %.2f s; pieces gone %s; strings loose %s" % (
            log.whole, first(0.0), first(1.5), marks[far_right][0], far_right * 1e-3, math.degrees(max(way.lift)), way.behind, log.pull / 1e3, here["off"] or -1, gone, when))
    t.end = {"near": kept_["near"][-1], "far": kept_["far"][-1], "loop": kept_["loop"][-1], "check": {side: one.free(torn[side][-1], way.at(SWEEP)[0] @ one.end, way.at(SWEEP)[1]) for side, one in checks.items()}}
    return p


# ------------------------------------------------------------------------------------------------ the new ropes and the old ends
APART = Vector((0.30, 0.20, 0.93)).normalized()                                               # the end of a new rope never looks along this: it tells how the rope is turned about itself, so that it lands as it will lie


class Thrown:
    """A new holding rope on its way: in one bow out of the hand and over the block, its end round to the eye, hanging in a bow between the two, then drawn tight."""

    def __init__(self, t, name, hand, over_, slack, later):
        one, two = t.ropes[name], t.ropes["stub." + name]
        self.points, self.run = one["points"] + two["points"], one["run"] + [one["run"][-1] + r for r in two["run"]]
        self.about, self.cut, self.long, self.edge, self.top = one, len(one["points"]), self.run[-1], one["run"][-2], one["run"][-1]
        self.slack, self.begins, self.there, self.later = slack, 8.50 + later, 9.04 + later, later
        many = round(self.long / STEP)
        self.piece, self.many = self.long / many, many
        self.places = (np.arange(many) + 0.5) * self.piece
        above = self.points[self.cut] + Vector((-0.03, 0.0, 0.12))
        bow = [hand * (1.0 - v) ** 2 + over_ * (2.0 * v * (1.0 - v)) + above * v * v for v in np.linspace(0.0, 1.0, 41)]
        self.reach = runs(bow)[-1]                                                            # so far is it from the hand to above the block
        way_ = [*bow, bow[-1] + Vector((-0.10, 0.01, -0.12)), bow[-1] + Vector((-0.13, 0.01, -2.2))]
        self.air = spread(looks(way_, np.arange(0.0, self.reach + 1.6, STEP) + STEP / 2), 0.55)
        self.track = line_of(self.air, STEP, 0, hand)

    def lying(self, slack, wide):
        """How it lies over the block, `slack` longer inside than it will be, each bend spread over `wide`: (where it looks, where its places are)."""
        ways = looks(self.points, self.places - slack)
        if slack > 1e-4:                                                                      # between the eye and the block it hangs in a bow
            along_, inner = (self.points[self.cut - 2] - self.points[0]).normalized(), self.edge + slack
            down, short, steep = (DOWN - along_ * DOWN.dot(along_)).normalized(), 6.0 * slack / inner, 0.0
            for _k in range(6):
                steep = math.sqrt(short / (1.0 - steep * steep / 20.0))
            k = self.places < inner
            turn = steep * (1.0 - 2.0 * self.places[k] / inner)[:, None]
            ways[k] = np.cos(turn) * np.array(along_) + np.sin(turn) * np.array(down)
        ways = spread(ways, wide)
        spot = self.points[self.cut] + Vector((-0.15 * wide, 0.0, 0.19 * wide))
        return ways, line_of(ways, self.piece, round((self.top + slack) / self.piece), spot)

    def at(self, s, eye):
        """(its rings, how large each is, how near it is to lying as it was built); `eye`: where its first ring belongs."""
        s -= self.later
        gone = (self.reach + self.long - self.top) * (1.0 - (1.0 - share((s + self.later - self.begins) / (self.there - self.begins))) ** 1.5)
        out = np.array([gone - self.long + r for r in self.run])                              # how far each ring is out of the hand
        sizes = [max(0.001, soft(x / 0.07)) for x in out]
        swing, drawn = soft((s - 8.86) / 0.36), soft((s - 9.14) / 0.30)
        if swing <= 0.0:
            return [between(self.track, STEP, x) + Vector(self.air[0]) * min(0.0, x) for x in out], sizes, 0.0
        there, line = self.lying(self.slack * (1.0 - drawn), 0.42 * (1.0 - drawn))
        here = self.air[np.clip(((gone - self.long + self.places) / STEP).astype(int), 0, len(self.air) - 1)]
        angle = np.arccos(np.clip((here * there).sum(1), -0.9999, 0.9999))[:, None]           # each piece turns from where it looks in the air to where it will look
        ways = (np.sin((1.0 - swing) * angle) * here + np.sin(swing * angle) * there) / np.sin(angle)
        k = round(self.top / self.piece)
        spot = between(self.track, STEP, gone - self.long + self.top).lerp(Vector(line[k]), swing)
        line = line_of(ways, self.piece, k, spot)
        off = (np.array(eye) - line[0]) * soft((s - 8.94) / 0.28)
        line[:k] += off * ((1.0 - np.arange(k) / k) ** 2)[:, None]
        taut = soft((s - 9.38) / 0.12)
        return [between(line, self.piece, r) for r in self.run], sizes, taut

    def side(self, points):
        """Where its first ring's x looks."""
        then, now = [(q[1] - q[0]).normalized() for q in (self.about["points"], points)]
        one, two = [(APART - way * APART.dot(way)).normalized() for way in (then, now)]
        return Matrix.Rotation(math.atan2(one.cross(self.about["side"]).dot(then), one.dot(self.about["side"])), 3, now) @ two


def slipped(points, run, s):
    """An old end, so long after it came loose: its own weight draws it out of the lashing and over the block's edge, and it falls outside. (None: it is out of sight.)"""
    fall_ = 3.4 * max(0.0, s) ** 2
    if fall_ > 1.75:
        return None
    if s <= 0.0:
        return list(points)
    wide, begin = 0.30 * soft(s / 0.22), 0.40
    places = np.arange(-begin, run[-1] + 1.80, STEP) + STEP / 2
    line = line_of(spread(looks([*points, points[-1] + DOWN * 2.0], places), wide), STEP, round(begin / STEP), points[0] + Vector((-0.15 * wide - 0.10 * soft((s - 0.05) / 0.35), 0.0, 0.19 * wide)))
    much = soft(s / 0.10)
    return [q.lerp(between(line, STEP, begin + r + fall_), much) for q, r in zip(points, run)]


# ------------------------------------------------------------------------------------------------ the second clip: made ready again
def rehang(t, log, first, tell):
    line, rail, ropes, count = t.line, Rail(t), t.ropes, round(REHANG * FPS)
    log.short = 0.018
    way = log.home(RING)
    p, web = Poses(t, count), Loose(way, t)
    p.rows[0] = {k: v.copy() for k, v in first.rows[-1].items()}
    p.sides = dict(first.sides)
    at_log = lambda spot: (lambda s: way.at(s)[0] @ spot)
    near, far = web.lay("near", t.end["near"]), web.lay("far", t.end["far"], 0.76)
    checks = {side: (Check(t, side), web.lay("check." + side, t.end["check"][side], 0.72)) for side in "ab"}
    loop_ = [web.point(t.end["loop"][0], 0.0), web.point(t.end["loop"][1], 0.008, 1.0, 0.985)]
    web.link(*loop_, 0, 0.10)
    web.led[loop_[0]] = lambda s: way.at(s)[1] @ t.loop_root
    web.led[near[0]], web.led[far[0]] = at_log(ropes["near"]["points"][0]), at_log(ropes["far"]["points"][0])
    for one, numbers in checks.values():
        web.led[numbers[0]] = lambda s, q=Vector(one.points[0]): q
        web.led[numbers[-1]] = at_log(one.end)
    leg = [rod(on_leg(-1, y, 0.0), on_leg(-1, y, 4.2), 0.070) for y in (0.075, 4.925)]
    pin = rod(t.pin - Vector((0.0, 0.0, 0.05)), t.pin + Vector((0.0, 0.0, 0.09)), 0.017)
    bars = [log.bars[0]] + [b for b in log.bars if abs(b[2] - 0.052) < 1e-6]
    wood = timber(way, bars)
    web.walls += [(near, deck), (far, deck), (far, leg[1]), (far, pin), (far, chest(*FARPOST)), (checks["a"][1], leg[0]), (checks["b"][1], leg[1]), (checks["a"][1], deck), (checks["b"][1], deck),
                  (checks["a"][1], wood), (checks["b"][1], wood), (near[1:], timber(way, bars[1:])), (far[1:7], timber(way, bars[1:]))]

    # the far rope: its cord draws the eye over the deck to the far post, round the pin and along the rail
    run, start = ropes["far"]["run"], Vector(t.end["far"][-1])
    tie = lambda s: way.at(s)[0] @ ropes["far"]["points"][0]
    need = lambda s: (tie(s) - rail.first).length + rail.arc
    whole = run[-1]
    met = need(BEATS[8][1]) + 0.05                                                            # after pull 8 it is almost tight; then it comes in as the log does
    climb = [start, Vector((-2.08, 4.72, 0.12)), Vector((-2.30, 4.82, 0.66)), Vector((-2.36, 4.87, 1.08)), rail.first + Vector((0.040, 0.004, 0.034)), rail.first, rail.second]
    climb = shape.smooth(climb[:5], 0.05) + climb[5:]
    reach = runs(climb)

    def reel(s):
        """How much of the far rope is still on the log's side of the pin."""
        if s < BEATS[8][1]:
            return whole + (met - whole) * pulls(s, 3, 8)
        v = pulls(s, 9, 11)
        slack = 0.05 * (1.0 - v) + 0.004
        return need(s) + slack
    state = {"at": whole}
    blend = {}

    def led(k):
        """A ring that has come to the pin follows the rail; it takes a moment to get there, so that nothing jumps."""
        i = far[k]
        blend[i] = web.now, Vector(web.p[i])

        def where(s):
            began, was = blend[i]
            return was.lerp(rail.spot(run[k] - state["at"], 0.75 * (1.0 - pulls(s, 9, 11))), soft((s - began) / 0.10))
        web.led[i] = where

    def draw(s):
        state["at"] = min(state["at"], reel(s + web.rate))
        if s >= BEATS[2][1]:
            for k in range(1, len(far)):
                if far[k] not in web.led and run[k] >= state["at"] - rail.arc:
                    led(k)
    web.steps.append(draw)
    web.led[far[-1]] = lambda s: along(climb, reach[-1] * pulls(s, 1, 2))

    def over(s):
        if s >= BEATS[2][1] and far[-1] not in blend:
            led(len(far) - 1)
    web.steps.insert(0, over)

    # after the swing back the check ropes hang under the log: in one pull each is thrown round the log's end, so that it lies over the top again
    flips = {"a": (4.55, 0.55, 0.255), "b": (4.75, 0.55, 4.745)}
    held_ = {}

    def flip(s):
        for side, (one, numbers) in checks.items():
            begin, long, front = flips[side]
            if s < begin:
                continue
            if side not in held_:
                back, held_[side] = way.at(s)[1].inverted(), {}
                for k, (angle, y) in {22: (6.0, 0.03), 21: (52.0, 0.05), 20: (97.0, 0.09), 19: (128.0, 0.13)}.items():
                    was = back @ Vector(web.p[numbers[k]])
                    out = 0.0 if k >= 20 else 0.10
                    end = back @ at_log(one.end)(s)
                    to = Vector(((ON_LOG + out) * math.sin(math.radians(angle)), end.y - y if front < 2.5 else end.y + y, (ON_LOG + out) * math.cos(math.radians(angle))))
                    held_[side][k] = was, to

                    def led_(s_, k=k, was=was, to=to, begin=begin, long=long, front=front):
                        v = soft((s_ - begin) / long)
                        if k == 22:                                                           # so near its tie it can only slide round on the log
                            a, b = math.atan2(was.x, was.z), math.atan2(to.x, to.z)
                            a = a - math.tau if a > 1.0 else a
                            r = math.hypot(was.x, was.z)
                            r, a = max(ON_LOG, r + (ON_LOG - r) * v), a + (b - a) * v
                            q = Vector((r * math.sin(a), was.y + (to.y - was.y) * v, r * math.cos(a)))
                        else:
                            q = was.lerp(to, v)
                            q.y += (front + (22 - k) * (-0.03 if front < 2.5 else 0.03) - q.y) * min(1.0, 1.6 * math.sin(math.pi * v))
                            q.z += 0.10 * math.sin(math.pi * v)
                            r, room = math.hypot(q.x, q.z), min(q.y - ENDS[0], ENDS[1] - q.y)
                            if r < ON_LOG and room > 0.0:                                     # round the log, not through it, until it is in front of its end
                                r = 1.0 + (ON_LOG / r - 1.0) * share(room / 0.06)
                                q.x, q.z = q.x * r, q.z * r
                        return way.at(s_)[1] @ q
                    web.led[numbers[k]] = led_
            elif s > begin + long and held_[side]:
                for k in held_[side]:
                    del web.led[numbers[k]]
                held_[side] = {}
    web.steps.append(flip)

    # the check ropes are laid up again strand by strand, from the tie on: evenly, with a little of the hands' beat in it
    def laid(s):
        v = share((s - BEATS[7][0]) / (BEATS[10][1] - BEATS[7][0]))
        even = v * v / 0.18 if v < 0.1 else 1.0 - (1.0 - v) ** 2 / 0.18 if v > 0.9 else (v - 0.05) / 0.9
        return 0.75 * even + 0.25 * pulls(s, 7, 10)

    def stow(s):
        for one, numbers in checks.values():
            w = one.stowed * laid(s)
            for k in range(1, 19):
                i = numbers[k]
                if i not in web.led and one.run[k] <= w + 1e-6 and w > 0.0:
                    was, began = Vector(web.p[i]), s
                    web.led[i] = lambda s_, was=was, began=began, to=Vector(one.points[k]): was.lerp(to, soft((s_ - began) / 0.20)) + Vector((0.0, 0.035 if to.y < 2.5 else -0.035, 0.0)) * math.sin(math.pi * share((s_ - began) / 0.20))
    web.steps.append(stow)

    # ------------------------------------------------ the hook
    def hooked(s):
        here = way.at(s)[1]
        root, off = here @ t.loop_root, line.lie(line.rest_hook + Vector((0.5, 0.4, 0.3)))["off"]
        for _k in range(6):
            look_ = (off - root).normalized()
            root = seat(t, here, look_)
            look_ = (off - root).normalized()
            to = root + look_ * (LOOP + HOOK)
            off = line.lie(to)["off"]
        return to, look_
    thrown, caught, let_go = 1.42, 2.03, 9.56

    def hook(s):
        if s <= thrown:
            return Vector(line.rest_hook)
        if s < caught:
            v = soft((s - thrown) / (caught - thrown))
            return line.rest_hook * (1.0 - v) ** 2 + Vector((-2.06, 0.02, 1.16)) * (2.0 * v * (1.0 - v)) + hooked(s)[0] * v * v
        if s <= let_go:
            return hooked(s)[0]
        was = hooked(let_go)[0]
        off = line.lie(was)["off"]
        way_, long = (was - off).normalized(), (was - off).length
        v = (s - let_go) / 0.27
        v = v ** 1.7 if v < 1.0 else 1.0 - 0.07 * math.sin(math.pi * share((v - 1.0) / 0.45))
        to = way_.rotation_difference(DOWN)
        out = off
        for _k in range(4):
            q = out + (Quaternion().slerp(to, v) @ way_) * (long + (line.rest_free - long) * share(v))
            out = line.lie(q)["off"]
        return q.lerp(line.rest_hook, soft((s - 9.88) / 0.10))

    # ------------------------------------------------ the new ropes: they come from the warden's hands, over the block and through the eyes
    hand = Vector((-0.30, -1.55, 0.80))                                                       # below the lower edge of what he sees: so it comes into the picture whole
    fresh = {name: Thrown(t, name, hand, *given) for name, given in {"a": (Vector((-1.60, -0.62, 1.85)), 0.010, 0.00), "b": (Vector((-1.60, -0.54, 1.85)), 0.045, 0.03)}.items()}
    old = {name: [p.rows[0][ropes["stub." + name]["bones"][k]] @ q if k in ropes["stub." + name]["bones"] else None for k, q in enumerate(ropes["stub." + name]["points"])] for name in "ab"}
    for name, points in old.items():                                                          # where the old ends lie; a ring without a bone lies between its neighbours
        run_ = ropes["stub." + name]["run"]
        for k, q in enumerate(points):
            if q is None:
                points[k] = points[k - 1].lerp(points[k + 1], (run_[k] - run_[k - 1]) / (run_[k + 1] - run_[k - 1]))
    slack_near = Vector((0.0, 0.0, -0.030))
    log_, kept_ = [], {"near": [web.spots(near)], "far": [web.spots(far)], "loop": [web.spots(loop_)], **{side: [web.spots(numbers)] for side, (_one, numbers) in checks.items()}}
    for f in range(1, count + 1):
        web.go(f / FPS)
        for name, numbers in (("near", near), ("far", far), ("loop", loop_), *((side, numbers) for side, (_one, numbers) in checks.items())):
            kept_[name].append(web.spots(numbers))
        log_.append((f / FPS, state["at"], need(f / FPS)))

    def calmed(name, f):
        """The rope's rings in this picture, drawn from the four before it and the four after: only once the log hangs still."""
        s = f / FPS
        much = soft((s - 2.6) / 0.5) * (1.0 - soft((s - 9.0) / 0.3))
        if much <= 0.0:
            return kept_[name][f]
        shares = [(5 - abs(k)) / 25 for k in range(-4, 5)]
        return [q.lerp(sum((kept_[name][min(count, max(0, f + k - 4))][i] * w for k, w in enumerate(shares)), Vector()), much) for i, q in enumerate(kept_[name][f])]
    for f in range(1, count + 1):
        s = f / FPS
        bodies(p, f, way, s)
        turn = way.at(s)[0].to_3x3()
        calm = soft((s - BEATS[12][0]) / 0.40)
        # the near rope hangs; when the new one goes through its eye it is drawn towards the block
        points = kept_["near"][f]
        lift = soft((s - 8.84) / 0.26)
        base_ = [way.at(s)[0] @ q for q in ropes["near"]["points"]]
        points = [q.lerp(e + slack_near * (k / 2), lift) for k, (q, e) in enumerate(zip(points, base_))]
        p.rope(f, "near", points, turn, calm)
        p.rope(f, "far", kept_["far"][f], turn, calm)
        last = ropes["cord"]["bones"][12]
        cord(p, f, rail, p.rows[f][last] @ ropes["cord"]["points"][12], s < BEATS[2][1], 1.0 - pulls(s, 9, 11), 1.0 - soft((s - BEATS[2][1]) / 2.4), calm)
        for side, (one, _numbers) in checks.items():
            points, begins = calmed(side, f), {"a": 5.10, "b": 5.30}[side]
            if s > begins:                                                                    # thrown over the log it is laid up on the leg again, a strand with each pull
                to = one.taken_up(one.stowed * laid(s), way.at(s)[0] @ one.end, way.at(s)[1])
                points = [q.lerp(e, soft((s - begins) / 0.40)) for q, e in zip(points, to)]
            p.rope(f, "check." + side, points, Matrix.Identity(3), soft((s - 9.05) / 0.40))
        for k, (far_, low, began) in enumerate(((2.18, 0.105, 7.95), (2.48, 0.140, 7.62))):
            up = (far_ - low) * soft((s - began) / 0.75)
            p.put(f, "string.%d" % k, Matrix.Translation(on_leg(-1, 0.0, low + up) - on_leg(-1, 0.0, far_)))
        # the tackle
        at = hook(s)
        slack = 0.10 * math.sin(math.pi * share((s - thrown) / (caught - thrown))) + 0.018 * soft((s - caught) / 0.1) * (1.0 - pulls(s, 3, 5)) + 0.05 * math.sin(math.pi * share((s - let_go) / 0.30))
        line_up(p, f, at, soft((s - 9.93) / 0.06), slack)
        if s < caught or s > let_go:
            hang = kept_["loop"][f]
            look_ = (hang[1] - hang[0]).normalized()
            if s > caught - 0.20 and s < caught:
                look_ = look_.lerp(hooked(s)[1], soft((s - caught + 0.20) / 0.20))
            if s > let_go:
                look_ = hooked(let_go)[1].lerp(DOWN, soft((s - let_go) / 0.20))
        else:
            look_ = hooked(s)[1]
        loop(p, f, way, s, look_)
        grip = max([math.sin(math.pi * share((s - a + 0.10) / (b - a + 0.24))) ** 0.7 for a, b in BEATS[3:12]])
        fall(p, f, 0.30 * grip + 0.05 * soft((s - caught) / 0.3) * (1.0 - soft((s - 8.8) / 0.3)))
        # the old ends slip out of the lashing and fall outside the rail; the new ropes come
        for name in "ab":
            stub, new = "stub." + name, fresh[name]
            if s <= new.begins:
                away(p, f, ropes[name]["bones"].values())
                points = slipped(old[name], ropes[stub]["run"], s - (0.55 if name == "a" else 0.59))
                if points:
                    p.rope(f, stub, points)
                else:
                    away(p, f, ropes[stub]["bones"].values())
            else:                                                                             # one rope: where the blow will part it the two halves keep the corners of their skins together
                tied = p.rows[f][ropes[("near", "far")[name == "b"]]["bones"][len(ropes[("near", "far")[name == "b"]]["points"]) - 1]]
                points, sizes, taut = new.at(s, tied @ ropes[name]["points"][0])
                got = p.rope(f, name, points[:new.cut], None, taut, sizes[:new.cut], new.side(points), goes=points[new.cut + 1])
                rests = p.built(name)[-1], p.built(stub)[0]
                p.rope(f, stub, points[new.cut:], None, taut, sizes[new.cut:], (got[-1] @ rests[0].inverted() @ rests[1]).to_3x3().col[0].copy(), comes=points[new.cut - 2])
        if f == count:
            p.rows[f] = {b_: Matrix() for b_ in t.spots}
    if tell:
        print("tell: back: the dogs shove it %.1f degrees, it is free after %.2f s, turns after %.2f s at x %.2f z %.2f; the tackle's load %s" % (math.degrees(log.shoved), log.start, log.turned, *log.turned_at, log.load[::5]))
        for s in (0.5, 1.0, 1.5, 2.0, 2.3, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 8.7, 9.0, 9.4, 9.9):
            print("tell: %.1f s, log x %.3f z %.3f, far rope %.2f of %.2f needed" % (s, *log.place(*way.angles(s), (0.0, 0.0, 0.0)), state["at"] if s > 9.8 else dict((round(a, 3), b) for a, b, _c in log_).get(round(s, 3), 0.0), need(s)))
    return p


def write_down(rig, name, poses):
    """One action, keyed on every picture."""
    for bone in rig.pose.bones:
        bone.rotation_mode, bone.matrix_basis = "QUATERNION", Matrix()
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = action
    lines = {}
    for bone in rig.pose.bones:
        rest = bone.bone.matrix_local
        back, last, rows = rest.inverted(), None, []
        for row in poses.rows:
            spot, turn, size = (back @ row[bone.name] @ rest).decompose()
            if last is not None and turn.dot(last) < 0.0:
                turn.negate()
            last = turn
            rows.append((*spot, *turn, *size))
        lines[bone.name] = np.array(rows)
    for bone in rig.pose.bones:                                                               # one key makes the curves, the rest is written into them at once
        for path in ("location", "rotation_quaternion", "scale"):
            bone.keyframe_insert(path, frame=0)
    from bpy_extras import anim_utils
    bag = anim_utils.action_get_channelbag_for_slot(action, rig.animation_data.action_slot)
    count = len(poses.rows)
    for curve in bag.fcurves:
        bone, path = curve.data_path.split('"')[1], curve.data_path.rsplit(".", 1)[1]
        k = {"location": 0, "rotation_quaternion": 3, "scale": 7}[path] + curve.array_index
        curve.keyframe_points.add(count - 1)
        spots = np.empty(count * 2, dtype=np.float32)
        spots[0::2], spots[1::2] = np.arange(count), lines[bone][:, k]
        curve.keyframe_points.foreach_set("co", spots)
        curve.keyframe_points.foreach_set("interpolation", [1] * count)                       # straight from key to key
        curve.update()
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix()
    return action


# ------------------------------------------------------------------------------------------------ bones and skin
def dress_up(t, home):
    """The armature "rig", the two meshes, every point on its bones."""
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    home.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, spot in t.spots.items():
        made = data.edit_bones.new(name)
        made.head, made.tail = spot, spot + Vector((0.0, 0.05, 0.0))
        made.roll = 0.0
    bpy.ops.object.mode_set(mode="OBJECT")
    for item in t.m.items:
        on = t.on.get(item.name, "still")
        if isinstance(on, str):
            item.vertex_groups.new(name=on).add(range(len(item.data.vertices)), 1.0, "REPLACE")
            continue
        assert len(on) == len(item.data.vertices), "%s: %d points, %d shares" % (item.name, len(item.data.vertices), len(on))
        rows = {}
        for k, shares in enumerate(on):
            for bone, much in shares.items():
                if much > 0.0:
                    rows.setdefault((bone, round(much, 5)), []).append(k)
        for (bone, much), which in rows.items():
            (item.vertex_groups.get(bone) or item.vertex_groups.new(name=bone)).add(which, much, "REPLACE")
    held = [i for i in t.m.items if i.name in t.held]
    made = []
    for name, items in ((NAME, [i for i in t.m.items if i.name not in t.held]), ("holding_rope", held)):
        whole = kit.join(items, name)
        base.settle(whole)
        whole.parent = rig
        whole.modifiers.new("rig", "ARMATURE").object = rig
        made.append(whole)
    return rig, made


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    home = kit.start(NAME, reference=False)
    trap = model(home)
    print("swing_beam: %d bones, %s" % (len(trap.spots), trap.m.triangles()))
    rig, meshes = dress_up(trap, home)
    for mesh in meshes:
        print("swing_beam: %s, %d triangles, %d points" % (mesh.name, sum(len(p.vertices) - 2 for p in mesh.data.polygons), len(mesh.data.vertices)))
    if "plain" not in words:
        log = Log(trap)
        first = sweep(trap, log, "tell" in words)
        second = rehang(trap, log, first, "tell" in words)
        write_down(rig, "sweep", first)
        write_down(rig, "rehang", second)
        rig.animation_data.action = None
    kit.export(NAME)
    if not kit.check(NAME) and "plain" not in words:
        raise SystemExit(1)
