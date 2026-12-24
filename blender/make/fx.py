"""fx.py: the game's effects as files: pictures that move, and a small volume of fog. Everything in out/fx/ but the two shaders and the script comes from here.

    uv run --no-project --with numpy --with scipy --with numba --with pillow python make/fx.py swirl dust_fall dust_burst smoke fog_card fog_noise
    ... make/fx.py try:swirl        the same at half the cells, in two minutes, only to look at: work/fx/try/
    ... make/fx.py book:swirl       only the pictures once more, from what was reckoned before (again:swirl does it for a try)
    ... make/fx.py footfall         the picture of a step on a plank, for "Cues everywhere"

Made after these real things. They were only looked at; nothing of them is in the files. All stand at https://commons.wikimedia.org/wiki/File:<name>
    swirl       the smoke a landing aeroplane leaves turning behind its wing: few broad arms round an open eye, drawn thin toward the rim: Airplane_vortex_edit.jpg (NASA Langley);
                the turning clouds of Leonardo's Deluge: Leonardo_da_Vinci_-_RCIN_912378,_A_deluge_c.1517-18.jpg
    dust_fall   sand that runs off a ledge of rock: Sandfall_in_Antelope_Canyon_-_panoramio.jpg; but a joint of mortar gives small loads with gaps between them, crumbs and hanging dust
    dust_burst  a wall that is blown down: dust comes out of several mouths at once, in heads, dark hollows between them, stones ahead of it on tails:
                Avtex_Fiber_Boiler_House_(050919-A-1111A-019)_(2901298383).jpg and the pictures of the same second beside it (U.S. Army Corps of Engineers)
                smoke in a dark room with one lamp beside it: bright on the lamp's side, dark hollows, torn ends: 091202-M-1558F-247_(4168459255).jpg (US Marines)
    smoke       a house in the cold: a narrow neck at the pot that rolls up into heads, leans and thins: 2017_Dom_w_Wojborzu.jpg, A_sauna_in_Vahto,_Finland.jpg
    fog_card    a bank over a beach: a soft top in steps, no edge anywhere: Fog_bank_forms_over_Mattole_Beach_(54103457971).jpg
    footfall    the pack's own plank, out/plank_*.glb and its ink lines
"""
import json
import math
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent.parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE / "work" / "fx" / "numba"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fx_fluid as fluid
import numpy as np
import scipy.ndimage as nd
from PIL import Image

OUT, WORK, F32 = HERE / "out" / "fx", HERE / "work" / "fx", np.float32
TAU = 2.0 * math.pi


def soft(low, high, a):
    t = np.clip((a - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lumps(cells, metre, size, seed, flat=1.0, fine=0.0):
    """Noise between about -1 and 1 with lumps about `size` metres wide; `flat`: so many times flatter than wide; `fine`: with smaller ones on them."""
    chance = np.random.default_rng(seed)
    k = [np.fft.fftfreq(n, metre) for n in cells[:-1]] + [np.fft.rfftfreq(cells[-1], metre)]
    k = np.meshgrid(*k, indexing="ij")
    far = np.sqrt((k[0] * (1.0 / flat if len(cells) == 3 else 1.0)) ** 2 + sum(a * a for a in k[1:])) * size
    band = np.exp(-(far / 0.75) ** 2) * far
    if fine:
        band = band + fine * far * np.exp(-(far / 2.6) ** 2) * 0.4
    out = np.fft.irfftn(np.fft.rfftn(chance.normal(size=cells)) * band, s=cells, axes=range(len(cells)))
    return (out / (2.0 * out.std())).astype(F32)


def told(name, k, many, began):
    if k % max(1, many // 10) == 0:
        print("%s: %d of %d, %.0f s" % (name, k, many, time.time() - began), flush=True)


def looped(taken, many, over):
    """The end goes over into the beginning: picture k of the first `over` is mixed out of k and k + many."""
    out = []
    for k in range(many):
        if k < over:
            w = soft(0.0, 1.0, (k + 0.5) / over)
            a = math.sqrt(w), math.sqrt(1.0 - w)                      # two things that have nothing to do with each other: so mixed they keep their contrast
            n = 1.0 / (a[0] + a[1]) ** 0.55
            out.append({key: (taken[k][key] * a[0] + taken[k + many][key] * a[1]) * n if key == "stuff" else taken[k][key] * w + taken[k + many][key] * (1.0 - w) for key in taken[k]})
        else:
            out.append(taken[k])
    return out


# ------------------------------------------------------------------------------------------------------------ pictures into files
BORDER = 2


def spread(light, share):
    """Where nothing hangs in the air there is no light on it either: such spots take over what their neighbours have, or a dark seam stands round every wisp."""
    out, left = np.zeros_like(light), np.ones(share.shape, dtype=F32)
    for wide in (0.7, 2.5, 8.0, 26.0):
        near = nd.gaussian_filter(share, wide, mode="nearest")
        mean = np.stack([nd.gaussian_filter(light[..., c] * share, wide, mode="nearest") for c in range(light.shape[-1])], -1) / (near[..., None] + 1e-7)
        sure = left * np.clip(near * 60.0, 0.0, 1.0)
        out += mean * sure[..., None]
        left = left - sure
    whole = (light * share[..., None]).sum((0, 1)) / (share.sum() + 1e-6)
    return out + whole * left[..., None]


def smaller(a, by):
    h, w = a.shape[0] // by, a.shape[1] // by
    return a[:h * by, :w * by].reshape(h, by, w, by, -1).mean((1, 3))


def relief(f, share, much, deep):
    """A thick cloud with the lamp beside the eye is one flat patch, if one asks only whether the light gets there. A real one shows its lumps: a side that turns away
    from the light, and a hollow between two lumps, throw less back. So the light from the front and from behind is weakened by how the cloud's face lies (from
    how deep it is, `deep` metres for the whole box) and by how open the spot is to all sides."""
    face = nd.gaussian_filter(f[..., 9] * share, 1.2) / (nd.gaussian_filter(share, 1.2) + 1e-3) * deep[0]
    down, right = np.gradient(face, deep[1])
    turned = 1.0 / np.sqrt(1.0 + 0.8 * (down * down + right * right))
    open_ = np.clip(f[..., 1:5].mean(-1) / 0.62, 0.0, 1.0)
    weaker = (1.0 - much) + much * turned * (0.45 + 0.55 * open_)
    f = f.copy()
    f[..., 5:7] *= weaker[..., None]
    return f


def book(name, frames, across, about, folder=None, lights=2, moves=4, fade=(6, 6, 6)):
    """Lays the pictures of seen() into the files <name>_thick, _light_a, _light_b and _move.png. frames: [down, right, 10] each; `lights`, `moves`: how many
    times smaller those files are; `fade`: over how many pixels it ends at the top, the bottom and the sides. Gives what the game has to know, for fx.json."""
    folder = folder or OUT
    folder.mkdir(parents=True, exist_ok=True)
    cut = [(n + 2 * BORDER) % 8 for n in frames[0].shape[:2]]          # a try at half the cells does not divide evenly
    frames = [f[cut[0] // 2:f.shape[0] - (cut[0] + 1) // 2, cut[1] // 2:f.shape[1] - (cut[1] + 1) // 2] for f in frames]
    h, w = frames[0].shape[0] + 2 * BORDER, frames[0].shape[1] + 2 * BORDER
    down = -(-len(frames) // across)
    edge = lambda n, one, two: soft(0.0, 1.0, (np.arange(n) + 0.5) / max(one, 0.5)) * soft(0.0, 1.0, (n - np.arange(n) - 0.5) / max(two, 0.5))
    frame_ = (edge(h - 2 * BORDER, fade[0], fade[1])[:, None] * edge(w - 2 * BORDER, fade[2], fade[2])[None, :]).astype(F32)
    thick = np.zeros((down * h, across * w), dtype=np.uint8)
    light = [np.zeros((down * h // lights, across * w // lights, 3), dtype=np.uint8) for _ in "ab"]
    move = np.full((down * h // moves, across * w // moves, 3), 128, dtype=np.uint8)
    fast = max(0.05, float(np.percentile(np.concatenate([np.abs(f[::3, ::3, 7:9][f[::3, ::3, 0] > 0.08]).ravel() for f in frames]), 99.7)))
    byte = lambda a: np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8)
    for k, f in enumerate(frames):
        y, x = k // across * h, k % across * w
        f = np.pad(f, ((BORDER, BORDER), (BORDER, BORDER), (0, 0)))
        share = f[..., 0] * np.pad(frame_, BORDER)
        thick[y:y + h, x:x + w] = byte(share)
        lit = spread(f[..., 1:7], share)
        lit = smaller(lit, lights)
        a, b, c, d = y // lights, (y + h) // lights, x // lights, (x + w) // lights
        light[0][a:b, c:d], light[1][a:b, c:d] = byte(lit[..., :3]), byte(lit[..., 3:])
        go = smaller(spread(f[..., 7:10], share), moves)
        a, b, c, d = y // moves, (y + h) // moves, x // moves, (x + w) // moves
        move[a:b, c:d, 0] = np.clip(128.0 + 127.0 * go[..., 0] / fast, 0, 255).astype(np.uint8)
        move[a:b, c:d, 1] = np.clip(128.0 - 127.0 * go[..., 1] / fast, 0, 255).astype(np.uint8)      # up is more
        move[a:b, c:d, 2] = byte(go[..., 2])
    for word, image in (("thick", thick), ("light_a", light[0]), ("light_b", light[1]), ("move", move)):
        Image.fromarray(image).save(folder / ("%s_%s.png" % (name, word)), optimize=True)
    size = sum((folder / ("%s_%s.png" % (name, w_))).stat().st_size for w_ in ("thick", "light_a", "light_b", "move"))
    told_ = {"across": across, "down": down, "pictures": len(frames), "border": BORDER, "cell": [w, h], "move": round(fast, 4), **about}
    (WORK / ("%s.json" % name)).write_text(json.dumps(told_))
    print("book: %s, %d pictures of %d x %d, %.2f MB, hides at most %.2f, 99.7 %% move under %.2f m/s" % (name, len(frames), w, h, size / 1e6, thick.max() / 255.0, fast), flush=True)
    return told_


# ------------------------------------------------------------------------------------------------------------ the swirl
SWIRL = {"wide": 6.2, "layers": 64, "many": 64, "fps": 12, "over": 14, "rim": 2.6, "rim_speed": 2.1}
ARMS = ((0.3, 2.0, 1.0, 0.36), (3.45, 1.5, 0.9, 0.25), (5.35, 0.75, 0.6, 0.12))      # where a bank of fog begins (round the ring), how far it goes round, how thick it is, how broad


def swirl_wind(z, y, x):
    """The wind a big thing makes that circles over the fog: round and round, slowly inward along the underside, up round the middle, and a little down in the
    middle itself, as in the eye of a storm. Seen from a place that turns with the rim. Gives [z, y, x, 3], metres a second, and the turning, radians a second."""
    pace = SWIRL["rim_speed"] / SWIRL["rim"]
    Y, X = np.meshgrid(y, x, indexing="ij")
    r = np.sqrt(X * X + Y * Y) + 1e-4
    round_ = 2.17 * (1.0 - np.exp(-(r / 0.55) ** 2)) * (r / 2.6 + 0.15) ** -0.25
    line = np.linspace(0.0, 6.0, 3000)
    up = np.exp(-((line - 0.80) / 0.28) ** 2) - 0.45 * np.exp(-(line / 0.30) ** 2)
    flux = np.concatenate([[0.0], np.cumsum(0.5 * (up[1:] * line[1:] + up[:-1] * line[:-1]) * np.diff(line))])
    up, flux = up / flux[-1], flux / flux[-1]
    high = z[-1] + (z[1] - z[0]) / 2
    a = np.linspace(0.0, 1.0, 400)
    way = np.sin(np.pi * a) ** 1.2 * (1.25 - 0.9 * a)
    way /= way.mean()
    through = np.cumsum(way) / len(way)
    comes, rises = np.interp(z / high, a, way) / high, np.interp(z / high, a, through)
    much = 0.60                                                        # cubic metres a second for each radian
    inward, upward = -much * np.interp(r, line, flux) / r, much * np.interp(r, line, up)
    out = np.empty((len(z), len(y), len(x), 3), dtype=F32)
    for k in range(len(z)):
        swift = 0.86 + 0.14 * math.sin(math.pi * z[k] / high)
        turn, go = round_ * swift - pace * r, inward * comes[k]
        out[k, ..., 0] = -turn * Y / r + go * X / r
        out[k, ..., 1] = turn * X / r + go * Y / r
        out[k, ..., 2] = upward * rises[k]
    return out, pace


def swirl(coarse=1):
    s = SWIRL
    n = 252 // coarse // 4 * 4
    layers, metre = s["layers"] // coarse, s["wide"] / n
    box = fluid.Box((layers, n, n), metre, ("oo", "oo", "oo"), stuff=1)
    z, y, x = box.centres()
    wind, pace = swirl_wind(z, y, x)
    Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
    r, angle = np.sqrt(X * X + Y * Y), np.arctan2(Y, X)
    whole = s["many"] / s["fps"]                                       # seconds of the loop
    steps = max(1, round(3 / coarse))                                  # to a picture
    dt = 1.0 / s["fps"] / steps
    # where fog comes in: three unlike banks, each begins as a thin tail far out and thickens on its way in; they boil slowly and are the same again after one loop
    banks = np.zeros(box.cells, dtype=F32)
    for start, long_, strong, broad in ARMS:
        along = ((angle - start) % TAU) / long_
        line = 2.86 - 0.88 * along
        fat = 0.05 + broad * np.clip(along, 0.0, 1.0) ** 0.8
        across = np.sqrt((r - line) ** 2 + (0.75 * (Z - 0.58)) ** 2) / fat
        banks = np.maximum(banks, strong * (1.0 - soft(0.45, 1.25, across)) * soft(0.0, 0.18, along) * (1.0 - soft(0.86, 1.0, along)))
    clumps = [lumps(box.cells, metre, 0.55, 20 + k, flat=1.3, fine=0.6) for k in range(3)]
    away = np.exp(-dt * (0.22 + 9.0 * soft(2.80, 3.02, r) + 9.0 * soft(z[-1] - 0.22, z[-1], Z) + 9.0 * (1.0 - soft(0.0, 0.08, Z)))).astype(F32)
    calm = np.exp(-dt * (0.7 + 6.0 * soft(2.7, 3.05, r) + 5.0 * soft(z[-1] - 0.25, z[-1], Z) + 5.0 * (1.0 - soft(0.0, 0.12, Z)))).astype(F32)
    rough = (1.1 * dt * soft(0.3, 0.9, r) * (1.0 - soft(2.75, 3.0, r))).astype(F32)
    field = fluid.pokes((32, 64, 64), 6.4 / 64, 0.62, 4, 5, flat=1.0)
    fine = fluid.pokes((32, 64, 64), 3.2 / 64, 0.30, 4, 6, flat=1.0)

    def push(b, dt):
        t = TAU * b.time / whole
        torn = soft(-0.62, 0.30, clumps[0] + 0.55 * math.cos(t) * clumps[1] + 0.55 * math.sin(t) * clumps[2])
        f = b.f
        f[..., 3] += np.maximum(0.0, banks * torn - f[..., 3]) * (1.0 - math.exp(-3.5 * dt))
        f[..., 3] = np.maximum(0.0, f[..., 3] * away - 0.055 * dt)
        heavy = f[..., 3] - f[..., 3].mean(axis=(1, 2), keepdims=True)
        f[..., 2] -= 0.75 * dt * heavy                                 # fog is colder than the air round it: its underside hangs down in lobes
        u, v = f[..., 0].copy(), f[..., 1]
        f[..., 0] += 2.0 * pace * dt * v                               # one looks from a place that turns
        f[..., 1] -= 2.0 * pace * dt * u
        f[..., :3] *= calm[..., None]
        shares = np.array([math.cos(t), math.sin(t), math.cos(2 * t + 1.0), math.sin(2 * t + 1.0)], dtype=F32) * 0.8
        fluid.poke(f, field, shares, rough, metre / (6.4 / 64), 0.0, 0.0, 0.0, 0.0)
        fluid.poke(f, fine, shares[::-1].copy(), rough * F32(0.8), metre / (3.2 / 64), 0.0, 3.0, 5.0, 2.0)

    before, over = int(4.6 * s["fps"]), s["over"]
    taken, began = [], time.time()
    box.time = -before / s["fps"]
    for k in range(-before, s["many"] + over):
        if k >= 0:
            taken.append({"stuff": box.f[..., 3].astype(np.float16), "speed": (box.f[..., :2] + wind[..., :2]).astype(np.float16)[::2, ::2, ::2]})
        told("swirl", k + before, before + s["many"] + over, began)
        for _ in range(steps):
            box.step(dt, push, wind, curl=0.8)
    return taken, metre


def swirl_book(taken, metre, folder=None):
    s, frames = SWIRL, []
    for one in looped(taken, s["many"], s["over"]):
        stuff, speed = one["stuff"].astype(F32), one["speed"].astype(F32)
        for axis in range(3):
            speed = np.repeat(speed, 2, axis=axis)
        frames.append(fluid.seen(stuff, 4.2, metre, speed[:stuff.shape[0], :stuff.shape[1], :stuff.shape[2]]))      # the lowest layer is nearest; down in the picture is +y
    return book("swirl", frames, 8, {"metres": [s["wide"]] * 2, "fps": s["fps"], "loops": True, "turns": round(s["rim_speed"] / s["rim"] / TAU, 4)}, folder)


# ------------------------------------------------------------------------------------------------------------ dust that falls from the joints of a wall
FALL = {"wide": 1.6, "high": 3.2, "many": 64, "fps": 16, "over": 10}
JOINTS = (  # the corner of a joint, and a narrow crack beside it: where (x, height), half as wide, how much comes, and when it gives a load (seconds in the loop)
    (0.10, 3.06, 0.085, 1.00, (0.25, 1.75, 2.95)), (-0.16, 2.92, 0.026, 0.30, (1.15, 2.60)))


def loads(when, times, whole):
    """A joint that lets go: a load at once, and a trickle after it, before the next one."""
    out = 0.26
    for one in times:
        t = (when - one) % whole
        out += min(1.0, t / 0.06) * math.exp(-t / 0.30) + 0.30 * min(1.0, t / 0.2) * math.exp(-t / 1.1)
    return out


def dribbles(k, whole):
    """Mortar does not run like water: it comes in small loads, now here, now there in the joint, with gaps between them. Gives [when, for how long, how much, where in the joint, how broad]."""
    chance, out, t = np.random.default_rng(40 + k), [], 0.0
    while t < whole:
        long = chance.uniform(0.02, 0.085)
        out.append((t, long, min(3.2, chance.lognormal(0.0, 0.75)), chance.uniform(-1.0, 1.0), chance.uniform(0.10, 0.50)))
        t += long + chance.exponential(0.12) + 0.035
    return np.array(out)


def dust_fall(coarse=1):
    """Grit and dust that a sob shakes out of a wall. The grit falls and drags the air down with it; the air carries the dust, which hangs back, rolls and spreads on
    the planks. Every grain is one, some 40,000 are in the air at once."""
    s, chance = FALL, np.random.default_rng(3)
    nz, nx, ny = 252 // coarse, 126 // coarse // 2 * 2, 36 // coarse
    metre = s["high"] / nz
    box = fluid.Box((nz, ny, nx), metre, ("wo", "ow", "oo"), stuff=1)
    z, y, x = box.centres()
    whole, steps = s["many"] / s["fps"], 4 if coarse == 1 else 3
    dt = 1.0 / s["fps"] / steps
    most, parts = 90000, fluid.THREADS
    place, speed = np.full((most, 3), -9.0, dtype=F32), np.zeros((most, 3), dtype=F32)
    slow, big = np.zeros(most, dtype=F32), np.zeros(most, dtype=F32)
    pushes, shed = np.zeros((parts, nz, ny, nx, 3), dtype=F32), np.zeros(box.cells, dtype=F32)
    weight, next_ = 0.10 / coarse ** 3, 0
    small_loads = [dribbles(k, whole) for k in range(len(JOINTS))]
    field = fluid.pokes((32, 16, 16), 0.1, 0.45, 2, 9)
    rough = np.full(box.cells, 0.55 * dt, dtype=F32)
    ghost = np.exp(-dt * 0.75)

    def push(b, dt):
        nonlocal next_, place, speed
        f, when = b.f, b.time % whole
        for k, (jx, jz, half, much, times) in enumerate(JOINTS):          # new grains
            now = small_loads[k][((when - small_loads[k][:, 0]) % whole) < small_loads[k][:, 1]]
            if not len(now):
                continue
            _t, _long, load, aside, broad = now[0]
            many = chance.poisson(30000 * much * load * loads(when, times, whole) * dt)
            ids = (next_ + np.arange(many)) % most
            next_ += many
            spot = half * (aside * 0.8 + chance.normal(size=many) * broad)
            place[ids] = np.stack([(jx + spot) / metre + nx / 2 - 0.5, ny - 1 - (0.012 + 0.05 * chance.random(many)) / metre, (jz + 0.5 * spot + 0.01 * chance.normal(size=many)) / metre], -1)
            speed[ids] = np.stack([0.11 * chance.normal(size=many) * chance.random(many), -0.03 - 0.16 * chance.random(many), -0.25 * chance.random(many)], -1)
            slow[ids] = np.exp(chance.uniform(math.log(0.018), math.log(0.34), many))     # dust that hangs, sand, small grit
            big[ids] = np.where(chance.random(many) < 0.02, 9.0, 0.30 + 1.0 * chance.random(many) ** 3) * np.where(slow[ids] < 0.05, 0.6, 1.0)     # and a crumb here and there
        fluid.fly(place, speed, slow, f, F32(dt), F32(metre), F32(9.81), F32(weight), pushes, parts)
        f[..., :3] += pushes.sum(0)
        there = place[:, 2] >= 0.0
        struck = there & (place[:, 1] > ny - 5 // coarse) & (chance.random(most) < 2.2 * dt)      # it strikes the edge of a stone on its way
        n = int(struck.sum())
        speed[struck] = speed[struck] * F32(0.45) + np.stack([0.26 * chance.normal(size=n), -0.30 * chance.random(n), np.zeros(n)], -1).astype(F32)
        wall = there & (place[:, 1] > ny - 1)
        place[wall, 1], speed[wall, 1] = ny - 1, -0.2 * np.abs(speed[wall, 1])
        shed[:] = 0.0
        fluid.lay(shed, place[there], speed[there] / F32(metre), np.minimum(big[there], F32(1.3)) * F32(0.60 * dt / coarse ** 3), 1.0, 1.0, 1.0, 0.0, 1)       # dust that it leaves behind
        down = there & (place[:, 2] < 1.0)                               # on the planks: a few spring up again, all of them raise dust
        n = int(down.sum())
        if n:
            land = place[down].copy()
            land[:, 2] = 0.6
            fluid.lay(shed, land, np.zeros((n, 3), dtype=F32), big[down] * F32(0.05 / coarse ** 3), 1.0, 1.0, 1.0, 0.0, 1)
            again = chance.random(n) < 0.35
            speed[down] = np.stack([0.38 * chance.normal(size=n), -0.30 * np.abs(chance.normal(size=n)), np.abs(speed[down, 2]) * chance.uniform(0.08, 0.30, n)], -1).astype(F32)
            place[down, 2] = np.where(again, 1.05, -9.0)
        f[..., 3] = (f[..., 3] + shed) * ghost
        f[..., 3] = np.maximum(0.0, f[..., 3] - 0.012 * dt)
        f[..., 2] -= 1.1 * dt * f[..., 3]
        f[..., 0] += 0.32 * dt * (1.0 - z[:, None, None] / s["high"])                # a little air goes along the wall, more near the deck
        t = TAU * b.time / whole
        fluid.poke(f, field, np.array([math.cos(t), math.sin(t)], dtype=F32), rough, metre / 0.1, 0.0, 0.0, 0.0, 0.0)
        f[..., :3] *= math.exp(-0.25 * dt)

    def look():
        """The box as the pictures want it: half as fine in depth, twice as fine from left to right."""
        d, wide = max(1, 2 // coarse), 2
        there = place[:, 2] >= 0.0
        grains = [np.zeros((nz, ny // d, nx * wide), dtype=F32) for _ in range(3)]
        p, v = place[there], speed[there]
        m = big[there] * F32(0.55 / coarse ** 2)
        for out, much in zip(grains, (m, m * v[:, 0], m * v[:, 2])):
            fluid.lay(out, p, v / F32(metre), much, float(wide), 1.0 / d, 1.0, 1.0 / 130.0, 3)
        air = box.f[:, :ny // d * d].reshape(nz, ny // d, d, nx, 4).mean(2)
        finer = nd.zoom(air, (1, 1, wide, 1), order=1, grid_mode=True, mode="nearest")
        dust = finer[..., 3] * 1.0
        both = dust + grains[0]
        go = np.stack([(dust * finer[..., 0] + grains[1]) / (both + 1e-5), -(dust * finer[..., 2] + grains[2]) / (both + 1e-5)], -1)
        seen_ = lambda a: a[::-1].swapaxes(0, 1)                          # [away from the eye, down, right]
        return {"stuff": seen_(both).astype(np.float16), "speed": seen_(go).astype(np.float16)[:, ::2, ::2]}

    taken, began = [], time.time()
    before, over = int(3.2 * s["fps"]), s["over"]
    box.time = whole * 2 - before / s["fps"]
    for k in range(-before, s["many"] + over):
        if k >= 0:
            taken.append(look())
        told("dust_fall", k + before, before + s["many"] + over, began)
        for _ in range(steps):
            box.step(dt, push, curl=0.6)
    return taken, metre * max(1, 2 // coarse)


def dust_fall_book(taken, metre, folder=None):
    s, frames = FALL, []
    for one in looped(taken, s["many"], s["over"]):
        stuff, speed = one["stuff"].astype(F32), one["speed"].astype(F32)
        speed = np.repeat(np.repeat(speed, 2, axis=1), 2, axis=2)[:, :stuff.shape[1], :stuff.shape[2]]
        sides = (s["wide"] / stuff.shape[2] / metre, s["high"] / stuff.shape[1] / metre)
        frames.append(fluid.seen(stuff, 28.0, metre, speed, sides))
    return book("dust_fall", frames, 8, {"metres": [s["wide"], s["high"]], "fps": s["fps"], "loops": True}, folder, fade=(3, 70, 14))


# ------------------------------------------------------------------------------------------------------------ a cloud of dust that bursts out
# the window the pictures are: wide and high, metres; it stands on the floor `before` metres before the wall. The eye they are drawn for: `eye` metres from the wall, `eye_high` up.
# `breaks`: how high over the floor the wall gives. `lamp`: where the light of the picture "front" comes from: the lantern's hand, further to the right than it is, so that it shows
BURST = {"wide": 3.70, "high": 2.1076, "many": 64, "fps": 40, "before": 1.10, "breaks": 1.20, "eye": 2.60, "eye_high": 1.60, "lamp": (2.30, 1.35, 0.30), "hides": 5.0, "dark": 5.0, "shadow": 12.0}


def dust_burst(coarse=1):
    """A stone in a wall breaks: for a tenth of a second dust and air are shot out of a ragged crack, toward the eye and to the sides, in many thin jets that are not alike;
    broken stuff runs down out of the hole, stones fly with tails of dust and strike the planks, where each throws up more. The dust is heavier than the air: it falls,
    spreads over the floor, low and wide, and rolls up at its front. Then it thins out from its edges."""
    s, chance = BURST, np.random.default_rng(12)
    nx, ny, nz, metre = 376 // coarse, 152 // coarse, 168 // coarse, 0.0115 * coarse
    box = fluid.Box((nz, ny, nx), metre, ("wo", "ow", "oo"), stuff=1)
    z, y, x = box.centres()
    y = y - y[-1] - 0.5 * metre                                       # 0 is the wall, the eye is at -2.6
    Z, Y, X = np.meshgrid(z, y, x, indexing="ij", sparse=True)
    grit = lumps((nz, ny, nx), metre, 0.10, 7, fine=1.0)
    mouths = []
    for k in range(30):
        a, b = chance.uniform(-0.55, 0.55), chance.uniform(-0.42, 0.20)
        half, much = chance.uniform(0.028, 0.070), chance.uniform(0.35, 1.0)
        to = np.array([2.0 * a / 0.55 + chance.normal() * 0.70, -1.0, 0.55 * b / 0.38 - 0.50 + chance.normal() * 0.30], dtype=F32)
        mouths.append((a, s["breaks"] + b, half, much, abs(a) * 0.08 + chance.uniform(0.0, 0.05), chance.uniform(0.05, 0.15), to / np.linalg.norm(to) * F32(chance.uniform(9.0, 20.0))))
    # what runs down out of the hole afterwards
    runs = [(chance.uniform(-0.55, 0.55), chance.uniform(0.78, 0.95), chance.uniform(0.04, 0.08), chance.uniform(0.4, 1.0), chance.uniform(0.05, 0.22), chance.uniform(0.15, 0.40)) for _ in range(9)]
    runs += [(-0.14, 0.86, 0.07, 0.9, 0.06, 0.34), (0.06, 0.82, 0.08, 1.0, 0.09, 0.40), (0.24, 0.90, 0.06, 0.8, 0.12, 0.30)]
    many = 60
    way = np.stack([chance.normal(size=many) * 0.75, -np.abs(chance.normal(size=many)) * 0.6 - 0.25, chance.normal(size=many) * 0.45 + 0.05], -1)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    fast = way * chance.uniform(1.5, 7.0, many)[:, None]
    spot = np.stack([chance.uniform(-0.48, 0.48, many), chance.uniform(-0.12, -0.03, many), s["breaks"] + chance.uniform(-0.32, 0.30, many)], -1)
    held, load, thick = chance.uniform(0.25, 0.9, many), chance.uniform(0.3, 1.0, many) ** 2, chance.uniform(0.020, 0.050, many)
    struck = np.full(many, -1.0)
    fields = [(fluid.pokes((32, 32, 32), 0.1, 0.55, 2, 14), 0.1, 1.0), (fluid.pokes((32, 32, 32), 0.05, 0.22, 2, 15), 0.05, 1.0), (fluid.pokes((40, 40, 40), 0.03, 0.10, 2, 16), 0.03, 0.8)]

    def ball(at, r, reach=2.2):
        """The cells round a spot, and how near they are to it: 1 in its middle."""
        i, j, m = (at[0] - x[0]) / metre, (at[1] - y[0]) / metre, (at[2] - z[0]) / metre
        q = int(math.ceil(reach * r / metre)) + 1
        a = tuple(slice(max(0, int(c) - q), max(0, min(size, int(c) + q + 2))) for c, size in ((m, nz), (j, ny), (i, nx)))
        if any(c.stop <= c.start for c in a):
            return None, None
        kz, ky, kx = np.ogrid[a[0], a[1], a[2]]
        r = max(r / metre, 0.8)
        return a, np.exp(-((kz - m) ** 2 + (ky - j) ** 2 + (kx - i) ** 2) / r ** 2).astype(F32)

    def push(b, dt):
        nonlocal spot, fast
        f, now = b.f, b.time
        b.swells = None
        if now < 0.75:
            b.swells = np.zeros(box.cells, dtype=F32)
            # the gas that comes with the dust spreads: the dusty air itself grows, uneven as it is, and gets thinner by as much. This drives the cloud out, to the sides and at the eye
            grows = np.minimum(f[..., 3] * 1.5, 1.0) * np.clip(0.7 + 1.1 * grit, 0.0, 2.0) * F32(38.0 * math.exp(-now / 0.10))
            b.swells += grows * F32(metre)
            f[..., 3] *= np.exp(-grows * F32(0.8 * dt))
            shift = int(now * 9.0 / metre)                              # the grit in the jets goes by: no two moments are alike
            for a, high, half, much, late, long, to in mouths:
                blow = float(soft(0.0, 0.015, now - late + dt) * (1.0 - soft(0.4 * long, long * 1.7, now - late))) * much
                if blow < 1e-3:
                    continue
                c, near = ball((a, -0.6 * half, high), half)
                if c is None:
                    continue
                torn = np.clip(0.15 + 2.6 * np.take(grit[c[0]][:, :, c[2]], np.arange(c[1].start, c[1].stop) + shift, axis=1, mode="wrap"), 0.0, 2.2)
                b.swells[c] += near * F32(90.0 * metre * blow)
                f[c][..., 3] += near * torn * F32(300.0 * blow * dt)
                f[c][..., :3] += (to * torn[..., None] ** 0.5 - f[c][..., :3]) * near[..., None] * F32(min(1.0, 90.0 * dt * blow))
            for a, high, half, much, late, long in runs:
                blow = float(soft(0.0, 0.05, now - late) * (1.0 - soft(0.5 * long, long, now - late))) * much
                if blow < 1e-3:
                    continue
                c, near = ball((a + 0.05 * math.sin(40.0 * now + 9.0 * a), -0.08, high), half)
                torn = np.clip(0.3 + 1.8 * np.take(grit[c[0]][:, :, c[2]], np.arange(c[1].start, c[1].stop) + shift, axis=1, mode="wrap"), 0.0, 2.2)
                f[c][..., 3] += near * torn * F32(70.0 * blow * dt)
                f[c][..., :3] += (np.array((0.0, -0.5, -2.2), dtype=F32) - f[c][..., :3]) * near[..., None] * F32(min(1.0, 14.0 * dt * blow))
            for k in range(many):
                if struck[k] >= 0.0:                                     # it lies: what it threw up goes out over the planks to all sides
                    left = 1.0 - (now - struck[k]) / 0.07
                    if left > 0.0:
                        c, near = ball((spot[k][0], spot[k][1], 0.03), 0.05 + thick[k])
                        if c is not None:
                            out = np.stack(np.broadcast_arrays(x[c[2]][None, None, :] - spot[k][0], y[c[1]][None, :, None] - spot[k][1], np.float64(0.035)), -1) / (0.05 + thick[k])
                            f[c][..., 3] += near * F32(30.0 * load[k] * left * dt)
                            f[c][..., :3] += (out.astype(F32) * F32(2.4) - f[c][..., :3]) * near[..., None] * F32(min(1.0, 40.0 * dt * left))
                    continue
                for part in range(3):                                    # each stone drags air and leaves dust
                    c, near = ball(spot[k] + fast[k] * dt * part / 3.0, thick[k])
                    if c is None:
                        continue
                    f[c][..., 3] += near * F32(load[k] * 60.0 * chance.uniform() ** 4 * dt / 3.0 * math.exp(-now / 0.28) * min(1.0, np.linalg.norm(fast[k]) / 2.0))
                    f[c][..., :3] += (fast[k].astype(F32) - f[c][..., :3]) * near[..., None] * F32(min(1.0, 14.0 * dt / 3.0))
                spot[k] += fast[k] * dt
                spot[k][1] = min(spot[k][1], -0.02)
                if spot[k][2] < 0.03:
                    struck[k] = now
            fast = fast * np.exp(-dt / held)[:, None] - np.array([0.0, 0.0, 9.81 * dt])
        thin = 0.35 + 2.2 * soft(0.8, 1.6, now)
        f[..., 3] = np.maximum(0.0, f[..., 3] * F32(math.exp(-dt * thin)) - F32((0.02 + 0.10 * soft(0.6, 1.6, now)) * dt))
        f[..., 2] -= F32(8.0 * dt) * np.minimum(f[..., 3], 1.6)
        rough = (np.minimum(f[..., 3] * 2.0, 1.0) * F32(13.0 * dt * (0.25 + math.exp(-now / 0.40) + 5.0 * math.exp(-now / 0.14)))).astype(F32)
        for field, cell, strong in fields:
            fluid.poke(f, field, np.array([1.0, 0.6], dtype=F32), rough * F32(strong), metre / cell, 0.0, 0.0, 0.0, 0.0)
        f[..., :3] *= F32(math.exp(-dt * 0.5))
        f[:2 if coarse == 1 else 1, :, :, :2] *= F32(math.exp(-dt * 9.0))      # the planks hold the lowest air back: so the front rolls

    taken, began = [], time.time()
    for k in range(s["many"]):
        steps = 5 if k < 12 else (3 if k < 24 else 2)
        for _ in range(steps):
            box.step(1.0 / s["fps"] / steps, push, curl=2.0 * math.exp(-box.time / 0.5) + 0.5)
            fastest = fluid.capped(box.f, F32(2.6 + 18.0 * math.exp(-box.time / 0.16)))
        if coarse > 1:
            taken.append({"stuff": box.f[..., 3].astype(np.float16), "speed": box.f[..., :3].astype(np.float16)})
        else:                                                           # the whole box for 64 pictures would be 5 GB: it is looked at now
            taken.append({"stuff": burst_view(box.f, metre).astype(np.float16), "speed": np.zeros(1, dtype=np.float16)})
            if k in (4, 10, 16, 24, 36, 48):                            # to look at while it runs
                one = taken[-1]["stuff"].astype(F32)
                Image.fromarray((np.clip(np.concatenate([one[..., 0], one[..., 0] * one[..., 5]], 1), 0, 1) * 255).astype(np.uint8)).save(WORK / ("burst_now_%02d.png" % k))
        if k % 4 == 0:
            print("dust_burst: %d, %.0f s, fastest %.1f m/s, dust %.3f" % (k, time.time() - began, fastest, float(box.f[..., 3].sum(dtype=np.float64)) * metre ** 3), flush=True)
    return taken, metre


def burst_view(f, metre, hides=None, dark=None):
    """The burst through its window, 12 mm a spot, lit from six sides; "front" is the lantern's hand, with the shadows its light throws in the cloud."""
    s = BURST
    hides, dark = hides or s["hides"], dark or s["dark"]
    shape = (f.shape[1], 180, 316)
    v, speed = np.empty(shape, dtype=F32), np.empty((*shape, 2), dtype=F32)
    see = [F32(a) for a in (metre, s["eye"], s["eye_high"], s["eye"] - s["before"], s["wide"], s["high"])]
    fluid.window(f, *see, (F32(0.95), F32(1.40)), v, speed)
    cell = s["wide"] / shape[2] * 1.3 / metre * dark                    # a spot of the window is so much wider than a slice is deep, 1.3: at the cloud's middle
    eased = v / (1.0 + 0.45 * v)                                        # where it is thickest it hides less than its share: or every lump is a solid thing with an edge
    out = fluid.seen(eased, hides, metre, speed, (cell, cell))
    v *= F32(hides * metre)
    depth, front = np.empty_like(v), np.empty(shape[1:], dtype=F32)
    fluid.shaded(v, *see, tuple(F32(a) for a in s["lamp"]), F32(s["shadow"]), depth)
    fluid.reached(eased * F32(hides * metre), depth, np.array([0.74, 0.20, 0.06], dtype=F32), fluid.WEAKER, front)      # less of it is thrown on from grain to grain than elsewhere: its shadows are to show
    # a lamp in a hand is near: what is further from it gets less
    far = s["eye"] - shape[0] * metre * (1.0 - out[..., 9])
    by = far / (s["eye"] - s["before"])
    x = ((np.arange(shape[2]) + 0.5) / shape[2] - 0.5)[None, :] * s["wide"] * by
    z = s["eye_high"] + (s["high"] - (np.arange(shape[1])[:, None] + 0.5) / shape[1] * s["high"] - s["eye_high"]) * by
    off = np.sqrt((x - s["lamp"][0]) ** 2 + (z - s["lamp"][1]) ** 2 + (far - s["lamp"][2]) ** 2)
    out[..., 5] = np.minimum(1.0, front * (2.1 / off) ** 1.1)
    return out


def dust_burst_book(taken, metre, folder=None):
    s, frames = BURST, []
    for one in taken:
        if one["stuff"].shape[-1] == 10:
            frames.append(one["stuff"].astype(F32))
        else:
            frames.append(burst_view(np.concatenate([one["speed"], one["stuff"][..., None]], -1).astype(F32), metre))
    lit = np.concatenate([f[..., 5][f[..., 0] > 0.35] for f in frames])
    gain = 0.92 / float(np.percentile(lit, 98.5))                       # the lantern's light is weak in its own shadows: the picture shall use all of its 255 steps, `white` in fx.json knows it
    rows, cols = frames[0].shape[:2]
    top, side = np.arange(rows)[:, None], np.minimum(np.arange(cols), cols - 1 - np.arange(cols))[None, :]
    ends = np.maximum(1.0 - soft(18.0, 80.0, top), 1.0 - soft(4.0, 46.0, side)).astype(F32)      # toward the window's ends it wears away as a cloud does, not along a line
    for k, f in enumerate(frames):
        gone = np.maximum(ends, float(soft(50.0, 63.0, k)))             # and in the last pictures everywhere, until nothing is left
        f[..., 0] = np.clip((f[..., 0] - 0.8 * gone) / (1.0 - 0.8 * gone), 0.0, 1.0) * (1.0 - gone ** 3)
        f[..., 5] = np.minimum(1.0, f[..., 5] * gain)
    print("dust_burst: its front light times %.2f" % gain, flush=True)
    return book("dust_burst", frames, 6, {"metres": [s["wide"], s["high"]], "fps": s["fps"], "loops": False, "before": s["before"], "breaks": s["breaks"]}, folder, fade=(12, 10, 12))


def plain_book(name, about, hides, looped_=True, lumpy=0.4, **how):
    def lay(taken, metre, folder=None):
        frames, s = [], about
        for one in looped(taken, s["many"], s["over"]) if looped_ else taken:
            stuff, speed = one["stuff"].astype(F32), one["speed"].astype(F32)
            for axis in range(3):
                speed = np.repeat(speed, 2, axis=axis)
            f = fluid.seen(stuff, hides, metre, speed[:stuff.shape[0], :stuff.shape[1], :stuff.shape[2]])
            frames.append(relief(f, f[..., 0], lumpy, (stuff.shape[0] * metre, metre)))
        more = {key: s[key] for key in ("foot",) if key in s}
        return book(name, frames, 8, {"metres": [s["wide"], s.get("high", s["wide"])], "fps": s["fps"], "loops": looped_, **more}, folder, **how)
    return lay


# ------------------------------------------------------------------------------------------------------------ smoke over a chimney
SMOKE = {"wide": 3.5, "high": 7.112, "many": 64, "fps": 8, "over": 14, "foot": [0.30, 0.03]}


def smoke(coarse=1):
    """A wood fire that burns low: warm smoke comes out of a slab-covered chimney in slow breaths, rolls, bends in a light wind and is torn."""
    s = SMOKE
    nx, nz, ny = 124 // coarse, 252 // coarse, 72 // coarse
    metre = s["wide"] / nx
    box = fluid.Box((nz, ny, nx), metre, ("wo", "oo", "oo"), stuff=1)
    z, y, x = box.centres()
    Z, Y, X = np.meshgrid(z, y, x - x[0] - s["foot"][0] * s["wide"], indexing="ij")
    whole, steps = s["many"] / s["fps"], 5 if coarse == 1 else 3
    dt = 1.0 / s["fps"] / steps
    mouth = ((1.0 - soft(0.13, 0.23, np.sqrt(X * X + Y * Y))) * (1.0 - soft(0.08, 0.20, Z))).astype(F32)
    wind = np.zeros((*box.cells, 3), dtype=F32)
    wind[..., 0] = 0.23 * soft(0.05, 3.2, Z) + 0.03
    wind[..., 2] = 0.55                                              # the warm air that rises over a lit house carries the plume along
    field, fine = fluid.pokes((40, 16, 16), 0.25, 1.05, 4, 21), fluid.pokes((32, 16, 16), 0.12, 0.45, 2, 22)
    rough = (0.20 * dt * soft(0.2, 1.4, Z)).astype(F32)
    gone = np.exp(-dt * (0.05 + 0.55 * soft(4.4, 6.9, Z) + 5.0 * soft(nx * metre * 0.44, nx * metre * 0.50, np.abs(X + x[0] + s["foot"][0] * s["wide"])))).astype(F32)

    edge = np.minimum.reduce([X - X.min(), X.max() - X, Y - Y.min(), Y.max() - Y, Z.max() - Z])
    quiet = np.exp(-dt * (0.12 + 3.0 * (1.0 - soft(0.0, 0.30, edge)))).astype(F32)[..., None]      # at the open sides the air rests: only the wind goes there

    def push(b, dt):
        f, t = b.f, TAU * b.time / whole
        breath = 0.72 + 0.20 * math.sin(3 * t) + 0.14 * math.sin(5 * t + 1.0) + 0.10 * math.sin(8 * t + 2.2)
        f[..., 3] += np.maximum(0.0, mouth * F32(breath) - f[..., 3]) * F32(1.0 - math.exp(-9.0 * dt))
        f[..., 2] += (0.85 * breath - f[..., 2]) * mouth * F32(1.0 - math.exp(-9.0 * dt))
        f[..., 0] -= (f[..., 0] + wind[..., 0]) * mouth * F32(1.0 - math.exp(-9.0 * dt))      # the chimney's walls keep the wind off
        f[..., 2] += F32(1.9 * dt) * f[..., 3] * np.exp(-Z / 3.0)      # it is warm, and cools
        f[..., 3] = np.maximum(0.0, f[..., 3] * gone - F32(0.006 * dt))
        fluid.poke(f, field, np.array([math.cos(t), math.sin(t), math.cos(2 * t + 1.0), math.sin(2 * t + 1.0)], dtype=F32), rough, metre / 0.25, 0.0, 0.0, 0.0, 0.0)
        fluid.poke(f, fine, np.array([math.cos(3 * t), math.sin(3 * t)], dtype=F32), rough * F32(1.2), metre / 0.12, 0.0, 0.0, 0.0, 0.0)
        f[..., :3] *= quiet

    taken, began, before, over = [], time.time(), int(10.5 * s["fps"]), s["over"]
    box.time = 2 * whole - before / s["fps"]
    for k in range(-before, s["many"] + over):
        if k >= 0:
            air = (box.f[..., :3] + wind).swapaxes(0, 1)[:, ::-1]
            taken.append({"stuff": box.f[..., 3].swapaxes(0, 1)[:, ::-1].astype(np.float16), "speed": np.stack([air[..., 0], -air[..., 2]], -1).astype(np.float16)[::2, ::2, ::2]})
        told("smoke", k + before, before + s["many"] + over, began)
        if (k + before) % 24 == 0:
            print("   fastest %.2f m/s" % float(np.abs(box.f[..., :3]).max()), flush=True)
        for _ in range(steps):
            box.step(dt, push, wind, curl=0.9)
    return taken, metre


# ------------------------------------------------------------------------------------------------------------ banks of fog on cards
BANKS = {"wide": 6.048, "high": 2.976, "many": 8, "fps": 0.4, "over": 2}


def bank_shape(which, X, Z):
    """Where a bank wants to be thick, about 1 in its middle, 0 at its rim, less outside. It hangs free: thin below as well."""
    heap = lambda x, z, wide, high, lean=0.0: 1.0 - np.sqrt(((X - x - lean * (Z - z)) / wide) ** 2 + ((Z - z) / high) ** 2)
    if which == 0:                                                     # a long low one that rolls along its top, as fog comes over a ridge
        return np.maximum(heap(0.15, 1.02, 2.25, 0.50), heap(-0.7, 1.42, 1.15, 0.50, 0.5))
    if which == 1:                                                     # a low one, and a thin veil that has come loose over it
        return np.maximum(heap(-0.40, 0.88, 2.00, 0.42), heap(0.55, 1.98, 1.65, 0.26, 0.8) * 0.9)
    if which == 2:                                                     # a heap, as high as a man
        return np.maximum(heap(0.1, 1.50, 1.45, 0.86, -0.25), heap(0.3, 1.0, 1.9, 0.45))
    return np.maximum.reduce([heap(-1.25, 1.02, 1.05, 0.34, 1.2), heap(0.35, 1.48, 1.15, 0.31, 1.0), heap(1.40, 0.90, 0.95, 0.36, 0.8), heap(-0.45, 2.10, 0.85, 0.21, 1.0) * 0.85])      # rags


def fog_card(coarse=1):
    s, taken = BANKS, []
    for which in range(4):
        nx, nz, ny = 252 // coarse, 124 // coarse, 64 // coarse
        metre, began = s["wide"] / nx, time.time()
        box = fluid.Box((nz, ny, nx), metre, ("oo", "oo", "oo"), stuff=1)
        z, y, x = box.centres()
        Z, Y, X = np.meshgrid(z, y, x, indexing="ij")
        whole, steps = s["many"] / s["fps"], 12
        dt = 1.0 / s["fps"] / steps
        lump = [lumps(box.cells, metre, 0.85, 50 + 10 * which + k, flat=2.3, fine=0.7) for k in range(3)]
        shape = bank_shape(which, X, Z) - (Y / 0.62) ** 2 * 0.8
        wind = np.zeros((*box.cells, 3), dtype=F32)
        wind[..., 0] = 0.17 * np.tanh((Z - 1.25) / 0.40) + 0.03 * np.sin(3.0 * Z)       # the air above goes one way, below the other: the top rolls up
        field = [fluid.pokes((24, 16, 48), 0.126, size, 2, 60 + which + int(10 * size), flat=1.6) for size in (0.95, 0.42)]
        rough = np.full(box.cells, 0.050 * dt, dtype=F32)
        far = np.clip(-shape, 0.0, 1.5)
        gone = np.exp(-dt * (0.02 + 0.80 * far)).astype(F32)
        edge = np.minimum.reduce([X - X.min(), X.max() - X, Y - Y.min(), Y.max() - Y, Z.max() - Z, Z])
        quiet = np.exp(-dt * (0.05 + 2.0 * (1.0 - soft(0.0, 0.40, edge)))).astype(F32)[..., None]
        flat = F32(math.exp(-dt * 0.9))                               # cold air lies in layers: it goes sideways far more easily than up

        def push(b, dt):
            f, t = b.f, TAU * b.time / whole
            want = soft(-0.10, 0.62, shape + 0.46 * (lump[0] + 0.6 * math.cos(t) * lump[1] + 0.6 * math.sin(t) * lump[2]))
            f[..., 3] += np.maximum(0.0, want - f[..., 3]) * F32(1.0 - math.exp(-0.40 * dt))
            f[..., 3] = np.maximum(0.0, f[..., 3] * gone - (0.004 + 0.05 * far) * dt)
            f[..., 2] -= F32(0.030 * dt) * (f[..., 3] - 0.35)
            for k, one in enumerate(field):
                fluid.poke(f, one, np.array([math.cos((k + 1) * t), math.sin((k + 1) * t)], dtype=F32), rough, metre / 0.126, 0.0, 0.0, 0.0, 0.0)
            f[..., :3] *= quiet
            f[..., 2] *= flat

        box.time, mine = whole - 9 / s["fps"], []
        for k in range(-9, s["many"] + s["over"]):
            if k >= 0:
                air = (box.f[..., :3] + wind).swapaxes(0, 1)[:, ::-1]
                mine.append({"stuff": box.f[..., 3].swapaxes(0, 1)[:, ::-1].astype(np.float16), "speed": np.stack([air[..., 0], -air[..., 2]], -1).astype(np.float16)[::2, ::2, ::2]})
            for _ in range(steps):
                box.step(dt, push, wind, curl=0.0)
        print("fog_card %d: %.0f s, fastest %.2f m/s" % (which, time.time() - began, float(np.abs(box.f[..., :3]).max())), flush=True)
        taken += looped(mine, s["many"], s["over"])
    return taken, metre


# ------------------------------------------------------------------------------------------------------------ a piece of fog that repeats
def fog_noise(coarse=1):
    """Air in a box whose six sides lead into each other, stirred, with fog in it: threads, sheets and holes as in real fog, and no seam, because there is no side."""
    n = 128 // coarse
    box = fluid.Box((n, n, n), 4.0 / n, ("pp", "pp", "pp"), stuff=1)
    big = lumps(box.cells, box.h, 1.25, 71, flat=1.25, fine=0.3)
    field = [fluid.pokes((32, 32, 32), 0.125, size, 2, 72 + k) for k, size in enumerate((1.9, 0.9))]
    rough = [np.full(box.cells, much, dtype=F32) for much in (0.024, 0.012)]
    box.f[..., 3] = soft(-0.35, 0.65, big)

    def push(b, dt):
        f = b.f
        f[..., 3] += (soft(-0.35, 0.65, big) - f[..., 3]) * F32(1.0 - math.exp(-0.35 * dt))
        for one, much in zip(field, rough):
            fluid.poke(f, one, np.array([math.cos(0.9 * b.time), math.sin(0.9 * b.time)], dtype=F32), much, b.h / 0.125, 0.0, 0.0, 0.0, 0.0)
        f[..., :3] *= F32(math.exp(-dt * 0.35))
    began = time.time()
    for k in range(90):
        box.step(0.06, push, curl=0.0)
        told("fog_noise", k, 90, began)
    return [{"stuff": box.f[..., 3].astype(np.float16), "speed": np.zeros((1, 1, 1, 2), dtype=np.float16)}], box.h


def fog_noise_book(taken, metre, folder=None):
    folder = folder or OUT
    folder.mkdir(parents=True, exist_ok=True)
    v = taken[0]["stuff"].astype(F32)
    by = v.shape[0] // 64
    if by > 1:
        v = v.reshape(64, by, 64, by, 64, by).mean((1, 3, 5))
    v = nd.gaussian_filter(v, 1.1, mode="wrap")                         # finer than two cells shimmers in the game's coarse fog grid
    order = np.empty(v.size, dtype=F32)                                # as many dark as light spots, whatever the stirring gave: so a number of the game always means the same share of fog
    order[np.argsort(v, axis=None)] = np.linspace(0.0, 1.0, v.size, dtype=F32)
    level = order.reshape(v.shape)
    v = 0.75 * level + 0.25 * soft(0.05, 0.95, level)
    byte = np.clip(v * 255.0 + 0.5, 0, 255).astype(np.uint8)
    sheet = byte.reshape(8, 8, 64, 64).swapaxes(1, 2).reshape(512, 512)
    Image.fromarray(sheet).save(folder / "fog_noise.png", optimize=True)
    step = [float(np.abs(np.diff(v, axis=a)).mean()) for a in range(3)]
    seam = [float(np.abs(np.take(v, 0, a) - np.take(v, 63, a)).mean()) for a in range(3)]
    (WORK / "fog_noise.json").write_text(json.dumps({"cells": 64, "metres": 4.0, "across": 8, "down": 8, "way_up": "layers", "seam": seam, "inside": step}))
    print("book: fog_noise, from cell to cell %s, over the seams %s, mean %.2f" % ([round(a, 3) for a in step], [round(a, 3) for a in seam], v.mean()))


# ------------------------------------------------------------------------------------------------------------ a footfall, for "Cues everywhere"
STEP = {"metres": [1.6, 0.8], "cells": [512, 256], "plank": "plank_b"}


def plank_top(name, wide, high, across, down):
    """The ink lines on the upper side of a real plank of the bridge (work/scanned), looked at from straight above: how they are counted, how strong, and where the plank is.
    [down, across, 3], the picture's right is along the plank."""
    import struct
    import OpenEXR
    raw = (HERE / "work" / "scanned" / (name + ".glb")).read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    head, data = json.loads(raw[20:20 + size]), raw[28 + size:]

    def read(k):
        one = head["accessors"][k]
        view = head["bufferViews"][one["bufferView"]]
        kind, many = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[one["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[one["type"]]
        begin = view.get("byteOffset", 0) + one.get("byteOffset", 0)
        return np.frombuffer(data, kind, one["count"] * many, begin).reshape(-1, many)
    part = head["meshes"][0]["primitives"][0]
    spots, uv, sides = read(part["attributes"]["POSITION"]), read(part["attributes"]["TEXCOORD_0"]), read(part["indices"]).reshape(-1, 3)
    found = np.zeros((down, across, 3), dtype=F32)
    height = np.full((down, across), -9.0)
    x, y = (spots[:, 0] / wide + 0.5) * across - 0.5, (0.5 + (spots[:, 2] - (spots[:, 2].min() + spots[:, 2].max()) / 2) / high) * down - 0.5
    for i in sides:
        px, py = x[i], y[i]
        a0, a1 = max(0, int(np.floor(px.min()))), min(across - 1, int(np.ceil(px.max())))
        b0, b1 = max(0, int(np.floor(py.min()))), min(down - 1, int(np.ceil(py.max())))
        area = (px[1] - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (py[1] - py[0])
        if a1 < a0 or b1 < b0 or abs(area) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(a0, a1 + 1), np.arange(b0, b1 + 1))
        s = ((gx - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (gy - py[0])) / area
        r = ((px[1] - px[0]) * (gy - py[0]) - (gx - px[0]) * (py[1] - py[0])) / area
        up = spots[i[0], 1] * (1 - s - r) + spots[i[1], 1] * s + spots[i[2], 1] * r
        here = (s >= -1e-4) & (r >= -1e-4) & (s + r <= 1.0001) & (up > height[b0:b1 + 1, a0:a1 + 1])
        height[b0:b1 + 1, a0:a1 + 1][here] = up[here]
        at = uv[i[0]] * (1 - s - r)[..., None] + uv[i[1]] * s[..., None] + uv[i[2]] * r[..., None]
        found[b0:b1 + 1, a0:a1 + 1][here] = np.concatenate([at, np.ones((*at.shape[:2], 1))], -1)[here]
    parts = OpenEXR.File(str(HERE / "work" / "scanned" / (name + "_lines.exr"))).parts[0].channels
    sheet = next(iter(parts.values())).pixels if len(parts) == 1 else np.stack([parts[c].pixels for c in "RGB"], -1)
    tall, broad = sheet.shape[:2]
    spots = [found[..., 1] * tall - 0.5, found[..., 0] * broad - 0.5]
    got = np.stack([nd.map_coordinates(sheet[..., c].astype(F32), spots, order=1, mode="nearest") for c in range(3)], -1)
    return got, found[..., 2]


def footfall(_coarse=1, folder=None):
    """What one sees of a step in the dark: R how much each spot of the wood lights up, G how much later than the heel (0 to 1), B the ink of a real plank there: its
    strongest lines and its two edges, for a card that has no shader for the planks themselves. Right is along the plank, up is where the step goes."""
    folder = folder or OUT
    folder.mkdir(parents=True, exist_ok=True)
    (wide, high), (across, down) = STEP["metres"], STEP["cells"]
    y, x = np.meshgrid((0.5 - (np.arange(down) + 0.5) / down) * high, ((np.arange(across) + 0.5) / across - 0.5) * wide, indexing="ij")
    ink, there = plank_top(STEP["plank"], wide, high, across, down)
    # a plank that is struck bends as a beam on a soft bed does: most under the load, then less and less along it
    far = np.abs(x) / 0.34
    bends = np.maximum(0.0, np.exp(-far) * (np.cos(far) + np.sin(far)))
    torn = nd.gaussian_filter(np.random.default_rng(4).normal(size=(down, across)), (1.2, 26)) * 1.0
    torn /= np.abs(torn).max()
    along = 1.0 - soft(0.24, 0.40, np.abs(y))                           # one plank, and a hint of the next ones' edges
    much = np.clip(bends * (1.0 + 0.55 * torn), 0.0, 1.0) * along
    much = np.where(much < 0.02, 0.0, much) * soft(0.0, 0.10, wide / 2 - np.abs(x))
    late = np.clip(0.5 + y / 0.46 + 0.10 * torn, 0.0, 1.0) * 0.75 + 0.25 * np.clip(np.abs(x) / 0.7, 0.0, 1.0)      # from the heel to the toes, and outward along the wood
    count = ink[..., 0] / 3.0
    climb = np.maximum(np.hypot(*np.gradient(count)), 1e-4)
    line = (1.0 - soft(0.45, 1.3, np.abs((count + 0.5) % 1.0 - 0.5) / climb)) * (climb < 0.45) * (ink[..., 2] > 0.02) * there
    rim = np.clip(there - nd.minimum_filter(there, size=(7, 1)), 0.0, 1.0)
    drawn = np.maximum(line * 0.60, nd.gaussian_filter(rim, 0.6))
    sheet = np.stack([much, late, drawn], -1)
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8)).save(folder / "footfall.png", optimize=True)
    print("book: footfall, %d x %d, %.2f MB" % (across, down, (folder / "footfall.png").stat().st_size / 1e6))


EFFECTS = {"swirl": (swirl, swirl_book), "dust_fall": (dust_fall, dust_fall_book), "dust_burst": (dust_burst, dust_burst_book),
           "smoke": (smoke, plain_book("smoke", SMOKE, 3.2, fade=(14, 1, 12))), "fog_card": (fog_card, plain_book("fog_card", BANKS, 1.5, False, fade=(10, 10, 16))), "fog_noise": (fog_noise, fog_noise_book)}


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for word in sys.argv[1:]:
        how, _, name = word.rpartition(":")
        if name == "footfall":                                         # a picture, not a simulation
            footfall()
            continue
        run, lay = EFFECTS[name]
        file, folder = WORK / ("%s%s.npz" % (name, "_try" if how in ("try", "again") else "")), WORK / "try" if how in ("try", "again") else OUT
        if how in ("again", "book"):                                   # only the pictures, from what was reckoned before
            old = np.load(file)
            taken, metre = [{"stuff": a, "speed": b} for a, b in zip(old["stuff"], old["speed"])], float(old["metre"])
        else:
            taken, metre = run(2 if how == "try" else 1)
            np.savez(file, stuff=np.stack([t["stuff"] for t in taken]), speed=np.stack([t["speed"] for t in taken]), metre=metre)
        lay(taken, metre, folder)


if __name__ == "__main__":
    main()
