## Bot nights (AD-63): every bot path over many seeds, on the one night and on a 4-section
## night, checking on every tick that parts are conserved, nothing faults and the warden stands
## where it can (story 1.3 AC 7: by WardenRules and by this file's own arithmetic); one seed run twice
## gives the same events and checksum; and every NightEvent kind and every NightTypes.Reason is
## produced by some path (the coverage check).
## Story 1.5: a fallen section is no floor; while the warden climbs back after a fall (from
## WARDEN_CAUGHT to WARDEN_CLIMBED, which must be 300 ticks apart: GDD Game Mechanics 2, 5 s) the feet
## hang 1.4 m below the deck (decision D3) instead of standing, at the edge of the next section toward
## the town that has planks and stands (_hang_edge()).
## Story 1.6 AC 7, never trapped: walking, the feet are on a section with planks or the landing, 0.3 m
## from every section with none; or a timed move runs and the feet are at its place, by this file's
## own record of it, kept from its _STARTED event (_moves_ok()): an edging (GDD Game Mechanics 2: 4 s,
## 240 ticks; GD-68: roundi(240 x left / 5), at least 1, when it began with the feet on the section)
## at deck height, toward x +-2.2 (decision D2, sidestepping in its first 0.5 s since Sonlm's play;
## an edging shorter than those 30 ticks gets only its share of the way across), along to the
## section's far edge, and 0.3 m past it when a floor lay beyond as it began (code review
## 2026-11-22); a crossing (8 s, 480 ticks) 2.4 m below the deck under the gap's rope (x 0, Sonlm's
## play), within the gap. An edging may end in WARDEN_CAUGHT instead (AC 10). Any path can start a
## move (the wanders can), so this runs on all.
## Story 2.2 AC 7, on every tick of every path: no cry slot is held by two warnings, each of the dead
## holds the slot the table says is its own, and the table names nobody who is gone; every
## CRY_STARTED names a slot the audio node has (1 to 4); every sound an event carries is a row of
## the sound-and-cue table; and every WARNING_ENDED comes exactly its warning's length after its
## WARNING_STARTED (GDD Game Mechanics 1: 6 s, 8 s and 40 s; 360, 480 and 2400 ticks).
## Story 2.3 AC 4, on every tick of every path, for every warning that is sounding: the distance loss
## of its cry, before the clip's own gain and the rear shadow, is 0.6 dB for each metre between the
## warden's feet and the cry along the span, up to 15 dB (GDD Game Mechanics 1), by this file's own
## arithmetic of where each is along the span; never above 0 dB and never below -15 dB. Both the
## rule (CryMix.distance_db()) and the mix as CryAudio asks for it (CryMix.mix() with the cry's
## place and its along from SpanGeometry, a clip gain of 0 and no facing, so no shadow) are checked.
## Story 2.5 AC 7 (epic 2's half of the fairness check, FR111), on every tick of every path: no two
## warnings start within 90 ticks of each other (GDD Game Mechanics 1: 1.5 s); never more than four
## of the dead are in their warning; the k-th warning to start is the k-th that came due, by its kind
## and place, and not before its due tick; and a WARNING_HELD comes exactly for each warning that did
## not start on its due tick, on that tick (GateCheck, handed plain values by _gate_problems()). The
## due list is this side's own arithmetic from the def, never WaveRules'. That every warning ends
## its full length after it starts is story 2.2's check above.
## Story 2.7 AC 7, on every tick of every path: a warning's cue is listed exactly when the table says,
## and the flame leans only to the nearest cry that is sounding and in the lantern's light (CueCheck, by
## its own arithmetic and its own table).
## Story 2.8 AC 5, on every tick of every path: the town's bell rings exactly the stroke the night owes on
## that tick, by its number, and none where it owes none; the tally is chalked with a toll's last stroke and
## right after it; and the board holds one tally for each toll that has rung out (TollCheck, by its own list
## of what the night owes, never WaveRules').
extends WatchTest

## GDD Game Mechanics 2: the edging and the crossing, in ticks.
const EDGE_TICKS: int = 240
const CROSS_TICKS: int = 480
## Story 1.6 D2: the beam lines (5 m deck less 0.3 m clearance); story 1.5 D3: the hang of a climb;
## Sonlm's play of story 1.6's M1: a crossing hangs 2.4 m down under the gap's rope, on the centre line;
## an edging sidesteps onto its beam line in its first 0.5 s (30 ticks).
const BEAM_X: float = 2.2
const SIDESTEP_TICKS: int = 30
const HANG: float = 1.4
const CROSS_HANG: float = 2.4
## GD-19: one tick's walk, 3.5 m/s at 60 ticks a second.
const STEP: float = 3.5 / 60.0
const TOL: float = 0.001
## GDD Game Mechanics 1 (warnings): 6 s, 8 s and 40 s, in ticks, by NightTypes.DeadKind.
## Story 2.4: the one who keeps coming back "behaves as a Grappler" (Game Mechanics 5): 6 s.
const WARNING_TICKS: Dictionary[int, int] = {NightTypes.DeadKind.GRAPPLER: 360, NightTypes.DeadKind.DIVER: 480,
		NightTypes.DeadKind.NEST: 2400, NightTypes.DeadKind.RETURNER: 360}
## FR13, written out: each kind's level and the sound of its cry (a Grappler whispers below, a
## Diver shrieks above, a nest sobs inside).
const CRY_OF_KIND: Dictionary[int, Array] = {
	NightTypes.DeadKind.GRAPPLER: [NightTypes.Level.BELOW, &"cry_below"],
	NightTypes.DeadKind.DIVER: [NightTypes.Level.ABOVE, &"cry_above"],
	NightTypes.DeadKind.NEST: [NightTypes.Level.INSIDE, &"cry_inside"],
	NightTypes.DeadKind.RETURNER: [NightTypes.Level.BELOW, &"tune"],
}
## Story 2.4 AC 1 to 4, written out (GDD Game Mechanics 1, warnings): everything each kind's warning
## sounds, in order, each [ticks after its WARNING_STARTED, the event's kind, its sound]. A cry clip
## is 4.3 s (258 ticks): the rope follows the whisper or the tune then; a Diver's second shriek comes
## 3.7 s in (222); a nest's seven sobs with gaps of 198, 158, 119, 79, 40 and 0 ticks between clips.
const SCORE: Dictionary[int, Array] = {
	NightTypes.DeadKind.GRAPPLER: [[0, NightEvent.Kind.CRY_STARTED, &"cry_below"], [258, NightEvent.Kind.SOUNDED, &"rope_strained"]],
	NightTypes.DeadKind.DIVER: [[0, NightEvent.Kind.CRY_STARTED, &"cry_above"], [222, NightEvent.Kind.CRY_STARTED, &"cry_above"]],
	NightTypes.DeadKind.NEST: [[0, NightEvent.Kind.CRY_STARTED, &"cry_inside"], [456, NightEvent.Kind.CRY_STARTED, &"cry_inside"],
			[872, NightEvent.Kind.CRY_STARTED, &"cry_inside"], [1249, NightEvent.Kind.CRY_STARTED, &"cry_inside"],
			[1586, NightEvent.Kind.CRY_STARTED, &"cry_inside"], [1884, NightEvent.Kind.CRY_STARTED, &"cry_inside"],
			[2142, NightEvent.Kind.CRY_STARTED, &"cry_inside"]],
	NightTypes.DeadKind.RETURNER: [[0, NightEvent.Kind.CRY_STARTED, &"tune"], [258, NightEvent.Kind.SOUNDED, &"rope_strained"]],
}

## AD-17: the warden's wounds. Empty until epic 4.
const NO_WOUNDS: Array[NightTypes.Side] = []

## Kinds seen over every path and seed.
var _seen: Dictionary[NightEvent.Kind, bool] = {}
## Refusal reasons seen over every path and seed.
var _seen_reasons: Dictionary[NightTypes.Reason, bool] = {}
## Problems found on any tick, first few kept.
var _broken: PackedStringArray = []
## The totals a tick must show: 48 planks and 12 ropes on 6 sections (GD-19), 32 and 8 on 4.
var _want_planks: int = 0
var _want_ropes: int = 0
## The span's length for the run: 30 m on 6 sections, 20 m on 4 (GD-19: sections of 5 m).
var _length: float = 0.0
## Story 1.5: the tick of the last WARDEN_CAUGHT while the warden climbs, -1 while walking. Reset
## per run.
var _caught_at: int = -1
## Story 1.5: the section that fell under the warden at the last WARDEN_CAUGHT. Reset per run.
var _fell_from: int = 0
## Story 1.6: the running edging ("edge") or crossing ("cross") as recorded here from its _STARTED
## event, "" for none; its section, first tick, length in ticks, way (+1 toward the town), the feet on
## its first tick, the x it sidesteps to, the along its line ends at, and the feet on the tick before.
## Reset per run.
var _move: String = ""
var _move_section: int = 0
var _move_began: int = 0
var _move_length: int = 0
var _move_toward: int = 0
var _move_from: Vector3 = Vector3.ZERO
var _move_x_to: float = 0.0
var _move_far: float = 0.0
var _move_last: Vector3 = Vector3.ZERO
## Story 2.2: dead id -> [the tick its warning started, its kind], until its WARNING_ENDED. Reset
## per run.
var _warned: Dictionary[int, Array] = {}
## Story 2.4: dead id -> [the tick its warning started, its kind, whether it asked for its first cry
## only, how many of its score's sounds have come], until its WARNING_ENDED. Reset per run.
var _scored: Dictionary[int, Array] = {}
## Story 2.4: how many CRY_STARTED and SOUNDED the per-tick score check has held against an entry of
## a score in this run. Raised inside _score_problems(), on the line before the comparison (code
## review of story 2.4: it was counted beside the call, from the sim's events).
var _score_checked: int = 0
## Story 2.3: what the per-tick distance check saw in this run: how many distance losses it looked
## at (two for each of the dead on each tick: the rule's and the mix's), and the least and the
## greatest of them, in dB. Reset per run. The cries path's reach checks read them.
var _distance_checked: int = 0
var _distance_least: float = INF
var _distance_greatest: float = -INF
## Story 2.5: the gate's check for this run, made on the run's first tick from the night's own def
## (its StartState's warnings, then its timetable's, in due order). Null between runs.
var _gate: GateCheck = null
## Story 2.5: how many ticks the gate's check has looked at in this run. Raised inside
## _gate_problems(), on the line before the check.
var _gate_checked: int = 0
## Story 2.6: the ally's check for this run, made on the run's first tick from the night's own def
## (whether it has the ally, and its wave's length). Null between runs.
var _ally: AllyCheck = null
## Story 2.6: how many ticks the ally's check has looked at in this run. Raised inside
## _ally_problems(), on the line before the check.
var _ally_checked: int = 0
## Story 2.7: the cues' check for this run, made on the run's first tick from the night's own def
## (whether the warden has a lantern, and how long the span is). Null between runs.
var _cues: CueCheck = null
## Story 2.7: how many ticks the cues' check has looked at in this run. Raised inside _cue_problems(),
## on the line before the check.
var _cues_checked: int = 0
## Story 2.8: the toll's check for this run, made on the run's first tick from the night's own def (its
## wave's length, and how many waves toll). Null between runs.
var _toll: TollCheck = null
## Story 2.8: how many ticks the toll's check has looked at in this run. Raised inside _toll_problems(),
## on the line before the check.
var _toll_checked: int = 0
## Story 3.0: how many of the dead have crossed into the town. Reset per run.
var _crossed: int = 0


func _reset_run() -> void:
	_caught_at = -1
	_fell_from = 0
	_warned = {}
	_scored = {}
	_score_checked = 0
	_distance_checked = 0
	_distance_least = INF
	_distance_greatest = -INF
	_gate = null
	_gate_checked = 0
	_ally = null
	_ally_checked = 0
	_cues = null
	_cues_checked = 0
	_toll = null
	_toll_checked = 0
	_crossed = 0
	_forget_move()


## No move is on record: every fact of it back to its start value.
func _forget_move() -> void:
	_move = ""
	_move_section = 0
	_move_began = 0
	_move_length = 0
	_move_toward = 0
	_move_from = Vector3.ZERO
	_move_x_to = 0.0
	_move_far = 0.0
	_move_last = Vector3.ZERO


func _each_tick(events: Array[NightEvent], sim: NightSim) -> void:
	var tick: int = sim.tick - 1
	var problems: PackedStringArray = []
	# A move that ended this tick with no other begun after it: [its kind, section, way, x at its end].
	var ended: Array = []
	for event: NightEvent in events:
		_seen[event.kind] = true
		if event.kind == NightEvent.Kind.REFUSED:
			_seen_reasons[event.reason] = true
		match event.kind:
			NightEvent.Kind.WARDEN_CAUGHT:
				_caught_at = tick
				_fell_from = event.section
				if _move != "" and not (_move == "edge" and event.section == _move_section):
					problems.append("caught on s%d during a %s of s%d" % [event.section, _move, _move_section])
				# AC 10: the edging ends in the catch, with no EDGING_ENDED. A catch that should not
				# have happened ends the record too, so one problem is not followed by false ones.
				_forget_move()
			NightEvent.Kind.WARDEN_CLIMBED:
				if tick - _caught_at != 300:
					problems.append("climbed %d ticks after the catch" % (tick - _caught_at))
				_caught_at = -1
			NightEvent.Kind.EDGING_STARTED, NightEvent.Kind.CROSSING_STARTED:
				ended = []
				problems.append_array(_move_began_here(event, sim, tick))
			NightEvent.Kind.EDGING_ENDED, NightEvent.Kind.CROSSING_ENDED:
				var kind: String = "edge" if event.kind == NightEvent.Kind.EDGING_ENDED else "cross"
				if _move != kind or event.section != _move_section:
					problems.append("%s of s%d ended with no start" % [kind, event.section])
				else:
					if tick - _move_began != _move_length:
						problems.append("%s of s%d lasted %d ticks, wanted %d" % [kind, event.section, tick - _move_began,
								_move_length])
					ended = [kind, _move_section, _move_toward, _move_x_to if kind == "edge" else _move_from.x]
				_forget_move()
	var planks: int = sim.span.total(NightTypes.Part.PLANK)
	var ropes: int = sim.span.total(NightTypes.Part.ROPE)
	# Story 1.3 AC 7 and story 1.6 AC 7: walking where it can stand, or at the place of its timed move.
	if _caught_at >= 0:
		if not (absf(sim.warden.position.y + HANG) < TOL and tick - _caught_at <= 300
				and absf(sim.warden.position.z + _length - _hang_edge(sim)) < TOL):
			problems.append("not hanging at the edge")
	elif _move != "":
		problems.append_array(_moves_ok(sim, tick))
	else:
		if not WardenRules.walking(sim):
			problems.append("a timed move with no event")
		if not (WardenRules.can_stand(sim.warden.position, sim) and _inside(sim)):
			problems.append("cannot stand there")
		if not ended.is_empty():
			problems.append_array(_stepped_off(ended, sim))
	_move_last = sim.warden.position
	# Story 2.2 AC 7: the slots and the warnings.
	problems.append_array(_warning_problems(events, tick, _warned))
	# Story 3.0: only one that warns holds a slot; those with a body have their own check.
	var warning: Array[DeadState] = sim.dead.filter(func(one: DeadState) -> bool: return one.phase == DeadState.Phase.WARNING)
	problems.append_array(_cry_problems(events, sim.dead))
	problems.append_array(_slot_problems(warning, sim.voices.values()))
	problems.append_array(_body_problems(events, sim))
	# Story 2.4 AC 1 to 4: every sound of every warning on its own tick, and once.
	problems.append_array(_score_problems(events, tick, _scored, sim.dead))
	# No bot path asks for a warning's first cry only (D6: a facility of setups and tests).
	problems.append_array(_first_cry_only_problems(sim.dead))
	# Story 2.5 AC 7: the gate. The due list is worked out from the night's def on the run's first tick.
	if _gate == null:
		_gate = GateCheck.new(GateCheck.due_of(sim.def))
	problems.append_array(_gate_problems(tick, GateCheck.facts_of(events, NightEvent.Kind.WARNING_STARTED),
			GateCheck.facts_of(events, NightEvent.Kind.WARNING_HELD), GateCheck.count_in_warning(sim)))
	# Story 2.6 AC 9: the ally. The check is told of the night's def on the run's first tick, and then
	# every tick: what started, what the ally began and dropped, where the warden stands and looks.
	if _ally == null:
		_ally = AllyCheck.new(sim.def.ally_calls, roundi(sim.def.wave_s * 60.0))
		_ally.expect_lines(AllyCheck.lines_due_of(sim.def.start))
	problems.append_array(_ally_problems(tick, AllyCheck.starts_of(events, sim.def.section_count),
			AllyCheck.lines_of(events, NightEvent.Kind.ALLY_CALLED), AllyCheck.lines_of(events, NightEvent.Kind.ALLY_CALL_DROPPED),
			sim.warden.position, sim.yaw, sim.cue_mode == NightTypes.CueMode.EVERYWHERE))
	# Story 2.7 AC 7: the cues and the lean, as the rules give them after this tick. No bot path asks for
	# one of the lesson's cue states, which the check does not know.
	if _cues == null:
		_cues = CueCheck.new(sim.def.carried_lantern, sim.def.section_count)
	problems.append_array(_cue_problems(tick, CueCheck.starts_of(events, sim.def.section_count), CueCheck.ends_of(events),
			CueCheck.facts_of(CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks)),
			LightRules.lean_target(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry),
			sim.warden.position, sim.cue_mode))
	for one: DeadState in sim.dead:
		if one.lesson_cue != NightTypes.LessonCue.NONE:
			problems.append("dead %d has a cue state of the lesson" % one.id)
	# Story 2.8 AC 5: the toll and its tally, and what the board would show after this tick.
	if _toll == null:
		_toll = TollCheck.new(roundi(sim.def.wave_s * 60.0), sim.def.tolled_waves)
	problems.append_array(_toll_problems(tick, TollCheck.strokes_of(events), TollCheck.tallies_of(events),
			WaveRules.tallies_at(sim.tick, sim.def)))
	# Story 2.3 AC 4: the distance loss of every warning that is sounding, as the rule gives it and
	# as the mix gives it.
	for row: Array in _distance_gains(sim):
		for got: Array in [["distance gain", row[2]], ["mix", row[3]]]:
			problems.append_array(_distance_problems(row[0], row[1], got[1], got[0]))
			_distance_checked += 1
			_distance_least = minf(_distance_least, got[1])
			_distance_greatest = maxf(_distance_greatest, got[1])
	if (planks != _want_planks or ropes != _want_ropes or sim.faults.total() != 0 or not problems.is_empty()) \
			and _broken.size() < 5:
		_broken.append("tick %d: %d planks, %d ropes, faults %s, warden at %s %s" % [tick, planks, ropes,
				sim.faults.codes(), sim.warden.position, problems])


## Story 2.5 AC 7, one tick against the gate, in plain values so a test can hand in wrong ones:
## `starts` and `holds` are [kind, section, side, along] of that tick's WARNING_STARTED and
## WARNING_HELD events, in order; `in_warning` is how many of the dead are in their warning once the
## tick has run. Wrong (GateCheck.problems()): a start under 90 ticks after the one before; more than
## four in their warning; a start that is not the next entry due, or comes before its due tick; a
## WARNING_HELD for an entry that started on its due tick, none for one that did not, or one on
## another tick than the due one.
func _gate_problems(tick: int, starts: Array[Array], holds: Array[Array], in_warning: int) -> PackedStringArray:
	_gate_checked += 1
	return _gate.problems(tick, starts, holds, in_warning)


## Story 2.6 AC 9, one tick against the ally's check, in plain values so a test can hand in wrong
## ones: `starts` are that tick's WARNING_STARTED as [dead id, level, the cry's flat place]; `calls`
## and `drops` its ALLY_CALLED and ALLY_CALL_DROPPED as [line, dead id]; `feet` and `yaw` where the
## warden stands and looks; `everywhere` whether the cue mode is Everywhere. Wrong
## (AllyCheck.problems()): a call or a drop for a warning that has not started, with another level's
## line, a second time, or that is not due; a call later than 240 ticks after it was due; a drop on
## another tick than the 240th; a due call neither begun nor dropped by then; two lines begun closer
## than the first one's caption and 18 ticks; a drop while the ally was free; and, by the check's own
## queue (code review of story 2.6): a line that did not begin on a tick the ally was free and it was
## first in turn, a line that began before one that came due earlier, a line with no warning that
## nobody asked for, and such a line neither begun nor dropped by its 240th tick.
func _ally_problems(tick: int, starts: Array[Array], calls: Array[Array], drops: Array[Array], feet: Vector3, yaw: float,
		everywhere: bool) -> PackedStringArray:
	_ally_checked += 1
	return _ally.problems(tick, starts, calls, drops, feet, yaw, everywhere)


## Story 2.7 AC 7, one tick against the cues' check, in plain values so a test can hand in wrong ones:
## `starts` are that tick's WARNING_STARTED as [dead id, kind, point] and `ends` its WARNING_ENDED as dead
## ids; `pointers` what CueRules.pointers() lists after the tick, as [dead id, cue, how, run]; `target`
## what LightRules.lean_target() gives; `feet` and `mode` where the warden stands and the cue mode. Wrong
## (CueCheck.problems()): a cue that should show and is not listed, one that is listed and should not be, one
## listed as another cue, another look or another run, one of nobody who is sounding; a lean to a cry
## that is not sounding within reach, past a nearer one, or with no lantern.
func _cue_problems(tick: int, starts: Array[Array], ends: Array[int], pointers: Array[Array], target: int, feet: Vector3,
		mode: int) -> PackedStringArray:
	_cues_checked += 1
	return _cues.problems(tick, starts, ends, pointers, target, feet, mode)


## Story 2.8 AC 5, one tick against the toll's check, in plain values so a test can hand in wrong ones:
## `strokes` are that tick's BELL_STRUCK as [place among the tick's events, number, sound], `tallies` its
## TALLY_CHALKED as [place, number], and `on_board` what WaveRules.tallies_at() gives once the tick has run.
## Wrong (TollCheck.problems()): another stroke than the one the night owes on this tick, by its number or
## its sound, or one too many or too few; the same of the tally; a tally that is not the event right after
## its stroke; a board that holds another count than the tolls that have rung out.
func _toll_problems(tick: int, strokes: Array[Array], tallies: Array[Array], on_board: int) -> PackedStringArray:
	_toll_checked += 1
	return _toll.problems(tick, strokes, tallies, on_board)


## Story 2.2 AC 7, the events of one tick. `warned` is this run's record (dead id -> [start tick,
## kind]) and is kept up here. Wrong: a CRY_STARTED whose slot is not one of the audio node's four;
## an event whose sound is not a row of the table; a cry of a dead whose warning is not running; a
## warning started twice; a WARNING_ENDED with no start, or not exactly its length after it (GDD:
## 360, 480 and 2400 ticks, and the returner's 360, the Grappler's own; written out here).
func _warning_problems(events: Array[NightEvent], tick: int, warned: Dictionary[int, Array]) -> PackedStringArray:
	var problems: PackedStringArray = []
	for event: NightEvent in events:
		if event.sound != &"" and not SoundCues.has(event.sound):
			problems.append("%s carries the sound '%s', which has no row" % [NightEvent.Kind.find_key(event.kind), event.sound])
		match event.kind:
			NightEvent.Kind.WARNING_STARTED:
				if warned.has(event.dead_id):
					problems.append("dead %d's warning started twice" % event.dead_id)
				warned[event.dead_id] = [tick, event.dead_kind]
			NightEvent.Kind.CRY_STARTED:
				if event.slot < 1 or event.slot > SoundConstants.CRY_SLOTS.size():
					problems.append("a cry in slot %d, which the audio node does not have" % event.slot)
				if event.sound == &"":
					problems.append("a cry with no sound")
				if not warned.has(event.dead_id):
					problems.append("a cry of dead %d, whose warning is not running" % event.dead_id)
			NightEvent.Kind.WARNING_ENDED:
				if not warned.has(event.dead_id):
					problems.append("dead %d's warning ended with no start" % event.dead_id)
					continue
				var began: int = warned[event.dead_id][0]
				var want: int = WARNING_TICKS.get(warned[event.dead_id][1], -1)
				if tick - began != want:
					problems.append("dead %d's warning lasted %d ticks, wanted %d" % [event.dead_id, tick - began, want])
				warned.erase(event.dead_id)
	return problems


## Story 2.4 AC 1 to 4 (D17), the events of one tick against each kind's score, written out in
## SCORE. `scored` is this run's record (dead id -> [start tick, kind, first cry only, sounds come])
## and is kept up here; `dead` is sim.dead at the end of that tick, handed in so a test can hand in
## a wrong one: a warning's first_cry_only is read from its own DeadState when it starts. Wrong: a
## warning that starts and is not among the dead; a CRY_STARTED or a SOUNDED of a dead whose warning
## is not running; one that is not the next of its warning's score (not on that entry's tick after
## the start, not that entry's kind of event, or not its sound: so a sound that comes early, late,
## twice or out of order); one more than the score holds (for a warning that asked for its first cry
## only: any after the first); a SOUNDED that carries a slot; a WARNING_ENDED before every sound of
## its score has come.
func _score_problems(events: Array[NightEvent], tick: int, scored: Dictionary[int, Array], dead: Array[DeadState]) -> PackedStringArray:
	var problems: PackedStringArray = []
	for event: NightEvent in events:
		match event.kind:
			NightEvent.Kind.WARNING_STARTED:
				var starter: DeadState = null
				for one: DeadState in dead:
					if one.id == event.dead_id:
						starter = one
				if starter == null:
					problems.append("dead %d's warning started, and it is not among the dead" % event.dead_id)
					continue
				scored[event.dead_id] = [tick, event.dead_kind, starter.first_cry_only, 0]
			NightEvent.Kind.CRY_STARTED, NightEvent.Kind.SOUNDED:
				var kind_name: String = NightEvent.Kind.find_key(event.kind)
				if event.kind == NightEvent.Kind.SOUNDED and event.slot != 0:
					problems.append("a SOUNDED of dead %d carries slot %d" % [event.dead_id, event.slot])
				if not scored.has(event.dead_id):
					problems.append("%s '%s' of dead %d, whose warning is not running" % [kind_name, event.sound, event.dead_id])
					continue
				var record: Array = scored[event.dead_id]
				var score: Array = SCORE.get(record[1], [])
				var wanted: int = 1 if record[2] else score.size()
				var come: int = record[3]
				record[3] = come + 1
				if come >= wanted:
					problems.append("dead %d sounds %s '%s' %d ticks in, after all %d of its warning's sounds"
							% [event.dead_id, kind_name, event.sound, tick - (record[0] as int), wanted])
					continue
				var want: Array = score[come]
				_score_checked += 1
				if tick - (record[0] as int) != want[0] or event.kind != want[1] or event.sound != want[2]:
					problems.append("dead %d sounds %s '%s' %d ticks in, wanted %s '%s' %d ticks in" % [event.dead_id, kind_name,
							event.sound, tick - (record[0] as int), NightEvent.Kind.find_key(want[1]), want[2], want[0]])
			NightEvent.Kind.WARNING_ENDED:
				if not scored.has(event.dead_id):
					continue
				var record: Array = scored[event.dead_id]
				var wanted: int = 1 if record[2] else (SCORE.get(record[1], []) as Array).size()
				if record[3] != wanted:
					problems.append("dead %d's warning ended with %d of its %d sounds" % [event.dead_id, record[3], wanted])
				scored.erase(event.dead_id)
	return problems


## Code review of story 2.4: _score_problems() reads a warning's first_cry_only from the sim's own
## DeadState, which is right for a setup that asks for it and blind on a bot path, where a sim that
## set it on the wrong dead would be agreed with. No bot path asks for it (D6), so on a bot path any
## of the dead that has it is a problem. `dead` is handed in so a test can hand in a wrong one.
func _first_cry_only_problems(dead: Array[DeadState]) -> PackedStringArray:
	var problems: PackedStringArray = []
	for one: DeadState in dead:
		if one.first_cry_only:
			problems.append("dead %d's warning sounds its first cry only, and no bot path asks for that" % one.id)
	return problems


## Code review of story 2.2: each CRY_STARTED of one tick against its own dead (`dead` is sim.dead at
## the end of that tick, handed in so a test can hand in a wrong one). CryAudio takes the slot from
## the event and the room from the dead's kind, so the two must agree. Wrong: a cry whose dead is
## not among the dead; whose slot is not the one its dead holds; whose kind is not its dead's; whose
## level or sound is not its kind's (FR13, written out here: a Grappler whispers below, a Diver
## shrieks above, a nest sobs inside; since story 2.4 the one who keeps coming back sings the tune,
## below).
func _cry_problems(events: Array[NightEvent], dead: Array[DeadState]) -> PackedStringArray:
	var problems: PackedStringArray = []
	for event: NightEvent in events:
		if event.kind != NightEvent.Kind.CRY_STARTED:
			continue
		var crier: DeadState = null
		for one: DeadState in dead:
			if one.id == event.dead_id:
				crier = one
		if crier == null:
			problems.append("a cry of dead %d, who is not among the dead" % event.dead_id)
			continue
		if event.slot != crier.slot:
			problems.append("dead %d cries in slot %d and holds slot %d" % [crier.id, event.slot, crier.slot])
		if event.dead_kind != crier.kind:
			problems.append("dead %d's cry names kind %d, and it is kind %d" % [crier.id, event.dead_kind, crier.kind])
		var want: Array = CRY_OF_KIND.get(crier.kind, [-1, &""])
		if event.level != want[0] or event.sound != want[1]:
			problems.append("dead %d (kind %d) cries '%s' at level %d, wanted '%s' at level %d"
					% [crier.id, crier.kind, event.sound, event.level, want[1], want[0]])
	return problems


## Story 3.0, every tick of every path, for each of the dead with a body, by this file's own arithmetic: one that walks is
## on the section it says, which has planks, stands and is not a sprung trapdoor; nobody hangs, walks or edges on a fallen
## section; one over a gap is over a fallen one. And the town has 12 windows less one for each that crossed.
func _body_problems(events: Array[NightEvent], sim: NightSim) -> PackedStringArray:
	var problems: PackedStringArray = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.DEAD_CROSSED:
			_crossed += 1
	if sim.windows_lit != 12 - _crossed:
		problems.append("%d windows burn after %d crossed" % [sim.windows_lit, _crossed])
	for one: DeadState in sim.dead:
		if one.phase == DeadState.Phase.WARNING:
			continue
		if not sim.def.dead_arrive or one.section < 1 or one.section > sim.def.section_count:
			problems.append("dead %d has a body on section %d" % [one.id, one.section])
			continue
		if one.along < (one.section - 1) * 5.0 - 0.001 or one.along > one.section * 5.0 + 0.001:
			problems.append("dead %d is %.3f m along, not on section %d" % [one.id, one.along, one.section])
		var open: bool = sim.span.planks(one.section) == 0 or sim.span.trap_down(one.section)
		if sim.span.fallen(one.section) != (one.phase == DeadState.Phase.CROSSING):
			problems.append("dead %d is in phase %d on section %d" % [one.id, one.phase, one.section])
		elif one.phase == DeadState.Phase.WALKING and open:
			problems.append("dead %d walks on the open section %d" % [one.id, one.section])
	return problems


## Story 2.2 AC 7, the state at the end of one tick: `dead` is sim.dead and `holders` the slot table
## (the dead id holding each slot, 0 for free), handed in as plain values so a test can hand in
## wrong ones. Wrong: one of the dead with no slot of the four; two of the dead in one slot; one
## whose slot the table gives to another; a slot the table gives to nobody among the dead.
func _slot_problems(dead: Array[DeadState], holders: Array) -> PackedStringArray:
	var problems: PackedStringArray = []
	if dead.is_empty() and holders == [0, 0, 0, 0]:
		# Nobody and four free slots: the usual tick of the paths that place no warning.
		return problems
	var taken: Dictionary[int, int] = {}
	var ids: Dictionary[int, bool] = {}
	for one: DeadState in dead:
		ids[one.id] = true
		if one.slot < 1 or one.slot > holders.size():
			problems.append("dead %d holds slot %d" % [one.id, one.slot])
			continue
		if taken.has(one.slot):
			problems.append("slot %d is held by dead %d and dead %d" % [one.slot, taken[one.slot], one.id])
		taken[one.slot] = one.id
		if holders[one.slot - 1] != one.id:
			problems.append("dead %d holds slot %d, which the table gives to %d" % [one.id, one.slot, holders[one.slot - 1]])
	for i: int in holders.size():
		if holders[i] != 0 and not ids.has(holders[i]):
			problems.append("slot %d is held by dead %d, who is gone" % [i + 1, holders[i]])
	return problems


## Story 2.3 AC 4: for each of the dead (each is a warning that is sounding, until epic 3), [its id,
## the metres between the warden's feet and its cry along the span, the rule's distance gain for
## those metres, the mix's gain]. The metres are this file's own arithmetic: the feet's along is
## their z plus the span's length; a Grappler's or a Diver's cry is at its section's middle (sections
## of 5 m, GD-19), a nest's at its pier's end of the span (0, or the span's length; story 2.3 D1).
## The mix is asked as CryAudio asks it: the listener at the warden's eye, the cry's place and the
## world z of its along from SpanGeometry; with a clip gain of 0 and no facing (so no shadow), its
## gain is the distance loss alone.
func _distance_gains(sim: NightSim) -> Array[Array]:
	var out: Array[Array] = []
	var feet_along: float = sim.warden.position.z + _length
	for one: DeadState in sim.dead:
		if one.phase != DeadState.Phase.WARNING:
			continue
		var cry_along: float = one.section * 5.0 - 2.5
		if one.kind == NightTypes.DeadKind.NEST:
			cry_along = 0.0 if one.pier == NightTypes.Pier.FAR else _length
		var metres: float = absf(feet_along - cry_along)
		var level: NightTypes.Level = CRY_OF_KIND[one.kind][0]
		var mix: CryMix.Mix = CryMix.mix(sim.warden.position + Vector3(0.0, 1.6, 0.0), Vector3.ZERO,
				sim.geometry.cry_place(level, one.section, one.side, one.pier),
				sim.geometry.world_z(sim.geometry.cry_along(level, one.section, one.pier)), 0.0, NO_WOUNDS)
		out.append([one.id, metres, CryMix.distance_db(metres), mix.gain_db])
	return out


## Story 2.3 AC 4, one distance loss: `got_db` is what the game gave for a cry of dead `dead_id`,
## `metres` along the span from the warden, handed in as plain values so a test can hand in wrong
## ones; `what` names where it came from. Wrong: a gain that is not 0.6 dB per metre, up to 15 dB
## (GDD Game Mechanics 1, written out here), to 0.0001; and, in AC 4's own words, a gain above 0 dB
## or below -15 dB (it follows from the first, and is kept as its own line).
func _distance_problems(dead_id: int, metres: float, got_db: float, what: String) -> PackedStringArray:
	var problems: PackedStringArray = []
	var want: float = maxf(-0.6 * metres, -15.0)
	if absf(got_db - want) > 0.0001:
		problems.append("dead %d: the %s is %.4f dB at %.3f m along, wanted %.4f" % [dead_id, what, got_db, metres, want])
	if got_db > 0.0 or got_db < -15.0:
		problems.append("dead %d: the %s is %.4f dB, outside 0 to -15 dB" % [dead_id, what, got_db])
	return problems


## Records the move `event` begins, worked out here from where the feet are on its first tick: which
## way it goes and how long it must last. Returns what is wrong with where it began.
func _move_began_here(event: NightEvent, sim: NightSim, tick: int) -> PackedStringArray:
	var problems: PackedStringArray = []
	if _move != "":
		problems.append("a move of s%d began during a %s of s%d" % [event.section, _move, _move_section])
	var n: int = event.section
	var start: float = (n - 1) * 5.0
	var end: float = n * 5.0
	var feet: Vector3 = sim.warden.position
	var along: float = feet.z + _length
	_move_section = n
	_move_began = tick
	_move_from = feet
	_move_last = feet
	if event.kind == NightEvent.Kind.CROSSING_STARTED:
		_move = "cross"
		_move_length = CROSS_TICKS
		_move_toward = -1 if absf(along - end) < TOL else 1
		if absf(feet.y + CROSS_HANG) > TOL or absf(feet.x) > TOL or (absf(along - end) > TOL and absf(along - start) > TOL) \
				or not sim.span.fallen(n):
			problems.append("a crossing of s%d begun away from a gap's edge" % n)
		return problems
	_move = "edge"
	var beam: float = BEAM_X if feet.x >= 0.0 else -BEAM_X
	if along > start + TOL and along < end - TOL:
		# GD-68: on the section when its last plank went, toward the town in the share left. (An
		# edging chained from one whose line ran on 0.3 m into a section that then went open would
		# begin inside it too and be misread here; nothing opens a section during a move in epic 1.
		# Epic 3's deck hooks can: tell the two apart then.)
		_move_toward = 1
		_move_length = maxi(roundi(EDGE_TICKS * (end - along) / 5.0), 1)
	elif along >= end - TOL:
		_move_toward = -1
		_move_length = EDGE_TICKS
		if absf(along - end) > TOL and absf(along - (end + 0.3)) > TOL:
			problems.append("an edging of s%d begun away from its edge or stop" % n)
	else:
		_move_toward = 1
		_move_length = EDGE_TICKS
		if absf(along - start) > TOL and absf(along - (start - 0.3)) > TOL:
			problems.append("an edging of s%d begun away from its edge or stop" % n)
	# The line's end, worked out here: the far edge, and 0.3 m past it when what lies beyond as the
	# edging begins is a floor (a section with a plank that has not fallen, or the landing). The x: the
	# beam line, or the share of the way there that an edging shorter than the sidestep has time for.
	var beyond: int = n + _move_toward
	var floor_beyond: bool = beyond > sim.def.section_count or (beyond >= 1 and sim.span.planks(beyond) > 0
			and not sim.span.fallen(beyond))
	_move_far = (end if _move_toward > 0 else start) + (0.3 * _move_toward if floor_beyond else 0.0)
	_move_x_to = feet.x + (beam - feet.x) * minf(float(_move_length) / SIDESTEP_TICKS, 1.0)
	var side: float = BEAM_X if event.side == NightTypes.Side.RIGHT else -BEAM_X
	if absf(feet.y) > TOL or side != beam or sim.span.planks(n) != 0 or sim.span.fallen(n):
		problems.append("an edging of s%d begun off the deck, on the wrong side or not open" % n)
	return problems


## While a move runs: the feet at its place, moving one way. An edging at deck height, x moving
## from where it began toward the x it sidesteps to, along from where it began toward its line's end
## (_move_far), each at its pace for the tick; a crossing 2.4 m down, under the rope (x 0), within
## the gap.
func _moves_ok(sim: NightSim, tick: int) -> PackedStringArray:
	var problems: PackedStringArray = []
	var feet: Vector3 = sim.warden.position
	var along: float = feet.z + _length
	var last_along: float = _move_last.z + _length
	var from_along: float = _move_from.z + _length
	if WardenRules.walking(sim):
		problems.append("walking during a %s with no end" % _move)
	if _move == "cross":
		if absf(feet.y + CROSS_HANG) > TOL or absf(feet.x - _move_from.x) > TOL or along < (_move_section - 1) * 5.0 - TOL \
				or along > _move_section * 5.0 + TOL:
			problems.append("crossing off its line")
	else:
		var x_ok: bool = absf(feet.x) <= BEAM_X + TOL and absf(feet.x - _move_x_to) <= absf(_move_last.x - _move_x_to) + TOL
		var along_ok: bool = (along - _move_far) * _move_toward <= TOL and (along - from_along) * _move_toward >= -TOL
		if absf(feet.y) > TOL or not x_ok or not along_ok:
			problems.append("edging off its line")
		# Its pace, worked out here (code review 2026-11-22): the along part the same size on every
		# tick, from where it began to its line's end; the x across within the first 30 ticks (or the
		# whole edging, if shorter), then still.
		var done: float = tick - _move_began
		var want_along: float = from_along + (_move_far - from_along) * done / _move_length
		var want_x: float = _move_from.x + (_move_x_to - _move_from.x) * minf(done / mini(SIDESTEP_TICKS, _move_length), 1.0)
		if absf(along - want_along) > TOL or absf(feet.x - want_x) > TOL:
			problems.append("edging off its pace: wanted x %.4f along %.4f" % [want_x, want_along])
	if (along - last_along) * _move_toward < -TOL:
		problems.append("the %s went back" % _move)
	return problems


## A move that ended this tick onto a floor: the feet 0.3 m past its far edge, x at its end, or one
## walking step from there (the walk runs on that tick too).
func _stepped_off(ended: Array, sim: NightSim) -> PackedStringArray:
	var n: int = ended[1]
	var toward: int = ended[2]
	var x: float = clampf(ended[3], -BEAM_X, BEAM_X)
	var along: float = n * 5.0 + 0.3 if toward > 0 else (n - 1) * 5.0 - 0.3
	var want: Vector2 = Vector2(x, along - _length)
	var got: Vector2 = Vector2(sim.warden.position.x, sim.warden.position.z)
	var slack: float = TOL if sim.move_wish == Vector2.ZERO else STEP + TOL
	if got.distance_to(want) > slack:
		return PackedStringArray(["stepped off s%d at %s, wanted %s" % [n, got, want]])
	return PackedStringArray()


## Story 1.5 D3 and the code review of 2026-11-22, worked out here: where along the span a climbing
## warden hangs: at the near edge of the first 5 m section after the one that fell under them that
## has a plank and has not fallen, else at the landing's edge (the span's length). Every tick, so
## also when the section first caught falls during the climb.
func _hang_edge(sim: NightSim) -> float:
	for n: int in range(_fell_from + 1, sim.def.section_count + 1):
		if sim.span.planks(n) > 0 and not sim.span.fallen(n) and not sim.span.trap_down(n):
			return (n - 1) * 5.0
	return _length


## Story 1.3 D1, worked out here and not asked of WardenRules (the rule may not be its own
## judge): 0.3 m from the rails (x within 2.2 of the centre line of a 5 m deck), from the far
## pier (along 0.3), from the landing's back (4 m deep: along length + 3.7) and from both ends of
## every 5 m section that has no plank (open or fallen, story 1.6). Within 0.001 m.
func _inside(sim: NightSim) -> bool:
	var x: float = sim.warden.position.x
	var along: float = sim.warden.position.z + _length
	if absf(x) > 2.2 + 0.001 or along < 0.3 - 0.001 or along > _length + 3.7 + 0.001 or sim.warden.position.y != 0.0:
		return false
	for n: int in range(1, sim.def.section_count + 1):
		if (sim.span.planks(n) == 0 or sim.span.trap_down(n)) and along > (n - 1) * 5.0 - 0.3 + 0.001 and along < n * 5.0 + 0.3 - 0.001:
			return false
	return true


## The seeds a bot path is run on: 1 to 20, and NightBot.crowd on seed 1 alone (Sonlm, code review
## of story 2.5, 2026-12-11). Nothing in that path rolls the night's generator, so no seed changes
## it: 20 seeds were 40 identical nights of 8940 ticks. _test_crowd_is_the_same_on_every_seed holds
## that; the day it fails, a rule the path reaches has begun to roll, and crowd gets its seeds back.
## Criterion 7's "many seeds" is test_waves.gd's 80 seeded timetables (story 2.5 D15).
## Story 2.6 (D21): NightBot.calls on seed 1 alone too, for the same reason and with its own test
## (_test_calls_is_the_same_on_every_seed); the ally's "many seeds" are test_ally.gd's 40 seeded nights.
## Story 2.7 (D22): and NightBot.cues, with _test_cues_is_the_same_on_every_seed; the light rule's "many"
## are test_light.gd's 2,000 seeded places, and every other path runs its 20 seeds past the cues' check.
## Story 2.8 (D14): and NightBot.toll, with _test_toll_is_the_same_on_every_seed; its "many" are the nights of
## one to six waves of _test_the_toll_over_one_to_six_waves.
func _seeds_of(path: Callable) -> Array[int]:
	if path == NightBot.crowd or path == NightBot.calls or path == NightBot.cues or path == NightBot.toll:
		return [1]
	if path == NightBot.loop:
		return [1, 2, 3]
	var seeds: Array[int] = []
	seeds.assign(range(1, 21))
	return seeds


## Every path over its seeds (_seeds_of()), noting the kinds seen and any broken tick. Checks nothing.
func _run_paths(sections: int, planks: int, ropes: int) -> void:
	_want_planks = planks
	_want_ropes = ropes
	_length = sections * 5.0
	_broken = []
	for path: Callable in NightBot.paths():
		for night_seed: int in _seeds_of(path):
			_reset_run()
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), sections)
			path.call(def, night_seed, WatchFaults.new(), _each_tick)


func _run_all(sections: int, planks: int, ropes: int) -> void:
	_run_paths(sections, planks, ropes)
	_check("bot: every path, seeds 1 to 20 (crowd, calls, cues and toll: seed 1), %d sections: %d planks and %d ropes on every tick, no fault"
			% [sections, planks, ropes], _broken.is_empty(), " | ".join(_broken))


func _test_one_night() -> void:
	_run_all(6, 48, 12)


func _test_four_sections() -> void:
	_run_all(4, 32, 8)


func _test_same_seed_twice() -> void:
	for path: Callable in NightBot.paths():
		var lines_a: PackedStringArray = []
		var lines_b: PackedStringArray = []
		var a: NightSim = path.call(NightDefs.one_night(), 5, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						lines_a.append(_event_text(event)))
		var b: NightSim = path.call(NightDefs.one_night(), 5, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						lines_b.append(_event_text(event)))
		_check("bot: %s twice on seed 5 gives the same events (every field) and checksum" % path.get_method(),
				lines_a == lines_b and not lines_a.is_empty() and a.checksum() == b.checksum())


func _test_every_kind_produced() -> void:
	_seen = {}
	_seen_reasons = {}
	_run_paths(6, 48, 12)
	var missing: PackedStringArray = []
	for kind_name: String in NightEvent.Kind.keys():
		if not _seen.has(NightEvent.Kind[kind_name]):
			missing.append(kind_name)
	_check("bot: every NightEvent kind is produced by some path", missing.is_empty(), str(missing))
	missing = []
	for reason_name: String in NightTypes.Reason.keys():
		if reason_name != "NONE" and not _seen_reasons.has(NightTypes.Reason[reason_name]):
			missing.append(reason_name)
	_check("bot: every NightTypes.Reason but NONE is produced by some path", missing.is_empty(), str(missing))


func _test_walk_reaches_the_edges() -> void:
	# The walk path really meets what it is written to meet, on both nights and three seeds (the
	# script is the same for every seed; the wander differs): open section 1 with the far pier
	# beyond (stop at along 5.3, pushed into with no move begun: story 1.6 AC 9), both rails (x -2.2
	# and 2.2) and the landing's back (along 33.7 on 6 sections, 23.7 on 4), D1.
	for sections: int in [6, 4]:
		var length: float = 30.0 if sections == 6 else 20.0
		for night_seed: int in [1, 2, 3]:
			var reached: Dictionary[String, bool] = {}
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var pushed: Array[int] = [0]
			NightBot.walk(def, night_seed, WatchFaults.new(),
					func(events: Array[NightEvent], sim: NightSim) -> void:
						var along: float = sim.warden.position.z + length
						if absf(along - 5.3) < 0.001 and sim.move_wish == Vector2(0.0, -1.0) and events.is_empty():
							pushed[0] += 1
							if pushed[0] > 30:
								reached["plankless edge"] = true
						if absf(sim.warden.position.x + 2.2) < 0.001:
							reached["left rail"] = true
						if absf(sim.warden.position.x - 2.2) < 0.001:
							reached["right rail"] = true
						if absf(along - (length + 3.7)) < 0.001:
							reached["landing's back"] = true)
			_check("bot: walk, %d sections, seed %d, pushes over 30 ticks at the plankless edge, meets both rails and the landing's back"
					% [sections, night_seed], reached.size() == 4, str(reached.keys()))


func _test_strip_reaches_its_cases() -> void:
	# Story 1.4 T7: the strip path's script really produces each case it is written for, on both
	# nights and three seeds. Each case is told from events, commands and state here, not taken on
	# trust. The script alone is run (strip_script): the wander's random taps would reach some of
	# these by luck. What cancelled a hold is read from the commands of that tick, never guessed
	# from the mode.
	var wanted: PackedStringArray = [
		"NO_ACTION_HERE", "NO_PLANK_IN_HAND", "DECK_FULL", "LAST_SECTION_MINIMUM", "NO_PLANKS_LEFT",
		"strip", "rail strip", "town rail at 4", "re-lay", "re-lay onto a bare deck",
		"cancel by letting go", "cancel by walking", "cancel by a second press", "last plank underfoot",
		"edged off it toward the town (GD-68)", "forearm raised", "walked with the forearm up",
		"hammer ignored with the forearm up", "forearm lowered",
	]
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		for night_seed: int in [1, 2, 3]:
			var reached: Dictionary[String, bool] = {}
			var hold_from: Array[Vector3] = [Vector3.ZERO]
			var bared_under: Array[int] = [0]
			var last_at: Array[Vector3] = [Vector3.ZERO]
			var was_raised: Array[bool] = [false]
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var script_faults: WatchFaults = WatchFaults.new()
			NightBot.strip_script(def, night_seed, script_faults,
					func(events: Array[NightEvent], sim: NightSim) -> void:
						var along: float = sim.warden.position.z + length
						var pressed: bool = false
						var let_go: bool = false
						for cmd: NightCommand in sim.commands:
							if cmd.input == NightTypes.HandInput.HAMMER:
								pressed = pressed or cmd.kind == NightCommand.Kind.PRESS
								let_go = let_go or cmd.kind == NightCommand.Kind.RELEASE
						for event: NightEvent in events:
							match event.kind:
								NightEvent.Kind.REFUSED:
									reached[NightTypes.Reason.find_key(event.reason)] = true
								NightEvent.Kind.HOLD_STARTED:
									hold_from[0] = sim.warden.position
								NightEvent.Kind.HOLD_CANCELLED:
									var moved: float = Vector2(sim.warden.position.x - hold_from[0].x,
											sim.warden.position.z - hold_from[0].z).length()
									if sim.holds == NightTypes.Holds.PRESS_ONCE and pressed and not let_go and moved <= 0.5:
										reached["cancel by a second press"] = true
									elif sim.holds == NightTypes.Holds.HOLD and moved > 0.5 and not pressed and not let_go:
										reached["cancel by walking"] = true
									elif sim.holds == NightTypes.Holds.HOLD and let_go and not pressed and moved <= 0.5:
										reached["cancel by letting go"] = true
								NightEvent.Kind.PLANK_STRIPPED:
									reached["strip"] = true
									if sim.span.planks(event.section) == 0 and along > (event.section - 1) * 5.0 \
											and along < event.section * 5.0:
										reached["last plank underfoot"] = true
										bared_under[0] = event.section
								NightEvent.Kind.EDGING_ENDED:
									# GD-68: begun on the strip's tick, ended 0.3 m onto the next section toward
									# the town (or a walking step past it: the bot pushes on to its goal).
									if event.section == bared_under[0] and along >= event.section * 5.0 + 0.3 - 0.001 \
											and along <= event.section * 5.0 + 0.3 + STEP + 0.001:
										reached["edged off it toward the town (GD-68)"] = true
									bared_under[0] = 0
								NightEvent.Kind.RAIL_STRIPPED:
									reached["rail strip"] = true
									if event.section == sections and sim.span.planks(sections) == 4:
										reached["town rail at 4"] = true
								NightEvent.Kind.PLANK_RELAID:
									reached["re-lay"] = true
									if sim.span.planks(event.section) == 1:
										reached["re-lay onto a bare deck"] = true
						if sim.hands.forearm_raised:
							reached["forearm raised"] = true
							if not sim.warden.position.is_equal_approx(last_at[0]):
								reached["walked with the forearm up"] = true
							for cmd: NightCommand in sim.commands:
								if cmd.kind == NightCommand.Kind.PRESS and cmd.input == NightTypes.HandInput.HAMMER \
										and events.is_empty():
									reached["hammer ignored with the forearm up"] = true
						elif was_raised[0]:
							reached["forearm lowered"] = true
						was_raised[0] = sim.hands.forearm_raised
						last_at[0] = sim.warden.position)
			var missing: PackedStringArray = []
			for case: String in wanted:
				if not reached.has(case):
					missing.append(case)
			_check("bot: strip's script, %d sections, seed %d, reaches every case" % [sections, night_seed],
					missing.is_empty(), str(missing))
			_check("bot: strip's script, %d sections, seed %d: no fault" % [sections, night_seed],
					script_faults.total() == 0, str(script_faults.codes()))


func _test_a_walk_that_cannot_arrive_is_a_fault() -> void:
	# The bot's own walk: section 1 is open with the far pier beyond, so a walk from the landing to
	# along 2.5 (on section 1) stops at along 5.3 (story 1.3 D1; story 1.6 AC 9: no edging begins) and
	# never arrives: bot.walk_lost, once the guard runs out.
	var start: StartState = StartState.new()
	start.planks = {1: 0}
	var sim: NightSim = _sim_with(_def_with(start), 1)
	var no_check: Callable = func(_events: Array[NightEvent], _sim: NightSim) -> void: pass
	_expect_begin()
	NightBot._go_to(sim, 0.0, 2.5, no_check)
	_expect_end("bot: a walk that cannot arrive is bot.walk_lost", [["ERROR", "bot.walk_lost", 1]])
	_check("bot: counted once, the warden left at the open section's edge (along 5.3)",
			_faults.count(&"bot.walk_lost") == 1 and absf(sim.warden.position.z + 30.0 - 5.3) < 0.001,
			str(sim.warden.position))
	NightBot._go_to(sim, 0.0, 12.5, no_check)
	_check("bot: a walk that arrives reports nothing more", _faults.count(&"bot.walk_lost") == 1
			and absf(sim.warden.position.z + 30.0 - 12.5) < 0.001, str(sim.warden.position))


func _test_until_climbing_waits_for_the_climb() -> void:
	# Code review 2026-11-22: the bot's wait for a fall asks for the climb itself. Before, it asked
	# for "not walking" and so returned at once while the warden was edging, and could never report.
	# Section 3 open, nothing on it: pushed into from 15.3, the edging runs 240 ticks and nothing
	# falls, so the wait runs its whole guard and reports bot.walk_lost.
	var start: StartState = StartState.new()
	start.planks = {3: 0}
	start.warden_along = 15.3
	var sim: NightSim = _sim_with(_def_with(start), 1)
	var no_check: Callable = func(_events: Array[NightEvent], _sim: NightSim) -> void: pass
	NightBot._until_moving(sim, Vector2(0.0, -1.0), no_check)
	var began: int = sim.tick
	_expect_begin()
	NightBot._until_climbing(sim, no_check)
	_expect_end("bot: waiting for a fall that never comes is bot.walk_lost", [["ERROR", "bot.walk_lost", 1]])
	_check("bot: the wait began while edging (tick 31) and ran its whole guard, not returning at once",
			began == 31 and sim.tick == began + NightBot.WALK_GUARD and _faults.count(&"bot.walk_lost") == 1,
			"%d %d" % [began, sim.tick])
	# With 3 weights on it the section falls on tick 120 (GDD Game Mechanics 2) under the edging
	# warden: the wait ends on the tick after the catch, with no fault.
	start = StartState.new()
	start.planks = {3: 0}
	start.weights = {3: 3}
	start.warden_along = 15.3
	sim = _sim_with(_def_with(start), 1)
	NightBot._until_moving(sim, Vector2(0.0, -1.0), no_check)
	NightBot._until_climbing(sim, no_check)
	_check("bot: with a fall on tick 120 the wait ends there, climbing, with no fault", sim.tick == 121
			and sim.warden.move == WardenState.Move.CLIMBING and _faults.total() == 0, "%d %s" % [sim.tick, _faults.codes()])


func _test_strip_needs_four_sections() -> void:
	# The strip path's sections (the town, two before it, three before it) fold into one another on
	# a shorter span: a fault, and nothing is run.
	var ticks: Array[int] = [0]
	var faults: WatchFaults = WatchFaults.new()
	_expect_begin()
	var sim: NightSim = NightBot.strip(_def_with(StartState.new(), 3), 1, faults,
			func(_events: Array[NightEvent], _sim: NightSim) -> void:
				ticks[0] += 1)
	_expect_end("bot: strip on 3 sections is bot.bad_def", [["ERROR", "bot.bad_def", 1]])
	_check("bot: and it runs nothing", faults.count(&"bot.bad_def") == 1 and ticks[0] == 0 and sim.tick == 0,
			"%d ticks" % ticks[0])



func _test_overload_needs_four_sections() -> void:
	var ticks: Array[int] = [0]
	var faults: WatchFaults = WatchFaults.new()
	_expect_begin()
	var sim: NightSim = NightBot.overload(_def_with(StartState.new(), 3), 1, faults,
			func(_events: Array[NightEvent], _sim: NightSim) -> void:
				ticks[0] += 1)
	_expect_end("bot: overload on 3 sections is bot.bad_def", [["ERROR", "bot.bad_def", 1]])
	_check("bot: and it runs nothing", faults.count(&"bot.bad_def") == 1 and ticks[0] == 0 and sim.tick == 0,
			"%d ticks" % ticks[0])


func _test_overload_reaches_its_cases() -> void:
	# Story 1.5 T8: the overload path's script really produces each case it is written for, on both
	# nights and three seeds, each told from events, commands and state here, not taken on trust:
	# a load is the test weights (1 each) and a strength the planks, read from the state, never
	# asked of SpanRules (the rule may not be its own judge).
	# GDD Game Mechanics 2: a fall comes 120 ticks after GROAN_STARTED; the climb back lasts 300.
	# Decision D2: a warden beside the gap ends 0.3 m from it; D3: the climb ends 0.3 m in.
	var wanted: PackedStringArray = [
		"creak started", "creak stopped", "groan started", "groan stopped", "weight lifted",
		"fell with nobody on it", "weights gone and parts lost on it", "step back",
		"a hold on it cancelled on F + 1", "one that would have completed then", "fell under the warden",
		"the forearm lowered by the fall", "presses ignored while climbing", "move ignored while climbing",
		"climbed onto a section", "climbed onto the landing", "the town section fell", "NO_ACTION_HERE at a gap",
	]
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		for night_seed: int in [1, 2, 3]:
			var reached: Dictionary[String, bool] = {}
			# Section -> the tick its groan started, the tick it fell.
			var groaned: Dictionary[int, int] = {}
			var fell_on: Dictionary[int, int] = {}
			# The running hold: [section, the tick it began, its length]; the last feet and forearm.
			var hold: Array[int] = [0, 0, 0]
			var last_at: Array[Vector3] = [Vector3.ZERO]
			var was_raised: Array[bool] = [false]
			# Section -> its test weights at the end of the tick before.
			var weights_were: Dictionary[int, int] = {}
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var script_faults: WatchFaults = WatchFaults.new()
			NightBot.overload_script(def, night_seed, script_faults,
					func(events: Array[NightEvent], sim: NightSim) -> void:
						var tick: int = sim.tick - 1
						var along: float = sim.warden.position.z + length
						var before: float = last_at[0].z + length
						var caught: bool = false
						for event: NightEvent in events:
							var n: int = event.section
							match event.kind:
								NightEvent.Kind.CREAK_STARTED:
									if sim.span.weights(n) > 0 and sim.span.weights(n) == sim.span.planks(n):
										reached["creak started"] = true
								NightEvent.Kind.CREAK_STOPPED:
									if sim.span.weights(n) != sim.span.planks(n):
										reached["creak stopped"] = true
								NightEvent.Kind.GROAN_STARTED:
									if sim.span.weights(n) > sim.span.planks(n):
										reached["groan started"] = true
										groaned[n] = tick
								NightEvent.Kind.GROAN_STOPPED:
									if sim.span.weights(n) <= sim.span.planks(n) and tick - groaned.get(n, -1000) < 120:
										reached["groan stopped"] = true
								NightEvent.Kind.WEIGHT_LIFTED:
									if sim.span.weights(n) == weights_were.get(n, -1) - 1:
										reached["weight lifted"] = true
								NightEvent.Kind.SECTION_FELL:
									fell_on[n] = tick
									if groaned.get(n, -1000) == tick - 120 and sim.span.weights(n) == 0 \
											and sim.span.planks(n) == 0 and not sim.span.rail_standing(n, NightTypes.Side.LEFT) \
											and not sim.span.rail_standing(n, NightTypes.Side.RIGHT):
										reached["weights gone and parts lost on it"] = true
									if n == sections:
										reached["the town section fell"] = true
								NightEvent.Kind.HOLD_STARTED:
									hold[0] = n
									hold[1] = tick
									hold[2] = sim.hands.ticks_total
								NightEvent.Kind.HOLD_CANCELLED:
									if fell_on.get(n, -1) == tick - 1 and hold[0] == n:
										reached["a hold on it cancelled on F + 1"] = true
										if hold[1] + hold[2] == tick:
											reached["one that would have completed then"] = true
								NightEvent.Kind.WARDEN_CAUGHT:
									caught = true
									if fell_on.get(n, -1) == tick and before > (n - 1) * 5.0 and before < n * 5.0:
										reached["fell under the warden"] = true
								NightEvent.Kind.WARDEN_CLIMBED:
									if n > 0 and absf(along - ((n - 1) * 5.0 + 0.3)) < 0.001:
										reached["climbed onto a section"] = true
									if n == 0 and absf(along - (length + 0.3)) < 0.001:
										reached["climbed onto the landing"] = true
								NightEvent.Kind.REFUSED:
									if event.reason == NightTypes.Reason.NO_ACTION_HERE and _view_meets_a_gap(sim, length):
										reached["NO_ACTION_HERE at a gap"] = true
						# A section fell this tick and nobody was caught: nobody was on it. D2: a warden
						# who stood within 0.3 m of its town edge ends this tick 0.3 m from it.
						for n: int in fell_on:
							if fell_on[n] == tick and not caught:
								reached["fell with nobody on it"] = true
								if absf(along - (n * 5.0 + 0.3)) < 0.001 and before < n * 5.0 + 0.3 - 0.001:
									reached["step back"] = true
						var climbing: bool = not WardenRules.walking(sim) and not caught
						var tab_let_go: bool = sim.commands.any(func(cmd: NightCommand) -> bool:
								return cmd.kind == NightCommand.Kind.RELEASE and cmd.input == NightTypes.HandInput.FOREARM)
						if climbing and was_raised[0] and not sim.hands.forearm_raised and not tab_let_go:
							reached["the forearm lowered by the fall"] = true
						if climbing:
							var pressed: bool = sim.commands.any(func(cmd: NightCommand) -> bool:
									return cmd.kind == NightCommand.Kind.PRESS)
							if pressed and events.is_empty() and not sim.hands.holding() and not sim.hands.forearm_raised:
								reached["presses ignored while climbing"] = true
							if sim.move_wish != Vector2.ZERO and sim.warden.position == last_at[0]:
								reached["move ignored while climbing"] = true
						was_raised[0] = sim.hands.forearm_raised
						last_at[0] = sim.warden.position
						for n: int in range(1, sections + 1):
							weights_were[n] = sim.span.weights(n))
			var missing: PackedStringArray = []
			for case: String in wanted:
				if not reached.get(case, false):
					missing.append(case)
			_check("bot: overload's script, %d sections, seed %d, reaches every case" % [sections, night_seed],
					missing.is_empty(), str(missing))
			_check("bot: overload's script, %d sections, seed %d: no fault" % [sections, night_seed],
					script_faults.total() == 0, str(script_faults.codes()))


## Worked out here, not asked of LookRules: the view line from the eye (1.6 m above the feet)
## meets the deck plane (y 0) within the 2 m reach over a section that has fallen.
func _view_meets_a_gap(sim: NightSim, length: float) -> bool:
	var eye: Vector3 = sim.warden.position + Vector3(0.0, 1.6, 0.0)
	var dir: Vector3 = Vector3(-sin(sim.yaw) * cos(sim.pitch), sin(sim.pitch), -cos(sim.yaw) * cos(sim.pitch))
	if dir.y >= 0.0:
		return false
	var t: float = -eye.y / dir.y
	if t > 2.0:
		return false
	var along: float = eye.z + dir.z * t + length
	var n: int = floori(along / 5.0) + 1
	return n >= 1 and n <= sim.def.section_count and sim.span.fallen(n)


func _test_gaps_and_beams_need_four_sections() -> void:
	for path: Callable in [NightBot.gaps, NightBot.beams]:
		var ticks: Array[int] = [0]
		var faults: WatchFaults = WatchFaults.new()
		_expect_begin()
		var sim: NightSim = path.call(_def_with(StartState.new(), 3), 1, faults,
				func(_events: Array[NightEvent], _sim: NightSim) -> void:
					ticks[0] += 1)
		_expect_end("bot: %s on 3 sections is bot.bad_def" % path.get_method(), [["ERROR", "bot.bad_def", 1]])
		_check("bot: and %s runs nothing" % path.get_method(), faults.count(&"bot.bad_def") == 1 and ticks[0] == 0
				and sim.tick == 0, "%d ticks" % ticks[0])


## The move cases common to gaps and beams, told here from events and positions: each _STARTED and
## _ENDED is noted as "kind sN tick", so a test can find chained pairs on one tick.
func _note_moves(events: Array[NightEvent], tick: int, log: Array[String]) -> void:
	for event: NightEvent in events:
		match event.kind:
			NightEvent.Kind.EDGING_STARTED, NightEvent.Kind.EDGING_ENDED, NightEvent.Kind.CROSSING_STARTED, \
					NightEvent.Kind.CROSSING_ENDED, NightEvent.Kind.WARDEN_CAUGHT, NightEvent.Kind.WARDEN_CLIMBED:
				log.append("%s s%d %d" % [NightEvent.Kind.find_key(event.kind), event.section, tick])


## True when `log` holds `first` and then `second` on the same tick, `first` ending `length` ticks
## after `start` began (each "KIND sN"): a chained pair, the first lasting `length`.
func _chained(log: Array[String], start: String, first: String, second: String, length: int) -> bool:
	for i: int in range(log.size() - 1):
		var a: PackedStringArray = log[i].split(" ")
		var b: PackedStringArray = log[i + 1].split(" ")
		if "%s %s" % [a[0], a[1]] != first or "%s %s" % [b[0], b[1]] != second or a[2] != b[2]:
			continue
		for j: int in range(i - 1, -1, -1):
			var s: PackedStringArray = log[j].split(" ")
			if "%s %s" % [s[0], s[1]] == start:
				if int(a[2]) - int(s[2]) == length:
					return true
				break  # This pair is not it; a later one may be.
	return false


func _test_gaps_reaches_its_cases() -> void:
	# Story 1.6 T8: the gaps path's script, on both nights and three seeds. GDD Game Mechanics 2: a gap
	# is crossed in 8 s (480 ticks); D1: 30 ticks of pushing begin nothing, the 31st begins the move.
	var wanted: PackedStringArray = [
		"30 ticks of pushing begin nothing", "a hold cancelled as a crossing begins", "c crossed toward the far pier",
		"a crossed right after c", "onto b", "a crossed back toward the town", "c crossed right after a", "onto the town section",
	]
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		var town: int = sections
		var c: int = town - 1
		var a: int = town - 2
		var b: int = town - 3
		if sections == 6:
			wanted.append("an open section creaking under 2")
		for night_seed: int in [1, 2, 3]:
			var reached: Dictionary[String, bool] = {}
			var log: Array[String] = []
			var pushes: Array[int] = [0]
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var script_faults: WatchFaults = WatchFaults.new()
			NightBot.gaps_script(def, night_seed, script_faults,
					func(events: Array[NightEvent], sim: NightSim) -> void:
						var tick: int = sim.tick - 1
						var along: float = sim.warden.position.z + length
						_note_moves(events, tick, log)
						# The stop before c is the town section's far-pier end, 0.3 m in.
						var at_stop: bool = absf(along - ((town - 1) * 5.0 + 0.3)) < 0.001
						if at_stop and sim.move_wish == Vector2(0.0, -1.0) and events.is_empty():
							pushes[0] += 1
						else:
							if pushes[0] == 30 and at_stop and sim.move_wish == Vector2.ZERO and WardenRules.walking(sim):
								reached["30 ticks of pushing begin nothing"] = true
							pushes[0] = 0
						var kinds: Array[NightEvent.Kind] = _kinds(events)
						if kinds.has(NightEvent.Kind.CROSSING_STARTED) and kinds.has(NightEvent.Kind.HOLD_CANCELLED) \
								and kinds.find(NightEvent.Kind.CROSSING_STARTED) < kinds.find(NightEvent.Kind.HOLD_CANCELLED):
							reached["a hold cancelled as a crossing begins"] = true
						for event: NightEvent in events:
							if event.kind == NightEvent.Kind.CREAK_STARTED and event.section == 1 and sim.span.planks(1) == 0 \
									and sim.span.weights(1) == 2 and not sim.span.fallen(1):
								reached["an open section creaking under 2"] = true
							# The way of a crossing, from where it begins: c from its town end (toward
							# the far pier), a from its far-pier end (back toward the town).
							if event.kind == NightEvent.Kind.CROSSING_STARTED and event.section == c \
									and absf(along - c * 5.0) < 0.001:
								reached["c crossed toward the far pier"] = true
							if event.kind == NightEvent.Kind.CROSSING_STARTED and event.section == a \
									and absf(along - (a - 1) * 5.0) < 0.001:
								reached["a crossed back toward the town"] = true
							if event.kind == NightEvent.Kind.CROSSING_ENDED and event.section == a \
									and absf(along - (b * 5.0 - 0.3)) < 0.001:
								reached["onto b"] = true
							if event.kind == NightEvent.Kind.CROSSING_ENDED and event.section == c \
									and absf(along - (c * 5.0 + 0.3)) < 0.001:
								reached["onto the town section"] = true)
			if _chained(log, "CROSSING_STARTED s%d" % c, "CROSSING_ENDED s%d" % c, "CROSSING_STARTED s%d" % a, 480):
				reached["a crossed right after c"] = true
			if _chained(log, "CROSSING_STARTED s%d" % a, "CROSSING_ENDED s%d" % a, "CROSSING_STARTED s%d" % c, 480):
				reached["c crossed right after a"] = true
			var missing: PackedStringArray = []
			for case: String in wanted:
				if not reached.has(case):
					missing.append(case)
			_check("bot: gaps' script, %d sections, seed %d, reaches every case" % [sections, night_seed],
					missing.is_empty(), "%s %s" % [missing, log])
			_check("bot: gaps' script, %d sections, seed %d: no fault" % [sections, night_seed],
					script_faults.total() == 0, str(script_faults.codes()))
		wanted.erase("an open section creaking under 2")


func _test_beams_reaches_its_cases() -> void:
	# Story 1.6 T8: the beams path's script, on both nights and three seeds. GDD Game Mechanics 2: an
	# open section is edged in 4 s (240 ticks), its side beams carry 2 (3 weights groan, and it falls
	# 120 ticks later); GD-68: from mid section (2.5 m left) the edging lasts 120 ticks; D3: a warden
	# 0.1 m beside a section that goes open ends 0.3 m from it; GD-69: a re-lay onto an open section.
	var wanted: PackedStringArray = [
		"an open section groaning under 3", "edged into an open section", "caught as it fell under the beam",
		"climbed back onto c", "last plank underfoot: edged toward the town in 120 ticks", "re-laid onto an open section",
		"walked over the re-laid section", "stepped back from a section that went open", "an edging chained into a crossing",
		"a crossing chained into an edging",
	]
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		var town: int = sections
		var c: int = town - 1
		var a: int = town - 2
		for night_seed: int in [1, 2, 3]:
			var reached: Dictionary[String, bool] = {}
			var log: Array[String] = []
			var last_at: Array[Vector3] = [Vector3.ZERO]
			var relaid: Array[bool] = [false]
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var script_faults: WatchFaults = WatchFaults.new()
			NightBot.beams_script(def, night_seed, script_faults,
					func(events: Array[NightEvent], sim: NightSim) -> void:
						var tick: int = sim.tick - 1
						var along: float = sim.warden.position.z + length
						var before: float = last_at[0].z + length
						_note_moves(events, tick, log)
						for event: NightEvent in events:
							var n: int = event.section
							match event.kind:
								NightEvent.Kind.GROAN_STARTED:
									if sim.span.planks(n) == 0 and not sim.span.fallen(n) and sim.span.weights(n) == 3:
										reached["an open section groaning under 3"] = true
								NightEvent.Kind.EDGING_STARTED:
									if n == a and absf(before - (c - 1) * 5.0 - 0.3) < 0.001:
										reached["edged into an open section"] = true
								NightEvent.Kind.WARDEN_CAUGHT:
									if n == a and log.has("EDGING_STARTED s%d %d" % [a, tick - 90]):
										reached["caught as it fell under the beam"] = true
								NightEvent.Kind.WARDEN_CLIMBED:
									if n == c and absf(along - ((c - 1) * 5.0 + 0.3)) < 0.001:
										reached["climbed back onto c"] = true
								NightEvent.Kind.EDGING_ENDED:
									var began: String = "EDGING_STARTED s%d %d" % [n, tick - 120]
									if n == c and log.has(began) and absf(along - (c * 5.0 + 0.3)) < 0.001:
										reached["last plank underfoot: edged toward the town in 120 ticks"] = true
								NightEvent.Kind.PLANK_RELAID:
									if n == c and sim.span.planks(c) == 1 and not sim.span.fallen(c):
										reached["re-laid onto an open section"] = true
										relaid[0] = true
								NightEvent.Kind.PLANK_STRIPPED:
									if n == c and sim.span.planks(c) == 0 and before > c * 5.0 and before < c * 5.0 + 0.3 \
											and absf(along - (c * 5.0 + 0.3)) < 0.001 and WardenRules.walking(sim):
										reached["stepped back from a section that went open"] = true
						if relaid[0] and WardenRules.walking(sim) and along < (c - 1) * 5.0 + 0.5 and along > (c - 1) * 5.0:
							reached["walked over the re-laid section"] = true
							relaid[0] = false
						last_at[0] = sim.warden.position)
			if _chained(log, "EDGING_STARTED s%d" % c, "EDGING_ENDED s%d" % c, "CROSSING_STARTED s%d" % a, 240):
				reached["an edging chained into a crossing"] = true
			if _chained(log, "CROSSING_STARTED s%d" % a, "CROSSING_ENDED s%d" % a, "EDGING_STARTED s%d" % c, 480):
				reached["a crossing chained into an edging"] = true
			var missing: PackedStringArray = []
			for case: String in wanted:
				if not reached.has(case):
					missing.append(case)
			_check("bot: beams' script, %d sections, seed %d, reaches every case" % [sections, night_seed],
					missing.is_empty(), "%s %s" % [missing, log])
			_check("bot: beams' script, %d sections, seed %d: no fault" % [sections, night_seed],
					script_faults.total() == 0, str(script_faults.codes()))


# --- Story 2.2: the cries path and the checks of AC 7 ---------------------------------------------

func _test_cries_reaches_its_cases() -> void:
	# Story 2.2 T8: the cries path, on both nights and three seeds. Six warnings, in this order, with
	# `a` = section 2 and `b` = the last section but one (5 of 6, 3 of 4), due on ticks 30, 90, 150,
	# 420, 600 and 700. Story 2.5: the second and the third wait for the 90 ticks after the start
	# before them, so the six start on 30, 120, 210, 420, 600 and 700, and each ends its full length
	# later (GDD: 6 s, 8 s, 40 s). Four are held at once from tick 700 to 780 and never five. The
	# path runs 3060 ticks, so every warning ends. Meanwhile the bot walks toward the far pier and
	# back and turns its view every tick.
	# Story 2.3 D6: each tick also goes through _each_tick(), whose distance check leaves its count
	# and the least and greatest distance loss it saw; the reach checks below read them.
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		var b: int = sections - 1
		var grappler: int = NightTypes.DeadKind.GRAPPLER
		var diver: int = NightTypes.DeadKind.DIVER
		var nest: int = NightTypes.DeadKind.NEST
		# [dead id, kind, section, side, along, the tick it starts, the tick it ends]
		var want: Array[Array] = [
			[1, grappler, 2, NightTypes.Side.LEFT, 7.5, 30, 390],
			[2, diver, b, NightTypes.Side.LEFT, b * 5.0 - 2.5, 120, 600],
			[3, nest, 0, NightTypes.Side.LEFT, 0.0, 210, 2610],
			[4, grappler, b, NightTypes.Side.RIGHT, b * 5.0 - 2.5, 420, 780],
			[5, nest, 0, NightTypes.Side.LEFT, length, 600, 3000],
			[6, diver, 2, NightTypes.Side.LEFT, 7.5, 700, 1180],
		]
		for night_seed: int in [1, 2, 3]:
			var started: Array[Array] = []
			var ends: Dictionary[int, int] = {}
			var held: Dictionary[int, int] = {}
			var waited: Array[Array] = []
			var alongs: Array[float] = []
			var yaws: Dictionary[float, bool] = {}
			var still: Array[int] = [0]
			var last_yaw: Array[float] = [INF]
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var faults: WatchFaults = WatchFaults.new()
			_reset_run()
			_broken = []
			_want_planks = sections * 8
			_want_ropes = sections * 2
			_length = length
			var sim: NightSim = NightBot.cries(def, night_seed, faults,
					func(events: Array[NightEvent], night: NightSim) -> void:
						_each_tick(events, night)
						var tick: int = night.tick - 1
						for event: NightEvent in events:
							if event.kind == NightEvent.Kind.WARNING_STARTED:
								started.append([event.dead_id, event.dead_kind, event.section, event.side, event.along, tick])
							elif event.kind == NightEvent.Kind.WARNING_ENDED:
								ends[event.dead_id] = tick
							elif event.kind == NightEvent.Kind.WARNING_HELD:
								waited.append([tick, event.dead_kind, event.section, event.dead_id])
						held[tick] = night.dead.size()
						alongs.append(night.warden.position.z + length)
						if night.yaw == last_yaw[0]:
							still[0] += 1
						last_yaw[0] = night.yaw
						yaws[snappedf(wrapf(night.yaw, -PI, PI), 0.5)] = true)
			var label: String = "bot: cries, %d sections, seed %d" % [sections, night_seed]
			var got: Array[Array] = []
			for row: Array in started:
				got.append(row + [ends.get(row[0], -1)])
			var same: bool = got.size() == want.size()
			for i: int in mini(got.size(), want.size()):
				same = same and got[i].slice(0, 4) == want[i].slice(0, 4) and is_equal_approx(got[i][4], want[i][4]) \
						and got[i].slice(5) == want[i].slice(5)
			_check("%s: its six warnings start and end on their ticks, at their places" % label, same, str(got))
			# Story 2.5: the two that waited said so once, on the tick each was due, with no id yet.
			_check("%s: the Diver (due on 90) and the far pier's nest (due on 150) each emit WARNING_HELD on their due tick" % label,
					waited == [[90, diver, b, 0], [150, nest, 0, 0]], str(waited))
			_check("%s: the gate's check looked at every tick, and all six started through it" % label, _gate_checked == 3060
					and _gate != null and _gate.started() == 6 and _gate.due_count() == 6, str(_gate_checked))
			var four: bool = true
			var most: int = 0
			for tick: int in held:
				most = maxi(most, held[tick])
				four = four and (held[tick] == 4) == (tick >= 700 and tick < 780)
			_check("%s: four are held at once from tick 700 to 780, and never five" % label, four and most == 4, str(most))
			_check("%s: it runs 3060 ticks and every warning has ended" % label, sim.tick == 3060 and sim.dead.is_empty()
					and sim.voices.values() == [0, 0, 0, 0], "%d %s" % [sim.tick, sim.voices.values()])
			# It walks the whole span (story 2.3 D6): from the landing to within 0.5 m of the far pier's
			# end (the feet stop 0.3 m short of it), and back to within 2 m of where it started; and the
			# view turns on every tick, through the whole circle.
			var farthest: float = alongs.min()
			_check("%s: the bot walks from the landing to within 0.5 m of the far pier's end and comes back" % label,
					alongs[0] > length and farthest <= 0.5 and farthest >= 0.0
					and absf(alongs[alongs.size() - 1] - alongs[0]) < 2.0,
					"%f %f %f" % [alongs[0], farthest, alongs[alongs.size() - 1]])
			# Story 2.3 AC 4, D6: the per-tick checks found nothing, and they looked: at the rule's and
			# at the mix's distance loss for each warning on each tick of its length (360 + 480 + 2400
			# + 360 + 2400 + 480 = 6480 ticks, twice).
			_check("%s: every tick's checks found nothing" % label, _broken.is_empty(), " | ".join(_broken))
			_check("%s: the distance loss was checked 12960 times, twice for each warning on each of its ticks" % label,
					_distance_checked == 12960, str(_distance_checked))
			# What they reached. The greatest: the bot passes level with a cry (under 0.1 dB of loss).
			# The least, on six sections: the cap, -15 dB (the far pier's nest starts on tick 210, while
			# the bot is 27.1 m from that pier's end; 25 m is the cap). On four sections the cap is never
			# reached: the longest distance there is the far pier's nest (ticks 210 to 2610) heard from the
			# landing's town edge, which the bot is back at from tick 2532: the landing is 4 m long
			# beyond the span's 20 m and the feet stop 0.3 m short of its edge, so 23.7 m from the far
			# pier's end, and 23.7 x 0.6 = 14.22 dB.
			_check("%s: the greatest distance gain seen is above -0.1 dB (the bot passes level with a cry)" % label,
					_distance_greatest > -0.1 and _distance_greatest <= 0.0, str(_distance_greatest))
			if sections == 6:
				_check("%s: the least distance gain seen is -15.0 dB (the cap is reached)" % label, _distance_least == -15.0,
						str(_distance_least))
			else:
				_check("%s: the least distance gain seen is -14.22 dB (23.7 m: the cap is never reached)" % label,
						absf(_distance_least + 14.22) < 0.001 and _distance_least > -15.0 and _distance_least < -12.0,
						str(_distance_least))
			_check("%s: the view turns on every tick, through the whole circle" % label, still[0] == 0 and yaws.size() >= 12,
					"%d %d" % [still[0], yaws.size()])
			_check("%s: no fault" % label, faults.total() == 0, str(faults.codes()))


func _test_the_warning_checks_can_fail() -> void:
	# Each check of AC 7 on the events, given a wrong event by hand: it must say so.
	var grappler: int = NightTypes.DeadKind.GRAPPLER
	var make: Callable = func(kind: NightEvent.Kind, dead_id: int, dead_kind: int, slot: int, sound: StringName) -> NightEvent:
		var event: NightEvent = NightEvent.make(kind)
		event.dead_id = dead_id
		event.dead_kind = dead_kind
		event.slot = slot
		event.sound = sound
		return event
	var started: NightEvent = make.call(NightEvent.Kind.WARNING_STARTED, 1, grappler, 0, &"")
	var cry: NightEvent = make.call(NightEvent.Kind.CRY_STARTED, 1, grappler, 1, &"cry_below")
	var ended: NightEvent = make.call(NightEvent.Kind.WARNING_ENDED, 1, grappler, 1, &"")
	var warned: Dictionary[int, Array] = {}
	var good: Array[NightEvent] = [started, cry]
	_check("checks: a good start and cry are no problem", _warning_problems(good, 30, warned).is_empty() and warned.has(1))
	var end_only: Array[NightEvent] = [ended]
	_check("checks: its end 360 ticks later is no problem, and the record is cleared",
			_warning_problems(end_only, 390, warned).is_empty() and warned.is_empty())
	# The length: a tick early, a tick late, and each kind's own length.
	for case: Array in [[grappler, 359], [grappler, 361], [NightTypes.DeadKind.DIVER, 360], [NightTypes.DeadKind.DIVER, 479],
			[NightTypes.DeadKind.NEST, 480], [NightTypes.DeadKind.NEST, 2401]]:
		warned = {1: [30, case[0]]}
		var found: PackedStringArray = _warning_problems(end_only, 30 + (case[1] as int), warned)
		_check("checks: a %s's warning of %d ticks is a problem" % [NightTypes.DeadKind.find_key(case[0]), case[1]],
				found.size() == 1 and found[0].contains("lasted %d ticks" % case[1]), str(found))
	for case: Array in [[grappler, 360], [NightTypes.DeadKind.DIVER, 480], [NightTypes.DeadKind.NEST, 2400]]:
		warned = {1: [30, case[0]]}
		_check("checks: a %s's warning of %d ticks is none" % [NightTypes.DeadKind.find_key(case[0]), case[1]],
				_warning_problems(end_only, 30 + (case[1] as int), warned).is_empty())
	warned = {}
	var found: PackedStringArray = _warning_problems(end_only, 390, warned)
	_check("checks: an end with no start is a problem", found.size() == 1 and found[0].contains("no start"), str(found))
	warned = {1: [30, grappler]}
	var again: Array[NightEvent] = [started]
	found = _warning_problems(again, 40, warned)
	_check("checks: a warning started twice is a problem", found.size() == 1 and found[0].contains("twice"), str(found))
	# The slot of a cry: 0 and 5 are not slots of the audio node; 1 and 4 are.
	for slot: int in [0, 5, -1]:
		warned = {1: [30, grappler]}
		var bad: Array[NightEvent] = [make.call(NightEvent.Kind.CRY_STARTED, 1, grappler, slot, &"cry_below")]
		found = _warning_problems(bad, 30, warned)
		_check("checks: a cry in slot %d is a problem" % slot, found.size() == 1 and found[0].contains("slot %d" % slot), str(found))
	for slot: int in [1, 4]:
		warned = {1: [30, grappler]}
		var fine: Array[NightEvent] = [make.call(NightEvent.Kind.CRY_STARTED, 1, grappler, slot, &"cry_below")]
		_check("checks: a cry in slot %d is none" % slot, _warning_problems(fine, 30, warned).is_empty())
	# The sound: one with no row, on any kind; and a cry with none at all.
	warned = {1: [30, grappler]}
	var no_row: Array[NightEvent] = [make.call(NightEvent.Kind.CRY_STARTED, 1, grappler, 1, &"cry_nowhere")]
	found = _warning_problems(no_row, 30, warned)
	_check("checks: a cry whose sound has no row is a problem", found.size() == 1 and found[0].contains("no row"), str(found))
	var other: Array[NightEvent] = [make.call(NightEvent.Kind.CREAK_STARTED, 0, -1, 0, &"creak_nowhere")]
	found = _warning_problems(other, 30, warned)
	_check("checks: so is any other event's", found.size() == 1 and found[0].contains("no row"), str(found))
	var silent: Array[NightEvent] = [make.call(NightEvent.Kind.CRY_STARTED, 1, grappler, 1, &"")]
	found = _warning_problems(silent, 30, warned)
	_check("checks: a cry with no sound is a problem", found.size() == 1 and found[0].contains("no sound"), str(found))
	warned = {}
	var orphan: Array[NightEvent] = [cry]
	found = _warning_problems(orphan, 30, warned)
	_check("checks: a cry of a dead whose warning is not running is a problem", found.size() == 1
			and found[0].contains("not running"), str(found))


func _test_the_cry_checks_can_fail() -> void:
	# Each check of a cry against its own dead, given a wrong event or a wrong dead by hand: it must
	# say so. A Diver, dead 2, holding slot 3.
	var diver: DeadState = DeadState.new()
	diver.id = 2
	diver.kind = NightTypes.DeadKind.DIVER
	diver.slot = 3
	var dead: Array[DeadState] = [diver]
	var make: Callable = func(dead_id: int, dead_kind: int, slot: int, level: int, sound: StringName) -> Array[NightEvent]:
		var event: NightEvent = NightEvent.make(NightEvent.Kind.CRY_STARTED)
		event.dead_id = dead_id
		event.dead_kind = dead_kind
		event.slot = slot
		event.level = level
		event.sound = sound
		var out: Array[NightEvent] = [event]
		return out
	var above: int = NightTypes.Level.ABOVE
	var kind: int = NightTypes.DeadKind.DIVER
	_check("checks: a Diver's shriek above in its own slot is no problem", _cry_problems(make.call(2, kind, 3, above, &"cry_above"),
			dead).is_empty())
	var found: PackedStringArray = _cry_problems(make.call(7, kind, 3, above, &"cry_above"), dead)
	_check("checks: a cry of a dead who is not among the dead is a problem", found.size() == 1
			and found[0].contains("dead 7, who is not among the dead"), str(found))
	found = _cry_problems(make.call(2, kind, 1, above, &"cry_above"), dead)
	_check("checks: a cry in a slot its dead does not hold is a problem", found.size() == 1
			and found[0].contains("cries in slot 1 and holds slot 3"), str(found))
	found = _cry_problems(make.call(2, NightTypes.DeadKind.GRAPPLER, 3, above, &"cry_above"), dead)
	_check("checks: a cry naming another kind than its dead's is a problem", found.size() == 1
			and found[0].contains("names kind"), str(found))
	found = _cry_problems(make.call(2, kind, 3, NightTypes.Level.BELOW, &"cry_above"), dead)
	_check("checks: a Diver's cry at the level below is a problem", found.size() == 1 and found[0].contains("wanted 'cry_above'"),
			str(found))
	found = _cry_problems(make.call(2, kind, 3, above, &"cry_inside"), dead)
	_check("checks: a Diver's cry with a sob's sound is a problem", found.size() == 1 and found[0].contains("cries 'cry_inside'"),
			str(found))
	# Each kind's own level and sound, written out (FR13).
	for case: Array in [[NightTypes.DeadKind.GRAPPLER, NightTypes.Level.BELOW, &"cry_below"],
			[NightTypes.DeadKind.DIVER, NightTypes.Level.ABOVE, &"cry_above"],
			[NightTypes.DeadKind.NEST, NightTypes.Level.INSIDE, &"cry_inside"]]:
		diver.kind = case[0]
		_check("checks: kind %d crying '%s' at level %d is no problem" % [case[0], case[2], case[1]],
				_cry_problems(make.call(2, case[0], 3, case[1], case[2]), dead).is_empty())
	# Another event kind is not looked at.
	var other: NightEvent = NightEvent.make(NightEvent.Kind.WARNING_STARTED)
	other.dead_id = 9
	var others: Array[NightEvent] = [other]
	_check("checks: only a CRY_STARTED is checked against its dead", _cry_problems(others, dead).is_empty())


func _test_the_slot_checks_can_fail() -> void:
	# Each check of AC 7 on the state, given a wrong state by hand: it must say so.
	var make: Callable = func(id: int, slot: int) -> DeadState:
		var one: DeadState = DeadState.new()
		one.id = id
		one.slot = slot
		return one
	var two: Array[DeadState] = [make.call(1, 1), make.call(2, 3)]
	_check("checks: two of the dead in slots 1 and 3, as the table says, are no problem",
			_slot_problems(two, [1, 0, 2, 0]).is_empty())
	var nobody: Array[DeadState] = []
	_check("checks: nobody and a free table are none", _slot_problems(nobody, [0, 0, 0, 0]).is_empty())
	var left_over: PackedStringArray = _slot_problems(nobody, [0, 3, 0, 0])
	_check("checks: nobody among the dead and a slot still held is a problem", left_over.size() == 1
			and left_over[0].contains("slot 2 is held by dead 3, who is gone"), str(left_over))
	var shared: Array[DeadState] = [make.call(1, 2), make.call(2, 2)]
	var found: PackedStringArray = _slot_problems(shared, [0, 2, 0, 0])
	_check("checks: two of the dead in one slot is a problem", found.size() == 2 and found[0].contains("which the table gives to 2")
			and found[1].contains("held by dead 1 and dead 2"), str(found))
	found = _slot_problems(two, [2, 0, 1, 0])
	_check("checks: a slot the table gives to another is a problem, for each", found.size() == 2
			and found[0].contains("dead 1 holds slot 1") and found[1].contains("dead 2 holds slot 3"), str(found))
	found = _slot_problems(two, [1, 0, 0, 0])
	_check("checks: a slot one of the dead holds and the table calls free is a problem", found.size() == 1
			and found[0].contains("dead 2 holds slot 3"), str(found))
	found = _slot_problems(two, [1, 0, 2, 7])
	_check("checks: a slot the table gives to someone who is gone is a problem", found.size() == 1
			and found[0].contains("slot 4 is held by dead 7, who is gone"), str(found))
	for slot: int in [0, 5]:
		var off: Array[DeadState] = [make.call(1, slot)]
		found = _slot_problems(off, [0, 0, 0, 0])
		_check("checks: one of the dead holding slot %d is a problem" % slot, found.size() == 1
				and found[0].contains("holds slot %d" % slot), str(found))


func _test_every_tick_is_checked_for_cries() -> void:
	# The two checks above really run on every tick of a bot night: _each_tick() given a tick with
	# a wrong event, and one with a wrong state, notes it. The wrong state is made through a rule,
	# not by writing a field: a slot released while its warning still runs.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	_each_tick(sim.advance(), sim)
	_check("checks: a good tick with a warning notes nothing", _broken.is_empty(), str(_broken))
	var stray: NightEvent = NightEvent.make(NightEvent.Kind.CRY_STARTED)
	stray.dead_id = 1
	stray.slot = 5
	stray.sound = &"cry_below"
	var events: Array[NightEvent] = [stray]
	sim.advance()
	_each_tick(events, sim)
	_check("checks: a tick with a cry in slot 5 is noted", _broken.size() == 1 and _broken[0].contains("slot 5"), str(_broken))
	_broken = []
	# A cry that is right in itself but in a slot its dead does not hold (dead 1 holds slot 1).
	var misplaced: NightEvent = NightEvent.make(NightEvent.Kind.CRY_STARTED)
	misplaced.dead_id = 1
	misplaced.dead_kind = NightTypes.DeadKind.GRAPPLER
	misplaced.level = NightTypes.Level.BELOW
	misplaced.slot = 2
	misplaced.sound = &"cry_below"
	var wrong_slot: Array[NightEvent] = [misplaced]
	_each_tick(wrong_slot, sim)
	_check("checks: a tick with a cry in a slot its dead does not hold is noted", _broken.size() == 1
			and _broken[0].contains("cries in slot 2 and holds slot 1"), str(_broken))
	_broken = []
	var faults: WatchFaults = _faults
	VoiceRules.release(1, sim)
	var none: Array[NightEvent] = []
	_each_tick(none, sim)
	_check("checks: a tick where one of the dead holds a slot the table calls free is noted", _broken.size() == 1
			and _broken[0].contains("dead 1 holds slot 1") and faults.total() == 0, str(_broken))
	_broken = []
	_reset_run()


# --- Story 2.3: the distance checks of AC 4 --------------------------------------------------------

func _test_the_distance_checks_can_fail() -> void:
	# Each check of AC 4 on a distance loss, given a wrong value by hand: it must say so. GDD Game
	# Mechanics 1: 0.6 dB per metre along the span, up to 15 dB.
	for case: Array in [[0.0, 0.0], [5.0, -3.0], [12.5, -7.5], [25.0, -15.0], [30.0, -15.0], [23.7, -14.22]]:
		_check("checks: %.1f m along and %.2f dB is no problem" % [case[0], case[1]],
				_distance_problems(1, case[0], case[1], "mix").is_empty(), str(_distance_problems(1, case[0], case[1], "mix")))
	# In range and wrong: one problem, the rule's.
	# [metres, the gain handed in, what is wrong with it]
	for case: Array in [[5.0, -2.5, "0.5 dB per metre"], [5.0, -6.0, "1.2 dB per metre"], [10.0, -6.2, "a straight line"],
			[7.0, -3.0, "a step of 3 dB per whole section"], [30.0, -12.0, "a cap of 12 dB"], [20.0, -12.001, "a thousandth off"],
			[0.0, -0.6, "a metre too many"], [24.0, -15.0, "the cap a metre early"]]:
		var found: PackedStringArray = _distance_problems(4, case[0], case[1], "mix")
		_check("checks: %.1f m along and %.3f dB (%s) is a problem" % [case[0], case[1], case[2]], found.size() == 1
				and found[0].contains("dead 4: the mix is") and found[0].contains("wanted"), str(found))
	# Out of range: AC 4's own line says so too.
	for case: Array in [[30.0, -18.0, "no cap"], [5.0, 3.0, "louder with distance"], [0.0, 0.01, "above 0 dB"],
			[26.0, -15.001, "below -15 dB"]]:
		var found: PackedStringArray = _distance_problems(2, case[0], case[1], "distance gain")
		_check("checks: %.1f m along and %.3f dB (%s) is two problems, one of them AC 4's range" % [case[0], case[1], case[2]],
				found.size() == 2 and found[0].contains("wanted") and found[1].contains("dead 2: the distance gain is")
				and found[1].contains("outside 0 to -15 dB"), str(found))


func _test_every_tick_is_checked_for_distance() -> void:
	# The distance check really runs on every tick of a bot night, for each of the dead: _each_tick()
	# given a tick with two warnings looks twice and leaves what it saw. From the landing's centre
	# (along 32 of 30), a Grappler at section 3 (its middle is along 12.5) is 19.5 m along, -11.7 dB,
	# and a nest in the town pier (along 30) 2 m, -1.2 dB. The nest is due 90 ticks after the
	# Grappler (story 2.5: no two warnings start closer): ticks 0 to 89 look at the Grappler alone,
	# twice each.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0), WarningStart.nest(NightTypes.Pier.TOWN, 90)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	for i: int in 90:
		_each_tick(sim.advance(), sim)
	_check("checks: 90 good ticks with one warning note nothing, and looked at it twice each (the rule's and the mix's)",
			_broken.is_empty() and _distance_checked == 180 and absf(_distance_least + 11.7) < 0.0001
			and absf(_distance_greatest + 11.7) < 0.0001, "%s %d" % [_broken, _distance_checked])
	_each_tick(sim.advance(), sim)
	_check("checks: a good tick with two warnings notes nothing, and looked at both, twice each",
			_broken.is_empty() and _distance_checked == 184,
			"%s %d" % [_broken, _distance_checked])
	_check("checks: it saw -11.7 dB (19.5 m) and -1.2 dB (2 m)", absf(_distance_least + 11.7) < 0.0001
			and absf(_distance_greatest + 1.2) < 0.0001, "%f %f" % [_distance_least, _distance_greatest])
	var rows: Array[Array] = _distance_gains(sim)
	_check("checks: the rows are [id, metres, the rule's gain, the mix's gain] for each of the dead", rows.size() == 2
			and rows[0][0] == 1 and absf((rows[0][1] as float) - 19.5) < 0.0001 and absf((rows[0][2] as float) + 11.7) < 0.0001
			and absf((rows[0][3] as float) + 11.7) < 0.0001 and rows[1][0] == 2 and absf((rows[1][1] as float) - 2.0) < 0.0001
			and absf((rows[1][2] as float) + 1.2) < 0.0001 and absf((rows[1][3] as float) + 1.2) < 0.0001, str(rows))
	# A second tick adds four more looks; a run's reset forgets them.
	_each_tick(sim.advance(), sim)
	_check("checks: a second tick looks four times more", _distance_checked == 188 and _broken.is_empty(), str(_distance_checked))
	# A tick whose mix does not agree with this file's own arithmetic is noted: here the file is told
	# the span is 20 m long while the night's is 30. Its metres for the Grappler are then 9.5 (the
	# feet at along 22 by the file, the cry at 12.5) where the night's are 19.5, so the mix's -11.7 dB
	# is not the file's -5.7; the rule's line, asked with the file's own metres, agrees with itself.
	# (The nest in the town pier is 2 m along either way: the file counts both ends from its length.)
	_length = 20.0
	_each_tick(sim.advance(), sim)
	_check("checks: a tick whose mix is not this file's arithmetic is noted, naming the dead and the mix", _broken.size() == 1
			and _broken[0].contains("dead 1: the mix is -11.7000 dB at 9.500 m along, wanted -5.7000")
			and not _broken[0].contains("distance gain"), str(_broken))
	_broken = []
	_reset_run()
	_check("checks: a run's reset forgets what the distance check saw", _distance_checked == 0 and _distance_least == INF
			and _distance_greatest == -INF)


# --- Story 2.4: whole warnings (AC 1 to 4, 6; D17) --------------------------------------------------

func _test_warnings_reaches_its_cases() -> void:
	# The warnings path, on both nights and three seeds. Three warnings, with `a` = section 2 and `b`
	# = the last section but one (5 of 6, 3 of 4): the one who keeps coming back under a's right rail
	# (due on tick 30), a Grappler under b's left rail (60), a Diver over a (90). Story 2.5: they
	# start 90 ticks apart, on 30, 120 and 210, and the two that wait say so on their due ticks. Every
	# event it must produce is written out here: [tick, the event's kind, dead id (none for a warning
	# that waits), its kind, section, side, slot, sound].
	for sections: int in [6, 4]:
		var b: int = sections - 1
		var returner: int = NightTypes.DeadKind.RETURNER
		var grappler: int = NightTypes.DeadKind.GRAPPLER
		var diver: int = NightTypes.DeadKind.DIVER
		var left: int = NightTypes.Side.LEFT
		var right: int = NightTypes.Side.RIGHT
		var started: int = NightEvent.Kind.WARNING_STARTED
		var cry: int = NightEvent.Kind.CRY_STARTED
		var sounded: int = NightEvent.Kind.SOUNDED
		var ended: int = NightEvent.Kind.WARNING_ENDED
		var held: int = NightEvent.Kind.WARNING_HELD
		var struck: int = NightEvent.Kind.BELL_STRUCK
		var chalked: int = NightEvent.Kind.TALLY_CHALKED
		# The returner: 30, its rope 258 ticks in (288), its end 360 in (390). The Grappler: 120, 378,
		# 480. The Diver: 210, its second shriek 222 ticks in (432), its end 480 in (690).
		var want: Array[Array] = [
			[30, started, 1, returner, 2, right, 0, &""], [30, cry, 1, returner, 2, right, 1, &"tune"],
			[60, held, 0, grappler, b, left, 0, &""],
			[90, held, 0, diver, 2, left, 0, &""],
			[120, started, 2, grappler, b, left, 0, &""], [120, cry, 2, grappler, b, left, 2, &"cry_below"],
			[210, started, 3, diver, 2, left, 0, &""], [210, cry, 3, diver, 2, left, 3, &"cry_above"],
			[288, sounded, 1, returner, 2, right, 0, &"rope_strained"],
			[378, sounded, 2, grappler, b, left, 0, &"rope_strained"],
			[390, ended, 1, returner, 2, right, 1, &""],
			[432, cry, 3, diver, 2, left, 3, &"cry_above"],
			[480, ended, 2, grappler, b, left, 2, &""],
			[690, ended, 3, diver, 2, left, 3, &""],
		]
		# Story 2.6: on the one night, which has the ally, each warning is called 2 s after it starts
		# and after the line before it: on 150, 288 (after that tick's rope) and 426. Story 2.8: its first
		# wave tolls on tick 0, a stroke and its tally, which are about none of the dead (dead id 0, no kind,
		# no section). The 4-section test def has no ally and no toll, and its fourteen events are as they were.
		if sections == 6:
			var called: int = NightEvent.Kind.ALLY_CALLED
			want.insert(6, [150, called, 1, returner, 2, right, 0, &"ally_below"])
			want.insert(10, [288, called, 2, grappler, b, left, 0, &"ally_below"])
			want.insert(13, [426, called, 3, diver, 2, left, 0, &"ally_above"])
			want.insert(0, [0, struck, 0, -1, 0, left, 0, &"town_bell"])
			want.insert(1, [0, chalked, 0, -1, 0, left, 0, &""])
		for night_seed: int in [1, 2, 3]:
			var got: Array[Array] = []
			var levels: Dictionary[int, bool] = {}
			var alongs: Array[float] = []
			var most: Array[int] = [0]
			var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
			var faults: WatchFaults = WatchFaults.new()
			_reset_run()
			_broken = []
			_want_planks = sections * 8
			_want_ropes = sections * 2
			_length = sections * 5.0
			var sim: NightSim = NightBot.warnings(def, night_seed, faults,
					func(events: Array[NightEvent], night: NightSim) -> void:
						_each_tick(events, night)
						for event: NightEvent in events:
							if event.kind != NightEvent.Kind.NIGHT_STARTED:
								got.append([night.tick - 1, event.kind, event.dead_id, event.dead_kind, event.section, event.side,
										event.slot, event.sound])
								if event.kind != struck and event.kind != chalked:
									levels[event.level] = true
						most[0] = maxi(most[0], night.dead.size())
						alongs.append(night.warden.position.z + sections * 5.0))
			var label: String = "bot: warnings, %d sections, seed %d" % [sections, night_seed]
			_check("%s: its %d events come on their ticks: the tune, two warnings held, a whisper and a shriek, two ropes, a second shriek, three ends%s"
					% [label, want.size(), ", the ally's three calls, and the first wave's stroke and tally" if sections == 6 else ""], got == want
					and want.size() == (19 if sections == 6 else 14), str(got))
			_check("%s: the returner and the Grappler are below, the Diver above" % label, levels.keys() == [NightTypes.Level.BELOW,
					NightTypes.Level.ABOVE], str(levels.keys()))
			_check("%s: three warnings are held at once, and it runs 720 ticks, past the last end" % label, most[0] == 3
					and sim.tick == 720 and sim.dead.is_empty() and sim.voices.values() == [0, 0, 0, 0], "%d %d" % [most[0], sim.tick])
			# 0.4 of 3.5 m/s for 360 ticks is 8.4 m toward the far pier, and back.
			_check("%s: the bot walks 8.4 m toward the far pier and back" % label, absf(alongs.min() - (alongs[0] - 8.4)) < 0.2
					and absf(alongs[alongs.size() - 1] - alongs[0]) < 0.2, "%f %f" % [alongs[0], alongs.min()])
			_check("%s: every tick's checks found nothing" % label, _broken.is_empty(), " | ".join(_broken))
			# Three first cries, a second shriek and two ropes: six sounds through the score check; and
			# the distance check twice for each warning on each of its ticks (360 + 360 + 480).
			_check("%s: the score check looked at six sounds, and the distance check 2400 times" % label, _score_checked == 6
					and _distance_checked == 2400, "%d %d" % [_score_checked, _distance_checked])
			_check("%s: no fault" % label, faults.total() == 0, str(faults.codes()))
	# The path is among those every bot test runs (the per-tick checks over 20 seeds, the same seed
	# twice, every kind produced).
	_check("bot: warnings is one of the thirteen paths", NightBot.paths().has(NightBot.warnings) and NightBot.paths().size() == 13,
			str(NightBot.paths().size()))
	# The cries path's two nests go through the same check: 2 Grapplers (a cry and a rope each), 2
	# Divers (two cries each), 2 nests (seven sobs each): 22 sounds.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	NightBot.cries(NightDefs.one_night(), 1, WatchFaults.new(), _each_tick)
	_check("bot: cries: the score check looked at its 22 sounds and found nothing", _score_checked == 22 and _broken.is_empty(),
			"%d %s" % [_score_checked, _broken])


## A DeadState as the score check reads it: an id, a kind, and whether it asked for its first cry only.
func _a_dead(id: int, kind: NightTypes.DeadKind, first_cry_only: bool = false) -> DeadState:
	var one: DeadState = DeadState.new()
	one.id = id
	one.kind = kind
	one.first_cry_only = first_cry_only
	return one


## An event of a warning as the score check reads it.
func _a_sound(kind: NightEvent.Kind, dead_id: int, dead_kind: int, sound: StringName = &"", slot: int = 0) -> NightEvent:
	var event: NightEvent = NightEvent.make(kind)
	event.dead_id = dead_id
	event.dead_kind = dead_kind
	event.sound = sound
	event.slot = slot
	return event


## Feeds one event of tick `tick` to the score check and returns what it found.
func _scored_one(event: NightEvent, tick: int, scored: Dictionary[int, Array], dead: Array[DeadState]) -> PackedStringArray:
	var events: Array[NightEvent] = [event]
	return _score_problems(events, tick, scored, dead)


func _test_the_score_is_written_out_for_every_kind() -> void:
	# The check's own table: every kind has its score, and each is what the GDD says, counted here.
	_check("score: every DeadKind has a score, a length and a cry here", SCORE.size() == NightTypes.DeadKind.size()
			and WARNING_TICKS.size() == NightTypes.DeadKind.size() and CRY_OF_KIND.size() == NightTypes.DeadKind.size())
	_check("score: a Grappler and the returner sound twice, a Diver twice, a nest seven times",
			(SCORE[NightTypes.DeadKind.GRAPPLER] as Array).size() == 2 and (SCORE[NightTypes.DeadKind.RETURNER] as Array).size() == 2
			and (SCORE[NightTypes.DeadKind.DIVER] as Array).size() == 2 and (SCORE[NightTypes.DeadKind.NEST] as Array).size() == 7)
	# Each table against the rule it writes out (code review of story 2.4: these checks compared the
	# test's own tables with each other, so no change to the game could fail them). The first entry
	# of a score is the kind's own cry on its first tick; the rest is DeadRules.warning_sounds(), an
	# own cry there being a CRY_STARTED and anything else a SOUNDED.
	var ticks: NightTicks = NightTicks.new()
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		var label: String = NightTypes.DeadKind.find_key(kind)
		var score: Array = SCORE.get(kind, [])
		var cry: Array = CRY_OF_KIND.get(kind, [-1, &""])
		_check("score: %s's level and cry here are the rules'" % label, DeadRules.level_of(kind) == cry[0]
				and DeadRules.cry_sound(kind) == cry[1], "%d %s" % [DeadRules.level_of(kind), DeadRules.cry_sound(kind)])
		_check("score: %s's warning length here is the rules'" % label, DeadRules.warning_ticks(kind, ticks) == WARNING_TICKS.get(kind, -1),
				str(DeadRules.warning_ticks(kind, ticks)))
		var by_rule: Array = [[0, NightEvent.Kind.CRY_STARTED, DeadRules.cry_sound(kind)]]
		for entry: Array in DeadRules.warning_sounds(kind, ticks):
			by_rule.append([entry[0], NightEvent.Kind.CRY_STARTED if entry[1] == DeadRules.cry_sound(kind) else NightEvent.Kind.SOUNDED,
					entry[1]])
		_check("score: %s's score here is its first cry and then the rules' later sounds" % label, score == by_rule, str(by_rule))


func _test_the_score_checks_can_fail() -> void:
	# Story 2.4 D17: each line of the per-tick score check, handed a wrong value by hand: it must say so.
	var grappler: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
	var diver: NightTypes.DeadKind = NightTypes.DeadKind.DIVER
	var nest: NightTypes.DeadKind = NightTypes.DeadKind.NEST
	var returner: NightTypes.DeadKind = NightTypes.DeadKind.RETURNER
	var started: NightEvent.Kind = NightEvent.Kind.WARNING_STARTED
	var cry: NightEvent.Kind = NightEvent.Kind.CRY_STARTED
	var sounded: NightEvent.Kind = NightEvent.Kind.SOUNDED
	var ended: NightEvent.Kind = NightEvent.Kind.WARNING_ENDED
	# A whole good warning of each kind, begun on tick 100: no problem, and the record is cleared.
	var good: Dictionary[int, Array] = {
		grappler: [[100, cry, &"cry_below", 1], [358, sounded, &"rope_strained", 0]],
		returner: [[100, cry, &"tune", 1], [358, sounded, &"rope_strained", 0]],
		diver: [[100, cry, &"cry_above", 1], [322, cry, &"cry_above", 1]],
		nest: [[100, cry, &"cry_inside", 1], [556, cry, &"cry_inside", 1], [972, cry, &"cry_inside", 1], [1349, cry, &"cry_inside", 1],
				[1686, cry, &"cry_inside", 1], [1984, cry, &"cry_inside", 1], [2242, cry, &"cry_inside", 1]],
	}
	var lengths: Dictionary[int, int] = {grappler: 360, returner: 360, diver: 480, nest: 2400}
	for kind: NightTypes.DeadKind in good:
		var label: String = NightTypes.DeadKind.find_key(kind)
		var scored: Dictionary[int, Array] = {}
		var dead: Array[DeadState] = [_a_dead(1, kind)]
		var found: PackedStringArray = _scored_one(_a_sound(started, 1, kind), 100, scored, dead)
		for row: Array in good[kind]:
			found.append_array(_scored_one(_a_sound(row[1], 1, kind, row[2], row[3]), row[0], scored, dead))
		_check("score: a good %s warning: no problem, every sound counted" % label, found.is_empty() and scored.has(1)
				and scored[1][3] == (good[kind] as Array).size(), str(found))
		found = _scored_one(_a_sound(ended, 1, kind, &"", 1), 100 + lengths[kind], scored, dead)
		_check("score: its end is no problem, and the record is cleared", found.is_empty() and scored.is_empty(), str(found))
		# Each later sound a tick early and a tick late.
		for index: int in range(1, (good[kind] as Array).size()):
			for shift: int in [-1, 1]:
				scored = {}
				_scored_one(_a_sound(started, 1, kind), 100, scored, dead)
				found = []
				for i: int in index + 1:
					var row: Array = good[kind][i]
					found.append_array(_scored_one(_a_sound(row[1], 1, kind, row[2], row[3]), (row[0] as int) + (shift if i == index else 0),
							scored, dead))
				_check("score: %s's sound %d a tick %s is a problem" % [label, index + 1, "early" if shift < 0 else "late"],
						found.size() == 1 and found[0].contains("wanted"), str(found))
		# Its last sound missing at the end.
		scored = {}
		_scored_one(_a_sound(started, 1, kind), 100, scored, dead)
		for i: int in (good[kind] as Array).size() - 1:
			var row: Array = good[kind][i]
			_scored_one(_a_sound(row[1], 1, kind, row[2], row[3]), row[0], scored, dead)
		found = _scored_one(_a_sound(ended, 1, kind, &"", 1), 100 + lengths[kind], scored, dead)
		_check("score: %s's warning ended with its last sound missing is a problem" % label, found.size() == 1
				and found[0].contains("ended with %d of its %d sounds" % [(good[kind] as Array).size() - 1, (good[kind] as Array).size()]),
				str(found))
		# One sound more than its score, after its last.
		scored = {}
		_scored_one(_a_sound(started, 1, kind), 100, scored, dead)
		for row: Array in good[kind]:
			_scored_one(_a_sound(row[1], 1, kind, row[2], row[3]), row[0], scored, dead)
		found = _scored_one(_a_sound(cry, 1, kind, CRY_OF_KIND[kind][1], 1), 100 + lengths[kind] - 1, scored, dead)
		_check("score: one more cry than %s's score holds is a problem" % label, found.size() == 1
				and found[0].contains("after all %d" % (good[kind] as Array).size()), str(found))
	# The kind of event and the sound: a rope sent as a cry, a later sob as a SOUNDED, a Diver's
	# second shriek with another sound, a returner's first cry as a whisper.
	var wrong: Array[Array] = [
		[grappler, [[100, cry, &"cry_below", 1], [358, cry, &"rope_strained", 1]], "a Grappler's rope as a CRY_STARTED"],
		[returner, [[100, cry, &"tune", 1], [358, cry, &"tune", 1]], "a second tune where the returner's rope belongs"],
		[nest, [[100, cry, &"cry_inside", 1], [556, sounded, &"cry_inside", 0]], "a nest's second sob as a SOUNDED"],
		[diver, [[100, cry, &"cry_above", 1], [322, cry, &"cry_below", 1]], "a Diver's second shriek as a whisper"],
		[returner, [[100, cry, &"cry_below", 1]], "the returner's first cry as a whisper"],
		[grappler, [[101, cry, &"cry_below", 1]], "a first cry a tick after the start"],
		[grappler, [[100, cry, &"cry_below", 1], [100, sounded, &"rope_strained", 0]], "a rope on the warning's first tick"],
		[diver, [[100, cry, &"cry_above", 1], [100, cry, &"cry_above", 1]], "a first cry twice"],
	]
	for case: Array in wrong:
		var scored: Dictionary[int, Array] = {}
		var dead: Array[DeadState] = [_a_dead(1, case[0])]
		_scored_one(_a_sound(started, 1, case[0]), 100, scored, dead)
		var found: PackedStringArray = []
		for row: Array in case[1]:
			found.append_array(_scored_one(_a_sound(row[1], 1, case[0], row[2], row[3]), row[0], scored, dead))
		_check("score: %s is a problem" % case[2], found.size() == 1 and found[0].contains("wanted"), str(found))
	# A SOUNDED that carries a slot.
	var scored: Dictionary[int, Array] = {}
	var dead: Array[DeadState] = [_a_dead(1, grappler)]
	_scored_one(_a_sound(started, 1, grappler), 100, scored, dead)
	_scored_one(_a_sound(cry, 1, grappler, &"cry_below", 1), 100, scored, dead)
	var found: PackedStringArray = _scored_one(_a_sound(sounded, 1, grappler, &"rope_strained", 1), 358, scored, dead)
	_check("score: a SOUNDED that carries a slot is a problem", found.size() == 1 and found[0].contains("carries slot 1"), str(found))
	# A sound of a warning that is not running: before any start, and after its end.
	scored = {}
	found = _scored_one(_a_sound(sounded, 1, grappler, &"rope_strained"), 358, scored, dead)
	_check("score: a SOUNDED of a dead whose warning is not running is a problem", found.size() == 1
			and found[0].contains("not running"), str(found))
	found = _scored_one(_a_sound(cry, 7, nest, &"cry_inside", 1), 556, scored, dead)
	_check("score: so is a later cry of one", found.size() == 1 and found[0].contains("not running"), str(found))
	scored = {}
	_scored_one(_a_sound(started, 1, grappler), 100, scored, dead)
	_scored_one(_a_sound(cry, 1, grappler, &"cry_below", 1), 100, scored, dead)
	_scored_one(_a_sound(sounded, 1, grappler, &"rope_strained"), 358, scored, dead)
	_scored_one(_a_sound(ended, 1, grappler, &"", 1), 460, scored, dead)
	found = _scored_one(_a_sound(sounded, 1, grappler, &"rope_strained"), 461, scored, dead)
	_check("score: a rope after its warning's end is a problem", found.size() == 1 and found[0].contains("not running"), str(found))
	# A warning that starts and is not among the dead.
	scored = {}
	var nobody: Array[DeadState] = []
	found = _scored_one(_a_sound(started, 1, grappler), 100, scored, nobody)
	_check("score: a warning that starts and is not among the dead is a problem", found.size() == 1
			and found[0].contains("not among the dead") and scored.is_empty(), str(found))
	# first_cry_only: its first cry and its end are no problem; anything after the first cry is one;
	# and its end is not "missing sounds".
	for kind: NightTypes.DeadKind in good:
		var label: String = NightTypes.DeadKind.find_key(kind)
		var only: Array[DeadState] = [_a_dead(1, kind, true)]
		scored = {}
		found = _scored_one(_a_sound(started, 1, kind), 100, scored, only)
		found.append_array(_scored_one(_a_sound(cry, 1, kind, CRY_OF_KIND[kind][1], 1), 100, scored, only))
		var later: Array = good[kind][1]
		var extra: PackedStringArray = _scored_one(_a_sound(later[1], 1, kind, later[2], later[3]), later[0], scored, only)
		_check("score: a first-cry-only %s: its first cry is no problem, its score's next sound is one" % label, found.is_empty()
				and extra.size() == 1 and extra[0].contains("after all 1"), "%s %s" % [found, extra])
		scored = {}
		_scored_one(_a_sound(started, 1, kind), 100, scored, only)
		_scored_one(_a_sound(cry, 1, kind, CRY_OF_KIND[kind][1], 1), 100, scored, only)
		found = _scored_one(_a_sound(ended, 1, kind, &"", 1), 100 + lengths[kind], scored, only)
		_check("score: a first-cry-only %s's end after its one cry is no problem" % label, found.is_empty() and scored.is_empty(),
				str(found))
	# The length check knows the returner's 360 ticks (criterion 6): 359 and 361 are problems.
	var end_only: Array[NightEvent] = [_a_sound(ended, 1, returner, &"", 1)]
	for ticks: int in [359, 361]:
		var warned: Dictionary[int, Array] = {1: [30, returner]}
		found = _warning_problems(end_only, 30 + ticks, warned)
		_check("checks: a returner's warning of %d ticks is a problem" % ticks, found.size() == 1
				and found[0].contains("lasted %d ticks" % ticks), str(found))
	var warned: Dictionary[int, Array] = {1: [30, returner]}
	_check("checks: a returner's warning of 360 ticks is none", _warning_problems(end_only, 390, warned).is_empty())
	# The cry check knows the returner's voice: the tune, below; a whisper from it is a problem.
	var singer: Array[DeadState] = [_a_dead(1, returner)]
	singer[0].slot = 1
	var tune: NightEvent = _a_sound(cry, 1, returner, &"tune", 1)
	tune.level = NightTypes.Level.BELOW
	var tune_only: Array[NightEvent] = [tune]
	_check("checks: the returner's tune, below, is no problem", _cry_problems(tune_only, singer).is_empty(),
			str(_cry_problems(tune_only, singer)))
	tune.sound = &"cry_below"
	found = _cry_problems(tune_only, singer)
	_check("checks: a whisper from the returner is a problem", found.size() == 1 and found[0].contains("wanted 'tune'"), str(found))


func _test_every_tick_is_checked_for_the_score() -> void:
	# The score check really runs on every tick of a bot night: _each_tick() given a tick with a
	# sound that is not its warning's next, notes it; a good night's ticks note nothing.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	for i: int in 258:
		_each_tick(sim.advance(), sim)
	_check("checks: 258 good ticks of a Grappler's warning note nothing, and one sound was looked at", _broken.is_empty()
			and _score_checked == 1, "%s %d" % [_broken, _score_checked])
	# The rope's own tick (258), with the rope taken out and a rope a tick late put in on 259.
	var real: Array[NightEvent] = sim.advance()
	_check("checks: the sim's own tick 258 holds the rope", real.size() == 1 and real[0].kind == NightEvent.Kind.SOUNDED)
	var none: Array[NightEvent] = []
	_each_tick(none, sim)
	sim.advance()
	_each_tick(real, sim)
	_check("checks: a rope a tick late is noted on its tick", _broken.size() == 1 and _broken[0].begins_with("tick 259:")
			and _broken[0].contains("259 ticks in, wanted SOUNDED") and _broken[0].contains("258 ticks in"),
			str(_broken))
	_broken = []
	_reset_run()
	# Code review of story 2.4: no bot path asks for a warning's first cry only, so one that has it
	# is a problem on every tick it is among the dead; handed by hand, then from a real night.
	var asked: Array[DeadState] = [_a_dead(1, NightTypes.DeadKind.GRAPPLER), _a_dead(2, NightTypes.DeadKind.DIVER, true)]
	var plain: Array[DeadState] = [_a_dead(1, NightTypes.DeadKind.NEST)]
	var found: PackedStringArray = _first_cry_only_problems(asked)
	_check("checks: one of the dead with first_cry_only is a problem on a bot path, and one without is none", found.size() == 1
			and found[0].contains("dead 2") and found[0].contains("first cry only") and _first_cry_only_problems(plain).is_empty(),
			str(found))
	var only_start: StartState = StartState.new()
	only_start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0).with_first_cry_only()]
	var only_sim: NightSim = _sim_with(_def_with(only_start), 1)
	for i: int in 2:
		_each_tick(only_sim.advance(), only_sim)
	_check("checks: a night whose warning asks for its first cry only is noted on each of its ticks", _broken.size() == 2
			and _broken[0].begins_with("tick 0:") and _broken[0].contains("first cry only") and _broken[1].begins_with("tick 1:"),
			str(_broken))
	_broken = []
	_reset_run()


# --- Story 2.5: the gate (AC 7; D15) -------------------------------------------------------------------

func _test_crowd_reaches_its_cases() -> void:
	# The crowd path, on both nights. `a` = section 2 and `b` = the last section but one (5 of 6, 3 of
	# 4). Waves of 76 s (4560 ticks). Wave 1 is the made-up wave: five warnings due on ticks 30, 60,
	# 90, 120 and 180. They start on 30, 120, 210 and 300, 90 ticks apart; then all four slots are
	# held, and the fifth starts on 391, the tick after the first Grappler's slot is freed (30 + 360).
	# Wave 2 is the GDD's wave 6 as written (N far pier 0; R 4; G 8, 10; D 18; N town pier 20; G 28,
	# 30; D 40; G 52, 54; D 64): each of its twelve starts on its own tick, 4560 + 60 x its second.
	for sections: int in [6, 4]:
		var length: float = sections * 5.0
		var b: int = sections - 1
		var b_along: float = b * 5.0 - 2.5
		var grappler: int = NightTypes.DeadKind.GRAPPLER
		var diver: int = NightTypes.DeadKind.DIVER
		var nest: int = NightTypes.DeadKind.NEST
		var returner: int = NightTypes.DeadKind.RETURNER
		var left: int = NightTypes.Side.LEFT
		var right: int = NightTypes.Side.RIGHT
		# [the tick it starts, dead id, kind, section, side, along, the slot of its first cry]
		var want: Array[Array] = [
			[30, 1, grappler, 2, left, 7.5, 1],
			[120, 2, diver, b, left, b_along, 2],
			[210, 3, nest, 0, left, 0.0, 3],
			[300, 4, returner, b, right, b_along, 4],
			[391, 5, grappler, 2, right, 7.5, 1],
			[4560, 6, nest, 0, left, 0.0, 1],
			[4800, 7, returner, 2, left, 7.5, 2],
			[5040, 8, grappler, 2, right, 7.5, 3],
			[5160, 9, grappler, b, left, b_along, 4],
			[5640, 10, diver, b, left, b_along, 2],
			[5760, 11, nest, 0, left, length, 3],
			[6240, 12, grappler, b, right, b_along, 2],
			[6360, 13, grappler, 2, left, 7.5, 4],
			[6960, 14, diver, 2, left, 7.5, 2],
			[7680, 15, grappler, 2, right, 7.5, 1],
			[7800, 16, grappler, b, left, b_along, 2],
			[8400, 17, diver, b, left, b_along, 1],
		]
		# [the tick, kind, section, side]: each on the tick the warning was due.
		var want_held: Array[Array] = [[60, diver, b, left], [90, nest, 0, left], [120, returner, b, right], [180, grappler, 2, right]]
		var started: Array[Array] = []
		var waited: Array[Array] = []
		var last_end: Array[int] = [0]
		var most: Array[int] = [0]
		var four_and_one: Array[int] = [0]
		var four_ticks: Array[int] = [0]
		var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
		var faults: WatchFaults = WatchFaults.new()
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = length
		var sim: NightSim = NightBot.crowd(def, 1, faults,
				func(events: Array[NightEvent], night: NightSim) -> void:
					_each_tick(events, night)
					var tick: int = night.tick - 1
					for i: int in events.size():
						var event: NightEvent = events[i]
						if event.kind == NightEvent.Kind.WARNING_STARTED:
							# Its slot is its own first cry's: the event that follows it.
							var slot: int = 0
							if i + 1 < events.size() and (events[i + 1] as NightEvent).kind == NightEvent.Kind.CRY_STARTED \
									and (events[i + 1] as NightEvent).dead_id == event.dead_id:
								slot = (events[i + 1] as NightEvent).slot
							started.append([tick, event.dead_id, event.dead_kind, event.section, event.side, event.along, slot])
						elif event.kind == NightEvent.Kind.WARNING_HELD:
							waited.append([tick, event.dead_kind, event.section, event.side])
						elif event.kind == NightEvent.Kind.WARNING_ENDED:
							last_end[0] = tick
					most[0] = maxi(most[0], night.dead.size())
					if night.dead.size() == 4:
						four_ticks[0] += 1
						if night.waves.held.size() == 1:
							four_and_one[0] += 1)
		var label: String = "bot: crowd, %d sections" % sections
		var same: bool = started.size() == want.size()
		for i: int in mini(started.size(), want.size()):
			same = same and started[i].slice(0, 5) == want[i].slice(0, 5) and is_equal_approx(started[i][5], want[i][5]) \
					and started[i][6] == want[i][6]
		_check("%s: its 17 warnings start on their ticks, at their places, in their slots: wave 1's on 30, 120, 210, 300 and 391, wave 2's each on its own tick" % label,
				same, str(started))
		_check("%s: four WARNING_HELD, all in wave 1, each on its due tick; none of the GDD's wave 6 waits" % label,
				waited == want_held, str(waited))
		# Four sound with a fifth waiting once tick 300 has run and until tick 389 has: 90 ticks. On 390
		# the first Grappler ends; from 391 the fifth sounds with the Diver, the nest and the returner,
		# until the Diver ends on 600: 209 ticks of four with nothing waiting. In wave 2 four sound
		# while both nests and two Grapplers warn: from tick 6360 (the Grappler of second 30) until the
		# Grappler of second 28 ends on 6600: 240 ticks. 90 + 209 + 240 = 539.
		_check("%s: never more than four in their warning; for 90 ticks four sound while a fifth waits" % label,
				most[0] == 4 and four_and_one[0] == 90, "%d %d" % [most[0], four_and_one[0]])
		_check("%s: four sound at once for 539 ticks in all: those 90, 209 more in wave 1 and 240 in wave 2 with nothing waiting" % label,
				four_ticks[0] == 539, str(four_ticks[0]))
		_check("%s: it runs 8940 ticks, past the last Diver's end on 8880, and nothing is left" % label, sim.tick == 8940
				and last_end[0] == 8880 and sim.dead.is_empty() and sim.waves.held.is_empty() and sim.pending_warnings.is_empty()
				and sim.voices.values() == [0, 0, 0, 0], "%d %d" % [sim.tick, last_end[0]])
		_check("%s: every tick's checks found nothing" % label, _broken.is_empty(), " | ".join(_broken))
		_check("%s: the gate's check looked at every tick, and all 17 started through it" % label, _gate_checked == 8940
				and _gate != null and _gate.started() == 17 and _gate.due_count() == 17, "%d" % _gate_checked)
		# Each warning's sounds through the score check, counted by kind over both waves: 8 Grapplers and
		# 2 returners (a cry and a rope each: 20), 4 Divers (two cries each: 8), 3 nests (seven sobs
		# each: 21): 49.
		_check("%s: the score check looked at its 49 sounds" % label, _score_checked == 49, str(_score_checked))
		_check("%s: no fault" % label, faults.total() == 0, str(faults.codes()))
	_check("bot: crowd is one of the thirteen paths", NightBot.paths().has(NightBot.crowd) and NightBot.paths().size() == 13,
			str(NightBot.paths().size()))


func _test_crowd_is_the_same_on_every_seed() -> void:
	# Why crowd runs on one seed (_seeds_of()): on seeds 1 and 7 it gives the same events, field for
	# field, but for the seed NIGHT_STARTED carries: 87 events each (17 warnings started and 17
	# ended, 4 held, and the 49 sounds of their scores). Another path is run on each seed: of its
	# 20, eight are written out here.
	# Story 2.6: on the one night each of the 17 warnings is also called by the ally (waves 1 and 2:
	# every warning is called, and none of the calls is dropped): 104 events. Story 2.8: its two waves toll
	# too, one stroke and two, with a tally each: 109.
	var lines: Dictionary[int, PackedStringArray] = {1: PackedStringArray(), 7: PackedStringArray()}
	var seeds_seen: Array[int] = []
	for night_seed: int in [1, 7]:
		NightBot.crowd(NightDefs.one_night(), night_seed, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						if event.kind == NightEvent.Kind.NIGHT_STARTED:
							seeds_seen.append(event.seed)
						else:
							lines[night_seed].append(_event_text(event)))
	_check("bot: crowd on seeds 1 and 7 gives the same events but for the seed NIGHT_STARTED names", seeds_seen == [1, 7]
			and lines[1] == lines[7] and lines[1].size() == 109, "%s %d %d" % [seeds_seen, lines[1].size(), lines[7].size()])
	_check("bot: so crowd is run on seed 1 alone, and every other path but calls, cues and toll on seeds 1 to 20", _seeds_of(NightBot.crowd) == [1]
			and _seeds_of(NightBot.cries).size() == 20 and _seeds_of(NightBot.cries).slice(0, 8) == [1, 2, 3, 4, 5, 6, 7, 8]
			and _seeds_of(NightBot.cries)[19] == 20 and _seeds_of(NightBot.warnings).size() == 20
			and _seeds_of(NightBot.span_counts).size() == 20)


func _test_the_gate_checks_can_fail() -> void:
	# D15: each line of the gate's check, handed a wrong value by hand through _gate_problems(), the
	# function _each_tick() calls. A Grappler under section 2's left rail due on tick 0 and a Diver
	# over section 3 due on tick 60.
	var grappler: Array = [NightTypes.DeadKind.GRAPPLER, 2, NightTypes.Side.LEFT, 7.5]
	var diver: Array = [NightTypes.DeadKind.DIVER, 3, NightTypes.Side.LEFT, 12.5]
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(2, NightTypes.Side.LEFT, 0), WarningStart.diver(3, 60)]
	var def: NightDef = _def_with(start)
	_reset_run()
	_gate = GateCheck.new(GateCheck.due_of(def))
	var clean: PackedStringArray = _gate_problems(0, [grappler], [], 1) + _gate_problems(60, [], [diver], 1) \
			+ _gate_problems(90, [diver], [], 2)
	_check("gate: the night as the rule runs it (a start on 0, a hold on 60, a start on 90) is no problem", clean.is_empty()
			and _gate_checked == 3, str(clean))
	# [what is handed in on tick 60 or after, the word its one problem starts with]
	var cases: Dictionary[String, Array] = {
		"the second starting 89 ticks after the first": [[60, [], [diver], 1], [89, [diver], [], 2], "gap:"],
		"the second starting on its due tick, 60 ticks after the first": [[60, [diver], [], 2], [], "gap:"],
		"five in their warning": [[60, [], [diver], 5], [], "limit:"],
		"the second never said to be held": [[60, [], [], 1], [], "held:"],
		"the second said to be held a tick late": [[60, [], [], 1], [61, [], [diver], 1], "held:"],
		"the first said to be held again while it warns": [[30, [], [grappler], 1], [], "held:"],
		"a warning starting that is not the one next due": [[60, [], [diver], 1], [90, [[NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, 0.0]], [], 2], "order:"],
		"the second not starting on tick 90, when it could": [[60, [], [diver], 1], [90, [], [], 1], "late:"],
	}
	for label: String in cases:
		_reset_run()
		_gate = GateCheck.new(GateCheck.due_of(def))
		var found: PackedStringArray = _gate_problems(0, [grappler], [], 1)
		for step: Array in [cases[label][0], cases[label][1]]:
			if not step.is_empty():
				var starts: Array[Array] = []
				starts.assign(step[1])
				var holds: Array[Array] = []
				holds.assign(step[2])
				found.append_array(_gate_problems(step[0], starts, holds, step[3]))
		# "held a tick late" is two wrong ticks (none on 60, one on 61): both are of the same kind.
		var all_of_kind: bool = not found.is_empty()
		for problem: String in found:
			all_of_kind = all_of_kind and problem.begins_with(cases[label][2])
		_check("gate: %s is a problem, of the kind '%s'" % [label, cases[label][2]], all_of_kind
				and found.size() == (2 if label.contains("a tick late") else 1), str(found))
	# A warning starting that no entry asked for (code review of story 2.5: the case above still has
	# its Diver due, and reaches the line for a wrong entry): a night with the Grappler alone, and a
	# Diver starting on tick 200.
	var alone: StartState = StartState.new()
	alone.warnings = [WarningStart.grappler(2, NightTypes.Side.LEFT, 0)]
	_reset_run()
	_gate = GateCheck.new(GateCheck.due_of(_def_with(alone)))
	_gate_problems(0, [grappler], [], 1)
	var unasked: PackedStringArray = _gate_problems(200, [diver], [], 2)
	_check("gate: a warning starting that nobody asked for is an order problem that says so", unasked.size() == 1
			and unasked[0].begins_with("order:") and unasked[0].contains("no entry asked for"), str(unasked))
	# A start before its due tick: the Diver, due on 60, starting on 59 (it is also under 90 ticks
	# after the first: two problems, one of each kind).
	_reset_run()
	_gate = GateCheck.new(GateCheck.due_of(def))
	_gate_problems(0, [grappler], [], 1)
	var early: PackedStringArray = _gate_problems(59, [diver], [], 2)
	_check("gate: a start a tick before it is due is an early problem (and here a gap problem too)", early.size() == 2
			and early[0].begins_with("gap:") and early[1].begins_with("early:"), str(early))
	_reset_run()


func _test_every_tick_is_checked_for_the_gate() -> void:
	# The gate's check really runs on every tick of a bot night: _each_tick() given a tick with a
	# wrong event notes it. Two Grapplers due on 0 and 100: nothing waits.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0), WarningStart.grappler(4, NightTypes.Side.RIGHT, 100)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	for i: int in 50:
		_each_tick(sim.advance(), sim)
	_check("gate: 50 good ticks note nothing, and the check looked at each", _broken.is_empty() and _gate_checked == 50
			and _gate != null and _gate.started() == 1 and _gate.due_count() == 2, "%s %d" % [_broken, _gate_checked])
	# A WARNING_HELD that the night does not owe: section 4's Grappler is not due yet.
	var stray: NightEvent = NightEvent.make(NightEvent.Kind.WARNING_HELD)
	stray.dead_kind = NightTypes.DeadKind.GRAPPLER
	stray.level = NightTypes.Level.BELOW
	stray.section = 4
	stray.side = NightTypes.Side.RIGHT
	stray.along = 17.5
	var held: Array[NightEvent] = [stray]
	sim.advance()
	_each_tick(held, sim)
	_check("gate: a tick with a WARNING_HELD the night does not owe is noted", _broken.size() == 1 and _broken[0].contains("held:")
			and _gate_checked == 51, str(_broken))
	_broken = []
	# A second warning starting on tick 51 (50 good ticks, the tick of the stray hold, then this
	# one): 51 ticks after the first, before its due tick and out of the gate.
	var begun: NightEvent = NightEvent.make(NightEvent.Kind.WARNING_STARTED)
	begun.dead_id = 2
	begun.dead_kind = NightTypes.DeadKind.GRAPPLER
	begun.level = NightTypes.Level.BELOW
	begun.section = 4
	begun.side = NightTypes.Side.RIGHT
	begun.along = 17.5
	var early: Array[NightEvent] = [begun]
	sim.advance()
	_each_tick(early, sim)
	_check("gate: a tick with a start 51 ticks after the one before, and before its due tick, is noted for both",
			_broken.size() == 1 and _broken[0].contains("gap: a warning started on tick 51, 51 ticks after the one before")
			and _broken[0].contains("early:"), str(_broken))
	_broken = []
	_reset_run()
	_check("gate: a run's reset forgets the gate's check", _gate == null and _gate_checked == 0)


func _test_calls_reaches_its_cases() -> void:
	# Story 2.6 AC 9, D21: the calls path, on both nights. `a` is section 2 and `b` the last but one;
	# the warden stands between them facing the far pier. Waves of 20 s (1200 ticks). Every warning's
	# start and every call and drop is written out: [tick, kind, dead id, line].
	var started: int = NightEvent.Kind.WARNING_STARTED
	var called: int = NightEvent.Kind.ALLY_CALLED
	var dropped: int = NightEvent.Kind.ALLY_CALL_DROPPED
	var want: Array[Array] = [
		# Wave 1: eight rail warnings due on tick 30 start 90 apart, the fifth when a slot is free. The
		# calls come 138 ticks apart; the sixth waited 239 ticks; the seventh, due on 691, could only
		# start on 978 and is dropped on 931; the eighth, due on 781, starts on 978.
		[30, started, 1, &""], [120, started, 2, &""], [150, called, 1, &"ally_below"], [210, started, 3, &""],
		[288, called, 2, &"ally_below"], [300, started, 4, &""], [391, started, 5, &""], [426, called, 3, &"ally_below"],
		[481, started, 6, &""], [564, called, 4, &"ally_below"], [571, started, 7, &""], [661, started, 8, &""],
		[702, called, 5, &"ally_below"], [840, called, 6, &"ally_below"], [931, dropped, 7, &"ally_below"],
		[978, called, 8, &"ally_below"],
		# Wave 2: a Diver over a. Wave 3: a nest in the far pier.
		[1260, started, 9, &""], [1380, called, 9, &"ally_above"], [2460, started, 10, &""], [2580, called, 10, &"ally_inside"],
		# Wave 4: the Diver over a is faced on 3900: no call. The one over b is not, on 4080: called.
		[3660, started, 11, &""], [3840, started, 12, &""], [4080, called, 12, &"ally_above"],
		# Wave 5: the bot faces the town from 4900 to 5449. The Diver over b is faced on 5100: no
		# call. The one over a is not, on 5400: called.
		[4860, started, 13, &""], [5160, started, 14, &""], [5400, called, 14, &"ally_above"],
	]
	for sections: int in [6, 4]:
		var got: Array[Array] = []
		var yaws: Dictionary[int, float] = {}
		var feet: Array[Vector3] = []
		var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
		var faults: WatchFaults = WatchFaults.new()
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = sections * 5.0
		var sim: NightSim = NightBot.calls(def, 1, faults,
				func(events: Array[NightEvent], night: NightSim) -> void:
					_each_tick(events, night)
					for event: NightEvent in events:
						if event.kind == started or event.kind == called or event.kind == dropped:
							got.append([night.tick - 1, event.kind, event.dead_id, event.id])
					yaws[night.tick - 1] = night.yaw
					if feet.is_empty() or not feet.back().is_equal_approx(night.warden.position):
						feet.append(night.warden.position))
		var label: String = "bot: calls, %d sections" % sections
		_check("%s: its 14 starts, 11 calls and one drop come on their ticks" % label, got == want and want.size() == 26, str(got))
		_check("%s: the night has the ally, waves of 20 s and the lull from 10 s, and no timetable problem" % label, def.ally_calls
				and def.wave_s == 20.0 and def.lull_from_s == 10.0 and WaveRules.timetable_problems(def).is_empty()
				and def.timetable.size() == 14, str(WaveRules.timetable_problems(def)))
		# Halfway between the end of a (along 10) and the start of b (along 20 of 30; 10 of 20): 15 m
		# of 30, 10 m of 20.
		_check("%s: the warden stands still on the centre line, %d m from the far pier" % [label, 15 if sections == 6 else 10],
				feet.size() == 1 and feet[0].is_equal_approx(Vector3(0.0, 0.0, -15.0 if sections == 6 else -10.0)), str(feet))
		_check("%s: it faces the far pier, but for ticks 4900 to 5449, when it faces the town" % label, yaws[4899] == 0.0
				and is_equal_approx(yaws[4900], PI) and is_equal_approx(yaws[5449], PI) and yaws[5450] == 0.0 and yaws[0] == 0.0
				and yaws[5699] == 0.0, "%f %f %f %f" % [yaws[4899], yaws[4900], yaws[5449], yaws[5450]])
		_check("%s: it runs 5700 ticks, past the last caption, and ends with the ally free and nothing queued" % label, sim.tick == 5700
				and AllyRules.is_free(sim.ally) and sim.ally.queue.is_empty() and sim.ally.asked.is_empty() and sim.dead.is_empty(),
				str(sim.tick))
		_check("%s: every tick's checks found nothing" % label, _broken.is_empty(), " | ".join(_broken))
		# The ally's check looked at every tick, and saw what the path is for: calls, a drop, and at
		# the 4 s mark two warnings faced (no call) and two not.
		_check("%s: the ally's check looked at 5700 ticks: 11 calls, 1 drop, 4 warnings judged at 4 s, 2 of them faced" % label,
				_ally_checked == 5700 and _ally != null and _ally.called() == 11 and _ally.dropped() == 1 and _ally.judged() == 4
				and _ally.faced() == 2, "%d %d %d %d %d" % [_ally_checked, _ally.called(), _ally.dropped(), _ally.judged(), _ally.faced()])
		_check("%s: no fault" % label, faults.total() == 0, str(faults.codes()))
	_check("bot: calls is one of the thirteen paths", NightBot.paths().has(NightBot.calls) and NightBot.paths().size() == 13,
			str(NightBot.paths().size()))
	# The older paths' warnings are called too on the one night, and go through the same check: the
	# cries path's six warnings are all called (all in wave 1 of 2 minutes), none judged at 4 s.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	NightBot.cries(NightDefs.one_night(), 1, WatchFaults.new(), _each_tick)
	_check("bot: cries: the ally's check looked at its 3060 ticks: six calls, no drop, nothing judged at 4 s, and found nothing",
			_ally_checked == 3060 and _ally.called() == 6 and _ally.dropped() == 0 and _ally.judged() == 0 and _broken.is_empty(),
			"%d %d %d %d %s" % [_ally_checked, _ally.called(), _ally.dropped(), _ally.judged(), _broken])
	# On the 4-section test def, which has no ally, the same path is called by nobody.
	_reset_run()
	_want_planks = 32
	_want_ropes = 8
	_length = 20.0
	NightBot.cries(_def_with(StartState.new(), 4), 1, WatchFaults.new(), _each_tick)
	_check("bot: cries on the test def with no ally: 3060 ticks checked, no call", _ally_checked == 3060 and _ally.called() == 0
			and _ally.dropped() == 0 and _broken.is_empty(), "%d %d %s" % [_ally_checked, _ally.called(), _broken])
	_reset_run()


func _test_calls_is_the_same_on_every_seed() -> void:
	# Why calls runs on one seed (_seeds_of()): on seeds 1 and 7 it gives the same events, field for
	# field, but for the seed NIGHT_STARTED carries.
	var lines: Dictionary[int, PackedStringArray] = {1: PackedStringArray(), 7: PackedStringArray()}
	var seeds_seen: Array[int] = []
	for night_seed: int in [1, 7]:
		NightBot.calls(NightDefs.one_night(), night_seed, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						if event.kind == NightEvent.Kind.NIGHT_STARTED:
							seeds_seen.append(event.seed)
						else:
							lines[night_seed].append(_event_text(event)))
	# 14 warnings: each a start, a first cry and an end (42); 8 ropes, 5 second shrieks and 6 later
	# sobs (19); 7 held in wave 1; 11 calls and a drop: 80 events. Story 2.8: waves 1 to 5 toll within its 5700
	# ticks, 1 + 2 + 3 + 4 + 5 strokes and five tallies: 100.
	_check("bot: calls on seeds 1 and 7 gives the same events but for the seed NIGHT_STARTED names", seeds_seen == [1, 7]
			and lines[1] == lines[7] and lines[1].size() == 100, "%s %d %d" % [seeds_seen, lines[1].size(), lines[7].size()])
	_check("bot: so calls is run on seed 1 alone", _seeds_of(NightBot.calls) == [1])


## A fresh ally check for a night with the ally and waves of `wave_ticks`, in this file's own record.
## `lines` are the StartState's lines of that night, as [line, tick].
func _fresh_ally(ally_calls: bool = true, wave_ticks: int = 600, lines: Array = []) -> void:
	_reset_run()
	_ally = AllyCheck.new(ally_calls, wave_ticks)
	var typed_lines: Array[Array] = []
	typed_lines.assign(lines)
	_ally.expect_lines(typed_lines)


## One tick handed to the ally's check with the view at `yaw` from the span's middle, in In the light.
func _ally_tick(tick: int, starts: Array = [], calls: Array = [], drops: Array = [], yaw: float = 0.0,
		everywhere: bool = false) -> PackedStringArray:
	var typed_starts: Array[Array] = []
	typed_starts.assign(starts)
	var typed_calls: Array[Array] = []
	typed_calls.assign(calls)
	var typed_drops: Array[Array] = []
	typed_drops.assign(drops)
	return _ally_problems(tick, typed_starts, typed_calls, typed_drops, Vector3(0.0, 0.0, -15.0), yaw, everywhere)


## Every tick from `from` to `to` handed to the ally's check with nothing on it; the problems found.
func _ally_quiet(from: int, to: int, yaw: float = 0.0, everywhere: bool = false) -> PackedStringArray:
	var found: PackedStringArray = []
	for tick: int in range(from, to + 1):
		found.append_array(_ally_tick(tick, [], [], [], yaw, everywhere))
	return found


func _test_the_ally_checks_can_fail() -> void:
	# D21: each line of the ally's check, handed a wrong value by hand through _ally_problems(), the
	# function _each_tick() calls. The warden stands at the middle of a 30 m span facing the far pier.
	# Dead 1 is a Grappler under section 2's left rail, ahead (level 0, at x -2.5, z -22.5); dead 2 a
	# Diver over section 5, behind (level 1, at z -7.5). Waves of 600 ticks: tick 1800 is wave 4's first.
	var ahead: Array = [1, 0, Vector3(-2.5, 0.0, -22.5)]
	var behind: Array = [2, 1, Vector3(0.0, 0.0, -7.5)]
	# The night as the rule runs it: a warning of wave 1 called 2 s in.
	_fresh_ally()
	var clean: PackedStringArray = _ally_tick(0, [ahead]) + _ally_quiet(1, 119) + _ally_tick(120, [], [[&"ally_below", 1]]) \
			+ _ally_quiet(121, 400)
	_check("ally check: a warning of wave 1 called on its 120th tick is no problem", clean.is_empty() and _ally_checked == 401
			and _ally.called() == 1, str(clean))
	# Called as late as it may be, 240 ticks after it was due. The ally says two lines of the
	# StartState's first: the long one from tick 24 (198 ticks to the next line) and a short one, due
	# on 30, from 222 (138): it is free on 360.
	var open_24: Array = [[&"lesson_open", 24], [&"lesson_yes", 30]]
	_fresh_ally(true, 600, open_24)
	clean = _ally_tick(0, [ahead]) + _ally_quiet(1, 23) + _ally_tick(24, [], [[&"lesson_open", 0]]) + _ally_quiet(25, 221) \
			+ _ally_tick(222, [], [[&"lesson_yes", 0]]) + _ally_quiet(223, 359) + _ally_tick(360, [], [[&"ally_below", 1]]) \
			+ _ally_quiet(361, 500)
	_check("ally check: called on the 240th tick after it was due, behind two lines, is no problem", clean.is_empty()
			and _ally.called() == 1 and _ally.lines_said() == 2 and _ally.lines_dropped() == 0, str(clean))
	# Dropped on that tick instead: the same two lines a tick later, so the ally is still busy on 360.
	var open_25: Array = [[&"lesson_open", 25], [&"lesson_yes", 30]]
	_fresh_ally(true, 600, open_25)
	clean = _ally_tick(0, [ahead]) + _ally_quiet(1, 24) + _ally_tick(25, [], [[&"lesson_open", 0]]) + _ally_quiet(26, 222) \
			+ _ally_tick(223, [], [[&"lesson_yes", 0]]) + _ally_quiet(224, 359) + _ally_tick(360, [], [], [[&"ally_below", 1]]) \
			+ _ally_quiet(361, 500)
	_check("ally check: dropped on the 240th tick after it was due, the ally busy, is no problem", clean.is_empty()
			and _ally.dropped() == 1 and _ally.lines_said() == 2, str(clean))
	# A line of the StartState's that cannot begin in 240 ticks is dropped on the 240th: the long line
	# from 10, a short one due on 11 from 208, and a third due on 12, which is dropped on 252.
	var three: Array = [[&"lesson_open", 10], [&"lesson_yes", 11], [&"lesson_again", 12]]
	_fresh_ally(true, 600, three)
	clean = _ally_quiet(0, 9) + _ally_tick(10, [], [[&"lesson_open", 0]]) + _ally_quiet(11, 207) \
			+ _ally_tick(208, [], [[&"lesson_yes", 0]]) + _ally_quiet(209, 251) + _ally_tick(252, [], [], [[&"lesson_again", 0]]) \
			+ _ally_quiet(253, 500)
	_check("ally check: a line dropped on its 240th tick, the ally busy, is no problem", clean.is_empty()
			and _ally.lines_said() == 2 and _ally.lines_dropped() == 1, str(clean))
	# Wave 4: faced at 4 s, nothing; not faced, called on the 240th tick.
	_fresh_ally()
	clean = _ally_tick(1800, [ahead]) + _ally_quiet(1801, 2400)
	_check("ally check: a faced warning of wave 4 with no call is no problem, and was judged faced", clean.is_empty()
			and _ally.judged() == 1 and _ally.faced() == 1, str(clean))
	_fresh_ally()
	clean = _ally_tick(1800, [behind]) + _ally_quiet(1801, 2039) + _ally_tick(2040, [], [[&"ally_above", 2]]) + _ally_quiet(2041, 2400)
	_check("ally check: a warning of wave 4 not faced, called on its 240th tick, is no problem", clean.is_empty()
			and _ally.judged() == 1 and _ally.faced() == 0, str(clean))
	# [the ticks handed in, as [tick, starts, calls, drops, yaw, everywhere] with quiet ticks between;
	# the last tick to run to; the word its one problem starts with; the StartState's lines, if any]
	var said_open: Array = [[], [[&"lesson_open", 0]]]
	var said_yes: Array = [[], [[&"lesson_yes", 0]]]
	var cases: Dictionary[String, Array] = {
		"a call for a warning that never started": [[[0, [ahead]], [120, [], [[&"ally_below", 1]]], [300, [], [[&"ally_below", 9]]]], 400, "unknown:"],
		"a call with another level's line": [[[0, [ahead]], [120, [], [[&"ally_above", 1]]]], 400, "level:"],
		"a second call for one warning": [[[0, [ahead]], [120, [], [[&"ally_below", 1]]], [300, [], [[&"ally_below", 1]]]], 400, "twice:"],
		"a drop after the call": [[[0, [ahead]], [120, [], [[&"ally_below", 1]]], [200, [], [], [[&"ally_below", 1]]]], 400, "twice:"],
		"a call a tick before the 2 s mark": [[[0, [ahead]], [119, [], [[&"ally_below", 1]]]], 119, "unasked:"],
		"a call a tick after the 2 s mark, the ally free": [[[0, [ahead]], [121, [], [[&"ally_below", 1]]]], 400, "late:"],
		"no call in wave 1, the ally free": [[[0, [ahead]]], 300, "late:"],
		"neither called nor dropped by the 240th tick after it was due, the ally busy": [[[0, [ahead]], [25] + said_open, [223] + said_yes], 360, "missing:", open_25],
		"a drop a tick early": [[[0, [ahead]], [25] + said_open, [223] + said_yes, [359, [], [], [[&"ally_below", 1]]]], 359, "when:", open_25],
		"a drop while the ally is free": [[[0, [ahead]], [24] + said_open, [222] + said_yes, [360, [], [], [[&"ally_below", 1]]]], 400, "free:", open_24],
		"the later of two calls said first": [[[0, [ahead]], [90, [behind]], [100] + said_yes, [238, [], [[&"ally_above", 2]]], [360, [], [], [[&"ally_below", 1]]]], 500, "order:", [[&"lesson_yes", 100]]],
		"a second line 137 ticks after a short one": [[[0, []], [10] + said_yes, [147, [], [[&"lesson_again", 0]]]], 400, "overlap:", [[&"lesson_yes", 10], [&"lesson_again", 20]]],
		"a line 197 ticks after the long one": [[[0, []], [10] + said_open, [207] + said_yes], 400, "overlap:", [[&"lesson_open", 10], [&"lesson_yes", 20]]],
		"a line that is none of the six": [[[0, []], [10, [], [[&"ally_nowhere", 0]]]], 400, "line:", [[&"ally_nowhere", 10]]],
		"a line with no warning that nobody asked for": [[[0, []], [10] + said_yes], 400, "unasked:"],
		"a line said a second time": [[[0, []], [10] + said_yes, [148] + said_yes], 400, "unasked:", [[&"lesson_yes", 10]]],
		"another line than the one that is due": [[[0, []], [10, [], [[&"lesson_again", 0]]]], 100, "unasked:", [[&"lesson_yes", 10]]],
		"a line of the StartState's that begins a tick late": [[[0, []], [11] + said_yes], 400, "late:", [[&"lesson_yes", 10]]],
		"a second line a tick after the first's caption and gap are over": [[[0, []], [10] + said_yes, [149, [], [[&"lesson_again", 0]]]], 400, "late:", [[&"lesson_yes", 10], [&"lesson_again", 20]]],
		"a line said before a call that came due on the same tick": [[[0, [ahead]], [100] + said_open, [298] + said_yes, [360, [], [], [[&"ally_below", 1]]]], 500, "order:", [[&"lesson_open", 100], [&"lesson_yes", 120]]],
		"a line neither said nor dropped by its 240th tick, the ally busy": [[[0, []], [10] + said_open, [208] + said_yes], 252, "missing:", three],
		"a line dropped a tick early": [[[0, []], [10] + said_open, [208] + said_yes, [251, [], [], [[&"lesson_again", 0]]]], 251, "when:", three],
		"a line dropped that nobody asked for": [[[0, []], [10] + said_open, [100, [], [], [[&"lesson_again", 0]]]], 150, "unasked:", [[&"lesson_open", 10]]],
		"a faced warning of wave 4 that is called": [[[1800, [ahead]], [2040, [], [[&"ally_below", 1]]]], 2400, "unasked:"],
		"a warning of wave 4 called at 2 s": [[[1800, [behind]], [1920, [], [[&"ally_above", 2]]]], 1920, "unasked:"],
		"a warning of wave 4, not faced, not called at 4 s": [[[1800, [behind]]], 2200, "late:"],
		"a warning that starts on wave 3's last tick, not called at 2 s": [[[1799, [ahead]]], 2100, "late:"],
	}
	for label: String in cases:
		_fresh_ally(true, 600, cases[label][3] if cases[label].size() > 3 else [])
		var found: PackedStringArray = []
		var next: int = (cases[label][0][0][0] as int)
		for step: Array in cases[label][0]:
			found.append_array(_ally_quiet(next, (step[0] as int) - 1))
			found.append_array(_ally_tick(step[0], step[1] if step.size() > 1 else [], step[2] if step.size() > 2 else [],
					step[3] if step.size() > 3 else []))
			next = (step[0] as int) + 1
		found.append_array(_ally_quiet(next, cases[label][1]))
		_check("ally check: %s is one problem, of the kind '%s'" % [label, cases[label][2]], found.size() == 1
				and found[0].begins_with(cases[label][2]), str(found))
	# A call that comes a tick after the 240th: its warning's call is missing on the 240th tick (the
	# ally busy until 361), and the late call is then a second problem, of its own kind.
	_fresh_ally(true, 600, open_25)
	_ally_tick(0, [ahead])
	_ally_quiet(1, 24)
	_ally_tick(25, [], [[&"lesson_open", 0]])
	_ally_quiet(26, 222)
	_ally_tick(223, [], [[&"lesson_yes", 0]])
	var missed: PackedStringArray = _ally_quiet(224, 360)
	var late: PackedStringArray = _ally_tick(361, [], [[&"ally_below", 1]])
	_check("ally check: the call that comes on the 241st tick is itself a problem: its warning's call was already missing",
			missed.size() == 1 and missed[0].begins_with("missing:") and late.size() == 1 and late[0].begins_with("twice:")
			and late[0].contains("missing"), "%s %s" % [missed, late])
	# A call that went missing waits no longer: the next in turn is then no problem. Two warnings due on
	# 120 and 210 behind the two lines; the first is neither called nor dropped by 360, and the second
	# is called on 361, when the ally is free.
	_fresh_ally(true, 600, open_25)
	_ally_tick(0, [ahead])
	_ally_quiet(1, 24)
	_ally_tick(25, [], [[&"lesson_open", 0]])
	_ally_quiet(26, 89)
	_ally_tick(90, [behind])
	_ally_quiet(91, 222)
	_ally_tick(223, [], [[&"lesson_yes", 0]])
	missed = _ally_quiet(224, 360)
	var next_one: PackedStringArray = _ally_tick(361, [], [[&"ally_above", 2]]) + _ally_quiet(362, 600)
	_check("ally check: after a call went missing, the next call in turn is no problem", missed.size() == 1
			and missed[0].begins_with("missing:") and next_one.is_empty() and _ally.called() == 1, "%s %s" % [missed, next_one])
	# The same two warnings as the rule runs them: the first dropped on 360, the second called on 361.
	_fresh_ally(true, 600, open_25)
	clean = _ally_tick(0, [ahead]) + _ally_quiet(1, 24) + _ally_tick(25, [], [[&"lesson_open", 0]]) + _ally_quiet(26, 89) \
			+ _ally_tick(90, [behind]) + _ally_quiet(91, 222) + _ally_tick(223, [], [[&"lesson_yes", 0]]) + _ally_quiet(224, 359) \
			+ _ally_tick(360, [], [], [[&"ally_below", 1]]) + _ally_tick(361, [], [[&"ally_above", 2]]) + _ally_quiet(362, 600)
	_check("ally check: a call dropped on its 240th tick and the next one called a tick later is no problem", clean.is_empty()
			and _ally.called() == 1 and _ally.dropped() == 1, str(clean))
	# A call that never comes, the ally free all the while: late on the tick it was due, and missing
	# on the 240th after it.
	_fresh_ally()
	var never: PackedStringArray = _ally_tick(0, [ahead]) + _ally_quiet(1, 400)
	_check("ally check: a call that never comes is late on tick 120 and missing on tick 360", never.size() == 2
			and never[0].begins_with("late:") and never[0].contains("on tick 120") and never[1].begins_with("missing:")
			and never[1].contains("by tick 360"), str(never))
	# Everywhere: a faced warning of wave 4 is due at 2 s. Called then, no problem; not called, missing.
	_fresh_ally()
	var everywhere: PackedStringArray = _ally_tick(1800, [ahead], [], [], 0.0, true)
	for tick: int in range(1801, 1920):
		everywhere.append_array(_ally_tick(tick, [], [], [], 0.0, true))
	everywhere.append_array(_ally_tick(1920, [], [[&"ally_below", 1]], [], 0.0, true))
	_check("ally check: in Everywhere a faced warning of wave 4 called at 2 s is no problem", everywhere.is_empty(), str(everywhere))
	_fresh_ally()
	everywhere = _ally_tick(1800, [ahead], [], [], 0.0, true)
	for tick: int in range(1801, 2161):
		everywhere.append_array(_ally_tick(tick, [], [], [], 0.0, true))
	_check("ally check: in Everywhere a warning of wave 4 never called is late on tick 1920 and missing on tick 2160",
			everywhere.size() == 2 and everywhere[0].begins_with("late:") and everywhere[0].contains("due on tick 1920")
			and everywhere[1].begins_with("missing:") and everywhere[1].contains("due on tick 1920"), str(everywhere))
	# A night with no ally: any call for a warning is not due.
	_fresh_ally(false, 0)
	var none: PackedStringArray = _ally_tick(0, [ahead]) + _ally_quiet(1, 119) + _ally_tick(120, [], [[&"ally_below", 1]])
	_check("ally check: in a night with no ally a warning's call is a problem that says so", none.size() == 1
			and none[0].begins_with("unasked:") and none[0].contains("no ally"), str(none))
	# A night with no waves: tick 99999 is wave 1's, and a warning that starts on it is due at 2 s.
	_fresh_ally(true, 0)
	none = _ally_tick(99999, [behind]) + _ally_quiet(100000, 100118) + _ally_tick(100119, [], [[&"ally_above", 2]])
	_check("ally check: with no waves every warning is wave 1's: called at 2 s, no problem", none.is_empty(), str(none))
	# The facing the check works out for itself (45 degrees, 1.5 m), on its own places.
	var feet: Vector3 = Vector3(0.0, 0.0, -15.0)
	_check("ally check: its own facing: 44 degrees is faced and 46 not; 1.4 m behind is faced and 1.6 m not",
			AllyCheck.faces(feet, 0.0, feet + Vector3(-sin(deg_to_rad(44.0)), 0.0, -cos(deg_to_rad(44.0))) * 5.0)
			and not AllyCheck.faces(feet, 0.0, feet + Vector3(-sin(deg_to_rad(46.0)), 0.0, -cos(deg_to_rad(46.0))) * 5.0)
			and AllyCheck.faces(feet, 0.0, feet + Vector3(0.0, 9.0, 1.4)) and not AllyCheck.faces(feet, 0.0, feet + Vector3(0.0, 0.0, 1.6))
			and AllyCheck.faces(feet, PI, feet + Vector3(0.0, 0.0, 7.5)) and not AllyCheck.faces(feet, PI, feet + Vector3(0.0, 0.0, -7.5)))
	# The two boundaries as the rule has them (code review of story 2.6): exactly 1.5 m is not near;
	# exactly 45 degrees counts, with the rule's own slack (0.00001 of a cosine: 45.0006 degrees
	# counts, 45.001 does not).
	_check("ally check: its own facing: exactly 1.5 m behind is not faced; exactly 45 degrees and 45.0006 are, 45.001 is not",
			not AllyCheck.faces(feet, 0.0, feet + Vector3(0.0, 0.0, 1.5))
			and AllyCheck.faces(feet, 0.0, feet + Vector3(-5.0, 0.0, -5.0)) and AllyCheck.faces(feet, 0.0, feet + Vector3(5.0, 0.0, -5.0))
			and AllyCheck.faces(feet, 0.0, feet + Vector3(-sin(deg_to_rad(45.0006)), 0.0, -cos(deg_to_rad(45.0006))) * 5.0)
			and not AllyCheck.faces(feet, 0.0, feet + Vector3(-sin(deg_to_rad(45.001)), 0.0, -cos(deg_to_rad(45.001))) * 5.0))
	# The rule and the check agree on a fan of places a hair either side of 45 degrees, and at 1.5 m.
	var agree: bool = true
	for hair: float in [-0.002, -0.001, -0.0007, -0.0003, 0.0, 0.0003, 0.0006, 0.0007, 0.001, 0.002]:
		for side: float in [1.0, -1.0]:
			var place: Vector3 = feet + Vector3(-sin(deg_to_rad((45.0 + hair) * side)), 0.0, -cos(deg_to_rad((45.0 + hair) * side))) * 8.0
			agree = agree and AllyCheck.faces(feet, 0.0, place) == LookRules.faces(feet, 0.0, place)
	for near: float in [1.4999, 1.5, 1.5001]:
		agree = agree and AllyCheck.faces(feet, 0.0, feet + Vector3(0.0, 0.0, near)) == LookRules.faces(feet, 0.0, feet + Vector3(0.0, 0.0, near))
	_check("ally check: its own facing and the rule's give the same answer a hair either side of 45 degrees and of 1.5 m", agree)
	# The places it works out for a warning's cry, written out for a 30 m and a 20 m span.
	_check("ally check: its own places: a left rail at x -2.5, a deck's middle, the far pier's centre 2 m beyond the span, the town pier's 2 m beyond its end",
			AllyCheck.place_of(0, NightTypes.Side.LEFT, 7.5, 6) == Vector3(-2.5, 0.0, -22.5)
			and AllyCheck.place_of(0, NightTypes.Side.RIGHT, 7.5, 6) == Vector3(2.5, 0.0, -22.5)
			and AllyCheck.place_of(1, NightTypes.Side.LEFT, 22.5, 6) == Vector3(0.0, 0.0, -7.5)
			and AllyCheck.place_of(2, NightTypes.Side.LEFT, 0.0, 6) == Vector3(0.0, 0.0, -32.0)
			and AllyCheck.place_of(2, NightTypes.Side.LEFT, 30.0, 6) == Vector3(0.0, 0.0, 2.0)
			and AllyCheck.place_of(2, NightTypes.Side.LEFT, 0.0, 4) == Vector3(0.0, 0.0, -22.0)
			and AllyCheck.place_of(1, NightTypes.Side.LEFT, 7.5, 4) == Vector3(0.0, 0.0, -12.5))
	# Those places are the sim's own cry places, flat, for every kind on both spans.
	for sections: int in [6, 4]:
		var geometry: SpanGeometry = _sim_with(_def_with(StartState.new(), sections), 1).geometry
		var same: bool = true
		for case: Array in [[0, NightTypes.Side.LEFT, 2, NightTypes.Pier.FAR], [0, NightTypes.Side.RIGHT, 3, NightTypes.Pier.FAR],
				[1, NightTypes.Side.LEFT, 2, NightTypes.Pier.FAR], [2, NightTypes.Side.LEFT, 0, NightTypes.Pier.FAR],
				[2, NightTypes.Side.LEFT, 0, NightTypes.Pier.TOWN]]:
			var real: Vector3 = geometry.cry_place(case[0], case[2], case[1], case[3])
			var along: float = geometry.cry_along(case[0], case[2], case[3])
			var own: Vector3 = AllyCheck.place_of(case[0], case[1], along, sections)
			same = same and is_equal_approx(own.x, real.x) and is_equal_approx(own.z, real.z)
		_check("ally check: on %d sections its places are the flat places of the sim's cries" % sections, same)
	_reset_run()


func _test_every_tick_is_checked_for_the_ally() -> void:
	# The ally's check really runs on every tick of a bot night: _each_tick() given a tick with a
	# wrong event notes it. A night with the ally and one Grappler due on tick 0.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0)]
	var def: NightDef = _def_with(start)
	def.ally_calls = true
	var sim: NightSim = _sim_with(def, 1)
	for i: int in 200:
		_each_tick(sim.advance(), sim)
	_check("ally check: 200 good ticks note nothing, and the check looked at each and saw the call", _broken.is_empty()
			and _ally_checked == 200 and _ally != null and _ally.called() == 1, "%s %d" % [_broken, _ally_checked])
	# A second ALLY_CALLED for the same warning, 80 ticks after the first: twice, and too soon.
	var again: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALLED)
	again.id = &"ally_below"
	again.sound = &"ally_below"
	again.dead_id = 1
	again.dead_kind = NightTypes.DeadKind.GRAPPLER
	again.level = NightTypes.Level.BELOW
	again.section = 3
	again.along = 12.5
	var stray: Array[NightEvent] = [again]
	sim.advance()
	_each_tick(stray, sim)
	_check("ally check: a tick with a second call for the warning, 80 ticks after the first, is noted for both", _broken.size() == 1
			and _broken[0].contains("overlap:") and _broken[0].contains("twice:") and _ally_checked == 201, str(_broken))
	_broken = []
	# An ALLY_CALL_DROPPED for a warning that never started.
	var gone: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALL_DROPPED)
	gone.id = &"ally_above"
	gone.dead_id = 7
	gone.dead_kind = NightTypes.DeadKind.DIVER
	gone.level = NightTypes.Level.ABOVE
	gone.section = 2
	gone.along = 7.5
	var dropped: Array[NightEvent] = [gone]
	sim.advance()
	_each_tick(dropped, sim)
	_check("ally check: a tick with a drop for a warning that never started is noted", _broken.size() == 1
			and _broken[0].contains("unknown:"), str(_broken))
	_broken = []
	_reset_run()
	_check("ally check: a run's reset forgets the ally's check", _ally == null and _ally_checked == 0)
	# The StartState's lines reach the check through _each_tick() too (code review of story 2.6): a
	# night with one line and no warning. Without them the line would be one nobody asked for.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var with_line: StartState = StartState.new()
	with_line.lines = [AllyLineStart.at(&"lesson_yes", 5)]
	var line_def: NightDef = _def_with(with_line)
	var line_sim: NightSim = _sim_with(line_def, 1)
	for i: int in 20:
		_each_tick(line_sim.advance(), line_sim)
	_check("ally check: a StartState's line said on its tick is no problem on a bot tick, and the check saw it", _broken.is_empty()
			and _ally_checked == 20 and _ally != null and _ally.lines_said() == 1, "%s %d" % [_broken, _ally_checked])
	_reset_run()


## What the cues path shows on a tick, in words: the listed cues, then the flame's target.
func _cue_words(sim: NightSim) -> String:
	var parts: PackedStringArray = []
	for one: CuePointer in CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks):
		parts.append("%s_%d%s" % [one.cue, one.dead_id, " self-lit" if one.show == NightTypes.CueShow.SELF_LIT else ""])
	parts.append("lean %d" % LightRules.lean_target(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry))
	return ", ".join(parts)


func _test_cues_reaches_its_cases() -> void:
	# Story 2.7 AC 7, D22: the cues path, on both nights, worked out by hand: every tick on which what is
	# listed or the lean's target changes. Section 2's middle is along 7.5; the warden stands at along 10
	# and walks 3.5 / 60 m a tick.
	var want: Array[Array] = [
		[0, "lean 0"],
		# The Grappler under section 2's left rail, 3.54 m off.
		[30, "ropes_shake_1, lean 1"],
		# The nest starts on 120, 10 m off: nothing. The Diver over the last section, by the gate's light.
		[210, "ropes_shake_1, fog_swirls_3, lean 1"],
		# The returner under the right rail, as near as the Grappler: the lower id keeps the flame.
		[300, "ropes_shake_1, fog_swirls_3, ropes_sway_4, lean 1"],
		# The Grappler's warning is over (30 + 360).
		[390, "fog_swirls_3, ropes_sway_4, lean 4"],
		# Walking from tick 450: past along 4.378 the right rail is over 4 m off (on tick 546, at 4.342);
		# from along 4.0 the far pier's end is lit (on 552, at 3.992).
		[546, "fog_swirls_3, lean 0"],
		[552, "dust_falls_2, fog_swirls_3, lean 2"],
		# The Diver's warning is over (210 + 480).
		[690, "dust_falls_2, lean 2"],
		# Everywhere from 700: the lit nest is self-lit too.
		[700, "dust_falls_2 self-lit, lean 2"],
		# The Grappler far off, in the dark, is self-lit as well; the nest is nearer.
		[780, "dust_falls_2 self-lit, ropes_shake_5 self-lit, lean 2"],
		# Ears only from 1000 to 1199: nothing, though two are sounding; then In the light.
		[1000, "lean 0"],
		[1200, "dust_falls_2, lean 2"],
		# Walking back from 1263 (at along 2): over 4 m from the end on 1297, at 4.042.
		[1297, "lean 0"],
	]
	for sections: int in [6, 4]:
		var got: Array[Array] = []
		var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
		var faults: WatchFaults = WatchFaults.new()
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = sections * 5.0
		var sim: NightSim = NightBot.cues(def, 1, faults,
				func(events: Array[NightEvent], night: NightSim) -> void:
					_each_tick(events, night)
					var words: String = _cue_words(night)
					if got.is_empty() or got.back()[1] != words:
						got.append([night.tick - 1, words]))
		var label: String = "bot: cues, %d sections" % sections
		_check("%s: what is shown and where the flame leans change on their ticks" % label, got == want, str(got))
		_check("%s: it runs 2600 ticks and ends where it began, with nobody sounding" % label, sim.tick == 2600 and sim.dead.is_empty()
				and absf(sim.warden.position.z + _length - 10.0) < TOL and sim.cue_mode == NightTypes.CueMode.IN_THE_LIGHT, str(sim.tick))
		_check("%s: every tick's checks found nothing, and no fault" % label, _broken.is_empty() and faults.total() == 0,
				"%s %s" % [" | ".join(_broken), faults.codes()])
		# The check's own counts, by hand. Shown: 360 (the Grappler) + 480 (the Diver) + 246 (the returner,
		# 300 to 545) + 148 + 97 (the nest, 552 to 699 and 1200 to 1296). Self-lit: 300 (the nest, 700 to
		# 999) + 220 (the far Grappler, 780 to 999). Hidden: the nest 432 + 200 + 1223, the returner 114, the
		# far Grappler 140. Leaned: 360 + 156 + 448 + 97.
		_check("%s: the check looked at 2600 ticks: 1331 cues shown, 520 self-lit, 2109 hidden, 1061 ticks of lean" % label,
				_cues_checked == 2600 and _cues != null and _cues.shown() == 1331 and _cues.self_lit() == 520 and _cues.hidden() == 2109
				and _cues.leaned() == 1061, "%d %d %d %d %d" % [_cues_checked, _cues.shown(), _cues.self_lit(), _cues.hidden(), _cues.leaned()])
	_check("bot: cues is one of the paths", NightBot.paths().has(NightBot.cues))
	# The older paths go through the same check with cues to see: the cries path on the one night (its
	# warden has the lantern), and on the test def, which has none, by the gate's light alone.
	for sections: int in [6, 4]:
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = sections * 5.0
		NightBot.cries(NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4), 1, WatchFaults.new(), _each_tick)
		_check("bot: cries, %d sections: 3060 ticks went past the cues' check, some shown and some hidden, %s" % [sections,
				"with a lean" if sections == 6 else "and no lean with no lantern"], _cues_checked == 3060 and _cues.shown() > 100
				and _cues.hidden() > 100 and _cues.self_lit() == 0 and (_cues.leaned() > 100) == (sections == 6) and _broken.is_empty(),
				"%d %d %d %s" % [_cues.shown(), _cues.hidden(), _cues.leaned(), _broken])
	_reset_run()


func _test_cues_is_the_same_on_every_seed() -> void:
	# Why cues runs on one seed (_seeds_of()): on seeds 1 and 7 it gives the same events, field for field,
	# but for the seed NIGHT_STARTED carries.
	var lines: Dictionary[int, PackedStringArray] = {1: PackedStringArray(), 7: PackedStringArray()}
	var seeds_seen: Array[int] = []
	for night_seed: int in [1, 7]:
		NightBot.cues(NightDefs.one_night(), night_seed, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						if event.kind == NightEvent.Kind.NIGHT_STARTED:
							seeds_seen.append(event.seed)
						else:
							lines[night_seed].append(_event_text(event)))
	# 5 warnings: each a start, a first cry and an end (15); 3 ropes, a second shriek and 6 sobs (10); each
	# called once, 2 s in (5): 30 events. Story 2.8: the first wave's one stroke and its tally: 32.
	_check("bot: cues on seeds 1 and 7 gives the same events but for the seed NIGHT_STARTED names", seeds_seen == [1, 7]
			and lines[1] == lines[7] and lines[1].size() == 32, "%s %d %d" % [seeds_seen, lines[1].size(), lines[7].size()])
	_check("bot: so cues is run on seed 1 alone", _seeds_of(NightBot.cues) == [1])


## One tick handed to a fresh cues' check (the lantern in hand unless `carried` is false) on a 30 m span,
## the warden mid-span: dead 1 a Grappler under section 3's left rail (3.54 m off), dead 2 a Diver over
## section 1 (12.5 m off), both begun on tick 10; `tick` is looked at after them.
func _cue_tick(pointers: Array, target: int, mode: NightTypes.CueMode = NightTypes.CueMode.IN_THE_LIGHT, carried: bool = true,
		ends: Array = [], tick: int = 15) -> PackedStringArray:
	_reset_run()
	_cues = CueCheck.new(carried, 6)
	var feet: Vector3 = Vector3(0.0, 0.0, -15.0)
	var starts: Array[Array] = [[1, NightTypes.DeadKind.GRAPPLER, Vector3(-2.5, 0.0, -17.5), [3, 0, 0]],
			[2, NightTypes.DeadKind.DIVER, Vector3(0.0, 0.0, -27.5), [1, 0, 0]]]
	var first: Array[Array] = [[1, &"ropes_shake", "SHOWN", 0, [3, 0, 0]]]
	var none: Array[Array] = []
	var no_ends: Array[int] = []
	var clean: PackedStringArray = _cue_problems(10, starts, no_ends, first if carried else none, 1 if carried else 0, feet,
			NightTypes.CueMode.IN_THE_LIGHT)
	_check("cue check: the night before the wrong tick is no problem", clean.is_empty(), str(clean))
	var typed_pointers: Array[Array] = []
	typed_pointers.assign(pointers)
	var typed_ends: Array[int] = []
	typed_ends.assign(ends)
	return _cue_problems(tick, none, typed_ends, typed_pointers, target, feet, mode)


func _test_the_cue_checks_can_fail() -> void:
	# D22: each line of the cues' check, handed a wrong value by hand through _cue_problems(), the
	# function _each_tick() calls. A place is [section, side (left 0), pier (far 0)].
	var shake: Array = [1, &"ropes_shake", "SHOWN", 5, [3, 0, 0]]
	var glow: Array = [1, &"ropes_shake", "SELF_LIT", 5, [3, 0, 0]]
	var far_glow: Array = [2, &"fog_swirls", "SELF_LIT", 5, [1, 0, 0]]
	var everywhere: NightTypes.CueMode = NightTypes.CueMode.EVERYWHERE
	var ears: NightTypes.CueMode = NightTypes.CueMode.EARS_ONLY
	_check("cue check: the lit Grappler shown and leaned to is no problem", _cue_tick([shake], 1).is_empty() and _cues_checked == 2
			and _cues.shown() == 2 and _cues.hidden() == 2 and _cues.leaned() == 2)
	_check("cue check: Everywhere, the near Grappler and the far Diver both self-lit is none either", _cue_tick([glow, far_glow], 1, everywhere).is_empty()
			and _cues.self_lit() == 2 and _cues.shown() == 1)
	var cases: Array[Array] = [
		["a lit cue that is not listed", "missing:", _cue_tick([], 1)],
		["Everywhere, a dark cue that is not listed", "missing:", _cue_tick([glow], 1, everywhere)],
		["Everywhere, a lit cue that is not self-lit", "wrong:", _cue_tick([shake, far_glow], 1, everywhere)],
		["Everywhere, the two in the other order", "order:", _cue_tick([far_glow, glow], 1, everywhere)],
		["a dark cue that is listed", "extra:", _cue_tick([shake, [2, &"fog_swirls", "SHOWN", 5, [1, 0, 0]]], 1)],
		["a cue listed in Ears only", "extra:", _cue_tick([shake], 0, ears)],
		["a cue listed twice", "extra:", _cue_tick([shake, shake], 1)],
		["another cue than its kind's", "wrong:", _cue_tick([[1, &"ropes_sway", "SHOWN", 5, [3, 0, 0]]], 1)],
		["a lit cue drawn self-lit", "wrong:", _cue_tick([glow], 1)],
		["a run that is one tick out", "wrong:", _cue_tick([[1, &"ropes_shake", "SHOWN", 4, [3, 0, 0]]], 1)],
		["a cue at another section", "wrong:", _cue_tick([[1, &"ropes_shake", "SHOWN", 5, [2, 0, 0]]], 1)],
		["a cue at the other rail", "wrong:", _cue_tick([[1, &"ropes_shake", "SHOWN", 5, [3, 1, 0]]], 1)],
		["a cue at the other pier", "wrong:", _cue_tick([[1, &"ropes_shake", "SHOWN", 5, [3, 0, 1]]], 1)],
		["a cue of one who never started", "stale:", _cue_tick([shake, [9, &"fog_swirls", "SHOWN", 5, [1, 0, 0]]], 1)],
		["a cue on the tick its warning ended", "stale:", _cue_tick([shake], 0, NightTypes.CueMode.IN_THE_LIGHT, true, [1])],
		["a lean to one who is out of reach", "lean:", _cue_tick([shake], 2)],
		["a lean to one whose warning ended", "lean:", _cue_tick([], 1, NightTypes.CueMode.IN_THE_LIGHT, true, [1])],
		["a lean in Ears only", "lean:", _cue_tick([], 1, ears)],
		["no lean though one is in reach", "nearer:", _cue_tick([shake], 0)],
		["Everywhere, a lean to the farther one", "nearer:", _cue_tick([glow, far_glow], 2, everywhere)],
		["a lean with no lantern", "no_lantern:", _cue_tick([], 1, NightTypes.CueMode.IN_THE_LIGHT, false)],
	]
	for case: Array in cases:
		var told: PackedStringArray = case[2]
		_check("cue check: %s is one problem, `%s`" % [case[0], case[1]], told.size() == 1 and told[0].begins_with(case[1]), str(told))
	# Two as near as each other: the lower id must win. Rails left and right of the feet.
	_reset_run()
	_cues = CueCheck.new(true, 6)
	var pair: Array[Array] = [[3, NightTypes.DeadKind.GRAPPLER, Vector3(-2.5, 0.0, -17.5), [3, 0, 0]],
			[4, NightTypes.DeadKind.RETURNER, Vector3(2.5, 0.0, -17.5), [3, 1, 0]]]
	var both: Array[Array] = [[3, &"ropes_shake", "SHOWN", 0, [3, 0, 0]], [4, &"ropes_sway", "SHOWN", 0, [3, 1, 0]]]
	var no_ends: Array[int] = []
	var found: PackedStringArray = _cue_problems(0, pair, no_ends, both, 4, Vector3(0.0, 0.0, -15.0), NightTypes.CueMode.IN_THE_LIGHT)
	_check("cue check: a lean to the higher id of two as near is `nearer:`", found.size() == 1 and found[0].begins_with("nearer:"), str(found))
	# Its own numbers a hair either side of 4 m and of the last section's far edge agree with the rule's.
	var geometry: SpanGeometry = _sim_with(_def_with(StartState.new()), 1).geometry
	var differ: PackedStringArray = []
	var feet: Vector3 = Vector3(0.7, 0.0, -14.3)
	for degree: int in 360:
		var way: Vector2 = Vector2.from_angle(deg_to_rad(degree))
		for metres: float in [3.9999, 4.0, 4.00009, 4.00011, 4.001]:
			var point: Vector3 = feet + Vector3(way.x * metres, 0.0, way.y * metres)
			if CueCheck._in_reach(point, feet) != LightRules.in_carried_light(point, feet, true):
				differ.append("%d degrees, %f" % [degree, metres])
	_check("cue check: its reach and the rule's give the same answer a hair either side of 4 m", differ.is_empty(), str(differ.slice(0, 3)))
	# Its points for a warning's facts are the sim's own, for every kind on both spans.
	var same: bool = true
	for sections: int in [6, 4]:
		geometry = _sim_with(_def_with(StartState.new(), sections), 1).geometry
		for case: Array in [[0, NightTypes.Side.LEFT, 2, NightTypes.Pier.FAR], [0, NightTypes.Side.RIGHT, 3, NightTypes.Pier.FAR],
				[1, NightTypes.Side.LEFT, 2, NightTypes.Pier.FAR], [2, NightTypes.Side.LEFT, 0, NightTypes.Pier.FAR],
				[2, NightTypes.Side.LEFT, 0, NightTypes.Pier.TOWN]]:
			same = same and CueCheck.point_of(case[0], case[1], geometry.cry_along(case[0], case[2], case[3]), sections).is_equal_approx(
					geometry.cue_point(case[0], case[2], case[1], case[3]))
	_check("cue check: its points are the sim's cue points on both spans", same)
	_reset_run()


func _test_every_tick_is_checked_for_the_cues() -> void:
	# The cues' check really runs on every tick of a bot night: _each_tick() given a tick whose events
	# say another warning ended than the sim's notes it: the check then holds the dead's cue for stale.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var start: StartState = StartState.new()
	start.warden_along = 15.0
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0)]
	var def: NightDef = _def_with(start)
	def.carried_lantern = true
	var sim: NightSim = _sim_with(def, 1)
	for i: int in 50:
		_each_tick(sim.advance(), sim)
	_check("cue check: 50 good ticks note nothing, and the check looked at each and saw the cue", _broken.is_empty() and _cues_checked == 50
			and _cues != null and _cues.shown() == 50 and _cues.leaned() == 50, "%s %d" % [_broken, _cues_checked])
	var ended: NightEvent = NightEvent.make(NightEvent.Kind.WARNING_ENDED)
	ended.dead_id = 1
	ended.dead_kind = NightTypes.DeadKind.GRAPPLER
	var stray: Array[NightEvent] = [ended]
	sim.advance()
	_each_tick(stray, sim)
	_check("cue check: a tick on which its warning ended while its cue is still listed is noted, for the cue and the lean", _broken.size() == 1
			and _broken[0].contains("stale:") and _broken[0].contains("lean:") and _cues_checked == 51, str(_broken))
	_broken = []
	# A lesson's cue state on a bot night is noted: the check does not know it.
	start = StartState.new()
	start.warden_along = 15.0
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0).with_lesson_cue(NightTypes.LessonCue.HELD)]
	def = _def_with(start)
	_reset_run()
	sim = _sim_with(def, 1)
	_each_tick(sim.advance(), sim)
	_check("cue check: a lesson's cue state on a bot night is noted", _broken.size() == 1 and _broken[0].contains("a cue state of the lesson"), str(_broken))
	_broken = []
	_reset_run()
	_check("cue check: a run's reset forgets the cues' check", _cues == null and _cues_checked == 0)


## Every stroke and tally of six waves of 10 s (600 ticks), by hand: [tick, "stroke" or "tally", its number].
## Wave n begins on (n - 1) x 600, its strokes are 90 ticks apart, and the tally comes with the last.
const SIX_TOLLS: Array[Array] = [
	[0, "stroke", 1], [0, "tally", 1],
	[600, "stroke", 1], [690, "stroke", 2], [690, "tally", 2],
	[1200, "stroke", 1], [1290, "stroke", 2], [1380, "stroke", 3], [1380, "tally", 3],
	[1800, "stroke", 1], [1890, "stroke", 2], [1980, "stroke", 3], [2070, "stroke", 4], [2070, "tally", 4],
	[2400, "stroke", 1], [2490, "stroke", 2], [2580, "stroke", 3], [2670, "stroke", 4], [2760, "stroke", 5], [2760, "tally", 5],
	[3000, "stroke", 1], [3090, "stroke", 2], [3180, "stroke", 3], [3270, "stroke", 4], [3360, "stroke", 5], [3450, "stroke", 6],
	[3450, "tally", 6],
]
## How many entries of SIX_TOLLS a night of that many waves has: the tolls of its waves and no more.
const TOLLS_OF_WAVES: Dictionary[int, int] = {1: 2, 2: 5, 3: 9, 4: 14, 5: 20, 6: 27}


## The strokes and tallies among `events`, as SIX_TOLLS writes them.
func _toll_of(events: Array[NightEvent], tick: int) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.BELL_STRUCK:
			out.append([tick, "stroke", roundi(event.amount)])
		elif event.kind == NightEvent.Kind.TALLY_CHALKED:
			out.append([tick, "tally", roundi(event.amount)])
	return out


func _test_toll_reaches_its_cases() -> void:
	# Story 2.8 AC 5, D14: the toll path, on both nights: six waves of 10 s, one Grappler due 0.5 s into each, so
	# the bell is checked beside the gate. Every stroke and tally is on its tick (SIX_TOLLS), and the six
	# warnings start on theirs: none waits, and the toll moves none.
	for sections: int in [6, 4]:
		var got: Array[Array] = []
		var starts: Array[int] = []
		var held: Array[int] = [0]
		var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
		var faults: WatchFaults = WatchFaults.new()
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = sections * 5.0
		var sim: NightSim = NightBot.toll(def, 1, faults,
				func(events: Array[NightEvent], night: NightSim) -> void:
					_each_tick(events, night)
					got.append_array(_toll_of(events, night.tick - 1))
					for event: NightEvent in events:
						if event.kind == NightEvent.Kind.WARNING_STARTED:
							starts.append(night.tick - 1)
						elif event.kind == NightEvent.Kind.WARNING_HELD:
							held[0] += 1)
		var label: String = "bot: toll, %d sections" % sections
		_check("%s: its 21 strokes and 6 tallies come on their ticks, with their numbers" % label, got == SIX_TOLLS, str(got))
		_check("%s: the six Grapplers start half a second into their waves, and none waits" % label,
				starts == [30, 630, 1230, 1830, 2430, 3030] and held[0] == 0, "%s %d" % [starts, held[0]])
		_check("%s: the night has six tolled waves of 10 s with the lull from 5 s, and neither its toll nor its timetable has a problem" % label,
				def.tolled_waves == 6 and def.wave_s == 10.0 and def.lull_from_s == 5.0 and WaveRules.toll_problem(def).is_empty()
				and WaveRules.timetable_problems(def).is_empty() and def.timetable.size() == 6)
		_check("%s: it runs 3600 ticks, past the last tally, and ends with nobody sounding" % label, sim.tick == 3600 and sim.dead.is_empty(),
				str(sim.tick))
		_check("%s: every tick's checks found nothing, and no fault" % label, _broken.is_empty() and faults.total() == 0,
				"%s %s" % [" | ".join(_broken), faults.codes()])
		_check("%s: the toll's check looked at 3600 ticks: 21 strokes and 6 tallies" % label, _toll_checked == 3600 and _toll != null
				and _toll.struck() == 21 and _toll.chalked() == 6, "%d %d %d" % [_toll_checked, _toll.struck(), _toll.chalked()])
	_check("bot: toll is one of the thirteen paths", NightBot.paths().has(NightBot.toll) and NightBot.paths().size() == 13,
			str(NightBot.paths().size()))
	# The older paths go through the same check: the one night's first wave on the cries path, and on the
	# test def, which tolls nothing, no stroke at all.
	for sections: int in [6, 4]:
		_reset_run()
		_broken = []
		_want_planks = sections * 8
		_want_ropes = sections * 2
		_length = sections * 5.0
		NightBot.cries(NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4), 1, WatchFaults.new(), _each_tick)
		var each: int = 1 if sections == 6 else 0
		_check("bot: cries, %d sections: 3060 ticks went past the toll's check, with %d stroke and %d tally" % [sections, each, each],
				_toll_checked == 3060 and _toll.struck() == each and _toll.chalked() == each and _broken.is_empty(),
				"%d %d %s" % [_toll.struck(), _toll.chalked(), _broken])
	_reset_run()


func _test_toll_is_the_same_on_every_seed() -> void:
	# Why toll runs on one seed (_seeds_of()): on seeds 1 and 7 it gives the same events, field for field, but
	# for the seed NIGHT_STARTED carries.
	var lines: Dictionary[int, PackedStringArray] = {1: PackedStringArray(), 7: PackedStringArray()}
	var seeds_seen: Array[int] = []
	for night_seed: int in [1, 7]:
		NightBot.toll(NightDefs.one_night(), night_seed, WatchFaults.new(),
				func(events: Array[NightEvent], _sim: NightSim) -> void:
					for event: NightEvent in events:
						if event.kind == NightEvent.Kind.NIGHT_STARTED:
							seeds_seen.append(event.seed)
						else:
							lines[night_seed].append(_event_text(event)))
	# 21 strokes and 6 tallies (27); 6 warnings, each a start, a cry, a rope and an end (24); the ally calls
	# those of waves 1 to 3 (3), and from wave 4 none, as each is ahead of the bot: 54 events.
	_check("bot: toll on seeds 1 and 7 gives the same events but for the seed NIGHT_STARTED names", seeds_seen == [1, 7]
			and lines[1] == lines[7] and lines[1].size() == 54, "%s %d %d" % [seeds_seen, lines[1].size(), lines[7].size()])
	_check("bot: so toll is run on seed 1 alone", _seeds_of(NightBot.toll) == [1])


func _test_the_toll_over_one_to_six_waves() -> void:
	# Story 2.8 AC 5: nights over test timetables of one to six waves of 10 s, a Diver in each, every tick
	# through every check: each wave has exactly its number of strokes and one tally, in order, by the list
	# written out above, and by the per-tick check. 12,600 ticks in all.
	var ticks: int = 0
	for waves: int in range(1, 7):
		var def: NightDef = _def_with(StartState.new(), 4)
		def.wave_s = 10.0
		def.lull_from_s = 9.0
		def.tolled_waves = waves
		for wave: int in range(1, waves + 1):
			def.timetable.append(TimetableEntry.diver(wave, 0.0, 1 + wave % 4))
		_reset_run()
		_broken = []
		_want_planks = 32
		_want_ropes = 8
		_length = 20.0
		var sim: NightSim = _sim_with(def, waves)
		var got: Array[Array] = []
		for i: int in waves * 600:
			var events: Array[NightEvent] = sim.advance()
			_each_tick(events, sim)
			got.append_array(_toll_of(events, i))
			ticks += 1
		var want: Array[Array] = SIX_TOLLS.slice(0, TOLLS_OF_WAVES[waves])
		_check("tolls: %d waves: wave n rings n times and chalks one tally, on their ticks: %d strokes" % [waves, want.size() - waves],
				got == want and want.back() == [(waves - 1) * 690, "tally", waves], str(got))
		_check("tolls: %d waves: every tick's checks found nothing, over %d ticks, and no fault" % [waves, waves * 600], _broken.is_empty()
				and _toll_checked == waves * 600 and _toll.struck() == want.size() - waves and _toll.chalked() == waves
				and _faults.total() == 0, "%s %d %s" % [" | ".join(_broken), _toll_checked, _faults.codes()])
	_check("tolls: 12,600 ticks were looked at", ticks == 12600, str(ticks))
	_reset_run()


## One tick handed to a fresh toll's check, for a night of three tolled waves of 10 s: `strokes` as [place,
## number] or [place, number, sound], `tallies` as [place, number], `on_board` what tallies_at() would give.
func _toll_tick(tick: int, strokes: Array, tallies: Array, on_board: int, tolled_waves: int = 3) -> PackedStringArray:
	_reset_run()
	_toll = TollCheck.new(600, tolled_waves)
	var typed_strokes: Array[Array] = []
	for stroke: Array in strokes:
		typed_strokes.append([stroke[0], float(stroke[1]), stroke[2] if stroke.size() > 2 else &"town_bell"])
	var typed_tallies: Array[Array] = []
	for tally: Array in tallies:
		typed_tallies.append([tally[0], float(tally[1])])
	return _toll_problems(tick, typed_strokes, typed_tallies, on_board)


func _test_the_toll_checks_can_fail() -> void:
	# D15: each line of the toll's check, handed a wrong value by hand through _toll_problems(), the
	# function _each_tick() calls. Wave 2 begins on tick 600 and its toll ends on 690; wave 3's on 1380.
	var right: Array[PackedStringArray] = [_toll_tick(0, [[1, 1]], [[2, 1]], 1), _toll_tick(1, [], [], 1), _toll_tick(599, [], [], 1),
			_toll_tick(600, [[0, 1]], [], 1), _toll_tick(690, [[0, 2]], [[1, 2]], 2), _toll_tick(1380, [[0, 3]], [[1, 3]], 3),
			_toll_tick(1800, [], [], 3), _toll_tick(0, [], [], 0, 0)]
	_check("toll check: a stroke, a tally right after a toll's last, a quiet tick and a night with no toll are no problem",
			right.all(func(found: PackedStringArray) -> bool: return found.is_empty()), str(right))
	_check("toll check: it counts what it is handed", _toll_tick(690, [[0, 2]], [[1, 2]], 2).is_empty() and _toll_checked == 1
			and _toll.struck() == 1 and _toll.chalked() == 1)
	var cases: Array[Array] = [
		["no stroke on a wave's first tick", "stroke:", _toll_tick(600, [], [], 1)],
		["a stroke a tick early", "stroke:", _toll_tick(599, [[0, 1]], [], 1)],
		["a stroke a tick late", "stroke:", _toll_tick(601, [[0, 1]], [], 1)],
		["a stroke 89 ticks after the first", "stroke:", _toll_tick(689, [[0, 2]], [], 1)],
		["a third stroke in wave 2", "stroke:", _toll_tick(780, [[0, 3]], [], 2)],
		["a stroke with another number", "stroke:", _toll_tick(600, [[0, 2]], [], 1)],
		["a stroke with no number", "stroke:", _toll_tick(600, [[0, 0]], [], 1)],
		["two strokes at once", "stroke:", _toll_tick(600, [[0, 1], [1, 1]], [], 1)],
		["a stroke with no sound", "stroke:", _toll_tick(600, [[0, 1, &""]], [], 1)],
		["a stroke with another sound", "stroke:", _toll_tick(600, [[0, 1, &"wind"]], [], 1)],
		["a toll after the last tolled wave", "stroke:", _toll_tick(1800, [[0, 1]], [], 3)],
		["a stroke on a night with no toll", "stroke:", _toll_tick(0, [[1, 1]], [], 0, 0)],
		["no tally on a toll's last stroke", "tally:", _toll_tick(690, [[0, 2]], [], 2)],
		["a tally on a toll's first stroke", "tally:", _toll_tick(600, [[0, 1]], [[1, 2]], 1)],
		["a tally with no stroke", "tally:", _toll_tick(700, [], [[0, 2]], 2)],
		["a tally with another number", "tally:", _toll_tick(690, [[0, 2]], [[1, 1]], 2)],
		["two tallies at once", "tally:", _toll_tick(690, [[0, 2]], [[1, 2], [2, 2]], 2)],
		["the tally before its stroke", "order:", _toll_tick(690, [[1, 2]], [[0, 2]], 2)],
		["another event between the two", "order:", _toll_tick(690, [[0, 2]], [[2, 2]], 2)],
		["a board that has not got its new tally yet", "board:", _toll_tick(690, [[0, 2]], [[1, 2]], 1)],
		["a board that gets its tally a tick early", "board:", _toll_tick(689, [], [], 2)],
		["a board with a tally too many", "board:", _toll_tick(1800, [], [], 4)],
		["tallies on a night with no toll", "board:", _toll_tick(5, [], [], 1, 0)],
	]
	for case: Array in cases:
		var told: PackedStringArray = case[2]
		_check("toll check: %s is one problem, `%s`" % [case[0], case[1]], told.size() == 1 and told[0].begins_with(case[1]), str(told))
	_reset_run()


func _test_every_tick_is_checked_for_the_toll() -> void:
	# The toll's check really runs on every tick of a bot night: _each_tick() given a tick whose stroke is
	# missing, and one with a stroke the night does not owe, notes each. Two tolled waves of 10 s, no warnings.
	_reset_run()
	_broken = []
	_want_planks = 48
	_want_ropes = 12
	_length = 30.0
	var def: NightDef = _def_with(StartState.new())
	def.wave_s = 10.0
	def.tolled_waves = 2
	var sim: NightSim = _sim_with(def, 1)
	for i: int in 600:
		_each_tick(sim.advance(), sim)
	_check("toll check: 600 good ticks note nothing, and the check looked at each", _broken.is_empty() and _toll_checked == 600
			and _toll != null and _toll.struck() == 1 and _toll.chalked() == 1, "%s %d" % [_broken, _toll_checked])
	var none: Array[NightEvent] = []
	sim.advance()
	_each_tick(none, sim)
	_check("toll check: a tick that lost its stroke is noted", _broken.size() == 1 and _broken[0].contains("stroke: on tick 600"), str(_broken))
	_broken = []
	var stray: NightEvent = NightEvent.make(NightEvent.Kind.BELL_STRUCK)
	stray.sound = &"town_bell"
	stray.amount = 2.0
	var early: Array[NightEvent] = [stray]
	sim.advance()
	_each_tick(early, sim)
	_check("toll check: a tick with a stroke the night does not owe is noted", _broken.size() == 1 and _broken[0].contains("stroke: on tick 601")
			and _toll_checked == 602, str(_broken))
	_broken = []
	_reset_run()
	_check("toll check: a run's reset forgets the toll's check", _toll == null and _toll_checked == 0)


func _test_loop_reaches_its_cases() -> void:
	# Story 3.0: what the loop bot's night is written to meet, on 6 and on 4 sections.
	for sections: int in [6, 4]:
		var label: String = "loop, %d sections" % sections
		var counts: Dictionary[NightEvent.Kind, int] = {}
		var refused: Array[NightTypes.Reason] = []
		var faults: WatchFaults = WatchFaults.new()
		var def: NightDef = NightDefs.one_night() if sections == 6 else _def_with(StartState.new(), 4)
		var sim: NightSim = NightBot.loop(def, 1, faults, func(events: Array[NightEvent], _s: NightSim) -> void:
			for event: NightEvent in events:
				counts[event.kind] = counts.get(event.kind, 0) + 1
				if event.kind == NightEvent.Kind.REFUSED:
					refused.append(event.reason))
		_check("%s: one trapdoor built, dropped twice, hauled up once" % label, counts.get(NightEvent.Kind.TRAPDOOR_BUILT, 0) == 1
				and counts.get(NightEvent.Kind.TRAPDOOR_DROPPED, 0) == 2 and counts.get(NightEvent.Kind.TRAPDOOR_HAULED, 0) == 1, str(counts))
		_check("%s: the only refusal is the locked rail" % label, refused == [NightTypes.Reason.RAIL_LOCKED], str(refused))
		_check("%s: two or three fell, and at least two put a window out" % label, counts.get(NightEvent.Kind.DEAD_FELL, 0) in [2, 3]
				and counts.get(NightEvent.Kind.DEAD_CROSSED, 0) >= 2 and sim.windows_lit <= 10, str(counts))
		_check("%s: no fault" % label, faults.total() == 0, str(faults.codes()))
