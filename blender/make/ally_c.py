"""The ally, idea C: the log driver. A big man in a flat cap, shirt sleeves and tall boots, one hand high on his hook pole, a thumb in his belt.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/ally_c.py -- ally_c
    ... -- paint     only the sheet of his clothes once more, work/bases/ally_worn_c (make/ally_wear.py), from what the last build wrote
    ... -- clay      only clay pictures, work/ally/ally_c_clay.jpg        ... -- quick     body and weights only, for tools/try_clip.py

After real things: the men who steered the timber down the rivers of Norway with their hook poles (Domkirkeodden, public domain):
- how he stands, waistcoat, wide shirt sleeves, the hand on the pole at the height of his neck: https://www.europeana.eu/item/753/_011012777343
- breeches bloused over tall boots, the pole with its small iron hook: https://www.europeana.eu/item/753/_011012774483
- the flat cap: https://www.europeana.eu/item/753/_011012751123 ; the moustache: https://www.europeana.eu/item/753/_011012774256
Only looked at (Norwegian Forest Museum, CC BY-NC-ND): one from behind, cap, arm high on the pole, fist on the hip: https://www.europeana.eu/item/651/_021016974046
The body, the cut of shirt and breeches and the boots are MakeHuman's (CC0, see make/dressed.py); the cloth fell by Blender's own simulation.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import ally_wear as wear
import clay
import dressed
import figure
import kit
import numpy as np
import robed
from clay import smooth
from surface import cloud, noise, step

NAME = kit.named("ally", "c")
SHAPE, TALL = {"caucasian-male-young": .70, "caucasian-male-old": .30, "universal-male-young-maxmuscle-averageweight": .50, "universal-male-old-averagemuscle-maxweight": .30,
               "universal-male-young-averagemuscle-averageweight": .20}, 1.80
SOLE = 0.012
FOOT_L, FOOT_R = (.135, .020), (-.215, -.085)                     # his weight is on the left leg, beside the pole; the right one stands out
BUTT, TOP_ = np.array([.450, -.330, .002]), np.array([.400, -.262, 2.06])     # the pole, its foot and its upper end below the iron
RADIUS, HOLD = .0165, 1.590                                       # the left hand has it at this height


def person():
    p = dressed.Person(SHAPE, TALL)
    p.fingers(".L", (50, 88, 62), (20, 38, 50), 54)
    return p.fingers(".R", [(24, 40, 24), (30, 44, 26), (36, 48, 28), (40, 50, 30)], (4, 10, 12), 22)


def pose(p):
    up = p.joint["l-ankle"][2] + SOLE
    way = (TOP_ - BUTT) / np.linalg.norm(TOP_ - BUTT)
    wrist, turn = dressed.holding(p, ".L", BUTT + way * HOLD / way[2], way, (-.30, -.85, .30), -.018, .036)
    return {"at": (.028, .012, SOLE - .016), "hips": (0, -4, -3), "spine": (-1, 5, 2), "chest": (-2, 2, 2), "head": (1, -2, -5),
            "pin foot.L": (*FOOT_L, up), "face foot.L": (0, 0, 14), "pin foot.R": (*FOOT_R, up), "face foot.R": (0, 0, 32),
            "pin hand.L": wrist, "face hand.L": turn, "aim elbow.L": (.88, .25, -.55),
            "pin hand.R": (-.246, -.098, 1.124), "face hand.R": dressed.facing(p, ".R", (.50, -.20, -.84), (.62, .62, .22)), "aim elbow.R": (-.85, .62, -.1)}


def shirt(p, s):
    """A wide shirt, a waistcoat that lies close over it, cut deep in front. Returns the shirt as it fell with the waistcoat raised on it."""
    whole = dressed.island(p.wear("male_casualsuit01"), 0)
    piece = dressed.biggest(dressed.keep(whole, whole.v[:, 2] > 1.045))
    neck = p.joint["neck"]
    near = smooth(.150, .115, np.hypot(piece.v[:, 0], piece.v[:, 1] - neck[1])) * smooth(neck[2] - .170, neck[2] - .120, piece.v[:, 2])
    piece = dressed.even(piece, near, 90, hems=5)                 # its turned-down collar becomes a plain soft neckband, as in the photograph
    x, y, z = np.abs(piece.v[:, 0]), piece.v[:, 1], piece.v[:, 2]
    arms = dressed.share(piece, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    front = smooth(-.01, -.05, y)
    neck = 1.525 - front * (.235 * smooth(.100, .010, x))         # its edge runs down to the first button
    hem = 1.118 - front * .030 * smooth(.09, .03, np.abs(x - .055))
    vest = smooth(neck + .006, neck - .006, z) * smooth(hem - .006, hem + .006, z) * smooth(.36, .26, arms)
    n = dressed.ways(piece)
    along = np.where(piece.v[:, 0] > 0, dressed.along(p, piece, "elbow", "hand", ".L"), dressed.along(p, piece, "elbow", "hand", ".R"))
    full = smooth(.35, .7, arms) * smooth(.98, .80, along)
    cut = piece.v + n * (.004 + .026 * full + .008 * (1 - vest) * (1 - full))[:, None]
    bent = smooth(.45, .75, dressed.share(piece, *dressed.ARMS[".L"]))
    pins = np.max([vest * .9, dressed.cuffs(p, piece, .84, .95), bent, smooth(1.525, 1.545, z), smooth(1.075, 1.060, z)], 0)
    fallen = s.drape(piece, pins, rest=cut, name="c_shirt", bend=.8, stiff=15, heavy=.22)
    puff = dressed.sheet(fallen.v + dressed.ways(fallen) * (.016 * bent * smooth(1.0, .82, along))[:, None], fallen.q, fallen.w)      # this sleeve goes with the arm: it is as full as the other
    fallen = dressed.calm(dressed.creases(p, piece, puff, ".L", .011, wide=.35, count=6), 2)
    fallen.w = np.column_stack([fallen.w, vest])
    fine = dressed.rounder(fallen, 2)
    vest, fine.w = fine.w[:, -1], fine.w[:, :-1]
    fine.vest = vest
    fine.v = fine.v + dressed.ways(fine) * (.0095 * smooth(.38, .62, vest))[:, None]
    return fine


def breeches(p, s, boots):
    """Wide breeches that hang over the tops of the boots."""
    whole = dressed.island(p.wear("male_casualsuit01"), 0)
    piece = dressed.biggest(dressed.keep(whole, (whole.v[:, 2] < 1.115) & (whole.v[:, 2] > .400)))
    z = piece.v[:, 2].copy()
    n = dressed.ways(piece)
    long = piece.v.copy()
    long[:, 2] -= .055 * smooth(.75, .42, z)
    cut = long + n * (.004 + .030 * smooth(1.0, .75, z))[:, None]
    piece.v = piece.v + n * (.010 * smooth(.62, .46, z))[:, None]
    pins = np.max([smooth(1.045, 1.075, z), smooth(.450, .425, z)], 0)
    fallen = s.drape(piece, pins, rest=cut, over=(boots,), name="c_breeches", bend=2.0, stiff=20, heavy=.35)
    fallen = dressed.calm(fallen, 2)
    n, z = dressed.ways(fallen), fallen.v[:, 2]                   # thick wool stands off the leg: full at the thigh, fullest where it bags over the boots; long soft folds run down it
    leg = np.where(dressed.share(fallen, "thigh.L", "shin.L", "foot.L") > dressed.share(fallen, "thigh.R", "shin.R", "foot.R"), 1.0, -1.0)
    full = (.016 * smooth(1.00, .86, z) + .013 * smooth(.70, .55, z)) * smooth(.385, .46, z)
    full = full * (1 - .8 * smooth(.05, .55, -n[:, 0] * leg) * smooth(.66, .84, z))      # not where the thighs meet
    turn = np.arctan2(n[:, 0], -n[:, 1])
    full = full * (1 + .42 * np.sin(4 * turn + 7 * z * leg + 1.1 * leg) * smooth(.98, .84, z) + .20 * np.sin(7 * turn - 16 * z + 2.0 * leg) * smooth(.72, .55, z))
    fallen.v = fallen.v + n * full[:, None]
    return dressed.calm(fallen, 1)


def cap(p):
    """A flat cap of wool: a wide soft crown that is highest behind and drawn down in front onto a small peak. Nothing stiff, no band, no badge: no uniform."""
    head = p.v[p.is_body]
    head = head[head[:, 2] > p.joint["l-eye"][2] + .035]
    middle = np.array([0.0, (head[:, 1].min() + head[:, 1].max()) / 2, p.joint["l-eye"][2] + .046])
    long = (head[:, 1].max() - head[:, 1].min()) / 2
    n = 64
    t = 2 * np.pi * np.arange(n) / n                              # 0 in front
    ahead = np.cos(t)
    way = np.column_stack([np.sin(t), -ahead])
    oval = lambda x, front, back: 1 / np.sqrt((np.sin(t) / x) ** 2 + (ahead / np.where(ahead > 0, front, back)) ** 2)
    ring, wide = oval(long * .86 + .003, long + .003, long + .003), oval(long * .86 + .027, long + .036, long + .015)
    edge = -.003 - .006 * smooth(.2, 1.0, ahead) - .013 * smooth(0, -1.0, ahead)      # behind it hangs down over the headband: no stiff ring is seen
    top = .080
    rows = [np.array([[0.0, .014, top]])]
    for u, h in ((.2, .995), (.4, .96), (.6, .885), (.76, .77), (.88, .60), (.96, .39), (1.0, .18), (1.0, .02), (.965, -.10), (.91, -.15)):
        r = wide * u * (1 + u ** 3 * (.022 * np.sin(3 * t + 1.0) + .013 * np.sin(7 * t + 2.0)))
        rows.append(np.column_stack([way[:, 0] * r, way[:, 1] * r + .014 * (1 - u), edge + (top - edge) * h * (1 - .16 * u ** 2 * smooth(.1, 1.0, ahead)) + .0035 * u ** 2 * np.sin(5 * t + .6)]))
    for z in (-.006, -.022):
        rows.append(np.column_stack([way * ring[:, None], np.full(n, z)]))
    q = [[0, 1 + (k + 1) % n, 1 + k] for k in range(n)]
    for j in range(len(rows) - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n
        q += [[a + k, a + (k + 1) % n, b + (k + 1) % n, b + k] for k in range(n)]
    crown = dressed.sheet(np.concatenate(rows), q, np.zeros((1 + n * (len(rows) - 1), len(dressed.OWNER))))
    if dressed._volume(crown) < 0:
        crown = dressed.sheet(crown.v, [f[::-1] for f in crown.q], crown.w)
    a, peak = np.radians(np.linspace(-58, 58, 23)), []
    for w in a:
        way1 = np.array([np.sin(w), -np.cos(w)])
        r0, r1 = (np.interp(w % (2 * np.pi), np.append(t, 2 * np.pi), np.append(x, x[0])) for x in (ring, wide))
        far = r1 + .024 * max(np.cos(w * 1.45), 0) ** .7 - r0
        for o in np.linspace(-.10, 1.0, 7):
            peak.append((*(way1 * (r0 + far * o)), -.008 - .021 * max(o, 0) ** 1.4 - .015 * w ** 2))
    q = [[i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j] for i in range(22) for j in range(6)]
    peak = dressed.sheet(np.array(peak), q, np.zeros((len(peak), len(dressed.OWNER))))
    made = [dressed.on(x, "head") for x in (crown, peak)]
    for x in made:
        x.v = x.v @ clay.around("X", 6).T @ clay.around("Y", -5).T + middle
    return made


def pole():
    """Two metres of a spruce pole; at its upper end a socket of iron with a small hook that curls back, as the drivers have it to pull and turn a log. No point."""
    way = (TOP_ - BUTT) / np.linalg.norm(TOP_ - BUTT)
    at = lambda t: BUTT + (TOP_ - BUTT) * t
    r = RADIUS
    wood = dressed.rod([at(0), at(.006), at(.10), at(.30), at(.55), at(.80), at(.955)], [r * .85, r * 1.08, r * 1.10, r * 1.04, r, r * .95, r * .90], 12)
    iron = dressed.rod([at(.925), at(.930), at(.985), at(1.0), at(1.008)], [r * 1.02, r * 1.16, r * .92, r * .72, r * .35], 10)
    side = np.array([.80, -.60, 0.0])
    side -= way * (side @ way)
    side /= np.linalg.norm(side)
    bend = np.radians(np.linspace(-10, 200, 20))
    hook = [at(.958), at(.966) + side * .012] + [at(.970) + side * (.042 - .028 * np.cos(b)) + way * (.008 + .026 * np.sin(b)) for b in bend]
    hook = dressed.rod(hook, np.concatenate([[.009, .009], np.linspace(.009, .0062, 20)]), 8)
    whole = dressed.solid(wood, iron, hook, step=.0028, soft=.003)
    return whole


def clay_look(pieces, name):
    """work/ally/<name>.jpg: the fine skins from in front, from half its left, from its left, from behind and from its right."""
    folder = kit.WORK / "ally"
    folder.mkdir(parents=True, exist_ok=True)
    clay.look([clay.join(*pieces)], folder / (name + ".jpg"), tall=1350, wide=740, high=2.12, low=-.03, sides=("front", "half", "right", "back", "left"))


# ------------------------------------------------------------------------------------------------ what each thing is made of
LINEN, VEST, BROWN, RED = (.290, .234, .166), (.033, .026, .016), (.056, .032, .017), (.140, .021, .015)


def shirting(s, seed):
    """Off-white linen with a thin woven stripe."""
    wear.linen(s, LINEN, seed=seed)


def trunk_look(s):
    """The shirt, and over it a dark waistcoat of thick wool with five buttons of horn and two pockets. (mark: the waistcoat)"""
    shirting(s, 101)
    x, y, z = s.x, s.y, s.z
    turn = s.round(-.02)
    front, back = step(-.01, -.04, y), step(110, 130, np.abs(turn))
    s.crumple(turn * .06, z * 5.0, .0032, 102)
    s.line(np.where((front > .4) & (z > 1.25), x - .006, 1.0), .0032)                             # the shirt's slit
    s.tint(1.0 - .45 * step(.10, .02, np.hypot(np.abs(x) - .19, z - 1.33)))                       # sweat

    def vest(c):
        c.stuff("caban", VEST, wide=.55, contrast=2.1, deep=1.4)
        fish = np.sin((np.abs(((x + y) / .030) % 1.0 - .5) * 2.0 + z / .0090) * 2 * np.pi)          # herringbone
        c.tint(.90 + .22 * fish)
        c.aged(.60, .32, seed=103, tone=(1.25, 1.10, .85))
        c.crumple(z * 12.0 + turn * .015, turn * .035, .0032, 104, .35 + .65 * step(30, 80, np.abs(turn)))
        c.line(np.where(front > .4, x - .014, 1.0), .0046)
        for k in range(5):
            c.button(-.004, 1.135 + .040 * k, front, .0088, (.22, .15, .08))
        c.seam(x, back, along=z)
        for side in (1, -1):
            c.seam((turn - side * 92.0) * .0030, along=z)
            c.seam(x - side * (.075 + .25 * np.maximum(z - 1.14, 0)), back, along=z)
            box = np.maximum(np.abs(np.abs(x) - .082) - .036, np.abs(z - 1.178 + .10 * (np.abs(x) - .082)) - .0085)
            welt = front * step(.001, -.001, box) * (x * side > 0)
            c.tint(1.0 + .22 * welt)
            c.height = c.height + .0024 * welt
            c.line(np.where((front > .4) & (x * side > 0), box, 1.0), .0034)
        strap = back * step(.013, .011, np.abs(z - 1.165)) * step(.085, .080, np.abs(x))             # behind a strap to draw it in
        c.tint(1.0 + .25 * strap)
        c.height = c.height + .0022 * strap
        c.line(np.where((back > .5) & (np.abs(x) < .085), np.abs(z - 1.165) - .012, 1.0), .0032)
        c.over(back * step(.0030, .0018, np.abs(np.maximum(np.abs(x) - .012, np.abs(z - 1.165) - .015))), np.array([.10, .08, .06]), rough=.45, metal=.8)
        return 1.0
    s.laid(step(.42, .58, s.mark), vest)
    s.over(.90 * step(.17, .06, np.abs(s.mark - .5)), np.array(wear.INK))
    s.stitch(np.where(s.mark > .6, (s.mark - .93) * .05, 1.0), turn * .0032 + z, (.115, .092, .060), .010, .6)
    return 1.0


def sleeve_look(side):
    """Wide, creased, gathered into a band at the wrist."""
    def look(s):
        shirting(s, 106)
        k = "l-" if side == ".L" else "r-"
        t, _m, about_, _r = s.limb(k + "elbow", k + "hand")
        bend, about = s.elbow(side)
        s.wrinkles(bend, about, 0.0, .110, 7.0, .0055, 107, shade=.34)
        s.wrinkles(bend + .24, about, 60.0, .090, 5.0, .0045, 108, shade=.30)
        s.crumple(about * .034, bend * 8.0, .0036, 109)
        cut = .885
        cuff = step(cut - .006, cut + .006, t)
        pull = np.sin(about_ * .60 + 2.0 * noise(about_ * .06, t * 8, seed=110)) * np.exp(-np.maximum(cut - t, 0) / .10) * (1 - cuff)
        s.height = s.height + .0030 * pull + .0026 * cuff
        s.tint((1.0 + .28 * pull) * (1.0 - .22 * cuff))
        s.line((t - cut) * .25, .0042)
        s.stitch((t - cut - .020) * .25, about_ * .0009, (.13, .10, .07), .010, .7)
        far = np.hypot((t - cut - .045) * .25, (np.abs(about_) - 118.0) * .0009)
        s.over(step(.0085, .0072, far), wear.INK)
        s.over(step(.0066, .0056, far), np.array([.22, .15, .08]), rough=.45)
        s.over(.45 * step(.82, 1.0, t), np.array([.11, .085, .060]))                              # the cuff is grimy
        return 1.0
    return look


def breeches_look(s):
    """Brown ribbed wool, a patch on the left knee, wet below where they bag over the boots."""
    s.stuff("caban", BROWN, wide=.50, contrast=2.0, deep=1.3)
    turn = np.where(s.x > 0, np.arctan2(s.x - .11, -s.y), np.arctan2(s.x + .11, -s.y))
    s.tint(.86 + .30 * (.5 + .5 * np.sin(turn * 92.0)))
    s.height = s.height + .0007 * np.sin(turn * 92.0)
    s.aged(.65, .34, seed=112, tone=(1.25, 1.10, .85))
    s.line(np.where((s.y < 0) & (s.z > .92), s.x - .010 - .4 * np.maximum(.965 - s.z, 0), 1.0), .0040)
    for side, k in ((1, "l-"), (-1, "r-")):
        own = (s.x * side > 0) * 1.0
        t, far, about, _r = s.limb(k + "knee", k + "ankle")
        bend, round_ = s.elbow(".L" if side > 0 else ".R", "upper-leg", "knee", "ankle")
        s.wrinkles(bend, round_, 180.0, .110, 6.0, .0048, 113, own)
        s.wrinkles(bend - .085, round_, 0.0, .070, 6.0, .0055, 114, own)
        s.seam(np.where(own > 0, np.abs(about - side * 90.0) * .0016, 1.0), along=s.z)
        s.tint(1.0 + .35 * own * np.exp(-((far + .01) / .07) ** 2) * step(70, 30, np.abs(about)))
        pocket = np.where((own > 0) & (s.z > .86) & (s.z < 1.02), (np.abs(s.round(-.02)) - 58.0) * .0026 + .35 * (s.z - .94), 1.0)
        s.line(pocket, .0040)
    t, far, about, _r = s.limb("l-knee", "l-ankle")
    box = np.where(s.x > 0, np.maximum(np.abs(about * .0014 + .010) - .056, np.abs(far + .010) - .066), 1.0)
    patch = step(.001, -.001, box)
    s.over(patch, np.array([.040, .040, .042]) * (.55 + .9 * noise(s.x * 150, s.z * 150, s.y * 150, seed=115))[:, None])
    s.height = s.height + .0018 * patch
    s.line(box, .0036)
    s.stitch(box + .007, np.where(np.abs(about * .0014) > np.abs(far), far, about * .0014), (.24, .19, .13), .012, .85)
    s.tint(1.0 - .45 * step(.52, .44, s.z + .05 * (cloud(s.x * 9, s.y * 9, s.z * 9, seed=116) - .5)))
    return 1.0


def boot_look(s):
    """Tall boots, greased, black with water up to the calf; a strap at the top."""
    wear.boot(s, (.058, .031, .017), sole=.026, seed=117, damp=.10)
    x, y, z = s.x, s.y, s.z
    old = cloud(x * 16, y * 16, z * 16, seed=118)
    wet = step(.300, .255, z + .10 * (old - .5))
    s.tint(1.0 - .58 * wet)
    s.rough = s.rough * (1.0 - .45 * wet)
    s.over(.35 * np.exp(-((z + .10 * (old - .5) - .295) / .007) ** 2), np.array([.110, .085, .060]))      # the line the water left
    side = np.sign(x)
    for k, sign in (("l-", 1), ("r-", -1)):
        t, far, about, _r = s.limb(k + "knee", k + "ankle")
        s.seam(np.where((side == sign) & (z > .09), (np.abs(about - sign * 90.0)) * .0010, 1.0), along=z)
        s.wrinkles(np.where(side == sign, .110 - z, 1.0), about, 0.0, .045, 8.0, .0040, 119)
    return 1.0


def head_look(s):
    """A broad face burnt by the weather, in the shade of the peak; brown hair, not shaved for some days."""
    eye = s.joint["l-eye"]
    x, y, z = np.abs(s.x), s.y, s.z
    front = step(eye[1] + .06, eye[1] - .02, y)
    shade = .36 + .30 * step(eye[2] - .005, eye[2] - .080, z) + .10 * step(eye[1] + .03, eye[1] + .10, y)
    beard = front * step(eye[2] - .048, eye[2] - .066, z + .35 * x) * step(eye[2] - .150, eye[2] - .130, z) * (.45 + .5 * noise(x * 500, y * 500, z * 500, seed=121))
    wear.skin(s, shade, (.250, .134, .082), (np.maximum(s.mark, .75 * beard), (.040, .026, .017)), seed=122)
    red = np.exp(-((x - .040) / .020) ** 2 - ((z - eye[2] + .040) / .018) ** 2) + 1.2 * np.exp(-(x / .016) ** 2 - ((z - eye[2] + .040) / .015) ** 2)
    s.colour = s.colour * (1.0 + (front * red)[:, None] * np.array([.20, -.08, -.10]))
    s.over(.75 * front * np.exp(-((x - eye[0]) / .020) ** 4 - ((z - eye[2] - .002) / .0085) ** 2), np.array([.012, .008, .006]))
    s.over(.75 * front * np.exp(-((x - eye[0] - .002) / .022) ** 4 - ((z - eye[2] - .021 - .10 * np.abs(x - eye[0])) / .0050) ** 2), np.array([.028, .018, .012]))
    return .45


def cap_look(s):
    """Thick gray-brown tweed, greasy where the hand takes the peak."""
    s.stuff("hessian_380", (.050, .037, .026), wide=.42, contrast=2.2, deep=1.6)
    x, y, z = s.b.T
    eye = s.joint["l-eye"]
    fleck = noise(x * 210, y * 210, z * 210, seed=124)
    s.tint(.70 + .60 * fleck)
    s.over(.55 * step(.80, .88, noise(x * 130, y * 130, z * 130, seed=125)), np.array([.130, .070, .038]))
    s.aged(.50, .34, seed=126, tone=(1.2, 1.05, .85))
    turn = np.arctan2(x, -(y - eye[1] - .07))
    s.seam(x, step(eye[2] + .05, eye[2] + .07, z), along=y)
    s.seam(y - eye[1] - .055, step(eye[2] + .05, eye[2] + .07, z), along=x)
    peak = step(eye[1] - .012, eye[1] - .030, y + .10 * np.abs(x) - .9 * np.maximum(z - eye[2] - .052, 0) * 2)
    s.tint(1.0 - .30 * peak)
    s.line(y + .10 * np.abs(x) - eye[1] + .018 - 1.8 * np.maximum(z - eye[2] - .052, 0), .0036)
    s.crumple(turn * 1.6, z * 9.0, .0030, 127)
    return 1.0


def strap_look(s):
    """Leather, cracked and dark, with holes; a plain square buckle of iron."""
    s.stuff("brown_leather", (.060, .030, .015), wide=.30, contrast=1.4, deep=1.3, rough=.55)
    x, y, z = s.p.T
    a = np.degrees(np.arctan2(x - x.mean(), -(y - y.mean())))
    h = z - np.interp(a, *(lambda order: (a[order][::200], np.convolve(z[order], np.ones(401) / 401, "same")[::200]))(np.argsort(a)))
    s.tint(.70 + .6 * cloud(a * .05, z * 30, seed=129))
    s.stitch(np.abs(h) - .0165, a * .0026, (.20, .15, .09), .009, .7)
    front = y < y.mean()
    at = s.p[np.argmin(y)]
    far = np.hypot(x - at[0], (y - at[1]) * .3)
    square = np.maximum(np.abs(x - at[0]) / .026, np.abs(z - np.median(z[front & (np.abs(x - at[0]) < .05)])) / .026)
    buckle = front * step(.80, .84, square) * step(1.35, 1.25, square) * step(.040, .034, far)
    wear.iron(s, buckle, seed=130, colour=(.120, .104, .090))
    s.over(front * step(.0030, .0018, np.abs(z - at[2])) * step(.026, .024, np.abs(x - at[0])), np.array([.10, .088, .076]), rough=.45, metal=.8)
    for k in range(4):
        s.over(front * step(.0036, .0026, np.hypot(x - at[0] - .045 - .020 * k, h)), wear.INK)
    return 1.0


def neck_look(s):
    """Dark red cotton with a pale border."""
    x, y, z = s.p.T
    s.stuff("rough_linen", RED, wide=.40, contrast=1.7, deep=1.0)
    s.aged(.35, .30, seed=132, tone=(1.0, .7, .6))
    turn = np.degrees(np.arctan2(x - x.mean(), -(y - y.mean())))
    s.crumple(z * 26.0 + turn * .02, turn * .03, .0034, 133)
    s.over(.8 * step(.17, .13, np.hypot((turn * .0011 / .017) % 1.0 - .5, (z / .017) % 1.0 - .5)), np.array([.26, .19, .13]))
    return 1.1


def pole_look(s):
    g = dressed.facts(NAME)
    along = wear.pole(s, g["foot"], g["top"], (.110, .066, .035), grip=HOLD, radius=.017, seed=134)
    end = float(np.linalg.norm(g["top"] - g["foot"]))
    s.tint(1.0 - .55 * step(.38, .24, along + .10 * noise(along * 0 + s.p[:, 0] * 60, s.p[:, 1] * 60, seed=135)))      # wet at the foot
    wear.iron(s, step(end * .9265, end * .9285, along), seed=136)
    s.line(along - end * .9275, .0034)
    s.over(step(end - .010, end - .004, along) * step(.02, .012, np.hypot(s.p[:, 0] - g["top"][0], s.p[:, 1] - g["top"][1])), np.array([.40, .37, .32]), rough=.98)
    return .8


def welt_look(s):
    shirting(s, 101)
    s.tint(np.full(s.size, .66))
    return 1.0


LOOKS = {"trunk": trunk_look, "sleeve.L": sleeve_look(".L"), "sleeve.R": sleeve_look(".R"), "welt": welt_look, "hand": lambda s: wear.hand(s, 137), "boot": boot_look, "breeches": breeches_look,
         "head": head_look, "cap": cap_look, "strap": strap_look, "neck": neck_look, "pole": pole_look}


NEVER = ("trunk", "boot", "strap")                          # these do not get the pale side of make/ally_wear.py: their linen or their gloss catches the lamp already


def build(look=None, only=False):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = person()
    s = dressed.Stand(p, pose(p))
    leather = p.wear("culturalibre_male_boots")
    top = shirt(p, s)
    low = breeches(p, s, leather)
    trunk, sleeves = dressed.coat_parts(top, s, rounds=0, plug=(1.00, 1.470))
    legs = dressed.solid(dressed.close(dressed.rounder(low, 2)), step=.004, out=.002)
    boots = dressed.boot_parts(s, leather, fill=.48)              # up into the breeches: no daylight between them
    head = dressed.hairy(dressed.head_part(s, low=.06), s, hair=.010, lip=0, nape=.052, tufts=1.0)
    hands = {side: dressed.hand_part(s, side) for side in (".L", ".R")}
    wool, peak = (s.posed(x) for x in cap(p))
    wool = dressed.on(dressed.solid(dressed.close(dressed.rounder(wool, 1)), dressed.rounder(dressed.thick(peak, .0055), 1), step=.0025, soft=.003), "head")
    strap = dressed.band(s, [trunk, legs], 1.066, tall=.021, buckle=268)          # a leather belt with a plain square buckle
    stick = pole()
    welts = [dressed.welt(top, trunk, sleeves[k], k, radius=.0085) for k in (".L", ".R")]
    neck = dressed.neckcloth(p, s, top)
    if look:
        clay_look([stick, neck, trunk, *sleeves.values(), *welts, legs, *boots.values(), head, *hands.values(), wool, strap], look)
        if only:
            sys.exit(0)
    mouth = p.joint["l-eye"] * (0, 1, 1) + (0, -.030, -.070)
    g = dressed.facts(NAME, foot=BUTT, top=TOP_, right=dressed.hold(s, ".R"), mouth=s.spot("head", mouth))
    w = dressed.Dressed(NAME, s, tool=(g["foot"], g["top"]), sleeves=(".L", ".R"))
    w.looks, w.never = LOOKS, NEVER
    w.shell(trunk, 1640, look="trunk", mark=dressed.carried(trunk.v, top.v, top.vest)[:, 0])
    for side in (".L", ".R"):
        w.shell(sleeves[side], 850, look="sleeve" + side)
        w.shell(hands[side], 600, look="hand")
        w.shell(boots[side], 790, look="boot")
    for side, one in zip((".L", ".R"), welts):                   # it goes as one with the bone that turns half as far as the arm
        w.shell(one, 250, rounds=0, bone="sleeve" + side if side in w.sleeves else None, look="welt")
    w.shell(legs, 1700, look="breeches")
    w.shell(head, 1640, fine=lambda q: smooth(-.02, -.10, q[:, 1] - head.v[:, 1].mean()), look="head", mark=head.hair)
    w.shell(wool, 720, bone="head", look="cap")
    w.shell(neck, 480, rounds=4, look="neck")
    w.shell(strap, 380, rounds=0, look="strap")
    w.shell(stick, 480, bone="tool", look="pole")
    return w


# ------------------------------------------------------------------------------------------------ the clips
TOP, END = dressed.on_slate()                                    # one stroke on the slate, in his own frame: the board stands to his right


LIFTED, LEANS, ROUND = np.array([.04, .19, .235]), np.array([.12, 0, 0]), np.array([.08, -.05, 0])      # when he calls: so far his pole hand goes up and back beside the shoulder (the arm is 52 cm long: further out it loses the pole), so much the pole leans, so far it goes round


def clips(rig, only=None):
    g = dressed.facts(NAME)
    m = dressed.Acts(rig, hangs=(0.0, 1.0), rides=("chest", "hips"))
    want = lambda name: not only or name in only
    foot, top = g["foot"], g["top"]
    if want("idle-loop"):                                        # one breath; he leans on the pole and comes off it; he looks along the bridge
        m.play("idle-loop", 4.0, {
            "at": [(0, (0, 0, 0)), (1.4, (.014, -.006, -.002)), (2.9, (-.022, .006, -.004)), (4, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (1.5, (0, -1.0, -1.8)), (3.0, (0, 2.0, 2.2)), (4, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (1.6, (1.2, .8, .6)), (3.1, (-.5, -1.5, -1.2)), (4, (0, 0, 0))],
            "chest": [(0, (0, 0, 0)), (1.6, (-3.3, .5, -.8)), (3.4, (.6, 0, .3)), (4, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.8, (.5, .4, .6)), (1.5, (1.8, 4, -19)), (2.3, (1.5, 3.5, -23)), (3.3, (-.7, 0, 2)), (4, (0, 0, 0))]})
    if want("call"):                                             # the thumb leaves the belt, the arm goes up; the pole goes up on his other side, before the lit gate: all of him shouts
        loud = {"at": (.006, -.022, -.002), "hips": (0, 0, 1), "spine": (-1, 2, 2), "chest": (-1, 4, 3), "head": (-8, 1, -12)}
        turn = dressed.turning(g["right"], (-.30, -.22, .93), (.15, -.95, -.20))
        far = np.array([-.455, -.235, 1.925]) - m.head["hand.R"]
        butt, grip = m.head["tool"], m.head["hand.L"]
        axis = np.array(m.poser.tail["tool"]) - butt
        axis /= np.linalg.norm(axis)
        long = float((grip - butt) @ axis)

        def pole(now):
            up = float(smooth(.05, .46, now) * (1 - smooth(.98, 1.44, now)))
            pump = .018 * math.sin(math.pi * min(1.0, max(0.0, (now - .50) / .40))) ** 2
            at = butt + axis * long + up * LIFTED + up * np.array([0, 0, pump]) + ROUND * math.sin(math.pi * up)      # out and round his shoulder, not through it
            way = axis + up * LEANS
            return at - way / np.linalg.norm(way) * long, way / np.linalg.norm(way) * long, 0.0, 0.0
        m.play("call", 1.5, {
            "at": [(.08, (0, 0, 0)), (.44, loud["at"]), (.95, loud["at"]), (1.46, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.42, loud["hips"]), (.95, loud["hips"]), (1.44, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (.18, (1.5, -1, -2)), (.46, loud["spine"]), (.95, loud["spine"]), (1.45, (0, 0, 0))],
            "chest": [(.03, (0, 0, 0)), (.22, (1, -1, -2)), (.50, loud["chest"]), (.74, (-3, 4, 5)), (.95, loud["chest"]), (1.47, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.30, loud["head"]), (.95, loud["head"]), (1.40, (0, 0, 0))],
            "with hand.R": [(.06, (1, 0, 0)), (.36, (0, 0, 0)), (1.02, (0, 0, 0)), (1.40, (1, 0, 0))],
            "reach hand.R": [(.06, (0, 0, 0)), (.22, (-.17, -.17, .25)), (.46, tuple(far)), (.64, tuple(far + (.012, -.01, .012))), (.98, tuple(far)), (1.22, (-.17, -.16, .28)), (1.47, (0, 0, 0))],
            "elbow.R": [(.06, None), (.42, (-.85, .35, -.30)), (1.0, (-.85, .35, -.30)), (1.44, None)],
            "elbow.L": [(.05, None), (.44, (.80, .45, -.40)), (1.0, (.80, .45, -.40)), (1.44, None)],
            "turn hand.R": [(.10, (0, 0, 0)), (.46, turn), (.98, turn), (1.42, (0, 0, 0))]}, tool=pole)
    if want("chalk"):                                            # the pole swings up, its foot with the chalk draws one stroke down the slate
        body = {"at": (.016, -.040, -.006), "hips": (0, 1, -7), "spine": (4, 1, -10), "chest": (5, 2, -13), "head": (-7, -3, -10)}
        about = m.roll(body, TOP, np.array([.270, -.500, 1.44]) - TOP)
        tool = dressed.swing(m.head["tool"], m.poser.tail["tool"], m.head["hand.L"], (TOP, END), ((.270, -.500, 1.47), (.270, -.500, 1.41)), bow=.22, slide=(-.20, .0), about=about)
        m.play("chalk", 1.5, {
            "at": [(0, (0, 0, 0)), (.56, body["at"]), (.90, body["at"]), (1.46, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.52, body["hips"]), (.90, body["hips"]), (1.42, (0, 0, 0))],
            "spine": [(.02, (0, 0, 0)), (.58, body["spine"]), (.86, (6, 1, -10)), (1.44, (0, 0, 0))],
            "chest": [(.05, (0, 0, 0)), (.60, body["chest"]), (.88, (7, 2, -12)), (1.46, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.40, body["head"]), (.90, (-3, -3, -9)), (1.38, (0, 0, 0))]}, tool=tool)
    return m


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    if "paint" in words:
        wear.paint(NAME, LOOKS, never=NEVER)
        sys.exit(0)
    robed.main(NAME, lambda: build(NAME + "_clay" if "clay" in words else None, "clay" in words and len(words) == 1), clips)
