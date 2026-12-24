"""find_stones.py: finds every single stone in a measured wall, for make/scanwall.py.

    uv run --no-project --with numpy --with pillow --with scipy --with scikit-image python blender/tools/find_stones.py broken_wall

Reads work/photos/<name>/height.jpg and colour.jpg, writes make/<name>_stones.png: one gray per stone, 768 x 768 for the whole photograph, which repeats.
A joint is a narrow valley, or a line of bright mortar; the stones are the hills between them. Two hills with hardly a valley between them are one stone.
Needs scipy and scikit-image, which Blender's own Python has not; so its result is kept beside the models and this need not run again.
"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
from skimage import filters, measure, morphology, segmentation

ROOT = pathlib.Path(__file__).resolve().parent.parent
N, PAD, DEEP = 1024, 200, 0.122 * 1.8                            # texels worked on, how far the picture is carried on over its edges, metres of the gray scale
# Seen by eye on the photograph (texels from its upper left corner): these places lie on one stone each, though a crack or a change of colour runs through it.
SAME = {"broken_wall": [[(30, 650), (90, 680), (150, 655), (85, 625)], [(222, 112), (245, 80), (320, 95)], [(410, 95), (465, 100)], [(135, 530), (195, 530)], [(740, 400), (830, 405)],
                        [(608, 425), (640, 370)], [(716, 512), (680, 545)], [(385, 745), (372, 785)], [(440, 850), (525, 860)], [(640, 885), (610, 850)], [(725, 950), (730, 905)]]}


def tile(name, part):
    picture = np.asarray(Image.open(ROOT / "work" / "photos" / name / (part + ".jpg")).convert("RGB").resize((N, N), Image.BOX)).astype(np.float32) / 255.0
    return np.pad(picture, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap")


def borders(label, wall):
    """For each pair of neighbours: how high the wall between them is, and how long."""
    pairs = {}
    for one, two, high in ((label[1:], label[:-1], np.maximum(wall[1:], wall[:-1])), (label[:, 1:], label[:, :-1], np.maximum(wall[:, 1:], wall[:, :-1]))):
        meet = one != two
        a, b = np.minimum(one[meet], two[meet]), np.maximum(one[meet], two[meet])
        for x, y, v in zip(a.tolist(), b.tolist(), high[meet].tolist()):
            pairs.setdefault((x, y), []).append(v)
    return pairs


def full(places):
    """How much of its own convex outline a shape fills: a stone nearly all of it, two stones that only touch much less."""
    if len(places) < 20:
        return 1.0
    hull = ConvexHull(places)
    return len(places) / (hull.volume + 0.5 * hull.area + 1.0)


def joined(label, wall, least, low, most):
    """Small ones, and those with next to nothing between them, go to a neighbour, if both together still have a stone's shape."""
    while True:
        area, best, shape = np.bincount(label.ravel()), {}, {}
        for (a, b), v in borders(label, wall).items():
            v = np.sort(v)
            open_part = np.mean(v[: max(1, int(0.75 * len(v)))])  # a stone's own crack is never open over most of its length
            small = min(area[a], area[b])
            round_it = 3.54 * np.sqrt(small)                     # the way round a round stone of that size
            tiny = small < least
            if not tiny and (open_part > low or len(v) < 0.15 * round_it or area[a] + area[b] > most):
                continue
            for k in (a, b):
                if k not in shape:
                    shape[k] = np.argwhere(label == k)
            both = full(np.concatenate([shape[a], shape[b]]))
            if both < (0.70 if tiny else 0.88):
                continue
            worth = open_part - 0.4 * len(v) / round_it - both - (2.0 if tiny else 0.0)
            for one in (a, b):
                if one not in best or worth < best[one][0]:
                    best[one] = (worth, a, b)
        new, done = np.arange(area.size), set()
        for _worth, a, b in sorted(set(best.values())):
            if a not in done and b not in done:
                new[a] = b
                done |= {a, b}
        if not done:
            return label
        label = new[label]


def stones(name):
    high, colour = tile(name, "height")[..., 0] * DEEP, tile(name, "colour")
    soft = nd.gaussian_filter(high, 1.2)
    valley = morphology.closing(soft, morphology.disk(11)) - soft
    line = filters.sato(soft, sigmas=[2, 3.5, 5], black_ridges=True)
    line /= np.percentile(line, 99)
    mortar = nd.gaussian_filter(colour.mean(-1) + 1.2 * (colour[..., 0] - colour[..., 2]), 1.5)
    mortar = np.clip((mortar - np.percentile(mortar, 60)) / (np.percentile(mortar, 97) - np.percentile(mortar, 60)), 0, 1)
    wall = nd.gaussian_filter(np.clip(line, 0, 1.2) + np.clip(valley / 0.02, 0, 1.5) * 0.7 + 0.35 * mortar, 1.0)
    hill = nd.gaussian_filter(nd.distance_transform_edt(wall < 0.42), 2.0)
    label = segmentation.watershed(wall - 0.012 * hill, measure.label(morphology.h_maxima(hill, 1.6)))
    label = joined(label, wall, 560, 0.36, 21000)
    # A stone that runs over the picture's edge is there twice: give both one number.
    root = {k: k for k in np.unique(label).tolist()}

    def find(k):
        while root[k] != k:
            k = root[k]
        return k
    size = np.bincount(label.ravel())
    for one, two in ((label[:PAD * 2], label[N:N + PAD * 2]), (label[:, :PAD * 2], label[:, N:N + PAD * 2])):
        pairs, count = np.unique(np.stack([one.ravel(), two.ravel()]), axis=1, return_counts=True)
        here, there = np.bincount(one.ravel(), minlength=size.size), np.bincount(two.ravel(), minlength=size.size)
        for (a, b), n in zip(pairs.T.tolist(), count.tolist()):
            if n > 0.55 * min(here[a], there[b]) and n > 60:
                root[find(a)] = find(b)
    label = np.vectorize(find)(label)[PAD:PAD + N, PAD:PAD + N]
    for places in SAME.get(name, ()):
        for x, y in places[1:]:
            label[label == label[y, x]] = label[places[0][1], places[0][0]]
    return np.unique(label, return_inverse=True)[1].reshape(N, N), wall[PAD:PAD + N, PAD:PAD + N], colour[PAD:PAD + N, PAD:PAD + N]


if __name__ == "__main__":
    name = sys.argv[1]
    label, _wall, colour = stones(name)
    assert label.max() < 255, "too many stones for one gray each: %d" % label.max()
    small = np.asarray(Image.fromarray(label.astype(np.uint8)).resize((768, 768), Image.NEAREST))
    out = ROOT / "make" / (name + "_stones.png")
    Image.fromarray(small).save(out, optimize=True)
    size = np.bincount(label.ravel()) * (5.4 / N) ** 2
    print("%s: %d stones, half of them over %.2f square metres, the biggest %.2f; %d KB" % (out, len(size), np.median(size), size.max(), out.stat().st_size // 1024))
    if len(sys.argv) > 2:
        edge = (label != np.roll(label, 1, 0)) | (label != np.roll(label, 1, 1))
        edge |= np.roll(edge, 1, 0) | np.roll(edge, 1, 1)
        show = colour.copy()
        show[edge] = (1.0, 0.1, 0.0)
        Image.fromarray(np.uint8(show * 255)).save(sys.argv[2], quality=90)
