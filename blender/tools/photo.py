"""Scanned surfaces under the ink: photographs of real wood, stone, plaster and rust (Poly Haven, CC0) in place of the painted ones of tools/surface.py.

surface.recipe() asks over() at its end: is there a scan for this material (TABLE), its colour, bumps and roughness take the place of the painted ones.
What stays: the material's own mean colour and brightness, so that the scene's light still fits and the count of planks still reads; the dirt in
corners and the rubbed edges; the ink lines' count, which now follows what is in the photograph.

    uv run --no-project --with numpy --with pillow python <folder>/tools/photo.py get          downloads the scans into work/photos/<id>/
"""
import functools
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent / "work" / "photos"
# material: scan, metres it is laid out to (along the grain, across it), does its grain run up the picture, how much of its own hue is kept, contrast, how deep its bumps are
TABLE = {
    "wood_deck": ("rough_wood", 0.95, 0.52, True, 0.45, 1.05, 1.0),
    "wood_beam": ("rough_wood", 0.90, 0.46, True, 0.55, 1.10, 1.1),
    "wood_board": ("rough_wood", 0.80, 0.40, True, 0.45, 1.00, 0.9),
    "wood_tool": ("wood_table_worn", 0.42, 0.42, False, 0.35, 0.90, 0.6),
    "stone_dark": ("rock_face_03", 2.7, 2.7, True, 0.18, 1.05, 1.1),
    "stone_gate": ("rock_wall_02", 1.8, 1.8, True, 0.15, 1.00, 1.0),
    "stone_landing": ("plastered_stone_wall", 2.2, 2.2, True, 0.20, 1.00, 1.0),
    "town_wall": ("white_rough_plaster", 1.3, 1.3, True, 0.30, 1.00, 0.8),
    "town_roof": ("roof_slates_02", 3.0, 3.0, False, 0.25, 1.10, 1.0),
    "stone_pier": ("broken_wall", 5.4, 5.4, False, 0.10, 1.00, 0.90),      # laid 1.8 times as big as it is; make/scanwall.py cuts the piers from the same wall's depth
    "stone_path": ("landing_slab", 3.612, 3.612, False, 1.00, 1.00, 1.00),      # the slabs of make/landing.py once more: the path behind the gate is laid of them
    "stone_break": ("rock_boulder_dry", 1.3, 1.3, True, 0.35, 1.25, 1.5),      # where the pier's stone has burst: pale, in shells
    "town_stone": ("rustic_stone_wall_02", 2.2, 2.2, False, 0.22, 1.00, 1.0),
    "town_shingle": ("roof_slates_02", 3.0, 3.0, False, 0.40, 1.10, 1.1),
}
ROWS = {"town_roof"}                                            # laid in rows: one sample only, no patches of another
EXACT = {"stone_pier", "stone_path"}                                          # the model is cut from the same photograph: not a millimetre may shift
ROWS |= EXACT
ROWS |= {"town_stone", "town_shingle"}                          # the town's dry stone and the shingles on its walls: laid in rows too
FILES = {"colour": "Diffuse", "normal": "nor_gl", "rough": "Rough", "height": "Displacement"}
SIZE = {"rough_wood": "1k", "wood_table_worn": "1k", "white_rough_plaster": "1k", "caban": "1k", "rough_linen": "1k", "hessian_380": "1k", "curly_teddy_natural": "1k"}      # the others in 2k


def there(name):
    return name in TABLE and (HERE / TABLE[name][0] / "colour.jpg").exists()


@functools.lru_cache(maxsize=None)
def scan(name):
    """The photograph, in full and in halves: [(h, w, 8)]: colour (linear, its mean is 1 in each channel), climb along x and along y, roughness, height, brightness made soft."""
    from surface import linear
    layers = []
    for part in ("colour", "normal", "rough", "height"):
        file = HERE / name / (part + ".jpg")
        layers.append(read(file) if file.exists() else None)
    colour = linear(layers[0]).astype(np.float32)
    mean = colour.reshape(-1, 3).mean(0)
    way = layers[1] * 2.0 - 1.0
    deep = np.maximum(way[..., 2], 0.25)
    height = layers[3][..., :1] if layers[3] is not None else layers[0].mean(-1, keepdims=True)
    light = (colour / mean).mean(-1, keepdims=True)
    whole = np.concatenate([colour / mean, -(way[..., :1] / deep[..., None]), -(way[..., 1:2] / deep[..., None]), layers[2][..., :1], height, light], -1).astype(np.float32)[::-1]   # row 0 at the bottom
    halves = [whole]
    while min(halves[-1].shape[:2]) > 32:
        a = halves[-1]
        a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]        # a photograph need not be a power of two high
        halves.append((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4.0)
    return halves, mean


def read(file):
    """A picture as (h, w, 3), 0 to 1, row 0 on top: with Pillow, or inside Blender with Blender."""
    try:
        from PIL import Image
        return np.asarray(Image.open(file).convert("RGB"), dtype=np.float32) / 255.0
    except ImportError:
        import bpy
        image = bpy.data.images.load(str(file), check_existing=False)
        image.colorspace_settings.name = "Non-Color"
        wide, high = image.size
        out = np.empty(wide * high * 4, dtype=np.float32)
        image.pixels.foreach_get(out)
        bpy.data.images.remove(image)
        return out.reshape(high, wide, 4)[::-1, :, :3].copy()


def at(halves, x, y, dense, softer=0):
    """The photograph at x, y (1 is one whole picture, and it repeats); `dense`: how many texels the result has to one picture."""
    level = int(np.clip(round(math.log2(max(1.0, halves[0].shape[1] / dense))) + softer, 0, len(halves) - 1))
    a = halves[level]
    h, w = a.shape[:2]
    px, py = (x % 1.0) * w - 0.5, (y % 1.0) * h - 0.5
    ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = (px - ix)[:, None].astype(np.float32), (py - iy)[:, None].astype(np.float32)
    return (a[iy % h, ix % w] * (1 - fx) + a[iy % h, (ix + 1) % w] * fx) * (1 - fy) + (a[(iy + 1) % h, ix % w] * (1 - fx) + a[(iy + 1) % h, (ix + 1) % w] * fx) * fy


def laid(name, s):
    """The scan of a material along u, v in metres. Two pieces of it lie over each other in patches, so that the eye finds no repeat."""
    from surface import chance, noise, step
    photo, long, wide, upright, *_rest = TABLE[name]
    halves, mean = scan(photo)
    dense = max(long, wide) / float(np.median(s.fine))
    pieces = []
    for k in range(1 if name in ROWS else 2):
        a, b = s.u / long * (1 if k == 0 else 0.93), s.v / wide * (1 if k == 0 else 1.06)
        if name not in EXACT:
            a, b = a + 7.31 * chance(s.key, 50 + k, 8) + 0.37 * k, b + 5.17 * chance(s.key, 60 + k, 9) + 0.29 * k
        x, y = (b, a) if upright else (a, b)
        made, soft = at(halves, x, y, dense), at(halves, x, y, dense, softer=3)[:, 7]
        climb = (made[:, 4] / long, made[:, 3] / wide) if upright else (made[:, 3] / long, made[:, 4] / wide)
        pieces.append((made[:, :3], climb[0] * SPAN[photo], climb[1] * SPAN[photo], made[:, 5], made[:, 6], soft))
    if len(pieces) == 1:
        return pieces[0], mean
    one, two = pieces
    share = noise(s.u / long * 1.7 + 3.0 * chance(s.key, 70, 3), s.v / wide * 1.3, seed=61) + 0.35 * (one[4] - two[4])
    share = step(0.44, 0.56, share)
    return tuple(p * (1 - (share[:, None] if p.ndim == 2 else share)) + q * (share[:, None] if p.ndim == 2 else share) for p, q in zip(one, two)), mean


SPAN = {"rough_wood": 0.5, "wood_table_worn": 0.55, "rock_face_03": 2.7, "rock_wall_02": 2.0, "plastered_stone_wall": 2.5, "white_rough_plaster": 1.0, "roof_slates_02": 3.0, "broken_wall": 3.0, "rock_boulder_dry": 1.8}      # metres, in truth
SPAN["rustic_stone_wall_02"], SPAN["landing_slab"] = 1.5, 3.612
OURS = {"landing_slab"}                                          # not to be downloaded: a script of make/ writes them


def over(name, s, made, paint):
    """The painted recipe `made`, with the scan in its place. Outside TABLE, or without the photographs: as it was."""
    if not there(name) or "base" not in made and paint:
        return made
    from surface import mix, noise, step
    photo, _long, _wide, _upright, keep, contrast, deep = TABLE[name]
    (colour, along, across, rough, height, soft), mean = laid(name, s)
    out = dict(made)
    if name.startswith("wood"):                                 # the lines run along the grain, and bend with what is seen there
        out["line"] = s.v / made["size"] + 1.6 * noise(s.u * 1.3, s.v * 7.0, seed=62) + 2.4 * (soft - 1.0)
    elif name != "town_roof":
        out["line"] = made["line"] + 1.2 * (soft - 1.0)
    if not paint:
        return out
    was = PLAIN[name]
    hue = mean / mean.mean()
    tone = was * ((1.0 - keep) + keep * hue / (hue * was / was.mean()).mean() * was.mean() / was)      # some of the photograph's own colour, as bright as before
    base = tone * np.clip(colour, 0.02, 3.0) ** contrast
    if name == "stone_pier":                                    # laid without mortar: its joints are dark holes, not light lines
        base = base * (0.16 + 0.84 * step(0.60, 0.735, height))[:, None]
    shut = 1.0 - step(0.30, 0.97, s.open)
    base = base * (1.0 - 0.62 * shut)[:, None]
    rub = np.clip(s.wear * 2.0 * (0.35 + 1.1 * noise(s.u * 23, s.v * 60 + s.key, seed=23)) - 0.12, 0.0, 1.0)
    out["base"] = mix(base, np.minimum(tone * 1.55, 0.85), 0.55 * rub)
    old = made.get("slope", (0.0, 0.0)) if name == "wood_beam" else (0.0, 0.0)                         # the hollows of the axe stay in a beam
    out["slope"] = (along * deep + 0.45 * old[0], across * deep + 0.45 * old[1])
    out.pop("solid", None)
    out["rough"] = np.clip(0.55 + 0.45 * rough, 0.0, 1.0) * np.ones(len(s.u), dtype=np.float32) if not name.startswith("wood_tool") else np.clip(0.35 + 0.35 * rough, 0.0, 1.0)
    return out


def _plain():
    from surface import tint
    return {k: np.asarray(tint(v), dtype=np.float32) for k, v in {"wood_deck": "#a69a86", "wood_beam": "#574d43", "wood_board": "#352c25", "wood_tool": "#6b4e33", "stone_dark": "#1f1f1f",
            "stone_gate": "#4e4b46", "stone_break": "#7d7669", "stone_landing": "#8b8579", "town_wall": "#5f5546", "town_roof": "#292928"}.items()}


class _Later(dict):
    def __missing__(self, key):
        self.update(_plain())
        return self[key]


PLAIN = _Later()                                                # the mean colour of the painted recipe: what the scene's light was set by
PLAIN["stone_pier"], PLAIN["stone_path"] = np.float32((0.0168, 0.0163, 0.0156)), np.float32((0.1779, 0.1620, 0.1329))      # the second: #757066
PLAIN["town_stone"], PLAIN["town_shingle"] = np.float32((0.1221, 0.1070, 0.0844)), np.float32((0.0887, 0.0648, 0.0437))      # #625c52 and #54483b


# ------------------------------------------------------------------------------------------------ models that bring their own photographs
SCANS = {}                                                      # {"scan_wooden_lantern_01": how many metres its photographs cover}; tools/dress.py fills it


# places of a photograph that must not be seen, and how far from there the patch is taken: no text and no marks in this world
PATCHES = {"cross_pein_hammer": [((0.733, 0.357, 0.834, 0.424), (0.0, -0.205))]}


@functools.lru_cache(maxsize=None)
def atlas(scan):
    """The photographs of a base model, in full and in halves: colour (linear), climb along x and y, roughness, metal, brightness."""
    import base
    from surface import linear
    files = base.photographs(scan)
    colour = linear(read(files["colour"])).astype(np.float32)
    high, wide = colour.shape[:2]
    way = read(files["normal"]) * 2.0 - 1.0
    deep = np.maximum(way[..., 2:3], 0.25)
    arm = read(files["arm"]) if "arm" in files else np.concatenate([np.ones((high, wide, 1)), read(files["rough"])[..., :1], np.zeros((high, wide, 1))], -1)
    light = np.sqrt(colour.mean(-1, keepdims=True))
    whole = np.concatenate([colour, -way[..., :1] / deep, -way[..., 1:2] / deep, arm[..., 1:2], arm[..., 2:3], light], -1).astype(np.float32)[::-1].copy()
    for (a, b, c, d), (right, up) in PATCHES.get(scan.split("__")[0], []):                      # a stamp or a maker's mark: covered with what lies beside it
        y, x = np.mgrid[int(b * high):int(d * high), int(a * wide):int(c * wide)]
        edge = 0.012 * wide
        share = np.clip(np.minimum.reduce([x - a * wide, c * wide - x, y - b * high, d * high - y]) / edge, 0.0, 1.0)[..., None]
        whole[y, x] = whole[y, x] * (1.0 - share) + whole[y + int(up * high), x + int(right * wide)] * share
    halves = [whole]
    while min(halves[-1].shape[:2]) > 32:
        a = halves[-1]
        a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]        # an odd row is left out
        halves.append((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4.0)
    return halves


def grain(name, u, v, there, fine):
    """Which way the grain runs in one piece of a base model's photograph, u and v in metres as pictures: (cos, sin, how clearly)."""
    if there.sum() < 60:
        return 1.0, 0.0, 0.0
    wide = SCANS[name]
    seen = at(atlas(name[5:]), u.ravel() / wide, v.ravel() / wide, wide / fine)[:, 7].reshape(u.shape)
    down, right = np.gradient(seen)
    inside = there & np.roll(there, 1, 0) & np.roll(there, -1, 0) & np.roll(there, 1, 1) & np.roll(there, -1, 1)
    if inside.sum() < 30:
        return 1.0, 0.0, 0.0
    a, b, c = (right[inside] ** 2).sum(), (right[inside] * down[inside]).sum(), (down[inside] ** 2).sum()
    turn = 0.5 * math.atan2(2.0 * b, a - c) + math.pi / 2.0     # across the steepest way
    return math.cos(turn), math.sin(turn), float(math.hypot(a - c, 2.0 * b) / max(a + c, 1e-12))


def scanned(name, s, paint):
    """What a piece of a base model looks like: its own photographs, and ink lines that run with the grain in them."""
    from surface import noise, step
    wide = SCANS[name]
    made = at(atlas(name[5:]), s.u / wide, s.v / wide, wide / float(np.median(s.fine)))
    metal = step(0.35, 0.65, made[:, 6])
    along, across = s.u * s.grain[:, 0] + s.v * s.grain[:, 1], -s.u * s.grain[:, 1] + s.v * s.grain[:, 0]
    size = SIZES.get(name.split("__")[0], 0.0042)
    line = across / size + 1.3 * noise(along * 2.0, across * 9.0, seed=62) + 1.5 * (made[:, 7] - 0.5)
    out = {"line": line, "way": "v", "size": size, "apart": 8.0 - 3.0 * metal, "ink": (1.0 - metal) * INK.get(name.split("__")[0], 1.0)}      # iron has no grain: with these lines a hammer's head looked like wood
    if not paint:
        return out
    shut = 1.0 - step(0.10, 0.80, s.open)
    base = np.clip(made[:, :3], 0.0, 1.0) * (1.0 - DARK.get(name.split("__")[0], 0.30) * shut)[:, None]
    return {**out, "base": base, "slope": (made[:, 3], made[:, 4]), "rough": np.clip(made[:, 5], 0.05, 1.0), "metal": made[:, 6]}


DARK = {"scan_arms_skin_a": 0.45, "scan_arms_skin_b": 0.40, "scan_arms_skin_c": 0.45, "scan_xr_hand": 0.80}                                    # how dark it is where the thing is closed (between the fingers)
SIZES = {"scan_arms_worn_a": 0.0028, "scan_arms_worn_b": 0.0028, "scan_arms_worn_c": 0.0028, "scan_landing_slab": 0.018, "scan_tally_slate": 0.011, "scan_name_field": 0.0095}                                                      # metres between two ink lines, where it is not 4.2 mm
INK = {"scan_name_field": 0.35, "scan_arms_skin_a": 0.0, "scan_arms_skin_b": 0.0, "scan_arms_skin_c": 0.0, "scan_arms_worn_a": 0.0, "scan_arms_worn_b": 0.0, "scan_arms_worn_c": 0.0, "scan_ally_worn_a": 0.0, "scan_ally_worn_b": 0.0, "scan_ally_worn_c": 0.0, "scan_xr_hand": 0.0, "scan_coat_wool": 0.25, "scan_landing_slab": 0.6, "scan_tally_slate": 0.6}               # how strong those lines are, where not in full: none run over skin, or the hand looks like a zebra


# ------------------------------------------------------------------------------------------------ folds that few triangles cannot carry
def folds(name):
    """What make/clay.py carried over from a statue with 85,000 triangles: (metres to a side, [in full and in halves: normal 3, open, ridge, pale, dark]), or None."""
    file = HERE.parent / "bases" / name / "folds.npz"
    if not file.exists():
        return None
    got = np.load(file)
    halves = [np.concatenate([got["normal"].astype(np.float32), got["rest"].astype(np.float32) / 255.0], -1)]
    while halves[-1].shape[0] > 256:
        a = halves[-1]
        a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]        # an odd row is left out
        halves.append((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4.0)
    return float(got["metres"]), halves


def fold(carried, passes, there, fine):
    """Puts the folds under the paint: the recipes then see the statue's own surface. The model's few flat faces stay in passes["frame"]."""
    from surface import step, unit
    metres, halves = carried
    spots = np.flatnonzero(there)
    tone = np.ones(there.shape, dtype=np.float32)
    uv, mask, frame, place = passes["uv"].reshape(-1, 3), passes["mask"].reshape(-1, 3), passes["frame"].reshape(-1, 3), passes["local"].reshape(-1, 3)
    normal = passes["normal"].reshape(-1, 3)
    for k in range(0, len(spots), 400000):
        some = spots[k:k + 400000]
        made = at(halves, uv[some, 0] / metres, uv[some, 1] / metres, metres / fine)
        way = unit(made[:, :3])
        lost = (way * frame[some]).sum(-1) < 0.05
        way[lost] = frame[some][lost]
        normal[some] = way
        shut, ridge, pale, dark = made[:, 3], made[:, 4], made[:, 5], made[:, 6]
        mask[some, 1] = np.minimum(mask[some, 1], 1.0) * (0.25 + 0.75 * np.clip(shut * 1.25, 0.0, 1.0))
        mask[some, 0] = np.maximum(mask[some, 0] * 0.4, 0.42 * step(0.58, 0.98, ridge))
        tone.reshape(-1)[some] = 2.0 ** ((pale - 0.5) * 3.2) * (1.0 - 0.62 * step(0.46, 0.05, ridge)) * (1.0 - 0.997 * step(0.20, 0.60, dark))      # the hollow of a hood is black, not grey
        uv[some, 0], uv[some, 1] = np.arctan2(place[some, 0], -place[some, 1]) * 0.24, place[some, 2]          # one way for the threads, whatever way the pieces lie
    passes["tone"] = tone[..., None]


WOVEN = {"dead_cloth": ("caban", 0.42, 1.15, 1.0), "dead_linen": ("rough_linen", 0.36, 1.10, 0.9), "dead_dark": ("hessian_380", 0.40, 1.0, 0.9)}   # photograph, metres to a side, contrast, depth


def woven(name, s, made, tone):
    """Real cloth on the dead who are built after statues: a photograph from three sides, so that no seam is seen; without a colour of its own."""
    from surface import step
    # An engraver's rule: strokes stand where a fold turns into its shade, and the light parts stay free. Lines all over the cloth look like stripes and hide the folds.
    made = {**made, "ink": 0.0 if name == "dead_dark" else made.get("ink", 1.0) * (1.0 - step(0.45, 0.85, s.open)) * step(0.05, 0.12, tone.ravel()), "apart": 6.0,
            "void": 1.0 - step(0.02, 0.08, tone.ravel())}
    base = made["base"] * tone
    if name not in WOVEN or not (HERE / WOVEN[name][0] / "colour.jpg").exists():
        return {**made, "base": base}
    photo, wide, contrast, deep = WOVEN[name]
    halves, _mean = scan(photo)
    dense = wide / float(np.median(s.fine))
    share = np.abs(s.normal) ** 4.0
    share = share / share.sum(-1, keepdims=True)
    light, bent = np.zeros(len(s.u), dtype=np.float32), np.zeros((len(s.u), 3), dtype=np.float32)
    x, y, z = s.local.T
    for axis, (a, b, i, j) in enumerate(((y, z, 1, 2), (x, z, 0, 2), (x, y, 0, 1))):
        got = at(halves, a / wide + 0.31 * axis, b / wide + 0.17 * axis, dense)
        broad = at(halves, a / wide + 0.31 * axis, b / wide + 0.17 * axis, 32.0)[:, :3].mean(-1)      # only its threads: what is broader comes again with every picture, a grid
        light += share[:, axis] * got[:, :3].mean(-1) / np.clip(broad, 0.3, 3.0)
        bent[:, i] += share[:, axis] * got[:, 3] * deep
        bent[:, j] += share[:, axis] * got[:, 4] * deep
    out = {**made, "base": np.clip(base * np.clip(light, 0.05, 2.5)[:, None] ** contrast, 0.0, 0.64)}
    out["solid"] = (made["solid"] if "solid" in made else 0.0) + bent
    return out


def wanted():
    """The photographs that TABLE and WOVEN use, the rust that make/hook.py mixes, the leather of make/look_arms.py, and the fleece of make/look_bell.py."""
    return sorted(({row[0] for row in [*TABLE.values(), *WOVEN.values()]} | {"rust_coarse_01", "brown_leather", "curly_teddy_natural"}) - OURS)


def fetch():
    import concurrent.futures
    import urllib.request
    head = {"User-Agent": "model-reference-fetcher/1.0"}
    take = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=120).read()

    def one(photo):
        about = json.loads(take("https://api.polyhaven.com/files/" + photo))
        for part, key in FILES.items():
            file = HERE / photo / (part + ".jpg")
            if key in about and not file.exists():
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(take(about[key][SIZE.get(photo, "2k")]["jpg"]["url"]))
        return photo
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        print("photos: " + ", ".join(pool.map(one, wanted())))


if __name__ == "__main__" and sys.argv[1:] == ["get"]:
    fetch()
