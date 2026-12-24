"""The look round for the trapdoor: three ways to drop a section's planks, each after a mechanism that was really built.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_trapdoor.py -- parts          work/trap_ready_a.glb, trap_spent_a.glb ... all six
    ... -- a      ... -- b:spent      only these. Their surface: ../ink/dress_turn.sh trap_ready_a ...; at night: make/look_night.py -- trapdoor swingbeam; how they go off: make/traps_move.py

A  "The tipping floor", after the dumping floors of malt kilns: Kohler and Chambers, US 362,893 (1887), Prinz, US 581,137 (1897), Toepfer, US 704,597 (1902), Colby, US 747,143 (1903):
   https://patents.google.com/patent/US362893A/en, US581137A, US704597A, US747143A. Public domain.
   Every plank turns on two iron pins that lie in the open slots of a bar on the side beam, a hand's breadth from its near edge: so its own weight wants to tip it. An upright arm on
   its left end and one long pole along all arms hold the eight together. The pole is hauled back with a tackle on the near post; the end of that line stands over one peg.
   Peg down: the pole runs on by an arm's length, after 0.3 s all planks stand on edge. Haul the line in, drive the peg up from below: ready.
B  "The split floor", after drop bottom wagons: Stafford, US 185,358 (1876), Young, US 806,387 (1905), Heberling, US 811,719 (1906): https://patents.google.com/patent/US806387A/en,
   US185358A, US811719A. Public domain. The planks are sawn through in the middle and hang on strap hinges at both side beams. A bearer runs lengthwise under each row of free ends,
   on one rope: tied at the far end, under the bearer, up at the near edge. Both ropes end in one slip hook. Its ring is knocked off, both bearers fall, all halves swing down: after 0.3 s
   the middle is 0.65 m lower, after 0.7 s they hang.
C  "The strung planks", after needle dams: Thomas and Watt, "The Improvement of Rivers", 1905, p. 218 to 220 (https://archive.org/details/improvementofriv00thomuoft), a dam at Nilovtsy
   photographed in colour by Prokudin-Gorsky (https://commons.wikimedia.org/wiki/File:Плотина_в_ниловцах.jpg). Public domain. The planks only lie, with both ends, on the flat side of a
   half-round log; the load sits beside the log's axis and wants to turn it. An upright lever at its near end holds it, and a rope from each lever's head runs down the post and along the
   edge to the middle, where one upright toggle joins the two. Toggle driven down: both levers fall inward, both ledges turn, after 0.17 s they let go, the planks drop flat (0.25 m lower
   after 0.3 s) and hang on their two ropes from the far edge.
In all three the planks are shorter than the deck's own (they must fall between the side beams), so a black slit runs along both rails.
Of ten standing and ten crawling people these fall through, reckoned with the limp figures of make/traps_move.py: A 10 and 8 (two crawling ones stay lying across the planks, which stand
on edge 43 cm apart), B 10 and 10, C 10 and 10.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import look_span
import real_traps
import shape
from mathutils import Matrix, Vector
from real_traps import SEATS, move, turned

SECTION = 4
NEAR, FAR = look_span.base(SECTION), look_span.base(SECTION) + 5.0   # y of the edge at the warden's side, and of the other


class Scene:
    """The gray stage of the look rounds; look_pole.py builds on it too."""

    def __init__(self, gone=range(1, 9)):
        self.stage = kit.Stage()
        look_span.Bridge(self.stage, {SECTION: list(gone)}, [])
        self.where = self.stage.scene.collection
        self.chance = random.Random(11)

    def add(self, made, material, move=None, crease=32.0):
        item = shape.put(self.where, made, "piece", material, move)
        kit.crisp(item, crease)
        return item

    def rod(self, points, radius, material="rope", sides=8, step=0.05, laid=False):
        path = shape.smooth(points, step)
        self.add(shape.rope(path, radius) if laid else shape.tube(path, radius, sides), material, crease=60.0)

    def pin(self, out):
        """Each idea has its own trigger now."""


def sill(m, y, low, high, wood="beam", which=2):
    """The board on edge that closes the section between its side beams: 5 cm thick, in this section's half of the slot."""
    m.beam((-2.25, y, (low + high) / 2), (2.25, y, (low + high) / 2), 0.052, high - low, which, wood, triangles=90)


def pulley(m, a, b, by=None):
    """A wooden block for a line: it hangs at `a` and looks to `b`."""
    way = (b - a).normalized() * 0.070
    m.solid(shape.lathe([(0.018, -0.070), (0.040, -0.052), (0.048, -0.010), (0.047, 0.020), (0.036, 0.054), (0.018, 0.070)], 8, 0.72), "deck", "z", (by or Matrix()) @ real_traps.standing(a - way, a + way), 50.0)


# ------------------------------------------------------------------------------------------------ A: the tipping floor
def tipping(m, state):
    tilt, arm, axle = {"ready": 0.0, "drop": 38.0, "spent": 76.0}[state], 0.36, -0.04
    run, high, down = arm * math.sin(math.radians(tilt)), axle + arm * math.cos(math.radians(tilt)), 0.0 if state == "ready" else 0.158
    axles = [y - 0.146 for y in SEATS]
    for k, y in enumerate(axles):
        turn = turned("X", -tilt + (m.chance.uniform(-2.0, 2.0) if tilt else 0.0), (0.0, y, axle))
        seat = turn @ move(0.0, SEATS[k], -0.04)
        if k:
            m.board(3 * k + 1, 4.4, 0.492, 0.08, seat)
        else:                                                                                 # round the peg's block a piece is sawn out of the first plank
            for cuts in ([((-0.115, 0, 0), (1, 0, 0))], [((0.115, 0, 0), (-1, 0, 0))], [((-0.115, 0, 0), (-1, 0, 0)), ((0.115, 0, 0), (1, 0, 0)), ((0, -0.135, 0), (0, -1, 0))]):
                item = m.board(1, 4.4, 0.492, 0.08)
                for spot, way in cuts:
                    real_traps.boards.cut(item, spot, way)
                real_traps.lay(item, seat)
        for s in (-1.0, 1.0):
            m.strap([(s * 1.74, y, 0.001), (s * 1.86, y, 0.001), (s * 2.206, y, 0.001), (s * 2.206, y, -0.062)], 0.052, 0.008, by=turn, side=(0.0, -s, 0.0), taper=[0.35, 1.0, 1.0, 1.0])
            m.rod((s * 2.195, y, axle), (s * 2.338, y, axle), 0.030, by=turn)
            for x in (1.87, 1.99, 2.12):
                m.nail((s * x, y + m.chance.uniform(-0.008, 0.008), 0.008), wide=0.026, triangles=12, by=turn)
        m.sweep([(-2.229, y, axle - 0.05), (-2.229, y + 0.004, axle + 0.18), (-2.229, y, axle + arm + 0.055)], [(-0.019, -0.043), (0.019, -0.043), (0.019, 0.043), (-0.019, 0.043)],
                "deck", (0.0, 1.0, 0.0), turn, taper=[1.0, 0.92, 0.8], rough=0.0025)
        m.nail((-2.209, y, axle + arm), (1.0, 0.0, 0.0), 0.040, 16, by=turn)
    m.pole((-2.288, axles[0] - 0.115 + run, high), (-2.288, axles[-1] + 0.07 + run, high), 0.078, 3, "pole", 200, 0.10)
    for a, b, inner, outer in ((0.02, 4.95, -2.306, -2.262), (0.02, 2.440, 2.262, 2.306), (2.440, 2.600, 2.262, 2.274), (2.600, 4.95, 2.262, 2.306)):
        top = [p for y in reversed(axles) if a < y < b for p in ((y + 0.021, -0.003), (y + 0.017, -0.056), (y - 0.017, -0.056), (y - 0.019, -0.003))]
        m.solid(shape.prism([(a, -0.084), (b, -0.084), (b, -0.003), *top, (a, -0.003)], inner, outer, "x"), "pole", "y")   # the slotted bars; the right one is hollowed where a lantern's pole stands
    sill(m, 0.031, -0.30, -0.10)
    sill(m, 4.968, -0.30, -0.10, which=4)
    # the tackle on the near post
    fixed, there = Vector((-2.408, 0.245, 0.18)), Vector((-2.398, 1.17 + run, high - 0.03 if state == "ready" else 0.0))
    pulley(m, fixed, there)
    pulley(m, there, fixed)
    way = (there - fixed).normalized() * 0.055
    for x, z in ((-0.020, 0.012), (0.020, 0.016), (0.002, -0.020)):
        off = Vector((x, 0.0, z))
        m.rope([fixed + way + off, there - way + off], 0.021, sides=5)
    m.wound((POST_X, 0.05, 0.18), (0, 0, 1), (0.05, 0.05), 0.024, 2, step=0.05)
    m.rope([(-2.452, 0.095, 0.18), fixed - way * 1.2], 0.024, sides=5)
    m.wound((-2.288, 1.33 + run, high), (0, 1, 0), (0.037, 0.037), 0.024, 2, step=0.035)
    m.rope([there + way * 1.2, (-2.330, 1.33 + run, high - 0.012)], 0.024, sides=5)
    # the peg in its block, and the line over it
    m.block((-0.098, 0.004, -0.30), (0.098, 0.112, 0.070), "beam", "x")
    peg = move(0.0, 0.055, -down)
    m.rod((0, 0, -0.11), (0, 0, 0.215), 0.060, "deck", 9, peg, tip=0.076)                    # its head is no wider than the loop's inside: driven down, the loop slips over it
    m.hoop((0, 0, 0.190), (0, 0, 1), 0.0365, 0.006, 0.032, 9, by=peg)
    m.solid(shape.lathe([(0.038, 0.207), (0.043, 0.219), (0.042, 0.236), (0.026, 0.247)], 10), "iron_bright", by=peg)
    corner = [(-2.405, 0.165, 0.175), (-2.36, 0.075, 0.165), (-2.25, 0.040, 0.156)]
    ring = m.hoop((0.285, 0.031, -0.082), (1, 0.0, 0), 0.026, 0.011, sides=8)
    if state == "ready":
        m.rope([*corner, (-0.072, 0.053, 0.094)], 0.030)
        m.eye((-0.011, 0.055, 0.094), (0.05, 0, 1), 0.061, 0.030)
        m.coil((0.385, 0.255, 0.002), 0.120, 3.0, 0.025, start=math.pi, lead=[(0.050, 0.058, 0.094), (0.112, 0.085, 0.086), (0.17, 0.14, 0.030), (0.225, 0.20, 0.016)],
               tail=[(0.250, 0.19, 0.050), (0.262, 0.10, 0.016), (0.283, 0.050, -0.040), (0.285, 0.036, -0.070)])
    else:                                                                                    # the line has run out: its loop lies far to the left
        m.rope([*corner[:2], (-2.22, 0.045, 0.06), (-1.98, 0.030, -0.03), (-1.72, 0.033, -0.083), (-1.47, 0.030, -0.085)], 0.027, 0.09)
        m.eye((-1.42, 0.034, -0.078), (0.1, 0.35, 1), 0.061, 0.030, 0.72)
        m.rope([(-1.360, 0.036, -0.082), (-1.1, 0.026, -0.086), (-0.75, 0.036, -0.085), (-0.38, 0.026, -0.086), (-0.14, 0.022, -0.060), (0.0, -0.012, -0.040), (0.13, 0.018, -0.07),
                (0.285, 0.034, -0.075)], 0.025, 0.07)
    return ring


POST_X = -2.5


# ------------------------------------------------------------------------------------------------ B: the split floor
def split(m, state):
    fold, low = {"ready": (0.0, -0.138), "drop": (42.0, -1.15), "spent": (85.0, -2.25)}[state]
    for k, seat in enumerate(SEATS):
        y, wide = (seat, 0.490) if k else (seat + 0.028, 0.436)                              # the first one leaves room for the ropes
        for s in (-1.0, 1.0):
            turn = turned("Y", -s * (fold + (m.chance.uniform(-2.5, 1.0) if fold else 0.0)), (s * 2.226, y, -0.090))
            item = m.board(3 * k + 2, 4.38, wide, 0.08, triangles=230)
            real_traps.boards.cut(item, (s * m.chance.uniform(0.009, 0.016), 0, 0), (-s, 0, 0))
            real_traps.lay(item, turn @ move(0.0, y, -0.04))
            m.strap([(s * 1.50, y, 0.001), (s * 1.60, y, 0.001), (s * 1.95, y, 0.001), (s * 2.203, y, 0.001), (s * 2.203, y, -0.083), (s * 2.14, y, -0.083)], 0.060, 0.009, by=turn,
                    side=(0.0, -s, 0.0), taper=[0.30, 0.72, 0.95, 1.0, 1.0, 1.0])
            for x in (1.64, 1.84, 2.06):
                m.nail((s * x, y + m.chance.uniform(-0.009, 0.009), 0.009), wide=0.028, triangles=12, by=turn)
            m.rod((s * 2.226, y - 0.055, -0.090), (s * 2.226, y + 0.055, -0.090), 0.030, sides=7)
            m.strap([(s * 2.37, y, -0.080), (s * 2.24, y, -0.080), (s * 2.222, y, -0.074)], 0.085, 0.008)
    for s in (-1.0, 1.0):                                                                    # the bearers under the free ends
        m.beam((s * 0.085, 0.10, low), (s * 0.085, 4.92, low + (0.0 if state == "ready" else 0.05)), 0.080, 0.110, 1 + int(s > 0), "beam", triangles=110)
        m.rope([(s * 0.085, 4.965, -0.02), (s * 0.085, 4.955, -0.12), (s * 0.085, 4.925, low - 0.02), (s * 0.085, 4.88, low - 0.068), (s * 0.085, 0.15, low - 0.068), (s * 0.085, 0.092, low - 0.03),
                (s * 0.085, 0.076, low + 0.05)], 0.027, sides=5)
        if state == "ready":
            m.rope([(s * 0.085, 0.076, low + 0.05), (s * 0.085, 0.074, -0.03), (s * 0.085 + 0.012, 0.062, 0.006), (s * 0.085 + 0.05, 0.048, 0.016), (0.20, 0.034 + s * 0.012, 0.030 + s * 0.012)], 0.027)
        else:
            m.rope([(s * 0.085, 0.076, low + 0.05), (s * 0.085, 0.074, -0.03), (s * 0.085 + 0.012, 0.062, 0.006), (s * 0.085 + 0.05, 0.048, 0.016), (0.30, 0.032 + s * 0.014, 0.012), (0.55, 0.034 + s * 0.012, 0.012),
                    (0.860, 0.036, 0.018)], 0.027)
    sill(m, 0.031, -0.26, -0.003, "deck", 3)
    sill(m, 4.968, -0.26, -0.003, "deck", 5)
    # the slip hook, as long as a forearm: a tongue on a pivot laid back over its shank, and one bright ring over both
    y, z, big = 0.033, 0.038, 1.4
    at = lambda x, up=0.0, y=y: (0.236 + (x - 0.236) * big, y, z + up * big)
    m.hoop(at(0.715), (0, 1, 0), 0.030 * big, 0.015 * big, sides=10)
    m.hoop(at(0.668), (0, 0.35, 1), 0.030 * big, 0.013 * big, sides=10, stretch=0.62)
    m.sweep([at(0.640), at(0.52), at(0.30), at(0.232)], [(a * big, b * big) for a, b in ((-0.013, -0.010), (0.013, -0.010), (0.013, 0.010), (-0.013, 0.010))], "iron", taper=[0.9, 1.0, 1.0, 1.25])
    m.rod((0.236, y - 0.036, z), (0.236, y + 0.040, z), 0.028)
    tongue = [at(0.236), at(0.224, 0.024), at(0.246, 0.050), at(0.300, 0.062), at(0.400, 0.057), at(0.480, 0.047), at(0.560, 0.044)]
    eight = [(0.0125 * big * math.cos(math.tau * (i + 0.5) / 7), 0.0125 * big * math.sin(math.tau * (i + 0.5) / 7)) for i in range(7)]
    open_ = Matrix() if state == "ready" else turned("Y", -172.0, (0.236, y, z))
    m.sweep(tongue, eight, "iron", (0.0, 1.0, 0.0), open_, 60.0, taper=[1.0, 1.1, 1.15, 1.1, 1.0, 0.85, 0.65])
    if state == "ready":
        m.hoop(at(0.480, 0.022), (1, 0, 0.06), 0.023 * big, 0.015 * big, sides=12, wood="iron_bright", stretch=1.9)
        for dz in (0.014, 0.046):
            m.eye((0.228, y, z + dz), (0, 0, 1), 0.046, 0.030, 0.85)
        m.coil((1.27, 0.335, 0.002), 0.175, 4.2, 0.026, start=math.pi, lead=[(0.272, y + 0.028, 0.070), (0.36, 0.094, 0.020), (0.70, 0.13, 0.016), (1.00, 0.25, 0.016)],
               tail=[(1.35, 0.12, 0.06), (1.15, 0.075, 0.018), (0.965, 0.042, 0.022)], flat=0.85)
    else:
        m.hoop(at(0.615, 0.004), (1, 0, 0.75), 0.023 * big, 0.015 * big, sides=12, wood="iron_bright", stretch=1.9)


# ------------------------------------------------------------------------------------------------ C: the strung planks
def strung(m, state):
    turn, axis, r = {"ready": 0.0, "drop": 50.0, "spent": 88.0}[state], 2.135, 0.102
    half = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(180, 361, 30)]
    for s in (-1.0, 1.0):
        by = turned("Y", -s * turn, (s * axis, 0.0, BEAM))
        m.sweep([(s * axis, y, BEAM) for y in (0.060, 1.1, 2.4, 3.7, 4.94)], half, "pole", by=by, crease=35.0, rough=0.004)
        m.sweep([(s * axis, 0.030, -0.155), (s * axis, 0.031, 0.30), (s * axis, 0.030, 0.70), (s * axis, 0.030, 1.03)], [(-0.046, -0.024), (0.046, -0.024), (0.046, 0.024), (-0.046, 0.024)], "deck",
                (0.0, 1.0, 0.0), by, taper=[1.0, 1.05, 0.9, 0.78], rough=0.003)
        m.hoop((s * axis, 0.030, BEAM), (0, 1, 0), 0.026, 0.012, 0.062, 8, by=by)
        for y in (0.625, 1.875, 3.125, 4.375):                                                # iron stirrups on the beam, in the gaps between the planks
            arc = [(s * (axis + 0.111 * math.cos(math.radians(a))), y, BEAM + 0.111 * math.sin(math.radians(a))) for a in range(0, -181, -30)]
            m.strap([(s * 2.37, y, BEAM + 0.001), (s * 2.252, y, BEAM + 0.001), *arc[1:], (s * (axis - 0.117), y, BEAM + 0.028)], 0.052, 0.008, side=(0.0, s, 0.0))
    sill(m, 0.031, -0.38, -0.19)
    sill(m, 4.968, -0.30, -0.06, which=4)
    frames = []
    for k, y in enumerate(SEATS):
        if state == "ready":
            frame = move(0.0, y, -0.04)
        elif state == "drop":
            frame = move(0.0, y, -0.52 - 0.05 * (k % 3)) @ Matrix.Rotation(math.radians(m.chance.uniform(-7.0, 7.0)), 4, "X") @ Matrix.Rotation(math.radians(m.chance.uniform(-3.0, 3.0)), 4, "Y")
        else:                                                                                 # hung from the far edge, the last one lowest
            frame = move(0.0, 4.86 + m.chance.uniform(-0.03, 0.03), -0.50 - 0.625 * (7 - k)) @ Matrix.Rotation(math.radians(90.0 + m.chance.uniform(-7.0, 4.0)), 4, "X")
        m.board(3 * k + 4, 4.21, 0.492, 0.08, frame)
        frames.append(frame)
    for s in (-1.0, 1.0):                                                                     # the two ropes: over each plank, through it and on under the gap
        x, path = s * 1.32, [(s * 1.32, 4.965, -0.03), (s * 1.32, 4.945, -0.09)]
        for frame in reversed(frames):
            path += [frame @ Vector((x + m.chance.uniform(-0.008, 0.008), a, b)) for a, b in ((0.185, -0.075), (0.168, 0.030), (0.140, 0.053), (0.0, 0.054), (-0.140, 0.053), (-0.168, 0.030), (-0.185, -0.075))]
        if state == "ready":
            path += [(x, 0.078, -0.060), (x, 0.060, 0.004), (x + s * 0.05, 0.085, 0.020)]
            m.rope(path, 0.030, sides=5)
            m.coil((x + s * 0.27, 0.310, 0.002), 0.155, 4.3, 0.028, many=12, start=math.pi if s > 0 else 0.0, lead=[(x + s * 0.05, 0.085, 0.020), (x + s * 0.09, 0.18, 0.016)],
                   tail=[(x + s * 0.26, 0.12, 0.05), (x + s * 0.20, 0.050, 0.0), (x + s * 0.18, 0.030, -0.18)])
        elif state == "spent":
            m.rope(path, 0.030, sides=5)
            m.rope([path[-1], (x, 4.55, -5.05), (x, 3.3, -4.75), (x, 1.7, -2.9), (x + s * 0.05, 0.5, -0.95), (x + s * 0.12, 0.10, -0.24), (x + s * 0.16, 0.030, -0.165), (x + s * 0.17, 0.002, -0.22)], 0.030, 0.30, sides=5)
        else:
            m.rope(path, 0.030, sides=5)
    # the two ropes that hold the levers, and the toggle between them
    for s in (-1.0, 1.0):
        by = turned("Y", -s * turn, (s * axis, 0.0, BEAM))
        top, foot = Vector((s * 2.436, 0.030, 1.030)), Vector((s * 2.436, 0.026, 0.050))
        for spot in (top, foot):
            m.hoop(spot, (0, 0, 1) if spot is foot else (s, 0.0, 0.5), 0.028, 0.012, sides=9)
            m.nail(spot + Vector((s * 0.012, 0.0, 0.0)), (-s, 0, 0), 0.034, 12)
        head = by @ Vector((s * axis, 0.030, 0.965))
        m.wound(head, by.to_3x3() @ Vector((0, 0, 1)), (0.024, 0.042), 0.026, 2, step=0.05, roll=0.0)
        z = 0.040 if s < 0 else 0.072
        if state == "ready":
            m.rope([head + Vector((s * 0.045, 0, 0)), top, (s * 2.428, 0.030, 0.96), foot + Vector((-s * 0.010, 0, 0.03)), (s * 2.36, 0.028, 0.052), (s * 0.35, 0.028, z), (s * 0.053, 0.027, z)], 0.030)
            m.eye((s * 0.003, 0.027, z), (0, 0, 1), 0.050, 0.030)
        else:
            end = Vector((s * 1.02, 0.030, -0.13))
            m.rope([head + Vector((s * 0.04, 0, 0.02)), head.lerp(top, 0.5) - Vector((0, 0, 0.10)), top, (s * 2.428, 0.030, 0.96), foot + Vector((-s * 0.010, 0, 0.03)), (s * 2.30, 0.026, 0.0), (s * 1.9, -0.012, -0.05),
                    (s * 1.45, -0.016, -0.055), end + Vector((s * 0.04, -0.04, 0.05))], 0.028, 0.12)
            m.eye(end + Vector((0, -0.042, 0.045)), (0.2 * s, 0.7, 1), 0.040, 0.028)
    # it stands in the open slot, its thin end up: one blow from above drives it down and out of both loops, then it hangs on its cord behind the sill
    by = move(0.0, 0.027, 0.0) if state == "ready" else move(0.09, 0.108, -0.36) @ Matrix.Rotation(math.radians(172.0), 4, "Y")
    m.rod((0, 0, -0.015), (0, 0, 0.172), 0.066, "deck", 9, by, tip=0.058)
    m.hoop((0, 0, 0.148), (0, 0, 1), 0.0285, 0.005, 0.030, 9, by=by)
    m.solid(shape.lathe([(0.029, 0.160), (0.034, 0.171), (0.033, 0.187), (0.019, 0.197)], 10), "iron_bright", by=by)
    m.rope([(0.14, 0.031, -0.184), (0.10, 0.045, -0.176) if state == "ready" else (0.10, 0.074, -0.184), by @ Vector((0.0, 0.0, -0.012))], 0.012, sides=4)


BEAM = real_traps.BEAM
MAKERS = {"a": tipping, "b": split, "c": strung}


def _idea(letter):
    def put(scene, state):
        """For the look rounds' own scenes, which stand in the bridge's metres."""
        m = real_traps.Made(11, scene.where)
        MAKERS[letter](m, state)
        for item in m.items:
            real_traps.lay(item, move(0.0, NEAR, 0.0))
    return put


IDEAS = {"trap_" + letter: _idea(letter) for letter in "abc"}


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    for word in (["a", "b", "c"] if words == ["parts"] else words):
        letter, *states = word.split(":")
        for state in states or ("ready", "spent"):
            made = real_traps.fresh()
            MAKERS[letter](made, state)
            made.write("trap_%s_%s" % (state, letter))
