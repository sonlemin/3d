"""What the pictures of round 6 (ally) need: the old ally (letter b) or the new one (d) in the same place, in three clips. Group ally6 of make/look_night.py."""
import bpy

NAME = {"b": "ally_old", "d": "ally"}
MOMENTS = (("idle-loop", 0.0), ("call", 0.70), ("chalk", 0.80), ("idle-loop", 0.0), ("idle-loop", 0.0), ("call", 0.70))
LAND = ((0.10, 0.25), (1.8, -2.15, 1.05), (0.14, 0.10, 0.86, 0.82))
VIEWS = [LAND, LAND, LAND, ((1.40, -0.70), (1.78, -2.17, 1.56), (0.18, 0.18, 0.82, 0.82)), ((0.0, 7.7), (1.8, -2.15, 1.0), (0.28, 0.24, 0.72, 0.68)), ((0.0, 7.7), (1.8, -2.15, 1.0), (0.28, 0.24, 0.72, 0.68))]


def at_night(letter, k):
    import dressed
    import look_night
    import night
    figure = night.Figure(bpy.context.scene.collection, look_night.idea(NAME[letter]), dressed.PLACE[2], pale=False)
    figure.hold(*MOMENTS[k])
    figure.root.location = (*dressed.PLACE[:2], 0.0)
