## Test help: the per-tick check of the ally's calls (story 2.6 AC 9; D21), for the bot nights and for
## the seeded nights of test_ally.gd. Not a test file: it has no `_test_` function.
##
## One of these follows one night. It is told whether the night has the ally, the wave's length in
## ticks and the span's sections, and then, tick by tick, plain values: the warnings that started,
## the lines the ally began and dropped, where the warden stands and looks, and whether the cue mode
## is Everywhere. Everything is worked out here with this file's own arithmetic, never by calling
## AllyRules, LookRules or WaveRules, so a test can hand it wrong values and see each line fail.
## Hand it every tick of the night in turn.
##
## Spec values written out (GDD Game Mechanics 8; GD-39, GD-74; UX-26; EXPERIENCE.md): the call 2 s
## into a warning (120 ticks) in waves 1 to 3 and in Everywhere; from wave 4 the mark is 4 s in (240)
## and a call is due only if the warden is not facing the cry then (within 45 degrees flat, or within
## 1.5 m flat); a call starts within 4 s (240) of when it is due or is dropped on that 240th tick; a
## caption stays for its line and at least 2 s, with 0.3 s (18 ticks) before the next line: 138 ticks
## from a short line's start to the next, 198 after the lesson's opening line. A section is 5 m long,
## a rail 2.5 m from the centre line, a pier's centre 2 m beyond its end of the span.
class_name AllyCheck
extends RefCounted

const CALL_TICKS: int = 120
const LATE_TICKS: int = 240
const DROP_TICKS: int = 240
const LAST_WAVE_OF_EVERY_CALL: int = 3
const FACING_DEG: float = 45.0
const FACING_NEAR_M: float = 1.5
const SECTION_M: float = 5.0
const RAIL_X_M: float = 2.5
const PIER_BEYOND_M: float = 2.0
## Level (below 0, above 1, inside 2) -> the line that calls it.
const LINE_OF_LEVEL: Dictionary[int, StringName] = {0: &"ally_below", 1: &"ally_above", 2: &"ally_inside"}
## Line -> the ticks from its start to the earliest start of the next line: its caption (its own
## length, at least 120) and 18 more.
const BUSY_TICKS: Dictionary[StringName, int] = {&"ally_below": 138, &"ally_above": 138, &"ally_inside": 138,
		&"lesson_open": 198, &"lesson_yes": 138, &"lesson_again": 138}

## A warning's record: [the tick it started, its level, its cry's place, the tick its call came due
## (-1: not due), what became of the call ("" yet, "called", "dropped", "missing")].
const START: int = 0
const LEVEL: int = 1
const PLACE: int = 2
const DUE: int = 3
const OUTCOME: int = 4

var _ally_calls: bool = false
var _wave_ticks: int = 0
## dead id -> its record.
var _warnings: Dictionary[int, Array] = {}
## The tick the ally last began a line, and the line; -1 before the first.
var _last_call: int = -1
var _last_line: StringName = &""
var _called: int = 0
var _dropped: int = 0
var _faced: int = 0
var _judged: int = 0


## `ally_calls`: whether the night's warnings are called at all. `wave_ticks`: a wave's length in
## ticks, 0 for a night with no waves (every warning is then wave 1's).
func _init(ally_calls: bool, wave_ticks: int) -> void:
	_ally_calls = ally_calls
	_wave_ticks = wave_ticks


## The flat place of the cry of a warning as its WARNING_STARTED carries it, on a span of `sections`
## sections: below, its rail's edge at the section's middle; above, the deck's middle; inside, the
## pier's centre, 2 m beyond its end of the span. World axes: z is the metres from the far pier less
## the span's length, the left rail is at -x.
static func place_of(level: int, side: int, along: float, sections: int) -> Vector3:
	var length: float = sections * SECTION_M
	if level == 2:
		return Vector3(0.0, 0.0, -length - PIER_BEYOND_M if along == 0.0 else PIER_BEYOND_M)
	if level == 1:
		return Vector3(0.0, 0.0, along - length)
	return Vector3(-RAIL_X_M if side == NightTypes.Side.LEFT else RAIL_X_M, 0.0, along - length)


## [dead id, level, place] of every WARNING_STARTED among `events`, in order.
static func starts_of(events: Array[NightEvent], sections: int) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.WARNING_STARTED:
			out.append([event.dead_id, event.level, place_of(event.level, event.side, event.along, sections)])
	return out


## [line, dead id] of every event of `kind` (ALLY_CALLED or ALLY_CALL_DROPPED) among `events`.
static func lines_of(events: Array[NightEvent], kind: NightEvent.Kind) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == kind:
			out.append([event.id, event.dead_id])
	return out


## Whether feet at `feet` with the view turned to `yaw` face `place`, flat: within 1.5 m, or within
## 45 degrees of the view (yaw 0 looks along -z, positive turns left, toward -x).
static func faces(feet: Vector3, yaw: float, place: Vector3) -> bool:
	var to: Vector2 = Vector2(place.x - feet.x, place.z - feet.z)
	if to.length() < FACING_NEAR_M:
		return true
	var view: Vector2 = Vector2(-sin(yaw), -cos(yaw))
	return rad_to_deg(absf(view.angle_to(to))) <= FACING_DEG + 0.0005


## How many warnings' calls began, how many were dropped, how many warnings were judged at their 4 s
## mark, and how many of those were faced (and so owed no call).
func called() -> int:
	return _called


func dropped() -> int:
	return _dropped


func judged() -> int:
	return _judged


func faced() -> int:
	return _faced


## What is wrong on `tick`, one line each; empty when nothing is. `starts` are that tick's
## WARNING_STARTED as [dead id, level, place]; `calls` and `drops` its ALLY_CALLED and
## ALLY_CALL_DROPPED as [line, dead id] (0 for a line with no warning); `feet` and `yaw` where the
## warden stands and looks on that tick; `everywhere` whether the cue mode is Everywhere on it.
func problems(tick: int, starts: Array[Array], calls: Array[Array], drops: Array[Array], feet: Vector3, yaw: float,
		everywhere: bool) -> PackedStringArray:
	var out: PackedStringArray = []
	for start: Array in starts:
		_warnings[start[0] as int] = [tick, start[1], start[2], -1, ""]
	# The two marks, on each warning's own count from its start.
	for id: int in _warnings:
		var record: Array = _warnings[id]
		var run: int = tick - (record[START] as int)
		if not _ally_calls:
			continue
		if run == CALL_TICKS and (everywhere or _wave_of(record[START]) <= LAST_WAVE_OF_EVERY_CALL):
			record[DUE] = tick
		elif run == LATE_TICKS and (record[DUE] as int) < 0:
			_judged += 1
			if faces(feet, yaw, record[PLACE]):
				_faced += 1
			else:
				record[DUE] = tick
	for one: Array in calls:
		var line: StringName = one[0]
		if not BUSY_TICKS.has(line):
			out.append("line: the ally began '%s' on tick %d, which is no line of the six" % [line, tick])
		if _last_call >= 0 and tick - _last_call < (BUSY_TICKS.get(_last_line, 138) as int):
			out.append("overlap: '%s' began on tick %d, %d ticks after '%s' began (%d or more)"
					% [line, tick, tick - _last_call, _last_line, BUSY_TICKS.get(_last_line, 138)])
		_last_call = tick
		_last_line = line
		if (one[1] as int) != 0:
			out.append_array(_outcome(tick, one, "called"))
	for drop: Array in drops:
		if _last_call < 0 or tick >= _last_call + (BUSY_TICKS.get(_last_line, 138) as int):
			out.append("free: '%s' was dropped on tick %d, when the ally was free to say it" % [drop[0], tick])
		if (drop[1] as int) != 0:
			out.append_array(_outcome(tick, drop, "dropped"))
	# By the end of the 240th tick after it came due, a call has begun or has been dropped.
	for id: int in _warnings:
		var record: Array = _warnings[id]
		if (record[DUE] as int) >= 0 and (record[OUTCOME] as String) == "" and tick >= (record[DUE] as int) + DROP_TICKS:
			record[OUTCOME] = "missing"
			out.append("missing: the call of dead %d, due on tick %d, was neither begun nor dropped by tick %d"
					% [id, record[DUE], tick])
	return out


## One ALLY_CALLED or ALLY_CALL_DROPPED that names a warning, held against that warning's record.
func _outcome(tick: int, entry: Array, what: String) -> PackedStringArray:
	var out: PackedStringArray = []
	var id: int = entry[1]
	if not _warnings.has(id):
		out.append("unknown: '%s' %s on tick %d for dead %d, whose warning has not started" % [entry[0], what, tick, id])
		return out
	var record: Array = _warnings[id]
	if entry[0] != LINE_OF_LEVEL.get(record[LEVEL], &""):
		out.append("level: '%s' %s on tick %d for dead %d, whose level's line is '%s'"
				% [entry[0], what, tick, id, LINE_OF_LEVEL.get(record[LEVEL], &"")])
	if (record[OUTCOME] as String) != "":
		out.append("twice: '%s' %s on tick %d for dead %d, whose call was already %s" % [entry[0], what, tick, id, record[OUTCOME]])
		return out
	# A call that begins later than the 240th tick after it was due is caught before it comes: on
	# that tick its warning's call is "missing", and the late call is then a second one ("twice").
	var due: int = record[DUE]
	if due < 0:
		out.append("unasked: '%s' %s on tick %d for dead %d, whose call is not due (%s)" % [entry[0], what, tick, id,
				"the night has no ally" if not _ally_calls else "it started on tick %d" % record[START]])
	elif what == "dropped" and tick != due + DROP_TICKS:
		out.append("when: the call of dead %d was dropped on tick %d; it was due on %d and is dropped on %d"
				% [id, tick, due, due + DROP_TICKS])
	record[OUTCOME] = what
	if what == "called":
		_called += 1
	else:
		_dropped += 1
	return out


## The wave a tick belongs to: 1 for the first; 1 for every tick of a night with no waves.
func _wave_of(tick: int) -> int:
	if _wave_ticks < 1:
		return 1
	@warning_ignore("integer_division")
	return tick / _wave_ticks + 1
