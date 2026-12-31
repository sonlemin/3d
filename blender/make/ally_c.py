"""The ally, idea C: the log driver. About sixty, in a flat cap, a red neckerchief, a waistcoat over rolled shirt sleeves and tall boots, both hands on the hook pole.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/ally_c.py -- ally
    ... -- ally paint     only the sheet of their clothes once more, work/bases/ally_worn_c (make/ally_wear.py), from what the last build wrote
    ... -- ally clay      only clay pictures, work/ally/ally_clay.jpg        ... -- ally quick     body and weights only, for tools/try_clip.py

After real things: the men who steered the timber down the rivers of Norway with their hook poles (Domkirkeodden, public domain):
- waistcoat, wide shirt sleeves, the hand on the pole at the height of the neck: https://www.europeana.eu/item/753/_011012777343
- breeches bloused over tall boots, the pole with its small iron hook: https://www.europeana.eu/item/753/_011012774483
- the flat cap: https://www.europeana.eu/item/753/_011012751123 ; the moustache: https://www.europeana.eu/item/753/_011012774256
- one at work: both hands on the pole, he leans into it with his whole body: work/refs/ally_raft (the clip `chalk`)
How they stand: old drawings of men who rest on a staff, the weight on one leg, that hip out, the shoulders the other way, the hands one over the other
(CC0, the Metropolitan Museum: work/refs/r6_pose 014, 015, 017). The head: make/ally_face.py.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import clay

clay.FINE = 3072                                                  # texels to a side of their sheet: a face is looked at from near
import ally_face
import ally_wear as wear
import dressed
import figure
import kit
import numpy as np
import robed
from clay import smooth
from surface import cloud, noise, step

NAME = kit.named("ally", "c")
SHAPE, TALL = {"caucasian-male-young": .35, "caucasian-male-old": .65, "universal-male-young-maxmuscle-averageweight": .40, "universal-male-old-averagemuscle-maxweight": .32,
               "universal-male-old-averagemuscle-averageweight": .28}, 1.80
SOLE = 0.012
FOOT_L, FOOT_R = (.205, -.150), (-.075, .035)                     # the weight is on the right leg, under the head; the left one stands out, its knee bent
BUTT, TOP_ = np.array([.085, -.470, .002]), np.array([.275, -.300, 2.06])     # the pole, its foot and its upper end below the iron
RADIUS, HOLD, UNDER = .0165, 1.395, 1.150                         # the left hand has it at this height, the right one under it
ROLLED = {".L": .40, ".R": .30}                                   # so far down the forearm the sleeves reach


def person():
    p = dressed.Person(SHAPE, TALL)
    p.fingers(".L", (50, 88, 62), (20, 38, 50), 54)
    return p.fingers(".R", [(48, 84, 58), (52, 86, 60), (55, 88, 62), (58, 90, 64)], (20, 36, 48), 52)


def pose(p):
    up = p.joint["l-ankle"][2] + SOLE
    way = (TOP_ - BUTT) / np.linalg.norm(TOP_ - BUTT)
    left, turn_l = dressed.holding(p, ".L", BUTT + way * HOLD / way[2], way, (-.62, -.62, .10), -.018, .036)
    right, turn_r = dressed.holding(p, ".R", BUTT + way * UNDER / way[2], way, (.72, -.62, .02), -.018, .036)
    return {"at": (-.052, .012, SOLE - .020), "hips": (3, 6, 5), "spine": (4, -4, 2), "chest": (5, -5, 3), "head": (-8, 6, 11),
            "pin foot.L": (*FOOT_L, up), "face foot.L": (0, 0, 30), "pin foot.R": (*FOOT_R, up), "face foot.R": (0, 0, 16),
            "pin hand.L": left, "face hand.L": turn_l, "aim elbow.L": (.80, .20, -.75),
            "pin hand.R": right, "face hand.R": turn_r, "aim elbow.R": (-.80, -.05, -.65)}


def snip(piece, value):
    """The cloth where `value` (one number for each corner) is above 0, cut along a clean line through its faces."""
    value = np.where(np.abs(value) < 1e-6, 1e-6, value)
    v, w, between, faces = list(piece.v), list(piece.w), {}, []

    def edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in between:
            t = value[key[0]] / (value[key[0]] - value[key[1]])
            between[key] = len(v)
            v.append(piece.v[key[0]] * (1 - t) + piece.v[key[1]] * t)
            w.append(piece.w[key[0]] * (1 - t) + piece.w[key[1]] * t)
        return between[key]
    for f in piece.q:
        row = []
        for a, b in zip(f, list(f[1:]) + [f[0]]):
            if value[a] > 0:
                row.append(a)
            if (value[a] > 0) != (value[b] > 0):
                row.append(edge(a, b))
        if len(row) >= 3:
            faces += [row] if len(row) <= 4 else [[row[0], row[i], row[i + 1]] for i in range(1, len(row) - 1)]
    made = dressed.sheet(np.array(v), faces, np.array(w), int(piece.k[0]))
    return dressed.biggest(dressed.keep(made, np.ones(len(made.v), dtype=bool)))


def shirt(p, s):
    """A wide linen shirt, its sleeves rolled up. Returns it as it fell; .bx, .by, .bz: where each corner was when they stood straight."""
    whole = dressed.island(p.wear("male_casualsuit01"), 0)
    piece = dressed.biggest(dressed.keep(whole, whole.v[:, 2] > 1.045))
    neck = p.joint["neck"]
    near = smooth(.150, .115, np.hypot(piece.v[:, 0], piece.v[:, 1] - neck[1])) * smooth(neck[2] - .170, neck[2] - .120, piece.v[:, 2])
    piece = dressed.even(piece, near, 90, hems=5)                 # its turned-down collar becomes a plain soft neckband, as in the photograph
    piece = dressed.rounder(piece, 1)                             # fine enough for real folds
    side = piece.v[:, 0] > 0
    along = np.where(side, dressed.along(p, piece, "elbow", "hand", ".L"), dressed.along(p, piece, "elbow", "hand", ".R"))
    arms = dressed.share(piece, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    cut_at = np.where(side, ROLLED[".L"], ROLLED[".R"])
    piece.w = np.column_stack([piece.w, along])
    piece = snip(piece, np.where(arms < .5, 1.0, cut_at - along))
    along, piece.w = piece.w[:, -1], piece.w[:, :-1]
    x, y, z = np.abs(piece.v[:, 0]), piece.v[:, 1], piece.v[:, 2]
    side, arms = piece.v[:, 0] > 0, dressed.share(piece, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    front = smooth(-.01, -.05, y)
    top = 1.525 - front * (.235 * smooth(.100, .010, x))          # the waistcoat's edge runs down to the first button
    vest = smooth(top + .006, top - .006, z) * smooth(.40, .30, arms)
    n = dressed.ways(piece)
    end = np.where(side, ROLLED[".L"], ROLLED[".R"]) - along
    full = smooth(.30, .7, arms) * smooth(.0, .12, end)
    limb = np.where(side[:, None], p.joint["l-elbow"] - p.joint["l-shoulder"], p.joint["r-elbow"] - p.joint["r-shoulder"])
    long = np.where(arms > .3, np.clip(along + 1.2, 0, 2), 0)[:, None] * limb * .10 * smooth(.3, .7, arms)[:, None]      # a sleeve that is too long lies in folds
    slack = np.array([0, 0, -1.0]) * (.045 * smooth(1.45, 1.10, z) * (1 - smooth(.2, .4, arms)))[:, None]      # and a shirt hangs over its belt
    cut = piece.v + n * (.006 + .032 * full + .012 * (1 - full))[:, None] + long + slack - n * (.011 * smooth(.11, .0, end) * smooth(.4, .7, arms))[:, None]
    pins = np.max([vest * smooth(1.28, 1.40, z) * .8, smooth(.05, .0, end) * (arms > .5), smooth(1.520, 1.545, z), smooth(1.075, 1.055, z)], 0)
    fallen = s.drape(piece, pins, rest=cut, name="r6_shirt", bend=.25, stiff=14, heavy=.22, hold=4, move=30, calm=24)
    fallen = dressed.calm(fallen, 1)
    for k, deep in ((".L", .0130), (".R", .0120)):
        fallen = dressed.creases(p, piece, fallen, k, deep, wide=.50, count=7)
    fallen.w = np.column_stack([fallen.w, vest, piece.v[:, 0], y, z])
    fine = dressed.rounder(fallen, 1)
    fine.bx, fine.by, fine.bz, fine.w = fine.w[:, -3], fine.w[:, -2], fine.w[:, -1], fine.w[:, :-4]
    return fine


def rolls(shirt_):
    """The ends of the sleeves, turned up twice: two soft rings each."""
    made = []
    for rim in dressed.rims(shirt_):
        row = np.array(rim[:-1] if rim[0] == rim[-1] else rim)
        if dressed.share(shirt_, *dressed.ARMS[".L"], *dressed.ARMS[".R"])[row].mean() < .6:
            continue
        made.append(dressed.roll(shirt_, rim, tall=.058, thick=.0125, waves=.07, seed=len(made)))
    assert len(made) == 2, "two sleeves"
    return made


def waistcoat(p, s, top):
    """Thick wool, a cloth of its own over the shirt: buttoned at the breast, open below, where it hangs away from the belly."""
    x = np.abs(top.bx)
    front = top.v[:, 1] < s.place["spine"][1] - .02
    gap = np.where(front, .003 + .060 * smooth(1.235, 1.10, top.bz), -1)
    hem = 1.094 + .012 * smooth(.02, .16, x) - .026 * front * smooth(.14, .05, x)
    arms = dressed.share(top, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    up = 1.525 - smooth(-.01, -.05, top.by) * (.235 * smooth(.100, .010, x))
    n, v = dressed.ways(top), top.v                               # let out first and cut afterwards: a cut edge has no sure way out of its own
    low = smooth(1.24, 1.09, v[:, 2] + .02)
    out = .0085 + .014 * low + .003 * low * np.sin(np.arctan2(v[:, 0], -v[:, 1]) * 9)
    out = out + .0050 * np.sin(v[:, 2] * 62 + np.abs(v[:, 0]) * 55 + 1.5 * np.sin(v[:, 0] * 25)) * smooth(.03, .12, np.abs(v[:, 0])) * smooth(1.40, 1.25, v[:, 2]) * smooth(1.10, 1.16, v[:, 2])      # drawn slantwise from the arms to the buttons
    let = dressed.calm(dressed.sheet(v + n * out[:, None], top.q, np.column_stack([top.w, dressed.ways(dressed.calm(top, 6))])), 2)
    piece = snip(let, np.min([(.36 - arms) * .2, top.bz - hem, up - top.bz, np.where(front, np.abs(top.bx - .004) - gap, 1.0)], 0))
    n, piece.w = piece.w[:, -3:], piece.w[:, :-3]
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    piece = dressed.even(piece, np.zeros(len(piece.v)), 1, hems=30)
    m, deep = len(piece.v), .0080
    q = [list(f) for f in piece.q] + [[i + m for i in reversed(f)] for f in piece.q]
    for r in dressed.rims(piece):
        q += [[r[k + 1], r[k], r[k] + m, r[k + 1] + m] for k in range(len(r) - 1)]
    both = dressed.sheet(np.concatenate([piece.v + n * deep / 2, piece.v - n * deep / 2]), q, np.concatenate([piece.w, piece.w]), int(piece.k[0]))
    return dressed.solid(both, step=.0026, soft=.002)


def breeches(p, s, boots):
    """Wide breeches that hang over the tops of the boots."""
    whole = dressed.island(p.wear("male_casualsuit01"), 0)
    piece = snip(whole, np.minimum(1.115 - whole.v[:, 2], whole.v[:, 2] - .395))
    piece = dressed.rounder(piece, 1)
    z = piece.v[:, 2].copy()
    n = dressed.ways(piece)
    long = piece.v.copy()
    long[:, 2] -= .125 * smooth(.95, .42, z)                      # longer than the leg: they bag
    cut = long + n * (.006 + .036 * smooth(1.0, .75, z))[:, None]
    piece.v = piece.v + n * (.012 * smooth(.62, .46, z))[:, None]
    pins = np.max([smooth(1.045, 1.075, z), smooth(.445, .420, z)], 0)
    fallen = s.drape(piece, pins, rest=cut, over=(boots,), name="r6_breeches", bend=.7, stiff=18, heavy=.35, hold=4, move=30, calm=24)
    fallen = dressed.calm(fallen, 1)
    n, z = dressed.ways(fallen), fallen.v[:, 2]                   # thick wool stands off the leg
    leg = np.where(dressed.share(fallen, "thigh.L", "shin.L", "foot.L") > dressed.share(fallen, "thigh.R", "shin.R", "foot.R"), 1.0, -1.0)
    full = (.012 * smooth(1.00, .86, z) + .014 * smooth(.70, .55, z)) * smooth(.385, .46, z)
    full = full * (1 - .8 * smooth(.05, .55, -n[:, 0] * leg) * smooth(.66, .84, z))      # not where the thighs meet
    turn = np.arctan2(n[:, 0], -n[:, 1])
    full = full * (1 + .35 * np.sin(4 * turn + 7 * z * leg + 1.1 * leg) * smooth(.98, .84, z) + .20 * np.sin(7 * turn - 16 * z + 2.0 * leg) * smooth(.72, .55, z))
    fallen.v = fallen.v + n * full[:, None]
    return fallen


def pouch(s, legs, strap):
    """What the chalk is kept in: a small flat bag of leather on the belt, its flap white with chalk."""
    spine = np.array(s.place["hips"])
    way = np.array([-.62, -.78, 0.0])
    way /= np.linalg.norm(way)
    side = np.array([way[1], -way[0], 0.0]) * -1
    near = legs.v[(np.abs(legs.v[:, 2] - .985) < .03) & (np.abs((legs.v - spine) @ side) < .05)]
    at = spine * (1, 1, 0) + way * ((near - spine) @ way).max() + (0, 0, .985) + way * .007
    cube = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], dtype=float)
    q = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]

    def block(half, off, taper=1.0):
        v = cube * half
        v[:, 0] *= np.where(v[:, 2] < 0, taper, 1)
        made = dressed.finer(dressed.sheet(v, q, np.zeros((8, len(dressed.OWNER)))), 1)
        made = dressed.rounder(made, 2)
        made.v = made.v + off
        made.v = at + made.v[:, :1] * side + made.v[:, 1:2] * way + made.v[:, 2:] * np.array([0, 0, 1.0])
        return made if dressed._volume(made) > 0 else dressed.sheet(made.v, [f[::-1] for f in made.q], made.w)
    parts = [block((.056, .020, .066), (0, .012, -.004), 1.10), block((.060, .008, .038), (0, .034, .034), .82), block((.012, .006, .030), (0, .038, -.002)), block((.016, .010, .036), (-.030, .004, .064)), block((.016, .010, .036), (.030, .004, .064))]
    return dressed.on(dressed.solid(*parts, step=.0022, soft=.0012), "hips")


def cap(p, skull):
    """A flat cap of wool: a wide soft crown that is highest behind and drawn down in front onto a small peak. Nothing stiff, no band, no badge: no uniform."""
    eye = (p.joint["l-eye"] + p.joint["r-eye"]) / 2
    head = skull[skull[:, 2] > eye[2] + .035]
    middle = np.array([0.0, (head[:, 1].min() + head[:, 1].max()) / 2, eye[2] + .049])
    long = (head[:, 1].max() - head[:, 1].min()) / 2
    n = 64
    t = 2 * np.pi * np.arange(n) / n                              # 0 in front
    ahead = np.cos(t)
    way = np.column_stack([np.sin(t), -ahead])
    oval = lambda x, front, back: 1 / np.sqrt((np.sin(t) / x) ** 2 + (ahead / np.where(ahead > 0, front, back)) ** 2)
    ring, wide = oval(long * .83 + .004, long + .003, long + .003), oval(long * .83 + .030, long + .036, long + .015)
    edge = -.003 - .006 * smooth(.2, 1.0, ahead) - .013 * smooth(0, -1.0, ahead)      # behind it hangs down over the headband: no stiff ring is seen
    top = head[:, 2].max() - middle[2] + .010
    rows = [np.array([[0.0, .014, top]])]
    for u, h in ((.2, .995), (.4, .96), (.6, .885), (.76, .77), (.88, .60), (.96, .39), (1.0, .18), (1.0, .02), (.965, -.10), (.91, -.15)):
        r = wide * u * (1 + u ** 3 * (.018 * np.sin(3 * t + 1.0) + .020 * np.sin(7 * t + 2.0) + .012 * np.sin(13 * t)))
        rows.append(np.column_stack([way[:, 0] * r, way[:, 1] * r + .014 * (1 - u), edge + (top - edge) * h * (1 - .38 * u ** 2 * smooth(.1, 1.0, ahead)) + .0065 * u ** 2 * np.sin(5 * t + .6) + .0035 * u * np.sin(9 * t + 5 * u) - .006 * np.exp(-((t - 4.2) / .5) ** 2) * u]))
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
        x.v = x.v @ clay.around("X", -3).T @ clay.around("Y", -8).T + middle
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
    """work/ally/<name>.jpg: the fine skins from in front, as from the landing, from their left, from behind and from their right."""
    folder = kit.WORK / "ally"
    folder.mkdir(parents=True, exist_ok=True)
    whole = clay.join(*pieces)
    clay.look([whole], folder / (name + ".jpg"), tall=1250, wide=700, high=2.12, low=-.03, sides=("front", "half", "right", "back", "left"))
    clay.look([whole], folder / (name + "_near.jpg"), tall=1000, wide=1000, sides=(((.42, -1.15, 1.62), (.02, -.12, 1.42)), ((-.75, -1.0, 1.5), (0, -.1, 1.30)), ((.6, -1.2, .8), (.05, -.05, .55))))


# ------------------------------------------------------------------------------------------------ what each thing is made of
LINEN, VEST, BROWN, RED = (.310, .245, .170), (.040, .036, .026), (.060, .036, .020), (.150, .022, .015)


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
    s.over(.35 * step(.80, .97, cloud(s.x * 14, s.y * 14, s.z * 11, seed=117)) * step(.95, .70, s.z), np.array([.105, .080, .055]))      # old mud and sawdust
    s.valley(.85, .11, .24, seed=211, broken=.42)
    s.strokes(turn * .10, s.z, .0030, .014, .060, .92, seed=212, inside=step(.47, .33, s.fold), share=.70)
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
    s.valley(.9, .16, .32, seed=221, broken=.40)
    return 1.0


def head_look(s):
    """Skin that has been out in every weather for forty years: red over nose and cheeks, pale where the cap sits, brown spots, gray stubble; pale gray eyes that look past one."""
    from ally_face import SIZE, lines, real
    middle = (s.joint["l-eye"] + s.joint["r-eye"]) / 2 + (0, -.004, 0)
    v = (s.b - middle) / SIZE * 1000.0                            # millimetres from the middle between the eyes
    x, y, z = v.T
    ax, front = np.abs(x), step(62, 30, y)
    hair = step(.35, .65, s.mark)
    wear.skin(s, 1.0, (.300, .158, .098), seed=122)
    flush = 1.1 * np.exp(-((ax - 42) / 17) ** 2 - ((z + 34) / 15) ** 2) + 1.5 * np.exp(-(x / 17) ** 2 - ((z + 36) / 13) ** 2) + .8 * np.exp(-((ax - 88) / 9) ** 2 - ((z + 20) / 34) ** 2) * step(40, 60, y) + .5 * np.exp(-(x / 40) ** 2 - ((z + 135) / 22) ** 2)
    vein = noise(x * .55, y * .55, z * .55, seed=141) * .6 + .6
    s.colour = s.colour * (1.0 + (front * flush * vein)[:, None] * np.array([.20, -.16, -.20]))
    s.tint(1.0 - .30 * step(.66, .80, noise(x * .21, y * .21, z * .21, seed=142)) * step(.3, .6, cloud(x * .05, y * .05, z * .05, seed=143)))      # spots
    hollow = np.exp(-((ax - 32) / 15) ** 2 - ((z + 3) / 12) ** 2) * front
    s.colour = s.colour * (1.0 - hollow[:, None] * np.array([.34, .40, .36]))                       # the eyes lie deep
    beard = front * step(-46, -56, z + .25 * np.maximum(ax - 25, 0)) * step(-150, -132, z) * step(-40, -20, 60 - y) + 0
    dots = noise(x * 1.5, y * 1.5, z * 1.5, seed=144)
    s.over(.34 * beard, np.array([.110, .092, .078]))
    s.over(.75 * beard * step(.62, .80, dots), np.array([.360, .330, .290]))
    s.over(.55 * beard * step(.34, .20, dots), np.array([.045, .034, .028]))
    # the eyes
    _v, _f, eyes = real()
    for k, (ex, ey, ez, r) in enumerate(eyes):
        way = v - (ex, ey, ez)
        far = np.linalg.norm(way, axis=1)
        ball = step(r + 1.15, r + .55, far) * (y < ey + 2)
        look = np.array([-.40, -.90, -.06])                       # they listen: past whoever stands before them, out over the edge
        off = np.degrees(np.arccos(np.clip((way @ look) / np.linalg.norm(look) / np.maximum(far, 1e-6), -1, 1)))
        s.over(ball, np.array([.36, .315, .26]), rough=.22)
        s.over(ball * .45 * step(24, 48, off), np.array([.30, .13, .09]))
        s.over(ball * step(31, 29, off), np.array([.150, .165, .150]) * 1.0, rough=.15)
        s.over(ball * step(31, 29, off) * step(23, 28, off), np.array([.018, .016, .014]))
        s.over(ball * step(13.5, 11.5, off), np.array([.004, .003, .003]), rough=.12)
        spark = np.array([.05, -.90, .32])
        s.over(ball * step(8.5, 6.0, np.degrees(np.arccos(np.clip((way @ spark) / np.linalg.norm(spark) / np.maximum(far, 1e-6), -1, 1)))), np.array([.85, .78, .62]))
        lid = np.exp(-((far - r - 1.2) / .75) ** 2) * (y < ey + 1) * step(ex * 0 + 19, 16, np.abs(x - ex))
        s.over(.95 * lid * (z > ez - 1.0), wear.INK)              # the upper lid: one strong line; the lower one thin
        s.over(.50 * lid * (z <= ez - 1.0), np.array([.050, .018, .012]))
    # ink: along the folds, as one draws an old face
    pen = np.zeros(s.size, dtype=np.float32)
    wob = noise(x * .12, y * .12, z * .12, seed=145)
    for name, (deep, wide, _full, ink), off, at in lines(v):
        half = (.62 + .30 * deep * np.sin(np.pi * np.clip(at * .92 + .08, 0, 1)) ** .8) * ink ** .5 * (.7 + .6 * wob)
        half = half * step(0.0, .10, at) * step(1.0, .86, at)
        pen = np.maximum(pen, step(half + .22, half - .12, np.abs(off + .4)) * (half > .2) * min(1.0, .55 + .45 * ink))
    s.over(pen * front * (1 - hair) * .92, wear.INK)
    s.over(.95 * front * (1 - hair) * step(1.5, .7, np.abs(z + 71.5 + .02 * x)) * step(27, 23, ax) * (y < 8), wear.INK)      # the mouth
    under = np.exp(-(x / 13) ** 2 - ((z + 47) / 3.0) ** 2) * (y < 2)
    s.over(.85 * step(.45, .8, under * (1.3 - s.open)), wear.INK)
    s.valley(.85 * (1 - hair) * step(68, 74, ax) * step(20, 45, y), .20, .34, seed=231, broken=.30)                      # the ear
    for sign in (1, -1):                                          # hatching where the cheek falls in and under the jaw
        s.strokes((z + .75 * sign * x) * .001, (sign * x - .75 * z) * .001, .0013, .0042, .017, .62, seed=233 + sign, inside=(x * sign > 0) * front * np.exp(-((ax - 56) / 9) ** 4 - ((z + 66) / 15) ** 4), share=.70)
        s.strokes(z * .001, y * .001 + .4 * z * .001, .0015, .0050, .022, .70, seed=236 + sign, inside=(x * sign > 0) * np.exp(-((z + 122) / 12) ** 4) * step(-12, 6, y) * step(75, 60, y), share=.7)
    # hair: gray, darker in its depth
    strand = noise(x * .95, y * .95, z * .16, seed=146)
    tuft = noise(x * .30, y * .30, z * .10, seed=147)
    gray = np.array([.190, .166, .138]) * (.40 + 1.15 * strand)[:, None] * (.75 + .5 * tuft)[:, None] * (.35 + 1.0 * step(.12, .62, s.fold))[:, None]
    s.over(hair, gray, rough=.80)
    s.over(.9 * hair * step(.24, .14, s.fold), wear.INK)
    s.over(.80 * hair * step(.20, .10, strand) * step(.5, .3, s.fold), wear.INK)
    # the cap throws its shadow down to the cheekbones, slantwise
    s.tint(1.0 - .50 * front * step(2, 22, z + .16 * x) - .16 * front * step(-26, -8, z + .16 * x))
    return .55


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
    s.valley(.9, .20, .36, seed=241, broken=.35)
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
    s.valley(.75, .08, .20, seed=242, broken=.45)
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


def shirting(s, seed):
    """Unbleached linen with a thin blue-gray stripe, washed for years."""
    wear.linen(s, LINEN, seed=seed)


def shirt_look(s):
    """The shirt: soaked under the arms, gray at the band, the sleeves rolled. (mark: the rolls)"""
    shirting(s, 101)
    x, y, z = s.x, s.y, s.z
    turn, front = s.round(-.02), step(-.01, -.04, y)
    lies = np.where(np.abs(x) < .20, x, 0.0)                      # the stripes run down the body and along the sleeves
    for side in (".L", ".R"):
        _bend, about = s.elbow(side)
        lies = np.where((np.abs(x) >= .20) & ((x > 0) == (side == ".L")), about * .00105, lies)
    stripe = np.abs(((lies / .021) % 1.0) - .5)
    s.over(.42 * step(.10, .06, stripe), np.array([.090, .085, .085]))
    s.line(np.where((front > .4) & (z > 1.20) & (np.abs(x) < .05), x - .006, 1.0), .0030)        # its slit, two buttons
    for k in range(3):
        s.button(.014, 1.300 + .070 * k, front, .0062, (.24, .18, .11))
    s.tint(1.0 - .50 * step(.115, .03, np.hypot(np.abs(x) - .20, z - 1.345)))                     # sweat
    for side in (".L", ".R"):
        k = "l-" if side == ".L" else "r-"
        own = (x * (1 if side == ".L" else -1) > .20) * 1.0
        bend, about = s.elbow(side)
        s.wrinkles(np.where(own > 0, bend, 1.0), about, 0.0, .110, 7.0, .0050, 107, shade=.30)
        s.crumple(about * .030, bend * 8.0, .0034, 109, own, shade=.34)
        s.strokes(about * .0010, bend, .0028, .013, .060, .90, seed=251, inside=own * step(.46, .32, s.fold), share=.70)
        s.strokes(bend + about * .0003, about * .0010, .0024, .017, .040, .85, seed=252, inside=own * np.exp(-(bend / .075) ** 4) * step(90, 40, np.abs(about)), share=.55)
    roll = step(.4, .6, s.mark)
    s.tint(1.0 - .16 * roll)
    s.valley(.80, .07, .19, seed=253, broken=.48)
    s.strokes(turn * .0028, z, .0028, .015, .060, .88, seed=254, inside=(np.abs(x) < .20) * step(.45, .30, s.fold), share=.6)
    return 1.0


def vest_look(s):
    """A waistcoat of thick herringbone wool, worn shiny at the pockets, a button gone, one of another colour."""
    x, y, z = s.x, s.y, s.z
    turn = s.round(-.02)
    front, back = step(-.01, -.04, y), step(110, 130, np.abs(turn))
    s.stuff("caban", VEST, wide=.55, contrast=2.0, deep=1.4)
    fish = np.sin((np.abs(((x + y) / .034) % 1.0 - .5) * 2.0 + z / .0105) * 2 * np.pi)
    s.tint(.86 + .30 * fish)
    s.aged(.70, .34, seed=103, tone=(1.25, 1.10, .85))
    s.crumple(z * 12.0 + turn * .015, turn * .035, .0034, 104, .35 + .65 * step(30, 80, np.abs(turn)))
    for k in range(5):
        if k != 1:
            s.button(-.010, 1.130 + .042 * k, front, .0088, (.22, .15, .08) if k != 3 else (.055, .050, .050))
    s.seam(x, back, along=z)
    for side in (1, -1):
        s.seam((turn - side * 92.0) * .0030, along=z)
        s.seam(x - side * (.075 + .25 * np.maximum(z - 1.14, 0)), back, along=z)
        box = np.maximum(np.abs(np.abs(x) - .092) - .036, np.abs(z - 1.172 + .10 * (np.abs(x) - .092)) - .0085)
        welt = front * step(.001, -.001, box) * (x * side > 0)
        s.tint(1.0 + .30 * welt)
        s.height = s.height + .0024 * welt
        s.line(np.where((front > .4) & (x * side > 0), box, 1.0), .0034)
        tear = np.where((front > .4) & (x * side > 0) & (side < 0), np.maximum(np.abs(z - 1.150), np.abs(x + .118) - .010), 1.0)
        s.line(tear, .0030)
    chest = np.maximum(np.abs(x - .092) - .030, np.abs(z - 1.330 + .10 * (x - .092)) - .0075)      # one more on the breast
    s.over(.22 * front * step(.001, -.001, chest), np.array([.11, .095, .07]))
    s.line(np.where(front > .4, chest, 1.0), .0032)
    strap = back * step(.013, .011, np.abs(z - 1.165)) * step(.085, .080, np.abs(x))              # behind a strap to draw it in
    s.tint(1.0 + .25 * strap)
    s.height = s.height + .0022 * strap
    s.line(np.where((back > .5) & (np.abs(x) < .085), np.abs(z - 1.165) - .012, 1.0), .0032)
    s.over(back * step(.0030, .0018, np.abs(np.maximum(np.abs(x) - .012, np.abs(z - 1.165) - .015))), np.array([.10, .08, .06]), rough=.45, metal=.8)
    s.over(.30 * step(.80, .95, cloud(x * 16, y * 16, z * 16, seed=105)), np.array([.20, .17, .13]))                       # chalk dust
    s.valley(.85, .09, .22, seed=255, broken=.45)
    s.strokes(turn * .0030, z + .2 * np.abs(x), .0032, .016, .065, .95, seed=256, inside=step(.47, .33, s.fold), share=.70)
    return 1.0


def hand_look(s):
    """Hands and forearms of someone who has hauled rope for a life: brown, scarred, the knuckles red, the furrows drawn."""
    wear.hand(s, 137)
    s.colour = s.colour * np.array([1.06, .98, .94])
    for k in ("l-", "r-"):
        own = (s.x * (1 if k == "l-" else -1) > 0) * 1.0
        t, far, about, r = s.limb(k + "elbow", k + "hand")
        fore = own * step(1.02, .94, t)
        for a, way, seed in ((150.0, .10, 1), (-150.0, -.06, 2), (100.0, .05, 3)):                    # veins under thin skin
            off = ((about - a - 40 * way * np.sin(t * 9 + seed) + 180) % 360 - 180) * .00075
            s.height = s.height + .0011 * np.exp(-(off / .0021) ** 2) * fore
            s.tint(1.0 - .16 * np.exp(-((off - .003) / .0016) ** 2) * fore)
        s.strokes(about * .00070, far + about * .0002, .0017, .010, .050, .80, seed=261, inside=fore * step(.20, .32, np.abs(((about + 25) % 120) / 120 - .5)), share=.50)
        s.over(.30 * fore * step(.62, .80, noise(about * .12, far * 260, seed=262)) * step(60, 110, np.abs(about)), np.array([.05, .032, .022]))      # hair
        for j in range(2, 6):                                     # each knuckle: red, two small strokes over it
            for i in (1, 2):
                spot = s.joint["%sfinger-%d-%d" % (k, j, i)]
                near = np.linalg.norm(s.b - spot, axis=1)
                s.colour = s.colour * (1.0 + .55 * (np.exp(-(near / .013) ** 2) * own)[:, None] * np.array([.35, -.12, -.16]))
    return .8


def pouch_look(s):
    s.stuff("brown_leather", (.085, .044, .023), wide=.30, contrast=1.4, deep=1.3, rough=.6)
    x, y, z = s.p.T
    mid = (z.max() + z.min()) / 2
    s.tint(.65 + .7 * cloud(x * 40, y * 40, z * 40, seed=151))
    s.over(.70 * step(.52, .78, cloud(x * 60, y * 60, z * 45, seed=152)) * step(mid - .03, mid + .02, z) * step(mid + .055, mid + .040, z), np.array([.46, .43, .37]), rough=.97)      # chalk
    s.valley(.95, .24, .40, seed=153, broken=.10)
    return 1.0


LOOKS = {"shirt": shirt_look, "vest": vest_look, "hand": hand_look, "boot": boot_look, "breeches": breeches_look, "head": head_look, "cap": cap_look, "strap": strap_look, "neck": neck_look,
         "pole": pole_look, "pouch": pouch_look}
NEVER = ("shirt", "vest", "breeches", "boot", "strap", "pouch")                      # these do not get the pale side of make/ally_wear.py: their linen or their gloss catches the lamp already


def jaw_share(s, middle):
    """What goes with the jaw when they call: the chin, the lower lip, half of the cheeks; not the moustache, which hangs from the upper lip."""
    def share(points, names, weight):
        v = ((points - np.array(s.place["head"])) @ np.array(s.turn["head"]) + s.head["head"] - middle) / ally_face.SIZE * 1000.0
        x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
        lip = smooth(-70.5, -73.5, z) * smooth(32, 25, x)
        cheek = smooth(-62, -98, z) * smooth(22, 34, x)
        much = np.maximum(lip, cheek) * smooth(66, 30, y + .2 * np.maximum(z + 100, 0)) * smooth(-138, -118, z)
        front = smooth(0, -1, 0 * x)
        hairy = smooth(.35, .65, dressed.carried(points, share.head.v, share.head.hair)[:, 0]) * smooth(-104, -96, z) + 0 * front
        much = much * (1 - hairy)
        a = names.index("head")
        return names + ["jaw"], np.column_stack([np.where(np.arange(weight.shape[1]) == a, weight * (1 - much)[:, None], weight), weight[:, a] * much])
    return share


def off_the_arm(low, high, most=1.0):
    """Weights of a cloth that lies on the trunk beside a hanging arm: what hangs only a little on the arm lets go of it, or it is drawn up like the skin of a bat."""
    def share(points, names, weight):
        weight = weight.copy()
        for side in (".L", ".R"):
            there = [names.index(n + side) for n in ("arm", "forearm", "sleeve") if n + side in names]
            half = names.index("sleeve" + side)
            much = weight[:, there].sum(1) - .5 * weight[:, half]
            new = most * smooth(low, high, much) * much
            part = np.where(much > 1e-6, new / np.maximum(much, 1e-6), 1.0)
            lost = (weight[:, there] * (1 - part)[:, None]).sum(1)
            weight[:, there] *= part[:, None]
            weight[:, names.index("chest")] += lost * smooth(1.10, 1.22, points[:, 2])
            weight[:, names.index("spine")] += lost * (1 - smooth(1.10, 1.22, points[:, 2]))
        return names, weight
    return share


def tips_share(s, p):
    """The right hand's fingers bend at two places: what lies beyond their middle joints goes with "tips.R"."""
    rows = [np.array([s.spot("hand.R", p.joint["r-finger-%d-%d" % (j, k)]) for k in (1, 2, 3)]) for j in range(2, 6)]

    def share(points, names, weight):
        near, beyond = np.full(len(points), 9.0), np.zeros(len(points))
        for one, two, three in rows:
            way = (three - two) / np.linalg.norm(three - two)
            back = (two - one) / np.linalg.norm(two - one)
            both = (way + back) / np.linalg.norm(way + back)
            for a, b in ((one, two), (two, three)):
                t = np.clip((points - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1.4)[:, None]
                far = np.linalg.norm(points - a - (b - a) * t, axis=1)
                beyond = np.where(far < near, smooth(-.006, .006, (points - two) @ both), beyond)
                near = np.minimum(far, near)
        a = names.index("fingers.R")
        own = weight[:, a] * beyond
        weight = weight.copy()
        weight[:, a] -= own
        return names + ["tips.R"], np.column_stack([weight, own])
    return share


def build(look=None, only=False):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = person()
    s = dressed.Stand(p, pose(p))
    leather = p.wear("culturalibre_male_boots")
    face = ally_face.head(p)
    top = shirt(p, s)
    low = breeches(p, s, leather)
    # trunk and sleeves are three skins that overlap under the waistcoat's armholes: the right arm rests against the belly, and one skin would grow together there
    arm = dressed.share(top, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    inner = dressed.sheet(top.v - dressed.ways(top) * (.0055 * smooth(.02, .16, arm))[:, None], top.q, top.w)
    trunk = dressed.solid(dressed.close(snip(inner, .50 - arm)), step=.0034)
    ends = {".L" if r.v[:, 0].mean() > np.mean(top.v[:, 0]) and dressed.share(r, *dressed.ARMS[".L"]).mean() > .5 else ".R": r for r in rolls(top)}
    sleeve = {side: dressed.solid(dressed.close(snip(top, dressed.share(top, *dressed.ARMS[side]) - .27)), ends[side], step=.0030, soft=.002) for side in (".L", ".R")}
    linen = clay.join(trunk, *sleeve.values())
    rolled = np.concatenate([r.v for r in ends.values()])
    from mathutils.kdtree import KDTree
    tree = KDTree(len(rolled))
    for i, spot in enumerate(rolled):
        tree.insert(spot, i)
    tree.balance()
    for one in sleeve.values():
        one.mark = np.array([float(smooth(.012, .006, tree.find(q)[2])) for q in one.v])
    vest = waistcoat(p, s, top)
    legs = dressed.solid(dressed.close(dressed.rounder(low, 1)), step=.0036, out=.002)
    boots = dressed.boot_parts(s, leather, fill=.48)              # up into the breeches: no daylight between them
    skull = face.v
    head = s.posed(face)
    head.hair = face.hair
    hands = {side: dressed.hand_part(s, side, up=ROLLED[side] - .16, step=.0019) for side in (".L", ".R")}
    wool, peak = (s.posed(x) for x in cap(p, skull))
    wool = dressed.on(dressed.solid(dressed.close(dressed.rounder(wool, 1)), dressed.rounder(dressed.thick(peak, .0060), 1), step=.0022, soft=.003), "head")
    strap = dressed.band(s, [linen, legs], 1.066, tall=.021, buckle=272)          # a leather belt with a plain square buckle
    bag = pouch(s, legs, strap)
    stick = pole()
    neck = dressed.neckcloth(p, s, top, back=.020, front=-.058, tall=.040, tails=(.120, .095), skin=head)
    if look:
        clay_look([stick, neck, linen, vest, legs, *boots.values(), head, *hands.values(), wool, strap, bag], look)
        if only:
            sys.exit(0)
    g = dressed.facts(NAME, foot=BUTT, top=TOP_, right=dressed.hold(s, ".R"), mouth=s.spot("head", face.middle + np.array([0, -.035, -.075]) * ally_face.SIZE),
                      across=np.array(s.turn["head"]) @ (1, 0, 0), knuckles=np.array(s.turn["hand.R"]) @ np.cross(*p.palm(".R")[1:3]))
    hinge = np.array(s.spot("head", face.middle + np.array([0, .070, -.030]) * ally_face.SIZE))
    chin = np.array(s.spot("head", face.middle + np.array([0, -.020, -.105]) * ally_face.SIZE))
    w = dressed.Dressed(NAME, s, tool=(g["foot"], g["top"]), sleeves=(".L", ".R"), extra=[("jaw", tuple(hinge), tuple(chin), "head"), ("fingers.R", *(tuple(s.spot("hand.R", p.joint["r-finger-3-%d" % k])) for k in (1, 2)), "hand.R"), ("tips.R", *(tuple(s.spot("hand.R", p.joint["r-finger-3-%d" % k])) for k in (2, 3)), "fingers.R")], open_=(".R",))
    w.looks, w.never = LOOKS, NEVER
    for piece in (head, *hands.values()):                         # their folds count as those of cloth do: ink lies in them
        piece.k = np.full(len(piece.f), clay.KINDS.index("dead_cloth"), dtype=np.int32)
    jaw = jaw_share(s, face.middle)
    jaw.head = head
    w.shell(trunk, 1300, look="shirt", rounds=3, mark=np.zeros(len(trunk.v)), share=off_the_arm(.30, .95, .5))
    for side in (".L", ".R"):
        w.shell(sleeve[side], 1250, look="shirt", mark=sleeve[side].mark, rounds=6)
    w.shell(vest, 1900, look="vest", rounds=3, share=off_the_arm(.25, .80, .45))
    for side in (".L", ".R"):
        w.shell(hands[side], 1150, look="hand", dense=1.7, rounds=1, share=tips_share(s, p) if side == ".R" else None)
        w.shell(boots[side], 800, look="boot")
    w.shell(legs, 2300, look="breeches")
    at = np.array(s.place["head"])
    ahead = np.array(s.turn["head"]) @ (0, -1, 0)
    w.shell(head, 3300, fine=lambda q: smooth(.0, .09, (q - at) @ ahead) * smooth(1.52, 1.56, q[:, 2]), look="head", mark=head.hair, share=jaw, dense=2.3, rounds=1)
    w.shell(wool, 850, bone="head", look="cap")
    w.shell(neck, 620, rounds=4, look="neck")
    w.shell(strap, 380, rounds=0, look="strap")
    w.shell(bag, 300, bone="hips", look="pouch")
    w.shell(stick, 480, bone="tool", look="pole")
    return w


# ------------------------------------------------------------------------------------------------ the clips
TOP, END = dressed.on_slate()                                    # one stroke on the slate, in their own frame: the board stands to their right


class Acts(dressed.Acts):
    """And two small bones more: "jaw": (degrees that it opens, 0, 0) "open": (degrees that the right fist opens at the knuckles, at the middle joints, 0), "roll hand.R": (degrees that it lies further round the pole, 0, 0)."""

    def __init__(self, rig, facts):
        super().__init__(rig, hangs=(0.0, 0.0), rides=("chest", "chest"))
        self.across, self.knuckles = (facts[k] / np.linalg.norm(facts[k]) for k in ("across", "knuckles"))

    def solve(self, pose, tool=None):
        from mathutils import Matrix, Vector
        if tool is not None:                                      # the right hand holds the pole as the left one does, by the share "grip"
            share = pose.get("grip", (1.0, 0, 0))[0]
            end, way, slid, about = (*tool, 0.0, 0.0)[:4]
            turn = self._lean(way, about + pose.get("roll hand.R", (0, 0, 0))[0])      # its fist may lie another way round the wood than the left one
            line = np.asarray(way, dtype=float) / np.linalg.norm(way)
            goal = np.asarray(end) + turn @ (self.head["hand.R"] - self.head["tool"]) + line * slid
            axis, angle = Matrix(turn.tolist()).to_quaternion().to_axis_angle()
            pose = dict(pose)
            free, bend = np.array(pose.get("reach hand.R", (0, 0, 0))), np.array(pose.get("turn hand.R", (0, 0, 0)))
            pose["reach hand.R"] = tuple(share * (goal - self.head["hand.R"]) + (1 - share) * free)
            pose["turn hand.R"] = tuple(share * np.array(axis) * math.degrees(angle) + (1 - share) * bend)
        turn, place = super().solve(pose, tool)
        for bone, key, line, k, sign in (("jaw", "jaw", self.across, 0, 1.0), ("fingers.R", "open", self.knuckles, 0, -1.0), ("tips.R", "open", self.knuckles, 1, -1.0)):
            much = pose.get(key, (0.0, 0, 0))[k]
            if bone == "tips.R":                                  # what hangs on a bone that hangs on the hand
                up = "fingers.R"
                turn[bone], place[bone] = turn[up].copy(), place[up] + turn[up] @ Vector(self.head[bone] - self.head[up])
            if much and bone in turn:
                turn[bone] = turn[self.poser.parent[bone]] @ Matrix.Rotation(math.radians(sign * much), 3, Vector(line))
        return turn, place

    def roll_right(self, pose, tool):
        """How far round the pole the right fist must lie so that it is in line with its forearm, and the arm is long enough."""
        def bad(angle):
            turn, place = self.solve({**pose, "roll hand.R": (angle, 0, 0)}, tool)
            arm, rest = np.array(place["hand.R"] - place["forearm.R"]), self.head["hand.R"] - self.head["forearm.R"]
            far = np.linalg.norm(np.array(place["hand.R"] - place["arm.R"]))
            return -float((np.array(turn["hand.R"]) @ rest) @ arm / np.linalg.norm(arm) / np.linalg.norm(rest)) + 9 * max(0.0, far - .475) + .0015 * abs(angle)
        return min(range(-170, 171, 5), key=bad)


def clips(rig, only=None):
    g = dressed.facts(NAME)
    m = Acts(rig, g)
    want = lambda name: not only or name in only
    none = (0, 0, 0)
    butt, grip = m.head["tool"], m.head["hand.L"]
    axis = np.array(m.poser.tail["tool"]) - butt
    axis /= np.linalg.norm(axis)
    long = float((grip - butt) @ axis)

    def leaning(much):
        """The pole stays on the ground and leans so far: metres at the height of the left hand."""
        def tool(now):
            way = axis * long + np.array(much(now))
            return butt, way / np.linalg.norm(way) * long, 0.0, 0.0
        return tool
    if want("idle-loop"):                                        # a breath; the weight goes from one leg to the other and back; the head turns after a sound from below, stays, comes back
        ease = lambda now: .5 - .5 * math.cos(2 * math.pi * now / 4.0)
        m.play("idle-loop", 4.0, {
            "at": [(0, none), (1.1, (.010, -.004, -.003)), (2.3, (.034, -.010, -.007)), (3.2, (.014, .002, -.002)), (4, none)],
            "hips": [(0, none), (1.1, (0, -1.5, -.8)), (2.4, (.5, -5.0, -2.5)), (4, none)],
            "spine": [(0, none), (1.2, (-.8, 1.0, .5)), (2.5, (.8, 3.4, 1.6)), (4, none)],
            "chest": [(0, none), (1.3, (-4.2, .8, -.4)), (2.7, (1.0, 1.8, 1.0)), (4, none)],
            "head": [(0, none), (.7, (.5, 1, -2)), (1.5, (-1.0, -3, -30)), (2.4, (1.5, -5, -34)), (3.2, (.5, 0, -6)), (4, none)]},
            tool=leaning(lambda now: (.020 * ease(now), -.006 * ease(now), 0)))
    if want("call"):                                             # a deep breath, the right hand leaves the pole and goes beside the mouth, the pole is pushed away, the chest goes up and forward
        turn = dressed.turning(g["right"], (.28, -.60, .75), (.93, .05, -.30))
        loud = {"at": (.010, -.055, .004), "hips": (-2, -2, -3), "spine": (-7, 1, -3), "chest": (-11, 1, -4), "head": (-13, -4, -11)}
        still = {**{k: v for k, v in loud.items()}, "grip": (0, 0, 0)}
        far = m.where(still, "head", g["mouth"]) + np.array([-.098, -.008, -.090]) - m.head["hand.R"]
        push = lambda now: float(smooth(.05, .46, now) * (1 - smooth(.98, 1.44, now)))
        m.play("call", 1.5, {
            "at": [(.02, none), (.24, (-.006, .022, -.004)), (.50, loud["at"]), (.98, loud["at"]), (1.46, none)],
            "hips": [(0, none), (.46, loud["hips"]), (.98, loud["hips"]), (1.44, none)],
            "spine": [(0, none), (.24, (-3, 0, 0)), (.50, loud["spine"]), (.78, (-4, 1, -3)), (.98, loud["spine"]), (1.45, none)],
            "chest": [(.03, none), (.26, (-8, 0, -1)), (.50, loud["chest"]), (.78, (-7, 1, -4)), (.98, loud["chest"]), (1.47, none)],
            "head": [(0, none), (.24, (4, 0, -4)), (.48, loud["head"]), (.96, loud["head"]), (1.42, none)],
            "jaw": [(.34, none), (.50, (17, 0, 0)), (.66, (13, 0, 0)), (.80, (18, 0, 0)), (.98, (10, 0, 0)), (1.12, none)],
            "open": [(.10, none), (.36, (40, 88, 0)), (1.02, (40, 88, 0)), (1.34, none)],
            "grip": [(0, (1, 0, 0)), (.10, (1, 0, 0)), (.40, none), (1.02, none), (1.40, (1, 0, 0)), (1.5, (1, 0, 0))],
            "reach hand.R": [(.10, none), (.26, tuple(far * .5 + (-.06, -.03, 0))), (.46, tuple(far)), (.64, tuple(far + (.004, -.008, .008))), (.98, tuple(far)), (1.20, tuple(far * .5 + (-.06, -.03, 0))), (1.44, none)],
            "elbow.R": [(.08, None), (.44, (-.78, -.20, -.60)), (1.0, (-.78, -.20, -.60)), (1.42, None)],
            "turn hand.R": [(.10, none), (.46, turn), (.98, turn), (1.42, none)]}, tool=leaning(lambda now: np.array([.150, -.050, .010]) * push(now)))
    if want("chalk"):                                            # the pole swings up, both hands on it; they step out with the right foot and push its foot with the chalk down the slate, as one pushes a log
        body = {"at": (-.115, -.050, -.050), "hips": (4, -3, -7), "spine": (7, -8, -5), "chest": (6, -9, -5), "head": (-6, 5, -24)}
        there = np.array([.020, -.500, 1.17])
        about = m.roll({**body, "grip": (0, 0, 0)}, TOP, there - TOP)
        slid = float(np.clip(np.linalg.norm(there - TOP) - long, -.50, 0))
        round_ = m.roll_right(body, (TOP, there - TOP, slid, about))
        tool = dressed.swing(m.head["tool"], m.poser.tail["tool"], m.head["hand.L"], (TOP, END), (there + (0, 0, .03), there + (0, 0, -.05)), bow=.24, slide=(-.50, .0), about=about)
        print("chalk: the fists lie", about, "and", about + round_, "degrees round the pole")
        step_ = (-.200, -.060, 0)
        m.play("chalk", 1.5, {
            "at": [(0, none), (.20, (.020, 0, -.004)), (.58, body["at"]), (.90, body["at"]), (1.20, (-.030, -.01, -.012)), (1.46, none)],
            "hips": [(0, none), (.54, body["hips"]), (.90, body["hips"]), (1.42, none)],
            "spine": [(.02, none), (.60, body["spine"]), (.88, (11, -10, -5)), (1.44, none)],
            "chest": [(.05, none), (.60, body["chest"]), (.88, (9, -11, -5)), (1.46, none)],
            "head": [(0, none), (.40, body["head"]), (.90, (-3, 5, -24)), (1.38, none)],
            "roll hand.R": [(.02, none), (.56, (round_, 0, 0)), (.92, (round_, 0, 0)), (1.46, none)],
            "reach foot.R": [(.14, none), (.32, (-.11, -.03, .055)), (.50, step_), (1.00, step_), (1.20, (-.10, -.03, .050)), (1.40, none)]}, tool=tool)
    return m


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    if "paint" in words:
        wear.paint(NAME, LOOKS, never=NEVER)
        sys.exit(0)
    robed.main(NAME, lambda: build(NAME + "_clay" if "clay" in words else None, "clay" in words and len(words) <= 2), clips)
