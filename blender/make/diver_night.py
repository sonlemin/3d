"""diver_night.py: the Diver at night for make/look_night.py (group "diver6"), round 6. Letter d: as it is now; letter b: as it was before (before6/)."""
import bpy
import kit

BEFORE = kit.ROOT.parent / "before6" / "out" if hasattr(kit, "ROOT") else kit.OUT.parent.parent / "before6" / "out"
SPOT = 17.6
PUT = (                                                          # (who, x, y, turned, clip, second, how high over the deck)
    (("diver_d", .10, SPOT, 0, "dive-loop", .10, 4.3),),
    (("diver_d", .10, SPOT, 0, "dive-loop", .45, 2.5),),
    (("diver_d", .10, SPOT, 0, "dive-loop", .80, 0.8),),
    (("diver_d", .10, 16.9, 0, "land", .17, 0),),
    (("diver_d", .05, 17.2, -6, "walk-loop", .20, 0),),
    (("diver_d", .05, 17.5, 0, "walk-loop", .85, 0),),
    (("diver_e", -.65, 17.0, 9, "walk-loop", .30, 0), ("diver_d", .65, 18.7, -8, "walk-loop", .95, 0)),
)
VIEWS = [((0.2, 13.5), (0.05, SPOT, 3.9), None), ((0.2, 13.5), (0.05, SPOT, 2.6), None), ((0.2, 13.5), (0.05, SPOT, 1.5), None), ((0.2, 13.5), (0.0, 17.0, 0.75), None),
         ((0.2, 13.2), (0.05, 17.2, 0.95), None), ((0.2, 9.5), (0.05, 17.5, 1.0), None), ((0.1, 13.0), (0.0, 17.6, 0.95), None)]


def at_night(k, idea, letter="d"):
    import crowd
    crowd.LENT.clear()
    out = kit.OUT
    for who, x, y, turn, clip, second, z in PUT[k]:
        if letter == "b":
            kit.OUT = BEFORE                                     # its clips are those of that time
            who = who.replace("diver_", "diver_b6")
        try:
            if who.endswith("6e"):
                crowd.ENTRIES["diver_b6e"] = crowd.ENTRIES["diver_e"]
                lent = crowd.lent
                crowd.lent = lambda kind: lent("diver")
                crowd.one(who, x, y, turn, clip, second, z, idea)
                crowd.lent = lent
            else:
                crowd.one(who, x, y, turn, clip, second, z, idea)
        finally:
            kit.OUT = out
