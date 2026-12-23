"""The Grappler, able to move: idea A of the look round ("still in their work clothes") in a rest pose, on bones, with its clips.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/grappler.py -- grappler
    ... -- grappler walk-loop haul       draws only the strips of these clips, while you work on them

Sonlm has not picked the look of the dead yet: this is a stand-in, so that something moves. Another look keeps the bones, the
clips and the cloth, and gets another skin.

Its rest pose is stooped, with straight legs and the arms 28 degrees out, palms in: cloth and skin are modelled there.
While you work on a move: tools/try_clip.py draws it on the finished body in half a minute and says what goes through what.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import kit
import look_dead as clay
import moves
import numpy as np
import shape
from dead_body import Body, made, wave
from look_dead import CLOTH, COAT, DARK, DOWN, SKIN, SLEEVE, Head, loop, unit, v3
from mathutils import Vector

NAME = "grappler"
JOINTS = {
    "hips": (0, .13, .87), "waist": (0, .115, 1.02), "chest": (0, -.015, 1.21), "neck": (0, -.15, 1.345), "crown": (0, -.40, 1.215),
    "shoulder": (.200, -.095, 1.27), "elbow": (.352, -.075, .975), "wrist": (.480, -.110, .705), "knuckles": (.532, -.128, .592), "fingers": (.580, -.150, .470),
    "hip": (.100, .125, .855), "knee": (.112, .085, .470), "ankle": (.118, .115, .085), "toes": (.135, -.075, .0)}
TRUNK, ARMS, LEGS = ("hips", "spine", "chest"), ("arm", "forearm"), ("hips", "thigh", "shin", "foot")
THICK = {"hips": .20, "spine": .19, "chest": .19, "head": .13, "arm": .095, "forearm": .080}
# The coat from the hip down: seven chains, the first in the middle of its front.
SKIRT = moves.Hems([(.80, (0, .06), (.225, .215)), (.60, (.0, .045), (.250, .250)), (.40, (.0, .04), (.278, .285))], count=7, stiff=1.0)


def coat(w):
    """The heavy coat with its sleeves; it closes over the front and is torn all round at the knee."""
    c = w.clay(CLOTH, 2500, TRUNK + ARMS, True)
    c.limb([(0, .14, .84), (0, .11, 1.02), (0, -.015, 1.22), (0, -.145, 1.35)], [(.200, .175), (.190, .160), (.230, .155), (.150, .108)], facets=COAT)
    c.limb([(0, .03, 1.16), (0, .06, .84), (0, .04, .36)], [(.195, .175), (.225, .215), (.280, .285)], soft=.04, facets=COAT, roll=8)
    trunk, j = c.twin().add(c), JOINTS
    for s in (1, -1):
        sh, el, wr = (v3((j[k][0] * s, j[k][1], j[k][2])) for k in ("shoulder", "elbow", "wrist"))
        c.limb([(s * .10, -.07, 1.34), sh, el, wr], [.095, .100, .083, .080], soft=.035, facets=SLEEVE, roll=s * 12)
        c.flat(wr, unit(wr - el) + v3((0, .15, 0)), around=wr, reach=.19)
        c.gouge([(s * .43, .92), (s * .37, 1.00), (s * .33, 1.05)], [0, .020, 0], [.02, .035, .02])  # where the elbow bends
    for line, deep, wide in (([(-.10, 1.12), (.00, .86), (.03, .38)], [0, .040, .055], [.03, .045, .060]), ([(.02, 1.10), (.15, .80), (.205, .38)], [0, .030, .045], [.03, .04, .05]),
                             ([(-.15, 1.06), (-.145, .80), (-.14, .38)], [0, .032, .050], [.03, .050, .060])):
        c.gouge(line, deep, wide, lean=.35)
    for line, deep, wide in (([(-.02, 1.36), (.03, 1.0), (.05, .38)], [0, .035, .06], [.03, .045, .06]), ([(.12, 1.28), (.16, .95), (.19, .38)], [0, .035, .055], [.03, .045, .06]),
                             ([(-.12, 1.28), (-.14, .95), (-.13, .38)], [0, .035, .055], [.03, .045, .06])):
        c.gouge(line, deep, wide, view="back", lean=-.3)
    for view in ("left", "right"):
        c.gouge([(-.02, 1.02), (.02, .8), (.00, .38)], [0, .03, .05], [.03, .045, .055], view=view, lean=.3)
        c.gouge([(.12, 1.05), (.17, .8), (.20, .38)], [0, .03, .05], [.03, .045, .055], view=view, lean=-.3)
    c.limb([(0, .04, .30), (0, .05, .70), (0, .07, .92)], [(.250, .255), (.200, .190), (.12, .11)], cut=True)
    c.flat((0, .04, .42), (.06, -.05, -1), around=(0, .04, .30), reach=.42)
    c.hem((0, .04), .27, .41, ((258, .24, .12), (296, .13, .10), (340, .28, .14), (22, .14, .10), (70, .30, .14), (112, .15, .10), (160, .26, .13), (212, .15, .11)))
    c.limb([(0, -.10, 1.38), (0, -.24, 1.37)], [(.135, .105), (.118, .105)], soft=.05)
    return c, trunk


def legs(w):
    """Each trouser leg by itself, so that the two cannot grow together at their cuffs."""
    for s, tears in ((1, ((275, .16, .05), (20, .10, .05), (150, .13, .05))), (-1, ((250, .14, .05), (60, .10, .05), (170, .16, .05)))):
        side = ".L" if s > 0 else ".R"
        d = w.clay(DARK, 450, ("hips", "thigh" + side, "shin" + side, "foot" + side))
        hip, knee, ankle = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("hip", "knee", "ankle"))
        clay.leg(d, hip, knee, ankle, [.105, .076, .076], .68, tears)
        d.limb([knee * .5 + ankle * .5, ankle], [.047, .046])
        clay.foot(d, ankle, (s * .08, -1), .28)
        d.limb([(s * .02, .10, .94), (s * .06, .10, .82)], [(.10, .13), (.11, .15)], soft=.03)


def rope_coil(w, trunk):
    """Three turns of rope over the left shoulder, tied across the breast: the day's work, still on it."""
    coil = []
    for k in range(3):
        path = loop(trunk, (-.055 - .015 * k, 0, 1.13), (.56, -.12 + .03 * k, .74), (.03, 1, .1), .022, slack=.01 + .025 * k)
        coil.append([p + Vector((.040 * (1 - k), 0, .014 * (1 - k))) for p in path])
        w.solid(shape.tube(coil[-1], .0215, 6, closed=True), SKIN, TRUNK, 50)
    spot = min(range(len(coil[1])), key=lambda i: (coil[1][i] - Vector((-.02, -.24, 1.08))).length)
    middle, along = v3(coil[1][spot]), unit(v3(coil[1][(spot + 1) % len(coil[1])]) - v3(coil[1][spot - 1]))
    across = unit(v3(min(coil[0], key=lambda p: (p - coil[1][spot]).length)) - middle)
    for k in range(3):
        turns = np.linspace(0, math.tau, 14, endpoint=False)
        w.solid(shape.tube([Vector(middle + along * (.036 * (k - 1) + .004 * math.sin(3 * a)) + across * .080 * math.cos(a) + np.cross(along, across) * .040 * math.sin(a)) for a in turns], .0165, 5, closed=True), SKIN, TRUNK, 50)


def body(w):
    c, trunk = coat(w)
    head = Head((0, -.330, 1.250), bow=20, turn=0, tilt=4)
    face = w.small(head.at(0, .04, -.05), .13, SKIN, 260, ("head",))
    hood, dark = w.small(head.middle, .26, CLOTH, 520, ("head", "chest"), step=.007, soft=.05), w.small(head.middle, .22, DARK, 100, ("head",), step=.007)
    head.hood(hood, dark, face)
    hood.limb([(0, -.10, 1.37), (0, -.20, 1.36), (0, -.27, 1.33)], [(.128, .100), (.118, .100), (.110, .10)], soft=.05)
    head.blob(hood, (0, .150, -.030), (.086, .124, .126), cut=True)
    for s in (1, -1):
        el, wr, kn = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("elbow", "wrist", "knuckles"))
        clay.hand(w.small(wr + DOWN * .1, .22, SKIN, 420, ("hand", "fingers"), soft=.010), wr - unit(wr - el) * .02, kn - wr, (s, 0, .42), (0, -1, 0), .285, curl=(12, 20, 16))
    legs(w)
    rope_coil(w, trunk)
    return w.body()


# ------------------------------------------------------------------------------------------- its moves
# Places in metres, angles in degrees away from the rest pose: see tools/figure.py. The line of its hook hangs at x 0, y .49, just
# outside the deck's edge (y .45); the rail's rope runs over that edge, 1 m up.
LINE = .49


def on_line(m, side, z, tilt=0.0):
    """A hand closed round the line at the height `z`, fingers up."""
    s = 1 if side == ".L" else -1
    return m.hand(side, (0, LINE, z), (-.30 * s, -.42 + tilt, .86), (s, .25, .25), deep=.105, off=.042)


def on_deck(m, side, x, y, turn=0.0, z=0.0):
    """A hand flat on the planks, fingers toward the warden and a little out."""
    s = 1 if side == ".L" else -1
    return m.hand(side, (x * s, y, z + .012), (s * (.15 + turn), -1, -.06), (0, -.06, 1), deep=.10, off=.040)


def walk_loop(m, need):
    def heavy(phase):  # it hauls the day's rope with it: the left shoulder carries it and dips over the left foot
        return {"hips": (0, 3.0 * wave(phase, .15), 0), "spine": (2.5 * wave(2 * phase, .1), -4.0 * wave(phase, .12), 0), "chest": (3.0 * wave(2 * phase, .0), -3.0 * wave(phase, .08), 0),
                "head": (6.0 + 4.0 * wave(2 * phase, -.12), 5.0 * wave(phase, -.10), 4.0 * wave(phase, .3)), "arm.L": (4, 4, 0), "arm.R": (8, 2, 0),
                "hand.L": (6 * wave(phase, .55), 0, 0), "hand.R": (6 * wave(phase, .05), 0, 0), "fingers.L": (0, -22, 0), "fingers.R": (0, -30, 0)}
    m.walk("walk-loop", 1.1, 1.2, stance=.64, lift=.065, lean=3.0, bob=.020, sway=.045, hip_twist=8.0, swing=17.0, heel=34.0, extra=heavy,
           late={"arm.L": .10, "arm.R": .10, "forearm.L": .16, "forearm.R": .16, "head": .06})


HANG = {"at": (0, .60, -2.82), "hips": (-14, 0, 0), "spine": (-15, 0, 0), "chest": (-17, 0, 0), "head": (-14, 0, 0), "thigh.L": (14, 2, 0), "thigh.R": (4, 4, 0),
        "shin.L": (-24, 0, 0), "shin.R": (-34, 0, 0), "foot.L": (-30, 0, 0), "foot.R": (-34, 0, 0), "fingers.L": (0, -62, 0), "fingers.R": (0, -62, 0)}


def hang_loop(m, need):
    left, right = on_line(m, ".L", -.84), on_line(m, ".R", -.99)

    def pose(phase):
        a, b, c = wave(phase), wave(phase, -.10), wave(phase, -.20)
        p = {**HANG, "pin hand.L": left[0], "pin hand.R": right[0], "aim elbow.L": (.8, .5, -.35), "aim elbow.R": (-.8, .5, -.35)}
        p["at"] = (.022 * a, .60 + .012 * wave(2 * phase), -2.82 + .010 * wave(2 * phase, .2))
        p["hips"], p["spine"], p["chest"] = (-14, 3.0 * a, 9.0 * b), (-15, 0, 3.0 * b), (-17, 0, 2.0 * a)
        p["head"] = (-14 + 3 * wave(phase, .3), 5 * c, -6 * b)
        p["thigh.L"], p["thigh.R"] = (14 + 3 * c, 2 + 2 * b, 0), (4 - 4 * c, 4 - 2 * b, 0)
        p["shin.L"], p["shin.R"] = (-24 - 5 * wave(phase, -.3), 0, 0), (-34 + 6 * wave(phase, -.3), 0, 0)
        return p

    faces = {"face hand.L": left[1], "face hand.R": right[1]}
    seconds = 2.0
    lines = {}
    for f in range(13):
        for key, value in pose(f / 12).items():
            lines.setdefault(key, []).append((f / 12 * seconds, value))
    for key, value in faces.items():
        lines[key] = [(0, value), (seconds, value)]
    m.play("hang-loop", seconds, lines)


def haul(m, need):
    """Six seconds: three pulls hand over hand, a hand on the planks, the other, the hood over the edge; a foot up beside its hand; in
    under the rope on hands and feet; and up, the head last."""
    need("hang-loop"), need("walk-loop")
    end = m.first("walk-loop")
    L, R = ".L", ".R"
    grip = {k: on_line(m, s, z, t) for k, (s, z, t) in {"r1": (R, -.52, 0), "l1": (L, -.08, .1), "r2": (R, .30, .2)}.items()}
    deck = {k: on_deck(m, s, x, y, t) for k, (s, x, y, t) in {"l": (L, .27, .24, .2), "r": (R, .26, .20, .25), "l2": (L, .25, -.24, .1), "r2": (R, .23, -.34, .1)}.items()}
    up = lambda spot, dy, dz: tuple(np.add(spot, (0, dy, dz)))
    hang_l, hang_r = m.last("hang-loop")["pin hand.L"], m.last("hang-loop")["pin hand.R"]
    foot = {s: end["pin foot" + s] for s in (L, R)}
    lines = {
        # the way of the hips: 0 is where they are as it stands
        "at": [(.20, (0, .61, -2.84)), (.85, (-.02, .66, -2.38)), (1.0, (-.02, .68, -2.36)), (1.60, (.03, .76, -1.94)), (1.75, (.03, .78, -1.92)), (2.30, (-.02, .80, -1.52)), (2.50, (0, .80, -1.48)),
               (3.0, (.03, .74, -1.16)), (3.15, (.02, .72, -1.12)), (3.80, (0, .50, -.60)), (4.15, (.03, .36, -.47)), (4.65, (-.02, .04, -.36)), (4.95, (-.02, -.10, -.34)), (5.45, (0, -.06, -.20))],
        "hips": [(.85, (-14, -5, 6)), (1.6, (-16, 5, -6)), (2.3, (-16, -4, 5)), (3.0, (-6, 4, -5)), (3.8, (16, 0, 4)), (4.2, (34, -4, 8)), (4.7, (50, 3, -5)), (5.1, (44, 0, -3)), (5.55, (18, 0, 0))],
        "spine": [(.85, (-14, -5, 0)), (1.6, (-16, 5, 0)), (2.3, (-16, -5, 0)), (3.0, (-8, 4, 0)), (3.8, (2, 0, 0)), (4.6, (10, 0, 0)), (5.1, (14, 0, 0)), (5.6, (12, 0, 0))],
        "chest": [(.85, (-16, -7, -6)), (1.6, (-18, 7, 6)), (2.3, (-18, -6, -6)), (3.0, (-12, 5, 4)), (3.8, (-6, 0, 0)), (4.6, (2, 0, 0)), (5.1, (10, 0, 0)), (5.65, (10, 0, 0))],
        "head": [(.5, (-26, 0, 0)), (1.6, (-22, 0, 0)), (2.5, (-24, 0, 0)), (3.05, (-14, 4, -14)), (3.5, (-20, -3, 12)), (4.2, (-46, 4, 4)), (4.7, (-52, 0, 0)), (5.2, (-8, 0, 0)), (5.6, (22, 3, 0))],
        "pin hand.R": [(.10, hang_r), (.42, up(hang_r, .10, .28)), (.72, grip["r1"][0]), (1.72, grip["r1"][0]), (2.0, up(grip["r1"][0], .10, .42)), (2.24, grip["r2"][0]), (3.05, grip["r2"][0]),
                       (3.22, up(deck["r"][0], .10, .20)), (3.36, deck["r"][0]), (4.55, deck["r"][0]), (4.70, up(deck["r2"][0], .22, .10)), (4.84, deck["r2"][0]), (5.12, deck["r2"][0]), (5.75, None)],
        "face hand.R": [(1.72, grip["r1"][1]), (2.24, grip["r2"][1]), (3.05, grip["r2"][1]), (3.32, deck["r"][1]), (6.0, deck["r2"][1])],
        "pin hand.L": [(.95, hang_l), (1.22, up(hang_l, .10, .42)), (1.48, grip["l1"][0]), (2.42, grip["l1"][0]), (2.62, up(deck["l"][0], .16, .16)), (2.78, deck["l"][0]), (4.22, deck["l"][0]),
                       (4.38, up(deck["l2"][0], .24, .11)), (4.52, deck["l2"][0]), (4.98, deck["l2"][0]), (5.55, None)],
        "face hand.L": [(1.48, grip["l1"][1]), (2.42, grip["l1"][1]), (2.72, deck["l"][1]), (6.0, deck["l2"][1])],
        "aim elbow.L": [(2.4, (.8, .5, -.35)), (2.8, (.9, .5, .3)), (3.8, (.8, .7, .2)), (5.0, (.9, .4, .1))], "aim elbow.R": [(3.0, (-.8, .5, -.35)), (3.4, (-.9, .5, .3)), (3.8, (-.8, .7, .2)), (5.0, (-.9, .4, .1))],
        "fingers.L": [(.95, (0, -62, 0)), (1.2, (0, -12, 0)), (1.5, (0, -62, 0)), (2.42, (0, -62, 0)), (2.65, (0, 14, 0)), (2.85, (0, 4, 0)), (5.0, (0, 4, 0))],
        "fingers.R": [(.12, (0, -62, 0)), (.4, (0, -12, 0)), (.74, (0, -62, 0)), (1.72, (0, -62, 0)), (1.95, (0, -12, 0)), (2.26, (0, -62, 0)), (3.05, (0, -62, 0)), (3.22, (0, 14, 0)), (3.42, (0, 4, 0)), (5.15, (0, 4, 0))],
        "pin foot.R": [(3.62, None), (3.95, (-.24, .60, .20)), (4.18, (-.150, foot[R][1] + .03, .092)), (4.9, (-.135, foot[R][1] + .01, .088)), (6.0, foot[R])],
        "face foot.R": [(3.95, (-30, 0, 18)), (4.18, (2, 0, 14)), (5.2, (0, 0, 6)), (6.0, end["face foot.R"])], "aim knee.R": [(3.6, (-.5, -1, .1)), (3.95, (-1, -.5, .3)), (4.6, (-.8, -1, .2)), (6.0, (0, -1, 0))],
        "pin foot.L": [(4.05, None), (4.45, (.22, .58, .22)), (4.70, (.17, .22, .15)), (5.05, (.16, .10, .10)), (5.30, (.15, .08, .10)), (5.68, (.13, -.22, .16)), (6.0, foot[L])],
        "face foot.L": [(4.45, (-34, 0, 10)), (4.75, (-26, 0, 10)), (5.30, (-24, 0, 6)), (5.7, (6, 0, 0)), (6.0, end["face foot.L"])], "aim knee.L": [(4.0, (.5, -1, .1)), (4.45, (1, -.5, .2)), (5.0, (.7, -1, .1)), (6.0, (0, -1, 0))],
        "thigh.L": [(.55, (44, 6, 0)), (.95, (6, 2, 0)), (1.35, (20, 4, 0)), (1.65, (4, 2, 0)), (2.05, (46, 6, 0)), (2.4, (8, 2, 0)), (3.3, (24, 6, 0)), (3.8, (2, 2, 0)), (4.3, (30, 8, 0))],
        "thigh.R": [(.55, (18, 4, 0)), (.95, (2, 4, 0)), (1.35, (46, 6, 0)), (1.70, (4, 2, 0)), (2.05, (18, 4, 0)), (2.45, (2, 4, 0)), (3.3, (30, 6, 0)), (3.7, (30, 10, 0))],
        "shin.L": [(.55, (-62, 0, 0)), (.95, (-20, 0, 0)), (1.35, (-34, 0, 0)), (1.65, (-18, 0, 0)), (2.05, (-66, 0, 0)), (2.4, (-24, 0, 0)), (3.3, (-44, 0, 0)), (3.8, (-16, 0, 0)), (4.3, (-60, 0, 0))],
        "shin.R": [(.55, (-36, 0, 0)), (.95, (-22, 0, 0)), (1.35, (-66, 0, 0)), (1.70, (-22, 0, 0)), (2.05, (-34, 0, 0)), (2.45, (-20, 0, 0)), (3.3, (-50, 0, 0)), (3.7, (-70, 0, 0))],
    }
    m.play("haul", 6.0, lines, after="hang-loop", before="walk-loop", late={"head": .05})


def slip(m, need):
    """Its hook was struck: the hands slide half a metre down the line and lock; the body falls on past them and is caught."""
    need("hang-loop")
    first = m.first("hang-loop")
    at, l, r = first["at"], first["pin hand.L"], first["pin hand.R"]
    drop = ((0, .50), (.07, .485), (.14, .40), (.21, .235), (.28, .02), (.31, .0))
    down = lambda p, z: (p[0], p[1], p[2] + z)
    m.play("slip", 0.8, {
        "at": [(s, down(at, z + (.03 if s < .2 else 0))) for s, z in drop[:5]] + [(.36, down(at, -.085)), (.48, down(at, .018)), (.60, down(at, -.012)), (.8, at)],
        "pin hand.L": [(s, down(l, z)) for s, z in drop] + [(.8, l)], "pin hand.R": [(s, down(r, z)) for s, z in drop] + [(.8, r)],
        "face hand.L": [(0, first["face hand.L"]), (.8, first["face hand.L"])], "face hand.R": [(0, first["face hand.R"]), (.8, first["face hand.R"])],
        "aim elbow.L": [(0, (.9, .4, .1)), (.8, first["aim elbow.L"])], "aim elbow.R": [(0, (-.9, .4, .1)), (.8, first["aim elbow.R"])],
        "fingers.L": [(0, (0, -30, 0)), (.24, (0, -30, 0)), (.30, (0, -66, 0)), (.8, (0, -62, 0))], "fingers.R": [(0, (0, -30, 0)), (.24, (0, -30, 0)), (.30, (0, -66, 0)), (.8, (0, -62, 0))],
        "hips": [(0, (-6, 0, 0)), (.2, (-2, 6, 8)), (.36, (-20, 0, -4)), (.52, (-8, -3, -8))], "spine": [(0, (-8, 0, 0)), (.2, (0, 3, 0)), (.36, (-20, 0, 0)), (.55, (-10, 0, 0))],
        "chest": [(0, (-10, 0, 0)), (.2, (-4, 0, 0)), (.36, (-20, 0, 0)), (.55, (-14, 0, 0))], "head": [(0, (-18, 0, 0)), (.18, (-26, 0, 0)), (.38, (16, 5, 0)), (.55, (-4, -3, 0))],
        "thigh.L": [(0, (12, 2, 0)), (.2, (52, 8, 0)), (.40, (-8, 4, 0)), (.58, (24, 0, 0))], "thigh.R": [(0, (6, 4, 0)), (.22, (38, 12, 0)), (.42, (-16, 6, 0)), (.60, (14, 2, 0))],
        "shin.L": [(0, (-30, 0, 0)), (.22, (-58, 0, 0)), (.42, (-8, 0, 0)), (.60, (-32, 0, 0))], "shin.R": [(0, (-30, 0, 0)), (.24, (-70, 0, 0)), (.44, (-14, 0, 0)), (.62, (-42, 0, 0))]},
        before="hang-loop", late={"head": .03})


def cross_loop(m, need):
    """Hand over hand along a line across a gap: 5 m in 12 s, so two thirds of a metre in a loop. The legs come behind, useless."""
    seconds, stance, step = 1.6, .60, 5.0 / 12.0 * 1.6
    lines = {}

    def hand(side, phase):
        s = 1 if side == ".L" else -1
        share = phase / stance if phase < stance else (phase - stance) / (1 - stance)
        far, high = step * stance, 0.0
        if phase < stance:
            y = -.21 - far / 2 + far * share
        else:
            soft = share * share * (3 - 2 * share)
            y, high = -.21 + far / 2 - far * soft, math.sin(math.pi * share)
        pin, face = m.hand(side, (s * .03 * high, y, 1.625 - .05 * high), (-.30 * s, -.30 + .5 * high * (.5 - share), .9), (s, 0, .3), deep=.105, off=.042)
        return pin, face, high

    for f in range(25):
        phase, now = f / 24, f / 24 * seconds
        a, b = wave(phase, .22), wave(phase, .10)                         # it hangs under the hand that holds: left at first
        p = {"at": (.055 * a, .02, -.375 - .020 * wave(2 * phase, .05)), "hips": (-16, 5 * b, -15 * wave(phase, .02)), "spine": (-13, 5 * a, 5 * wave(phase, .10)), "chest": (-13, 6 * a, 9 * wave(phase, .16)),
             "head": (-27 + 4 * wave(2 * phase, .2), -5 * b, -7 * wave(phase, .1)), "aim elbow.L": (.9, .45, -.2), "aim elbow.R": (-.9, .45, -.2),
             "thigh.L": (-7 + 9 * wave(phase, -.12), 3, 0), "thigh.R": (-13 + 9 * wave(phase, .38), 5, 0), "shin.L": (-22 - 9 * wave(phase, -.26), 0, 0), "shin.R": (-30 - 9 * wave(phase, .24), 0, 0),
             "foot.L": (-30, 0, 0), "foot.R": (-34, 0, 0)}
        for side, shift in ((".L", 0.0), (".R", .5)):
            pin, face, high = hand(side, (phase + shift) % 1.0)
            p["pin hand" + side], p["face hand" + side], p["fingers" + side] = pin, face, (0, -64 + 58 * min(1.0, high * 1.4), 0)
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    m.play("cross-loop", seconds, lines, air=(0, .42, 0), late={"head": .06})


def edge_loop(m, need):
    """Sideways along a side beam, to its own left, both hands on the rope: 5 m in 12 s, half a metre in a loop. Played backwards it
    goes to its right."""
    seconds, step = 1.2, 5.0 / 12.0 * 1.2
    lines = {}

    def slide(phase, stance, middle):
        far, share = step * stance, phase / stance if phase < stance else (phase - stance) / (1 - stance)
        if phase < stance:
            return middle + far / 2 - far * share, 0.0
        return middle - far / 2 + far * share * share * (3 - 2 * share), math.sin(math.pi * share)

    for f in range(25):
        phase, now = f / 24, f / 24 * seconds
        a = wave(phase, .30)
        p = {"at": (.045 * wave(phase, .55), .20 + .012 * wave(2 * phase, .1), -.105 + .022 * wave(2 * phase, .30)), "hips": (-8, -4 * a, 6 * wave(phase, .1)), "spine": (-5, 3 * a, 0), "chest": (-4, 4 * a, -6 * wave(phase, .1)),
             "head": (0 + 3 * wave(2 * phase), 4 * wave(phase, .1), 30 + 5 * wave(phase, .2)), "aim elbow.L": (.75, .25, -.8), "aim elbow.R": (-.75, .25, -.8)}
        for side, shift, middle in ((".L", 0.0, .235), (".R", .5, -.235)):
            s = 1 if side == ".L" else -1
            x, high = slide((phase + shift) % 1.0, .62, middle)
            p["pin foot" + side], p["face foot" + side] = (x, .055 + .035 * high, .085 + .075 * high), (-16 * high, 0, 14)
            p["aim knee" + side] = (.45 * s, -1, 0)
            x, high = slide((phase + shift + .18) % 1.0, .70, middle * 1.25)
            p["pin hand" + side], p["face hand" + side] = m.hand(side, (x, -.125, 1.085 + .055 * high), (-.12 * s, -.95, -.20 + .3 * high), (s * .20, -.20, .95), deep=.105, off=.045)
            p["fingers" + side] = (0, -58 + 40 * high, 0)
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    m.play("edge-loop", seconds, lines, late={"head": .08})


def shove(m, need):
    """One arm sweeps the warden aside, from its own left to its right, with the back of the hand. The head goes on looking at the town."""
    need("walk-loop")
    p = m.first("walk-loop")
    add = lambda key, *more: tuple(a + b for a, b in zip(p.get(key, (0, 0, 0)), more))
    flat = lambda side, y, z: tuple(np.add(p["pin foot" + side], (0, y, z)))
    m.play("shove", 0.8, {
        "at": [(.17, add("at", .02, -.03, -.035)), (.40, add("at", -.05, -.12, -.02)), (.55, add("at", -.05, -.11, -.01))],
        "hips": [(.17, add("hips", 3, 0, 10)), (.40, add("hips", 6, 0, -14)), (.58, add("hips", 3, 0, -9))], "spine": [(.17, add("spine", 4, 3, 10)), (.41, add("spine", 2, -4, -14)), (.58, add("spine", 1, -2, -8))],
        "chest": [(.17, add("chest", 6, 4, 18)), (.43, add("chest", -2, -6, -26)), (.59, add("chest", 0, -3, -14))], "head": [(.18, add("head", 0, -4, -30)), (.43, add("head", -4, 4, 44)), (.60, add("head", 0, 0, 22))],
        "arm.R": [(.16, (46, -22, -30)), (.26, (58, -6, -16)), (.46, (38, 54, 32)), (.52, (24, 54, 32)), (.66, (2, 14, 8))], "forearm.R": [(.16, (74, -30, 0)), (.28, (50, -16, 0)), (.46, (12, 2, 0)), (.54, (10, 2, 0)), (.67, (24, 0, 0))],
        "hand.R": [(.16, (10, -18, 0)), (.36, (-8, 6, 0)), (.50, (6, 24, 0)), (.64, (4, 0, 0))], "fingers.R": [(.16, (0, -40, 0)), (.42, (0, 6, 0)), (.60, (0, -12, 0))],
        "arm.L": [(.2, add("arm.L", -8, 6, 0)), (.44, add("arm.L", 16, 4, 0)), (.62, add("arm.L", 8, 0, 0))],
        "pin foot.L": [(.14, flat(".L", 0, -.004)), (.60, flat(".L", 0, -.004))], "face foot.L": [(.14, (0, 0, 0)), (.60, (0, 0, 0))],
        "pin foot.R": [(.2, flat(".R", 0, .012)), (.38, flat(".R", -.02, .05)), (.60, flat(".R", 0, .012))], "face foot.R": [(.2, (-12, 0, 0)), (.38, (-28, 0, 0)), (.60, (-12, 0, 0))]},
        after="walk-loop", before="walk-loop", late={"arm.L": .05, "forearm.L": .08, "hand.R": .03})


def fall_loop(m, need):
    """On its back, the arms still up for the rope that is gone, the coat streaming. The game turns it slowly over."""
    seconds = 1.0
    lines = {}
    for f in range(17):
        phase, now = f / 16, f / 16 * seconds
        a, b, c = wave(phase), wave(phase, .25), wave(phase, .5)
        p = {"at": (.02 * a, .05, .12), "hips": (-66 + 3 * b, 4 * a, 5 * b), "spine": (6 + 4 * wave(phase, .1), 3 * b, 0), "chest": (4 + 4 * wave(phase, .2), -3 * a, 0), "head": (14 + 6 * wave(phase, .35), 5 * b, 6 * a),
             "arm.L": (118 + 16 * a, 14 + 5 * b, 0), "arm.R": (126 + 16 * c, 20 - 5 * b, 0), "forearm.L": (26 - 18 * wave(phase, .9), 0, 0), "forearm.R": (24 - 18 * wave(phase, .4), 0, 0),
             "hand.L": (18 * wave(phase, .8), 0, 0), "hand.R": (18 * wave(phase, .3), 0, 0), "fingers.L": (0, -26 + 34 * wave(phase, .7), 0), "fingers.R": (0, -26 + 34 * wave(phase, .2), 0),
             "thigh.L": (58 + 12 * wave(phase, .55), 8, 0), "thigh.R": (30 + 12 * wave(phase, .05), 14, 0), "shin.L": (-62 + 14 * wave(phase, .45), 0, 0), "shin.R": (-40 - 14 * wave(phase, .95), 0, 0),
             "foot.L": (-24, 0, 0), "foot.R": (-30, 0, 0)}
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    m.play("fall-loop", seconds, lines, air=(0, 0, 9.0))


CLIPS = {"walk-loop": walk_loop, "hang-loop": hang_loop, "haul": haul, "slip": slip, "cross-loop": cross_loop, "edge-loop": edge_loop, "shove": shove, "fall-loop": fall_loop}


def clips(rig, only=()):
    return made(moves.Moves(rig, SKIRT), CLIPS, only)


def build(only):
    w = Body(NAME, .008, JOINTS, THICK, SKIRT)
    body(w)
    clips(w.rig)
    return kit.finish(NAME, only or None)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    sys.exit(0 if build([x for x in words if x != NAME]) else 1)
