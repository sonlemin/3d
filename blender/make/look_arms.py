"""look_arms.py: whose arms does the warden have? Three ideas on one skeleton and one rest pose (make/arms_base.py), so that every clip fits each.

    a  the night watchman, near sixty: a heavy wool coat over linen, dyed madder red and long worn, its cuffs turned back; the left sleeve is turned up
       above the elbow, for the ink. After the watchman of Rolduc in his long coat, lantern in hand, about 1929 (work/refs/arm_men 010), two watchmen of
       Hannover, about 1863 (004), and Thomas Rowlandson's "The Guardian of the Night", 1823, whose turned-back cuff has the same two buttons
       (CC0, https://www.metmuseum.org/art/collection/search/788083). Its colour: a Norwegian watchman's red uniform, only looked at (007, 008).
    b  the herring woman, near forty: a ribbed knitted jersey pushed up, strips of cotton wound round fingers and thumbs against knife and salt.
       After the herring girls of Yarmouth, Scarborough and Scotland, 1904 to 1919 (work/refs/arm_women 001 to 012; Freshwater and Marine Image
       Bank and Royal Museums Greenwich on Wikimedia Commons, public domain).
    c  the rigger, not yet thirty: shirt sleeves rolled above both elbows, a band of leather round each hand, cut like a
       sailmaker's palm but without its iron eye (it is for hauling), a strap round the right wrist.
       After sailmakers' palms, looked at on Wikimedia Commons ("Sailmaker's palm and needle.JPG", "Segelmacherhandschuh.jpg", "Sailmaker's glove
       in Tuntorp 3.jpg", "... 4.jpg"), and the bare arms of Lewis Hine's mechanics (public domain, work/refs/arms_smith 021 to 029).

What they are made of: the hand of Godot XR Tools by Miodrag Sejic (CC0, https://github.com/GodotVR/godot-xr-tools), the forearm of MakeHuman (CC0,
https://github.com/makehumancommunity/mpfb2), photographs of cloth and leather of Poly Haven (CC0, https://polyhaven.com/a/caban, rough_linen,
brown_leather). The sleeves fall by themselves (make/arms_cloth.py); skin: make/arms_skin.py.

    blender --background --factory-startup --python-exit-code 1 --python make/look_arms.py -- a b c [fresh] [clips]
    ... -- clips:c                   strap, ropes and all clips on to the finished arms in work/scanned/, for the film (a second dressing needs too much memory)
    ... -- skin:a skin:b skin:c      only paints work/bases/arms_skin_<letter> and arms_worn_<letter> (tools/fresh.py): out/ stays as it is
"""
import math
import pathlib
import shutil
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import arms_base as base_arm
import arms_cloth as cloth
import arms_skin
import base
import bpy
import kit
import photo
import numpy as np
from surface import noise

unit, step = arms_skin.unit, arms_skin.step
FINGERS = [d + k for d in base_arm.FINGERS for k in "123"]
THUMB = ["thumb1", "thumb2", "thumb3"]

BUILD = {  # how much thicker or thinner than the base, about each bone
    "a": {"arm": 1.05, "forearm": 1.03, "twist": 1.02, "hand": 1.02, **{f: 1.04 for f in FINGERS + THUMB}},
    "b": {"arm": 0.90, "forearm": 0.90, "twist": 0.91, "hand": 0.94, **{f: 0.92 for f in FINGERS + THUMB}},
    "c": {"arm": 1.00, "forearm": 0.98, "twist": 0.96, "hand": 1.00, **{f: 1.00 for f in FINGERS + THUMB}}}
SKIN = {  # see arms_skin.paint
    "a": {"tone": (0.46, 0.30, 0.20), "inner": (1.20, 1.20, 1.18), "sun": (0.94, 0.86, 0.80), "wrinkles": 1.15, "veins": 1.15, "tendons": 1.1, "hair": 420, "spots": 0.7, "dirt": 0.62, "red": 1.0, "seed": 0},
    "b": {"tone": (0.55, 0.365, 0.265), "inner": (1.12, 1.13, 1.13), "sun": (0.97, 0.87, 0.80), "wrinkles": 0.60, "veins": 0.55, "tendons": 0.75, "hair": 0, "spots": 0.45, "dirt": 0.42, "red": 1.45, "contrast": 1.2, "photo": 0.62, "seed": 11},
    "c": {"tone": (0.385, 0.235, 0.140), "inner": (1.26, 1.30, 1.32), "sun": (0.88, 0.80, 0.74), "wrinkles": 1.15, "veins": 1.7, "tendons": 2.0, "hair": 320, "spots": 0.8, "dirt": 0.9, "red": 1.15, "ink": 0.92, "seed": 23}}
WOOL, LINEN, JERSEY = (0.135, 0.058, 0.038), (0.56, 0.47, 0.345), (0.165, 0.120, 0.082)
LEATHER, STRAP = (0.235, 0.112, 0.050), (0.115, 0.055, 0.028)


def shaped(h, much):
    """The same arm, thicker or thinner about its bones."""
    spots, out = h["view"], np.zeros_like(h["view"])
    for k, bone in enumerate(base_arm.BONES):
        head, tail = np.array(base_arm.JOINTS[bone][0]), np.array(base_arm.JOINTS[bone][1])
        axis = unit(tail - head)
        off = spots - head
        along = (off @ axis)[:, None] * axis
        out += h["shares"][:, k:k + 1] * (head + along + (off - along) * much[bone])
    return {**h, "view": out}


def far_up(w, points):
    """How far up the arm from the wrist these points lie (metres)."""
    s = np.linspace(0.0, w.limb.long, 260)
    line = w.limb.ring(s)[0]
    return s[np.argmin(np.linalg.norm(points[:, None] - line[None], axis=-1), axis=1)]


def under(w, side, start):
    """The skin from `start` up is covered: it is left out."""
    middles = w.h["view"][np.array(w.h["triangles"])].mean(1)
    w.hidden[side] |= (far_up(w, middles) > start) & ~np.array(w.h["is_hand"])


sag = lambda much, up=90.0: (lambda s, way: much * (1.0 - 0.78 * np.cos(np.radians(way - up))))      # a wide sleeve lies on top of the arm and hangs below it
seam = lambda x, at, wide=0.0009: np.exp(-((x - at) / wide) ** 2)


def stitches(along, off, long=0.0034, thick=0.00045):
    """A row of stitches: `off`: how far from its line, `along`: how far along it (metres)."""
    t = np.abs((along / long) % 1.0 - 0.5) * 2.0
    return np.exp(-(off / thick) ** 2) * step(0.72, 0.55, t)


def creased(weave, seed, worn_at=None, slant=0.55, many=1.0):
    """Cloth that has been rolled up every night for years: soft creases that run slanting round the arm, each with a pen stroke in its deepest part that swells and
    dies away; and where the edge is folded (`worn_at`, metres up the arm) it is rubbed thin: pale, with ends of thread that stand out."""
    def fold(s, way):
        a = np.radians(way)
        x, y, z = np.cos(a) * 1.15 * many, np.sin(a) * 1.15 * many, (s * 78.0 * many + slant * np.sin(a + seed) + 0.6 * slant * np.sin(2.0 * a + 2.0 * seed))
        return noise(x + 7.0, y + 7.0, z + 31.0, seed=int(seed * 10)) - 0.5

    def deep(s, way):
        n = fold(s, way)
        e = 0.0005
        grow = np.abs(fold(s + e, way) - fold(s - e, way)) / (2.0 * e)
        off = np.abs(n) / np.maximum(grow, 9.0)
        a = np.radians(way)
        there = step(0.40, 0.62, noise(np.cos(a) * 2.1 + 9.0, np.sin(a) * 2.1 + 9.0, s * 30.0 + 11.0, seed=int(seed * 10) + 1)) * step(8.0, 22.0, grow)
        return off, there

    def seen(u, v, s, way):
        got, cx, cy, dull = weave(u, v, s, way)
        off, there = deep(s, way)
        high = lambda s_, w_: (lambda o, t: -0.0016 * t * np.exp(-(o / 0.0032) ** 2))(*deep(s_, w_))
        e = 0.0006
        cx = cx + np.clip((high(s + e, way) - high(s - e, way)) / (2.0 * e), -1.0, 1.0)
        shade = there * np.exp(-(off / 0.0042) ** 2)
        got = got * (1.0 - 0.42 * shade)[:, None]
        ink = np.zeros(len(u), dtype=np.float32)
        dirt = step(0.45, 0.75, noise(u * 26.0, v * 26.0, seed=int(seed * 10) + 2))
        got = got * (1.0 + dirt[:, None] * (np.array([0.74, 0.66, 0.55], dtype=np.float32) - 1.0))      # sweat, oil and hands
        if worn_at is not None:
            near = np.exp(-((s - worn_at) / 0.0030) ** 2)
            frayed = step(0.42, 0.62, noise(way * 0.9, s * 160.0, seed=int(seed * 10) + 3)) * near
            got = got * (1.0 + 0.35 * near)[:, None]
            ink = np.maximum(ink, 0.75 * step(0.55, 0.75, noise(way * 1.7, s * 90.0, seed=int(seed * 10) + 4)) * near * (frayed < 0.4))
        got = got * (1.0 - 0.6 * ink)[:, None]
        return got, cx, cy, dull

    def ink(u, v, s, way):
        """The strokes, for the shader: signed millimetres from the crease's deepest line, and how strong."""
        off, there = deep(s, way)
        d = off * 1000.0 * np.sign(fold(s, way))
        return np.stack([np.clip(d / arms_skin.FULL, -0.34, 0.34), 0.9 * there * step(arms_skin.BAND, arms_skin.BAND - 0.5, np.abs(d))], 1)
    seen.ink = ink
    return seen


def threads(w, side, over, s, seed, many=7):
    """Ends of thread that hang from the worn edge: each a thin three-sided string of four pieces."""
    chance = np.random.default_rng(seed)
    colour = np.array([0.50, 0.43, 0.32], dtype=np.float32)
    for k in range(many):
        p, x, y, up = w.spot(over, s, float(chance.uniform(0.0, 360.0)))
        long, half, bend, lean = chance.uniform(0.010, 0.024), 0.00055, chance.uniform(-0.5, 0.5), chance.uniform(0.15, 0.7)
        rows = []
        for t in np.linspace(0.0, 1.0, 5):
            at = p - up * 0.0002 + long * (-y * t * 0.8 + up * lean * t * (1.0 - 0.6 * t) + x * bend * t * t)
            rows.append([at + half * (1.0 - 0.6 * t) * (x * math.cos(a) + up * math.sin(a)) for a in (0.5, 2.6, 4.7)])
        points = np.array(rows).reshape(-1, 3)
        faces, flat = [], []
        for j in range(4):
            for i in range(3):
                a, b, c, d = 3 * j + i, 3 * j + (i + 1) % 3, 3 * j + 3 + (i + 1) % 3, 3 * j + 3 + i
                q = lambda i_, j_: (long * j_ / 4.0, 0.0012 * i_)
                faces += [(a, b, c), (a, c, d)]
                flat += [(q(i, j), q(i + 1, j), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i, j + 1))]
        faces, flat = np.array(faces), np.array(flat)
        tri = points[faces] - points.mean(0)
        if np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() < 0.0:
            faces, flat = faces[:, ::-1], flat[:, ::-1]
        plain = lambda u, v, d, _w: (np.tile(colour, (len(u), 1)) * (0.8 + 0.4 * noise(u * 900.0, v * 900.0, seed=5))[:, None], np.zeros(len(u), dtype=np.float32), np.zeros(len(u), dtype=np.float32), np.full(len(u), 0.9, dtype=np.float32))
        w.put(side, "thread%d" % k, points, faces, flat, np.tile(w.limb.shares(p[None])[0], (len(points), 1)), plain, np.zeros(len(points)), np.zeros(len(points)))


# ------------------------------------------------------------------------------------------------ a: the night watchman
def watchman(w):
    elbow, end = w.limb.elbow, w.limb.long + 0.006
    wool, linen = cloth.tile("caban", 0.40, WOOL, 1.15, 1.2, 0.93), cloth.tile("rough_linen", 0.30, LINEN, 1.1, 1.0, 0.90)

    def worn(u, v, s, way, ridge):                                 # rubbed pale on its folds, dark with lamp oil toward the hand
        old = noise(u * 26.0, v * 26.0, seed=31)
        return (1.0 + 0.35 * step(40.0, 150.0, ridge) * old - 0.16 * step(0.17, 0.06, s) * noise(u * 14.0, v * 14.0, seed=32))[..., None]
    coat = {"mass": 1.5, "stiff": 60.0, "bend": 200.0, "thick": 0.006, "frames": 64, "seed": 2, "shake": 0.0060, "even": 0}
    wide = lambda s, way: sag(0.0195)(s, way) * (1.0 + 0.35 * step(0.10, 0.26, s))
    # the right arm: linen, the coat's sleeve, its cuff turned back and held by two buttons of horn
    under(w, ".R", 0.074)
    w.cuff(".R", "linen", linen, 0.0, [(-0.0105, 0.0700), (0.0004, 0.0640), (0.0016, 0.050), (0.0018, 0.0335), (0.0027, 0.0300), (0.0042, 0.0290), (0.0056, 0.0302), (0.0063, 0.0340), (0.0066, 0.046), (0.0070, 0.060), (0.0072, 0.082)],
           ease=sag(0.0040), wave=0.0013, seed=2.0, few=(1, 2),
           tint=lambda u, v, s, way, ridge: (1.0 - 0.30 * step(0.050, 0.028, s) * noise(u * 40.0, v * 40.0, seed=33) - 0.32 * stitches(v, s - 0.0345) - 0.32 * stitches(v, s - 0.0372))[..., None])
    sleeve = w.sleeve(".R", "arms_a_coat", wool, (0.066, end), wide, 1.19, coat, rows=35, cols=28, tint=worn)
    edge = lambda u, v, s, way, ridge: worn(u, v, s, way, ridge) * (1.0 + 0.55 * step(0.0575, 0.0505, s) * noise(u * 90.0, v * 90.0, seed=34) - 0.45 * stitches(v, s - 0.0600, 0.0048, 0.0006) - 0.45 * stitches(v, s - 0.1290, 0.0048, 0.0006))[..., None]
    cuff = w.cuff(".R", "cuff", wool, 0.0, [(-0.0065, 0.110), (-0.0065, 0.080), (-0.0062, 0.0600), (-0.0048, 0.0535), (-0.0012, 0.0500), (0.0030, 0.0502), (0.0062, 0.0535), (0.0076, 0.0600), (0.0086, 0.078), (0.0096, 0.098), (0.0104, 0.120),
                                            (0.0100, 0.1335), (0.0078, 0.1372), (0.0040, 0.1366), (-0.0010, 0.1320)], over=sleeve, cols=72, wave=0.0014, seed=1.4, tint=edge)
    for s in (0.078, 0.112):
        w.button(".R", cuff_front(cuff, 5, 11), s, 32.0, 0.0088, (0.34, 0.25, 0.15))
    # the left arm: linen and coat turned up over the elbow
    e = elbow
    under(w, ".L", e + 0.078)
    w.cuff(".L", "linen_up", linen, e, [(0.0020, 0.082), (0.0020, 0.050), (0.0024, 0.0385), (0.0044, 0.0335), (0.0074, 0.0325), (0.0098, 0.0355), (0.0108, 0.0425), (0.0112, 0.056), (0.0112, 0.082)], ease=sag(0.0030), wave=0.0021, seed=3.1,
           lobes=(2, 3, 7), tint=lambda u, v, s, way, ridge: (1.0 - 0.32 * stitches(v, s - e - 0.0405))[..., None])
    sleeve = w.sleeve(".L", "arms_a_coat_up", wool, (e + 0.070, end), lambda s, way: 0.004 + sag(0.0175)(s, way), 1.22, {**coat, "seed": 5}, rows=15, cols=28, tint=worn)
    w.cuff(".L", "roll", wool, e, [(-0.0085, 0.100), (-0.0085, 0.070), (-0.0082, 0.0560), (-0.0055, 0.0485), (0.0005, 0.0455), (0.0072, 0.0475), (0.0110, 0.0540), (0.0128, 0.0660), (0.0136, 0.0820), (0.0132, 0.0990), (0.0118, 0.1100),
                                   (0.0084, 0.1135), (0.0040, 0.1120), (-0.0010, 0.1060)], over=sleeve, cols=72, wave=0.0026, seed=4.4, lobes=(2, 3, 5), tint=lambda u, v, s, way, ridge: worn(u, v, s * 0 + 0.3, way, ridge) * (1.0 - 0.45 * stitches(v, s - e - 0.1050, 0.0048, 0.0006))[..., None])


def cuff_front(cuff, first, last):
    """The outer side of a turned-back cuff, whose rows run up the arm there."""
    return cuff[0][first:last], cuff[1][first:last]


# ------------------------------------------------------------------------------------------------ b: the herring woman
def herring(w):
    elbow, end = w.limb.elbow, w.limb.long + 0.006
    wool = {"mass": 1.0, "stiff": 30.0, "bend": 320.0, "thick": 0.006, "frames": 46, "seed": 3, "shake": 0.0040, "even": 1}

    def bunched(start, rolls, seed):                               # it was pushed up by hand: a few fat rolls lie over the tight cuff, no two alike
        def folds(s, way):
            turn, out = np.radians(way), 0.0
            for k, (at, high, half) in enumerate(rolls):
                lean = 0.011 * np.sin(turn + seed + 1.7 * k) + 0.005 * np.sin(2.0 * turn + 2.3 * seed + k)
                much = 0.80 + 0.30 * np.sin(turn + 1.1 * seed + 2.4 * k) + 0.16 * np.sin(3.0 * turn + seed + 1.3 * k)
                out = np.maximum(out, high * much * np.exp(-np.abs((s - start - at - lean) / half) ** 2.4))
            return out
        return folds

    def old(u, v, s, way, ridge):
        return (1.0 + 0.08 * step(40.0, 150.0, ridge) - 0.12 * step(-40.0, -170.0, ridge) - 0.16 * noise(u * 14.0, v * 14.0, seed=41))[..., None]
    for side, start, seed, rolls in ((".R", 0.122, 0.6, ((0.013, 0.0200, 0.0190), (0.056, 0.0160, 0.0185), (0.100, 0.0125, 0.0190), (0.150, 0.0060, 0.0190))),
                                     (".L", elbow + 0.022, 2.2, ((0.013, 0.0205, 0.0190), (0.056, 0.0165, 0.0185), (0.100, 0.0120, 0.0190)))):
        rib = 0.044
        stitch = cloth.knit(JERSEY, wide=0.0044, tall=0.0032, rib=(0.0, 9.0))      # ribbed all over, as in Yarmouth
        close = lambda s, way, a=start: 0.0024 + 0.0085 * step(a + rib, a + rib + 0.05, s) * (1.0 - 0.45 * np.cos(np.radians(way - 90.0)))
        hold = lambda s, a=start: 1.0 if s < a + rib or s > end - 0.012 else 0.0
        rows = int(round((end - start) / 0.0090)) + 1
        under(w, side, start + 0.030)
        grid, s_of = w.sleeve(side, "arms_b_jersey" + side[1], stitch, (start, end), close, 1.02, {**wool, "seed": int(3 + 2 * seed)}, rows=rows, cols=28, held=hold, folds=bunched(start + rib, rolls, seed), tint=old, few=(4, 4))
        w.cuff(side, "edge" + side[1], cloth.knit(JERSEY, wide=0.0044, tall=0.0026), start,
               [(None, 0.0140), (-0.0020, 0.0040), (-0.0008, -0.0012), (0.0012, -0.0020), (0.0028, -0.0006), (0.0033, 0.0026), (0.0025, 0.0062), (-0.0004, 0.0082)], over=(grid[:9], s_of[:9]), wave=0.0004, few=(1, 2), keep=False)   # its edge, cast on tight: a small roll
    linen = cloth.tile("rough_linen", 0.24, (0.55, 0.435, 0.295), 1.2, 1.3, 0.92)
    for side, digit, ends, turns, seed in ((".R", "index", ((1, 0.62), (2, 0.80)), 4, 1), (".R", "thumb", ((2, 0.24), (3, 0.24)), 4, 2), (".R", "ring", ((1, 0.66), (2, 0.42)), 3, 3),
                                           (".L", "thumb", ((2, 0.22), (3, 0.28)), 4, 4), (".L", "index", ((1, 0.60), (2, 0.55)), 3, 5), (".L", "middle", ((1, 0.66), (2, 0.86)), 4, 6)):
        wound(w, side, digit, ends, turns, seed, linen)


def wound(w, side, digit, ends, turns, seed, linen):
    """A strip of cotton wound round a finger and tied with thread."""
    def off(share, way):
        t = share * turns + way / 360.0 + 0.12 * np.sin(np.radians(way) + seed) * np.sin(3.1 * share + seed)
        lap = t % 1.0
        return 0.0010 + 0.0009 * step(0.0, 0.10, lap) * (1.0 - 0.75 * lap) + 0.0005 * (noise(share * 9.0, way / 40.0, seed=seed) - 0.3) - 0.0006 * thread(share, way)

    def thread(share, way):
        out = 0.0
        for at, lean in ((0.24, 0.05), (0.30, -0.04), (0.71, 0.06), (0.77, -0.03)):
            out = np.maximum(out, np.exp(-((share - at - lean * np.sin(np.radians(way) + seed)) / 0.020) ** 2))
        return out

    def tint(u, v, s, way, ridge):
        share = s - 1.0
        t = share * turns + way / 360.0 + 0.12 * np.sin(np.radians(way) + seed) * np.sin(3.1 * share + seed)
        lap = t % 1.0
        grime = 0.50 * noise(u * 60.0, v * 60.0, seed=50 + seed) * noise(u * 16.0, v * 16.0, seed=60 + seed)
        light = 1.0 - 0.50 * step(0.10, 0.0, lap) - 0.35 * step(0.93, 1.0, lap) - grime - 0.20 * step(0.25, 0.0, share) - 0.20 * step(0.8, 1.0, share)
        line = thread(share, way)[..., None]
        return np.clip(light, 0.2, 1.1)[..., None] * (1.0 - line) + line * np.array([0.36, 0.30, 0.24], dtype=np.float32)
    w.finger(side, "wound_%s%s" % (digit, side[1]), digit, linen, ends, off, rows=8, cols=14, tint=tint)


# ------------------------------------------------------------------------------------------------ c: the rigger
def rigger(w):
    elbow, end = w.limb.elbow, w.limb.long + 0.006
    weave = cloth.tile("rough_linen", 0.16, (0.45, 0.42, 0.36), 0.8, 0.7, 0.90)
    striped = lambda v: step(0.15, 0.11, np.abs((v / 0.0085) % 1.0 - 0.5))[..., None]      # a blue thread every 8.5 mm
    stripe = lambda v, more=1.0: 1.0 + striped(v) * (np.array([0.30, 0.42, 0.62], dtype=np.float32) - 1.0) * more
    shirt = {"mass": 0.5, "stiff": 26.0, "bend": 30.0, "thick": 0.005, "frames": 60, "seed": 7, "shake": 0.0080, "even": 0}
    for side, seed in ((".R", 1.7), (".L", 5.2)):
        e = elbow
        under(w, side, e + 0.074)
        sleeve = w.sleeve(side, "arms_c_shirt" + side[1], creased(weave, seed + 0.9), (e + 0.060, end), lambda s, way: 0.0035 + sag(0.0200)(s, way), 1.32, {**shirt, "seed": int(seed * 3)}, rows=21, cols=30,
                          tint=lambda u, v, s, way, ridge: stripe(v) * (1.0 - 0.10 * noise(u * 20.0, v * 20.0, seed=71))[..., None])
        for k, (name, profile) in enumerate((("roll_in", [(None, 0.0700), (-0.0060, 0.0640), (-0.0052, 0.052), (-0.0046, 0.0385), (-0.0022, 0.0345), (0.0012, 0.0350), (0.0030, 0.0400), (0.0036, 0.0560), (0.0036, 0.076)]),
                                             ("roll", [(0.0030, 0.074), (0.0034, 0.052), (0.0042, 0.0450), (0.0068, 0.0410), (0.0102, 0.0438), (0.0122, 0.0520), (0.0118, 0.0660), (0.0126, 0.0820), (0.0106, 0.0940), (0.0064, 0.0968), (0.0024, 0.0940), (-0.0006, 0.0890)]))):
            cuff = w.cuff(side, name + side[1], creased(weave, seed + 0.3 * k, e + 0.0425 if k else None), e, profile, over=sleeve, cols=(48, 64)[k], wave=0.0042, seed=seed + 0.45 * k, lobes=(2, 5, 8), keep=False,
                   tint=lambda u, v, s, way, ridge, k=k: stripe(v + 0.003 * k + 0.05 * (s - e)) * (1.0 - 0.09 * noise(u * 20.0, v * 20.0, seed=72) - 0.34 * k * stitches(v, s - e - 0.0880))[..., None])
        threads(w, side, cuff, e + 0.0425, int(seed * 10))
        palm(w, side)
    strap(w, ".R")


def palm(w, side):
    """A band of leather round the hand as sailmakers wear it, without the iron eye: broad in the palm, narrower over the back; the thumb goes out over it."""
    hide = cloth.tile("brown_leather", 0.12, LEATHER, 0.9, 0.8)
    ways, middles, halves = (0.0, 60.0, 90.0, 120.0, 180.0, 235.0, 270.0, 315.0, 360.0), (34.0, 30.0, 30.5, 35.0, 44.0, 40.0, 35.0, 34.0, 34.0), (21.0, 16.0, 15.0, 15.0, 15.0, 16.5, 18.5, 20.5, 21.0)
    even = lambda table: (lambda way: np.mean([np.interp((way + d) % 360.0, ways, table) for d in range(-24, 25, 6)], axis=0) / 1000.0)
    wide = 2.0 * float(even(halves)(np.arange(0.0, 360.0, 5.0)).mean())
    band = leather(hide, 0.0036)
    look = lambda u, v, s, way: band(u, v, np.minimum(s, wide - s), v)
    w.girdle(side, "palm" + side[1], look, even(middles), even(halves), 0.0026)


def leather(hide, line, burnish=0.55, sewn=False):
    """Leather with two lines pressed along its edge, `line` metres from it, or a row of stitches; dark and smooth where it is rubbed; creased where the hand closes."""
    def seen(u, v, deep, along):
        got, cx, cy, dull = hide(u, v, deep, along)
        thread = stitches(along + 0.0, deep - line, 0.0042, 0.00055) * sewn
        sink = np.exp(-((deep - line) / 0.0010) ** 2) if sewn else np.maximum(np.exp(-((deep - line) / 0.0005) ** 2), np.exp(-((deep - line - 0.0021) / 0.0005) ** 2)) * 1.7
        rub = noise(u * 22.0, v * 22.0, seed=81)
        light = 1.0 - 0.45 * step(0.0014, 0.0, deep) - 0.28 * sink + 0.35 * (rub - 0.5) + 0.22 * step(0.0030, 0.0012, deep) * step(0.0002, 0.0010, deep)
        got = got * np.clip(light, 0.25, 1.6)[:, None]
        got = got * (1.0 - thread[:, None]) + thread[:, None] * np.array([0.42, 0.34, 0.23], dtype=np.float32)
        return got, cx, cy, np.clip(dull * 0.0 + 0.62 - burnish * 0.35 * rub + 0.2 * thread, 0.25, 0.95)
    return seen


def strap(w, side):
    """A broad strap round the wrist: it holds the sinews when the arm hauls. One end lies over the other and is sewn down (a buckle there looks like a watch)."""
    hide = cloth.tile("brown_leather", 0.14, STRAP, 1.0, 1.0)
    a, b, lap = 0.002, 0.044, 52.0

    def seen(u, v, s, way):
        got, cx, cy, dull = leather(hide, 0.0036, 0.8, True)(u, v, np.minimum(s - a, b - s), v)
        off = (way - lap) * 0.00050                                  # metres from the end that lies on top
        got = got * (1.0 - 0.62 * np.exp(-((off + 0.0007) / 0.0008) ** 2) + 0.30 * np.exp(-((off - 0.0009) / 0.0007) ** 2))[:, None]
        for row in (0.0040, 0.0085):
            thread = stitches(s, off - row, 0.0042, 0.00055) * step(0.0030, 0.0040, np.minimum(s - a, b - s))
            got = got * (1.0 - thread[:, None]) + thread[:, None] * np.array([0.42, 0.34, 0.23], dtype=np.float32)
        return got, cx, cy + 1.1 * np.exp(-(off / 0.0008) ** 2), dull
    w.cuff(side, "strap", seen, 0.0, [(-0.0006, a + 0.0010), (0.0016, a), (0.0026, a + 0.0016), (0.0029, a + 0.008), (0.0029, 0.5 * (a + b)), (0.0029, b - 0.008), (0.0026, b - 0.0016), (0.0016, b), (-0.0006, b - 0.0010)], wave=0.0004, seed=0.9,
           few=(1, 2), keep=False)


WEAR = {"a": watchman, "b": herring, "c": rigger}


# ------------------------------------------------------------------------------------------------ all together
def together(collection, w, name, materials):
    """Skin and clothes of both arms as one mesh on the bones."""
    h, points, faces, uvs, shares, kind = w.h, [], [], [], [], []

    def add(side, p, f, uv, share, k):
        left, first = side == ".L", sum(len(q) for q in points)
        used = np.unique(np.array(f))
        new = np.full(len(p), -1)
        new[used] = np.arange(len(used))
        points.append(p[used] * (base_arm.MIRROR if left else 1.0))
        faces.extend(tuple(int(first + new[v]) for v in (t[::-1] if left else t)) for t in f)
        uvs.extend([tuple(c) for c in (t[::-1] if left else t)] for t in uv)
        shares.append((side, first, share[used]))
        kind.extend([k] * len(f))
    for side in base_arm.SIDES:
        seen = np.flatnonzero(~w.hidden[side])
        flat = np.array(h["uv"])[seen] + np.array([base_arm.SIDE_UV[side], 0.0])
        add(side, h["view"], [tuple(h["triangles"][k]) for k in seen], flat, h["shares"], 0)
    for piece in w.pieces:
        add(piece["side"], piece["points"], piece["faces"], piece["uv"], piece["shares"], 1)
        tri = piece["points"][np.array(piece["faces"])] - piece["points"].mean(0)      # what looks inward would not be drawn by the game: a tube or a band that looks out holds a volume above nothing
        volume = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6.0
        print("piece: %-18s %5d triangles, holds %7.1f ccm%s" % (piece["name"] + piece["side"], len(tri), volume * 1e6, "" if volume > 0.0 else ": IT LOOKS INWARD"))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.concatenate(points).tolist(), [], faces)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([c for t in uvs for c in t], dtype=np.float32).ravel())
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", kind)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    body = bpy.data.objects.new(name, mesh)
    collection.objects.link(body)
    for side, first, own in shares:
        for k, bone in enumerate(base_arm.BONES):
            group = body.vertex_groups.get(bone + side) or body.vertex_groups.new(name=bone + side)
            for v in np.nonzero(own[:, k] > 1e-5)[0]:
                group.add([int(first + v)], float(own[v, k]), "REPLACE")
    # the edges of cloth and leather stay sharp; skin has none
    normal = {}
    for p in mesh.polygons:
        if p.material_index == 1:
            for key in p.edge_keys:
                normal.setdefault(key, []).append(p.normal.copy())
    for edge in mesh.edges:
        two = normal.get(edge.key, ())
        edge.use_edge_sharp = len(two) == 2 and two[0].dot(two[1]) < math.cos(math.radians(62.0))
    return body


def model(letter, fresh=False, paint=True):
    name, began = kit.named("arms", letter), time.time()
    collection = kit.start(name, reference=False)
    h = shaped(base_arm.right(), BUILD[letter])
    if paint:
        arms_skin.paint("arms_skin_" + letter, h, SKIN[letter])
    w = cloth.Worn(h, fresh)
    WEAR[letter](w)
    w.write("arms_worn_" + letter)
    rig = base_arm.skeleton(collection)
    body = together(collection, w, name, [base.use("arms_%s_%s" % (what, letter), base_arm.SHEET) for what in ("skin", "worn")])
    body.parent = rig
    body.modifiers.new("rig", "ARMATURE").object = rig
    print("look_arms: %s, %d triangles (%d of them skin), %d bones, %.0f s" % (name, len(body.data.polygons), sum(p.material_index == 0 for p in body.data.polygons), len(rig.data.bones), time.time() - began))
    return body, rig


def at_night(name, k):
    """For make/look_night.py: both arms with hammer and lantern before the player's eye: as they are seen all night (0), and the left forearm held up
    to be read (1)."""
    import types
    import hands
    scene = bpy.context.scene
    world = types.SimpleNamespace(scene=scene, eye=scene.camera)
    hands.take(world, name, pose=(base_arm.IDLE, base_arm.READ)[k])
    world.held.mist["finer"] = 1080.0 / (getattr(sys.modules["__main__"], "WIDE", 1560) * 9 / 16)
    return world


def photographs(letter, fresh=False):
    """Only what the finish reads: skin and clothes as photographs. No model is written."""
    kit.start(kit.named("arms", letter), reference=False)
    h = shaped(base_arm.right(), BUILD[letter])
    arms_skin.paint("arms_skin_" + letter, h, SKIN[letter])
    w = cloth.Worn(h, fresh)
    WEAR[letter](w)
    w.write("arms_worn_" + letter)


def moving(letter):
    """The strap, the ropes and all clips of make/arms_moves.py and make/arms_falls.py on to the finished arms: work/scanned/arms_<letter>.glb has them afterwards. The ropes
    and the strap keep their shared materials, which make/hands.py gives a surface. The arms without them are kept in work/arms/, so it can be done again."""
    import arms_falls
    import arms_moves
    import night
    file, still = kit.DRESSED / (kit.named("arms", letter) + ".glb"), kit.WORK / "arms" / ("arms_%s_finished_plain.glb" % letter)
    if not night.clips(kit.named("arms", letter)):                            # fresh from tools/dress.py
        still.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, still)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home = bpy.data.collections.new(kit.named("arms", letter))
    bpy.context.scene.collection.children.link(home)
    for item in kit._import(still):
        for old in list(item.users_collection):
            old.objects.unlink(item)
        home.objects.link(item)
    rig = next(o for o in home.objects if o.type == "ARMATURE")
    for bone in rig.pose.bones:
        bone.custom_shape = None
    arms_moves.moves(rig)
    arms_falls.moves(rig)
    bpy.ops.object.select_all(action="DESELECT")
    for item in home.objects:
        item.select_set(True)
    new = file.with_name("_new_" + file.name)
    bpy.ops.export_scene.gltf(filepath=str(new), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials="EXPORT", export_extras=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                              export_anim_slide_to_zero=True, export_skins=True, export_influence_nb=4, export_all_influences=False, export_def_bones=True, export_leaf_bone=False)
    new.replace(file)
    print("clips: %s, %d of them, %d bones, %.1f MB" % (file, len(bpy.data.actions), len(rig.data.bones), file.stat().st_size / 1e6))


THIN = 0.24                                                         # at this the shader draws a full stroke about two and a half picture points thick, and a weak one truly thin: at 1 all came out as thick as it allows, with blunt ends


def inked(letter):
    """Lays the strokes of make/arms_skin.py (and those in the sleeves' creases) into the finished arms: work/scanned/arms_lines.exr, which the shader of the ink reads live.
    tools/dress.py has only one kind of line, a grain, and skin must have none of that. Which texel belongs to which place of the skin is read from the two layouts that
    every finished model carries: "UVMap" (its own sheet) and "metres" (that of make/arms_skin.py)."""
    import arms_base
    name = kit.named("arms", letter)
    still = kit.WORK / "arms" / ("arms_%s_finished_plain.glb" % letter)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body = max((o for o in kit._import(still) if o.type == "MESH"), key=lambda o: len(o.data.polygons))
    mesh = body.data
    mesh.calc_loop_triangles()
    loops = np.array([t.loops for t in mesh.loop_triangles])
    layer = lambda k: (lambda a: (mesh.uv_layers[k].data.foreach_get("uv", a), a.reshape(-1, 2))[1])(np.empty(len(mesh.loops) * 2, dtype=np.float32))[loops]
    atlas, metres = layer(0), layer(1)
    file = kit.DRESSED / (name + "_lines.exr")
    old = bpy.data.images.load(str(file))
    old.colorspace_settings.name = "Non-Color"
    wide, tall = old.size
    lines = np.empty(wide * tall * 4, dtype=np.float32)
    old.pixels.foreach_get(lines)
    lines = lines.reshape(tall, wide, 4)[..., :3]
    if wide < bpy.data.images.load(str(kit.DRESSED / (name + "_colour.png"))).size[0]:      # a stroke is thinner than a grain: as fine as the colours
        lines, wide, tall = np.repeat(np.repeat(lines, 2, 0), 2, 1), wide * 2, tall * 2
    fields = [np.load(kit.WORK / "bases" / ("arms_%s_%s" % (what, letter)) / "textures" / "ink.npy") for what in ("skin", "worn")]
    side, dense = arms_skin.SIDE, arms_skin.DENSE
    spots = atlas * np.array([wide, tall]) - 0.5
    middle = np.round(spots.mean(1)).astype(int)
    worn = np.abs(np.abs(lines[middle[:, 1].clip(0, tall - 1), middle[:, 0].clip(0, wide - 1), 1]) - photo.SIZES["scan_arms_worn_" + letter]) < 5e-4
    made = 0
    for k, (a, b, c) in enumerate(spots):
        (x0, y0), (x1, y1) = np.floor(spots[k].min(0)).astype(int) - 1, np.ceil(spots[k].max(0)).astype(int) + 2
        x, y = np.meshgrid(np.arange(max(x0, 0), min(x1, wide)), np.arange(max(y0, 0), min(y1, tall)))
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9 or not x.size:
            continue
        p, q = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / area, ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / area
        hit = (p > -0.05) & (q > -0.05) & (p + q < 1.05)
        x, y, p, q = x[hit], y[hit], p[hit], q[hit]
        at = (np.outer(p, metres[k, 0]) + np.outer(q, metres[k, 1]) + np.outer(1.0 - p - q, metres[k, 2])) * dense
        i, j = np.floor(at[:, 0]).astype(int) % side, np.floor(at[:, 1]).astype(int) % side
        got = fields[int(worn[k])][j, i]
        lines[y, x] = np.stack([got[:, 0], np.full(len(x), -0.0011), got[:, 1] * THIN], 1)
        made += (got[:, 1] > 0.05).sum()
    new = bpy.data.images.new("lines", wide, tall, alpha=False, float_buffer=True, is_data=True)
    new.pixels.foreach_set(np.dstack([lines, np.ones((tall, wide), dtype=np.float32)]).ravel())
    kept = bpy.context.scene.render.image_settings
    kept.file_format, kept.color_mode, kept.color_depth, kept.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"
    out = file.with_name("_new_" + file.name)
    new.save_render(str(out), scene=bpy.context.scene)
    out.replace(file)
    print("inked: %s, %d x %d, %.1f %% of it under strokes, %d of %d triangles cloth, %.1f MB" % (file, wide, tall, 100.0 * made / (wide * tall), worn.sum(), len(worn), file.stat().st_size / 1e6))


def finish(letter, fresh=False, clips=False):
    _body, rig = model(letter, fresh)
    if clips:                                                       # all of them (make/arms_moves.py, then make/arms_falls.py): for the idea that is picked
        import arms_falls
        import arms_moves
        arms_moves.moves(rig)
        arms_falls.moves(rig)
    kit.export(kit.named("arms", letter))
    return kit.check(kit.named("arms", letter))


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [w for w in words if w not in WEAR and w not in ("fresh", "clips") and w not in [what + letter for what in ("skin:", "clips:", "ink:") for letter in WEAR]]
    if unknown:
        sys.exit("look_arms.py: what is %s?" % ", ".join(unknown))
    for word in words:
        if word.startswith("skin:"):
            photographs(word[5:], "fresh" in words)
        if word.startswith("clips:"):
            moving(word[6:])
            inked(word[6:])
        if word.startswith("ink:"):
            inked(word[4:])
    good = [finish(letter, "fresh" in words, "clips" in words) for letter in words if letter in WEAR]
    sys.exit(0 if all(good) else 1)
