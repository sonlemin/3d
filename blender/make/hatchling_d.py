"""The hatchling built on real things, able to move: the cloak of the mourner 1940.128, the hood of 1958.66 and the sleeves of 1940.129 (three mourners of
about 1404 to 1445 from the tombs of the dukes of Burgundy, Cleveland Museum of Art, CC0: https://www.clevelandart.org/art/1940.128, /1958.66, /1940.129),
hands, feet and shins of MakeHuman's base body (CC0: https://github.com/makehumancommunity/mpfb2).

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/hatchling_d.py -- hatchling_d
    ... -- hatchling_d run-loop burst     draws only the strips of these clips        ... -- quick     body and weights only, for tools/try_clip.py
    ... -- look <picture.jpg>             only clay pictures of the pieces as they are built

A grown person on hands and feet under a cloak that is too big. No child's body, no child's proportions.
The cloak is a cloth and not a block: the statue is hollowed from below, from the front and from behind, until its own folds are left, two fingers thick, over
a dark body. Its back half lies over the rump and streams behind (TAILS), its front corners hang beside the arms (FLAPS).
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import clay
import farewell
import hatchling as first
import kit
import mourners
import moves
import numpy as np
import robed
from clay import KINDS, Piece, smooth
from dead_body import made
from mathutils import Matrix

NAME = "hatchling_d"
SIZE = 3.3                                                       # metres of ours for one of the statue
HAND, LONG_TOES, HEEL = 1.18, 1.40, 21.0                         # how large the hand is, how long the toes, how far the heel is up at rest
UPPER, FORE, THIGH, SHIN = 0.300, 0.292, 0.270, 0.375            # a grown person's shin


# ------------------------------------------------------------------------------------------------ limbs laid along their bones
def axes(way, side=(1.0, 0.0, 0.0)):
    """How a piece that hangs straight down (x to its left, y behind it) lies when it runs along `way`; its x stays as near to `side` as it can."""
    z = -np.asarray(way, dtype=float) / np.linalg.norm(way)
    x = np.asarray(side, dtype=float) - z * (np.asarray(side, dtype=float) @ z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


def along(piece, start, limbs, soft):
    """Lays a piece that hangs straight down, its top end at z 0, along a chain of limbs [(length, axes)] that begins at `start`. `soft`: how far to each side
    of a joint the bend reaches. The joints lie where the straight limbs meet."""
    s = -piece.v[:, 2]
    step = 0.002
    table = np.arange(min(s.min(), 0.0) - step, s.max() + 2 * step, step)
    turns = [Matrix(r.tolist()).to_quaternion() for _l, r in limbs]
    joints = np.cumsum([l for l, _r in limbs])[:-1]
    frames, speed = [], np.ones(len(table))
    for t in table:
        q = turns[0]
        for k, (j, w) in enumerate(zip(joints, soft)):
            q = q.slerp(turns[k + 1], float(smooth(j - w, j + w, t))) if t > j - w else q
        frames.append(np.array(q.to_matrix()))
    frames = np.array(frames)
    way = -frames[:, :, 2]
    for k, (j, w) in enumerate(zip(joints, soft)):               # a round corner is shorter than a sharp one
        zone = np.abs(table - j) < w
        speed[zone] = w * np.linalg.norm(-limbs[k][1][:, 2] - limbs[k + 1][1][:, 2]) / (np.linalg.norm(way[zone].sum(0)) * step)
    path = np.cumsum(way * speed[:, None] * step, 0)
    path -= [np.interp(0.0, table, path[:, k]) for k in range(3)]
    at = np.clip((s - table[0]) / step, 0, len(table) - 1.001)
    low = at.astype(int)
    share = (at - low)[:, None]
    mix = lambda rows: rows[low] * (1 - share.reshape((-1,) + (1,) * (rows.ndim - 1))) + rows[low + 1] * share.reshape((-1,) + (1,) * (rows.ndim - 1))
    turn, spot = mix(frames), mix(path)
    piece.v = np.asarray(start, dtype=float) + spot + turn[:, :, 0] * piece.v[:, :1] + turn[:, :, 1] * piece.v[:, 1:2]
    return piece


def bent(start, end, upper, lower, toward):
    """Where the joint between two bones lies: `toward` that side."""
    start, end = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    way = end - start
    long = np.linalg.norm(way)
    way /= long
    x = (upper ** 2 - lower ** 2 + long ** 2) / (2 * long)
    out = np.asarray(toward, dtype=float) - way * (np.asarray(toward, dtype=float) @ way)
    return start + way * x + out / np.linalg.norm(out) * math.sqrt(max(upper ** 2 - x ** 2, 0.0))


# The rest pose: on all fours, the trunk as in make/hatchling.py, so that its moves fit. A foot stands on its toes, a hand on its finger tips and its heel.
TIP = 0.192 + (LONG_TOES - 1.0) * 0.067                          # from the ankle to the tips of the toes, as a foot lies flat
c_, s_ = math.cos(math.radians(HEEL)), math.sin(math.radians(HEEL))
ANKLE = np.array([0.120, 0.375 + TIP * c_ - 0.072 * s_, TIP * s_ + 0.072 * c_ + 0.002])
HIP, SHOULDER, WRIST = np.array([0.095, 0.225, 0.475]), np.array([0.165, -0.170, 0.525]), np.array([0.222, -0.330, 0.080])
KNEE, ELBOW = bent(HIP, ANKLE, THIGH, SHIN, (0.2, -1.0, 0.1)), bent(SHOULDER, WRIST, UPPER, FORE, (0.30, 1.0, -0.2))
JOINTS = {**{k: first.JOINTS[k] for k in ("hips", "waist", "chest", "neck", "crown")},
          "shoulder": tuple(SHOULDER), "elbow": tuple(ELBOW), "wrist": tuple(WRIST), "knuckles": (.222, -.440, .052), "fingers": (.226, -.560, .010),
          "hip": tuple(HIP), "knee": tuple(KNEE), "ankle": tuple(ANKLE), "toes": (.128, .375 + .043, .0)}
THICK = {"hips": .17, "spine": .16, "chest": .16, "head": .13, "arm": .07, "forearm": .06, "hand": .05, "fingers": .04, "thigh": .07, "shin": .05, "foot": .04}


# ------------------------------------------------------------------------------------------------ a box of numbers, to hollow a statue with
class Field:
    """Numbers on a grid, `step` metres apart: below 0 is inside."""

    def __init__(self, low, high, step):
        import openvdb                                           # comes with Blender
        self.vdb, self.low, self.step = openvdb, np.array(low, dtype=float), step
        self.count = np.ceil((np.array(high) - low) / step).astype(int) + 1
        self.place = openvdb.createLinearTransform([[step, 0, 0, 0], [0, step, 0, 0], [0, 0, step, 0], [*self.low, 1]])

    def axes(self):
        return np.meshgrid(*[self.low[k] + self.step * np.arange(self.count[k]) for k in range(3)], indexing="ij", sparse=True)

    def of(self, piece, reach=0.06):
        """How far each spot lies outside a closed piece, in metres, up to `reach`."""
        grid = self.vdb.FloatGrid.createLevelSetFromPolygons(piece.v.astype(np.float32), triangles=piece.f.astype(np.uint32), transform=self.place, halfWidth=reach / self.step)
        out = np.empty(tuple(self.count), dtype=np.float32)
        grid.copyToArray(out)
        return out

    def skin(self, values, kind="dead_dark"):
        """The skin of all that is below 0, closed at the box's sides."""
        values = np.clip(values, -3 * self.step, 3 * self.step).astype(np.float32)
        for k in range(3):
            for end in (0, -1):
                values[tuple(end if i == k else slice(None) for i in range(3))] = self.step
        grid = self.vdb.FloatGrid(3 * self.step)
        grid.transform = self.place
        grid.copyFromArray(values)
        points, three, four = grid.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        made = Piece(points, np.concatenate([three, four[:, [0, 1, 2]], four[:, [0, 2, 3]]]).astype(np.int32), kind)
        c = made.v[made.f]
        if np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() < 0:
            made.f = made.f[:, ::-1].copy()
        return made


def blur(a, times):
    for _k in range(times):
        for axis in range(3):
            a = 0.25 * np.roll(a, 1, axis) + 0.5 * a + 0.25 * np.roll(a, -1, axis)
    return a


# ------------------------------------------------------------------------------------------------ its body
SLOPE = math.radians(43.0)                                       # how steeply the cloak falls behind the rump at rest
TEARS = ((-.165, .12, .020), (-.050, .06, .014), (.075, .15, .020), (.180, .08, .017))      # in its hem behind: how far across, how deep, half as wide


def behind(x, y, z):
    """How far down the slope behind the rump a spot lies, metres."""
    return (y - .25) * math.cos(SLOPE) - (z - .70) * math.sin(SLOPE)


def hem(x):
    """How far down that slope the cloth ends."""
    worn = .030 * (.5 + .5 * np.sin(x * 37.0 + .6)) + .012 * np.sin(x * 88.0 + 1.1)
    for off, deep, wide in TEARS:
        worn = np.maximum(worn, deep * (1.0 - np.abs(x - off) / wide))
    return .475 - worn


def cloak():
    """(the cloak, hollow; where the hood's neck stands). The statue is bent forward at the hips by 94 degrees, but half of that lies in the bend: so its
    skirt streams behind. Then a dark tool takes out all that is not cloth."""
    body = clay.statue("1940_128")
    body.cut((0, 0, 0.335), (0, 0, 1)).largest()
    x, y, z = body.v.T
    middle = smooth(0.08, 0.13, z) * (1 - smooth(0.300, 0.325, z))                              # its hands and the chain in them: gone
    body.v[:, 1] = y + (mourners.squeeze(y, -0.026, 0.12) - y) * middle
    neck = Piece([[0.006, 0.000, 0.322]], np.zeros((0, 3), dtype=int))
    for p in (body, neck):
        z = p.v[:, 2]                                            # drawn out below, pushed together above, both along its folds
        p.v[:, 2] = np.where(z < 0.165, 0.165 - (0.165 - z) * 1.2, np.where(z > 0.235, 0.235 + (z - 0.235) * 0.80, z))
        p.bend("X", 50, 0.105, 0.235, (0, 0.010, 0.158)).turn("X", 44, (0, 0.010, 0.158)).grow(SIZE).move(-.030, 1.1623 - 1.0, .015)
    x, y, z = body.v.T
    sides = smooth(.40, .22, y)                                  # beside the arms and over the thighs it hangs lower, and a little wider
    body.v[:, 2] = np.where(z < .47, .47 - (.47 - z) * (1.0 + (.75 + .40 * smooth(.17, -.03, y)) * sides), z)
    body.v[:, 0] = x * (1.02 + .10 * smooth(.45, .25, body.v[:, 2]) * sides)

    for s in (1.0, -1.0):                                        # its shoulders and the upper arms fill it out: no sleeve shows its upper end
        a, b = SHOULDER * (s, 1, 1), ELBOW * (s, 1, 1)
        way = (b - a) / UPPER
        share = np.clip((body.v - a) @ way, 0.0, .13)
        off = body.v - a - share[:, None] * way
        far_ = np.linalg.norm(off, axis=1)
        push = .014 * np.logaddexp(0.0, (.088 - far_) / .014) * smooth(.05, .10, s * body.v[:, 0])
        body.v += off / np.maximum(far_, 1e-6)[:, None] * push[:, None]

    field = Field((-.36, -.48, .02), (.36, .86, .80), .006)
    x, y, z = field.axes()
    far = field.of(body)
    left = smooth(-.05, .05, x)
    wave_ = .010 * np.sin(y * 47.0 + 2.0 * left) + .006 * np.sin(y * 103.0 + 1.0)
    low = wave_ + left * np.interp(y, (-.34, -.20, -.05, .06, .16, .27, .40, .52, .64, .80), (.315, .275, .280, .305, .325, .315, .270, .180, .060, -.05)) \
        + (1 - left) * np.interp(y, (-.34, -.20, -.05, .08, .20, .30, .42, .55, .66, .80), (.330, .305, .315, .345, .345, .310, .250, .145, .040, -.05))
    roof = np.interp(y, (-.215, -.185, -.10, .10, .25, .44, .90), (1.0, .440, .420, .400, .405, .595, 1.2)) + .9 * x * x
    inside = np.maximum(np.maximum(blur(far, 8) + .022, far + .013), z - roof)
    inside = np.minimum.accumulate(inside[:, :, ::-1], axis=2)[:, :, ::-1]                      # open below: no belly
    front = -.322 + .014 * np.sin(x * 21.0 + .5) + .006 * np.sin(x * 60.0) - .05 * smooth(.48, .30, z)
    tool = np.minimum(np.minimum(inside, z - low), np.minimum(y - front, hem(x) - behind(x, y, z)))
    a, b = np.array([0.0, -.12, .50]), np.array([-.006, -.298, .398])                           # the neck that carries the hood
    t = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1] + (z - a[2]) * (b - a)[2]) / ((b - a) @ (b - a)), 0.0, 1.0)
    neck_ = np.sqrt((x - a[0] - t * (b - a)[0]) ** 2 + (y - a[1] - t * (b - a)[1]) ** 2 + (z - a[2] - t * (b - a)[2]) ** 2) - .055
    tool = np.maximum(tool, -neck_)
    made_ = clay.one_skin(body, field.skin(tool), how="DIFFERENCE").largest()
    return made_, neck.v[0]


def pad(middle, half, kind="dead_dark", round_it=24):
    """A closed flat ball."""
    a, h = 2 * np.pi * np.arange(round_it) / round_it, np.linspace(-np.pi / 2, np.pi / 2, 13)[1:-1]
    v = [np.stack([np.cos(k) * np.cos(a), np.cos(k) * np.sin(a), np.full(round_it, np.sin(k))], 1) for k in h]
    v = np.concatenate([*v, [[0, 0, -1.0], [0, 0, 1.0]]]) * half + middle
    i, j, n = np.arange(round_it), (np.arange(round_it) + 1) % round_it, len(h)
    sides = [f for k in range(n - 1) for f in (np.stack([i, j, j + round_it], 1) + k * round_it, np.stack([i, j + round_it, i + round_it], 1) + k * round_it)]
    ends = [np.stack([j, i, np.full(round_it, n * round_it)], 1), np.stack([i + (n - 1) * round_it, j + (n - 1) * round_it, np.full(round_it, n * round_it + 1)], 1)]
    return Piece(v, np.concatenate([*sides, *ends]).astype(np.int32), kind)


def bundle():
    """(the cloak with neck and hood as one skin, the cloak alone, the hood alone)"""
    cloth, neck = cloak()
    hood, dark = mourners.deep_hood(), mourners.dark_neck()
    hood.cut((0, 0, 0.0005), (0, 0, -1)).cut((0.012, 0, 0), (0.7, 0, -0.7)).cut((-0.032, 0, 0), (-0.7, 0, -0.7)).largest()       # the whole lower lip, but no collar that sticks out beside it
    dark.cut((0, 0, -0.006), (0, 0, -1), close="dead_dark")
    for p in (hood, dark):
        p.mirror().grow(1.36, 1.04, 1.04).grow(SIZE).turn("X", 12).turn("Z", 9).move(*(neck + (0.010, 0.004, -0.115)))
    lip = pad(np.array(PAD[0]), np.array(PAD[1]))                # fills the crease behind the hood's lower lip: the few triangles would fold there
    round_ = [pad(SHOULDER * (s, 1, 1) + (.006 * s, .012, -.012), np.array((.074, .080, .080)), "dead_cloth") for s in (1.0, -1.0)]      # and its shoulders: from before one would see the sleeves' ends
    return clay.one_skin(cloth, hood, dark, lip, *round_), cloth, hood


PAD = ((.035, -.362, .352), (.075, .040, .026))


def arm():
    """The left sleeve and the left hand with its forearm."""
    down, fore = ELBOW - SHOULDER, WRIST - ELBOW
    sleeve = mourners.sleeve(0.75).grow(2.45, 2.30, 4.75)
    top = 0.42 + 0.58 * smooth(-0.04, -0.24, sleeve.v[:, 2])     # narrow under the cloak
    sleeve.v[:, :2] *= top[:, None]
    along(sleeve.move(0, 0, -0.012), SHOULDER - 0.03 * down / UPPER, [(UPPER + 0.03, axes(down)), (FORE, axes(fore))], (0.075,))
    paw = clay.hand(curl=(-10, 20, 14), thumb=(-22, 8, 8), long=1.38, thin=0.86, spread=7.0, arm=0.80).grow(HAND)
    lean = paw.v[paw.end].mean(0)
    up = np.maximum(paw.v[:, 2], 0.0)
    paw.v[:, 0] -= lean[0] / lean[2] * up                        # its forearm straight over the hand
    paw.v[:, 1] -= lean[1] / lean[2] * up
    palm = np.array(JOINTS["knuckles"]) - WRIST
    along(paw.turn("Z", -90).move(0, 0, -FORE), ELBOW, [(FORE, axes(fore)), (0.2, axes(palm))], (0.026,))
    return sleeve, paw


def slim(piece, share):
    """A limb that stands upright, made thinner about its own middle: share(height)."""
    z = piece.v[:, 2]
    levels = np.arange(z.min(), z.max() + 0.02, 0.02)
    rings = [piece.v[np.abs(z - h) < 0.015] for h in levels]
    middle = np.array([(r.min(0) + r.max(0))[:2] / 2 if len(r) else (np.nan, np.nan) for r in rings])
    good = ~np.isnan(middle[:, 0])
    about = np.stack([np.interp(z, levels[good], middle[good, k]) for k in (0, 1)], 1)
    piece.v[:, :2] = about + (piece.v[:, :2] - about) * share(z)[:, None]
    return piece


def leg():
    """The left foot, bare, with its shin and a part of its thigh."""
    p = slim(clay.leg(above=THIGH - 0.035, thigh=0.66), lambda z: 1.0 - 0.20 * smooth(0.09, 0.16, z) - 0.10 * smooth(0.40, 0.52, z))
    p.v[:, 1] = np.where(p.v[:, 1] < -0.125, -0.125 + (p.v[:, 1] + 0.125) * LONG_TOES, p.v[:, 1]) * 1.0
    p.v[:, 0] *= 1.0 - 0.10 * smooth(0.10, 0.03, p.v[:, 2])
    foot = clay.around("Z", 5.0) @ clay.around("X", HEEL)
    return along(p.move(0, 0, -(0.072 + SHIN + THIGH)), HIP, [(THIGH, axes(KNEE - HIP)), (SHIN, axes(ANKLE - KNEE)), (0.072, foot)], (0.075, 0.032))


def lost(v):
    """1 on the thigh: black like the hollow of the hood. What comes through the cloth for a frame or two is not seen then. The knee and all below it are 0."""
    v = np.column_stack([np.abs(v[:, 0]), v[:, 1:]])

    def off(a, b):
        way = b - a
        share = np.clip((v - a) @ way / (way @ way), 0.0, 1.0)
        return np.linalg.norm(v - a - share[:, None] * way, axis=1)

    hip, knee, ankle = (np.array(p, dtype=float) * (np.sign(p[0]), 1, 1) for p in (HIP, KNEE, ANKLE))
    up = (v - knee) @ (hip - knee) / np.linalg.norm(hip - knee)
    return smooth(0.02, 0.08, up) * smooth(-0.01, 0.01, off(knee, ankle) - off(hip, knee))


# ------------------------------------------------------------------------------------------------ cloth on bones
class Sheet(first.Drape):
    """Drape of make/hatchling.py for a part of one great cloth: `where(points)`, 0 to 1, says how much of it a spot belongs to."""

    def __init__(self, *more, where, **rest):
        super().__init__(*more, **rest)
        self.where = where

    def weights(self, points):
        much, share = super().weights(points)
        return much * self.where(points), share


TAILS = Sheet("tail", "hips", [(.125, .320, .640), (.140, .455, .520), (.150, .590, .390)], (1, 0, 0), (.1, 1, .6), [("thigh", .085), ("shin", .08), ("foot", .07)],
              .30, (24, 8), (62, 40), 8.0, calm=4.0, one=(.25, .05), where=lambda p: smooth(.20, .30, p[:, 1]))
FLAPS = Sheet("flank", "chest", [(.235, -.120, .440), (.250, -.130, .290)], (0, 1, 0), (1, 0, .2), [("arm", .065), ("forearm", .055)], .07, (30,), (50,), 4.0, broad=(0.0, .14),
              where=lambda p: smooth(.14, .02, p[:, 1]) * smooth(.12, .19, np.abs(p[:, 0])) * smooth(-.36, -.30, p[:, 1]))


class Cloaked(robed.Robed):
    """robed.Robed for a cloth with a hollow under it: few triangles for what is black, and its inside hangs on the same bones as the cloth over it."""

    def _few(self, s):
        if s.voxel is None:
            return super()._few(s)
        skin = clay.outside(s.high, s.voxel)
        light = np.zeros(len(skin.v), dtype=bool)
        light[skin.f[skin.k != KINDS.index("dead_dark")].ravel()] = True
        fine = np.where(light, 1.0 if s.fine is None else np.clip(s.fine(skin.v), 0.0, 1.0), 0.0)
        tries = []
        for less in (0, 12, 26, 42, 60, 84):                     # thinning out may fold a sliver over its neighbour
            few = clay.unfold(clay.unfold(clay.fewer(skin, s.triangles - less, fine).largest()))
            way = clay.faces(few)
            a, b = clay.pairs(few)
            tries.append((int(((way[a] * way[b]).sum(1) < -0.985).sum()), less, few))
            if tries[-1][0] == 0:
                break
        folds, less, few = min(tries, key=lambda t: t[:2])
        print("hatchling_d: a shell of %d triangles, %d of them black, %d folded over" % (len(few.f), (few.k == KINDS.index("dead_dark")).sum(), folds))
        few.k[:] = KINDS.index("dead_cloth")                     # the dark lies in the folds' own map: a soft edge
        return few


def build():
    whole, cloth, hood = bundle()
    w = Cloaked(NAME, JOINTS, THICK, TAILS, FLAPS)

    def hang(points, names, weight, few):
        """The hood goes with the head; the cloak's shoulders go a little with the arms."""
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            weight = robed.limb(weight, names, points, SHOULDER * (flip, 1, 1), "arm" + side, 0.20, 0.34, up=(0.5 * flip, 0, 1.0), above=-0.20)
        share = (robed.nearest(points, hood, cloth) == 0) * smooth(-.175, -.235, points[:, 1])
        names = names + ["head"]
        return names, np.concatenate([weight * (1.0 - share)[:, None], share[:, None]], 1)

    def pale(v):
        cloud = mourners.noise(v, 0.16, 3)
        z = v[:, 2] / 0.72 + 0.3 * (cloud - 0.5)
        down = behind(*v.T) + .10 * (cloud - .5)
        return 0.5 + 0.12 * smooth(0.55, 0.95, z) - 0.22 * (1 - smooth(0.30, 0.68, z)) * smooth(.30, .15, v[:, 1]) - 0.24 * smooth(.20, .46, down)

    def dirt(v):                                                 # a leg is lost in the dark under the cloth
        cloud = mourners.noise(v, 0.10, 5)
        return 0.5 - 0.5 * smooth(.30, .12, v[:, 1] + .10 * (cloud - .5)) - 0.05

    def fine(v):
        return np.clip(0.55 + 0.45 * smooth(-.16, -.24, v[:, 1]) - 0.0 * v[:, 0], 0, 1)

    w.shell(whole, 1700, voxel=0.0065, fine=fine, hems=True, hang=hang, pale=pale)
    sleeve, paw = arm()
    shin = leg()
    for side in (".L", ".R"):
        w.shell(sleeve, 170, voxel=0.0065, bones=("arm" + side, "forearm" + side), soft=0.045, pale=lambda v: pale(v) - .06)
        w.shell(paw, 440, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1, fine=lambda v: smooth(-.24, -.33, v[:, 1]))
        w.shell(shin, 280, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.022, rounds=1, fine=lambda v: smooth(.20, .10, v[:, 2]) * smooth(.30, .40, v[:, 1]), pale=dirt, dim=lost)
        sleeve, paw, shin = (p.copy().mirror() for p in (sleeve, paw, shin))
    return w


# ------------------------------------------------------------------------------------------------ its moves
# The moves of make/hatchling.py on this body, with a gallop that leaps, a cloak instead of a coat, and a shove of its own. Frames, 30 a second.
RUN, GALLOP = first.RUN, first.gallop


def gait():
    """The gallop, 1.2 m in 12 frames. The feet push 0 to 4.4 and .9 to 5.0; it flies, stretched, till the left hand lands at 6.7; the hands carry till 11.1;
    then it flies, folded up. No foot and no hand slides: each goes back .1 m a frame while it is down."""
    toes = [(0, 14), (1.2, 4), (4.4, -42), (5.8, -66), (8.0, -30), (10.4, 20)]
    palm = [(0, 22), (.9, 0), (2.0, -4), (3.4, -44), (5.0, -76), (7.8, -34), (10.6, 28)]
    first.CURL = first.line([(0, 10), (.9, 0), (2.0, 4), (3.4, 44), (4.8, 52), (6.4, 0), (7.8, -40), (9.6, -24), (11.0, 14)], RUN)
    first.FIRST = {".L": 6.7, ".R": 7.9}
    first.FEET = {".L": first.step(0, 4.4, .110, .1, [(.17, .62, .09), (.45, .37, .10), (.82, -.05, .075)], .115, toes, RUN),
                  ".R": first.step(.9, 5.0, .055, .1, [(.17, .60, .10), (.45, .36, .11), (.82, -.06, .080)], .125, toes, RUN)}
    first.HANDS = {".L": first.step(6.7, 10.0, -.630, .1, [(.20, .45, .11), (.50, .18, .21), (.82, -.07, .20)], .220, palm, RUN),
                   ".R": first.step(7.9, 11.1, -.665, .1, [(.20, .45, .12), (.50, .18, .23), (.82, -.08, .21)], .205, palm, RUN)}
    first.gallop = gallop
    first.UP = first.line([(0, -.060), (2, -.100), (4, -.040), (5.8, .040), (7.2, .035), (9.4, -.060), (10.8, -.045)], RUN)
    first.AHEAD = first.line([(1, .045), (4, -.005), (6.6, -.060), (10, .005)], RUN)
    first.PITCH = first.line([(0, 0), (2, -10), (4, -11), (6, -2), (8, 13), (10, 12)], RUN)
    first.ARCH = first.line([(0, 28), (2, 11), (4, -11), (5.8, -20), (8, 0), (10, 20)], RUN)


def gallop(m, f, foot=None, hand=None):
    """The pose at the frame `f`: as in make/hatchling.py, but the knee points where a knee can: up beside the trunk when the leg is folded under it, down
    when it is stretched out behind. Aimed along the leg itself it would flip over."""
    row = GALLOP(m, f, foot, hand)
    now = f if foot is None else foot
    for s, k, late in ((".L", 1, 0.0), (".R", -1, .7)):
        y, z = KNEES(now - late)
        row["aim knee" + s] = (.12 * k, y, z)
    return row


KNEES = first.line([(0, (-1.0, .20)), (2.5, (-1.0, .05)), (5.4, (-.60, -.80)), (7.8, (-.60, -.80)), (9.6, (-.95, -.30))], RUN)


def own(move, mend=None, **hang):
    """A move of make/hatchling.py with this one's cloth (`hang`: the words of first.cloth) and with `mend(m, frame, pose)` for what it does otherwise."""
    def play(m, need):
        def keyed(rows):
            for f, row in enumerate(rows if mend else ()):
                mend(m, f, row)
            return kept[1](rows)

        kept = first.cloth, first.keyed
        first.cloth, first.keyed = lambda *_a, **_k: kept[0](**hang), keyed
        try:
            move(m, need)
        finally:
            first.cloth, first.keyed = kept
    return play


def shove(m, need):
    """In passing: a stride of 15 frames, its leap three frames longer than the gallop's. It gathers and draws its right arm out to the side, wide open (3);
    it leaps, and the whole arm swings in across its way, shoulder first, against the warden's shins (6), looking up; its left hand lands (9.7) and it
    gallops on. From before it one sees the arm open and close: thrown straight ahead it was hidden behind its own hand."""
    need("run-loop")
    n, late = 15, 15 - RUN
    held = lambda f, a, b: f - late * float(moves._smooth(a, b, f))
    zero = (0, 0, 0)
    more = {"at": [(3.0, (.03, .02, -.010)), (6.0, (-.11, -.06, -.030)), (7.8, (-.07, .01, -.025)), (9.8, (.005, 0, 0))],
            "hips": [(2.8, (2, 2, -3)), (5.8, (0, -4, 6)), (7.8, (0, -2, 1))], "spine": [(3.0, (2, 3, -6)), (6.0, (2, -7, 9)), (7.8, (0, -4, 2)), (9.6, (0, 2, -3))],
            "chest": [(3.0, (0, 7, -20)), (6.0, (-6, -7, 26)), (7.8, (-4, -4, 9)), (9.6, (-1, 5, -7))]}
    more = {key: first.line([(0, zero), *keys, (12, zero), (n, zero)]) for key, keys in more.items()}
    blow = first.line([(0, (.27, -.30, .10, -30, 8, -20)), (2.4, (.50, -.14, .34, -10, 46, -10)), (3.9, (.58, -.36, .47, 26, 40, 14)), (5.1, (.46, -.66, .47, 46, 14, 14)),
                       (6.1, (.22, -.800, .42, 48, -18, 10)), (7.2, (.08, -.760, .33, 36, -30, -8)), (8.6, (.16, -.68, .22, 14, -8, -28)), (10.5, (.24, -.66, .10, 16, 6, -10))])
    face = first.line([(0, zero), (3, (-4, 0, -6)), (5, (-22, 6, -14)), (6.4, (-34, 9, -20)), (8.2, (-28, 5, -14)), (10.2, (-10, 0, -4)), (n, zero)])
    rows = []
    for f in range(n + 1):
        row = first.gallop(m, held(f, 3.6, 9.7), held(f, 5.0, 15.0), held(f, 0.0, 9.7))
        head = first.gaze(row)
        for key, add in more.items():
            row[key] = tuple(a + b for a, b in zip(row[key], add(f)))
        turned = float(moves._smooth(0, 3, f) * moves._smooth(n, 11, f))
        row["head"] = tuple(a + turned * (b - a) for a, b in zip(row["head"], first.gaze(row, tuple(a * (1 - turned) + b for a, b in zip(head, face(f))))))
        share = float(moves._smooth(0, 3.4, f) * moves._smooth(10.8, 8.2, f))
        if share > 0.0:
            *spot, tilt, turn, fingers = blow(f)
            pin, way = first.planted(m, "hand", ".R", spot, tilt, turn)
            for key, to in (("pin hand.R", pin), ("face hand.R", way), ("fingers.R", (fingers, 0, 0)), ("aim elbow.R", (-.80, .45, -.25))):
                row[key] = tuple(a + share * (b - a) for a, b in zip(row[key], to))
        rows.append(row)
    first.cloth(first.ground)
    m.play("shove", n / kit.FPS, first.keyed(rows), air=(0, 3.0, 0), after="run-loop", before="run-loop")


def out_of_the_wall(m, f, row):
    """The burst: two centimetres lower in the crack, the elbows closer; its legs come out flat over the sill, under the cloak's tail and not through it, and
    pass into the gallop one after the other."""
    row["at"] = (*row["at"][:2], row["at"][2] - .022 * float(moves._smooth(14, 10, f)))
    low, share = .11 * float(moves._smooth(12.5, 15.5, f)), float(moves._smooth(18.4, 23.4, f))
    on = gallop(m, f - 24) if share > 0.0 else {}
    for s in first.SIDES:
        x, y, z = row["aim elbow" + s]
        row["aim elbow" + s] = (x * (.65 if 2 < f < 8 else 1.0), y, z)
        x, y, z = row["pin foot" + s]
        row["pin foot" + s] = (x, y, z - low)
        if on:
            to = tuple(a + b for a, b in zip(on["pin foot" + s], (0, .1 * (24 - f), 0)))
            for key, end in (("pin foot" + s, to), ("face foot" + s, on["face foot" + s]), ("aim knee" + s, on["aim knee" + s])):
                row[key] = tuple(a + share * (b - a) for a, b in zip(row[key], end))


def ball(_m, _f, row):
    """The fall: the knees stay before its belly, and not in its back."""
    for s in first.SIDES:
        x, y, z = row["pin foot" + s]
        row["pin foot" + s] = (x, y - .10, z + .01)


def narrow(_m, _f, row):
    """On the beam the knees stay under the cloak: turned out only a little, they came through its side."""
    for s in first.SIDES:
        row["aim knee" + s] = (0.0, -1.0, .05)


CLIPS = {
    "run-loop": own(first.run_loop, stop=first.ground, spread=-2.0, tails=(44, 30), flanks=(30,)),
    "burst": own(first.burst, out_of_the_wall, stop=first.nest, spread=-2.0, tails=(80, 55), broad=(0.0, .001), flanks=(35,)),
    "edge-loop": own(first.edge_loop, narrow, stop=first.beam, spread=4.0, tails=(50, 34), broad=(0.0, .001), flare=6.0, stiff=60, flanks=(25,)),
    "shove": own(shove, stop=first.ground, spread=-2.0, tails=(44, 30), flanks=(30,)),
    "fall-loop": own(first.fall_loop, ball, spread=6.0, tails=(46, 34), flanks=(35,), off=(.1, .6, -.8)),
    "sink": own(farewell.sink_hatchling, stop=first.ground, spread=-2.0, tails=(60, 40), broad=(.12, .06), flanks=(35,)),
    "burst_up": own(farewell.burst_up, stop=farewell.well, spread=-2.0, tails=(80, 55), broad=(0.0, .001), flanks=(20,)),
}


def clips(rig, only=()):
    first.JOINTS, first.TAILS, first.FLANKS = JOINTS, TAILS, FLAPS
    gait()
    m = moves.Moves(rig, TAILS, FLAPS, back=(0, -.1, 1))
    return made(m, CLIPS, only)


def look(out):
    """The pieces as they are built, in clay."""
    whole, _cloth, _hood = bundle()
    parts = [whole]
    for p in (*arm(), leg()):
        parts += [p, p.copy().mirror()]
    print("whole", whole.v.min(0).round(3), whole.v.max(0).round(3), len(whole.f))
    for name, p in zip(("sleeve", "hand", "leg"), parts[1::2]):
        print(name, p.v.min(0).round(3), p.v.max(0).round(3))
    everything = clay.join(*parts)
    clay.look([everything], out, tall=640, wide=1000, high=0.84, low=-0.05,
              sides=("right", "left", "back", "front", ((1.0, 1.5, 0.35), (0, 0.15, 0.40)), ((-1.0, 1.3, 1.0), (0, 0.10, 0.40)), ((0.75, -1.5, 0.35), (0, 0.0, 0.38)), ((0.25, 0.3, -1.4), (0, 0.10, 0.40)),
                     ((0.1, -1.6, 1.6), (0, 0.0, 0.35)), ((-0.9, -1.4, 0.9), (0, 0.0, 0.38))))


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    if words[0] == "look":
        look(words[1])
    else:
        robed.main(NAME, build, clips)
