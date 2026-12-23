"""The Diver, able to move: idea A of the look round ("stands as the cold left it") in a rest pose, on bones, with its clips.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/diver.py -- diver
    ... -- diver walk-loop land         draws only the strips of these clips, while you work on them

Sonlm has not picked the look of the dead yet: this is a stand-in, so that something moves.

Its rest pose stands straight, legs a little apart, the arms 27 degrees out, palms in, hands open. That both hands hold the coat
shut is a pose (the lines "coat hand.L" and "coat hand.R" of Clips), not part of the mesh.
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
from dead_body import Body, made, wave
from look_dead import BONE, CLOTH, COAT, DARK, DOWN, SHEET, SKIN, SLEEVE, Head, unit, v3

NAME = "diver"
JOINTS = {
    "hips": (0, .0, .985), "waist": (0, .0, 1.12), "chest": (0, .012, 1.33), "neck": (0, .045, 1.605), "crown": (0, .0, 1.955),
    "shoulder": (.136, .035, 1.540), "elbow": (.281, .045, 1.250), "wrist": (.403, .020, 1.010), "knuckles": (.448, .008, .905), "fingers": (.486, -.008, .795),
    "hip": (.076, .0, .965), "knee": (.080, -.010, .520), "ankle": (.082, .022, .085), "toes": (.096, -.150, .0)}
TRUNK, ARMS = ("hips", "spine", "chest"), ("arm", "forearm")
THICK = {"hips": .15, "spine": .13, "chest": .15, "head": .10, "arm": .066, "forearm": .056}


# ------------------------------------------------------------------------------------------ cloth


class Drape(moves.Hems):
    """Cloth on chains of bones, each with its own place: `chains`: the points from the top to the hem for each. Unlike the shared
    cloth it hangs by its weight (wet and heavy: only `form` holds it to the shape it was cut in), it may be slit (`tied`: which
    chains hang together, and how far they may part), it meets what is in `solid` and the deck, and it can be blown open.
    `solid`: (bone, how far the cloth keeps from it at its first end, at its second, where on the bone they are: 0 its head, 1 its tail).
    `flat`: how high its points stay over the deck when it lies there; `beyond`: how far it hangs on below its last point."""

    def __init__(self, name, parent, chains, solid=(), tied=(), form=10.0, calm=2.6, drag=1.6, bend=180.0, open_=None, flat=.014, beyond=0.0):
        self.name, self.parent, self.points = name, parent, np.array(chains, dtype=np.float64)
        self.count, self.parts, self.solid, self.tied, self.form, self.calm, self.drag, self.bend = len(chains), len(chains[0]) - 1, solid, tied, form, calm, drag, bend
        self.open = np.array([unit((p[0][0], p[0][1], 0)) for p in self.points] if open_ is None else [unit(o) for o in open_])
        self.air, self.flat, self.beyond = {}, flat, beyond

    def swing(self, poser, solved, loop, air=(0.0, 0.0, 0.0), begin=None, end=None, steps=8):
        """As moves.Hems.swing: gives (places, speeds) at its start and at its end, as the parent bone sees them. What the weather does to
        it is in self.air. As lines in time, each a number or [(second, number), ...]:
        "blow": the push that opens it, m/s2; "gust": how strongly it flutters; "deck": the height of the ground (without it there is none);
        "form": how strongly it keeps the shape it was cut in; "calm": how soon it is still; "slack": how much farther its chains may
        part, for all of them or as a tuple with one number for each pair in `tied`.
        The rest is the same for the whole clip:
        "ways": for each chain where it opens to (a longer one is pushed harder); "takes": how much of the stream each chain gets (little:
        something lies on it); "air": a stream of its own; "bend": how far a part may turn from the one above it, in degrees; "fall": its
        speed down at the start; "join": how many seconds before the end it begins to go over into `end`; "hang": see Strands."""
        n, dt, up = len(solved), 1.0 / kit.FPS / steps, self.points[:, 1:] - self.points[:, :-1]
        size = np.linalg.norm(up, axis=2)
        turns = np.array([np.array(t[self.parent]) for t, _p in solved])
        heads = np.array([np.array(p[self.parent]) for _t, p in solved])
        roots = heads[:, None] + np.einsum("fij,kj->fki", turns, self.points[:, 0] - np.array(poser.head[self.parent]))
        weight = np.array([0.0, 0.0, -9.8])
        rests = self._rests(poser, solved, turns, up)                      # frame, chain, part, xyz, as the parent bone sees it
        ways = rests / size[..., None]
        holds = -(weight - ways * (ways @ weight)[..., None]) * (0.0 if self.air.get("hang") else 1.0)   # what holds its flare out as it hangs at rest
        winds = np.array(self.air.get("air", air), dtype=np.float64)
        winds = np.broadcast_to(winds, (n, 3)) if winds.ndim == 1 else winds
        line = lambda key, none=0.0: np.array([np.interp(f / kit.FPS, *zip(*v)) if isinstance(v, (list, tuple)) else v for v in [self.air.get(key, none)] for f in range(n)], dtype=np.float64)
        blow, gust, deck, form, calm = line("blow"), line("gust"), line("deck", -99.0), line("form", self.form), line("calm", self.calm)
        bars = np.array([[[np.array(p[b] + t[b] @ (poser.tail[b] - poser.head[b]) * share) for share in ends] for b, _r, _s, *ends in self.solid] for t, p in solved])   # frame, limb, end, xyz
        thick = np.array([(r, s) for _b, r, s, *_ends in self.solid])
        ways_out, bend, join = np.array(self.air.get("ways", self.open), dtype=np.float64), self.air.get("bend", self.bend), self.air.get("join", 0.4)
        plain = ways_out / np.linalg.norm(ways_out, axis=1, keepdims=True)
        takes, more = np.broadcast_to(np.array(self.air.get("takes", 1.0)), self.count)[:, None, None], self.air.get("slack", 1.0)
        when, much = zip(*(more if isinstance(more, list) else [(0.0, more)]))
        much = np.array([np.broadcast_to(m, len(self.tied)) for m in much], dtype=np.float64)
        slack = np.stack([np.interp(np.arange(n) / kit.FPS, when, much[:, i]) for i in range(len(self.tied))], axis=1) if self.tied else np.ones((n, 0))
        parts = np.arange(1, self.parts + 1)[None, :, None] / self.parts
        phase = 0.37 * np.arange(self.count)[:, None] * 2.4 - 0.22 * np.arange(self.parts)[None, :]
        cycle = (n - 1) / kit.FPS
        beats = [(max(1, round(rate * cycle)) / cycle if loop else rate, much, shift) for rate, much, shift in ((1.0, .5, .74), (2.0, .7, .0), (3.0, 1.0, .31))]   # (no faster: nothing may flicker)

        def rest(f):
            return roots[f][:, None] + np.cumsum(np.einsum("ij,kpj->kpi", turns[f], rests[f]), axis=1)

        now, speed = rest(0), np.zeros((self.count, self.parts, 3))
        if begin is not None:
            now, speed = heads[0] + np.einsum("ij,kpj->kpi", turns[0], begin[0]), np.einsum("ij,kpj->kpi", turns[0], begin[1])
        speed[..., 2] -= self.air.get("fall", 0.0)
        plan = list(range(1, n)) * max(3, int(math.ceil(2.5 / cycle))) if loop else ([0] * (0 if begin is not None else kit.FPS) + list(range(1, n)))
        start, last, kept, going = len(plan) - (n - 1), 0, [], []
        for tick, f in enumerate(plan):
            if tick == start:
                kept, going = [now.copy()], [speed.copy()]
            before = last if last != n - 1 or not loop else 0
            for s in range(1, steps + 1):
                w, second = s / steps, (before + s / steps * (1 if f != before else 0)) / kit.FPS
                mix = lambda a: a[before] * (1 - w) + a[f] * w
                top, turn, wind, floor, bar = mix(roots), mix(turns), mix(winds), mix(deck), mix(bars)
                want = np.concatenate([top[:, None], now[:, :-1]], axis=1) + np.einsum("ij,kpj->kpi", turn, mix(rests))   # each part wants to lie to the one above it as at rest
                carried = (np.concatenate([(mix(roots) - roots[before])[:, None]] * self.parts, axis=1) / max(w / kit.FPS, 1e-9)) if f != before else np.zeros_like(now)
                force = weight + np.einsum("ij,kpj->kpi", turn, mix(holds)) + mix(form) * (want - now) + self.drag * (wind * takes - speed) + mix(calm) * (carried - speed)
                out, straight = np.einsum("ij,kj->ki", turn, ways_out), np.einsum("ij,kj->ki", turn, plain)
                if blow[f] > 0.0:
                    force = force + mix(blow) * out[:, None] * (1.15 - .35 * parts)
                if gust[f] > 0.0:
                    beat = sum(much * np.sin(math.tau * (rate * second + shift + phase)) for rate, much, shift in beats)
                    side = np.cross(out, turn[:, 2])
                    slow = sum(much * np.sin(math.tau * (rate * second + shift * 2 + .4 + phase * 1.3)) for rate, much, shift in beats)
                    force = force + mix(gust) * parts * (beat[..., None] * out[:, None] + .5 * slow[..., None] * side[:, None])
                speed = speed + force * dt
                new = now + speed * dt
                free = speed
                for _again in range(2):
                    new = self._reach(new, top, size)
                    for (one, two, far), loose in zip(self.tied, slack[f]):
                        apart = new[two] - new[one]
                        long = np.linalg.norm(apart, axis=1, keepdims=True)
                        pull = .5 * np.maximum(0.0, 1.0 - far * loose / np.maximum(long, 1e-9)) * apart
                        new[one], new[two] = new[one] + pull, new[two] - pull
                    new = self._over(self._outside(new, top, straight, bar, thick), top, turn, bar)
                    steep = np.maximum(0.0, new[:, -2, 2] - new[:, -1, 2]) / size[:, -1]
                    new[..., 2] = np.maximum(new[..., 2], floor + self.flat)
                    new[:, -1, 2] = np.maximum(new[:, -1, 2], floor + self.flat + self.beyond * steep)
                new = self._reach(new, top, size)
                if bend < 180.0:
                    new = self._bent(new, top, bend)
                lies = new[..., 2] < floor + self.flat + .008
                new[..., :2] = np.where(lies[..., None], now[..., :2] + .45 * (new[..., :2] - now[..., :2]), new[..., :2])   # wet cloth on planks hardly slides
                more = (new - now) / dt - free                                      # a limb takes the cloth along, it does not throw it
                gain = np.maximum(0.0, np.linalg.norm(free + more, axis=2) - np.linalg.norm(free, axis=2))
                more *= np.minimum(1.0, 1.0 / np.maximum(gain, 1e-9))[..., None]
                fresh = free + more
                fresh *= np.minimum(1.0, 11.0 / np.maximum(np.linalg.norm(fresh, axis=2, keepdims=True), 1e-9))
                speed, now = fresh, new
            last = f
            if tick >= start:
                kept.append(now.copy())
                going.append(speed.copy())
        kept, going = np.array(kept[:n]), np.array(going[:n])
        own = np.einsum("fji,fkpj->fkpi", turns, kept - heads[:, None, None])        # as the parent bone sees it
        going = np.einsum("fji,fkpj->fkpi", turns, going)
        if loop:                                                                     # its last frame is its first
            own = own - (own[-1] - own[0]) * np.linspace(0.0, 1.0, n)[:, None, None, None]
        if end is not None:
            ease = moves._smooth(0.0, 1.0, np.linspace(1.0 - (n - 1) / (join * kit.FPS), 1.0, n))
            own = own + (end[0] - own) * ease[:, None, None, None]
        kept = heads[:, None, None] + np.einsum("fij,fkpj->fkpi", turns, own)
        for f, (turn, _place) in enumerate(solved):
            for k in range(self.count):
                above_turn, above = clay.Matrix(turns[f].tolist()), roots[f, k]
                for j in range(self.parts):
                    was, is_ = above_turn @ clay.Vector(up[k, j]), clay.Vector(kept[f, k, j] - above)
                    above_turn = was.rotation_difference(is_).to_matrix() @ above_turn
                    turn[self.bone(k, j)], _place[self.bone(k, j)], above = above_turn, clay.Vector(above), kept[f, k, j]
        return (own[0], going[0]), (own[-1], going[0] if loop else going[-1])

    def _rests(self, poser, solved, turns, up):
        return np.broadcast_to(up, (len(solved), *up.shape))

    @staticmethod
    def _reach(new, top, size):
        """No part is longer than it was cut, none is crushed."""
        for j in range(size.shape[1]):
            above = top if j == 0 else new[:, j - 1]
            off = new[:, j] - above
            long = np.linalg.norm(off, axis=1)
            new[:, j] = above + off / np.maximum(long, 1e-9)[:, None] * np.clip(long, .95 * size[:, j], size[:, j])[:, None]
        return new

    @staticmethod
    def _bent(new, top, bend):
        """In a strong wind cloth is drawn out: it does not fold back on itself."""
        for j in range(1, new.shape[1]):
            above = new[:, j - 1] - (top if j == 1 else new[:, j - 2])
            above = above / np.maximum(np.linalg.norm(above, axis=1), 1e-9)[:, None]
            own = new[:, j] - new[:, j - 1]
            long = np.linalg.norm(own, axis=1)
            along = (own * above).sum(1)
            side = own - along[:, None] * above
            side = side / np.maximum(np.linalg.norm(side, axis=1), 1e-9)[:, None]
            far = along < long * math.cos(math.radians(bend))
            new[:, j] = np.where(far[:, None], new[:, j - 1] + long[:, None] * (above * math.cos(math.radians(bend)) + side * math.sin(math.radians(bend))), new[:, j])
        return new

    def _over(self, new, top, turn, bar):
        """What else moves it out of the way: see Skirt."""
        return new

    SHARES = np.array([.55, 1.0])

    def _outside(self, new, top, out, bar, thick):
        """Moves what is inside a limb out of it, the nearest way, and rather outward than inward."""
        a, way = bar[:, 0], bar[:, 1] - bar[:, 0]
        long = np.maximum((way * way).sum(1), 1e-9)
        for j in range(self.parts):
            above = top if j == 0 else new[:, j - 1]
            spot = above[:, None] + (new[:, j] - above)[:, None] * self.SHARES[None, :, None]             # chain, share
            off = spot[:, :, None] - a
            along = np.clip((off * way).sum(-1) / long, 0.0, 1.0)
            off = off - along[..., None] * way                                                            # chain, share, limb
            far, keep = np.sqrt((off * off).sum(-1)), thick[:, 0] + (thick[:, 1] - thick[:, 0]) * along
            if not (far < keep).any():
                continue
            n = off + .35 * keep[..., None] * out[:, None, None]
            n /= np.maximum(np.sqrt((n * n).sum(-1, keepdims=True)), 1e-9)
            b, c = (off * n).sum(-1), far * far - keep * keep                                             # along n, from inside to the limb's skin
            push = np.where(far < keep, -b + np.sqrt(np.maximum(b * b - c, 0.0)), 0.0) / self.SHARES[None, :, None]
            most = push.reshape(self.count, -1).argmax(1)
            rows = np.arange(self.count)
            new[:, j] += n.reshape(self.count, -1, 3)[rows, most] * np.minimum(push.reshape(self.count, -1)[rows, most], .05)[:, None]
        return new


class Skirt(Drape):
    """The coat from the hip to the shin: four chains, one before and one behind each leg. Between the two in front it is slit, and
    between the two behind it has a vent."""
    ANGLES = np.radians([297.0, 417.0, 483.0, 603.0])       # left in front, left behind, right behind, right in front; 540 to 630 is the right front

    def weights(self, points):
        z = self.points[0, :, 2]
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))
        angle = np.degrees(np.arctan2(points[:, 1] / .155, points[:, 0] / .165)) % 360.0
        angle = np.where(angle < 270.0, angle + 360.0, angle)  # 270 is the slit: from there round its left, its back and its right to 630
        spot = np.interp(angle, np.degrees(self.ANGLES), np.arange(4.0))
        low = np.minimum(np.floor(spot).astype(int), 2)
        share, vent = moves._smooth(.08, .92, spot - low), 1.0 - moves._smooth(.58, .80, points[:, 2])
        share = np.where(low == 1, share + vent * ((points[:, 0] < 0.0) - share), share)      # beside the vent each half goes with its own chain
        out, rows = np.zeros((len(points), 4, self.parts)), np.arange(len(points))
        for j in range(self.parts):
            here = (moves._smooth(j - .45, j + .45, place) if j else 1.0) * (1.0 - moves._smooth(j + .55, j + 1.45, place) if j < self.parts - 1 else 1.0)
            out[rows, low, j] += here * (1.0 - share)
            out[rows, low + 1, j] += here * share
        return 1.0 - moves._smooth(z[0] - .13, z[0] + .09, points[:, 2]), out

    def away(self, points):
        return np.where(points[:, 2] < 1.02, np.abs(np.hypot(points[:, 0] / .165, points[:, 1] / .155) - 1.0) * .16, 9.0)

    def _rests(self, poser, solved, turns, up):
        """It lies on the legs: where one goes out to its side, its half of the coat goes with it, the upper part with the thigh, the
        lower one with the shin."""
        out = np.empty((len(solved), *up.shape))
        for f, (_turn, place) in enumerate(solved):
            for side, right, chains in ((".L", 1, (0, 1)), (".R", -1, (2, 3))):
                for j, (top, foot, least) in enumerate((("thigh", "shin", 0.0), ("shin", "foot", -.45))):
                    leg = turns[f].T @ np.array(place[foot + side] - place[top + side])
                    far = max(least, math.asin(max(-1.0, min(1.0, leg[0] * right / np.linalg.norm(leg)))) - .01) * right
                    c, s = math.cos(far), math.sin(far)
                    for k in chains:
                        out[f, k, j] = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ up[k, j]
        return out

    def _over(self, new, top, turn, bar):
        """The cloth between the chain before a leg and the one behind it lies on that leg too: where the leg steps out it takes both
        along. (Not while the leg is bent up: then they slide off it.) `bar`: the limbs in the order of LEGS."""
        for leg, right, pair in ((0, 1.0, [0, 1]), (1, -1.0, [2, 3])):
            hip, knee, ankle = ((bar[k, 0] - top[0]) @ turn for k in (leg, leg + 2, leg + 4))        # as the hips see them
            if hip[2] - knee[2] < .15 or knee[2] - ankle[2] < .15:
                continue
            for j in range(self.parts):
                x, _y, z = (new[pair, j].mean(axis=0) - top[0]) @ turn
                lacks = np.interp(z, (ankle[2], knee[2], hip[2]), (ankle[0] * right, knee[0] * right, hip[0] * right)) + .060 - (x * right + .065)
                if lacks > 0.0:
                    new[pair, j] += turn[:, 0] * right * min(lacks, .05)
        return new


class Tails(Drape):
    """The two torn tails of the pale cloth, down the back."""

    def weights(self, points):
        z = self.points[0, :, 2]
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))
        share = moves._smooth(-.035, .035, points[:, 0])
        out = np.zeros((len(points), 2, self.parts))
        for j in range(self.parts):
            here = (moves._smooth(j - .35, j + .35, place) if j else 1.0) * (1.0 - moves._smooth(j + .65, j + 1.35, place) if j < self.parts - 1 else 1.0)
            out[:, 0, j], out[:, 1, j] = here * share, here * (1.0 - share)
        return (1.0 - moves._smooth(z[0] - .10, z[0] + .06, points[:, 2])) * moves._smooth(.060, .100, points[:, 1]), out

    def away(self, points):
        return np.where((points[:, 1] > .085) & (np.abs(points[:, 0]) < .16) & (points[:, 2] < 1.40), 0.0, 9.0)


class Strands(Drape):
    """The long wet hair behind. With "hang" in its air it does not want to lie as it was cut, but straight down from the back of the
    head, and where the head is in the way it goes round its left side: so it slides back over the shoulder as the head comes up."""

    def _rests(self, poser, solved, turns, up):
        if not self.air.get("hang"):
            return super()._rests(poser, solved, turns, up)
        down = -turns[:, 2]                                                          # as the head sees it
        past = down.copy()
        past[:, 0] += 1.3 * np.maximum(0.0, -down[:, 1])
        ways = np.stack([past / np.linalg.norm(past, axis=1, keepdims=True)] + [down] * (self.parts - 1), axis=1)
        return ways[:, None] * np.linalg.norm(up, axis=2)[None, ..., None]

    def weights(self, points):
        z = self.points[0, :, 2]
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))
        out = np.zeros((len(points), 1, self.parts))
        for j in range(self.parts):
            out[:, 0, j] = (moves._smooth(j - .35, j + .35, place) if j else 1.0) * (1.0 - moves._smooth(j + .65, j + 1.35, place) if j < self.parts - 1 else 1.0)
        return 1.0 - moves._smooth(z[0] - .07, z[0] + .04, points[:, 2]), out

    def away(self, points):
        return np.zeros(len(points))


LEGS = [("thigh.L", .088, .078, 0, 1), ("thigh.R", .088, .078, 0, 1), ("shin.L", .078, .066, 0, 1), ("shin.R", .078, .070, 0, 1), ("foot.L", .060, .040, 0, 1), ("foot.R", .064, .044, 0, 1)]
SKIRT = Skirt("coat", "hips", [[(.072 * s, y * a, .985), (.076 * s, y * b, .555), (.074 * s, y * c, .125)]
                               for s, y, a, b, c in ((1, -1, .118, .138, .138), (1, 1, .116, .136, .136), (-1, 1, .116, .136, .136), (-1, -1, .118, .138, .138))],
              LEGS, [(0, 1, .52), (1, 2, .34), (2, 3, .52)], form=9.0, calm=2.4, bend=85.0, open_=[(.80, -.60, 0), (.62, .78, 0), (-.62, .78, 0), (-.80, -.60, 0)], flat=.058, beyond=.080)
TAILS = Tails("cape", "chest", [[(.078 * s, .150, 1.46), (.084 * s, .168, 1.15), (.086 * s, .196, .79)] for s in (1, -1)],
              [("hips", .150, .140, 0, 1), ("spine", .140, .145, 0, 1), ("chest", .148, .135, 0, .70), ("coat2_1", .040, .045, 0, 1), ("coat3_1", .040, .045, 0, 1), ("coat2_2", .045, .045, 0, 1), ("coat3_2", .045, .045, 0, 1)],
              [(0, 1, .80)], form=4.0, calm=3.0, bend=60.0, open_=[(.75, .65, 0), (-.75, .65, 0)])
HAIR = Strands("hair", "head", [[(0, .085, 1.800), (0, .118, 1.640), (0, .150, 1.460)]], [("spine", .13, .14, 0, 1), ("chest", .160, .145, 0, .70), ("head", .088, .100, .32, .70)], form=12.0, calm=4.0, bend=60.0, open_=[(0, 1, 0)], beyond=.145)


# ------------------------------------------------------------------------------------------- body


def zigzag(knots, angle):
    """Folds round an upright axis: `knots` are (degrees, height -1 to 1), straight between them."""
    spots = sorted(knots)
    spots = [(spots[-1][0] - 360.0, spots[-1][1])] + spots + [(spots[0][0] + 360.0, spots[0][1])]
    return np.interp(angle, [s[0] for s in spots], [s[1] for s in spots])


def sheet(c, rings, knots, thick, low, high, soft=0.0, turn=0.0):
    """A sheet of cloth hanging round an upright axis, laid in folds. `rings`: (height, middle (x, y), half sizes (x, y), how deep the
    folds are) from the top down; `turn`: degrees by which the folds run round from the top to the foot."""
    found = c._near((-.6, -.6, low), (.6, .6, high))
    where, x, y, z = found
    heights = [r[0] for r in rings][::-1]
    pick = lambda values: np.interp(z.ravel(), heights, values[::-1]).astype(np.float32)[None, None, :]
    mx, my, a, b, deep = (pick([r[1][0] for r in rings]), pick([r[1][1] for r in rings]), pick([r[2][0] for r in rings]), pick([r[2][1] for r in rings]), pick([r[3] for r in rings]))
    u, v = (x - mx) / a, (y - my) / b
    far, mean = np.sqrt(u * u + v * v), (a + b) / 2
    angle = np.degrees(np.arctan2(v, u)) % 360.0 + pick([turn * (rings[0][0] - r[0]) / (rings[0][0] - rings[-1][0]) for r in rings])
    fold, slope = zigzag(knots, angle % 360.0), (zigzag(knots, (angle + 1.0) % 360.0) - zigzag(knots, (angle - 1.0) % 360.0)) / math.radians(2.0)
    out = (far * mean - mean - deep * fold) / np.sqrt(1.0 + (deep * slope / mean) ** 2)
    new = np.maximum(out, -out - np.float32(thick))
    new = np.maximum(new, np.maximum(np.float32(low) - z, z - np.float32(high)))
    c._mix(where, new.astype(np.float32), soft)
    return c


# no groove right at the sides (0 and 180): there the thighs are nearest to the cloth
FOLDS = [(270, .2), (287, 1.0), (306, -.9), (324, .7), (339, .2), (357, 1.0), (14, .5), (36, -1.0), (60, 1.0), (84, -.8), (105, .9), (128, -1.0), (150, .4), (166, .5), (183, 1.0), (202, .4), (220, -1.0), (243, .9), (258, -.1)]


def coat(w):
    """The long coat with its sleeves. Under the belt it is a sheet in folds, slit in front up to the belt."""
    c, j = w.clay(CLOTH, 2550, TRUNK + ARMS, (SKIRT,), .042), JOINTS
    c.limb([(0, .045, 1.650), (0, .042, 1.590), (0, .028, 1.41), (0, .006, 1.16), (0, .002, 1.02)], [(.064, .060), (.118, .086), (.155, .117), (.135, .113), (.134, .113)], facets=COAT)
    for s in (1, -1):
        sh, el, wr = (v3((j[k][0] * s, j[k][1], j[k][2])) for k in ("shoulder", "elbow", "wrist"))
        end = el + (wr - el) * .97
        c.limb([(s * .055, .045, 1.622), sh, el, end], [.056, .068, .060, .058], soft=.03, facets=SLEEVE, roll=s * 10)
        c.flat(end, unit(wr - el) + v3((0, .12, 0)), around=wr, reach=.15)
        c.limb([el * .22 + wr * .78, wr + (wr - el) * .2], [.030, .043], cut=True)      # the wrist comes out of a wide cuff
        c.gouge([(s * .333, 1.195), (s * .283, 1.255), (s * .238, 1.290)], [.004, .016, .004], [.004, .028, .004])  # where the elbow bends
    sheet(c, [(1.160, (0, .005), (.131, .109), 0), (1.08, (0, .003), (.1375, .1165), .002), (.98, (0, .002), (.153, .131), .009), (.75, (0, 0), (.169, .146), .026), (.45, (0, 0), (.171, .155), .035), (.10, (0, 0), (.163, .158), .041)],
          FOLDS, .018, .10, 1.15, soft=.012, turn=9)
    # (all strokes run out narrow, not flat: where one is wide and has no depth it is a plane, and shaves off what is beside it)
    for line, deep, wide, lean in (([(.046, 1.52), (.036, 1.34), (.014, 1.06), (.011, .94)], [.010, .022, .016, .004], [.014, .028, .022, .004], .75), ([(-.066, 1.38), (-.090, 1.20), (-.106, 1.03), (-.112, .92)], [.004, .022, .014, .004], [.004, .030, .026, .004], -.3),
                                   ([(.066, 1.36), (.080, 1.20), (.090, 1.03), (.094, .92)], [.004, .022, .014, .004], [.004, .030, .026, .004], .3)):
        c.gouge(line, deep, wide, lean=lean)
    for line, deep in (([(.020, 1.50), (.014, 1.24), (.014, 1.03), (.014, .92)], .024), ([(-.066, 1.48), (-.084, 1.24), (-.090, 1.03), (-.093, .92)], .026), ([(.088, 1.46), (.104, 1.24), (.113, 1.03), (.117, .92)], .024)):
        c.gouge(line, [.004, deep, deep * .6, .004], [.004, .034, .030, .004], view="back", lean=.3 if line[0][0] > 0 else -.3)
    for view in ("left", "right"):
        c.gouge([(.012, 1.33), (.002, 1.18), (-.008, 1.03), (-.014, .92)], [.004, .018, .012, .004], [.004, .030, .028, .004], view=view)
    c.limb([(.006, -.18, .05), (.003, -.18, .60), (0, -.18, 1.06)], [(.022, .11), (.013, .11), (.003, .11)], cut=True, facets=(0, 90, 180, 270))  # the slit
    c.limb([(0, .18, .05), (0, .18, .46), (0, .18, .70)], [(.020, .11), (.012, .11), (.003, .11)], cut=True, facets=(0, 90, 180, 270))    # the vent behind
    c.hem((0, 0), .160, .125, ((312, .28, .09), (345, .14, .07), (30, .22, .08), (64, .38, .09), (112, .16, .07), (150, .34, .09), (205, .15, .07), (236, .26, .08)))
    c.limb([(-.076, -.006, 1.628), (-.058, .086, 1.664), (.058, .086, 1.664), (.076, -.006, 1.628)], [.019, .024, .024, .019], soft=.02)  # its collar
    return c


def cape(w, c):
    """A pale cloth over the shoulders, torn, its two ends drawn together on the breast and two long tails behind. At 4 m the lantern
    leaves nothing of the coat but this."""
    p = w.clay(SHEET, 1020, ("spine", "chest", "arm", "forearm"), (TAILS,), .042)
    x, y, z = (np.float32(p.low[i] + p.step * np.arange(p.far.shape[i])) for i in range(3))
    x, y, z = x[:, None, None], y[None, :, None], z[None, None, :]
    angle = np.degrees(np.arctan2(y - .03, x)) % 360.0
    fold = zigzag([(262, .8), (290, -.6), (316, .9), (338, -.5), (2, .8), (28, -.5), (52, .8), (75, -.6), (96, .7), (118, -.8), (143, .7), (168, -.6), (190, .9), (212, -.6), (238, -.2)], angle)
    down = np.clip((1.62 - z) / .24, 0.0, 1.0)
    grown = c.far - .015 - down * (.013 + .014 * fold)
    hem = zigzag([(246, 1.375), (259, 1.410), (269, 1.315), (277, 1.245), (285, 1.325), (293, 1.415), (306, 1.365), (318, 1.43), (343, 1.36), (12, 1.375), (30, 1.41), (52, 1.35), (90, 1.39), (133, 1.35), (160, 1.40), (190, 1.35), (206, 1.375), (220, 1.445), (229, 1.385)], angle)
    p.far[:] = np.maximum(grown, np.maximum(hem - z, z - 1.652 - .14 * (y - .045))).astype(np.float32)
    neck = np.minimum(z - 1.405, (.10 * (z - 1.405) / .245 - np.abs(x - .012)) * .93)     # open in front: there the dark coat parts the face from the shoulders
    p.far[:] = np.maximum(p.far, np.where(y < .03, neck, -clay.FAR)).astype(np.float32)
    for s, foot, inner, outer, ray in ((1, .77, .012, .150, 27), (-1, .88, -.020, .138, 32)):          # two long tails behind, like folded wings
        rings = [(1.50, (0, .02), (.170, .128), .006), (1.28, (0, .02), (.170, .138), .012), (.98, (0, .02), (.172, .155), .018), (.72, (0, .02), (.182, .180), .022)]
        t = p.twin()
        sheet(t, rings, [(20, 0), (38, .9), (55, -.8), (70, .8), (86, -.6), (101, .9), (117, -.9), (133, .7), (149, -.5), (200, 0), (270, 0)], .015, foot, 1.48)
        torn = np.interp(x.ravel() * s, [inner, .030, .052, .074, .094, .118, outer], [foot + d for d in (.19, .02, .17, .0, .12, .05, .34)])[:, None, None]
        # its outer edge runs along a ray from the middle: a cut straight down would lie along the cloth and leave a lip as thin as paper
        side = x * s * math.sin(math.radians(ray)) - (y - .02) * math.cos(math.radians(ray))
        t.far[:] = np.maximum(t.far, np.maximum(np.maximum(np.maximum(.03 - y, side), inner - x * s), (torn - z) * .30)).astype(np.float32)
        p.add(t, .004)
    return p


def trouser(d, hip, knee, ankle, sizes, end, tears):
    """As look_dead.leg, but with six flat sides: the long corner of its four comes through the coat."""
    down, cuff = unit(ankle - knee), knee + (ankle - knee) * end
    d.limb([hip, knee, cuff + down * .03], sizes, soft=.03, facets=(270, 325, 22, 82, 140, 205), sharp=9)
    d.flat(cuff, down, around=cuff, reach=.15)
    for angle, high, wide in tears:
        way = v3((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0))
        d.notch(cuff - down * high + way * .05, cuff + down * .04 + way * .05, wide, way, .05)


def legs(w):
    """Each trouser leg by itself, so that the two cannot grow together. Its right foot has its boot, its left one is bare."""
    for s in (1, -1):
        side = ".L" if s > 0 else ".R"
        hip, knee, ankle = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("hip", "knee", "ankle"))
        d = w.clay(DARK, 360 if s > 0 else 540, ("hips", "thigh" + side, "shin" + side, "foot" + side))
        d.limb([(s * .030, .0, 1.06), (s * .050, .0, .93)], [(.066, .080), (.062, .076)], soft=.03)
        trouser(d, hip, knee, ankle, [.060, .052, .056], .50 if s > 0 else .80, ((285, .14, .06), (35, .09, .05), (160, .13, .06)))
        if s < 0:
            mid = knee * .40 + ankle * .60
            d.limb([mid, ankle * .75 + mid * .25, ankle], [(.054, .058), (.048, .052), (.044, .050)], facets=BONE, sharp=10)
            clay.foot(d, ankle, (s * .08, -1), .285)
        else:
            f = w.small(knee * .40 + ankle * .60 + v3((0, -.05, 0)), .30, SKIN, 310, ("shin" + side, "foot" + side), soft=.012)
            f.limb([knee * .62 + ankle * .38, knee * .35 + ankle * .65, ankle], [.040, .036, .029], facets=BONE, sharp=9)
            clay.foot(f, ankle, (s * .08, -1), .255)


def head(w):
    """Thin and worn, the mouth a little open. Eyes and mouth are holes with dark behind them, like those under the Grappler's hood."""
    h = Head((0, -.012, 1.812), bow=4)
    skin, dark = w.small((0, .0, 1.765), .23, SKIN, 620, ("head", "chest"), step=.0042, soft=.030), w.small(h.middle, .16, DARK, 60, ("head",), step=.007)
    h.neck(skin, [(0, .045, 1.585)], .049)
    h.blob(skin, *h.SKULL)
    h.limb(skin, [(0, .030, .030), (0, .040, -.010), (0, .044, -.060), (0, .046, -.112)], [(.062, .052), (.059, .052), (.046, .047), (.026, .029)], .018, facets=(0, 90, 180, 240, 300), sharp=7)
    h.limb(skin, [(-.050, .070, .012), (0, .088, .019), (.050, .070, .012)], [.012, .013, .012], .014)                              # the brow
    h.limb(skin, [(0, .088, .012), (0, .098, -.014), (0, .108, -.038)], [(.009, .010), (.011, .012), (.017, .012)], .010)              # the nose
    for x in (1, -1):
        h.limb(skin, [(x * .060, .030, -.026), (x * .040, .074, -.034)], [.013, .011], .012)                                          # a cheekbone
        h.limb(skin, [(x * .058, -.010, -.030), (x * .046, .014, -.078), (x * .012, .046, -.110)], [.018, .018, .018], .02)             # the jaw
        h.blob(skin, (x * .050, .068, -.066), (.016, .030, .022), .012, cut=True)                                                      # the cheek has fallen in
        h.blob(skin, (x * .032, .098, -.008), (.021, .044, .0145), .005, cut=True)
        h.blob(dark, (x * .032, .052, -.008), (.026, .025, .020))
        h.blob(skin, (x * .079, -.012, -.010), (.007, .017, .029), .004)
    h.limb(skin, [(-.019, .100, -.086), (0, .104, -.077), (.019, .100, -.086)], [(.008, .030), (.0115, .030), (.008, .030)], .003, cut=True)
    h.blob(dark, (0, .058, -.080), (.025, .023, .019))
    front = w.small(h.middle, .20, DARK, 330, ("head",))
    h.blob(front, (0, -.022, .040), (.083, .099, .088))
    front.flat(h.at(0, .046, .070), h.f * .84 - h.u * .54, around=h.at(0, .10, -.02), reach=.20)
    front.flat(h.at(0, -.03, -.045), -h.u, around=h.at(0, -.03, -.10), reach=.17)
    grid = skin.twin().add(skin)

    def lies(spots, wide):
        """A wet strand that sticks to the skin: `spots` are ways out from the middle of the head."""
        out = [unit(h.s * a + h.f * b + h.u * c) for a, b, c in spots]
        path = [p + o * .003 for p, o in zip(grid.hit([h.at(0, .02, 0) + o * .20 for o in out], [-o for o in out]), out)]
        front.limb(path, [(wide * .8, .006)] + [(wide, .007)] * (len(path) - 2) + [(.003, .003)], soft=.004, side=h.s, step=.012)

    lies([(-.18, .50, .85), (-.44, .80, .50), (-.64, .78, .08), (-.68, .66, -.40), (-.50, .66, -.90)], .014)
    lies([(-.05, .60, .85), (-.06, .95, .55), (-.20, 1.0, .27)], .011)
    lies([(.20, .50, .85), (.50, .76, .50), (.70, .66, .06), (.74, .52, -.50)], .014)
    lies([(-.40, .20, .85), (-.80, .40, .35), (-.86, .36, -.15), (-.74, .34, -.75), (-.55, .20, -1.2)], .016)
    lies([(.40, .20, .85), (.84, .32, .35), (.90, .24, -.20), (.76, .20, -.80)], .017)
    back = w.small((0, .09, 1.69), .30, DARK, 400, ("head",), hems=(HAIR,), soft=.02)
    for x, y, foot, wide in ((-.056, .040, 1.50, .016), (-.026, .072, 1.38, .021), (.012, .074, 1.44, .019), (.046, .056, 1.36, .018), (.070, .022, 1.54, .014)):
        back.limb([h.on(x * .5, -.03, .119, .002), h.on(x, -y, .06, .006), (x * 1.10, y + .050, 1.70), (x * 1.15, y + .084, 1.60), (x * 1.25, y + .116, foot + .08), (x * 1.2, y + .122, foot)],
                  [(wide, .009), (wide * 1.1, .012), (wide * 1.1, .013), (wide, .012), (wide * .7, .009), (.004, .004)], soft=.006, side=(1, 0, 0), step=.015)


def body(w):
    cape(w, coat(w))
    legs(w)
    head(w)
    for s in (1, -1):
        el, wr, kn = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("elbow", "wrist", "knuckles"))
        clay.hand(w.small(wr + DOWN * .1, .21, SKIN, 400, ("forearm", "hand", "fingers"), soft=.010), wr - unit(wr - el) * .03, kn - wr, (s, 0, .45), (0, -1, 0), .262, curl=(12, 20, 16), spread=6)
    return w.body()


def even(piece, reach=.075):
    """Evens out how the pale cloth hangs on the bones: each point takes the mean of what is round it. Where two neighbours hang on
    different bones it would fold sharply as soon as an arm is lifted. (Not the tails: they hang apart.)"""
    mesh, many = piece.data, len(piece.vertex_groups)
    points, weight = np.array([v.co[:] for v in mesh.vertices]), np.zeros((len(mesh.vertices), many))
    for v in mesh.vertices:
        for g in v.groups:
            weight[v.index, g.group] = g.weight
    near = np.maximum(0.0, 1.0 - (np.linalg.norm(points[:, None] - points[None], axis=2) / reach) ** 2) ** 2
    near /= near.sum(axis=1, keepdims=True)
    tail = (1.0 - moves._smooth(1.35, 1.44, points[:, 2])) * moves._smooth(.04, .09, points[:, 1]) * (1.0 - moves._smooth(.15, .20, np.abs(points[:, 0])))
    weight = weight * tail[:, None] + (near @ (near @ weight)) * (1.0 - tail[:, None])
    weight = np.where(weight >= np.sort(weight, axis=1)[:, -4][:, None], weight, 0.0)              # no point hangs on more than four
    weight /= weight.sum(axis=1, keepdims=True)
    for g in piece.vertex_groups:
        g.remove(range(len(points)))
        for v in np.nonzero(weight[:, g.index] > .001)[0].tolist():
            g.add([v], float(weight[v, g.index]), "REPLACE")


class Bones(Body):
    """A body whose pieces may each hang on another cloth."""

    def small(self, middle, reach, material, triangles, bones=None, step=.0045, soft=.012, hems=(), **more):
        made_ = super().small(middle, reach, material, triangles, bones, step, soft, **more)
        self.bones[-1] = (bones, hems, soft)
        return made_

    def body(self):
        pieces = []
        for (stuff, material, many, more), (bones, hems, soft) in zip(self.clays, self.bones):
            pieces.append(moves.weigh(stuff.skin(self.collection, material, many, **more), self.rig, bones, self.thick, soft, hems or ()))
            if material == SHEET:
                even(pieces[-1])
            print("piece", material, len(pieces[-1].data.polygons))
        whole = kit.join(pieces, self.name)
        kit.unwrap(whole)
        moves.fasten(whole, self.rig)
        return whole


# ------------------------------------------------------------------------------------------- its moves
# Places in metres, angles in degrees away from the rest pose: see tools/figure.py.


def angles(turn, side):
    """A turn as the (forward, out, twist) that tools/figure.py makes it from."""
    a, right = turn.to_euler("XYZ"), -1.0 if side == ".R" else 1.0
    return -math.degrees(a.x), -right * math.degrees(a.y), right * math.degrees(a.z)


class Clips(moves.Moves):
    """Moves, with two hands that hold the coat shut. The line "coat hand.L": (share, ahead, up) is 1 while that hand is on the breast,
    wherever the breast is, and 0 when it has let go; the other two numbers move it there, in metres. `air`: see Drape.swing."""

    def __init__(self, rig, *hems):
        super().__init__(rig, *hems)
        # the left hand lies high, across the breast, the right one lower, under it
        self.grip = {".L": self.hand(".L", (-.022, -.108, 1.432), (-.86, -.16, .40), (-.12, -1, .12), deep=.085, off=.030),
                     ".R": self.hand(".R", (.020, -.120, 1.262), (.90, -.18, .20), (.12, -1, .12), deep=.085, off=.030)}
        self.elbow = {".L": (.42, .10, -.90), ".R": (-.46, .10, -.88)}
        self.weather = {}

    def blown(self, **weather):
        """What the air does to the cloth in the next clip: coat={...}, cape={...}, hair={...}."""
        self.weather = weather

    def _keep(self, name, poses, loop, late, air, after=None, before=None):
        poses, n = [dict(p) for p in poses], len(poses)
        for bone, seconds in (late or {}).items():                        # as moves.Moves does it, but before the hands are put on the coat
            line, times, behind = np.array([p.get(bone, (0.0, 0.0, 0.0)) for p in poses], dtype=np.float64), np.arange(n, dtype=np.float64), seconds * kit.FPS
            when = (times - behind) % (n - 1) if loop else np.clip(times - behind * moves._smooth(0.0, 0.3 * kit.FPS, times) * moves._smooth(0.0, 0.3 * kit.FPS, n - 1 - times), 0.0, n - 1)
            for i in range(3):
                line[:, i] = np.interp(when, times, line[:, i])
            for p, row in zip(poses, line):
                p[bone] = tuple(row)
        for p in poses:
            self._on_the_coat(p)
        for cloth in self.hems:
            cloth.air = self.weather.get(cloth.name, {})
        self.weather = {}
        return super()._keep(name, poses, loop, None, air, after, before)

    def _on_the_coat(self, p):
        """Works out where the breast is, and lays the hands there that hold the coat."""
        if not any(p.get("coat hand" + s, (0.0,))[0] > 0.0 for s in (".L", ".R")):
            return
        turn, place = self.poser.solve({k: v for k, v in p.items() if not k.startswith("pin hand")})
        chest, at = turn["chest"], place["chest"]
        for side, (pin, face) in self.grip.items():
            share, ahead, up = p.get("coat hand" + side, (0.0, 0.0, 0.0))
            if share <= 0.0:
                continue
            spot = at + chest @ (clay.Vector(pin) + clay.Vector((0, -ahead, up)) - self.poser.head["chest"])
            face, aim = chest @ face, chest @ clay.Vector(self.elbow[side])
            held = p.get("hold hand" + side, 1.0) if "pin hand" + side in p else 0.0
            if held > 0.0:                                                # between the coat and another place it holds
                old = moves.figure._turn(p["face hand" + side], "hand" + side, True) if "face hand" + side in p else face
                spot = clay.Vector(p["pin hand" + side]).lerp(spot, share)
                face = old.to_quaternion().slerp(face.to_quaternion(), share).to_matrix()
                aim = clay.Vector(p.get("aim elbow" + side, aim)).lerp(aim, share)
                share = max(held, share)
            p["pin hand" + side], p["face hand" + side], p["aim elbow" + side], p["hold hand" + side] = tuple(spot), angles(face, side), tuple(aim), share


FISTS = {"coat hand.L": (1, 0, 0), "coat hand.R": (1, 0, 0), "fingers.L": (0, -48, 0), "fingers.R": (0, -48, 0)}


def walk_loop(m, need):
    """Small stiff steps, the head thrown back: it still looks up to where it came from, and both hands hold the coat shut."""
    def stiff(phase):
        step, limp = wave(2 * phase, .06), wave(phase, .29)                      # without its boot the left leg is the shorter one: on it the body sinks
        return {"at": (.006 * limp, 0, -.013 * limp), "hips": (-1.0, 3.2 * wave(phase, .18), 0), "spine": (-1.5 + 1.0 * step, -2.2 * wave(phase, .14), 0), "chest": (-3.5 + 1.2 * wave(2 * phase, -.02), -2.4 * wave(phase, .08), 0),
                "head": (-34.0 + 4.0 * wave(2 * phase, -.14), 7.0 * wave(phase, -.10), 6.0 * wave(phase, .28)), **FISTS,
                "coat hand.L": (1, .004 * step, .004 * step), "coat hand.R": (1, 0, .005 * wave(2 * phase, -.1))}
    m.walk("walk-loop", 1.3, 1.0, stance=.58, lift=.035, lean=0.0, bob=.024, sway=.040, hip_twist=5.0, swing=0.0, heel=22.0, extra=stiff, late={"head": .08})


WINGS = [(1.0, -.28, 0), (.80, .30, 0), (-.80, .30, 0), (-1.0, -.28, 0)]   # where the coat opens to in the air: to both sides, two tails each


def dive_loop(m, need):
    """Head first and steep. The gaze holds its place on the deck and does not move; behind it the body shakes in the air, and the
    coat, open now, and the pale cloth stream up as wide as they are."""
    seconds, lines = 1.0, {}
    for f in range(31):
        phase, now = f / 30, f / 30 * seconds
        a, b, quick = wave(phase), wave(phase, .3), wave(3 * phase, .1)
        p = {"at": (.012 * a, .24 + .006 * quick, -.035 + .012 * wave(2 * phase, .2)), "hips": (150 + 1.5 * b, 2.0 * a, 4.0 * b), "spine": (-7 + 1.2 * quick, 1.5 * wave(phase, .1), -3.0 * wave(phase, .2)),
             "chest": (-9 - 1.0 * wave(3 * phase, .25), -1.5 * a, -2.5 * wave(phase, .15)), "head": (-46 - 1.5 * b, -2.0 * a, 1.5 * b),
             "arm.L": (-26 + 3 * wave(2 * phase, .1), -13 + 2.5 * wave(3 * phase), 0), "arm.R": (-22 + 3 * wave(2 * phase, .45), -10 + 2.5 * wave(3 * phase, .4), 0),
             "forearm.L": (8 + 5 * wave(3 * phase, -.12), 0, 0), "forearm.R": (12 + 5 * wave(3 * phase, .28), 0, 0), "hand.L": (0, 10 * wave(3 * phase, -.25), 0), "hand.R": (0, 10 * wave(3 * phase, .15), 0),
             "fingers.L": (0, 8 + 14 * wave(3 * phase, -.4), 0), "fingers.R": (0, 4 + 14 * wave(3 * phase, 0), 0),
             "thigh.L": (4 + 3 * wave(2 * phase, .3), 1, 0), "thigh.R": (-7 + 3 * wave(2 * phase, .8), 2, 0), "shin.L": (-16 + 6 * wave(2 * phase, .1), 0, 0), "shin.R": (-9 + 6 * wave(2 * phase, .6), 0, 0),
             "foot.L": (-38 + 6 * wave(3 * phase, .2), 0, 0), "foot.R": (-34 + 6 * wave(3 * phase, .7), 0, 0)}
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    m.blown(coat={"blow": 25.0, "gust": 22.0, "ways": WINGS, "slack": (1.3, 2.6, 1.3), "bend": 45.0}, cape={"blow": 11.0, "gust": 17.0, "bend": 45.0}, hair={"gust": 7.0, "form": 1.5, "bend": 45.0})
    m.play("dive-loop", seconds, lines, air=(0, 0, 17.0))


def on_toes(m, side, spot, pitch, turn=0.0):
    """(pin, face) for a foot whose toes stand at `spot`, the heel up by -pitch degrees."""
    bone, face = "foot" + side, (pitch, 0.0, turn)
    return tuple(clay.Vector(spot) + moves.figure._turn(face, bone, True) @ (m.poser.head[bone] - m.poser.tail[bone])), face


def toes(m, pose, side):
    """Where the toes of a foot stand in a pose."""
    bone = "foot" + side
    return clay.Vector(pose["pin " + bone]) - moves.figure._turn(pose["face " + bone], bone, True) @ (m.poser.head[bone] - m.poser.tail[bone])


def on_deck(m, side, x, y, turn=0.0):
    """A hand flat on the planks, fingers ahead and a little out."""
    s = 1 if side == ".L" else -1
    return m.hand(side, (x * s, y, .012), (s * (.15 + turn), -1, -.06), (0, -.06, 1), deep=.095, off=.036)


def crouched(m):
    """How it holds itself once it is down: the left foot flat under it, the right one on its toes where the walk will find it, the
    right hand on the planks, the left one beside it on its back; the trunk folded over them, the head hanging."""
    toe = clay.Vector(m.first("walk-loop")["pin foot.R"]) - moves.figure._turn(m.first("walk-loop")["face foot.R"], "foot.R", True) @ (m.poser.head["foot.R"] - m.poser.tail["foot.R"])
    right, left = on_deck(m, ".R", .185, -.47, .1), m.hand(".L", (.300, -.10, .046), (.25, -.95, -.04), (.1, .10, -1), deep=.10, off=.030)
    foot = on_toes(m, ".R", (toe.x - .012, toe.y, .034), -56, 8)
    return {"at": (0, .175, -.612), "hips": (51, 0, 6), "spine": (27, 0, -5), "chest": (33, -4, -8), "head": (36, 6, 10), "pin foot.L": (.098, -.085, .085), "face foot.L": (0, 0, 12), "pin foot.R": foot[0], "face foot.R": foot[1],
            "aim knee.L": (.50, -1, .25), "aim knee.R": (-.62, -1, -.1), "pin hand.R": right[0], "face hand.R": right[1], "aim elbow.R": (-.9, .5, .2), "fingers.R": (0, 6, 0),
            "pin hand.L": left[0], "face hand.L": left[1], "aim elbow.L": (.9, .6, .3), "fingers.L": (0, -26, 0)}


def land(m, need):
    """The game starts it a tenth of a second before the impact. In that time the legs whip under it and the coat snaps open; then both
    feet and one hand strike, everything folds over them, too far and a little back, and the cloth comes down last."""
    need("walk-loop"), need("dive-loop")
    k = crouched(m)
    low = lambda key, *more: tuple(a + b for a, b in zip(k[key], more))
    lines = {
        "at": [(.034, (0, .24, -.12)), (.067, (0, .235, -.25)), (.10, (0, .225, -.385)), (.19, low("at", 0, .01, -.040)), (.32, low("at", 0, 0, .016)), (.43, low("at", 0, 0, -.003)), (.5, k["at"])],
        "hips": [(.034, (124, 0, 2)), (.067, (94, 0, 0)), (.10, (72, 0, 3)), (.20, low("hips", 4, 0, 2)), (.33, low("hips", -2, 0, 0)), (.5, k["hips"])],
        "spine": [(.05, (6, 0, 0)), (.10, (14, 0, -2)), (.22, low("spine", 5, 0, 0)), (.36, low("spine", -2, 0, 0)), (.5, k["spine"])],
        "chest": [(.05, (4, 0, 0)), (.10, (10, 0, 0)), (.235, low("chest", 6, 2, 0)), (.38, low("chest", -3, 0, 0)), (.5, k["chest"])],
        "head": [(.05, (-38, 0, 0)), (.10, (-18, 0, 0)), (.26, low("head", 9, 0, -4)), (.41, low("head", -5, 0, 3)), (.5, k["head"])],
        "thigh.L": [(.034, (45, 4, 0)), (.067, (86, 8, 0)), (.10, (98, 10, 0)), (.5, (98, 10, 0))], "thigh.R": [(.034, (30, 5, 0)), (.067, (68, 8, 0)), (.10, (80, 10, 0)), (.5, (80, 10, 0))],
        "shin.L": [(.034, (-58, 0, 0)), (.067, (-98, 0, 0)), (.10, (-82, 0, 0)), (.5, (-82, 0, 0))], "shin.R": [(.034, (-52, 0, 0)), (.067, (-102, 0, 0)), (.10, (-96, 0, 0)), (.5, (-96, 0, 0))],
        "pin foot.L": [(0, None), (.10, k["pin foot.L"]), (.5, k["pin foot.L"])], "face foot.L": [(0, (110, 0, 6)), (.05, (50, 0, 8)), (.10, (4, 0, 12)), (.14, k["face foot.L"]), (.5, k["face foot.L"])],
        "pin foot.R": [(0, None), (.10, k["pin foot.R"]), (.5, k["pin foot.R"])], "face foot.R": [(0, (100, 0, 6)), (.05, (0, 0, 6)), (.10, k["face foot.R"]), (.5, k["face foot.R"])],
        "aim knee.L": [(0, (.2, -1, .1)), (.10, k["aim knee.L"]), (.5, k["aim knee.L"])], "aim knee.R": [(0, (-.2, -1, .1)), (.10, k["aim knee.R"]), (.5, k["aim knee.R"])],
        "arm.R": [(.05, (30, 6, 0)), (.10, (70, 0, 0)), (.5, (70, 0, 0))], "forearm.R": [(.05, (40, 0, 0)), (.10, (10, 0, 0)), (.5, (10, 0, 0))],
        "pin hand.R": [(0, None), (.10, k["pin hand.R"]), (.5, k["pin hand.R"])], "face hand.R": [(.05, k["face hand.R"]), (.5, k["face hand.R"])],
        "aim elbow.R": [(0, k["aim elbow.R"]), (.5, k["aim elbow.R"])], "fingers.R": [(.05, (0, 16, 0)), (.10, (0, 12, 0)), (.16, (0, 5, 0)), (.5, k["fingers.R"])],
        "arm.L": [(.05, (-50, 14, 0)), (.12, (-74, 30, 0)), (.20, (-66, 40, 0)), (.34, (10, 24, 0)), (.5, (20, 10, 0))], "forearm.L": [(.10, (12, 0, 0)), (.24, (34, 0, 0)), (.36, (20, 0, 0)), (.5, (20, 0, 0))],
        "hand.L": [(.12, (-20, 0, 0)), (.26, (22, 0, 0)), (.5, (0, 0, 0))], "pin hand.L": [(.17, None), (.36, k["pin hand.L"]), (.5, k["pin hand.L"])], "face hand.L": [(.30, k["face hand.L"]), (.5, k["face hand.L"])],
        "aim elbow.L": [(0, k["aim elbow.L"]), (.5, k["aim elbow.L"])], "fingers.L": [(.10, (0, 14, 0)), (.36, (0, -8, 0)), (.5, k["fingers.L"])],
        "foot.L": [(.5, (0, 0, 0))], "foot.R": [(.5, (0, 0, 0))]}
    deck = [(0, -9.0), (.066, -9.0), (.0999, -.2), (.10, 0.0), (.5, 0.0)]
    now, stream = np.arange(16) / 30, lambda seconds, speeds: np.interp(np.arange(16) / 30, seconds, speeds)[:, None] * np.array([0.0, 0.0, 1.0])
    # up until it strikes; then what the cloth still has of the fall throws it down
    slam, back = stream([0, .10, .14, .26, .38, .5], [17.0, 17.0, -4.0, -5.0, 0.0, 0.0]), np.interp(now, [0, .06, .12, .26, .38, .5], [0.0, 0.0, 6.0, 5.0, 0.0, 0.0])[:, None] * np.array([0.0, 1.0, 0.0])
    m.blown(coat={"blow": [(0, 25.0), (.03, 70.0), (.12, 58.0), (.20, 8.0), (.30, 0.0), (.5, 0.0)], "gust": [(0, 22.0), (.12, 12.0), (.3, 0.0), (.5, 0.0)], "ways": WINGS, "slack": (1.6, 2.8, 1.6), "deck": deck},
            cape={"blow": [(0, 11.0), (.10, 14.0), (.20, 0.0), (.5, 0.0)], "gust": [(0, 17.0), (.2, 6.0), (.3, 0.0), (.5, 0.0)], "form": [(0, 4.0), (.14, 4.0), (.26, 40.0), (.5, 40.0)], "deck": deck, "air": slam + back},
            hair={"gust": [(0, 7.0), (.12, 0.0), (.5, 0.0)], "form": 1.5, "calm": [(0, 4.0), (.10, 4.0), (.16, 11.0), (.5, 11.0)], "deck": deck})
    m.play("land", 0.5, lines, air=stream([0, .10, .16, .30, .5], [17.0, 17.0, 2.0, -2.0, 0.0]), after="dive-loop")


def recover(m, need):
    """Two seconds. For the first one it stays down: the back heaves once, as if it still had breath, the fingers move, the wet cloth
    settles. Then it unrolls from the hips upward; the first thing a hand does is to shut the coat; the head comes last."""
    need("land"), need("walk-loop")
    k, end = crouched(m), m.first("walk-loop")
    toe, pitch = toes(m, k, ".R"), end["face foot.R"][0]
    heel = {s: on_toes(m, ".R", (toe.x + .012 * w, toe.y, z), a, 8 * (1 - w)) for s, a, w, z in ((1.05, -58, 0, .036), (1.35, -40, .3, .022), (1.6, -24, .7, .010), (1.82, pitch - 3, 1, .004))}
    low = lambda key, *more: tuple(a + b for a, b in zip(k[key], more))
    lines = {
        "at": [(0, k["at"]), (.14, low("at", 0, 0, -.010)), (.52, low("at", 0, -.003, .012)), (.80, low("at", 0, .003, -.008)), (.98, low("at", .018, -.030, -.012)), (1.24, (.028, .115, -.345)), (1.50, (.020, .064, -.150)), (1.76, (.000, .016, -.066))],
        "hips": [(.14, low("hips", 2, 0, 0)), (.52, low("hips", -1.5, 0, 0)), (.82, low("hips", 2, 0, 0)), (1.0, low("hips", 5, 2, 0)), (1.24, (62, 2, 2)), (1.50, (35, 0, 0)), (1.76, (8, 0, 0))],
        "spine": [(.16, low("spine", 3, 0, 0)), (.55, low("spine", -4, 0, 0)), (.85, low("spine", 2, 0, 0)), (1.02, low("spine", 3, 0, 0)), (1.30, (33, 0, 0)), (1.56, (21, 0, 0)), (1.82, (3, 0, 0))],
        "chest": [(.18, low("chest", 2, 0, 0)), (.57, low("chest", -7, 0, 2)), (.88, low("chest", 1, 0, 0)), (1.06, low("chest", 2, 0, 0)), (1.38, (35, 0, 0)), (1.62, (22, 0, 0)), (1.86, (1, 0, 0))],
        "head": [(.20, low("head", 3, 0, 0)), (.62, low("head", -6, 0, -3)), (.92, low("head", 0, 0, 0)), (1.16, low("head", 3, -4, -4)), (1.46, (50, 10, 4)), (1.66, (33, 26, 9)), (1.84, (-2, 21, 8))],
        "pin foot.R": [(1.05, heel[1.05][0]), (1.35, heel[1.35][0]), (1.6, heel[1.6][0]), (1.82, heel[1.82][0])], "face foot.R": [(1.05, heel[1.05][1]), (1.35, heel[1.35][1]), (1.6, heel[1.6][1]), (1.82, heel[1.82][1])],
        "pin foot.L": [(1.36, k["pin foot.L"]), (1.50, low("pin foot.L", 0, -.012, .024)), (1.70, low("pin foot.L", -.006, -.10, .054))], "face foot.L": [(1.30, k["face foot.L"]), (1.56, (-14, 0, 8)), (1.75, (2, 0, 3))],
        "aim knee.L": [(1.0, k["aim knee.L"]), (1.6, (.15, -1, .1)), (2.0, (0, -1, 0))], "aim knee.R": [(1.0, k["aim knee.R"]), (1.6, (-.2, -1, 0)), (2.0, (0, -1, 0))],
        # its fingers claw at the planks: their tips stay where they are, and the hand arches over them
        "pin hand.R": [(.30, k["pin hand.R"]), (.44, low("pin hand.R", 0, -.006, .040)), (.60, low("pin hand.R", 0, .002, .014)), (.74, low("pin hand.R", 0, -.006, .050)), (.95, low("pin hand.R", 0, .010, .010)), (1.10, low("pin hand.R", 0, .010, .010)), (1.36, (-.20, -.38, .46))],
        "face hand.R": [(1.10, k["face hand.R"]), (1.36, (30, 0, -10))],
        "coat hand.R": [(0, (0, 0, 0)), (1.36, (0, 0, 0)), (1.80, (1, 0, 0))], "aim elbow.R": [(1.2, k["aim elbow.R"]), (1.5, (-.8, .5, -.4))],
        "fingers.R": [(.30, (0, 6, 0)), (.44, (0, -24, 0)), (.60, (0, -8, 0)), (.74, (0, -30, 0)), (.95, (0, -2, 0)), (1.18, (0, 2, 0)), (1.40, (0, -30, 0)), (1.72, (0, -14, 0)), (1.86, (0, -52, 0))],
        "pin hand.L": [(.90, k["pin hand.L"]), (1.02, low("pin hand.L", -.015, .012, .070)), (1.16, low("pin hand.L", -.06, .02, .13))], "face hand.L": [(1.00, k["face hand.L"]), (1.22, (40, 0, -20))],
        "coat hand.L": [(0, (0, 0, 0)), (1.00, (0, 0, 0)), (1.42, (1, 0, 0))], "aim elbow.L": [(1.0, k["aim elbow.L"]), (1.4, (.9, .3, -.3))],
        "fingers.L": [(.50, (0, -26, 0)), (.70, (0, -34, 0)), (.95, (0, -24, 0)), (1.20, (0, -10, 0)), (1.46, (0, -52, 0))]}
    # the coat lies as it fell until the body rises; the hair clings to the head and does not fly
    m.blown(coat={"deck": 0.0, "slack": [(0, (1.6, 2.8, 1.6)), (.95, (1.6, 2.8, 1.6)), (1.55, (1, 1, 1))]}, cape={"deck": 0.0, "form": [(0, 40.0), (1.4, 40.0), (1.8, 4.0)]},
            hair={"hang": True, "deck": 0.0, "form": [(0, 1.5), (.9, 1.5), (1.25, 180.0), (1.5, 460.0), (2.0, 460.0)], "calm": [(0, 11.0), (.15, 6.0), (.9, 6.0), (1.25, 20.0), (1.5, 38.0), (2.0, 38.0)], "join": .22})
    m.play("recover", 2.0, lines, after="land", before="walk-loop")


def take_off(m, need):
    """It gives way; then something has it by the shoulders. They go first, with a jerk; the head falls on the breast, the hands are
    torn from the coat and the arms fall, the feet are dragged together over the planks, and the toes leave them last."""
    need("walk-loop")
    p = m.first("walk-loop")
    add = lambda key, *more: tuple(a + b for a, b in zip(p.get(key, (0, 0, 0)), more))
    (x, y, z0), left, right = p["at"], p["pin foot.L"], p["pin foot.R"]
    rise = [(.38, -.035), (.46, .035), (.54, .115), (.62, .265), (.70, .56), (.80, 1.11), (.90, 1.84), (1.0, 2.76)]
    drag = lambda side, foot, far, up, pitch: on_toes(m, side, (foot[0] * .92, far, up), pitch)          # a foot that hangs from its ankle, the toes on the planks
    lt, rt = [drag(".L", left, *v) for v in ((-.330, .004, -8), (-.200, .018, -42), (-.075, .026, -62))], [drag(".R", right, *v) for v in ((.130, .022, -40), (.070, .036, -58), (.005, .046, -68))]
    # while the legs straighten the coat keeps its cut, or they would sweep it up behind them
    m.blown(coat={"deck": 0.0, "form": [(0, 9.0), (.18, 9.0), (.30, 45.0), (.62, 45.0), (.85, 9.0)], "calm": [(0, 2.4), (.18, 2.4), (.30, 7.0), (.62, 7.0), (.85, 2.4)]},
            cape={"deck": 0.0}, hair={"hang": True, "form": 90.0, "calm": 13.0})
    m.play("take_off", 1.0, {
        "at": [(.13, (x, y + .015, z0 - .070)), (.24, (x, y + .030, z0 - .130)), (.30, (x, y + .032, z0 - .136))] + [(s, (x * (1 - s), .03 * (1 - s), z)) for s, z in rise],
        "hips": [(.14, add("hips", 8, 0, 0)), (.28, add("hips", 15, 0, 0)), (.42, (10, 2, 2)), (.56, (-4, 1, 4)), (.68, (-11, 2, 6)), (.84, (-3, -2, 9)), (1.0, (-7, -1, 12))],
        "spine": [(.15, add("spine", 10, 0, 0)), (.28, add("spine", 16, 0, 0)), (.39, (-2, 0, 0)), (.55, (-7, 0, 0)), (.8, (-3, -1, 0)), (1.0, (-5, 0, 0))],
        "chest": [(.16, add("chest", 14, 0, 0)), (.28, add("chest", 22, 0, 0)), (.36, (-4, 0, 0)), (.50, (-10, 0, 0)), (.75, (-2, 0, 2)), (1.0, (-5, 0, 3))],
        "head": [(.18, add("head", 34, 0, 0)), (.29, (26, 4, 0)), (.38, (50, 6, 2)), (.50, (60, 8, 4)), (.68, (43, 4, 0)), (.84, (53, -3, -4)), (1.0, (47, 2, 0))],
        "coat hand.L": [(.33, (1, 0, 0)), (.44, (0, 0, 0)), (1.0, (0, 0, 0))], "coat hand.R": [(.31, (1, 0, 0)), (.41, (0, 0, 0)), (1.0, (0, 0, 0))],
        "pin hand.L": [(.33, p["pin hand.L"]), (.44, None), (1.0, None)], "pin hand.R": [(.31, p["pin hand.R"]), (.41, None), (1.0, None)],
        "arm.L": [(0, (16, 2, 0)), (.33, (16, 2, 0)), (.44, (4, 2, 0)), (.60, (-9, -9, 0)), (.76, (4, -13, 0)), (.90, (-1, -14, 0)), (1.0, (1, -15, 0))],
        "arm.R": [(0, (16, 2, 0)), (.31, (16, 2, 0)), (.41, (6, 4, 0)), (.56, (-11, -7, 0)), (.73, (3, -12, 0)), (.88, (-3, -14, 0)), (1.0, (-1, -15, 0))],
        "forearm.L": [(0, (88, -16, 0)), (.33, (88, -16, 0)), (.44, (46, -8, 0)), (.53, (6, 0, 0)), (.66, (20, 0, 0)), (.80, (7, 0, 0)), (1.0, (13, 0, 0))],
        "forearm.R": [(0, (88, -16, 0)), (.31, (88, -16, 0)), (.41, (50, -8, 0)), (.50, (6, 0, 0)), (.63, (22, 0, 0)), (.78, (7, 0, 0)), (1.0, (14, 0, 0))],
        "hand.L": [(.40, (0, 0, 0)), (.52, (18, 0, 0)), (.64, (-10, 0, 0)), (.80, (6, 0, 0)), (1.0, (2, 0, 0))], "hand.R": [(.37, (0, 0, 0)), (.49, (18, 0, 0)), (.61, (-10, 0, 0)), (.77, (6, 0, 0)), (1.0, (2, 0, 0))],
        "fingers.L": [(.34, (0, -48, 0)), (.48, (0, -6, 0)), (1.0, (0, -18, 0))], "fingers.R": [(.32, (0, -48, 0)), (.45, (0, -6, 0)), (1.0, (0, -18, 0))],
        "pin foot.L": [(.10, add("pin foot.L", 0, .002, -.004)), (.31, add("pin foot.L", 0, .002, -.004)), (.40, lt[0][0]), (.49, lt[1][0]), (.565, lt[2][0]), (.68, None), (1.0, None)],
        "face foot.L": [(.10, (0, 0, 0)), (.31, (0, 0, 0)), (.40, lt[0][1]), (.49, lt[1][1]), (.565, lt[2][1]), (1.0, (-66, 0, 0))],
        "pin foot.R": [(.12, right), (.31, right), (.40, rt[0][0]), (.49, rt[1][0]), (.565, rt[2][0]), (.70, None), (1.0, None)],
        "face foot.R": [(.12, p["face foot.R"]), (.31, p["face foot.R"]), (.40, rt[0][1]), (.49, rt[1][1]), (.565, rt[2][1]), (1.0, (-70, 0, 0))],
        "thigh.L": [(0, (12, 0, 0)), (.60, (10, 0, 0)), (.74, (5, 0, 0)), (.88, (12, 1, 0)), (1.0, (7, 0, 0))], "thigh.R": [(0, (4, 0, 0)), (.60, (2, 0, 0)), (.76, (9, 1, 0)), (1.0, (-1, 0, 0))],
        "shin.L": [(0, (-14, 0, 0)), (.60, (-14, 0, 0)), (.76, (-24, 0, 0)), (1.0, (-11, 0, 0))], "shin.R": [(0, (-18, 0, 0)), (.62, (-18, 0, 0)), (.80, (-28, 0, 0)), (1.0, (-16, 0, 0))],
        "foot.L": [(0, (-46, 0, 0)), (.70, (-46, 0, 0)), (1.0, (-40, 0, 0))], "foot.R": [(0, (-48, 0, 0)), (.72, (-48, 0, 0)), (1.0, (-42, 0, 0))]}, after="walk-loop")


def edge_loop(m, need):
    """Sideways along a side beam, to its own left, both hands on the rope: 5 m in 12 s, half a metre in a loop. It does not bend to the
    rope, it hangs back from it as stiff as a post, and looks up. Played backwards it goes to its right."""
    seconds, step, lines = 1.2, 5.0 / 12.0 * 1.2, {}

    def slide(phase, stance, middle):
        far, share = step * stance, phase / stance if phase < stance else (phase - stance) / (1 - stance)
        if phase < stance:
            return middle + far / 2 - far * share, 0.0
        return middle - far / 2 + far * share * share * (3 - 2 * share), math.sin(math.pi * share)

    for f in range(37):
        phase, now = f / 36, f / 36 * seconds
        a = wave(phase, .27)
        p = {"at": (.040 * wave(phase, .52), .172 + .010 * wave(2 * phase, .1), -.052 + .014 * wave(2 * phase, .30)), "hips": (-8, -4.5 * a, 4 * wave(phase, .1)), "spine": (-2, 3.0 * wave(phase, .22), 0), "chest": (-4 + 1.5 * wave(2 * phase, .2), 3.5 * wave(phase, .18), -4 * wave(phase, .1)),
             "head": (-24 + 4 * wave(2 * phase, .12), 6 * wave(phase, .05), 10 + 6 * wave(phase, .15)), "aim elbow.L": (.75, .25, -.8), "aim elbow.R": (-.75, .25, -.8)}
        for side, shift, middle in ((".L", 0.0, .180), (".R", .5, -.180)):
            s = 1 if side == ".L" else -1
            x, high = slide((phase + shift) % 1.0, .62, middle)
            p["pin foot" + side], p["face foot" + side] = (x, .062 + .02 * high, .085 + .060 * high), (-12 * high, 0, 10)
            p["aim knee" + side] = (.18 * s, -1, 0)
            x, high = slide((phase + shift + .20) % 1.0, .70, middle * 1.25)
            p["pin hand" + side], p["face hand" + side] = m.hand(side, (x, -.125, 1.085 + .055 * high), (-.10 * s, -.93, -.32 + .3 * high), (s * .20, -.28, .95), deep=.100, off=.044)
            p["fingers" + side] = (0, -60 + 42 * high, 0)
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    m.play("edge-loop", seconds, lines, late={"head": .10})


def shove(m, need):
    """One arm leaves the coat and sweeps the warden aside, from its left to its right, with the back of the hand, stiff as a gate. The
    whole body throws it; the other hand goes on holding the coat, and the head goes on looking up."""
    need("walk-loop")
    p = m.first("walk-loop")
    add = lambda key, *more: tuple(a + b for a, b in zip(p.get(key, (0, 0, 0)), more))
    face = lambda point, back: m.hand(".R", (0, 0, 0), point, back)[1]
    toe, (pitch, _y, out) = toes(m, p, ".R"), p["face foot.R"]
    heel = {s: on_toes(m, ".R", (toe.x, toe.y, toe.z + z), pitch + a, out + b) for s, a, b, z in ((.18, 5, 0, -.002), (.36, -16, 4, .012), (.56, -6, 1, .004))}     # it turns on its toes
    m.play("shove", 0.8, {
        "at": [(.16, add("at", .030, .022, -.030)), (.33, add("at", -.045, -.060, -.012)), (.50, add("at", -.050, -.050, -.004)), (.66, add("at", -.015, -.012, -.010))],
        "hips": [(.15, add("hips", -1, 2, 8)), (.33, add("hips", 3, -3, -13)), (.54, add("hips", 1, -1, -8))], "spine": [(.16, add("spine", 0, 2, 9)), (.35, add("spine", 3, -3, -12)), (.56, add("spine", 0, 0, -6))],
        "chest": [(.17, add("chest", 1, 3, 15)), (.37, add("chest", 3, -4, -21)), (.45, add("chest", 1, -4, -22)), (.62, add("chest", 0, 0, -8))], "head": [(.18, add("head", 2, -4, -29)), (.39, add("head", -5, 6, 40)), (.47, add("head", -4, 5, 41)), (.64, add("head", 0, 0, 18))],
        "coat hand.R": [(.04, (1, 0, 0)), (.15, (0, 0, 0)), (.60, (0, 0, 0)), (.8, (1, 0, 0))],
        "pin hand.R": [(.04, p["pin hand.R"]), (.17, (.17, -.27, 1.31)), (.23, (.15, -.50, 1.37)), (.28, (-.12, -.60, 1.40)), (.33, (-.43, -.50, 1.41)), (.39, (-.69, -.17, 1.39)), (.46, (-.71, .06, 1.31)), (.57, (-.55, .00, 1.10)), (.68, (-.31, -.24, 1.10))],
        "face hand.R": [(.04, p["face hand.R"]), (.17, face((.86, -.36, .30), (-.3, -1, .15))), (.23, face((.60, -.80, .12), (-.8, -.6, .1))), (.28, face((.25, -.97, .06), (-.97, -.25, .1))), (.33, face((-.25, -.97, .02), (-.97, .25, .1))), (.39, face((-.74, -.67, -.04), (-.67, .74, .1))),
                        (.46, face((-.96, .25, -.10), (.2, .95, .2))), (.57, face((-.62, -.20, -.76), (-.6, .4, .5))), (.69, face((.35, -.60, -.70), (-.55, -.7, .4)))],
        "aim elbow.R": [(.04, p["aim elbow.R"]), (.17, (-.75, -.55, -.50)), (.28, (-.75, .10, -.70)), (.39, (.1, .60, -.80)), (.57, (-.5, .7, -.5)), (.70, (-.7, .5, -.6))],
        "fingers.R": [(.04, (0, -48, 0)), (.17, (0, -34, 0)), (.30, (0, -6, 0)), (.42, (0, 8, 0)), (.50, (0, -16, 0)), (.64, (0, -30, 0)), (.78, (0, -48, 0))],
        "coat hand.L": [(.18, (1, .004, .014)), (.40, (1, 0, -.012)), (.62, (1, 0, .004))],
        "pin foot.L": [(.12, add("pin foot.L", 0, 0, -.004)), (.62, add("pin foot.L", 0, 0, -.004))], "face foot.L": [(.12, (0, 0, 0)), (.62, (0, 0, 0))],
        "pin foot.R": [(s, v[0]) for s, v in heel.items()], "face foot.R": [(s, v[1]) for s, v in heel.items()]},
        after="walk-loop", before="walk-loop", late={"head": .03})


def fall_loop(m, need):
    """It falls as it stood: on its back, stiff, both hands on the coat. Only the cloth and the hair are alive."""
    seconds, lines = 1.0, {}
    for f in range(31):
        phase, now = f / 30, f / 30 * seconds
        a, b = wave(phase), wave(phase, .27)
        p = {"at": (.010 * a, .02, .02 + .010 * b), "hips": (-82 + 1.8 * b, 2.2 * a, 1.5 * b), "spine": (-1.5, .6 * a, 0), "chest": (-3 + .5 * b, .6 * b, 0), "head": (-20 + 1.2 * wave(phase, .15), 2.0 * b, 2.5 * wave(phase, .1)), **FISTS,
             "coat hand.L": (1, 0, 0), "coat hand.R": (1, 0, 0), "thigh.L": (5 + 1.2 * a, 0, 0), "thigh.R": (-2 - 1.2 * a, 1, 0), "shin.L": (-5 - 1.5 * b, 0, 0), "shin.R": (-3 + 1.5 * b, 0, 0), "foot.L": (-26, 0, 0), "foot.R": (-20, 0, 0)}
        for key, value in p.items():
            lines.setdefault(key, []).append((now, value))
    # it lies on the back of its coat, which the legs keep from the air, and only the front of it stands up on both sides
    m.blown(coat={"blow": 11.0, "gust": 10.0, "ways": [(1, -.2, 0), (.1, .7, 0), (-.1, .7, 0), (-1, -.2, 0)], "slack": (1.5, .7, 1.5), "takes": (1, .68, .68, 1), "bend": 60.0}, cape={"blow": 12.0, "gust": 11.0, "ways": [(1, 0, 0), (-1, 0, 0)], "bend": 60.0}, hair={"gust": 9.0, "form": 1.5})
    m.play("fall-loop", seconds, lines, air=(0, 0, 13.0))


CLIPS = {"walk-loop": walk_loop, "dive-loop": dive_loop, "land": land, "recover": recover, "take_off": take_off, "edge-loop": edge_loop, "shove": shove, "fall-loop": fall_loop}


def clips(rig, only=()):
    return made(Clips(rig, SKIRT, TAILS, HAIR), CLIPS, only)


def build(only):
    w = Bones(NAME, .008, JOINTS, THICK, SKIRT, TAILS, HAIR)
    body(w)
    clips(w.rig)
    return kit.finish(NAME, only or None)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    sys.exit(0 if build([x for x in words if x != NAME]) else 1)
