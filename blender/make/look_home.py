"""Home as the warden sees it: the gate, the yard and the town behind the finished bridge, by the lights of the night.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_home.py -- far near
    ... -- landing yard      ... -- left right low high arch goods cart      (from nearer, to judge the work)
    ... -- seen      how much of each window is seen, from 35 places on the bridge

Draws from out/ into work/home_<view>.png. What is not made yet stays away, or stays a gray box.

The light is the kit's: the dim night, the gate's lamp, the lantern the warden carries. Two things are added here, and the
game would have to do them too. Before each lit window stands a small warm lamp, 0.6 m from its pane: without it the
houses are twelve squares on black. And behind everything stands a dim fog, a stand-in for the game's own: the far
houses are a little paler than the near ones, and the roofs stand before it as black shapes.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import look_span
import numpy as np
from mathutils import Matrix, Vector

PLACES = {"gate": (0, -3.7, 0), "town": (0, -24, 0), "town_yard": (0, 0, 0), "cliff_town": (0, 0, 0)}
LAMP = {"before": 0.6, "reach": 3.5, "energy": 0.5, "decay": 1.0}  # what each lit window gives
FOG, RISE, THICK = kit.linear([0.165, 0.175, 0.195]), 15.0, 95.0  # its colour at the horizon; degrees up, metres away: where a third is left, two thirds are fog
VIEWS = {  # eye, what is looked at, which part of the screen (left, top, right, bottom)
    "far": ((0.0, 17.0, 1.6), (0.0, -24.0, 4.2), None),
    "near": ((0.0, 6.0, 1.6), (0.0, -24.0, 4.2), None),
    "landing": ((0.3, -1.0, 1.6), (0.0, -24.0, 4.6), None),
    "yard": ((0.5, -4.6, 1.6), (0.0, -24.0, 5.2), None),
    "left": ((0.5, -4.6, 1.6), (0.0, -24.0, 5.2), (0.20, 0.10, 0.50, 0.40)),
    "right": ((0.5, -4.6, 1.6), (0.0, -24.0, 5.2), (0.50, 0.10, 0.80, 0.40)),
    "low": ((0.5, -4.6, 1.6), (0.0, -24.0, 5.2), (0.36, 0.44, 0.64, 0.72)),
    "high": ((0.0, 6.0, 1.6), (0.0, -24.0, 4.2), (0.34, 0.16, 0.66, 0.48)),
    "arch": ((-0.9, -0.6, 1.6), (0.9, -3.7, 2.3), None),
    "post": ((0.6, -1.7, 1.6), (2.8, -3.6, 1.1), (0.25, 0.1, 0.75, 0.6)),
    "goods": ((0.2, -4.2, 1.6), (3.0, -7.6, 0.4), None),
    "cart": ((-0.2, -4.2, 1.6), (-3.0, -7.6, 0.5), None),
}


class Home:
    """The bridge with everything that is made of the gate, the yard, the town and the cliff."""

    def __init__(self, fallen=()):
        self.stage = kit.Stage()
        bridge = look_span.Bridge(self.stage, {}, list(fallen))
        self.windows = []  # (name, low corner, high corner) of each pane, where it stands
        for name, place in PLACES.items():
            if not (kit.OUT / (name + ".glb")).exists():
                continue
            if name == "gate":
                bridge.hide("Gate*")
            for item in [o for o in kit._import(kit.OUT / (name + ".glb")) if o.type == "MESH"]:
                item.matrix_world = Matrix.Translation(place) @ item.matrix_world
                if item.name.startswith("window_"):
                    bpy.context.view_layer.update()
                    self.windows.append((item.name.split(".")[0], *kit._bounds([item])))
        self.windows.sort(key=lambda window: window[0])
        bpy.context.view_layer.update()

    def lamps(self):
        """Where the light of each window comes from."""
        return [((low[0] + high[0]) / 2.0, high[1] + LAMP["before"], (low[2] + high[2]) / 2.0) for _name, low, high in self.windows]


def ways(stage, wide, tall):
    """For every pixel the way one looks there."""
    left, top, right, bottom = stage.window or (0.0, 0.0, 1.0, 1.0)
    half = math.tan(kit.VIEW_ANGLE / 2.0)
    x, y = np.meshgrid(left + (np.arange(wide) + 0.5) / wide * (right - left), top + (np.arange(tall) + 0.5) / tall * (bottom - top))
    look = np.stack([(2.0 * x - 1.0) * half * 16.0 / 9.0, (1.0 - 2.0 * y) * half, -np.ones(x.shape)], axis=-1)
    return kit._unit(look @ np.array(stage.camera.matrix_world.to_3x3()).T)


def light(passes, stage, feet, lamps, fog=True):
    """The linear picture: the kit's lights, the windows' own, and the fog."""
    out, eye = kit.game_light(passes, stage.eye, feet), stage.eye
    dull = passes["hit"] & (passes["colour"].max(-1) < 2.0)
    for at in lamps:
        near = dull & (np.linalg.norm(passes["place"] - np.array(at), axis=-1) < LAMP["reach"])
        some = {key: passes[key][near] for key in ("place", "normal")}
        out[near] += passes["colour"][near] * kit._lamp(some, eye, at, LAMP["reach"], LAMP["energy"], LAMP["decay"])[..., None] * kit.WARM
    if not fog:
        return out
    up = np.degrees(np.arcsin(np.clip(ways(stage, *passes["hit"].shape[::-1])[..., 2], -1.0, 1.0)))
    veil = FOG * np.where(up > 0.0, np.exp(-up / RISE), np.exp(up / 4.0))[..., None]
    far = np.where(passes["hit"], np.linalg.norm(passes["place"] - eye, axis=-1), 1e4)
    share = 1.0 - np.exp(-np.maximum(far - 8.0, 0.0) / THICK)
    return out * (1.0 - share[..., None]) + veil * share[..., None]


def draw(name):
    eye, at, crop = VIEWS[name]
    home = Home()
    stage, whole = home.stage, 1280 if crop is None else int(round(1280 / (crop[2] - crop[0])))
    stage.look(eye, at)
    stage.window = crop
    bpy.context.view_layer.update()
    lit, _passes = kit._seen(stage, whole, int(round(whole * 9 / 16)), lambda p: light(p, stage, (eye[0], eye[1], 0.0), home.lamps()))
    kit._save(kit._smaller(lit, 2)[:720, :1280], kit.WORK / ("home_%s.png" % name))
    print("pictures: %s" % (kit.WORK / ("home_%s.png" % name)))


def seen():
    """For each window the share of its pane that is free, from all over the bridge. Its own bars and frame, 0.3 m round
    it, do not count as something that stands before it."""
    home = Home()
    for item in home.stage.scene.objects:
        item.hide_viewport = item.hide_render
    bpy.context.view_layer.update()
    view, table = bpy.context.evaluated_depsgraph_get(), {}
    places = [(x, y) for y in (5.0, 8.0, 12.0, 17.0, 22.0, 27.0, 29.7) for x in (-2.2, -1.1, 0.0, 1.1, 2.2)]
    for name, low, high in home.windows:
        for x, y in places:
            eye, free = Vector((x, y, kit.EYE_UP)), 0
            for i in range(9 * 13):
                to = Vector((low[0] + (high[0] - low[0]) * (0.03 + 0.94 * (i % 9) / 8.0), high[1], low[2] + (high[2] - low[2]) * (0.03 + 0.94 * (i // 9) / 12.0))) - eye
                hit, place, *_rest = home.stage.scene.ray_cast(view, eye, to.normalized())
                free += not hit or (place - eye).length > to.length - 0.3
            table[name, x, y] = free / (9.0 * 13.0)
    for name, low, high in home.windows:
        shares = [table[name, x, y] for x, y in places]
        worst = places[shares.index(min(shares))]
        print("seen: %s (x %.2f, z %.2f, %.2f x %.2f m): %3.0f %% on average, at worst %3.0f %%, from (%.1f, %.1f)"
              % (name, (low[0] + high[0]) / 2.0, (low[2] + high[2]) / 2.0, high[0] - low[0], high[2] - low[2], 100.0 * sum(shares) / len(shares), 100.0 * min(shares), *worst))


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        seen() if word == "seen" else draw(word)
