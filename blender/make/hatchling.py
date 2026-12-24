"""The hatchling, able to move: idea A of the look round ("still in their work clothes"), the low one that runs on hands and feet.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/hatchling.py -- hatchling
    ... -- hatchling run-loop burst       draws only the strips of these clips, while you work on them

A grown person's coat pulled over the head, and out of it a grown person's hands. No child's body, no child's face.
Its rest pose stands on all fours with a level back, elbows and knees half bent: the middle of what they do in the clips.
While you work on a move: tools/try_clip.py draws it on the finished body in half a minute and says what goes through what.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import bpy
import figure
import kit
import look_dead as clay
import moves
import numpy as np
from dead_body import Body, made, wave
from look_dead import CLOTH, COAT, DARK, DOWN, SKIN, SLEEVE, Head, unit, v3
from mathutils import Matrix, Vector

NAME = "hatchling"
JOINTS = {
    "hips": (0, .235, .505), "waist": (0, .130, .543), "chest": (0, .015, .560), "neck": (0, -.205, .540), "crown": (0, -.430, .505),
    "shoulder": (.165, -.170, .525), "elbow": (.311, -.082, .278), "wrist": (.228, -.255, .058), "knuckles": (.240, -.375, .030), "fingers": (.256, -.505, .012),
    "hip": (.095, .225, .475), "knee": (.149, .102, .207), "ankle": (.122, .385, .128), "toes": (.130, .235, .0)}
TRUNK, ARMS = ("hips", "spine", "chest"), ("arm", "forearm")
THICK = {"hips": .16, "spine": .15, "chest": .15, "head": .13, "arm": .085, "forearm": .070, "hand": .062, "fingers": .052, "thigh": .085, "shin": .055}


def bring(one, two, way):
    """`way` turned as the shortest turn from the direction `one` to the direction `two` turns it; all (n, 3)."""
    axis, near = np.cross(one, two), (one * two).sum(-1, keepdims=True)
    once = np.cross(axis, way)
    return way + once + np.cross(axis, once) / np.maximum(1.0 + near, .05)


class Drape(moves.Hems):
    """Cloth on a body on all fours. moves.Hems is a skirt that hangs round the hips and wants back to its form; this one streams. A chain
    of bones is given by its points on the left side, the right one is its mirror. `wide`: the axis the cloth is wide along; `off`: the
    side of a limb where it belongs, as the body sees it; `bars`: [(bone, how far the cloth keeps from it)]; `thick`: how far off the
    chain a point still belongs to it; `stiff`: how strongly each part wants back to its form (six times that in its own plane); `most`:
    how far each may turn from it, in degrees; `air`: how much the wind takes it along; `calm`: how much the air brakes it when it flaps
    up and down; `broad`: how far to each side of the chain a limb holds it up fully, and how much farther out it begins to lift it;
    `one`: how much each part of the left chain and its twin on the right are one cloth, and rise and fall together."""

    def __init__(self, name, parent, line, wide, off, bars, thick, stiff, most, air, calm=0.0, broad=(0.0, .001), one=None):
        self.points = np.array([[(s * x, y, z) for x, y, z in line] for s in (1, -1)], dtype=np.float64)
        self.count, self.parts, self.name, self.parent, self.stiff, self.most, self.air = 2, len(line) - 1, name, parent, stiff, most, air
        self.wide, self.off, self.bars, self.thick, self.stop, self.roll = v3(wide), np.array([unit((s * off[0], off[1], off[2])) for s in (1, -1)]), bars, thick, None, 0.0
        self.spread, self.calm, self.broad, self.one = 0.0, calm, broad, one or (0.0,) * self.parts           # spread: degrees it hangs further out than its form, for a clip

    def _place(self, points):
        """For each point: how far along the chain of its side it lies (0 at the root, 1 at the next joint ...), and how far off the cloth."""
        best, along = np.full(len(points), 9.0), np.zeros(len(points))
        line, spots = self.points[0], points * np.where(points[:, :1] < 0.0, [[-1.0, 1.0, 1.0]], 1.0)
        for j in range(self.parts):
            way = line[j + 1] - line[j]
            share = np.clip((spots - line[j]) @ way / (way @ way), -9.0 if j == 0 else 0.0, 9.0 if j == self.parts - 1 else 1.0)
            off = spots - line[j] - share[:, None] * way
            off = np.linalg.norm(off - (off @ self.wide)[:, None] * self.wide, axis=1)
            best, along = np.where(off < best, off, best), np.where(off < best, share + j, along)
        return along, best

    def weights(self, points):
        along, off = self._place(points)
        left, out = moves._smooth(-.03, .03, points[:, 0]), np.zeros((len(points), 2, self.parts))
        for j in range(self.parts):
            here = (moves._smooth(j - .45, j + .45, along) if j else 1.0) * (1.0 - moves._smooth(j + .55, j + 1.45, along) if j < self.parts - 1 else 1.0)
            out[:, 0, j], out[:, 1, j] = here * left, here * (1.0 - left)
        return moves._smooth(-.25, .35, along) * (1.0 - moves._smooth(self.thick, 2.0 * self.thick, off)), out

    def away(self, points):
        along, off = self._place(points)
        return off + .3 * np.maximum(-along, 0.0)

    def swing(self, poser, solved, loop, air=(0.0, 0.0, 0.0), begin=None, end=None, steps=10):
        """`begin`, `end`: what this gave back for the loop that comes before or after: its whole path as the parent bone sees it, and how fast
        it is at the end. So the cloth goes on moving where two clips join; with its place alone it would stand still for a moment."""
        n, dt = len(solved), 1.0 / kit.FPS / steps
        turns, heads = (np.array([np.array(row[i][self.parent]) for row in solved]) for i in (0, 1))
        winds = np.broadcast_to(np.array(air, dtype=np.float64), (n, 3))
        rest = self.points - np.array(poser.head[self.parent])
        parts = rest[:, 1:] - rest[:, :-1]
        long, hang = np.linalg.norm(parts, axis=2), np.array([part @ np.array(Matrix.Rotation(math.radians(self.spread * s), 3, "Y")) for part, s in zip(parts, (1, -1))])
        reach = [(b + s, r) for b, r in self.bars for s in (SIDES if b + ".L" in poser.head else ("",))]
        bars = np.array([[[np.array(p[b]), np.array(p[b] + t[b] @ (poser.tail[b] - poser.head[b]))] for b, _r in reach] for t, p in solved])  # frame, bar, end
        now = heads[0] + (rest[:, 1:] if begin is None else begin[0][-1]) @ turns[0].T
        speed, kept = np.zeros_like(now) if begin is None else begin[1] @ turns[0].T, []
        plan = list(range(1, n)) * (8 if loop else 1)
        plan = [0] * (30 if begin is None and not loop else 0) + plan
        for tick, f in enumerate(plan):
            if tick == len(plan) - (n - 1):
                kept = [now.copy()]
            for i in range(1, steps + 1):
                w = i / steps
                turn, head, bar, wind = (a[max(f - 1, 0)] * (1.0 - w) + a[f] * w for a in (turns, heads, bars, winds))
                was, above, form = now, head + rest[:, 0] @ turn.T, hang @ turn.T
                new = now + speed * dt
                for j in range(self.parts):
                    want = form[:, j]
                    if j:                                                 # a part hangs on the one above it, not on the hips
                        want = bring(unit_(form[:, j - 1]), unit_(above - before), want)
                    lack, plane = above + want - now[:, j], turn @ self.wide
                    pull = self.stiff[j] * (lack + 5.0 * (lack @ plane)[:, None] * plane) + (wind - speed[:, j]) * self.air - speed[:, j] * (0.0, 0.0, self.calm) + (0.0, 0.0, -9.8)
                    spot = new[:, j] + pull * dt * dt
                    own = (spot - above) @ turn
                    own[:, 1:] += (own[::-1, 1:] - own[:, 1:]) * self.one[j]
                    spot = above + own @ turn.T
                    spot = self._out(spot, above, bar, [r for _b, r in reach], self.off @ turn.T)
                    way, aim = unit_(spot - above), unit_(want)
                    way = unit_(way + ((aim - way) @ plane)[:, None] * plane * .7)  # hardly bends in its own plane
                    near = (way * aim).sum(-1, keepdims=True)
                    most = math.radians(self.most[j])
                    edge = aim * math.cos(most) + unit_(way - aim * near) * math.sin(most)
                    way = np.where(near < math.cos(most), edge, way)      # cloth does not fold flat upon itself
                    before, above = above, above + way * long[:, j:j + 1]
                    new[:, j] = above
                speed = (new - was) / dt
                speed *= np.minimum(1.0, 6.0 / np.maximum(np.linalg.norm(speed, axis=2, keepdims=True), 1e-9))
                now = new
            if kept:
                kept.append(now.copy())
        own = np.einsum("fji,fkpj->fkpi", turns, np.array(kept) - heads[:, None, None])  # as the parent bone sees it
        if loop:                                                          # its last frame is its first
            own = own - (own[-1] - own[0]) * np.linspace(0.0, 1.0, n)[:, None, None, None]
        if end is not None:
            path = end[0][(np.arange(n) - (n - 1)) % (len(end[0]) - 1)]
            own = own + (path - own) * moves._smooth(0.0, 1.0, np.linspace(1.0 - (n - 1) / (.3 * kit.FPS), 1.0, n))[:, None, None, None]
        for f, (turn, _place) in enumerate(solved):
            for k in range(2):
                up, above = turn[self.parent].copy(), rest[k, 0]
                for j in range(self.parts):
                    was, is_ = up @ Vector(parts[k, j]), turn[self.parent] @ Vector(own[f, k, j] - above)
                    up, above = was.rotation_difference(is_).to_matrix() @ up, own[f, k, j]
                    turn[self.bone(k, j)] = Matrix.Rotation(math.radians(self.roll * (1 - 2 * k)), 3, is_) @ up  # its outer edge lower
        return ((own, speed @ turns[-1]),) * 2

    def _out(self, spot, above, bars, radii, off):
        """The end of a part, moved so that neither it nor the part's middle lies in a limb, or on the wrong side of it (a tail that has got
        under a shin would stay there), or in what `stop` keeps it out of."""
        for (a, b), r in zip(bars, radii):
            long = np.linalg.norm(b - a)
            axis = (b - a) / long
            side = unit_(off - (off @ axis)[:, None] * axis)              # where this cloth belongs, seen from the limb
            for share in (1.0, .5):
                here = above + (spot - above) * share
                along = ((here - a) @ axis)[:, None]
                way = here - a - np.clip(along, 0.0, long) * axis
                over = (way * side).sum(-1, keepdims=True)
                beside = np.maximum(np.linalg.norm(way - over * side, axis=1, keepdims=True) - self.broad[0], 0.0)
                top = np.where(beside < r, np.sqrt(np.maximum(r * r - beside * beside, 0.0)), -.22 * (beside - r) / self.broad[1])
                inner = (along > 0.0) & (along < long)
                deep = np.where(inner, (over < top) & (over > -.22), np.linalg.norm(way, axis=1, keepdims=True) < r)
                out = np.where(inner, (top - over) * side, unit_(unit_(way) + 1.5 * off) * r - way)
                out = out * np.minimum(1.0, .008 / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9))  # it is shoved aside, not thrown
                spot = spot + np.where(deep, out, 0.0)
        return spot if self.stop is None else self.stop(spot)


def unit_(rows):
    return rows / np.maximum(np.linalg.norm(rows, axis=-1, keepdims=True), 1e-9)


def ground(spots):
    return np.concatenate([spots[:, :2], np.maximum(spots[:, 2:], .03)], axis=1)


def beam(spots):
    """Cloth lies on top of a side beam, and beyond its edges it hangs down beside it."""
    up, aside = .03 - spots[:, 2], .155 - np.abs(spots[:, 0])
    out = spots.copy()
    out[:, 2] += np.where((up > 0.0) & (aside > 0.0) & (up <= aside), up, 0.0)
    out[:, 0] += np.where((up > 0.0) & (aside > 0.0) & (up > aside), aside, 0.0) * np.where(spots[:, 0] < 0.0, -1.0, 1.0)
    return out


SIDES = (".L", ".R")
# The coat's two tails behind, and a flap at each flank that hides where the leg begins.
TAILS = Drape("tail", "hips", [(.105, .345, .510), (.140, .505, .340), (.165, .610, .110)], (1, 0, 0), (.1, 1, .6), [("thigh", .085), ("shin", .08), ("foot", .07)], .05, (24, 8), (62, 40), 5.5, calm=4.0, one=(.25, .05))
FLANKS = Drape("flank", "hips", [(.195, .150, .470), (.245, .185, .245)], (0, 1, 0), (1, 0, .2), [("thigh", .095), ("shin", .065)], .025, (30,), (50,), 4.0, broad=(0.0, .14))


# ------------------------------------------------------------------------------------------- its body


def tear(c, end, way, across, out, rows):
    """Tears in the hem of a strip of cloth that ends at `end`: for each how far across it, how high up and how wide at the hem."""
    way, across = unit(way), unit(across)
    for off, high, wide in rows:
        c.notch(end + across * off - way * high, end + across * off * 1.06 + way * .05, wide * (high + .05) / high, out, .07)


def coat(w):
    """The coat over a level back, drawn up over the head: sleeves torn off below the elbow and two long tails."""
    c = w.clay(CLOTH, 1340, TRUNK + ARMS, True)
    c.limb([(0, .365, .450), (0, .235, .505), (0, .07, .545), (0, -.08, .556), (0, -.20, .535)], [(.165, .100), (.208, .130), (.180, .122), (.190, .132), (.135, .112)], facets=COAT)
    c.limb([(0, .62, .26), (0, .42, .355), (0, .25, .405)], [(.19, .15), (.175, .100), (.150, .055)], cut=True)  # hollow behind, over the legs
    for s in (1, -1):
        sh, el, wr = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("shoulder", "elbow", "wrist"))
        cuff = el * .66 + wr * .34
        c.limb([(s * .07, -.10, .575), sh, el, cuff + unit(wr - el) * .03], [.100, .096, .078, .078], soft=.045, facets=SLEEVE, roll=s * 10)
        c.flat(cuff, unit(wr - el) + v3((s * .1, -.20, 0)), around=cuff, reach=.15)
        c.limb([(s * .070, .10, .580), (s * .095, .315, .538), (s * .137, .490, .355), (s * .167, .610, .085)], [(.110, .055), (.125, .052), (.126, .026), (.122, .014)], side=(1, 0, -.35 * s), soft=.03)
        c.gouge([(s * .035, -.06), (s * .075, .16), (s * .115, .36), (s * .150, .56)], [0, .034, .040, .012], [.030, .046, .046, .034], view="top", lean=.35 * s)
        c.gouge([(s * .130, .06), (s * .175, .24), (s * .215, .46)], [0, .030, .012], [.026, .040, .030], view="top", lean=.3 * s)
        c.gouge([(-.16, .60), (-.02, .56), (.16, .50)], [0, .028, 0], [.024, .036, .026], view="left" if s > 0 else "right", lean=.3)
        for a, b, d, deep in ((.185, .54, .40, .020), (.245, .47, .33, .017)):                 # the sleeve hangs in long folds from the shoulder
            c.gouge([(s * a, b), (s * (a + .035), (b + d) / 2), (s * (a + .085), d - .03)], [0, deep, .004], [.014, .026, .018], view="front", lean=-.4 * s)
        end = v3((s * .167, .610, .095))
        c.flat(end, unit((s * .03, .12, -.27)) + v3((s * -.30, 0, 0)), around=end, reach=.17)
        tear(c, end, (s * .03, .12, -.27), (1, 0, -.2 * s), (0, 1, .45), ((s * .080, .045, .070), (s * .024, .19, .022), (s * -.055, .040, .080)))
    c.gouge([(-.02, -.02), (.012, .20), (.0, .40)], [0, .030, .030], [.024, .040, .040], view="top")
    return c


def flanks(w):
    """What hangs of it between the arm and the leg, on each side a piece by itself: grown to the sleeve it would follow the hand."""
    for s in (1, -1):
        c = w.clay(CLOTH, 90, TRUNK, True)
        c.limb([(s * .140, .150, .535), (s * .202, .155, .430), (s * .245, .185, .230)], [(.165, .045), (.180, .024), (.172, .014)], side=(0, 1, 0))
        for y in (.09, .23):
            c.gouge([(y, .47), (y + .03, .35), (y + .055, .24)], [0, .017, .008], [.02, .032, .028], view="left" if s > 0 else "right", lean=.3)
        end = v3((s * .245, .185, .240))
        c.flat(end, (s * .04, -.10, -.205), around=end, reach=.22)
        tear(c, end, (s * .04, .03, -.205), (0, 1, 0), (1, 0, .2), ((-.120, .035, .07), (-.020, .13, .020), (.075, .035, .08)))


def legs(w):
    """Each trouser leg by itself, so that the two cannot grow together."""
    for s, tears in ((1, ((15, .085, .045), (125, .060, .050), (235, .070, .050))), (-1, ((40, .070, .050), (160, .090, .045), (285, .060, .050)))):
        side = ".L" if s > 0 else ".R"
        d = w.clay(DARK, 270, ("hips", "thigh" + side, "shin" + side, "foot" + side))
        hip, knee, ankle = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("hip", "knee", "ankle"))
        cuff, down = knee * .40 + ankle * .60, unit(ankle - knee)
        d.limb([hip, hip * .62 + knee * .38, hip * .28 + knee * .72, knee, cuff + down * .03], [.045, .074, .076, .070, .064], soft=.03, facets=COAT, roll=s * 12)
        d.flat(cuff, down, around=cuff, reach=.15)
        aside = unit(v3((1, 0, 0)) - down * down[0])
        for angle, high, wide in tears:                                                        # the shin lies nearly level: degrees round it, from its left up
            way = aside * math.cos(math.radians(angle)) + np.cross(aside, down) * math.sin(math.radians(angle))
            d.notch(cuff - down * high + way * .06, cuff + down * .04 + way * .06, wide, way, .04)
        d.limb([(s * .035, .15, .455), (s * .060, .28, .440)], [(.10, .055), (.105, .080)], soft=.04)  # its half of the seat
        d.limb([knee * .5 + ankle * .5, ankle], [.042, .040])
        for high in (.375, .285):                                                              # creases over the thigh and the knee
            d.gouge([(s * .085, high + .035), (s * .140, high), (s * .215, high + .010)], [0, .014, .002], [.012, .024, .016], view="front", lean=.4)
        clay.foot(d, ankle, (s * .06, -1), .25, ankle + v3((s * .005, -.115, 0)))


def form():
    """The body on its bones."""
    w = Body(NAME, .0075, JOINTS, THICK, TAILS, FLANKS)
    coat(w)
    flanks(w)
    head = Head((0, -.350, .500), bow=2, turn=0, tilt=0, size=(.92, .96, .93))
    face = w.small(head.at(0, .04, -.05), .13, SKIN, 185, ("head",))
    hood, dark = w.small(head.middle, .26, CLOTH, 400, ("head", "chest"), step=.007, soft=.03), w.small(head.middle, .22, DARK, 50, ("head",), step=.007)
    head.hood(hood, dark, face)
    hood.limb([(0, -.08, .585), (0, -.18, .580), (0, -.28, .550)], [(.150, .092), (.130, .098), (.108, .10)], soft=.05)
    head.blob(hood, (0, .150, -.030), (.086, .124, .126), cut=True)
    dark.flat(head.at(0, .02, -.080), head.f * .5 - head.u)                                    # its neck would show under the chin,
    dark.flat(head.at(0, -.010, 0), -head.f)                                                   # and its back and sides through a hood that is
    for s in (1, -1):                                                                          # turned hard
        dark.flat(head.at(s * .072, 0, 0), head.s * s)
    for spots, deep in (([(-.050, -.435), (-.062, -.36), (-.034, -.25)], .017), ([(.016, -.45), (.034, -.36), (.020, -.23)], .014)):
        hood.gouge(spots, [.003, deep, .008], [.013, .024, .028], view="top", lean=.4)
    for view, drop in (("left", 0.0), ("right", -.020)):                                       # and it sags beside the face
        hood.gouge([(-.425, .565 + drop), (-.355, .505 + drop), (-.265, .515 + drop)], [.002, .020, .010], [.014, .028, .032], view=view, lean=-.4)
        hood.gouge([(-.410, .475 + drop), (-.350, .425 + drop), (-.285, .445 + drop)], [.002, .015, .006], [.012, .022, .026], view=view, lean=-.4)
    for s in (1, -1):
        el, wr, kn = (v3((JOINTS[k][0] * s, JOINTS[k][1], JOINTS[k][2])) for k in ("elbow", "wrist", "knuckles"))
        h = w.small((el + wr) / 2 + v3((0, -.08, -.01)), .30, SKIN, 400, ("forearm", "hand", "fingers"), step=.005, soft=.016)
        h.limb([el * .70 + wr * .30, el * .45 + wr * .55, wr, wr + (kn - wr) * .30], [(.042, .046), (.040, .043), (.030, .032), (.027, .020)], facets=(270, 20, 90, 160), sharp=7)
        clay.hand(h, wr, kn - wr, (0, -.1, 1), (-s, 0, 0), .275, curl=(2, 8, 10), spread=11)
        h.flat((0, 0, .002), DOWN)
    legs(w)
    w.body()
    return w


# ------------------------------------------------------------------------------------------- its moves
# Places in metres, angles in degrees away from the rest pose: see tools/figure.py. With a level spine "forward" of hips, spine and chest
# tips it nose down, "out" rolls it on to its left side and "twist" turns its nose to its left. Times in the gaits are frames, 30 a second.


def line(keys, loop=0.0, slopes=(0.0, 0.0)):
    """A line without a kink through [(time, value or values)], as a function of the time. `loop`: it goes round in that time;
    else `slopes`: how fast it runs at its first and its last key."""
    t, v = v3([k[0] for k in keys]), np.array([np.atleast_1d(k[1]) for k in keys], dtype=np.float64)
    if loop:
        t, v = np.append(t, t[0] + loop), np.concatenate([v, v[:1]])
    n, wide = len(t), np.diff(t)
    steep = np.diff(v, axis=0) / wide[:, None]
    a, b = np.zeros((n, n)), np.zeros_like(v)
    for i in range(1, n - 1):
        a[i, i - 1:i + 2], b[i] = (wide[i], 2.0 * (wide[i - 1] + wide[i]), wide[i - 1]), 3.0 * (wide[i] * steep[i - 1] + wide[i - 1] * steep[i])
    a[0, 0] = a[-1, -1] = 1.0
    if loop:
        a[0, -1], a[-1, :2], a[-1, -2:] = -1.0, (2.0 * wide[-1], wide[-1]), (wide[0], 2.0 * wide[0])
        b[-1] = 3.0 * (wide[-1] * steep[0] + wide[0] * steep[-1])
    else:
        b[0], b[-1] = (np.broadcast_to(np.atleast_1d(s), v.shape[1:]) for s in slopes)
    way = np.linalg.solve(a, b)

    def at(now):
        now = t[0] + (now - t[0]) % loop if loop else min(max(now, t[0]), t[-1])
        k = min(int(np.searchsorted(t, now, side="right")) - 1, n - 2)
        s, h = (now - t[k]) / wide[k], wide[k]
        out = (2 * s ** 3 - 3 * s ** 2 + 1) * v[k] + (s ** 3 - 2 * s ** 2 + s) * h * way[k] + (3 * s ** 2 - 2 * s ** 3) * v[k + 1] + (s ** 3 - s ** 2) * h * way[k + 1]
        return tuple(out) if len(out) > 1 else float(out[0])
    return at


def step(land, lift, first, speed, air, x, tilt, loop):
    """One hand or foot of a gait: a function of the frame that gives (where it touches the ground or would: x, y, z; its tilt).
    It lands at the frame `land` at y `first`, goes back `speed` metres a frame until `lift`, and flies through `air`: [(share of the
    flight, how far behind `first`, height, how far out to its side)]. `tilt`: [(frame after landing, degrees its tips are up)]."""
    down, far = lift - land, (lift - land) * speed
    fly = line([(0.0, (far, 0.0, 0.0)), *((s * (loop - down), (y, z, *(out or [0.0]))) for s, y, z, *out in air), (loop - down, (0.0, 0.0, 0.0))],
               slopes=((speed, .35 * speed, 0.0), (.6 * speed, -.45 * speed, 0.0)))
    lean = line(tilt, loop)

    def at(now):
        now = (now - land) % loop
        y, z, out = (now * speed, 0.0, 0.0) if now <= down else fly(now - down)
        return (x + out, first + y, z), lean(now)
    return at


def planted(m, kind, side, spot, tilt, turn=0.0):
    """(pin, face) of a hand or a foot whose knuckles or ball are at `spot`. Tips up it stands on its heel (a foot: on its ball). Tilted
    down a hand turns about its knuckles, so that the fingers lie still where they are, and a foot about the tips of its toes."""
    s, joint = 1.0 if side == ".L" else -1.0, figure.spot(JOINTS, "wrist" if kind == "hand" else "ankle", side)       # as it lies at rest
    end = figure.spot(JOINTS, "knuckles" if kind == "hand" else "toes", side)
    tip = Vector((end.x, end.y + (.0 if kind == "hand" else .035), 0.0))
    about = tip.copy()
    if kind == "hand":
        about = Vector((joint.x, joint.y, 0.0)) if tilt > 0.0 else end.copy()
    elif tilt < 0.0:
        about.y -= .078
    place = Matrix.Rotation(math.radians(turn * s), 3, "Z") @ (about - tip + Matrix.Rotation(math.radians(-tilt), 3, "X") @ (joint - about))
    return tuple(Vector((s * spot[0], spot[1], spot[2])) + place), (tilt, 0.0, turn)


def keyed(rows):
    """One pose for each frame, as the lines m.play wants."""
    return {key: [(f / kit.FPS, row[key]) for f, row in enumerate(rows)] for key in rows[0]}


def gaze(row, look=None):
    """How its face looks in the world in the pose `row`: (degrees down, on to its left side, to its left). With `look`, such a triple:
    the head's own angles for it, whatever the trunk does."""
    chest = Matrix.Identity(3)
    for bone in TRUNK:
        chest = chest @ figure._turn(row[bone], bone, False)
    turn = chest @ figure._turn(row["head"], "head", False) if look is None else chest.inverted() @ figure._turn(look, "head", False)
    return tuple(math.degrees(a) for a in turn.to_euler("XYZ"))


def cloth(stop=None, spread=-7.0, roll=0.0, tails=(62, 40), flanks=(50,), off=(.1, 1, .6), broad=(.12, .06), flare=0.0, stiff=30):
    """How the coat hangs in the clip that comes next. The two tails fly side by side: grown apart as they are, they would stand like ears.
    `broad`: where the knees go wide or the body is folded small, a leg may hold up less of a tail than its whole width. `flare`, `stiff`:
    how far the flaps at its flanks stand out, and how firmly."""
    TAILS.stop = FLANKS.stop = stop
    TAILS.spread, TAILS.roll, TAILS.broad, TAILS.most, FLANKS.most = spread, roll, broad, tails, flanks
    FLANKS.spread, FLANKS.stiff = flare, (stiff,)
    TAILS.off = np.array([unit((s * off[0], off[1], off[2])) for s in (1, -1)])


# The gallop, 1.2 m in 12 frames. The left foot lands at 0 and the right one at .9, both push till 5.6; nothing touches; the left hand lands
# at 6.1 and the right one at 7.5, they pull till 11.5; nothing touches while it gathers itself.
RUN, FIRST = 12, {".L": 6.1, ".R": 7.5}
TOES = [(0, 14), (1.2, 4), (4.9, -40), (6.2, -66), (8.6, -26), (10.8, 22)]
PALM = [(0, 22), (.9, 0), (2.2, -4), (4.0, -46), (5.4, -74), (8.0, -34), (10.6, 28)]
CURL = line([(0, 10), (.9, 0), (2.2, 4), (4.0, 46), (5.2, 52), (6.5, 0), (7.8, -40), (9.6, -24), (11.0, 14)], RUN)
FEET = {".L": step(0, 4.9, .170, .1, [(.17, .59, .06), (.45, .33, .14), (.82, -.06, .08)], .115, TOES, RUN),
        ".R": step(.9, 5.6, .110, .1, [(.17, .57, .07), (.45, .31, .14), (.82, -.07, .08)], .125, TOES, RUN)}
HANDS = {".L": step(6.1, 10.1, -.570, .1, [(.20, .45, .11), (.50, .20, .20), (.82, -.08, .16)], .220, PALM, RUN),
         ".R": step(7.5, 11.5, -.600, .1, [(.20, .45, .12), (.50, .20, .22), (.82, -.09, .17)], .205, PALM, RUN)}
UP = line([(0, -.075), (2, -.100), (4, -.045), (6, .005), (8, .020), (10, -.015)], RUN)
AHEAD = line([(1, .040), (4, .005), (6.8, -.045), (10, .000)], RUN)
PITCH = line([(0, -3), (2, -10), (4, -8), (6, 1), (8, 11), (10, 9)], RUN)       # the whole trunk, nose down
ARCH = line([(0, 24), (2, 9), (4, -10), (5.5, -16), (8, 1), (10, 17)], RUN)     # its back, humped up


def gallop(m, f, foot=None, hand=None):
    """Its pose at the frame `f` of the gallop; the feet and the hands may be at another one. The head follows the trunk a little late: here
    and not as `late` of the clip, or the clips that begin and end in this pose would miss it by 2 cm."""
    p, a, turn, late = PITCH(f), ARCH(f), f / RUN, f - .6
    row = {"at": (0, AHEAD(f), UP(f)), "hips": (p - a, 5 * wave(turn, .2), 4 * wave(turn)), "spine": (.9 * a, 0, -2 * wave(turn)), "chest": (1.1 * a, 7 * wave(turn, -.30), -8 * wave(turn, -.27)),
           "head": (-(PITCH(late) + ARCH(late)) - 8 + 3 * wave(late / RUN, .1), -5 * wave(late / RUN, -.30), 6 * wave(late / RUN, -.27))}
    for s, k in ((".L", 1), (".R", -1)):
        row["pin foot" + s], row["face foot" + s] = planted(m, "foot", s, *FEET[s](f if foot is None else foot), 4)
        now = f if hand is None else hand
        row["pin hand" + s], row["face hand" + s] = planted(m, "hand", s, *HANDS[s](now), 6)
        row["fingers" + s] = (CURL(now - FIRST[s]), 0, 0)
        row["aim elbow" + s], row["aim knee" + s] = (.80 * k, .60, .10), (.25 * k, -1, .1)
    return row


def run_loop(m, need):
    cloth(ground)
    m.play("run-loop", RUN / kit.FPS, keyed([gallop(m, f) for f in range(RUN + 1)]), air=(0, 3.0, 0))


def shove(m, need):
    """In passing: a stride of 15 frames, its leap three frames longer than the gallop's. While it gathers it draws the right shoulder back
    (2.6); it leaps and throws shoulder and arm at the warden's shins (6), looking up; the blow turns it and leaves the arm behind, and
    at 9 its left hand lands and it gallops on."""
    need("run-loop")
    n = 15

    def held(f, a, b):  # the frame of the gallop: on time till `a`, and three frames late from `b` on
        return f - (n - RUN) * float(moves._smooth(a, b, f))

    zero = (0, 0, 0)
    more = {"at": [(2.6, (.06, .035, -.012)), (5.9, (-.15, -.07, -.05)), (7.4, (-.09, .02, -.03)), (9.2, (.03, .01, 0))], "hips": [(2.4, (4, 3, -6)), (5.4, (0, -6, 8)), (7.4, (0, -3, 0)), (9.0, zero)],
            "spine": [(2.6, (4, 5, -14)), (5.6, (4, -10, 12)), (7.4, (0, -6, 2)), (9.0, (0, 3, -5))], "chest": [(2.6, (8, 10, -28)), (5.8, (10, -24, 30)), (7.4, (0, -12, 4)), (9.0, (-2, 9, -14))]}
    more = {key: line([(0, zero), *keys, (11.5, zero), (n, zero)]) for key, keys in more.items()}
    own = lambda f: (*HANDS[".R"](f)[0], HANDS[".R"](f)[1], 6.0, CURL(f - FIRST[".R"]))     # where the gallop has its right hand
    blow = line([(0, own(0)), (1, own(1)), (3, (.40, -.10, .24, -40, 40, -30)), (4.5, (.58, -.44, .30, 20, 50, 20)), (5.8, (.52, -.70, .24, 40, 10, 15)), (6.8, (.44, -.62, .20, 30, 0, -45)),
                 (8.2, (.50, -.36, .20, -10, 40, -60)), (9.5, (.34, -.50, .16, 10, 20, -10)), *((f, own(f - 3)) for f in (10.5, 11, 12, 13, 14, 15))])
    face = line([*((f, gaze(gallop(m, f))) for f in (0, 1)), (3, (-6, 0, -10)), (5, (-24, 5, -20)), (6.4, (-36, 8, -26)), (8, (-32, 5, -22)), (9.6, (-12, 0, -8)), *((f, gaze(gallop(m, f - 3))) for f in (11, 12, 13, 14, 15))])
    rows = []
    for f in range(n + 1):
        row = gallop(m, held(f, 4.0, 9.1), held(f, 5.6, 15.0), held(f, 0.0, 9.1))
        for key, add in more.items():
            row[key] = tuple(a + b for a, b in zip(row[key], add(f)))
        row["head"] = gaze(row, face(f)) if 0 < f < n else row["head"]
        if 1 < f < 11:
            *spot, tilt, turn, fingers = blow(f)
            row["pin hand.R"], row["face hand.R"] = planted(m, "hand", ".R", spot, tilt, turn)
            row["fingers.R"] = (fingers, 0, 0)
        rows.append(row)
    cloth(ground)
    m.play("shove", n / kit.FPS, keyed(rows), air=(0, 3.0, 0), after="run-loop", before="run-loop")


def nest(spots):
    """The burst's crack: 60 cm wide and .5 to 1.2 m up, in a wall whose face is at y 1.0. Cloth in the stone goes the nearest way out."""
    x, y, z = spots.T
    hole = np.stack([np.clip(x, -.27, .27), y, np.clip(z, .53, 1.17)], axis=1)
    face = np.stack([x, np.full(len(x), .98), z], axis=1)
    near = np.linalg.norm(hole - spots, axis=1) <= y - .98
    out = np.where((y > 1.0)[:, None], np.where(near[:, None], hole, face), spots)
    return np.concatenate([out[:, :2], np.maximum(out[:, 2:], .03)], axis=1)


def burst(m, need):
    """Out of the crack of `nest`. Both hands shoot out and clap on to the stone beside it (4), the face comes out between them, the shoulders
    work themselves through, and it leaps (11). It lands on its hands like the gallop (18 is that one's frame 6), but with its hips still
    as high as the crack: the legs come out over the sill last (20), and with them under it it gallops on. The clip itself travels, so a
    hand on the ground stays where it is."""
    need("run-loop")
    n, join = 24, 18
    own = {"at": [(0, (0, 1.25, .445)), (3, (0, 1.235, .44)), (5, (.01, 1.14, .45)), (7, (.01, 1.09, .455)), (9, (-.01, 1.05, .465)), (11, (0, .99, .46)), (13, (0, .87, .41)), (15.5, (0, .705, .32))],
           "hips": [(0, (-34, 0, 0)), (3.5, (-34, 0, 0)), (6, (-28, 3, 4)), (9, (-10, -3, -4)), (11, (14, 0, 0)), (13, (36, 0, 0)), (15.5, (46, 0, 0))],
           "spine": [(0, (36, 0, 0)), (3.5, (36, 0, 0)), (6, (29, 0, 6)), (9, (14, 0, -4)), (11, (-2, 0, 0)), (13, (-12, 0, 0)), (15.5, (-19, 0, 0))],
           "chest": [(0, (44, 0, 0)), (3.2, (44, 0, 0)), (5.2, (38, 12, 18)), (7.6, (26, -14, -20)), (9.6, (12, 5, 7)), (11, (-2, 0, 0)), (13, (-16, 0, 0)), (15.5, (-26, 0, 0))],
           "head": [(0, (-26, 0, 0)), (3, (-40, 0, 0)), (5.4, (-46, 12, -12)), (7.8, (-38, -14, 14)), (9.8, (-24, -4, -4)), (11.2, (-10, 0, 0)), (13, (-6, 0, 0)), (15.5, (-6, 0, 0))]}
    for s, k, late, high in ((".L", 1, 0.0, .86), (".R", -1, .7, .80)):
        own["pin hand" + s] = [(0, (.09 * k, .90, .86)), (1.8 + late, (.20 * k, .70, .91)), (4.2 + late, (.355 * k, .945, high)), (5.6, (.355 * k, .945, high)), (8, (.355 * k, .945, high)), (10.4, (.355 * k, .925, high)),
                               (12.4, (.35 * k, .70, .74)), (14.2, (.28 * k, .38, .58)), (16.2, (.225 * k, .15 - .10 * late, .30 + .14 * late))]
        own["face hand" + s] = [(0, (-26, 0, 0)), (1.6 + late, (6, 6, 0)), (4.2 + late, (-78, 66, 0)), (5.8, (-78, 66, 0)), (8, (-78, 66, 0)), (10.4, (-66, 56, 0)), (12.4, (-40, 20, 6)), (14.2, (0, 0, 6)), (16.2, (20, 0, 6))]
        own["fingers" + s] = [(0, (-40, 0, 0)), (1.6 + late, (16, 0, 0)), (4.2 + late, (12, 0, 0)), (5.8, (4, 0, 0)), (8, (2, 0, 0)), (10.4, (-8, 0, 0)), (12.4, (-20, 0, 0)), (14.2, (10, 0, 0)), (16.2, (16, 0, 0))]
        own["aim elbow" + s] = [(0, (.15 * k, -.3, 1)), (2.6, (.05 * k, -.5, 1)), (4.4, (.5 * k, -1, .5)), (8, (.6 * k, -1, .5)), (10.4, (.8 * k, -.4, .6)), (13, (.8 * k, .5, .4))]
        own["pin foot" + s] = [(0, (.11 * k, 1.53, .71)), (6, (.11 * k, 1.53, .71)), (10, (.11 * k, 1.53, .72)), (12.5, (.11 * k, 1.53, .74)), (14, (.11 * k, 1.48, .78)), (15.6, (.10 * k, 1.375, .86)), (17.3 - late / 3, (.10 * k, 1.23, .88)),
                               (19.1 - late / 3, (.10 * k, 1.01, .78)), (20.7 - late / 3, (.10 * k, .77, .58)), (22, (.11 * k, .54 - .05 * late, .33 + .05 * late))]
        own["face foot" + s] = [(0, (-26, 0, 0)), (6, (-26, 0, 0)), (10, (-34, 0, 0)), (12.5, (-50, 0, 2)), (14, (-76, 0, 4)), (16, (-104, 0, 4)), (17.6, (-108, 0, 4)), (19.2, (-92, 0, 4)), (21.4, (-40, 0, 4))]
        own["aim knee" + s] = [(0, (.3 * k, -1, -.1)), (9, (.25 * k, -1, -.1)), (12, (.2 * k, -1, -.4)), (15, (.2 * k, -.6, -1)), (17.5, (.35 * k, -.5, -.9)), (19, (.25 * k, -.5, -1)), (20, (.2 * k, -.7, -1)), (21.3, (.2 * k, -1, -.7))]
    ends, high = [], line([(join, 1.0), (20.5, .45), (n, 0.0)], slopes=(-.16, 0))                   # its hips come down after its hands
    more = {"at": (0, -.03, .25), "hips": (30, 0, 0), "spine": (-8, 0, 0), "chest": (-12, 0, 0), "head": (-6, 0, 0)}
    for f in range(join, n + 1):
        row, on = gallop(m, f - n), (0, .1 * (n - f), 0)
        row = {key: tuple(a + b for a, b in zip(value, on)) if key == "at" or key.startswith("pin ") else value for key, value in row.items()}
        ends.append({**row, **{key: tuple(a + high(f) * b for a, b in zip(row[key], add)) for key, add in more.items()}})
    lines = {}
    for key, keys in own.items():
        legs_ = "foot" in key or "knee" in key                                                      # they join the gallop only as they land
        joins = [(join + i, row[key]) for i, row in enumerate(ends)][-2 if legs_ else 0:]
        lines[key] = line([*keys, *joins], slopes=(0.0, v3(ends[-1][key]) - v3(ends[-2][key])))
    rows = [{key: at(f) for key, at in lines.items()} for f in range(n + 1)]
    for f in range(5, 11):                                                                          # what lies on the stone lies still
        for s in SIDES:
            rows[f].update({key + s: own[key + s][3][1] for key in ("pin hand", "face hand")})
    cloth(nest, tails=(115, 70), broad=(0.0, .001))
    m.play("burst", n / kit.FPS, keyed(rows), before="run-loop")


def edge_loop(m, need):
    """Along a side beam, 67 cm in 24 frames: left foot 0, left hand 6, right foot 12, right hand 18, all but in one line. Elbows and
    knees stand out over both sides, the shoulder that carries rises beside the head, and the spine bends like a lizard's."""
    n = 24
    speed = 5.0 / 6.0 / kit.FPS
    toes = [(0, 16), (3, 4), (12, -10), (16.3, -34), (18.6, -44), (22, 14)]
    palm = [(0, 20), (2, 0), (8, 0), (12, -6), (16.3, -40), (18.4, -56), (22, 24)]
    tips = line([(0, 28), (2, 0), (9, 0), (16.3, 0), (18, -14), (19.6, -24), (22, 4)], n)  # how the fingers lie in the world: flat while they carry
    first = {".L": 6, ".R": 18}
    feet = {s: step(f, f + 16.3, .105, speed, [(.25, .44, .05, .02), (.55, .20, .07, .04), (.85, -.03, .04, .01)], .045, toes, n) for s, f in ((".L", 0), (".R", 12))}
    hands = {s: step(first[s], first[s] + 16.3, -.570, speed, [(.25, .44, .05, .04), (.55, .18, .08, .07), (.85, -.05, .06, .02)], .048, palm, n) for s in SIDES}
    rows = []
    for f in range(n + 1):
        t = f / n
        hip, chest = -11 * wave(t, .25), -13 * wave(t, .0)                 # the hip and the shoulder of the limb that reaches go ahead
        row = {"at": (.014 * wave(t, .40), .020 + .010 * wave(2 * t, .1), -.095 + .010 * wave(2 * t, .30)), "hips": (4 + 2 * wave(2 * t, .2), 7 * wave(t, .41), hip),
               "spine": (6, 0, (chest - hip) * .45), "chest": (6 + 3 * wave(2 * t, .05), 10 * wave(t, .13), (chest - hip) * .55),
               "head": (-14 + 3 * wave(2 * t, .3), -8 * wave(t, .13), -chest * .85)}
        for s in SIDES:
            k = 1 if s == ".L" else -1
            spot, tilt = feet[s](f)
            row["pin foot" + s], row["face foot" + s] = planted(m, "foot", s, spot, tilt, 8)
            spot, tilt = hands[s](f)
            row["pin hand" + s], row["face hand" + s] = planted(m, "hand", s, spot, tilt, 4)
            bend = tips(f - first[s])
            row["fingers" + s] = ((bend if spot[2] > 0.0 else max(bend, 0.0)) - tilt, 0, 0)
            row["aim elbow" + s], row["aim knee" + s] = (.90 * k, .30, .30), (.80 * k, -.55, -.10)
        rows.append(row)
    cloth(beam, spread=24.0, roll=12.0, broad=(0.0, .001), flare=25.0, stiff=60, flanks=(25,))  # the knees pass under the flaps
    m.play("edge-loop", n / kit.FPS, keyed(rows), air=(0, .84, 0), late={"head": .04})


def fall_loop(m, need):
    """On its back like the Grappler, but a ball of cloth: the knees against its chest, the coat's tails blown up around its legs, and two
    long hands that snatch, one after the other, at the bridge it fell from. The game turns it slowly over."""
    n = 24
    snatch = line([(0, (.27, -.06, 1.05)), (.14, (.24, -.09, 1.14)), (.24, (.25, -.09, 1.11)), (.46, (.25, -.18, .80)), (.72, (.37, -.10, .90))], 1.0)          # the wrist
    turn = line([(0, (74, 0, 0)), (.14, (92, 0, 0)), (.26, (70, 0, 0)), (.46, (40, 0, 0)), (.72, (48, 14, 0))], 1.0)
    grip = line([(0, 10), (.12, 24), (.24, -62), (.46, -78), (.66, -40), (.86, 0)], 1.0)
    rows = []
    for f in range(n + 1):
        t = f / n
        row = {"at": (.015 * wave(t), -.05, -.15), "hips": (-98 + 5 * wave(t, .1), 6 * wave(t, .3), 5 * wave(t)), "spine": (28 + 5 * wave(t, .2), -4 * wave(t, .3), 0),
               "chest": (24 + 6 * wave(t, .3), -10 * wave(t, .1), 10 * wave(t, .85)), "head": (-36 + 7 * wave(t, .45), 7 * wave(t, .6), -9 * wave(t, .8))}
        for s, k, late in ((".L", 1, 0.0), (".R", -1, .5)):
            x, y, z = snatch(t + late)
            row["pin hand" + s], row["face hand" + s], row["fingers" + s] = (x * k, y, z), turn(t + late), (grip(t + late), 0, 0)
            row["pin foot" + s], row["face foot" + s] = (.08 * k, -.10 + .04 * wave(t, late), .36 + .04 * wave(t, late + .2)), (-10 + 14 * wave(t, late + .1), 0, -10)
            row["aim elbow" + s], row["aim knee" + s] = (.90 * k, -.20, -.40), (.15 * k, -.2, 1)
        rows.append(row)
    cloth(spread=48.0, tails=(100, 65), flanks=(60,), off=(1, .1, -.5))
    m.play("fall-loop", n / kit.FPS, keyed(rows), air=(0, 0, 9.0), late={"head": .05})


def clips(rig, only=()):
    return made(moves.Moves(rig, TAILS, FLANKS, back=(0, -.1, 1)), CLIPS, only)


CLIPS = {"run-loop": run_loop, "burst": burst, "edge-loop": edge_loop, "shove": shove, "fall-loop": fall_loop}


def four(stage, entry, model, place=kit._in_the_game):
    """The game picture has four of them. kit.py puts them there all in the same pose; here each is at another moment of the gallop, as the
    game does it."""
    out, frame = place(stage, entry, model), stage.scene.frame_current
    body = next(o for o in model if o.type == "MESH" and o.modifiers)
    for i, twin in enumerate([o for o in stage.scene.objects if o.type == "MESH" and o not in model and o.name.startswith(body.name)]):
        stage.scene.frame_set((frame + 5 * i + 5) % RUN)
        twin.data = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    stage.scene.frame_set(frame)
    return out


def build(only):
    w = form()
    clips(w.rig)
    kit._in_the_game = four
    return kit.finish(NAME, only or None)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    sys.exit(0 if build([x for x in words if x != NAME]) else 1)
