"""moves.py: the clips of one figure, joined to each other, and cloth that swings by itself. Read figure.py first.

    hems = moves.Hems([(0.88, (0, .10), (.20, .19)), (0.65, (0, .06), (.24, .24)), (0.42, (0, .05), (.27, .28))], count=7)
    rig = figure.skeleton(collection, JOINTS, hems.bones())      # two bones for each of the seven chains, hung on the hips
    moves.weigh(coat, rig, BODY_BONES, thick=THICK, hems=hems)   # each piece of the body with the bones it may hang on
    ...                                                          # kit.join the pieces, then:
    moves.fasten(body, rig)
    m = moves.Moves(rig, hems)
    m.walk("walk-loop", 1.1, 1.2, late={"arm.L": .08, "arm.R": .08})
    m.act("shove", 0.8, {0.0: m.first("walk-loop"), 0.3: {...}, 0.8: m.first("walk-loop")}, after="walk-loop", before="walk-loop")

`after`, `before`: the clips it joins on to; the cloth then starts and ends as it hangs there. `late`: seconds by which a bone
comes behind the others: a hand, a head, a hanging arm. Nothing alive or dead moves all its joints at once.
"""
import math

import numpy as np
from mathutils import Euler, Matrix, Vector

import figure
import kit

THICK = {"hips": 0.12, "spine": 0.11, "chest": 0.13, "head": 0.09, "arm": 0.055, "forearm": 0.045, "hand": 0.03, "fingers": 0.02,
         "thigh": 0.085, "shin": 0.055, "foot": 0.035}
LIMB = ("arm", "forearm", "hand", "fingers")


def _smooth(low, high, value):
    t = np.clip((np.asarray(value, dtype=np.float64) - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------------------------------- cloth


class Hems:
    """A skirt, a coat's tails or a cloak: `count` chains of bones round the body that hang from the bone `parent`.
    `rings`: from the top to the hem (height z, middle (x, y), half sizes (x, y)); two rings more than one give two bones to a chain.
    `first`: where the first chain hangs, in degrees from the figure's left (+x) round to its back (+y); 270 is its front.
    `stiff`: how stubbornly it keeps its form (heavy cloth 1, rags 0.4). `leg`: how far the cloth keeps from the legs' bones."""

    def __init__(self, rings, count=7, parent="hips", first=270.0, stiff=1.0, leg=(0.125, 0.095), drag=1.6, name="hem"):
        self.rings, self.count, self.parent, self.stiff, self.leg, self.drag, self.name = rings, count, parent, stiff, leg, drag, name
        self.angles = [math.radians(first + 360.0 * k / count) for k in range(count)]
        self.points = np.array([[(x + math.cos(a) * hx, y + math.sin(a) * hy, z) for z, (x, y), (hx, hy) in rings] for a in self.angles])  # chain, ring, xyz
        self.parts = len(rings) - 1

    def bone(self, chain, part):
        return "%s%d_%d" % (self.name, chain + 1, part + 1)

    def bones(self):
        return [(self.bone(k, j), tuple(self.points[k, j]), tuple(self.points[k, j + 1]), self.bone(k, j - 1) if j else self.parent)
                for k in range(self.count) for j in range(self.parts)]

    def weights(self, points):
        """For points (n, 3): (how much each hangs on the cloth's bones at all, its share for each chain and part)."""
        z = np.array([r[0] for r in self.rings])
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))  # 0 at the top ring, 1 at the next ...
        middle = np.stack([np.interp(place, np.arange(len(z)), [r[1][i] for r in self.rings]) for i in (0, 1)], -1)
        size = np.stack([np.interp(place, np.arange(len(z)), [r[2][i] for r in self.rings]) for i in (0, 1)], -1)
        off = (points[:, :2] - middle) / size
        round_it = ((np.arctan2(off[:, 1], off[:, 0]) - self.angles[0]) / math.tau * self.count) % self.count
        low = np.floor(round_it).astype(int) % self.count
        share = _smooth(0.1, 0.9, round_it - np.floor(round_it))
        out, rows = np.zeros((len(points), self.count, self.parts)), np.arange(len(points))
        for j in range(self.parts):
            here = (_smooth(j - 0.28, j + 0.28, place) if j else 1.0) * (1.0 - _smooth(j + 0.72, j + 1.28, place) if j < self.parts - 1 else 1.0)
            out[rows, low, j] = here * (1.0 - share)
            out[rows, (low + 1) % self.count, j] = here * share
        gap = 0.35 * (z[0] - z[1])
        return 1.0 - _smooth(z[0] - gap, z[0] + gap, points[:, 2]), out

    def away(self, points):
        """How far points lie from the cloth as it hangs at rest, in metres."""
        z = np.array([r[0] for r in self.rings])
        place = np.interp(points[:, 2], z[::-1], np.arange(len(z))[::-1].astype(float))
        middle, size = (np.stack([np.interp(place, np.arange(len(z)), [r[k][i] for r in self.rings]) for i in (0, 1)], -1) for k in (1, 2))
        return np.abs(np.linalg.norm((points[:, :2] - middle) / size, axis=1) - 1.0) * size.mean(axis=1) + np.maximum(points[:, 2] - z[0], 0.0)

    def swing(self, poser, solved, loop, air=(0.0, 0.0, 0.0), begin=None, end=None, steps=8):
        """Adds to each frame of `solved` (what Poser.solve gave) the turns of the cloth's bones. `air`: how the air streams past
        the figure, m/s, one for the clip or one for each frame. Returns how it hangs at the first and the last frame."""
        n, dt = len(solved), 1.0 / kit.FPS / steps
        turns = np.array([np.array(t[self.parent]) for t, _p in solved])
        heads = np.array([np.array(p[self.parent]) for _t, p in solved])
        away = self.points - np.array(poser.head[self.parent])
        root = heads[:, None] + np.einsum("fij,kj->fki", turns, away[:, 0])
        rest = np.einsum("fij,kpj->fkpi", turns, self.points[:, 1:] - self.points[:, :-1])
        size = np.linalg.norm(self.points[:, 1:] - self.points[:, :-1], axis=2)
        out = np.stack([np.cos(self.angles), np.sin(self.angles), np.zeros(self.count)], -1)
        out = np.einsum("fij,kj->fki", turns, out)
        legs = [(b, tip, r) for b, tip, r in (("thigh", "shin", self.leg[0]), ("shin", "foot", self.leg[1]))]
        bars = np.array([[[np.array(p[b + s]), np.array(p[tip + s])] for b, tip, _r in legs for s in (".L", ".R")] for _t, p in solved])  # frame, bar, end
        radii = np.repeat([r for _b, _t, r in legs], 2)
        winds = np.array(air, dtype=np.float64)
        winds = np.broadcast_to(winds, (n, 3)) if winds.ndim == 1 else winds
        spring = self.stiff * np.array([75.0 / (1.0 + 0.9 * j) for j in range(self.parts)])
        damp = 2.0 * 0.30 * np.sqrt(np.maximum(spring, 20.0))
        ring_far = np.linalg.norm(self.points - np.roll(self.points, -1, axis=0), axis=2)[:, 1:]

        def shape(f):  # the rest form at a frame
            return root[f][:, None] + np.cumsum(rest[f], axis=1)

        if begin is not None:
            now = heads[0] + np.einsum("ij,kpj->kpi", turns[0], begin)
        else:
            now = shape(0).copy()
        speed, kept = np.zeros_like(now), []
        cycle = n - 1
        plan = [0] * (kit.FPS if begin is None else 1) + list(range(1, n)) if not loop else list(range(1, n)) * max(4, int(math.ceil(3.0 * kit.FPS / cycle)))
        start = len(plan) - (n - 1)
        last = 0
        for tick, f in enumerate(plan):
            if tick == start:
                kept = [now.copy()]
            before = last
            for s in range(1, steps + 1):
                w = s / steps
                top, ways, side = (a[before] * (1 - w) + a[f] * w for a in (root, rest, out))
                bar, wind = bars[before] * (1 - w) + bars[f] * w, winds[before] * (1 - w) + winds[f] * w
                lean = turns[f] @ np.array([0.0, 0.0, -9.8])
                goal, above = top[:, None] + np.cumsum(ways, axis=1), np.concatenate([top[:, None], now[:, :-1]], axis=1)
                want = above + ways                                       # each part wants to lie to the one above it as at rest
                push = 0.75 * (want - now) + 0.25 * (goal - now)
                force = push * spring[None, :, None] + (np.array([0.0, 0.0, -9.8]) - lean) * 0.9 + (wind - speed) * self.drag - speed * damp[None, :, None]
                speed = speed + force * dt
                new = now + speed * dt
                for _again in range(3):
                    over = np.concatenate([top[:, None], new[:, :-1]], axis=1)
                    way = new - over
                    long = np.linalg.norm(way, axis=2, keepdims=True)
                    new = over + way / np.maximum(long, 1e-9) * np.clip(long, 0.96 * size[..., None], size[..., None])
                    apart = np.roll(new, -1, axis=0) - new                # the cloth between two chains does not stretch
                    far = np.linalg.norm(apart, axis=2)
                    pull = np.where(far > 1.25 * ring_far, 0.5 * (1.0 - 1.25 * ring_far / np.maximum(far, 1e-9)), 0.0)[..., None] * apart
                    new = new + pull - np.roll(pull, 1, axis=0)
                free = (new - now) / dt
                new = self._off_the_legs(new, top, side, bar, radii)
                pushed = (new - now) / dt                                 # a leg takes the cloth along, it does not throw it
                more = pushed - free
                size_ = np.linalg.norm(more, axis=2, keepdims=True)
                speed, now = free + more * np.minimum(1.0, 1.2 / np.maximum(size_, 1e-9)), new
                speed *= np.minimum(1.0, 9.0 / np.maximum(np.linalg.norm(speed, axis=2, keepdims=True), 1e-9))
            last = f
            if tick >= start:
                kept.append(now.copy())
        kept = np.array(kept[:n])
        own = np.einsum("fji,fkpj->fkpi", turns, kept - heads[:, None, None])   # as the parent bone sees it
        if loop:                                                          # its last frame is its first
            slip = own[-1] - own[0]
            own = own - slip * np.linspace(0.0, 1.0, n)[:, None, None, None]
        if end is not None:
            ease = _smooth(0.0, 1.0, np.linspace(1.0 - (n - 1) / (0.4 * kit.FPS), 1.0, n))
            own = own + (end - own) * ease[:, None, None, None]
        kept = heads[:, None, None] + np.einsum("fij,fkpj->fkpi", turns, own)
        for f, (turn, _place) in enumerate(solved):
            for k in range(self.count):
                up, above = Matrix(turns[f].tolist()), root[f, k]
                for j in range(self.parts):
                    was = up @ Vector(self.points[k, j + 1] - self.points[k, j])
                    is_ = Vector(kept[f, k, j] - above)
                    up = was.rotation_difference(is_).to_matrix() @ up
                    turn[self.bone(k, j)], above = up, kept[f, k, j]
        return own[0], own[-1]

    def _off_the_legs(self, new, top, side, bars, radii):
        """Moves what is inside a leg out of it, away from the body's middle."""
        for (a, b), r in zip(bars, radii):
            way = b - a
            long = np.linalg.norm(way)
            u = way / max(long, 1e-9)
            for share in (1.0, 0.5):                                      # the end of each part, and its middle
                above = np.concatenate([top[:, None], new[:, :-1]], axis=1)
                spot = above + (new - above) * share
                along = (spot - a) @ u
                q = (spot - a) - along[..., None] * u
                o = side[:, None] - (side @ u)[:, None, None] * u
                qa, qb, qc = (o * o).sum(-1), 2.0 * (q * o).sum(-1), (q * q).sum(-1) - r * r
                inner = qb * qb - 4.0 * qa * qc
                push = np.where((qc < 0.0) & (along > -0.3 * r) & (along < long + 0.3 * r) & (qa > 0.2), (-qb + np.sqrt(np.maximum(inner, 0.0))) / np.maximum(2.0 * qa, 1e-6), 0.0)
                new = new + side[:, None] * np.minimum(push, 0.03)[..., None]
        return new


# ----------------------------------------------------------------------------------------- weights


def weigh(piece, rig, bones, thick=None, soft=0.03, hems=(), robe=False):
    """Hangs one piece of a body on `bones` only (names without .L and .R stand for both): every point on the bone whose limb it is
    nearest to, blended over `soft` metres into the bones joined to it. `thick`: how thick the limb round a bone is, so that a wide
    chest is not taken for an arm. `hems`: cloth; what hangs under its top ring goes to its chains. Do this before kit.join."""
    size, hems = {**THICK, **(thick or {})}, [hems] if isinstance(hems, Hems) else list(hems)
    mesh, all_ = piece.data, {b.name: b for b in rig.data.bones}
    names = [n for b in bones for n in ((b,) if b in all_ else (b + ".L", b + ".R"))]
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    points = points.reshape(-1, 3)
    far = np.empty((len(points), len(names)))
    for i, name in enumerate(names):
        a, b = np.array(all_[name].head_local), np.array(all_[name].tail_local)
        share = np.clip(((points - a) @ (b - a)) / max(float((b - a) @ (b - a)), 1e-9), 0.0, 1.0)
        far[:, i] = np.linalg.norm(points - (a + share[:, None] * (b - a)), axis=1) - size[name.split(".")[0]]
    limb = np.array([n.split(".")[0] in LIMB for n in names])
    if hems and limb.any():                                               # a skirt beside a wrist is not a sleeve
        skirt = np.min([cloth.away(points) for cloth in hems], axis=0) < far[:, limb].min(axis=1)
        far[np.ix_(skirt, limb)] += 9.0
    near, rows = far.argmin(axis=1), np.arange(len(points))
    joined = np.eye(len(names), dtype=bool)
    for i, name in enumerate(names):
        up = all_[name].parent
        while up is not None and up.name not in names:
            up = up.parent
        if up is not None:
            p = names.index(up.name)
            joined[i, p] = joined[p, i] = True
    if robe and "thigh.L" in names:
        a, b = names.index("thigh.L"), names.index("thigh.R")
        joined[a, b] = joined[b, a] = True
    weight = np.where(joined[near], np.exp(-(far - far[rows, near][:, None]) / soft), 0.0)
    weight /= weight.sum(axis=1, keepdims=True)
    for cloth in hems:
        much, share = cloth.weights(points)
        much = much * (1.0 - (weight[:, :len(limb)] * limb).sum(axis=1))   # and a sleeve is not a skirt
        weight = np.concatenate([weight * (1.0 - much)[:, None], share.reshape(len(points), -1) * much[:, None]], axis=1)
        names = names + [cloth.bone(k, j) for k in range(cloth.count) for j in range(cloth.parts)]
    if weight.shape[1] > 4:
        fourth = np.sort(weight, axis=1)[:, -4][:, None]
        weight = np.where(weight >= np.maximum(fourth, 0.015), weight, 0.0)
        extra = (weight > 0.0).sum(axis=1) > 4
        for v in np.nonzero(extra)[0]:
            weight[v, np.argsort(weight[v])[:-4]] = 0.0
    weight /= weight.sum(axis=1, keepdims=True)
    for i, name in enumerate(names):
        spots = np.nonzero(weight[:, i] > 0.0)[0]
        if len(spots):
            group = piece.vertex_groups.get(name) or piece.vertex_groups.new(name=name)
            for v in spots.tolist():
                group.add([v], float(weight[v, i]), "REPLACE")
    return piece


def fasten(body, rig):
    """The joined body hangs on the rig from now on."""
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig


# ------------------------------------------------------------------------------------------- clips


class Moves:
    """The clips of one figure. They know each other's poses and how the cloth hangs in them."""

    def __init__(self, rig, *hems, back=(1.0, 0.0, 0.42)):
        """`back`: the way the back of the left hand looks in the rest pose."""
        self.rig, self.hems, self.poser, self.poses, self.shapes, self.solved, self.back = rig, hems, figure.Poser(rig), {}, {}, {}, Vector(back)

    def hand(self, side, spot, point, back, deep=0.10, off=0.035):
        """(pin, face) for a hand whose palm holds `spot`. `point`: the way from its wrist to its knuckles; `back`: the way its back
        looks; `deep`: how far the spot lies from the wrist, `off`: how far from the bone. Use them as lines "pin hand.L", "face hand.L"."""
        def axes(way, out):
            way = Vector(way).normalized()
            out = Vector(out)
            out = (out - way * out.dot(way)).normalized()
            return Matrix((way, out, way.cross(out))).transposed(), way, out

        bone, flip = "hand" + side, Vector((1.0 if side == ".L" else -1.0, 1.0, 1.0))
        rest, _w, _o = axes(self.poser.to_[bone] - self.poser.from_[bone], self.back * flip)
        now, way, out = axes(point, back)
        return tuple(Vector(spot) - way * deep + out * off), now @ rest.transposed()

    def _angles(self, key, keys):
        """The lines "face ..." may hold turns as matrices: as angles, each near to the one before it."""
        right, last, out = -1.0 if key.endswith(".R") else 1.0, None, []
        for second, value in keys:
            if value is None:
                out.append((second, None))
                continue
            if isinstance(value, Matrix):
                near = None if last is None else Euler((math.radians(-last[0]), math.radians(-right * last[1]), math.radians(right * last[2])), "XYZ")
                a = value.to_euler("XYZ", near) if near is not None else value.to_euler("XYZ")
                value = (-math.degrees(a.x), -right * math.degrees(a.y), right * math.degrees(a.z))
            last = value
            out.append((second, value))
        return out

    def first(self, name):
        return dict(self.poses[name][0])

    def last(self, name):
        return dict(self.poses[name][-1])

    def at(self, name, seconds):
        return dict(self.poses[name][round(seconds * kit.FPS)])

    def walk(self, name, seconds, speed, late=None, air=None, **more):
        """figure.walk, with `late` and cloth; the air streams back as fast as it walks."""
        poses = figure.stride(self.rig, seconds, speed, **more)
        return self._keep(name, poses, True, late, (0.0, speed, 0.0) if air is None else air)

    def act(self, name, seconds, poses, late=None, air=(0.0, 0.0, 0.0), after=None, before=None, extra=None):
        """figure.act, with `late`, cloth and the clips it joins on to. `extra(second)`: a pose laid over: angles are added."""
        loop = name.endswith("-loop")
        if loop and poses[max(poses)] != poses[min(poses)]:
            raise ValueError("%s: a loop's last pose must be its first" % name)
        rows = [figure.between(poses, f / kit.FPS, loop) for f in range(round(seconds * kit.FPS) + 1)]
        if extra:
            for f, row in enumerate(rows):
                for key, value in extra(f / kit.FPS).items():
                    row[key] = tuple(a + b for a, b in zip(row.get(key, (0.0, 0.0, 0.0)), value))
        return self._keep(name, rows, loop, late, air, after, before)

    def play(self, name, seconds, lines, late=None, air=(0.0, 0.0, 0.0), after=None, before=None, extra=None):
        """A clip in which every bone and pin has its own line in time: {"spine": [(second, (forward, out, twist)), ...],
        "pin hand.L": [(second, place), (second, None: it lets go), ...]}. It starts as the clip `after` ends and ends as
        `before` starts, or in the pose of that second if one is given as (clip, second); a line only says what happens between.
        A value may be a function of the second for a line that is not drawn by keys."""
        loop = name.endswith("-loop")
        pick = lambda who, end: {} if not who else (self.at(*who) if isinstance(who, tuple) else (self.last(who) if end else self.first(who)))
        begin, close = pick(after, True), pick(before, False)
        names = {k for k in (*lines, *begin, *close) if not k.startswith("hold ")}
        times, rows = [f / kit.FPS for f in range(round(seconds * kit.FPS) + 1)], []
        plan = {}
        for key in names:
            pinned = key.startswith(("pin ", "aim ", "face "))
            keys = [(float(s), v) for s, v in lines.get(key, [])]
            if after and not (keys and keys[0][0] <= 0.0):
                keys.insert(0, (0.0, begin.get(key, None if pinned else (0.0, 0.0, 0.0))))
            if before and not (keys and keys[-1][0] >= seconds):
                keys.append((seconds, close.get(key, None if pinned else (0.0, 0.0, 0.0))))
            plan[key] = self._angles(key, keys) if key.startswith("face ") else keys
        for now in times:
            row = {}
            for key, keys in plan.items():
                spots = [(s, v) for s, v in keys if v is not None]
                if not spots:
                    continue
                row[key] = tuple(figure._eased([s for s, _v in spots], [v[i] for _s, v in spots], now, loop and len(spots) > 2) for i in range(3))
                if key.startswith("pin "):
                    row["hold " + key[4:]] = min(1.0, max(0.0, figure._eased([s for s, _v in keys], [0.0 if v is None else 1.0 for _s, v in keys], now, False)))
            rows.append(row)
        if extra:
            for now, row in zip(times, rows):
                for key, value in extra(now).items():
                    row[key] = tuple(a + b for a, b in zip(row.get(key, (0.0, 0.0, 0.0)), value))
        return self._keep(name, rows, loop, late, air, after if not isinstance(after, tuple) else None, before if not isinstance(before, tuple) else None)

    def _keep(self, name, poses, loop, late, air, after=None, before=None):
        poses, n = [dict(p) for p in poses], len(poses)
        for bone, seconds in (late or {}).items():
            line = np.array([p.get(bone, (0.0, 0.0, 0.0)) for p in poses], dtype=np.float64)
            times = np.arange(n, dtype=np.float64)
            behind = seconds * kit.FPS
            if loop:
                when = (times - behind) % (n - 1)
            else:                                                          # on time at both ends, or the clips would not join
                when = np.clip(times - behind * _smooth(0.0, 0.3 * kit.FPS, times) * _smooth(0.0, 0.3 * kit.FPS, n - 1 - times), 0.0, n - 1)
            for i in range(3):
                line[:, i] = np.interp(when, times, line[:, i])
            for p, row in zip(poses, line):
                p[bone] = tuple(row)
        solved = [self.poser.solve(p) for p in poses]
        for k, cloth in enumerate(self.hems):
            begin = self.shapes[after][k][1] if after else None
            end = self.shapes[before][k][0] if before else None
            self.shapes.setdefault(name, []).append(cloth.swing(self.poser, solved, loop, air, begin, end))
        action = figure._action(self.rig, name)
        for frame, (pose, (turn, _place)) in enumerate(zip(poses, solved)):
            self.poser.write(turn, pose, frame)
        self.poses[name], self.solved[name] = poses, solved
        return action

    def reach(self, name, bone):
        """Where the head of `bone` is at each frame: to pin a hand to what it holds, or to find how a foot travels."""
        return np.array([np.array(place[bone]) for _turn, place in self.solved[name]])
