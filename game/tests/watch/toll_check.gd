## Test help, not a test file (it has no `_test_` function): the per-tick check of the toll and its tally
## (story 2.8 AC 5, D15), as GateCheck is the gate's. One of these follows one night. It is told how long
## the night's waves are and how many of them toll, writes down every stroke and tally that night owes with
## its own arithmetic (never by calling WaveRules), and is then handed plain values, tick by tick: what rang,
## what was chalked, and what WaveRules.tallies_at() answered. So a test can hand it wrong values and see
## each line fail. It is for a night whose tolls have room (six of 10 s waves do): what the sim does with one
## that has none is test_night_sim.gd's.
##
## Spec values written out (GDD Enemy Wave Design; GD-24): as wave n begins the town's bell rings n times, 1.5 s
## apart (90 ticks at 60 a second), the first on the wave's first tick; on the last the ally chalks one line,
## so the board then holds n.
class_name TollCheck
extends RefCounted

const GAP_TICKS: int = 90
## The sound every stroke carries: its row of the sound-and-cue table.
const SOUND: StringName = &"town_bell"

## The tick of every stroke the night owes -> its number in its toll, from 1.
var _stroke_on: Dictionary[int, int] = {}
## The tick of every tally the night owes -> how many the board holds from then on.
var _tally_on: Dictionary[int, int] = {}
## How many strokes and how many tallies have been handed in so far.
var _struck: int = 0
var _chalked: int = 0


## `wave_ticks`: how long a wave is; `tolled_waves`: how many of the night's waves toll, from the first.
func _init(wave_ticks: int, tolled_waves: int) -> void:
	for wave: int in range(1, tolled_waves + 1):
		var begins: int = (wave - 1) * wave_ticks
		for stroke: int in range(1, wave + 1):
			_stroke_on[begins + (stroke - 1) * GAP_TICKS] = stroke
		_tally_on[begins + (wave - 1) * GAP_TICKS] = wave


## [its place among `events`, its number, its sound] of every BELL_STRUCK, in order.
static func strokes_of(events: Array[NightEvent]) -> Array[Array]:
	var out: Array[Array] = []
	for i: int in events.size():
		if events[i].kind == NightEvent.Kind.BELL_STRUCK:
			out.append([i, events[i].amount, events[i].sound])
	return out


## [its place among `events`, how many it says the board holds] of every TALLY_CHALKED, in order.
static func tallies_of(events: Array[NightEvent]) -> Array[Array]:
	var out: Array[Array] = []
	for i: int in events.size():
		if events[i].kind == NightEvent.Kind.TALLY_CHALKED:
			out.append([i, events[i].amount])
	return out


func struck() -> int:
	return _struck


func chalked() -> int:
	return _chalked


## What is wrong on `tick`, one line each; empty when nothing is. `strokes` and `tallies` are that tick's
## (strokes_of(), tallies_of()); `on_board` what WaveRules.tallies_at() gives once the tick has run. Wrong:
## `stroke:`, not exactly the stroke the night owes on this tick, by its number and its sound, or one where
## it owes none; `tally:`, the same of the tally; `order:`, a tally that is not the event right after its
## stroke; `board:`, another count than the tallies owed by now.
func problems(tick: int, strokes: Array[Array], tallies: Array[Array], on_board: int) -> PackedStringArray:
	var out: PackedStringArray = []
	_struck += strokes.size()
	_chalked += tallies.size()
	var stroke: int = _stroke_on.get(tick, 0)
	if not _is_only(strokes, stroke) or (stroke > 0 and strokes[0][2] != SOUND):
		out.append("stroke: on tick %d there rang %s; the night owes %s there" % [tick, strokes,
				"none" if stroke == 0 else "stroke %d, %s" % [stroke, SOUND]])
	var tally: int = _tally_on.get(tick, 0)
	if not _is_only(tallies, tally):
		out.append("tally: on tick %d there were chalked %s; the night owes %s there" % [tick, tallies,
				"none" if tally == 0 else "tally %d" % tally])
	if strokes.size() == 1 and tallies.size() == 1 and tallies[0][0] != (strokes[0][0] as int) + 1:
		out.append("order: on tick %d the tally is event %d of the tick, and its stroke event %d" % [tick, tallies[0][0], strokes[0][0]])
	var owed: int = 0
	for on: int in _tally_on:
		if on <= tick:
			owed += 1
	if on_board != owed:
		out.append("board: %d tallies on the board after tick %d; the night has owed %d" % [on_board, tick, owed])
	return out


## Whether `found` holds nothing when `number` is 0, and else one entry alone, with that number.
static func _is_only(found: Array[Array], number: int) -> bool:
	if number == 0:
		return found.is_empty()
	return found.size() == 1 and found[0][1] == float(number)
