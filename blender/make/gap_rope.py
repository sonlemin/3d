"""gap_rope: the rope that stays across the gap when a section has fallen. A sister of the rail rope, in the same photographs of a real rope: "Modular Wooden
Pier" by Rico Cilliers (Poly Haven, CC0, https://polyhaven.com/a/modular_wooden_pier); rail_rope.fibre() paints them.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/gap_rope.py -- gap_rope

What it does in the game: the warden hangs under it and crosses hand over hand, with the rope 30 to 70 cm above the eye:
no other rope is seen from so near, and always from below. How it is held: it runs on 24 cm past the gap at both ends,
pressed against the underside of the neighbours' next planks, through a staple as thick as a thumb, and behind that its three
strands are tied into a wall knot (Ashley 671), which cannot slip through. So the model is 48 cm longer than the game's gray rope.
It sags 40 cm.

Its wear is in its form and in its photograph: the pull has drawn its lay long; thick and round at the ends, where nobody holds on;
thin, flat, dark and greasy in the middle, where every hand has gone; and near the lowest point one strand was worn almost
through, its yarns stand off, and somebody has bound it with tarred cord, turn against turn.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
from mathutils import Vector
import kit
import shape
from rail_rope import HAND, ROUND, ease, hemp, ironed, loose, near, skin, strand, wave, whipping

HALF, SAG = 2.74, 0.40    # metres: half its length, how far it hangs through
GAP, FREE = 2.50, 2.45    # half the gap; from here on it bends level, to lie against the planks' undersides
UNDER = 0.0565 - 0.04     # the planks' undersides are 2 cm above this rope's zero line: so far below it runs the rope there
THICK, WORN = 0.0365, 0.0285  # from the axis to a strand's back: at the ends, in the middle
LAY = 0.36                # one full turn of a strand, as in rail_rope.ROWS
STEP = 0.0571             # between two points along a strand
GROOVE = 0.43
STAPLE, KNOT = 2.606, 2.672  # where the staples and the knots sit, metres from the middle
BOUND, TURNS, CORD = 2.94, 6, 0.0135  # the binding: its middle (metres from the low end), how often round, metres a turn


def place(t, r, a):
    """The point t metres along (measured level), r from the rope's axis, a radians round it: 90 degrees is up."""
    y = t - HALF
    away, bent = min(abs(y), FREE), min(abs(y) - FREE, 2.0 * (GAP - FREE)) if abs(y) > FREE else 0.0
    slope = 2.0 * SAG * away / GAP ** 2
    z = SAG * ((away / GAP) ** 2 - 1.0) - UNDER + slope * (bent - bent ** 2 / (4.0 * (GAP - FREE)))
    up = Vector((0.0, -math.copysign(slope * (1.0 - bent / (2.0 * (GAP - FREE))), y), 1.0)).normalized()
    return Vector((r * math.cos(a), y, z)) + up * (r * math.sin(a))


def build(name):
    chance = random.Random(5)
    collection = kit.start(name, reference=False)
    long = 2.0 * HALF
    pace, slip = wave(chance, (2.6, 1.6, 0.9), 1.05), [wave(chance, (1.5, 0.9), math.radians(8.0)) for _k in range(3)]
    proud = [wave(chance, (1.4, 0.8, 0.45), 0.095) for _k in range(3)]

    def turned(t):
        return math.radians(90.0) + HAND * (math.tau * t / LAY + pace(t) * ease(t, long))

    def stands(k, t):
        thick = THICK - (THICK - WORN) * near(t, HALF + 0.15, 1.05) - 0.0035 * near(t, BOUND, 0.075)      # drawn in under the cord
        thick *= 1.0 - 0.16 * near(t, BOUND, 0.13) * (k == 2)                                            # the strand that is worn half through
        return thick * (1.0 + proud[k](t) * ease(t, long)), slip[k](t) * ease(t, long)

    rope = hemp(collection, skin(place, long, turned, stands, STEP, groove=GROOVE, row=name), name)
    kit.crisp(rope, 180.0)
    parts = [rope]

    # The lantern hangs under the eye that looks up at the binding, so steep turns would show that eye only their near side, all of one
    # brightness; these are flat enough to show both
    parts.append(hemp(collection, whipping(place, stands(0, BOUND)[0] * 0.985, BOUND, TURNS, CORD, chance, sides=10, thick=0.0082, slant=0.0055), "cord"))
    kit.crisp(parts[-1], 60.0)

    for end in (-1.0, 1.0):  # the staples: their legs go up into the plank
        y, low = end * STAPLE, -UNDER - THICK
        path = [(-.056, y, .045), (-.055, y + .002, low + .033), (-.038, y + .004, low + .005), (0.0, y + .001, low - .003), (.037, y - .001, low + .006), (.055, y - .004, low + .034), (.057, y - .002, .045)]
        parts.append(ironed(collection, shape.tube(path, 0.0135, 6), "staple", 3 + int(end), None))
        # a wall knot: each strand goes under the next one and up, drawn tight round the rope
        points, middle = [], Vector((0.0, end * KNOT, -UNDER - .006))
        for a in (math.tau * k / 18.0 for k in range(18)):
            spot = Vector((.0168 * (math.sin(a) + 2.0 * math.sin(2.0 * a)), end * KNOT + .017 * math.sin(3.0 * a), -UNDER - .006 + .0168 * (math.cos(a) - 2.0 * math.cos(2.0 * a))))
            points.append((spot, Vector((spot.x - middle.x, 0.0, spot.z - middle.z)).normalized(), 1.0))
        parts.append(hemp(collection, strand(points, 0.0185, 0.0185, ROUND, closed=True, start=1.0 + 0.4 * end), "knot"))
        kit.crisp(parts[-1], 80.0)
    parts += loose(collection, name, place, turned, stands)

    kit.join(parts, name)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__" and "--" in sys.argv:
    good = [build(name) for name in sys.argv[sys.argv.index("--") + 1:] if not name.startswith("--")]
    sys.exit(0 if all(good) else 1)
