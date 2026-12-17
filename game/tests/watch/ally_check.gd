## Test help: the per-tick check of the ally's calls (story 2.6 AC 9; D21), for the bot nights and for
## the seeded nights of test_ally.gd. Not a test file: it has no `_test_` function.
##
## One of these follows one night. It is told whether the night has the ally, the wave's length in
## ticks and the span's sections, and then, tick by tick, plain values: the warnings that started,
## the lines the ally began and dropped, where the warden stands and looks, and whether the cue mode
## is Everywhere. Everything is worked out here with this file's own arithmetic, never by calling
## AllyRules, LookRules or WaveRules, so a test can hand it wrong values and see each line fail.
## Hand it every tick of the night in turn. A night whose StartState has lines for the ally to say
## hands them in first (expect_lines()).
##
## It keeps its own queue (code review of story 2.6): each call from the tick it came due, in the
## order the rule queues them (the warnings in the order they started, then the StartState's lines
## due on that tick), so it can say when a line began later than it could (`late:`), out of turn
## (`order:`), or with nobody having asked for it (`unasked:`).
##
## Spec values written out (GDD Game Mechanics 8; GD-39, GD-74; UX-26; EXPERIENCE.md): the call 2 s
## into a warning (120 ticks) in waves 1 to 3 and in Everywhere; from wave 4 the mark is 4 s in (240)
## and a call is due only if the warden is not facing the cry then (within 45 degrees flat, or within
## 1.5 m flat); a call starts on the first tick from when it is due on which no line is being said,
## shown or followed by its gap, within 4 s (240), or is dropped on that 240th tick; a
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
## The float slack on "within 45 degrees", of a cosine: a place built at exactly that angle reads a
## last digit under cos 45 (the rule's own slack, written out: code review of story 2.6).
const FACING_COS_SLACK: float = 0.00001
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

## A line in the check's own queue: [the line, its warning's dead id (0: a line with no warning),
## the tick it came due, whether `late:` was already said of it].
const Q_LINE: int = 0
const Q_DEAD: int = 1
const Q_DUE: int = 2
const Q_TOLD: int = 3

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
## The lines that are due and have neither begun nor been dropped, first due first.
var _queue: Array[Array] = []
## The StartState's lines the night was built with, as [line, tick], in list order.
var _lines: Array[Array] = []
var _lines_said: int = 0
var _lines_dropped: int = 0


## `ally_calls`: whether the night's warnings are called at all. `wave_ticks`: a wave's length in
## ticks, 0 for a night with no waves (every warning is then wave 1's).
func _init(ally_calls: bool, wave_ticks: int) -> void:
	_ally_calls = ally_calls
	_wave_ticks = wave_ticks


## The lines the night's StartState has the ally say, as [line, tick] in list order: each must begin
## or be dropped once, and a line with no warning that is not among them is `unasked:`. Before the
## first tick.
func expect_lines(lines: Array[Array]) -> void:
	_lines = lines.duplicate(true)


## [line, tick] of every line of `start`, in list order: what expect_lines() takes.
static func lines_due_of(start: StartState) -> Array[Array]:
	var out: Array[Array] = []
	if start != null:
		for entry: AllyLineStart in start.lines:
			out.append([entry.line, entry.tick])
	return out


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


## Whether feet at `feet` with the view turned to `yaw` face `place`, flat: under 1.5 m from it
## (story 2.6 D4 reads GD-74's "within 1.5 m" so: exactly 1.5 m is not near), or within 45 degrees of
## the view, the angle itself counted (yaw 0 looks along -z, positive turns left, toward -x). The
## cosine of the angle between the view and the way to the place is held against cos 45 less the
## slack.
static func faces(feet: Vector3, yaw: float, place: Vector3) -> bool:
	var to: Vector2 = Vector2(place.x - feet.x, place.z - feet.z)
	if to.length() < FACING_NEAR_M:
		return true
	var view: Vector2 = Vector2(-sin(yaw), -cos(yaw))
	return view.dot(to.normalized()) >= cos(deg_to_rad(FACING_DEG)) - FACING_COS_SLACK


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


## How many of the lines handed to expect_lines() began, and how many were dropped.
func lines_said() -> int:
	return _lines_said


func lines_dropped() -> int:
	return _lines_dropped


## What is wrong on `tick`, one line each; empty when nothing is. `starts` are that tick's
## WARNING_STARTED as [dead id, level, place]; `calls` and `drops` its ALLY_CALLED and
## ALLY_CALL_DROPPED as [line, dead id] (0 for a line with no warning); `feet` and `yaw` where the
## warden stands and looks on that tick; `everywhere` whether the cue mode is Everywhere on it.
func problems(tick: int, starts: Array[Array], calls: Array[Array], drops: Array[Array], feet: Vector3, yaw: float,
		everywhere: bool) -> PackedStringArray:
	var out: PackedStringArray = []
	# Whether a line could begin on this tick: none was begun, or the last one's caption and gap are over.
	var was_free: bool = _last_call < 0 or tick >= _last_call + (BUSY_TICKS.get(_last_line, 138) as int)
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
			_queue.append([LINE_OF_LEVEL.get(record[LEVEL], &""), id, tick, false])
		elif run == LATE_TICKS and (record[DUE] as int) < 0:
			_judged += 1
			if faces(feet, yaw, record[PLACE]):
				_faced += 1
			else:
				record[DUE] = tick
				_queue.append([LINE_OF_LEVEL.get(record[LEVEL], &""), id, tick, false])
	# Then the StartState's lines due on this tick, in list order.
	for entry: Array in _lines:
		if (entry[1] as int) == tick:
			_queue.append([entry[0], 0, tick, false])
	for one: Array in calls:
		var line: StringName = one[0]
		if not BUSY_TICKS.has(line):
			out.append("line: the ally began '%s' on tick %d, which is no line of the six" % [line, tick])
		if _last_call >= 0 and tick - _last_call < (BUSY_TICKS.get(_last_line, 138) as int):
			out.append("overlap: '%s' began on tick %d, %d ticks after '%s' began (%d or more)"
					% [line, tick, tick - _last_call, _last_line, BUSY_TICKS.get(_last_line, 138)])
		_last_call = tick
		_last_line = line
		# First due, first said: the line that begins is the first in the check's queue.
		var at: int = _queued_at(one)
		if at > 0:
			out.append("order: '%s' began on tick %d before '%s', which came due earlier (on tick %d)"
					% [line, tick, _queue[0][Q_LINE], _queue[0][Q_DUE]])
		if at >= 0:
			_queue.remove_at(at)
		if (one[1] as int) != 0:
			out.append_array(_outcome(tick, one, "called"))
		elif at < 0:
			out.append("unasked: the ally began '%s' on tick %d, a line with no warning that nobody asked for" % [line, tick])
		else:
			_lines_said += 1
	for drop: Array in drops:
		if _last_call < 0 or tick >= _last_call + (BUSY_TICKS.get(_last_line, 138) as int):
			out.append("free: '%s' was dropped on tick %d, when the ally was free to say it" % [drop[0], tick])
		var at: int = _queued_at(drop)
		var due: int = _queue[at][Q_DUE] if at >= 0 else -1
		if at >= 0:
			_queue.remove_at(at)
		if (drop[1] as int) != 0:
			out.append_array(_outcome(tick, drop, "dropped"))
		elif at < 0:
			out.append("unasked: '%s' was dropped on tick %d, a line with no warning that nobody asked for" % [drop[0], tick])
		else:
			if tick != due + DROP_TICKS:
				out.append("when: the line '%s' was dropped on tick %d; it was due on %d and is dropped on %d"
						% [drop[0], tick, due, due + DROP_TICKS])
			_lines_dropped += 1
	# By the end of the 240th tick after it came due, a call has begun or has been dropped.
	for id: int in _warnings:
		var record: Array = _warnings[id]
		if (record[DUE] as int) >= 0 and (record[OUTCOME] as String) == "" and tick >= (record[DUE] as int) + DROP_TICKS:
			record[OUTCOME] = "missing"
			out.append("missing: the call of dead %d, due on tick %d, was neither begun nor dropped by tick %d"
					% [id, record[DUE], tick])
	# The same for a line with no warning; and what is missing waits no longer.
	var waiting: Array[Array] = []
	for queued: Array in _queue:
		if tick < (queued[Q_DUE] as int) + DROP_TICKS:
			waiting.append(queued)
		elif (queued[Q_DEAD] as int) == 0:
			out.append("missing: the line '%s', due on tick %d, was neither begun nor dropped by tick %d"
					% [queued[Q_LINE], queued[Q_DUE], tick])
	_queue = waiting
	# As soon as it can: the ally was free on this tick, a line was waiting, and none began. Said once
	# of a line.
	if was_free and calls.is_empty() and not _queue.is_empty() and not (_queue[0][Q_TOLD] as bool):
		_queue[0][Q_TOLD] = true
		out.append("late: '%s'%s, due on tick %d, did not begin on tick %d, when the ally was free and it was first in turn"
				% [_queue[0][Q_LINE], " for dead %d" % _queue[0][Q_DEAD] if (_queue[0][Q_DEAD] as int) != 0 else "",
				_queue[0][Q_DUE], tick])
	return out


## Where `entry` ([line, dead id] of an ALLY_CALLED or ALLY_CALL_DROPPED) is in the check's queue; -1
## when it is not there. A warning's call is found by its dead id (the line is `level:`'s to judge), a
## line with no warning by its name.
func _queued_at(entry: Array) -> int:
	for at: int in _queue.size():
		var queued: Array = _queue[at]
		if (entry[1] as int) != 0 and (queued[Q_DEAD] as int) == (entry[1] as int):
			return at
		if (entry[1] as int) == 0 and (queued[Q_DEAD] as int) == 0 and queued[Q_LINE] == entry[0]:
			return at
	return -1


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
