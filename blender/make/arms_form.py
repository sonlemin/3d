"""arms_form.py: the form of a forearm that has hauled rope for thirty years: for make/arms_base.py (the skin's points) and make/arms_skin.py (its slopes and its ink).

Built after a real base: the arm of "Body Male - Realistic" by Dan Ulrich, sculpted, 677,000 points, in Blender Studio's Human Base Meshes 1.4.1 (CC0 in the
file's own asset data, https://download.blender.org/demo/asset-bundles/human-base-meshes/). real() measures it: how far its skin lies from the arm's middle, at each
place up the arm and round it. On it lie the muscles and cords one by one (MUSCLES), as a lean hard-worked arm of fifty shows them and that calm base does not:
where each begins, runs and ends is anatomy (Gray's plates), how sharply they part was looked at in two drawings and photographs:
  Peter Paul Rubens, "Anatomical Studies: a left forearm in two positions and a right forearm", CC0, https://www.metmuseum.org/art/collection/search/342377
      (its pen strokes too: long ones down the furrows, short bent ones over a belly's shaded side: the pattern of the ink in arms_skin.py)
  Lewis Hine, "Power House Mechanic", 1920 (work/refs/arms_smith 021 to 029); "Study of a hand", CC0, https://www.metmuseum.org/art/collection/search/191861

Places are (up, way): metres up from the wrist; degrees round the arm, 0 the middle of its inner side, 90 the thumb's side, 180 the back, -90 the little finger's.
They turn with the skin: `way` 0 is the palm's side at the wrist and the bend of the elbow at the elbow.

    relief(up, way)      metres that the muscles stand over (+) or lie under (-) the smooth arm
    parting(up, way)     (the furrow's own number, how far apart the two highest muscles are there, how high both are): furrows are where that is 0
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import numpy as np

BUNDLE = "https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip"
S, E, W = np.array([0.208, 0.016, 1.325]), np.array([0.285, 0.0075, 1.100]), np.array([0.3735, -0.066, 0.878])      # its left shoulder, elbow and wrist (it faces -y, z up)
THUMBWARD = np.array([0.06, -1.0, 0.05])                          # from its little finger's root to that of the forefinger
RADIUS = 0.040                                                    # a degree round the arm is so wide, for the muscles' own measures

# name: the line it runs on, (up, way) from its cord at the wrist to where it begins; how high it stands in millimetres, and half its width, at each of these points
MUSCLES = {
    "outer":     [(0.000, 88, 0.6, 5.0), (0.045, 80, 1.6, 6.0), (0.095, 72, 3.2, 10.0), (0.150, 70, 5.4, 15.0), (0.200, 74, 6.4, 17.5), (0.250, 82, 5.6, 16.0), (0.300, 92, 3.5, 14.0), (0.345, 104, 0.8, 11.0)],      # brachioradialis: the big one on the thumb's side
    "stretcher": [(0.000, 128, 1.2, 4.5), (0.050, 120, 1.8, 6.0), (0.100, 112, 3.0, 8.5), (0.150, 109, 4.6, 11.0), (0.200, 110, 5.6, 12.0), (0.245, 108, 4.8, 11.0), (0.285, 107, 2.0, 9.0)],      # the long and short radial stretchers
    "fingers":   [(-0.010, 178, 1.5, 7.0), (0.040, 176, 1.7, 7.5), (0.090, 168, 2.9, 9.5), (0.140, 158, 4.4, 11.5), (0.190, 147, 5.0, 11.0), (0.235, 135, 3.8, 9.0), (0.270, 124, 1.4, 7.0)],       # the stretcher of the fingers
    "slant":     [(-0.012, 98, 0.8, 4.0), (0.018, 116, 2.4, 6.0), (0.045, 138, 2.6, 7.0), (0.075, 158, 1.6, 6.0), (0.100, 172, 0.2, 5.0)],                                                          # the thumb's own, that come out slanting over the others
    "back":      [(0.000, -146, 1.2, 4.0), (0.050, -156, 1.8, 5.5), (0.100, -167, 3.2, 8.0), (0.150, -177, 4.4, 9.5), (0.200, 172, 4.0, 9.0), (0.245, 152, 2.2, 7.5), (0.270, 138, 0.8, 6.0)],     # the ulna's stretcher
    "under":     [(-0.004, -58, 1.9, 4.5), (0.045, -66, 2.2, 6.0), (0.095, -78, 3.4, 10.0), (0.150, -92, 4.8, 13.5), (0.200, -98, 5.0, 14.0), (0.245, -98, 3.6, 12.0), (0.280, -96, 1.2, 9.0)],      # the ulna's bender, along the little finger's side
    "inner":     [(-0.004, 22, 1.8, 3.6), (0.045, 17, 2.0, 4.8), (0.090, 6, 3.0, 8.5), (0.135, -10, 4.6, 12.0), (0.185, -32, 5.2, 12.5), (0.230, -55, 3.8, 11.0), (0.270, -78, 1.0, 9.0)],        # the radial bender: the middle of the inner side
    "cord":      [(-0.006, -4, 2.0, 2.6), (0.045, -8, 1.8, 3.4), (0.090, -18, 2.6, 6.5), (0.135, -36, 4.0, 9.5), (0.185, -58, 4.6, 10.5), (0.230, -75, 3.0, 9.0), (0.265, -86, 0.8, 7.0)],         # the palm's own long cord and the finger benders under it
    "round":     [(0.150, 46, 0.3, 6.0), (0.185, 30, 2.4, 9.0), (0.225, 4, 3.6, 10.0), (0.260, -30, 2.4, 9.0), (0.285, -62, 0.4, 7.0)],                                                             # pronator teres: slanting under the bend of the elbow
    "upper":     [(0.262, 6, 0.8, 5.0), (0.295, 4, 3.6, 10.0), (0.345, 2, 6.0, 20.0), (0.400, 0, 7.5, 25.0), (0.520, 0, 7.5, 25.0)],                                                                  # biceps and its cord
    "behind":    [(0.310, 178, 1.0, 12.0), (0.360, 172, 4.0, 22.0), (0.430, 165, 6.0, 28.0), (0.520, 160, 6.0, 28.0)]}                                                                              # triceps
NAMES = list(MUSCLES)
# the bones that lie under the skin itself: (up, way, height in millimetres, half length up the arm, half width)
BONES = ((0.012, -146, 5.0, 10.0, 8.0), (-0.002, 84, 2.2, 9.0, 8.0), (0.283, 180, 5.0, 14.0, 10.0), (0.280, -98, 3.4, 11.0, 9.0), (0.276, 112, 2.2, 10.0, 9.0))      # the ulna's head, the radius's end, the elbow's point, its inner and its outer knob
SOFT = 0.35                                                       # millimetres: how softly two of them meet

wrap = lambda a: (np.asarray(a) + 180.0) % 360.0 - 180.0


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def each(up, way):
    """How high each muscle stands at these places: (n, len(NAMES)), millimetres."""
    up, way = np.broadcast_arrays(np.asarray(up, dtype=np.float32), np.asarray(way, dtype=np.float32))
    out = np.zeros(up.shape + (len(NAMES),), dtype=np.float32)
    for k, name in enumerate(NAMES):
        p = np.array(MUSCLES[name], dtype=float)
        ways = np.degrees(np.unwrap(np.radians(p[:, 1])))
        spots = np.linspace(p[0, 0], p[-1, 0], 60)                  # a soft line through its points
        rows = [_curve(p[:, 0], v, spots) for v in (ways, p[:, 2], p[:, 3])]
        middle, high, half = (np.interp(up, spots, v) for v in rows)
        off = wrap(way - middle) * math.radians(1.0) * RADIUS * 1000.0
        ends = smooth((up - p[0, 0] + 0.012) / 0.020) * smooth((p[-1, 0] + 0.012 - up) / 0.024)
        x = np.clip(np.abs(off) / (half * 1.30), 0.0, 1.0)
        out[..., k] = high * ends * (1.0 - x * x) ** 1.15
    return out


def _curve(x, y, at):
    """Soft and without overshoot between keys (Fritsch and Carlson)."""
    d = np.diff(y) / np.diff(x)
    m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0.0), d[-1]]
    k = np.clip(np.searchsorted(x, at) - 1, 0, len(d) - 1)
    h = x[k + 1] - x[k]
    t = np.clip((at - x[k]) / h, 0.0, 1.0)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * y[k] + (t ** 3 - 2 * t ** 2 + t) * h * m[k] + (3 * t ** 2 - 2 * t ** 3) * y[k + 1] + (t ** 3 - t ** 2) * h * m[k + 1]


def bones(up, way):
    out = 0.0
    for at, round_, high, long, half in BONES:
        far = ((up - at) * 1000.0 / long) ** 2 + (wrap(way - round_) * math.radians(1.0) * RADIUS * 1000.0 / half) ** 2
        out = np.maximum(out, high * np.exp(-far))
    return out


def relief(up, way):
    m = each(up, way)
    top = SOFT * np.log(np.exp(m / SOFT).sum(-1)) - SOFT * math.log(len(NAMES))      # the highest of them, softly
    up = np.asarray(up, dtype=np.float32)
    return np.maximum(top, bones(up, way)) / 1000.0


def parting(up, way):
    m = each(up, way)
    order = np.argsort(m, axis=-1)
    one, two = order[..., -1], order[..., -2]
    high = np.take_along_axis(m, order[..., -2:], -1)
    return np.minimum(one, two) * 16 + np.maximum(one, two), high[..., 1] - high[..., 0], high[..., 0]


# ------------------------------------------------------------------------------------------------ the real arm under them
def fetch():
    """The left arm of the real base, cut out once: work/bases/studio_arm/arm.npz (points, faces)."""
    folder = base.HERE / "studio_arm"
    file = folder / "arm.npz"
    if not file.exists():
        import bpy
        import shutil
        import urllib.request
        import zipfile
        folder.mkdir(parents=True, exist_ok=True)
        zip_, blend = folder / "bundle.zip", folder / "bundle.blend"
        ask = urllib.request.Request(BUNDLE, headers={"User-Agent": "model-reference-fetcher/1.0"})
        with urllib.request.urlopen(ask, timeout=300) as got, open(zip_, "wb") as out:
            shutil.copyfileobj(got, out)
        with zipfile.ZipFile(zip_) as pack:
            name = next(n for n in pack.namelist() if n.endswith("human_base_meshes_bundle.blend"))
            with pack.open(name) as got, open(blend, "wb") as out:
                shutil.copyfileobj(got, out)
        with bpy.data.libraries.load(str(blend), link=False) as (_there, here):
            here.objects = ["GEO-body_male_realistic"]
        item = here.objects[0]
        bpy.context.scene.collection.objects.link(item)
        next(m for m in item.modifiers if m.type == "MULTIRES").levels = 3
        mesh = item.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        v, f = np.empty(len(mesh.vertices) * 3), np.empty(len(mesh.polygons) * 4, dtype=np.int32)
        mesh.vertices.foreach_get("co", v)
        mesh.polygons.foreach_get("vertices", f)
        v, f = v.reshape(-1, 3), f.reshape(-1, 4)
        f = f[((v[:, 0] > 0.17) & (v[:, 2] > 0.60))[f].all(1)]
        used = np.unique(f)
        new = np.full(len(v), -1)
        new[used] = np.arange(len(used))
        np.savez_compressed(file, v=v[used].astype(np.float32), f=new[f].astype(np.int32))
        bpy.data.objects.remove(item)
        zip_.unlink()
        blend.unlink()
    got = np.load(file)
    return got["v"].astype(float), got["f"]


def real(steps, angles, fore, upper, spiral, middle_line, bend):
    """How far the real arm's skin lies from its middle: at `steps` metres up OUR arm, at `angles` degrees; in our metres."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    unit = lambda v: v / np.linalg.norm(v)
    spots, faces = fetch()
    tree = BVHTree.FromPolygons(spots.tolist(), faces.tolist())
    along, down, size, more = unit(W - E), unit(E - S), np.linalg.norm(W - E) / fore, np.linalg.norm(E - S) / upper
    front = unit(along * (down @ along) - down)
    outer = np.cross(along, front)
    palm = math.degrees(math.atan2(THUMBWARD @ outer, THUMBWARD @ front)) - 90.0
    out = np.full((len(steps), len(angles)), np.nan)
    for j, far in enumerate(steps):
        there = far * size if far <= fore else fore * size + (far - fore) * more
        at, way = middle_line(there, W, E, S, bend * size)
        ahead = np.cross(outer, way)
        for i, a in enumerate(np.radians(angles + palm * spiral(far))):
            hit = tree.ray_cast(Vector(at), Vector(ahead * math.cos(a) + outer * math.sin(a)), 0.12)
            if hit[3] is not None:
                out[j, i] = hit[3] / size
    for row in out:
        good = ~np.isnan(row)
        row[:] = np.interp(np.arange(len(row)), np.nonzero(good)[0], row[good], period=len(row))
    return out
