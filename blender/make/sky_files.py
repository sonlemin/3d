"""The skies and the weather as files that a game can load: panoramas, moon, stars, bow, bolts, rain, splashes, rings, snow, and sky.json with all the numbers.

    blender --background --factory-startup --python-exit-code 1 --python tools/sky_bake.py            first: the maps of the thirteen skies, 25 minutes
    uv run --no-project --with numpy --with pillow --with scipy --with openexr python make/sky_files.py [skies moon stars bow bolts drops splash rings flakes numbers | <sky> ...]
    uv run --no-project --with pillow python make/sky_files.py get                                      brings what is borrowed (below) into work/skyfiles/from/

Everything goes to out/sky/, from the same settings as the pictures of make/weather.py. sky.gdshader and sky.gd, which lie there too, put it together in Godot.

Built after real things, all in the public domain or CC0:
    clouds, dusk, dawn     three photographed skies of Poly Haven (belfast_sunset, kloppenheim_06, overcast_soil), through tools/heaven.py (tools/skies.py brings them)
    the moon               Claude Mellan's engravings of 1635, The Metropolitan Museum of Art, 393543 and 359769
    the stars              the Bright Star Catalogue, 5th edition, Hoffleit and Warren, NASA Goddard 1991: 9,096 real stars, seen from 46 degrees north, looking east
    the bolts              three photographs of NOAA (BOLTS)
    the splash             A. M. Worthington, A Study of Splashes, 1908, Series II: milk into water, 100 cm, photographed with sparks of a few millionths of a second
    the snow               Wilson A. Bentley's photographs of snow crystals, 1902 (FLAKES)
    the rings              reckoned: how small waves run on water (gravity and the skin of the water), not drawn
"""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
MAPS, FROM, OUT = HERE / "work" / "skyfiles", HERE / "work" / "skyfiles" / "from", HERE / "out" / "sky"
WIDE = 4096
LIKE = {"sea": "full"}                                           # these two have the same heaven; only the fog is another one

if __name__ == "__main__" and sys.argv[1:2] != ["get"]:
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    Image.MAX_IMAGE_PIXELS = None


# ------------------------------------------------------------------------------------------------------ small things
def shown(a):
    """From light to the numbers of a screen (sRGB)."""
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.maximum(a, 1e-9), 1 / 2.4) - 0.055)


def step(low, high, a):
    t = np.clip((a - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def rounded(a, seed=1):
    """0..1 to 0..255 with noise of one step before the rounding, so that a slow change of brightness has no edges."""
    chance = np.random.default_rng(seed)
    return np.clip(np.floor(a * 255.0 + chance.random(a.shape, dtype=np.float32)), 0, 255).astype(np.uint8)


def keep(name, picture, mode="RGB", **how):
    OUT.mkdir(parents=True, exist_ok=True)
    new = OUT / ("_new_" + name)
    Image.fromarray(picture, mode).save(new, **how)
    new.replace(OUT / name)
    print("%-22s %5d x %-5d %7.2f MB" % (name, picture.shape[1], picture.shape[0], (OUT / name).stat().st_size / 1e6), flush=True)


def map_of(sky, word):
    """The four parts of a map, joined, at half the size: 4096 x 1024, from the horizon (last row) to the zenith (first row)."""
    import OpenEXR
    parts = []
    for k in range(4):
        with OpenEXR.File(str(MAPS / ("%s_%s_%d.exr" % (sky, word, k)))) as file:
            c = file.channels()
            a = c["RGB"].pixels if "RGB" in c else c["RGBA"].pixels if "RGBA" in c else np.stack([c[n].pixels for n in "RGB"], -1)
            parts.append(np.asarray(a[..., :3], dtype=np.float32))
    a = np.concatenate(parts, 1)
    half = a.shape[1] // WIDE
    return a.reshape(a.shape[0] // half, half, WIDE, half, 3).mean((1, 3))


# ------------------------------------------------------------------------------------------------------ the thirteen panoramas
def whole(upper, ends=-20.0):
    """The lower half: the sky's own colour at the horizon, more and more even from left to right, and true black from `ends` degrees down."""
    rows = upper.shape[0]
    line = upper[-6:].mean(0)
    under = np.zeros_like(upper)
    last = int(-ends / 90.0 * rows) + 1
    for k in range(last):
        share = k / last
        soft = ndimage.gaussian_filter1d(line, 2.0 + 600.0 * share ** 0.6, axis=0, mode="wrap")
        under[k] = soft * (1.0 - step(0.0, 1.0, np.float32(share)))
    return np.concatenate((upper, under), 0)


def skies(only=()):
    told = json.loads((MAPS / "told.json").read_text()) if (MAPS / "told.json").exists() else {}
    for sky in json.loads((MAPS / "settings.json").read_text()):
        if only and sky not in only:
            continue
        of = LIKE.get(sky, sky)
        a = whole(map_of(of, "sky"))
        gain = float(np.percentile(a.max(-1), 99.995))
        keep("sky_%s.jpg" % sky, rounded(shown(a / gain)), quality=98, subsampling=0, optimize=True)
        flat = a.reshape(-1, 3)
        about = {"gain": round(gain, 5), "horizon": [round(float(v), 5) for v in a[1000:1024].mean((0, 1))], "zenith": [round(float(v), 5) for v in a[:200].mean((0, 1))]}
        if of == sky and (MAPS / (sky + "_open_0.exr")).exists():
            o = map_of(sky, "open")[..., 0]
            o = np.concatenate((o, o[-1:] * step(40.0, 0.0, np.arange(1024.0))[:, None]), 0).reshape(1024, 2, 2048, 2).mean((1, 3))
            keep("open_%s.jpg" % sky, rounded(np.clip(o, 0, 1), 2), "L", quality=92, optimize=True)
        if (MAPS / (sky + "_flash_0.exr")).exists():
            f = map_of(sky, "flash")
            f = np.concatenate((f, np.zeros_like(f)), 0).reshape(1024, 2, 2048, 2, 3).mean((1, 3))
            about["flash_gain"] = round(float(np.percentile(f.max(-1), 99.995)), 5)
            keep("flash_%s.jpg" % sky, rounded(shown(f / about["flash_gain"]), 3), quality=92, subsampling=0, optimize=True)
        told[sky] = about
        print("   ", sky, about, flush=True)
        del flat
    (MAPS / "told.json").write_text(json.dumps(told, indent=1))


# ------------------------------------------------------------------------------------------------------ what stands in the sky
DISCS = {"full": ("moon_full.jpg", 1543, 1665, 1421, None), "half": ("moon_last.jpg", 2033, 2087, 1726, (0.10, 0.17))}      # middle and radius: found by tools/plates.py
SIDE, RIM = 1024, 1.03                                           # the disc's radius is half the picture's side, divided by RIM


def moon():
    """The two moons. Colour: how bright the plate is there, in the moon's own faint yellow. Alpha: 1 on the lit side, 0.45 on the dark one (it hides the stars), 0 beside it."""
    for name, (file, x, y, r, night) in DISCS.items():
        r2 = r * RIM
        plate = Image.open(HERE / "work" / "skies" / "engraved" / file).convert("L").crop((round(x - r2), round(y - r2), round(x + r2), round(y + r2)))
        face = np.asarray(plate.resize((SIDE, SIDE), Image.LANCZOS), dtype=np.float32) / 255.0
        soft = ndimage.gaussian_filter(face, 4.0)
        v, u = np.mgrid[-RIM:RIM:SIDE * 1j, -RIM:RIM:SIDE * 1j]
        out = np.hypot(u, v)
        if night:                                                # the dark side is hatched on the plate and black in the sky (as in tools/plates.py)
            low, high = night
            dark, pale = np.median(soft[(u > low) & (u < high) & (out < 0.9)]), np.percentile(soft[out < 0.97], 95.0)
            day = (soft - dark) / (pale - dark)
            lit = np.clip((day - 0.24) / 0.20, 0.0, 1.0) * (u < high - 0.015)
        else:
            dark, pale = np.percentile(soft[out < 0.97], (2.0, 97.0))
            lit = np.ones_like(out)
        face = np.clip((face - dark) / (pale - dark), 0.0, 1.0) * lit
        disc = np.clip((1.0 - out) * SIDE / 2 / RIM + 0.5, 0.0, 1.0)
        rgba = np.stack((face, face * 0.975, face * 0.90, disc * (0.45 + 0.55 * ndimage.gaussian_filter(lit, 2.0))), -1)
        keep("moon_%s.png" % name, (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA", optimize=True)


NORTH, CLOCK = 46.0, 4.7                                         # how far north the bridge stands; the hour of the stars: one in the morning in the middle of November
EAST = 90.0                                                      # the far side of the bridge is the east: there the sun and the moon come up


def stars():
    """The real stars, down to the sixth magnitude, round and soft. Bright ones are a little wider, as the eye sees them."""
    import gzip
    high = WIDE // 2
    sheet = np.zeros((high, WIDE, 3), np.float32)
    count = 0
    for line in gzip.open(FROM / "stars" / "bsc5.dat.gz", "rt", encoding="latin-1"):
        if not line[75:77].strip() or not line[102:107].strip():
            continue                                             # fourteen of the 9,110 are no stars
        ra = (int(line[75:77]) + int(line[77:79]) / 60 + float(line[79:83]) / 3600) * 15.0
        dec = (int(line[84:86]) + int(line[86:88]) / 60 + int(line[88:90]) / 3600) * (-1 if line[83] == "-" else 1)
        weak, tint = float(line[102:107]), float(line[109:114].strip() or 0.4)
        turn, d, n = math.radians(CLOCK * 15.0 - ra), math.radians(dec), math.radians(NORTH)
        up = math.sin(n) * math.sin(d) + math.cos(n) * math.cos(d) * math.cos(turn)
        if up < 0.02:
            continue
        way = math.degrees(math.atan2(-math.cos(d) * math.sin(turn), math.sin(d) * math.cos(n) - math.cos(d) * math.cos(turn) * math.sin(n)))      # from the north by the east
        px, py = ((way - EAST) % 360.0) / 360.0 * WIDE, (0.5 - math.asin(up) / math.pi) * high
        light = 10.0 ** (-0.4 * 0.72 * (weak - 0.6))             # a screen shows less between dark and light than the eye sees: the steps are a little smaller
        wide = 0.62 + 0.55 * min(1.0, light) ** 0.6
        flat = max(0.02, math.sqrt(1.0 - up * up))
        reach_x, reach_y = int(4.0 * wide / flat) + 2, int(4.0 * wide) + 2
        reach_x = min(reach_x, WIDE // 2 - 1)
        xs, ys = np.arange(int(px) - reach_x, int(px) + reach_x + 1), np.arange(max(0, int(py) - reach_y), min(high, int(py) + reach_y + 1))
        spot = np.exp(-(((xs + 0.5 - px) * flat) ** 2)[None, :] / (2 * wide * wide) - ((ys + 0.5 - py) ** 2)[:, None] / (2 * wide * wide))
        warm = min(1.0, max(0.0, (tint + 0.1) / 1.6))            # blue stars and yellow ones, both nearly white
        colour = np.array((0.84 + 0.16 * warm, 0.92, 1.0 - 0.16 * warm), np.float32)
        fades = float(step(0.02, 0.30, np.float32(up)))          # low down the air is thick
        sheet[ys[:, None], xs[None, :] % WIDE] += (spot * min(1.0, light) * fades)[..., None] * colour
        count += 1
    keep("stars.png", rounded(shown(sheet)) * (sheet.max(-1, keepdims=True) > 1e-4), optimize=True)
    print("    %d stars over the horizon" % count)


def bow():
    """The rainbow's strip: from left to right 38 to 55 degrees round the point opposite the sun. Colour: its light, as in tools/heaven.py, bow(). Alpha: how much of the
    sky's own light stays (between the two bows the sky is a little darker)."""
    off = np.linspace(38.0, 55.0, 1024)
    band = lambda middle, wide: np.exp(-((off - middle) / wide) ** 2)
    first = np.stack((band(42.15, 0.62) + 0.16 * band(40.6, 0.5), band(41.45, 0.62), band(40.75, 0.62)), -1)
    second = np.stack((band(50.6, 0.95), band(51.6, 0.95), band(52.7, 0.95)), -1) * 0.24
    inside = (1.0 - step(41.0, 42.6, off)) * 0.055
    dark = step(42.5, 43.2, off) * (1.0 - step(49.4, 50.2, off))
    light = first + second + inside[:, None]
    fade = 1.0 - step(54.3, 55.0, off)[:, None]
    rgba = np.concatenate((shown(light * fade / BOW), 1.0 - 0.10 * dark[:, None]), -1)[None].repeat(16, 0).astype(np.float32)
    keep("rainbow.png", rounded(rgba), "RGBA", optimize=True)


BOW = 1.25                                                       # the strip is divided by this, so that its brightest red is not cut off


BOLTS = {  # file; what is cut out (left, top, right, bottom); where the ground begins; how wide its trunk is at most; from which brightness on it counts, and is full
    "a": ("Lightning_NOAA.jpg", (180, 60, 1000, 1190), 1168, 61, 0.13, 0.46),
    "b": ("Lightning_bolt_Johnston_Iowa_27661834650.jpg", (660, 205, 1700, 1062), 1050, 71, 0.055, 0.34),
    "c": ("Wea00619_11952104403.jpg", (160, 0, 1255, 960), 930, 41, 0.05, 0.36),
}


def bolts():
    """What is thin and bright in a photograph of lightning; cloud and sky are wide, and fall away. Fine branches stay fine and dim, as they are in the photograph."""
    for letter, (file, box, ground, trunk, low, high) in BOLTS.items():
        a = np.asarray(Image.open(FROM / "bolts" / file).convert("RGB"), dtype=np.float32) / 255.0
        a = a.max(-1) * 0.5 + a.mean(-1) * 0.5
        thin = a - ndimage.gaussian_filter(ndimage.grey_opening(ndimage.gaussian_filter(a, 0.7), size=(trunk, trunk)), 6.0)
        thin = thin[box[1]:box[3], box[0]:box[2]]
        seen = np.clip((ndimage.gaussian_filter(thin, 0.6) - low) / (high - low), 0.0, 1.0)
        rows = np.arange(seen.shape[0], dtype=np.float32)
        seen = np.maximum(seen, step(0.88, 0.96, ndimage.gaussian_filter(a, 0.8)[box[1]:box[3], box[0]:box[2]]) * step(0.35, 0.5, rows / len(rows))[:, None])      # low down the trunk burns wider than `trunk`
        marks, count = ndimage.label(ndimage.maximum_filter(seen, size=9) > 0.10)      # grain of the film is small and stands alone
        numbers = np.arange(1, count + 1)
        strong, big = ndimage.maximum(seen, marks, numbers), ndimage.sum(seen > 0.10, marks, numbers)
        seen = seen * np.concatenate(([False], (strong > 0.5) & (big > (0.5 * big.max() if letter == "a" else 260))))[marks]      # beside bolt a another one begins
        seen = seen * step(0.0, 0.10 * len(rows), rows)[:, None] * (1.0 - step(ground - box[1] - 14.0, ground - box[1], rows))[:, None]
        used = np.nonzero(seen.max(0) > 0.1)[0]
        seen = seen[:, max(0, used[0] - 4):used[-1] + 5]
        room = 0.14                                              # air round it for its glow; the foot stands on the lower edge
        tall = seen.shape[0] / (1.0 - room * 0.5)
        big = 1024 / tall
        small = Image.fromarray((seen * 65535).astype(np.uint16).astype(np.int32)).resize((round(seen.shape[1] * big), round(seen.shape[0] * big)), Image.BICUBIC)
        side = round(1024 * room)
        core = np.zeros((1024, small.width + 2 * side), np.float32)
        core[1024 - small.height:, side:side + small.width] = np.clip(np.asarray(small, dtype=np.float32) / 65535.0, 0, 1)
        soft = lambda s: ndimage.gaussian_filter(np.pad(core, ((0, 400), (0, 0)), mode="constant"), s)[:1024]      # the glow goes on under the foot
        glow = 1.1 * soft(5.0) + 2.2 * soft(22.0) + 3.2 * soft(75.0)
        edge = np.minimum(np.minimum(np.arange(core.shape[1]), np.arange(core.shape[1])[::-1])[None] / side, np.arange(1024)[:, None] / (1024 * room * 0.5))
        glow = np.clip(1.0 - np.exp(-glow), 0, 1) * step(0.0, 1.0, edge)
        white = np.stack((0.74 + 0.26 * core, 0.82 + 0.18 * core, np.ones_like(core), core), -1)
        keep("bolt_%s.png" % letter, (white * 255 + 0.5).astype(np.uint8), "RGBA", optimize=True)
        blue = np.stack((np.full_like(glow, 0.70), np.full_like(glow, 0.79), np.ones_like(glow), glow), -1)
        blue = blue.reshape(512, 2, -1, 4)[:, :, :blue.shape[1] // 2 * 2].reshape(512, 2, blue.shape[1] // 2, 2, 4).mean((1, 3))
        keep("bolt_%s_glow.png" % letter, rounded(blue.astype(np.float32), 5), "RGBA", optimize=True)
        print("    bolt_%s: %.3f as wide as high" % (letter, core.shape[1] / 1024))


# ------------------------------------------------------------------------------------------------------ what falls
def wrapped(sheet, x, y, spot):
    """Lays a small picture on the sheet, going round both edges."""
    h, w = spot.shape
    ys, xs = (np.arange(h) + y - h // 2) % sheet.shape[0], (np.arange(w) + x - w // 2) % sheet.shape[1]
    np.maximum.at(sheet, (ys[:, None], xs[None, :]), spot)


def drops():
    """Three depths of rain, straight down (the shader leans them with the wind): red near, long and few; green in the middle; blue far, fine and many. Repeats both ways."""
    chance = np.random.default_rng(1908)
    out = []
    for count, long, wide, weak in ((46, (170, 330), 1.35, 0.45), (170, (80, 170), 0.85, 0.35), (620, (28, 80), 0.55, 0.25)):
        sheet = np.zeros((2048, 1024), np.float32)               # twice the size, then shrunk
        for _ in range(count):
            l, s = int(chance.uniform(*long) * 2), wide * 2 * chance.uniform(0.8, 1.2)
            t = np.linspace(0.0, 1.0, l)
            # a falling drop swings between flat and tall while the eye follows it: its streak is brighter and darker by turns (Garg and Nayar, Photorealistic Rendering of Rain Streaks, 2006)
            swing = 0.78 + 0.22 * np.sin(2 * math.pi * (t * l / chance.uniform(60, 110) + chance.random()))
            along = np.sin(math.pi * t) ** 0.55 * swing * chance.uniform(weak, 1.0)
            across = np.exp(-(np.arange(-8, 9) / s) ** 2)
            wrapped(sheet, int(chance.integers(1024)), int(chance.integers(2048)), (along[:, None] * across[None, :]).astype(np.float32))
        out.append(sheet.reshape(1024, 2, 512, 2).mean((1, 3)))
    a = np.stack(out, -1)
    keep("rain.png", rounded(a / a.max((0, 1)), 7), optimize=True)


CROWNS = {  # Worthington, page 55, Series II: the picture on the page (left, top, right, bottom), and where in it the middle of the crown's foot stands
    1: ((184, 521, 450, 680), (134, 112)), 2: ((590, 650, 879, 830), (159, 139)), 3: ((594, 389, 887, 577), (142, 141)), 4: ((1045, 523, 1369, 704), (164, 150)),
    5: ((270, 1024, 681, 1313), (209, 224)), 6: ((886, 932, 1357, 1425), (209, 372)),
}
AWAY = {5: ((350, 0, 411, 110), (130, 228, 200, 289)), 6: ((375, 85, 471, 330), (90, 384, 340, 493), (0, 440, 471, 493))}      # lamps mirrored in the glass


def splash():
    """A drop's crown in 16 pictures: seven are Worthington's photographs as he took them, in his order and scale. Then the last crown sinks back, thins out, and its beads fly on and fall."""
    page = np.asarray(Image.open(FROM / "splash" / "p0071.jpg").convert("L"), dtype=np.float32) / 255.0
    cut = {}
    for k, (box, foot) in CROWNS.items():
        a = page[box[1] + 7:box[3] - 7, box[0] + 7:box[2] - 7]
        a = np.pad(a, 7, mode="edge")
        a = ndimage.gaussian_filter(a, 1.5)                      # the dots of the printer's screen
        ground = ndimage.gaussian_filter(ndimage.percentile_filter(a[::4, ::4], 30, size=31), 6.0)
        ground = ndimage.zoom(ground, (a.shape[0] / ground.shape[0], a.shape[1] / ground.shape[1]), order=1)[:a.shape[0], :a.shape[1]]
        a = np.clip((a - np.minimum(ground, 0.34) - 0.115) / 0.42, 0.0, 1.0)
        for x0, y0, x1, y1 in AWAY.get(k, ()):
            a[y0:y1, x0:x1] = 0.0
        marks, count = ndimage.label(a > 0.12)                   # beads are kept, specks are not
        size = ndimage.sum(a > 0.12, marks, np.arange(1, count + 1))
        a = a * np.concatenate(([False], size > (26 if k > 4 else 60)))[ndimage.maximum_filter(marks, size=3)]
        edge = np.minimum(np.minimum(np.arange(a.shape[0]), np.arange(a.shape[0])[::-1])[:, None], np.minimum(np.arange(a.shape[1]), np.arange(a.shape[1])[::-1])[None])
        cut[k] = (a * step(6.0, 26.0, edge), foot)

    def laid(k, size, flat=1.0, wide=1.0, part=None):
        a, (fx, fy) = cut[k]
        if part is not None:
            a = a * part
        v, u = np.mgrid[0:512, 0:512].astype(np.float32)
        x, y = (u - 256.0) / (size * wide * 2) + fx, (v - 440.0) / (size * flat * 2) + fy
        return ndimage.map_coordinates(ndimage.gaussian_filter(a, 0.35 / size), (y, x), order=1, cval=0.0)

    frames = [laid(1, 0.62), laid(2, 0.60), laid(3, 0.62), laid(4, 0.62), laid(5, 0.56), laid(5, 0.62), laid(6, 0.53)]
    a, (fx, fy) = cut[6]
    rows, columns = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    marks, count = ndimage.label(a > 0.12)
    beads, loose = [], np.zeros(count + 1, bool)
    for n in range(1, count + 1):                                # what is small and hangs over the crown is a bead; all the rest is the crown
        here = marks == n
        x, y, r = float(columns[here].mean()), float(rows[here].mean()), math.sqrt(float(here.sum()) / math.pi)
        if r < 8.0 and y < fy - 165:
            beads.append((x, y, r))
            loose[n] = True
    wall = ndimage.minimum_filter(~loose[marks], size=3)
    chance = np.random.default_rng(55)
    for turn in range(12):                                       # beads that let go of the crown's teeth as it sinks
        way = chance.uniform(-1, 1)
        beads.append((fx + way * 105, fy - 185 + 25 * abs(way), chance.uniform(2.2, 4.2)))
    v, u = np.mgrid[0:512, 0:512].astype(np.float32)
    for k in range(9):
        t = (k + 1) / 9.0
        sink = laid(6, 0.53, flat=max(0.06, 1.0 - 1.02 * t ** 1.35), wide=1.0 + 0.16 * t, part=wall) * (1.0 - t) ** 0.85
        for x, y, r in beads:
            dx, up = (x - fx) * (1.0 + 0.55 * t), (fy - y) * (1.0 + 0.35 * t) - 260.0 * t * t
            if up > 0:
                q = r * 0.53 * 2 * (1.0 - 0.25 * t)
                sink = np.maximum(sink, 0.85 * np.exp(-(((u - 256 - dx * 1.06) ** 2 + (v - 440 + up * 1.06) ** 2) / (q * q)) ** 1.5) * (1.0 - t ** 3))
        frames.append(sink)
    sheet = np.concatenate([np.concatenate([f.reshape(256, 2, 256, 2).mean((1, 3)) for f in frames[r * 4:r * 4 + 4]], 1) for r in range(4)], 0)
    edge = np.arange(1024) % 256
    edge = step(0.0, 10.0, np.minimum(edge, 255 - edge).astype(np.float32))
    sheet = np.clip(sheet * edge[None] * edge[:, None], 0, 1)
    keep("splash.png", np.concatenate((np.full((1024, 1024, 3), 255, np.uint8), (sheet * 255 + 0.5).astype(np.uint8)[..., None]), -1), "RGBA", optimize=True)


RINGS_TILE, RINGS_TIME, RINGS_SLOPE = 1.0, 0.8, 0.35             # one picture is 1 m of floor; the 16 last 0.8 s and begin anew; a full colour is a slope of 0.35


def rings():
    """Rings of drops on a thin water film, reckoned: every length of wave runs at its own speed, as water's weight and skin have it (w^2 = (g k + s k^3 / d) tanh(k h)), and short
    ones die first. 1 m of floor, 26 drops in 0.8 s, 16 pictures; the end runs into the beginning, and the edges into each other. A normal map (OpenGL: green is up), z is reckoned from x and y."""
    n, chance = 512, np.random.default_rng(3)
    f = np.fft.fftfreq(n, RINGS_TILE / n) * 2 * math.pi
    kx, ky = np.meshgrid(f, f)
    k = np.hypot(kx, ky)
    speed = np.sqrt((9.81 * k + 0.0000728 * k ** 3) * np.tanh(k * 0.004))
    fallen = [(chance.random() * RINGS_TILE, chance.random() * RINGS_TILE, chance.random() * RINGS_TIME, chance.uniform(0.0028, 0.0055), chance.uniform(0.5, 1.0)) for _ in range(26)]
    frames = []
    for number in range(16):
        now, total = number / 16 * RINGS_TIME, np.zeros((n, n), complex)
        for x, y, since, size, strong in fallen:
            t = (now - since) % RINGS_TIME
            shape = -np.exp(-(k * size) ** 2 / 2) * (k * size) ** 2 * size * size
            total += strong * shape * np.cos(speed * t) * np.exp(-(0.9e-5 * k * k + 1.6) * t) * float(1.0 - step(0.62, 0.8, np.float32(t))) * np.exp(-1j * (kx * x + ky * y))
        total *= (n / RINGS_TILE) ** 2
        frames.append((np.real(np.fft.ifft2(1j * kx * total)), np.real(np.fft.ifft2(1j * ky * total))))
    strongest = np.percentile(np.abs(np.stack(frames)), 99.6)
    cells = []
    for sx, sy in frames:
        sx, sy = np.clip(sx / strongest, -1, 1) * RINGS_SLOPE, np.clip(sy / strongest, -1, 1) * RINGS_SLOPE
        long = np.sqrt(1 + sx * sx + sy * sy)
        cells.append(np.stack((-sx / long, sy / long, 1 / long), -1) * 0.5 + 0.5)       # the picture's y runs down, the normal's up
    sheet = np.concatenate([np.concatenate(cells[r * 4:r * 4 + 4], 1) for r in range(4)], 0)
    keep("rings.png", (np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8), optimize=True)


FLAKES = ("Bentley_Snowflake_565", "Bentley_Snowflake_785", "Bentley_Snowflake_815", "Bentley_Snowflake_814", "Bentley_Snowflake_890", "Bentley_Snowflake_872", "Bentley_Snowflake_869")


def flakes():
    """16 flakes. Three are single crystals out of focus; the others are clumps, as most falling snow is: 8 to 40 of Bentley's crystals, each at its own slant, hooked into each other, and soft."""
    crystals = []
    for name in FLAKES:
        a = np.asarray(Image.open(FROM / "snow" / (name + ".jpg")).convert("L"), dtype=np.float32) / 255.0
        a = np.clip((a - 0.16) / 0.62, 0, 1)
        marks, count = ndimage.label(ndimage.uniform_filter(a, 9) > 0.15)
        size = ndimage.sum(np.ones_like(a), marks, np.arange(1, count + 1))
        here = marks == int(np.argmax(size)) + 1                 # the crystal, not the numbers written beside it
        y, x = np.nonzero(here)
        cy, cx, r = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, max(np.ptp(y), np.ptp(x)) / 2 + 4
        a = np.where(ndimage.binary_dilation(here, iterations=3), a, 0)
        v, u = np.mgrid[-1.05:1.05:256j, -1.05:1.05:256j]
        crystals.append(ndimage.map_coordinates(ndimage.gaussian_filter(a, r / 180), (cy + v * r, cx + u * r), order=1, cval=0.0))
    chance = np.random.default_rng(1902)

    def one(field, crystal, x, y, r, turn, slant, slant_way):
        v, u = np.mgrid[0:256, 0:256].astype(np.float32)
        u, v = (u - x) / r, (v - y) / r
        c, s = math.cos(slant_way), math.sin(slant_way)
        u, v = (c * u + s * v) / slant, -s * u + c * v
        c, s = math.cos(turn), math.sin(turn)
        got = ndimage.map_coordinates(ndimage.gaussian_filter(crystals[crystal], 48 / r), ((-s * u + c * v) * 122 + 128, (c * u + s * v) * 122 + 128), order=1, cval=0.0)
        return 1.0 - (1.0 - field) * (1.0 - np.clip(got, 0, 1) * 0.42)

    cells = []
    for cell in range(16):
        field = np.zeros((256, 256), np.float32)
        if cell in (0, 6, 11):
            field = one(field, {0: 0, 6: 3, 11: 1}[cell], 128, 128, 58, chance.uniform(0, 6.28), chance.uniform(0.5, 0.8), chance.uniform(0, 6.28))
            field = ndimage.gaussian_filter(field, 4.0)
        else:
            many, long, way = int(chance.integers(14, 40)), chance.uniform(0.45, 1.0), chance.uniform(0, 3.14)
            placed = [(0.0, 0.0)]
            for _ in range(many):                                # each new one hangs on one that is there
                bx, by = placed[int(chance.integers(len(placed)))]
                a, d = chance.uniform(0, 6.28), chance.uniform(12, 26)
                x, y = bx + math.cos(a) * d, by + math.sin(a) * d * long
                if math.hypot(x, y) < 84:
                    placed.append((x, y))
            mx, my = np.mean(placed, 0)
            for x, y in placed:
                x, y = x - mx, y - my
                field = one(field, chance.integers(len(crystals)), 128 + math.cos(way) * x - math.sin(way) * y, 128 + math.sin(way) * x + math.cos(way) * y,
                            chance.uniform(13, 27), chance.uniform(0, 6.28), chance.uniform(0.3, 1.0), chance.uniform(0, 6.28))
            field = ndimage.gaussian_filter(field, chance.uniform(1.8, 3.0))
        cells.append(field / max(0.5, float(np.percentile(field[field > 0.05], 97))))
    sheet = np.concatenate([np.concatenate(cells[r * 4:r * 4 + 4], 1) for r in range(4)], 0)
    edge = np.arange(1024) % 256
    edge = step(0.0, 14.0, np.minimum(edge, 255 - edge).astype(np.float32))
    sheet = np.clip(sheet * edge[None] * edge[:, None], 0, 1)
    keep("snow.png", np.concatenate((np.full((1024, 1024, 3), 255, np.uint8), (sheet * 255 + 0.5).astype(np.uint8)[..., None]), -1), "RGBA", optimize=True)


# ------------------------------------------------------------------------------------------------------ the numbers
FLOOR, MIST = (0.0191, 0.0191, 0.0228), {"red": 0.020, "green": 0.022, "blue": 0.027, "thin": 0.008, "low": 0.060, "top": -4.0, "soft": 6.0, "sea": 0.0, "glow": 0.012}      # tools/ink.py
RINGS = {0: {"radius": 2.2, "tile": [1.0, 2.0], "cut": 0.86}, 1: {"radius": 5.0, "tile": [3.0, 6.0], "cut": 0.30}, 2: {"radius": 12.0, "tile": [6.0, 12.0], "cut": 0.20}}
CLOUDS = {"night": {"turns": 1}, "rain": {"turns": 2}, "storm": {"turns": 3}, "fog": {"turns": 0}, "smog": {"turns": 0}, "snow": {"turns": 1}, "rainbow": {"turns": 1}}
STILL = {"dusk": (147, 4, 0.45), "pale": (14, 9, 0.45), "dawn": (14, 9, 0.45)}      # where the photograph's own sun is, and how wide round it the clouds stand


def way(across, up):
    """A direction in Godot: `across` degrees from the far side (-z) to the warden's right (+x), `up` over the horizon."""
    a, u = math.radians(across), math.radians(up)
    return (math.sin(a) * math.cos(u), math.sin(u), -math.cos(a) * math.cos(u))


def r(v, n=5):
    return [round(float(x), n) for x in v] if isinstance(v, (list, tuple, np.ndarray)) else round(float(v), n)


def light(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def even_light(sky, gain, floor, above, below):
    """The even light of the pictures is `floor` + a mix from `below` to `above` by how far a surface looks up. What the panorama itself would give is reckoned out of its
    picture, and the difference is added to it, in the shader, only for the light on things. So wet wood mirrors the true sky, and the even light stays as it was drawn."""
    a = np.asarray(Image.open(OUT / ("sky_%s.jpg" % sky)).resize((256, 128), Image.BOX), dtype=np.float32) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) * gain
    t = (np.arange(128) + 0.5) / 128 * math.pi
    y, area = np.cos(t)[:, None, None], (np.sin(t) / np.sin(t).sum() / 256)[:, None, None]
    mean, slope = (a * area).sum((0, 1)), 3.0 * (a * y * area).sum((0, 1))
    flat, lean = np.array(floor) + (np.array(above) + np.array(below)) / 2, (np.array(above) - np.array(below)) / 2
    for share in np.arange(1.0, 0.0, -0.05):
        middle, up = flat - share * mean, 1.5 * lean - share * slope
        if (a * share + middle + up * y).min() > -0.0005:
            break
    whole_light = np.maximum(0.0, a * share + middle + up * y)
    height, weight = y[:, 0, 0], area[:, 0, 0]
    ring = lambda low, high: (whole_light * area)[(height > low) & (height < high)].sum((0, 1)) / (weight[(height > low) & (height < high)].sum() * 256)
    return {"share": r(share, 2), "middle": r(middle), "up": r(up)}, ring(0.7, 1.0), ring(-0.45, 0.10)


def numbers():
    """sky.json: everything the game sets for each sky, in Godot's own terms."""
    told, skies = json.loads((MAPS / "told.json").read_text()), json.loads((MAPS / "settings.json").read_text())
    sight = json.loads((MAPS / "sight.json").read_text()) if (MAPS / "sight.json").exists() else {}
    drawn = json.loads((HERE / "work" / "weather" / "how_far.json").read_text())
    out = {"about": {
        "axes": "Godot: -z is the far side, where the dead come from; +x the warden's right; +z the town. The middle column of every panorama is +z (tried in Godot 4.7.2).",
        "light": "All colours are light (linear), not sRGB: a Color for Godot is Color(r, g, b).linear_to_srgb(). Tone mapping LINEAR, exposure 1, no glow, no adjustments: then the numbers give the drawn pictures.",
        "multiply": "A panorama is stored as bright as it can be; its light is the picture times this (PanoramaSkyMaterial: energy_multiplier).",
        "import": "Import the skies as Lossless or VRAM Uncompressed, with mipmaps: the picture's fine noise keeps the night from showing steps, and a compressed format takes it out.",
        "ears": "Rain and thunder must not hide the cries: no loudness is set here. The bolt stands 420 m off, so its thunder comes 1.2 s after the light."},
        "low": {"what": "for weak graphics cards", "sky_size": 32, "clouds_move": False, "fog_body": False, "near_ring": True, "far_rain_times": 2.4, "falls_share": 0.35, "shadow_size": 2048, "overlay": False},
        "high": {"sky_size": 128, "clouds_move": True, "fog_body": True, "near_ring": False, "far_rain_times": 1.0, "falls_share": 1.0, "shadow_size": 4096, "overlay": True},
        "skies": {}}
    for sky, about in skies.items():
        mist, heaven, far, fog, falls = {**MIST, **about.get("mist", {})}, about["heaven"], about.get("far"), about.get("fog"), about.get("falls", {})
        floor = [f * mist.get("floor", 1.0) for f in FLOOR]
        above, below = (far["above"], far["below"]) if far else ((0, 0, 0), (0, 0, 0))
        gain = told[sky]["gain"]
        air = [mist["red"], mist["green"], mist["blue"]]
        even, over, level = even_light(sky, gain, floor, above, below)
        one = {"panorama": "sky_%s.jpg" % sky, "multiply": gain, "even_light": even}
        flat = [f + (a + b) / 2 for f, a, b in zip(floor, above, below)]
        if sky in CLOUDS:
            one["clouds"] = {"whole_turns_an_hour": CLOUDS[sky]["turns"]}
        else:
            at = heaven["moon"]["at"] + [0.30] if "moon" in heaven else STILL[sky]
            slow = 0.0025 if "moon" in heaven else 0.0015
            one["clouds"] = {"wind": r([slow, -0.35 * slow], 5), "period": 72, "still_at": r(way(at[0], at[1])), "still_wide": at[2]}
        if far:
            one["light"] = {"what": {"dawn": "the sun", "rainbow": "the sun", "dusk": "the last red of the sky", "pale": "the light before the sun", "storm": "lightning: 0, and `energy` at a stroke"}.get(sky, "the moon"),
                            "from": r(way(*far["at"])), "across_up": far["at"], "energy": far["power"], "colour": far["colour"], "angular_distance": far["soft"], "shadow": True,
                            "in_the_fog": r((1.1 if far["at"][1] > 20 else 0.015) * fog.get("far", 1.0), 3) if fog else 0.0, "specular": 0.5 if mist.get("wet") else 1.0}
        if heaven.get("stars"):
            one["stars"] = {"picture": "stars.png", "strength": heaven["stars"]}
        if "moon" in heaven:
            m = heaven["moon"]
            d = np.array(way(*m["at"]))
            right = np.cross(d, (0.0, 1.0, 0.0))
            right /= np.linalg.norm(right)
            up, a = np.cross(right, d), math.radians(m["tilt"])
            one["moon"] = {"picture": "moon_%s.png" % ("full" if m["face"] == "full" else "half"), "at": r(d), "across_up": m["at"], "right": r(right * math.cos(a) + up * math.sin(a)),
                           "up": r(up * math.cos(a) - right * math.sin(a)), "half_width_degrees": m["size"], "strength": m["bright"]}
        if "moon" in heaven or "bow" in heaven or heaven.get("stars"):
            one["open"] = "open_%s.jpg" % LIKE.get(sky, sky)
        if "bow" in heaven:
            b = heaven["bow"]
            one["rainbow"] = {"picture": "rainbow.png", "from_degrees": 38, "to_degrees": 55, "picture_times": BOW, "strength": b["much"], "middle": r([-v for v in way(*b["sun"])]), "sun_across_up": b["sun"]}
        f = {"thin": 0.004, "bank": 0.0, "bank_foot": -0.5, "bank_high": 2.2, "gorge": 0.0, "gorge_top": -5.0, "gorge_soft": 3.0, "gorge_fall": 0.0, "gorge_light": 1.0, "town": 0.0, "deck": 0.0, "size": 4.5, "torn": 0.75, "billows": 0.0,
             "billow": 9.0, "colour": (0.92, 0.94, 1.0), "even": (0, 0, 0), "along": 0.45, "lamps": 1.0, "carried": 0.25, "far": 0.0, "beyond": 0.0}
        if fog:
            f = {**f, "far": 1.0, **fog}
            if far and far["at"][1] < 20:                        # a low sun stands behind the ridge: it does not reach the fog, and the fog is as light on all sides
                f["along"] = 0.2
            gate, lantern = 0.45 * f["lamps"], 0.66 * f["lamps"] * f["carried"]
        else:                                                    # the mist of tools/ink.py: thin, with a glow round the gate's lamp, and black in the deep
            f = {**f, "thin": mist["thin"], "even": air, "gorge": mist["low"], "gorge_top": mist["top"], "gorge_soft": 0.0, "gorge_fall": mist["soft"], "gorge_light": mist["sea"], "deck": 0.30 / 2.2}      # deck: the drawn wisps, one sheet of 0.30 every 2.2 m
            dark = mist["low"] * math.exp((mist["top"] - 1.0) / mist["soft"])               # of the black mist, this much still lies at the height of a man's chest: it hides the dead
            f["beyond"] = r(80 + 3 / (mist["thin"] + dark), 0)
            gate, lantern = GLOW * mist["glow"] / mist["thin"], WISPS
        sky_up = [(1 - f["along"]) * o + f["along"] * v for o, v in zip(over, level)]      # Godot's fog takes the sky's light so: some from above, some from where one looks
        inject = 0.95 * light(f["even"]) / light(sky_up)
        tint = [(e * 0.95 / (u * inject)) ** 0.85 for e, u in zip(f["even"], sky_up)]     # its own light is not quite the sky's colour: the body takes most of the difference
        body = [c * t for c, t in zip(f["colour"], tint)]
        body = [c / max(1.0, *body) for c in body]
        inject = 0.95 * light(f["even"]) / light([c * u for c, u in zip(body, sky_up)])
        if sky in TUNED:
            body = [c * t for c, t in zip(body, TUNED[sky])]
            inject, body = inject * max(body), [c / max(body) for c in body]
        one["fog_body"] = {**{k: f[k] for k in ("thin", "bank", "bank_foot", "bank_high", "gorge", "gorge_top", "gorge_soft", "gorge_fall", "gorge_light", "town", "deck", "size", "torn", "billows", "billow", "along", "beyond")}, "colour": r(body, 3),
                           "sky_in_the_fog": r(inject, 3), "on_the_sky": 1.0 if fog else 0.3, "wind": [0.25, -0.1], "length": 80, "gate_in_the_fog": r(gate, 3), "lantern_in_the_fog": r(lantern, 3)}
        glow = [0.06 * far["power"] * c for c in far["colour"]] if far and fog else (0, 0, 0)
        thick, own = (f["thin"] + 0.5 * f["bank"], [e + g for e, g in zip(f["even"], glow)]) if fog else (f["thin"] + dark, [c * (f["thin"] + dark * mist["sea"]) / (f["thin"] + dark) for c in air])
        one["fog_plain"] = {"density": r(thick, 4), "colour": r(own), "sea_top": f["gorge_top"] if fog and f["gorge"] else None, "sea_soft": f["gorge_soft"], "sea": f["gorge"]}
        wet, lies = mist.get("wet", 0.0), mist.get("snow", 0.0)
        one["surfaces"] = {"wet": wet, "albedo_times": r(1.0 - 0.44 * wet, 3), "in_puddles_times": r((1.0 - 0.44 * wet) * (1.0 - 0.30 * wet), 3), "roughness": 0.21 if wet else None, "roughness_in_puddles": 0.10 if wet else None,
                           "rings": mist.get("rain", 0.0), "rings_picture": "rings.png", "rings_metres": RINGS_TILE, "rings_seconds": RINGS_TIME, "rings_pictures": [4, 4],
                           "snow": lies, "snow_colour": [0.72, 0.75, 0.80], "snow_roughness": 0.85, "snow_where_up_is_over": [0.52, 0.80]}
        up_light = far["above"] if far else (0, 0, 0)
        lit, lit_snow = [1.4 * m + 0.5 * a for m, a in zip(air, up_light)], [5.5 * m + 0.5 * a for m, a in zip(air, up_light)]
        if "rain" in falls:
            near, away, drops_ = {**{"count": 5200, "much": 0.85, "long": 0.34}, **falls["rain"].get("near", {})}, {**{"count": 7000, "much": 0.5}, **falls["rain"].get("far", {})}, falls["rain"].get("splashes", 5200)
            share = near["count"] / 5200
            one["rain"] = {"speed": 8.5, "wind": [1.1, -0.35], "even": r(lit), "lamps": 0.11,
                           "near": {"count": near["count"], "box": [18, 11, 18], "long": near["long"], "wide": 0.0016, "strength": near["much"]},
                           "far": {"picture": "rain.png", "rings": [{**RINGS[k], "channel": k, "high": high, "strength": r(away["much"] * (0.55, 0.5, 0.42)[k], 3), "cut": r(1 - (1 - RINGS[k]["cut"]) * min(1.0, share + 0.15), 3)} for k, high in ((0, 5.0), (1, 9.0), (2, 16.0))], "only_low": [0]},
                           "splashes": {"picture": "splash.png", "pictures": [4, 4], "spots": round(drops_ * 0.35), "beat": 0.55, "life": 0.13, "alive": round(drops_ * 0.35 * 0.13 / 0.55), "size": 0.075, "box": [4.9, 26], "ground": [0.0, 0.0, -17.0, -10.0], "strength": 0.8}}
        if "snow" in falls:
            one["snow"] = {"picture": "snow.png", "pictures": [4, 4], "speed": 1.0, "wind": [0.35, -0.12], "even": r(lit_snow), "lamps": 0.21,
                           "depths": [{"count": c, "box": [2 * b, h, 2 * b], "size": r(s, 4), "strength": m} for c, b, h, s, m in ((9000, 5, 7, 0.0160, 1.0), (26000, 13, 12, 0.0250, 0.7), (24000, 42, 26, 0.0400, 0.6))]}
        if "bolt" in about:
            b, rgb = about["bolt"], heaven["flash"]["colour"]
            one["lightning"] = {"flash_picture": "flash_storm.jpg", "flash_multiply": told[sky]["flash_gain"], "bolts": {k: {"picture": "bolt_%s.png" % k, "glow": "bolt_%s_glow.png" % k, "wide_by_high": w} for k, w in BOLT_WIDE.items()},
                                "across": b["at"][0], "far_away": b["far"], "high": b["high"], "thunder_after": round(b["far"] / 343.0, 2), "colour": rgb,
                                "strokes": [{"second": 1.3, "strength": 0.75, "bolt": None}, {"second": 3.6, "strength": 1.0, "bolt": "a"}], "then_every": [18, 40],
                                "swell": [[-0.06, 0.0], [0.04, 1.0], [0.16, 0.80], [0.42, 0.34], [0.95, 0.07], [1.35, 0.0]], "bolt_seen": [-0.10, 0.75], "never_closer_than": 1.5,
                                "rule": "One breath of light for each stroke: up in a tenth of a second, gone in 1.35 s. Never two within 1.5 s, and never white over the whole picture."}
        lamps = about.get("lamps", {})
        one["lamps"] = {"gate_energy": lamps.get("gate", {}).get("energy", 4.0), "lantern_energy": lamps.get("lantern", {}).get("energy", 1.6), "windows_times": mist.get("windows", 1.0)}
        one["the_dead_are_seen"] = {"metres_in_the_drawn_pictures": drawn.get(sky, {}).get("as far as"), **sight.get(sky, {})}
        out["skies"][sky] = one
    OUT.mkdir(parents=True, exist_ok=True)
    new = OUT / "_new_sky.json"
    new.write_text(json.dumps(out, indent=1) + "\n")
    new.replace(OUT / "sky.json")
    print("sky.json", len(out["skies"]), "skies,", (OUT / "sky.json").stat().st_size, "bytes")


# The fog's colour, corrected once: the same places of the drawn picture and of Godot's, divided (light, red green blue)
TUNED = {"smog": (0.67, 0.85, 1.30), "dusk": (1.28, 0.88, 0.73), "full": (0.92, 0.82, 0.73), "sea": (0.98, 0.89, 0.82), "half": (1.2, 1.2, 1.1), "dawn": (1.25, 1.30, 1.0)}
WISPS = 0.9                                                      # how strongly the warden's lantern shines in the wisps on the deck, in Godot's fog
GLOW = 0.6                                                       # tools/ink.py's glow round a lamp, in Godot's fog: found by eye beside the drawn pictures
BOLT_WIDE = {"a": 0.886, "b": 1.385, "c": 1.059}                 # as bolts() says


# ------------------------------------------------------------------------------------------------------ what is borrowed
COMMONS = {  # everything here is in the public domain; the numbers of BOLTS belong to pictures of exactly these widths
    "bolts/Lightning_NOAA.jpg": ("Lightning NOAA.jpg", 0), "bolts/Lightning_bolt_Johnston_Iowa_27661834650.jpg": ("Lightning bolt, Johnston, Iowa (27661834650).jpg", 1920),
    "bolts/Wea00619_11952104403.jpg": ("Wea00619 (11952104403).jpg", 1280), **{"snow/Bentley_Snowflake_%d.jpg" % k: ("Bentley Snowflake %d.jpg" % k, 960) for k in (565, 785, 815, 814, 890, 872, 869)},
}
STARS = "http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz"
BOOK = "https://archive.org/download/studyofsplashes00wortrich/studyofsplashes00wortrich.pdf"      # the page with Series II (page 55) is the 71st leaf, "p0071.jpg"


def get():
    """Brings what is missing into work/skyfiles/from/. Wikimedia asks for small pictures and few calls; the splash's page is taken out of the book with pymupdf."""
    import time
    import urllib.parse
    import urllib.request
    def fetch(address):
        return urllib.request.urlopen(urllib.request.Request(address, headers={"User-Agent": "model-reference-fetcher/1.0"}), timeout=180).read()
    for name, (title, wide) in COMMONS.items():
        file = FROM / name
        if not file.exists():
            ask = {"action": "query", "format": "json", "titles": "File:" + title, "prop": "imageinfo", "iiprop": "url", **({"iiurlwidth": wide} if wide else {})}
            page = next(iter(json.loads(fetch("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(ask)))["query"]["pages"].values()))
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(fetch(page["imageinfo"][0]["thumburl" if wide else "url"]))
            print("got", name)
            time.sleep(3)
    stars_, leaf = FROM / "stars" / "bsc5.dat.gz", FROM / "splash" / "p0071.jpg"
    if not stars_.exists():
        stars_.parent.mkdir(parents=True, exist_ok=True)
        stars_.write_bytes(fetch(STARS))
        print("got the stars")
    if not leaf.exists():
        import pymupdf                                           # uv run --with pymupdf
        leaf.parent.mkdir(parents=True, exist_ok=True)
        book = pymupdf.open(stream=fetch(BOOK), filetype="pdf")
        big = 1452 / book[70].rect.width                         # CROWNS counts in this size
        book[70].get_pixmap(matrix=pymupdf.Matrix(big, big)).save(str(leaf), jpg_quality=92)
        print("got the splash's page")


if __name__ == "__main__":
    words = sys.argv[1:]
    names = [w for w in words if w != "get" and w in json.loads((MAPS / "settings.json").read_text())]
    jobs = [w for w in words if w not in names] or (["skies"] if names else [])
    for job in jobs:
        skies(names) if job == "skies" else globals()[job]()
