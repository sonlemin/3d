"""arms_moves.py: the moves of the warden's hands (packages/5_warden.md), on any arms with the skeleton of make/arms_base.py.

    import arms_moves
    arms_moves.moves(rig)                   # every clip, thirty pictures a second; before that equip(): the strap that ties the lantern
                                            # to the wrist, the ropes that are hauled, and their bones, if the rig has none yet

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/arms_moves.py -- arms_base
    # takes out/arms_base.glb, gives it both, and writes it again

Taken from real movements, looked at only (nothing of them is in the file):
  the blows          Eadweard Muybridge, Animal Locomotion (1887), plates 376 and 378, a man who strikes with a hammer, and 507, a carpenter at his bench:
                     the shoulder leads, the wrist comes last. https://commons.wikimedia.org/wiki/File:Animal_locomotion._Plate_376_(Boston_Public_Library).jpg
                     (the others: 378 and 507 in the place of 376)
  the haul           the hands of a sailor on a mooring line, https://commons.wikimedia.org/wiki/File:USS_Bunker_Hill_action_DVIDS260448.jpg
  the bell           "The Tocsin of Liberty", https://www.metmuseum.org/art/collection/search/659571, and the ringers by George Cruikshank in "Frank Fairlegh",
                     https://commons.wikimedia.org/wiki/File:Frank_Fairlegh,_or,_Scenes_from_the_life_of_a_private_pupil_(1875)_(14782750182).jpg
  the lashing        a clove hitch laid with one hand, in six pictures, https://commons.wikimedia.org/wiki/File:Elden_sarkan_ipe_tek_elle_tam_kaz%C4%B1k_ba%C4%9F%C4%B1_1.jpg (to 6)
The strap is closed as a falconer's is: its own end lies over it, held by a rolled leather button.

Everything is said in metres from the eye. The view is tilted by the "look" of a clip in assets.json; seen() turns a place of the
level world into that view. A clip is a function that gives the state of both arms at a second; no constraint, nothing to bake.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_base as A
import figure
import kit
import numpy as np
from mathutils import Matrix, Quaternion, Vector

FPS, SIDES, FINGERS = kit.FPS, (".L", ".R"), figure.FINGERS
DIGITS = FINGERS + ("thumb",)
ABOUT = kit.spec("arms")["animations"]                             # seconds, how far the view is tilted, what stands there
READY = 8 / 30.0                                                   # a "ready" is eight pictures long

# ------------------------------------------------------------------------------------------------ where things are: change a place here, and the hands find it
PIN = (0.0, 1.06, -1.40)                                           # the head of the trapdoor's pin
ROPES = ((-0.93, 0.995, -1.59), (0.93, 0.995, -1.59))              # where the trapdoor's two ropes come over the edge
PILES = ((1.45, 0.80, -1.58), (-1.45, 0.80, -1.58))                # where their slack comes down on the deck: that of the left rope at the right
BELL = (0.26, 0.57, 0.08)                                          # the bell's rope, and how high the hand takes it
RAIL, RAIL_FAR = (0.63, 0.62, -0.60), (0.63, 1.80, -0.60)          # the rail's rope: where the hand takes it, and to where it comes loose
HOOK = (0.0, 1.60, 0.70)                                           # the hook of a pole: there the lantern's wire hangs at the end of "lantern_hang"
EDGE = (0.0, 0.95, -1.60)                                          # the near edge of the plank that is pried up, or laid
WEDGE, DRIVEN = (0.0, 0.75, -0.80), 0.25                           # the thick end of the wedge before the first blow, and how far six blows drive it on
MOUTH = (0.18, 0.62, -0.76)                                        # the flask's mouth
SPOUT = -78.0                                                      # its spout comes from ahead and so many degrees from the right (minus: from the left)
RIG = (0.03, 1.00, -1.45)                                          # where a trap is tied together

# ------------------------------------------------------------------------------------------------ the things in the hands
HEAD, FACE = 0.2255, 0.070                                         # the hammer: how far its head is from the hand, how far its face stands out from the handle
BLADE = (0.015, -0.096, 0.194)                                     # the middle of its blade's edge, from the hand
BLOWS = (0.060, 0.050, 0.045, 0.035, 0.030, 0.030)                 # how far each of six blows drives the wedge on (DRIVEN in all)
YAW = -17.0                                                        # the lantern's turn about the upright, as it hangs from the hand
STRAP = 0.088                                                      # from the middle of the wrist to the lantern's wire, when it hangs from its strap
AGAINST = 6.5                                                      # degrees by which the bell's rope pushes the hanging lantern aside
UP_ARM = 0.030                                                     # so far up the forearm from the wrist is that middle
BAND, LEATHER = (0.020, 0.0078), 0.0024                            # the strap's band: how far up the forearm from the wrist its middle lies, half of its width; how thick it is
LEAVES, CLASP = 130.0, 300.0                                       # degrees round the wrist (0 the thumb's side, 90 the palm, 270 the back): where its tail leaves it for the lantern, and where its end is buttoned down
TAIL = 0.056                                                       # the tail as it is made, from the band to the lantern's wire
CARRY = ("hand.R", "twist.R", "forearm.R")                         # the bones that carry the skin there, and with it the band
TAIL_AT = (0.1726, 0.4027, -0.3719, -0.6645, 0.0263, -0.7468, 0.2915, -0.9111, -0.2915, 0.2198, 0.7802, 0.0)
                                                                   # where the tail leaves the band, which way, the way up the forearm, and the shares of CARRY: on the bare arms (equip() measures it)
HEEL = 0.036                                                       # so far the tail keeps from the middle of the hand, round the heel of the palm, while the lantern is held
WEIGHT = 0.19                                                      # so far below its wire is the lantern's middle


UPRIGHT = Matrix(((1.0, 0.0, 0.0, 0.0), (0.0, 0.0, -1.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)))      # a bone that points straight up, roll 0: what it carries stands as in its own file
OVER = Matrix.Diagonal((1.0, -1.0, -1.0))                          # the hammer turned over in the fist: its head below, its blade ahead


def tilt(look):
    return Matrix.Rotation(math.radians(-look), 3, "X")


def seen(place, look=0.0):
    """A place (or a way) of the level world, reckoned from the eye, in the view that is tilted by `look` degrees (down: minus)."""
    return tilt(look) @ Vector(place)


def axes(y, z, look=0.0):
    """The turn of a hand and of what it holds: y is where the fingers' roots point (and the hammer's face), z where the thumb's side points
    (and the hammer's head). Ways of the level world; z gives way until it is square to y."""
    y = Vector(y).normalized()
    x = y.cross(Vector(z)).normalized()
    return tilt(look) @ Matrix((x, y, x.cross(y))).transposed()


def plumb(look, yaw=YAW, lean=(0.0, 0.0)):
    """The turn of a lantern that hangs in the level world. `lean`: degrees its foot swings to the right and ahead."""
    return tilt(look) @ Matrix.Rotation(math.radians(lean[1]), 3, "X") @ Matrix.Rotation(math.radians(-lean[0]), 3, "Y") @ Matrix.Rotation(math.radians(yaw), 3, "Z")


# ------------------------------------------------------------------------------------------------ lines through keys
def clamp(v, low=0.0, high=1.0):
    return max(low, min(high, v))


def soft(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def line(keys, loop=False):
    """The way through (second, value[, arrive[, leave]]), as a function of the second. A key where it turns back is a rest, any other is passed
    without a stop. `arrive`, `leave`: the speed there, as a share of the mean speed of the stretch before and after it: 0 rests, 1 goes on
    evenly, 2 and more is a blow, or something that is let go."""
    t = [float(k[0]) for k in keys]
    v = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in keys])
    if len(t) == 1:
        return lambda now: v[0]
    step = np.diff(t)
    rise = np.diff(v, axis=0) / step[:, None]
    into, out = np.zeros_like(v), np.zeros_like(v)
    for i in range(len(t)):
        a, h0 = (rise[i - 1], step[i - 1]) if i else (rise[-1], step[-1])
        b, h1 = (rise[i], step[i]) if i < len(t) - 1 else (rise[0], step[0])
        if 0 < i < len(t) - 1 or loop:
            steady = (a * h0 + b * h1) / (h0 + h1)
            into[i] = np.where(a * b > 0.0, np.sign(steady) * np.minimum(np.abs(steady), 3.0 * np.minimum(np.abs(a), np.abs(b))), 0.0)
        out[i] = into[i]
        if len(keys[i]) > 2 and keys[i][2] is not None:
            into[i] = keys[i][2] * a
        if len(keys[i]) > 3 and keys[i][3] is not None:
            out[i] = keys[i][3] * b

    def at(now):
        if now <= t[0]:
            return v[0]
        if now >= t[-1]:
            return v[-1]
        k = max(i for i in range(len(t) - 1) if t[i] <= now)
        s = (now - t[k]) / step[k]
        return ((2 * s ** 3 - 3 * s ** 2 + 1) * v[k] + (s ** 3 - 2 * s ** 2 + s) * step[k] * out[k]
                + (3 * s ** 2 - 2 * s ** 3) * v[k + 1] + (s ** 3 - s ** 2) * step[k] * into[k + 1])
    return at


def turning(keys, loop=False):
    """The same for turns (3 x 3)."""
    base = keys[len(keys) // 2][1].to_quaternion()
    rows, last = [], None
    for key in keys:
        q = base.inverted() @ key[1].to_quaternion()
        if q.w < 0.0:
            q.negate()
        way = Vector((q.x, q.y, q.z))
        v = way.normalized() * 2.0 * math.atan2(way.length, q.w) if way.length > 1e-9 else Vector()
        if last is not None and v.length > 1e-6:
            other = v - v.normalized() * math.tau
            if (other - last).length < (v - last).length:
                v = other
        last = v
        rows.append((key[0], tuple(v), *key[2:]))
    way = line(rows, loop)

    def at(now):
        v = Vector(way(now))
        return (base @ Quaternion(v.normalized(), v.length)).to_matrix() if v.length > 1e-9 else base.to_matrix()
    return at


def shifted(keys, by):
    """The same keys, but what lies between the first and the last comes `by` seconds later (minus: sooner). The ends stay."""
    if not by or len(keys) < 2:
        return list(keys)
    start, end = keys[0][0], keys[-1][0]
    inner = [(clamp(k[0] + by, start + 0.02, end - 0.02), *k[1:]) for k in keys[1:-1]]
    if by > 0.0:
        return [(start, keys[0][1]), (start + by, *keys[0][1:]), *[k for k in inner if k[0] > start + by + 0.01], keys[-1]]
    return [keys[0], *[k for k in inner if k[0] < end + by - 0.01], (end + by, *keys[-1][1:]), (end, keys[-1][1])]


# ------------------------------------------------------------------------------------------------ one arm as plain geometry
def frame_of(way, side_on):
    x, z = way.normalized(), side_on.normalized()
    return Matrix((x, z.cross(x), z)).transposed()


def past(value, low, high, soft_):
    """0 inside a range, then it grows."""
    out = max(low - value, value - high, 0.0) / soft_
    return out * out


class Arm:
    """Where an elbow comes to lie, and what a pose asks of the joints."""
    KNOWN = {}

    def __init__(self, poser, side):
        self.side, self.right = side, side == ".R"
        a, b, c = (poser.head[k + side] for k in ("arm", "forearm", "hand"))
        self.upper, self.fore, self.home, self.axis = (b - a).length, (c - b).length, a.copy(), (c - b).normalized()
        hinge = (c - a).cross(b - a)
        self.was_upper, self.was_fore = frame_of(b - a, hinge).inverted(), frame_of(c - b, hinge).inverted()
        self.hand = poser.rest["hand" + side]

    def bent(self, start, wrist, toward):
        """(elbow, wrist as far as the arm reaches, turn of the upper arm, turn of the forearm)"""
        way = wrist - start
        long = clamp(way.length, abs(self.upper - self.fore) * 1.01, (self.upper + self.fore) * 0.9995)
        way = way.normalized()
        toward = (toward - way * toward.dot(way)).normalized()
        cosine = (self.upper ** 2 + long ** 2 - self.fore ** 2) / (2.0 * self.upper * long)
        elbow = start + way * (self.upper * cosine) + toward * (self.upper * math.sqrt(max(0.0, 1.0 - cosine * cosine)))
        end, side_on = start + way * long, way.cross(toward)
        return elbow, end, frame_of(elbow - start, side_on) @ self.was_upper, frame_of(end - elbow, side_on) @ self.was_fore

    def turned(self, fore, hand):
        q = (fore.inverted() @ hand).to_quaternion()
        return (2.0 * math.atan2(Vector((q.x, q.y, q.z)).dot(self.axis), q.w) + math.pi) % math.tau - math.pi

    def asks(self, start, wrist, toward, hand):
        """(reach as a share of the arm, elbow bent, wrist turned (plus: palm up), bent to the palm, bent toward the little finger), degrees; and the elbow."""
        elbow, end, _upper, fore = self.bent(start, wrist, toward)
        b, now = (end - elbow).normalized(), hand @ self.hand
        palm, thumb = now.col[2], now.col[0] * (1.0 if self.right else -1.0)
        return ((wrist - start).length / (self.upper + self.fore), math.degrees((elbow - start).angle(end - elbow)), math.degrees(self.turned(fore, hand)) * (1 if self.right else -1),
                -math.degrees(math.asin(clamp(b.dot(palm), -1.0, 1.0))), math.degrees(math.asin(clamp(b.dot(thumb), -1.0, 1.0))), elbow)

    @staticmethod
    def crook_seen(start, elbow, wrist, bend):
        """A crook that is bent sharply and lies in the picture looks like a cut-off arm: the skins of upper arm and forearm go through each other there."""
        inner = elbow + ((start - elbow).normalized() + (wrist - elbow).normalized()).normalized() * 0.045
        most = 0.0
        for spot in (elbow, inner):
            if spot.y > 0.05:
                col, row = 640.0 + spot.x / spot.y * 469.2, 360.0 - spot.z / spot.y * 469.2
                most = max(most, clamp((770.0 - row) / 60.0) * clamp((col + 20.0) / 60.0) * clamp((1300.0 - col) / 60.0))
        return most * past(bend, 0.0, 62.0, 9.0)

    def cost(self, start, wrist, toward, hand, up, give, free):
        reach, bend, turned, palm, little, elbow = self.asks(start, wrist, toward, hand)
        out = (palm / 55.0) ** 2 + ((little - 6.0) / 24.0) ** 2 + (turned / 95.0) ** 2 + past(palm, -45.0, 40.0, 10.0) + past(little, -14.0, 30.0, 6.0) + past(turned, -85.0, 55.0, 12.0)
        out += past(bend, 22.0, 125.0, 12.0) + 40.0 * past(reach, 0.0, 0.955, 0.05) + self.crook_seen(start, elbow, wrist, bend)
        out += 0.5 * past((elbow - start).dot(up), -9.0, -0.07, 0.10)                          # an elbow hangs
        out += 0.8 * past((elbow.x - start.x) * (-1.0 if self.right else 1.0), -9.0, 0.03, 0.05)      # and does not go through the ribs
        return out + sum((s / f) ** 2 for s, f in zip(give, free))

    def easy(self, hand, wrist, base, look=0.0, free=(0.05, 0.09, 0.05), elbow=None):
        """The shoulder (moved from its rest by at least `base`) and the way the elbow points that ask least of the joints. `free`: how gladly
        the shoulder moves. `elbow`: a way (of the level world) it is wanted to point to."""
        memory = (self.side, tuple(round(v, 4) for row in hand for v in row), tuple(round(v, 4) for v in wrist), tuple(round(v, 4) for v in base), round(look, 2), free, elbow)
        if memory in Arm.KNOWN:
            cost, give, toward = Arm.KNOWN[memory]
            return cost, Vector(give), Vector(toward)
        up, want = seen((0.0, 0.0, 1.0), look), seen(elbow, look).normalized() if elbow else None

        def value(v):
            start = self.home + base + Vector(v[:3])
            way = (wrist - start).normalized()
            x = way.cross(up).normalized()
            toward = x * math.cos(v[3]) + x.cross(way) * math.sin(v[3])
            cost = self.cost(start, wrist, toward, hand, up, v[:3], free)
            return cost + (3.0 * (1.0 - toward.dot((want - way * want.dot(way)).normalized())) if want is not None else 0.0), toward
        first = sorted((value((0.0, 0.0, 0.0, math.radians(d)))[0], d) for d in range(0, 360, 15))
        starts = [first[0][1]] + [d for _c, d in first[1:] if min(abs(d - first[0][1]), 360 - abs(d - first[0][1])) > 50][:1]
        best = None
        for degrees in starts:
            guess, step = [0.0, 0.0, 0.0, math.radians(degrees)], [0.03, 0.03, 0.03, 0.25]
            now = value(guess)[0]
            for _round in range(22):
                for k in range(4):
                    for sign in (1.0, -1.0):
                        other = list(guess)
                        other[k] += sign * step[k]
                        there = value(other)[0]
                        if there < now:
                            guess, now = other, there
                            break
                    else:
                        step[k] *= 0.6
            if best is None or now < best[0]:
                best = (now, guess)
        toward = value(best[1])[1]
        Arm.KNOWN[memory] = (best[0], tuple(best[1][:3]), tuple(toward))
        return best[0], Vector(best[1][:3]), toward


class Key:
    """One arm at one moment: the wrist, the turn of the hand, the shoulder (moved from its rest), the way its elbow points, and what it holds."""

    def __init__(self, side, wrist, turn, shoulder, aim, hold="hammer"):
        self.side, self.wrist, self.turn, self.shoulder, self.aim, self.hold = side, Vector(wrist), turn, Vector(shoulder), Vector(aim), hold


# ------------------------------------------------------------------------------------------------ the shapes of a hand: degrees at the three joints of each finger, away from its rest
def shape(index, middle, ring, little, thumb, spread=0.0):
    return {"index": index, "middle": middle, "ring": ring, "little": little, "thumb": thumb, "spread": spread}


SHAPES = {name: {**{d: hold[d] for d in DIGITS}, "spread": 0.0} for name, hold in A.HOLDS.items()}
SHAPES["rest"] = shape(*[(0.0, 0.0, 0.0)] * 5)
SHAPES["open"] = shape((-12.0, -20.0, -8.0), (-10.0, -22.0, -8.0), (-12.0, -22.0, -8.0), (-14.0, -20.0, -8.0), (-6.0, -14.0, -10.0), 9.0)      # wide open, to take something thick
SHIFTS = {name: hold.get("shift", (0.0, 0.0, 0.0)) for name, hold in A.HOLDS.items()}


def mixed(a, b, share):
    a, b = (SHAPES[s] if isinstance(s, str) else s for s in (a, b))
    return {k: tuple(x + (y - x) * share for x, y in zip(a[k], b[k])) if k != "spread" else a[k] + (b[k] - a[k]) * share for k in a}


SHAPES["loose"] = mixed("open", "handle", 0.45)                    # round the rope, but it runs through


def grasp(keys, order=DIGITS, every=0.02, loop=False):
    """How a hand opens and closes: keys (second, shape[, arrive[, leave]]). Each finger of `order` does it `every` seconds after the one before it."""
    ways, of = {}, lambda s: SHAPES[s] if isinstance(s, str) else s
    for number, digit in enumerate(order):
        ways[digit] = line(shifted([(k[0], of(k[1])[digit], *k[2:]) for k in keys], number * every), loop)
    spread = line([(k[0], of(k[1])["spread"]) for k in keys], loop)
    return lambda now: {**{d: tuple(ways[d](now)) for d in order}, "spread": float(spread(now)[0])}


# ------------------------------------------------------------------------------------------------ the two hands
HOME = {**A.IDLE, "pin grip.R": (0.582, 0.545, -0.030)}            # the first pose of "idle-loop": every "ready" starts here


class Hands:
    """The skeleton as plain numbers, and what every clip needs."""

    def __init__(self, rig):
        self.poser = A.Poser(rig)
        self.poser.bones = [b for b in self.poser.bones if b.name[-2:] in SIDES and b.name[:-2] in A.UP]
        self.names, self.head, self.rest, self.parent = [b.name for b in self.poser.bones], self.poser.head, self.poser.rest, self.poser.parent
        self.arm = {side: Arm(self.poser, side) for side in SIDES}
        turn, place = self.poser.solve(HOME)
        self.tail = [float(v) for v in rig.get("tail", None) or TAIL_AT]
        self.home = {side: Key(side, place["hand" + side], turn["hand" + side], HOME["shoulder" + side], HOME["aim elbow" + side], hold) for side, hold in ((".L", "hammer"), (".R", "lantern"))}
        self.lantern_home = (place["grip.R"], turn["grip.R"])
        turn, place = self.poser.solve(A.READ)
        self.read = self.opened(Key(".L", place["hand.L"], turn["hand.L"], A.READ["shoulder.L"], A.READ["aim elbow.L"], "hammer"), 64.0)

    def opened(self, k, bend):
        """The same arm with its elbow bent by only `bend` degrees: elbow, forearm and hand stay where they are, the shoulder goes back."""
        arm = self.arm[k.side]
        start = arm.home + k.shoulder
        elbow, end = arm.bent(start, k.wrist, k.aim)[:2]
        fore, upper = (end - elbow).normalized(), (elbow - start).normalized()
        upper = Quaternion(upper.cross(fore).normalized(), upper.angle(fore) - math.radians(bend)) @ upper
        start = elbow - upper * arm.upper
        way = (end - start).normalized()
        toward = elbow - start
        return Key(k.side, k.wrist, k.turn, start - arm.home, (toward - way * toward.dot(way)).normalized(), k.hold)

    def leaning(self, look):
        return Vector(A.leaning(look))

    def in_hand(self, side, hold):
        """From the wrist to the middle of the held thing, with the hand at rest."""
        shift = self.rest["hand" + side] @ Vector(A.Poser._in_hand(side, {"shift grip" + side: SHIFTS[hold]}))
        return self.head["grip" + side] + shift - self.head["hand" + side]

    def key(self, side, place, turn, look, hold="hammer", free=(0.05, 0.09, 0.05), elbow=None, tell=None, by_wrist=False, bow=(0.0, 0.0, 0.0)):
        """An arm whose hand holds something at `place` (in the view), turned by `turn`: shoulder and elbow as they are easiest. `bow`: how far the
        body carries the shoulder along (level world)."""
        wrist = Vector(place) if by_wrist else Vector(place) - turn @ self.in_hand(side, hold)
        arm, base = self.arm[side], self.leaning(look) + seen(bow, look)
        cost, give, aim = arm.easy(turn, wrist, base, look, free, elbow)
        if tell:
            reach, bend, turned, palm, little, elbow_ = arm.asks(arm.home + base + give, wrist, aim, turn)
            print("%-16s %s %5.2f: reach %.2f, elbow %.0f, palm up %.0f, to the palm %.0f, to the little finger %.0f; shoulder +(%.2f %.2f %.2f), elbow (%.2f %.2f %.2f), wrist (%.2f %.2f %.2f)" % (
                tell, side, cost, reach, bend, turned, palm, little, *give, *elbow_, *wrist))
        return Key(side, wrist, turn, base + give, aim, hold)

    def way(self, keys, lead=None, by_grip=False, loop=False):
        """How an arm goes through keys (second, Key[, arrive[, leave]]). `lead`: seconds by which a part goes after the others (minus: before):
        "shoulder", "aim", "turn", "wrist"."""
        lead = {"shoulder": 0.0, "aim": 0.0, "turn": 0.0, "wrist": 0.0, **(lead or {})}
        side = keys[0][1].side
        spot = lambda k: k.wrist + k.turn @ self.in_hand(side, k.hold) if by_grip else k.wrist
        wrist = line(shifted([(t, tuple(spot(k)), *more) for t, k, *more in keys], lead["wrist"]), loop)
        turn = turning(shifted([(t, k.turn, *more) for t, k, *more in keys], lead["turn"]), loop)
        calm = lambda more: tuple(None if m is None else min(m, 1.6) for m in more)              # a shoulder does not strike
        shoulder = line(shifted([(t, tuple(k.shoulder), *calm(more)) for t, k, *more in keys], lead["shoulder"]), loop)
        aim = line(shifted([(t, tuple(k.aim), *calm(more)) for t, k, *more in keys], lead["aim"]), loop)
        hold = line([(t, tuple(self.in_hand(side, k.hold))) for t, k, *_more in keys], loop)

        def at(now):
            turned, spot_ = turn(now), Vector(wrist(now))
            return {"wrist": spot_ - turned @ Vector(hold(now)) if by_grip else spot_, "turn": turned, "shoulder": Vector(shoulder(now)), "aim": Vector(aim(now)), "hold": keys[0][1].hold}
        return at

    def still(self, side):
        """An arm in the first pose of "idle-loop"."""
        k = self.home[side]
        return {"wrist": k.wrist, "turn": k.turn, "shoulder": k.shoulder, "aim": k.aim, "fingers": SHAPES[k.hold], "hold": k.hold, **({"lantern": self.lantern_home} if side == ".R" else {})}

    # ---------------------------------------------------------------------------------------- the lantern
    def hangs(self, s, look, share=1.0, lean=(0.0, 0.0)):
        """The lantern of a right arm's state `s`: `share` 0 is in the fingers, 1 is dropped, hanging from the strap round the wrist. `lean`: degrees
        that it swings to the right and ahead. Gives (place, turn) of its wire, and the two bones of the strap: round the wrist, and at the wire."""
        way, anchor = self.forearm(s)
        anchor = anchor + way * UP_ARM * (1.0 - share) * 0.8
        held = s["wrist"] + s["turn"] @ self.in_hand(".R", "lantern")
        first, last = held - anchor, plumb(look, 0.0, lean) @ Vector((0.0, 0.0, -STRAP))
        turn = first.normalized().rotation_difference(last.normalized())
        place = anchor + Quaternion(turn.axis, turn.angle * share) @ first.normalized() * (first.length + (STRAP - first.length) * share)
        lies = plumb(look, YAW, lean)
        return (place, lies), self.tail_to(s, place, lies @ Vector((1.0, 0.0, 0.0)), 1.0 - soft(share))

    def leaves(self, s):
        """Where the strap's tail leaves the band in a right arm's state `s`, carried as the skin is, and the way up the forearm there."""
        arm = self.arm[".R"]
        elbow, end, _upper, fore = arm.bent(arm.home + s["shoulder"], s["wrist"], s["aim"])
        twist = fore @ Matrix.Rotation(arm.turned(fore, s["turn"]) * A.HALF_TURN, 3, arm.axis)
        spot, up = Vector(), Vector()
        for bone, share, turn, place in zip(CARRY, self.tail[9:], (s["turn"], twist, fore), (end, elbow + fore @ (self.head["twist.R"] - self.head["forearm.R"]), elbow)):
            spot += (place + turn @ (Vector(self.tail[:3]) - self.head[bone])) * share
            up += turn @ Vector(self.tail[6:9]) * share
        return spot, up

    def tail_to(self, s, wire, along, loose=0.0):
        """The two bones of the strap's tail in a right arm's state `s`: its middle, and its end round the lantern's `wire`, which runs `along`.
        `loose`: 1 while the lantern is in the hand: then it goes round the heel of the palm."""
        spot, up = self.leaves(s)
        middle = (spot + wire) / 2.0
        if loose > 0.0:
            palm = (s["turn"] @ self.rest["hand.R"]).col[2]
            middle += palm * max(0.0, HEEL - (middle - s["wrist"]).dot(palm)) * loose
        along = along if along.dot(up) > 0.0 else -along
        out = {}
        for bone, place, y, x, long in (("strap.R", middle, wire - spot, up + along, (wire - spot).length / TAIL), ("wire.R", wire, wire - middle, along, 1.0)):
            y = y.normalized()
            x = (x - y * x.dot(y)).normalized()
            out[bone] = Matrix.Translation(place) @ Matrix((x, y, x.cross(y))).transposed().to_4x4() @ Matrix.Diagonal((1.0, long, 1.0, 1.0))
        return out

    def forearm(self, s):
        """(the way of a right arm's forearm, the place on it from which the hanging lantern is reckoned)"""
        arm = self.arm[".R"]
        way = (s["wrist"] - arm.bent(arm.home + s["shoulder"], s["wrist"], s["aim"])[0]).normalized()
        return way, s["wrist"] - way * UP_ARM

    def swinging(self, spot, T, look, loop=False, long=0.33, damped=0.25, much=0.24):
        """How the lantern swings while what it hangs from goes along `spot` (a function of the second, in the view) for `T` seconds: a function that
        gives degrees to the right and ahead. It hangs plumb and still at both ends. `loop`: `spot` goes round and round. `much`: 1 is a pendulum
        left alone; a strap is stiff, and the light must not dance."""
        n, level = round(T * 240), tilt(look).transposed()
        dt = T / n
        way = np.array([level @ Vector(spot(k * dt)) for k in range(n + 1)])[:, :2]
        around = np.concatenate([way[-13:-1], way, way[1:13]]) if loop else np.concatenate([np.repeat(way[:1], 12, 0), way, np.repeat(way[-1:], 12, 0)])
        around = np.stack([np.convolve(around[:, k], np.ones(9) / 9.0, "same") for k in range(2)], 1)
        push = (around[14:-10] - 2.0 * around[12:-12] + around[10:-14]) / (2.0 * dt) ** 2
        lean, speed, w = np.zeros(2), np.zeros(2), math.sqrt(9.81 / long)
        for _again in range(8 if loop else 1):
            rows = [(lean.copy(), speed.copy())]
            for k in range(n):
                speed = speed + (-push[k] / long - w * w * np.sin(lean) - 2.0 * damped * w * speed) * dt
                lean = lean + speed * dt
                rows.append((lean.copy(), speed.copy()))
        u = np.linspace(0.0, 1.0, n + 1)[:, None]
        rest = ((2 * u ** 3 - 3 * u ** 2 + 1) * rows[0][0] + (u ** 3 - 2 * u ** 2 + u) * T * rows[0][1] + (3 * u ** 2 - 2 * u ** 3) * rows[-1][0] + (u ** 3 - u ** 2) * T * rows[-1][1])
        out = np.degrees(np.array([r[0] for r in rows]) - rest) * much

        def at(now):
            f = clamp(now / T) * n
            k = min(n - 1, int(f))
            return tuple(out[k] + (out[k + 1] - out[k]) * (f - k))
        return at

    # ---------------------------------------------------------------------------------------- from a state to the bones
    def bones(self, state):
        """{bone: its matrix in the view} for {".L": ..., ".R": ..., "more": {bone: matrix}}."""
        turn, place, out = {}, {}, {}
        for side in SIDES:
            arm, s = self.arm[side], state[side]
            start = arm.home + s["shoulder"]
            elbow, end, upper, fore = arm.bent(start, s["wrist"], s["aim"])
            hand = s["turn"]
            for bone, t, p in (("arm", upper, start), ("forearm", fore, elbow), ("hand", hand, end)):
                turn[bone + side], place[bone + side] = t, p
            turn["twist" + side] = fore @ Matrix.Rotation(arm.turned(fore, hand) * A.HALF_TURN, 3, arm.axis)
            place["twist" + side] = elbow + fore @ (self.head["twist" + side] - self.head["forearm" + side])
            if "lantern" in s or "held" in s:
                place["grip" + side], turn["grip" + side] = s.get("lantern") or s["held"]
            else:
                place["grip" + side], turn["grip" + side] = end + hand @ self.in_hand(side, s["hold"]), s.get("thing", hand)
            own = s["fingers"]
            bends = self.poser._fingers(side, {"curl hand" + side: (0.0, 0.0, own["spread"]), **{"curl " + d + side: own[d] for d in DIGITS}})
            for name in self.names:
                if name in bends:
                    up = self.parent[name]
                    turn[name] = turn[up] @ bends[name]
                    place[name] = place[up] + turn[up] @ (self.head[name] - self.head[up])
        for name in self.names:
            out[name] = Matrix.Translation(place[name]) @ (turn[name] @ self.rest[name]).to_4x4()
        out.update(state.get("more", {}))
        return out

    def asks(self, state):
        """{side: what the pose asks of the arm, and how far the hand stays short of where it should be}"""
        out = {}
        for side in SIDES:
            s, arm = state[side], self.arm[side]
            start = arm.home + s["shoulder"]
            out[side] = (*arm.asks(start, s["wrist"], s["aim"], s["turn"])[:5], (arm.bent(start, s["wrist"], s["aim"])[1] - s["wrist"]).length)
        return out


# ------------------------------------------------------------------------------------------------ the strap of the lantern and the hauled rope
HIDDEN = 0.001                                                     # what is not shown shrinks to a grain inside the hand
THICK = (0.0088, 0.0135)                                           # half of the hauled rope's thickness: in the fist, where two share it, and at the edge
IN_FIST = 0.047                                                    # so far to each side of the fist's middle the ropes are held straight
CLOSER = 0.22                                                      # at rest the rope is drawn in to this share of its length, so that it lies in the model's box
ROPE = ("fist", "near", "mid", "far", "slack", "end")              # the bones of one rope: in the hand, the leg to the edge, the tail to the deck
MORE = ["strap.R", "wire.R", "load"] + ["haul_%s%s" % (part, side) for side in SIDES for part in ROPE]
PARTS = {"wrist_strap": "leather", "haul_rope": "rope", "haul_rope_right": "rope"}


def along(way, was, turn=None):
    """The turn whose y looks along `way`, brought there from the turn `was` by the shortest way."""
    now = (turn or Matrix.Identity(3)) @ was
    return now.col[1].normalized().rotation_difference(way.normalized()).to_matrix() @ now


class Rope:
    """The two ropes in the hauling fist. The left one comes in on the thumb's side and hangs out behind on the other, the right one the other way
    round: they cross in the fist. Each leg and each tail is a curve with three points, and each point is a bone, so the game can lead the far
    ends to where its own ropes come over the edge."""

    def __init__(self, hands, look, first):
        """`first`: (middle of the fist, its turn) at the first picture of the haul: the ropes are made for that."""
        self.look, self.hands = look, hands
        self.far = [seen(p, look) for p in ROPES]
        self.floor = [seen(p, look) for p in PILES]
        self.rest = {}
        for name, matrix in self.at(*first, sag=0.0, first=True).items():
            self.rest[name] = matrix
        for name, matrix in self.rest.items():
            fist = self.rest["haul_fist" + name[-2:]].translation
            if not name.startswith(("haul_fist", "haul_near")):
                matrix.translation = fist + (matrix.translation - fist) * CLOSER

    def edge(self, fist, turn, side):
        """Where a rope goes out of the fist: the left rope's leg on the thumb's side."""
        return fist + turn @ Vector((0.0, 0.0, IN_FIST if side == ".L" else -IN_FIST))

    def at(self, fist, turn, sag=0.0, swing=(Vector(), Vector()), first=False, far=None, floor=None, only=SIDES, hang=(0.34, 0.80), look=None):
        """{bone: matrix}. `sag`: metres that the legs hang through; `swing`: how far each tail is behind (view); `far`, `floor`: other places for the
        ends of legs and tails (view, one for each side); `only`: the ropes that are shown (one alone is made as thick as the fist is wide);
        `hang`: how the tail leaves the fist, outward and down."""
        down, out = seen((0.0, 0.0, -1.0), self.look if look is None else look), {}
        alone = len(only) == 1
        for k, side in enumerate(SIDES):
            if side not in only:
                out.update({name: Matrix.Translation(fist) @ Matrix.Scale(HIDDEN, 4) for name in ("haul_%s%s" % (part, side) for part in ROPE)})
                continue
            near, end = self.edge(fist, turn, side), (far or self.far)[k]
            mid = (near + end) / 2.0 + down * sag * 2.0
            back = self.edge(fist, turn, ".R" if side == ".L" else ".L")
            tail = (floor or self.floor)[k]
            slack = back + (back - fist).normalized() * hang[0] + down * hang[1] + swing[k]          # it hangs deep and comes in flat over the deck
            out["haul_fist" + side] = Matrix.Translation(fist) @ turn.to_4x4() @ (Matrix.Translation((0.0, -0.006, 0.0)) @ Matrix.Diagonal((1.45, 1.45, 1.0, 1.0)) if alone else Matrix.Identity(4))
            for part, spot, way in (("near", near, mid - near), ("mid", mid, end - near), ("far", end, end - mid), ("slack", slack, tail - back), ("end", tail, tail - slack)):
                name = "haul_" + part + side
                was = Matrix.Identity(3) if first else self.rest[name].to_3x3()
                out[name] = Matrix.Translation(spot) @ along(way, was).to_4x4()
        return out

    def hidden(self, spot):
        """All of it as a grain at `spot`."""
        return {name: Matrix.Translation(spot) @ Matrix.Scale(HIDDEN, 4) for name in self.rest}

    def mesh(self, side, sides=7, rows=22, tail_rows=12, metres=1.0, ground=(0.0, 1.0)):
        """(points, faces, uvs of the faces' corners, {bone: weights}) of one rope at rest: a pipe along the leg, through the fist and down the tail."""
        r, other = self.rest, ".R" if side == ".L" else ".L"
        point = lambda name: r[name].translation
        hand = r["haul_fist" + side]
        way = hand.to_3x3().col[2] * (1.0 if side == ".L" else -1.0)                         # out of the fist, along the leg
        fist, near = hand.translation, point("haul_near" + side)
        back = fist - way * IN_FIST
        stations = []                                                                              # (place, way, half thickness, {bone: share}, metres along)
        curve = lambda a, b, c, s: a * (1 - s) ** 2 + b * 2 * s * (1 - s) + c * s * s
        ran = 0.0
        full = self.at(fist, hand.to_3x3())
        true = lambda name: full[name].translation
        # the leg, from the edge to the fist
        for k in range(rows + 1):
            s = 1.0 - (k / rows) ** 0.85
            spot, real = curve(near, point("haul_mid" + side), point("haul_far" + side), s), curve(near, true("haul_mid" + side), true("haul_far" + side), s)
            shares = {"haul_near" + side: (1 - s) ** 2, "haul_mid" + side: 2 * s * (1 - s), "haul_far" + side: s * s}
            thick = THICK[0] + (THICK[1] - THICK[0]) * soft(s * 1.6)
            stations.append((spot, (near - point("haul_far" + side)), thick, shares, real))
        # round into the fist, through it, and out
        lift = hand.to_3x3().col[0]
        for k, t in enumerate(np.linspace(IN_FIST * 0.82, -IN_FIST * 0.82, 7)):
            turn_ = math.pi * (0.5 + t / IN_FIST * 0.55) + (0.0 if side == ".L" else math.pi)
            off = (lift * math.cos(turn_) + hand.to_3x3().col[1] * math.sin(turn_)) * THICK[0] * 0.92
            shares = {"haul_fist" + side: 1.0} if k else {"haul_fist" + side: 0.8, "haul_near" + side: 0.2}
            stations.append((fist + way * t + off, -way, THICK[0], shares, fist + way * t + off))
        for k in range(1, tail_rows + 1):
            s = k / tail_rows
            spot, real = curve(back, point("haul_slack" + side), point("haul_end" + side), s), curve(back, true("haul_slack" + side), true("haul_end" + side), s)
            shares = {"haul_fist" + side: (1 - s) ** 2, "haul_slack" + side: 2 * s * (1 - s), "haul_end" + side: s * s}
            thick = THICK[0] + (THICK[1] - THICK[0]) * soft(s * 1.4)
            stations.append((spot, None, thick, shares, real))
        points, weights, faces, uvs, runs = [], {}, [], [], [0.0]
        for a, b in zip(stations, stations[1:]):
            runs.append(runs[-1] + (b[4] - a[4]).length)
        ways = []
        for k, st in enumerate(stations):
            a, b = stations[max(k - 1, 0)][0], stations[min(k + 1, len(stations) - 1)][0]
            ways.append((b - a).normalized())
        side_on = ways[0].orthogonal().normalized()
        for k, (spot, _way, thick, shares, _real) in enumerate(stations):
            side_on = (side_on - ways[k] * side_on.dot(ways[k])).normalized()
            over = ways[k].cross(side_on)
            for i in range(sides):
                a = math.tau * i / sides
                points.append(tuple(spot + (side_on * math.cos(a) + over * math.sin(a)) * thick))
                for bone, share in shares.items():
                    if share > 1e-4:
                        weights.setdefault(bone, {})[len(points) - 1] = share
        low, high = ground
        v = lambda i: (low + (high - low) * i / sides) * metres
        for k in range(len(stations) - 1):
            back_ = int(runs[k] / metres) * metres                                                # after each length of the photograph it starts anew: nobody sees it, and the
            u, w = runs[k] - back_, runs[k + 1] - back_                                           # finish (tools/dress.py) lays short pieces on a sheet, not one strip of 3.3 m
            for i in range(sides):
                a, b, c, d = k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i
                for tri, uv in (((a, b, c), ((u, v(i)), (u, v(i + 1)), (w, v(i + 1)))), ((a, c, d), ((u, v(i)), (w, v(i + 1)), (w, v(i))))):
                    faces.append(tri)
                    uvs.append(uv)
        for k, first in ((0, True), (len(stations) - 1, False)):                               # both ends are cut off square
            ring = [k * sides + i for i in range(sides)]
            for i in range(1, sides - 1):
                tri = (ring[0], ring[i], ring[i + 1])
                faces.append(tri[::-1] if first else tri)
                uvs.append(tuple((runs[k] + 0.012 * math.cos(math.tau * j / sides), v(sides / 2) + 0.012 * math.sin(math.tau * j / sides)) for j in ((i + 1, i, 0) if first else (0, i, i + 1))))
        return points, faces, uvs, weights


def laid_round(skin, at, up, thumb, palm, steps=24):
    """What the band lies on: for `steps` places round the wrist, at the band's two edges, how far the skin (and what is wrapped close round it) stands out
    from the forearm's middle line, and the shares of CARRY there. `skin`: (points, faces, shares of CARRY of each point) at rest."""
    points, faces, shares = skin
    a, b, c = (points[faces[:, k]] for k in range(3))
    near = np.linalg.norm((a + b + c) / 3.0 - (at + up * BAND[0]), axis=1) < 0.09
    faces, a, b, c = faces[near], a[near], b[near], c[near]
    e, g = b - a, c - a
    reach, carry = np.zeros((steps, 3)), np.zeros((steps, 3, len(CARRY)))
    for k in range(steps):
        turn = math.tau * k / steps
        way = thumb * math.cos(turn) + palm * math.sin(turn)
        h = np.cross(way, g)
        flat = (e * h).sum(1)
        flat = np.where(np.abs(flat) < 1e-14, np.inf, flat)
        for i in range(3):
            off = at + up * (BAND[0] + BAND[1] * (i - 1)) - a
            u = (off * h).sum(1) / flat
            q = np.cross(off, e)
            v, far = (way * q).sum(1) / flat, (g * q).sum(1) / flat
            hit = np.flatnonzero((u > -1e-6) & (v > -1e-6) & (u + v < 1.0 + 1e-6) & (far > 0.008) & (far < 0.075))
            hit = hit[far[hit] < far[hit].min() + 0.006]                                            # not the wide end of a sleeve
            f = hit[far[hit].argmax()]
            reach[k, i] = far[f]
            own = shares[faces[f, 0]] * (1.0 - u[f] - v[f]) + shares[faces[f, 1]] * u[f] + shares[faces[f, 2]] * v[f]
            carry[k, i] = own / own.sum()
    lift = np.maximum(0.0, reach[:, 1] - (reach[:, 0] + reach[:, 2]) / 2.0)                         # leather lies straight across: on the highest place
    edge = np.stack([reach[:, 0] + lift, reach[:, 2] + lift], 1) + 0.0010
    real = edge.copy()
    for _again in range(3):                                                                         # and goes straight over hollows
        edge = np.maximum(edge, (np.roll(edge, 1, 0) + np.roll(edge, -1, 0)) / 2.0)
    edge = np.maximum(real, (np.roll(edge, 1, 0) + 2.0 * edge + np.roll(edge, -1, 0)) / 4.0)
    carry = np.stack([carry[:, 0], carry[:, 2]], 1)
    carry = (np.roll(carry, 1, 0) + 2.0 * carry + np.roll(carry, -1, 0)) / 4.0
    return edge, carry


def strap_mesh(skin, head, rest):
    """The leather strap on the right wrist, laid on the `skin` of these very arms: a band that is carried by the bones that carry the skin under it, so that
    no bend of the wrist comes through it; its end lies over it, held by a rolled leather button, as a falconer's strap is closed; and from its palm side a
    tail, the strap laid double, that goes round the lantern's wire. Gives (points, faces, uvs, {bone: {point: share}}), the places of the tail's two
    bones at rest, and TAIL_AT."""
    at, up = np.array(head["hand.R"]), np.array((head["forearm.R"] - head["hand.R"]).normalized())
    hand = np.array(rest["hand.R"])
    thumb = hand[:, 0] - up * (hand[:, 0] @ up)
    thumb /= np.linalg.norm(thumb)
    palm = np.cross(up, thumb) * np.sign(np.cross(up, thumb) @ hand[:, 2])
    edge, carry = laid_round(skin, at, up, thumb, palm)
    steps, h, bones = len(edge), BAND[1], CARRY + ("strap.R", "wire.R")
    points, faces, uvs, shares = [], [], [], []

    def ring(degrees, across):
        """(a place on what lies under the band, the way out from it, the shares there); `across`: -1 the edge at the hand, 1 the other"""
        k, u = divmod(degrees / 360.0 * steps, 1.0)
        i, j, v = int(k) % steps, (int(k) + 1) % steps, (across + 1.0) / 2.0
        mix = lambda t: (t[i, 0] * (1 - v) + t[i, 1] * v) * (1 - u) + (t[j, 0] * (1 - v) + t[j, 1] * v) * u
        way = thumb * math.cos(math.radians(degrees)) + palm * math.sin(math.radians(degrees))
        return at + up * (BAND[0] + h * across) + way * mix(edge), way, mix(carry)

    def strip(rows, run):
        """A strip out of rows of four points, closed at both ends. `run`: how far along the strap each row is (for the leather's picture)."""
        first = len(points)
        for row in rows:
            for spot, share in row:
                points.append(tuple(float(v) for v in spot))
                shares.append(share)
        flip = np.cross(np.array(rows[0][1][0]) - rows[0][0][0], np.array(rows[0][2][0]) - rows[0][1][0]) @ (np.mean([p for p, _s in rows[1]], 0) - np.mean([p for p, _s in rows[0]], 0)) > 0.0
        side = [0.0]
        for i in range(4):
            side.append(side[-1] + float(np.linalg.norm(np.array(rows[0][(i + 1) % 4][0]) - rows[0][i][0])))
        def face(corners, places):
            faces.append(tuple(corners[::-1]) if flip else tuple(corners))
            uvs.append(tuple(places[::-1]) if flip else tuple(places))
        for k in range(len(rows) - 1):
            for i in range(4):
                a, b, c, d = (first + 4 * k + i, first + 4 * k + (i + 1) % 4, first + 4 * k + 4 + (i + 1) % 4, first + 4 * k + 4 + i)
                pa, pb, pc, pd = (run[k], side[i]), (run[k], side[i + 1]), (run[k + 1], side[i + 1]), (run[k + 1], side[i])
                face((a, c, b), (pa, pc, pb))
                face((a, d, c), (pa, pd, pc))
        for k, turned in ((0, False), (len(rows) - 1, True)):
            q = [first + 4 * k + i for i in range(4)]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                face(tri[::-1] if turned else tri, ((run[k], 0.0), (run[k] + 0.002, 0.0), (run[k] + 0.002, 0.002)))

    whole = lambda share: (*share, 0.0, 0.0)
    over, gap = 46.0, LEATHER + 0.0003                                                              # so far its end lies over its beginning
    turns = [CLASP - over / 2 + (360.0 + over) * k / 28.0 for k in range(29)]
    rows, run = [], []
    for k, degrees in enumerate(turns):
        up_by = gap * soft((degrees - turns[0] - 330.0) / 28.0)
        narrow = (1.0, 0.86, 0.42)[max(0, k - 26)]
        row = []
        for across, thick in ((-1, 0.0), (1, 0.0), (1, LEATHER), (-1, LEATHER)):
            spot, way, share = ring(degrees, across * narrow * (0.90 if thick else 1.0))              # its outer edge is worn round
            row.append((spot + way * (up_by + thick), whole(share)))
        rows.append(row)
        run.append(math.radians(degrees - turns[0]) * float(edge.mean()))
    strip(rows, run)
    spot, way, share = ring(CLASP, 0.0)                                                             # the button: the end of a strap, rolled up, across the band
    along, long, thick = np.cross(up, way), 0.0052, 0.0031
    first, many = len(points), 7
    for end in (-1, 1):
        for k in range(many):
            t = math.tau * k / many
            points.append(tuple(float(v) for v in spot + way * (gap + LEATHER + thick * 0.72 * (1.0 + math.cos(t)) - 0.0004) + along * thick * math.sin(t) + up * long * end))
            shares.append(whole(share))
    for k in range(many):
        a, b, c, d = first + k, first + (k + 1) % many, first + many + (k + 1) % many, first + many + k
        u0, u1 = 0.0028 * k, 0.0028 * (k + 1)
        faces += [(a, b, c), (a, c, d)]
        uvs += [((u0, 0.0), (u1, 0.0), (u1, 2 * long)), ((u0, 0.0), (u1, 2 * long), (u0, 2 * long))]
    for end in (0, 1):
        for k in range(1, many - 1):
            tri = (first + many * end, first + many * end + k, first + many * end + k + 1)
            faces.append(tri if end else tri[::-1])
            uvs.append(((0.0, 0.0), (0.004, 0.0), (0.004, 0.004)))

    foot, out, share = ring(LEAVES, 0.0)                                                            # the tail: down on one side, round the wire, up on the other
    foot = foot + out * (LEATHER - 0.0004)
    side, wire = np.cross(up, out), 0.0034
    rows, run, path = [], [0.0], []
    for t, off in ((0.0, 0.0072), (0.10, 0.0028), (0.24, 0.0014), (0.45, 0.0013), (0.68, 0.0014), (0.88, 0.0022)):
        path.append((t, off))
    path = path + [(1.0 + wire / TAIL * math.sin(a), wire * math.cos(a)) for a in np.linspace(0.15, math.pi - 0.15, 5)] + [(t, -off) for t, off in path[::-1]]
    middle = [foot + out * (TAIL * t) + side * off for t, off in path]
    for k, (t, off) in enumerate(path):
        a, b = middle[max(0, k - 1)], middle[min(len(path) - 1, k + 1)]
        way = (b - a) / np.linalg.norm(b - a)
        face_out = np.cross(up, way)
        face_out = face_out if (face_out @ (side * off + out * max(0.0, t - 0.97) * 9.0)) > 0.0 else -face_out
        wide, u = 0.0066 - 0.0021 * soft((t - 0.45) / 0.45), clamp(t)
        mixed = (*(v * (1.0 - u) ** 2 for v in share), 2.0 * u * (1.0 - u), u * u)
        rows.append([(middle[k] + up * wide * across + face_out * thick, mixed) for across, thick in ((-1, 0.0), (1, 0.0), (1, 0.0020), (-1, 0.0020))])
        if k:
            run.append(run[-1] + float(np.linalg.norm(middle[k] - middle[k - 1])))
    strip(rows, run)
    turn = Matrix([list(row) for row in np.stack([up, out, np.cross(up, out)], 1)])
    places = {bone: Matrix.Translation(Vector([float(v) for v in foot + out * TAIL * t])) @ turn.to_4x4() for bone, t in (("strap.R", 0.5), ("wire.R", 1.0))}
    weights = {bone: {i: float(share[k]) for i, share in enumerate(shares) if share[k] > 1e-4} for k, bone in enumerate(bones)}
    return (points, faces, uvs, weights), places, [float(v) for v in (*foot, *out, *up, *share)]


# ------------------------------------------------------------------------------------------------ the clips
class Moves(Hands):
    """Every clip: a method that gives (seconds, look, the state at a second)."""

    def __init__(self, rig):
        super().__init__(rig)
        self._haul_keys()
        self.rope = Rope(self, ABOUT["rope_haul"]["look"], self.fist_at(0.0))

    NAMES = ["idle-loop", "hammer_ready", "hammer_strike", "haul_ready", "rope_haul", "bell_ready", "bell_pull",
             "shutter", "let_go_left", "let_go_right", "cannot_left", "cannot_right", "forearm_raise", "forearm_ink", "rope_ready", "rope_strip", "plank_pry", "wedge_drive",
             "lantern_ready", "lantern_hang", "plank_ready", "plank_lay", "flask_ready", "flask_fill", "tool_ready", "build"]

    def clip(self, name):
        seconds, look, at = getattr(self, name.replace("-", "_"))()

        def whole(now):
            state = at(now)
            more = state.setdefault("more", {})
            right = state[".R"]
            if "lantern" not in right:
                right["lantern"], strap = self.hangs(right, look, 0.0)
                more.update(strap)
            if "strap.R" not in more:
                more.update(self.tail_to(right, right["lantern"][0], right["lantern"][1] @ Vector((1.0, 0.0, 0.0)), 1.0))
            if "haul_fist.R" not in more:
                more.update(self.rope.hidden(right["wrist"] + right["turn"] @ self.in_hand(".R", "handle")))
            more["load"] = (more["load"] if "load" in more else Matrix.Translation(right["wrist"]) @ Matrix.Scale(HIDDEN, 4)) @ UPRIGHT
            return state
        return seconds, look, whole

    # ---------------------------------------------------------------------------------------- both hands at rest
    def idle_loop(self):
        """One slow breath of 5 mm. The shoulders rise with it, the hands come after, the lantern last."""
        T = ABOUT["idle-loop"]["seconds"]
        left, right = self.home[".L"], self.home[".R"]
        rise = {part: line([(0.0, 0.0), (peak, 1.0), (T, 0.0)], True) for part, peak in (("shoulder", 1.55), ("left", 1.75), ("right", 1.85), ("nod", 2.15))}
        press = line([(0.0, 0.0), (2.2, 0.0), (2.75, 1.0), (3.5, 0.0), (T, 0.0)], True)

        def at(now):
            up = Vector((0.0, 0.0, 1.0))
            nod = Matrix.Rotation(math.radians(0.9 * rise["nod"](now)[0]), 3, "X") @ Matrix.Rotation(math.radians(0.5 * math.sin(math.tau * now / T)), 3, "Y")
            sway = 0.75 * math.sin(2.0 * math.tau * now / T), 0.45 * math.sin(math.tau * now / T)
            hammer = SHAPES["hammer"]
            hammer = {**hammer, "index": tuple(v - 5.0 * press(now)[0] * s for v, s in zip(hammer["index"], (0.6, 1.0, 0.6)))}
            state = {".L": {"wrist": left.wrist + up * 0.0046 * rise["left"](now)[0], "turn": nod @ left.turn, "shoulder": left.shoulder + Vector((0.0, 0.0012, 0.0048)) * rise["shoulder"](now)[0],
                            "aim": left.aim, "hold": "hammer", "fingers": hammer},
                     ".R": {"wrist": right.wrist + up * 0.0042 * rise["right"](now)[0], "turn": right.turn, "shoulder": right.shoulder + Vector((0.0, 0.0012, 0.0048)) * rise["shoulder"](now)[0],
                            "aim": right.aim, "hold": "lantern", "fingers": SHAPES["lantern"]}}
            place = self.hangs(state[".R"], 0.0, 0.0)[0][0]
            state[".R"]["lantern"] = (place, plumb(0.0, YAW, sway))
            return state
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- the pin
    def strikes(self, place, face, handle, look, tell=None, **more):
        """The left arm when the hammer's face lies at `place` (view), looks along `face`, and its handle runs along `handle` (level world)."""
        turn = axes(face, handle, look)
        return self.key(".L", Vector(place) - turn @ Vector((0.0, FACE, HEAD)), turn, look, "hammer", tell=tell, **more)

    def _pin_keys(self, tell=False):
        look = ABOUT["hammer_strike"]["look"]
        name = lambda s: s if tell else None
        pin, hit = seen(PIN, look), seen((PIN[0] + 0.012, PIN[1] - 0.03, PIN[2] - 0.09), look)      # it has begun to go down when the picture is drawn
        blow = self.strikes(hit * 0.47, (0.05, 0.16, -0.98), (0.42, 0.88, 0.15), look, name("blow"), elbow=(-0.45, -0.3, -1.0))
        ready = self.strikes(pin * 0.44 + seen((-0.030, -0.02, 0.080), look), (0.10, 0.42, -0.90), (0.40, 0.80, 0.42), look, name("ready"), elbow=(-0.45, -0.3, -1.0))
        top = self.key(".L", seen((-0.200, 0.255, -0.450), look), axes((0.10, 0.93, 0.36), (-0.10, -0.36, 0.93), look), look, "hammer", tell=name("top"))
        return look, ready, top, blow

    def hammer_ready(self):
        look, ready, _top, _blow = self._pin_keys()
        way = self.way([(0.0, self.home[".L"]), (READY, ready)], {"shoulder": -0.04, "aim": -0.03, "turn": 0.035})
        return READY, look, lambda now: {".L": {**way(now), "fingers": SHAPES["hammer"]}, ".R": self.still(".R")}

    def hammer_strike(self):
        look, ready, top, blow = self._pin_keys()
        T = ABOUT["hammer_strike"]["seconds"]
        way = self.way([(0.0, ready), (0.285, top), (T, blow, 1.9)], {"shoulder": -0.03, "aim": -0.02, "turn": 0.035})
        grip = grasp([(0.0, "hammer"), (0.24, mixed("rest", "hammer", 0.86)), (T - 0.06, "hammer"), (T, "hammer")], ("little", "ring", "middle", "index", "thumb"), 0.008)
        return T, look, lambda now: {".L": {**way(now), "fingers": grip(now)}, ".R": self.still(".R")}

    # ---------------------------------------------------------------------------------------- hauling
    PULL = 0.75                                                    # seconds; the rope comes in from 0.10 to 0.50 of it

    def _haul_keys(self, tell=False):
        look = ABOUT["rope_haul"]["look"]
        name = lambda s: s if tell else None
        haul = lambda place, y, z, what, **more: self.key(".R", seen(place, look), axes(y, z, look), look, "handle", tell=name(what), **more)
        self.far = haul((0.110, 0.420, -0.730), (-0.02, 0.68, -0.73), (-1.0, 0.0, -0.06), "far", bow=(0.0, 0.05, -0.05), elbow=(1.0, -0.1, -0.35))
        self.near = haul((0.170, 0.225, -0.350), (-0.22, 0.95, -0.20), (-0.97, -0.20, -0.06), "near")
        self.last = haul((0.185, 0.190, -0.320), (-0.22, 0.95, -0.12), (-0.97, -0.20, -0.06), "last", bow=(0.0, -0.03, 0.01))
        return look

    def fist_at(self, now):
        k = self.far
        return k.wrist + k.turn @ self.in_hand(".R", "handle"), k.turn

    def rope_haul(self):
        look, T, P = self._haul_keys(), ABOUT["rope_haul"]["seconds"], self.PULL
        far, near, last = self.far, self.near, self.last
        lead = {"shoulder": -0.05, "aim": -0.03, "turn": 0.025}
        draw = self.way([(0.0, far), (0.10, far), (0.50, near), (0.52, near)], lead, True)
        throw = self.way([(0.52, near), (0.54, near), (0.71, far), (P, far)], {"shoulder": 0.045, "aim": 0.05, "turn": -0.01}, True)      # the hand goes first, the shoulder follows it
        pull = lambda now: draw(now) if now < 0.52 else throw(now)
        end = self.way([(0.0, far), (0.10, far), (0.50, last), (P, last)], lead, True)
        fingers = grasp([(0.0, mixed("loose", "handle", 0.35)), (0.08, "handle"), (0.50, "handle"), (0.58, "loose"), (0.70, "loose"), (P, mixed("loose", "handle", 0.35))], ("index", "middle", "thumb", "ring", "little"), 0.012)
        shut = grasp([(0.0, mixed("loose", "handle", 0.35)), (0.08, "handle"), (P, "handle")], ("index", "middle", "thumb", "ring", "little"), 0.012)
        sag = line([(0.0, 0.055), (0.10, 0.0), (0.50, 0.0), (0.62, 0.075), (P, 0.055)])
        sag_end = line([(0.0, 0.055), (0.10, 0.0), (0.52, 0.0), (0.62, 0.022), (P, 0.018)])
        whole = lambda now: (pull if now < 7 * P else end)(now - P * min(7, int(now / P + 1e-9)))
        swing = self.swinging(lambda now: self.forearm(pull(now))[1], P, look, True)
        swing_end = self.swinging(lambda now: self.forearm(end(now))[1], P, look)

        def at(now):
            k = min(7, int(now / P + 1e-9))
            t, final = now - P * k, k == 7
            s = {**whole(now), "fingers": (shut if final else fingers)(t)}
            s["lantern"], strap = self.hangs(s, look, 1.0, (swing_end if final else swing)(t))
            fist = s["wrist"] + s["turn"] @ self.in_hand(".R", "handle")
            return {".L": self.still(".L"), ".R": s, "more": {**strap, **self.rope.at(fist, s["turn"], float((sag_end if final else sag)(t)[0]))}}
        return T, look, at

    def haul_ready(self):
        """Not in the table: from the first pose of "idle-loop" to the first pose of "rope_haul". The lantern drops to the strap, the hand takes the ropes."""
        look = ABOUT["rope_haul"]["look"]
        T, _look, at = self._drops(self.far, look, mixed("loose", "handle", 0.35), READY)
        sag = line([(0.0, 0.30), (0.16, 0.30), (T, 0.055, 0.6)])

        def whole(now):
            state = at(now)
            if now > 0.16:                                                                         # the ropes come up from the deck with the hand
                s = state[".R"]
                state["more"].update(self.rope.at(s["wrist"] + s["turn"] @ self.in_hand(".R", "handle"), s["turn"], float(sag(now)[0])))
            return state
        return T, look, whole

    def _drops(self, end, look, last, T, tilt_too=True):
        """The right hand lets the lantern down to its strap and goes to `end`, its fingers open on the way and end as `last`."""
        way = self.way([(0.0, self.home[".R"]), (T, end)], {"shoulder": 0.03, "aim": 0.0, "turn": 0.0, "wrist": 0.01})
        fingers = grasp([(0.0, "lantern"), (0.45 * T, "open"), (T, last)], ("index", "middle", "ring", "little", "thumb"), 0.012)
        fall = line([(0.0, 0.0), (0.15 * T, 0.0), (0.85 * T, 1.0, 0.5), (T, 1.0)])

        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            s["lantern"], strap = self.hangs(s, look * soft(now / T) if tilt_too else look, float(fall(now)[0]))
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, look, at

    # ---------------------------------------------------------------------------------------- the bell
    def _bell_keys(self, tell=False):
        name = lambda s: s if tell else None
        x, y, z = BELL
        at = lambda up, face, thumb, what, off=(0.0, 0.0, 0.0): self.key(".R", (x + off[0], y + off[1], z + up + off[2]), axes(face, thumb), 0.0, "handle", tell=name(what), elbow=(1.0, 0.0, -0.35))
        top = at(0.0, (-0.42, 0.82, 0.38), (-0.10, -0.40, 0.91), "bell top")
        low = at(-0.35, (-0.42, 0.90, -0.08), (0.0, 0.05, 1.0), "bell low")
        ready = at(0.0, (-0.42, 0.82, 0.38), (-0.10, -0.40, 0.91), "bell ready", (0.022, -0.030, 0.0))
        return ready, top, low

    def bell_ready(self):
        ready, _top, _low = self._bell_keys()
        return self._drops(ready, 0.0, mixed("open", "handle", 0.12), READY)

    def bell_pull(self):
        ready, top, low = self._bell_keys()
        T, HAS, DOWN, FREE, DRAWN = ABOUT["bell_pull"]["seconds"], 0.12, 0.50, 0.95, 0.35

        def drawn(t):
            """The same curve as hand() in make/look_bell.py."""
            if t <= HAS:
                return 0.0
            if t < DOWN:
                u = ((t - HAS) / (DOWN - HAS)) ** 1.8
                return u * u * (3.0 - 2.0 * u)
            u = min(1.0, (t - DOWN) / (FREE - DOWN))
            return 2.0 * u ** 3 - 3.0 * u * u + 1.0
        # the hand's turn, the shoulder and the elbow go with how far the rope is drawn; the hand itself stays on the rope
        between = self.way([(0.0, top), (1.0, low)], None, True)
        takes = line([(0.0, 0.0), (0.10, 1.0), (0.93, 1.0), (T, 0.0)])
        fingers = grasp([(0.0, mixed("open", "handle", 0.12)), (0.10, "handle"), (0.82, "handle"), (T, mixed("open", "handle", 0.12))], ("index", "middle", "thumb", "ring", "little"), 0.010)
        off = ready.wrist - top.wrist

        def arm(now):
            lead = {part: drawn(clamp(now + by, 0.0, T)) for part, by in (("wrist", 0.0), ("shoulder", 0.03), ("aim", 0.03), ("turn", -0.03))}
            turn, has = between(lead["turn"])["turn"], float(takes(now)[0])
            grip = Vector((BELL[0], BELL[1], BELL[2] - DRAWN * lead["wrist"]))
            wrist = grip - turn @ self.in_hand(".R", "handle") + off * (1.0 - has)
            return {"wrist": wrist, "turn": turn, "shoulder": ready.shoulder.lerp(between(lead["shoulder"])["shoulder"], has), "aim": ready.aim.lerp(between(lead["aim"])["aim"], has), "hold": "handle"}

        swing = self.swinging(lambda now: self.forearm(arm(now))[1], T, 0.0)

        def at(now):
            s = {**arm(now), "fingers": fingers(now)}
            right, ahead = swing(now)                             # the rope's loose end hangs just where the lantern would: it leans against it
            s["lantern"], strap = self.hangs(s, 0.0, 1.0, (right + AGAINST * float(takes(now)[0]), ahead))
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- what the short moves share
    def busy(self, arm, fingers, T, look, more=None, loop=False, much=0.24):
        """A clip of the right hand while the lantern hangs from its strap. `arm`, `fingers`: functions of the second; `more(now, state)`: other bones."""
        swing = self.swinging(lambda now: self.forearm(arm(now))[1], T, look, loop, much=much)

        def at(now):
            s = {**arm(now), "fingers": fingers(now)}
            s["lantern"], strap = self.hangs(s, look, 1.0, swing(now))
            return {".L": self.still(".L"), ".R": s, "more": {**strap, **(more(now, s) if more else {})}}
        return at

    def hammering(self, arm, fingers=None, thing=None):
        """A clip of the left hand. `thing(now, state)`: the turn of the hammer when it does not go with the hand."""
        def at(now):
            s = {**arm(now), "fingers": fingers(now) if fingers else SHAPES["hammer"]}
            if thing:
                s["thing"] = thing(now, s)
            return {".L": s, ".R": self.still(".R")}
        return at

    # ---------------------------------------------------------------------------------------- the forearm with the names
    def forearm_raise(self):
        """As one looks at a watch: the elbow goes out first, the forearm comes up across the view, and only then its inner side turns to the eye."""
        T = ABOUT["forearm_raise"]["seconds"]
        way = self.way([(0.0, self.home[".L"]), (T, self.read)], {"shoulder": -0.06, "aim": -0.07, "wrist": -0.02, "turn": 0.05})
        grip = grasp([(0.0, "hammer"), (0.6 * T, mixed("rest", "hammer", 0.93)), (T, "hammer")], ("little", "ring", "middle", "index", "thumb"), 0.01)
        return T, 0.0, self.hammering(way, grip)

    def forearm_ink(self):
        """Held there while a name appears: the arm gets heavy, is lifted again, and trembles a little (0.8 mm, about five times a second). It begins and ends quite still."""
        T, k = ABOUT["forearm_ink"]["seconds"], self.read
        sink = line([(0.0, 0.0), (1.15, 1.0), (1.55, 0.25), (T, 0.0)])
        tight = line([(0.0, 0.0), (0.45, 1.0), (1.60, 1.0), (T, 0.0)])

        def arm(now):
            still = math.sin(math.pi * now / T) ** 2
            shiver = 0.0008 * still * (math.sin(math.tau * 5.0 * now) + 0.45 * math.sin(math.tau * 7.5 * now + 1.0))
            lean = Matrix.Rotation(math.radians(0.35 * still * math.sin(math.tau * 5.0 * now + 0.8)), 3, "Y") @ Matrix.Rotation(math.radians(-0.9 * float(sink(now)[0])), 3, "Y")
            return {"wrist": k.wrist + Vector((0.0, 0.0, shiver - 0.0022 * float(sink(now)[0]))), "turn": lean @ k.turn, "shoulder": k.shoulder, "aim": k.aim, "hold": "hammer"}

        def grip(now):
            much = float(tight(now)[0])
            return {d: (tuple(v + much * x for v, x in zip(SHAPES["hammer"][d], (2.0, 2.0, 1.0))) if d != "thumb" else SHAPES["hammer"][d]) if d != "spread" else 0.0 for d in SHAPES["hammer"]}
        return T, 0.0, self.hammering(arm, grip)

    # ---------------------------------------------------------------------------------------- the lantern's shutter
    def shutter(self):
        """The thumb comes off the fist, stands up, and flicks down; hand and lantern nod."""
        T, k = ABOUT["shutter"]["seconds"], self.home[".R"]
        up = {**SHAPES["lantern"], "thumb": (2.0, -30.0, -6.0)}
        down = {**SHAPES["lantern"], "thumb": (50.0, -4.0, 26.0)}
        fingers = grasp([(0.0, "lantern"), (0.10, up, 0.4, 0.2), (0.17, down, 1.8), (0.21, down), (T, "lantern")], DIGITS, 0.0)
        dip = line([(0.0, 0.0), (0.09, 0.4), (0.18, -1.0), (T, 0.0)])

        def at(now):
            much = float(dip(now)[0])
            s = {"wrist": k.wrist + Vector((0.0, 0.0, 0.004 * much)), "turn": Matrix.Rotation(math.radians(2.0 * much), 3, "X") @ k.turn, "shoulder": k.shoulder, "aim": k.aim, "hold": "lantern", "fingers": fingers(now)}
            nod = float(dip(max(0.0, now - 0.03))[0]) * (1.0 - soft((now - T + 0.06) / 0.06))
            place, strap = self.hangs(s, 0.0, 0.0)
            s["lantern"] = (place[0], plumb(0.0, YAW, (0.0, 1.4 * nod)))
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- broken off, and not possible
    def let_go_left(self):
        """From somewhere in front: the grip loosens, the head sinks away, the arm falls back and closes on the handle again."""
        T = ABOUT["let_go_left"]["seconds"]
        from_ = self.key(".L", (-0.175, 0.500, -0.155), axes((0.10, 0.80, -0.55), (0.15, 0.55, 0.80)), 0.0, "hammer")
        way = self.way([(0.0, from_), (0.04, from_), (T, self.home[".L"])], {"shoulder": 0.02, "aim": 0.0, "turn": 0.0})
        slack = grasp([(0.0, "hammer"), (0.07, mixed("rest", "hammer", 0.62)), (0.17, mixed("rest", "hammer", 0.70)), (T, "hammer")], ("index", "thumb", "middle", "ring", "little"), 0.008)
        nod = line([(0.0, 0.0), (0.09, 26.0), (0.20, 12.0), (T, 0.0)])
        return T, 0.0, self.hammering(way, slack, lambda now, s: s["turn"] @ Matrix.Rotation(math.radians(-float(nod(now)[0])), 3, "X"))

    def let_go_right(self):
        """The hand flies open, falls back, and takes the lantern's wire again on the way."""
        T = ABOUT["let_go_right"]["seconds"]
        from_ = self.key(".R", (0.215, 0.540, -0.190), axes((-0.20, 0.95, -0.22), (-0.92, -0.15, 0.36)), 0.0, "handle")
        way = self.way([(0.0, from_), (0.05, from_), (T, self.home[".R"])], {"shoulder": 0.02, "aim": 0.0, "turn": 0.0})
        fingers = grasp([(0.0, "handle"), (0.08, "open"), (0.17, mixed("open", "lantern", 0.2)), (T, "lantern")], ("index", "middle", "ring", "little", "thumb"), 0.008)
        up = line([(0.0, 1.0), (0.10, 1.0), (T - 0.03, 0.0), (T, 0.0)])

        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            s["lantern"], strap = self.hangs(s, 0.0, float(up(now)[0]))
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, 0.0, at

    def cannot_left(self):
        """The hammer goes out, stops short, and its head sinks."""
        T = ABOUT["cannot_left"]["seconds"]
        out = self.key(".L", (-0.160, 0.585, -0.150), axes((0.18, 0.96, -0.20), (0.20, 0.20, 0.96)), 0.0, "hammer")
        back = self.key(".L", (-0.172, 0.560, -0.158), axes((0.18, 0.97, -0.10), (0.20, 0.10, 0.97)), 0.0, "hammer")
        low = self.key(".L", (-0.190, 0.545, -0.175), axes((0.18, 0.80, -0.56), (0.20, 0.55, 0.80)), 0.0, "hammer")
        way = self.way([(0.0, self.home[".L"]), (0.18, out, 0.5, 0.2), (0.245, back), (0.42, low), (T, self.home[".L"])], {"shoulder": 0.02, "aim": 0.0, "turn": 0.01})
        grip = grasp([(0.0, "hammer"), (0.18, "hammer"), (0.34, mixed("rest", "hammer", 0.66)), (0.46, mixed("rest", "hammer", 0.72)), (T, "hammer")], ("index", "thumb", "middle", "ring", "little"), 0.012)
        sinks = line([(0.0, 0.0), (0.20, 0.0), (0.40, 38.0), (0.46, 34.0), (T, 0.0)])
        return T, 0.0, self.hammering(way, grip, lambda now, s: s["turn"] @ Matrix.Rotation(math.radians(-float(sinks(now)[0])), 3, "X"))

    def cannot_right(self):
        """The hand lets the lantern down, reaches, stops short, turns up empty, and comes back to the wire."""
        T = ABOUT["cannot_right"]["seconds"]
        reach = lambda place, y, z: self.key(".R", place, axes(y, z), 0.0, "handle")
        out = reach((0.225, 0.635, -0.050), (-0.22, 0.96, 0.08), (-0.45, -0.05, 0.89))
        back = reach((0.245, 0.600, -0.055), (-0.22, 0.95, 0.16), (-0.25, -0.05, 0.96))
        empty = reach((0.262, 0.585, -0.078), (-0.20, 0.94, 0.22), (0.62, 0.05, 0.78))
        way = self.way([(0.0, self.home[".R"]), (0.19, out, 0.5, 0.2), (0.25, back), (0.40, empty), (T, self.home[".R"])], {"shoulder": 0.02, "aim": 0.0, "turn": 0.0})
        wide = shape((-16.0, -20.0, -8.0), (-6.0, -18.0, -6.0), (0.0, -14.0, -4.0), (6.0, -8.0, -2.0), (-14.0, -18.0, -12.0), 10.0)
        fingers = grasp([(0.0, "lantern"), (0.12, "open"), (0.20, mixed("open", "handle", 0.25)), (0.36, wide), (0.44, wide), (T, "lantern")], ("index", "middle", "ring", "little", "thumb"), 0.012)
        fall = line([(0.0, 0.0), (0.03, 0.0), (0.17, 1.0), (0.42, 1.0), (T - 0.03, 0.0), (T, 0.0)])
        swing = self.swinging(lambda now: self.forearm(way(now))[1], T, 0.0, much=0.2)

        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            share = float(fall(now)[0])
            s["lantern"], strap = self.hangs(s, 0.0, share, tuple(v * share for v in swing(now)))
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, 0.0, at

    # ---------------------------------------------------------------------------------------- the rope of a rail
    def _rail_keys(self, tell=False):
        look = ABOUT["rope_strip"]["look"]
        name = lambda s: s if tell else None
        grab = lambda place, y, z, what, **more: self.key(".R", seen(place, look), axes(y, z, look), look, "handle", tell=name(what), **more)
        near = Vector(RAIL) * 0.80
        ready = grab(near + Vector((0.022, -0.020, 0.030)), (0.30, 0.86, -0.41), (-0.35, 0.40, 0.85), "rail ready")
        grip = grab(near, (0.34, 0.80, -0.50), (-0.30, 0.45, 0.84), "rail grip")
        chest = grab((0.285, 0.360, -0.285), (-0.25, 0.93, -0.27), (-0.40, 0.18, 0.90), "rail chest")
        free = grab((0.345, 0.325, -0.200), (-0.30, 0.94, -0.02), (-0.45, 0.02, 0.89), "rail free", bow=(0.02, -0.05, 0.02))
        return look, ready, grip, chest, free

    def rope_ready(self):
        look, ready, _grip, _chest, _free = self._rail_keys()
        return self._drops(ready, look, mixed("open", "handle", 0.10), READY)

    def rope_strip(self):
        """Four pulls: the hand closes, draws to the chest, lets go and reaches again. The last one sticks, is strained against, and comes free with a jerk."""
        look, ready, grip, chest, free = self._rail_keys()
        T, P = ABOUT["rope_strip"]["seconds"], self.PULL
        lead = {"shoulder": -0.04, "aim": -0.02, "turn": 0.03}
        draw = self.way([(0.0, ready), (0.09, grip), (0.13, grip), (0.43, chest), (0.50, chest)], lead, True)
        back = self.way([(0.50, chest), (0.53, chest), (0.71, ready), (P, ready)], {"shoulder": 0.045, "aim": 0.04, "turn": 0.0}, True)
        stuck = self.key(".R", grip.wrist.lerp(chest.wrist, 0.30) + grip.turn @ self.in_hand(".R", "handle"), grip.turn, look, "handle")
        end = self.way([(0.0, ready), (0.09, grip), (0.13, grip), (0.27, stuck, None, 0.4), (0.45, stuck, 0.5, 1.7), (0.58, free, 0.5), (P, free)], {"shoulder": -0.05, "aim": -0.02, "turn": 0.02}, True)
        open_ = mixed("open", "handle", 0.10)
        fingers = grasp([(0.0, open_), (0.09, "handle"), (0.44, "handle"), (0.53, "loose"), (0.66, open_), (P, open_)], ("index", "middle", "thumb", "ring", "little"), 0.012)
        shut = grasp([(0.0, open_), (0.09, "handle"), (P, "handle")], ("index", "middle", "thumb", "ring", "little"), 0.012)
        arm = lambda now: (lambda k: (end if k == 3 else draw if now - k * P < 0.50 else back)(now - k * P))(min(3, int(now / P + 1e-9)))
        grips = lambda now: (lambda k: (shut if k == 3 else fingers)(now - k * P))(min(3, int(now / P + 1e-9)))
        # what the hand draws in: from the fist forward along the rail; the slack falls to the deck beside the warden, and lies there in more turns with each pull
        far, floor = seen(RAIL_FAR, look), seen((0.36, 0.42, -1.58), look)
        sag = line([(0.0, 0.0), (0.09, 0.0), (0.43, 0.0), (0.52, 0.10), (0.66, 0.13), (P, 0.03)])

        def more(now, s):
            k = min(3, int(now / P + 1e-9))
            t = now - k * P
            fist = s["wrist"] + s["turn"] @ self.in_hand(".R", "handle")
            fall = soft((now - (3 * P + 0.50)) / 0.25)                                             # its far end has come loose and falls behind the pull
            loose = far.lerp(seen((0.52, 1.05, -1.50), look), fall)
            hangs = float(sag(t)[0]) if k < 3 else 0.10 * soft((t - 0.50) / 0.16)
            if now < 0.07:                                                                            # the hand is still open: the rail's own rope is there
                return self.rope.hidden(fist)
            return self.rope.at(fist, s["turn"], hangs, far=[loose, loose], floor=[floor, floor], only=(".L",), hang=(0.10, 0.62), look=look)
        return T, look, self.busy(arm, grips, T, look, more)

    def fist_of(self, k):
        return k.wrist + k.turn @ self.in_hand(k.side, k.hold), k.turn

    # ---------------------------------------------------------------------------------------- the plank that is pried up
    def _levers(self, look, near=0.42, tell=False):
        """The hammer upside down in the fist, its blade under the plank's edge: a function (how far the handle leans away from the warden, degrees; how
        far the blade is pushed in, and lifted, metres of the level world) -> (place of the grip, turn of the hand), and the arm for such a lean."""
        edge = Vector((EDGE[0] - 0.05, EDGE[1], EDGE[2] - 0.02))

        def lever(lean, push=0.0, lift=0.0):
            """(place of the grip, turn of the hand, turn of the hammer). A wrist cannot go as far as the handle: beyond that the handle tilts in the fist."""
            turns = []
            for a in (math.radians(clamp(lean * 0.8, -22.0, 20.0)), math.radians(lean)):
                turns.append(axes((0.10, math.cos(a), -math.sin(a)), (-0.20, math.sin(a), math.cos(a)), look))      # the fingers' roots along the blade, the thumb up at the handle's end
            return seen(edge + Vector((0.0, push, lift)), look) * near - turns[1] @ (OVER @ Vector(BLADE)), turns[0], turns[1]
        body = {-46.0: (0.0, -0.10, 0.0), -25.0: (0.0, -0.04, 0.0)}
        arms = [(lean, self.key(".L", *lever(lean, 0.04)[:2], look, "hammer", (0.08, 0.20, 0.08), (-0.6, -0.5, -0.8), "lever %g" % lean if tell else None, bow=body.get(lean, (0.0, 0.0, 0.0)))) for lean in (-46.0, -25.0, 0.0, 24.0)]
        shoulder, aim = line([(lean, tuple(k.shoulder)) for lean, k in arms]), line([(lean, tuple(k.aim)) for lean, k in arms])
        return lever, lambda lean: (Vector(shoulder(lean)), Vector(aim(lean)))

    def plank_pry(self):
        """The hammer turns over in the loose hand by the weight of its head, the blade goes under the edge. Three levers, each a new bite and further; the last one
        sticks, is leaned on with the whole arm, and gives."""
        look, T, IN = ABOUT["plank_pry"]["look"], ABOUT["plank_pry"]["seconds"], 0.38
        lever, body = self._levers(look)
        ready = self._pin_keys()[1]
        lean = line([(0.0, 22.0), (IN, 22.0), (0.44, 21.0), (0.70, -6.0, 1.3), (0.75, -7.0), (0.87, 16.0), (0.92, 15.0), (1.17, -22.0, 1.3), (1.22, -23.0), (1.34, 9.0), (1.40, 8.0), (1.72, -8.0, 1.0, 0.4), (1.91, -43.0, 0.5), (T, -46.0)])
        push = line([(0.0, -0.08), (0.27, -0.08), (IN, 0.0), (0.78, 0.0), (0.92, 0.035), (1.25, 0.035), (1.40, 0.070), (T, 0.070)])
        lift = line([(0.0, 0.05), (0.27, 0.035), (IN, 0.0), (0.44, 0.0), (0.72, 0.012), (0.87, 0.0), (0.92, 0.0), (1.20, 0.03), (1.34, 0.0), (1.72, 0.012), (T, 0.07)])
        over = line([(0.0, 0.0), (0.04, 0.0), (0.25, 172.0, 0.9), (0.31, 180.0), (T, 180.0)])
        first, turned, _handle = lever(22.0, -0.08, 0.035)
        shoulder, aim = body(22.0)
        there = Key(".L", first - turned @ self.in_hand(".L", "hammer"), turned, shoulder, aim, "hammer")
        comes = self.way([(0.0, ready), (0.27, there), (IN, there)], {"shoulder": 0.06, "aim": 0.03, "turn": 0.0}, True)
        fingers = grasp([(0.0, "hammer"), (0.07, mixed("open", "hammer", 0.40)), (0.21, mixed("open", "hammer", 0.45)), (0.30, "hammer"), (0.80, "hammer"), (0.86, mixed("rest", "hammer", 0.88)), (0.93, "hammer"),
                         (1.27, "hammer"), (1.33, mixed("rest", "hammer", 0.88)), (1.41, "hammer"), (T, "hammer")], ("index", "thumb", "middle", "ring", "little"), 0.008)

        def arm(now):
            a = float(lean(now)[0])
            place, turn, handle = lever(a, float(push(now)[0]), float(lift(now)[0]))
            shoulder, aim = body(a)
            s = {"wrist": place - turn @ self.in_hand(".L", "hammer"), "turn": turn, "shoulder": shoulder, "aim": aim, "hold": "hammer"}
            if now < IN:
                share, c = soft((now - 0.13) / (IN - 0.13)), comes(now)
                s = {"wrist": c["wrist"].lerp(s["wrist"], share), "turn": c["turn"].to_quaternion().slerp(turn.to_quaternion(), share).to_matrix(), "shoulder": c["shoulder"].lerp(shoulder, share), "aim": c["aim"].lerp(aim, share), "hold": "hammer"}
            flip = math.radians(float(over(now)[0]))
            tilts = (turn.transposed() @ handle).to_quaternion()                                   # how the handle lies in the fist
            tilts = Quaternion().slerp(tilts, soft((now - 0.20) / 0.15)).to_matrix()
            s["held"] = (s["wrist"] + s["turn"] @ (self.in_hand(".L", "hammer") + Vector((0.020 * math.sin(flip), 0.0, 0.0))), s["turn"] @ tilts @ Matrix.Rotation(-flip, 3, "X"))
            return s
        return T, look, self.hammering(arm, fingers)

    # ---------------------------------------------------------------------------------------- the wedge
    def wedge_drive(self, tell=False):
        """Six blows forward, away from the body: the hammer comes back across the chest and is thrown out. Each blow rests on the wedge for two pictures and goes
        on with it; the last one is drawn back further."""
        look, T, NEAR = ABOUT["wedge_drive"]["look"], ABOUT["wedge_drive"]["seconds"], 0.62
        name = lambda s: s if tell else None
        ready = self._pin_keys()[1]
        at = lambda d, what: self.strikes(seen((WEDGE[0], WEDGE[1] + d, WEDGE[2]), look) * NEAR, (0.03, 0.99, -0.08), (0.86, -0.06, 0.48), look, name(what))
        back = self.key(".L", seen((-0.235, 0.330, -0.360), look), axes((0.66, 0.74, 0.05), (0.60, -0.62, 0.50), look), look, "hammer", tell=name("wedge back"))
        far = self.key(".L", seen((-0.250, 0.290, -0.310), look), axes((0.80, 0.58, 0.14), (0.42, -0.70, 0.58), look), look, "hammer", tell=name("wedge far back"), bow=(-0.02, -0.04, 0.02))
        keys, grip, gone = [(0.0, ready), (0.25, back)], [(0.0, "hammer"), (0.24, mixed("rest", "hammer", 0.86))], 0.0
        for n, step in enumerate(BLOWS):
            t, last = 0.5 * (n + 1), n == len(BLOWS) - 1
            keys.append((t, at(gone, "wedge %d" % n), 1.9, 0.5))
            grip += [(t - 0.06, "hammer"), (t, "hammer")]
            gone += step
            if not last:
                keys += [(t + 0.045, at(gone, "wedge %d in" % n), 0.4), (t + 0.070, at(gone, "")), (t + (0.31 if n == 4 else 0.27), far if n == 4 else back)]
                grip += [(t + 0.07, "hammer"), (t + 0.26, mixed("rest", "hammer", 0.86))]
        way = self.way(keys, {"shoulder": -0.03, "aim": -0.02, "turn": 0.025})
        return T, look, self.hammering(way, grasp(grip, ("little", "ring", "middle", "index", "thumb"), 0.006))

    # ---------------------------------------------------------------------------------------- the lantern goes on a hook
    def carried(self, way, fingers, T, look, turn=None):
        """A clip of the right hand while it holds the lantern by its wire. `turn(now)`: how the lantern is turned; left out, it hangs plumb."""
        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            (place, plain), strap = self.hangs(s, look * soft(now / T), 0.0)
            s["lantern"] = (place, turn(now) if turn else plain)
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return at

    def _hook_keys(self, tell=False):
        look, NEAR = ABOUT["lantern_hang"]["look"], 0.31
        name = lambda s: s if tell else None
        hook = seen(HOOK, look)
        hand = lambda off, y, z, what, hold="lantern": self.key(".R", hook * NEAR + Vector(off), axes(y, z, look), look, hold, tell=name(what))
        ready = hand((0.045, -0.030, -0.062), (-0.16, 0.95, 0.20), (-0.98, -0.16, -0.05), "hook ready")
        above = hand((0.014, -0.030, 0.026), (-0.14, 0.94, 0.30), (-0.98, -0.14, -0.05), "hook above")
        over = hand((0.0, 0.004, 0.020), (-0.14, 0.95, 0.26), (-0.98, -0.14, -0.05), "hook over")
        on = hand((0.0, 0.004, -0.004), (-0.14, 0.96, 0.22), (-0.98, -0.14, -0.05), "hook on")
        away = hand((0.125, -0.135, -0.075), (-0.10, 0.90, 0.42), (-0.86, -0.02, 0.50), "hook away")
        return look, hook, NEAR, ready, above, over, on, away

    def lantern_ready(self):
        look, _hook, _near, ready, *_rest = self._hook_keys()
        way = self.way([(0.0, self.home[".R"]), (READY, ready)], {"shoulder": -0.03, "aim": -0.02, "turn": 0.02})
        return READY, look, self.carried(way, lambda now: SHAPES["lantern"], READY, look)

    def lantern_hang(self):
        """The wire goes over the hook and settles, the hand opens and comes away. A real hook hangs 1.75 m from the eye, and no arm is so long: once the hand is
        open the lantern goes out along the line of sight to its true place, where the lantern of the pole takes over. Backwards it is the taking."""
        look, hook, NEAR, ready, above, over, on, away = self._hook_keys()
        T, FREE, THERE = ABOUT["lantern_hang"]["seconds"], 0.27, 0.42
        way = self.way([(0.0, ready), (0.10, above), (0.16, over), (0.215, on), (FREE, on), (T, away)], {"shoulder": -0.01, "aim": 0.0, "turn": 0.0})
        fingers = grasp([(0.0, "lantern"), (0.20, "lantern"), (0.275, "open"), (T, mixed("open", "rest", 0.35))], ("index", "middle", "ring", "little", "thumb"), 0.006)
        goes = line([(0.0, 0.0), (FREE, 0.0), (THERE, 1.0), (T, 1.0)])

        def at(now):
            s = {**way(now), "fingers": fingers(now)}
            (place, plain), strap = self.hangs(s, look, 0.0)
            if now > 0.215:                                       # it hangs on the hook and no longer in the hand
                share = float(goes(now)[0])
                rest = on.wrist + on.turn @ self.in_hand(".R", "lantern")
                place, plain = rest.lerp(hook, share), plumb(look, YAW * (1.0 - share))
                spot, falls = self.leaves(s)[0], soft((now - 0.215) / 0.16)                        # its strap has slipped off the wire and falls against the wrist
                end = (s["wrist"] + s["turn"] @ self.in_hand(".R", "lantern")).lerp(spot + seen((0.0, 0.0, -TAIL), look), falls) - spot
                strap = self.tail_to(s, spot + end.normalized() * (end.length + (TAIL - end.length) * falls), plain @ Vector((1.0, 0.0, 0.0)), 1.0 - falls)
            s["lantern"] = (place, plain)
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, look, at

    # ---------------------------------------------------------------------------------------- a plank is laid
    WIDE, HIGH = 0.50, 0.08                                        # the plank: how wide, how thick

    def board(self, look, lean, back=0.0, up=0.0):
        """The plank as in its own file (origin in its middle), its far edge on the beams, its near edge lifted by `lean` degrees; `back`: metres it still lies too
        near, `up`: too high. A place of the view."""
        far = Vector((EDGE[0], EDGE[1] + self.WIDE - back, EDGE[2] - self.HIGH + up))
        return tilt(look).to_4x4() @ Matrix.Translation(far) @ Matrix.Rotation(math.radians(-lean), 4, "X") @ Matrix.Translation((0.0, -self.WIDE / 2, self.HIGH / 2))

    def _lay_keys(self, tell=False):
        """The right hand on the plank's near edge. On the picture it is at the true place, but only 0.38 as far away."""
        look, NEAR, SIDE = ABOUT["plank_lay"]["look"], 0.38, 0.40
        name = lambda s: s if tell else None

        def on(lean, back, behind, above, pitch=0.0, what=None, up=0.0, high=0.0, **more):
            """The wrist `behind` the edge and `above` the upper face (metres of the hand's own size), the fingers `pitch` degrees up from the plank's face."""
            m = self.board(look, lean, back, up)
            edge = m @ Vector((SIDE, -self.WIDE / 2, self.HIGH / 2))
            a, b = math.radians(-lean + pitch), math.radians(-lean)
            y, normal, along_ = (0.0, math.cos(a), math.sin(a)), Vector((0.0, -math.sin(b), math.cos(b))), Vector((0.0, math.cos(b), math.sin(b)))
            wrist = edge * NEAR + seen(normal * above - along_ * behind + Vector((0.0, 0.0, high)), look)
            more = {"elbow": (0.50, -0.45, -0.85), **more}                                         # low and close to the body: the arm comes in from below
            return self.key(".R", wrist, axes(y, (-0.97, 0.0, 0.10), look), look, "handle", tell=name(what), by_wrist=True, **more)
        return look, on

    PINCH = shape((26.0, 8.0, 4.0), (28.0, 8.0, 4.0), (28.0, 8.0, 4.0), (26.0, 8.0, 4.0), (46.0, 6.0, 10.0), 2.0)      # an edge between the fingers on top and the thumb below
    FLAT = shape((4.0, 4.0, 2.0), (2.0, 4.0, 2.0), (2.0, 4.0, 2.0), (4.0, 4.0, 2.0), (4.0, 2.0, 2.0), 4.0)
    HEEL = shape((10.0, 22.0, 12.0), (12.0, 26.0, 14.0), (14.0, 28.0, 14.0), (14.0, 26.0, 14.0), (10.0, 8.0, 10.0), 1.0)      # the wrist bent back, the fingers drawn up out of the way
    STRAIGHT = (0.05, -0.10, -0.04)                                # the shoulder held back, so that the arm that carries is nearly straight
    LIFTED, NEARER, PROUD = 32.0, 0.05, 0.010                      # the plank before it is set down: degrees, and how far too near and too high it lies then

    def plank_ready(self):
        """The hand comes up from the side with the plank's edge in it and holds it over the gap; the far edge stands on the beams already."""
        look, on = self._lay_keys()
        hold = on(self.LIFTED, self.NEARER, 0.085, 0.034, 6.0, bow=self.STRAIGHT)
        T, look_, at = self._drops(hold, look, self.PINCH, READY)
        comes = line([(0.0, 0.0), (0.06, 0.0), (0.22, 1.0, 0.4), (T, 1.0)])

        def whole(now):
            state, share = at(now), float(comes(now)[0])
            there = self.board(look, self.LIFTED + 18.0 * (1.0 - share), self.NEARER, self.PROUD)
            there.translation += seen((0.25, -1.55, -0.25), look) * (1.0 - share)                 # from beside and behind the warden
            state["more"]["load"] = there
            return state
        return T, look_, whole

    def plank_lay(self):
        """Lowered like a lid on its far edge; the last two fingers' breadths it falls. Then the hand pushes it home with its heel, and two blows with the
        heel of the hand settle it, the last one with the whole arm."""
        look, on = self._lay_keys()
        T, back, proud = ABOUT["plank_lay"]["seconds"], self.NEARER, self.PROUD
        lean = line([(0.0, self.LIFTED), (0.12, self.LIFTED), (0.22, self.LIFTED - 1.0), (0.78, 5.0, 0.7, 0.2), (0.84, 4.5, None, 0.5), (0.90, 0.0, 1.6), (T, 0.0)])
        push = line([(0.0, back), (1.16, back), (1.28, back * 0.94), (1.55, 0.0, 0.5), (T, 0.0)])
        up = line([(0.0, proud), (2.20, proud, None, 0.0), (2.235, proud * 0.4), (T - 0.02, proud * 0.4), (T, 0.0)])
        hold = [on(a, back, 0.085, 0.034, 6.0, bow=tuple(v * share for v in self.STRAIGHT)) for a, share in ((self.LIFTED, 1.0), (18.0, 0.6), (5.0, 0.0))]
        slips, rests = on(3.0, back, 0.100, 0.052, 10.0), on(0.0, back, 0.050, 0.030, 14.0, up=proud)
        leans, home = on(0.0, back * 0.94, 0.044, 0.026, 18.0, up=proud, bow=(0.0, 0.05, -0.03)), on(0.0, 0.0, 0.044, 0.026, 18.0, up=proud, bow=(0.0, 0.09, -0.04))
        hit = lambda lift, bend, bow=(0.0, 0.0, 0.0): on(0.0, 0.0, -0.030, 0.040, bend, up=proud * lift, bow=bow)
        raised, high = on(0.0, 0.0, 0.010, 0.040, 40.0, high=0.135), on(0.0, 0.0, 0.055, 0.040, 48.0, high=0.215, bow=(0.0, -0.07, 0.05))
        way = self.way([(0.0, hold[0]), (0.12, hold[0]), (0.48, hold[1]), (0.80, hold[2]), (0.88, slips), (1.05, rests), (1.16, rests), (1.28, leans), (1.55, home, 0.5), (1.66, home),
                        (1.96, raised), (2.20, hit(1.0, 52.0), 1.9, 0.0), (2.27, hit(0.4, 52.0)), (2.73, high), (T, hit(0.0, 54.0, (0.0, -0.02, 0.02)), 2.1)], {"shoulder": -0.03, "aim": 0.0, "turn": 0.0})
        fingers = grasp([(0.0, self.PINCH), (0.82, self.PINCH), (0.90, self.FLAT), (1.60, self.FLAT), (1.95, self.HEEL), (T, self.HEEL)], ("thumb", "index", "middle", "ring", "little"), 0.012)

        def more(now, _s):
            return {"load": self.board(look, float(lean(now)[0]), float(push(now)[0]), float(up(now)[0]))}
        return T, look, self.busy(way, fingers, T, look, more)

    # ---------------------------------------------------------------------------------------- oil for the lantern
    CAP = (-0.030, 0.014, -0.2762)                                 # the lantern's filler cap, from the top of its wire: just inside its door (make/lantern.py)
    ASIDE, WRIST = 30.0, 0.0                                       # degrees between the door's own way and the spout, so that the open door hangs clear of it; how far the hand turns in for that
    TIPPED, FULL = 34.0, 8.0                                       # degrees that the lantern leans when it is empty and when it is full

    def tipped(self, look, lean, sink=0.0):
        """(place of the wire, turn of the lantern, turn of the hand) when the lantern's open door looks at the flask, its top leans `lean` degrees away from it, and its
        cap is under the flask's mouth."""
        away = Vector((math.cos(math.radians(SPOUT)), -math.sin(math.radians(SPOUT)), 0.0))
        lean_ = Matrix.Rotation(math.radians(lean), 3, away)
        turn = tilt(look) @ lean_ @ Matrix.Rotation(math.radians(-90.0 - SPOUT - self.ASIDE), 3, "Z")
        hand = tilt(look) @ Matrix.Rotation(math.radians(lean * 0.85), 3, away) @ Matrix.Rotation(math.radians(self.WRIST), 3, "Z") @ axes((-0.12, 0.98, -0.16), (-0.98, -0.12, -0.04))
        return seen(Vector(MOUTH) - Vector((0.0, 0.0, sink)), look) - turn @ Vector(self.CAP), turn, hand

    def flask_ready(self):
        look = ABOUT["flask_fill"]["look"]
        place, turn, hand = self.tipped(look, self.TIPPED)
        way = self.way([(0.0, self.home[".R"]), (READY, self.key(".R", place, hand, look, "lantern"))], {"shoulder": -0.03, "aim": -0.02, "turn": 0.02})
        begin, end = self.lantern_home[1].to_quaternion(), turn.to_quaternion()
        return READY, look, self.carried(way, lambda now: SHAPES["lantern"], READY, look, lambda now: begin.slerp(end, soft((now - 0.05) / (READY - 0.05))).to_matrix())

    def flask_fill(self):
        """The cap stays under the mouth. While the oil runs the lantern is slowly righted and gets heavier; at the end it is lifted back and set straight."""
        look, T = ABOUT["flask_fill"]["look"], ABOUT["flask_fill"]["seconds"]
        lean = line([(0.0, self.TIPPED), (0.30, self.TIPPED), (3.50, 15.0, 0.8), (3.66, 14.5), (T, self.FULL)])
        sink = line([(0.0, 0.0), (0.4, 0.0), (3.45, 0.012), (3.66, 0.015), (T, 0.0)])
        keys = []
        for a in (self.TIPPED, 21.0, self.FULL):
            place, _turn, hand = self.tipped(look, a)
            keys.append((-a, self.key(".R", place, hand, look, "lantern")))
        body = self.way(keys)

        def at(now):
            a = float(lean(now)[0])
            place, turn, hand = self.tipped(look, a, float(sink(now)[0]))
            k = body(-a)
            s = {"wrist": place - hand @ self.in_hand(".R", "lantern"), "turn": hand, "shoulder": k["shoulder"], "aim": k["aim"], "hold": "lantern", "fingers": SHAPES["lantern"]}
            strap = self.hangs(s, look, 0.0)[1]
            s["lantern"] = (place, turn)
            return {".L": self.still(".L"), ".R": s, "more": strap}
        return T, look, at

    # ---------------------------------------------------------------------------------------- a trap is tied together
    def _rig_keys(self, tell=False):
        """Both hands at the work: the left one steadies it with the hammer's fist, the right one has the rope."""
        look, NEAR = ABOUT["build"]["look"], 0.36
        name = lambda s: s if tell else None
        spot = seen(RIG, look) * NEAR
        right = lambda off, y, z, what, **more: self.key(".R", spot + seen(off, look), axes(y, z, look), look, "handle", tell=name(what), **more)
        left = lambda off, y, z, what, **more: self.key(".L", spot + seen(off, look), axes(y, z, look), look, "hammer", tell=name(what), **more)
        return look, spot, right, left

    BACK = (0.03, -0.09, -0.03)                                    # the right shoulder held back, so that its elbow stays open and low

    def _rig_first(self):
        look, spot, right, left = self._rig_keys()
        return (look, spot, right((0.100, -0.060, 0.050), (-0.45, 0.80, -0.40), (-0.55, -0.05, 0.83), "rig right", bow=self.BACK),
                left((-0.125, -0.060, 0.030), (0.40, 0.72, -0.56), (-0.20, 0.62, 0.76), "rig left"))

    def lashing(self, s, spot, look, sag=0.0, shown=True, tail=0.34):
        """The rope of a lashing: from the work to the right fist, and its end hanging out of it."""
        fist = s["wrist"] + s["turn"] @ self.in_hand(".R", "handle")
        if not shown:
            return self.rope.hidden(fist)
        end = fist + seen((0.05, -0.05, -tail), look)
        return self.rope.at(fist, s["turn"], sag, far=[spot, spot], floor=[end, end], only=(".L",), hang=(0.05, tail * 0.45), look=look)

    def tool_ready(self):
        """Both hands come to the work: the lantern drops to its strap, the right fist brings a rope's end, the hammer lies ready."""
        look = ABOUT["tool_ready"]["look"]
        _look, spot, first, steady = self._rig_first()
        T, _l, at = self._drops(first, _look, "handle", READY)                                     # it hangs as in the first picture of "build"
        way = self.way([(0.0, self.home[".L"]), (READY, steady)], {"shoulder": 0.03, "aim": 0.0, "turn": 0.02})
        slack = line([(0.0, 0.10), (T, 0.012)])

        def whole(now):
            state = at(now)
            state[".L"] = {**way(now), "fingers": SHAPES["hammer"]}
            begin = seen((0.15, 0.35, -1.10), _look)                                               # the rope comes up out of the dark with the hand
            state["more"].update(self.lashing(state[".R"], begin.lerp(spot, soft((now - 0.10) / (T - 0.10))), _look, float(slack(now)[0]), now > 0.09))
            return state
        return T, look, whole

    def build(self):
        """Two turns of the rope round the work, its end goes under, two tugs, the second heavier; it is held tight while the hammer strikes once. Then both hands are where they began."""
        look, spot, first, steady = self._rig_first()
        _look, _spot, right, left = self._rig_keys()
        T = ABOUT["build"]["seconds"]
        # the turns: over the work, away, under it, back; the hand's roll goes with them
        away = right((0.005, 0.095, 0.078), (-0.20, 0.95, -0.22), (-0.75, -0.10, 0.65), "rig away")
        low = right((-0.030, 0.062, -0.064), (-0.35, 0.72, -0.60), (-0.45, 0.20, 0.87), "rig low", bow=self.BACK)
        near = right((0.085, -0.062, -0.052), (-0.45, 0.74, -0.50), (-0.35, 0.10, 0.93), "rig near", bow=self.BACK)
        under = right((-0.055, 0.035, -0.020), (-0.62, 0.62, -0.48), (-0.40, 0.10, 0.91), "rig under")
        tight = right((0.200, -0.150, 0.110), (-0.30, 0.93, -0.18), (-0.70, -0.10, 0.70), "rig tight")
        eased = right((0.150, -0.115, 0.080), (-0.32, 0.92, -0.22), (-0.70, -0.08, 0.70), "rig eased")
        tightest = right((0.235, -0.205, 0.150), (-0.30, 0.95, -0.08), (-0.72, -0.12, 0.68), "rig tightest", bow=(0.03, -0.05, 0.02))
        arm = self.way([(0.0, first), (0.20, away), (0.38, low), (0.56, near), (0.74, first), (0.94, away), (1.12, low), (1.30, near), (1.46, under), (1.62, near), (1.72, first),
                        (2.00, tight, 1.3, 0.0), (2.14, tight), (2.24, eased), (2.62, tightest, 1.2, 0.0), (3.45, tightest), (T, first)], {"shoulder": 0.02, "aim": 0.02, "turn": -0.02}, True)
        sag = line([(0.0, 0.012), (0.38, 0.020), (0.74, 0.010), (1.12, 0.020), (1.46, 0.026), (1.72, 0.020), (1.86, 0.0), (2.14, 0.0), (2.24, 0.014), (2.38, 0.0), (3.45, 0.0), (T, 0.012)])
        loose = mixed("loose", "handle", 0.55)
        fingers = grasp([(0.0, "handle"), (0.30, loose), (0.56, "handle"), (0.74, "handle"), (1.04, loose), (1.30, "handle"), (1.46, mixed("open", "handle", 0.45)), (1.64, "handle"), (2.12, "handle"), (2.22, loose), (2.32, "handle"), (T, "handle")],
                        ("index", "middle", "ring", "little", "thumb"), 0.010)
        # the hammer's hand: steadies, gives way a little to each turn, strikes once
        press = left((-0.120, -0.050, 0.018), (0.40, 0.72, -0.56), (-0.16, 0.64, 0.75), "rig press")
        top = left((-0.170, -0.175, 0.190), (0.30, 0.94, 0.12), (0.10, -0.12, 0.98), "rig top", elbow=(-0.5, -0.3, -1.0))
        blow = self.strikes(spot + seen((0.0, 0.0, 0.012), look), (0.12, 0.28, -0.95), (0.44, 0.84, 0.32), look, elbow=(-0.5, -0.3, -1.0))
        other = self.way([(0.0, steady), (0.38, press), (0.74, steady), (1.12, press), (1.46, steady), (2.00, press), (2.40, press), (2.92, top), (3.23, blow, 1.9, 0.0), (3.31, blow), (T, steady)], {"shoulder": -0.02, "aim": 0.0, "turn": 0.025})
        held = grasp([(0.0, "hammer"), (2.88, mixed("rest", "hammer", 0.86)), (3.16, "hammer"), (T, "hammer")], ("little", "ring", "middle", "index", "thumb"), 0.008)
        at = self.busy(arm, fingers, T, look, lambda now, s: self.lashing(s, spot, look, float(sag(now)[0])), True)

        def whole(now):
            state = at(now)
            state[".L"] = {**other(now), "fingers": held(now)}
            return state
        return T, look, whole


# ------------------------------------------------------------------------------------------------ into Blender
def equip(collection, rig):
    """The strap and the ropes with their bones, on a rig from arms_base.skeleton(); nothing if it has them. The strap is laid on what the wrist
    wears, so dress the arms first; where its tail leaves it is kept in rig["tail"], for moves()."""
    import base
    import boards
    import bpy
    if "strap.R" in rig.data.bones:
        return
    moves_ = Moves(rig)
    strap, places, rig["tail"] = strap_mesh(skin_of(rig), moves_.head, moves_.rest)
    places.update(moves_.rope.rest)
    places["load"] = UPRIGHT
    bpy.context.view_layer.objects.active = rig
    for item in bpy.context.selected_objects:
        item.select_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, matrix in places.items():
        made = rig.data.edit_bones.new(name)
        made.head, made.tail = matrix.translation, matrix.translation + matrix.to_3x3().col[1].normalized() * 0.04
        made.align_roll(matrix.to_3x3().col[2])
        if name in UNDER:
            made.parent = rig.data.edit_bones[UNDER[name]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    metres = boards.stuff("rope", 2.0 * THICK[1] / 0.031)[1]
    rope = base.use("pier_rope__small", metres)
    share = boards.ROUND / 1.0
    for name, (points, faces, uvs, weights), stuff in (("wrist_strap", strap, kit.material("leather")),
                                                       ("haul_rope", moves_.rope.mesh(".L", metres=metres, ground=(0.0, share)), rope),
                                                       ("haul_rope_right", moves_.rope.mesh(".R", metres=metres, ground=(1.0 / (boards.ROWS + 1), 1.0 / (boards.ROWS + 1) + share)), rope)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points, [], faces)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([p for t in uvs for p in t], dtype=np.float32).ravel())
        mesh.polygons.foreach_set("use_smooth", [name != "wrist_strap"] * len(mesh.polygons))
        mesh.materials.append(stuff)
        item = bpy.data.objects.new(name, mesh)
        collection.objects.link(item)
        for bone, shares in weights.items():
            group = item.vertex_groups.new(name=bone)
            for v, much in shares.items():
                group.add([int(v)], float(much), "REPLACE")
        item.parent = rig
        item.modifiers.new("rig", "ARMATURE").object = rig


def skin_of(rig):
    """(points, faces, shares of CARRY of each point) of all that hangs on the rig, as it lies at rest."""
    import bpy
    points, faces, shares = [], [], []
    for item in bpy.data.objects:
        if item.type != "MESH" or item.parent != rig or item.name.split(".")[0] in PARTS:
            continue
        first, groups = len(points), {g.index: CARRY.index(g.name) for g in item.vertex_groups if g.name in CARRY}
        item.data.calc_loop_triangles()
        for v in item.data.vertices:
            points.append(tuple(item.matrix_world @ v.co))
            row = [0.0] * len(CARRY)
            for g in v.groups:
                if g.group in groups:
                    row[groups[g.group]] = g.weight
            shares.append(row)
        faces += [tuple(first + v for v in tri.vertices) for tri in item.data.loop_triangles]
    return np.array(points), np.array(faces), np.array(shares)


UNDER = {"strap.R": "forearm.R", "wire.R": "forearm.R", "haul_fist.L": "hand.R", "haul_fist.R": "hand.R"}               # the others hang on nothing: their places are places of the view


def moves(rig, only=None):
    """Writes the clips on the rig, one action each. `only`: some of them. A rig that has neither strap nor ropes gets them first."""
    import bpy
    equip(rig.users_collection[0], rig)
    made = Moves(rig)
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = FPS, 1.0
    for name in only or Moves.NAMES:
        _write(rig, made, name)
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    return made


def _write(rig, made, name):
    """One clip as one action: a key for each picture, or two where nothing moves."""
    seconds, _look, at = made.clip(name)
    count = round(seconds * FPS) + 1
    frames = [made.bones(at(min(f / FPS, seconds))) for f in range(count)]
    action = figure._action(rig, name)
    bones = [b for b in rig.data.bones if b.name in frames[0]]
    bones[0:0] = []
    rig.pose.bones[bones[0].name].keyframe_insert("rotation_quaternion", frame=0)              # makes the slot, the layer and the strip
    bag = action.layers[0].strips[0].channelbags[0]
    for bone in bones:
        poses = np.array([frame[bone.name] for frame in frames])
        if bone.parent is not None:
            up = np.array([frame[bone.parent.name] for frame in frames])
            rest = np.linalg.inv(np.array(bone.parent.matrix_local)) @ np.array(bone.matrix_local)
            own = np.linalg.inv(rest) @ np.linalg.inv(up) @ poses
        else:
            own = np.linalg.inv(np.array(bone.matrix_local)) @ poses
        scale = np.linalg.norm(own[:, :3, :3], axis=1)
        turn, last = [], None
        for k in range(count):
            q = Matrix((own[k, :3, :3] / scale[k]).tolist()).to_quaternion()
            if q.dot(last) < 0.0 if last else q.w < 0.0:
                q.negate()
            turn.append(tuple(q))
            last = q
        tracks = [("rotation_quaternion", np.array(turn))]
        if bone.name[:-2] in ("arm", "grip") or bone.name in MORE:
            tracks.append(("location", own[:, :3, 3]))
        if bone.name in MORE:
            tracks.append(("scale", scale))
        for path, values in tracks:
            for i in range(values.shape[1]):
                where = 'pose.bones["%s"].%s' % (bone.name, path)
                curve = bag.fcurves.find(where, index=i) or bag.fcurves.new(where, index=i)
                still = np.ptp(values[:, i]) < 1e-6
                keys = np.array([(0, values[0, i]), (count - 1, values[-1, i])] if still else [(f, values[f, i]) for f in range(count)], dtype=np.float32)
                curve.keyframe_points.clear()
                curve.keyframe_points.add(len(keys))
                curve.keyframe_points.foreach_set("co", keys.ravel())
                curve.keyframe_points.foreach_set("interpolation", np.ones(len(keys), dtype=np.int32))        # straight from key to key
                curve.update()


def main(source, target):
    """Takes out/<source>.glb, gives it the strap, the ropes and the clips, and writes out/<target>.glb."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = FPS, 1.0
    home_ = bpy.data.collections.new(target)
    bpy.context.scene.collection.children.link(home_)
    kit._import(kit.OUT / (source + ".glb"))
    for item in list(bpy.data.objects):                           # what the importer draws its bones with
        if item.type == "MESH" and item.parent is None and not item.vertex_groups:
            bpy.data.objects.remove(item)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for item in bpy.data.objects:
        if item.type == "MESH" and source != target and item.name.split(".")[0] in (source, "arms"):
            item.name = item.data.name = target
        for c in list(item.users_collection):
            c.objects.unlink(item)
        home_.objects.link(item)
    for bone in rig.pose.bones:
        bone.custom_shape = None
    equip(home_, rig)
    moves(rig)
    bpy.ops.object.select_all(action="DESELECT")
    for item in home_.objects:
        item.select_set(True)
    file = kit.OUT / ("_new_%s.glb" % target)
    bpy.ops.export_scene.gltf(
        filepath=str(file), export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials="EXPORT", export_cameras=False, export_lights=False, export_extras=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
        export_frame_step=1, export_anim_slide_to_zero=True, export_skins=True, export_influence_nb=4, export_all_influences=False, export_def_bones=True, export_leaf_bone=False)
    file.replace(kit.OUT / (target + ".glb"))
    print("written: %s, %d bones, clips: %s" % (kit.OUT / (target + ".glb"), len(rig.data.bones), ", ".join(sorted(a.name for a in bpy.data.actions))), flush=True)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["arms_base"]
    main(words[0], words[-1])
