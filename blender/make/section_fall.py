"""The fall of a section, reckoned: beams, planks, posts, ropes and ribs as heavy bodies that hang together until something tears. make/section_break.py puts its numbers on the bones.

    nice uv run -q --no-project --with numpy --with mujoco python make/section_fall.py                 writes work/section/fall.npz (some seconds; section_break.py calls it when the file is missing)
    ... -- strip <out.png> [eye|side|three] [every=4]       draws it in plain boxes, to look at

Reckoned with MuJoCo (Google DeepMind, Apache License 2.0, https://github.com/google-deepmind/mujoco): a tool, nothing of it is in the model.

What is put in is only what holds and when it lets go; the rest is weight. Oak at 700 kg in a cubic metre: a plank weighs 140 kg, a beam 260 kg, the section 1.8 tons.
  0.00 s   the right beam breaks through near its middle. Its halves hang on the torn wood at their joints and swing down like two doors
  0.19 s   the left beam breaks; so the deck first drops to the right
  nails    each holds until it is pulled harder than an old forged nail in old oak can hold
  joints   each half tears off at an angle of its own
  ropes    what hangs on them goes down with the deck: they are drawn into a V, tear, and whip
  ribs     they hang on their hooks like a rope ladder until the hooks come out
Axes: the section's own, x to the right, y to the far pier, z up, 0 at the deck's top.
"""
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent
FILE = HERE / "work" / "section" / "fall.npz"
FPS, LONG = 30, 2.0
DEEP, SPEED = 0.25, 0.45                                 # the bow at the end of the groan, and how fast it still grows there, metres in a second
SIDES = {"r": 2.375, "l": -2.375}
JOINT = {("r", 0): -2.245, ("r", 1): 2.235, ("l", 0): -2.235, ("l", 1): 2.245}             # y where each half tears off its stub (make/beam_stub.py)
MIDDLE = {"r": 0.20, "l": -0.26}                         # y where each beam breaks through
BREAKS = {"r": 0.0, "l": 0.19}                           # seconds
OFF = {("r", 0): 50.0, ("r", 1): 40.0, ("l", 0): 37.0, ("l", 1): 47.0}                      # degrees at which each half tears off its stub
PLANK = lambda k: -2.1875 + 0.625 * k
RIBS, ROPE_X = 7, 2.10
NAIL = 5200.0                                            # newtons that a pair of old nails holds, about; some hold longer, so that no two planks turn alike:
HOLDS = {"0_l": 2.4, "1_r": 3.2, "2_l": 4.5, "3_r": 0.17, "4_r": 3.6, "5_l": 3.0, "6_r": 1.5, "6_l": 0.5, "7_l": 2.2}       # plank from the town's side on, and which end
SADDLE = 2.27                                            # y of the leaning posts' heads: there the ropes that stay hang from
HOOKS = {("r", 0): 0.70, ("l", 0): 0.58, ("r", 1): 0.52, ("l", 1): 0.78}                        # seconds when each hook of the ribs is pulled out
RAIL = {"r": (-1.0, -1.48, 0.62), "l": (1.0, 1.48, 0.74)}      # the end whose post stays; y where the rope tears; when
WOOD = 700.0


def bow(y, deep=DEEP):
    """How far the deck has sunk at y at the end of the groan: half a smooth bow, half a kink where it cracks."""
    return deep * (0.45 * np.cos(np.pi * np.asarray(y) / 5.0) + 0.55 * (1.0 - np.abs(np.asarray(y)) / 2.5))


def slope(y, deep=DEEP):
    """dz/dy of the sunken deck there."""
    return -(bow(y + 0.01, deep) - bow(y - 0.01, deep)) / 0.02


def quat_x(a):
    return "%.6f %.6f 0 0" % (math.cos(a / 2), math.sin(a / 2))


def world():
    out = ['<mujoco><option timestep="0.0005" gravity="0 0 -9.81" integrator="implicitfast" density="1.2" viscosity="0.00002" cone="elliptic"/>'
           '<size memory="200M"/><default><geom friction="0.45 0.01 0.001" solref="0.008 1" solimp="0.9 0.97 0.004"/></default><worldbody>']
    ties = ["<equality>"]
    tight = ["<tendon>"]
    # what stays: the stubs
    for (side, far), y in JOINT.items():
        end = 2.5 if far else -2.5
        out.append('<geom name="stub_%s%d" type="box" pos="%.4f %.4f -0.29" size="0.125 %.4f 0.15" contype="0" conaffinity="1"/>' % (side, far, SIDES[side], (y + end) / 2, abs(end - y) / 2))
    # the four halves: three pieces each, along the bow
    for (side, far), y in JOINT.items():
        mid = MIDDLE[side]
        out.append('<body name="half_%s%d" pos="%.4f 0 0"><freejoint/>' % (side, far, SIDES[side]))
        marks = np.linspace(y, mid, 4)
        for a, b in zip(marks, marks[1:]):
            za, zb = -0.23 - bow(a), -0.23 - bow(b)
            out.append('<geom type="box" pos="0 %.4f %.4f" quat="%s" size="0.125 %.4f 0.15" density="%g" contype="0" conaffinity="3"/>'
                       % ((a + b) / 2, (za + zb) / 2 - 0.012, quat_x(math.atan2(zb - za, b - a)), math.hypot(b - a, zb - za) / 2, WOOD))
        out.append("</body>")
        for k, x in enumerate((-0.10, 0.10)):            # the hinge: torn wood on the side that was pressed
            ties.append('<connect name="joint_%s%d_%d" body1="half_%s%d" anchor="%.3f %.4f %.4f" solref="0.004 1"/>' % (side, far, k, side, far, x, y, -0.33 - bow(y)))
        # it cannot turn before the beam breaks
        ties.append('<connect name="whole_%s%d" body1="half_%s%d" anchor="0 %.4f %.4f" solref="0.004 1"/>' % (side, far, side, far, mid, -0.23 - bow(mid)))
    # planks
    for k in range(8):
        y = PLANK(k)
        out.append('<body name="plank_%d" pos="0 %.4f %.4f" quat="%s"><freejoint/><geom type="box" size="2.5 0.25 0.04" density="%g" contype="1" conaffinity="1"/></body>'
                   % (k, y, -0.04 - bow(y), quat_x(math.atan(slope(y))), WOOD))
        for side, x in SIDES.items():
            far = int(y > MIDDLE[side])
            ties.append('<connect name="nail_%d_%s" body1="plank_%d" body2="half_%s%d" anchor="%.3f 0 -0.04" solref="0.004 1"/>' % (k, side, k, side, far, x))
    # the posts that break off
    for side, (stays, _y, _t) in RAIL.items():
        y = -stays * 2.45
        out.append('<body name="post_%s" pos="%.3f %.3f 0.655"><freejoint/><geom type="capsule" size="0.047" fromto="0 0 -0.40 0 0 0.40" density="%g" contype="0" conaffinity="0"/></body>'
                   % (side, SIDES[side] + math.copysign(0.125, SIDES[side]), y, WOOD))
        ties.append('<weld name="post_%s" body1="post_%s" solref="0.004 1"/>' % (side, side))
    # the ropes of the rail: a short piece that stays on its post, a long one that goes
    for side, (stays, tear, _t) in RAIL.items():
        x = SIDES[side] + math.copysign(0.125, SIDES[side])
        for word, a, b, many in (("stay", stays * SADDLE, tear, 5), ("go", tear, -stays * 2.45, 18)):
            step = (b - a) / many
            for n in range(many):
                name = "rope_%s_%s_%d" % (side, word, n)
                head = '<body name="%s" pos="%.4f %.4f %.4f">' % (name, x if n == 0 else 0.0, a if n == 0 else step, 1.0 if n == 0 else 0.0)
                out.append(head + ("<freejoint/>" if n == 0 else '<joint type="ball" damping="0.03" stiffness="0.05"/>')
                           + '<geom type="capsule" size="0.019" fromto="0 0 0 0 %.4f 0" density="1000" contype="0" conaffinity="1"/>' % step + ('<site name="hold_%s"/>' % side if (word, n) == ("go", 7) else ""))
            out.append("</body>" * many)
            if word == "stay":
                ties.append('<connect name="held_%s" body1="rope_%s_stay_0" anchor="0 0 0" solref="0.004 1"/>' % (side, side))
                ties.append('<connect name="whole_rope_%s" body1="rope_%s_stay_%d" body2="rope_%s_go_0" anchor="0 %.4f 0" solref="0.004 1"/>' % (side, side, many - 1, side, step))
            else:
                ties.append('<connect name="top_%s" body1="rope_%s_go_%d" body2="post_%s" anchor="0 %.4f 0" solref="0.004 1"/>' % (side, side, many - 1, side, step))
        # what hangs on it: nobody sees it, but it draws the rope down behind the deck
        out.append('<body name="load_%s" pos="%.3f %.3f 0.35"><freejoint/><geom type="sphere" size="0.12" mass="45" contype="0" conaffinity="0"/><site name="load_%s" pos="0 0 0.1"/></body>' % (side, x, -0.35 * stays, side))
        tight.append('<spatial name="load_%s" limited="true" range="0 0.75" solreflimit="0.02 1" width="0.01"><site site="load_%s"/><site site="hold_%s"/></spatial>' % (side, side, side))
    # the ribs, a ladder of poles that hangs on hooks
    for k in range(RIBS):
        y = PLANK(k)
        out.append('<body name="rib_%d" pos="0 %.4f %.4f"><freejoint/><geom type="capsule" size="0.022" fromto="-2.2 0 0 2.2 0 0" density="900" contype="2" conaffinity="1"/>'
                   '<site name="rib_%d_l" pos="-2.10 0 0"/><site name="rib_%d_r" pos="2.10 0 0"/></body>' % (k, y, -0.125 - bow(y), k, k))
    for side, x in (("r", ROPE_X), ("l", -ROPE_X)):
        for far, y in ((0, -2.335), (1, 2.335)):         # the hook with the rope's eye on it
            out.append('<body name="hook_%s%d" pos="%.3f %.3f -0.12"><freejoint/><geom type="sphere" size="0.02" mass="0.6" contype="0" conaffinity="0"/><site name="hook_%s%d"/></body>' % (side, far, x, y, side, far))
            ties.append('<connect name="hook_%s%d" body1="hook_%s%d" anchor="0 0 0" solref="0.004 1"/>' % (side, far, side, far))
        spots = [("hook_%s0" % side, -2.335, -0.12)] + [("rib_%d_%s" % (k, side), PLANK(k), -0.125 - bow(PLANK(k))) for k in range(RIBS)] + [("hook_%s1" % side, 2.335, -0.12)]
        for n, (a, b) in enumerate(zip(spots, spots[1:])):
            long = math.hypot(b[1] - a[1], b[2] - a[2]) * 1.004
            tight.append('<spatial name="cord_%s_%d" limited="true" range="0 %.4f" solreflimit="0.006 1" width="0.01"><site site="%s"/><site site="%s"/></spatial>' % (side, n, long, a[0], b[0]))
    # what the game may hang there: the pole of the lantern, and the timber with the name
    out.append('<body name="pole" pos="2.375 0 %.4f"><freejoint/><geom type="box" pos="0 0 1.35" size="0.05 0.05 1.4" density="%g" contype="0" conaffinity="0"/>'
               '<geom type="box" pos="-1.2 0 2.5" size="1.2 0.03 0.03" density="%g" contype="0" conaffinity="0"/></body>' % (-0.08 - bow(0.0), WOOD, WOOD))
    ties.append('<weld name="pole" body1="pole" body2="half_r0" solref="0.004 1"/>')
    out.append('<body name="timber" pos="0 2.1875 %.4f"><freejoint/><geom type="box" size="2.22 0.11 0.06" density="%g" contype="2" conaffinity="1"/></body>' % (-0.21 - bow(2.1875), WOOD))
    for side, x in SIDES.items():
        ties.append('<connect name="timber_%s" body1="timber" body2="half_%s1" anchor="%.3f 0 0" solref="0.004 1"/>' % (side, side, x * 0.945))
    out.append("</worldbody>")
    return "".join(out) + "".join(ties) + "</equality>" + "".join(tight) + "</tendon></mujoco>"


def reckon(seed=4, quiet=False):
    """{body: (n, 7) place and turn (w, x, y, z), one row for each picture of the clip, the first at 0 s}."""
    import mujoco
    chance = np.random.default_rng(seed)
    m = mujoco.MjModel.from_xml_string(world())
    d = mujoco.MjData(m)
    name = lambda kind, k: mujoco.mj_id2name(m, kind, k)
    bodies = {name(mujoco.mjtObj.mjOBJ_BODY, k): k for k in range(1, m.nbody)}
    ties = {name(mujoco.mjtObj.mjOBJ_EQUALITY, k): k for k in range(m.neq)}
    cords = {name(mujoco.mjtObj.mjOBJ_TENDON, k): k for k in range(m.ntendon)}
    dof = {b: m.body_dofadr[k] for b, k in bodies.items()}
    for b in bodies:                                     # the groan ends in motion
        if b.split("_")[0] in ("plank", "rib", "pole", "timber"):
            d.qvel[dof[b] + 2] = -SPEED * bow(d.qpos[m.jnt_qposadr[m.body_jntadr[bodies[b]]] + 1]) / DEEP
    for (side, far), y in JOINT.items():
        at, w = dof["half_%s%d" % (side, far)], SPEED / 2.25 * (1 if far else -1)
        d.qvel[at + 1:at + 4] = (w * (-0.33 - bow(y)), -w * y, w)
    held = {t: NAIL * chance.uniform(0.6, 1.2) * HOLDS.get(t[5:], 1.0) for t in ties if t.startswith("nail")}
    held["timber_r"], held["timber_l"] = 2600.0, 4200.0
    said, log = [], {b: [] for b in bodies}
    let = lambda t, why: (d.eq_active.__setitem__(ties[t], 0), said.append((round(d.time, 3), t, why)))
    angle = lambda side, far: math.degrees(math.asin(np.clip(abs(d.xmat[bodies["half_%s%d" % (side, far)]].reshape(3, 3)[2, 1]), 0, 1))) if d.xmat[bodies["half_%s%d" % (side, far)]].reshape(3, 3)[1, 1] > 0 else 180.0
    steps = int(round(1 / FPS / m.opt.timestep))
    mujoco.mj_forward(m, d)
    for picture in range(int(LONG * FPS) + 1):
        for b, k in bodies.items():
            log[b].append(np.concatenate([d.xpos[k], d.xquat[k]]))
        for _k in range(steps):
            t = d.time
            d.xfrc_applied[:] = 0
            for side in "rl":
                for far in (0, 1):
                    whole, joint = "whole_%s%d" % (side, far), "joint_%s%d_0" % (side, far)
                    if d.eq_active[ties[whole]] and t >= BREAKS[side]:
                        let(whole, "breaks")
                    if d.eq_active[ties[joint]]:
                        w = d.qvel[dof["half_%s%d" % (side, far)] + 3]
                        d.xfrc_applied[bodies["half_%s%d" % (side, far)], 3] = -90.0 * w - 420.0 * math.tanh(w * 20.0)          # torn wood that still holds a little
                        if angle(side, far) > OFF[side, far]:
                            let(joint, "tears off")
                            let(joint[:-1] + "1", "")
            for side, (stays, _y, when) in RAIL.items():
                top = ties["post_" + side]
                far = int(stays < 0)
                if d.eq_active[top] and angle(side, far) > 21.0:                                    # the plank's edge comes up and breaks the post
                    let("post_" + side, "snaps")
                    at = dof["post_" + side]
                    d.qvel[at:at + 6] = (0.35 * math.copysign(1, SIDES[side]), 1.1 * stays, 0.7, 2.6 * -stays, 0.6, 0.4)
                if d.eq_active[ties["whole_rope_" + side]] and t >= when:
                    let("whole_rope_" + side, "tears")
                if t >= when + 0.06:
                    m.tendon_range[cords["load_" + side], 1] = 90.0
                if t < 0.05:
                    d.xfrc_applied[bodies["load_" + side], 2] += 45 * 9.81 * (1 - t / 0.05)
            for (side, far), when in HOOKS.items():
                if d.eq_active[ties["hook_%s%d" % (side, far)]] and t >= when:
                    let("hook_%s%d" % (side, far), "comes out")
            if d.eq_active[ties["pole"]] and angle("r", 0) > 27.0:
                let("pole", "off its foot")
            mujoco.mj_step(m, d)
            assert d.time > t, "it blew up at %.3f s" % t
            if d.nefc:                                   # how hard each nail is pulled
                kind, ids = d.efc_type[:d.ne], d.efc_id[:d.ne]
                force = d.efc_force[:d.ne]
                for n, most in held.items():
                    if d.eq_active[ties[n]]:
                        pulled = float(np.sqrt(np.square(force[(ids == ties[n])]).sum()))
                        if pulled > most and d.time > 0.02:
                            let(n, "%.0f N" % pulled)
    if not quiet:
        for line in said:
            print("  %.3f s  %s %s" % line)
        for b in bodies:
            if not b.startswith("rope"):
                print("  %-10s z %.2f at 1.5 s, %.2f at the end" % (b, log[b][45][2], log[b][-1][2]))
    out = {b: np.array(v, dtype=np.float32) for b, v in log.items()}
    out.update({"when_" + t: np.float32(when) for when, t, _why in said})
    return out


# ------------------------------------------------------------------------------------------------ a look at it, without Blender
def turned(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


VIEWS = {"eye": ((0.0, -5.5, 1.6), (0.0, 0.3, -1.0), 62), "side": ((11.0, -0.5, 0.2), (0.0, 0.0, -1.9), 46), "three": ((6.0, -6.5, 3.0), (0.0, 0.0, -1.6), 52), "edge": ((0.6, -3.6, 1.6), (0.3, 0.4, -1.4), 75)}


def strip(log, out, views=("eye",), every=3, size=(400, 300), last=1.4):
    from PIL import Image, ImageDraw
    boxes = []
    for (side, far), y in JOINT.items():
        marks = np.linspace(y, MIDDLE[side], 4)
        for a, b in zip(marks, marks[1:]):
            za, zb = -0.23 - bow(a), -0.23 - bow(b)
            boxes.append(("half_%s%d" % (side, far), ((a + b) / 2, (za + zb) / 2, math.atan2(zb - za, b - a)), (0.125, math.hypot(b - a, zb - za) / 2, 0.15), (150, 112, 74)))
        end = 2.5 if far else -2.5
        boxes.append((None, (SIDES[side], (y + end) / 2, -0.23), (0.125, abs(end - y) / 2, 0.15), (110, 104, 96)))
        boxes.append((None, (SIDES[side], end + math.copysign(1.5, end), -0.23), (0.125, 1.5, 0.15), (92, 88, 82)))
    for y in (-4.7, -4.07, -3.45, -2.82, 2.82, 3.45):
        boxes.append((None, (0, y, -0.04), (2.5, 0.25, 0.04), (96, 92, 86)))
    for k in range(8):
        boxes.append(("plank_%d" % k, None, (2.5, 0.25, 0.04), (176 - 9 * (k % 3), 168 - 9 * (k % 3), 152 - 8 * (k % 3))))
    for k in range(RIBS):
        boxes.append(("rib_%d" % k, None, (2.2, 0.03, 0.02), (196, 176, 120)))
    for side in SIDES:
        boxes.append(("post_" + side, None, (0.047, 0.047, 0.45), (120, 90, 70)))
        boxes.append((None, (SIDES[side] + math.copysign(0.125, SIDES[side]), RAIL[side][0] * 2.45, 0.40), (0.047, 0.047, 0.70), (120, 90, 70)))
    boxes.append(("pole", (0, 0, 1.05), (0.045, 0.045, 1.05), (90, 80, 70)))
    boxes.append(("timber", None, (2.25, 0.11, 0.06), (120, 100, 90)))
    corner = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], dtype=float)
    sides = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    pictures = list(range(0, int(last * FPS) + 1, every))
    W, H = size
    page = Image.new("RGB", (W * min(5, len(pictures)), H * len(views) * -(-len(pictures) // 5)), (16, 17, 20))
    for v, view in enumerate(views):
        eye, at, wide = VIEWS[view]
        eye, at = np.array(eye), np.array(at)
        f = (at - eye) / np.linalg.norm(at - eye)
        r = np.cross(f, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        scale = H / 2 / math.tan(math.radians(wide / 2))
        for n, p in enumerate(pictures):
            faces = []
            for body, own, half, colour in boxes:
                c = corner * half
                if body and own is not None and len(own) == 3 and body.startswith("half"):
                    a = own[2]
                    c = c @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]) + (0, own[0], own[1])
                elif own is not None:
                    c = c + own
                if body:
                    row = log[body][p]
                    c = c @ turned(row[3:]).T + row[:3]
                q = np.stack([(c - eye) @ r, (c - eye) @ u, (c - eye) @ f], 1)
                # long things in pieces along x, so that sorting by depth works
                if q[:, 2].min() < 0.15:
                    continue
                for s in sides:
                    w = c[list(s)]
                    normal = np.cross(w[1] - w[0], w[2] - w[0])
                    normal /= max(np.linalg.norm(normal), 1e-9)
                    if normal @ (w.mean(0) - eye) > 0:
                        continue
                    far = np.linalg.norm(w.mean(0) - eye)
                    light = (0.35 + 0.65 * abs(normal @ np.array((0.25, -0.45, 0.85)))) * max(0.25, 1.15 - far / 16.0)
                    pts = [(W / 2 + scale * a / d_, H / 2 - scale * b / d_) for a, b, d_ in q[list(s)]]
                    faces.append((q[list(s), 2].mean(), pts, tuple(int(k * light) for k in colour)))
            tile = Image.new("RGB", size, (6, 6, 8))
            pen = ImageDraw.Draw(tile)
            for _d, pts, colour in sorted(faces, key=lambda g: -g[0]):
                pen.polygon(pts, fill=colour, outline=(12, 12, 12))
            for side in SIDES:
                for word, many in (("stay", 5), ("go", 18)):
                    line = [log["rope_%s_%s_%d" % (side, word, k)][p] for k in range(many)]
                    tip = line[-1][:3] + turned(line[-1][3:]) @ np.array((0, (RAIL[side][1] - RAIL[side][0] * SADDLE) / 5 if word == "stay" else (-RAIL[side][0] * 2.45 - RAIL[side][1]) / 18, 0))
                    q = [((c - eye) @ r, (c - eye) @ u, (c - eye) @ f) for c in [l[:3] for l in line] + [tip]]
                    if min(k[2] for k in q) > 0.1:
                        pen.line([(W / 2 + scale * a / d_, H / 2 - scale * b / d_) for a, b, d_ in q], fill=(214, 190, 130), width=2)
            pen.text((8, 6), "%s %.2f s" % (view, p / FPS), fill=(230, 230, 230))
            page.paste(tile, (W * (n % 5), H * (v * -(-len(pictures) // 5) + n // 5)))
    page.save(out)
    print("strip:", out, page.size)


if __name__ == "__main__":
    log = reckon()
    FILE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(FILE, **log)
    print("fall:", FILE, len(log), "rows of numbers,", len(next(iter(log.values()))), "pictures")
    words = sys.argv[1:]
    if "strip" in words:
        rest = words[words.index("strip") + 1:]
        every = next((int(w[6:]) for w in rest if w.startswith("every=")), 3)
        last = next((float(w[5:]) for w in rest if w.startswith("last=")), 1.4)
        strip(log, rest[0], [w for w in rest[1:] if w in VIEWS] or ("eye",), every, last=last)
