"""arms_falls.py: what happens TO the warden, told by his hands alone (packages/5_warden.md): he hangs from an edge and climbs back, is knocked
down and gets up, walks along a beam over the abyss, goes hand over hand under a rope, has nothing in his right hand any more; and he drives a
wedge straight down into a floor.

After photographs of people who do it (looked at only, nothing of them is in the model; Wikimedia Commons, work of the US government, public domain):
    fingers over the far edge of a beam, the thumb beside them    https://commons.wikimedia.org/wiki/File:207th_MIB(T)_hosts_Best_Squad_Competition-_Obstacle_Course_(8410977).jpg
    a wall climbed: elbows out and high, then arms like pillars    ..._(8410978).jpg and ..._(8410980).jpg of the same row
    men who press themselves up over a bar                         https://commons.wikimedia.org/wiki/File:16th_Sustainment_Brigade_Soldier,_NCO,_and_Junior_Officer_of_the_3rd_Quarter_(9059390).jpg
    palms that carry the body, fingers spread                      https://commons.wikimedia.org/wiki/File:2014_PRT_Cycle_1_140501-N-YB753-058.jpg
                                                                   https://commons.wikimedia.org/wiki/File:2015_Law_Enforcement_Explorers_Conference_close_up_of_pushups.jpg
    hands that hang from a bar, and pass each other on it          https://commons.wikimedia.org/wiki/File:Marine_Corps_Base_Hawaii_offers_Drug_Education_for_Youth_program_DVIDS423120.jpg
                                                                   https://commons.wikimedia.org/wiki/File:Army_Ranger_moves_through_obstacle_160417-A-QI240-066.jpg
    arms held out for balance                                      https://commons.wikimedia.org/wiki/File:Con_Colleano_on_a_slack-wire,_circa_1920.jpg
and after the rows of Eadweard Muybridge, "Animal Locomotion", 1887: getting up from the ground (CC0, https://www.metmuseum.org/art/collection/search/266435)
and a man on a ladder (public domain, https://commons.wikimedia.org/wiki/File:Man_in_pelvis_cloth_climbing_ladder,_carrying_bricks_(rbm-QP301M8-1887-405).jpg).

A hand at a true distance would be small, or an arm too short: hand and thing are drawn nearer along the line of sight, which looks the same (NEAR, RAILS,
CROSS). That holds while the arms stay level and only the view tilts. A rope in a fist would vanish behind the fingers, which are drawn over the world:
the clips bring a short piece of rope with them, the bones haul_*.L.

    make/look_arms.py -- c clips     writes these clips after those of arms_moves.py; pictures of them at night: make/look_night.py -- falls:c (k, e, x, w), falls_empty
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_base as A
import arms_moves as M
import kit
import numpy as np
from arms_moves import DIGITS, FPS, SHAPES, STRAP, Key, axes, clamp, grasp, line, mixed, plumb, seen, shape, soft
from mathutils import Matrix, Quaternion, Vector

ABOUT = kit.spec("arms")["animations"]

# ------------------------------------------------------------------------------------------------ where things are, in metres from the eye: change a place here, and the hands find it
DECK = -0.20                                                       # "climb_back": the deck's top
FIRST, PLANK, PITCH, HIGH = 0.0625, 0.50, 0.625, 0.08              # its first plank begins so far ahead; how wide a plank is, from one to the next, how thick
FLOOR = -0.60                                                      # "knocked_down": the deck's top
RAIL = (0.32, -0.60)                                               # the rail's rope beside a beam: how far aside and how high
RAILS = 0.36                                                       # so much nearer than it is the hand on it is drawn, along the line of sight
OVERHEAD, CORD = 0.30, 0.0285                                      # the rope over the gap: how high over the eye in its middle, and half of its thickness there
CROSS = 0.37                                                       # so much nearer than it is the hand on that rope is drawn, along the line of sight: it looks the same, and an arm reaches
WEDGE = (0.0, 0.95, -1.11)                                         # the thick end of the wedge in the floor before the first blow

LAID = 0.795                                                       # so many metres of rope one photograph covers on the rope in the hands: five lays

# ------------------------------------------------------------------------------------------------ what a hand can touch, and what it touches with
THICK = {"index": ((0.0145, 0.0122), (0.0115, 0.0105), (0.0102, 0.0070)), "middle": ((0.0190, 0.0125), (0.0115, 0.0112), (0.0100, 0.0070)),
         "ring": ((0.0165, 0.0113), (0.0100, 0.0098), (0.0083, 0.0062)), "little": ((0.0105, 0.0094), (0.0093, 0.0083), (0.0084, 0.0060)),
         "thumb": ((0.0170, 0.0177), (0.0117, 0.0110), (0.0116, 0.0100))}      # half of a finger's thickness, bone by bone: at its beginning and at its end (measured on the finished arms)
TIP = {"index": 0.0180, "middle": 0.0190, "ring": 0.0190, "little": 0.0165, "thumb": 0.0190}      # from the last joint to the middle of the finger's end
PALM = ((-0.032, 0.037, 0.020), (-0.031, 0.040, 0.027), (-0.030, 0.030, 0.011), (-0.028, 0.023, -0.005), (-0.028, 0.034, -0.002), (-0.028, 0.043, 0.007), (-0.027, 0.027, -0.017),
        (-0.027, 0.038, -0.016), (-0.027, 0.045, 0.000), (-0.026, 0.015, 0.000), (-0.026, 0.049, -0.014), (-0.025, 0.019, -0.017), (-0.023, 0.005, 0.000), (-0.023, 0.041, -0.028),
        (-0.022, 0.030, -0.028), (-0.022, 0.052, -0.027), (-0.022, 0.055, -0.011), (-0.022, 0.057, -0.018), (-0.020, 0.059, -0.025), (-0.018, 0.020, -0.026), (-0.017, 0.060, 0.043),
        (-0.016, 0.056, -0.002), (-0.014, 0.058, 0.032), (-0.013, 0.069, -0.025), (-0.011, 0.058, 0.024), (-0.011, 0.077, -0.013), (-0.010, 0.080, -0.023), (-0.009, 0.071, 0.034),
        (-0.009, 0.075, -0.002), (-0.007, 0.091, 0.034), (-0.007, 0.092, 0.017))      # its skin on the palm's side, right hand, from the wrist (measured on the finished arms)


class Slab:
    """A plank, a floor: from its lowest to its highest corner."""

    def __init__(self, low, high):
        low, high = np.array(low, float), np.array(high, float)
        self.middle, self.half = (low + high) / 2.0, (high - low) / 2.0

    def away(self, points):
        """How far points are outside of it (minus: inside)."""
        q = np.abs(points - self.middle) - self.half
        return np.linalg.norm(np.maximum(q, 0.0), axis=1) + np.minimum(q.max(1), 0.0)


class Cord:
    """A rope or a handle, straight, of any length."""

    def __init__(self, a, b, half):
        self.a, self.way, self.half = np.array(a, float), np.array(b, float) - np.array(a, float), half
        self.way /= np.linalg.norm(self.way)

    def away(self, points):
        q = points - self.a
        return np.linalg.norm(q - np.outer(q @ self.way, self.way), axis=1) - self.half


def planks(top, first=FIRST, count=5, near=1.0):
    """The deck's planks from the first one on. `near`: all of it drawn in toward the eye, which looks the same."""
    return [Slab((-3.0, (first + PITCH * k) * near, (top - HIGH) * near), (3.0, (first + PITCH * k + PLANK) * near, top * near)) for k in range(count)]


def palm(side, fingers, face, look=0.0):
    """The turn of a hand whose fingers' roots point along `fingers` and whose palm looks along `face` (which gives way)."""
    y, p = Vector(fingers).normalized(), Vector(face)
    p = (p - y * p.dot(y)).normalized()
    x = -p if side == ".R" else p
    return M.tilt(look) @ Matrix((x, y, x.cross(y))).transposed()


def mirrored(place):
    return (-place[0], place[1], place[2])


class Falls(M.Moves):
    """Every clip: a method that gives (seconds, look, the state at a second), as in arms_moves.py."""
    NAMES = ["climb_back", "knocked_down", "edge_right-loop", "edge_left-loop", "edge_bare-loop", "cross-loop", "empty-loop", "lantern_hang", "wedge_down"]

    # ---------------------------------------------------------------------------------------- touching
    def chain(self, side, wrist, turn, own, only=DIGITS):
        """{finger: (points along it, how thick it is there, to which of its three bones each belongs)}"""
        bends = self.poser._fingers(side, {"curl hand" + side: (0.0, 0.0, own["spread"]), **{"curl " + d + side: own[d] for d in DIGITS}})
        out = {}
        for d in only:
            up, at, t, joints = "hand" + side, wrist, turn, []
            for k in "123":
                name = d + k + side
                at = at + t @ (self.head[name] - self.head[up])
                t, up = t @ bends[name], name
                joints.append(at)
            joints.append(at + t @ Vector(self.rest[up].col[1]) * TIP[d])
            points, thick, bone = [], [], []
            for k in range(3):
                for s in (0.0, 0.33, 0.67, 1.0):
                    points.append(joints[k].lerp(joints[k + 1], s))
                    thick.append(THICK[d][k][0] * (1.0 - s) + THICK[d][k][1] * s)
                    bone.append(k)
            out[d] = np.array(points), np.array(thick), np.array(bone)
        return out

    def clear(self, side, wrist, turn, own, solids, digit, joint=0):
        """How far a finger is from the nearest thing, from one of its joints on (minus: inside)."""
        points, thick, bone = self.chain(side, wrist, turn, own, (digit,))[digit]
        return min(float((s.away(points) - thick)[bone >= joint].min()) for s in solids)

    def wraps(self, side, wrist, turn, solids, start="open", most=((80.0, 88.0, 55.0),) * 4 + ((40.0, 20.0, 30.0),), only=DIGITS, gap=0.0, thumb=None):
        """The hand closes from the shape `start` until it touches: each finger by itself, joint after joint; one that begins inside a thing opens
        first. `thumb`: a rope, round which the thumb goes from the other side."""
        own = {**(SHAPES[start] if isinstance(start, str) else start)}
        for d, ends in zip(DIGITS, most):
            if d not in only or (d == "thumb" and thumb):
                continue
            for _ in range(30):
                if self.clear(side, wrist, turn, own, solids, d) >= gap:
                    break
                own[d] = (own[d][0] - 1.5, own[d][1] - (0.5 if d != "thumb" else 0.0), own[d][2])
            for joint in range(3):
                first, good = own[d][joint], own[d][joint]
                for k in range(1, 41):
                    v = first + (ends[joint] - first) * k / 40.0
                    trial = {**own, d: tuple(v if j == joint else x for j, x in enumerate(own[d]))}
                    if self.clear(side, wrist, turn, trial, solids, d, joint) < gap:
                        break
                    good = v
                own[d] = tuple(good if j == joint else x for j, x in enumerate(own[d]))
        if thumb:
            own["thumb"] = self.thumbed(side, wrist, turn, own, thumb)
        return own

    def thumbed(self, side, wrist, turn, own, cord):
        """The thumb's three bends that lay it round a rope in the fist: against the rope, clear of the fingers, and easy."""
        near = self.chain(side, wrist, turn, own, ("index", "middle"))
        others = np.concatenate([near[d][0] for d in near]), np.concatenate([near[d][1] for d in near])

        def cost(v):
            points, thick, bone = self.chain(side, wrist, turn, {**own, "thumb": v}, ("thumb",))["thumb"]
            off = cord.away(points) - thick
            apart = np.linalg.norm(points[:, None] - others[0][None], axis=2) - thick[:, None] - others[1][None]
            deep, hits = max(0.0, -1000.0 * float(off.min()) - 1.0), max(0.0, -1000.0 * float(apart[4:].min()) - 2.0)
            return 3.0 * deep + 3.0 * hits + 0.2 * abs(1000.0 * float(off[bone == 2].min())) + ((v[0] - 20.0) / 40.0) ** 2 + (v[1] / 22.0) ** 2 + ((v[2] - 12.0) / 22.0) ** 2
        best = min(((cost(v), v) for v in ((float(a), float(b), float(c)) for a in range(-50, 71, 15) for b in range(-20, 41, 12) for c in range(0, 41, 13))))
        step = 6.0
        while step > 0.7:
            now = min((cost(v), v) for v in (tuple(x + step * d if i == j else x for i, x in enumerate(best[1])) for j in range(3) for d in (-1.0, 1.0)))
            best, step = (now, step) if now[0] < best[0] else (best, step * 0.5)
        return best[1]

    def laid(self, side, wrist, turn, top, sink=0.001):
        """The wrist lifted or lowered so that the palm lies on a floor whose top is `top`."""
        sign = 1.0 if side == ".R" else -1.0
        low = min((turn @ Vector((p[0] * sign, p[1], p[2]))).z for p in PALM)
        return Vector((wrist[0], wrist[1], top - low - sink))

    def against(self, side, wrist, turn, solids, away, sink=0.002):
        """The wrist moved along `away` until the palm only just touches."""
        sign, away = 1.0 if side == ".R" else -1.0, Vector(away).normalized()
        skin = np.array([tuple(turn @ Vector((p[0] * sign, p[1], p[2]))) for p in PALM])
        deep = lambda far: min(float(s.away(skin + np.array(wrist + away * far)).min()) for s in solids) + sink
        near, far = -0.03, 0.06
        for _ in range(24):
            middle = (near + far) / 2.0
            near, far = (near, middle) if deep(middle) > 0.0 else (middle, far)
        return Vector(wrist) + away * far

    def posed(self, side, wrist, turn, shoulder, elbow, hold="handle"):
        """An arm by its places: wrist, shoulder (moved from its rest) and where its elbow is wanted, all in the view."""
        shoulder = Vector(shoulder)
        return Key(side, wrist, turn, shoulder, (Vector(elbow) - self.arm[side].home - shoulder).normalized(), hold)

    def through(self, ahead, back, half):
        """A straight piece of rope in the fists, from `ahead` to `back`, `half` of its thickness: the leg of the left hauled rope, which every arm has with it.
        The game draws the hands over the world: without it a fist round the world's rope would be a ring with nothing in it."""
        ahead, back = Vector(ahead), Vector(back)
        way, out = (back - ahead), self.rope.hidden(ahead)
        ends = half / M.THICK[0], half / M.THICK[1]
        middle = 2.0 * half / (M.THICK[0] + (M.THICK[1] - M.THICK[0]) * soft(0.8)) - 0.5 * sum(ends)
        for part, spot, thick in (("near", ahead, ends[0]), ("mid", (ahead + back) / 2.0, middle), ("far", back, ends[1])):
            name = "haul_%s.L" % part
            out[name] = Matrix.Translation(spot) @ M.along(way, self.rope.rest[name].to_3x3()).to_4x4() @ Matrix.Diagonal((thick, 1.0, thick, 1.0))
        return out

    def ropes_own(self):
        """How long that leg is as its photograph has it: a lay of the rope is a fifth of LAID."""
        return (self.rope.far[0] - self.rope.edge(*self.fist_at(0.0), ".L")).length

    # ---------------------------------------------------------------------------------------- the lantern and the hammer on a floor
    @staticmethod
    def lying(ring, toward, rise=0.0, up=180.0):
        """(place, turn) of a lantern that lies on its side: its ring at `ring`, its foot `toward` degrees to the right of straight ahead and `rise` degrees
        lower than the ring. `up`: which of its sides looks up."""
        a, r, u = math.radians(toward), math.radians(rise), math.radians(up)
        foot = Vector((math.sin(a) * math.cos(r), math.cos(a) * math.cos(r), -math.sin(r)))
        over = Vector((0.0, 0.0, 1.0))
        over = (over - foot * over.dot(foot)).normalized()
        own = Matrix((Vector((math.cos(u), math.sin(u), 0.0)), Vector((0.0, 0.0, 1.0)).cross(Vector((math.cos(u), math.sin(u), 0.0))), Vector((0.0, 0.0, 1.0))))
        return Vector(ring), Matrix((over, (-foot).cross(over), -foot)).transposed() @ own

    @staticmethod
    def dropped(place, toward, lift=1.8):
        """(place, turn) of a hammer that lies flat: its head `toward` degrees to the right of straight ahead."""
        a = math.radians(toward)
        head = Vector((math.sin(a), math.cos(a), math.sin(math.radians(lift))))
        return Vector(place), axes((-math.cos(a), math.sin(a), 0.0), head)

    # ---------------------------------------------------------------------------------------- the edge
    def climb_back(self):
        """He hangs from the deck by his hands. The eye stays where it is; what goes up and down is told by shoulders, elbows and fingers."""
        T = ABOUT["climb_back"]["seconds"]
        near, far = 0.82, 0.50                                     # the hands are drawn nearer than they are, along the line of sight, which looks the same and shows more of them; the second slot is out of reach for an eye that does not move
        deck, beyond = planks(DECK, near=near), planks(DECK, near=far)
        top, edge, edge2 = DECK * near, (FIRST + PLANK) * near, (FIRST + PITCH + PLANK) * far
        flat = shape((-14.0, -26.0, -12.0), (-12.0, -28.0, -12.0), (-13.0, -28.0, -12.0), (-16.0, -26.0, -12.0), (-44.0, -10.0, -2.0), 13.0)
        over = shape((-14.0, -22.0, -10.0), (-13.0, -24.0, -10.0), (-13.0, -24.0, -10.0), (-14.0, -22.0, -10.0), (-44.0, -4.0, 0.0), 8.0)
        keys, fingers = {}, {}
        # the right hand
        S = ".R"
        P = lambda wrist, turn, shoulder, elbow: self.posed(S, wrist, turn, shoulder, elbow)
        fore = palm(S, (-0.34, 1.0, -0.05), (0.10, 0.0, -1.0))
        flung = palm(S, (-0.14, 1.0, -0.05), (0.10, 0.0, -1.0))
        slap = self.laid(S, (0.215, edge + 0.010, 0.0), flung, top)
        hold = self.laid(S, (0.200, edge - 0.106, 0.0), fore, top)
        comes = palm(S, (-0.10, 0.86, 0.32), (0.10, 0.2, -1.0))
        rests = palm(S, (-0.40, 1.0, 0.0), (0.0, 0.0, -1.0))
        lean = self.laid(S, (0.200, 0.440, 0.0), rests, top)
        press = palm(S, (-0.16, 1.0, -0.02), (0.0, 0.0, -1.0))
        down = self.laid(S, (0.262, 0.320, 0.0), press, top)
        keys[S] = [(0.0, P((0.225, 0.400, 0.000), comes, (0.01, -0.05, 0.07), (0.34, 0.10, -0.12))),
                   (0.13, P(slap, flung, (0.01, 0.00, 0.06), (0.33, 0.16, -0.12)), 1.6, 0.4),
                   (0.38, P(hold, fore, (0.01, -0.095, 0.045), (0.34, 0.08, -0.105)), 1.5, 0.0),
                   (0.62, P(hold, fore, (0.012, -0.120, 0.055), (0.33, 0.08, -0.095))),
                   (1.50, P(hold, fore, (0.012, -0.110, 0.065), (0.33, 0.08, -0.095))),
                   (2.05, P(hold, fore, (0.030, -0.120, 0.055), (0.34, 0.08, -0.095))),
                   (2.62, P(hold, fore, (0.020, 0.010, 0.120), (0.42, 0.16, 0.08))),
                   (2.86, P(hold.lerp(lean, 0.45) + Vector((0.010, 0.0, 0.055)), fore, (0.020, 0.020, 0.130), (0.38, 0.19, 0.02))),
                   (3.12, P(lean, rests, (0.030, 0.030, 0.130), (0.33, 0.200, -0.11)), 1.0),
                   (3.45, P(lean, rests, (0.030, 0.045, 0.150), (0.33, 0.200, -0.11))),
                   (4.05, P(lean, rests, (0.030, 0.040, 0.150), (0.33, 0.200, -0.11))),
                   (4.28, P(lean.lerp(down, 0.55) + Vector((0.015, 0.0, 0.045)), press, (0.030, 0.020, 0.150), (0.40, 0.17, 0.05))),
                   (4.50, P(down, press, (0.020, -0.010, 0.170), (0.38, 0.12, 0.10)), 1.3),
                   (T, P(down, press, (0.020, 0.000, 0.240), (0.34, 0.16, 0.18)))]
        shelf = lambda edge, top: [Slab((-3.0, edge, top - 1.0), (3.0, edge + 1.0, top - 0.018))]      # no finger goes deeper into a slot: the hands are drawn over the world, and what the plank should hide would be seen
        hook = self.wraps(S, hold, fore, deck + shelf(edge, top), over)
        whole = [Slab((-3.0, -1.0, top - 1.0), (3.0, 3.0, top))]     # the slap: no finger falls into the slot yet
        spread = self.wraps(S, slap, flung, whole, flat)
        onto = self.wraps(S, lean, rests, deck, mixed(flat, over, 0.6))
        push = self.wraps(S, down, press, deck, flat)
        fingers[S] = grasp([(0.0, mixed("open", flat, 0.6)), (0.13, spread), (0.27, spread), (0.38, hook, 1.4), (1.5, hook), (2.60, hook), (2.72, over), (3.05, mixed(flat, over, 0.6)), (3.14, onto), (4.04, onto), (4.18, over), (4.42, flat), (4.50, push), (T, push)],
                           ("index", "middle", "ring", "little", "thumb"), 0.018)
        # the left hand
        S = ".L"
        fore_ = palm(S, (0.30, 1.0, -0.05), (-0.10, 0.0, -1.0))
        flung_ = palm(S, (0.10, 1.0, -0.05), (-0.10, 0.0, -1.0))
        slap_ = self.laid(S, (-0.235, edge + 0.002, 0.0), flung_, top)
        hold_ = self.laid(S, (-0.212, edge - 0.108, 0.0), fore_, top)
        ahead = palm(S, (0.22, 1.0, -0.04), (-0.06, 0.0, -1.0))
        second = self.laid(S, (-0.125, edge2 - 0.110, 0.0), ahead, DECK * far)
        lies = self.dropped((-0.385, 0.535, top + 0.0185), 80.0)
        takes = lies[1].copy()
        grip = lies[0] - takes @ self.in_hand(S, "hammer") + Vector((0.0, 0.0, 0.018))
        turned = self.dropped((0.0, 0.0, 0.0), 90.0, 1.0)[1]
        beside = Vector((-0.300, 0.400, top + 0.040)) - turned @ self.in_hand(S, "hammer")
        keys[S] = [(0.0, P((-0.250, 0.420, -0.020), palm(S, (0.10, 0.86, 0.25), (-0.1, 0.2, -1.0)), (-0.01, -0.05, 0.07), (-0.34, 0.10, -0.12))),
                   (0.09, P(slap_, flung_, (-0.01, 0.00, 0.06), (-0.33, 0.16, -0.12)), 1.6, 0.4),
                   (0.34, P(hold_, fore_, (-0.01, -0.095, 0.045), (-0.35, 0.08, -0.105)), 1.5, 0.0),
                   (0.58, P(hold_, fore_, (-0.012, -0.120, 0.055), (-0.34, 0.08, -0.095))),
                   (1.45, P(hold_, fore_, (-0.012, -0.105, 0.065), (-0.34, 0.08, -0.095))),
                   (1.62, P(hold_ + Vector((0.005, 0.03, 0.050)), fore_, (-0.010, -0.060, 0.050), (-0.36, 0.12, -0.10))),
                   (1.88, P(second.lerp(hold_, 0.30) + Vector((0.0, 0.0, 0.050)), ahead, (-0.030, 0.030, 0.030), (-0.30, 0.22, -0.10))),
                   (2.06, P(second, ahead, (-0.030, 0.050, 0.025), (-0.28, 0.27, -0.13)), 1.4),
                   (2.30, P(second, ahead, (-0.030, 0.045, 0.020), (-0.28, 0.27, -0.13))),
                   (3.05, P(second, ahead, (-0.030, 0.050, 0.070), (-0.36, 0.25, -0.04))),
                   (3.52, P(second, ahead, (-0.030, 0.045, 0.075), (-0.36, 0.25, -0.03))),
                   (3.66, P(second.lerp(grip, 0.30) + Vector((0.0, 0.0, 0.050)), ahead, (0.000, 0.035, 0.100), (-0.40, 0.20, -0.02))),
                   (3.90, P(grip, takes, (-0.010, 0.040, 0.100), (-0.42, 0.18, -0.06)), 1.0),
                   (4.02, P(grip, takes, (-0.010, 0.040, 0.100), (-0.42, 0.18, -0.06))),
                   (4.38, P(beside, turned, (-0.020, -0.010, 0.160), (-0.42, 0.13, 0.08)), 0.8),
                   (T, P(beside, turned, (-0.020, 0.000, 0.240), (-0.38, 0.16, 0.18)))]
        hook_ = self.wraps(S, hold_, fore_, deck + shelf(edge, top), over)
        spread_ = self.wraps(S, slap_, flung_, whole, flat)
        hook2 = self.wraps(S, second, ahead, beyond + shelf(edge2, DECK * far), over)
        fingers[S] = grasp([(0.0, mixed("open", flat, 0.6)), (0.09, spread_), (0.23, spread_), (0.34, hook_, 1.4), (1.42, hook_), (1.56, over), (1.95, flat), (2.05, over), (2.20, hook2), (3.50, hook2), (3.62, over), (3.84, "open"), (4.02, "hammer"), (T, "hammer")],
                           ("index", "middle", "ring", "little", "thumb"), 0.018)
        ways = {side: self.way(keys[side], {"shoulder": -0.02, "aim": 0.0, "turn": 0.0}) for side in M.SIDES}
        breath = lambda now: 0.006 * math.sin(math.tau * (now - 0.6) / 1.35) * soft((now - 0.5) / 0.3)
        # the lantern: it swings ahead, comes down on its side, is lifted along once, and is drawn back at the end: (its ring), degrees to the right, degrees the foot is lower
        floor = top + 0.077
        ring = line([(0.0, (0.285, 0.400, -0.080)), (0.13, (0.290, 0.485, -0.070)), (0.27, (0.290, 0.430, floor + 0.020)), (0.38, (0.290, 0.360, floor + 0.004)), (0.46, (0.290, 0.360, floor)), (2.62, (0.290, 0.360, floor)),
                     (2.86, (0.290, 0.420, floor + 0.045)), (3.10, (0.290, 0.470, floor + 0.004), 0.8), (3.18, (0.290, 0.472, floor)), (4.12, (0.290, 0.472, floor)), (4.50, (0.335, 0.385, floor), 0.5), (T, (0.335, 0.385, floor))])
        heading = line([(0.0, 44.0), (0.27, 62.0), (0.46, 74.0), (2.62, 74.0), (3.10, 80.0), (4.12, 80.0), (4.50, 58.0, 0.5), (T, 58.0)])
        foot = line([(0.0, 52.0), (0.13, 28.0), (0.27, 3.2, 1.6, -0.2), (0.35, -2.4), (0.43, 0.4), (0.50, 0.0), (2.62, 0.0), (2.86, 7.5), (3.10, 0.7), (3.18, 0.0), (T, 0.0)])
        # the hammer: it skids along the planks and lies there until the left hand comes for it
        slides = line([(0.0, (-0.300, 0.390)), (0.42, (-0.385, 0.535), 0.0), (T, (-0.385, 0.535))])
        spins = line([(0.0, 20.0), (0.46, 80.0, 0.0), (T, 80.0)])

        def at(now):
            state = {}
            for side in M.SIDES:
                s = {**ways[side](now), "fingers": fingers[side](now)}
                s["shoulder"] = s["shoulder"] + Vector((0.0, 0.0, breath(now)))
                state[side] = s
            right, left = state[".R"], state[".L"]
            right["lantern"] = self.lying(ring(now), float(heading(now)[0]), float(foot(now)[0]))
            strap = self.tail_to(right, right["lantern"][0], right["lantern"][1] @ Vector((1.0, 0.0, 0.0)))
            if now < 4.0:
                x, y = slides(now)
                place, turn = self.dropped((x, y, top + 0.0185), float(spins(now)[0]))
                up = soft((now - 3.90) / 0.10)
                left["held"] = (place.lerp(left["wrist"] + left["turn"] @ self.in_hand(".L", "hammer"), up), turn)
            return {**state, "more": strap}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- hand over hand
    def cross_loop(self):
        """Two reaches of half a metre under a rope. A hand that holds stays where it is on the rope, so the view draws it toward the eye; the other
        one lets go, comes round beside it and takes hold ahead, just before the pull ends."""
        T, near = ABOUT["cross-loop"]["seconds"], CROSS
        half, PULLS, TAKES = T / 2.0, 0.48, 0.40                   # half a loop; how long a pull lasts; when the hand that reaches has the rope
        FAR, STEP = 1.20, 0.50                                     # so far ahead a hand is when a pull ends; how far a pull goes
        goes = lambda t: soft(clamp(t / PULLS))
        high = OVERHEAD * near
        cord = Cord((0.0, 0.0, high), (0.0, 1.0, high), CORD * near)
        arms, fist, places = {}, {}, [FAR - STEP + 0.09 * k for k in range(7)]
        for side, sign in ((".R", 1.0), (".L", -1.0)):
            keys, hold = [], []
            for y in places:
                u = (y - FAR + STEP) / STEP
                turn = palm(side, ((-0.16 - 0.14 * u) * sign, 0.12 + 0.50 * u, 1.0), (-sign, 0.0, -0.25))
                wrist = Vector((0.0, y * near, high)) - turn @ self.in_hand(side, "handle")
                wrist = self.against(side, wrist, turn, [cord], Vector((sign, 0.0, 0.0)) - turn @ Vector((0.0, 0.3, 0.0)))
                keys.append((y, self.posed(side, wrist, turn, ((0.016 - 0.006 * u) * sign, 0.030 + 0.036 * u, 0.058), ((0.235 - 0.050 * u) * sign, 0.215 + 0.045 * u, -0.165 + 0.020 * u))))
                hold.append(self.wraps(side, wrist, turn, [cord], "open", ((85.0, 80.0, 45.0),) * 4 + ((0.0, 0.0, 0.0),), thumb=cord))
            arms[side] = self.way(keys)
            fist[side] = line([(y, tuple(v for d in DIGITS for v in h[d])) for y, h in zip(places, hold)])
        shut = lambda side, y: (lambda v: {**{d: tuple(v[3 * i:3 * i + 3]) for i, d in enumerate(DIGITS)}, "spread": 2.0})(fist[side](y))
        late = {"index": 0.0, "middle": 0.014, "ring": 0.028, "little": 0.042, "thumb": 0.030}
        opens = line([(0.0, 0.0), (0.08, 1.0), (0.31, 1.0), (0.45, 0.0), (T, 0.0)])
        reach = line([(0.0, FAR - STEP), (TAKES, FAR + STEP * (1.0 - goes(TAKES)), 0.35)])

        def arm(side, now):
            """The left hand reaches from 0, the right one half a loop later."""
            t, sign = (now - (0.0 if side == ".L" else half)) % T, 1.0 if side == ".R" else -1.0
            if t < TAKES:                                          # it reaches
                y, off = float(reach(t)[0]), math.sin(math.pi * clamp((t - 0.03) / (TAKES - 0.03)) ** 0.85) ** 1.2
            elif t < half:                                         # it has the rope, and the last of the pull still goes on
                y, off = FAR + STEP * (1.0 - goes(t)), 0.0
            else:                                                  # it holds, and the body is drawn past it
                y, off = FAR - STEP * goes(t - half), 0.0
            s = arms[side](y)
            sag = 0.008 * math.sin(math.pi * clamp((now % half - PULLS + 0.10) / (half - PULLS + 0.10))) ** 2      # hanging still, he sinks a little and comes back
            s["shoulder"] = s["shoulder"] + Vector((0.0, 0.0, -sag))
            s["wrist"] = s["wrist"] + Vector((0.070 * sign * off, 0.0, -0.045 * off))
            held = shut(side, y)
            free = {d: float(opens(t - late[d])[0]) for d in DIGITS}
            s["fingers"] = {**{d: tuple(a + (b - a) * free[d] for a, b in zip(held[d], SHAPES["open"][d])) for d in DIGITS}, "spread": 2.0 + 5.0 * free["ring"]}
            return s, (y - FAR + STEP) / STEP
        long = self.ropes_own() * (STEP * near / 3.0) / (LAID / 5.0)
        passed = lambda now: near * (STEP * (int(now / half + 1e-9) + goes(now % half)) - 2.0 * STEP * now / T)      # how far the body has gone, less its mean speed
        swing = self.swinging(lambda now: self.forearm(arm(".R", now % T)[0])[1] + Vector((0.0, passed(now % T), 0.0)), T, 0.0, True, much=0.40)

        def at(now):
            (left, _), (right, u) = arm(".L", now), arm(".R", now)
            sway = swing(now % T)
            right["lantern"], strap = self.hangs(right, 0.0, 1.0, (7.0 + sway[0], 30.0 * (1.0 - soft(u)) + sway[1]))      # as the body comes by, its chest pushes the lantern ahead
            left["held"] = BELT
            front = FAR * near + 0.060 + STEP * near * (1.0 - goes(now % half))                    # the rope in the fists goes with the hand that holds; half a loop later it lies three lays further on
            return {".L": left, ".R": right, "more": {**strap, **self.through((0.0, front, high), (0.0, front - long, high), CORD * near)}}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- knocked down
    def knocked_down(self):
        """A shove, and he is on the planks: the left palm catches the fall, the right hand saves the lantern. Then both push."""
        T = ABOUT["knocked_down"]["seconds"]
        near = 0.45                                                # the planks begin low in the picture: the hand is drawn nearer, along the line of sight
        top = FLOOR * near
        flat = shape((-14.0, -26.0, -12.0), (-12.0, -28.0, -12.0), (-13.0, -28.0, -12.0), (-16.0, -26.0, -12.0), (-44.0, -14.0, -2.0), 17.0)
        S = ".L"
        P = lambda wrist, turn, shoulder, elbow: self.posed(S, wrist, turn, shoulder, elbow)
        catch = palm(S, (0.12, 1.0, -0.04), (0.0, 0.0, -1.0))
        hit = self.laid(S, (-0.190, 0.405, 0.0), catch, top)
        slid = self.laid(S, (-0.178, 0.440, 0.0), catch, top)
        lies = self.dropped((0.000, 0.520, top + 0.0185), 106.0)    # the hammer has slid on; it lies before him, its handle toward the hand
        takes = lies[1].copy()
        grip = lies[0] - takes @ self.in_hand(S, "hammer") + Vector((0.0, 0.0, 0.018))
        turned = self.dropped((0.0, 0.0, 0.0), 90.0, 1.0)[1]
        beside = Vector((-0.205, 0.450, top + 0.040)) - turned @ self.in_hand(S, "hammer")
        left = self.way([(0.0, P((-0.250, 0.350, -0.080), palm(S, (0.05, 0.80, 0.45), (0.0, 0.3, -1.0)), (-0.02, 0.00, 0.06), (-0.38, 0.10, -0.16))),
                         (0.10, P(hit, catch, (-0.02, 0.00, 0.05), (-0.36, 0.16, -0.19)), 1.7, 0.5),
                         (0.30, P(slid, catch, (-0.03, 0.05, 0.01), (-0.40, 0.21, -0.15)), 0.0),
                         (0.50, P(slid, catch, (-0.03, 0.04, 0.02), (-0.39, 0.20, -0.16))),
                         (0.61, P(slid.lerp(grip, 0.55) + Vector((0.0, 0.0, 0.040)), catch, (-0.02, 0.06, 0.03), (-0.36, 0.24, -0.15))),
                         (0.74, P(grip, takes, (0.00, 0.08, 0.03), (-0.33, 0.27, -0.17)), 0.8),
                         (0.82, P(grip, takes, (0.00, 0.08, 0.03), (-0.33, 0.27, -0.17))),
                         (1.02, P(beside, turned, (-0.03, 0.03, 0.05), (-0.40, 0.20, -0.11)), 0.8),
                         (1.12, P(beside, turned, (-0.03, 0.03, 0.04), (-0.40, 0.20, -0.11))),
                         (T, P(beside, turned, (-0.02, 0.03, 0.20), (-0.38, 0.22, 0.05)), 0.7)], {"shoulder": 0.02})
        spread = self.wraps(S, hit, catch, [Slab((-3.0, -1.0, top - 1.0), (3.0, 3.0, top))], flat)
        grasps = grasp([(0.0, mixed("open", flat, 0.6)), (0.10, spread), (0.50, spread), (0.60, "open"), (0.70, "open"), (0.83, "hammer"), (T, "hammer")], ("index", "middle", "ring", "little", "thumb"), 0.012)
        slides = line([(0.0, (-0.075, 0.420, 0.120)), (0.10, (0.030, 0.495, 0.0185), 1.4), (0.42, (0.000, 0.520, 0.0185), 0.0), (T, (0.000, 0.520, 0.0185))])
        spins = line([(0.0, 24.0), (0.44, 106.0, 0.0), (T, 106.0)])
        nose = line([(0.0, -28.0), (0.12, 1.8, 1.2), (T, 1.8)])
        # the right hand has the lantern by its wire: up with it, then down until it stands
        home = self.home[".R"]
        stands = Vector((0.415, 0.500, -0.105))                    # its wire, when its foot stands on the planks
        fist = palm(".R", (-0.10, 0.96, -0.20), (0.05, -0.2, -1.0))
        carry = lambda place, turn, shoulder, elbow: self.posed(".R", Vector(place) - turn @ self.in_hand(".R", "lantern"), turn, shoulder, elbow, "lantern")
        right = self.way([(0.0, carry((0.500, 0.500, 0.020), home.turn, (0.05, 0.06, 0.02), (0.44, 0.16, -0.26))),
                          (0.16, carry((0.485, 0.505, 0.095), home.turn, (0.05, 0.07, 0.06), (0.46, 0.18, -0.20))),
                          (0.45, carry((0.480, 0.505, 0.060), home.turn, (0.05, 0.06, 0.03), (0.46, 0.17, -0.24))),
                          (0.95, carry(stands, fist, (0.04, 0.05, 0.03), (0.44, 0.20, -0.16)), 0.15),
                          (1.12, carry(stands, fist, (0.04, 0.05, 0.04), (0.45, 0.20, -0.10))),
                          (T, carry(stands, fist, (0.03, 0.04, 0.20), (0.46, 0.25, 0.10)), 0.7)], {"shoulder": 0.02})
        holds = grasp([(0.0, "lantern"), (T, "lantern")])
        lean = lambda t: ((lambda a: (a * math.cos(math.tau * t / 1.02 + 0.5), 0.6 * a * math.cos(math.tau * t / 1.02 - 1.2)))(26.0 * math.exp(-2.1 * t) * (1.0 - soft((t - 0.62) / 0.30))))

        def at(now):
            l, r = {**left(now), "fingers": grasps(now)}, {**right(now), "fingers": holds(now)}
            if now < 0.84:
                x, y, z = slides(now)
                place, turn = self.dropped((x, y, top + z), float(spins(now)[0]), float(nose(now)[0]))
                up = soft((now - 0.74) / 0.09)
                l["held"] = (place.lerp(l["wrist"] + l["turn"] @ self.in_hand(".L", "hammer"), up), turn)
            place, strap = self.hangs(r, 0.0, 0.0, lean(now))
            r["lantern"] = place
            return {".L": l, ".R": r, "more": strap}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- along the beam
    def _rail(self, side):
        """The hand on the rope of the rail: it holds while the body goes on, opens, runs ahead along the rope and takes hold again; twice in a loop.
        Gives (arm, rope): the arm's state at a second, and the piece of rope that goes through the fist."""
        T, near, GOES = ABOUT["edge_right-loop"]["seconds"], RAILS, 1.25
        half, HOLDS, sign = T / 2.0, 0.37, 1.0 if side == ".R" else -1.0
        x, high, thick = RAIL[0] * near * sign, RAIL[1] * near, 0.04 * near
        cord = Cord((x, 0.0, high), (x, 1.0, high), thick)
        first = 1.50                                               # so far ahead the hand takes hold (of the rope as it is, not as it is drawn)
        keys, shut, places = [], [], (first - GOES * HOLDS - 0.04, first - GOES * HOLDS / 2.0, first + 0.02)
        for k, y in enumerate(places):
            u = k / 2.0
            turn = palm(side, ((-0.62 + 0.04 * u) * sign, 0.76, -0.14 + 0.04 * u), (-0.20 * sign, 0.10, -1.0))
            wrist = self.against(side, Vector((x, y * near, high)) - turn @ self.in_hand(side, "handle"), turn, [cord], (0.0, 0.0, 1.0))
            key = self.posed(side, wrist, turn, ((0.045 - 0.015 * u) * sign, -0.01 + 0.06 * u, 0.010 * u), ((0.315 - 0.020 * u) * sign, 0.115 + 0.080 * u, -0.320 + 0.030 * u))
            keys.append((y, key))
            shut.append(self.wraps(side, wrist, turn, [cord], "open", ((85.0, 80.0, 45.0),) * 4 + ((0.0, 0.0, 0.0),), thumb=cord))
        way, fist = self.way(keys), line([(y, tuple(v for d in DIGITS for v in h[d])) for y, h in zip(places, shut)])
        there = line([(0.0, first), (HOLDS, first - GOES * HOLDS, 1.0, 1.0), (0.46, first - GOES * HOLDS - 0.035), (0.76, first + 0.02), (half, first, None, 1.0)])
        lifts = line([(0.0, 0.0), (HOLDS, 0.0), (0.50, 1.0), (0.66, 0.9), (0.78, 0.0), (half, 0.0)])
        opens = line([(0.0, 0.0), (HOLDS - 0.02, 0.0), (0.47, 0.8), (0.67, 0.8), (0.79, 0.0), (half, 0.0)], True)
        late = {"index": 0.0, "middle": 0.013, "ring": 0.026, "little": 0.039, "thumb": 0.030}
        long = self.ropes_own() * (GOES * half * near) / LAID       # one length of the photograph goes by in half a loop

        def arm(now):
            t = now % half
            y = float(there(t)[0])
            s, v = way(y), fist(y)
            s["wrist"] = s["wrist"] + Vector((0.006 * sign, 0.0, 0.020)) * float(lifts(t)[0])
            held = {d: tuple(v[3 * i:3 * i + 3]) for i, d in enumerate(DIGITS)}
            free = {d: float(opens((t - late[d]) % half)[0]) for d in DIGITS}
            return {**s, "fingers": {**{d: tuple(a + (b - a) * free[d] for a, b in zip(held[d], SHAPES["open"][d])) for d in DIGITS}, "spread": 5.0 * free["ring"]}}

        def rope(now):
            front = (first + 0.085) * near + GOES * near * (half - now % half)
            return self.through((x, front, high), (x, front - long, high), thick)
        return arm, rope

    def _poise(self, side):
        """The arm that is held out for balance, with its tool: it rises and sinks as the feet are set one before the other."""
        T, sign = ABOUT["edge_right-loop"]["seconds"], 1.0 if side == ".R" else -1.0
        k = self.home[side]
        place = Vector((0.575, 0.465, 0.005)) if side == ".R" else Vector((-0.545, 0.500, -0.165))
        turn = k.turn if side == ".R" else Matrix.Rotation(math.radians(-30.0), 3, "Y") @ k.turn
        out = self.posed(side, place - turn @ self.in_hand(side, k.hold), turn, (k.shoulder.x + (0.05 if side == ".L" else 0.02) * sign, 0.05, k.shoulder.z + 0.03), (0.50 * sign, 0.15, -0.30), k.hold)

        def arm(now):
            a = math.tau * now / T
            up = sign * (0.75 * math.sin(a) + 0.35 * math.sin(2.0 * a + 0.7))
            s = {"wrist": out.wrist + Vector((-0.014 * sign * up, 0.005 * math.sin(2.0 * a), 0.042 * up)), "turn": Matrix.Rotation(math.radians(-6.0 * sign * up), 3, "Y") @ out.turn,
                 "shoulder": out.shoulder + Vector((0.0, 0.0, 0.016 * up)), "aim": out.aim, "hold": out.hold, "fingers": SHAPES[k.hold]}
            if side == ".R":
                place, strap = self.hangs(s, 0.0, 0.0, (2.6 * math.sin(a - 1.1) + 1.2 * math.sin(2.0 * a - 0.6), 1.5 * math.sin(2.0 * a + 0.4)))
                s["lantern"], s["strap"] = place, strap
            return s
        return arm

    def edge_right_loop(self):
        """The abyss at the right: that hand on the rope, the lantern on its strap; the hammer held out at the left."""
        T, (rail, rope), poise = ABOUT["edge_right-loop"]["seconds"], self._rail(".R"), self._poise(".L")
        swing = self.swinging(lambda now: self.forearm(rail(now % T))[1], T, 0.0, True)

        def at(now):
            r = rail(now % T)
            r["lantern"], strap = self.hangs(r, 0.0, 1.0, swing(now % T))
            return {".L": poise(now % T), ".R": r, "more": {**strap, **rope(now % T)}}
        return T, 0.0, at

    def edge_left_loop(self):
        """The abyss at the left: that hand on the rope, the hammer in the belt; the lantern held out at the right."""
        T, (rail, rope), poise = ABOUT["edge_left-loop"]["seconds"], self._rail(".L"), self._poise(".R")

        def at(now):
            r = poise(now % T)
            return {".L": {**rail(now % T), "held": BELT}, ".R": r, "more": {**r.pop("strap"), **rope(now % T)}}
        return T, 0.0, at

    def edge_bare_loop(self):
        """No rope at the abyss any more: both arms out, a tool in each hand. For either side."""
        T, left, right = ABOUT["edge_bare-loop"]["seconds"], self._poise(".L"), self._poise(".R")

        def at(now):
            r = right(now % T)
            return {".L": left(now % T), ".R": r, "more": r.pop("strap")}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- nothing in the right hand
    def _empty(self):
        """The empty right hand at rest: low at the right, half open, the wrist loose."""
        turn = palm(".R", (-0.16, 0.95, -0.22), (-0.70, 0.05, -0.70))
        return self.posed(".R", (0.542, 0.402, -0.232), turn, (0.066, 0.063, -0.002), (0.525, 0.133, -0.300), "lantern")

    RELAXED = mixed("rest", "handle", 0.16)

    def _loose(self, s, wire=None, share=1.0):
        """The strap when no lantern hangs from it: its end falls from the wrist."""
        spot = self.leaves(s)[0]
        return self.tail_to(s, spot + Vector((0.0, 0.0, -M.TAIL)), Vector((1.0, 0.0, 0.0)))

    def empty_loop(self):
        """The left hand and the breath of "idle-loop"; the right hand hangs open, and its fingers stir once."""
        T, _look, idle = self.idle_loop()
        k, hook = self._empty(), seen(M.HOOK, ABOUT["lantern_hang"]["look"])
        rise = {part: line([(0.0, 0.0), (peak, 1.0), (T, 0.0)], True) for part, peak in (("shoulder", 1.55), ("hand", 1.90), ("nod", 2.20))}
        stir = {d: line([(0.0, 0.0), (0.9 + 0.09 * i, 0.0), (1.7 + 0.09 * i, 1.0), (2.9 + 0.05 * i, 0.0), (T, 0.0)], True) for i, d in enumerate(("little", "ring", "middle", "index", "thumb"))}

        def at(now):
            state = idle(now)
            nod = Matrix.Rotation(math.radians(1.6 * float(rise["nod"](now)[0])), 3, "X")
            s = {"wrist": k.wrist + Vector((0.0, 0.0, 0.0050)) * float(rise["hand"](now)[0]), "turn": nod @ k.turn, "shoulder": k.shoulder + Vector((0.0, 0.0012, 0.0048)) * float(rise["shoulder"](now)[0]), "aim": k.aim, "hold": "lantern",
                 "fingers": {**{d: tuple(v + float(stir[d](now)[0]) * x for v, x in zip(self.RELAXED[d], (5.0, 7.0, 3.0))) for d in DIGITS}, "spread": self.RELAXED["spread"]}}
            s["lantern"] = (hook, plumb(ABOUT["lantern_hang"]["look"], 0.0))                       # it hangs on its pole
            return {".L": state[".L"], ".R": s, "more": self._loose(s)}
        return T, 0.0, at

    def lantern_hang(self):
        """As in arms_moves.py, but the hand comes away to where it rests from now on: the first pose of "empty-loop"."""
        look, hook, _near, ready, above, over, on, _away = self._hook_keys()
        T, FREE, THERE = ABOUT["lantern_hang"]["seconds"], 0.25, 0.42
        away = self._empty()
        way = self.way([(0.0, ready), (0.10, above), (0.16, over), (0.205, on), (FREE, on, None, 0.2), (T, away, 0.0)], {"shoulder": 0.0, "aim": 0.0, "turn": 0.0})
        fingers = grasp([(0.0, "lantern"), (0.19, "lantern"), (0.265, "open"), (0.36, "open"), (T, self.RELAXED)], ("index", "middle", "ring", "little", "thumb"), 0.006)
        goes = line([(0.0, 0.0), (FREE, 0.0), (THERE, 1.0), (T, 1.0)])

        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            (place, plain), strap = self.hangs(s, look, 0.0)
            if now > 0.205:                                        # it hangs on the hook and no longer in the hand
                share = float(goes(now)[0])
                rest = on.wrist + on.turn @ self.in_hand(".R", "lantern")
                place, plain = rest.lerp(hook, share), plumb(look, M.YAW * (1.0 - share))
                spot, falls = self.leaves(s)[0], soft((now - 0.205) / 0.16)                        # its strap has slipped off the wire and falls against the wrist
                end = (s["wrist"] + s["turn"] @ self.in_hand(".R", "lantern")).lerp(spot + Vector((0.0, 0.0, -M.TAIL)), falls) - spot
                along = (plain @ Vector((1.0, 0.0, 0.0))).lerp(Vector((1.0, 0.0, 0.0)), falls)
                strap = self.tail_to(s, spot + end.normalized() * (end.length + (M.TAIL - end.length) * falls), along, 1.0 - falls)
            s["lantern"] = (place, plain)
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, look, at

    # ---------------------------------------------------------------------------------------- the wedge in the floor
    def wedge_down(self, tell=False):
        """The blows of "wedge_drive", second by second, but straight down: the hammer comes up beside the head and falls."""
        look, T, NEAR = ABOUT["wedge_down"]["look"], ABOUT["wedge_down"]["seconds"], 0.55
        name = lambda s: s if tell else None
        ready = self._pin_keys()[1]
        at = lambda d, what: self.strikes(seen((WEDGE[0], WEDGE[1], WEDGE[2] - d), look) * NEAR, (0.02, 0.08, -1.0), (0.50, 0.86, 0.08), look, name(what), elbow=(-0.45, -0.3, -1.0))
        back = self.key(".L", seen((-0.190, 0.260, -0.400), look), axes((0.10, 0.93, 0.36), (-0.06, -0.36, 0.93), look), look, "hammer", tell=name("down back"))
        far = self.key(".L", seen((-0.225, 0.270, -0.305), look), axes((0.10, 0.84, 0.52), (-0.06, -0.52, 0.85), look), look, "hammer", tell=name("down far back"), bow=(0.0, -0.02, 0.05))
        keys, grip, gone = [(0.0, ready), (0.25, back)], [(0.0, "hammer"), (0.24, mixed("rest", "hammer", 0.86))], 0.0
        for n, step in enumerate(M.BLOWS):
            t, last = 0.5 * (n + 1), n == len(M.BLOWS) - 1
            keys.append((t, at(gone, "down %d" % n), 1.9, 0.5))
            grip += [(t - 0.06, "hammer"), (t, "hammer")]
            gone += step
            if not last:
                keys += [(t + 0.045, at(gone, "down %d in" % n), 0.4), (t + 0.070, at(gone, "")), (t + (0.31 if n == 4 else 0.27), far if n == 4 else back)]
                grip += [(t + 0.07, "hammer"), (t + 0.26, mixed("rest", "hammer", 0.86))]
        way = self.way(keys, {"shoulder": -0.03, "aim": -0.02})     # the face looks straight down when it meets the wedge: the wrist does not lag here
        return T, look, self.hammering(way, grasp(grip, ("little", "ring", "middle", "index", "thumb"), 0.006))


BELT = (Vector((-0.22, -0.30, -0.85)), axes((0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))      # the hammer is put away: behind and below the eye, in the belt


def moves(rig, only=None):
    """Writes these clips on the rig, one action each, after those of arms_moves.moves(). `only`: some of them."""
    import bpy
    M.equip(rig.users_collection[0], rig)
    made = Falls(rig)
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = FPS, 1.0
    for name in only or Falls.NAMES:
        M._write(rig, made, name)
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    return made


# ------------------------------------------------------------------------------------------------ pictures at night
# (clip, its moments), the eye (x, y, z), what it looks at. The bridge: section 3 has fallen, section 2 has lost its planks (make/look_night.py, GROUPS)
NIGHT = {"c": ("climb_back", (0.6, 2.1, 3.5, 4.8), (0.0, 15.0, 0.2), (0.0, 5.0, 0.2)),
         "k": ("knocked_down", (0.4, 0.2, 0.85, 1.3), (0.0, 11.6625, 0.6), (0.0, 30.0, 0.6)),
         "e": ("edge_right-loop", (0.1, 0.4, 0.55, 0.7), (2.5 - RAIL[0], 22.75, 1.6), (2.5 - RAIL[0], 40.0, 1.6)),
         "x": ("cross-loop", (0.1, 0.4, 0.6, 1.0), (0.0, 17.5, -0.8), (0.0, 5.0, -0.8)),
         "w": ("wedge_down", (0.45, 1.0, 1.75, 3.0), (-0.93, -1.144, 1.6), (-0.93, -2.144, 0.6)),      # the cracked slab of the landing: make/nests.py
         "h": ("empty-loop", (0.0, 1.9), (0.15, 10.7, 1.6), (0.15, 30.0, 1.6))}
# where the scene's own lamp goes, from the flame ("e": from the eye), in metres of the bridge: beside a plank it would light none of them, close under a rope it burns it white
LAMP = {"c": (0.0, 0.0, 0.22), "k": (0.0, 0.0, 0.22), "e": (-0.25, -0.15, 0.10), "x": (0.0, 0.0, -0.40), "w": (0.0, 0.0, 0.0)}
_view = ["c"]


def view():
    """For make/look_night.py: where the eye is for the picture that at_night() has just prepared."""
    _clip, _moments, eye, at = NIGHT[_view[0]]
    return eye[:2], at, None, eye[2]


def at_night(letter, k):
    """For make/look_night.py: the arms at a moment of a clip, before the player's eye. The flame of a lantern that lies stands upright in it, and the
    scene's own lamp goes with it (LAMP)."""
    import types
    import bpy
    import hands
    import night
    _view[0] = letter
    clip, moments, eye, _at = NIGHT[letter]
    scene, main = bpy.context.scene, night.ink.Night.one
    world = types.SimpleNamespace(scene=scene, eye=scene.camera)
    both = hands.take(world, "arms", clip, moments[k], right=None if letter == "h" else "lantern")
    world.held.mist["finer"] = 1080.0 / (getattr(sys.modules["__main__"], "WIDE", 1560) * 9 / 16)
    lamp, higher = main.lamps["lantern"], both.empty("light of the lantern")
    if letter == "h":                                              # it hangs on its pole (the scene's lamp "hung4")
        lamp["energy"], both.glow.hide_render = 0.0, True
    else:
        for item, kind, goal in ((higher, "COPY_LOCATION", world.eye if letter == "e" else world.held.lamps["flame"]), (lamp, "COPY_LOCATION", higher), (world.flame, "COPY_ROTATION", both.hold)):
            made = item.constraints.new(kind)
            made.target = goal
        higher.constraints[0].use_offset, higher.location = True, LAMP[letter]
    if letter in "xe":                                              # the rope in the fist is nearest to the lamp and burnt out to yellow: it takes half of the light
        for item in scene.objects:
            for slot in item.material_slots if item.name.startswith("haul_rope") else ():
                slot.material = slot.material.copy()
                tree = slot.material.node_tree
                for goal in [n.inputs["colour"] for n in tree.nodes if n.type == "GROUP" and "colour" in n.inputs]:
                    half = tree.nodes.new("ShaderNodeVectorMath")
                    half.operation, half.inputs[1].default_value = "MULTIPLY", (0.42, 0.42, 0.42)
                    if goal.is_linked:
                        tree.links.new(goal.links[0].from_socket, half.inputs[0])
                    else:
                        half.inputs[0].default_value = tuple(goal.default_value)[:3]
                    tree.links.new(half.outputs[0], goal)
                    print("rope in the fist: calmer")
    if letter == "w":
        import nests
        nests.awake("nest_slab", "shut", moments[k], wedge="wedge")          # the wedge in the slab's own crack; the slab that lay there is gone
    return world
