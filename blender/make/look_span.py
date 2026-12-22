"""The whole bridge, put together from what is in out/ and seen by the game's light. What is not made yet stays a gray box.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_span.py -- ahead
    ... -- walk   ... -- gap   ... -- back   ... -- far   ... -- under   ... -- rail   ... -- landing   ... -- tally   ... -- name
    (each its own Blender, two or three side by side)
    ... -- board      puts the drawn ones into pictures/look_span.png

Every view is drawn as the game lights it today and as the kit's rough woodcut print (<view>_print).
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import bpy
import kit
import numpy as np
from mathutils import Matrix

VIEWS = {  # feet (x, y), what is looked at (x, y, z), planks gone in a section, sections that have fallen, eye height, lantern in hand
    "ahead": ((0.25, 13.3), (-0.15, 17.5, 0.35), {}, [], None),
    "walk": ((-0.6, 12.6), (1.7, 15.2, 0.15), {}, [], None),
    "gap": ((-0.9, 11.2), (0.7, 13.6, -0.35), {4: [3, 7, 5, 1]}, [], None),
    "back": ((0.4, 9.4), (0.2, 0.0, 1.0), {}, [], None),
    "far": ((0.7, 28.2), (-0.2, 30.0, 1.15), {}, [], None),
    "under": ((-0.9, 18.3), (0.75, 21.0, -0.05), {}, [3], -0.50),
    "rail": ((1.75, 10.9), (2.75, 13.1, 0.62), {}, [], None),
    "landing": ((-1.2, 1.4), (1.5, -2.0, 0.55), {}, [], None),
    "tally": ((1.25, -0.45), (2.85, -1.38, 1.30), {}, [], None),
    "name": ((0.35, 17.95), (-0.1, 19.75, -0.15), {3: [3, 7, 5, 1]}, [], None),
}


def base(section):
    """The y of a section's edge on the town's side. Section 6 is at the town, section 1 at the far pier."""
    return (6 - section) * 5.0


class Bridge:
    def __init__(self, stage, gone, fallen):
        self.stage, self.kept = stage, {}
        self.boxes = kit._import(kit.REFERENCE / "graybox_bridge.glb")
        chance = random.Random(3)
        for section in range(1, 7):
            y, tag = base(section), "S%d_" % section
            if section in fallen:
                self.hide(tag + "*")
                self.place(["gap_rope"], [0, y + 2.5, -0.1, 0], [])
                continue
            order, last = [], ""
            for k in range(8):  # letters mixed, never the same one twice in a row
                order.append(chance.choice([c for c in "abc" if c != last]))
                last = order[-1]
            for k in range(8):
                name = tag + "Plank%d" % (k + 1)
                if k + 1 in gone.get(section, []):
                    self.hide(name)
                else:
                    self.place(["plank_" + order[k]], [0, y + 5 - 0.3125 - 0.625 * k, -0.04, 180 * (k % 2)], [name])
            for side in (1, -1):
                letter = "ab"[(section + (side > 0)) % 2]
                turn = 0 if side > 0 else 180
                self.place(["side_beam_" + letter], [side * 2.375, y + 2.5, -0.23, turn], [tag + "Beam" + "LR"[side > 0]])
                self.place(["rail_rope"], [side * 2.5, y + 2.5, 1.0, turn], [tag + "Rail" + "LR"[side > 0]])
                for n, along in ((1, 0.05), (2, 4.95)):
                    self.place(["rail_post_" + "ab"[(n + section) % 2]], [side * 2.5, y + along, 0.55, turn], [tag + "Post" + "LR"[side > 0] + str(n)])
        self.place(["far_pier"], [0, 32, 0.5, 0], ["FarPier"])
        self.place(["town_pier"], [0, -2, -1, 0], ["TownPier"])
        self.place(["landing"], [0, -2, 0, 0], ["Landing"])
        self.place(["tally_board"], [2.85, -1.35, 1.5, -115], ["Slate", "Board*"])
        if 3 not in fallen:  # the timber for the name: here it lies in section 3
            self.place(["name_timber"], [0, 19.6875, -0.21, 0], [])
        for k, place in enumerate(kit.spec("chalk_stroke")["game"]["places"]):
            self.place(["chalk_stroke_" + "abca"[k]], place, ["Tally*"], 180 if k == 3 else 0)  # the letter that comes twice stands on its head

    def hide(self, pattern):
        found = [b for b in self.boxes if b.name == pattern or (pattern.endswith("*") and b.name.startswith(pattern[:-1]))]
        for box in found:
            box.hide_render = True
        return found

    def place(self, names, where, boxes, roll=0):
        """Puts the model there and takes the gray boxes away, if the model is made."""
        name = names[0]
        if not (kit.OUT / (name + ".glb")).exists():
            return
        for pattern in boxes:
            if not self.hide(pattern):
                raise SystemExit("no gray box called %s" % pattern)
        if name not in self.kept:
            self.kept[name] = [o for o in kit._import(kit.OUT / (name + ".glb")) if o.type == "MESH"]
            for item in self.kept[name]:
                item.hide_render = True
        x, y, z, turn = where
        for item in self.kept[name]:
            twin = item.copy()
            twin.hide_render = False
            twin.parent = None
            self.stage.scene.collection.objects.link(twin)
            twin.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y") @ item.matrix_world


def draw(name):
    feet, at, gone, fallen, height = VIEWS[name]
    stage = kit.Stage()
    Bridge(stage, gone, fallen)
    eye = (feet[0], feet[1], kit.EYE_UP if height is None else height)
    stage.look(eye, at)
    bpy.context.view_layer.update()
    ground = (feet[0], feet[1], 0.0 if height is None else height - kit.EYE_UP)
    lit, passes = kit._seen(stage, 1280, 720, lambda p: kit.game_light(p, stage.eye, ground))
    kit._save(kit._smaller(lit, 2), kit.PICTURES / ("look_span_%s.png" % name))
    kit._save(kit._smaller(kit._woodcut(passes, stage.eye, lit), 2), kit.PICTURES / ("look_span_%s_print.png" % name))
    print("pictures: %s" % (kit.PICTURES / ("look_span_%s.png" % name)))


def board():
    """All views that are drawn, two in a row, half size."""
    tiles = []
    for name in VIEWS:
        file = kit.PICTURES / ("look_span_%s.png" % name)
        if file.exists():
            image = bpy.data.images.load(str(file))
            wide, tall = image.size
            tiles.append(kit.linear(np.array(image.pixels[:], dtype=np.float32).reshape(tall, wide, 4)[::-1, :, :3])[::2, ::2])
    if len(tiles) % 2:
        tiles.append(np.zeros(tiles[0].shape))
    kit._save(np.concatenate([np.concatenate(tiles[k:k + 2], axis=1) for k in range(0, len(tiles), 2)]), kit.PICTURES / "look_span.png")
    print("pictures: %s" % (kit.PICTURES / "look_span.png"))


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        board() if word == "board" else draw(word)
