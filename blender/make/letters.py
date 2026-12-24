"""letters: a name carved into the timber of make/name_timber.py, cut with a chisel and a knife. Every letter is drawn here, stroke by stroke; there is no font.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/letters.py -- "MAREN HOLT"          out/name_timber_1.glb
    ... --python <folder>/make/letters.py -- "JOÃO SÁ" 2                                                                   out/name_timber_2.glb
    ... --python <folder>/make/letters.py -- finish 1                                                                      work/scanned/name_timber_1.*: the finish, with this field's own lines
    uv run --no-project --with numpy --with pillow python <folder>/make/letters.py flat "MAREN HOLT"                       work/letters/flat.png: the outlines only

Drawn after names that carpenters cut into their own beams (looked at, nothing of them is in the model):
  "MICHEL SCHERER 1595", roof timber, Rohrdorf   https://commons.wikimedia.org/wiki/File:Balkeninschrift_am_Dachgest%C3%BChl_des_Kaplaneigeb%C3%A4udes_der_Komturei_Rohrdorf.jpg   (Argonautos, CC0):
      deep across the grain, light along it; stems heavy at the head, thin at the foot
  "MEISTER CHRISTOF OWERKHOFLER ...", barn, Jenesien   https://commons.wikimedia.org/wiki/File:Balken_Jenesien_20210413_4.jpg   (Bartleby08, CC BY-SA 4.0): strokes that run over each other, dark dirt in the cuts
  "M. IOCHIM APEL ANNO 1672"   https://commons.wikimedia.org/wiki/File:Balkeninschrift_20190309_145245.jpg   (ChBHillig, CC BY-SA 4.0): splayed legs of the M, words parted by dots, letters of uneven width
  "M PETTER DINNEHAVPT"   https://commons.wikimedia.org/wiki/File:Balkeninschrift_des_Zimmermeisters_20190309_145325.jpg   (ChBHillig, CC BY-SA 4.0): letters of uneven height, set by eye
Theirs are thinner still (a stroke is a twelfth to a fifteenth of the height, here a ninth): ours have to be read from 1.6 m by one lantern.
"""
import math
import pathlib
import random
import sys
import unicodedata

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]

HIGH = 0.115                      # metres: how high the capitals are
FIELD = (-0.930, 0.930, -0.097, 0.102)      # the floor of the sunk field: x from, to, y from, to; it is flat, at z 0.042
FLOOR = 0.042
BASE = -0.0625                    # y of the line the letters stand on: over them stays room for marks, below them for a cedilla
MARGIN = 0.055                    # what stays free at each end of the field
STEM = 0.056                      # half the width of a stem, as a share of the height: 12.9 mm across
STEEP = 57.0                      # degrees: how steep the two walls of a cut are
NARROW = 0.62                     # the limit: letters are never made narrower than this share of their own width
GAP, WORD = 0.30, 0.66            # the air between two letters and between two words, as shares of the height
LIFT = 0.004                      # metres: how far a cutter stands over the floor
PUSH = 0.017                      # metres: how long one push of the chisel is in a round cut
BAR, THIN = 0.74, 0.80            # cuts along the grain, and the light strokes of A, M, N, V, W, X, Y, as shares of a stem

# Every letter in shares of its height: how wide it is, and its cuts. A cut: the points it goes through (three and more: a round one, cut in short facets), how wide it
# is against a stem, and how it begins and ends: f free, the chisel set across it, so it flares; j joined, it ends in another cut; o it runs a little over the other one:
# nobody stops a chisel on a line. "o" as the first word: a ring round (x, y) with two half sizes.
F, J, O = "f", "j", "o"
LETTERS = {
    "A": (.80, [([(.015, -.010), (.372, .985)], THIN, "fj"), ([(.365, 1.030), (.790, -.010)], 1.04, "ff"), ([(.095, .335), (.715, .325)], BAR, "oo")]),
    "B": (.61, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .962), (.290, .972), (.420, .920), (.480, .790), (.430, .640), (.290, .555), (.080, .540)], .92, "oj"),
                ([(.190, .550), (.400, .530), (.535, .430), (.575, .275), (.520, .120), (.360, .038), (.000, .030)], .98, "jo")]),
    "C": (.74, [([(.705, .815), (.610, .935), (.450, .990), (.250, .940), (.095, .775), (.040, .505), (.090, .235), (.240, .060), (.450, .012), (.630, .075), (.735, .205)], 1.0, "ff")]),
    "D": (.77, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .968), (.290, .970), (.510, .900), (.665, .735), (.715, .500), (.670, .265), (.520, .100), (.290, .028), (.000, .032)], 1.0, "oo")]),
    "E": (.57, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .965), (.545, .972)], BAR, "of"), ([(.080, .520), (.445, .528)], BAR, "jf"), ([(.000, .028), (.575, .040)], BAR, "of")]),
    "F": (.54, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .965), (.550, .972)], BAR, "of"), ([(.080, .500), (.445, .508)], BAR, "jf")]),
    "G": (.80, [([(.705, .820), (.610, .940), (.450, .990), (.250, .940), (.095, .775), (.040, .505), (.090, .235), (.245, .055), (.460, .010), (.640, .060), (.725, .130)], 1.0, "fj"),
                ([(.725, .455), (.725, .020)], .96, "ff"), ([(.520, .435), (.800, .440)], BAR, "fo")]),
    "H": (.76, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.685, .000), (.685, 1.000)], 1.0, "ff"), ([(-.015, .508), (.780, .518)], BAR, "oo")]),
    "I": (.15, [([(.075, .000), (.075, 1.000)], 1.0, "ff")]),
    "J": (.42, [([(.350, 1.000), (.350, .650), (.350, .300), (.320, .130), (.215, .025), (.100, .025), (.015, .115)], 1.0, "ff")]),
    "K": (.70, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.630, 1.000), (.095, .435)], THIN, "fj"), ([(.225, .565), (.695, -.005)], 1.0, "jf")]),
    "L": (.55, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .028), (.555, .042)], BAR, "of")]),
    "M": (.98, [([(.035, -.010), (.178, .970)], THIN, "fj"), ([(.150, 1.015), (.500, .070)], 1.0, "fj"), ([(.490, .095), (.815, .985)], THIN, "jj"), ([(.800, 1.015), (.935, -.005)], 1.0, "ff")]),
    "N": (.79, [([(.068, .000), (.068, .985)], THIN + .04, "fj"), ([(.030, 1.020), (.722, .010)], 1.04, "fj"), ([(.722, 1.000), (.722, -.020)], THIN + .04, "fj")]),
    "O": (.90, [("o", .450, .500, .410, .492, 1.0)]),
    "P": (.57, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .965), (.305, .970), (.460, .905), (.522, .745), (.465, .580), (.305, .488), (.080, .478)], .96, "oj")]),
    "Q": (.92, [("o", .450, .500, .410, .492, 1.0), ([(.490, .290), (.890, -.140)], .92, "ff")]),
    "R": (.68, [([(.075, .000), (.075, 1.000)], 1.0, "ff"), ([(.000, .965), (.300, .970), (.450, .910), (.508, .760), (.455, .605), (.300, .520), (.080, .510)], .96, "oj"), ([(.255, .520), (.680, -.010)], 1.0, "jf")]),
    "S": (.57, [([(.520, .845), (.430, .950), (.290, .990), (.140, .940), (.070, .800), (.115, .660), (.280, .550), (.440, .450), (.530, .290), (.485, .110), (.330, .012), (.150, .035), (.025, .170)], 1.0, "ff")]),
    "T": (.74, [([(.370, .950), (.370, .000)], 1.0, "jf"), ([(.000, .962), (.745, .972)], BAR + .06, "ff")]),
    "U": (.74, [([(.075, 1.000), (.075, .650), (.078, .340), (.135, .140), (.270, .025), (.430, .018), (.580, .120), (.650, .330), (.655, .650), (.655, 1.000)], .98, "ff")]),
    "V": (.77, [([(.005, 1.000), (.395, -.030)], 1.0, "fj"), ([(.385, .030), (.765, 1.000)], THIN, "jf")]),
    "W": (1.10, [([(.005, 1.000), (.298, -.020)], 1.0, "fj"), ([(.290, .040), (.555, .960)], THIN, "jj"), ([(.535, 1.000), (.825, -.020)], 1.0, "fj"), ([(.818, .040), (1.095, 1.000)], THIN, "jf")]),
    "X": (.73, [([(.015, 1.000), (.715, .000)], 1.0, "ff"), ([(.690, 1.000), (.025, .000)], THIN, "ff")]),
    "Y": (.74, [([(.005, 1.000), (.378, .455)], 1.0, "fj"), ([(.730, 1.000), (.370, .455)], THIN, "fj"), ([(.370, .490), (.370, .000)], 1.0, "jf")]),
    "Z": (.68, [([(.025, .965), (.660, .972)], BAR + .06, "fo"), ([(.610, .955), (.055, .045)], 1.0, "jj"), ([(.000, .030), (.680, .042)], BAR + .06, "of")]),
    "-": (.34, [([(.000, .455), (.340, .465)], .9, "ff")]),
    "'": (.13, [([(.080, 1.010), (.040, .745)], (1.05, .30), "fo")]),
}
# The marks, round the middle of the letter's top (y from the line of the letters); two of them hang below, and the horn sits on the shoulder of O and U.
MARKS = {
    "\u0301": [([(.115, 1.335), (-.045, 1.140)], (1.02, .42), "fo")],                                                # acute
    "\u0300": [([(-.115, 1.335), (.045, 1.140)], (1.02, .42), "fo")],                                                # grave
    "\u0302": [([(-.170, 1.140), (-.004, 1.300)], .70, "fj"), ([(-.020, 1.315), (.170, 1.140)], .74, "jf")],         # circumflex
    "\u030c": [([(-.170, 1.325), (.012, 1.150)], .74, "fj"), ([(.000, 1.165), (.170, 1.325)], .70, "jf")],           # caron
    "\u0308": [("pit", -.150, 1.225, .070), ("pit", .150, 1.230, .070)],                                             # diaeresis
    "\u0303": [([(-.200, 1.150), (-.115, 1.265), (-.010, 1.240), (.090, 1.170), (.195, 1.280)], .72, "ff")],         # tilde
    "\u030a": [("o", .0, 1.255, .105, .105, .58)],                                                                   # ring
    "\u0309": [([(-.075, 1.290), (.015, 1.360), (.090, 1.290), (.030, 1.200), (.012, 1.125)], .66, "ff")],           # hook above
    "\u0323": [("pit", .0, -.165, .070)],                                                                            # dot below
    "\u0327": [([(.030, .000), (-.015, -.095), (.080, -.135), (.075, -.225), (-.080, -.235)], .62, "jf")],           # cedilla
    "\u0306": [([(-.150, 1.330), (-.085, 1.195), (.010, 1.160), (.100, 1.205), (.155, 1.325)], .70, "ff")],         # breve
    "\u031b": [([(-.090, .885), (.050, .915), (.120, 1.010), (.085, 1.130)], .74, "jf")],                            # horn
}
SHOULDER = {"O": .800, "U": .690}      # where the horn sits
TOP = 1.32                             # as high as a mark may go, in shares of the letters' height: the field's edge is at 1.43
NAMES = {"\u0301": "acute", "\u0300": "grave", "\u0302": "circumflex", "\u030c": "caron", "\u0308": "diaeresis", "\u0303": "tilde", "\u030a": "ring", "\u0309": "hook above", "\u0323": "dot below",
         "\u0327": "cedilla", "\u031b": "horn", "\u0306": "breve"}
MIDDLE = {"A": .400, "J": .365, "L": .300, "F": .290, "E": .310, "P": .290, "I": .075}      # where a mark stands over a letter, if not over its middle


# ------------------------------------------------------------------------------------------------ from a name to cuts
def spell(name):
    """[(letter, [marks])] of a name, words parted by (" ", []). What cannot be carved stops the script, by name."""
    out = []
    for sign in unicodedata.normalize("NFD", name.replace("\u2019", "'").replace("\u2010", "-").replace("ß", "ss").replace("đ", "Đ").upper()):
        if sign in "\u0110\u00d0":
            out.append(("D", ["stroke"]))
        elif sign == " ":
            out.append((" ", []))
        elif sign in MARKS and out and out[-1][0] != " ":
            out[-1][1].append(sign)
        elif sign in LETTERS:
            out.append((sign, []))
        else:
            sys.exit("letters.py: I cannot carve %r (%s) of %r. There are A to Z, hyphen, apostrophe and the marks %s, stroke through D." % (sign, unicodedata.name(sign, "?"), name, ", ".join(NAMES.values())))
    return out


def bent(points, push=None):
    """A round line through the given points as short straight pushes of the chisel, no two of one length."""
    p = np.array(points, dtype=float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fine = []
    for k in range(1, len(q) - 2):
        a, b, c, d = q[k - 1:k + 3]
        for t in np.linspace(0, 1, 24, endpoint=False):
            fine.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.array(fine + [p[-1]])
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    return fine, long


def pushes(points, chance):
    """The corners between the pushes: closer where the line bends, far apart where it runs straight."""
    fine, long = bent(points)
    way = np.diff(fine, axis=0)
    turn = np.unwrap(np.arctan2(way[:, 1], way[:, 0]))
    bend = np.r_[0, np.abs(np.gradient(turn)), 0]
    bend = (bend[:-1] + bend[1:]) / 2 if len(bend) == len(fine) + 1 else np.interp(long, (long[:-1] + long[1:]) / 2, np.abs(np.gradient(turn)))
    cost = np.r_[0, np.cumsum(np.diff(long) / (PUSH / HIGH) * .45 + (bend[1:] + bend[:-1]) / 2 / .40)]
    count = max(2, int(round(cost[-1])))
    goals = np.array([(k + (chance.uniform(-.22, .22) if 0 < k < count else 0)) / count for k in range(count + 1)]) * cost[-1]
    where = np.interp(goals, cost, long)
    return np.stack([np.interp(where, long, fine[:, 0]), np.interp(where, long, fine[:, 1])], axis=1)


def ring(x, y, a, b, chance):
    """A round letter in facets, one for each push of the chisel."""
    count = max(7, int(round(math.tau * math.sqrt((a * a + b * b) / 2) / (PUSH / HIGH))))
    ways = [math.tau * (k + .35 + chance.uniform(-.2, .2)) / count for k in range(count)]
    return np.array([(x + a * math.sin(w), y + b * math.cos(w)) for w in ways])


def cuts_of(letter, marks, chance):
    """The cuts of one letter with its marks, in shares of its height."""
    wide, drawn = LETTERS[letter]
    out = []

    def take(cut, dx=0.0, dy=0.0):
        if cut[0] == "o":
            out.append({"points": ring(cut[1] + dx, cut[2] + dy, *cut[3:5], chance), "wide": cut[5], "ends": "", "closed": True, "round": True})
        elif cut[0] == "pit":
            out.append({"points": np.array([(cut[1] + dx, cut[2] + dy)]), "wide": cut[3], "ends": "", "closed": False, "round": False})
        else:
            p = pushes(cut[0], chance) if len(cut[0]) > 2 else np.array(cut[0], dtype=float)
            out.append({"points": p + (dx, dy), "wide": cut[1], "ends": cut[2], "closed": False, "round": len(cut[0]) > 2})
    for cut in drawn:
        take(cut)
    above = [m for m in marks if m not in ("stroke", "\u031b", "\u0323", "\u0327")]
    for mark in marks:
        middle = MIDDLE.get(letter, wide / 2.0)
        if mark == "stroke":
            take(([(-.095, .500), (.290, .508)], BAR, "ff"))
        elif mark == "\u031b":
            take(MARKS[mark][0], SHOULDER.get(letter, wide - .10))
        elif mark in above[1:]:                                     # a second mark above, as in Vietnamese: a tilde over the first, the others beside it
            dx, dy = {"\u0303": (.0, .0), "\u0300": (-.270, .035)}.get(mark, (.270, .035))
            for cut in MARKS[mark]:
                take(cut, middle + dx, dy + (.155 if mark == "\u0303" else 0))
        else:
            for cut in MARKS[mark]:
                take(cut, middle, -.05 if len(above) > 1 and mark in above else 0.0)
    top = max(c["points"][:, 1].max() for c in out)
    if top > TOP:                                                 # two marks on each other: pressed together until they stay inside the field
        for c in out:
            y = c["points"][:, 1]
            c["points"][:, 1] = np.where(y > 1.09, 1.09 + (y - 1.09) * (TOP - 1.09) / (top - 1.09), y)
    return wide, out


def sides(cuts, half):
    """How far the letter reaches to the left and to the right at eleven heights, for spacing by eye."""
    rows = np.linspace(.02, .98, 11)
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    for cut in cuts:
        p = cut["points"]
        if len(p) < 2:
            continue
        p = np.vstack([p, p[:1]]) if cut["closed"] else p
        for a, b in zip(p, p[1:]):
            for share in np.linspace(0, 1, 16):
                x, y = a + (b - a) * share
                near = np.abs(rows - y) < .07
                left[near], right[near] = np.minimum(left[near], x - half), np.maximum(right[near], x + half)
    return left, right


def step(right, left, gap):
    """How far the next letter has to stand off, from what the eye sees between two of them: the mean air, deep hollows counted only in part, and never closer than half of it anywhere."""
    r, l = np.where(np.isfinite(right), right, -.24), np.where(np.isfinite(left), left, .24)
    hollow = np.minimum(np.maximum(right[np.isfinite(right)].max() - r, 0), .24) + np.minimum(np.maximum(l - left[np.isfinite(left)].min(), 0), .24)
    edge = right[np.isfinite(right)].max() - left[np.isfinite(left)].min()
    even = edge + gap - .72 * float(np.minimum(hollow, .30).mean())
    return max(even, float((r - l).max()) + .52 * gap)


def place(name):
    """All cuts of a name in metres on the floor of the field: [{points, wide (half, one number for each point), closed, ends, round, letter, seed}], and how narrow it had to be."""
    signs, chance = spell(name), random.Random(sum(ord(c) * (k + 3) for k, c in enumerate(name)))
    shaped = [None if sign == " " else cuts_of(sign, marks, chance) for sign, marks in signs]
    room = (FIELD[1] - FIELD[0] - 2 * MARGIN) / HIGH

    def lay(narrow):
        x, spots, before, word, gap = 0.0, [], None, False, GAP * (.40 + .60 * narrow)
        for one in shaped:
            if one is None:
                word = True
                spots.append(None)
                continue
            wide, cuts = one
            left, right = sides(cuts, STEM * .9)
            left, right = left * narrow, right * narrow
            if before is not None:
                x += step(before, left, gap) + (word * (WORD - GAP) * (.35 + .65 * narrow))
            spots.append(x)
            before, word, end = right, False, x + right[np.isfinite(right)].max()
        return spots, end
    narrow = 1.0
    while lay(narrow)[1] > room and narrow > NARROW:
        narrow = max(NARROW, narrow - .01)
    spots, whole = lay(narrow)
    if whole > room:
        sys.exit("letters.py: %r is too long: at the limit (NARROW, %.2f of the letters' own width) it still needs %.2f m and the field has %.2f m." % (name, NARROW, whole * HIGH, room * HIGH))
    start, out = (FIELD[0] + FIELD[1]) / 2.0 - whole * HIGH / 2.0, []
    slim = narrow ** .35                                          # narrower letters get a little lighter cuts, or they close up
    for (sign, _marks), one, x in zip(signs, shaped, spots):
        if one is None:
            continue
        lean, tall, broad, up, x = chance.gauss(0, .020), 1 + chance.gauss(0, .022), 1 + chance.gauss(0, .025), chance.gauss(0, .011), x + chance.uniform(-.022, .022)      # no two letters quite alike
        for cut in one[1]:
            loose = .0045 if cut["round"] else .0075
            p = cut["points"] * (narrow * broad, tall) + np.array([[chance.gauss(0, loose), chance.gauss(0, loose)] for _ in cut["points"]])
            p[:, 0] += lean * p[:, 1] + x
            p[:, 1] += up
            p = p * HIGH + (start, BASE)
            wide = cut["wide"]
            if len(p) == 1:
                half = np.array([wide * HIGH])
            elif isinstance(wide, tuple):
                half = np.linspace(wide[0], wide[1], len(p)) * STEM * HIGH * slim
            elif cut["round"]:                                    # heavy where they go up and down, lighter where they run along the grain
                q = np.vstack([p[-1:], p, p[:1]]) if cut["closed"] else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
                way = q[2:] - q[:-2]
                steep = np.abs(way[:, 1]) / np.linalg.norm(way, axis=1)
                half = STEM * HIGH * slim * wide * (.74 + .30 * steep ** 1.3)
            else:                                                 # straight: the chisel goes in deep at the head and comes out shallow at the foot
                half = np.full(len(p), STEM * HIGH * slim * wide)
                if abs(p[-1, 1] - p[0, 1]) > .55 * HIGH:
                    half *= np.interp(p[:, 1], (BASE, BASE + HIGH), (.80 + chance.uniform(-.04, .05), 1.12))
            half = half * np.array([1 + chance.gauss(0, .022) for _ in half])
            out.append({"points": p, "wide": half, "closed": cut["closed"], "ends": cut["ends"], "round": cut["round"], "letter": sign, "seed": chance.randrange(10 ** 6)})
    return out, narrow, whole * HIGH


FLARE = {"f": (1.34, .085), "j": (.96, .05), "o": (.34, .115)}      # how a cut ends: how wide at its very end, and over which share of the height it goes there


def rings(cut):
    """One cut as rings of (left lip, right lip, bottom), left and right as one goes along it, the lips LIFT above the floor of the field. The bites of the chisel are left in it."""
    chance, p, half = random.Random(cut["seed"]), cut["points"], cut["wide"]
    slope, out = math.tan(math.radians(STEEP)), []

    def across(spot, side, wide, deep):
        """`deep` under the floor (0: at the lip); the walls go on upwards, so that the cut surely comes out of the wood."""
        reach = wide + LIFT / slope
        return [(*(spot + side * reach), LIFT), (*(spot - side * reach), LIFT), (*spot, -deep if deep > 0 else LIFT * .55)]
    if len(p) == 1:                                               # a pit: two stabs across each other, four walls
        r, d, turn = half[0], half[0] * slope * .8, chance.uniform(-.15, .15)
        grow = 1 + LIFT / d
        return {"pit": [(*(p[0] + r * grow * np.array((math.cos(a + turn), math.sin(a + turn)))), LIFT) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)], "tip": (*p[0], -d)}
    if cut["closed"]:
        for k in range(len(p)):
            way = p[(k + 1) % len(p)] - p[k - 1]
            way = way / np.linalg.norm(way)
            out.append(across(p[k], np.array((-way[1], way[0])), half[k], half[k] * slope * (1 + chance.gauss(0, .03))))
        return {"rings": out, "closed": True}
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = lambda s: np.array((np.interp(s, long, p[:, 0]), np.interp(s, long, p[:, 1])))
    ends = []
    for end, kind in enumerate(cut["ends"]):
        much, over = FLARE[kind]
        flare = min(over * HIGH, .32 * long[-1])
        way = (p[1] - p[0]) if end == 0 else (p[-2] - p[-1])      # into the cut
        way, spot, wide = way / np.linalg.norm(way), p[0] if end == 0 else p[-1], half[0] if end == 0 else half[-1]
        side = np.array((-way[1], way[0])) * (1 if end == 0 else -1)
        slant = side + way * chance.gauss(0, .07 if kind == "f" else .02)
        deep = wide * slope
        thin = wide * much
        run = min(thin, wide) * slope / math.tan(math.radians(64.0))      # the end wall
        inner = at(flare) if end == 0 else at(long[-1] - flare)
        first = across(spot - way * run * LIFT / max(deep, 1e-6), slant, thin * (1 + chance.gauss(0, .05)), 0)
        second = across(spot + way * run, side, wide * (.62 + .38 * much) if kind != "o" else thin * 1.12, deep * (.97 if kind != "o" else much * 1.1))
        third = across(inner, side, wide, deep * (1 + chance.gauss(0, .03)))
        ends.append((flare, [first, second, third] if end == 0 else [third, second, first]))
    (start, head), (stop, foot) = ends
    stop = long[-1] - stop
    middle = []
    if not cut["round"]:                                          # straight: a bite every 3 to 4 cm
        way = (p[1] - p[0]) / long[-1]
        side, count = np.array((-way[1], way[0])), max(0, int((stop - start) / .034))
        for k in range(count):
            s = start + (stop - start) * (k + 1 + chance.uniform(-.22, .22)) / (count + 1)
            wide = float(np.interp(s, long, half)) * (1 + chance.gauss(0, .035))
            middle.append(across(at(s) + side * chance.gauss(0, .0004), side, wide, wide * slope * (1 + chance.gauss(0, .05))))
    else:                                                         # round: a facet from each corner to the next
        for k in range(1, len(p) - 1):
            if start + .004 < long[k] < stop - .004:
                a, b = p[k] - p[k - 1], p[k + 1] - p[k]
                a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
                way = (a + b) / np.linalg.norm(a + b)
                middle.append(across(p[k], np.array((-way[1], way[0])) / max(.75, float(way @ a)), half[k], half[k] * slope * (1 + chance.gauss(0, .04))))
    return {"rings": head + middle + foot, "closed": False}


def outline(cut):
    """The cut's lips on the floor of the field, as polygons [(x, y)], for a flat drawing."""
    made, slope = rings(cut), math.tan(math.radians(STEEP))
    if "pit" in made:
        d = -made["tip"][2]
        c = np.array(made["tip"][:2])
        return [[tuple(c + (np.array(q[:2]) - c) * d / (d + LIFT)) for q in made["pit"]]]
    left, right = [], []
    for a, b, low in made["rings"]:
        a, b, m = np.array(a[:2]), np.array(b[:2]), np.array(low[:2])
        reach = np.linalg.norm(a - m)
        share = max(0.0, reach - LIFT / slope) / reach
        left.append(m + (a - m) * share)
        right.append(m + (b - m) * share)
    if made["closed"]:
        return [[tuple(q) for q in left], [tuple(q) for q in right]]
    return [[tuple(q) for q in left] + [tuple(q) for q in reversed(right)]]


def draw_flat(names, file):
    """The outlines alone, dark on pale: are the letters good, do they stand well."""
    from PIL import Image, ImageDraw
    k, tall = 900, int(.24 * 900)
    page = Image.new("L", (int(1.9 * k), tall * len(names)), 200)
    pen = ImageDraw.Draw(page)
    for row, name in enumerate(names):
        cuts, narrow, whole = place(name)
        at = lambda q: ((q[0] + .95) * k, row * tall + (.12 - q[1]) * k)
        pen.rectangle((*at((FIELD[0], FIELD[3])), *at((FIELD[1], FIELD[2]))), fill=228)
        for cut in cuts:
            shapes = outline(cut)
            pen.polygon([at(q) for q in shapes[0]], fill=40)
            if len(shapes) > 1:
                pen.polygon([at(q) for q in shapes[1]], fill=228)
        print("%-34s narrow %.2f, %.2f m long" % (name, narrow, whole))
    file.parent.mkdir(parents=True, exist_ok=True)
    page.save(file)
    print(file)


# ------------------------------------------------------------------------------------------------ the photograph on it: planed old wood, dark in the cuts, pale where their edges broke
SHEET, TEXELS, ROW = 2.0, 2048, 0.3125                            # metres that the sheet covers, texels, metres from one timber's row to the next: six rows, one for each name
WOOD, SPREAD, TONE = "fine_grained_wood", 0.62, "#8b7961"         # Fine Grained Wood (Poly Haven, CC0); metres to a side; the mean colour of the planed field: between the beams and the deck


def noise(x, y, seed):
    """Smooth chance, 0 to 1, one hill to a unit."""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)

    def at(a, b):
        h = (a * 374761393 + b * 668265263 + seed * 2246822519) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


def sampled(picture, u, v):
    """A photograph that repeats, at u, v (1: once across); row 0 is its top."""
    tall, wide = picture.shape[:2]
    x, y = (u * wide - .5) % wide, (-v * tall - .5) % tall
    i, j = x.astype(int), y.astype(int)
    a, b = (x - i)[..., None], (y - j)[..., None]
    k, l = (i + 1) % wide, (j + 1) % tall
    return (picture[j % tall, i % wide] * (1 - a) + picture[j % tall, k] * a) * (1 - b) + (picture[l, i % wide] * (1 - a) + picture[l, k] * a) * b


def depth(cuts, x, y):
    """How deep each point (x, y) of the field lies in the cuts, by their true walls: 1 at the deepest line, 0 at the floor and beside them; and how many metres it is to the nearest lip (inside: under 0)."""
    low, away, cell = np.zeros(x.shape), np.full(x.shape, .04), x[0, 1] - x[0, 0]
    x0, y0, inside = x[0, 0], y[0, 0], np.zeros(x.shape, dtype=bool)

    def window(points, more):
        a, b = points.min(0) - more, points.max(0) + more
        return slice(max(0, int((a[1] - y0) / cell)), max(0, int((b[1] - y0) / cell) + 2)), slice(max(0, int((a[0] - x0) / cell)), max(0, int((b[0] - x0) / cell) + 2))
    for cut in cuts:
        made = rings(cut)
        if "pit" in made:
            lips = made["pit"]
            walls = [(a, b, made["tip"]) for a, b in zip(lips, lips[1:] + lips[:1])]
        else:
            r = made["rings"]
            walls = [t for a, b in (zip(r, r[1:] + r[:1]) if made["closed"] else zip(r, r[1:])) for t in ((a[0], a[2], b[0]), (a[2], b[2], b[0]), (a[1], b[1], a[2]), (b[1], b[2], a[2]))]
        for wall in walls:
            a, b, c = (np.array(q) for q in wall)
            size = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(size) < 1e-12:
                continue
            here = window(np.array([a[:2], b[:2], c[:2]]), 0)
            px, py = x[here], y[here]
            u = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / size
            v = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / size
            z = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6), a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]), 0)
            low[here] = np.minimum(low[here], z)
        for shape in outline(cut):
            q = np.array(shape)
            for a, b in zip(q, np.roll(q, -1, axis=0)):
                here = window(np.array([a, b]), .034)
                px, py, d = x[here], y[here], b - a
                t = np.clip(((px - a[0]) * d[0] + (py - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1)
                away[here] = np.minimum(away[here], np.hypot(px - a[0] - t * d[0], py - a[1] - t * d[1]))
    inside = low < -.0002
    return np.clip(-low / (STEM * HIGH * math.tan(math.radians(STEEP))), 0, 1.2), np.where(inside, -away, away)


def paint(cuts, number):
    """The row of this timber on the sheet that all six share: work/bases/name_field/textures/."""
    import json
    import arms_skin
    import kit
    import photo
    folder = ROOT / "work" / "bases" / "name_field"
    count = int(round(ROW / SHEET * TEXELS))
    x, y = np.meshgrid((np.arange(TEXELS) + .5) / TEXELS * SHEET - SHEET / 2, (np.arange(count) + .5) / count * ROW - ROW / 2)      # row 0 at the bottom
    seed = 100 * number
    look = {k: photo.read(ROOT / "work" / "photos" / WOOD / (k + ".jpg")) for k in ("colour", "normal", "rough")}
    wander = .010 * (noise(x * 1.7, y * 3.0, seed + 1) - .5)
    ways = [((y + wander) / SPREAD + .37 * number, x / SPREAD + .21 * number), (-(y + wander) / SPREAD + .11 * number, -x / SPREAD * .93 + .56)]      # its grain runs up the photograph, ours along x; two pieces of it, so that nothing comes twice
    share = np.clip((noise(x * 2.3, y * 4.0, seed + 2) - .42) / .16, 0, 1)[..., None]
    got = {k: sampled(v, *ways[0]) * (1 - share) + sampled(v, *ways[1]) * share for k, v in look.items()}
    light = kit.linear(got["colour"]) / kit.linear(look["colour"]).reshape(-1, 3).mean(0)
    grey = light.mean(-1, keepdims=True)
    base = np.array(kit.hex_linear(TONE)) * (grey * .55 + light * .45) ** 1.25
    broad, fine, along = noise(x * 5, y * 9, seed + 3), noise(x * 420, y * 420, seed + 4), noise(x * 60, y * 700, seed + 5)
    deep, away = depth(cuts, x, y)
    step = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
    tone = .90 + .20 * broad
    tone *= 1 - .34 * step(.018, .0, np.minimum(np.minimum(x - FIELD[0], FIELD[1] - x), np.minimum(y - FIELD[2], FIELD[3] - y)) + .008 * (along - .5))      # dirt along the edges of the field
    tone *= 1 - .13 * step(.030, .004, away)                      # hands were here: a darker breath round the letters
    lip = away + .0011 * (along - .5) + .0007 * (fine - .5)
    broken = step(.0040, .0012, lip) * step(-.0004, .0002, lip) * step(.30, .55, noise(x * 55, y * 55, seed + 8) + .25 * (fine - .5))      # the pale rim: where the sharp edge has broken off
    inside = np.maximum(step(.0002, -.0006, away), step(.03, .10, deep))      # where two cuts cross there is no lip any more
    dark = .66 - .46 * step(.05, .80, deep) + .07 * (along - .5) + .05 * (fine - .5)
    colour = base * tone[..., None]
    colour = colour * (1 + 1.5 * broken * (1 - inside))[..., None]
    cut_wood = np.array(kit.hex_linear("#5a4634")) * (.55 + .45 * grey)
    colour = colour * (1 - inside[..., None]) + cut_wood * (dark * 1.35)[..., None] * inside[..., None]
    normal = got["normal"].copy()
    normal[..., :2] = .5 + np.stack([(normal[..., 1] - .5), -(normal[..., 0] - .5)], axis=-1) * (1 - .55 * inside)[..., None]      # the photograph lies a quarter turned
    rough = np.clip(got["rough"] * .9 + .08 + .10 * inside[..., None], 0, 1)
    file = {}
    for key, values in (("colour", kit.display(np.clip(colour, 0, 1))), ("normal", normal), ("rough", rough)):
        there = folder / "textures" / (key + ".png")
        whole = photo.read(there)[::-1].copy() if there.exists() else np.tile(np.array({"colour": kit.display(np.array(kit.hex_linear(TONE))), "normal": (.5, .5, 1.0), "rough": (.8,) * 3}[key]), (TEXELS, TEXELS, 1))
        whole[(number - 1) * count:number * count] = values
        arms_skin.keep(there, whole)
        file[key] = "textures/%s.png" % key
    (folder / "photographs.json").write_text(json.dumps({"name_field": file}, indent=1), encoding="utf-8")
    print("letters: the wood of the field, row %d of %s" % (number, folder))


# ------------------------------------------------------------------------------------------------ into the wood, in Blender
def carve(collection, timber, cuts):
    """Cuts the name into the floor of the timber's field, one cut of the chisel after the other. The floor and the walls of the cuts get the material of the sheet."""
    import kit
    import shape
    from mathutils import Vector
    up = lambda q: Vector((q[0], q[1], q[2] + FLOOR))
    for cut in cuts:
        made = rings(cut)
        if "pit" in made:
            import bmesh
            tool = bmesh.new()
            lips, tip = [tool.verts.new(up(q)) for q in made["pit"]], tool.verts.new(up(made["tip"]))
            tool.faces.new(lips)
            for a, b in zip(lips, lips[1:] + lips[:1]):
                tool.faces.new((b, a, tip))
        else:
            tool = shape.solid([[up(q) for q in ring] for ring in made["rings"]], closed=made["closed"])
        kit.cut(timber, shape.put(collection, tool, "cut", "wood_beam"))


def lay(timber, number):
    """The field's floor and all that is cut into it, on to its row of the sheet."""
    import base
    mesh = timber.data
    mesh.materials.append(base.use("name_field", SHEET))
    mine, layer = len(mesh.materials) - 1, mesh.uv_layers[0]
    for face in mesh.polygons:
        spots = [mesh.vertices[k].co for k in face.vertices]
        if all(FIELD[0] - .001 < p.x < FIELD[1] + .001 and FIELD[2] - .001 < p.y < FIELD[3] + .001 and .012 < p.z < FLOOR + .0002 for p in spots) and face.normal.z > .05:
            face.material_index = mine
            for loop in face.loop_indices:
                p = mesh.vertices[mesh.loops[loop].vertex_index].co
                layer.data[loop].uv = (p.x + SHEET / 2, p.y + ROW * (number - .5))


def build(name, number):
    """The timber as make/name_timber.py builds it; in the moment before its wedges come in, the name is cut."""
    import kit
    import name_timber
    import shape
    asset, tidy, unwrap = "name_timber_%d" % number, shape.tidy, kit.unwrap
    cuts, narrow, whole = place(name)
    paint(cuts, number)
    print("letters: %d cuts, %.2f m long, letters at %.0f %% of their own width" % (len(cuts), whole, narrow * 100))
    timbers = []

    def tidy_and_carve(item, dist=0.0015):
        tidy(item, dist)
        carve(item.users_collection[0], item, cuts)
        tidy(item, 0.0004)
        timbers.append(item)

    def unwrap_and_lay(item, grain="z"):
        unwrap(item, grain)
        if item in timbers:
            lay(item, number)
    shape.tidy, kit.unwrap = tidy_and_carve, unwrap_and_lay
    try:
        return name_timber.build(asset)
    finally:
        shape.tidy, kit.unwrap = tidy, unwrap


def finish(number):
    """tools/dress.py with two numbers more: a planed field has few and faint lines of ink. At the usual 4.2 mm and in full it looks like ruled paper.
    (Once SIZES and INK of tools/photo.py have these two numbers, tools/dress.py alone does the same.)"""
    import dress
    import photo
    photo.SIZES["scan_name_field"], photo.INK["scan_name_field"] = 0.0095, 0.35
    dress.dress("name_timber_%d" % number)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "flat":
        draw_flat(sys.argv[2:] or ["MAREN HOLT", "ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "ÁÀÂÄÃÅǍÇỌỎƠƯĐ", "ANNE-MARIE O'NEIL", "Nguyễn Thị Hồng Phượng", "BARTHOLOMÄUS OBERKOFLER"], ROOT / "work" / "letters" / "flat.png")
    else:
        words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        quick = "quick" in words                                  # no pictures of the check
        words = [w for w in words if w != "quick"]
        if words[:1] == ["finish"]:
            finish(int(words[1]))
            sys.exit(0)
        if quick:
            import kit
            kit.pictures = lambda name, clips=None: None
        sys.exit(0 if build(words[0] if words else "MAREN HOLT", int(words[1]) if len(words) > 1 else 1) else 1)
