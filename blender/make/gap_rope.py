"""gap_rope: the rope that stays across the gap when a section has fallen.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/gap_rope.py -- gap_rope

What it does in the game: the warden hangs under it and crosses hand over hand, with the rope 30 to 70 cm above the eye:
no other rope is seen from so near, and always from below. How it is held: it runs on 12 cm past the gap at both ends,
pressed against the underside of the neighbours' next planks, and a staple as thick as a finger holds it there. So the
model is 24 cm longer than the game's gray rope. It sags 40 cm.

A sister of the rail rope, laid the same way and a little thinner. The pull has drawn its lay long. Its wear is in its
form: thick and round at the ends, where nobody holds on, thin in the middle, where every hand has gone; and near the
lowest point, where it was worn almost through, somebody has bound it with cord.
"""
import math
import pathlib
import random
import sys

from mathutils import Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape
from rail_rope import HAND, ease, measure, near, skin, wave

HALF, SAG = 2.62, 0.40    # metres: half its length, how far it hangs through
GAP, FREE = 2.50, 2.45    # half the gap; from here on it bends level, to lie against the planks' undersides
UNDER = 0.0565 - 0.04     # the planks' undersides are 2 cm above this rope's zero line: so far below it runs the rope there
THICK, WORN = 0.0365, 0.0285  # from the axis to a strand's back: at the ends, in the middle
LAY = 0.36                # one full turn of a strand
STEP = 0.0550             # between two points along a strand
GROOVE = 0.48
STAPLE = 2.592            # where the two staples sit, metres from the middle
BOUND, TURNS, CORD = 2.82, 4, 0.026  # the binding: its middle (metres from the low end), how often round, metres a turn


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
    collection = kit.start(name)
    long = 2.0 * HALF
    pace, slip = wave(chance, (2.6, 1.6), 0.9), [wave(chance, (1.5, 0.9), math.radians(7.0)) for _k in range(3)]
    proud = [wave(chance, (1.4, 0.8), 0.07) for _k in range(3)]

    def turned(t):
        return math.radians(90.0) + HAND * (math.tau * t / LAY + pace(t) * ease(t, long))

    def stands(k, t):
        thick = THICK - (THICK - WORN) * near(t, HALF + 0.15, 1.05) - 0.0045 * near(t, BOUND, 0.075)  # drawn in under the cord
        return thick * (1.0 + proud[k](t) * ease(t, long)), slip[k](t) * ease(t, long)

    rope = shape.put(collection, skin(place, long, turned, stands, STEP, groove=GROOVE), name, "rope")
    parts = [rope]

    # the binding: old line wound turn against turn. The lantern hangs under the eye that looks up at it, so steep turns
    # would show that eye only their near side, all of one brightness; these are flat enough to show both
    rings, inner = [], stands(0, BOUND)[0]
    for n in range(2 * TURNS + 1):
        if n in (0, 2 * TURNS):
            r = inner * 0.86
        else:
            r = inner + (chance.uniform(0.0085, 0.0100) if n % 2 else 0.0012)
        t = BOUND + CORD * (n / 2.0 - TURNS / 2.0) + (chance.uniform(-0.0015, 0.0015) if n % 2 else 0.0)
        rings.append([place(t + 0.0055 * math.cos(math.tau * i / 10.0 + 0.6), r, math.tau * i / 10.0) for i in range(10)])
    parts.append(shape.put(collection, shape.solid(rings), "cord", "rope"))
    kit.crisp(parts[-1], 45.0)

    for end in (-1.0, 1.0):  # the staples: their legs go up into the plank
        y, low = end * STAPLE, -UNDER - THICK
        path = [(-.047, y, .040), (-.046, y + .002, low + .026), (-.031, y + .003, low + .002), (0.0, y + .001, low - .004), (.030, y - .001, low + .003), (.046, y - .003, low + .028), (.048, y - .002, .040)]
        parts.append(shape.put(collection, shape.tube(path, 0.0085, 6), "staple", "iron"))
        kit.crisp(parts[-1], 40.0)

    kit.join(parts, name)
    measure(rope, 1)
    return kit.finish(name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or ["gap_rope"]]
    sys.exit(0 if all(good) else 1)
