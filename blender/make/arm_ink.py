"""arm_ink: what the warden carries on the left forearm: a stroke for each plank, a stroke for each rope, and one name. Ink on skin, drawn here stroke by stroke; there is no font.

    uv run --no-project --with numpy --with pillow python <folder>/make/arm_ink.py patch        out/arm_ink.glb: the skin it lies on, cut out of out/arms.glb (again whenever that is built anew)
    ... make/arm_ink.py sheet                                                                   out/arm_ink/: ink_marks.png, ink_when.png, ink_marks.json, example_13_4.png, example_48_12.png
    ... make/arm_ink.py fit                                                                     how far the patch lies over the skin, in every picture of every clip of the arms
    ... make/arm_ink.py example <file.png> 21 6 "Anne Lindqvist"                                any other picture, put together as the game does it; one more number, 0 to 1: how far the writing has come

The hand is drawn after books that people kept by pen (looked at, nothing of them is in the pictures):
  account book of John Goddard, cabinetmaker, 1775   https://commons.wikimedia.org/wiki/File:Account_book_of_John_Goddard_(1775)_(14597579260).jpg   (no known restrictions): it has the word "Holt"; heavy
      strokes down, fine ones up, the pen that starts wet
  a bicycling log-book   https://commons.wikimedia.org/wiki/File:Bicycling_log-book_Wellcome_L0055254.jpg   (Wellcome Collection, CC BY 4.0): a clear upright hand, letters joined by fine strokes
"""
import json
import math
import pathlib
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
OUT = ROOT / "out" / "arm_ink"

# ------------------------------------------------------------------------------------------------ the layout: plain numbers, for the game to copy
PICTURE = (2048, 912)             # the picture that lies on the patch: 190 x 85 mm of skin, 10.78 texels to a millimetre
MM = 10.78
FIRST, PITCH, GROUP = 18.6, 3.6, 17.4          # mm from the picture's left edge to the first stroke, from stroke to stroke, from group to group
ROWS = {"planks": (9.4, 48), "ropes": (25.4, 12)}      # mm from the top edge to the top of the strokes, and how many there is room for
LEAD = 3.6                        # mm from the left edge: the bar and the ring that lead the rows
LINE, LEFT, LONG = 68.8, 14.0, 164.0             # mm: the line the name is written on, where it begins, how long it may get
TURN = 0.075                      # the whole name, turned about the point (LEFT, LINE): it climbs so many mm in a millimetre (4.3 degrees), away from the edge where the forearm turns out of sight toward the wrist
UPRIGHT, ACROSS = 10.6, 15.6       # mm: how long a stroke of the count is, and the one across four of them
LEAST = 0.55                      # the limit: the name is never written smaller than this share of its full size


def strokes(row, count):
    """[(mark, x, y)] in texels from the picture's upper left corner, in the order they are written. Where a stroke stands hangs on its number alone: a new one never moves an older one."""
    top, most = ROWS[row]
    out = [("bar" if row == "planks" else "ring", LEAD * MM, (top + UPRIGHT / 2) * MM)]
    for k in range(min(count, most)):
        group, place = divmod(k, 5)
        x = FIRST + group * GROUP
        if place < 4:
            out.append(("stroke_%d" % ((k * 3 + group) % 8 + 1), (x + place * PITCH) * MM, top * MM))
        else:
            out.append(("across_%d" % (group % 4 + 1), (x + 1.5 * PITCH) * MM, (top + UPRIGHT / 2) * MM))
    return out


def written(name, table):
    """[(mark, x, y, size, from, to)]: the letters of a name with their marks; `from` and `to`: which part of the writing time (0 to 1) each of them takes.
    On a level line: whoever draws them turns all of them together by TURN about (LEFT, LINE)."""
    marks, out, x, seen = table["marks"], [], 0.0, {}
    for sign in unicodedata.normalize("NFD", name.replace("\u2019", "'")):
        cross = sign in "\u0111\u0110"
        sign = {"\u0111": "d", "\u0110": "D"}.get(sign, sign)
        if sign == " ":
            x += table["word"]
        elif sign in table["over"] and out:                        # a mark of the letter before it: over it, or under it, or on its shoulder
            kind, base = table["over"][sign], out[last]
            at = marks[base[0]]["shoulder" if kind == "horn" else "foot" if kind in ("dot_below", "cedilla") else "head"]
            if stacked and kind not in ("horn", "dot_below", "cedilla"):
                at = (at[0] + (0 if kind == "tilde" else 34 if kind != "grave" else -34) * table["unit"], at[1] - (24 if kind == "tilde" else 6) * table["unit"])
            if base[0].startswith(("small_i", "small_j")) and out[-1][0] == "dot" and kind not in ("horn", "dot_below", "cedilla"):
                out.pop()
            stacked = stacked or kind not in ("horn", "dot_below", "cedilla")
            out.append([kind, base[1] + at[0], at[1]])
        elif sign in table["letters"]:
            kinds = table["letters"][sign]                         # two drawings of each small letter: no two alike side by side
            seen[sign] = seen.get(sign, -1) + 1
            mark = kinds[seen[sign] % len(kinds)]
            last, stacked = len(out), False
            out.append([mark, x, 0.0])
            if sign in "ij":
                out.append(["dot", x + marks[mark]["head"][0], marks[mark]["head"][1]])
            if cross:
                out.append(["cross", x + marks[mark]["cross"][0], marks[mark]["cross"][1]])
            x += marks[mark]["step"]
        else:
            raise ValueError("the hand has no %r (%s)" % (sign, unicodedata.name(sign, "?")))
    size = min(1.0, LONG * MM / x)
    if size < LEAST:
        raise ValueError("%r is too long for the forearm: %.0f %% of the full size, the limit is %.0f %%" % (name, size * 100, LEAST * 100))
    whole, done, lines = sum(marks[m[0]]["long"] for m in out) or 1.0, 0.0, []
    for mark, a, b in out:
        lines.append((mark, LEFT * MM + a * size, LINE * MM + b * size, size, done / whole, (done + marks[mark]["long"]) / whole))
        done += marks[mark]["long"]
    return lines


# ------------------------------------------------------------------------------------------------ the hand, stroke by stroke
# The line is y 0, a small letter is 100 high. A pen stroke: points it goes through; "!" behind a point: it turns there on the spot; "/": the pen is lifted.
SMALL = {
    "a": (106, "76,82 54,101 26,91 5,52 13,13 36,-1 60,20 76,62 80,99! 76,46 80,11 92,0 109,20"),
    "b": (98, "0,24 22,104 38,180 30,208 17,184 13,100 16,24 34,-1 62,10 78,46 72,84 58,97! 74,82 100,88"),
    "c": (88, "72,78 54,101 25,91 5,50 14,13 40,-2 66,10 86,34"),
    "d": (108, "76,82 54,101 26,91 5,52 13,13 36,-1 60,20 76,62 84,208! 77,60 80,11 92,0 109,20"),
    "e": (92, "2,34 44,48 73,76 60,100 36,98 13,72 5,38 18,8 44,-2 70,11 92,38"),
    "f": (76, "0,22 26,100 48,176 44,208 28,192 26,110 24,20 22,-60 30,-92 42,-70 32,-14 27,8! 52,20 78,38"),
    "g": (104, "76,82 54,101 26,91 5,52 13,14 36,1 60,22 76,62 80,99! 78,25 74,-54 52,-94 28,-82 40,-46 74,-12 104,26"),
    "h": (106, "0,24 22,104 38,180 30,208 17,184 13,90 11,0! 16,50 38,90 58,99 73,80 72,28 82,1 106,20"),
    "i": (52, "-6,58 11,99! 9,42 14,8 27,0 48,22"),
    "j": (56, "8,58 28,99! 30,20 24,-60 8,-94 -12,-82 2,-46 30,-14 56,24"),
    "k": (100, "0,24 22,104 38,180 30,208 17,184 13,90 11,0! 16,46 44,88 64,97 68,76 48,56 20,50! 46,40 62,10 76,0 98,20"),
    "l": (52, "0,24 22,104 38,180 30,208 17,184 12,100 13,24 26,0 52,20"),
    "m": (148, "-6,64 9,98! 13,50 12,0! 17,52 35,89 52,99 64,80 63,0! 68,52 86,89 103,99 116,80 114,28 124,1 148,20"),
    "n": (108, "-6,64 9,98! 13,50 12,0! 17,52 39,90 60,99 75,80 73,28 84,1 108,20"),
    "o": (98, "56,99 24,90 5,50 16,11 44,-1 71,14 82,52 70,88 48,100 46,82 66,74 100,84"),
    "p": (100, "-6,60 10,99! 13,0 12,-94! 15,40 34,86 58,99 78,76 78,32 56,2 32,8! 60,0 100,22"),
    "q": (106, "76,82 54,101 26,91 5,52 13,14 36,1 60,22 76,62 80,99! 78,0 77,-90! 84,-50 106,20"),
    "r": (80, "-6,60 11,99! 13,50 12,0! 16,46 32,84 50,99 74,90"),
    "s": (84, "0,24 30,70 42,104! 42,76 60,44 56,10 34,-2 12,6 6,22! 36,4 84,28"),
    "t": (76, "0,30 20,96 32,166! 29,60 34,12 50,0 76,20 / -2,106 32,108 72,116"),
    "u": (110, "-6,58 10,99! 9,40 20,6 42,-1 62,20 76,60 80,99! 77,42 81,10 93,0 110,20"),
    "v": (92, "-6,64 8,98! 22,40 38,0 56,36 70,97! 78,84 96,90"),
    "w": (134, "-6,64 8,98! 10,40 24,4 44,4 60,42 66,96! 66,40 80,4 100,8 114,52 112,97! 120,84 138,90"),
    "x": (92, "0,76 20,98 36,70 50,20 66,0 92,20 / 78,98 44,52 4,0"),
    "y": (104, "-6,58 10,99! 11,48 26,8 48,8 70,50 80,99! 78,20 72,-56 50,-94 28,-82 40,-46 74,-12 104,26"),
    "z": (90, "4,78 28,98 58,92 70,74 50,40 8,2! 40,12 90,22"),
}
LARGE = {
    "A": (134, "0,14 14,-2 32,30 60,120 78,194! 90,100 106,10 120,0 136,18 / 26,62 66,70 116,66"),
    "B": (124, "2,150 18,184 30,190 25,90 16,2 2,10 / 28,176 60,194 92,180 90,136 62,106 34,102! 74,106 106,82 102,30 70,0 34,-2 14,14"),
    "C": (122, "104,146 108,176 88,194 52,178 20,126 8,70 24,14 62,-2 98,16 120,48"),
    "D": (136, "2,150 20,184 32,190 27,90 20,4! 60,-2 106,24 124,92 104,160 62,192 26,188 6,168"),
    "E": (112, "98,154 94,184 66,194 38,176 38,132 58,106 78,104! 38,98 8,58 20,12 58,-2 92,12 112,42"),
    "F": (108, "38,184 32,90 24,14 8,-2 -4,14 / -2,158 20,184 60,186 112,198 / 30,96 58,100 88,104"),
    "G": (134, "104,150 106,178 86,194 52,178 20,126 8,70 24,14 58,-2 92,20 108,60 112,92! 108,20 98,-40 / 74,84 104,90 134,96"),
    "H": (142, "2,152 18,186 30,192 27,90 18,2 4,8 / 118,196 108,150 103,60 108,8 120,0 138,18 / 22,92 60,104 104,98 134,106"),
    "I": (72, "4,152 22,182 44,190! 40,90 32,12 14,-2 0,12"),
    "J": (84, "4,150 24,182 54,190! 52,60 42,-50 18,-92 0,-74 20,-34 84,14"),
    "K": (130, "2,152 18,186 30,192 27,90 18,2 4,8 / 118,192 86,140 30,92! 64,96 86,40 106,2 130,18"),
    "L": (112, "2,150 18,184 34,191 31,110 26,40 15,6! 46,8 80,-2 112,22"),
    "M": (170, "2,12 14,-2 22,30 34,120 48,186 60,190 68,150 69,60 66,2! 80,90 104,172 120,191 130,160 131,60 139,8 152,0 170,18"),
    "N": (138, "2,12 14,-2 22,30 34,120 44,186! 72,96 98,2! 108,90 122,180 140,194"),
    "O": (136, "72,194 30,168 7,98 24,20 66,-2 108,22 126,92 108,164 74,192 58,164 88,150 128,164"),
    "P": (116, "2,150 18,184 30,190 25,90 16,2 2,10 / 28,174 62,194 100,176 102,128 72,96 34,92"),
    "Q": (142, "72,194 30,168 7,98 24,20 66,-2 108,22 126,92 108,164 72,193 / 62,44 90,30 110,2 142,-10"),
    "R": (130, "2,150 18,184 30,190 25,90 16,2 2,10 / 28,174 62,194 98,178 98,132 68,100 34,96! 72,92 92,40 108,2 130,18"),
    "S": (112, "2,12 26,20 56,90 82,170 72,194 52,176 56,132 88,88 92,34 60,-2 24,6 8,34"),
    "T": (120, "54,186 50,90 42,14 24,-2 10,14 / -4,154 16,182 60,184 122,198"),
    "U": (138, "2,152 16,186 26,190! 16,90 24,20 56,-2 88,22 104,90 112,190! 106,60 112,6 124,0 140,18"),
    "V": (118, "2,152 14,186 24,190! 36,90 56,0! 84,90 100,170 122,194"),
    "W": (174, "2,152 14,186 24,190! 28,90 44,0! 72,90 92,166! 94,80 108,0! 136,90 152,170 176,194"),
    "X": (128, "2,158 22,188 38,170 62,94 88,10 104,-1 128,16 / 118,192 62,96 8,-2"),
    "Y": (124, "2,152 14,186 24,190! 26,130 44,100 74,108 100,150 112,192! 100,90 86,-20 62,-90 34,-84"),
    "Z": (122, "6,158 26,188 66,180 104,190! 60,100 8,6! 40,14 74,-2 122,20"),
    "-": (56, "4,56 28,59 54,64"),
    "'": (22, "16,206 14,190 7,164"),
}
OVER = {"\u0301": "acute", "\u0300": "grave", "\u0302": "circumflex", "\u030c": "caron", "\u0308": "diaeresis", "\u0303": "tilde", "\u030a": "ring_above", "\u0309": "hook_above", "\u0323": "dot_below",
        "\u0327": "cedilla", "\u031b": "horn", "\u0306": "breve"}
MARK = {  # round the point over the letter's middle that "head" names (or its "foot", or its "shoulder")
    "acute": "22,40 8,20 -6,4", "grave": "-22,40 -8,20 6,4", "circumflex": "-28,4 0,36! 28,4", "caron": "-28,38 0,6! 28,38", "diaeresis": "-20,20 -19,17 / 20,20 21,17",
    "tilde": "-35,8 -16,27 10,13 35,30", "ring_above": "0,40 -16,24 0,7 16,24 -2,41", "hook_above": "-13,30 1,44 14,30 3,17 2,3", "dot": "0,22 1,18", "dot_below": "0,-30 1,-34",
    "cedilla": "2,0 -5,-20 16,-32 9,-55 -18,-52", "horn": "0,0 22,5 31,24 26,40", "breve": "-26,38 -16,14 2,7 19,15 27,38", "cross": "-28,0 0,2 28,5",
}
THIN, THICK = 11.4, 20.6          # how wide the pen writes, across the line and down it, in the letters' own measure
XHIGH = 13.4                      # mm: how high a small letter is on the skin


UNIT = XHIGH * MM / 100           # texels: one of the letters' own measures
INK, PALE = (22, 14, 10), (74, 46, 28)           # the ink where it stands thick, and where it is only a stain


def curve(points, step=1.0):
    """A pen's way through points (x, y), as [(x, y)] about `step` apart: a round line that touches every point (Catmull and Rom, not looping between close ones)."""
    import numpy as np
    p = np.array(points, dtype=float)
    if len(p) == 2:
        count = max(2, int(np.linalg.norm(p[1] - p[0]) / step) + 1)
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, count)[:, None]
    q, out = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]), []
    for k in range(1, len(q) - 2):
        a, b, c, d = q[k - 1:k + 3]
        ab, bc, cd = (max(np.linalg.norm(v - u), 1e-6) ** .5 for u, v in ((a, b), (b, c), (c, d)))
        one = ((b - a) / ab - (c - a) / (ab + bc) + (c - b) / bc) * bc
        two = ((c - b) / bc - (d - b) / (bc + cd) + (d - c) / cd) * bc
        t = np.linspace(0, 1, max(3, int(np.linalg.norm(c - b) / step) + 1), endpoint=False)[:, None]
        out.append(b + one * t + (3 * (c - b) - 2 * one - two) * t ** 2 + (2 * (b - c) + one + two) * t ** 3)
    return np.vstack([*out, p[-1:]])


def ways(text, chance, loose, size):
    """The pen strokes of a letter in texels, y upward: [[pieces between two turns on the spot]]."""
    out = []
    for part in text.split("/"):
        pieces, now = [], []
        for word in part.split():
            x, y = (float(n) for n in word.rstrip("!").split(","))
            now.append(((x + chance.gauss(0, loose)) * size, (y + chance.gauss(0, loose)) * size))
            if word.endswith("!"):
                pieces.append(now)
                now = [now[-1]]
        if len(now) > 1:
            pieces.append(now)
        out.append(pieces)
    return out


def lined(pieces, thin, thick, chance):
    """One pen stroke as points a texel apart: x, y, half its width there, how far along it is (0 to 1). Wide down the line, narrow up and across; it begins wet and ends dry."""
    import numpy as np
    spots, wides = [], []
    for piece in pieces:
        p = curve(piece)
        way = np.gradient(p, axis=0)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        spots.append(p)
        wides.append(thin + (thick - thin) * np.clip(-way[:, 1] * 1.15, 0, 1) ** 1.2)
    p, wide = np.vstack(spots), np.concatenate(wides)
    soft = int(9 * UNIT)
    wide = np.convolve(np.pad(wide, soft, mode="edge"), np.ones(2 * soft + 1) / (2 * soft + 1), mode="valid") if len(wide) > 4 else wide
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    end, tremble = long[-1] - long, np.interp(long, np.arange(0, long[-1] + 60, 22), [chance.gauss(0, .045) for _ in np.arange(0, long[-1] + 60, 22)])
    wide = wide * (1 + tremble) * (1 + .13 * np.exp(-(long / (6 * UNIT)) ** 2)) * (.66 + .34 * np.clip(end / (13 * UNIT), 0, 1) ** .7)
    return p, wide / 2, long


def noise(x, y, seed):
    """Smooth chance, 0 to 1, one hill to a unit."""
    import numpy as np
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)

    def at(a, b):
        h = (a * 374761393 + b * 668265263 + seed * 2246822519) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


def furrows(x, y, seed):
    """The fine lines of skin at (x, y) in mm: 1 in a furrow, 0 on the small islands between; and one number for each island. They lie long across the arm."""
    import numpy as np
    x, y = x / .62, y / .95
    i, j = np.floor(x), np.floor(y)
    first, second, which = np.full(x.shape, 9.0), np.full(x.shape, 9.0), np.zeros(x.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            ci, cj = (i + a).astype(np.int64), (j + b).astype(np.int64)
            h = (ci * 73856093 ^ cj * 19349663 ^ seed * 83492791) & 0xFFFFFFFF
            h = ((h ^ (h >> 15)) * 2246822519) & 0xFFFFFFFF
            h2 = ((h ^ (h >> 13)) * 3266489917) & 0xFFFFFFFF
            d = np.hypot(ci + .5 + ((h & 0xFFFF) / 65535 - .5) * .85 - x, cj + .5 + ((h2 & 0xFFFF) / 65535 - .5) * .85 - y)
            near = d < first
            second = np.where(near, first, np.minimum(second, d))
            which = np.where(near, (h2 >> 16 & 0xFFFF) / 65535, which)
            first = np.where(near, d, first)
    return np.clip(1 - (second - first) / .34, 0, 1), which


def inked(lines, seed, dry=1.0):
    """Ink on skin: (colour and cover (h, w, 4), when the pen comes there (h, w), where the local origin lies in it (x, y), how long the pen's way is). `lines`: what lined() gives, y upward."""
    import numpy as np
    pad = 29
    low, high = np.min([l[0].min(0) for l in lines], axis=0) - pad, np.max([l[0].max(0) for l in lines], axis=0) + pad
    x0, y1 = math.floor(low[0]), math.ceil(high[1])
    wide, tall = math.ceil(high[0]) - x0, y1 - math.floor(low[1])
    gx, gy = np.meshgrid(np.arange(wide) + .5 + x0, y1 - np.arange(tall) - .5)
    flat = np.stack([gx.ravel(), gy.ravel()], axis=1)
    whole, before = sum(l[2][-1] for l in lines), 0.0
    stain, when, late, deep = np.zeros(gx.shape), np.ones(gx.shape), np.ones(gx.shape), np.zeros(gx.shape)
    mx, my = gx / MM + seed * 7.3, gy / MM + seed * 3.1
    furrow, island = furrows(mx, my, seed)
    broad, fine = noise(mx * .8, my * .8, seed + 5) - .5, noise(mx * 6.0, my * 6.0, seed + 9) - .5
    runs = np.clip((noise(mx * 1.1, my * 1.1, seed + 13) - .50) / .22, 0, 1)            # where the ink runs out along a furrow: here and there, not all round
    for p, half, long in lines:
        inside, first, best, way = np.full(gx.size, -99.0), np.full(gx.size, np.inf), np.zeros(gx.size, int), np.gradient(p, axis=0)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        for k in range(0, len(p), 64):                             # against 64 points of the pen's way at a time
            some, r = p[k:k + 64], half[k:k + 64]
            reach = r.max() + 16
            near = np.flatnonzero((flat[:, 0] > some[:, 0].min() - reach) & (flat[:, 0] < some[:, 0].max() + reach) & (flat[:, 1] > some[:, 1].min() - reach) & (flat[:, 1] < some[:, 1].max() + reach))
            if not len(near):
                continue
            d = r[None] - np.hypot(flat[near, 0, None] - some[None, :, 0], flat[near, 1, None] - some[None, :, 1])
            pick = d.argmax(1)
            value, touched = d[np.arange(len(near)), pick], d > -1.0
            at = np.where(touched.any(1), long[k + touched.argmax(1)], np.where(value > inside[near], long[k + pick], np.inf)) / long[-1]
            better = value > inside[near]
            inside[near], best[near] = np.where(better, value, inside[near]), np.where(better, k + pick, best[near])
            first[near] = np.minimum(first[near], at)
        d, s = (inside / MM).reshape(gx.shape), (long[best] / long[-1]).reshape(gx.shape)          # mm inside the stroke; how far along it
        off = ((flat - p[best]) * np.stack([-way[best, 1], way[best, 0]], axis=1)).sum(1).reshape(gx.shape) / MM
        wet = 1 - dry * np.clip((s - .35) / .65, 0, 1) ** 1.6
        spur = .46 * furrow ** 2 * runs * (.3 + .7 * wet) * (island > .3)
        body = np.clip((d + .10 * broad + .07 * fine + spur + .03) / .12, 0, 1)
        streak = noise(off * 3.4 + 40 + seed * .37, long[best].reshape(gx.shape) / MM * .30, seed + 21)       # the dry pen parts into fine lines along its way
        bare = np.clip((.50 - wet) / .50, 0, 1) * np.clip((streak + .34 * island - .68) / .20, 0, 1)
        thick = body * (1 - .80 * bare) * (.74 + .20 * wet) * (.97 + .07 * furrow + .12 * broad + .08 * fine)
        rim = np.exp(-((d - .16) / .13) ** 2) * wet                 # wet ink dries darkest along its edge
        thick = np.clip(thick * (1 + .10 * rim), 0, 1)
        deep = np.maximum(deep, thick)
        stain = np.maximum(stain, .17 * np.exp(-np.maximum(-d, 0) / .30) * (d > -1.3) * (.7 + .5 * furrow) * (.5 + .5 * wet))
        t = (before + np.where(np.isfinite(first), first, 1.0).reshape(gx.shape) * long[-1]) / whole
        when, late = np.where((d > -.12) & (t < when), t, when), np.where((d > -1.3) & (t < late), t, late)
        before += long[-1]
    when = np.where(when < 1, when, late)                          # the breath of a stain comes with the line it belongs to, ink with its own
    alpha = np.clip(np.maximum(deep, stain), 0, .96)
    dark = np.clip((deep - .30) / .55, 0, 1)[..., None]
    colour = np.array(PALE) * (1 - dark) + np.array(INK) * dark
    return np.dstack([colour, alpha * 255]).astype(np.uint8), (when * 255).astype(np.uint8), (-x0, y1), whole


def drawn():
    """{mark: (its picture, its when, its origin, how long, more for the table)}: every mark of the sheet."""
    import random
    chance, out = random.Random(1880), {}

    def add(name, lines, dry=1.0, **more):
        out[name] = (*inked(lines, len(out) + 1, dry), more)

    def letter(name, text, about, loose):
        add(name, [lined(w, THIN * UNIT, THICK * UNIT, chance) for w in ways(text, chance, loose, UNIT)], dry=.75, **about)
    for k in range(8):                                                 # a stroke of the count: the hand pulls it down to the wrist's side, never twice the same
        lean, bow, tall = chance.gauss(.0, .42), chance.gauss(0, .30), UPRIGHT * (1 + chance.gauss(0, .035))
        way = [(x * MM, y * MM) for x, y in ((-lean * .5, chance.gauss(0, .3)), (bow, -tall * .45), (lean * .6, -tall))]
        add("stroke_%d" % (k + 1), [lined([way], 1.95 * MM, 2.2 * MM, chance)], group="count")
    for k in range(4):
        rise, bow = chance.uniform(3.0, 5.0), chance.gauss(0, .35)
        way = [(x * MM, y * MM) for x, y in ((-ACROSS / 2 + chance.gauss(0, .3), -rise / 2), (chance.gauss(0, 1), bow), (ACROSS / 2 + chance.gauss(0, .3), rise / 2))]
        add("across_%d" % (k + 1), [lined([way], 2.05 * MM, 2.1 * MM, chance)], group="count")
    bar = [[(x * MM, y * MM) for x, y in row] for row in (((1.0, 1.05), (4.4, 1.18), (8.3, 1.05)), ((8.1, .0), (4.4, .10), (.9, .0)), ((1.0, -1.10), (4.6, -1.0), (8.4, -1.12)))]
    add("bar", [lined([row], 2.0 * MM, 2.0 * MM, chance) for row in bar], dry=.55, group="lead")
    ring = [((4.6 + 3.45 * math.cos(a) * (1 + .010 * k)) * MM, 3.45 * math.sin(a) * MM) for k, a in ((k, math.radians(118 - 30.5 * k)) for k in range(14))]
    add("ring", [lined([ring], 2.0 * MM, 2.35 * MM, chance)], dry=.6, group="lead")
    for sign, (wide, text) in {**SMALL, **LARGE}.items():
        small = sign in SMALL
        top = 208 if sign in "bdfhkl" else 164 if sign == "t" else 98 if small else 192
        middle = {"i": 11, "j": 30, "L": 30, "J": 62}.get(sign, wide / 2 - 4 if small else wide / 2)
        shoulder = {"o": (70, 88), "u": (80, 92), "O": (108, 160), "U": (111, 184)}.get(sign, (wide - 20, top - 12))
        about = {"step": round(wide * UNIT, 2), "head": [round(middle * UNIT, 2), -round((top + 16) * UNIT, 2)], "foot": [round(middle * UNIT, 2), 0.0],
                 "shoulder": [round(shoulder[0] * UNIT, 2), -round(shoulder[1] * UNIT, 2)], "cross": [round((80 if sign == "d" else 20) * UNIT, 2), -round((168 if sign == "d" else 96) * UNIT, 2)]}
        base = {"-": "hyphen", "'": "apostrophe"}.get(sign, ("small_" if small else "large_") + sign.lower())
        for k in range(2 if small else 1):
            letter(base + ("_%d" % (k + 1) if small else ""), text, {**about, "group": "letters"}, 1.1 if k == 0 else 2.0)
    for name, text in MARK.items():
        letter(name, text, {"group": "over"}, .8)
    return out


def sheet():
    """Lays all marks on one sheet, writes it, the sheet of times, the table and the two examples."""
    import numpy as np
    from PIL import Image
    marks, wide = drawn(), 2048
    order, x, y, tall, at = sorted(marks, key=lambda n: -marks[n][0].shape[0]), 0, 0, 0, {}
    for name in order:
        h, w = marks[name][0].shape[:2]
        if x + w + 4 > wide:
            x, y, tall = 0, y + tall, 0
        at[name], x, tall = (x + 2, y + 2), x + w + 4, max(tall, h + 4)
    high = -(-(y + tall) // 256) * 256
    ink, when = np.zeros((high, wide, 4), np.uint8), np.full((high, wide), 255, np.uint8)
    ink[..., :3] = PALE
    table = {"picture": list(PICTURE), "sheet": [wide, high], "unit": round(UNIT, 4), "word": round(62 * UNIT, 2), "over": OVER, "letters": {}, "marks": {}}
    for name in marks:
        picture, times, origin, long, more = marks[name]
        x, y = at[name]
        h, w = times.shape
        ink[y:y + h, x:x + w], when[y:y + h, x:x + w] = picture, times
        more = {k: v for k, v in more.items() if k != "group"}
        table["marks"][name] = {"at": [x, y, w, h], "origin": [origin[0], origin[1]], "long": round(long, 1), **more}
    for sign in SMALL:
        table["letters"][sign] = ["small_%s_%d" % (sign, k) for k in (1, 2)]
    for sign in LARGE:
        table["letters"][sign] = [{"-": "hyphen", "'": "apostrophe"}.get(sign, "large_" + sign.lower())]
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(ink).save(OUT / "ink_marks.png", optimize=True)
    Image.fromarray(when).save(OUT / "ink_when.png", optimize=True)
    (OUT / "ink_marks.json").write_text(json.dumps(table, ensure_ascii=False, separators=(", ", ": ")).replace('}, "', '},\n"'), encoding="utf-8")
    print("arm_ink: %d marks on %d x %d texels, %s" % (len(marks), wide, high, OUT / "ink_marks.png"))


def example(file, planks, ropes, name, part=1.0):
    """The picture on the patch, put together as the game does it: every mark laid at its place. `part`: how much of the name is written already."""
    import numpy as np
    from PIL import Image
    table = json.loads((OUT / "ink_marks.json").read_text(encoding="utf-8"))
    ink, when = Image.open(OUT / "ink_marks.png"), Image.open(OUT / "ink_when.png")
    page = np.zeros((PICTURE[1], PICTURE[0], 4), np.float32)
    page[..., :3] = PALE

    def lay(page, mark, x, y, size=1.0, shown=1.0):
        a, b, w, h = table["marks"][mark]["at"]
        ox, oy = table["marks"][mark]["origin"]
        left, top = x - ox * size, y - oy * size
        x0, y0 = math.floor(left), math.floor(top)
        w1, h1 = math.ceil(left + w * size) - x0 + 1, math.ceil(top + h * size) - y0 + 1
        move = (1 / size, 0, a + (x0 - left) / size, 0, 1 / size, b + (y0 - top) / size)
        got = np.asarray(ink.transform((w1, h1), Image.AFFINE, move, Image.BICUBIC), dtype=np.float32).copy()
        time = np.asarray(when.transform((w1, h1), Image.AFFINE, move, Image.BILINEAR), dtype=np.float32) / 255
        edge = np.zeros((h1, w1), bool)
        gx, gy = np.arange(w1) + x0 - left, np.arange(h1) + y0 - top
        edge[np.ix_((gy > 0) & (gy < h * size), (gx > 0) & (gx < w * size))] = True
        got[..., 3] *= edge * np.clip((shown * 1.08 - time) / .06, 0, 1)
        i0, j0, i1, j1 = max(0, y0), max(0, x0), min(PICTURE[1], y0 + h1), min(PICTURE[0], x0 + w1)
        if i1 <= i0 or j1 <= j0:
            return
        got, under = got[i0 - y0:i1 - y0, j0 - x0:j1 - x0], page[i0:i1, j0:j1]
        a1, a0 = got[..., 3:] / 255, under[..., 3:] / 255
        both = a1 + a0 * (1 - a1)
        under[..., :3] = np.where(both > 0, (got[..., :3] * a1 + under[..., :3] * a0 * (1 - a1)) / np.maximum(both, 1e-6), under[..., :3])
        under[..., 3:] = both * 255
    for mark, x, y in strokes("planks", planks) + strokes("ropes", ropes):
        lay(page, mark, x, y)
    strip = np.zeros_like(page)                                    # the name on a strip of its own, turned as a whole
    strip[..., :3] = PALE
    for mark, x, y, size, begin, end in written(name, table) if name else ():
        if part > begin:
            lay(strip, mark, x, y, size, min(1.0, (part - begin) / max(end - begin, 1e-6)))
    c, s, a, b = math.cos(math.atan(TURN)), math.sin(math.atan(TURN)), LEFT * MM, LINE * MM
    strip = np.asarray(Image.fromarray(strip.clip(0, 255).astype(np.uint8)).transform(PICTURE, Image.AFFINE, (c, -s, a - c * a + s * b, s, c, b - s * a - c * b), Image.BICUBIC), dtype=np.float32)
    a1, a0 = strip[..., 3:] / 255, page[..., 3:] / 255
    both = a1 + a0 * (1 - a1)
    page = np.dstack([(strip[..., :3] * a1 + page[..., :3] * a0 * (1 - a1)) / np.maximum(both, 1e-6) + (both <= 0) * np.array(PALE), both * 255])
    Image.fromarray(page.clip(0, 255).astype(np.uint8)).save(file, optimize=True)
    print("arm_ink:", file)


# ------------------------------------------------------------------------------------------------ the patch of skin it lies on
FIELD, OVER_SKIN = (0.03, 0.22, 0.0425), 0.0004              # metres up the arm from the wrist: from, to; half as wide as the field is (make/arms_skin.py keeps the skin calm there); how high the patch lies


def skin():
    """The left arm's own skin in out/arms.glb: the file, its skin node, and of the mesh: places, normals, uv (metres up the arm, metres round it), bones, their shares, triangles."""
    import kit
    import numpy as np
    glb = kit.Glb(kit.OUT / "arms.glb")
    node = next(i for i in glb.world if glb.nodes[i].get("name") == "arms")
    part = next(q for q in glb.json["meshes"][glb.nodes[node]["mesh"]]["primitives"] if glb.json["materials"][q["material"]]["name"].startswith("scan_arms_skin"))
    at, order = part["attributes"], glb.values(part["indices"]).astype(int).reshape(-1, 3)
    places, normals, uv = glb.values(at["POSITION"]), glb.values(at["NORMAL"]), glb.values(at["TEXCOORD_0"]).copy()
    uv[:, 1] = 1.0 - uv[:, 1]
    names, joints = [glb.nodes[j].get("name") for j in glb.json["skins"][glb.nodes[node]["skin"]]["joints"]], glb.values(at["JOINTS_0"]).astype(int)
    shares = np.zeros((len(places), len(names)))
    for k in range(4):
        np.add.at(shares, (np.arange(len(places)), joints[:, k]), glb.values(at["WEIGHTS_0"])[:, k])
    return glb, node, places, normals, uv, shares, order[places[order][:, :, 0].max(1) < 0]


def cut_out():
    """The field out of the skin: its triangles, cut along the field's edges. [(places, normals, uv, shares)] of the corners, and the triangles."""
    import numpy as np
    glb, node, places, normals, uv, shares, order = skin()
    whole = np.hstack([places, normals, uv, shares])
    low, high, half = FIELD
    corners, faces, known = [], [], {}
    for face in order:
        shape = [whole[i] for i in face]
        if not (max(c[6] for c in shape) > low and min(c[6] for c in shape) < high and max(c[7] for c in shape) > -half and min(c[7] for c in shape) < half):
            continue
        for axis, edge, side in ((6, low, 1), (6, high, -1), (7, -half, 1), (7, half, -1)):
            kept = []
            for a, b in zip(shape, shape[1:] + shape[:1]):
                da, db = (a[axis] - edge) * side, (b[axis] - edge) * side
                if da >= 0:
                    kept.append(a)
                if da * db < 0:
                    kept.append(a + (b - a) * da / (da - db))
            shape = kept
            if len(shape) < 3:
                break
        if len(shape) < 3:
            continue
        index = []
        for c in shape:
            key = tuple(np.round(c[:3] * 2e5).astype(int)) + tuple(np.round(c[6:8] * 1e5).astype(int))
            if key not in known:
                known[key] = len(corners)
                corners.append(c)
            if not index or index[-1] != known[key]:
                index.append(known[key])
        faces += [(index[0], index[k], index[k + 1]) for k in range(1, len(index) - 1) if len({index[0], index[k], index[k + 1]}) == 3]
    c = np.array(corners)
    n = c[:, 3:6] / np.linalg.norm(c[:, 3:6], axis=1, keepdims=True)
    return glb, node, c[:, :3] + n * OVER_SKIN, n, np.stack([(high - c[:, 6]) / (high - low), (half - c[:, 7]) / (2 * half)], axis=1), c[:, 8:], np.array(faces)


def patch():
    """Writes out/arm_ink.glb: the patch on the very skeleton of the arms, bone for bone, so that whatever moves them moves it too."""
    import struct
    import kit
    import numpy as np
    glb, node, places, normals, uv, shares, faces = cut_out()
    old, skin_of = glb.json, glb.json["skins"][glb.nodes[node]["skin"]]
    best = np.argsort(-shares, axis=1)[:, :4]
    part = np.take_along_axis(shares, best, axis=1)
    part /= part.sum(1, keepdims=True)
    keep = {i for i in glb.world if i in skin_of["joints"]}
    parents = {c: i for i in glb.world for c in glb.nodes[i].get("children", [])}
    for i in list(keep):
        while i in parents:
            i = parents[i]
            keep.add(i)
    order = sorted(keep)
    new, nodes = {i: k for k, i in enumerate(order)}, []
    for i in order:
        one = {k: v for k, v in glb.nodes[i].items() if k in ("name", "translation", "rotation", "scale", "matrix")}
        inside = [new[c] for c in glb.nodes[i].get("children", []) if c in new]
        nodes.append({**one, **({"children": inside} if inside else {})})
    root = new[parents[node]] if parents.get(node) in new else None
    nodes.append({"name": "arm_ink", "mesh": 0, "skin": 0})
    if root is not None:
        nodes[root].setdefault("children", []).append(len(nodes) - 1)
    data, views, accessors = b"", [], []

    def put(values, kind, code, target=None, ends=False):
        nonlocal data
        values = np.ascontiguousarray(values)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": values.nbytes, **({"target": target} if target else {})})
        data += values.tobytes() + b"\0" * (-values.nbytes % 4)
        accessors.append({"bufferView": len(views) - 1, "componentType": code, "count": len(values) if kind != "SCALAR" else values.size, "type": kind,
                          **({"min": values.min(0).tolist(), "max": values.max(0).tolist()} if ends else {})})
        return len(accessors) - 1
    f = np.float32
    attributes = {"POSITION": put(places.astype(f), "VEC3", 5126, 34962, True), "NORMAL": put(normals.astype(f), "VEC3", 5126, 34962), "TEXCOORD_0": put(uv.astype(f), "VEC2", 5126, 34962),
                  "JOINTS_0": put(best.astype(np.uint8), "VEC4", 5121, 34962), "WEIGHTS_0": put(part.astype(f), "VEC4", 5126, 34962)}
    indices = put(faces.astype(np.uint16).ravel(), "SCALAR", 5123, 34963)
    rest = put(glb.values(skin_of["inverseBindMatrices"]).astype(f), "MAT4", 5126)
    tone = kit.hex_linear(kit.SPEC["materials"]["arm_ink"]["color"])
    tops = [new[i] for i in old["scenes"][old.get("scene", 0)]["nodes"] if i in new] + ([] if root is not None else [len(nodes) - 1])
    made = {"asset": {"version": "2.0", "generator": "make/arm_ink.py"}, "scene": 0, "scenes": [{"nodes": tops}], "nodes": nodes,
            "meshes": [{"name": "arm_ink", "primitives": [{"attributes": attributes, "indices": indices, "material": 0}]}],
            "materials": [{"name": "arm_ink", "alphaMode": "BLEND", "pbrMetallicRoughness": {"baseColorFactor": [*tone, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.6}}],
            "skins": [{"joints": [new[j] for j in skin_of["joints"]], "inverseBindMatrices": rest, **({"skeleton": new[skin_of["skeleton"]]} if skin_of.get("skeleton") in new else {})}],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}
    text = json.dumps(made, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    file, fresh = ROOT / "out" / "arm_ink.glb", ROOT / "out" / "_new_arm_ink.glb"
    fresh.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(data), 0x004E4942) + data)
    fresh.replace(file)
    print("arm_ink: %d triangles, %d corners, %d bones (the patch hangs on %s)" % (len(faces), len(places), len(skin_of["joints"]), ", ".join(old["nodes"][skin_of["joints"][k]]["name"] for k in np.flatnonzero(shares.max(0) > .01))))
    return kit.check("arm_ink")


def fit(only=()):
    """How far the patch's corners and the middles of its faces lie over the skin, in every picture of every clip: they may neither sink in nor stand off."""
    import kit
    import numpy as np
    glb, node, places, _n, uv, shares, order = skin()
    mine = kit.Glb(ROOT / "out" / "arm_ink.glb")
    ink = next(i for i in mine.world if mine.nodes[i].get("name") == "arm_ink")
    low, high, half = FIELD
    near = order[(uv[order][:, :, 0].max(1) > low - .01) & (uv[order][:, :, 0].min(1) < high + .01) & (np.abs(uv[order][:, :, 1]).min(1) < half + .02)]
    names, worst = {mine.nodes[i].get("name"): i for i in mine.world}, (9.0, -9.0)
    for clip in glb.json["animations"]:
        if only and clip["name"] not in only:
            continue
        end = max(float(glb.values(q["input"]).max()) for q in clip["samplers"])
        least, most = 9.0, -9.0
        for k in range(int(round(end * 30)) + 1):
            world = glb.pose(clip, k / 30)
            arm = dict(glb.shapes(world))["arms"]
            there = {names[glb.nodes[i]["name"]]: world[i] for i in world if glb.nodes[i].get("name") in names}
            mesh = dict(mine.shapes({**mine.world, **there}))["arm_ink"]
            skinned = kit.to_blender(_bent(glb, node, places, shares, world))[near]
            points = np.vstack([mesh.reshape(-1, 3), mesh.mean(1)])
            gap = _over(points, skinned)
            least, most = min(least, gap.min()), max(most, gap.max())
        worst = min(worst[0], least), max(worst[1], most)
        print("%-18s %5.2f s   %.3f to %.3f mm over the skin" % (clip["name"], end, least * 1000, most * 1000), flush=True)
    print("arm_ink: in all of them %.3f to %.3f mm" % (worst[0] * 1000, worst[1] * 1000))


def _bent(glb, node, places, shares, world):
    import numpy as np
    skin_of = glb.json["skins"][glb.nodes[node]["skin"]]
    rest = glb.values(skin_of["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    bones = np.array([world[j] for j in skin_of["joints"]]) @ rest
    return np.einsum("vk,kij,vj->vi", shares, bones, np.c_[places, np.ones(len(places))])[:, :3]


def _over(points, faces):
    """How far each point lies over the skin: along the normal of the face it lies over (the nearest one)."""
    import numpy as np
    a, one, two = faces[:, 0], faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    normal = np.cross(one, two)
    size = np.maximum((normal ** 2).sum(-1), 1e-30)
    off = points[:, None] - a[None]
    u, v = (np.cross(off, two[None]) * normal).sum(-1) / size, (np.cross(one[None], off) * normal).sum(-1) / size
    high = (off * normal).sum(-1) / np.sqrt(size)
    lost = np.maximum(np.maximum(-u, -v), u + v - 1)
    # over a crease a point can lie beside its own small face, over none: then the nearest counts, not the one on the arm's far side that it happens to stand over
    reach = np.sqrt(np.maximum((one ** 2).sum(-1), (two ** 2).sum(-1)))
    pick = np.hypot(high, np.maximum(lost, 0) * reach).argmin(1)
    return high[np.arange(len(points)), pick]


# ------------------------------------------------------------------------------------------------ at night, in Blender
def lay_on(both, file, held):
    """The patch on the arms that make/hands.py has brought: on their own skeleton, by their own lamps, with one of our pictures on it."""
    import bpy
    import ink
    import kit
    items = kit._import(ROOT / "out" / "arm_ink.glb")
    made = next(o for o in items if o.type == "MESH")
    for old in list(made.users_collection):
        old.objects.unlink(made)
    both.home.objects.link(made)
    made.parent, made.matrix_parent_inverse = both.rig, both.rig.matrix_world.inverted() @ both.rig.matrix_world
    made.matrix_basis.identity()
    for change in made.modifiers:
        if change.type == "ARMATURE":
            change.object = both.rig
    for item in items:
        if item is not made:
            bpy.data.objects.remove(item)
    main, ink.Night.one = ink.Night.one, held
    material, net = ink._empty("ink on the arm")
    image = bpy.data.images.load(str(file), check_existing=False)
    node = net.node("ShaderNodeTexImage", image=image, extension="CLIP", interpolation="Cubic")
    colour, cover = ink.Wire(net, node.outputs["Color"], True), ink.Wire(net, node.outputs["Alpha"])
    way = ink.Wire(net, net.node("ShaderNodeNewGeometry").outputs["Normal"], True)
    got = net.call(held.ink, colour=colour, bent=way, rough=0.6, metal=0.0, line=0.0, apart=8.0, strength=0.0, pale=0.0, lines=0.0, warm=0.0)
    ink._soft(material, net, got["picture"], cover)
    ink.Night.one = main
    made.data.materials.clear()
    made.data.materials.append(material)
    return made


FLOOR = 3.0                       # so much more light of their own the arms want while the forearm is held up: then the ink reads on a laptop in a lit room too


def at_night(k):
    """For make/look_night.py: the forearm held up as in the clip "forearm_ink", with 13 planks, 4 ropes and the name (0, 1), full (2), by no lamp at all (3; 7: with FLOOR times the arms' own floor of light), while the name comes (4, 5, 6), and with a name as long as they may be (8)."""
    import types
    import bpy
    import hands
    import ink
    scene, part = bpy.context.scene, {4: 0.25, 5: 0.62, 6: 0.93}.get(k)
    world = types.SimpleNamespace(scene=scene, eye=scene.camera)
    hands.take(world, "arms", clip="forearm_ink", second=1.0 if part is None else 0.25 + 1.5 * part)
    world.held.mist["finer"] = 1080.0 / (getattr(sys.modules["__main__"], "WIDE", 1560) * 9 / 16)
    lay_on(world.hands, OUT / "example_48_12.png" if k == 2 else ROOT / "work" / "letters" / "long.png" if k == 8 else ROOT / "work" / "letters" / ("written_%.2f.png" % part) if part else OUT / "example_13_4.png", world.held)
    if k == 7:
        world.held.mist["floor"] *= FLOOR
    if k in (3, 7):
        for night in (world.held, ink.Night.one):
            for lamp in night.lamps.values():
                lamp.animation_data_clear()
                lamp["energy"] = 0.0
        for item in scene.objects:
            if item.name.startswith(("flame", "glow", "wisp")):
                item.hide_render = True
    return world


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or [""]
    if what == "sheet":
        sheet()
        example(OUT / "example_13_4.png", 13, 4, "Maren Holt")
        example(OUT / "example_48_12.png", 48, 12, "Maren Holt")
    elif what == "patch":
        sys.exit(0 if patch() else 1)
    elif what == "fit":
        fit(rest)
    elif what == "example":
        example(rest[0], int(rest[1]), int(rest[2]), rest[3], float(rest[4]) if len(rest) > 4 else 1.0)
    else:
        sys.exit(__doc__)
