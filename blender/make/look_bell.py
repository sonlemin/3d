"""look_bell: the warden's own bell, three ideas, each after real ones that somebody photographed.

    python3 <folder>/make/look_bell.py get                 the photographs of bronze (the Metropolitan Museum, CC0), into work/photos/bell_bronze_met/
    python3 <folder>/tools/photo.py get;  python3 <folder>/tools/base.py get modular_wooden_pier:2k moon_rock_02:1k moon_rock_05:1k moon_rock_06:1k rock_07:1k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_bell.py -- bell_a bell_b bell_c
    ... -- bronze oak              paints the two pictures of its own anew (else they are painted when they are missing)
    ... -- reckon                  prints how each pull goes, and where the hand is at every frame

bell_a  A FORKED TRUNK at the edge of the paving, the bell between its two arms, swung by a lever. After the bell post of Lavice in Moravia
        (https://commons.wikimedia.org/wiki/File:Lavice_zvonicka.jpg, JiriMatejicek, CC BY-SA 3.0, looked at only): the cracked trunk, the sawn-out fork,
        the arched headstock with its three straps, the small roof. There a chain hangs from the lever, here a rope, and on the right.
bell_b  A WALL BELL on the gate's left pier, on a forged bracket. After the one at St. Helena near Neumarkt
        (https://commons.wikimedia.org/wiki/File:St._Helena_NM_098.jpg, DALIBRI, CC BY-SA 4.0, looked at only): both ends of the bar bent into the wall,
        scrolls, ribs keyed with wedges, a spring on the axle, the lever through the yoke. The green metal and the pear-shaped grip are those of
        https://commons.wikimedia.org/wiki/File:Tarnished_Bell_Stone_Wall_2000px.jpg (Derek Ramsey, GFDL 1.2, looked at only).
bell_c  A BELL WALL of dry stone, one arch and one bell that hangs still; the rope pulls its clapper. After the campanario of San Antonio de Pala
        (https://commons.wikimedia.org/wiki/File:Bell_tower,_or_campanario,_at_Mission_Assistencia_of_San_Antonio_at_Pala,_ca.1888-1903_(CHS-729).jpg),
        the bell of Santa Barbara (.../File:Mission_Santa_Barbara_bell,_1904_(CHS-1562).jpg), the rawhide on the beam at Pala
        (.../File:Mission_Bell,_San_Antonio_de_Pala,_pre-1913.jpg) and the clapper's rope at San Diego
        (.../File:Two_old_San_Diego_Mission_bells_hanging_in_a_wooden_timber_frame,_ca.1880-1903_(CHS-1627).jpg). All four public domain.

Each is one mesh on one armature. The clip `pull` is reckoned, not drawn: a hand that draws the rope down 35 cm from 0.12 s to 0.50 s and lets it rise
until 0.95 s, a rope that can only pull, the bell as a heavy pendulum on dry pins, the clapper as a second one inside it. It strikes once, at 0.45 s.
The bone `hold` is where the hand has the rope. No writing, no cross, no name on any bell: rings, and what hands and the clapper have worn.

Local axes: the front, where the warden stands, is -y; his right hand is at +x; the origin lies on the ground under the bell.
"""
import itertools
import json
import math
import pathlib
import random
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "tools"), str(HERE)]
MUSEUM = "https://images.metmuseum.org/CRDImages/"                # Monastery Bell 89.4.1466, Yoke Bell 1986.232.1, Elijah in the Fiery Chariot 17.190.1405 (its back): all CC0
SEEN = {"dark": "mi/original/DP210445.jpg", "green": "as/original/DP-46345-003.jpg", "rubbed": "es/original/ES562.jpg"}
METAL = HERE.parent / "work" / "photos" / "bell_bronze_met"


def get():
    METAL.mkdir(parents=True, exist_ok=True)
    for place in SEEN.values():
        file = METAL / place.split("/")[-1]
        if not file.exists():
            file.write_bytes(urllib.request.urlopen(urllib.request.Request(MUSEUM + place, headers={"User-Agent": "model-reference-fetcher/1.0"}), timeout=180).read())
        print("%-22s %.1f MB" % (file.name, file.stat().st_size / 1e6))


if __name__ == "__main__" and sys.argv[1:2] == ["get"]:
    get()
    sys.exit()

import base
import bmesh
import boards
import bpy
import kit
import numpy as np
import photo
import real_traps
import shape
import surface
from mathutils import Matrix, Vector

# ------------------------------------------------------------------------------------------------ the three bells
# Outside from the lip up to the middle of the crown, inside from the lip up: (how far from the middle, how high), in lip widths. `rings`: cast rings that stand out
# (how high, how wide, how far out: metres); `lines`: finer ones, only in the picture. Measured on the photographs named above.
BELLS = {
    "a": {"wide": 0.340, "outer": [(0.478, 0.000), (0.500, 0.022), (0.487, 0.055), (0.452, 0.098), (0.404, 0.155), (0.356, 0.225), (0.312, 0.320), (0.281, 0.430), (0.262, 0.545), (0.252, 0.640),
                                   (0.243, 0.690), (0.216, 0.738), (0.168, 0.766), (0.110, 0.776), (0.0, 0.778)],
          "inner": [(0.455, 0.004), (0.418, 0.050), (0.372, 0.115), (0.325, 0.200), (0.281, 0.310), (0.248, 0.430), (0.226, 0.600), (0.185, 0.715), (0.0, 0.742)],
          "rings": [(0.128, 0.011, 0.0030), (0.655, 0.012, 0.0032)], "lines": [(0.040, 0.004), (0.150, 0.004), (0.168, 0.003), (0.560, 0.004), (0.580, 0.003), (0.700, 0.004)],
          "dark": (0.090, 0.066, 0.034), "moss": 0.46, "fresh": (0.56, 0.38, 0.155), "struck": {0.5: 1.0, 0.0: 0.45}},
    "b": {"wide": 0.280, "outer": [(0.480, 0.000), (0.500, 0.020), (0.492, 0.045), (0.446, 0.085), (0.398, 0.140), (0.362, 0.210), (0.338, 0.300), (0.320, 0.420), (0.309, 0.540), (0.302, 0.625),
                                   (0.290, 0.680), (0.258, 0.728), (0.200, 0.752), (0.120, 0.760), (0.0, 0.762)],
          "inner": [(0.458, 0.004), (0.415, 0.048), (0.366, 0.110), (0.332, 0.190), (0.305, 0.300), (0.285, 0.430), (0.268, 0.600), (0.220, 0.700), (0.0, 0.724)],
          "rings": [(0.112, 0.009, 0.0025), (0.610, 0.009, 0.0025)], "lines": [(0.030, 0.003), (0.128, 0.003), (0.143, 0.003), (0.520, 0.003), (0.535, 0.003), (0.655, 0.003), (0.670, 0.003)],
          "dark": (0.072, 0.066, 0.046), "moss": 0.78, "fresh": (0.50, 0.36, 0.17), "struck": {0.75: 1.0, 0.25: 0.5}},
    "c": {"wide": 0.440, "outer": [(0.480, 0.000), (0.500, 0.020), (0.490, 0.055), (0.462, 0.100), (0.424, 0.155), (0.386, 0.230), (0.348, 0.330), (0.320, 0.440), (0.302, 0.560), (0.293, 0.660),
                                   (0.283, 0.722), (0.250, 0.772), (0.190, 0.798), (0.120, 0.808), (0.0, 0.810)],
          "inner": [(0.458, 0.004), (0.416, 0.052), (0.374, 0.120), (0.336, 0.210), (0.302, 0.330), (0.276, 0.450), (0.258, 0.640), (0.212, 0.745), (0.0, 0.772)],
          "rings": [(0.130, 0.014, 0.0038), (0.610, 0.013, 0.0035), (0.700, 0.011, 0.0030)], "lines": [(0.040, 0.005), (0.158, 0.004), (0.176, 0.003), (0.560, 0.004), (0.580, 0.003), (0.655, 0.004)],
          "dark": (0.052, 0.041, 0.028), "moss": 0.36, "fresh": (0.50, 0.34, 0.15), "struck": {0.647: 1.0, 0.70: 0.35}},
}
WIDE, SIZE = 1.90, 2048                                          # the bronze's picture: metres and points to a side
ROWS = {}                                                        # {piece: (u from, v from, how wide, how high)} in it, in metres
CLAP = {"a": (0.216, 0.027, 0.085), "b": (0.164, 0.025, 0.062), "c": (0.296, 0.036, 0.175)}      # the clappers: from the pin to the middle of the ball, half the ball, the tail below it
PIN = 0.020                                                      # so far below the inside of the crown hangs the clapper's pin


def run(line):
    return np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(line), axis=0).T))])


def outer(key):
    """The outside of a bell with its cast rings, in metres: [(from the middle, height)], from the lip up."""
    about = BELLS[key]
    line = [(r * about["wide"], z * about["wide"]) for r, z in about["outer"]]
    for high, wide, out in about["rings"]:
        z = high * about["wide"]
        k = next(i for i in range(1, len(line)) if line[i][1] > z)
        (r0, z0), (r1, z1) = line[k - 1], line[k]
        long = math.hypot(r1 - r0, z1 - z0)
        way, off = ((r1 - r0) / long, (z1 - z0) / long), ((z1 - z0) / long, (r0 - r1) / long)
        share = (z - z0) / (z1 - z0)
        spot = (r0 + (r1 - r0) * share, z)
        put = lambda along, up: (spot[0] + way[0] * along + off[0] * up, spot[1] + way[1] * along + off[1] * up)
        line[k:k] = [put(-wide / 2, 0.0), put(-wide / 5, out), put(wide / 5, out), put(wide / 2, 0.0)]
    return [p for k, p in enumerate(line) if k == 0 or math.hypot(p[0] - line[k - 1][0], p[1] - line[k - 1][1]) > 0.0015]


def inner(key):
    """The inside, from the outer edge of the lip on."""
    return [(r * BELLS[key]["wide"], z * BELLS[key]["wide"]) for r, z in [BELLS[key]["outer"][0]] + BELLS[key]["inner"]]


def rows():
    """Where each piece lies in the bronze's picture."""
    if ROWS:
        return ROWS
    high = 0.004
    for key in "cab":                                            # the outsides, one over the other, each once round
        ROWS["out_" + key] = (0.0, high, math.pi * BELLS[key]["wide"], run(outer(key))[-1])
        high += ROWS["out_" + key][3] + 0.010
    across = 0.0
    for key in "cab":                                            # the insides at half the width: nobody comes near them
        ROWS["in_" + key] = (across, high, math.pi * BELLS[key]["wide"] / 2.0, run(inner(key))[-1])
        across += ROWS["in_" + key][2] + 0.012
    beside = ROWS["out_b"]
    for k, key in enumerate("cab"):                              # the clappers and the crown, beside the smallest bell
        ROWS["clap_" + key] = (beside[2] + 0.02 + 0.265 * k, beside[1], 0.250, beside[3])
    ROWS["crown"] = (ROWS["out_a"][2] + 0.02, ROWS["out_a"][1], WIDE - ROWS["out_a"][2] - 0.03, ROWS["out_a"][3])
    return ROWS


# ------------------------------------------------------------------------------------------------ pictures of my own, out of photographs
def linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def display(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def _chance(i, j, k, seed):
    n = i * 374761393 + j * 668265263 + k * 1440662683 + seed * 144269
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) % 1000003) / 1000003.0


def cloud(p, seed, sizes=(1.0,), turned=True):
    """Soft blotches in space, 0 to 1, one to a unit; several `sizes` lie over each other, the first the strongest. On a cylinder they close by themselves.
    `turned`: along no axis, so that no eye finds the lattice."""
    out, whole = np.zeros(p.shape[:-1], np.float32), 0.0
    for k, size in enumerate(sizes):
        q = p / size
        if turned:
            way, _r = np.linalg.qr(np.random.default_rng(seed * 31 + k).normal(size=(3, 3)))
            q = q @ way.astype(np.float32) + 17.3 * k
        low = np.floor(q).astype(np.int64)
        f = (q - low).astype(np.float32)
        f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0)
        value = 0.0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    value = value + _chance(low[..., 0] + a, low[..., 1] + b, low[..., 2] + c, seed + 7 * k) * np.abs(1 - a - f[..., 0]) * np.abs(1 - b - f[..., 1]) * np.abs(1 - c - f[..., 2])
        share = 0.5 ** k
        out, whole = out + share * value.astype(np.float32), whole + share
    out /= whole
    return np.clip(0.5 + (out - 0.5) * (1.0 + 0.35 * len(sizes)), 0.0, 1.0)


def strewn(picture, x, y, long, cell, seed, wrap=0.0, tall=None, lean=None):
    """A photograph that is `long` metres wide, laid at x, y (metres) in patches of about `cell` (and `tall` in y), each cut out elsewhere and turned another way:
    no repeat, no mirror. `wrap`: x closes after so many metres. `lean`: wood: its grain runs along y in the photograph and here, but for so many radians."""
    high, wide = picture.shape[:2]
    many = max(3, round(wrap / cell)) if wrap else 0
    size, tall = wrap / many if wrap else cell, tall or cell
    a, b = x / size, y / tall
    ia, ib = np.floor(a).astype(np.int64), np.floor(b).astype(np.int64)
    total, weight = 0.0, 0.0
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            i, j = ia + da, ib + db
            key = i % many if many else i
            put = lambda k: _chance(key, j, np.int64(k), seed).astype(np.float32)
            dx, dy = (a - i - 0.5 - 0.7 * (put(1) - 0.5)) * size, (b - j - 0.5 - 0.7 * (put(2) - 0.5)) * tall
            much = np.clip(1.0 - ((dx / cell) ** 2 + (dy / tall) ** 2) / 1.15 ** 2, 0.0, 1.0) ** 5 + 1e-7
            turn = put(3) * math.tau if lean is None else (2.0 * put(3) - 1.0) * lean + math.pi * (put(6) > 0.5)
            u = (dx * np.cos(turn) - dy * np.sin(turn)) / long + 0.18 + 0.64 * put(4)
            v = (dx * np.sin(turn) + dy * np.cos(turn)) / (long * high / wide) + 0.18 + 0.64 * put(5)
            seen = laid(picture, u, v, lean is not None)
            total, weight = total + seen * (much[..., None] if seen.ndim > 2 else much), weight + much
    return (total / (weight[..., None] if picture.ndim > 2 else weight)).astype(np.float32)


def step(low, high, x):
    t = np.clip((x - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def soften(picture, wide):
    """Three box means one after the other: as good as a round one."""
    out = picture.astype(np.float64)
    for _k in range(3):
        for axis in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[axis] = (wide + 1, wide)
            total = np.cumsum(np.pad(out, pad, mode="reflect"), axis=axis)
            take = lambda a, b: total[tuple(slice(a, b) if k == axis else slice(None) for k in range(out.ndim))]
            out = (take(2 * wide + 1, None) - take(None, -2 * wide - 1)) / (2 * wide + 1)
    return out.astype(np.float32)


def fold(x):
    return np.abs((x % 2.0) - 1.0)


def laid(picture, x, y, closed=False):
    """A photograph at x, y (0 to 1 is all of it), there and back again, so that it always meets itself. `closed`: it was made to meet itself: over and over."""
    high, wide = picture.shape[:2]
    px, py = ((x % 1.0) * wide, (y % 1.0) * high) if closed else (fold(x) * (wide - 1.001), fold(y) * (high - 1.001))
    ix, iy = px.astype(int) % wide, py.astype(int) % high
    fx, fy = px - np.floor(px), py - np.floor(py)
    if picture.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    jx, jy = (ix + 1) % wide, (iy + 1) % high
    return ((picture[iy, ix] * (1 - fx) + picture[iy, jx] * fx) * (1 - fy) + (picture[jy, ix] * (1 - fx) + picture[jy, jx] * fx) * fy).astype(np.float32)


def shrunk(picture, times):
    high, wide = (n // times * times for n in picture.shape[:2])
    return picture[:high, :wide].reshape(high // times, times, wide // times, times, -1).mean((1, 3)).astype(np.float32)


def write(called, colour, high, rough, metal, metres, more=None):
    """work/bases/<called>/: the colour, the slopes of the height `high` (metres), roughness and metal. Row 0 is v = 0."""
    folder, size = base.HERE / called, colour.shape[0]
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    down, right = np.gradient(high, metres / size)
    if more is not None:
        right, down = right + more[0], down + more[1]
    long = np.sqrt(right * right + down * down + 1.0)
    normal = np.stack([-right / long, -down / long, 1.0 / long], -1) * 0.5 + 0.5
    arm = np.stack([np.ones_like(rough), np.clip(rough, 0.05, 1.0), np.clip(metal, 0.0, 1.0)], -1)
    for name, picture in (("colour", display(np.clip(colour, 0.0, 1.0))), ("normal", normal), ("arm", arm)):
        image = bpy.data.images.new("own " + name, size, size, alpha=False)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(np.dstack([picture, np.ones((size, size))]).astype(np.float32).ravel())
        image.filepath_raw, image.file_format = str(folder / "textures" / (name + ".png")), "PNG"
        image.save()
        bpy.data.images.remove(image)
    (folder / "photographs.json").write_text(json.dumps({called: {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
    print("painted: %s, mean colour %s" % (folder, display(colour.reshape(-1, 3).mean(0)).round(2)))


def bronze():
    """work/bases/bell_bronze/: old bronze from photographs. The dark skin with its scars is the back of a medal of about 1520, the green that of a Chinese bell
    three thousand years old, the fine marks those of a Burmese bell of 1879. Where they lie follows from what these bells went through: rain runs from ring to
    ring and leaves green in each hollow; the clapper, the hand that stills the lip, and sleeves keep the metal bright."""
    if not all((METAL / p.split("/")[-1]).exists() for p in SEEN.values()):
        get()
    whole = {k: linear(photo.read(METAL / p.split("/")[-1])).astype(np.float32) for k, p in SEEN.items()}
    skin = shrunk(whole["dark"][2950:3180, 1150:1950], 2)         # the smooth belt between the rings: no writing there
    skin = skin / np.maximum(soften(skin, 20), 1e-4)
    moss = shrunk(whole["green"][2560:3420, 1210:1730], 2)
    moss = moss / soften(moss.mean(-1), 60)[..., None]
    tone = moss.reshape(-1, 3).mean(0)
    moss = moss / tone.mean()
    moss = moss.mean(-1, keepdims=True) + (moss - moss.mean(-1, keepdims=True)) * 0.72       # not so blue
    scar = whole["rubbed"][150:460, 150:520]                      # the medal's back: 23.5 cm are 510 points
    scar = scar / np.maximum(soften(scar.mean(-1), 34), 1e-4)[..., None]
    calm = scar[150:, :]                                          # its lower part; strewn about, the scratches may only just be seen
    calm = np.where(calm > 1.12, 1.12 + 0.22 * (calm - 1.12), calm)
    colour, high = np.zeros((SIZE, SIZE, 3), np.float32), np.zeros((SIZE, SIZE), np.float32)
    rough, metal = np.full((SIZE, SIZE), 0.6, np.float32), np.full((SIZE, SIZE), 0.3, np.float32)
    colour[:] = (0.05, 0.04, 0.03)
    dot = WIDE / SIZE

    def paint(piece, seed, key, kind):
        u0, v0, long, tall = rows()[piece]
        a, b, c, d = (int(round(x / dot)) for x in (u0, v0, u0 + long, v0 + tall))
        b, d = max(0, b - 3), min(SIZE, d + 4)
        v, u = np.meshgrid((np.arange(b, d, dtype=np.float32) + 0.5) * dot - v0, (np.arange(a, c, dtype=np.float32) + 0.5) * dot - u0, indexing="ij")
        round_, about = (1.0 - u / long if kind == "in" else u / long), BELLS[key]      # the inside is seen from the inside
        full = math.pi * about["wide"]                           # metres once round, at the lip
        x = round_ * full
        angle_ = round_ * math.tau
        place3 = np.stack([full / math.tau * np.cos(angle_), full / math.tau * np.sin(angle_), v], -1).astype(np.float32)
        blots = lambda size, s, *more: cloud(place3, seed + s, (size, *(size * m for m in more or (0.45, 0.2))))
        away = lambda angle: ((round_ - angle + 0.5) % 1.0 - 0.5) * full       # metres round to that place
        blot, fine, dust = blots(0.075, 1), blots(0.020, 2), blots(0.0045, 3, 0.5)
        ground = 0.72 * strewn(calm, x, v, 0.170, 0.050, seed, full) + 0.28 * strewn(skin, x, v, 0.115, 0.045, seed + 5, full)
        green = strewn(moss, x, v, 0.110, 0.034, seed + 9, full)
        hair = 0.5 + 0.35 * (cloud(np.stack([place3[..., 0] / 0.0012, place3[..., 1] / 0.0012, v / 0.030], -1), seed + 21, (1.0, 0.5), False) - 0.5) \
            + 0.45 * (cloud(np.stack([place3[..., 0] / 0.030, place3[..., 1] / 0.030, v / 0.0012], -1), seed + 22, (1.0, 0.5), False) - 0.5) + 0.5 * (dust - 0.5)     # rubbed this way and that
        h = 0.00034 * (blots(0.026, 4) - 0.5) + 0.00018 * (dust - 0.5)
        wet, crest, cover, bright = (np.zeros_like(u) for _k in range(4))
        if kind == "out":
            line = outer(key)
            way, z = run(line), np.array([p[1] for p in line])
            place = lambda height: float(np.interp(height * about["wide"], z, way))
            for height, wide in about["lines"]:                  # the fine rings, turned into the core with a board
                far = np.abs(v - place(height)) / (wide / 2.0)
                bump = np.where(far < 1.0, 0.5 + 0.5 * np.cos(math.pi * np.minimum(far, 1.0)), 0.0)
                h, crest = h + 0.0011 * bump, np.maximum(crest, 0.55 * bump)
                wet = np.maximum(wet, 0.60 * np.exp(-np.maximum(0.0, far - 0.9) * 1.6))
            for height, wide, out in about["rings"]:
                gone = v - place(height)
                crest = np.maximum(crest, step(0.62, 0.30, np.abs(gone) / wide))
                wet = np.maximum(wet, np.exp(-np.maximum(0.0, np.abs(gone) - wide * 0.45) / 0.0042) * (np.abs(gone) > wide * 0.36))
                below = np.maximum(0.0, -gone)
                tear = cloud(np.stack([place3[..., 0] / 0.0075, place3[..., 1] / 0.0075, v / 0.60], -1), seed + 11 + int(height * 100), (1.0, 0.45), False)
                far = 0.025 + 0.12 * cloud(np.stack([place3[..., 0] / 0.020, place3[..., 1] / 0.020, 0.0 * v], -1), seed + 12, (1.0,), False)
                wet = np.maximum(wet, 0.80 * step(0.56, 0.80, tear) * step(0.002, 0.010, below) * np.exp(-below / far))      # where the rain ran on from it
            wet = np.maximum(wet, 0.80 * step(place(0.71), place(0.765), v))                                          # on top the water stands
            rain = 0.5 + 0.5 * np.cos((round_ - 0.16) * math.tau)                                                    # the side the weather comes from
            much = about["moss"]
            patch = step(0.80 - 0.42 * much * (0.7 + 0.6 * rain), 0.98 - 0.40 * much, 0.66 * blot + 0.34 * fine)
            cover = np.clip(np.maximum(patch * (0.30 + 0.75 * much), wet * (0.62 + 0.40 * much)) * (0.40 + 1.0 * fine), 0.0, 1.0)
            lip = step(0.016, 0.004, v + 0.011 * (fine - 0.5) + 0.004 * (dust - 0.5))
            palm = step(1.05, 0.40, np.hypot(away(0.5) / 0.070, (v - 0.046) / 0.036) + 0.8 * (fine - 0.5) + 0.35 * (blot - 0.5))      # here a hand stills it
            sleeve = 0.34 * step(1.0, 0.2, np.hypot(away(0.5) / 0.15, (v - 0.09) / 0.09) + 0.9 * (blot - 0.5) + 0.5 * (fine - 0.5))
            bright = np.maximum.reduce([0.88 * lip, 0.90 * palm, sleeve, 0.40 * crest * (0.45 + 0.75 * fine)])
            for k in range(6):                                   # chips on the lip's edge
                chip = step(1.0, 0.5, np.hypot(away((0.137 * k + 0.071 * seed) % 1.0) / (0.004 + 0.002 * (k % 3)), v / 0.006))
                h, bright = h - 0.0013 * chip, np.maximum(bright, 0.8 * chip)
            # the long scratches of the medal, once, beside where the hand lies: a lantern's ring, a buckle
            near = away(0.5 + 0.055 / full)
            px, py = 0.5 + near / 0.170, 0.62 - (v - 0.080) / 0.143
            inside = step(0.0, 0.12, np.minimum.reduce([px, 1 - px, py, 1 - py]))
            seen = laid(scar, np.clip(px, 0, 1), np.clip(py, 0, 1))
            ground = ground * (1 - inside[..., None]) + seen * inside[..., None]
            bright = np.maximum(bright, 0.75 * inside * step(1.7, 3.0, seen[..., 0]))
        elif kind == "in":
            cover = np.clip(step(0.50, 0.90, 0.60 * blot + 0.40 * fine) * 0.55 * about["moss"] + 0.06, 0.0, 1.0)
            bright = 0.60 * step(0.014, 0.003, v + 0.010 * (fine - 0.5))
            for angle, much in about["struck"].items():
                spot = np.hypot(away(angle) / 0.036, (v - 0.145 * about["wide"]) / 0.022) + 0.55 * (fine - 0.5) + 0.2 * (dust - 0.5)
                bright = np.maximum(bright, much * step(1.0, 0.45, spot))
                h = h - 0.0010 * step(1.1, 0.4, spot)
        elif kind == "crown":
            cover = np.clip(step(0.52, 0.86, 0.6 * blot + 0.4 * fine) * 0.55, 0.0, 1.0)
            bright = 0.22 * step(0.60, 0.85, fine)
        cover = cover * (1.0 - bright)
        base_ = np.float32(about["dark"]) * np.clip(ground, 0.25, 3.0) ** 1.10 * (0.66 + 0.68 * blot)[..., None]
        green = np.clip(green, 0.2, 2.2) * 0.092 * (0.72 + 0.56 * fine)[..., None]
        shine = np.float32(about["fresh"]) * np.clip(ground.mean(-1, keepdims=True), 0.55, 1.35) ** 0.8 * (0.62 + 0.60 * hair)[..., None]
        base_ = base_ * (1 - cover[..., None]) + green * cover[..., None]
        base_ = base_ * (1 - bright[..., None]) + shine * bright[..., None]
        h = h + cover * (0.00050 * (np.clip(green.mean(-1) / 0.092, 0.3, 2.2) - 1.0) + 0.00020) - 0.00010 * bright * (hair - 0.5) + 0.00012 * (np.clip(ground.mean(-1), 0.5, 1.6) - 1.0)
        spot = np.s_[b:d, a:c]
        colour[spot], high[spot] = base_, h
        rough[spot] = (0.47 + 0.20 * (blot - 0.5)) * (1 - cover) + 0.92 * cover
        rough[spot] = rough[spot] * (1 - bright) + (0.26 + 0.14 * dust) * bright
        metal[spot] = (0.42 * (1 - cover)) * (1 - bright) + 0.95 * bright

    for k, key in enumerate("cab"):
        paint("out_" + key, 3 + 40 * k, key, "out")
        paint("in_" + key, 17 + 40 * k, key, "in")
    paint("crown", 71, "a", "crown")

    # the clappers: forged iron, black and rusty, ground bright where the ball meets the bell
    if not (base.HERE / "old_iron" / "photographs.json").exists():
        import hook
        hook.iron()
    files = base.photographs("old_iron")
    forged, dull = linear(photo.read(files["colour"])[::-1]).astype(np.float32), photo.read(files["arm"])[::-1]
    for k, key in enumerate("cab"):
        u0, v0, long, tall = rows()["clap_" + key]
        a, b, c, d = (int(round(x / dot)) for x in (u0, v0, u0 + long, v0 + tall))
        v, u = np.meshgrid((np.arange(b, d, dtype=np.float32) + 0.5) * dot - v0, (np.arange(a, c, dtype=np.float32) + 0.5) * dot - u0, indexing="ij")
        share, up = u / long, v / tall                            # once round; from the tail to the pin
        place3 = np.stack([long / math.tau * np.cos(share * math.tau), long / math.tau * np.sin(share * math.tau), v], -1).astype(np.float32)
        iron, arm = strewn(forged, u, v, 0.5, 0.06, 5 + k, long), strewn(dull, u, v, 0.5, 0.06, 5 + k, long)
        iron = iron.mean(-1, keepdims=True) + (iron - iron.mean(-1, keepdims=True)) * 0.70
        bright = np.zeros_like(u)
        for angle, much in BELLS[key]["struck"].items():
            far = np.hypot(((share - angle + 0.5) % 1.0 - 0.5) * long / 0.034, (up - ball_at(key)) * tall / 0.024)
            bright = np.maximum(bright, much * step(1.0, 0.45, far + 0.6 * (cloud(place3, 9 + k, (0.014, 0.006)) - 0.5)))
        spot = np.s_[b:d, a:c]
        hair = cloud(np.stack([place3[..., 0] / 0.0012, place3[..., 1] / 0.0012, v / 0.02], -1), 6, (1.0,), False)
        colour[spot] = iron * 0.62 * (1 - bright[..., None]) + np.float32((0.40, 0.38, 0.35)) * bright[..., None] * (0.7 + 0.5 * hair)[..., None]
        rough[spot], metal[spot] = arm[..., 1] * (1 - bright) + 0.30 * bright, 0.35 * (1 - bright) + 0.95 * bright
        high[spot] = 0.0006 * (cloud(place3, 7 + k, (0.012, 0.005)) - 0.5) - 0.0005 * bright
    write("bell_bronze", colour, high, rough, metal, WIDE)


def clapper_line(key):
    """The clapper from its tail up to its eye, standing on its pin at 0: [(half width, height)]."""
    long, ball, tail = CLAP[key]
    shaft = 0.30 * ball
    return [(0.0, -long - tail - 0.004), (shaft * 1.10, -long - tail), (shaft * 1.0, -long - tail * 0.72), (shaft * 1.0, -long - ball * 1.30), (ball * 0.70, -long - ball * 0.85), (ball, -long - ball * 0.22), (ball, -long + ball * 0.25),
            (ball * 0.72, -long + ball * 0.90), (shaft * 1.25, -long + ball * 1.75), (shaft, -long * 0.42), (shaft * 0.92, -0.028), (shaft * 0.9, -0.012), (0.0, -0.008)]


def pin(key):
    """How high over the lip the clapper hangs."""
    return inner(key)[-1][1] - PIN


def reach(key):
    """How far the clapper turns until it touches the bell (radians), and how high over the lip that is."""
    line, (long, ball, _tail) = inner(key), CLAP[key]
    r, z = [p[0] for p in line[1:]], [p[1] for p in line[1:]]
    low, high = 0.05, 1.3
    for _k in range(40):
        turn = (low + high) / 2.0
        up = pin(key) - long * math.cos(turn)
        room = next((r[k - 1] + (r[k] - r[k - 1]) * (up - z[k - 1]) / (z[k] - z[k - 1]) for k in range(1, len(z)) if z[k] >= up), r[-1])
        low, high = (turn, high) if long * math.sin(turn) + ball < room else (low, turn)
    return low, up


def ball_at(key):
    """Which share of the clapper's strip lies below the middle of its ball."""
    line = clapper_line(key)
    way = run(line)
    return float(np.interp(-CLAP[key][0], [z for _r, z in line], way) / way[-1])


# ------------------------------------------------------------------------------------------------ the forked trunk's oak
TALL, GIRTH, OAK = 2.46, 1.50, 2.54                               # how high the trunk stands; its girth in the picture; the picture's side: metres
ROUND = 1.05                                                     # the picture goes a little more than once round
# (height, left edge, right edge, half its depth, how square), read off the photograph of the post at Lavice
TRUNK = [(-0.05, -0.236, 0.156, 0.190, 2.1), (0.12, -0.226, 0.146, 0.182, 2.1), (0.40, -0.214, 0.138, 0.172, 2.2), (0.64, -0.218, 0.140, 0.170, 2.2), (0.85, -0.232, 0.148, 0.174, 2.2),
         (1.04, -0.282, 0.212, 0.188, 2.2), (1.15, -0.312, 0.262, 0.198, 2.2), (1.27, -0.324, 0.274, 0.196, 2.3), (1.39, -0.344, 0.304, 0.184, 2.4), (1.55, -0.356, 0.332, 0.166, 2.7),
         (1.74, -0.356, 0.346, 0.146, 3.0), (2.06, -0.353, 0.356, 0.122, 3.3), (2.30, -0.352, 0.370, 0.112, 3.4), (2.46, -0.351, 0.379, 0.106, 3.4)]
FORK = [(1.55, -0.180, 0.150), (1.74, -0.174, 0.166), (2.06, -0.184, 0.196), (2.30, -0.188, 0.218), (2.60, -0.184, 0.236)]      # what the saw took out: height, left, right


def along(table, z, column):
    """A smooth line through a table's column."""
    heights, values = np.array([row[0] for row in table]), np.array([row[column] for row in table])
    slope = np.gradient(values, heights)
    k = np.clip(np.searchsorted(heights, z) - 1, 0, len(heights) - 2)
    wide = heights[k + 1] - heights[k]
    t = np.clip((z - heights[k]) / wide, 0.0, 1.0)
    return (2 * t ** 3 - 3 * t * t + 1) * values[k] + (t ** 3 - 2 * t * t + t) * wide * slope[k] + (3 * t * t - 2 * t ** 3) * values[k + 1] + (t ** 3 - t * t) * wide * slope[k + 1]


_TURN = np.linspace(0.0, math.tau, 721)
_SHARE = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(0.30 * np.cos(_TURN)), np.diff(0.17 * np.sin(_TURN))))])
_SHARE /= _SHARE[-1]                                             # how far round the trunk an angle is


def grooves(z, share, splits=False):
    """How deep the surface of the trunk lies there, in metres: the splits that grew while it dried, the burr under the fork, knots. The form and the picture both take it from here."""
    luck, deep = np.random.default_rng(16), np.zeros(np.broadcast(z, share).shape, np.float32)
    for k in range(30):
        s0, foot, top = (k + luck.uniform(0.15, 0.85)) / 30.0, luck.uniform(-0.6, 0.9), luck.uniform(1.0, 1.75)
        if k % 6 == 0:
            top = luck.uniform(2.0, 2.6)                          # some run up into the prongs
        elif k % 6 == 3:
            foot, top = luck.uniform(1.15, 1.45), luck.uniform(2.15, 2.75)      # and others are only there
        wide, down = luck.uniform(0.0055, 0.0105) * (1.25 if k % 3 == 0 else 0.8), luck.uniform(0.014, 0.027) * (1.0 if k % 3 == 0 else 0.62)
        phase = luck.uniform(0, 9, 3)
        line = s0 + (0.010 * np.sin(2.1 * z + phase[0]) + 0.004 * np.sin(6.3 * z + phase[1]) + 0.0016 * np.sin(17.0 * z + phase[2])) / 1.0
        ends = step(foot, foot + 0.35, z) * step(top, top - 0.40, z)
        gone = np.abs((share - line + 0.5) % 1.0 - 0.5) * GIRTH
        room = wide * (0.55 + 0.45 * ends) * (0.75 + 0.35 * np.sin(4.0 * z + phase[1]))
        deep = deep - down * ends * np.clip(1.0 - gone / room, 0.0, 1.0) ** 0.7
        deep = deep + 0.0035 * ends * np.exp(-((gone - room * 1.7) / (0.9 * room)) ** 2)      # the edges of a split roll outwards
    if splits:
        return deep
    a = share * math.tau
    place = np.stack(np.broadcast_arrays(GIRTH / math.tau * np.cos(a), GIRTH / math.tau * np.sin(a), z), -1).astype(np.float32)
    burr = np.exp(-((z - 1.20) / 0.16) ** 2)                      # the swelling where the fork grew: knobbly
    deep = deep + 0.034 * burr * (cloud(place, 61, (0.10, 0.05)) - 0.5) + 0.014 * (cloud(place / np.array([1.0, 1.0, 3.0], np.float32), 62, (0.10,)) - 0.5)
    for height, where, wide in ((1.78, 0.955, 0.034), (0.92, 0.80, 0.030), (0.52, 0.66, 0.026), (1.34, 0.31, 0.036)):      # knots
        far = np.hypot((share - where) * GIRTH, (z - height) * 0.8) / wide
        deep = deep + 0.010 * np.exp(-(far - 1.0) ** 2 * 5.0) - 0.012 * np.exp(-(far * 1.9) ** 2)
    return deep


def oak():
    """work/bases/bell_oak/: weathered oak for the trunk, out of a photograph of split old wood with its measured height (Poly Haven, "Rough Wood", CC0,
    https://polyhaven.com/a/rough_wood). Across: 0 to 2.46 m of height. Up: once round the trunk, then what the saw laid bare: the two inner faces, end grain."""
    seen = HERE.parent / "work" / "photos" / "rough_wood"
    skin, high_ = linear(photo.read(seen / "colour.jpg")).astype(np.float32), photo.read(seen / "height.jpg")
    high_ = (high_.mean(-1) if high_.ndim > 2 else high_).astype(np.float32)
    for left, top, right, low, down in ((0.635, 0.020, 0.845, 0.095, 0.115), (0.315, 0.335, 0.445, 0.405, -0.105), (0.365, 0.885, 0.505, 0.950, -0.095)):
        for picture in (skin, high_):                             # an axe's notch and two cuts across: strewn, each would come back a dozen times
            high, wide = picture.shape[:2]
            y, x = np.mgrid[int(top * high):int(low * high), int(left * wide):int(right * wide)]
            share = np.minimum.reduce([x - left * wide, right * wide - x, y - top * high, low * high - y]) / (0.018 * wide)
            share = np.clip(share, 0.0, 1.0).astype(np.float32)
            share = share[..., None] if picture.ndim > 2 else share
            picture[y, x] = picture[y, x] * (1.0 - share) + picture[(y + int(down * high)) % high, x] * share
    even = soften(skin.mean(-1), 90)
    skin = skin / even[..., None] * even.mean()
    small = high_ - soften(high_, 26)                             # its fibres, without the great cleft
    dot = OAK / SIZE
    v, u = np.meshgrid((np.arange(SIZE, dtype=np.float32) + 0.5) * dot, (np.arange(SIZE, dtype=np.float32) + 0.5) * dot, indexing="ij")
    colour, high = np.zeros((SIZE, SIZE, 3), np.float32), np.zeros((SIZE, SIZE), np.float32)
    rough = np.full((SIZE, SIZE), 0.9, np.float32)
    # ------------------------------------------------------------------ once round, and a hand's breadth more, so that no piece of the form crosses an edge
    end = int(1.58 / dot)
    z, s = u[:end], (ROUND - v[:end] / GIRTH)                     # the grain lies along the picture, so round the trunk runs the other way
    a = s * math.tau
    place = np.stack([GIRTH / math.tau * np.cos(a), GIRTH / math.tau * np.sin(a), z], -1)
    wood = strewn(skin, (s % 1.0) * GIRTH, z, 0.60, 0.13, 5, GIRTH, 0.34, 0.05)
    fibre = strewn(small, (s % 1.0) * GIRTH, z, 0.60, 0.13, 5, GIRTH, 0.34, 0.05)
    deep = grooves(z, s % 1.0)
    blot, fine = cloud(place, 21, (0.16, 0.07, 0.03)), cloud(place, 22, (0.022, 0.009))
    under = step(2.10, 2.34, z + 0.10 * (blot - 0.5))             # the roof keeps the rain off: there the wood stays brown
    wet = step(0.95, 0.10, z + 0.45 * (blot - 0.5))               # splashed from the ground
    gray = wood.mean(-1, keepdims=True)
    wood = wood * (1 - under[..., None]) + (gray * np.float32((1.22, 0.86, 0.55)) * 0.86) * under[..., None]
    light = (0.98 + 0.34 * step(1.25, 1.75, z) * (1 - under) - 0.34 * wet) * (0.80 + 0.42 * blot)
    moss = step(0.56, 0.78, cloud(place, 23, (0.09, 0.03, 0.012))) * step(1.75, 1.15, z) * step(0.0, 0.25, z) * (0.35 + 0.65 * (0.5 + 0.5 * np.cos((s - 0.62) * math.tau)))
    wood = wood * light[..., None]
    wood = wood * (1 - 0.62 * moss[..., None]) + np.float32((0.080, 0.084, 0.040)) * (0.6 + 0.8 * fine[..., None]) * 0.62 * moss[..., None]
    shut = np.clip(-grooves(z, s % 1.0, True) / 0.015, 0.0, 1.0)
    wood = wood * (1.0 - 0.88 * shut ** 0.7)[..., None]
    hand_ = 0.55 * step(1.0, 0.3, np.hypot(((s - 0.79 + 0.5) % 1.0 - 0.5) * GIRTH / 0.11, (z - 1.16) / 0.17) + 0.8 * (fine - 0.5))      # where people lean on it while they pull
    wood = wood * (1 - 0.45 * hand_[..., None]) + np.float32((0.16, 0.115, 0.070)) * 0.45 * hand_[..., None]
    colour[:end], high[:end] = wood, 0.75 * deep + 0.0060 * fibre + 0.0010 * (fine - 0.5)
    rough[:end] = 0.92 - 0.30 * hand_ - 0.08 * under
    # ------------------------------------------------------------------ the inner faces of the prongs and the end grain
    rest_ = np.s_[end:]
    x, y = u[rest_], v[rest_]
    wood = strewn(skin, y + 7.0, x, 0.52, 0.16, 9, 0.0, 0.40, 0.03)
    fibre = strewn(small, y + 7.0, x, 0.52, 0.16, 9, 0.0, 0.40, 0.03)
    flat = np.stack([x, y, 0 * x], -1)
    blot, fine = cloud(flat, 31, (0.14, 0.06)), cloud(flat, 32, (0.012, 0.006))
    wood = (0.55 * wood + 0.45 * wood.mean(-1, keepdims=True) * np.float32((1.18, 0.90, 0.62))) * (0.62 + 0.36 * blot)[..., None]
    saw = 0.5 + 0.5 * np.sin(x * math.tau / 0.0135 + 5.0 * (blot - 0.5) + 14.0 * y)
    height = 0.0040 * fibre + 0.0007 * saw * step(0.35, 0.65, blot)
    ends = x > 1.96                                               # end grain: rings round a heart, splits that run to it
    cx, cy = 2.20, 1.86
    r, turn = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
    year = 0.5 + 0.5 * np.sin((r * (1.0 + 0.10 * np.sin(3 * turn + 1.0)) + 0.012 * (blot - 0.5)) * math.tau / 0.0085)
    ray = step(0.80, 0.97, cloud(np.stack([np.cos(turn) * 3.2, np.sin(turn) * 3.2, 0 * r], -1), 41, (0.35, 0.14)))
    grain = np.float32((0.125, 0.092, 0.060)) * (0.55 + 0.55 * year + 0.35 * (fine - 0.5))[..., None] * (1.0 - 0.72 * ray)[..., None]
    wood = np.where(ends[..., None], grain, wood)
    height = np.where(ends, 0.0012 * (year - 0.5) + 0.0016 * (fine - 0.5) - 0.0045 * ray, height)
    colour[rest_], high[rest_] = wood, height
    write("bell_oak", colour, high, rough, np.zeros((SIZE, SIZE), np.float32), OAK)


SALLY, TURN = 0.300, 0.150                                       # the wool's picture: metres to a side; so far once round the thick part of the grip


def sally():
    """work/bases/bell_sally/: the wool on a bell rope, where hands take it, as English ringers have it ("sally"): tufts of cream and red yarn, wound in bands. Looked at: Skipton,
    public domain, https://commons.wikimedia.org/wiki/File:Bell_ropes_in_Skipton.JPG ; East Barnet and St Botolph (CC BY-SA, only looked at). The pile is a real fleece."""
    folder = HERE.parent / "work" / "photos" / "curly_teddy_natural"
    if not (folder / "colour.jpg").exists():
        photo.fetch()
    size = 512
    skin, deep = (photo.read(folder / (n + ".jpg"))[::-1] for n in ("colour", "height"))
    skin, deep = linear(skin).astype(np.float32).mean(-1), deep.mean(-1)
    k = skin.shape[0] // size
    skin, deep = (a[:size * k, :size * k].reshape(size, k, size, k).mean((1, 3)) for a in (skin, deep))
    skin, deep = skin / skin.mean(), (deep - deep.min()) / (deep.max() - deep.min())
    v, u = np.meshgrid((np.arange(size, dtype=np.float32) + 0.5) / size * SALLY, (np.arange(size, dtype=np.float32) + 0.5) / size * SALLY, indexing="ij")
    ragged = 0.10 * (deep - 0.5) + 0.05 * np.sin(u * math.tau / 0.0300 + 2.0) * np.sin(v * math.tau / 0.0500)       # tufts of one colour stand into the other
    band = (u / TURN + v / 0.075 + ragged) % 1.0
    red = step(0.0, 0.05, band) * step(0.36, 0.31, band)
    grime = 0.5 + 0.5 * np.sin(u * math.tau / 0.150 + 1.0) * np.sin(v * math.tau / 0.300)
    cream, madder = np.float32((0.340, 0.285, 0.205)), np.float32((0.118, 0.034, 0.026))      # old wool: brighter, it shone like candy by lantern light
    colour = (cream * (1.0 - red[..., None]) + madder * red[..., None]) * np.clip(0.30 + 0.70 * skin ** 1.6, 0.18, 1.30)[..., None] * (0.70 + 0.30 * grime)[..., None]
    write("bell_sally", colour, 0.0042 * deep, np.full((size, size), 0.95), np.zeros((size, size)), SALLY)


# ------------------------------------------------------------------------------------------------ the pull, reckoned
G, STEP = 9.81, 1.0 / 4000.0
HAS, DOWN, FREE, DRAWN = 0.12, 0.50, 0.95, 0.35                  # the hand has the rope, is down, is up again (seconds); how far it draws it (metres)
OPEN = 0.84                                                      # from here on its fingers are loose: a rope on a lever runs up through them, as fast as the bell takes it
HOLD = 1.68                                                      # so high over the ground the hand takes the rope, on all three
FRAMES = 90


def hand(t):
    """How far the hand has drawn the rope down, in metres; None once it has let go. It takes up the bell's weight slowly and lets it carry the arm up again."""
    if t <= HAS:
        return 0.0
    if t < DOWN:
        u = ((t - HAS) / (DOWN - HAS)) ** 1.8
        return DRAWN * (3.0 * u * u - 2.0 * u ** 3)
    if t <= FREE:
        u = (t - DOWN) / (FREE - DOWN)
        return DRAWN * (2.0 * u ** 3 - 3.0 * u * u + 1.0)
    return None


def held(t):
    """The same for a rope on a lever: None from the moment the fingers open."""
    return hand(t) if t < OPEN else None


def rest(t):
    """The last part of the clip leads everything into the place where it began."""
    u = min(1.0, max(0.0, (t - 2.15) / 0.80))
    return 1.0 - u * u * (3.0 - 2.0 * u)


def swung(key, lever, up, axle, wave, clap_wet, clap_dry, wet, dry, spring=0.35, share=0.06, long=None):
    """A bell that a lever turns: [(its turn, the clapper's turn against it)] for every frame, positive when the lever's end goes down, and its blows.
    `lever`, `up`: how long and how steep (degrees); `axle`: its height over the lip; `wave`: how fast the bell swings by itself (1/s);
    `wet`, `dry`: what brakes it, with and without its speed."""
    up, below, clap = math.radians(up), axle - pin(key), CLAP[key][0]
    most, long = reach(key)[0], long or lever * math.sin(up) + axle
    tip = lambda a: (lever * math.cos(up - a), lever * math.sin(up - a))
    foot, end = tip(0.0)[0], tip(0.0)[1] - long

    def least(drawn):                                            # the bell cannot be turned less than the rope allows
        low, high = -1.0, 1.6
        for _k in range(26):
            a = (low + high) / 2.0
            y, z = tip(a)
            low, high = (a, high) if math.hypot(y - foot, z - end + drawn) > long else (low, a)
        return high
    turn = speed = ball = quick = 0.0
    was, frames, blows = least(0.0), [(0.0, 0.0)], []
    for n in range(int(FRAMES / 30.0 / STEP) + 1):
        t, before = (n + 1) * STEP, speed
        speed += -wave * wave * math.sin(turn) * STEP
        speed *= math.exp(-wet * STEP)
        speed -= math.copysign(min(abs(speed), dry * STEP), speed)
        new, drawn = turn + speed * STEP, held(t)
        if drawn is not None:
            now = least(drawn)
            if new < now:
                new, speed = now, (now - was) / STEP
            was = now
        push, turn = (speed - before) / STEP, new
        quick += (-(G / clap) * math.sin(ball) - (below / clap) * (push * math.cos(ball - turn) + speed * speed * math.sin(ball - turn))) * STEP
        gap = quick - speed
        quick = speed + math.copysign(max(0.0, abs(gap) * math.exp(-clap_wet * STEP) - clap_dry * STEP), gap)
        ball += quick * STEP
        for s in (1.0, -1.0):
            if (ball - turn) * s > most:
                ball, gap = turn + s * most, quick - speed
                if gap * s > 0:
                    if abs(gap) * clap > 0.03:
                        blows.append((round(t, 3), int(s), round(abs(gap) * clap, 2)))
                    quick, speed = speed - spring * gap, speed + share * (1 + spring) * gap
        if int(t * 30.0 + 1e-6) >= len(frames) and len(frames) <= FRAMES:
            frames.append((turn * rest(t), (ball - turn) * rest(t)))
    return frames, blows


def pulled(key, axle, ring, slack, wave, clap_wet, wet, dry, spring=0.30, share=0.05):
    """A bell that hangs still and whose clapper is drawn aside: the same list. `ring`: (how far beside the bell's middle, how high over the lip) the rope turns
    down; `slack`: how much of it hangs loose before the clapper follows."""
    clap, tail, most = CLAP[key][0], CLAP[key][0] + CLAP[key][2] - 0.02, reach(key)[0]
    below = axle - pin(key)
    end = lambda turn, ball: (-below * math.sin(-turn) + tail * math.sin(ball), axle - below * math.cos(turn) - tail * math.cos(ball))
    far = lambda turn, ball: math.hypot(ring[0] - end(turn, ball)[0], ring[1] - end(turn, ball)[1])
    whole = far(0.0, 0.0) + slack
    turn = speed = ball = quick = 0.0
    frames, blows, touched = [(0.0, 0.0)], [], False
    for n in range(int(FRAMES / 30.0 / STEP) + 1):
        t = (n + 1) * STEP
        speed = (speed - wave * wave * math.sin(turn) * STEP) * math.exp(-wet * STEP)
        speed -= math.copysign(min(abs(speed), dry * STEP), speed)
        turn += speed * STEP
        quick = (quick - G / (clap * 1.12) * math.sin(ball) * STEP) * math.exp(-clap_wet * STEP)
        ball += quick * STEP
        room = whole - (hand(t) or 0.0)
        tight = far(turn, ball) > room
        if tight:                                                # the rope draws it
            low, high = ball, ball + 0.6
            for _k in range(24):
                a = (low + high) / 2.0
                low, high = (a, high) if far(turn, a) > room else (low, a)
            quick, ball = max(quick, (high - ball) / STEP + quick), high
        for s in (1.0, -1.0):
            if (ball - turn) * s > most:
                gap = (quick - speed) * s
                if gap > 0.12 and not touched:
                    blows.append((round(t, 3), int(s), round(gap * clap, 2)))
                    speed, quick = speed + s * share * (1 + spring) * gap, speed - s * spring * gap
                    ball = turn + s * most
                elif tight:                                      # what is still drawn takes the bell with it
                    turn = ball - s * most
                    speed = quick = max(speed * s, min(quick * s, 0.30)) * s
                else:
                    ball, quick = turn + s * most, speed
                touched = True
        if abs(ball - turn) < most * 0.9:
            touched = False
        if int(t * 30.0 + 1e-6) >= len(frames) and len(frames) <= FRAMES:
            frames.append((turn * rest(t), (ball - turn) * rest(t)))
    return frames, blows


# How each hangs, in metres over the ground: the lip, the axle over it, the lever; the numbers of its swing
HANG = {"a": {"lip": 1.700, "axle": 0.360, "lever": 0.60, "up": 15.0, "wave": 5.8, "clap_wet": 5.0, "clap_dry": 1.0, "wet": 1.4, "dry": 2.0},
        "b": {"lip": 1.820, "axle": 0.262, "lever": 0.475, "up": 22.0, "wave": 6.5, "clap_wet": 7.0, "clap_dry": 3.0, "wet": 0.8, "dry": 1.2},
        "c": {"lip": 1.760, "axle": 0.450, "ring": (0.44, -0.33, 1.92), "slack": 0.115, "wave": 5.2, "clap_wet": 4.0, "wet": 1.1, "dry": 0.10}}


def tip(key, turn=0.0):
    """The lever's end: (forward or aside, height over the ground)."""
    about = HANG[key]
    a = math.radians(about["up"]) - turn
    return about["lever"] * math.cos(a), about["lip"] + about["axle"] + about["lever"] * math.sin(a)


def reckoned(key):
    about = {k: v for k, v in HANG[key].items() if k != "lip"}
    if key == "c":
        x, y, z = about.pop("ring")
        return pulled(key, ring=(math.hypot(x, y), z - HANG[key]["lip"]), **about)
    return swung(key, long=tip(key)[1] - HOLD, **about)


def hung(first, tops, holds, lengths, kick=(0.0, 0.0, 0.0), stiff=900.0):
    """A rope that hangs: its joints at every frame, [[(x, y, z)]]. `first`: where they are at rest; `tops`, `holds`: functions of the time for the upper end and for
    [(which joint, where)] the hand has it, None when it is free; `lengths`: how long each piece is at a time; `kick`: the push of the hand that lets go (m/s);
    `stiff`: how old rope springs back when it is bent (1/s2), so that it bows and does not fold. Small steps, each time drawn back to its length."""
    fine, last = 1.0 / 1500.0, len(first) - 1
    now = np.array([tuple(p) for p in first], dtype=float)
    old, still, out, let = now.copy(), now.copy(), [now.copy()], False
    for n in range(int(FRAMES / 30.0 / fine) + 1):
        t = (n + 1) * fine
        long, grip = np.array(lengths(t)), holds(t) or ()
        if not grip and t > FREE and not let:
            old, let = old - np.array(kick) * fine * np.arange(last + 1)[:, None] / last, True
        bow, push = now[:-2] + now[2:] - 2.0 * now[1:-1], np.tile((0.0, 0.0, -G), (last + 1, 1))
        push[1:-1] += stiff * bow
        push[:-2] -= stiff / 2.0 * bow
        push[2:] -= stiff / 2.0 * bow
        old, now = now, now + (now - old) * math.exp(-(3.5 if grip else 2.4) * fine) + push * fine * fine
        now[0], loose = tuple(tops(t)), np.ones(last + 1)
        loose[0] = 0.0
        for joint, place in grip:
            now[joint], loose[joint] = tuple(place), 0.0
        whole = np.maximum(loose[:-1] + loose[1:], 1.0)
        a, b = (loose[:-1] / whole)[:, None], (loose[1:] / whole)[:, None]
        for k in range(60):                                      # every second piece, then those between
            i = slice(k % 2, last, 2)
            way = now[1:][i] - now[:-1][i]
            far = np.sqrt((way * way).sum(1))
            way *= ((far - long[i]) / far)[:, None]
            now[:-1][i] += way * a[i]
            now[1:][i] -= way * b[i]
        if int(t * 30.0 + 1e-6) >= len(out) and len(out) <= FRAMES:
            out.append(still + (now - still) * rest(t))
    return [[Vector(p) for p in joints] for joints in out]


# ------------------------------------------------------------------------------------------------ pieces, each tied to the bone it goes with
move, lying, standing = real_traps.move, real_traps.lying, real_traps.standing
UP = Vector((0.0, 0.0, 1.0))


def bronze_stuff():
    return base.use("bell_bronze", WIDE)


FINER = {"a": {"scan_pier_rope__small": 1.6, "scan_bell_bronze": 1.4}, "b": {"all": 1.6}, "c": {"scan_pier_rope__small": 1.6, "scan_bell_bronze": 1.4}}


class Bell(real_traps.Made):
    """The pieces of one idea."""

    def __init__(self, name, seed):
        self.name, self.key = name, kit.letter(name)
        super().__init__(seed, kit.start(name, reference=False))
        self.lip, self.axle = HANG[self.key]["lip"], HANG[self.key]["lip"] + HANG[self.key]["axle"]
        self.bones = {"frame": (Vector((0, 0, 0)), Vector((0, 0, 0.25)), None)}
        self.frames, self.blows = reckoned(self.key)

    def bone(self, name, head, tail, parent="frame"):
        self.bones[name] = (Vector(head), Vector(tail), parent)

    def untied(self):
        out = [item for item in self.items if not any(g.name in self.bones for g in item.vertex_groups)]
        for item in out:
            item.vertex_groups.clear()                           # what tools/base.py or make/boards.py left there
        return out

    def tie(self, bone):
        """All pieces that are not tied yet go with `bone`."""
        for item in self.untied():
            item.vertex_groups.new(name=bone).add(range(len(item.data.vertices)), 1.0, "REPLACE")

    def tie_along(self, joints, names):
        """The same for rope: each corner follows the two bones it lies between."""
        joints = [Vector(j) for j in joints]
        for item in self.untied():
            groups = [item.vertex_groups.new(name=n) for n in names]
            for v in item.data.vertices:
                best = min(((v.co - (a + (b - a) * share)).length, k + share) for k, (a, b) in enumerate(zip(joints, joints[1:]))
                           for share in [min(1.0, max(0.0, (v.co - a).dot(b - a) / (b - a).length_squared))])[1]
                k = min(len(names) - 1, max(0, math.floor(best - 0.5)))
                share = min(1.0, max(0.0, best - 0.5 - k)) if k + 1 < len(names) else 0.0
                groups[k].add([v.index], 1.0 - share, "REPLACE")
                if share > 0.0:
                    groups[k + 1].add([v.index], share, "REPLACE")

    # ------------------------------------------------------------------ bronze
    def cast(self, sides=28):
        """The bell: outside, lip and inside in one skin, out of the bronze's picture; the front lies in the middle of its strip."""
        out, inn, made = outer(self.key), inner(self.key), bmesh.new()
        layer, share = made.loops.layers.uv.new("UVMap"), [k / sides for k in range(sides + 1)]
        ring = lambda r, z: [made.verts.new((r * math.cos(math.pi / 2 + math.tau * s), r * math.sin(math.pi / 2 + math.tau * s), z + self.lip)) for s in share[:-1]]
        lip = ring(*out[0])
        for piece, line, inside in (("out_" + self.key, out, False), ("in_" + self.key, inn, True)):
            u0, v0, long, _tall = rows()[piece]
            way, before = run(line), lip
            u = [u0 + long * ((1.0 - s) if inside else s) for s in share]
            for n in range(1, len(line)):
                v, w = v0 + way[n - 1], v0 + way[n]
                top = made.verts.new((0.0, 0.0, line[n][1] + self.lip)) if n == len(line) - 1 else None
                now = None if top else ring(*line[n])
                for k in range(sides):
                    j = (k + 1) % sides
                    corners = [before[k], before[j], top] if top else [before[k], before[j], now[j], now[k]]
                    spots = [(u[k], v), (u[k + 1], v), ((u[k] + u[k + 1]) / 2, w)] if top else [(u[k], v), (u[k + 1], v), (u[k + 1], w), (u[k], w)]
                    if inside:
                        corners, spots = corners[::-1], spots[::-1]
                    for loop, spot in zip(made.faces.new(corners).loops, spots):
                        loop[layer].uv = spot
                before = now
        bmesh.ops.triangulate(made, faces=made.faces)
        made.normal_update()
        return self.add(self._object(made, bronze_stuff(), 38.0, "bell"))

    def of_bronze(self, item, u, v):
        """A piece that was made as iron, now cast with the bell: its picture is moved to a place of the crown's strip."""
        u0, v0, _long, _tall = rows()["crown"]
        layer = item.data.uv_layers[0]
        spots = np.empty(len(layer.data) * 2, np.float32)
        layer.data.foreach_get("uv", spots)
        spots = spots.reshape(-1, 2)
        spots += np.float32((u0 + 0.02 + u, v0 + 0.02 + v)) - spots.min(0)
        layer.data.foreach_set("uv", spots.ravel())
        item.data.materials[0] = bronze_stuff()
        return item

    def loops_of_crown(self, foot, top, wide, thick, angles, sides=6):
        """The ears a bell hangs by: from its shoulder up and over to a block in the middle."""
        for k, angle in enumerate(angles):
            way = Vector((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0.0))
            path = [way * (wide * r) + UP * (foot + (top - foot) * h) for r, h in ((0.90, -0.10), (1.04, 0.34), (0.94, 0.74), (0.62, 0.98), (0.20, 0.96))]
            section = [(thick * 0.62 * math.cos(math.tau * (i + 0.5) / sides), thick * 0.5 * math.sin(math.tau * (i + 0.5) / sides)) for i in range(sides)]
            self.of_bronze(self.sweep(path, section, "iron", up=way.cross(UP), crease=50.0, number=0), 0.10 * k, 0.03 + 0.09 * (k % 2))
        made = shape.cone(wide * 0.36, wide * 0.30, top - foot + 0.012, 8)
        self.of_bronze(self.solid(made, "iron", by=move(0, 0, foot - 0.008), number=0), 0.45, 0.05)

    def clapper(self, sides=9):
        """Forged iron, hung on a staple in the crown; bright where it strikes."""
        line, way = clapper_line(self.key), run(clapper_line(self.key))
        u0, v0, long, tall = rows()["clap_" + self.key]
        top = self.lip + pin(self.key)
        made = bmesh.new()
        layer, before = made.loops.layers.uv.new("UVMap"), None
        share = [k / sides for k in range(sides + 1)]
        for n, (r, z) in enumerate(line):
            v = v0 + way[n] / way[-1] * tall
            now = [made.verts.new((0, 0, top + z))] * sides if r == 0.0 else [made.verts.new((r * math.cos(math.pi / 2 + math.tau * s), r * math.sin(math.pi / 2 + math.tau * s), top + z)) for s in share[:-1]]
            for k in range(sides) if before else ():
                j = (k + 1) % sides
                a, b, c, d = (before[0][k], (u0 + share[k] * long, before[1])), (before[0][j], (u0 + share[k + 1] * long, before[1])), (now[j], (u0 + share[k + 1] * long, v)), (now[k], (u0 + share[k] * long, v))
                corners = [a, c, d] if before[2] == 0.0 else [a, b, c] if r == 0.0 else [a, b, c, d]
                for loop, (_p, uv) in zip(made.faces.new([p for p, _uv in corners]).loops, corners):
                    loop[layer].uv = uv
            before = (now, v, r)
        bmesh.ops.triangulate(made, faces=made.faces)
        made.normal_update()
        self.add(self._object(made, bronze_stuff(), 45.0, "clapper"))
        self.hoop((0, 0, top), (0, 1, 0) if self.key == "b" else (1, 0, 0), 0.0105, 0.0065, sides=7)
        self.bone("clapper", (0, 0, top), (0, 0, top + 0.12), "bell")
        self.tie("clapper")
        staple = [(0.0, -0.013, top + 0.026), (0.0, -0.011, top - 0.004), (0.0, 0.0, top - 0.013), (0.0, 0.011, top - 0.004), (0.0, 0.013, top + 0.026)]
        if self.key != "b":
            staple = [(y, x, z) for x, y, z in staple]
        self.sweep(staple, [(0.004 * math.cos(a), 0.004 * math.sin(a)) for a in (0.5, 2.1, 3.7, 5.2)], "iron", up=(1, 0, 0) if self.key == "b" else (0, 1, 0))
        self.tie("bell")

    # ------------------------------------------------------------------ rope and what hands hold
    def leather(self, path, wide, thick, ups):
        """A strip of leather along `path`; `ups`: the way its thickness goes at each point."""
        rings = []
        for k, (p, up) in enumerate(zip(path, ups)):
            way = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
            up = (up - way * up.dot(way)).normalized()
            across = way.cross(up)
            rings.append([p - across * wide / 2, p + across * wide / 2, p + across * wide / 2 * 0.94 + up * thick, p - across * wide / 2 * 0.94 + up * thick])
        made, runs = bmesh.new(), run([(p.x + p.y, p.z) for p in path])
        layer, rows_ = made.loops.layers.uv.new("UVMap"), [[made.verts.new(p) for p in ring] for ring in rings]
        runs = [0.0]
        for a, b in zip(path, path[1:]):
            runs.append(runs[-1] + (b - a).length)
        side = [0.0, wide, wide + thick, 2 * wide + thick, 2 * wide + 2 * thick]
        for k in range(len(rows_) - 1):
            for i in range(4):
                j = (i + 1) % 4
                for loop, uv in zip(made.faces.new((rows_[k][i], rows_[k][j], rows_[k + 1][j], rows_[k + 1][i])).loops,
                                    ((runs[k], side[i]), (runs[k], side[i + 1]), (runs[k + 1], side[i + 1]), (runs[k + 1], side[i]))):
                    loop[layer].uv = uv
        for row in (rows_[0][::-1], rows_[-1]):
            for loop, uv in zip(made.faces.new(row).loops, ((0, 0), (wide, 0), (wide, thick), (0, thick))):
                loop[layer].uv = uv
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        return self.add(self._object(made, kit.material("leather"), 40.0, "leather"))

    def served(self, x, y, low, high, core, pitch=0.021, many=8):
        """A strip of leather wound round the rope where the hand goes, each turn over the edge of the one below."""
        turns = (high - low - 0.024) / pitch
        path, ups = [], []
        for k in range(int(turns * many) + 1):
            a = math.tau * k / many
            out = Vector((math.cos(a), math.sin(a), 0.0))
            path.append(Vector((x, y, high - 0.012 - pitch * k / many)) + out * (core + 0.0012 * math.sin(k * 1.7)))
            ups.append(out + UP * -0.16)                         # the lower edge stands out a little
        self.leather(path, 0.026, 0.0034, ups)

    def sally(self, x, y, top, line, sides=11):
        """The wool on the rope: `line` = [(metres below `top`, radius)], each ring a little out of round, as wool is."""
        made = bmesh.new()
        layer, before, way = made.loops.layers.uv.new("UVMap"), None, 0.0
        for n, (down, r) in enumerate(line):
            if n:
                way += math.hypot(down - line[n - 1][0], r - line[n - 1][1])
            now = [made.verts.new((x, y, top - down))] * sides if r == 0.0 else [
                made.verts.new((x + q * math.cos(math.tau * (k + 0.5 * (n % 2)) / sides), y + q * math.sin(math.tau * (k + 0.5 * (n % 2)) / sides), top - down + self.chance.uniform(-0.002, 0.002)))
                for k in range(sides) for q in [r * self.chance.uniform(0.93, 1.07)]]
            spot = lambda k, m, w: ((k + 0.5 * (m % 2)) / sides * TURN, -w)
            for k in range(sides) if before else ():
                j, (last, back) = (k + 1) % sides, before
                a, b = (last[k], spot(k, n - 1, back)), (last[j], spot(k + 1, n - 1, back))
                c, d = (now[j], spot(k + 1, n, way)), (now[k], spot(k, n, way))
                for corners in ([(a, d, c)] if len(set(last)) == 1 else [(a, d, b)] if len(set(now)) == 1 else [(a, d, c), (a, c, b)] if n % 2 == 0 else [(a, d, b), (b, d, c)]):
                    for loop, (_p, uv) in zip(made.faces.new([p for p, _uv in corners]).loops, corners):
                        loop[layer].uv = uv
            before = (now, way)
        made.normal_update()
        return self.add(self._object(made, base.use("bell_sally", SALLY), 75.0, "sally"))

    def knot(self, x, y, z, thick, turns=3.1, sides=6):
        """A stopper: the end goes back round its own rope and under the turns."""
        return self.wound((x, y, z), (0, 0, 1), (thick * 0.40, thick * 0.40), thick * 0.98, turns, thick * 0.90, 0.006, 0.021, sides, self.chance.uniform(0, 360))

    def frayed(self, x, y, top, long, thick, many=7):
        """The end, gone open into its yarns."""
        for k in range(many):
            at = move(x, y, top) @ Matrix.Rotation(math.tau * (k + self.chance.uniform(-0.3, 0.3)) / many, 4, "Z")
            r, much = thick * (0.31 if k % 2 else 0.17), long * self.chance.uniform(0.75, 1.1)
            self.rope([(r * 0.7, 0, 0.006 + 0.0008 * k), (r * 1.25, self.chance.uniform(-0.002, 0.002), -much * 0.45), (r * self.chance.uniform(1.6, 2.6), self.chance.uniform(-0.004, 0.004), -much)],
                      thick * self.chance.uniform(0.36, 0.43), sides=3, by=at)

    # ------------------------------------------------------------------ the end: bones, clip, export
    def swing(self, k):
        """How the bell has turned at frame k, and the clapper in it, as moves."""
        turn, ball = self.frames[k]
        if self.key == "c":
            x, y, _z = HANG["c"]["ring"]
            axis = Vector((y, -x, 0.0)).normalized()
        else:
            axis = Vector((1.0, 0.0, 0.0)) if self.key == "a" else Vector((0.0, 1.0, 0.0))
        about = lambda z, a: Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, axis) @ Matrix.Translation((0, 0, -z))
        bell = about(self.axle, turn)
        return bell, bell @ about(self.lip + pin(self.key), ball)

    def place(self, spot, part):
        """A function of the time: where a point of the bell (0) or of the clapper (1) is."""
        spots = [self.swing(k)[part] @ Vector(spot) for k in range(FRAMES + 1)]

        def at(t):
            k = min(FRAMES - 1, max(0, int(t * 30.0)))
            return spots[k].lerp(spots[k + 1], min(1.0, t * 30.0 - k))
        return at

    def finer(self, whole):
        """What is nearest to the eye gets more of the finish: its places in the photograph are spread, and the photograph covers as much more."""
        for slot in whole.material_slots:
            much = FINER[self.key].get(slot.material.name.split(".")[0], FINER[self.key].get("all", 1.0))
            if much != 1.0 and "metres" in slot.material:
                slot.material["metres"] = float(slot.material["metres"]) * much
                slot.material.update_tag()                       # the exporter reads a copy, which would keep the old number
                layer = whole.data.uv_layers[0].data
                for face in whole.data.polygons:
                    if face.material_index == slot.slot_index:
                        for loop in face.loop_indices:
                            layer[loop].uv *= much
        bpy.context.view_layer.update()

    def finish(self, chains, grip):
        """One mesh, its bones, the clip. `chains`: [(the names of a rope's bones, its joints at every frame)]; `grip`: which of these bones the hand has."""
        cost, held = self.triangles(), self.bones[grip]
        middle = (held[0] + held[1]) / 2.0
        self.bone("hold", middle, middle + UP * 0.10)
        for item in self.items:
            groups = {g.index for g in item.vertex_groups}
            lost = [v.co.copy() for v in item.data.vertices if not any(g.group in groups and g.weight > 0 for g in v.groups)]
            if lost:
                print("NOT TIED: %s, %d corners, one at %s" % (item.name, len(lost), lost[0]))
        whole = kit.join(self.items, self.name)
        self.finer(whole)
        base.settle(whole)
        data = bpy.data.armatures.new(self.name + "_rig")
        rig = bpy.data.objects.new(self.name + "_rig", data)
        self.home.objects.link(rig)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = rig
        rig.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (head, tail, parent) in self.bones.items():
            bone = data.edit_bones.new(name)
            bone.head, bone.tail, bone.roll = head, tail, 0.0
            bone.parent = data.edit_bones[parent] if parent else None
        bpy.ops.object.mode_set(mode="OBJECT")
        rests = {b.name: b.matrix_local.copy() for b in data.bones}
        whole.parent = rig
        whole.modifiers.new("rig", "ARMATURE").object = rig
        rig.animation_data_create()
        action = bpy.data.actions.new("pull")
        action.use_fake_user = True
        rig.animation_data.action = action
        last, sway = {}, []
        for k in range(FRAMES + 1):
            now = {name: rests[name].copy() for name in self.bones}
            bell, clapper = self.swing(k)
            now["bell"], now["clapper"] = bell @ rests["bell"], clapper @ rests["clapper"]
            for names, joints in chains:
                for name, a, b in zip(names, joints[k], joints[k][1:]):
                    head, tail, _parent = self.bones[name]
                    turn = (tail - head).rotation_difference(b - a).to_matrix().to_4x4()
                    much = (b - a).length / (tail - head).length
                    now[name] = Matrix.Translation(a) @ turn @ rests[name].to_3x3().to_4x4() @ Matrix.Diagonal((1.0, much if abs(much - 1.0) > 0.004 else 1.0, 1.0, 1.0))
                    if name == grip:
                        now["hold"] = Matrix.Translation((a + b) / 2.0) @ rests["hold"].to_3x3().to_4x4()
                        sway.append((a + b) / 2.0)
            for name, (_head, _tail, parent) in self.bones.items():
                bone = rig.pose.bones[name]
                mine = (rests[parent].inverted() @ rests[name]).inverted() @ now[parent].inverted() @ now[name] if parent else rests[name].inverted() @ now[name]
                spot, turn, size = mine.decompose()
                if name in last and turn.dot(last[name]) < 0:
                    turn.negate()
                last[name] = turn
                bone.rotation_mode = "QUATERNION"
                bone.location, bone.rotation_quaternion, bone.scale = spot, turn, size
                for path in ("location", "rotation_quaternion", "scale"):
                    bone.keyframe_insert(path, frame=k, group=name)
        for bone in rig.pose.bones:                              # it rests as it is built
            bone.matrix_basis = Matrix.Identity(4)
        low, high = kit._bounds([whole])
        print("%s: %d triangles (%s)\n    x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f; %s" % (
            self.name, sum(cost.values()), ", ".join("%s %d" % one for one in sorted(cost.items(), key=lambda c: -c[1])), low[0], high[0], low[1], high[1], low[2], high[2],
            " ".join(sorted(m.name for m in whole.data.materials))))
        print("    strikes %s; the bell turns %.0f to %.0f degrees" % (["%.3f s, %s, %.2f m/s" % (t, "far side" if s > 0 and self.key != "c" else "near side", v) for t, s, v in self.blows],
                                                                    math.degrees(min(f[0] for f in self.frames)), math.degrees(max(f[0] for f in self.frames))))
        print("    hold, height at frames 0 to 90: " + " ".join("%.3f" % p.z for p in sway))
        return whole


# ------------------------------------------------------------------------------------------------ stones: real rocks, pressed into their places
ROCKS = ("moon_rock_02", "rock_07", "moon_rock_05", "moon_rock_06")      # Poly Haven, CC0: the gate's and the pier's stones are made of the same four
FINE = {"near": 150, "mid": 116, "far": 72}                                  # how many triangles are left of a rock
_rocks = []


def rocks():
    """The scanned rocks, each as ({fineness: (corners in a box from -1 to 1, triangles)}, its size). As in make/gate_real.py."""
    if _rocks:
        return _rocks
    for name in ROCKS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(base.HERE / name / (name + ".gltf")))
        new = [o for o in bpy.data.objects if o not in before]
        item = next(o for o in new if o.type == "MESH")
        made = bmesh.new()
        made.from_mesh(item.data)
        bmesh.ops.remove_doubles(made, verts=made.verts, dist=1e-5)
        made.to_mesh(item.data)
        made.free()
        whole, levels = sum(len(p.vertices) - 2 for p in item.data.polygons), {}
        for level, many in FINE.items():
            fewer = item.modifiers.new("fewer", "DECIMATE")
            fewer.ratio = many / whole
            bpy.context.view_layer.update()
            thin = item.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh = thin.to_mesh()
            mesh.calc_loop_triangles()
            spots = np.array([v.co for v in mesh.vertices])
            low, high = spots.min(0), spots.max(0)
            levels[level] = ((spots - (low + high) / 2) / ((high - low) / 2), np.array([t.vertices[:] for t in mesh.loop_triangles]))
            size = high - low
            thin.to_mesh_clear()
            item.modifiers.remove(fewer)
        _rocks.append((levels, size))
        for o in new:
            bpy.data.objects.remove(o)
    return _rocks


def unseen(item, planes):
    """What lies pressed on a neighbour is never seen, and in a wall that is most of it: it gets an eighth of the finish."""
    layer, spots = item.data.uv_layers[0].data, item.data.vertices
    for face in item.data.polygons:
        if any(face.normal.dot(n) > 0.96 and all(abs(spots[k].co.dot(n) - d) < 0.008 for k in face.vertices) for n, d in planes):
            for loop in face.loop_indices:
                layer[loop].uv *= 0.35


def stone(m, corners, free=(), loose=False, fine="near", seed=0, called="stone"):
    """A scanned rock turned, blown up until it more than fills the place between `corners` (any convex body), and pressed
    flat where a neighbour lies. `free`: the ways ("-y", "+x" ...) where nothing lies: there the rock keeps its own broken face."""
    rocks()
    made = bmesh.new()
    for p in corners:
        made.verts.new(p)
    hull = bmesh.ops.convex_hull(made, input=made.verts)
    bmesh.ops.delete(made, geom=[v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    whole, planes = made.calc_volume(), []
    for face in made.faces:
        n, d = np.array(face.normal), face.normal.dot(face.verts[0].co)
        if face.calc_area() > 1e-6 and not any(n @ one > 0.995 and abs(d - off) < 0.006 for one, off, _s in planes):
            open_ = any(n["xyz".index(w[1])] * (1.0 if w[0] == "+" else -1.0) > 0.70 for w in free)
            planes.append((n, d - (0.010 if open_ else 0.0045), 0.026 if open_ else 0.0))
    made.free()
    corners = np.array([tuple(p) for p in corners], dtype=float)
    luck = random.Random(1000 * seed + 17)
    middle = (corners.min(0) + corners.max(0)) / 2.0
    spread = corners - middle
    _w, own = np.linalg.eigh(spread.T @ spread)
    own = own.T if np.linalg.det(own) > 0 else -own.T
    flat = corners @ own.T
    centre, half = (flat.min(0) + flat.max(0)) / 2.0, np.ptp(flat, axis=0) / 2.0
    best, best_share, tried = None, 0.0, 0                          # of the first four that are whole the one that fills its place best
    for attempt in range(60):
        levels, size = _rocks[(seed + attempt) % (2 if loose else len(_rocks))]
        spots, faces = levels[fine]
        order, turn = np.argsort(np.argsort(half)), np.zeros((3, 3))
        for mine, theirs in enumerate(np.argsort(size)):
            turn[int(np.where(order == mine)[0][0]), theirs] = luck.choice((-1.0, 1.0))
        if np.linalg.det(turn) < 0:
            turn[luck.randrange(3)] *= -1.0
        lean = np.array(Matrix.Rotation(math.radians(luck.uniform(-14, 14)), 3, Vector([luck.uniform(-1, 1) for _k in range(3)]).normalized()))
        p = spots @ turn.T @ lean.T
        p = np.sign(p) * np.abs(p) ** (0.88 if loose else 0.76)
        p = (p * half * ((1.06 if loose else 1.24) + 0.03 * (attempt % 12)) + centre) @ own
        for n, d, swell in planes:
            if swell:
                over = np.maximum(p @ n - d, 0.0)
                p = p - (over - swell * (1.0 - np.exp(-over / swell)))[:, None] * n
        for _pass in range(6):
            for n, d, swell in planes:
                p = p - np.maximum(p @ n - d - swell, 0.0)[:, None] * n
        made = bmesh.new()
        verts = [made.verts.new(q) for q in p]
        for f in faces:
            try:
                made.faces.new([verts[k] for k in f])
            except ValueError:
                pass
        bmesh.ops.remove_doubles(made, verts=made.verts, dist=0.006)
        bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.004)
        bmesh.ops.dissolve_limit(made, angle_limit=math.radians(3.0), verts=made.verts, edges=made.edges)
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.003)
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        good = all(len(e.link_faces) == 2 for e in made.edges) and len(made.faces) > 20 and all(f.calc_area() > 2e-7 for f in made.faces)
        share = made.calc_volume() / whole if good else 0.0
        fold = sum(f.calc_area() for f in made.faces for n, d, swell in planes if f.normal.dot(Vector(n)) < -0.5 and all(abs(v.co.dot(Vector(n)) - d - swell) < max(0.005, 0.6 * swell) for v in f.verts))
        if good and fold < 1e-4 and share > (0.42 if loose else 0.62) and len(kit.islands(made)) == 1 \
                and kit._folded(np.array([[tuple(v.co) for v in f.verts] for f in made.faces]))[0] < 2e-5:
            tried += 1
            if share > best_share:
                made, best, best_share = best, made, share
        if made is not None:
            made.free()
        if tried >= (1 if loose else 4) or best_share > 0.90:
            break
    if best is not None:
        item = m._object(best, kit.material("stone_gate"), 38.0, called)
        kit.unwrap(item, "xyz"[int(np.argmax(np.ptp(corners, axis=0)))])
        unseen(item, [(Vector(n), d) for n, d, swell in planes if not swell])
        return m.add(item)
    raise RuntimeError("no rock fits the place %s" % (middle,))




# ------------------------------------------------------------------------------------------------ a: the forked trunk
def trunk(m, triangles=2450):
    """An oak that forked, stood on its foot, the fork sawn square. Its splits are in the form as deep as in the picture."""
    high, many = 108, 188
    z, s = np.meshgrid(np.linspace(-0.05, TALL, high + 1), np.arange(many) / many, indexing="ij")
    turn = np.interp(s, _SHARE, _TURN)
    left, right, half, square = (along(TRUNK, z, c) for c in (1, 2, 3, 4))
    round_ = lambda c: np.sign(c) * np.abs(c) ** (2.0 / square)
    x, y = (right - left) / 2 * round_(np.cos(turn)), half * round_(np.sin(turn))
    much = 1.0 + grooves(z, s) / np.hypot(x, y)
    spots = np.stack([(left + right) / 2 + x * much, y * much, z], -1).reshape(-1, 3)
    at = lambda i, k: i * many + k % many
    faces = [(at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)) for i in range(high) for k in range(many)]
    faces += [tuple(at(0, k) for k in range(many))[::-1], tuple(at(high, k) for k in range(many))]
    mesh = bpy.data.meshes.new("trunk")
    mesh.from_pydata(spots.tolist(), [], faces)
    other = bpy.data.materials.new("sawn")
    mesh.materials.append(base.use("bell_oak__trunk", OAK))
    mesh.materials.append(other)
    mesh.uv_layers.new(name="UVMap")
    item = bpy.data.objects.new("trunk", mesh)
    m.home.objects.link(item)
    change = item.modifiers.new("whole", "TRIANGULATE")
    bpy.context.view_layer.objects.active = item
    bpy.ops.object.modifier_apply(modifier=change.name)
    # the saw came down on both sides, then the block was split off: a ragged floor
    luck, rings = random.Random(8), []
    jag = [[luck.uniform(-0.020, 0.014) + (0.030 if luck.random() < 0.16 else 0.0) for _i in range(13)] for _k in range(3)]
    for k in range(9):
        y = -0.24 + 0.06 * k
        t = k / 8 * 2
        a, b = jag[int(min(1, t))], jag[int(min(1, t)) + 1]
        floor_ = [p + (q - p) * (t - int(min(1, t))) + luck.uniform(-0.004, 0.004) for p, q in zip(a, b)]
        one, two = FORK[0][1], FORK[0][2]
        ring = [Vector((one + (two - one) * i / 12, y, FORK[0][0] + floor_[i])) for i in range(13)]
        ring += [Vector((r + luck.uniform(-0.0025, 0.0025), y, h)) for h, _l, r in FORK[1:]] + [Vector((l + luck.uniform(-0.0025, 0.0025), y, h)) for h, l, _r in FORK[:0:-1]]
        rings.append(ring)
    made = shape.solid(rings)
    tool = bpy.data.meshes.new("saw")
    made.to_mesh(tool)
    made.free()
    tool.materials.append(item.data.materials[0])
    tool.materials.append(other)
    tool.polygons.foreach_set("material_index", [1] * len(tool.polygons))
    tool.uv_layers.new(name="UVMap")
    cutter = bpy.data.objects.new("saw", tool)
    m.home.objects.link(cutter)
    kit.cut(item, cutter, 0.4)
    now = sum(len(p.vertices) - 2 for p in item.data.polygons)
    change = item.modifiers.new("fewer", "DECIMATE")
    change.ratio, change.use_collapse_triangulate = triangles / now, True
    bpy.context.view_layer.objects.active = item
    bpy.ops.object.modifier_apply(modifier=change.name)
    mesh = item.data
    # every corner's place in the picture follows from where it stands
    spots = np.array([v.co for v in mesh.vertices])
    x, y, z = spots.T
    left, right, half, square = (along(TRUNK, z, c) for c in (1, 2, 3, 4))
    flat = lambda c: np.sign(c) * np.abs(c) ** (square / 2.0)
    turn = np.arctan2(flat(y / half), flat((x - (left + right) / 2) / ((right - left) / 2))) % math.tau
    share = np.interp(turn, _TURN, _SHARE)
    uv, tally = mesh.uv_layers[0].data, [0, 0, 0]
    for face in mesh.polygons:
        own, n = [mesh.loops[k].vertex_index for k in face.loop_indices], face.normal
        if abs(n.z) > 0.72 and (face.material_index == 1 or z[own].min() > TALL - 0.02 or z[own].max() < 0.0):
            middle = 0.0 if abs(x[own].mean()) < 0.19 else 0.27 if x[own].mean() > 0 else -0.27
            got, kind = [(2.24 + x[i] - middle, 1.86 + y[i] * (1 if n.z > 0 else -1)) for i in own], 0
        elif face.material_index == 1:
            got, kind = [(z[i] - 1.44, 1.80 - y[i]) if n.x > 0 else (z[i] - 0.48, 1.80 + y[i]) for i in own], 1
        else:
            first = share[own[0]]
            mine = [share[i] - round(share[i] - first) for i in own]
            if min(mine) < 0.0:
                mine = [q + 1.0 for q in mine]
            got, kind = [(max(0.0, z[i]), (ROUND - q) * GIRTH) for i, q in zip(own, mine)], 2
        tally[kind] += 1
        for k, spot in zip(face.loop_indices, got):
            uv[k].uv = spot
    mesh.polygons.foreach_set("material_index", [0] * len(mesh.polygons))
    mesh.materials.pop(index=1)
    kit.crisp(item, 36.0)
    print("trunk: %d triangles, end grain %d, sawn %d, outside %d" % (len(mesh.polygons), *tally))
    return m.add(item)


def round_it(item, heights, many, out):
    """A line drawn tight round a piece at some heights, over its splits: for iron that goes round it. [Vector], `out` metres off."""
    spots, corners = [], [v.co for v in item.data.vertices]
    for edge in item.data.edges:
        p, q = corners[edge.vertices[0]], corners[edge.vertices[1]]
        spots += [tuple(p.lerp(q, (z - p.z) / (q.z - p.z)).xy) for z in heights if (p.z - z) * (q.z - z) < 0.0]
    spots, line = np.array(spots), []
    turns = [math.tau * k / many for k in range(many)]
    far = [float((spots @ np.array([math.cos(t), math.sin(t)])).max()) + out for t in turns]      # how far it reaches that way
    for k in range(many):
        s, t, h, g = turns[k - 1], turns[k], far[k - 1], far[k]
        corner = Vector((h * math.sin(t) - g * math.sin(s), g * math.cos(s) - h * math.cos(t))) / math.sin(t - s)
        if not line or (corner - line[-1]).length > 0.008:
            line.append(corner)
    return line


def outline_of_trunk(z, many, out=0.0):
    """The trunk's outline at a height, without its splits."""
    s = (np.arange(many) + 0.5) / many
    turn = np.interp(s, _SHARE, _TURN)
    left, right, half, square = (float(along(TRUNK, np.array([z]), c)[0]) for c in (1, 2, 3, 4))
    round_ = lambda c: np.sign(c) * np.abs(c) ** (2.0 / square)
    x, y = (right - left) / 2 * round_(np.cos(turn)), half * round_(np.sin(turn))
    far = np.hypot(x, y)
    return [((left + right) / 2 + a * (1 + out / r), b * (1 + out / r)) for a, b, r in zip(x, y, far)]


def headstock(m):
    """The block of oak the bell hangs from, sawn as at Lavice, on two iron pins; three straps over it, a band across them; the lever."""
    a, half = m.axle, 0.052
    line = [(-0.168, -0.043), (0.170, -0.043), (0.172, 0.050), (0.152, 0.063), (0.116, 0.061), (0.104, 0.074), (0.107, 0.092), (0.124, 0.101), (0.133, 0.120), (0.121, 0.143), (0.096, 0.160), (0.066, 0.174),
            (0.032, 0.191), (0.0, 0.197), (-0.032, 0.191), (-0.066, 0.174), (-0.096, 0.160), (-0.121, 0.143), (-0.133, 0.120), (-0.124, 0.101), (-0.107, 0.092), (-0.104, 0.074), (-0.116, 0.061), (-0.152, 0.063), (-0.172, 0.050)]
    rings = []
    for y, small in ((-half, 1.0), (-half + 0.008, 0.0), (half - 0.008, 0.0), (half, 1.0)):
        ring = []
        for k, (x, z) in enumerate(line):
            p, q = Vector(line[k - 1]), Vector(line[(k + 1) % len(line)])
            out = Vector((q.y - p.y, p.x - q.x)).normalized()
            ring.append(Vector((x - out.x * 0.007 * small, y, a + z - out.y * 0.007 * small)))
        rings.append(ring)
    m.solid(shape.solid(rings), "beam", "x", number=3)
    for s, inside in ((-1, -0.184), (1, 0.196)):                  # the pins, each in an iron plate let into its prong
        m.rod((s * 0.150, 0, a), (inside + s * 0.030, 0, a), 0.027, sides=9)
        m.hoop((s * 0.1735, 0, a), (1, 0, 0), 0.0165, 0.012, wide=0.010, sides=9)
    for x in (-0.062, 0.0, 0.062):
        top = a + (0.195 if x == 0 else 0.173)
        path = [(x, -0.026, a - 0.078), (x, -0.046, a - 0.060), (x, -half + 0.001, a - 0.036), (x, -half + 0.001, top - 0.020), (x, -0.038, top + 0.001), (x, 0.0, top + 0.004),
                (x, 0.038, top + 0.001), (x, half - 0.001, top - 0.020), (x, half - 0.001, a - 0.036), (x, 0.046, a - 0.060), (x, 0.026, a - 0.078)]
        m.strap(path, 0.026, 0.006, side=(1, 0, 0))
        m.bolt((x, 0.0, top + 0.0085), (0, 0, 1), 0.030, triangles=20)
    m.block((-0.098, -half - 0.0105, a + 0.018), (0.098, -half - 0.0045, a + 0.043), "iron", "x", edge=(0.001, 0.002), lean=0.4)
    for x in (-0.087, -0.031, 0.031, 0.087):
        m.nail((x, -half - 0.0095, a + 0.031), (0, -1, 0), 0.015, 8)
    # the lever, bolted down on the block's right shoulder
    end = tip("a")
    path = [(0.150, 0.088, a + 0.062), (0.150, 0.045, a + 0.060), (0.150, -0.046, a + 0.060), (0.150, -0.090, a + 0.066), (0.150, -0.30, a + 0.108), (0.150, -end[0] + 0.026, end[1] - 0.004)]
    m.sweep(path, [(-0.013, 0.0), (0.013, 0.0), (0.013, 0.009), (0.008, 0.014), (-0.008, 0.014), (-0.013, 0.009)], "iron", taper=[0.7, 1.0, 1.0, 1.0, 0.86, 0.66], crease=35.0)
    for y in (-0.028, 0.030):
        m.bolt((0.150, y, a + 0.073), (0, 0, 1), 0.028, triangles=20)
    m.hoop((0.150, -end[0], end[1]), (1, 0, 0), 0.0225, 0.0125, sides=9)


def tent(m, low, wide, deep, rise, ridge):
    """A small tent roof of split shingles, three courses to a side, on a ceiling of boards."""
    some = m.chance.uniform
    planes = [(Vector((0, -1, 0)), wide, deep, ridge), (Vector((0, 1, 0)), wide, deep, ridge), (Vector((1, 0, 0)), deep, wide, 0.0), (Vector((-1, 0, 0)), deep, wide, 0.0)]
    for out, half, far, top in planes:
        run_ = far - (0.0 if top else ridge)                      # from the eaves to the ridge, seen from above
        slope = math.hypot(run_, rise)
        along_, up = Vector((-out.y, out.x, 0.0)), (UP * rise - out * run_).normalized()
        frame = Matrix((along_, up, along_.cross(up))).transposed().to_4x4()
        frame.translation = out * far + UP * low
        for course in range(3):
            start, length = course * 0.158 - 0.030, 0.265
            x = -half - some(0.0, 0.03)
            while x < half:
                broad = some(0.085, 0.135)
                a, b, foot, head = x + 0.0025, x + broad - 0.0025, start + some(-0.010, 0.010), min(start + length, slope - 0.004)
                x += broad
                edge = lambda s: half + (top - half) * s / slope + 0.006      # where the hip runs
                shape_ = [(a, foot), (b, foot), (b, head), (a, head)]
                for side in (1, -1):                              # sawn off along the hip
                    kept = []
                    for i, p in enumerate(shape_):
                        q = shape_[(i + 1) % len(shape_)]
                        dp, dq = edge(p[1]) - side * p[0], edge(q[1]) - side * q[0]
                        if dp >= 0:
                            kept.append(p)
                        if dp * dq < 0:
                            t = dp / (dp - dq)
                            kept.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                    shape_ = kept
                    if len(shape_) < 3:
                        break
                area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(shape_, shape_[1:] + shape_[:1])) / 2 if len(shape_) > 2 else 0.0
                if area < 0.0016:
                    continue
                lift, thick, warp = (0.0165 if course else 0.004) + some(0.0, 0.003) + 0.0007 * planes.index((out, half, far, top)), some(0.011, 0.014), some(-0.0035, 0.0035)
                under = lambda p: lift * (1.0 - (p[1] - foot) / length) + warp * (p[0] - a) / broad
                over = lambda p: under(p) + thick * (1.0 - 0.62 * (p[1] - foot) / length)
                made = shape.solid([[Vector((p[0], p[1], h(p))) for p in shape_] for h in (under, over)])
                m.solid(made, "deck", "y", by=frame, crease=35.0)
    corner = lambda i, j: Vector((i * (wide + 0.018), j * (deep + 0.018), low + 0.004))
    for i in (1, -1):
        for j in (1, -1):                                         # a lath over each hip, a hollowed log over the ridge
            a, b = corner(i, j), Vector((i * (ridge - 0.01), 0.0, low + rise + 0.012))
            m.sweep([a, a.lerp(b, 0.5) + UP * 0.004, b], [(-0.034, -0.010), (0.034, -0.010), (0.030, 0.006), (0.0, 0.020), (-0.030, 0.006)], "deck", crease=30.0)
    m.sweep([(-ridge - 0.035, 0, low + rise + 0.012), (0, 0, low + rise + 0.015), (ridge + 0.035, 0, low + rise + 0.012)], [(-0.052, -0.022), (-0.030, -0.018), (0.0, 0.004), (0.030, -0.018), (0.052, -0.022), (0.040, 0.010), (0.0, 0.034), (-0.040, 0.010)], "deck", crease=30.0)


def bell_a(name):
    m = Bell(name, 5)
    a, end = m.axle, tip("a")
    line = round_it(trunk(m), (1.429, 1.440, 1.451, 1.462, 1.473), 22, 0.0008)             # so that the fork does not split the trunk
    m.solid(shape.band(line, 0.006, 1.430, 1.472), "iron", crease=30.0)
    for k in (1, 6, 11, 15, 19):
        p, q = line[k], line[(k + 1) % len(line)]
        m.nail((*((p + q) / 2 + Vector(((q - p).y, -(q - p).x)).normalized() * 0.005), 1.451), ((q - p).y, -(q - p).x, 0.0), 0.022, 8)
    for x in (-0.268, 0.284):                                     # two bearers over the prongs, each with its peg
        m.block((x - 0.037, -0.33, TALL - 0.011), (x + 0.037, 0.33, TALL + 0.055), "beam", "y", edge=(0.004, 0.010))
        m.rod((x, 0.0, TALL + 0.02), (x, -0.004, TALL + 0.074), 0.026, "pole", 7)
    for k in range(5):
        y, x0, x1, z = -0.328 + 0.132 * k, -0.462 + 0.012 * (k % 3), 0.470 - 0.014 * (k % 2), TALL + 0.051 + 0.0012 * (k % 3)
        m.solid(shape.prism([(y, z), (y + 0.126, z + 0.001), (y + 0.126, z + 0.022), (y, z + 0.021)], x0, x1, "x"), "beam", "x", crease=30.0)
    tent(m, TALL + 0.070, 0.500, 0.385, 0.265, 0.155)
    foot(m)
    m.tie("frame")
    # what swings
    m.bone("bell", (0, 0, a), (0, 0, a + 0.2))
    m.cast(26)
    m.loops_of_crown(m.lip + 0.2645, a - 0.030, 0.062, 0.019, (0, 90, 180, 270))
    headstock(m)
    m.tie("bell")
    m.clapper()
    # the rope: tied through the lever's eye, served with leather where the hand goes, a stopper, a frayed end
    x, y, thick = 0.150, -end[0], 0.0215
    low, high, last = HOLD - 0.085, HOLD + 0.085, 1.285
    joints = [Vector((x, y, end[1] + (high - end[1]) * k / 4)) for k in range(5)] + [Vector((x, y, low + (last - low) * k / 3)) for k in range(4)]
    names = ["rope_%d" % (k + 1) for k in range(8)]
    for n, p, q in zip(names, joints, joints[1:]):
        m.bone(n, p, q)
    m.eye((x, y - 0.001, end[1] - 0.031), (0, 1, 0), 0.020, thick * 0.92, 1.35, sides=6, many=10)
    m.wound((x, y, end[1] - 0.078), (0, 0, 1), (thick * 0.42, thick * 0.42), thick * 0.92, 2.2, thick * 0.92, 0.006, 0.021, 6, 40)
    m.rope([(x + 0.012, y + 0.012, end[1] - 0.070), (x + 0.030, y + 0.010, end[1] - 0.086), (x + 0.038, y + 0.004, end[1] - 0.122)], thick * 0.92, sides=5)
    m.tie(names[0])
    some = m.chance.uniform
    m.rope([(x, y, end[1] - 0.060)] + [(x + some(-0.0025, 0.0025), y + some(-0.0025, 0.0025), end[1] - 0.060 - (end[1] - 0.060 - last - 0.004) * k / 12) for k in range(1, 13)], thick, sides=7)
    m.tie_along(joints, names)
    top_ = HOLD + 0.330                                           # thick wool, so that it is found from the bridge; thinner where hands have pressed it for years
    m.sally(x, y, top_, [(0.0, 0.0), (0.004, 0.0125), (0.035, 0.0215), (0.085, 0.0255), (0.150, 0.0262), (0.215, 0.0240), (0.265, 0.0195), (0.300, 0.0168), (0.345, 0.0165), (0.385, 0.0190),
                             (0.430, 0.0240), (0.485, 0.0258), (0.540, 0.0232), (0.580, 0.0170), (0.602, 0.0120), (0.606, 0.0)])
    m.tie_along(joints, names)
    m.knot(x, y, last + 0.068, thick)
    m.tie_along(joints, names)
    m.frayed(x, y, last + 0.010, 0.075, thick)
    m.tie_along(joints, names)
    top = m.place((x, y, end[1]), 0)
    long = [(b - a_).length for a_, b in zip(joints, joints[1:])]
    grip = lambda t: None if held(t) is None or t < HAS else [(4, joints[4] - UP * held(t)), (5, joints[5] - UP * held(t))]
    return m.finish([(names, hung(joints, top, grip, lambda t: long))], names[4])


def foot(m):
    """It stands in a hole between the pier's slabs; stones are driven in round it, and two wedges of oak."""
    line = outline_of_trunk(0.03, 60)
    for k, (share, wide, deep, high) in enumerate(((0.045, 0.20, 0.13, 0.13), (0.20, 0.24, 0.12, 0.09), (0.36, 0.21, 0.14, 0.15), (0.53, 0.23, 0.13, 0.10), (0.685, 0.19, 0.12, 0.08), (0.88, 0.22, 0.13, 0.12))):
        p, q = Vector(line[int(share * 60)]), Vector(line[(int(share * 60) + 3) % 60])
        along_ = (q - p).normalized()
        out = Vector((along_.y, -along_.x))
        at = lambda a, o, z: Vector((*(p + along_ * a + out * o), z))
        body = [at(a * wide / 2, o, z) for a in (-1, 1) for o, z in ((-0.030, -0.05), (deep, -0.05), (-0.030, high), (deep * 0.72, high * 0.86))]
        stone(m, body, loose=True, fine="far", seed=20 + k)
    for share in (0.125, 0.605, 0.785):
        p, q = Vector(line[int(share * 60)]), Vector(line[(int(share * 60) + 3) % 60])
        along_ = (p - q).normalized()
        out = Vector((-along_.y, along_.x))
        way = Matrix(((*along_, 0.0), (*out, 0.0), (0.0, 0.0, 1.0))).transposed().to_4x4()
        way.translation = (*(p + out * 0.012), 0.0)
        made = shape.solid([[Vector((-0.038, -0.014, -0.048)), Vector((0.038, -0.014, -0.048)), Vector((0.038, 0.004, -0.048)), Vector((-0.038, 0.004, -0.048))],
                            [Vector((-0.040, -0.012, 0.075)), Vector((0.039, -0.012, 0.081)), Vector((0.040, 0.026, 0.079)), Vector((-0.039, 0.028, 0.073))]])
        m.solid(made, "beam", "z", by=way, crease=30.0)


# ------------------------------------------------------------------------------------------------ b: the bell on the wall
def flat(m, path, wide, thick, side, taper=None):
    """A forged flat bar bent on edge, its edges broken: `path` is its middle line, `side` the way its width lies."""
    c = min(wide, thick) * 0.28
    a, b = wide / 2, thick / 2
    section = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    path, side = [Vector(p) for p in path], Vector(side).normalized()
    made, runs, rings = bmesh.new(), [0.0], []
    for k, p in enumerate(path):
        one = (p - path[k - 1]).normalized() if k else (path[1] - p).normalized()
        two = (path[k + 1] - p).normalized() if k + 1 < len(path) else one
        way = (one + two).normalized()
        over = way.cross(side).normalized()
        much, open_ = taper[k] if taper else 1.0, 1.0 / max(0.6, one.dot(way))
        rings.append([p + side * (x * much) + over * (z * open_) for x, z in section])
        if k:
            runs.append(runs[-1] + (p - path[k - 1]).length)
    layer, rows_ = made.loops.layers.uv.new("UVMap"), [[made.verts.new(p) for p in ring] for ring in rings]
    round_ = [0.0]
    for k in range(8):
        round_.append(round_[-1] + (Vector(section[(k + 1) % 8]) - Vector(section[k])).length)
    number = m.chance.randrange(10)
    u0, v0 = 0.13 * number, 0.09 * number
    for k in range(len(rows_) - 1):
        for i in range(8):
            j = (i + 1) % 8
            for loop, uv in zip(made.faces.new((rows_[k][i], rows_[k][j], rows_[k + 1][j], rows_[k + 1][i])).loops, ((runs[k], round_[i]), (runs[k], round_[i + 1]), (runs[k + 1], round_[i + 1]), (runs[k + 1], round_[i]))):
                loop[layer].uv = (u0 + uv[0], v0 + uv[1])
    for row, ring in ((rows_[0][::-1], section[::-1]), (rows_[-1], section)):
        for loop, uv in zip(made.faces.new(row).loops, ring):
            loop[layer].uv = (u0 + 0.05 + uv[0], v0 + 0.05 + uv[1])
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return m.add(m._object(made, base.use("old_iron", boards.IRON), 28.0, "bar"))


def curl(y, z, up, outward, wide, tight, turns, many):
    """The points of a scroll in the y-z plane that leaves (y, z) upward (`up` 1) or downward (-1) and rolls to the `outward` side."""
    out = []
    for k in range(1, many + 1):
        t = k / many
        a, r = turns * math.tau * t, wide * (1 - t) + tight * t
        out.append((a, r))
    points, spot, way = [], Vector((y, z)), Vector((0.0, up))
    last = 0.0
    for a, r in out:
        turn = a - last
        last = a
        step_ = 2 * r * math.sin(turn / 2)
        half = Matrix.Rotation(-turn / 2 * up * outward, 2)
        spot = spot + (half @ way) * step_
        way = half @ (half @ way)
        points.append((0.0, spot.x, spot.y))
    return points


def bell_b(name):
    m = Bell(name, 9)
    a, far, near, end = m.axle, 0.214, -0.205, tip("b")
    low, high = 1.530, 2.292                                      # joints of the pier: there the wall bar's two ends are let in
    flat(m, [(0, 0.40, low), (0, far + 0.030, low), (0, far + 0.008, low + 0.008), (0, far, low + 0.030), (0, far, a), (0, far, high - 0.030), (0, far + 0.008, high - 0.008), (0, far + 0.030, high), (0, 0.40, high)], 0.044, 0.011, (1, 0, 0),
         [0.8, 1, 1, 1, 1.05, 1, 1, 1, 0.8])
    bottom, top = curl(near, a - 0.405, -1, -1, 0.056, 0.015, 1.18, 26), curl(near, a + 0.170, 1, -1, 0.062, 0.015, 1.22, 28)      # rolled away from the wall
    flat(m, bottom[::-1] + [(0, near, a - 0.405), (0, near, a - 0.340), (0, near, a - 0.05), (0, near, a), (0, near, a + 0.05), (0, near, a + 0.170)] + top, 0.036, 0.009, (1, 0, 0),
         [0.62 + 0.38 * min(1.0, k / 16) for k in range(26)] + [1, 1, 1.15, 1.55, 1.15, 1] + [1.0 - 0.38 * k / 27 for k in range(28)])
    for z in (a - 0.375, a + 0.132):                                      # two ribs, their tongues through both bars and keyed with wedges
        m.block((-0.014, near - 0.034, z - 0.0055), (0.014, far + 0.012, z + 0.0055), "iron", "y", edge=(0.0012, 0.0025), lean=0.3)
        made = shape.solid([[Vector((-0.0045, near - 0.024, z - 0.030)), Vector((0.0045, near - 0.024, z - 0.030)), Vector((0.0045, near - 0.0035, z - 0.030)), Vector((-0.0045, near - 0.0035, z - 0.030))],
                            [Vector((-0.0045, near - 0.018, z + 0.034)), Vector((0.0045, near - 0.018, z + 0.034)), Vector((0.0045, near - 0.0035, z + 0.034)), Vector((-0.0045, near - 0.0035, z + 0.034))]])
        m.solid(made, "iron", crease=30.0)
    # what a smith adds so that a bracket does not nod: a stay from the lower joint to the lower rib's end, twisted once
    stay = [(0, far - 0.004, low + 0.052), (0, 0.12, low + 0.046), (0, 0.01, low + 0.068), (0, -0.09, low + 0.112), (0, near + 0.022, a - 0.384)]
    flat(m, [Vector(p) for p in shape.smooth(stay, 0.05)], 0.022, 0.008, (1, 0, 0))
    m.rod((0, near - 0.012, a), (0, far + 0.006, a), 0.017, sides=9)      # the axle, riveted over in front
    m.bolt((0, near - 0.008, a), (0, -1, 0), 0.034)
    m.hoop((0, near + 0.012, a), (0, 1, 0), 0.0085, 0.008, wide=0.014, sides=9)
    m.hoop((0, far - 0.013, a), (0, 1, 0), 0.0085, 0.008, wide=0.014, sides=9)
    wire = []
    for k in range(5 * 8 + 1):                                    # the spring that brings it home
        t = k / 40
        wire.append(Vector((0.021 * math.cos(math.tau * k / 8 + 0.8), 0.052 + 0.128 * t, a + 0.021 * math.sin(math.tau * k / 8 + 0.8))))
    wire += [Vector((0.006, 0.192, a + 0.055)), Vector((0.003, far - 0.004, a + 0.066))]
    m.solid(shape.tube(wire, 0.0036, 5), "iron", crease=60.0)
    m.nail((0, far - 0.005, a + 0.066), (0, -1, 0), 0.018, 12)
    m.tie("frame")
    # what swings: yoke, bell, lever
    m.bone("bell", (0, 0, a), (0, 0, a + 0.2))
    m.cast(36)
    top_ = m.lip + 0.2134
    ear = [(0.0, 0.030, top_ - 0.008), (0.0, 0.033, top_ + 0.012), (0.0, 0.022, top_ + 0.032), (0.0, 0.0, top_ + 0.038), (0.0, -0.022, top_ + 0.032), (0.0, -0.033, top_ + 0.012), (0.0, -0.030, top_ - 0.008)]
    m.of_bronze(m.sweep(ear, [(0.015 * math.cos(math.tau * (i + 0.5) / 7), 0.0095 * math.sin(math.tau * (i + 0.5) / 7)) for i in range(7)], "iron", up=(1, 0, 0), crease=50.0, number=0), 0.02, 0.03)
    m.of_bronze(m.solid(shape.cone(0.046, 0.040, 0.012, 14), "iron", by=move(0, 0, top_ - 0.006), number=0), 0.45, 0.05)
    m.block((-0.026, -0.040, a - 0.018), (0.026, 0.040, a + 0.022), "iron", "y", edge=(0.003, 0.007), lean=0.8)       # forged on to the axle
    flat(m, [(0.020, 0, a - 0.034), (0.029, 0, a - 0.022), (0.031, 0, a + 0.012), (0.020, 0, a + 0.026), (0.0, 0, a + 0.029), (-0.020, 0, a + 0.026), (-0.031, 0, a + 0.012), (-0.029, 0, a - 0.022), (-0.020, 0, a - 0.034)], 0.030, 0.008, (0, 1, 0))
    m.rod((-0.046, 0, a - 0.027), (0.046, 0, a - 0.027), 0.011, sides=7)
    m.bolt((0.030, 0, a - 0.027), (1, 0, 0), 0.024)
    m.bolt((-0.030, 0, a - 0.027), (-1, 0, 0), 0.024)
    up = math.radians(HANG["b"]["up"])
    at = lambda x, z=0.0: Vector((x * math.cos(up) - z * math.sin(up), 0.0, a + x * math.sin(up) + z * math.cos(up)))
    lever = [at(-0.062), at(0.0), at(0.12), at(0.26), at(HANG["b"]["lever"] - 0.075), at(HANG["b"]["lever"] - 0.030, -0.006), at(HANG["b"]["lever"] - 0.004, -0.013), at(HANG["b"]["lever"] + 0.014, -0.004), at(HANG["b"]["lever"] + 0.016, 0.014)]
    flat(m, lever, 0.015, 0.020, (0, 1, 0), [0.8, 1.2, 1.1, 1, 0.9, 0.85, 0.8, 0.7, 0.55])
    m.tie("bell")
    m.clapper(8)
    # the rope: an eye spliced into its upper end, a turned grip of pear wood where the hand goes, a knot that carries it, a tail
    x, y, thick = end[0], 0.0, 0.0175
    low, high, last = HOLD - 0.083, HOLD + 0.083, 1.385
    joints = [Vector((x, y, end[1] + (HOLD + 0.095 - end[1]) * k / 5)) for k in range(6)] + [Vector((x, y, HOLD - 0.095)), Vector((x, y, last))]
    names = ["rope_%d" % (k + 1) for k in range(7)]
    for n, p, q in zip(names, joints, joints[1:]):
        m.bone(n, p, q)
    m.eye((x, y, end[1] - 0.024), (0, 1, 0), 0.017, thick * 0.95, 1.55, sides=6, many=10)
    m.wound((x, y, end[1] - 0.070), (0, 0, 1), (thick * 0.42, thick * 0.42), 0.0062, 4.0, 0.0061, 0.004, 0.018, 5, 40)
    m.tie(names[0])
    some = m.chance.uniform
    m.rope([(x, y, end[1] - 0.048)] + [(x + some(-0.002, 0.002), y + some(-0.002, 0.002), end[1] - 0.048 - (end[1] - 0.048 - high + 0.03) * k / 8) for k in range(1, 9)], thick, sides=7)
    m.tie_along(joints, names)
    pear = [(0.0, 0.006), (0.008, 0.0), (0.0145, 0.008), (0.0185, 0.026), (0.0203, 0.052), (0.0198, 0.080), (0.0172, 0.103), (0.0146, 0.120), (0.0134, 0.131), (0.0165, 0.137), (0.0172, 0.143), (0.0140, 0.149), (0.0122, 0.158), (0.0108, 0.166), (0.0, 0.164)]      # no thicker than what the fist leaves free: 4 cm
    m.solid(shape.lathe(pear, 18), "beam", "z", move(x, y, low), 40.0)
    m.knot(x, y, low - 0.008, thick * 0.92, 1.6)
    m.tie(names[5])
    m.rope([(x, y, low + 0.012), (x + 0.001, y - 0.002, low - 0.07), (x - 0.002, y + 0.001, low - 0.14), (x, y, last + 0.004)], thick * 0.96, sides=7)
    m.knot(x, y, last + 0.042, thick * 0.92)
    m.frayed(x, y, last + 0.010, 0.055, thick, 6)
    m.tie_along(joints, names)
    top_at = m.place((x, y, end[1]), 0)
    long = [(q - p).length for p, q in zip(joints, joints[1:])]
    grip = lambda t: None if held(t) is None or t < HAS else [(5, joints[5] - UP * held(t)), (6, joints[6] - UP * held(t))]
    return m.finish([(names, hung(joints, top_at, grip, lambda t: long))], names[5])


# ------------------------------------------------------------------------------------------------ c: the bell wall
def bell_c(name):
    m = Bell(name, 21)
    some = m.chance.uniform
    spring, inside, outer_, thick = 2.215, 0.305, 0.665, 0.210     # where the arch begins, half the opening, half the wall's width, half its thickness
    # ------------------------------------------------------------------ two pillars of field stone, no joint over another
    beds = {-1: [-0.05, 0.32, 0.62, 0.95, 1.23, 1.56, 1.86, spring], 1: [-0.05, 0.37, 0.66, 0.95, 1.29, 1.60, 1.965, spring]}
    turns = {-1: ("one", "beside", "behind", "three", "beside", "one", "behind"), 1: ("beside", "one", "three", "behind", "beside", "one", "behind")}
    count = 0
    for side in (-1, 1):
        sign, inner_ = ("+x", "-x") if side > 0 else ("-x", "+x")
        for n, how in enumerate(turns[side]):
            z0, z1 = beds[side][n:n + 2]
            wide = lambda z: outer_ + 0.045 * max(0.0, 1.0 - z / 0.9) ** 1.5      # a little broader at the foot
            deep = lambda z: thick + 0.045 * max(0.0, 1.0 - z / 0.9) ** 1.5
            tilt = [0.0 if k in (0, len(turns[side])) else 0.016 * math.sin(3.7 * k + side) for k in (n, n + 1)]

            def body(x0, x1, y0, y1, lean=0.0):
                """The place between two beds; `lean`: how far a joint inside the pillar slants."""
                out = []
                for x in (x0, x1):
                    for y in (y0, y1):
                        for k, z in enumerate((z0, z1)):
                            x_ = wide(z) if x == outer_ else x + (lean * (k - 0.5) if x != inside else 0.0)
                            y_ = y * deep(z) / thick if abs(y) == thick else y + lean * (k - 0.5)
                            out.append(Vector((side * x_, y_, z + tilt[k] * (x_ - 0.48) / 0.18)))
                return out
            if how == "one":
                places = [((inside, outer_, -thick, thick), ("-y", "+y", sign, inner_), "near")]
            elif how == "beside":
                mid = some(0.45, 0.53)
                places = [((inside, mid, -thick, thick), ("-y", "+y", inner_), "mid"), ((mid, outer_, -thick, thick), ("-y", "+y", sign), "mid")]
            elif how == "behind":
                mid = some(0.01, 0.06)
                places = [((inside, outer_, -thick, mid), ("-y", sign, inner_), "near"), ((inside, outer_, mid, thick), ("+y", sign, inner_), "far")]
            else:
                mid, back = some(0.45, 0.52), some(0.02, 0.06)
                places = [((inside, mid, -thick, back), ("-y", inner_), "mid"), ((mid, outer_, -thick, back), ("-y", sign), "mid"), ((inside, outer_, back, thick), ("+y", sign, inner_), "far")]
            slant = some(-0.05, 0.05)
            for place_, free, fine in places:
                stone(m, body(*place_, slant), free, fine=fine, seed=count)
                count += 1
    # ------------------------------------------------------------------ the arch: seven wedges, and rubble that fills its shoulders
    on = lambda a, r: (r * math.cos(a), spring + 0.004 + r * math.sin(a))
    cuts = [0.0, 0.47, 0.90, 1.36, 1.80, 2.22, 2.70, math.pi]
    for k, (p, q) in enumerate(zip(cuts, cuts[1:])):
        r0, r1 = inside, inside + (0.235 if k == 3 else some(0.180, 0.205))
        front, back = -thick + some(-0.012, 0.010), thick + some(-0.02, 0.0)
        if k in (0, 6):                                           # the first ones reach to the wall's edge
            s_, c_ = (1, p) if k == 0 else (-1, q)
            far = on(q if k == 0 else p, inside + 0.20)
            line = [on(p, r0), on(q, r0), far, (s_ * outer_, far[1] - 0.010), (s_ * outer_, spring + 0.004)] if k == 0 else [on(q, r0), on(p, r0), far, (s_ * outer_, far[1] - 0.014), (s_ * outer_, spring + 0.004)]
        else:
            line = [on(p, r0), on(q, r0), on(q, r1), on(p, r1)]
        stone(m, [Vector((x, y, z)) for x, z in line for y in (front, back)], ("-y", "+y", "-z", *(("+x",) if k == 0 else ("-x",) if k == 6 else ())), fine="mid", seed=count)
        count += 1
    for side in (-1, 1):
        a, b = (cuts[1], cuts[2]) if side > 0 else (cuts[6], cuts[5])
        p, q, edge = on(a, inside + 0.215), on(b, inside + 0.215), side * (outer_ - 0.015)
        line = [(p[0], p[1] + 0.004), (edge, p[1] + 0.002), (edge * 0.97, q[1] + 0.010), (q[0] + side * 0.010, q[1] + 0.014)]
        stone(m, [Vector((x, y, z)) for x, z in line for y in (-thick + 0.015, thick - 0.03)], ("-y", "+y", "+x" if side > 0 else "-x"), fine="mid", seed=count)
        count += 1
    crown = spring + inside + 0.215
    for k, (x0, x1, h0, h1) in enumerate(((-0.60, -0.21, 0.060, 0.095), (-0.21, 0.17, 0.100, 0.112), (0.17, 0.61, 0.104, 0.058))):       # flat stones against the rain
        under = lambda x: crown - 0.004 - max(0.0, abs(x) - 0.17) * 0.20
        stone(m, [Vector((x, y, under(x) + h * up)) for x, h in ((x0, h0), (x1, h1)) for y in (-thick - 0.035, thick + 0.015) for up in (0, 1)], ("-y", "+y", "+z", *(("-x",) if k == 0 else ("+x",) if k == 2 else ())), fine="mid", seed=count + 3)
        count += 1
    # the dark behind the joints: in the pillars, and round the arch up into the flat stones
    cores = []
    for side in (-1, 1):
        x = sorted((side * (inside + 0.062), side * (outer_ - 0.062)))
        cores.append(m.solid(shape.prism([(x[0], -thick + 0.063), (x[1], -thick + 0.063), (x[1], thick - 0.063), (x[0], thick - 0.063)], 0.02, spring + 0.03), "iron", number=0))
    at = lambda a, r: (r * math.cos(a), spring + 0.044 + (r - 0.02) * math.sin(a))
    covered = lambda x, z: abs(x) < outer_ - 0.062 and z < (under(x) + 0.030 if abs(x) < 0.55 else on(cuts[2], inside + 0.215)[1] - 0.030)
    rings = []
    for k in range(23):
        a, far = math.pi * k / 22, inside + 0.150
        while covered(*at(a, far + 0.004)):
            far += 0.004
        rings.append([Vector((at(a, r)[0], y, at(a, r)[1])) for r, y in ((inside + 0.066, -thick + 0.070), (far, -thick + 0.070), (far, thick - 0.070), (inside + 0.066, thick - 0.070))])
    cores.append(m.solid(shape.solid(rings), "iron", number=0))
    for core in cores:
        core.data.materials[0] = kit.material("stone_dark")
        for loop in core.data.uv_layers[0].data:                 # hardly ever seen: a tenth of the finish
            loop.uv *= 0.33
    # ------------------------------------------------------------------ the beam in the arch's foot, the ring in the right pillar
    a = m.axle
    m.beam((-0.425, 0.010, a + 0.066), (0.425, 0.010, a + 0.066), 0.150, 0.132, which=1, triangles=110)
    rx, ry, rz = HANG["c"]["ring"]
    m.sweep([(rx + 0.012, -thick + 0.10, rz + 0.044), (rx + 0.006, -thick - 0.02, rz + 0.042), (rx, ry - 0.006, rz + 0.040), (rx, ry - 0.022, rz + 0.050)], [(-0.009, -0.009), (0.009, -0.009), (0.009, 0.009), (-0.009, 0.009)], "iron", taper=[0.6, 1.0, 0.9, 0.6], crease=30.0)
    corner = Vector((rx, ry, rz))
    tail_at = Vector((0.0, 0.0, m.lip + pin("c") - CLAP["c"][0] - CLAP["c"][2] + 0.02))
    through = ((corner - tail_at).normalized() - UP).normalized()
    m.hoop(corner + UP * 0.012 + Vector((0, 0, 0.004)), through, 0.028, 0.0105, sides=11)
    m.tie("frame")
    # ------------------------------------------------------------------ the bell in its rawhide
    m.bone("bell", (0, 0, a), (0, 0, a + 0.2))
    m.cast(30)
    shoulder, top_ = m.lip + 0.3564, a - 0.018
    for k, x in enumerate((-0.072, 0.0, 0.072)):                  # three ears in a row
        ear = [(x, 0.040, shoulder - 0.012), (x, 0.043, shoulder + 0.022), (x, 0.030, top_ - 0.008), (x, 0.0, top_), (x, -0.030, top_ - 0.008), (x, -0.043, shoulder + 0.022), (x, -0.040, shoulder - 0.012)]
        m.of_bronze(m.sweep(ear, [(0.0125 * math.cos(math.tau * (i + 0.5) / 7), 0.0115 * math.sin(math.tau * (i + 0.5) / 7)) for i in range(7)], "iron", up=(1, 0, 0), crease=50.0, number=0), 0.10 * k, 0.04 * k)
    m.of_bronze(m.solid(shape.cone(0.100, 0.092, 0.014, 16), "iron", by=move(0, 0, shoulder - 0.008), number=0), 0.45, 0.02)
    m.tie("bell")
    m.clapper(10)
    straps = []
    for k, x in enumerate((-0.072, 0.0, 0.072)):                  # wet rawhide, wound crosswise through each ear and over the beam, shrunk as it dried
        for lay_ in range(2):
            cross, lift, some_ = (1 if lay_ else -1) * 0.0135, 0.0045 * lay_, lambda much=0.003: some(-much, much)
            y0, y1, z0, z1 = 0.010 - 0.0755 - lift, 0.010 + 0.0755 + lift, top_ - 0.026, a + 0.1335 + lift
            line = [(x - cross * 0.3, 0.004, z0 - 0.003 * lay_), (x - cross * 0.6, -0.020 - lift, z0 + 0.006), (x - cross * 1.1, y0 + 0.014, a - 0.004), (x - cross + some_(), y0 - 0.001, a + 0.018), (x + some_(0.004), y0 - 0.0015, a + 0.066),
                    (x + cross + some_(), y0 - 0.0005, z1 - 0.020), (x + cross * 1.1, y0 + 0.016, z1 + 0.001), (x + cross * 0.9 + some_(), y1 - 0.016, z1 + 0.001), (x + cross + some_(), y1 + 0.0015, z1 - 0.020), (x + some_(0.004), y1 + 0.0015, a + 0.066),
                    (x - cross + some_(), y1 + 0.001, a + 0.018), (x - cross * 1.1, y1 - 0.014, a - 0.004), (x - cross * 0.6, 0.030 + lift, z0 + 0.006), (x - cross * 0.3, 0.004, z0 - 0.003 * lay_)]
            line = [Vector(p) for p in line][::-1]
            middle = Vector((x, 0.010, a + 0.05))
            straps.append(m.leather(line, 0.0215, 0.0042, [Vector((0.0, p.y - middle.y, p.z - middle.z)) for p in line]))
        out = -1 if k != 1 else 1                                 # its end, tucked under and left hanging
        m.leather([Vector((x + 0.004 * out, -0.0755, a + 0.072)), Vector((x + 0.010 * out, -0.0805, a + 0.040)), Vector((x + 0.017 * out, -0.0815, a - 0.010 - 0.02 * k)), Vector((x + 0.015 * out, -0.0775, a - 0.046 - 0.02 * k))], 0.017, 0.0036, [Vector((0, -1, 0))] * 4)
    for item in straps:                                           # what lies on the beam stays, what holds the bell goes with it
        beam_, bell_ = item.vertex_groups.new(name="frame"), item.vertex_groups.new(name="bell")
        for v in item.data.vertices:
            share = min(1.0, max(0.0, (a + 0.020 - v.co.z) / 0.045))
            beam_.add([v.index], 1.0 - share, "REPLACE")
            bell_.add([v.index], share, "REPLACE")
    m.tie("frame")
    # ------------------------------------------------------------------ the rope, from the clapper through the ring to the hand
    thick_ = 0.0215
    whole, low, high, last = (corner - tail_at).length + HANG["c"]["slack"], HOLD - 0.060, HOLD + 0.060, 1.300
    bow = [tail_at.lerp(corner, k / 5) - UP * (0.66 * (k / 5) * (1 - k / 5)) for k in range(6)]
    piece = [whole / 5 * 0.998] * 5
    still = hung(bow, lambda t: tail_at, lambda t: [(5, corner)], lambda t: piece)[70]     # how it hangs of itself
    down = [corner, Vector((rx, ry, high)), Vector((rx, ry, low)), Vector((rx, ry, last))]
    names = ["rope_%d" % (k + 1) for k in range(8)]
    for n, p, q in zip(names, still + down[1:], still[1:] + down[1:]):
        m.bone(n, p, q)
    m.wound(tail_at + UP * 0.002, (0, 0, 1), (0.010, 0.010), thick_ * 0.95, 2.6, thick_ * 0.92, 0.005, 0.021, 6, 200)
    m.tie("clapper")
    m.rope(shape.smooth(still, 0.043), thick_, sides=7)
    m.tie_along(still, names[:5])
    m.rope([corner + (still[4] - corner).normalized() * 0.012, corner + Vector((0, 0, -0.001)), corner - UP * 0.02] + [(rx + some(-0.002, 0.002), ry + some(-0.002, 0.002), rz - 0.02 - (rz - 0.02 - high) * k / 3) for k in range(1, 4)], thick_, sides=7)
    m.tie(names[5])
    m.rope([(rx, ry, high + 0.004)] + [(rx + some(-0.002, 0.002), ry + some(-0.002, 0.002), high - (high - last) * k / 6) for k in range(1, 7)], thick_, sides=7)
    m.tie_along(down[1:], names[6:])
    for z in (high + 0.012, low - 0.012):
        m.knot(rx, ry, z, thick_, 2.7)
    m.tie(names[6])
    m.wound((rx, ry, last + 0.010), (0, 0, 1), (thick_ * 0.42, thick_ * 0.42), 0.0066, 4.0, 0.0064, 0.004, 0.018, 5, 40)      # whipped with twine, so that it frays no further
    m.frayed(rx, ry, last + 0.002, 0.070, thick_, 8)
    m.tie(names[7])
    # ------------------------------------------------------------------ where it all is while the hand draws
    tail_of = m.place(tail_at, 1)
    drawn = lambda t: (hand(t) or 0.0) * rest(t)
    above = hung(still, tail_of, lambda t: [(5, corner)], lambda t: [(whole - drawn(t)) / 5 * 0.998] * 5)
    first, second, third = ((q - p).length for p, q in zip(down, down[1:]))
    grip = lambda t: None if hand(t) is None or t < HAS else [(1, down[1] - UP * hand(t)), (2, down[2] - UP * hand(t))]
    below = hung(down, lambda t: corner, grip, lambda t: [first + drawn(t), second, third], kick=(-0.45, -0.30, 0.0))
    return m.finish([(names[:5], above), (names[5:], below)], names[6])


IDEAS = {"bell_a": bell_a, "bell_b": bell_b, "bell_c": bell_c}


def build(name):
    for called, make in (("bell_bronze", bronze), ("bell_oak", oak), ("bell_sally", sally)):
        if not (base.HERE / called / "photographs.json").exists():
            make()
    IDEAS["bell_" + kit.letter(name)](name)
    path = kit.export(name)
    for made in kit.Glb(path).json["materials"]:                 # do the photographs lie as large in the file as they were laid here?
        here, there = bpy.data.materials[made["name"]].get("metres"), made.get("extras", {}).get("metres")
        if here is not None and (there is None or abs(there - here) > 1e-6):
            raise SystemExit("%s: %s covers %s m in the file and %s m here" % (name, made["name"], there, here))
    skins = {made["name"]: surface.tint(kit.SPEC["materials"][made["name"]]["color"]) for made in kit.Glb(path).json["materials"]}
    for one, other in itertools.combinations(sorted(skins), 2):  # the painter (tools/dress.py) tells them apart by their plain colours only
        if np.abs(np.subtract(skins[one], skins[other])).max() < 3e-3:
            raise SystemExit("%s: %s and %s are too much alike, one would be painted as the other" % (name, one, other))
    return kit.check(name)


# ------------------------------------------------------------------------------------------------ at night by the gate, for make/look_night.py
PLACES = {"a": (-2.95, -2.60, 135.0), "b": (-2.80, -3.16, 180.0), "c": (-3.02, -2.45, 115.0)}      # where each stands (x, y), and how it is turned
REACH = (0.26, 0.57)                                             # so far to the right of the eye and ahead of it hangs the rope: BELL in make/arms_moves.py
_last = ["a"]


def ringer(key=None):
    """The place of the one who pulls, as a view for make/look_night.py: (feet, what is looked at, the whole screen). Without a letter: before the bell that at_night() has put there last."""
    x, y, turn = PLACES[key or _last[0]]
    side, ahead = {"a": (0.150, -tip("a")[0]), "b": (tip("b")[0], 0.0), "c": HANG["c"]["ring"][:2]}[key or _last[0]]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    world = lambda p, q: (x + p * c - q * s, y + p * s + q * c)
    return world(side - REACH[0], ahead - REACH[1]), (*world(side - REACH[0], ahead + 9.0), kit.EYE_UP), None


def _arms():
    """Whose hand pulls: finished arms that have the pull among their clips, else the bare ones of make/arms_moves.py, else nobody's."""
    for file in [kit.DRESSED / "arms.glb", *(kit.DRESSED / ("arms_%s.glb" % one) for one in "abc"), kit.OUT / "arms_moves.glb"]:
        if file.exists() and any(clip["name"] == "bell_pull" for clip in kit.Glb(file).json.get("animations", [])):
            return file.stem


def at_night(name, k, second=None):
    """Puts a bell at its place by the gate, at a moment of its pull. k = 1: as the one who pulls it sees it, his hand on the rope."""
    import night
    second = (0.20 if k else 0.0) if second is None else second
    _last[0] = kit.letter(name)
    x, y, turn = PLACES[_last[0]]
    figure = night.Figure(bpy.context.scene.collection, name, turn, pale=False)
    figure.hold("pull", second)
    figure.root.location = (x, y, 0.0)
    arms = _arms() if k else None
    if arms:
        import hands
        before = night.carry

        def carry(world):
            night.carry = before                                 # only for this one picture
            return hands.take(world, arms, "bell_pull", second).hold
        night.carry = carry
    return figure


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for word in words:
        if word in ("bronze", "oak", "sally"):
            globals()[word]()
        elif word == "reckon":
            for key in "abc":
                frames, blows = reckoned(key)
                print(key, "strikes", blows, " ".join("%.0f/%.0f" % (math.degrees(p), math.degrees(q)) for p, q in frames[::3]))
        elif word in IDEAS:
            name = kit.named("bell", word[-1])
            build(name)
            if "pictures" in words:
                kit.pictures(name, ["pull"])
