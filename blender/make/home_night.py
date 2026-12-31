"""What the pictures of round 6 (home) need: windows that are lost. Group home6 of make/look_night.py."""
import bpy
import ink
import kit

LOST = (1, 2, 3)                                                 # the game darkens them in the order of their numbers


def lose(numbers=LOST):
    """Puts out windows: the pane, its glow in the mist, and the small lamp before it."""
    cards = [o for o in bpy.context.scene.objects if o.name.split(".")[0] == "glow" and "burns" in o]
    for number in numbers:
        pane = next(o for o in bpy.context.scene.objects if o.name.startswith("window_%02d" % number))
        low, high = kit._bounds([pane])
        near = min(cards, key=lambda c: sum(((sum((c.matrix_world @ v.co)[k] for v in c.data.vertices) / 4.0) - (low[k] + high[k]) / 2.0) ** 2 for k in (0, 2)))
        pane["burns"] = near["burns"] = 0.0
        ink.Night.one.panes.nodes["window %d burns" % number].inputs[0].default_value = 0.0


def at_night(k):
    if k == 5:
        lose()
