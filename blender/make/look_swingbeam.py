"""The look round for the swing-beam: three timbers that sweep a section when their rope is cut, each after a thing that was really built.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_swingbeam.py -- parts        work/sweep_ready_a.glb, sweep_spent_a.glb ... all six
    ... -- a      ... -- b:spent      only these. Their surface: ../ink/dress_turn.sh sweep_ready_a ...; at night: make/look_night.py -- trapdoor swingbeam; how they go off: make/traps_move.py

A  "The wall on wheels", after the gate-stopping knife cart of the Wujing Zongyao, the Song army's manual (1044), first part, volume 12: https://archive.org/details/06047929.cn/page/n95. Public domain.
   A wall as wide as the way it has to close, iron points in it, on two sole beams and one axle. Two stones hang outside the right side beam; their ropes run in the slots between the planks to
   the cart. Cut, the stones fall 2.5 m and drag it across in 1.5 s. It is hauled back to the left with the stones on it.
B  "The spiked log", after the yaksha lei of the same volume, https://archive.org/details/06047929.cn/page/n99: elm, over 3 m long and 0.31 thick, spikes standing out 0.16 all round, a wheel of 0.62
   at each end, let down on ropes and drawn up again. Its plank wheels are after the chariot wheels of Bhaktapur (boards side by side, iron straps across them in pairs, a nail in every board).
   The two bowed ways it rolls on are my own. Cut, it rolls down from the left rail and up to the right one, 1.8 s, and comes to rest in a seat.
C  "The hung log", after the battering ram of the Irish evictions, photographed by Robert French in 1888 ("The Battering Ram has done its work", National Library of Ireland, public domain,
   https://commons.wikimedia.org/wiki/File:%22The_Battering_Ram_has_done_its_work%22_(23392381204).jpg): two pairs of rough poles, one iron bolt through each pair where they cross, a ridge pole in the crotches, a
   crooked log on two ropes. The rest is my own: under the log two light poles on four sticks, for legs and for whoever crawls, sawn through in the middle so that they pass a lantern's pole on both sides; two
   ropes from the left legs, which stop the log 4 cm before that pole; two dogs on the right legs, which keep it there. Cut, it is in the middle after 0.9 s, farthest right after 1.5 s, at rest after 1.7 s.
All three are held the same way: one rope from each end (C: of the upper light pole) to the left rail's two posts, both over one oak block on the near post's head. One blow cuts both.
Of ten standing and ten crawling people these go over the right edge (make/traps_move.py -- count ...): A 10 and 10, B 8 and 1, C 10 and 10. With twenty other places, thirty in all: A 30 and 29, B 24 and 5,
C 25 and 25. The figures are limp and do not slow the timber. With their weight on it, one by one, A takes 20 and 19 of twenty, C 15 and 14; three at once A still takes all, C only 2 and 3 of ten.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bpy
import kit
import look_trapdoor
import numpy as np
import real_traps
import shape
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from real_traps import BEAM, POST, boards, move, standing, turned

SECTION, NEAR, FAR = look_trapdoor.SECTION, look_trapdoor.NEAR, look_trapdoor.FAR


class Scene(look_trapdoor.Scene):
    """The gray stage of the look rounds, with the section's planks."""

    def __init__(self, gone=()):
        super().__init__(gone)


# ------------------------------------------------------------------------------------------------ what all three have
TOP = 1.200                                                                                   # the upper side of the block


def cap(m, state):
    """The oak block on the near left post, where the rope is cut: dark, and in it the pale cuts of the other nights."""
    m.solid(shape.hewn((-POST - 0.088, -0.028, 1.045), (-POST + 0.088, 0.128, TOP), m.chance, edge=(0.012, 0.022), lean=0.8), "beam", "y", crease=30.0, number=4)
    m.hoop((-POST, 0.050, 1.072), (0, 0, 1), 0.112, 0.007, 0.034, 4)
    for x, y, turn, long in ((-0.052, 0.050, 14.0, 0.115), (0.040, 0.062, -9.0, 0.100), (0.010, 0.020, 5.0, 0.125), (-0.015, 0.088, -4.0, 0.080)):
        m.solid(shape.cone(0.5, 0.42, 0.0026, 4, math.pi / 4), "deck", by=move(-POST + x, y, TOP - 0.0004) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((0.011, long * 1.4, 1.0, 1.0)))


def held(m, near, along, state):
    """The two holding ropes. `near`: how the first comes to the block (points); `along`: how the second one does, from the far end; whole or cut."""
    thick = 0.036                                                                             # both go over the block and down outside the rail
    foot = [(-POST - 0.108, 0.064, TOP - 0.022), (-POST - 0.118, 0.063, 0.80), (-POST - 0.078, 0.060, 0.40)]
    front = [(-POST - 0.107, 0.004, TOP - 0.020), (-POST - 0.116, 0.000, 0.80), (-POST - 0.078, 0.030, 0.33)]
    over_a = [(-POST + 0.097, 0.052, TOP + 0.010), (-POST - 0.020, 0.062, TOP + 0.017)]
    over_b = [(-POST + 0.006, 0.146, TOP + 0.017), (-POST - 0.022, 0.078, TOP + 0.043), (-POST - 0.052, 0.045, TOP + 0.045)]
    for z, turns in ((0.30, 2), (0.385, 2)):
        m.wound((-POST, 0.05, z), (0, 0, 1), (0.05, 0.05), thick, turns)
    if state == "ready":
        m.rope([*near, *over_a, *foot], thick)
        m.rope([*along, *over_b, *front], thick)
    else:                                                                                     # what is left on the block: two short ends, cut clean
        m.rope([(-POST - 0.030, 0.066, TOP + 0.017), *foot], thick)
        m.rope([(-POST - 0.046, 0.022, TOP + 0.018), *front], thick)


def wheel(m, spot, radius, thick, many, by=None, turn=0.0):
    """A wheel of boards side by side, round y, with iron straps in pairs across them, as at Bhaktapur."""
    wide, half, at = 2 * radius / many, thick / 2, (by or Matrix()) @ Matrix.Translation(spot) @ Matrix.Rotation(math.radians(turn), 4, "Y")
    sides = 18
    for k in range(many):
        z = (k + 0.5) * wide - radius
        item = m.board(k * 3 + many, 2.3, wide - 0.004, thick, triangles=100, bow=0.1)
        real_traps.lay(item, move(0.55 - 0.25 * (k % 3), 0.0, 0.0))
        real_traps.lay(item, Matrix.Translation((0.0, 0.0, z)) @ Matrix.Rotation(math.radians(90.0), 4, "X"))
        for i in range(sides):
            a = math.tau * (i + 0.5) / sides
            way = Vector((math.cos(a), 0.0, math.sin(a)))
            if max(v.co.dot(way) for v in item.data.vertices) > radius + 1e-4:
                boards.cut(item, way * radius, way)
        real_traps.lay(item, at)
    for x in (-0.46, 0.46):
        x *= radius
        reach = math.sqrt(radius * radius - x * x) - 0.012
        for s in (-1.0, 1.0):
            m.strap([(x, s * half, -reach), (x, s * half, reach)], 0.045, 0.007, by=at, side=(-s, 0.0, 0.0))
            for k in range(many):
                z = (k + 0.5) * wide - radius
                if abs(z) < reach - 0.02:
                    m.nail((x, s * (half + 0.006), z), (0, s, 0), 0.026, 10, by=at)


def key(m, a, b, thick):
    """The key through the axle's end, before the wheel."""
    m.rod(a, b, thick, "deck", 4)


def boulder(m, spot, size, turn):
    """A field stone in a rope sling: the form of "Moon Rock 02" (Poly Haven, CC0), the game's own stone on it. Gives back where its rope begins."""
    item = max(base.bring(m.home, "moon_rock_02", triangles=150, swap={"moon_rock_02": "stone_gate"}).values(), key=lambda o: len(o.data.polygons))
    p = np.array([v.co for v in item.data.vertices])
    middle, much = (p.max(0) + p.min(0)) / 2, size / (p.max(0) - p.min(0)).max()
    real_traps.lay(item, Matrix.Translation(spot) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(much, 4) @ Matrix.Translation(-Vector(middle)))
    m.items.append(item)
    skin, middle, top = BVHTree.FromPolygons([v.co.copy() for v in item.data.vertices], [list(f.vertices) for f in item.data.polygons]), Vector(spot), None
    for angle in (turn + 20.0, turn + 110.0):                                                 # the sling: two loops that cross under it and over it, each point laid on the stone
        a, ring = math.radians(angle), []
        for k in range(12):
            out = Vector((math.cos(a) * math.cos(math.tau * k / 12), math.sin(a) * math.cos(math.tau * k / 12), math.sin(math.tau * k / 12)))
            hit = skin.ray_cast(middle + out * size, -out)[0]
            ring.append((hit if hit is not None else middle + out * size * 0.4) + out * 0.009)
        m.rope(ring, 0.026, closed=True, sides=5)
        top = ring[3] if top is None or ring[3].z > top.z else top
    return top


# ------------------------------------------------------------------------------------------------ A: the wall on wheels
def cart(m, state):
    x = {"ready": -1.80, "drop": 0.10, "spent": 2.09}[state]
    slots, by = (0.625, 4.375), move(x, 0.0, 0.0)
    for k, z in enumerate((0.235, 0.555, 0.875)):                                            # the wall: three boards on edge, a batten behind each gap
        real_traps.lay(m.board(3 * k + 1, 4.80, 0.272, 0.055, triangles=230), by @ move(0.028, 2.5, z) @ Matrix.Rotation(math.radians(90.0), 4, "Z") @ Matrix.Rotation(math.radians(90.0), 4, "X"))
        m.beam((-0.012, 0.16, z + 0.160), (-0.012, 4.84, z + 0.160), 0.030, 0.085, k, "beam", triangles=70, by=by)
    for y in (0.625, 1.875, 3.125, 4.375):
        end = y in slots
        m.beam((-0.075, y, 0.23 if end else 0.115), (-0.075, y, 1.235 if end else 1.115), 0.100, 0.100, int(y * 2), "beam", (1.0, 0.0, 0.0), 80, by)
        for z in (0.235, 0.555, 0.875):
            m.nail((0.056, y + m.chance.uniform(-0.015, 0.015), z + m.chance.uniform(-0.05, 0.05)), (1, 0, 0), 0.038, 12, by=by)
    points = [(k + 0.5) * 4.6 / 16 + 0.20 for k in range(16)]
    for row, (z, long) in enumerate(((0.395, 0.17), (0.715, 0.17), (1.028, 0.27))):          # the points: flat blades in the gaps, the upper ones longer, for what hangs on the far rail
        for y in points:
            y += 0.14 * (row % 2) - 0.07
            if abs(y - 2.5) > 0.16:                                                           # none where a lantern's pole may stand or lean in
                m.sweep([(0.000, y, z), (0.060, y, z), (0.060 + long, y, z + m.chance.uniform(-0.008, 0.008))], [(-0.027, 0.0), (0.0, -0.007), (0.027, 0.0), (0.0, 0.007)], "iron", by=by, crease=20.0, taper=[1.0, 1.0, 0.08])
    for k, y in enumerate(slots):
        s = -1.0 if k == 0 else 1.0
        m.beam((-0.600, y, 0.280), (0.205, y, 0.280), 0.105, 0.110, 2 + k, "beam", triangles=90, by=by)
        m.beam((-0.110, y, 1.020), (-0.530, y, 0.330), 0.070, 0.075, 4 + k, "beam", (1.0, 0.0, 0.3), 60, by)
        wheel(m, (-0.330, y + s * 0.125, 0.280), 0.280, 0.070, 3, by, 25.0 + 40.0 * k)
        m.pole((-0.330, y - 0.24 * s, 0.280), (-0.330, y + 0.235 * s, 0.280), 0.082, 4 + k, "pole", 70, 0.0, by=by)
        key(m, by @ Vector((-0.330, y + s * 0.190, 0.350)), by @ Vector((-0.330, y + s * 0.190, 0.205)), 0.030)
        m.strap([(0.140, y, 0.226), (0.140, y, 0.02), (0.120, y, -0.045), (0.070, y, -0.050)], 0.040, 0.012, by=by, side=(0.0, 1.0, 0.0))      # the iron dog that reaches down into the slot
        # the drive: rope in the slot, a sheave between two cheeks on the side beam, the stone outside
        for dy in (-0.043, 0.043):
            m.beam((2.395, y + dy, BEAM - 0.02), (2.395, y + dy, 0.385), 0.170, 0.036, 1 + k, "deck", (0.0, 1.0, 0.0), 60)
        m.rod((2.435, y - 0.022, -0.118), (2.435, y + 0.022, -0.118), 0.155, "deck", 14)
        m.rod((2.435, y - 0.066, -0.118), (2.435, y + 0.066, -0.118), 0.026, sides=6)
        m.wound((2.395, y, 0.285), (0, 0, 1), (0.087, 0.062), 0.034, 3, step=0.06)            # old rope wound round them: here the sole beam comes to rest
        low = {"ready": -0.98, "drop": -2.88, "spent": -3.48}[state]
        hang = boulder(m, (2.565, y + 0.01, low), 0.40, 40.0 + 70.0 * k)
        if state == "spent":
            m.rope([by @ Vector((0.075, y, -0.040)), (2.31, y, -0.047), (2.43, y, -0.030), (2.51, y, -0.095), (2.535, y, -0.30), hang], 0.027)
        else:
            m.rope([by @ Vector((0.075, y, -0.036)), (2.40, y, -0.030), (2.475, y, -0.044), (2.515, y, -0.10), (2.528, y, -0.22), hang], 0.027)
        # the stone's own tether: it takes it up after 2.5 m, the cart runs on
        start = Vector((2.505, y + 0.17, -0.20))
        m.hoop(start, (0, 1, 0.3), 0.024, 0.011, sides=8)
        path = [start, start + Vector((0.05, 0.02, -1.20)), start + Vector((0.03, -0.08, -1.42)), Vector(hang) + Vector((0.05, 0.05, -0.1))] if state == "ready" else [start, start.lerp(Vector(hang), 0.5), hang]
        m.rope(path, 0.022, 0.20 if state == "ready" else None, sides=5)
    # held from the axle's height, low on the side beam
    ring = [Vector((-2.430, y + 0.035, 0.040)) for y in slots]
    for spot in ring:
        m.hoop(spot, (1, 0.5, 0), 0.034, 0.013, sides=9)
        m.rod(spot - Vector((0, 0, 0.032)), spot - Vector((0, 0, 0.16)), 0.018, sides=6)
    low = Vector((-POST + 0.075, 0.040, 0.070))
    m.hoop(low, (0.3, 1, 0), 0.036, 0.013, sides=9)
    if state == "ready":
        ties = [by @ Vector((-0.115, y + 0.052, 0.270)) for y in slots]
        for t in ties:
            m.wound(t - Vector((0.0, 0.052, 0.0)) + Vector((0.045, 0, 0)), (0, 0, 1), (0.05, 0.05), 0.028, 2, step=0.06)
        up = [low + Vector((-0.006, 0, 0.05)), (-POST + 0.075, 0.046, 0.98)]
        held(m, [ties[0], ring[0], low + Vector((0.01, 0.03, 0)), *up], [ties[1], ring[1], (-2.436, 2.6, 0.034), (-2.444, 0.80, 0.036), low + Vector((0.03, 0.05, 0.03)), (-POST + 0.090, 0.095, 0.40),
                                                                     (-POST + 0.075, 0.118, 1.08)], state)
    else:
        held(m, [], [], state)
        for k, y in enumerate(slots):                                                         # the cut ends run after the cart
            t = by @ Vector((-0.070, y, 0.270))
            m.wound(t, (0, 0, 1), (0.05, 0.05), 0.028, 2, step=0.06)
            m.rope([t + Vector((-0.06, 0.05, 0)), t + Vector((-0.45, 0.10, -0.245)), t + Vector((-1.0, 0.02 + 0.1 * k, -0.252)), t + Vector((-1.7, 0.16, -0.252)), t + Vector((-2.3, 0.05 - 0.2 * k, -0.252))], 0.030, 0.14)


# ------------------------------------------------------------------------------------------------ B: the spiked log
LEFT, RIGHT, RADIUS = 0.90, 0.52, 0.45


def way(x):
    """The upper side of a bowed way."""
    return 0.115 + (LEFT if x < 0 else RIGHT) * (max(abs(x) - 0.35, 0.0) / 2.10) ** 1.7


def seat(x):
    """Where a wheel's middle is when it stands on the way with its middle at x: (z, the way's slope there)."""
    at = x
    for _k in range(30):
        slope = (way(at + 0.002) - way(at - 0.002)) / 0.004
        at = x + RADIUS * slope / math.hypot(1.0, slope)
    return way(at) + RADIUS / math.hypot(1.0, slope), slope, at


def spiked(m, state):
    x = {"ready": -2.07, "drop": 0.0, "spent": 2.03}[state]
    z, _slope, touch = seat(x)
    spin = {"ready": 0.0, "drop": 260.0, "spent": 505.0}[state]
    by = move(x, 0.0, z) @ Matrix.Rotation(math.radians(spin), 4, "Y")
    log = m.pole((0, 0.235, 0), (0, 4.765, 0), 0.325, 5, "pole", 330, 0.05, by=by)
    for y, s in ((0.200, -1.0), (4.800, 1.0)):
        wheel(m, (0, y, 0), RADIUS, 0.075, 4, by, 20.0)
        m.pole((0, y - 0.02 * s, 0), (0, y + s * 0.115, 0), 0.115, 2, "pole", 70, 0.0, by=by)
        key(m, by @ Vector((0.085, y + s * 0.062, 0)), by @ Vector((-0.085, y + s * 0.062, 0)), 0.030)
        m.hoop((0, y - s * 0.075, 0), (0, 1, 0), 0.158, 0.008, 0.050, 12, by=by)
    rows = 15
    for k in range(rows):                                                                     # the spikes, four to a ring, each ring turned by half a step
        y = 0.42 + k * (4.58 - 0.42) / (rows - 1)
        if abs(y - 2.5) < 0.14:                                                               # none where a lantern's pole stands
            continue
        for i in range(4):
            a = math.tau * (i + 0.5 * (k % 2)) / 4 + m.chance.uniform(-0.08, 0.08)
            out = Vector((math.cos(a), m.chance.uniform(-0.06, 0.06), math.sin(a)))
            m.rod(Vector((0, y, 0)) + out * 0.13, Vector((0, y, 0)) + out * (0.435 + m.chance.uniform(-0.012, 0.012)), 0.046, "deck", 5, by, tip=0.010)
    for y in (0.200, 4.800):
        across = [(-0.052, -0.068), (0.052, -0.068), (0.052, 0.068), (-0.052, 0.068)]
        for a, b, w in ((-2.46, 0.06, 1), (0.04, 2.46, 0)):                                   # each way of two grown bows, joined in the middle
            xs = [a + (b - a) * i / 9 for i in range(10)]
            m.sweep([(v, y, way(v) - 0.068) for v in xs], across, "pole", crease=35.0, taper=[1.0 - 0.10 * abs(v) / 2.46 for v in xs], rough=0.004, number=w)
        for s in (-1.0, 1.0):
            m.strap([(-0.19, y + s * 0.050, 0.045), (0.27, y + s * 0.050, 0.045)], 0.060, 0.008, side=(0.0, 0.0, s))
            for v in (-0.14, -0.03, 0.12, 0.23):
                m.nail((v, y + s * 0.058, 0.045), (0, s, 0), 0.030, 10)
            for v in (1.32, 2.33):                                                            # what carries the horns: a foot on the deck, a post on the side beam
                top = way(s * v) - 0.125
                m.beam((s * v, y, BEAM if v > 2 else -0.004), (s * v, y, top), 0.100 if v > 2 else 0.080, 0.090, int(v * 3), "beam", (1.0, 0.0, 0.0), 60)
        for v in (-2.44, 2.44):                                                               # a stub at each end, so that it cannot roll over the rail
            m.rod((v, y, way(v) - 0.10), (v * 1.004, y, way(v) + 0.17), 0.058, "deck", 7, tip=0.045)
        v = seat(2.03)[2] - 0.225                                                             # the cleat behind which the wheel comes to rest
        m.solid(shape.prism([(-0.085, -0.02), (0.055, -0.02), (0.050, 0.048), (0.020, 0.052)], y - 0.045, y + 0.045, "y"), "deck", "y",
                move(v, 0.0, way(v)) @ Matrix.Rotation(-math.atan((way(v + 0.02) - way(v - 0.02)) / 0.04), 4, "Y"), 25.0)
    near, far = Vector((x, 0.060, z)), Vector((x, 4.940, z))
    for spot in (near, far):
        m.hoop(spot, (0, 1, 0), 0.066, 0.014, sides=11)
    if state == "ready":
        held(m, [near + Vector((-0.062, 0, 0.0))], [far + Vector((-0.062, 0, 0.0)), (-POST + 0.055, 4.950, 1.125), (-POST, 4.915, 1.125), (-POST + 0.003, 3.3, 1.140), (-POST + 0.004, 1.7, 1.170)], state)
    else:
        held(m, [], [], state)
        m.rope([near + Vector((-0.05, 0, -0.04)), near + Vector((-0.10, 0.02, -0.45)), (x - 0.18, 0.09, 0.16), (x - 0.62, 0.075, 0.020), (x - 1.1, 0.10, 0.018)], 0.030, 0.10)
        m.rope([far + Vector((-0.05, 0, -0.04)), far + Vector((-0.10, 0, -0.50)), (x - 0.5, 4.93, 0.05), (0.0, 4.93, 0.018), (-1.3, 4.91, 0.018), (-2.2, 4.93, 0.05), (-POST + 0.06, 4.94, 1.06), (-POST, 4.92, 1.125), (-POST, 4.6, 1.10),
                (-POST - 0.02, 4.3, 0.92)], 0.030, 0.16)
    return log


# ------------------------------------------------------------------------------------------------ C: the hung log
CROSS, PIVOT, RIDGE = Vector((0.19, 0.0, 3.72)), Vector((0.20, 0.0, 3.92)), 3.988             # the legs cross a hand right of the middle: so the log still hangs low where it has to stop
LONG, HEAD, STICK, LIGHT = 3.17, 1.30, 0.035, (0.30, 0.58)                                    # from the ridge to the log's middle; the long sticks end so far above it; half a stick; the light poles, so far below it
HANG = {"ready": (-39.4, -51.1), "drop": (0.0, 0.0), "spent": (30.5, 30.5)}                   # degrees: the ropes, and the stiff piece below them; held at its lower part it hangs flatter than they do
CHECK, CHECKED, DOG, TIP = 2.664, 2.63, 1.790, 1.450                                          # so far up the left legs the check ropes are tied, and so long they are; so far up the right ones are the dogs' pegs and their ends

WITHY = ((2.70, 0.086, 0.030), (2.42, 0.090, 0.050), (2.15, 0.105, 0.072), (1.88, 0.125, 0.066), (1.655, 0.138, 0.036))       # the bent stick on a dog: up the leg, in from its middle, off it


def hangs(ropes, sticks):
    """All that swings, by these two angles: the long sticks' heads, and the matrix of log, sticks and light poles. Their own space: the log's middle at the origin, x forward, z up along the sticks."""
    a, b = math.radians(ropes), math.radians(sticks)
    head = PIVOT + Vector((math.sin(a), 0.0, -math.cos(a))) * (LONG - HEAD)
    return head, Matrix.Translation(head + Vector((math.sin(b), 0.0, -math.cos(b))) * HEAD) @ Matrix.Rotation(-b, 4, "Y")


def on_leg(s, y, far, off=0.0):
    """A place on a leg (s -1: its foot stands left, 1: right): so far up from its foot, so far off its middle to the right."""
    foot = Vector((s * 2.35, 0.0, 0.0))
    up = (CROSS - foot).normalized()
    return foot + up * far + Vector((up.z, 0.0, -up.x)) * off + Vector((0.0, y, 0.0))


def crossed(m, spot, behind, half, thick, by, turns=2):
    """A square lashing of two poles: over the front of the one that runs along the bridge, behind the stick that crosses it. `half`: half the pole, half the stick."""
    r, path = thick / 2, []
    for k in range(turns):
        d, h, round_, back = half[1] + r + k * thick, half[0] + r + k * thick, half[0] + r * 0.8, half[1] + r * 0.7
        for s in (-1.0, 1.0):
            path += [(round_ * math.cos(a), s * d, -s * round_ * math.sin(a)) for a in (-1.3, 0.0, 1.3)]
            path += [(-behind - back * 0.6, s * back * 0.8, -s * h), (-behind - back * 0.6, -s * back * 0.8, -s * h)]
    return m.rope([Vector(spot) + Vector(p) for p in path], thick, sides=4, closed=True, by=by)


def girt(m, skin, y, front, thick, by, turns=2):
    """The same for a stick on the log: over the stick's front above and below, round the log's back on both sides of it. `skin`: the log's own surface; `front`: the stick's, by its height."""
    r, path = thick / 2, []
    for k in range(turns):
        d, h = STICK + r + k * thick, 0.150 + k * thick
        for s in (1.0, -1.0):
            path += [(front(s * h) - 0.012, y - s * 0.036, s * h), (front(s * h) + r * 0.9, y, s * h), (front(s * h) - 0.012, y + s * 0.036, s * h)]
            path += [skin(y + s * d, s * a, r * 1.1) for a in (66.0, 104.0, 142.0, 180.0, 218.0, 256.0, 294.0)]
    return m.rope([Vector(p) for p in path], thick, sides=4, closed=True, by=by)


def hung(m, state):
    foot, (head, by) = 2.35, hangs(*HANG[state])
    for y0, y1, k in ((0.075, 0.205, 0), (4.925, 4.795, 1)):                                  # two pairs of poles, crossed, one bolt through each pair
        for s, y in ((1.0, y0), (-1.0, y1)):
            a, b = on_leg(-s, y, 0.0), on_leg(-s, y, (CROSS - Vector((-s * foot, 0.0, 0.0))).length + m.chance.uniform(0.36, 0.50))
            leg = m.pole(a - (b - a) * 0.03, b, 0.140, {(0, 1): 7, (0, -1): 1, (1, 1): 6, (1, -1): 4}[k, int(s)], "pole", 170, 0.35, 40.0 * k)
            boards.cut(leg, (0, 0, 0.001), (0, 0, -1))
            if s < 0:                                                                         # the left feet stand against the rail's posts, the right ones against a chock
                m.block((2.432, y - 0.075, 0.0), (2.496, y + 0.075, 0.060), "deck", "y", (0.006, 0.014), 0.4)
                for dy in (-0.045, 0.045):
                    m.nail((2.464, y + dy, 0.059), (0, 0, 1), 0.022, 8)
        middle = (y0 + y1) / 2
        m.rod((CROSS.x, middle - 0.150, CROSS.z), (CROSS.x, middle + 0.150, CROSS.z), 0.028, sides=7)
        for s in (-1.0, 1.0):
            m.bolt((CROSS.x, middle + s * 0.140, CROSS.z), (0, s, 0), 0.052, 0.10)
        inward = 1.0 if k == 0 else -1.0
        for s in (-1.0, 1.0):                                                                 # knees from the legs to the ridge: it cannot lean along the bridge
            m.pole((s * foot + (CROSS.x - s * foot) * 3.00 / CROSS.z, y1 if s > 0 else y0, 3.00), (PIVOT.x + s * 0.020, y0 + inward * 0.92, 3.905), 0.072, 7 + int(s), "pole", 60, 0.2)
    m.pole((PIVOT.x, 0.010, RIDGE), (PIVOT.x, 4.990, RIDGE), 0.155, 6, "pole", 200, 0.25)

    # what swings: the log, two long sticks up along the ropes and two short ones, two light poles, each in two halves that pass the lantern's pole left and right
    log = m.pole((0.0, 0.330, 0.0), (0.0, 4.670, 0.0), 0.375, 1, "pole", 420, 0.75, 25.0, by=by)      # short enough to pass the legs, which reach to 0.275 and 4.725
    back = by.inverted()
    solid = BVHTree.FromPolygons([back @ v.co for v in log.data.vertices], [list(f.vertices) for f in log.data.polygons])

    def skin(y, angle, off=0.0):
        """The log's surface at y, seen from that side: 0 from the front, 90 from above."""
        way = Vector((math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))))
        hit = solid.ray_cast(Vector((0.0, y, 0.0)) + way * 0.6, -way)[0]
        return (hit if hit is not None else Vector((0.0, y, 0.0)) + way * 0.18) + way * off
    for y in (0.385, 4.615):                                                                  # an iron band at each end, beaten on to the log's own shape
        ring = [skin(y, 15.0 + 30.0 * i, 0.003) for i in range(12)]
        m.solid(shape.band([(p.x, p.z) for p in ring], 0.008, y - 0.0275, y + 0.0275, "y"), "iron", by=by, crease=50.0)
    crossing = []
    for k, (y, rope) in enumerate(((1.205, 1.10), (2.030, None), (2.970, None), (3.795, 3.90))):
        middle = skin(y, 0.0).x + STICK - 0.025                                               # let into the log a finger deep, and lashed there
        slope = (middle - 0.020) / HEAD if rope else 0.125
        top, to = HEAD + 0.06 if rope else 0.27, (rope or y) + (0.0 if rope is None else 0.058 if y < 2.5 else -0.058)
        line = lambda z, middle=middle, slope=slope: middle - slope * z
        lean = (to - y) / HEAD if rope else 0.0
        m.pole((line(-LIGHT[1] - 0.075), y - lean * 0.65, -LIGHT[1] - 0.075), (line(top), y + lean * top, top), 2 * STICK, 2 + 3 * k, "pole", 70, 0.4, 70.0 * k, by=by)
        girt(m, skin, y, lambda z, line=line: line(z) + STICK, 0.030, by)
        crossing.append([Vector((line(-u) + (STICK + 0.050) * math.sqrt(1 + slope * slope), y - lean * u, -u)) for u in LIGHT])
        if rope:                                                                              # the rope lies beside the stick's head, tied to it
            m.wound((0.012, (rope + to) / 2, HEAD - 0.02), (0, 0, 1), (0.036, 0.056), 0.022, 4, corner=0.03, step=0.07, sides=4, by=by)
    for y in (1.10, 3.90):
        top, knee = Vector((PIVOT.x, y, RIDGE)), Vector((head.x, y, head.z))
        m.wound(top, (0, 1, 0), (0.078, 0.078), 0.042, 2, step=0.085)
        m.rope([top + (knee - top).normalized() * 0.075, knee, by @ skin(y, 90.0)], 0.044, sides=8)
        m.wound((0.0, y, 0.0), (0, 1, 0), (0.172, 0.172), 0.042, 3, corner=0.10, step=0.125, by=by)
    ends = []
    for u in (0, 1):
        for y0, y1, (one, two) in ((0.380, 2.220, crossing[:2]), (2.780, 4.620, crossing[2:])):
            a, b = one[u], two[u]
            at = lambda y, a=a, b=b: a + (b - a) * ((y - a.y) / (b.y - a.y))
            m.pole(at(y0), at(y1), 0.104, 4 + 3 * u + (1 if y0 > 1 else 0), "pole", 90, 0.35, 50.0 * u, by=by)
            for spot in (a, b):
                crossed(m, spot, STICK + 0.050, (0.052, STICK), 0.030, by)
            if u == 0:
                ends.append(at(0.450 if y0 < 1 else 4.550))
    for spot in ends:                                                                         # the holding ropes, tied to the upper pole's ends
        m.wound(spot, (0, 1, 0), (0.050, 0.050), 0.034, 3, corner=0.045, step=0.06, by=by)

    # the check ropes, from the left legs to the log: 2.63 m, so that it cannot reach the lantern's pole. What is too much of them is laid up along the leg under two thin strings, which break
    for y, s in ((0.075, 1.0), (4.925, -1.0)):
        up = (on_leg(-1, 0.0, 1.0) - on_leg(-1, 0.0, 0.0)).normalized()
        m.wound(on_leg(-1, y, CHECK), up, (0.068, 0.068), 0.028, 2, corner=0.05, step=0.07, sides=4)
        fast = 0.520 if s > 0 else 4.480
        m.wound((0.0, fast, 0.0), (0, 1, 0), (0.172, 0.172), 0.028, 2, corner=0.10, step=0.125, sides=4, by=by)
        end, lay = by @ skin(fast, 130.0, 0.012), lambda far, off, lift=0.0, y=y, s=s: on_leg(-1, y + s * (0.084 + lift), far, off)
        if state == "ready":
            m.rope([*[lay(*one) for one in ((2.66, 0.030), (2.59, 0.050, 0.004), (2.48, 0.034), (2.33, 0.056, 0.010), (2.18, 0.034), (2.085, 0.046, 0.006), (2.035, 0.026, 0.008), (2.075, 0.006, 0.004), (2.18, 0.002),
                    (2.33, 0.008, 0.016), (2.48, 0.002), (2.58, 0.006, 0.006), (2.63, -0.014, 0.008), (2.58, -0.036, 0.004), (2.48, -0.030), (2.33, -0.050, 0.008), (2.18, -0.030), (2.08, -0.042, 0.004), (2.03, -0.062))],
                    end], 0.028, sides=5)
            for far in (2.18, 2.48):
                m.wound(on_leg(-1, y + s * 0.018, far, 0.004), up, (0.093, 0.068), 0.012, 1, corner=0.05, step=0.09, sides=3)
        else:
            m.rope([lay(2.66, 0.020), lay(2.62, 0.060), lay(2.62, 0.060).lerp(end, 0.5) - Vector((0.0, 0.0, 0.025)), end], 0.028, sides=5)

    # the dogs on the right legs: the log's end lifts them, a bent withy presses them down again behind it, on their peg
    for y, s in ((0.205, 1.0), (4.795, -1.0)):
        m.sweep([on_leg(1, y + s * 0.140, far, off) for far, off in ((DOG + 0.075, 0.006), (DOG, 0.004), (1.62, -0.003), (TIP + 0.05, 0.0), (TIP, 0.0))],
                [(-0.040, -0.0275), (0.040, -0.0275), (0.040, 0.0275), (-0.040, 0.0275)], "deck", crease=35.0, taper=[0.80, 1.0, 0.92, 1.0, 1.0], rough=0.0025)
        m.rod(on_leg(1, y - s * 0.085, DOG), on_leg(1, y + s * 0.190, DOG), 0.026, sides=6)
        m.nail(on_leg(1, y + s * 0.186, DOG), (0, s, 0), 0.046, 14)
        m.rod(on_leg(1, y - s * 0.020, 1.575, -0.045), on_leg(1, y + s * 0.195, 1.575, -0.045), 0.030, "deck", 6)
        m.sweep([on_leg(1, y + s * over, far, off) for far, over, off in WITHY], [(0.010 * math.cos(a), 0.010 * math.sin(a)) for a in (0.0, 1.257, 2.513, 3.770, 5.027)], "pole", taper=[1.15, 1.1, 1.0, 0.9, 0.75])
        m.wound(on_leg(1, y + s * 0.006, 2.60, 0.012), on_leg(1, 0.0, 1.0) - on_leg(1, 0.0, 0.0), (0.078, 0.068), 0.016, 2, corner=0.05, step=0.08, sides=4)

    if state == "ready":
        near, far = [by @ (spot + Vector((-0.060, 0.0, 0.010))) for spot in ends]
        held(m, [near], [far, (-POST + 0.055, 4.945, 1.110), (-POST, 4.915, 1.125), (-POST + 0.003, 3.3, 1.140), (-POST + 0.004, 1.7, 1.170)], state)
    else:
        held(m, [], [], state)
        a, b = [by @ (spot + Vector((-0.060, 0.0, 0.010))) for spot in ends]
        m.rope([a, a + Vector((-0.03, -0.01, -0.10)), a + Vector((-0.02, -0.02, -0.34)), a + Vector((0.01, -0.03, -0.55))], 0.030)
        m.rope([b, b + Vector((-0.03, 0.01, -0.12)), b + Vector((-0.06, 0.04, -0.62)), b + Vector((-0.20, 0.06, -b.z + 0.045)), (1.45, 4.62, 0.018), (0.30, 4.57, 0.018), (-0.90, 4.66, 0.018), (-1.95, 4.60, 0.018)], 0.030, 0.16)
    return log


MAKERS = {"a": cart, "b": spiked, "c": hung}


def build(m, letter, state):
    MAKERS[letter](m, state)
    cap(m, state)


def _idea(letter):
    def put(scene, state):
        """For the look rounds' own scenes, which stand in the bridge's metres."""
        m = real_traps.Made(17, scene.where)
        build(m, letter, state)
        for item in m.items:
            real_traps.lay(item, move(0.0, NEAR, 0.0))
    return put


IDEAS = {"sweep_" + letter: _idea(letter) for letter in "abc"}


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    for word in (["a", "b", "c"] if words == ["parts"] else words):
        letter, *states = word.split(":")
        for state in states or ("ready", "spent"):
            made = real_traps.fresh(17)
            build(made, letter, state)
            made.write("sweep_%s_%s" % (state, letter))
