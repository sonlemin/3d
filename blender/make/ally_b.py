"""The ally, idea B: the one who is awake. A woman with the long cane of a knocker-up, one hand on her hip.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/ally_b.py -- ally_b
    ... -- paint     only the sheet of her clothes once more, work/bases/ally_worn_b (make/ally_wear.py), from what the last build wrote
    ... -- clay      only clay pictures, work/ally/ally_b_clay.jpg        ... -- quick     body and weights only, for tools/try_clip.py

After real things:
- Who she is: a knocker-up. She was awake all night so that others could sleep, and woke them with a long light stick at the window; what they wanted stood in chalk
  on slates by their doors: https://en.wikipedia.org/wiki/Knocker-up . One with his long cane at a house, 1947: https://commons.wikimedia.org/wiki/File:Porder.jpg (Nationaal Archief)
- Her dress and how she stands: the fishwives of Newhaven, photographed by D. O. Hill and R. Adamson, 1843-47 (Metropolitan Museum, CC0): rolled sleeves, a dark bodice, the
  overskirt drawn up over the hips, a hand on the hip, the other arm stretched out:
  https://www.metmuseum.org/art/collection/search/282022 , https://www.metmuseum.org/art/collection/search/268435 , https://www.metmuseum.org/art/collection/search/268443
- Her headcloth, tied at the nape: a herdswoman of 1938 (Norwegian Museum of Cultural History, public domain): https://www.europeana.eu/item/502/_011013415037
- The stripes of skirt and overskirt, narrow and even, run down the cloth as in those three photographs; the kerchief with small dots is of the same time.
The body, the shirt's cut and the boots are MakeHuman's (CC0, see make/dressed.py); skirts and headcloth are cut here; all cloth fell by Blender's own simulation.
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

NAME = "ally_b"
SHAPE, TALL = {"caucasian-female-young": .65, "caucasian-female-old": .35, "universal-female-young-averagemuscle-averageweight": .35, "universal-female-young-maxmuscle-averageweight": .15,
               "universal-female-young-averagemuscle-maxweight": .15, "universal-female-old-averagemuscle-averageweight": .20, "universal-female-old-averagemuscle-maxweight": .15}, 1.65
SOLE = 0.018
FOOT_L, FOOT_R = (.150, -.120), (-.095, .030)                     # her weight is on the right leg, that hip is out
FOOT, TIP = np.array([.345, -.245, .002]), np.array([.400, -.170, 2.085])     # the cane: light, taller than she is; the chalk is tied to its tip
HOLD = .885                                                       # the left hand has it at this height


def person():
    p = dressed.Person(SHAPE, TALL).bind(1.09, 1.31, 90)
    p.fingers(".L", (62, 94, 62), (24, 42, 56), 56)
    return p.fingers(".R", [(10, 16, 10), (13, 19, 12), (17, 22, 14), (22, 26, 16)], (0, 8, 8), 10, 1.5)


def pose(p):
    up = p.joint["l-ankle"][2] + SOLE
    way = (TIP - FOOT) / np.linalg.norm(TIP - FOOT)
    spot = FOOT + way * HOLD / way[2]
    wrist, turn = dressed.holding(p, ".L", spot, way, (.10, -.85, -.35))
    return {"at": (-.038, .004, SOLE - .012), "hips": (0, 5, 4), "spine": (-1, -6, -3), "chest": (-3, -2, -3), "head": (-1, 1, -9),
            "pin foot.L": (*FOOT_L, up), "face foot.L": (0, 0, 30), "pin foot.R": (*FOOT_R, up), "face foot.R": (0, 0, 10),
            "pin hand.L": wrist, "face hand.L": turn, "aim elbow.L": (.75, .75, -.1),
            "pin hand.R": (-.216, .034, 1.086), "face hand.R": dressed.facing(p, ".R", (.40, -.82, -.40), (.80, .22, -.44)), "aim elbow.R": (-.90, .42, -.10)}


def shirt(p, s):
    """A shift with full sleeves, rolled up to over the elbows; over it a dark bodice that lies close, and a neckerchief whose ends are tucked into it.
    Returns the shift as it fell, with bodice and kerchief raised on it."""
    whole = dressed.island(p.wear("male_casualsuit06"), 0)
    for side, letter in ((".L", "l-"), (".R", "r-")):
        a, b = p.joint[letter + "shoulder"], p.joint[letter + "elbow"]
        rim = min(dressed.rims(whole), key=lambda r: np.linalg.norm(whole.v[r].mean(0) - (a * .4 + b * .6)))
        whole = dressed.longer(whole, rim, b - a, .062, flare=.004)
    piece = dressed.biggest(dressed.keep(whole, (whole.v[:, 2] > .955) & ~((whole.v[:, 1] < -.045) & (whole.v[:, 2] > 1.322 + .95 * np.abs(whole.v[:, 0])))))      # open at the throat
    x, y, z = np.abs(piece.v[:, 0]), piece.v[:, 1], piece.v[:, 2]
    up = np.where(piece.v[:, 0] > 0, dressed.along(p, piece, "shoulder", "elbow", ".L"), dressed.along(p, piece, "shoulder", "elbow", ".R"))
    arms = dressed.share(piece, *dressed.ARMS[".L"], *dressed.ARMS[".R"])
    front = smooth(-.02, -.05, y)
    neck = 1.375 - front * .125 * smooth(.095, .010, x)           # the bodice's upper edge: a round neck, deep in front
    bodice = smooth(neck + .006, neck - .006, z) * smooth(.150, .138, x + .5 * np.maximum(z - 1.27, 0)) * smooth(.30, .20, arms)
    ahead = smooth(-.025, -.050, y)                               # the kerchief: a band from each shoulder to where they cross on her breast; behind it hangs down in a point
    low = ahead * (1.205 + 1.10 * x) + (1 - ahead) * (1.165 + 1.35 * x)
    high = ahead * (1.262 + 1.90 * x) + (1 - ahead) * 1.50
    shawl = smooth(low - .005, low + .005, z) * smooth(high + .005, high - .005, z) * smooth(.40, .22, arms)
    fan = np.where(ahead > .5, np.arctan2(x, np.maximum(z - 1.190, .004)) * 3.4, (z - low) * 26.0)
    pleat = shawl * np.sin(2 * np.pi * fan + 1.0) + shawl * .8 * (piece.v[:, 0] > 0) * ahead * smooth(.07, .02, x)       # her left side lies over the right one
    n = dressed.ways(piece)
    cut = piece.v + n * (.003 + .026 * smooth(.35, .7, arms) + .006 * (1 - bodice))[:, None]
    pins = np.max([bodice, smooth(.78, .86, up) * (arms > .5), smooth(1.35, 1.38, z), smooth(.985, .965, z)], 0)
    fallen = dressed.calm(s.drape(piece, pins, rest=cut, name="b_shirt", bend=.8, stiff=15, heavy=.22, calm=24), 2)
    fallen.w = np.column_stack([fallen.w, bodice, shawl, pleat])
    fine = dressed.rounder(fallen, 2)
    bodice, shawl, pleat, fine.w = fine.w[:, -3], fine.w[:, -2], fine.w[:, -1], fine.w[:, :-3]
    fine.bodice, fine.shawl = bodice, shawl
    fine.v = fine.v + dressed.ways(fine) * (.0055 * smooth(.35, .65, bodice) + .0095 * smooth(.35, .65, shawl) + .0030 * pleat)[:, None]
    return fine


def skirts(p, s):
    """The skirt of heavy wool to the calf, and over it the overskirt, drawn up and tucked in at the waist. Returns both as they fell."""
    ankle, bare = p.wear("toigo_ankle_boots_male"), p.piece("body")
    bare = dressed.biggest(dressed.keep(bare, dressed.share(bare, *dressed.ARMS[".L"], *dressed.ARMS[".R"]) < .35))          # the hand on the hip lies on the cloth: it must not catch it
    under = dressed.skirt([(0, 1.045, (0, -.056), (.138, .100)), (.12, .97, (0, -.045), (.185, .140)), (.24, .87, (0, -.030), (.232, .178)), (.55, .60, (0, -.030), (.285, .240)), (1, .275, (0, -.030), (.335, .310))],
                          162, 27, 18, lambda u: .003 + .030 * u ** .7, seed=4)
    pins = (under.row < 3) * 1.0
    low = s.drape(under, pins, over=(bare, ankle), body=False, name="b_skirt", bend=2.5, stiff=25, heavy=.40, calm=34)
    c = np.array(s.place["hips"]) - s.head["hips"]
    mid = lambda x, y: (x + c[0], y + c[1])
    lift = lambda u, a: (.055 * (1 + np.cos(a - np.radians(118))) - .030) * np.sin(np.pi * min(1.0, u * 1.05)) ** 1.5       # it hangs lower behind and to her left
    over = dressed.skirt([(0, 1.050, mid(0, -.056), (.146, .108)), (.14, 1.000, mid(0, -.045), (.225, .180)), (.36, .895, mid(0, -.036), (.292, .245)), (.56, .785, mid(0, -.030), (.318, .282)),
                          (.70, .735, mid(0, -.030), (.312, .278)), (.84, .775, mid(0, -.030), (.278, .236)), (1, .880, mid(0, -.030), (.226, .178))], 168, 26, 21, lambda u: .003 + .017 * np.sin(np.pi * u) ** .8, seed=9, drop=lift)
    pins = ((over.row < 2) | (over.row > 23)) * 1.0
    body = s.posed(bare)
    body = dressed.biggest(dressed.keep(body, (body.v[:, 2] > .55) & (body.v[:, 2] < 1.30)))
    high = s.settle(over, pins, [low, body], name="b_over", calm=46, bend=1.6, stiff=16, heavy=.30, thick=.005)
    high = dressed.keep(high, over.row < 20)                      # what is turned up inside has done its work: it held the roll of the hem
    a, b = (np.arctan2(q.v[:, 0], -q.v[:, 1]) for q in (under, dressed.keep(over, over.row < 20)))      # how far round each corner was cut: the stripes run down the cloth, not down the air
    low, high = dressed.calm(low, 2), dressed.calm(high, 2)
    low.cut, high.cut = a, b
    return low, high


def headcloth(p, s, head):
    cloth, pins, knot = dressed.kerchief(head, s, p, tail=0)
    body = s.posed(p.piece("body"))
    back = dressed.biggest(dressed.keep(body, (body.v[:, 2] > 1.10) & (dressed.share(body, "head") < .6)))
    thin = clay.fewer(clay.Piece(head.v.copy(), head.f.copy()), 9000)
    fallen = s.settle(cloth, pins, [thin, back], name="b_cloth", calm=40, bend=.6, stiff=14, heavy=.18, thick=.004)
    return dressed.calm(fallen, 2), knot


def ends_of(knot, s):
    """What hangs out under the knot at her nape: the point of the cloth and its two short ends."""
    turn = np.array(s.turn["head"])
    at = lambda x, y, z: knot + turn @ np.array([x, y, z])
    v, cols, down = [], 15, 12
    for j in range(down):
        t = j / (down - 1)
        for k in range(cols):
            u = 2 * k / (cols - 1) - 1
            v.append(at(u * (.050 * (1 - t) ** .75 + .005) + .006 * np.sin(5 * t), .012 + .030 * t + .008 * np.cos(7.5 * u) * (.35 + .65 * t) - .014 * u * u * (1 - t), .010 - .165 * t))
    q = [[j * cols + k, (j + 1) * cols + k, (j + 1) * cols + k + 1, j * cols + k + 1] for j in range(down - 1) for k in range(cols - 1)]
    leaf = dressed.thick(dressed.rounder(dressed.on(dressed.sheet(np.array(v), q, np.zeros((len(v), len(dressed.OWNER)))), "head"), 1), .007)
    tails = [dressed.on(dressed.rod([at(0, .008, 0), at(side * .018, .020, .004), at(side * .042, .024, -.010), at(side * .056, .020, -.036), at(side * .060, .016, -.062)], [.010, .012, .011, .012, .005], 9, squash=.55), "head") for side in (1, -1)]
    return [leaf, *tails, dressed.on(clay.egg(at(0, .010, 0), (.017, .014, .014), "dead_cloth"), "head")]


def bun(p, s):
    """Her hair under the cloth: a knot of it at the back of the head."""
    eye = p.joint["l-eye"]
    egg = clay.egg(np.array([0.0, eye[1] + .172, eye[2] + .012]), (.046, .040, .042), "dead_skin")
    dressed.on(egg, "head")
    return s.posed(egg)


def cane():
    """2.1 m of peeled ash, thinner towards the tip; there a stub of chalk is bound on with cord."""
    way = (TIP - FOOT) / np.linalg.norm(TIP - FOOT)
    at = lambda t: FOOT + (TIP - FOOT) * t
    wood = dressed.rod([at(0), at(.004), at(.05), at(.35), at(.7), at(.965)], [.0100, .0122, .0122, .0115, .0100, .0080], 9)
    chalk = dressed.rod([TIP - way * .085, TIP - way * .008, TIP], [.0085, .0085, .006], 8)
    cord = dressed.rod(np.array([TIP - way * (.088 - .0062 * t) + .0100 * (np.cos(6.283 * t) * np.array([1, 0, 0]) + np.sin(6.283 * t) * np.array([0, 1, 0])) for t in np.linspace(0, 9, 130)]), .0034, 6)
    return dressed.solid(wood, chalk, cord, step=.0022, soft=.002)


def clay_look(pieces, name):
    """work/ally/<name>.jpg: the fine skins from in front, from half its left, from its left, from behind and from its right."""
    folder = kit.WORK / "ally"
    folder.mkdir(parents=True, exist_ok=True)
    clay.look([clay.join(*pieces)], folder / (name + ".jpg"), tall=1350, wide=700, high=2.12, low=-.03, sides=("front", "half", "right", "back", "left"))


def hems(g):
    return moves.Hems([(r[0], (r[1], r[2]), (r[3], r[4])) for r in g["rings"]], count=6, first=270.0, stiff=1.6, leg=(.09, .07), drag=1.0, name="hem")


def stripes(skin, fallen, count=64):
    """For each corner of the skin: where it lies between two stripes, 0 to 1, from how the cloth was cut."""
    rough = dressed.sheet(fallen.v, fallen.q, np.column_stack([fallen.w, np.cos(fallen.cut), np.sin(fallen.cut)]))
    fine = dressed.rounder(rough, 2)
    got = dressed.carried(skin.v, fine.v, fine.w[:, -2:])
    return .5 + .5 * np.sin(count * np.arctan2(got[:, 1], got[:, 0]))


# ------------------------------------------------------------------------------------------------ what each thing is made of
LINEN, NIGHT, RED, CREAM = (.285, .228, .160), (.022, .017, .017), (.074, .018, .012), (.150, .112, .072)


def trunk_look(s):
    """The shift of linen, over it a dark bodice laced in front, over her shoulders a red kerchief with small dots. (mark: the bodice, dim: the kerchief)"""
    wear.linen(s, LINEN, seed=41)
    x, y, z = s.x, s.y, s.z
    turn = s.round(-.02)
    front, back = step(-.01, -.04, y), step(110, 130, np.abs(turn))
    s.crumple(turn * .06, z * 5.0, .0030, 42)

    def bodice(c):
        c.stuff("caban", (.030, .0165, .0125), wide=.50, contrast=2.0, deep=1.2)
        c.aged(.60, .30, seed=43, tone=(1.2, 1.1, 1.0))
        c.crumple(z * 13.0 + turn * .015, turn * .035, .0030, 44, .4 + .6 * step(30, 80, np.abs(turn)))
        for side in (1, -1):                                     # seams that shape it, before and behind
            c.seam(x - side * (.058 + .16 * np.maximum(z - 1.10, 0)), front, along=z)
            c.seam(x - side * (.055 + .22 * np.maximum(z - 1.10, 0)), back, along=z)
            c.seam((turn - side * 92.0) * .0028, along=z)
        gap = .011 + .05 * np.maximum(z - 1.10, 0)               # laced: a slit in which the linen shows, a cord across it
        slit = front * step(gap + .001, gap - .001, np.abs(x))
        c.over(slit, np.array(LINEN) * .55)
        c.height = c.height - .003 * slit
        c.line(np.where(front > .4, np.abs(x) - gap, 1.0), .0036)
        up = (z / .036) % 1.0
        cross = np.minimum(np.abs(np.abs(x) - gap * 1.5 * np.abs(2 * up - 1)), 1.0)
        c.over(front * step(.0034, .0020, cross) * step(gap * 1.6, gap * 1.45, np.abs(x)), np.array([.200, .150, .095]))
        c.over(front * step(.0052, .0042, np.hypot(np.abs(x) - gap * 1.5, (up - .0 - (up > .5)) * .036)), np.array(wear.INK))
        return 1.0

    def shawl(c):
        c.stuff("caban", (.132, .027, .018), wide=.60, contrast=1.8, deep=.9)
        c.aged(.35, .28, seed=45, tone=(1.0, .8, .7))
        u, v = turn * .0026 / .021, z / .021                       # small dots, every other row shifted by half
        row = np.floor(v)
        dots = np.hypot((u + .5 * (row % 2)) % 1.0 - .5, v - row - .5)
        c.over(.85 * step(.17, .13, dots), np.array([.300, .225, .150]))
        c.crumple(z * 16.0 + np.abs(turn) * .05, turn * .02, .0035, 46)
        return 1.0
    s.laid(step(.42, .58, s.mark), bodice)
    s.laid(step(.42, .58, s.dim), shawl)
    for edge in (s.mark, s.dim):
        s.over(.85 * step(.17, .06, np.abs(edge - .5)), np.array(wear.INK))
    s.over(.55 * step(1.0, .98, z), np.array([.020, .012, .010]))
    return 1.0


def sleeve_look(side):
    """Linen, full, rolled up over the elbow."""
    def look(s):
        wear.linen(s, LINEN, seed=48)
        bend, about = s.elbow(side)
        s.wrinkles(bend + .045, about, 20.0, .075, 7.0, .0048, 49)
        s.wrinkles(bend + .185, about, 60.0, .080, 5.5, .0042, 50)
        s.crumple(about * .040, bend * 9.0, .0030, 51)
        for k in (-.012, -.034):                                  # the turns of the roll
            s.line(bend - k - .004 * noise(about * .03, about * 0 + k * 99, seed=52), .0030, .75)
        return 1.0
    return look


def skirt_look(dark, light, thin, apron, seed):
    """Heavy striped wool. (mark: from stripe to stripe)"""
    def look(s):
        s.stuff("hessian_380", (1.0, 1.0, 1.0), wide=.55, contrast=1.6, deep=1.0)
        turn, m = s.round(-.03), s.mark
        soft = .035
        band = step(.52 - soft, .52 + soft, m)
        cloth = s.colour.copy()
        s.colour = cloth * (np.array(dark) + (np.array(light) - np.array(dark)) * band[:, None])
        s.over(.8 * step(.95, .985, m), np.array(thin) * cloth)      # a thin pale thread in the middle of each light stripe
        s.aged(.45, .36, seed=seed, tone=(1.15, 1.05, .95))
        low = s.low(turn)
        out = step(-.25, .10, (s.f[:, 0] * s.x + s.f[:, 1] * (s.y + .03)) / np.hypot(s.x, s.y + .03).clip(.02))
        if apron:                                                # over it the apron, drawn up with it: coarse, stained, narrower than the skirt
            def coarse(c):
                c.stuff("hessian_380", (.064, .040, .022), wide=.32, contrast=2.2, deep=1.8)
                c.aged(.45, .50, seed=seed + 3, tone=(1.1, 1.0, .9))
                c.crumple(turn * .07, s.z * 3.0, .0045, seed + 4)
                wet = cloud(turn * .035, s.z * 9.0, seed=seed + 5, octaves=3)
                c.tint(1.0 - .45 * step(.52, .62, wet))
            edge = (np.abs(turn + 4 + 9 * (noise(s.z * 7, s.z * 0, seed=seed + 6) - .5)) - 52.0) * .0045
            s.laid(step(.001, -.001, edge) * out, coarse)
            s.line(np.where(out > .5, edge, 1.0), .0046)
            s.stitch(np.where(out > .5, edge + .012, 1.0), s.z, (.20, .15, .10), .014, .7)
        else:
            s.crumple(turn * .075, s.z * 2.2, .0045, seed + 7)
            fray = noise(turn * 1.3, s.z * 60, seed=seed + 8)
            s.over(.6 * step(.012, .002, low + .007 * (fray - .5)) * out, np.array([.120, .085, .055]))
            for h in (.030, .062):                               # the hem, and a tuck above it
                s.line(np.where(out > .5, low - h, 1.0), .0028, .7, .0014)
            s.mud(.46, .62, seed=seed + 9)
        pull = np.sin(turn * .55 + 2.0 * noise(turn * .05, s.z * 6, seed=seed + 1)) * step(.90, 1.02, s.z)      # gathered into the band
        s.height = s.height + .0030 * pull
        s.tint(1.0 + .25 * pull)
        s.over(.85 * (1 - out), np.array([.018, .011, .009]))
        return 1.1
    return look


def cap_look(s):
    """The headcloth: washed linen with two woven lines along its edge."""
    wear.linen(s, (.300, .242, .172), seed=61)
    x, y, z = s.b.T
    middle = np.array([0.0, s.joint["l-eye"][1] + .10, s.joint["l-eye"][2] + .02])
    turn, up = np.degrees(np.arctan2(x, -(y - middle[1]))), z - middle[2]
    s.crumple(up * 24.0 + .012 * np.abs(turn), turn * .035, .0032, 62, .9)
    s.crumple(np.abs(turn) * .055, up * 12.0, .0024, 63, step(60, 120, np.abs(turn)))
    ahead = y - (middle[1] - .082 + .55 * np.maximum(-up, 0) - .10 * np.maximum(up, 0) * 0)
    for h in (.014, .022):
        s.over(.70 * step(.0024, .0012, np.abs(ahead - h)), np.array([.085, .030, .022]))
    s.over(.40 * step(.02, -.05, up) * step(100, 150, np.abs(turn)), np.array([.10, .075, .05]))
    return 1.0


def face_look(s):
    """In the shade of the cloth; brown hair with gray in it, drawn back."""
    eye = s.joint["l-eye"]
    x, y, z = np.abs(s.x), s.y, s.z
    front = step(eye[1] + .06, eye[1] - .02, y)
    shade = .44 + .16 * step(eye[2] - .02, eye[2] - .09, z)
    parted = eye[2] + .050 - .30 * x + .006 * noise(x * 300, z * 40, seed=60)                   # drawn back from a parting, over the temples behind the ears
    hair = np.maximum(s.mark, step(parted - .003, parted + .003, z + 1.1 * np.maximum(y - eye[1] - .035, 0)) * step(eye[2] - .030, eye[2] - .010, z))
    wear.skin(s, shade, (.250, .138, .088), (hair, (.040, .026, .017)), seed=64)
    cheek = np.exp(-((x - .038) / .018) ** 2 - ((z - eye[2] + .040) / .017) ** 2) + .8 * np.exp(-(x / .014) ** 2 - ((z - eye[2] + .040) / .014) ** 2)
    s.colour = s.colour * (1.0 + (front * cheek)[:, None] * np.array([.18, -.08, -.10]))
    s.over(.75 * front * np.exp(-((x - eye[0]) / .019) ** 4 - ((z - eye[2] - .002) / .0080) ** 2), np.array([.012, .008, .006]))
    s.over(.70 * front * np.exp(-((x - eye[0] - .002) / .021) ** 4 - ((z - eye[2] - .020 - .10 * np.abs(x - eye[0])) / .0040) ** 2), np.array([.030, .019, .013]))
    s.over(.7 * step(1.40, 1.37, z), np.array([.020, .010, .008]))
    return .45


def band_look(s):
    """The apron's band: coarse linen, stitched along both edges."""
    s.stuff("hessian_380", (.120, .086, .054), wide=.30, contrast=2.0, deep=1.6)
    s.aged(.40, .40, seed=66)
    h = s.z - np.median(s.z)
    turn = s.round(-.03)
    s.stitch(np.abs(h - .012 * np.cos(np.radians(turn)) * 0) - .011, turn * .0026, (.24, .19, .13), .012, .8)
    return 1.0


def cane_look(s):
    g = dressed.facts(NAME)
    along = wear.pole(s, g["foot"], g["tip"], (.165, .106, .058), grip=HOLD, radius=.011, seed=67)
    end = float(np.linalg.norm(g["tip"] - g["foot"]))
    s.over(step(end - .100, end - .097, along), np.array([.150, .112, .068]) * (.45 + 1.0 * (.5 + .5 * np.sin(along * 2 * np.pi / .0062)))[:, None], rough=.95)      # the cord
    s.over(step(end - .036, end - .034, along), np.array([.46, .42, .36]) * (.75 + .4 * noise(along * 300, s.p[:, 0] * 300, seed=68))[:, None], rough=.98)      # the chalk
    for k in (.42, .81, 1.18, 1.52):                             # where side twigs were cut off
        ring = np.exp(-((along - k) / .006) ** 2)
        s.tint(1.0 - .5 * ring)
        s.height = s.height + .0015 * ring
    return .8


def welt_look(s):
    wear.linen(s, LINEN, seed=41)
    s.tint(np.full(s.size, .70))
    return 1.0


LOOKS = {"trunk": trunk_look, "sleeve.L": sleeve_look(".L"), "sleeve.R": sleeve_look(".R"), "welt": welt_look, "arm": lambda s: wear.hand(s, 69), "face": face_look, "cap": cap_look,
         "boot": lambda s: wear.boot(s, (.040, .022, .013), sole=.022, seed=70), "leg": wear.stocking, "band": band_look,
         "over": skirt_look((.026, .017, .012), (.066, .043, .026), (.085, .058, .036), True, 71), "skirt": skirt_look(NIGHT, RED, CREAM, False, 81), "cane": cane_look}


NEVER = ("trunk", "cap", "boot")                          # these do not get the pale side of make/ally_wear.py: their linen or their gloss catches the lamp already


def build(look=None, only=False):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = person()
    s = dressed.Stand(p, pose(p))
    top = shirt(p, s)
    low, high = skirts(p, s)
    trunk, sleeves = dressed.coat_parts(top, s, rounds=0, plug=(.98, 1.362), cuffs=False)
    low_ = smooth(1.045, 1.005, trunk.v[:, 2])[:, None]             # what is tucked into the skirt lies close: when she bends it must not come out under the band
    middle = trunk.v[np.abs(trunk.v[:, 2] - 1.03) < .02].mean(0)
    trunk.v = trunk.v + (middle - trunk.v) * (1.0, 1.0, 0.0) * .14 * low_
    for side in (".L", ".R"):
        rim = min(dressed.rims(top), key=lambda r: np.linalg.norm(top.v[r].mean(0) - np.array(s.place["forearm" + side])))
        sleeves[side] = dressed.solid(sleeves[side], dressed.rounder(dressed.roll(top, rim, .046, .0125, .10, 1.0 if side == ".L" else 4.0), 1), step=.003, soft=.004)
    skirt = dressed.solid(dressed.close(dressed.rounder(low, 1)), step=.004, out=.003)
    tucked = dressed.solid(dressed.close(dressed.rounder(high, 1)), step=.004, out=.004)
    face = dressed.hairy(dressed.head_part(s, low=.06), s, hair=.016, lip=0, nape=.045)
    under = dressed.solid(face, bun(p, s), step=.003, soft=.02, kind="dead_skin")
    cloth, knot = headcloth(p, s, under)
    scarf = dressed.solid(dressed.thick(dressed.rounder(cloth, 1), .007), *ends_of(knot, s), step=.0028, soft=.004)
    arms = {side: dressed.hand_part(s, side, up=-.42) for side in (".L", ".R")}
    boots = dressed.boot_parts(s, p.wear("toigo_ankle_boots_male"))
    body = s.posed(p.piece("body"))
    legs = {}
    for side in (".L", ".R"):
        own = dressed.keep(body, (dressed.share(body, "thigh" + side, "shin" + side, "foot" + side) > .5) & (body.v[:, 2] < .62) & (body.v[:, 2] > .10))
        own = dressed.rounder(dressed.biggest(own), 1)
        own.v = own.v + dressed.ways(own) * (.004 - .011 * smooth(.215, .185, own.v[:, 2]))[:, None]
        legs[side] = dressed.solid(dressed.close(own), step=.004)
    stick, waist = cane(), dressed.band(s, [trunk, tucked], 1.056, tall=.017, deep=.006, reach=.20)
    welts = [dressed.welt(top, trunk, sleeves[k], k, radius=.0085) for k in (".L", ".R")]
    if look:
        clay_look([stick, trunk, *sleeves.values(), *welts, skirt, tucked, waist, face, scarf, *arms.values(), *boots.values(), *legs.values()], look)
        if only:
            sys.exit(0)
    ring = robed.rings(skirt, (.93, .32), .95)
    g = dressed.facts(NAME, tip=TIP, foot=FOOT, right=dressed.hold(s, ".R"), rings=[[z, *m, *h] for z, m, h in ring])
    w = dressed.Dressed(NAME, s, hems(g), tool=(g["tip"], g["foot"]))
    w.looks, w.never = LOOKS, NEVER
    w.shell(face, 1300, fine=lambda q: smooth(-.02, -.08, q[:, 1] - face.v[:, 1].mean()), look="face", mark=face.hair)
    w.shell(scarf, 1000, rounds=4, look="cap")
    bodice, shawl = dressed.carried(trunk.v, top.v, np.column_stack([top.bodice, top.shawl])).T
    w.shell(trunk, 1560, look="trunk", mark=bodice, dim=lambda _q: shawl)
    for side in (".L", ".R"):
        w.shell(sleeves[side], 540, look="sleeve" + side)
        w.shell(arms[side], 720, look="arm")
        w.shell(boots[side], 360, look="boot")
        w.shell(legs[side], 100, look="leg")
    for side, one in zip((".L", ".R"), welts):                   # it goes as one with the bone that turns half as far as the arm
        w.shell(one, 250, rounds=0, bone="sleeve" + side if side in w.sleeves else None, look="welt")
    w.shell(waist, 250, rounds=0, look="band")
    w.shell(tucked, 1740, hems=True, cloth=lambda q: smooth(.99, .84, q[:, 2]), look="over", mark=stripes(tucked, high))
    w.shell(skirt, 1960, hems=True, fine=lambda q: smooth(.86, .74, q[:, 2]), look="skirt", mark=stripes(skirt, low))
    w.shell(stick, 240, bone="tool", look="cane")
    return w


# ------------------------------------------------------------------------------------------------ the clips
TOP, END = dressed.on_slate()                                    # one stroke on the slate, in her own frame: the board stands to her right


def clips(rig, only=None):
    g = dressed.facts(NAME)
    m = dressed.Acts(rig, hems(g), hangs=(0.0, 1.0), rides=("chest", "hips"))
    want = lambda name: not only or name in only
    tip, foot = g["tip"], g["foot"]
    if want("idle-loop"):                                        # one breath; her weight goes over a little and comes back; she looks along the bridge
        m.play("idle-loop", 4.0, {
            "at": [(0, (0, 0, 0)), (1.3, (.020, -.005, -.004)), (2.7, (-.010, .004, 0)), (4, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (1.35, (0, -2.3, -2.4)), (2.8, (0, .8, 1.3)), (4, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (1.5, (.8, 2.0, 1.2)), (3.0, (-.5, -.7, -.7)), (4, (0, 0, 0))],
            "chest": [(0, (0, 0, 0)), (1.55, (-3.2, .7, -1.0)), (3.3, (.6, -.2, .3)), (4, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.7, (0, -.4, .8)), (1.45, (1.5, 5, -18)), (2.35, (1.0, 4.5, -21)), (3.3, (-.8, -.6, 2)), (4, (0, 0, 0))]})
    if want("call"):                                             # the hand leaves the hip and shows the way, high and wide, as in the photograph
        loud = {"at": (.004, -.024, -.002), "hips": (0, -1, 2), "spine": (1, 2, 4), "chest": (0, 3, 5), "head": (-7, 1, -13)}
        fingers, palm = (-.60, -.60, .52), (.42, -.66, -.60)
        turn = dressed.turning(g["right"], fingers, palm)
        far = np.array([-.490, -.320, 1.570]) - m.head["hand.R"]
        m.play("call", 1.5, {
            "at": [(.08, (0, 0, 0)), (.44, loud["at"]), (.95, loud["at"]), (1.46, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.42, loud["hips"]), (.95, loud["hips"]), (1.44, (0, 0, 0))],
            "spine": [(0, (0, 0, 0)), (.18, (-1.5, -1, -2)), (.46, loud["spine"]), (.95, loud["spine"]), (1.45, (0, 0, 0))],
            "chest": [(.03, (0, 0, 0)), (.22, (-3.5, -1, -2)), (.50, loud["chest"]), (.74, (0, 3, 7)), (.95, loud["chest"]), (1.47, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.30, loud["head"]), (.95, loud["head"]), (1.40, (0, 0, 0))],
            "with hand.R": [(.06, (1, 0, 0)), (.40, (0, 0, 0)), (1.0, (0, 0, 0)), (1.40, (1, 0, 0))],
            "reach hand.R": [(.06, (0, 0, 0)), (.20, (-.13, -.10, .06)), (.44, tuple(far)), (.62, tuple(far + (-.012, 0, .022))), (.98, tuple(far)), (1.22, (-.17, -.10, .12)), (1.47, (0, 0, 0))],
            "elbow.R": [(.06, None), (.42, (-.35, .55, -.75)), (1.0, (-.35, .55, -.75)), (1.44, None)],
            "turn hand.R": [(.10, (0, 0, 0)), (.46, turn), (.98, turn), (1.42, (0, 0, 0))]})
    if want("chalk"):                                            # the cane tips over, its chalk draws one stroke down the slate
        body = {"at": (.012, -.062, -.012), "hips": (0, -1, -8), "spine": (5, 2, -11), "chest": (7, 3, -13), "head": (-7, -4, -10)}
        there = (.42, -.36, 1.34)                                # well out to her left, and the cane runs 0.6 m through the fist: with the fist kept in its place the wrist had to tip over
        tool = dressed.swing(m.head["tool"], m.poser.tail["tool"], m.head["hand.L"], (TOP, END), (there, (.42, -.36, 1.28)), bow=.25, lift=-.02, raised=.10, slide=(-.02, .60), about=45)
        m.play("chalk", 1.5, {
            "at": [(0, (0, 0, 0)), (.56, body["at"]), (.88, body["at"]), (1.46, (0, 0, 0))],
            "hips": [(0, (0, 0, 0)), (.52, body["hips"]), (.88, body["hips"]), (1.42, (0, 0, 0))],
            "spine": [(.02, (0, 0, 0)), (.58, body["spine"]), (.84, (7, 2, -11)), (1.44, (0, 0, 0))],
            "chest": [(.05, (0, 0, 0)), (.60, body["chest"]), (.86, (9, 3, -12)), (1.46, (0, 0, 0))],
            "head": [(0, (0, 0, 0)), (.40, body["head"]), (.88, (-3, -4, -9)), (1.38, (0, 0, 0))]}, tool=tool)
    return m


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    if "paint" in words:
        wear.paint(NAME, LOOKS, never=NEVER)
        sys.exit(0)
    robed.main(NAME, lambda: build(NAME + "_clay" if "clay" in words else None, "clay" in words and len(words) == 1), clips)
