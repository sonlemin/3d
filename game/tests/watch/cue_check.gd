## Test help, not a test file (it has no `_test_` function): the per-tick check of the warnings' cues
## and of the flame's lean (story 2.7 AC 7, D22), as GateCheck and AllyCheck are the gate's and the
## ally's. It follows a night by its events (WARNING_STARTED, WARNING_ENDED) and plain values, with its
## own numbers and its own table written out, and never asks CueRules or LightRules: what those two
## answered is handed in and held against it. It covers a night's warnings, which have no lesson state;
## test_bot_nights.gd checks that no bot path has one, and test_cues.gd holds the states themselves.
##
## What is lit, in its own words: 4 m flat or less from the feet of a warden who carries a lantern, or
## anywhere from the last 5 m of the span toward the town. A cry's point: below, the deck's edge (2.5 m
## off the centre line) beside the middle of its section; above, the deck's middle; inside, the span's
## end at that pier.
class_name CueCheck
extends RefCounted

const REACH_M: float = 4.0
## A tenth of a millimetre on the reach, as the rule has it: places are single-precision numbers.
const REACH_SLACK_M: float = 0.0001
const SECTION_M: float = 5.0
const RAIL_X_M: float = 2.5
## The kind of the dead (GRAPPLER 0, DIVER 1, NEST 2, RETURNER 3) -> its cue.
const CUE_OF_KIND: Dictionary[int, StringName] = {0: &"ropes_shake", 1: &"fog_swirls", 2: &"dust_falls", 3: &"ropes_sway"}
## The cue mode (In the light 0, Everywhere 1, Ears only 2) -> how a pointer is drawn [lit, dark].
const DRAWN: Dictionary[int, Array] = {0: ["SHOWN", "HIDDEN"], 1: ["SELF_LIT", "SELF_LIT"], 2: ["HIDDEN", "HIDDEN"]}
const EVERYWHERE: int = 1
const EARS_ONLY: int = 2

## A running warning's record: [the tick it started, its kind, its point, its place].
const START: int = 0
const KIND: int = 1
const POINT: int = 2
const PLACE: int = 3

var _carried: bool = false
var _sections: int = 0
## dead id -> its record, in the order they started.
var _running: Dictionary[int, Array] = {}
## How many cues, one for each warning and tick, were shown, self-lit and hidden, by its own reckoning;
## and on how many ticks the flame had a target.
var _shown: int = 0
var _self_lit: int = 0
var _hidden: int = 0
var _leaned: int = 0


## `carried`: whether the warden has a lantern; `sections`: how long the span is.
func _init(carried: bool, sections: int) -> void:
	_carried = carried
	_sections = sections


func shown() -> int:
	return _shown


func self_lit() -> int:
	return _self_lit


func hidden() -> int:
	return _hidden


func leaned() -> int:
	return _leaned


## [dead id, kind, point, place] of every WARNING_STARTED among `events`, on a span of `sections` sections.
static func starts_of(events: Array[NightEvent], sections: int) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.WARNING_STARTED:
			out.append([event.dead_id, event.dead_kind, point_of(event.level, event.side, event.along, sections), place_of(event)])
	return out


## Where a warning's cue is to be drawn: [section, side, pier], as its event says it. The event names no
## pier: a cry from inside (level 2) at along 0 is the far pier's (0), any other the town's (1).
static func place_of(event: NightEvent) -> Array:
	return [event.section, int(event.side), 1 if event.level == 2 and event.along > 0.0 else 0]


## The dead id of every WARNING_ENDED among `events`.
static func ends_of(events: Array[NightEvent]) -> Array[int]:
	var out: Array[int] = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.WARNING_ENDED:
			out.append(event.dead_id)
	return out


## [dead id, cue id, "SHOWN" or "SELF_LIT", run, [section, side, pier]] of each pointer, in order.
static func facts_of(pointers: Array[CuePointer]) -> Array[Array]:
	var out: Array[Array] = []
	for one: CuePointer in pointers:
		out.append([one.dead_id, one.cue, NightTypes.CueShow.find_key(one.show), one.run, [one.section, int(one.side), int(one.pier)]])
	return out


## Where a cry at `level` (below 0, above 1, inside 2) is judged lit: z is the metres from the far pier
## less the span's length; the left rail is at -x.
static func point_of(level: int, side: int, along: float, sections: int) -> Vector3:
	var x: float = 0.0
	if level == 0:
		x = -RAIL_X_M if side == NightTypes.Side.LEFT else RAIL_X_M
	return Vector3(x, 0.0, along - sections * SECTION_M)


## What is wrong on `tick`, one line each; empty when nothing is. `starts` and `ends` are that tick's
## warnings begun and over (starts_of(), ends_of()); `pointers` what the rule listed after it
## (facts_of()); `target` the dead id the flame leans to, 0 for none; `feet` and `mode` where the warden
## stands and the cue mode after the tick.
func problems(tick: int, starts: Array[Array], ends: Array[int], pointers: Array[Array], target: int, feet: Vector3,
		mode: int) -> PackedStringArray:
	var out: PackedStringArray = []
	for start: Array in starts:
		_running[start[0] as int] = [tick, start[1], start[2], start[3]]
	for id: int in ends:
		_running.erase(id)
	var listed: Dictionary[int, Array] = {}
	for pointer: Array in pointers:
		var id: int = pointer[0]
		if not _running.has(id):
			out.append("stale: a cue of dead %d on tick %d, whose warning is not running" % [id, tick])
		elif listed.has(id):
			out.append("extra: a second cue of dead %d on tick %d" % [id, tick])
		listed[id] = pointer
	# In the order the warnings started (both dictionaries keep the order their keys came in).
	var started: Array[int] = _running.keys().filter(func(id: int) -> bool: return listed.has(id))
	if listed.keys().filter(func(id: int) -> bool: return _running.has(id)) != started:
		out.append("order: the cues on tick %d are listed as %s; their warnings started as %s" % [tick, listed.keys(), started])
	for id: int in _running:
		var record: Array = _running[id]
		var want: String = DRAWN[mode][0 if _is_lit(record[POINT], feet) else 1]
		match want:
			"SHOWN":
				_shown += 1
			"SELF_LIT":
				_self_lit += 1
			"HIDDEN":
				_hidden += 1
		if want == "HIDDEN":
			if listed.has(id):
				out.append("extra: %s of dead %d is listed on tick %d, and is hidden there" % [listed[id][1], id, tick])
			continue
		if not listed.has(id):
			out.append("missing: %s of dead %d is not listed on tick %d, and is %s there" % [CUE_OF_KIND[record[KIND]], id, tick, want])
			continue
		var got: Array = listed[id]
		if got[1] != CUE_OF_KIND[record[KIND]] or got[2] != want or got[3] != tick - (record[START] as int) or got[4] != record[PLACE]:
			out.append("wrong: dead %d on tick %d is listed as %s; it is [%s, %s, %d, %s]" % [id, tick, got.slice(1), CUE_OF_KIND[record[KIND]],
					want, tick - (record[START] as int), record[PLACE]])
	out.append_array(_lean_problems(tick, target, feet, mode))
	return out


## The lean's half of problems().
func _lean_problems(tick: int, target: int, feet: Vector3, mode: int) -> PackedStringArray:
	var out: PackedStringArray = []
	if target != 0:
		_leaned += 1
		if not _carried:
			out.append("no_lantern: the flame leans to dead %d on tick %d, and there is no lantern" % [target, tick])
			return out
		if not _may_lean_to(target, feet, mode):
			out.append("lean: the flame leans to dead %d on tick %d, which is not sounding within its reach in cue mode %d"
					% [target, tick, mode])
			return out
	if not _carried:
		return out
	var held: float = _off(_running[target][POINT], feet) if target != 0 else INF
	for id: int in _running:
		if id == target or not _may_lean_to(id, feet, mode):
			continue
		var off: float = _off(_running[id][POINT], feet)
		if off < held or (off == held and id < target):
			out.append("nearer: the flame leans to dead %d on tick %d, and dead %d is nearer (or as near, and came first)" % [target, tick, id])
			break
	return out


## Whether the flame may lean to `id`: its warning runs, and it is in the lantern's own light, or
## anywhere in Everywhere; never in Ears only.
func _may_lean_to(id: int, feet: Vector3, mode: int) -> bool:
	if not _running.has(id) or mode == EARS_ONLY:
		return false
	return mode == EVERYWHERE or _in_reach(_running[id][POINT], feet)


func _is_lit(point: Vector3, feet: Vector3) -> bool:
	return (_carried and _in_reach(point, feet)) or point.z >= -SECTION_M


static func _in_reach(point: Vector3, feet: Vector3) -> bool:
	return _off(point, feet) <= (REACH_M + REACH_SLACK_M) * (REACH_M + REACH_SLACK_M)


## The squared flat distance, in square metres.
static func _off(point: Vector3, feet: Vector3) -> float:
	return (point.x - feet.x) * (point.x - feet.x) + (point.z - feet.z) * (point.z - feet.z)
