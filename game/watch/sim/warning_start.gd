## One warning that is to start (story 2.2 D7; R10): its kind, its place and the tick it is due on.
## A StartState places them for a test or a show-me setup, and since story 2.5 each timetable entry
## becomes one when the sim is built. Both start through the one gate (WaveRules.tick(), story 2.5
## D1): on the due tick if 1.5 s have passed since the last warning started and a cry slot is free,
## else as soon as both hold.
##
## A place has three facts and each kind uses its own: a Grappler a section and a side (its rail),
## a Diver a section (over its deck), a nest a pier, the one who keeps coming back a section and a
## side as a Grappler (story 2.4 D1). A field its kind does not use is ignored, whatever it holds.
## The level is never given: it is the kind's own (DeadRules.level_of()), so no entry can ask for a
## kind at another level (FR13).
class_name WarningStart
extends RefCounted

var kind: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
## 1 to n, for a Grappler, a Diver and the returner. Any section, the last too: "every section but the last" is
## a rule for the lesson, the round and the night's dead, not for a setup.
var section: int = 0
## The rail, for a Grappler and the returner.
var side: NightTypes.Side = NightTypes.Side.LEFT
## For a nest.
var pier: NightTypes.Pier = NightTypes.Pier.FAR
## The tick the warning is due on, 0 or later. It starts on that tick only if the gate allows
## (story 2.5 D1); a warning that waits keeps this tick, and starts whole when it can.
var tick: int = 0
## Story 2.4 D6: the warning sounds its first cry and nothing after it, as stories 2.2 and 2.3 built
## one; its length and its slot are unchanged. For tests and for the show-me setups that were timed
## around single cries (cry_turn, cry_rooms, cry_distance). A timetable entry never has it.
var first_cry_only: bool = false
## Story 3.0: the sim picks the rail as the warning starts (GrapplerRules.pick_rail()); `section` is 0 until then.
## Only for a Grappler.
var rolled: bool = false
## Story 2.7 D8: the lesson's hold on the warning's cue: NONE (a night's), HELD or REVEALED. For tests
## and show-me setups until story 2.9's lesson rules set it. A timetable entry never has it.
var lesson_cue: NightTypes.LessonCue = NightTypes.LessonCue.NONE


## A Grappler under the `side` rail of `section`, due on `tick`.
static func grappler(at_section: int, at_side: NightTypes.Side, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.GRAPPLER
	entry.section = at_section
	entry.side = at_side
	entry.tick = on_tick
	return entry


## Story 3.0: a Grappler due on `on_tick`, under a rail the sim picks as its warning starts.
static func grappler_anywhere(on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.tick = on_tick
	entry.rolled = true
	return entry


## A Diver over the deck of `section`, due on `tick`.
static func diver(at_section: int, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.DIVER
	entry.section = at_section
	entry.tick = on_tick
	return entry


## The one who keeps coming back under the `side` rail of `section`, due on `tick` (story 2.4 D1).
static func returner(at_section: int, at_side: NightTypes.Side, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.RETURNER
	entry.section = at_section
	entry.side = at_side
	entry.tick = on_tick
	return entry


## A nest in `pier`, due on `tick`.
static func nest(in_pier: NightTypes.Pier, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.NEST
	entry.pier = in_pier
	entry.tick = on_tick
	return entry


## Sets first_cry_only and hands this same entry back, so a setup can write
## `WarningStart.diver(1, tick).with_first_cry_only()` (story 2.4 D6).
func with_first_cry_only() -> WarningStart:
	first_cry_only = true
	return self


## Sets lesson_cue and hands this same entry back, as with_first_cry_only() does (story 2.7 D8). A
## value that is no LessonCue makes the entry a bad one (DeadRules.start_problem()).
func with_lesson_cue(state: NightTypes.LessonCue) -> WarningStart:
	lesson_cue = state
	return self


## For NightSim.checksum(): every fact, in a fixed order.
func values() -> Array:
	return [kind, section, side, pier, tick, first_cry_only, lesson_cue, rolled]
