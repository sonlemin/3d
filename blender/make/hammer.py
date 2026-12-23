"""The warden's hammer, built from two real tools of Poly Haven (CC0): the head of an old hammer on the crooked handle of an old axe.

    python3 blender/tools/base.py get wooden_axe_03:2k cross_pein_hammer:2k
    blender --background --factory-startup --python-exit-code 1 --python blender/make/hammer.py -- hammer_d

One head for four jobs. Its square face strikes pins and drives wedges. Its other end, thin across in the real one, is forged
out here to a broad blade that bends down: it cuts a holding rope and lifts a plank. Raw hide is lashed round the neck, wet,
and has dried hard. It is a tool of somebody who mends a bridge, and it looks used.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import base
import kit
import numpy as np
import shape
from mathutils import Matrix

IRON = [(0.40, 0.76, 0.86, 0.87), (0.60, 0.06, 0.71, 0.55), (0.475, 0.01, 0.595, 0.50), (0.715, 0.01, 0.84, 0.49), (0.84, 0.86, 0.95, 0.98), (0.0, 0.595, 0.166, 0.665)]     # the head in its photograph
UP = 0.2255                      # the middle of the head


def head(p):
    """The real head turned so that it strikes toward +y, half as large again, and its thin end forged into a broad blade."""
    x, y, z = p[:, 0].copy(), p[:, 1] + 0.002, p[:, 2] - 0.1655
    q = np.empty_like(p)
    q[:, 1] = base.line(x, [-0.0460, 0.0, 0.020, 0.040, 0.0560], [0.0700, 0.0, -0.0310, -0.0680, -0.0985])
    q[:, 0] = y * base.line(x, [0.0, 0.018, 0.034, 0.0550], [1.42, 1.42, 1.75, 2.45])
    far = np.clip((x - 0.012) / 0.044, 0.0, 1.2)
    q[:, 2] = z * base.line(x, [0.0, 0.022, 0.0550], [1.45, 1.35, 0.55]) + UP - 0.034 * far ** 1.9
    return q


def handle(p):
    """The axe's handle, shorter: its thick end in the head, its dark end below the hand."""
    q = p.copy()
    q[:, 2] = base.line(p[:, 2], [-0.226, 0.30, 0.396], [-0.1385, 0.180, 0.2540])
    q[:, 0] = p[:, 0] * 0.92
    q[:, 1] = (p[:, 1] - base.line(p[:, 2], [-0.226, 0.25, 0.33, 0.396], [0.0, 0.0, 0.004, 0.0045])) * 0.70
    return q


def lashing(collection, chance, grip):
    """Six turns of raw hide round the neck of the handle, a little crossed, and the end pulled under."""
    made, corners = [], np.array([v.co for v in grip.data.vertices])

    def neck(z):                                                # how thick the handle is there: middle x, y, half x, y
        near = corners[np.argsort(np.abs(corners[:, 2] - z))[:36]]
        low, high = near.min(0), near.max(0)
        return (low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (high[0] - low[0]) / 2 + 0.0014, (high[1] - low[1]) / 2 + 0.0014
    for k in range(6):
        z = 0.1660 + 0.0062 * k + chance.uniform(-0.0008, 0.0008)
        lean = chance.uniform(-5.0, 5.0) + (9.0 if k == 3 else -8.0 if k == 4 else 0.0)
        path, (mx, my, rx, ry) = [], neck(z)
        for j in range(18):
            a = math.tau * j / 18
            square = 1.0 / max(abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6, 1e-6) ** (1 / 2.6)         # rounder than a box, squarer than a ring
            path.append((mx + rx * square * math.cos(a), my + ry * square * math.sin(a), ry * math.sin(a) * math.tan(math.radians(lean)) + 0.0009 * math.sin(3 * a + k)))
        turn = shape.put(collection, shape.tube(path, 0.0032 + chance.uniform(-0.0004, 0.0005), 6, closed=True), "hide", "leather", Matrix.Translation((0, 0, z)))
        made.append(turn)
    x, y, rx, _ry = neck(0.160)
    end = shape.smooth([(x + rx, y + 0.0060, 0.1750), (x + rx + 0.0032, y + 0.0040, 0.1700), (x + rx + 0.0036, y - 0.0010, 0.1600), (x + rx + 0.0010, y - 0.0045, 0.1480), (x + rx - 0.0004, y - 0.0050, 0.1400)], 0.006)
    made.append(shape.put(collection, shape.tube(end, [0.0030 - 0.0013 * k / (len(end) - 1) for k in range(len(end))], 6), "hide end", "leather"))
    for one in made:
        kit.crisp(one, 60.0)
        kit.unwrap(one, "z")
    return made


def hammer(name):
    collection, chance = kit.start(name, reference=False), random.Random(11)
    tool = base.bring(collection, "cross_pein_hammer", form=head)
    whole = next(iter(tool.values()))
    top = base.split_seen(whole, IRON, "head")
    base.drop(top, lambda low, high, stuff: high[2] < UP - 0.030)                  # two splinters that lie beside it in the photograph
    import bpy
    bpy.data.objects.remove(whole)
    axe = next(iter(base.bring(collection, "wooden_axe_03", form=handle).values()))
    grip = base.split(axe, lambda low, high, stuff: low[2] < -0.05, "handle")
    bpy.data.objects.remove(axe)
    made = kit.join([grip, top] + lashing(collection, chance, grip), name)
    base.settle(made)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__":
    good = [hammer(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("hammer")]
    sys.exit(0 if all(good) else 1)
