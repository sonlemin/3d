## One warning of a night's timetable (story 2.5 D2; AD-9: plain data on the NightDef): the wave it
## belongs to, the second of that wave it is due on, its kind and its place. WaveRules.due_tick()
## turns the wave and the second into a tick, and when the sim is built each good entry becomes a
## WarningStart due on that tick: from then on it is the same thing as a StartState's warning.
##
## The place has three facts and each kind uses its own, as a WarningStart's does: a Grappler and
## the one who keeps coming back a section and a side (the rail), a Diver a section, a nest a pier.
## A field its kind does not use is ignored. There is no "first cry only" here: the timetable never
## asks for it (story 2.4 D6).
class_name TimetableEntry
extends RefCounted

## 1 for the night's first wave. Wave n's clock starts on (n - 1) times the def's wave length.
var wave: int = 1
## Seconds after that wave's first stroke, 0 or later and before the wave's lull (GD-23).
var at_s: float = 0.0
var kind: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
## 1 to n, for a Grappler, a Diver and the returner.
var section: int = 0
## The rail, for a Grappler and the returner.
var side: NightTypes.Side = NightTypes.Side.LEFT
## For a nest.
var pier: NightTypes.Pier = NightTypes.Pier.FAR
## Story 3.0: the sim picks the rail (WarningStart.rolled).
var rolled: bool = false


## A Grappler under the `at_side` rail of `at_section`, due `second` s into wave `in_wave`.
static func grappler(in_wave: int, second: float, at_section: int, at_side: NightTypes.Side) -> TimetableEntry:
	var entry: TimetableEntry = _at(in_wave, second, NightTypes.DeadKind.GRAPPLER)
	entry.section = at_section
	entry.side = at_side
	return entry


## Story 3.0: a Grappler under a rail the sim picks (WarningStart.rolled).
static func grappler_anywhere(in_wave: int, second: float) -> TimetableEntry:
	var entry: TimetableEntry = _at(in_wave, second, NightTypes.DeadKind.GRAPPLER)
	entry.rolled = true
	return entry


## A Diver over the deck of `at_section`, due `second` s into wave `in_wave`.
static func diver(in_wave: int, second: float, at_section: int) -> TimetableEntry:
	var entry: TimetableEntry = _at(in_wave, second, NightTypes.DeadKind.DIVER)
	entry.section = at_section
	return entry


## A nest in `in_pier`, due `second` s into wave `in_wave`.
static func nest(in_wave: int, second: float, in_pier: NightTypes.Pier) -> TimetableEntry:
	var entry: TimetableEntry = _at(in_wave, second, NightTypes.DeadKind.NEST)
	entry.pier = in_pier
	return entry


## The one who keeps coming back under the `at_side` rail of `at_section`, due `second` s into wave
## `in_wave` (the timetable's R).
static func returner(in_wave: int, second: float, at_section: int, at_side: NightTypes.Side) -> TimetableEntry:
	var entry: TimetableEntry = _at(in_wave, second, NightTypes.DeadKind.RETURNER)
	entry.section = at_section
	entry.side = at_side
	return entry


## An entry of `of_kind` due `second` s into wave `in_wave`, its place still at rest.
static func _at(in_wave: int, second: float, of_kind: NightTypes.DeadKind) -> TimetableEntry:
	var entry: TimetableEntry = TimetableEntry.new()
	entry.wave = in_wave
	entry.at_s = second
	entry.kind = of_kind
	return entry
