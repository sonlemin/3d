"""The ally, idea A: the listener. An old man with his ear on a stick that stands on the rock.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/ally_a.py -- ally_a
    ... -- paint     only the sheet of his clothes once more, work/bases/ally_worn_a (make/ally_wear.py), from what the last build wrote
    ... -- clay      only clay pictures, work/ally/ally_a_clay.jpg        ... -- quick     body and weights only, for tools/try_clip.py

After real things:
- Who he is: above the town of Salzburg men are let down the cliff on ropes every year and knock on the rock, whether it is loose. One of them stands at the
  edge, hears what the man on the rope calls, and passes it on: the "Loser" (dialect "losen", to listen: our translation). K. Hauer names the four men of such
  a party, p. 5: https://opac.geologie.ac.at/ais312/dokumente/JB1492_331_A.pdf
  The photograph: https://commons.wikimedia.org/wiki/File:Bergreiniger_maakt_Monchsberg_schoon,_Bestanddeelnr_926-3566.jpg (Nationaal Archief, CC0): felt hat, jacket, rope.
- His broad old hat: a log driver of Loeten (Domkirkeodden, public domain): https://www.europeana.eu/item/753/_011012774256
- His stick: the listening stick of the water works, a long wooden rod with a swollen head for the ear: https://collections.falkirk.gov.uk/objects/38401/listening-stick-plumbers
  No free photograph of one in use was found: how he holds it is our own.
- How he stands: the track watchman Toernquist with his long pole (Swedish Railway Museum, public domain): https://www.europeana.eu/item/154/S_JVM_photo_JvmKDAJ01173
The body and the cut of his clothes are MakeHuman's (CC0, see make/dressed.py); the cloth fell by Blender's own simulation while he went into this pose.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import ally_wear as wear
import clay
import dressed
import figure
import kit
import moves
import numpy as np
import robed
from clay import smooth
from surface import cloud, noise, step

NAME = "ally_a"
SHAPE, TALL = {"caucasian-male-old": 1.0, "universal-male-old-maxmuscle-averageweight": 0.25}, 1.74
SOLE = 0.020                                                     # his boots lift him so far
FOOT_L, FOOT_R = (.165, -.115), (-.115, .035)                     # his weight is on the right leg
STICK = (np.array([.475, -.36, 0.0]), .0150)                      # where its foot stands, how thick it is
HOLD = .235                                                       # the left hand holds it so far below its top
ROPE = .0085


def person():
    p = dressed.Person(SHAPE, TALL)
    p.fingers(".L", (62, 94, 62), (24, 42, 56), 56)
    return p.fingers(".R", [(30, 40, 24), (36, 44, 26), (42, 48, 28), (46, 50, 30)], (8, 14, 16), 26)


def pose(p):
    """He stands on his right leg, hips to that side, and bends the other way, to the stick. Returns (the pose, the stick's top)."""
    up = p.joint["l-ankle"][2] + SOLE
    lines = {"at": (-.040, .010, SOLE - .014), "hips": (0, 3, -2), "spine": (3, 3, -4), "chest": (5, 3, -5), "head": (5, 9, -24),
             "pin foot.L": (*FOOT_L, up), "face foot.L": (0, 0, 26), "pin foot.R": (*FOOT_R, up), "face foot.R": (0, 0, 13),
             "pin hand.R": (-.312, -.050, 1.035), "aim elbow.R": (-.85, .75, -.1), "face hand.R": dressed.facing(p, ".R", (.16, -.72, -.62), (.95, .10, .10))}
    s = dressed.Stand(p, lines)
    body = s.posed(p.piece("body"))
    ear = p.v[p.is_body][:, 0] - 4.0 * np.abs(p.v[p.is_body][:, 2] - p.joint["l-eye"][2] + .012)      # the outermost place of the head, level with the eyes
    head = p.w[p.is_body][:, list(dressed.OWNER).index("head")] > .95
    top = body.v[np.argmax(np.where(head, ear, -9.0))] + (.014, -.004, .004)
    way = (top - STICK[0]) / np.linalg.norm(top - STICK[0])
    spot = top - way * HOLD
    lines["pin hand.L"], lines["face hand.L"] = dressed.holding(p, ".L", spot, way, (-.55, -.55, .45))
    lines["aim elbow.L"] = (.9, .30, -.55)
    return lines, top


def stick(top):
    """1.6 m of ash, a little thicker in the middle, a round plate for the ear, an iron shoe; above the shoe the chalk is tied on."""
    foot, way = STICK[0] + (0, 0, .002), top - STICK[0]
    long = np.linalg.norm(way)
    way = way / long
    at = lambda s: foot + way * s
    r = STICK[1]
    wood = dressed.rod([at(s) for s in (.0, .012, .10, .105, long * .5, long - .060, long - .030, long - .012, long)], [r * .62, r * .86, r * .95, r * .86, r, r * .86, r * 1.25, r * 2.3, r * 2.45], 10)
    return dressed.on(wood, "hand.L")


def hat(p):
    """An old broad felt hat: a crown that runs together to a round top with a dent in it, a wide brim that has lost its form and hangs at the sides."""
    head = p.v[p.is_body]
    head = head[head[:, 2] > p.joint["l-eye"][2] + .035]
    middle = np.array([0.0, (head[:, 1].min() + head[:, 1].max()) / 2, p.joint["l-eye"][2] + .040])
    long = (head[:, 1].max() - head[:, 1].min()) / 2 + .006
    crown = dressed.curve([(0, .120), (.034, .117), (.061, .103), (.079, .075), (.091, .038), (long, .004)], 16)
    brim = dressed.curve([(long, .004), (long + .010, -.002), (long + .042, -.010), (long + .078, -.025)], 12)[1:]
    h = dressed.lathe([tuple(x) for x in np.concatenate([crown, brim])], 56, (.84, 1.0))
    t, r = np.arctan2(h.v[:, 1], h.v[:, 0]), np.linalg.norm(h.v[:, :2], axis=1)
    out = smooth(long + .004, long + .074, r)
    h.v[:, 0] += np.sign(h.v[:, 0]) * out * .012                  # the brim is as wide at the sides as in front
    h.v[:, 2] += out * (-.011 * np.cos(2 * t) - .006 * np.sin(3 * t + .5) + .005 * np.sin(t) + .004 * np.sin(5 * t + 2))
    dent = np.exp(-((h.v[:, 0] + .004) / .020) ** 2) * smooth(.095, .04, np.abs(h.v[:, 1] - .004)) * smooth(.06, .11, h.v[:, 2])
    h.v[:, 2] -= .016 * dent
    pinch = smooth(.03, -.06, h.v[:, 1]) * smooth(.045, .11, h.v[:, 2])
    h.v[:, 0] *= 1 - .16 * pinch
    h.v += middle
    h.v = (h.v - middle) @ clay.around("X", 5).T + middle        # a little to the front
    h = dressed.on(h, "head")
    h.middle = middle
    return h


def hat_place(p, s, felt):
    """For each corner of the felt on his head: its height over the brim's root and its distance from the middle, both as numbers from 0 to 1 (see felt())."""
    v = (felt.v - np.array(s.place["head"])) @ np.array(s.turn["head"]) + s.head["head"]
    v = (v - hat(p).middle) @ clay.around("X", 5)
    return np.clip((v[:, 2] + .04) / .17, 0, 1), np.clip(np.linalg.norm(v[:, :2] / (.84, 1.0), axis=1) / .20, 0, 1)


def clothes(p, s):
    """{name: pieces of cloth}, as they fell."""
    out = {}
    suit = p.wear("male_elegantsuit01")
    boots = p.wear("toigo_ankle_boots_male")
    legs = dressed.finer(dressed.island(suit, 1))
    n, z = dressed.ways(legs), legs.v[:, 2].copy()
    legs.v = legs.v + n * .004
    legs.v[:, 2] += .045 * smooth(.95, .10, z)                    # shorter: they end on the boots
    n, z = dressed.ways(legs), legs.v[:, 2]
    cut = legs.v + n * (.004 + .012 * smooth(.95, .75, z))[:, None]
    cut += n * (.012 * smooth(.40, .15, z))[:, None]
    pins = np.maximum(smooth(.98, 1.04, z), .30 * smooth(.20, .13, z))
    out["legs"] = dressed.calm(s.drape(legs, pins, rest=cut, over=(boots,), name="a_legs", bend=12.0, stiff=50), 4)
    coat = dressed.island(suit, 0)
    x, z = np.abs(coat.v[:, 0]), coat.v[:, 2]
    sleeves = dressed.share(coat, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    front = smooth(.085, .060, x) * (coat.v[:, 1] < 0) * smooth(1.04, 1.10, z) * smooth(1.47, 1.43, z)     # the tie goes under the scarf
    coat = dressed.even(coat, np.maximum(smooth(1.10, 1.02, z) * (1 - sleeves), front), 40)                 # and the pocket flaps go
    hem = min(dressed.rims(coat), key=lambda r: coat.v[r][:, 2].mean())
    ring = np.array(hem[:-1])
    for _k in range(6):
        coat.v[ring] = .25 * np.roll(coat.v[ring], 1, 0) + .5 * coat.v[ring] + .25 * np.roll(coat.v[ring], -1, 0)
    coat = dressed.lengthen(coat, hem, .52, .018, .11)
    coat = dressed.even(coat, smooth(1.02, .96, coat.v[:, 2]) * smooth(.62, .74, coat.v[:, 2]), 40)
    coat = dressed.slit(coat, .985, .010)
    n, z = dressed.ways(coat), coat.v[:, 2]
    cut = coat.v + n * (.008 + .014 * smooth(1.45, 1.2, z))[:, None]
    bent = smooth(.45, .75, dressed.share(coat, *dressed.ARMS[".L"]))                         # no cloth falls well between two limbs that press on it: this sleeve goes with the arm
    pins = np.max([smooth(1.385, 1.455, z) * smooth(.17, .11, np.abs(coat.v[:, 0])), dressed.cuffs(p, coat), bent], 0)
    fallen = dressed.calm(s.drape(coat, pins, rest=cut, over=(dressed.island(suit, 1),), name="a_coat", bend=3.0, stiff=30, heavy=.45), 3)
    out["coat"] = dressed.creases(p, coat, dressed.creases(p, coat, fallen, ".L", .007), ".R", .003)
    out["boots"] = s.posed(boots)
    out["hat"] = s.posed(hat(p))
    return out


def scarf(p, s, coat):
    """A woollen scarf round the neck. It falls on the coat as that lies."""
    neck = np.array(s.place["head"])
    n, rows = 72, 13
    t = 2 * np.pi * np.arange(n) / n
    v = []
    for j in range(rows):
        u = j / (rows - 1)
        fold = 1 + .05 * np.sin(3 * t + 4 * u) + .10 * u
        z = neck[2] + .012 - .090 * u + (.034 - .010 * u) * np.sin(t) + .008 * np.sin(2 * t + 1)
        v.append(np.column_stack([neck[0] + .088 * fold * np.cos(t), neck[1] - .006 + .092 * fold * np.sin(t) - .022 * u, z]))
    q = [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(rows - 1) for k in range(n)]
    v = np.concatenate(v)
    ring = dressed.sheet(v, q, np.zeros((len(v), len(dressed.OWNER))))
    body = s.posed(p.piece("body"))
    under = [dressed.biggest(dressed.keep(body, body.v[:, 2] > 1.2)), dressed.keep(coat, coat.v[:, 2] > 1.2)]
    return s.settle(ring, np.zeros(len(v)), under, name="a_scarf", calm=34, bend=2.0, stiff=15, heavy=.5, own=True, thick=.004, quality=6)


def rope(coat, over):
    """The rope he lets down to the others: a coil of it from the left shoulder to the right hip, five strands, bound together once. It lies on `over`."""
    trunk = dressed.keep(coat, dressed.share(coat, *dressed.ARMS[".L"], *dressed.ARMS[".R"]) < .5)
    over = [clay.fewer(clay.Piece(o.v.copy(), o.f.copy()), 24000) for o in over]
    lines = dressed.sling([trunk], (.120, -.02, 1.49), (-.205, -.03, .97), ROPE, ((-2.0, .010), (-1.0, .035), (0.0, .015), (1.0, .045), (2.0, .025)), loose=1.1)
    return [dressed.clear(row, over, ROPE * .95, times=7) for row in lines]


def clay_look(pieces, name):
    """work/ally/<name>.jpg: the fine skins from in front, from half its left, from its left, from behind and from its right."""
    folder = kit.WORK / "ally"
    folder.mkdir(parents=True, exist_ok=True)
    clay.look([clay.join(*pieces)], folder / (name + ".jpg"), tall=1350, wide=840, high=1.90, low=-.03, sides=("front", "half", "right", "back", "left"))


def hems(g):
    return moves.Hems([(r[0], (r[1], r[2]), (r[3], r[4])) for r in g["rings"]], count=6, first=300.0, stiff=1.5, leg=(.10, .08), drag=1.2, name="hem")


# ------------------------------------------------------------------------------------------------ what each thing is made of
BROWN, MADDER, GREYBLUE = (.047, .0245, .0135), (.140, .026, .017), (.036, .043, .052)
LAPEL = lambda z: np.interp(z, (1.12, 1.17, 1.32, 1.46), (.0, .012, .050, .070))      # so far from the middle the coat stands open over the breast


def coat(s):
    """A long coat of heavy brown wool, worn for years: lapels, a waist seam, two pockets with flaps, a seam down the back; its hem frayed pale and muddy."""
    s.stuff("caban", BROWN, wide=.62, contrast=2.2, deep=1.6)
    s.aged(.55, .38, seed=11, tone=(1.35, 1.10, .85))
    x, y, z = s.x, s.y, s.z
    turn, low = s.round(-.02), s.low(s.round(-.02))
    front, back = step(70, 50, np.abs(turn)) * step(.02, -.02, y), step(110, 130, np.abs(turn))
    out = step(-.25, .10, (s.f[:, 0] * x + s.f[:, 1] * (y + .02)) / np.hypot(x, y + .02).clip(.02))      # 0: the lining
    s.crumple(turn * .045, z * 3.0, .0045, 41, out * step(.96, .90, z))                      # the skirts hang in folds
    s.crumple(z * 11.0 + turn * .02, turn * .030, .0040, 43, out * step(1.0, 1.03, z) * step(1.44, 1.38, z) * (.35 + .65 * step(35, 75, np.abs(turn))))      # across the back and under the arms
    for part in (1, -1):                                         # gathered at the waist
        near = np.exp(-np.maximum(part * (z - .992), 0) / .045) * (part * (z - .992) > 0)
        pull = np.sin(turn * .42 + 2.5 * noise(turn * .05, z * 6, seed=45)) * near * out * (.3 + .9 * noise(turn * .06, z * 0, seed=46))
        s.height = s.height + .0026 * pull
        s.tint(1.0 + .26 * pull)
    # the waistcoat in the opening: rust red, with small buttons
    gap = LAPEL(z)
    inner = front * step(gap + .001, gap - .001, np.abs(x)) * step(1.115, 1.13, z)
    s.over(inner, s.colour * np.array([2.1, .75, .60]) + np.array([.014, .0015, .0]))
    s.height = s.height - .0045 * inner
    for h in (1.20, 1.26, 1.32, 1.38):
        s.button(.004, h, inner, .0075, (.24, .17, .09))
    # lapels: a lighter turned-over edge, a notch
    wide = .052 + .018 * step(1.20, 1.36, z)
    lap = front * step(1.11, 1.13, z) * step(gap - .001, gap + .001, np.abs(x)) * step(gap + wide + .001, gap + wide - .001, np.abs(x)) * step(1.475, 1.46, z)
    s.tint(1.0 + .22 * lap)
    s.height = s.height + .0030 * lap
    s.line(np.where(front * (z > 1.115) > .4, np.abs(x) - gap, 1.0), .0045)
    s.line(np.where((front > .4) & (z > 1.13) & (z < 1.46), np.abs(x) - gap - wide, 1.0), .0036)
    s.line(np.where((front > .4) & (np.abs(x) > gap + .3 * wide) & (np.abs(x) < gap + wide), z - 1.385 + .35 * (np.abs(x) - gap - wide), 1.0), .0036)
    # closed below, and buttoned
    s.line(np.where((front > .4) & (z <= 1.13) & (z > .975), x - .012, 1.0), .0040)
    for h in (1.09, 1.03):
        s.button(-.020, h, front, .0115)
        s.button(-.090, h + .01, front, .0115)
        s.button(.075, h + .01, front, .0115)
    # seams
    s.seam(z - .992 - .008 * np.cos(np.radians(turn)), out, along=turn * .0030)
    s.seam(x - .004 * np.sin(z * 9), back, along=z)
    for side in (1, -1):
        s.seam(x - side * (.070 + .10 * step(1.02, 1.36, z)), back * step(1.0, 1.02, z), along=z)
        s.seam((turn - side * 92.0) * .0030, out * step(.98, .97, z), along=z)
        # a pocket flap
        u, v = (turn - side * 47.0) * .0033, z - .905
        flap = np.maximum(np.abs(u) - .072, np.abs(v) - .030 - .004 * np.cos(u * 40)) * 1.0
        s.height = s.height + .0042 * step(.002, -.002, flap) * out
        s.tint(1.0 + .16 * step(.002, -.004, flap) * out)
        s.line(np.where(out > .5, flap, 1.0), .0040)
        s.tint(1.0 - .45 * out * step(.0, -.010, v + .034) * step(-.050, -.036, v) * step(.074, .066, np.abs(u)))
    # the edges: rubbed bare, frayed
    fray = noise(turn * 1.4, z * 60, seed=14)
    edge = np.minimum(low, np.where((front > .3) & (z < .975), np.abs(x) + .001, 1.0))
    s.over(.80 * step(.026, .003, edge + .022 * (fray - .5)) * out, np.array([.135, .090, .055]))
    s.line(np.where(out > .5, low - .034, 1.0), .0022, .55, .0008)
    s.stitch(np.where(out > .5, low - .034, 1.0), turn * .0040, (.17, .12, .075), .016, .55)
    s.over((1 - out) * step(1.0, .97, z), np.array([.020, .010, .007]))
    s.mud(.66, .60, seed=15)
    return 1.0


def sleeve(side):
    """The sleeve: a seam down its back, a patch of leather on the elbow, a cuff turned back and held by two buttons."""
    def look(s):
        s.stuff("caban", BROWN, wide=.62, contrast=2.2, deep=1.6, turn=40)
        s.aged(.60, .36, seed=17, tone=(1.35, 1.10, .85))
        k = "l-" if side == ".L" else "r-"
        t, _m, round_, _r = s.limb(k + "elbow", k + "hand")
        up, far, turn, _r = s.limb(k + "shoulder", k + "elbow")
        bend, about = s.elbow(side)
        s.wrinkles(bend, about, 0.0, .105, 7.5, .0045, 47)
        s.wrinkles(bend + .235, about, 60.0, .070, 5.0, .0032, 48)                                # and under the shoulder
        s.wrinkles(bend - .135, about, 20.0, .035, 9.0, .0022, 49)                                # pushed up over the cuff
        s.seam((np.abs(round_) - 150.0) * .0010, step(.0, .05, t), along=t * .2)
        # the patch: over the point of the right elbow; the left sleeve is worn thin there
        point, way = s.joint[k + "elbow"] + (0.0, .042, -.012), s.joint[k + "hand"] - s.joint[k + "shoulder"]
        way = way / np.linalg.norm(way)
        off = s.b - point
        along = off @ way
        across = np.linalg.norm(off - along[:, None] * way, axis=1)
        if side == ".R":
            patch = np.hypot(along / .078, across / .054)
            hide = step(1.02, .98, patch)
            old = cloud(s.x * 30, s.y * 30, s.z * 30, seed=18)
            s.over(hide, np.array([.062, .033, .018]) * (.55 + .9 * old)[:, None], rough=.62)
            s.height = s.height + .0018 * hide
            s.line((patch - 1.0) * .060, .0032)
            s.stitch((patch - .88) * .060, np.arctan2(along, off[:, 2]) * .06, (.150, .110, .070), .011, .7)
        else:
            s.over(.70 * step(.075, .015, np.hypot(along, across)) * (.3 + .9 * noise(s.x * 45, s.y * 45, s.z * 45, seed=20)), np.array([.105, .070, .043]))
        # the cuff
        cut = .70
        cuff = step(cut - .008, cut + .008, t)
        s.tint(1.0 + .18 * cuff)
        s.height = s.height + .0040 * cuff
        s.over(.55 * step(.040, .008, np.abs(t - cut - .030)) * noise(round_ * .35, t * 90, seed=19), np.array([.150, .098, .060]))
        s.line((t - cut) * .235, .0048)
        for q in (.78, .90):
            far_ = np.hypot((t - q) * .235, (np.abs(round_) - 118.0) * .0009)
            s.over(step(.0125, .0095, far_), wear.INK)
            s.over(step(.0090, .0078, far_), np.array([.20, .125, .065]), rough=.45)
            s.height = s.height + .0025 * step(.0090, .005, far_)
        s.over(.6 * step(.985, 1.02, t), np.array([.020, .010, .007]))
        return 1.0
    return look


def trousers(s):
    """Blue-grey working trousers: a seam at the side, a patch on one knee, mud at the ends."""
    s.stuff("hessian_380", GREYBLUE, wide=.55, contrast=1.7, deep=1.0)
    twill = .5 + .5 * np.sin((s.x + s.y * .6 + s.z * .8) * 2 * np.pi / .0095)
    s.tint(.86 + .28 * twill)
    s.aged(.60, .34, seed=21, tone=(1.10, 1.10, 1.05))
    for side, k in ((1, "l-"), (-1, "r-")):
        own = s.x * side > 0
        t, far, turn, _r = s.limb(k + "knee", k + "ankle")
        bend, about = s.elbow(".L" if side > 0 else ".R", "upper-leg", "knee", "ankle")
        s.wrinkles(bend, about, 180.0, .110, 6.0, .0045, 51, own * 1.0)
        s.wrinkles(bend + .02, about, 40.0, .075, 5.0, .0026, 52, own * 1.0)
        s.wrinkles(bend - .335, about, 0.0, .085, 6.5, .0050, 53, own * 1.0)                     # they stand on the boots
        s.seam(np.where(own, (np.abs(turn - side * 90.0)) * .0014, 1.0), along=s.z)
        s.tint(1.0 + .30 * own * np.exp(-((far + .01) / .07) ** 2) * step(70, 30, np.abs(turn)))      # knees are rubbed pale
    t, far, turn, _r = s.limb("r-knee", "r-ankle")
    box = np.maximum(np.abs(turn * .00125 - .006) - .052, np.abs(far + .012) - .060)
    box = np.where(s.x < 0, box, 1.0)
    cloth = step(.001, -.001, box)
    s.over(cloth, np.array([.092, .062, .038]) * (.55 + .9 * noise(s.x * 150, s.z * 150, s.y * 150, seed=22))[:, None])
    s.height = s.height + .0018 * cloth
    s.line(box, .0034)
    s.stitch(box + .007, np.where(np.abs(turn * .00125) > np.abs(far), far, turn * .00125), (.26, .21, .15), .012, .85)
    s.mud(.34, .72, seed=23)
    return 1.0


def boots(s):
    wear.boot(s, damp=.12)
    x, y, z = s.x, s.y, s.z
    side = np.sign(x)
    ankle = np.where(x > 0, s.joint["l-ankle"][0], s.joint["r-ankle"][0]) + side * .002
    lace = step(-.012, -.030, y) * step(.050, .058, z) * step(.185, .175, z) * step(.026, .022, np.abs(x - ankle))
    s.over(.8 * lace, np.array([.026, .015, .010]))
    for k in range(6):
        s.over(.85 * step(.0042, .0026, np.abs(z - .066 - k * .019 - .22 * np.abs(x - ankle))) * step(-.012, -.030, y) * step(.024, .021, np.abs(x - ankle)), np.array([.150, .105, .062]))
    s.line(np.where((y < -.04) & (z > .03), y + .150 - 5.0 * (x - ankle) ** 2, 1.0), .0032, .7)      # the toe cap
    s.over(step(.205, .215, z), np.array([.050, .044, .038]) * (.6 + .8 * noise(x * 120, z * 200, y * 120, seed=24))[:, None])      # a stocking, up in the trouser leg
    return 1.0


def face(s):
    """An old face in the shade of his hat; gray hair and beard."""
    eye = s.joint["l-eye"]
    x, y, z = np.abs(s.x), s.y, s.z
    front = step(eye[1] + .06, eye[1] - .02, y)
    shade = .30 + .30 * step(eye[2] - .005, eye[2] - .085, z) + .15 * step(eye[1] + .03, eye[1] + .10, y)
    wear.skin(s, shade, (.235, .132, .083), (s.mark, (.200, .172, .138)), seed=25)
    red = np.exp(-((x - .040) / .020) ** 2 - ((z - eye[2] + .040) / .020) ** 2) + 1.2 * np.exp(-(x / .016) ** 2 - ((z - eye[2] + .040) / .016) ** 2)
    s.colour = s.colour * (1.0 + (front * red)[:, None] * np.array([.16, -.08, -.10]))
    s.over(.75 * front * np.exp(-((x - eye[0]) / .020) ** 4 - ((z - eye[2] - .002) / .0085) ** 2), np.array([.012, .008, .006]))      # the eyes: two shadows
    s.over(.65 * front * np.exp(-((x - eye[0] - .002) / .022) ** 4 - ((z - eye[2] - .022 - .10 * np.abs(x - eye[0])) / .0055) ** 2), np.array([.120, .104, .086]))      # brows
    s.over(.7 * step(1.475, 1.455, z) * (1 - s.mark), np.array([.020, .010, .008]))
    return .45


def felt(s):
    """Black-brown felt, grown pale at the brim's edge; a band of leather that is dark with sweat, and above it the white line that the salt leaves."""
    s.stuff("caban", (.0195, .0135, .0092), wide=.34, contrast=1.3, deep=.45, rough=.96)
    s.aged(.9, .40, seed=27, tone=(1.5, 1.2, .9))
    h, r = s.mark * .17 - .04, s.dim * .20
    turn = np.degrees(np.arctan2(s.x, -s.y))
    wave = .006 * (cloud(turn * .035, turn * 0, seed=28) - .5)
    out = step(.060, .075, r)
    band = step(.0035, .0055, h) * step(.0335, .0315, h) * step(.112, .100, r)
    s.over(.55 * step(.075, .045, h + 3 * wave) * step(.030, .034, h) * step(.115, .100, r), np.array([.014, .009, .006]))
    s.over(.70 * np.exp(-((h - .052 - 2.5 * wave) / .0030) ** 2) * step(.115, .100, r), np.array([.062, .048, .034]))
    s.over(band, np.array([.022, .011, .0068]) * (.6 + .8 * noise(turn * .25, h * 260, seed=29))[:, None], rough=.45)
    s.height = s.height + .0026 * band
    s.line(np.where(r < .112, h - .0335, 1.0), .0032)
    s.line(np.where(r < .112, h - .0040, 1.0), .0032)
    s.over(.65 * step(-.0055, -.0010, r - s.dim.max() * .20 + .004 * noise(turn * .12, turn * 0, seed=30)) * out, np.array([.085, .060, .039]))
    s.tint(1.0 + .55 * step(.095, .118, h) * cloud(s.x * 30, s.y * 30, seed=31))      # dust on the crown
    return .8


def scarf_look(s):
    """Madder-red wool, knitted by hand."""
    x, y, z = s.p.T
    s.stuff("caban", MADDER, wide=.70, contrast=2.0, deep=2.0)
    s.aged(.55, .30, seed=33, tone=(1.0, .8, .7))
    rib = np.sin(np.arctan2(s.p[:, 0] - s.p[:, 0].mean(), s.p[:, 1] - s.p[:, 1].mean()) * 62.0)
    s.height = s.height + .0010 * rib
    s.tint(.88 + .20 * rib)
    return 1.1


def stick_look(s):
    g = dressed.facts(NAME)
    along = wear.pole(s, g["foot"], g["top"], (.135, .082, .043), grip=float(np.linalg.norm(g["top"] - g["foot"])) - HOLD)
    wear.iron(s, step(.103, .101, along))
    chalk = step(.106, .108, along) * step(.150, .147, along)
    s.over(chalk, np.array([.42, .39, .34]) * (.55 + .6 * noise(along * 420, s.p[:, 0] * 200, seed=35))[:, None], rough=.95)      # white thread: the chalk is bound on with it
    end = float(np.linalg.norm(g["top"] - g["foot"]))
    s.tint(1.0 - .35 * step(end - .05, end - .01, along))
    return .8


LOOKS = {"coat": coat, "sleeve.L": sleeve(".L"), "sleeve.R": sleeve(".R"), "welt": lambda s: s.stuff("caban", BROWN, wide=.62, contrast=2.2).tint(np.full(s.size, .72)), "trousers": trousers, "boots": boots,
         "hand": lambda s: wear.hand(s, 26), "face": face, "felt": felt, "scarf": scarf_look, "rope": wear.rope, "stick": stick_look}


def build(look=None, only=False):
    """The figure on its bones. `look`: clay pictures of the fine skins too, or `only` them."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = person()
    lines, top = pose(p)
    s = dressed.Stand(p, lines)
    got = clothes(p, s)
    coat = got["coat"]
    trunk, sleeves = dressed.coat_parts(coat, s)
    legs = dressed.solid(dressed.close(dressed.rounder(got["legs"], 1)), step=.004)
    boots = dressed.boot_parts(s, p.wear("toigo_ankle_boots_male"), shin=(.13, .32))
    head = dressed.hairy(dressed.head_part(s), s, beard=.030, lip=.013)
    hands = {side: dressed.hand_part(s, side) for side in (".L", ".R")}
    felt = dressed.on(dressed.solid(dressed.rounder(dressed.thick(got["hat"], .0055), 2), step=.0025), "head")
    wool = dressed.solid(dressed.thick(scarf(p, s, coat), .011), step=.0035)
    dressed.on(wool, "chest").w[:, list(dressed.OWNER).index("head")] = .35
    lines_ = rope(coat, [trunk, sleeves[".L"]])
    strands = [dressed.inherit(dressed.laid(row, ROPE), trunk, near=10) for row in lines_]
    k = int(np.argmin(np.linalg.norm(lines_[2] - (-.125, -.30, 1.16), axis=1)))
    tie = dressed.inherit(dressed.bound([row[k] for row in lines_], ROPE, lines_[2][k + 1] - lines_[2][k - 1]), trunk, near=10)
    wood = stick(top)
    welts = [dressed.welt(coat, trunk, sleeves[k], k) for k in (".L", ".R")]
    band = hat_place(p, s, felt)
    if look:
        clay_look([wood, trunk, *sleeves.values(), *welts, legs, *boots.values(), head, *hands.values(), felt, wool, *strands, tie], look)
        if only:
            sys.exit(0)
    mouth = p.joint["l-eye"] * (0, 1, 1) + (0, -.030, -.070)
    ring = robed.rings(trunk, (.90, .56), .95)
    g = dressed.facts(NAME, foot=STICK[0] + (0, 0, .002), top=top, right=dressed.hold(s, ".R"), mouth=s.spot("head", mouth), rings=[[z, *m, *h] for z, m, h in ring])
    w = dressed.Dressed(NAME, s, hems(g), tool=(g["foot"], g["top"]))
    w.looks = LOOKS
    w.shell(trunk, 2960, hems=True, cloth=lambda q: smooth(.98, .86, q[:, 2]), fine=dressed.outside(trunk, .15), look="coat")
    w.shell(sleeves[".L"], 760, look="sleeve.L")
    w.shell(sleeves[".R"], 680, look="sleeve.R")
    for side, one in zip((".L", ".R"), welts):                   # it goes as one with the bone that turns half as far as the arm
        w.shell(one, 260, rounds=0, bone="sleeve" + side if side in w.sleeves else None, look="welt")
    w.shell(legs, 850, fine=lambda q: smooth(1.0, .9, q[:, 2]), look="trousers")
    for side in (".L", ".R"):
        w.shell(boots[side], 420, look="boots")
        w.shell(hands[side], 580, look="hand")
    w.shell(head, 1800, fine=lambda q: smooth(-.02, -.10, q[:, 1] - head.v[:, 1].mean()), look="face", mark=head.hair)
    w.shell(felt, 600, bone="head", look="felt", mark=band[0], dim=lambda _q: band[1])
    w.shell(wool, 520, rounds=6, look="scarf")
    for one in strands:
        w.shell(one, 200, rounds=6, look="rope")
    w.shell(tie, 180, rounds=6, look="rope")
    w.shell(wood, 170, bone="tool", look="stick")
    return w


# ------------------------------------------------------------------------------------------------ the clips
TOP, END = dressed.on_slate()                                    # one stroke on the slate, in his own frame: the board stands to his right


def clips(rig, only=None):
    g = dressed.facts(NAME)
    m = dressed.Acts(rig, hems(g), hangs=(0.0, 1.0), rides=("chest", "hips"))
    want = lambda name: not only or name in only
    foot, top = g["foot"], g["top"]
    if want("idle-loop"):                                        # one breath; he listens, lifts his head to the bridge, listens again
        m.play("idle-loop", 4.0, {
            "at": [(0, (0, 0, 0)), (1.5, (-.018, .006, -.002)), (2.8, (.016, -.007, -.004)), (4, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (1.6, (0, -1.3, 2.0)), (2.9, (0, 1.3, -2.2)), (4, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (1.5, (1.2, .3, -.6)), (3.1, (-.4, -.4, 1.0)), (4, (0, 0, 0))],
            "chest": [(0, (0, 0, 0)), (1.45, (-3.2, .8, 1.4)), (2.1, (-2.0, .8, 2.4)), (3.4, (.6, 0, .3)), (4, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.85, (.8, 0, 0)), (1.6, (-5, -9, 23)), (2.35, (-4, -8, 28)), (3.2, (1.0, .8, -1)), (4, (0, 0, 0))]})
    if want("call"):                                             # the head leaves the stick, the free arm goes up: it is seen from the bridge
        loud = {"at": (-.004, -.022, -.002), "hips": (0, 0, 2), "spine": (0, -2, 6), "chest": (2, -3, 7), "head": (-9, -9, 20)}      # he leans away from the stick
        turn = dressed.turning(g["right"], (-.20, -.20, .95), (.15, -.95, -.20))
        far = np.array([-.470, -.180, 1.700]) - m.head["hand.R"]
        m.play("call", 1.5, {
            "at": [(.10, (0, 0, 0)), (.42, loud["at"]), (.92, loud["at"]), (1.45, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.40, loud["hips"]), (.95, loud["hips"]), (1.45, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (.20, (-2, -1, 2)), (.46, loud["spine"]), (.94, loud["spine"]), (1.45, (0, 0, 0))],
            "chest": [(.03, (0, 0, 0)), (.24, (-3.5, -1, 3)), (.48, loud["chest"]), (.72, (1, -3, 7)), (.94, loud["chest"]), (1.47, (0, 0, 0))],
            "head": [(.02, (0, 0, 0)), (.34, loud["head"]), (.95, loud["head"]), (1.42, (0, 0, 0))],
            "with hand.R": [(.05, (1, 0, 0)), (.36, (0, 0, 0)), (1.02, (0, 0, 0)), (1.42, (1, 0, 0))],
            "reach hand.R": [(.06, (0, 0, 0)), (.22, (-.17, -.17, .25)), (.46, tuple(far)), (.64, tuple(far + (.012, -.01, .012))), (.98, tuple(far)), (1.22, (-.17, -.16, .28)), (1.46, (0, 0, 0))],
            "elbow.R": [(.06, None), (.42, (-.88, .30, -.40)), (1.0, (-.88, .30, -.40)), (1.44, None)],
            "turn hand.R": [(.10, (0, 0, 0)), (.46, turn), (.98, turn), (1.42, (0, 0, 0))]})
    if want("chalk"):                                            # the stick swings up, its foot with the chalk draws one stroke down the slate
        body = {"at": (.006, -.030, -.004), "hips": (0, 1, -7), "spine": (3, 1, -10), "chest": (4, 1, -12), "head": (-6, -8, -10)}
        about = m.roll({}, TOP, np.array([.170, -.480, 1.42]) - TOP)
        tool = dressed.swing(m.head["tool"], m.poser.tail["tool"], m.head["hand.L"], (TOP, END), ((.170, -.480, 1.45), (.170, -.480, 1.39)), bow=.22, raised=.05, about=about)
        m.play("chalk", 1.5, {
            "at": [(0, (0, 0, 0)), (.56, body["at"]), (.90, body["at"]), (1.44, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.52, body["hips"]), (.90, body["hips"]), (1.40, (0, 0, 0))],
            "spine": [(.02, (0, 0, 0)), (.58, body["spine"]), (.84, (5, 1, -10)), (1.42, (0, 0, 0))],
            "chest": [(.05, (0, 0, 0)), (.60, body["chest"]), (.86, (6, 1, -11)), (1.45, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.40, body["head"]), (.90, (-2, -8, -9)), (1.36, (0, 0, 0))]}, tool=tool)
    return m


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    if "paint" in words:
        wear.paint(NAME, LOOKS)
        sys.exit(0)
    robed.main(NAME, lambda: build(NAME + "_clay" if "clay" in words else None, "clay" in words and len(words) == 1), clips)
