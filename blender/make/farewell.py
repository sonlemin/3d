"""farewell.py: how the dead leave. Clips for make/grappler_d.py, make/diver_d.py and make/hatchling_d.py; they call it, it builds no model.

    pass (grappler_d)  its name was called. It always walked bent under a weight; now it stands up, from the hips, the head last, looks at the lit
                       windows, opens its hands, lays one on its chest, breathes out, and there is nobody in the clothes any more

After real things:
    rising from under a load      Eadweard Muybridge, Animal Locomotion (1887), plates 318, 382, 383, 398 (public domain): first the legs and the hips,
                                  then the back. The living look up first; these look up last. https://commons.wikimedia.org/wiki/File:Man_in_pelvis_cloth_lifting_rock_(rbm-QP301M8-1887-318).jpg
    the hand on the chest         El Greco, The Nobleman with his Hand on his Chest (public domain): flat and low on the breastbone, the forearm rising to it.
                                  https://commons.wikimedia.org/wiki/File:The_Nobleman_with_his_hand_on_his_chest,_by_El_Greco_(Museo_del_Prado,_Madrid).jpg
    clothes that lie where they were let fall   a jacket on barrack stairs, a cardigan on a mine's floor, a shirt in an empty school (looked at only,
                                  Wikimedia Commons): sleeves stretched out flat, a few big ridges, nowhere higher than a hand

The empty cloth is not drawn by hand: coat, hood and sleeves hang on the standing figure and then fall, with Blender's own cloth, when the model is
built. A few shapes are taken out of that fall, and the clip leads from one to the next (shape keys; the glTF carries them, Godot plays them).
"""
import hashlib
import math
import pathlib
import time

import bpy
import figure
import kit
import moves
import numpy as np
from mathutils import Vector

KEPT = pathlib.Path(kit.__file__).resolve().parent.parent / "work" / "farewell"
smooth = moves._smooth


def line(keys, way0=0.0):
    """A smooth line through [(second, value)], as a function of the second. `way0`: how fast it runs at its first key."""
    t, v = np.array([k[0] for k in keys], dtype=float), np.array([k[1] for k in keys], dtype=float)
    way = np.zeros(len(t))
    way[0] = way0
    for i in range(1, len(t) - 1):
        a, b = (v[i] - v[i - 1]) / (t[i] - t[i - 1]), (v[i + 1] - v[i]) / (t[i + 1] - t[i])
        way[i] = 0.0 if a * b <= 0 else 2 * a * b / (a + b)

    def at(now):
        now = min(max(now, t[0]), t[-1])
        k = min(int(np.searchsorted(t, now, side="right")) - 1, len(t) - 2)
        h = t[k + 1] - t[k]
        s = (now - t[k]) / h
        return float((2 * s ** 3 - 3 * s ** 2 + 1) * v[k] + (s ** 3 - 2 * s ** 2 + s) * h * way[k] + (3 * s ** 2 - 2 * s ** 3) * v[k + 1] + (s ** 3 - s ** 2) * h * way[k + 1])
    return at


# ------------------------------------------------------------------------------------------------ pass: it stands up
PASS, EMPTY = 5.7, 3.9                                           # seconds: the clip, and when nobody is in the clothes any more


def pass_(m, need):
    need("walk-loop")
    p, end = m.first("walk-loop"), PASS
    left, right = (.118, -.327, .075), (-.112, -.300, .075)      # where the feet stand: the front one stays, the other comes beside it
    x = line([(0, p["at"][0]), (.35, .055), (.95, .012), (1.8, .0), (end, .0)])
    y = line([(0, 0.0), (.95, -.452), (end, -.452)], way0=-1.2)  # it walks at 1.2 m/s when the clip begins
    z = line([(0, p["at"][2]), (.30, -.095), (.75, -.050), (1.9, -.030), (3.1, -.026), (3.45, -.018), (3.9, -.040), (end, -.040)])
    hips = line([(0, p["hips"][0]), (.55, 1.5), (1.75, -7.0), (end, -7.0)])
    spine = line([(0, p["spine"][0]), (.60, 6.0), (2.0, -29.0), (3.1, -29.0), (3.45, -30.5), (3.9, -27.0), (end, -27.0)])
    chest = line([(0, p["chest"][0]), (.70, 6.0), (2.3, -13.0), (3.1, -14.0), (3.45, -17.0), (3.9, -10.5), (end, -10.5)])
    head = line([(0, p["head"][0]), (.55, 12.0), (1.75, 57.0), (2.0, 57.0), (2.8, 31.0), (3.45, 28.0), (3.9, 33.0), (end, 33.0)])
    trunk = lambda s: hips(s) + spine(s) + chest(s)              # an arm hangs in the world, not on the chest: it takes that away again
    swing = {".L": line([(0, p["arm.L"][0] - trunk(0)), (.45, 12.0), (.95, .0), (1.4, 5.0), (2.2, 2.0), (3.45, .0), (3.9, 3.0), (end, 3.0)]),
             ".R": line([(0, p["arm.R"][0] - trunk(0)), (.45, 2.0), (.95, 8.0), (1.4, 4.0), (2.2, 4.0), (end, 4.0)])}
    out = {".L": line([(0, p["arm.L"][1]), (1.0, -20.0), (1.8, -14.0), (2.6, -17.0), (3.45, -15.5), (3.9, -18.5), (end, -18.5)]), ".R": line([(0, p["arm.R"][1]), (1.0, -20.0), (1.8, -14.0), (end, -14.0)])}
    bend = {".L": line([(0, p["forearm.L"][0]), (.6, 16.0), (1.2, 12.0), (1.8, 22.0), (2.7, 14.0), (end, 14.0)]), ".R": line([(0, p["forearm.R"][0]), (.6, 12.0), (1.2, 14.0), (1.8, 24.0), (end, 24.0)])}
    turn = line([(0, 0.0), (.9, 0.0), (1.8, 34.0), (2.7, 22.0), (end, 22.0)])                             # the palms look ahead: they are empty
    grip = {".L": line([(0, p["fingers.L"][1]), (.8, -27.0), (1.25, -8.0), (1.8, 12.0), (2.8, 5.0), (end, 2.0)]), ".R": line([(0, p["fingers.R"][1]), (.75, -30.0), (1.2, -8.0), (1.7, 12.0), (2.6, 4.0), (end, 3.0)])}
    lines = {k: [] for k in ("at", "hips", "spine", "chest", "head", *(b + s for b in ("arm", "forearm", "hand", "fingers") for s in (".L", ".R")))}
    for f in range(round(end * kit.FPS) + 1):
        s = f / kit.FPS
        calm = float(1.0 - smooth(.1, .9, s))                    # what was crooked in the step goes out of it
        row = {"at": (x(s), y(s), z(s))}
        for bone, forward in (("hips", hips), ("spine", spine), ("chest", chest), ("head", head)):
            row[bone] = (forward(s), p[bone][1] * calm, p[bone][2] * calm)
        for side in (".L", ".R"):
            row["arm" + side], row["forearm" + side] = (swing[side](s) + trunk(s), out[side](s), 0.0), (bend[side](s), 0.0, turn(s))
            row["hand" + side], row["fingers" + side] = (p["hand" + side][0] * calm, 0.0, 0.0), (0.0, grip[side](s), 0.0)
        for key, value in row.items():
            lines[key].append((s, value))
    lift = lambda dy, dz: (m.hand(".R", (.030, -.548 + dy, 1.205 + dz), (.90, -.06, .40), (.05, -1, .12), deep=.10, off=.034))
    on, high, low = lift(0, 0), lift(-.008, .012), lift(.012, -.024)                                      # it goes with the breath
    lines.update({
        "pin foot.L": [(0, p["pin foot.L"]), (.13, left), (end, left)], "face foot.L": [(0, p["face foot.L"]), (.13, (0, 0, 2)), (end, (0, 0, 4))],
        "pin foot.R": [(0, p["pin foot.R"]), (.13, (-.118, .30, .125)), (.40, (-.116, .02, .165)), (.62, (-.113, -.25, .115)), (.74, right), (end, right)],
        "face foot.R": [(0, p["face foot.R"]), (.13, (-30, 0, 3)), (.36, (-34, 0, 4)), (.62, (6, 0, 7)), (.76, (0, 0, 8)), (end, (0, 0, 8))],
        "aim knee.L": [(0, (0, -1, 0)), (end, (.10, -1, 0))], "aim knee.R": [(0, (0, -1, 0)), (end, (-.12, -1, 0))],
        "pin hand.R": [(2.15, None), (2.55, (-.235, -.700, 1.00)), (3.05, on[0]), (3.45, high[0]), (3.9, low[0]), (end, low[0])],
        "face hand.R": [(2.15, (0, 0, 0)), (3.05, on[1]), (3.45, high[1]), (3.9, low[1]), (end, low[1])],
        "aim elbow.R": [(2.1, (-.55, .60, -.6)), (end, (-.70, .30, -.65))]})
    m.play("pass", end, lines, after="walk-loop", late={"arm.L": .05, "forearm.L": .09, "hand.L": .12})
    sleeves(m, "pass")
    emptied(m, Body(m.rig), "pass", EMPTY, 6)


# ------------------------------------------------------------------------------------------------ sink: they lie down
class floor:
    """While a clip is made in it, the skirt's chains lie on the deck instead of hanging through it: moves.Hems knows legs, but no floor."""

    def __init__(self, m, low=0.03):
        self.m, self.low = m, low

    def __enter__(self):
        for cloth in self.m.hems:
            if hasattr(cloth, "_off_the_legs"):
                was = cloth._off_the_legs

                def on_it(new, *rest, was=was):
                    new = was(new, *rest)
                    new[..., 2] = np.maximum(new[..., 2], self.low)
                    return new
                cloth._off_the_legs = on_it

    def __exit__(self, *_why):
        for cloth in self.m.hems:
            cloth.__dict__.pop("_off_the_legs", None)


SINK, DOWN = 3.2, 1.95                                           # seconds: the clip, and when it begins to run flat
SLOT = -.145                                                     # where a slot of the deck must lie, ahead of the figure's origin (y)


def tiptoe(m, side, spot, pitch, turn=0.0):
    """(pin, face) of a foot whose toes are at `spot`, the heel up by -pitch degrees; about -140: it lies on its back, the toes behind it."""
    bone, face = "foot" + side, (pitch, 0.0, turn)
    return tuple(Vector(spot) + figure._turn(face, bone, True) @ (m.poser.head[bone] - m.poser.tail[bone])), face


def toes(m, pose, side):
    """Where the toes of a foot are in a pose."""
    bone = "foot" + side
    return Vector(pose["pin " + bone]) - figure._turn(pose["face " + bone], bone, True) @ (m.poser.head[bone] - m.poser.tail[bone])


def line3(keys, slope):
    """line() for places and turns: a function of the frame that gives three numbers."""
    parts = [line([(f, v[i]) for f, v in keys], way0=float(slope[i])) for i in range(3)]
    return lambda f: tuple(float(p(f)) for p in parts)


def flow(m, clip, second, slot, count=4, folded=15):
    """The end of every sink: from `second` on the bones keep still, and the cloth goes. `folded`: how many frames before that it is nearly folded."""
    body, start = Body(m.rig), round(second * kit.FPS)
    still(m, clip, start)
    at, turned = body.posed(m, clip, start)
    lies = at.copy()                                             # sleeves and hem that hang through the deck lie on it: one shape more, that comes as they sink
    lies[:, 2] = np.where(at[:, 2] < 0.03, 0.03 * np.exp((at[:, 2] - 0.03) / 0.03), at[:, 2])
    path = drained(body, lies, slot, len(m.poses[clip]) - 1 - start)
    path[0] = lies
    weights, shapes = few(path, count)
    under = np.array([np.maximum(0.0, -body.posed(m, clip, f)[0][:, 2]).sum() for f in range(start + 1)])
    come = np.maximum.accumulate(np.clip(under / max(under[-1], 1e-6), 0.0, 1.0))
    come = np.convolve(np.pad(come, 3, "edge"), np.ones(7) / 7.0, "valid")
    come *= smooth(start - folded, start - 0.3 * folded, np.arange(start + 1))      # it is made for the folded figure: not before it is nearly that, or it throws the cloth about
    first = 1.0 - weights.sum(1, keepdims=True)
    begin = int(np.flatnonzero(come < 0.004).max())
    weights = np.concatenate([np.concatenate([come[begin:start, None], np.zeros((start - begin, count))], 1), np.concatenate([first, weights], 1)])
    lay(m, body, clip, begin, at, turned, weights, np.concatenate([lies[None], shapes]))
    if body.item is not None:                                    # what another body on the same bones needs to go the same way: see follow()
        KEPT.mkdir(parents=True, exist_ok=True)
        turn, place = m.solved[clip][start]
        np.savez(KEPT / ("%s_%s.npz" % (clip, body.item.name)), bones=list(turn), turn=np.array([np.array(turn[b]) for b in turn]), place=np.array([np.array(place[b]) for b in turn]),
                 slide=getattr(m, "slide", 0.0), weights=weights[start - begin:], slot=slot, name=body.item.name)


def follow(item, file, clip="sink"):
    """For a body of make/crowd.py: gives the mesh `item`, which hangs on the same bones, its own shapes "sink1" ... for the weights that the clip of the
    picked figure plays. `file`: work/farewell/sink_<...>.npz of its kind. Without them it only kneels down and stays lying on the deck."""
    from types import SimpleNamespace
    d = np.load(file)
    names = [str(b) for b in d["bones"]]
    m = SimpleNamespace(solved={clip: [(dict(zip(names, d["turn"])), dict(zip(names, d["place"])))]}, slide=float(d["slide"]))
    body = Body(item.parent)
    at, turned = body.posed(m, clip, 0)
    lies = at.copy()
    lies[:, 2] = np.where(at[:, 2] < 0.03, 0.03 * np.exp((at[:, 2] - 0.03) / 0.03), at[:, 2])
    weights = d["weights"]
    path = drained(body, lies, float(d["slot"]), len(weights) - 1)
    path[0] = lies
    shapes = np.linalg.lstsq(weights, path.reshape(len(path), -1), rcond=None)[0].reshape(weights.shape[1], -1, 3)
    lay(m, body, clip, 0, at, turned, weights, shapes)
    return float(np.linalg.norm(np.einsum("fk,kvi->fvi", weights, shapes) - path, axis=2).mean())


def sink_grappler(m, need):
    """The first pale light: it stops, turns the hood from it, goes down on one knee, on the other, folds up small with its forehead on the planks."""
    from grappler import on_deck
    need("walk-loop")
    p, end = m.first("walk-loop"), SINK
    y = line([(0, 0.0), (.50, -.200), (.95, -.160), (1.75, .105), (end, .105)], way0=-1.2)
    z = line([(0, p["at"][2]), (.35, -.185), (.92, -.415), (1.15, -.420), (1.80, -.575), (end, -.580)])
    x = line([(0, p["at"][0]), (.5, .02), (.9, -.02), (1.6, 0.0), (end, 0.0)])
    trunk = lambda t, h, s, c, d: (t, h, s, c, d)
    rows = [trunk(0, p["hips"][0], p["spine"][0], p["chest"][0], p["head"][0]), trunk(.45, 4, 6, 4, 14), trunk(.92, -2, 6, 6, 20), trunk(1.15, 6, 8, 6, 20), trunk(1.80, 56, 0, 6, -6), trunk(end, 58, 0, 6, -7)]
    ahead = [line([(r[0], r[k]) for r in rows]) for k in (1, 2, 3, 4)]
    aside = line([(0, 0.0), (.15, 0.0), (.62, -40.0), (1.15, -40.0), (1.75, -20.0), (end, -20.0)])       # the hood turns from the light, to its right
    lines = {k: [] for k in ("at", "hips", "spine", "chest", "head")}
    for f in range(round(end * kit.FPS) + 1):
        s = f / kit.FPS
        calm = float(1.0 - smooth(.05, .7, s))
        lines["at"].append((s, (x(s), y(s), z(s))))
        for bone, forward in zip(("hips", "spine", "chest", "head"), ahead):
            lines[bone].append((s, (forward(s), p[bone][1] * calm - (8.0 * float(smooth(.2, .7, s)) if bone == "head" else 0.0), p[bone][2] * calm + (aside(s) if bone == "head" else 0.2 * aside(s) if bone == "chest" else 0.0))))
    toe = toes(m, p, ".R")
    rise, kneel, lie = (tiptoe(m, ".R", (-.115, toe.y, .012), -42), tiptoe(m, ".R", (-.115, toe.y, .012), -58), tiptoe(m, ".R", (-.105, .52, .030), -140))
    over = tiptoe(m, ".R", (-.110, (toe.y + .52) / 2, .010), -98)                # between the two the foot stands on its toes' tips
    left = {k: ((-v[0][0], *v[0][1:]), v[1]) for k, v in (("kneel", kneel), ("over", over), ("lie", lie))}
    lines.update({
        "pin foot.R": [(0, p["pin foot.R"]), (.45, rise[0]), (.92, kneel[0]), (1.35, kneel[0]), (1.58, over[0]), (1.80, lie[0]), (end, lie[0])],
        "face foot.R": [(0, p["face foot.R"]), (.45, rise[1]), (.92, kneel[1]), (1.35, kneel[1]), (1.58, over[1]), (1.80, lie[1]), (end, lie[1])],
        "pin foot.L": [(0, p["pin foot.L"]), (.12, (.118, -.327, .075)), (.72, (.118, -.327, .075)), (.95, (.120, -.04, .19)), (1.22, left["kneel"][0]), (1.45, left["kneel"][0]), (1.65, left["over"][0]), (1.85, left["lie"][0]), (end, left["lie"][0])],
        "face foot.L": [(0, p["face foot.L"]), (.12, (0, 0, 2)), (.70, (0, 0, 2)), (.95, (-46, 0, 0)), (1.22, kneel[1]), (1.45, kneel[1]), (1.65, over[1]), (1.85, lie[1]), (end, lie[1])],
        "aim knee.L": [(0, (0, -1, 0)), (.8, (.10, -1, 0)), (1.3, (.10, -1, -.30)), (1.8, (.12, -1, -.62)), (end, (.12, -1, -.62))],
        "aim knee.R": [(0, (0, -1, 0)), (.9, (-.10, -1, -.30)), (1.8, (-.12, -1, -.62)), (end, (-.12, -1, -.62))]})
    for side, s, late in ((".L", 1, .06), (".R", -1, 0.0)):
        put = on_deck(m, side, .205 * s, -.400, 18 * s)
        near = (put[0][0] + .02 * s, put[0][1] + .05, put[0][2] + .16)
        lines.update({"arm" + side: [(0, p["arm" + side]), (.6, (14, -16, 0)), (1.1, (26, -14, 0)), (1.8, (60, -18, 0)), (end, (60, -18, 0))],
                      "forearm" + side: [(0, p["forearm" + side]), (.6, (12, 0, 0)), (1.1, (26, 0, 0)), (end, (40, 0, 0))],
                      "hand" + side: [(0, p["hand" + side]), (.6, (0, 0, 0)), (end, (0, 0, 0))], "fingers" + side: [(0, p["fingers" + side]), (.6, (0, -20, 0)), (1.6, (0, -6, 0)), (end, (0, -4, 0))],
                      "pin hand" + side: [(1.02 + late, None), (1.38 + late, near), (1.66 + late, put[0]), (end, put[0])], "face hand" + side: [(1.02 + late, put[1]), (end, put[1])],
                      "aim elbow" + side: [(1.0, (.6 * s, .6, -.3)), (1.5, (1.0 * s, .35, .25)), (end, (1.0 * s, .35, .35))]})
    with floor(m):
        m.play("sink", end, lines, after="walk-loop", late={"head": .06})
    sleeves(m, "sink")
    flow(m, "sink", DOWN, SLOT)


# What the air does to the diver's cloth meanwhile (see AIR in make/diver_d.py): the robe lies on the deck, the tail of the hood on its back.
AIR = {"robe": {"deck": [(0, 0.0), (.6, 0.05), (1.7, 0.05), (2.0, 0.02), (4, 0.02)], "slack": [(0, (1, 1, 1, 1)), (.35, (1, 1.5, 2.2, 1.2)), (1.6, (1.8, 2.6, 2.6, 1.8))], "calm": 9.0,
               "ways": [(-.25, -.5, 0), (.6, -.5, 0), (1.0, .25, 0), (-.7, .6, 0), (-1.0, -.25, 0)], "blow": [(0, 0.0), (.15, 0.0), (.5, 8.0), (1.3, 8.0), (1.7, 0.0)]},      # it opens all round as he goes down, and no foot catches in it
       "tail": {"back": True, "deck": 0.0, "takes": 0.35, "calm": 11.0}, "bag": {"deck": 0.0}}


def sink_diver(m, need):
    """It was the upright one. It stops, the hood turns down and aside, the hands stay on the breast; the knees go down one after the other as stiffly as it
    walked; only when it folds do the hands leave the breast and lie down beside the hood."""
    from diver import on_deck
    need("walk-loop")
    p, end, breast = m.first("walk-loop"), SINK, (1.0, 0.0, 0.0)
    toe = toes(m, p, ".R")
    y = line([(0, 0.0), (.50, -.150), (.98, -.075), (1.30, -.050), (1.85, .285), (end, .290)], way0=-1.0)
    z = line([(0, p["at"][2]), (.35, -.110), (.98, -.455), (1.20, -.470), (1.85, -.690), (end, -.695)])
    x = line([(0, p["at"][0]), (.45, .020), (.95, -.015), (1.6, 0.0), (end, 0.0)])
    rows = [(0, p["hips"][0], p["spine"][0], p["chest"][0], p["head"][0]), (.5, 2, 0, 0, 10), (.98, 2, 4, 4, 24), (1.22, 12, 8, 8, 26), (1.85, 62, 18, 14, 40), (end, 63, 18, 15, 41)]
    ahead = [line([(r[0], r[k]) for r in rows]) for k in (1, 2, 3, 4)]
    aside = line([(0, 0.0), (.15, 0.0), (.65, -38.0), (1.22, -38.0), (1.80, -20.0), (end, -20.0)])
    lines = {k: [] for k in ("at", "hips", "spine", "chest", "head")}
    for f in range(round(end * kit.FPS) + 1):
        s = f / kit.FPS
        calm = float(1.0 - smooth(.05, .7, s))
        lines["at"].append((s, (x(s), y(s), z(s))))
        for bone, forward in zip(("hips", "spine", "chest", "head"), ahead):
            lines[bone].append((s, (forward(s), p[bone][1] * calm, p[bone][2] * calm + {"head": 1.0, "chest": 0.15}.get(bone, 0.0) * aside(s))))
    spot = (toe.x - .012, toe.y, .014)
    knee, up = tiptoe(m, ".R", spot, -62, 4)
    other, flat = (-knee[0] + .008, knee[1] - .010, knee[2]), tiptoe(m, ".R", (-.100, knee[1] + .175, .030), -140)
    over = tiptoe(m, ".R", (-.100, (toe.y + knee[1] + .175) / 2, .010), -100)
    lines.update({
        "pin foot.R": [(0, p["pin foot.R"]), (.40, tiptoe(m, ".R", spot, -34, 4)[0]), (.95, knee), (1.35, knee), (1.60, over[0]), (1.85, flat[0]), (end, flat[0])],
        "face foot.R": [(0, p["face foot.R"]), (.40, (-34, 0, 4)), (.95, up), (1.35, up), (1.60, over[1]), (1.85, flat[1]), (end, flat[1])],
        "pin foot.L": [(0, p["pin foot.L"]), (.12, (.082, -.269, .085)), (.76, (.082, -.269, .085)), (1.00, (.100, .02, .17)), (1.28, other), (1.45, other), (1.67, (-over[0][0], *over[0][1:])), (1.88, (-flat[0][0], *flat[0][1:])), (end, (-flat[0][0], *flat[0][1:]))],
        "face foot.L": [(0, p["face foot.L"]), (.12, (0, 0, 2)), (.74, (0, 0, 2)), (1.00, (-46, 0, 0)), (1.28, (up[0], 0, -4)), (1.45, (up[0], 0, -4)), (1.67, over[1]), (1.88, flat[1]), (end, flat[1])],
        "aim knee.L": [(0, (0, -1, 0)), (.9, (.10, -1, 0)), (1.3, (.12, -1, -.30)), (1.85, (.14, -1, -.55)), (end, (.14, -1, -.55))],
        "aim knee.R": [(0, (0, -1, 0)), (.95, (-.10, -1, -.30)), (1.85, (-.14, -1, -.55)), (end, (-.14, -1, -.55))]})
    for side, s, go, own in ((".L", 1, 1.14, (0, -34, 0)), (".R", -1, 1.22, (0, 6, 0))):
        put = on_deck(m, side, .235, -.470, .12)
        near = (put[0][0] + .03 * s, put[0][1] + .02, put[0][2] + .17)
        lines.update({"arm" + side: [(0, p["arm" + side]), (end, p["arm" + side])], "forearm" + side: [(0, p["forearm" + side]), (end, p["forearm" + side])],
                      "coat hand" + side: [(0, p["coat hand" + side]), (.3, breast), (go, breast), (go + .30, (0, 0, 0)), (end, (0, 0, 0))],
                      "pin hand" + side: [(0, near), (go + .22, near), (go + .50, put[0]), (end, put[0])], "face hand" + side: [(0, put[1]), (end, put[1])],
                      "aim elbow" + side: [(0, (.9 * s, .5, .1)), (end, (.9 * s, .5, .1))], "fingers" + side: [(0, own), (go, own), (go + .35, (0, -12, 0)), (go + .55, (0, 4, 0)), (end, (0, 4, 0))]})
    m.play("sink", end, lines, after="walk-loop", late={"head": .06})
    flow(m, "sink", DOWN, -.085)


def sink_hatchling(m, need):
    """It runs, so it cannot stand still at once: its leap ends on its hands, and there it stops, 80 cm farther on. The hood turns from the light, the legs come
    under it, it creeps together. Frames, as in make/hatchling.py."""
    import hatchling as first
    need("run-loop")
    end, stop, far = round(SINK * kit.FPS), 13, 8.8
    way = line([(0, 0.0), (5, 5.0), (stop, far), (end, far)], way0=1.0)      # which frame of the gallop it has reached: the ground under it stops as it does
    rows, S = [], -.1 * far
    for f in range(stop + 1):
        g = float(way(f))
        rows.append({k: tuple(a + b for a, b in zip(v, (0, -.1 * g, 0))) if k == "at" or k.startswith("pin ") else v for k, v in first.gallop(m, g).items()})
    own = {"at": [(18, (0, S - .02, -.120)), (26, (0, S + .01, -.165)), (38, (0, S + .05, -.230)), (50, (0, S + .06, -.285)), (end, (0, S + .06, -.287))],
           "hips": [(18, (-14, 2, 0)), (26, (-14, 0, 0)), (38, (-10, 0, 0)), (50, (-4, 0, 0)), (end, (-4, 0, 0))],
           "spine": [(18, (12, 0, -2)), (26, (14, 0, -3)), (38, (12, 0, 0)), (50, (7, 0, 0)), (end, (7, 0, 0))],
           "chest": [(18, (14, 0, -6)), (26, (14, 0, -10)), (38, (10, 0, -6)), (50, (3, 0, -4)), (end, (3, 0, -4))],
           "head": [(17, (-22, 0, -16)), (26, (6, -6, -44)), (33, (6, -6, -44)), (50, (12, 0, -26)), (end, (13, 0, -26))]}
    for s, k, late in ((".L", 1, 0), (".R", -1, 2)):
        x, y, z = rows[-1]["pin hand" + s]
        lie, face = first.planted(m, "hand", s, (.200, S - .46, .0), 0, 10)
        come, toe = first.planted(m, "foot", s, (.105, S + .58, .05), -44, 4), first.planted(m, "foot", s, (.105, S + .54, .020), -50, 4)
        own.update({"pin hand" + s: [(24 + late, (x, y, z)), (29 + late, (x * .95, (y + lie[1]) / 2, z + .05)), (34 + late, lie), (end, lie)], "face hand" + s: [(24 + late, rows[-1]["face hand" + s]), (29 + late, (-14, 0, 8 * k)), (34 + late, face), (end, face)],
                    "fingers" + s: [(24 + late, rows[-1]["fingers" + s]), (29 + late, (14, 0, 0)), (34 + late, (0, 0, 0)), (end, (0, 0, 0))], "aim elbow" + s: [(24, (.8 * k, .6, .1)), (40, (1.0 * k, .3, .3)), (end, (1.0 * k, .3, .3))],
                    "pin foot" + s: [(16 + late, come[0]), (20 + late, toe[0]), (29, toe[0]), (37, (.103 * k, S + .47, .205)), (46, (.100 * k, S + .40, .075)), (end, (.100 * k, S + .40, .075))],
                    "face foot" + s: [(16 + late, come[1]), (20 + late, toe[1]), (29, toe[1]), (37, (-88, 0, 4)), (46, (-130, 0, 4)), (end, (-130, 0, 4))],
                    "aim knee" + s: [(14, (.16 * k, -1, -1)), (30, (.14 * k, -1, -1)), (46, (.14 * k, -1, -.6)), (end, (.14 * k, -1, -.6))]})
    lines = {}
    for key, keys in own.items():
        began = [(f, row[key]) for f, row in enumerate(rows)]
        legs_ = "foot" in key or "knee" in key
        begun = began[:7] if legs_ else began
        lines[key] = line3([*begun, *keys], np.subtract(begun[1][1], begun[0][1]))
    out = [{key: at(f) for key, at in lines.items()} for f in range(end + 1)]
    first.cloth()
    m.play("sink", SINK, first.keyed(out), air=(0, 0, 0), after="run-loop")
    flow(m, "sink", DOWN, S - .08, folded=30)


# ------------------------------------------------------------------------------------------------ burst_up: out of the floor
HOLE = (-.25, .25, .575, 1.425)                                  # the opening in the paving, as the clip sees it: its middle 1.0 m behind the place where the clip ends


def well(spots):
    """Where its cloth may be: over the paving, or in the opening."""
    x, y, z = spots.T
    edge = 0.02
    inside = np.stack([np.clip(x, HOLE[0] + edge, HOLE[1] - edge), np.clip(y, HOLE[2] + edge, HOLE[3] - edge), z], axis=1)
    near = np.linalg.norm(inside - spots, axis=1) <= np.maximum(0.03 - z, 0.0)
    return np.where((z > 0.03)[:, None], spots, np.where(near[:, None], inside, np.stack([x, y, np.maximum(z, 0.03)], axis=1)))


def burst_up(m, need):
    """Out of a hole in the paving, as somebody climbs over the edge of a pool, but in 24 frames. The hands shoot up and clap on to the rim, close together (3); the
    hood comes between them, the shoulders are pulled through and tip forward over the rim (9); the right foot steps up on to the rim beside the belly (13) and
    throws it forward, the left leg comes out last, stretched; it lands on its hands as the gallop does (18 is that one's frame 6) and gallops on."""
    import hatchling as first
    need("run-loop")
    n, join = 24, 18
    Y = .815                                                     # the origin while the trunk stands upright in the hole
    own = {"at": [(0, (0, Y + .06, -1.30)), (2, (0, Y + .05, -1.27)), (4, (0, Y + .03, -1.13)), (6, (.005, Y + .02, -.93)), (8, (.01, Y + .02, -.67)), (10, (.01, Y, -.42)), (12, (.01, Y - .02, -.22)), (14, (.005, Y - .05, -.09)), (16, (0, Y - .13, -.02))],
           "hips": [(0, (-74, 0, 0)), (4, (-76, 0, 0)), (7, (-72, 0, 6)), (9, (-58, 0, 4)), (11, (-38, 0, 0)), (13, (-18, 0, 0)), (15, (0, 0, 0)), (16.5, (8, 0, 0))],
           "spine": [(0, (10, 0, 0)), (4, (4, 0, 0)), (7, (6, 0, -4)), (9, (14, 0, -4)), (11, (16, 0, 0)), (13, (12, 0, 0)), (15, (4, 0, 0)), (16.5, (-6, 0, 0))],
           "chest": [(0, (14, 0, 0)), (4, (6, 0, 0)), (7, (16, 0, -8)), (9, (26, 0, 4)), (11, (22, 0, 4)), (13, (12, 0, 0)), (15, (0, 0, 0)), (16.5, (-8, 0, 0))],
           "head": [(0, (20, 0, 0)), (3, (10, 0, 0)), (6, (20, 6, 14)), (8, (10, -6, -12)), (10, (-10, -4, -6)), (12, (-14, 0, 0)), (15, (-8, 0, 0))]}
    for s, k, late in ((".L", 1, 0.0), (".R", -1, .6)):
        rim, face = first.planted(m, "hand", s, (.150, .470, 0.0), 0, 2)
        low, up = (.105 * k, .80, -.34), (.120 * k, .74, .20)
        own["pin hand" + s] = [(0, low), (1.7 + late, up), (3.0 + late, rim), (12.4 + late, rim), (13.4 + late, (.155 * k, .42, .20)), (14.6 + late, (.170 * k, .29, .26)), (16.4 + late, (.20 * k, .08, .26))]
        own["face hand" + s] = [(0, (-80, 0, 0)), (1.7 + late, (-30, 0, 0)), (3.0 + late, face), (12.4 + late, face), (13.4 + late, (-30, 0, 2)), (14.6 + late, (-50, 0, 4)), (16.4 + late, (-14, 0, 6))]
        own["fingers" + s] = [(0, (20, 0, 0)), (1.7 + late, (-10, 0, 0)), (3.0 + late, (8, 0, 0)), (12.6, (8, 0, 0)), (14.6, (24, 0, 0)), (16.4, (4, 0, 0))]
        own["aim elbow" + s] = [(0, (.0, 1, .2)), (3, (.0, 1, .3)), (6, (.06 * k, .8, .9)), (8, (.20 * k, .8, .9)), (10, (.42 * k, .7, 1.0)), (12, (.55 * k, .7, .85)), (14, (.65 * k, .7, .5)), (16, (.75 * k, .6, .2))]
    left = [(0, (.09, 1.16, -1.62)), (5, (.09, 1.16, -1.50)), (8, (.09, 1.17, -1.18)), (11, (.09, 1.19, -.72)), (13, (.095, 1.21, -.40)), (15, (.10, 1.24, -.10)), (17, (.105, 1.20, .16)), (19, (.110, 1.00, .22)), (21, (.115, .66, .20))]
    step, tread = first.planted(m, "foot", ".R", (.150, .500, 0.0), -8, 4)
    push, off = first.planted(m, "foot", ".R", (.150, .500, 0.0), -46, 4)
    right = [(0, (-.09, 1.18, -1.62)), (5, (-.09, 1.18, -1.48)), (8, (-.10, 1.16, -1.00)), (10, (-.13, 1.02, -.42)), (11.6, (-.150, .86, .06)), (13, step), (15, step), (17.6, push), (19.4, (-.14, .66, .26)), (21.6, (-.12, .48, .24))]
    own["pin foot.L"], own["pin foot.R"] = left, right
    own["face foot.L"] = [(0, (-60, 0, 4)), (13, (-60, 0, 4)), (16, (-84, 0, 4)), (18.5, (-76, 0, 4)), (21, (-36, 0, 4))]
    own["face foot.R"] = [(0, (-60, 0, 4)), (8, (-50, 0, 4)), (10.4, (-30, 0, 4)), (13, tread), (15, tread), (17.6, off), (19.4, (-66, 0, 4)), (21.6, (-34, 0, 4))]
    own["aim knee.L"] = [(0, (.10, -1, .2)), (13, (.10, -1, 0)), (16, (.12, -.8, -.6)), (19, (.12, -.8, -.6)), (22, (.12, -1, -.1))]
    own["aim knee.R"] = [(0, (-.10, -1, .2)), (8, (-.10, -1, .3)), (11, (-.16, -1, .6)), (15, (-.2, -1, .6)), (18, (-.2, -1, -.1)), (21, (-.12, -1, .1))]
    ends = []
    for f in range(join, n + 1):
        row, on = first.gallop(m, f - n), (0, .1 * (n - f), 0)
        ends.append({key: tuple(a + b for a, b in zip(value, on)) if key == "at" or key.startswith("pin ") else value for key, value in row.items()})
    lines = {}
    for key, keys in own.items():
        legs = "foot" in key or "knee" in key                    # they join the gallop only as they land
        joins = [(join + i, row[key]) for i, row in enumerate(ends)][-2 if legs else 0:]
        lines[key] = first.line([*keys, *joins], slopes=(0.0, np.array(ends[-1][key]) - np.array(ends[-2][key])))
    rows = [{key: at(f) for key, at in lines.items()} for f in range(n + 1)]
    for s, late in ((".L", 0), (".R", 1)):                       # what lies on the stone lies still
        for f in range(3 + late, 13):
            rows[f]["pin hand" + s], rows[f]["face hand" + s], rows[f]["fingers" + s] = tuple(own["pin hand" + s][2][1]), own["face hand" + s][2][1], (8 if f < 5 else 5, 0, 0)
    for f in range(13, 16):
        rows[f]["pin foot.R"], rows[f]["face foot.R"] = tuple(step), tread
    first.cloth()
    m.play("burst_up", n / kit.FPS, first.keyed(rows), before="run-loop")
    # The opening is 50 cm wide and four come through it: cloak and arms are pressed together while they pass the rim. One shape for it.
    body = Body(m.rig)
    at, turned = body.posed(m, "burst_up", 6)
    thin = at.copy()
    thin[:, 0] = .235 * np.tanh(at[:, 0] / .235)
    for side in (".L", ".R"):
        thin[body.piece["hand" + side]] = at[body.piece["hand" + side]]
    lay(m, body, "burst_up", 0, at, turned, np.array([[float(smooth(16.0, 10.5, f))] for f in range(n + 1)]), thin[None], firm=1e-2)


# ------------------------------------------------------------------------------------------------ the clothes without anybody
class Body:
    """The mesh on the bones, as plain numbers: corners at rest, triangles, how much each corner hangs on which bone, and its closed skins by name."""

    def __init__(self, rig):
        facts = getattr(rig, "facts", None)                      # a stand-in without Blender brings its own (make/_farewell_bench.py)
        self.item = None if facts else next(o for o in rig.children if o.type == "MESH")
        if facts is None:
            mesh = self.item.data
            n = len(mesh.vertices)
            v, names, w = np.empty(n * 3), [g.name for g in self.item.vertex_groups], np.zeros((n, len(self.item.vertex_groups)))
            (mesh.shape_keys.key_blocks[0].data if mesh.shape_keys else mesh.vertices).foreach_get("co", v)
            for corner in mesh.vertices:
                for g in corner.groups:
                    w[corner.index, g.group] = g.weight
            mesh.calc_loop_triangles()
            t = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("vertices", t)
            facts = dict(v=v.reshape(-1, 3), t=t.reshape(-1, 3), w=w, groups=names)
        self.v, self.t, self.w, self.names = np.asarray(facts["v"], dtype=float), np.asarray(facts["t"], dtype=int), np.asarray(facts["w"], dtype=float), [str(g) for g in facts["groups"]]
        self.head = {b.name: np.array(b.head_local) for b in rig.data.bones}
        self.rest = {b.name: np.array(b.matrix_local.to_3x3()) for b in rig.data.bones}
        self.up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}      # parents come first
        label = np.arange(len(self.v))
        while True:                                              # its skins: each corner takes the lowest number it is joined to
            low, new = label[self.t].min(1), label.copy()
            np.minimum.at(new, self.t.ravel(), np.repeat(low, 3))
            if (new == label).all():
                break
            label = new
        self.piece = {}
        for k in np.unique(label):
            own = label == k
            total = self.w[own].sum(0)
            has = lambda *bones: any(total[self.names.index(b)] > 1.0 for b in bones if b in self.names)
            side = ".L" if self.v[own][:, 0].mean() > 0 else ".R"
            name = "coat" if has("hips", "spine", "chest") else "hand" + side if has("fingers" + side) else "leg" + side if has("foot" + side) else "sleeve" + side if has("arm" + side) else "more%d" % k
            self.piece[name] = np.flatnonzero(own)

    def places(self, turn, place):
        """Where each bone's head is, reckoned from the turns as Blender does it. (Hems.swing in tools/moves.py turns the cloth's bones, but leaves in
        `place` where they were before: up to 20 cm beside it for the lower half of a hem.)"""
        out = {}
        for bone, up in self.up.items():
            if bone in turn:
                out[bone] = out[up] + np.array(turn[up]) @ (self.head[bone] - self.head[up]) if up in out else np.array(place[bone], dtype=float)
        return out

    def posed(self, m, clip, frame):
        """(corners, the turn that each has from its bones) in one frame of a clip that Moves has solved."""
        turn, place = m.solved[clip][frame]
        place = self.places(turn, place)
        at, turned = np.zeros_like(self.v), np.zeros((len(self.v), 3, 3))
        for i, bone in enumerate(self.names):
            on = self.w[:, i] > 0.0
            if bone not in turn or not on.any():
                continue
            T, share = np.array(turn[bone]), self.w[on, i]
            where = np.array(place[bone])
            if bone.startswith("cuff"):                          # it slides, see robed.Moves
                side = bone[4:]
                way = place["hand" + side] - place["forearm" + side]
                where = where + np.array(turn[self.up[bone]]) @ self.rest[bone] @ np.array([0.0, -m.slide * float(smooth(-0.05, 0.75, way[2] / np.linalg.norm(way))), 0.0])
            at[on] += share[:, None] * ((self.v[on] - self.head[bone]) @ T.T + where)
            turned[on] += share[:, None, None] * T
        return at, turned

    def lid(self, piece="coat"):
        """The triangles that close a coat from below: a ray up through the hem's middle finds the first, its flat neighbours are the rest."""
        own = np.flatnonzero(np.isin(self.t[:, 0], self.piece[piece]))
        a, b, c = (self.v[self.t[own][:, k]] for k in range(3))
        way = np.cross(b - a, c - a)
        way /= np.maximum(np.linalg.norm(way, axis=1), 1e-12)[:, None]
        middle = (a + b + c) / 3.0
        low = middle[:, 2] < middle[:, 2].min() + 0.35
        at = np.median(middle[low][:, :2], axis=0)
        first = own[np.flatnonzero((way[:, 2] < -0.7) & low)[np.argmin(np.linalg.norm(middle[(way[:, 2] < -0.7) & low][:, :2] - at, axis=1))]]
        edges = {}
        for k in own.tolist():
            for i in range(3):
                edges.setdefault(tuple(sorted((int(self.t[k, i]), int(self.t[k, (i + 1) % 3])))), []).append(k)
        near = {}
        for pair in edges.values():
            for k in pair:
                near.setdefault(k, set()).update(q for q in pair if q != k)
        ways, found, todo = dict(zip(own.tolist(), way)), {int(first)}, [int(first)]
        while todo:
            k = todo.pop()
            for q in near[k]:
                if q not in found and ways[q][2] < -0.55 and ways[k] @ ways[q] > 0.6:
                    found.add(q)
                    todo.append(q)
        return np.array(sorted(found))


def basis(knots, u):
    """The weights of smooth cubic curves (B-splines): each between 0 and 1, together 1."""
    out = [((knots[i] <= u) & (u < knots[i + 1])).astype(float) for i in range(len(knots) - 1)]
    last = max(i for i in range(len(knots) - 1) if knots[i] < knots[i + 1])
    out[last] = np.where(u >= knots[-1], 1.0, out[last])
    for p in range(1, 4):
        share = lambda i, up: 0.0 if knots[i + p] == knots[i] else ((u - knots[i]) if up else (knots[i + p] - u)) / (knots[i + p] - knots[i])
        out = [share(i, True) * out[i] + share(i + 1, False) * out[i + 1] for i in range(len(out) - 1)]
    return np.stack(out, 1)


def few(path, count, tries=300):
    """A movement of many corners (frames, corners, 3) out of `count` shapes besides the first: (frames, count) weights and the shapes. They are weighed as
    smooth curves, so each shape is close to a moment of the movement (its light and shade too), and nothing jerks when one follows another."""
    n, flat = len(path), path.reshape(len(path), -1)
    each = max(1, path.shape[1] // 700)                          # the knots are looked for with a part of the corners
    thin = path[:, ::each].reshape(n, -1)
    now = np.arange(n, dtype=float)

    def solve(inner, y):
        A = basis(np.concatenate([[0.0] * 4, inner, [n - 1.0] * 4]), now)
        left = y - np.outer(A[:, 0], y[0]) - np.outer(A[:, -1], y[-1])
        middle = np.linalg.lstsq(A[:, 1:-1], left, rcond=None)[0]
        return A, middle, left - A[:, 1:-1] @ middle
    many = count + 1 - 4
    bent = np.linalg.norm(np.diff(path, 2, axis=0), axis=2).mean(1)
    bent = np.convolve(np.concatenate([[bent[0]], bent, [bent[-1]]]) ** 0.25 + 1e-3, np.ones(5) / 5.0, "same")
    along = np.concatenate([[0.0], np.cumsum((bent[1:] + bent[:-1]) / 2.0)])
    inner = np.interp(np.arange(1, many + 1) / (many + 1), along / along[-1], now)
    chance, best = np.random.default_rng(1), (solve(inner, thin)[2] ** 2).mean()
    for _k in range(tries if many else 0):
        other = np.sort(np.clip(inner + chance.normal(0.0, 1.5, many), 1.0, n - 2.0))
        if (np.diff(other) >= 1.0).all():
            off = (solve(other, thin)[2] ** 2).mean()
            if off < best:
                inner, best = other, off
    A, middle, off = solve(inner, flat)
    off = np.linalg.norm(off.reshape(path.shape), axis=2)
    print("farewell: %d shapes for %d frames, off by %.1f mm on the mean, %.1f mm for 95 of 100" % (count, n, 1000 * off.mean(), 1000 * np.percentile(off, 95)))
    return A[:, 1:], np.concatenate([middle, flat[-1:]]).reshape(count, -1, 3)


def still(m, clip, start):
    """From the frame `start` on no bone moves any more, the skirt's chains neither."""
    turn, pose = m.solved[clip][start][0], m.poses[clip][start]
    for f in range(start + 1, len(m.solved[clip])):
        m.solved[clip][f], m.poses[clip][f] = m.solved[clip][start], pose
        m.poser.write(turn, pose, f)
    for bone in m.rig.pose.bones:                                # a cuff slides along its arm (robed.Moves), it stays too
        if bone.name.startswith("cuff"):
            way = (m.solved[clip][start][1]["hand" + bone.name[4:]] - m.solved[clip][start][1]["forearm" + bone.name[4:]]).normalized()
            bone.location = (0.0, -m.slide * float(smooth(-0.05, 0.75, np.array(way.z))), 0.0)
            for f in range(start + 1, len(m.solved[clip])):
                bone.keyframe_insert("location", frame=f)


def sleeves(m, clip):
    """A sleeve's mouth goes with its forearm. (figure.Poser.solve in tools/figure.py leaves a cuff where it was when it brings a pinned hand to its place.)"""
    for f, (turn, _place) in enumerate(m.solved[clip]):
        for side in (".L", ".R"):
            if "cuff" + side in turn:
                turn["cuff" + side] = turn["forearm" + side].copy()
        m.poser.write(turn, m.poses[clip][f], f)


def lay(m, body, clip, start, at, turned, weights, shapes, firm=1e-7):
    """Puts shapes on the mesh as shape keys and their weights into the clip from the frame `start` on. The bones keep still meanwhile: `at`, `turned` is
    how they carry the mesh (Body.posed). The keys work before the bones do, so each shape is turned back first."""
    square = np.einsum("vji,vjk->vik", turned, turned) + firm * np.eye(3)
    back = np.linalg.inv(square) @ turned.transpose(0, 2, 1)
    moved = np.einsum("vij,kvj->kvi", back, shapes - at[None])
    names = ["%s%d" % (clip, k + 1) for k in range(len(shapes))]
    m.keys = {**getattr(m, "keys", {}), clip: (start, weights, moved)}
    if body.item is None:
        return
    mesh = body.item.data
    if mesh.shape_keys is None:
        body.item.shape_key_add(name="Basis")
    for name, one in zip(names, moved):
        key = mesh.shape_keys.key_blocks.get(name) or body.item.shape_key_add(name=name, from_mix=False)
        key.data.foreach_set("co", (body.v + one).astype(np.float32).ravel())
        key.slider_min, key.slider_max, key.value = 0.0, 1.0, 0.0
    keys, action = mesh.shape_keys, bpy.data.actions.get(clip)
    if action is None:                                           # a body without clips of its own: see follow()
        return
    keys.animation_data_create()
    keys.animation_data.action = action
    slot = next((s for s in action.slots if s.target_id_type == "KEY"), None) or action.slots.new("KEY", "keys")
    keys.animation_data.action_slot = slot
    for k, name in enumerate(names):
        for f in range(-1 if start > 0 else 0, len(weights)):
            keys.key_blocks[name].value = float(weights[f, k]) if f >= 0 else 0.0
            keys.key_blocks[name].keyframe_insert("value", frame=start + f)
        keys.key_blocks[name].value = 0.0
    keys.animation_data.action = None                            # one track for each clip: the glTF export takes the active action and the tracks, no others
    for track in [t for t in keys.animation_data.nla_tracks if t.name == clip]:
        keys.animation_data.nla_tracks.remove(track)
    track = keys.animation_data.nla_tracks.new()
    track.name = clip
    track.strips.new(clip, 0, action).action_slot = slot
    for other in list(bpy.data.actions):                         # every other clip says that the cloth is as it was built: what is not said, a player leaves as the last clip left it
        if other.name in m.keys or not any(o.target_id_type == "OBJECT" for o in other.slots) or "." in other.name:
            continue
        for track in [t for t in keys.animation_data.nla_tracks if t.name == other.name]:
            keys.animation_data.nla_tracks.remove(track)         # they go on top again: the uppermost is what the file rests at
        shut = next((o for o in other.slots if o.target_id_type == "KEY"), None) or other.slots.new("KEY", "keys")
        track = keys.animation_data.nla_tracks.new()
        track.name = other.name
        track.strips.new(other.name, 0, other).action_slot = shut
    keys.animation_data.nla_tracks.active = None
    for one in keys.animation_data.nla_tracks:                   # and each clip holds the keys of the others at 0, or their tracks would hold them open
        strip = one.strips[0]
        bag = strip.action.layers[0].strips[0].channelbag(strip.action_slot, ensure=True)
        for key in keys.key_blocks[1:]:
            path = 'key_blocks["%s"].value' % key.name
            if bag.fcurves.find(path) is None:
                bag.fcurves.new(path).keyframe_points.insert(0, 0.0)


# ------------------------------------------------------------------------------------------------ down through the slots
# The deck: a slot of 12.5 cm every 62.5 cm; seen from above their middles lie at y = 0.625 n.
def drained(body, at, slot, frames, wide=0.55, high=0.55, aside=0.0):
    """The folded figure runs flat and goes down between two planks like water: its corners in each frame. `slot`: where the slot lies under it (y).
    All of it goes into one: cloth that hangs together cannot go down on both sides of a plank. Each corner has a way: down to the deck, along the planks
    to the slot, and down there. What lies near the slot goes first and draws the rest after it. `high`: how much a metre of height counts on that way."""
    skin, hub = np.zeros(len(at), dtype=bool), at.copy()
    for name, own in body.piece.items():
        if name.startswith(("hand", "leg")):                     # hands and shins slip to one place under the cloth before it lies flat, and go first
            skin[own] = True
            hub[own] = (0.4 * np.median(at[own], axis=0)[0], slot + 0.3 * (np.median(at[own], axis=0)[1] - slot), 0.01)
    middle, out = np.median(at[~skin][:, 0]), []
    whole = (high * np.maximum(at[:, 2], 0.0) + np.abs(at[:, 1] - slot) + aside * np.abs(at[:, 0] - middle)).max() + 0.24
    for f in range(frames + 1):
        t = f / frames
        hide = float(smooth(0.0, 0.40, t)) * skin[:, None]
        x, y, z = (at * (1.0 - hide) + hub * hide).T
        off, side, tall = np.abs(y - slot), np.sign(y - slot), np.maximum(z, 0.0)
        pull = whole * (0.30 * t + 0.70 * t ** 2.0)
        fall = np.minimum(high * tall, pull)                     # first it comes down
        slide = np.minimum(off, np.maximum(0.0, pull - high * tall))      # then along the plank
        gone = np.maximum(0.0, pull - high * tall - off - aside * np.abs(x - middle))                 # then down
        low = tall * (1.0 - fall / np.maximum(high * tall, 1e-6)) + 0.012 * np.clip(tall / 0.4, 0.0, 1.0) * float(smooth(0.0, 0.3, t))
        out.append(np.stack([middle + (x - middle) * (1.0 - (1.0 - wide) * t ** 2), slot + side * np.maximum(off - slide, np.minimum(0.07 * off, 0.045)),
                             low * np.exp(-gone / 0.05) - 0.75 * gone - 0.02 * skin * hide[:, 0]], 1))
    out = np.array(out)
    out[-1][:, 2] = np.minimum(out[-1][:, 2], -0.16)             # nothing is left above the planks' lower side
    return out


def capsule(a, b, thick, round_it=14, rows=5):
    """A rod with round ends, for cloth to hang on."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    way = (b - a) / np.linalg.norm(b - a)
    one = np.cross(way, (1.0, 0.0, 0.0) if abs(way[0]) < 0.8 else (0.0, 1.0, 0.0))
    one /= np.linalg.norm(one)
    two, v, f = np.cross(way, one), [], []
    for start, sign in ((a, -1.0), (b, 1.0)):
        for k in (range(rows) if sign < 0 else range(rows - 1, -1, -1)):
            bow = math.radians(88.0 - 88.0 * k / (rows - 1))
            for j in range(round_it):
                turn = math.tau * j / round_it
                v.append(start + sign * way * thick * math.sin(bow) + (one * math.cos(turn) + two * math.sin(turn)) * thick * math.cos(bow))
    for i in range(2 * rows - 1):
        for j in range(round_it):
            q = (j + 1) % round_it
            f += [(i * round_it + j, i * round_it + q, (i + 1) * round_it + q), (i * round_it + j, (i + 1) * round_it + q, (i + 1) * round_it + j)]
    top = (2 * rows - 1) * round_it
    f += [(0, j + 1, j) for j in range(1, round_it - 1)] + [(top, top + j, top + j + 1) for j in range(1, round_it - 1)]
    return np.array(v), f


CLOTH = dict(mass=0.30, stiff=6.0, shear=1.0, bend=0.006, thick=0.004, quality=10, air=4.0, damp=5.0, soft=0.2, grip=20.0, rub=8.0, gravity=9.8, wind=0.0, press=0.0)


def drop(start, sewn, faces, threads=(), held=None, solids=(), frames=60, **about):
    """Lets cloth hang or fall with Blender's cloth: its corners in each frame, the first is `start`. `sewn`: as long as it was made (its corners at rest);
    `threads`: pairs of corners that are sewn to each other; `held`: how firmly each corner is held, 0 to 1; `solids`: [(corners, faces)] it lies on."""
    a = {**CLOTH, **about}
    scene, made, began = bpy.context.scene, [], time.time()
    before = scene.frame_current, scene.frame_start, scene.frame_end, tuple(scene.gravity), scene.render.fps

    def thing(name, v, f, e=()):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(np.asarray(v).tolist(), [tuple(map(int, x)) for x in e], [tuple(map(int, x)) for x in f])
        item = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(item)
        made.append(item)
        return item
    ground = ([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)])
    for v, f in (ground, *solids):
        item = thing("solid", v, f)
        item.modifiers.new("solid", "COLLISION")
        item.collision.thickness_outer, item.collision.thickness_inner, item.collision.cloth_friction, item.collision.damping = 0.004, 0.03, a["grip"], 0.8
    cloth = thing("cloth", start, faces, threads)
    cloth.shape_key_add(name="start")
    cut = cloth.shape_key_add(name="sewn")
    cut.data.foreach_set("co", np.asarray(sewn, dtype=np.float32).ravel())
    cut.value = 0.0
    step = cloth.modifiers.new("cloth", "CLOTH")
    s, c = step.settings, step.collision_settings
    s.quality, s.mass, s.air_damping, s.rest_shape_key = a["quality"], a["mass"], a["air"], cloth.data.shape_keys.key_blocks["sewn"]
    s.tension_stiffness = s.compression_stiffness = a["stiff"]
    s.shear_stiffness, s.bending_stiffness, s.bending_damping = a["shear"], a["bend"], a["soft"]
    s.tension_damping = s.compression_damping = s.shear_damping = a["damp"]
    if held is not None:
        group = cloth.vertex_groups.new(name="held")
        much = np.round(np.clip(held, 0.0, 1.0), 2)
        for share in np.unique(much[much > 0]):
            group.add(np.flatnonzero(much == share).tolist(), float(share), "REPLACE")
        s.vertex_group_mass, s.pin_stiffness = "held", 1.0
    c.use_collision, c.distance_min, c.use_self_collision, c.self_distance_min, c.collision_quality, c.self_friction = True, 0.004, True, a["thick"], 4, a["rub"]
    if a["press"]:
        s.use_pressure, s.uniform_pressure_force = True, a["press"]             # below 0: nobody fills it any more, it falls in on itself
    if a["wind"]:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.ops.object.effector_add(type="WIND", location=(0.0, 0.0, 0.0))      # the air that a falling coat catches, from below
        blow = bpy.context.object
        made.append(blow)
        blow.field.strength = a["wind"]
    scene.gravity, scene.render.fps, scene.frame_start, scene.frame_end = (0.0, 0.0, -a["gravity"]), kit.FPS, 1, frames + 1
    step.point_cache.frame_start, step.point_cache.frame_end = 1, frames + 1
    out = []
    for f in range(1, frames + 2):
        scene.frame_set(f)
        seen = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        v = np.empty(len(seen.vertices) * 3, dtype=np.float32)
        seen.vertices.foreach_get("co", v)
        out.append(v.reshape(-1, 3))
    for item in made:
        bpy.data.objects.remove(item)
    scene.frame_start, scene.frame_end, scene.gravity, scene.render.fps = before[1], before[2], before[3], before[4]
    scene.frame_set(before[0])
    print("farewell: %d corners, %d frames of cloth in %.0f s" % (len(start), frames, time.time() - began), flush=True)
    return np.array(out, dtype=np.float64)


class Empty:
    """Coat, hood and sleeves of the grappler from the moment on when it stands: they hang on it, then they fall."""

    def __init__(self, body, m, clip, frame):
        self.body, (self.at, self.turned) = body, body.posed(m, clip, frame)
        places = {k: np.array(v) for k, v in m.solved[clip][frame][1].items()}
        cloth = np.concatenate([body.piece[k] for k in ("coat", "sleeve.L", "sleeve.R")])
        lid = np.zeros(len(body.t), dtype=bool)
        lid[body.lid()] = True                                   # it would hold the hem together: left out, and laid under the cloth afterwards
        faces = body.t[np.isin(body.t[:, 0], cloth) & ~lid]
        self.own = np.unique(faces)
        new = -np.ones(len(body.v), dtype=int)
        new[self.own] = np.arange(len(self.own))
        self.faces, self.threads = new[faces], []
        coat = np.intersect1d(body.piece["coat"], self.own)
        for side in (".L", ".R"):                                # the sleeves are sewn to the shoulders
            sleeve = body.piece["sleeve" + side]
            far = np.linalg.norm(body.v[sleeve][:, None] - body.v[coat][None], axis=2)
            high = body.v[sleeve][:, 2]
            for k in np.flatnonzero((far.min(1) < 0.05) & (high > high.max() - 0.14)):
                self.threads += [(new[sleeve[k]], new[coat[q]]) for q in np.argsort(far[k])[:3]]
        z = self.at[self.own][:, 2]
        self.held = smooth(places["arm.L"][2] - 0.10, places["arm.L"][2] + 0.0, z)
        rods = [("hips", "spine", .110), ("spine", "chest", .115), ("chest", "head", .100)]
        rods += [(a + s, b + s, r) for s in (".L", ".R") for a, b, r in (("arm", "forearm", .045), ("forearm", "hand", .032), ("thigh", "shin", .065), ("shin", "foot", .045))]
        self.solids = [capsule(places[a], places[b], r) for a, b, r in rods]

    def hang(self, frames=45, **about):
        return drop(self.at[self.own], self.body.v[self.own], self.faces, self.threads, self.held, self.solids, frames, **{"soft": 0.5, "air": 10.0, "damp": 15.0, **about})

    def fall(self, start, frames=75, **about):
        return drop(start, self.body.v[self.own], self.faces, self.threads, None, (), frames, **about)


FALL = dict(wind=400.0, press=-0.5, bend=0.02)                   # air under the coat, and nothing inside it


def simulated(body, m, clip, second):
    """(which corners are cloth, how they hang, how they fall: 75 frames). It takes Blender two minutes, so it is kept in work/farewell and used again as long
    as the figure stands there as it stood then."""
    frame, kept = round(second * kit.FPS), KEPT / "empty_grappler_d.npz"
    now = body.posed(m, clip, frame)[0]
    if kept.exists():
        old = np.load(kept)
        same = old["at"].shape == now.shape and np.abs(old["at"] - now).max() < 0.002 and str(old["how"]) == str(sorted(FALL.items()))
        if len(old["own"]) == len(old["hung"]) and (same or body.item is None):
            return old["own"], old["hung"], old["fall"]
    if body.item is None:
        raise RuntimeError("the workbench has no cloth: build grappler_d in Blender first")
    e = Empty(body, m, clip, frame)
    hung = e.hang()[-1]
    fall = e.fall(hung, **FALL)
    if len(hung) != len(e.own) or not np.isfinite(fall).all():
        raise RuntimeError("the cloth was not reckoned")
    KEPT.mkdir(parents=True, exist_ok=True)
    np.savez(kept, at=now, own=e.own, hung=hung, fall=fall, how=str(sorted(FALL.items())))
    return e.own, hung, fall


def softer(x, edges, count, much):
    """Folds without their crumbs: each corner a little toward its neighbours and back again, so that nothing gets smaller."""
    a, b = edges.T
    many = np.bincount(np.concatenate([a, b]), minlength=len(x))[:, None]
    for _k in range(count):
        for share in (0.55 * much, -0.50 * much):
            near = np.zeros_like(x)
            np.add.at(near, a, x[b])
            np.add.at(near, b, x[a])
            x = x + share * (near / np.maximum(many, 1) - x)
    return x


def emptied(m, body, clip, second, count):
    """From `second` on nobody is in the clothes: coat, hood and sleeves fall, and what is skin is drawn in under them before one sees it go."""
    start, last = round(second * kit.FPS), len(m.poses[clip]) - 1
    still(m, clip, start)
    at, turned = body.posed(m, clip, start)
    own, hung, fall = simulated(body, m, clip, second)
    n = last - start
    raw = line([(0, 0.0), (0.58 * n, 25.0), (0.80 * n, 43.0), (n, 56.0)], way0=0.55)      # a little slower than a stone; its end is soft
    path = np.repeat(at[None], n + 1, axis=0)
    new = -np.ones(len(at), dtype=int)
    new[own] = np.arange(len(own))
    sides = np.concatenate([new[body.t[:, k]] for k in ([0, 1], [1, 2], [2, 0])])
    sides = np.unique(np.sort(sides[(sides >= 0).all(1)], axis=1), axis=0)
    for f in range(n + 1):
        t = float(raw(f))
        k = min(int(t), len(fall) - 2)
        x = fall[k] * (1 - t + k) + fall[k + 1] * (t - k)
        lies = float(smooth(13.0, 40.0, t))
        x = softer(x, sides, 5, float(smooth(0.0, 22.0, t)))
        middle = np.median(x, axis=0)
        x[:, :2] = middle[:2] + (x[:, :2] - middle[:2]) * (1.0 + 0.16 * lies)              # what comes down in height goes out to the sides
        x[:, 2] = np.maximum(x[:, 2], 0.003) * (1.0 - 0.52 * lies)
        path[f, own] = x
    # the lid in the hem: hung in between its edges, close over the deck in the end
    lid = np.unique(body.t[body.lid()])
    free = np.setdiff1d(lid, own)
    if len(free):
        ring = np.setdiff1d(lid, free)
        far = 1.0 / np.maximum(np.linalg.norm(at[free][:, None] - at[ring][None], axis=2), 1e-3) ** 2
        far /= far.sum(1, keepdims=True)
        path[:, free] = at[free] + np.einsum("ij,fjk->fik", far, path[:, ring] - at[ring])
        path[:, free, 2] = np.minimum(np.maximum(path[:, free, 2], 0.002), 0.5 * path[:, ring, 2].mean(1)[:, None] + 0.5 * path[:, free, 2])
    coat = np.intersect1d(body.piece["coat"], own)
    hem = coat[at[coat, 2] < np.percentile(at[coat, 2], 6)]
    for side in (".L", ".R"):
        # the legs: the hem comes down over them like a curtain, and there is less and less of them behind it
        leg = body.piece["leg" + side]
        foot = np.median(at[leg][at[leg][:, 2] < 0.12], axis=0)
        under = path[:, hem, 2].mean(1)
        for f in range(n + 1):
            high, gone = under[f], float(smooth(0.12, 0.030, under[f]))
            x = at[leg].copy()
            x[:, 2] = np.minimum(x[:, 2], max(high, 0.004) + 0.24 * float(smooth(0.03, 0.22, high)) + 0.05 * (1.0 - gone) * np.clip(x[:, 2], 0.0, 1.0))
            x[:, :2] = foot[:2] + (np.median(path[f, coat, :2], axis=0) + np.array([0.0, 0.10]) - foot[:2]) * float(smooth(0.12, 0.02, high)) + (x[:, :2] - foot[:2]) * (1.0 - gone)
            x[:, 2] = x[:, 2] * (1.0 - gone) + 0.012 * gone
            path[f, leg] = x
        # the hands slip back into the sleeves, and the sleeves fall
        hand, sleeve = body.piece["hand" + side], np.intersect1d(body.piece["sleeve" + side], own)
        palm = np.median(at[hand], axis=0)
        near = np.argsort(np.linalg.norm(at[sleeve] - palm, axis=1))
        inside = sleeve[near[int(0.35 * len(near)):int(0.75 * len(near))]]
        for f in range(n + 1):
            goes, less = float(smooth(0.0, 9.0, f)), float(smooth(4.0, 10.0, f))
            into = path[f, inside].mean(0)
            now = palm + (at[inside].mean(0) - palm) * goes + (into - at[inside].mean(0))
            path[f, hand] = now + (at[hand] - palm) * (1.0 - less)
    hang = path[0].copy()
    hang[own] = hung
    path[0] = hang
    weights, shapes = few(path, count)
    first = 1.0 - weights.sum(1, keepdims=True)
    come = np.array([float(smooth(0.6, 2.3, f / kit.FPS)) for f in range(start)])          # as its back gets straight the coat hangs straight
    weights = np.concatenate([np.concatenate([come[:, None], np.zeros((start, count))], 1), np.concatenate([first, weights], 1)])
    lay(m, body, clip, 0, at, turned, weights, np.concatenate([hang[None], shapes]))
    m.path = {**getattr(m, "path", {}), clip: (start, path)}


GRAPPLER = {"pass": pass_, "sink": sink_grappler}
DIVER = {"sink": sink_diver}
HATCHLING = {"sink": sink_hatchling, "burst_up": burst_up}


def shown(items, clip):
    """An imported figure's shape keys play the clip `clip` too (None: none). tools/kit.py and make/night.py know bones only."""
    for item in items:
        keys = item.data.shape_keys if item.type == "MESH" else None
        if keys is None or keys.animation_data is None:
            continue
        keys.animation_data.action = None
        for track in keys.animation_data.nla_tracks:
            track.mute = track.name.split(".")[0] != clip
        for key in keys.key_blocks:
            key.value = 0.0


def _with_keys(was):
    def play(model, clip):
        was(model, clip)
        shown(model, clip)
    play.farewell = True
    return play


if hasattr(kit, "_play") and not hasattr(kit._play, "farewell"):
    kit._play = _with_keys(kit._play)                            # so that the strips of these three models show the whole clip


# ------------------------------------------------------------------------------------------------ at night, for make/look_night.py
def held(kind, clip, second, spot, turn=0.0, idea=lambda name: name):
    """One of the dead in one moment of a clip, bones and shape keys, in the scene of make/night.py."""
    import night
    one = night.Figure(bpy.context.scene.collection, idea(kind + "_d"), turn)
    one.hold(clip, second)
    one.root.location = spot
    for item in one.body:
        keys = item.data.shape_keys
        if keys is None or keys.animation_data is None:
            continue
        there = keys.animation_data
        acts = {t.name.split(".")[0]: (t.strips[0].action, t.strips[0].action_slot) for t in there.nla_tracks if t.strips}
        if there.action:
            acts.setdefault(there.action.name.split(".")[0], (there.action, there.action_slot))
        values = {}
        if clip in acts:
            action, slot = acts[clip]
            for curve in action.layers[0].strips[0].channelbag(slot).fcurves:
                values[curve.data_path] = curve.evaluate(second * bpy.context.scene.render.fps)      # the night's scene runs 24 a second, and the file is read at that
        for track in list(keys.animation_data.nla_tracks):
            keys.animation_data.nla_tracks.remove(track)
        keys.animation_data.action = None
        for key in keys.key_blocks:
            key.value = values.get('key_blocks["%s"].value' % key.name, 0.0)
    return one


STANDS = (0.4, 6.5)                                              # section 5, four metres before the warden's eye
DEAD = {"grappler": ((-0.78, 6.395, 0.0), 6.0), "diver": ((0.80, 6.335, 0.0), -8.0), "hatchling": ((0.06, 6.585, 0.0), 0.0)}      # each with one slot of the deck where its sink needs it
NIGHTS = [("pass", 0.75), ("pass", 1.85), ("pass", 3.40), ("pass", 4.60), ("pass", 5.70), ("sink", 1.25), ("sink", 2.20), ("still", 0), ("still", 1), ("still", 2)]
STILL = [{"grappler": ("walk-loop", .20), "diver": ("walk-loop", .35), "hatchling": ("run-loop", .06)}, {"grappler": ("walk-loop", .55), "diver": ("walk-loop", .80), "hatchling": ("run-loop", .20)},
         {"grappler": ("shove", .30), "diver": ("recover", 1.40), "hatchling": ("run-loop", .10)}]


def at_night(k, idea):
    """The pictures of the group "farewell": five moments of the one who passes, two of all three as they sink, three of the others as the game holds them."""
    what, when = NIGHTS[k]
    if what == "pass":
        held("grappler", "pass", when, (*STANDS, 0.0), idea=idea)
    elif what == "sink":
        for kind, (spot, turn) in DEAD.items():
            held(kind, "sink", when, spot, 0.0, idea)
    else:
        for kind, (spot, turn) in DEAD.items():
            held(kind, *STILL[when][kind], spot, turn, idea)



def at_near(k, idea):
    """The group "farewell_near": the one who passes, three metres before the lantern."""
    held("grappler", "pass", (3.40, 4.85, 5.70)[k], (0.3, 6.5, 0.0), idea=idea)


def at_dawn(k, idea):
    """The group "farewell_dawn": they sink at the first light, seen from above."""
    for kind, (spot, _turn) in DEAD.items():
        held(kind, "sink", (1.25, 2.30, 2.60)[k], spot, 0.0, idea)


def at_nest(k, idea):
    """The group "farewell_burst": out of the hole in the town's landing, three moments; make/nests.py says where it lies."""
    import nests
    nests.awake("nest_slab", "burst", 1.50)
    x, y, _z = nests.SPOT["nest_slab"]
    held("hatchling", "burst_up", (0.17, 0.33, 0.50)[k], (x, y - 1.0, 0.0), idea=idea)
