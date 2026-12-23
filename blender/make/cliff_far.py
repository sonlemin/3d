"""cliff_far: what carries the far pier, a masonry foot on a needle of rock, alone in the gorge.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/cliff_far.py -- cliff_far

What it does in the game: over the rail, or through a gap in the planks, one sees that the wall at the end of the bridge
stands on next to nothing. The lantern reaches the first courses only; the rest is black.

How it is held together: by weight, as the pier on it is. Each course stands out a hand farther than the one above, to
the sides and to the back. Toward the bridge it hardly may, because nothing may show between the planks: there the foot
is almost upright. The stones are cut by cliff_town's course(), as the town pier's foot is. The rock has the grain of
the whole mountain; it comes up behind the stones like a collar, leans in under them to a neck 5 m thick, and one long
flake has already come away from it.
"""
import math
import pathlib
import random
import sys

from mathutils import Matrix, Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import cliff_town as cliff
import kit
import masonry
import shape

SEED = 4
# The foot, course by course, as one sees it from the bridge (its left is -x): the stones, half its width, how far it
# stands toward the bridge, its top and bottom. It widens to the sides and back; toward the bridge it hardly may.
FOOT = [
    ("aaabbbbccdddeeee", 3.62, -0.10, -1.93, -2.62),
    ("aabbbccccddddee", 3.86, -0.02, -2.60, -3.38),
    ("aaaabbbcccddeee", 4.02, 0.05, -3.36, -4.02),
    ("aabbbbccdddeeee", 4.34, 0.10, -4.00, -4.95),
    ("aaabbcccccddeee", 4.52, 0.17, -4.93, -5.62),
    ("aaaabbbccddddee", 4.86, 0.22, -5.60, -6.60),
    ("aabbbccccddeeee", 5.02, 0.25, -6.58, -7.40),
]
# The rock: plan at the top, foot, top, lean of its sides, slope of its head, how it breaks, how large its pieces are.
NEEDLE = {
    "bed": ([(-5.2, 0.3), (0.4, -0.15), (5.1, 0.1), (5.4, 3.4), (3.6, 6.4), (-2.8, 6.6), (-5.4, 4.0)], -14.5, -7.2, (12, 13, 17, 16, 14, 16, 13), (-3, 0), cliff.BLOCKS, 2.4),
    "collar left": ([(-6.3, 1.9), (-4.6, 1.2), (-4.4, 5.4), (-5.8, 5.6)], -10.0, -5.7, (12, 0, 4, 19), (-14, 6), cliff.SLABS, 1.6),
    "collar back": ([(-4.4, 4.7), (4.0, 4.5), (4.6, 7.0), (-0.6, 8.4), (-4.0, 7.4)], -12.5, -4.3, (0, 15, 20, 21, 17), (-9, -4), cliff.PILLARS, 2.1),
    "collar right": ([(4.5, 1.6), (6.4, 2.2), (6.1, 5.2), (4.4, 5.6)], -11.0, -6.4, (10, 18, 12, 0), (-22, 5), cliff.SLABS, 1.6),
    "neck": ([(-2.9, 1.1), (2.4, 0.8), (2.9, 3.1), (1.4, 5.0), (-2.2, 4.8)], -23.5, -13.0, (2, 4, 3, 5, 3), None, cliff.PILLARS, 2.6),
    "flake": ([(2.5, 1.3), (3.7, 1.8), (3.5, 4.2), (2.3, 4.0)], -25.0, -15.0, (-2, -3, 0, 0), (-32, 0), cliff.SLABS, 2.6),
    "stem": ([(-2.5, 1.0), (2.0, 0.6), (2.7, 3.0), (1.0, 5.2), (-2.5, 4.5)], -31.8, -22.0, (-4, -5, -6, -4, -5), None, cliff.SLABS, 2.8),
}
# Plain solids deep inside it, so that no crack is open to the other side.
CORES = [([(-3.7, 1.2), (3.5, 1.1), (3.4, 4.7), (-3.4, 4.8)], -14.0, -7.7, 13), ([(-1.55, 1.9), (1.35, 1.6), (1.4, 3.5), (-1.5, 3.8)], -31.2, -11.0, -1)]
EYES = [Vector(p) for p in ((0, -14, 1.6), (2.2, -6, 1.6), (-14, -20, -6), (16, -18, 4), (25, -8, -18), (-25, -6, -20), (0, -30, -28), (28, 12, -4), (-28, 12, -4), (0, 34, 0), (14, 30, -20), (-14, 30, -20), (0, 0, 60))]


def build(name):
    collection = kit.start(name, reference=False)
    parts = []

    def luck(key):
        return random.Random("%d %s" % (SEED, key))

    def add(made, move=None):
        parts.append(shape.put(collection, made, "stone", "stone_dark", move))

    pieces = []
    for key, (plan, low, high, lean, head, kind, large) in NEEDLE.items():
        made = cliff.crack(cliff.mass(plan, low, high, lean, head), luck(key), lambda place: large, kind)
        pieces += [cliff.chipped(piece, luck(key + str(k))) for k, piece in enumerate(made)]
    for piece in cliff.only_seen(pieces, EYES):
        add(piece)
    for plan, low, high, lean in CORES:
        add(cliff.done(cliff.mass(plan, low, high, lean, (0, 0))))
    round_ = Matrix.Rotation(math.pi, 4, "Z")  # a course looks toward +y, and here the bridge is the other way
    for one in FOOT:
        for stone, move in cliff.course(luck, *one, back=-4.0 - (one[1] - 3.6) * 0.8, most=0.045):
            add(stone, round_ @ move)
    add(masonry.core((-3.35, 0.45, -7.6), (3.35, 4.2, -2.02)))
    cliff.apart(parts)
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["cliff_far"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
