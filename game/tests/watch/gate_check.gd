## Test help: the per-tick check of the warnings' gate (story 2.5 AC 7; D15), for the bot nights and
## for the crowded timetables of test_waves.gd. Not a test file: it has no `_test_` function.
##
## One of these follows one night. It is handed the night's warnings in the order they come due,
## worked out here with this file's own arithmetic from the def (never by calling WaveRules), and
## then, tick by tick, plain values: what started, what was held, how many are in their warning. So
## a test can hand it wrong values and see each line fail. Hand it every tick of the night in turn:
## the `late:` line reads the count of the tick before (code review of story 2.5).
##
## Spec values written out (GDD Game Mechanics 1; GD-57; GD-19): two warnings start 1.5 s apart or
## more (90 ticks at 60 a second); four cries at most; a section is 5 m long, and a cry's place
## along the span is its section's middle, or its pier's end of the span.
class_name GateCheck
extends RefCounted

const GAP_TICKS: int = 90
const SLOTS: int = 4
const TICKS_PER_SECOND: float = 60.0
const SECTION_M: float = 5.0
## Story 3.0: the section of a due Grappler whose rail the night picks as it starts: any place is right.
const ANYWHERE: int = -1

## Every warning of the night in the order they come due, each [due tick, kind, section, side,
## along], with a field its kind does not use at rest (as the sim's events carry it).
var _due: Array[Array] = []
## How many warnings have started so far.
var _started: int = 0
## The tick of the last start; -1 before the first.
var _last_start: int = -1
## How many were in their warning once the last tick handed in had run: with fewer than SLOTS, a
## slot was free when the gate ran on the tick after it. 0 before the first tick.
var _in_warning_before: int = 0


func _init(due: Array[Array]) -> void:
	_due = due


## The due list of `def`: its StartState's warnings, then its timetable's, in the order they come
## due (the earlier tick first; on one tick, list order). Wave n's clock starts on (n - 1) times
## the wave's length; a time in seconds is the nearest tick.
static func due_of(def: NightDef) -> Array[Array]:
	var listed: Array[Array] = []
	for entry: WarningStart in def.start.warnings:
		if entry.rolled:
			listed.append([entry.tick, entry.kind, ANYWHERE, NightTypes.Side.LEFT, 0.0])
			continue
		listed.append([entry.tick] + _place(entry.kind, entry.section, entry.side, entry.pier, def.section_count))
	for entry: TimetableEntry in def.timetable:
		var tick: int = (entry.wave - 1) * roundi(def.wave_s * TICKS_PER_SECOND) + roundi(entry.at_s * TICKS_PER_SECOND)
		if entry.rolled:
			listed.append([tick, entry.kind, ANYWHERE, NightTypes.Side.LEFT, 0.0])
			continue
		listed.append([tick] + _place(entry.kind, entry.section, entry.side, entry.pier, def.section_count))
	# A stable sort by due tick (Array.sort_custom() does not keep the order of equals).
	var ordered: Array[Array] = []
	for entry: Array in listed:
		var at: int = ordered.size()
		while at > 0 and (ordered[at - 1][0] as int) > (entry[0] as int):
			at -= 1
		ordered.insert(at, entry)
	return ordered


## [kind, section, side, along] as an event of that warning carries them: a nest has section 0, the
## left side and its pier's end of the span; a Diver the left side; the others their rail.
static func _place(kind: int, section: int, side: int, pier: int, sections: int) -> Array:
	if kind == NightTypes.DeadKind.NEST:
		return [kind, 0, NightTypes.Side.LEFT, 0.0 if pier == NightTypes.Pier.FAR else sections * SECTION_M]
	var along: float = (section - 0.5) * SECTION_M
	if kind == NightTypes.DeadKind.DIVER:
		return [kind, section, NightTypes.Side.LEFT, along]
	return [kind, section, side, along]


## [kind, section, side, along] of a WARNING_STARTED or a WARNING_HELD.
static func facts(event: NightEvent) -> Array:
	return [event.dead_kind, event.section, event.side, event.along]


## The facts of every event of `kind` among `events`, in order.
static func facts_of(events: Array[NightEvent], kind: NightEvent.Kind) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == kind:
			out.append(facts(event))
	return out


## How many of `sim`'s dead are in their warning: what problems() takes as `in_warning`, counted the
## same way by every caller.
static func count_in_warning(sim: NightSim) -> int:
	var count: int = 0
	for one: DeadState in sim.dead:
		if one.phase == DeadState.Phase.WARNING:
			count += 1
	return count


## How many warnings have started so far.
func started() -> int:
	return _started


## How many warnings the night has in all.
func due_count() -> int:
	return _due.size()


## What is wrong on `tick`, one line each; empty when nothing is. `starts` and `holds` are the
## facts of that tick's WARNING_STARTED and WARNING_HELD events, in order; `in_warning` is how many
## of the dead are in their warning once the tick has run (count_in_warning()).
func problems(tick: int, starts: Array[Array], holds: Array[Array], in_warning: int) -> PackedStringArray:
	var out: PackedStringArray = []
	# The entries that started on the very tick they were due: they are the ones not held.
	var on_time: Array[int] = []
	for start: Array in starts:
		if _last_start >= 0 and tick - _last_start < GAP_TICKS:
			out.append("gap: a warning started on tick %d, %d ticks after the one before (%d or more)"
					% [tick, tick - _last_start, GAP_TICKS])
		_last_start = tick
		if _started >= _due.size():
			out.append("order: a warning started on tick %d that no entry asked for: %s" % [tick, start])
		else:
			var entry: Array = _due[_started]
			if not _same(start, entry.slice(1)):
				out.append("order: start %d of the night, on tick %d, is %s; the entry next due is %s"
						% [_started + 1, tick, start, entry.slice(1)])
			if tick < (entry[0] as int):
				out.append("early: start %d of the night came on tick %d, before it was due on %d"
						% [_started + 1, tick, entry[0]])
			if tick == (entry[0] as int):
				on_time.append(_started)
		_started += 1
	if in_warning > SLOTS:
		out.append("limit: %d of the dead are in their warning on tick %d (%d at most)" % [in_warning, tick, SLOTS])
	# AC 3: a waiting warning starts as soon as it can. The entry next due is due by now, the gap
	# since the last start is over and a slot was free when this tick began: it starts on this tick.
	# (After a start on this tick the gap has only begun, so this never speaks of a tick with one.)
	if _started < _due.size() and (_due[_started][0] as int) <= tick \
			and (_last_start < 0 or tick - _last_start >= GAP_TICKS) and _in_warning_before < SLOTS:
		out.append("late: nothing started on tick %d; the entry due on %d could: the last start was on %d and %d were in their warning"
				% [tick, _due[_started][0], _last_start, _in_warning_before])
	_in_warning_before = in_warning
	var want: Array[Array] = []
	for i: int in _due.size():
		if (_due[i][0] as int) == tick and not on_time.has(i):
			want.append(_due[i].slice(1))
	var same: bool = holds.size() == want.size()
	for i: int in mini(holds.size(), want.size()):
		same = same and _same(holds[i], want[i])
	if not same:
		out.append("held: WARNING_HELD on tick %d for %s; the entries due on it that did not start on it are %s"
				% [tick, holds, want])
	return out


## True when two [kind, section, side, along] are the same warning's.
static func _same(a: Array, b: Array) -> bool:
	if a.size() == 4 and b.size() == 4 and b[1] == ANYWHERE:
		return a[0] == b[0]
	return a.size() == 4 and b.size() == 4 and a[0] == b[0] and a[1] == b[1] and a[2] == b[2] \
			and is_equal_approx(a[3] as float, b[3] as float)
