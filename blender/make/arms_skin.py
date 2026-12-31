"""arms_skin.py: the skin of the warden's arms, painted for each idea of whose arms they are (make/look_arms.py), as photographs that
tools/dress.py then treats like those of any base model.

What it is made after: the photographs of the hand of Godot XR Tools (by Miodrag Sejic, CC0, https://github.com/GodotVR/godot-xr-tools) lie under
all of it: their folds of the palm, their pores. On top of them comes what work and age do and what those photographs do not have: creases over
each joint, tendons that fan out from the wrist, veins on the back of the hand and on the thumb's side of the forearm, nails with a rim, red
knuckles, a pale inner side, brown from the weather. The places come from the bones of make/arms_base.py, the looks from the pictures of
working hands named in make/look_arms.py. Everything is worked out texel by texel from where the texel lies on the arm: no seams.

The inner side of the LEFT forearm stays calm: no vein, no hair, no spot where the game writes in ink (u 0.03 to 0.22 m up from the wrist,
v within 0.0425 m of 0).

    paint("arms_skin_a", h, look)      writes work/bases/arms_skin_a/: colour, normal, rough, for a square of arms_base.SHEET metres
"""
import json
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_base as base_arm
import arms_form
import base
import bpy
import kit
import numpy as np
from surface import noise

SIDE = 3072                                                         # texels to a side of the sheet
DENSE = SIDE / base_arm.SHEET                                       # texels to a metre
LOW = -304                                                          # the first row of a side's own canvas: v = -0.11 m
WIDE, HIGH = 1550, 2090
INK = (0.03, 0.22, 0.0425)                                          # the field for the ink: from, to, half as wide

unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def step(low, high, x):
    t = np.clip((x - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def frame(bone):
    """The bone's own axes (columns: x bends, y along, z to the palm) and its head, right side, at rest."""
    head, tail, looks = (None if v is None else np.array(v) for v in base_arm.JOINTS[bone])
    y = unit(tail - head)
    z = unit(looks - y * (looks @ y))
    return np.stack([np.cross(y, z), y, z], 1), head


def image(path, side=None):
    made = bpy.data.images.load(str(path))
    made.colorspace_settings.name = "Non-Color"
    wide, tall = made.size
    out = np.empty(wide * tall * 4, dtype=np.float32)
    made.pixels.foreach_get(out)
    bpy.data.images.remove(made)
    return out.reshape(tall, wide, 4)[..., :3].copy()


def keep(path, values):
    tall, wide = values.shape[:2]
    made = bpy.data.images.new("kept", wide, tall, alpha=False, float_buffer=False)
    made.colorspace_settings.name = "Non-Color"
    made.pixels.foreach_set(np.dstack([np.clip(values, 0.0, 1.0), np.ones((tall, wide))]).astype(np.float32).ravel())
    path.parent.mkdir(parents=True, exist_ok=True)
    made.filepath_raw, made.file_format = str(path), "PNG"
    made.save()
    bpy.data.images.remove(made)


def sampled(picture, u, v):
    """A picture (row 0 at the bottom) at u, v from 0 to 1."""
    tall, wide = picture.shape[:2]
    x, y = np.clip(u * wide - 0.5, 0, wide - 1.001), np.clip(v * tall - 0.5, 0, tall - 1.001)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = (x - i)[:, None].astype(np.float32), (y - j)[:, None].astype(np.float32)
    return (picture[j, i] * (1 - a) + picture[j, i + 1] * a) * (1 - b) + (picture[j + 1, i] * (1 - a) + picture[j + 1, i + 1] * a) * b


def spread(values, there, times):
    """Lets values run over the edges of their pieces."""
    values, there = values.copy(), there.copy()
    for _k in range(times):
        for axis, way in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near, has = np.roll(values, way, axis), np.roll(there, way, axis)
            fill = has & ~there
            values[fill] = near[fill]
            there = there | fill
    return values


class Canvas:
    """One arm laid flat: for each texel of its sheet where it lies on the arm. Both arms share it, for the left is the right one's mirror."""

    def __init__(self, h):
        self.h, tri = h, np.array(h["triangles"])
        uv = np.array(h["uv"]) * DENSE - 0.5
        uv[..., 1] -= LOW
        self.which = np.full(WIDE * HIGH, -1, dtype=np.int32)
        parts = np.zeros((WIDE * HIGH, 3), dtype=np.float32)
        for k, (a, b, c) in enumerate(uv):
            (x0, y0), (x1, y1) = np.floor(uv[k].min(0)).astype(int), np.ceil(uv[k].max(0)).astype(int) + 1
            x, y = np.meshgrid(np.arange(max(x0, 0), min(x1, WIDE)), np.arange(max(y0, 0), min(y1, HIGH)))
            area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(area) < 1e-9:
                continue
            p = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / area
            q = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / area
            r = 1.0 - p - q
            inside = (p > -0.02) & (q > -0.02) & (r > -0.02)
            spots = (y * WIDE + x)[inside]
            self.which[spots] = k
            parts[spots] = np.stack([p[inside], q[inside], r[inside]], 1)
        self.spots = np.flatnonzero(self.which >= 0)
        self.k, self.parts = self.which[self.spots], parts[self.spots]
        self.corners = tri[self.k]
        self.there = (self.which >= 0).reshape(HIGH, WIDE)
        points, faces = h["view"], tri
        normals = np.zeros_like(points)
        across = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        for c in range(3):
            np.add.at(normals, faces[:, c], across)
        self.p, self.n = self.of(points), unit(self.of(unit(normals)))
        self.share = self.of(h["shares"])
        self.plate = self.of(np.r_[h["plate"], np.zeros(len(points) - len(h["plate"]))][:, None])[:, 0]
        self.hand = np.array(h["is_hand"])[self.k]
        # where on the forearm: metres up from the wrist, degrees round it (as make/arms_form.py counts them)
        fars, turn = np.full(len(points), -0.05), np.zeros((len(points), 2))
        for row, far, ways in zip(h["rows"], h["fars"], h["ways"]):
            fars[row], turn[row] = far, np.stack([np.cos(np.radians(ways)), np.sin(np.radians(ways))], 1)
        fars[h["lid"]] = h["fars"][-1]
        self.far = self.of(fars[:, None])[:, 0]
        self.way = np.degrees(np.arctan2(*self.of(turn).T[::-1]))
        self.u, self.v = (self.spots % WIDE + 0.5) / DENSE, (self.spots // WIDE + 0.5 + LOW) / DENSE
        place = self.flat(self.p)
        self.long = [np.clip(np.linalg.norm(self.climb(place, axis), axis=-1), 0.5, 2.0)[..., None] for axis in (1, 0)]     # metres on the skin to a metre on the sheet

    def of(self, values):
        """A value of the points, for each texel."""
        return (np.asarray(values)[self.corners] * self.parts[..., None]).sum(1).astype(np.float32)

    def flat(self, values):
        """Texel values as a picture; beyond the edges what lies next to them."""
        values = np.asarray(values, dtype=np.float32).reshape(len(self.spots), -1)
        out = np.zeros((HIGH * WIDE, values.shape[1]), dtype=np.float32)
        out[self.spots] = values
        return spread(out.reshape(HIGH, WIDE, -1), self.there, 3)

    def climb(self, picture, axis):
        """How a picture climbs along u (axis 1) or v (axis 0), to a metre of the sheet, from neighbours of the same piece only."""
        ahead, behind = np.roll(self.there, -1, axis), np.roll(self.there, 1, axis)
        one, two = np.where(ahead[..., None], np.roll(picture, -1, axis), picture), np.where(behind[..., None], np.roll(picture, 1, axis), picture)
        return (one - two) * DENSE / np.maximum(ahead.astype(np.float32) + behind, 1.0)[..., None]

    def slopes(self, height):
        picture = self.flat(height)
        return [(self.climb(picture, axis) / long).reshape(-1)[self.spots] for axis, long in zip((1, 0), self.long)]

    def local(self, bone):
        turned, head = frame(bone)
        return ((self.p - head) @ turned).astype(np.float32), (self.n @ turned).astype(np.float32)


def way_of(points, steps=14):
    """A soft line through the points (Catmull and Rom), as short pieces."""
    p = np.array(points, dtype=float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0.0, 1.0, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def far_from(x, y, line):
    """How far each point lies from a line of short pieces, and how far along it (0 to 1)."""
    best, along = np.full(len(x), 1e9, dtype=np.float32), np.zeros(len(x), dtype=np.float32)
    for k, (a, b) in enumerate(zip(line, line[1:])):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-12), 0.0, 1.0)
        off = np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
        near = off < best
        best[near], along[near] = off[near], ((k + t) / (len(line) - 1))[near]
    return best, along


# veins: (across toward the thumb, along toward the fingers) from the wrist, in millimetres, on the back of the hand; how thick
BACK = [([(24, 78), (17, 58), (20, 40), (28, 20), (31, 0), (30, -18)], 1.0), ([(17, 58), (4, 50), (-10, 54), (-17, 66)], 0.75), ([(-20, 76), (-15, 56), (-14, 38), (-7, 18), (-11, -4), (-9, -20)], 0.9),
        ([(-14, 38), (2, 30), (20, 40)], 0.6), ([(6, 78), (4, 64), (4, 50)], 0.7)]
# and on the forearm: (degrees round it from its back toward the thumb, metres up from the wrist)
FORE = [([(62, -0.01), (52, 0.03), (64, 0.07), (80, 0.12), (92, 0.18), (100, 0.25)], 1.0), ([(8, 0.0), (-6, 0.05), (10, 0.10), (-4, 0.16), (-22, 0.23)], 0.8), ([(64, 0.07), (38, 0.10), (10, 0.10)], 0.6),
        ([(168, 0.005), (158, 0.05), (171, 0.10), (160, 0.15), (172, 0.20), (166, 0.255)], 0.9), ([(171, 0.10), (196, 0.135), (204, 0.18), (190, 0.23)], 0.75), ([(200, 0.02), (206, 0.07), (196, 0.135)], 0.6)]


def sculpted(c, look, side):
    """What rises and sinks: (height in metres, how deep in a crease, how much of a vein, all for each texel)."""
    high, crease, vein = (np.zeros(len(c.p), dtype=np.float32) for _k in range(3))
    seed = {".L": 0, ".R": 40}[side] + look.get("seed", 0)
    x, y, z = (c.p * 1000.0).T
    wander = noise(x * 0.30, y * 0.30, z * 0.30, seed + 1) - 0.5
    names = base_arm.BONES

    def groove(off, wide, deep, where):
        nonlocal high, crease
        cut = np.exp(-(off / wide) ** 2) * where
        high -= deep / 1000.0 * cut
        crease = np.maximum(crease, cut * min(1.0, deep / 0.45))
    old = look.get("wrinkles", 1.0)
    for digit in base_arm.DIGITS:
        mine = c.share[:, [names.index(digit + k) for k in "123"]].sum(1)
        joints = [("2", "1", (-5.0, -2.6, -0.4, 1.8, 4.0), 5.6, 0.34), ("3", "2", (-2.2, -0.3, 1.5), 4.6, 0.26)]
        if digit == "thumb":
            joints = [("3", "2", (-4.4, -2.2, 0.0, 2.1, 4.0), 7.0, 0.34), ("2", "1", (-3.5, 0.0, 3.5), 7.0, 0.16)]
        for at, before, lines, wide, deep in joints:
            one, head = frame(digit + at)
            two, _head = frame(digit + before)
            turned = np.linalg.qr(one + two)[0]
            turned = turned * np.sign((turned * one).sum(0))
            q, n = (c.p - head) @ turned * 1000.0, c.n @ turned
            near = np.flatnonzero((np.abs(q[:, 1]) < 13.0) & (mine > 0.4))
            qx, qy = q[near, 0], q[near, 1] + 1.7 * wander[near]
            back, front = step(0.05, 0.65, -n[near, 2]), step(0.05, 0.60, n[near, 2])
            some = step(0.5, 0.9, mine[near])
            full = np.zeros(len(c.p), dtype=np.float32)
            for k, line in enumerate(lines):                       # they bow round the knuckle
                off = qy - line * (1.0 + 0.40 * (qx / wide) ** 2) - 0.35 * math.sin(5.1 * k + seed)
                full[near] = np.exp(-(off / 0.42) ** 2) * back * some * step(wide * 1.25, wide * 0.45, np.abs(qx)) * (1.0 - 0.10 * abs(line))
                high -= old * deep / 1000.0 * full
                crease = np.maximum(crease, 0.62 * old * full)
            folds = {"2": ((-1.5, 0.62), (1.3, 0.55)), "3": ((0.0, 0.60),)}[at] if digit != "thumb" else {"3": ((-0.8, 0.62), (1.6, 0.4)), "2": ((0.0, 0.5),)}[at]
            for line, deep_ in folds:                              # and one or two deep ones on the palm's side
                full[:] = 0.0
                full[near] = np.exp(-((qy - line) / 0.55) ** 2) * front * some
                high -= deep_ / 1000.0 * full
                crease = np.maximum(crease, 0.85 * full)
        if digit != "thumb":                                         # where the finger leaves the palm
            q, n = c.local(digit + "1")
            long = np.linalg.norm(np.subtract(*base_arm.JOINTS[digit + "1"][:2])) * 1000.0
            for share, deep_ in ((0.52, 0.6), (0.62, 0.35)):
                groove(q[:, 1] * 1000.0 - long * share + 1.2 * wander, 0.6, deep_, step(0.1, 0.6, n[:, 2]) * step(0.2, 0.6, mine))
    q, n = c.local("hand")
    mm, back = q * 1000.0, step(0.25, 0.75, -n[:, 2])
    fingers = c.share[:, [names.index(d + k) for d in base_arm.DIGITS for k in "123"]].sum(1)
    for digit, foot in zip(base_arm.FINGERS, (9.0, 3.5, -2.0, -7.0)):      # the tendons fan out from the wrist to the knuckles
        turned, head = frame("hand")
        goal = (np.array(base_arm.JOINTS[digit + "1"][0]) - head) @ turned * 1000.0
        t = np.clip(mm[:, 1] / goal[1], -0.4, 1.0)
        line = foot + (goal[0] - foot) * np.maximum(t, 0.0) ** 0.92
        high += look.get("tendons", 1.0) * 0.00085 * np.exp(-((mm[:, 0] - line) / 2.5) ** 2) * back * step(0.12, 0.45, t) * step(1.05, 0.86, mm[:, 1] / goal[1]) * step(0.75, 0.4, fingers)
    calm = np.ones(len(c.p), dtype=np.float32)
    if side == ".L":
        out = np.maximum(np.maximum(INK[0] - 0.012 - c.u, c.u - INK[1] - 0.012), np.abs(c.v) - INK[2] - 0.006)
        calm = np.where(c.hand, 1.0, step(0.0, 0.014, out)).astype(np.float32)
    much = look.get("veins", 1.0)
    sway = 1.0 if side == ".R" else -1.0                             # not the same on both hands
    for line, thick in BACK:
        line = way_of([(a + sway * 2.2 * math.sin(0.09 * b + k), b * (1.0 + 0.05 * sway)) for k, (a, b) in enumerate(line)])
        near = np.flatnonzero((back > 0.0) & (mm[:, 1] < 84.0) & (mm[:, 1] > -30.0))
        off, along = far_from(mm[near, 0] + 1.4 * wander[near], mm[near, 1], line)
        got = thick * np.exp(-(off / (1.25 + 0.5 * thick)) ** 2) * back[near] * np.minimum(step(0.0, 0.12, along), step(1.0, 0.85, along)) * step(0.7, 0.35, fingers[near])
        vein[near] = np.maximum(vein[near], got)
    turned, elbow = frame("forearm")
    wrist = np.array(base_arm.JOINTS["hand"][0])
    axis = unit(elbow - wrist)
    up = (c.p - wrist) @ axis
    off = (c.p - wrist) - up[:, None] * axis
    palm = frame("hand")[0][:, 2]
    palm = unit(palm - axis * (palm @ axis))
    thumb = np.cross(palm, axis)
    thumb = thumb * np.sign(thumb @ frame("hand")[0][:, 0])
    round_ = np.degrees(np.arctan2(off @ thumb, -(off @ palm)))      # 0 on the back, 90 on the thumb's side, 180 on the inner side
    radius = np.linalg.norm(off, axis=1)
    for line, thick in FORE:
        line = way_of([(a + sway * 5.0, b) for a, b in line])
        near = np.flatnonzero((up > -0.03) & (up < 0.27) & ~c.hand)
        metre = np.radians(1.0) * 0.036                              # a degree, as millimetres on an arm of 3.6 cm
        ring_ = round_[near] if line[:, 0].max() < 150.0 else round_[near] % 360.0      # those of the inner side run over its middle
        got, along = far_from(ring_ * metre * 1000.0 + 2.0 * wander[near], up[near] * 1000.0, line * np.array([metre * 1000.0, 1000.0]))
        got = thick * np.exp(-(got / (2.1 + 0.9 * thick)) ** 2) * np.minimum(step(0.0, 0.08, along), step(1.0, 0.8, along)) * step(0.02, 0.028, radius[near])
        vein[near] = np.maximum(vein[near], got)
    vein *= (0.40 + 0.60 * calm) * much
    high += 0.00095 * vein
    inner = step(0.35, 0.8, n[:, 2]) * (mm[:, 1] < 16.0)
    for line, deep_, wide in ((-3.0, 0.32, 0.8), (-10.5, 0.20, 0.7), (3.4, 0.14, 0.7)):      # the bracelets of the wrist
        groove(mm[:, 1] - line - 0.0035 * mm[:, 0] ** 2 + 2.6 * wander, wide, deep_, inner * step(27.0, 14.0, np.abs(mm[:, 0])) * step(0.25, 0.6, noise(x * 0.12 + line, y * 0.12, z * 0.12, seed + 12)))
    for x_, much_ in ((4.0, 0.9), (-4.5, 0.6)):                    # two tendons under the wrist's inner side, gone before the ink begins
        high += look.get("tendons", 1.0) * much_ * 0.0008 * np.exp(-((mm[:, 0] - x_) / 2.4) ** 2) * step(0.4, 0.8, n[:, 2]) * step(-34.0, -20.0, mm[:, 1]) * step(2.0, -8.0, mm[:, 1])
    q, n = c.local("forearm")
    for line, deep_ in ((-4.0, 0.7), (6.0, 0.45)):                 # the bend of the elbow, and the loose skin over its point
        groove(q[:, 1] * 1000.0 - line + 3.0 * wander + 0.004 * (q[:, 0] * 1000.0) ** 2, 0.8, deep_, step(0.35, 0.8, n[:, 2]) * step(40.0, 24.0, np.abs(q[:, 0] * 1000.0)) * ~c.hand)
    for line in (-14.0, -8.0, -2.5, 3.0, 9.0):
        groove(q[:, 1] * 1000.0 - line + 3.0 * wander - 0.010 * (q[:, 0] * 1000.0) ** 2, 0.9, 0.35 * old, step(0.45, 0.85, -n[:, 2]) * step(26.0, 12.0, np.abs(q[:, 0] * 1000.0)) * ~c.hand)
    grain = noise(x * 0.95, y * 0.95, z * 0.95, seed + 2) + 0.55 * noise(x * 2.1, y * 2.1, z * 2.1, seed + 3) - 0.78                    # pores
    high += look.get("pores", 1.0) * 0.000085 * grain * (0.45 + 0.55 * calm)
    slack = noise(x * 0.16, y * 0.16, z * 0.16, seed + 4) - 0.5
    high += 0.00035 * old * slack * (0.4 + 0.6 * calm)
    return high, np.clip(crease, 0.0, 1.0), vein, calm, back, round_, up, fingers


def hairs(c, round_, up, look, side, calm):
    """Short dark hairs on the outer side of a man's forearm: drawn as thin strokes."""
    out = np.zeros((HIGH, WIDE), dtype=np.float32)
    many = int(look.get("hair", 0))
    if not many:
        return out.reshape(-1)[c.spots]
    chance = np.random.default_rng(5 if side == ".L" else 6)
    where = np.flatnonzero(~c.hand & (np.abs(round_ - 20.0) < 95.0) & (up > 0.02) & (calm > 0.9))
    y, x = np.mgrid[-40:41, -40:41]
    for spot in c.spots[chance.choice(where, many)]:
        px, py = spot % WIDE, spot // WIDE
        if not (41 < px < WIDE - 41 and 41 < py < HIGH - 41):
            continue
        turn, long, bow = math.radians(chance.normal(168.0, 24.0)), chance.uniform(16.0, 38.0), chance.uniform(-0.016, 0.016)
        a, b = x * math.cos(turn) + y * math.sin(turn), -x * math.sin(turn) + y * math.cos(turn)
        t = np.clip(a / long, 0.0, 1.0)
        stroke = np.clip(0.50 * (1.0 - 0.6 * t) + 0.35 - np.abs(b - bow * a * a), 0.0, 1.0) * ((a > 0.0) & (a < long))
        spot_ = np.s_[py - 40:py + 41, px - 40:px + 41]
        out[spot_] = np.maximum(out[spot_], stroke * chance.uniform(0.35, 0.8))
    return out.reshape(-1)[c.spots]


# ------------------------------------------------------------------------------------------------ ink
# Pen strokes on skin, drawn live by the same shader as those on the wood (tools/ink.py): that one draws a line wherever the red number of <name>_lines.exr is whole, so
# thick in screen points as the light and the blue number say. For skin the red number is how far a texel lies from the nearest stroke (0 in its middle, over FULL
# millimetres), and the blue one tapers it: a stroke swells and dies away, stays sharp however near the eye is, and grows bolder as the light fades, as on all else.
# make/look_arms.py lays the field into the finished arms after tools/dress.py (inked()).
# The strokes stand where an engraver puts them (Rubens' sheet of forearms, see make/arms_form.py): one long one in the furrow between two muscles; from it a few short
# bent ones up over the belly beside it, in groups with bare skin between; one along a stretched cord, down the sides of a finger, round a nail, in a fold. Few, and never
# two ways across each other.
FULL = 4.0                                                          # millimetres to a whole number
DARKER = 2.6                                                        # the shader thins every stroke where little light falls, and furrows lie in the dark: those of the forearm start stronger
BAND = 1.35                                                         # so far from its middle a stroke's strength lasts


class Strokes:
    """For each texel the nearest stroke: how far (millimetres, with a sign) and how strong."""

    def __init__(self, count):
        self.d, self.s = np.full(count, 9.0, dtype=np.float32), np.zeros(count, dtype=np.float32)

    def add(self, on, d, s):
        """`on`: which texels; `d`: how far from the stroke's middle; `s`: 0 to 1."""
        s = np.where(np.abs(d) < BAND + 0.5, s, 0.0)
        better = (s > 0.04) & ((np.abs(d) < np.abs(self.d[on])) | (self.s[on] <= 0.04))
        at = np.arange(len(self.d))[on][better]
        self.d[at], self.s[at] = np.broadcast_to(d, s.shape)[better], s[better]

    def field(self):
        return np.stack([np.clip(self.d / FULL, -0.34, 0.34), self.s * step(BAND, BAND - 0.5, np.abs(self.d))], 1)


def swell(x, seed, long):
    """Where a long stroke is strong and where it stops: 0 to 1, over `long` millimetres."""
    return step(0.22, 0.62, noise(x / long, np.zeros_like(x), np.full_like(x, seed * 3.7), seed))


def furrows(c, look, side, calm, pen):
    """The strokes of the forearm's muscles; gives back how deep in a furrow each texel lies."""
    on = np.flatnonzero(~c.hand & (c.far > -0.012) & (c.far < 0.33))
    up, way = c.far[on].astype(np.float32), c.way[on].astype(np.float32)
    m = arms_form.each(up, way)
    order = np.argsort(m, axis=-1)
    one, two = order[:, -1], order[:, -2]
    high, low_ = np.take_along_axis(m, one[:, None], 1)[:, 0], np.take_along_axis(m, two[:, None], 1)[:, 0]
    # how fast the gap between the two opens, over a millimetre of skin across the arm: what turns it into a distance
    d = 0.6
    turn = math.degrees(d / (arms_form.RADIUS * 1000.0))
    a, b = arms_form.each(up, way + turn), arms_form.each(up, way - turn)
    pick = lambda t, k: np.take_along_axis(t, k[:, None], 1)[:, 0]
    grow = (pick(a, one) - pick(a, two) - pick(b, one) + pick(b, two)) / (2.0 * d)
    off = (high - low_) / np.maximum(np.abs(grow), 0.12)              # millimetres from the furrow's middle
    side_ = np.where(one > two, 1.0, -1.0)                            # on which of the two
    deep = step(0.10, 0.80, low_) * step(0.05, 0.20, np.abs(grow))    # only where both stand up from the arm: a real furrow
    pair = np.minimum(one, two) * 16 + np.maximum(one, two)
    valley = np.zeros(len(c.p), dtype=np.float32)
    seed = {".L": 3, ".R": 9}[side] + look.get("seed", 0)
    mm = up * 1000.0
    for k, one_pair in enumerate(np.unique(pair)):
        mine = np.flatnonzero((pair == one_pair) & (deep > 0.02))
        if len(mine) < 400:
            continue
        x, far, there = mm[mine], off[mine], calm[on[mine]]
        pen.add(on[mine], side_[mine] * far, DARKER * swell(x, seed + k, 46.0) * deep[mine] * (0.50 + 0.50 * there))      # where the game writes only these, thin: they run along the arm, the writing's strokes across it
        # the short ones start beside the furrow, lie across the belly on the little finger's side of it, lean toward the hand and grow thin
        inside = mine[np.abs(off[mine]) < 0.5]
        if len(inside) < 60:
            continue
        cell = np.round(mm[inside] / 1.5).astype(int)
        rows_ = np.unique(cell)
        turned = np.unwrap(np.radians([np.degrees(np.arctan2(np.sin(np.radians(way[inside][cell == r])).mean(), np.cos(np.radians(way[inside][cell == r])).mean())) for r in rows_]))
        sure = np.array([deep[inside][cell == r].max() for r in rows_])
        near = np.flatnonzero((mm > rows_[0] * 1.5) & (mm < rows_[-1] * 1.5))
        far = -arms_form.wrap(way[near] - np.degrees(np.interp(mm[near], rows_ * 1.5, turned))) * math.radians(1.0) * arms_form.RADIUS * 1000.0
        some = (far > 0.0) & (far < 18.0)
        near, far = near[some], far[some]
        gap, lean = 6.0, 0.45
        t = (mm[near] + lean * far + 0.022 * far * far) / gap
        cell = np.floor(t)
        dice = lambda n: (np.sin(cell * 12.9898 + n * 78.233 + (seed + k) * 37.7) * 43758.5453) % 1.0
        reach = (8.0 + 9.0 * dice(1)) * step(0.30, 0.55, noise(cell / 6.5, cell * 0.0, cell * 0.0 + (seed + k) * 1.9, seed)) * np.interp(mm[near], rows_ * 1.5, sure)
        thin = np.clip(1.0 - far / np.maximum(reach, 0.1), 0.0, 1.0) * step(0.8, 3.0, far) * calm[on[near]]
        pen.add(on[near], (t - cell - 0.5 - 0.22 * (dice(2) - 0.5)) * gap / 1.10, 0.85 * DARKER * thin)
    valley[on] = np.exp(-(off / 2.6) ** 2) * deep
    return valley


def strokes(c, look, side, back, pen):
    """The ink of the hand: beside the cords, over the knuckles, down the sides of the fingers, in the folds, round the nails."""
    seed = {".L": 0, ".R": 40}[side] + look.get("seed", 0)
    names, all_ = base_arm.BONES, np.arange(len(c.p))
    q, n = c.local("hand")
    mm = q * 1000.0
    turned, head = frame("hand")
    knuckle = [(np.array(base_arm.JOINTS[d + "1"][0]) - head) @ turned * 1000.0 for d in base_arm.FINGERS]
    for k, (goal, foot) in enumerate(zip(knuckle, (9.0, 3.5, -2.0, -7.0))):      # as sculpted() lays the cords; the stroke lies on the side away from the thumb
        t = np.clip(mm[:, 1] / goal[1], -0.4, 1.0)
        line = foot + (goal[0] - foot) * np.maximum(t, 0.0) ** 0.92
        first, last = (0.36, 0.44, 0.40, 0.50)[k], (0.90, 0.97, 0.93, 0.88)[k]
        pen.add(all_, mm[:, 0] - line + 3.0, step(first, first + 0.30, t) * step(last + 0.03, last - 0.16, t) * back)
        if k < 3:                                                    # between two knuckles, from the web up the hand
            after = knuckle[k + 1]
            middle, top = 0.5 * (goal[0] + after[0]), 0.5 * (goal[1] + after[1]) + 9.0
            s = (top - mm[:, 1]) / (24.0, 30.0, 22.0)[k]
            pen.add(all_, mm[:, 0] - middle + 0.10 * (top - mm[:, 1]), np.clip(1.15 * (1.0 - s), 0.0, 1.0) * step(0.0, 0.12, s) * back)
    for d_, digit in enumerate(base_arm.DIGITS):
        for j, k in enumerate("123"):
            if digit == "thumb" and k == "1":
                continue
            bone = digit + k
            mine = c.share[:, names.index(bone)]
            on = np.flatnonzero(mine > 0.35)
            q, n = c.local(bone)
            q, n, some = q[on] * 1000.0, n[on], step(0.35, 0.60, mine[on])
            long = np.linalg.norm(np.subtract(*base_arm.JOINTS[bone][:2])) * 1000.0
            s = q[:, 1] / long
            begin, stop = (0.30, 1.04) if k == "1" else (0.02, 0.96)
            much = step(begin, begin + 0.40, s) * step(stop, stop - 0.50, s) * some
            for way in (1.0, -1.0):                                  # along the finger, a little to its back's side, one to each side: closed fingers lie side by side, and this parts them
                tilt = np.degrees(np.arctan2(-n[:, 2], way * n[:, 0]))          # 0 at the side, 90 on the back
                far = (tilt - 14.0 - 6.0 * np.sin(2.4 * s + d_)) * math.radians(1.0) * 8.0
                pen.add(on, far, (1.0 if way > 0 else 0.85) * much)
            # the folds over the joint this bone begins with, as sculpted() cuts them: two bowed ones on the back, one in front
            if k == "1":
                continue
            one, at = frame(bone)
            two, _at = frame(digit + str(int(k) - 1))
            turned = np.linalg.qr(one + two)[0]
            turned = turned * np.sign((turned * one).sum(0))
            near = np.flatnonzero(c.share[:, [names.index(digit + i) for i in "123"]].sum(1) > 0.6)
            q, n = (c.p[near] - at) @ turned * 1000.0, c.n[near] @ turned
            wide = 7.0 if digit == "thumb" else (5.6 if k == "2" else 4.6)
            for line, strong in (((-2.6, 0.95), (1.8, 0.80)) if k == "2" or digit == "thumb" else ((-0.3, 0.75),)):
                far = q[:, 1] - line * (1.0 + 0.40 * (q[:, 0] / wide) ** 2)
                pen.add(near, far, strong * step(0.25, 0.65, -n[:, 2]) * step(wide * 1.20, wide * 0.05, np.abs(q[:, 0] - 0.9 * math.sin(d_ + line))))
            pen.add(near, q[:, 1] - (1.3 if k == "2" else 0.0), 0.8 * step(0.25, 0.65, n[:, 2]) * step(wide * 1.15, wide * 0.3, np.abs(q[:, 0] + 1.0)))
    q, n = c.local("hand")
    pen.add(all_, mm[:, 1] + 3.0 - 0.0035 * mm[:, 0] ** 2, 0.8 * step(0.35, 0.8, n[:, 2]) * step(26.0, 2.0, np.abs(mm[:, 0] - 3.0)))      # the wrist's bracelet
    pen.add(np.flatnonzero((c.plate > 0.03) & (c.plate < 0.97)), (c.plate[(c.plate > 0.03) & (c.plate < 0.97)] - 0.38) * 2.6, np.full(((c.plate > 0.03) & (c.plate < 0.97)).sum(), 0.75))
    q, n = c.local("forearm")
    q = q * 1000.0
    for line, much in ((-8.0, 0.7), (3.0, 0.9)):                     # loose skin over the elbow's point
        pen.add(all_, q[:, 1] - line - 0.010 * q[:, 0] ** 2, much * step(0.45, 0.85, -n[:, 2]) * step(24.0, 8.0, np.abs(q[:, 0])) * ~c.hand)


MORE = 0.9


def swells(c):
    """The muscles once more, for the slopes: 40 corners round an arm round them off. Metres, soft toward the hand and under the sleeve."""
    out = np.zeros(len(c.p), dtype=np.float32)
    on = np.flatnonzero(~c.hand)
    out[on] = arms_form.relief(c.far[on], c.way[on]) * step(-0.004, 0.030, c.far[on]) * step(0.30, 0.25, c.far[on])
    return out


# what work leaves: (up the arm in metres, degrees round it, how long and how wide in millimetres, turn in degrees, kind) on each arm
MARKS = {".L": [(0.118, 128, 26, 1.1, 62, "scar"), (0.205, 98, 17, 0.9, 20, "scar"), (0.070, 150, 42, 7.5, 74, "burn"), (0.090, 152, 38, 5.5, 70, "burn"), (0.165, 170, 13, 1.0, 100, "scar")],
         ".R": [(0.142, 110, 34, 1.2, 28, "scar"), (0.088, 95, 44, 8.0, 104, "burn"), (0.112, 98, 36, 5.5, 108, "burn"), (0.175, -20, 40, 7.0, 70, "burn"), (0.190, 150, 15, 1.0, 75, "scar"), (0.075, 170, 11, 0.9, 40, "scar"), (0.100, 20, 20, 1.0, 130, "scar")]}
HAND_MARKS = [(12.0, 52.0, 17.0, 0.9, 25.0), (-14.0, 34.0, 12.0, 0.8, 100.0), (2.0, 66.0, 8.0, 0.8, 70.0)]        # on the back of the hand: across, along, long, wide, turn


def marks(c, side, calm, back):
    """(scars, their edge, burns by rope with the lay of its strands)."""
    scar, edge, burn = (np.zeros(len(c.p), dtype=np.float32) for _k in range(3))
    metre = arms_form.RADIUS * math.radians(1.0) * 1000.0

    def one(x, y, long, wide, turn, kind, where):
        nonlocal scar, edge, burn
        a, b = x * math.cos(math.radians(turn)) + y * math.sin(math.radians(turn)), -x * math.sin(math.radians(turn)) + y * math.cos(math.radians(turn))
        b = b - 0.006 * a * a * (1.0 if kind == "scar" else 0.35)
        t = np.clip(np.abs(a) / (0.5 * long), 0.0, 1.0)
        half = 0.5 * wide * (1.0 - t ** 2.5)
        inside = step(0.35, -0.35, np.abs(b) - half) * (t < 1.0) * where
        if kind == "scar":
            scar = np.maximum(scar, inside)
            edge = np.maximum(edge, step(0.25, -0.25, np.abs(b - half - 0.45) - 0.32 * (1.0 - t)) * (t < 0.96) * where)
        else:
            strands = 0.5 + 0.5 * np.sin((a * 0.9 + b * 0.75) * 2.0 * math.pi / 5.2)
            burn = np.maximum(burn, inside * (0.45 + 0.55 * strands) * step(1.0, 0.55, t))
    for up, way, long, wide, turn, kind in MARKS[side]:
        one((arms_form.wrap(c.way - way)) * metre, (c.far - up) * 1000.0, long, wide, turn, kind, ~c.hand * calm)
    q, _n = c.local("hand")
    for x, y, long, wide, turn in HAND_MARKS[: 2 if side == ".L" else 3]:
        one(q[:, 0] * 1000.0 - (x if side == ".R" else x - 6.0), q[:, 1] * 1000.0 - y, long, wide, turn + (0.0 if side == ".R" else 50.0), "scar", back)
    return scar, edge, burn


def side_of(c, look, side):
    """Colour, climb along u and v, roughness of one arm, for its texels."""
    seed = {".L": 0, ".R": 40}[side] + look.get("seed", 0)
    high, crease, vein, calm, back, round_, up, fingers = sculpted(c, look, side)
    x, y, z = (c.p * 1000.0).T
    pen = Strokes(len(c.p))
    valley = furrows(c, look, side, calm, pen)
    strokes(c, look, side, back, pen)
    scar, edge, burn = marks(c, side, calm, back)
    high = high + MORE * swells(c) - 0.00085 * valley * (0.6 + 0.4 * calm) + 0.00025 * scar - 0.00018 * burn
    q, n = c.local("hand")
    mm = q * 1000.0
    there = base.HERE / "xr_hand" / "textures"
    size = c.h["metres"]
    uv = (c.u / size, (c.v - base_arm.HAND_UV) / size)
    seen, bent = kit.linear(sampled(PHOTO.setdefault("colour", image(there / "colour.png")), *uv)), sampled(PHOTO.setdefault("normal", image(there / "normal.png")), *uv) * 2.0 - 1.0
    own = np.where(c.hand, step(-14.0, 10.0, mm[:, 1]), 0.0).astype(np.float32)      # the photographs end at the wrist, softly
    palm = step(0.10, 0.70, n[:, 2]) * step(-2.0, 14.0, mm[:, 1]) * c.hand
    deep = np.maximum(bent[:, 2], 0.3)
    keep_ = look.get("photo", 0.75) * own * (0.42 + 0.46 * palm)      # not in full: at night the lantern stands low beside the hand, and full folds looked like fur
    climb = [a - k * keep_ for a, k in zip(c.slopes(high), (bent[:, 0] / deep, bent[:, 1] / deep))]
    # ---- colour
    tone = np.array(look["tone"], dtype=np.float32)
    outer, near = step(120.0, 70.0, np.abs(round_ - 15.0)), step(-10.0, 26.0, mm[:, 1]) * c.hand      # what sees the sun
    outer = outer * (1.0 - near) + back * near
    colour = tone * (1.0 + (np.array(look["inner"], dtype=np.float32) - 1.0) * (1.0 - outer)[:, None])
    colour = colour * (1.0 + (np.array(look["sun"], dtype=np.float32) - 1.0) * outer[:, None])
    broad, fine = noise(x * 0.045, y * 0.045, z * 0.045, seed + 5) - 0.5, noise(x * 0.16, y * 0.16, z * 0.16, seed + 6) - 0.5
    colour = colour * (1.0 + (0.34 * broad + 0.24 * fine)[:, None] * (0.35 + 0.65 * calm)[:, None])
    blotch = (noise(x * 0.075, y * 0.075, z * 0.075, seed + 15) - 0.5)[:, None] * (0.3 + 0.7 * calm)[:, None]      # some of it redder, some yellower: skin is never of one brown
    colour = colour * (1.0 + blotch * np.array([0.10, -0.26, -0.40], dtype=np.float32))
    colour = colour * np.array([0.72, 0.62, 0.56], dtype=np.float32) ** (1.25 * valley * (0.55 + 0.45 * calm))[:, None]       # the furrow itself lies in shade
    light = seen.mean(-1, keepdims=True)
    light = light / float(np.median(light[own > 0.9]))
    tint = seen / np.maximum(seen.mean(-1, keepdims=True), 1e-4)
    tint = 1.0 + 0.28 * (tint / np.median(tint[own > 0.9], axis=0) - 1.0)
    colour = colour * (1.0 + (np.clip(light ** look.get("contrast", 1.5) * tint, 0.4, 1.6) - 1.0) * own[:, None])
    red = np.zeros(len(c.p), dtype=np.float32)                        # where the blood shows: over the joints, in the tips, in the heel of the palm
    for digit in base_arm.DIGITS:
        for k, wide, much in (("1", 9.0, 0.55), ("2", 7.5, 1.0), ("3", 6.0, 0.7)):
            if digit == "thumb" and k == "1":
                continue
            r = np.linalg.norm(c.p - np.array(base_arm.JOINTS[digit + k][0]), axis=1) * 1000.0
            red = np.maximum(red, much * np.exp(-(np.maximum(r - 5.0, 0.0) / wide) ** 2) * step(-0.3, 0.5, -(c.n @ frame(digit + k)[0][:, 2])))
        tip = np.linalg.norm(c.p - np.array(base_arm.JOINTS[digit + "3"][1]), axis=1) * 1000.0
        red = np.maximum(red, 0.8 * np.exp(-(tip / 11.0) ** 2))
    red = np.maximum(red, palm * np.maximum(0.55 * step(-6.0, -24.0, mm[:, 0]), 0.45 * step(14.0, 30.0, mm[:, 0])))
    red = red * look.get("red", 1.0) * (0.75 + 0.5 * noise(x * 0.22, y * 0.22, z * 0.22, seed + 7))
    colour = colour * np.array([1.05, 0.74, 0.66], dtype=np.float32) ** red[:, None]
    colour = colour * np.array([0.90, 0.95, 0.98], dtype=np.float32) ** vein[:, None]
    if look.get("spots"):
        cells = noise(x * 0.42, y * 0.42, z * 0.42, seed + 8) * 0.6 + noise(x * 0.9, y * 0.9, z * 0.9, seed + 9) * 0.4
        colour = colour * np.array([0.80, 0.68, 0.58], dtype=np.float32) ** (look["spots"] * step(0.66, 0.76, cells) * outer * calm)[:, None]
        # old brown spots of sun and years: few, round, from 2 to 5 mm
        old_ = noise(x * 0.36, y * 0.36, z * 0.36, seed + 17)
        colour = colour * np.array([0.70, 0.56, 0.46], dtype=np.float32) ** (look["spots"] * step(0.80, 0.84, old_) * outer * calm)[:, None]
    colour = colour * np.array([0.84, 0.90, 0.99], dtype=np.float32) ** (vein * 0.9)[:, None]
    colour = colour * (1.0 - scar[:, None]) + scar[:, None] * tone * np.array([1.75, 1.60, 1.62], dtype=np.float32)
    colour = colour * (1.0 + burn[:, None] * np.array([0.42, 0.10, 0.10], dtype=np.float32))
    hair = hairs(c, round_, up, look, side, calm)
    colour = colour * (1.0 - 0.60 * hair)[:, None]
    # ---- nails
    plate = step(0.45, 0.72, c.plate)
    rim = np.clip(1.0 - np.abs(c.plate - 0.40) / 0.26, 0.0, 1.0) * (c.plate > 0.02)
    nail, end = np.zeros(len(c.p), dtype=np.float32), np.zeros(len(c.p), dtype=np.float32)
    for digit in base_arm.DIGITS:
        along = c.local(digit + "3")[0][:, 1] * 1000.0
        mine = (plate > 0.5) & (c.share[:, base_arm.BONES.index(digit + "3")] > 0.5)
        if mine.any():
            low, top = np.percentile(along[mine], (2, 98))
            nail[mine], end[mine] = ((along - low) / (top - low))[mine], 1.0
    pale = step(0.28, 0.10, nail) * 0.35 + step(0.86, 0.96, nail) * 0.8
    colour = np.where((plate > 0)[:, None], colour * (1.0 - plate[:, None]) + plate[:, None] * tone * np.array([1.22, 1.12, 1.10], dtype=np.float32) * (1.0 + 0.30 * pale[:, None]), colour)
    dirt = look.get("dirt", 0.6)
    under = np.clip(rim * (0.45 + 0.55 * dirt), 0.0, 1.0)
    colour = colour * np.array([0.42, 0.33, 0.27], dtype=np.float32) ** under[:, None]
    # ---- creases are dark, and work leaves its black in them
    folds = np.clip(1.35 * np.linalg.norm(bent[:, :2], axis=1) - 0.10, 0.0, 1.0) * own * (0.6 + 0.6 * palm) * (1.0 - plate)
    dark = np.clip(np.maximum(crease * (1.0 - plate), 0.75 * folds), 0.0, 1.0)
    colour = colour * np.array([0.46, 0.36, 0.30], dtype=np.float32) ** (dark * (0.65 + 0.5 * dirt))[:, None]
    smear = step(0.56, 0.78, noise(x * 0.09, y * 0.09, z * 0.09, seed + 10) + 0.18 * noise(x * 0.6, y * 0.6, z * 0.6, seed + 11) - 0.08)
    grip_ = np.where(c.hand, np.maximum(0.8 * palm, 0.55 * step(0.3, 0.9, fingers)), 0.25 * calm)
    colour = colour * np.array([0.66, 0.58, 0.52], dtype=np.float32) ** (dirt * smear * grip_)[:, None]
    # ---- the strokes are drawn live; but the shader draws none where hardly any light falls, and that is the side of a raised arm that he sees: so each lies in the
    # colour too, softer, exactly under the live one
    ink = pen.field()
    drawn = np.minimum(ink[:, 1], 1.0)
    drawn = np.maximum(0.80 * step(0.35, -0.35, np.abs(ink[:, 0] * FULL) - 0.95 * drawn ** 0.7) * step(0.03, 0.25, drawn), 0.15 * drawn)
    colour = colour * (1.0 - drawn * look.get("ink", 1.0))[:, None]
    colour = colour * (1.0 - 0.45 * edge * (1.0 - plate))[:, None]
    # ---- a nail is smooth
    climb = [k * (1.0 - 0.85 * plate) for k in climb]
    rough = 0.62 + 0.10 * (1.0 - outer) + 0.14 * dark - 0.05 * red
    rough = rough * (1.0 - plate) + 0.34 * plate
    return np.clip(colour, 0.004, 0.92), climb, np.clip(rough, 0.2, 0.95), ink * np.array([1.0, look.get("ink", 1.0)], dtype=np.float32)


PHOTO = {}


def paint(name, h, look):
    """Both arms' skin on one square sheet, as the photographs of a material `name`."""
    c = Canvas(h)
    colour, way, rough = np.zeros((SIDE, SIDE, 3), dtype=np.float32), np.zeros((SIDE, SIDE, 3), dtype=np.float32), np.zeros((SIDE, SIDE, 1), dtype=np.float32)
    whole, pen = np.zeros((SIDE, SIDE), dtype=bool), np.zeros((SIDE, SIDE, 2), dtype=np.float16)
    for side in (".L", ".R"):
        first = int(round(base_arm.SIDE_UV[side] * DENSE))
        got, climb, dull, ink = side_of(c, look, side)
        flat = np.stack([-climb[0], -climb[1], np.ones(len(climb[0]), dtype=np.float32)], 1)
        rows, cols = (c.spots // WIDE + LOW) % SIDE, c.spots % WIDE + first
        inside = cols < SIDE
        rows, cols = rows[inside], cols[inside]
        colour[rows, cols], way[rows, cols], rough[rows, cols, 0], whole[rows, cols] = got[inside], unit(flat)[inside], dull[inside], True
        pen[rows, cols] = ink[inside]
    folder = base.HERE / name
    keep(folder / "textures" / "colour.png", kit.display(spread(colour, whole, 8)))
    np.save(folder / "textures" / "ink.npy", spread(pen, whole, 4))
    keep(folder / "textures" / "normal.png", np.where(spread(whole[..., None].astype(np.float32), whole, 8) > 0, spread(way, whole, 8), np.array([0.0, 0.0, 1.0], dtype=np.float32)) * 0.5 + 0.5)
    keep(folder / "textures" / "rough.png", np.repeat(spread(rough, whole, 8), 3, axis=2))
    (folder / "photographs.json").write_text(json.dumps({name: {k: "textures/%s.png" % k for k in ("colour", "normal", "rough")}}, indent=1))
    print("skin: %s, %d texels to a side, %.0f to a metre, %.0f %% of them used" % (name, SIDE, DENSE, 100.0 * whole.mean()))
    return folder
