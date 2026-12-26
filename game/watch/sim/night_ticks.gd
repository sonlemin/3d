## Time in the night is whole ticks (AD-33): constants are seconds (`_S`), turned into ticks
## once, here. Rules count ticks; nothing adds up float seconds. Each duration joins this file
## with its rule, as one field of the object NightSim builds once (`sim.ticks`, Data Patterns).
class_name NightTicks
extends RefCounted

## AD-33: the sim's clock is the physics tick, 60 per second.
const TICKS_PER_SECOND: int = 60

## GD-19: a plank strip's hold (SpanConstants.STRIP_PLANK_S), in ticks.
var strip_plank: int = 0
## GD-19: a rail strip's hold, in ticks.
var strip_rail: int = 0
## GD-19: a re-lay's hold, in ticks.
var relay_plank: int = 0
## Press once: how long after a hold completes its own button is ignored
## (HandConstants.PRESS_ONCE_GRACE_S), in ticks.
var press_once_grace: int = 0
## GD-19: a groan's length before the section falls (SpanConstants.GROAN_S), in ticks.
var groan: int = 0
## GDD Game Mechanics 2: the climb back after a fall (WardenConstants.CLIMB_BACK_S), in ticks.
var climb_back: int = 0
## GDD Game Mechanics 2: edging round an open section (WardenConstants.EDGE_S), in ticks.
var edge: int = 0
## GDD Game Mechanics 2: crossing a gap hand over hand (WardenConstants.CROSS_GAP_S), in ticks.
var cross_gap: int = 0
## Story 1.6 D1: the push that begins an edging or crossing (WardenConstants.PUSH_TO_CROSS_S): the
## move begins on the tick after this many ticks of pushing in a row.
var push_to_cross: int = 0
## Sonlm's play of M1 of story 1.6: an edging's sidestep onto its beam line
## (WardenConstants.EDGE_SIDESTEP_S), in ticks.
var edge_sidestep: int = 0
## GDD Game Mechanics 1: a Grappler's warning (DeadConstants.GRAPPLER_WARNING_S), in ticks.
var grappler_warning: int = 0
## GDD Game Mechanics 1: a Diver's warning (DeadConstants.DIVER_WARNING_S), in ticks.
var diver_warning: int = 0
## GDD Game Mechanics 1: a nest's warning (DeadConstants.NEST_WARNING_S), in ticks.
var nest_warning: int = 0
## GD-71: a cry clip's length (DeadConstants.CRY_CLIP_S), in ticks: when a warning's rope starts.
var cry_clip: int = 0
## GDD Game Mechanics 1: a Diver's second shriek this long after its first
## (DeadConstants.DIVER_SECOND_SHRIEK_S), in ticks.
var diver_second_shriek: int = 0
## GDD Game Mechanics 1: the quiet after a nest's first sob (DeadConstants.NEST_FIRST_GAP_S), in ticks.
var nest_first_gap: int = 0
## GDD Game Mechanics 1, GD-57: the least time between two warnings' starts
## (WaveConstants.WARNING_GAP_S), in ticks.
var warning_gap: int = 0
## GD-39: the ally's call this long into a warning (AllyConstants.CALL_AFTER_S), in ticks.
var ally_call: int = 0
## GD-39: from wave 4, the mark this long into a warning (AllyConstants.LATE_CALL_AFTER_S), in ticks.
var ally_late_call: int = 0
## GDD Game Mechanics 8: how long a line that is due may wait before it is dropped
## (AllyConstants.DROP_AFTER_S), in ticks.
var ally_drop: int = 0
## UX-26: the least time a caption shows (AllyConstants.CAPTION_MIN_S), in ticks.
var caption_min: int = 0
## EXPERIENCE.md, caption-line: the gap after a caption (AllyConstants.CAPTION_GAP_S), in ticks.
var caption_gap: int = 0

## Story 3.0: a Grappler's haul and its two crossings, a footfall's gap; the trapdoor's two holds; a hammer blow.
var grappler_haul: int = 0
var grappler_edge: int = 0
var grappler_gap: int = 0
var dead_step: int = 0
var build_trapdoor: int = 0
var haul_trapdoor: int = 0
var strike: int = 0


func _init() -> void:
	strip_plank = of(SpanConstants.STRIP_PLANK_S)
	strip_rail = of(SpanConstants.STRIP_RAIL_S)
	relay_plank = of(SpanConstants.RELAY_PLANK_S)
	press_once_grace = of(HandConstants.PRESS_ONCE_GRACE_S)
	groan = of(SpanConstants.GROAN_S)
	climb_back = of(WardenConstants.CLIMB_BACK_S)
	edge = of(WardenConstants.EDGE_S)
	cross_gap = of(WardenConstants.CROSS_GAP_S)
	push_to_cross = of(WardenConstants.PUSH_TO_CROSS_S)
	edge_sidestep = of(WardenConstants.EDGE_SIDESTEP_S)
	grappler_warning = of(DeadConstants.GRAPPLER_WARNING_S)
	diver_warning = of(DeadConstants.DIVER_WARNING_S)
	nest_warning = of(DeadConstants.NEST_WARNING_S)
	cry_clip = of(DeadConstants.CRY_CLIP_S)
	diver_second_shriek = of(DeadConstants.DIVER_SECOND_SHRIEK_S)
	nest_first_gap = of(DeadConstants.NEST_FIRST_GAP_S)
	warning_gap = of(WaveConstants.WARNING_GAP_S)
	ally_call = of(AllyConstants.CALL_AFTER_S)
	ally_late_call = of(AllyConstants.LATE_CALL_AFTER_S)
	ally_drop = of(AllyConstants.DROP_AFTER_S)
	caption_min = of(AllyConstants.CAPTION_MIN_S)
	caption_gap = of(AllyConstants.CAPTION_GAP_S)
	grappler_haul = of(DeadConstants.GRAPPLER_HAUL_S)
	grappler_edge = of(DeadConstants.GRAPPLER_EDGE_S)
	grappler_gap = of(DeadConstants.GRAPPLER_GAP_S)
	dead_step = of(DeadConstants.STEP_EVERY_S)
	build_trapdoor = of(SpanConstants.BUILD_TRAPDOOR_S)
	haul_trapdoor = of(SpanConstants.HAUL_TRAPDOOR_S)
	strike = of(HandConstants.STRIKE_S)


## Whole ticks for a time in seconds, rounded to the nearest tick.
static func of(seconds: float) -> int:
	return roundi(seconds * TICKS_PER_SECOND)
