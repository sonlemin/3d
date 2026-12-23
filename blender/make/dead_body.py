"""dead_body.py: what the three dead have in common when they are built to move: a body whose pieces know their bones, and the way
their clips are made one after another. make/grappler.py is the worked example."""
import math

import figure
import kit
import look_dead as clay
import moves


class Body(clay.Figure):
    """A figure whose pieces know the bones they hang on."""

    def __init__(self, name, step, joints, thick, *hems):
        super().__init__(name, step)
        self.rig, self.thick, self.hems, self.bones = figure.skeleton(self.collection, joints, [b for h in hems for b in h.bones()]), thick, hems, []
        self.own = []

    def clay(self, material, triangles, bones=None, hems=False, soft=.035, **more):
        self.bones.append((bones, hems, soft))
        return super().clay(material, triangles, **more)

    def small(self, middle, reach, material, triangles, bones=None, step=.0045, soft=.012, **more):
        self.bones.append((bones, False, soft))
        return super().small(middle, reach, material, triangles, step, **more)

    def solid(self, made, material, bones=None, crease=36.0):
        self.own.append(bones)
        super().solid(made, material, crease)

    def body(self):
        """One mesh on the bones."""
        pieces = []
        for (stuff, material, many, more), (bones, hems, soft) in zip(self.clays, self.bones):
            item = stuff.skin(self.collection, material, many, **more)
            pieces.append(moves.weigh(item, self.rig, bones, self.thick, soft, self.hems if hems else ()))
        for item, bones in zip(self.solids, self.own):
            pieces.append(moves.weigh(item, self.rig, bones, self.thick, .05))
        whole = kit.join(pieces, self.name)
        kit.unwrap(whole)
        moves.fasten(whole, self.rig)
        return whole


def wave(phase, shift=0.0):
    """A sine over one loop: `phase` 0 to 1; `shift` as a share of the loop."""
    return math.sin(math.tau * (phase + shift))


def made(m, table, only=()):
    """The clips of `table` ({name: function(m, need)}), all of them or those in `only`. A clip that joins on to another one calls
    need("that one") first."""

    def need(name):
        if name not in m.poses:
            table[name](m, need)

    for name in only or table:
        need(name)
    return m
