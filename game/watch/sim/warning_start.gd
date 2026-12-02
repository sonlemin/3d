## One of the dead placed in its warning phase by a StartState (story 2.2 D7; R10): its kind, its
## place and the tick its warning starts on. Until the timetable (story 2.5) this is the only way a
## warning starts; a show-me setup and a test build theirs from these.
##
## A place has three facts and each kind uses its own: a Grappler a section and a side (its rail),
## a Diver a section (over its deck), a nest a pier. A field its kind does not use is ignored,
## whatever it holds. The level is never given: it is the kind's own (DeadRules.level_of()), so no
## entry can ask for a kind at another level (FR13).
class_name WarningStart
extends RefCounted

var kind: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
## 1 to n, for a Grappler and a Diver. Any section, the last too: "every section but the last" is
## a rule for the lesson, the round and the night's dead, not for a setup.
var section: int = 0
## The rail, for a Grappler.
var side: NightTypes.Side = NightTypes.Side.LEFT
## For a nest.
var pier: NightTypes.Pier = NightTypes.Pier.FAR
## The tick the warning starts on, 0 or later.
var tick: int = 0


## A Grappler under the `side` rail of `section`, due on `tick`.
static func grappler(at_section: int, at_side: NightTypes.Side, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.GRAPPLER
	entry.section = at_section
	entry.side = at_side
	entry.tick = on_tick
	return entry


## A Diver over the deck of `section`, due on `tick`.
static func diver(at_section: int, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.DIVER
	entry.section = at_section
	entry.tick = on_tick
	return entry


## A nest in `pier`, due on `tick`.
static func nest(in_pier: NightTypes.Pier, on_tick: int) -> WarningStart:
	var entry: WarningStart = WarningStart.new()
	entry.kind = NightTypes.DeadKind.NEST
	entry.pier = in_pier
	entry.tick = on_tick
	return entry


## For NightSim.checksum(): every fact, in a fixed order.
func values() -> Array:
	return [kind, section, side, pier, tick]
