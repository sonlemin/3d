"""hook_line: one metre of the line that hangs from a Grappler's hook.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/hook_line.py -- hook_line

What it does in the game: the climber hangs on it for 6 s, from the hook on the rail rope down past the deck's edge. The
game stretches this metre along z, or sets one below the other. So nothing stands on it that would show the join or a
stretch: no knot, no end; its two ends are the same section, with the same lay and the same shading.

It is not the bridge's rope: only two strands, badly laid, so that it is wide here and narrow there. That broken outline
tells it from the rail rope behind it, for both have the one pale material.
"""
import math
import pathlib
import random
import sys

from mathutils import Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape
from rail_rope import HAND, ease, measure, meet, skin, wave

LONG, THICK = 1.0, 0.0185  # metres; from the axis to a strand's back
TURNS = 4                  # of the whole piece: a whole number of half turns, so that end meets end
BACK = ((-40.0, 0.80), (0.0, 1.0), (40.0, 0.80))
GROOVE = 0.26


def build(name):
    chance = random.Random(2)
    collection = kit.start(name)
    pace = wave(chance, (0.71, 0.43), 0.55)
    proud = [wave(chance, (0.61, 0.37), 0.10) for _k in range(2)]
    aside, along = wave(chance, (0.83, 0.49), 0.0015), wave(chance, (0.67, 0.45), 0.0015)

    def turned(t):
        return HAND * (math.tau * TURNS * t / LONG + pace(t) * ease(t, LONG, 0.3))

    def stands(k, t):
        return THICK * (1.0 + proud[k](t) * ease(t, LONG, 0.2)), 0.0

    def place(t, r, a):
        calm = ease(t, LONG, 0.3)
        return Vector((aside(t) * calm + r * math.cos(a), along(t) * calm + r * math.sin(a), -t))

    line = shape.put(collection, skin(place, LONG, turned, stands, LONG / 26.0, 2, BACK, GROOVE, 0.006), name, "rope")
    meet(line, 2)
    measure(line, 2)
    return kit.finish(name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or ["hook_line"]]
    sys.exit(0 if all(good) else 1)
