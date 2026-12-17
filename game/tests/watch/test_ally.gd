## The ally's calls (story 2.6 AC 1 to 4; D3 to D10; GDD Game Mechanics 8; GD-39, GD-74). About 2 s
## after a warning starts the ally calls its level; from wave 4 only a warning the warden is not
## facing 4 s in is called. The ally says one line at a time: a line that is due waits its turn, and
## one that cannot start within 4 s is dropped.
##
## Spec values written out (60 ticks a second): the call 2 s into a warning (120 ticks); from wave 4
## the mark is 4 s in (240); a call that cannot start within 4 s (240) of when it was due is dropped;
## a caption stays for its line and at least 2 s (120); 0.3 s (18) between two captions; facing is
## within 45 degrees flat, or within 1.5 m flat. The stand-in lines last 36 ticks ("Below!",
## "Above!"), 60 ("In the walls!", "Listen again."), 180 ("Listen. When one calls, turn to it.") and
## 30 ("Yes."). A Grappler's and the returner's warning is 360 ticks, a Diver's 480, a nest's 2400;
## two warnings start 90 ticks apart or more, four at a time at most.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const GRAPPLER: int = NightTypes.DeadKind.GRAPPLER
const DIVER: int = NightTypes.DeadKind.DIVER
const NEST: int = NightTypes.DeadKind.NEST
const RETURNER: int = NightTypes.DeadKind.RETURNER
const BELOW: int = NightTypes.Level.BELOW
const ABOVE: int = NightTypes.Level.ABOVE
const INSIDE: int = NightTypes.Level.INSIDE
const CALLED: NightEvent.Kind = NightEvent.Kind.ALLY_CALLED
const DROPPED: NightEvent.Kind = NightEvent.Kind.ALLY_CALL_DROPPED
const ENDED: NightEvent.Kind = NightEvent.Kind.WARNING_ENDED
const STARTED: NightEvent.Kind = NightEvent.Kind.WARNING_STARTED
const CUE_MODE: NightTypes.Option = NightTypes.Option.CUE_MODE
## The middle of the six-section span, in metres from the far pier: section 2's deck (along 7.5) is
## straight ahead of a warden there who faces the far pier, section 5's (along 22.5) straight behind.
const MID: float = 15.0
## Section 2 is ahead of the warden at MID, section 5 behind.
const AHEAD: int = 2
const BEHIND: int = 5


## A test night with the ally: `warnings` and `lines` from the StartState, waves of `wave_s` (0: no
## wave length, every warning is wave 1), the warden at `along` (-1: the landing) facing the far pier.
func _def(warnings: Array[WarningStart], lines: Array[AllyLineStart] = [], wave_s: float = 0.0, along: float = -1.0) -> NightDef:
	var start: StartState = StartState.new()
	start.warnings = warnings
	start.lines = lines
	start.warden_along = along
	var def: NightDef = _def_with(start)
	def.ally_calls = true
	def.wave_s = wave_s
	return def


## The events of each tick from the sim's next tick on, for `ticks` ticks: tick -> its events.
func _by_tick(sim: NightSim, ticks: int) -> Dictionary[int, Array]:
	var out: Dictionary[int, Array] = {}
	for i: int in ticks:
		var tick: int = sim.tick
		var events: Array[NightEvent] = sim.advance()
		if not events.is_empty():
			out[tick] = events
	return out


## Every event of `kind` in a run, in order, each [tick, line id, dead id].
func _of(run: Dictionary[int, Array], kind: NightEvent.Kind) -> Array[Array]:
	var out: Array[Array] = []
	for tick: int in run:
		for event: NightEvent in run[tick]:
			if event.kind == kind:
				out.append([tick, event.id, event.dead_id])
	return out


## The first event of `kind` in a run; null when there is none.
func _first(run: Dictionary[int, Array], kind: NightEvent.Kind) -> NightEvent:
	for tick: int in run:
		for event: NightEvent in run[tick]:
			if event.kind == kind:
				return event
	return null


## The ticks of a run's events of `kind`, in order.
## "first..last (count)" of a list of ticks, for a check's detail; "none" for an empty list. A detail
## is worked out before its check, so it must not raise on the very run it is for (code review of
## story 2.6: front() of an empty list, and the text of an event that is not there, did).
func _span(ticks: Array[int]) -> String:
	return "none" if ticks.is_empty() else "%d..%d (%d)" % [ticks.front(), ticks.back(), ticks.size()]


## The text of `event` for a check's detail; "no event" for null.
func _event_or_none(event: NightEvent) -> String:
	return "no event" if event == null else _event_text(event)


func _ticks_of(run: Dictionary[int, Array], kind: NightEvent.Kind) -> Array[int]:
	var out: Array[int] = []
	for entry: Array in _of(run, kind):
		out.append(entry[0])
	return out


func _test_the_numbers() -> void:
	# GD-39, GDD Game Mechanics 8, UX-26, EXPERIENCE.md caption-line, GD-74: the rule numbers, and
	# each turned into ticks once.
	_check("numbers: the call comes 2 s into a warning", AllyConstants.CALL_AFTER_S == 2.0)
	_check("numbers: from wave 4 it is judged 4 s in", AllyConstants.LATE_CALL_AFTER_S == 4.0)
	_check("numbers: a call is dropped after 4 s", AllyConstants.DROP_AFTER_S == 4.0)
	_check("numbers: waves 1 to 3 call every warning", AllyConstants.EVERY_WARNING_UNTIL_WAVE == 3)
	_check("numbers: a caption stays at least 2 s", AllyConstants.CAPTION_MIN_S == 2.0)
	_check("numbers: 0.3 s between two captions", AllyConstants.CAPTION_GAP_S == 0.3)
	_check("numbers: facing is within 45 degrees or 1.5 m", WardenConstants.FACING_WITHIN_DEG == 45.0
			and WardenConstants.FACING_NEAR == 1.5)
	var ticks: NightTicks = NightTicks.new()
	# D6: both marks fall inside every kind's warning, so its dead is still listed when each is judged.
	# A warning tuned to 4 s or under would never be called from wave 4 on (code review of story 2.6).
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		_check("numbers: a %s's warning runs longer than the 4 s mark (240 ticks)" % NightTypes.dead_kind_id(kind),
				DeadRules.warning_ticks(kind, ticks) > 240, str(DeadRules.warning_ticks(kind, ticks)))
	_check("numbers: in ticks they are 120, 240, 240, 120 and 18", [ticks.ally_call, ticks.ally_late_call, ticks.ally_drop,
			ticks.caption_min, ticks.caption_gap] == [120, 240, 240, 120, 18], str([ticks.ally_call, ticks.ally_late_call,
			ticks.ally_drop, ticks.caption_min, ticks.caption_gap]))


func _test_a_call_two_seconds_in() -> void:
	# AC 1 (GD-39): a warning that starts on tick 30 is called on tick 150 exactly, with its level's
	# line; the event carries the line as id and sound, and the warning's own facts.
	var cases: Array[Array] = [
		[WarningStart.grappler(2, RIGHT, 30), &"ally_below", GRAPPLER, BELOW, 2, RIGHT, 7.5],
		[WarningStart.diver(3, 30), &"ally_above", DIVER, ABOVE, 3, LEFT, 12.5],
		[WarningStart.nest(FAR, 30), &"ally_inside", NEST, INSIDE, 0, LEFT, 0.0],
		[WarningStart.nest(TOWN, 30), &"ally_inside", NEST, INSIDE, 0, LEFT, 30.0],
		[WarningStart.returner(4, RIGHT, 30), &"ally_below", RETURNER, BELOW, 4, RIGHT, 17.5],
	]
	for case: Array in cases:
		var sim: NightSim = _sim_with(_def([case[0]]), 1)
		var run: Dictionary[int, Array] = _by_tick(sim, 400)
		var kind_id: String = NightTypes.dead_kind_id(case[2])
		_check("call: a %s that starts on 30 is called on 150 exactly, once, and nothing is dropped" % kind_id,
				_of(run, CALLED) == [[150, case[1], 1]] and _of(run, DROPPED).is_empty(), str(_of(run, CALLED)))
		var event: NightEvent = _first(run, CALLED)
		if event == null:
			continue
		_check("call: the %s's call carries the line as its sound, and the warning's kind, level, section, side and along"
				% kind_id, event.sound == case[1] and event.dead_kind == case[2] and event.level == case[3]
				and event.section == case[4] and event.side == case[5] and is_equal_approx(event.along, case[6])
				and is_equal_approx(event.t, 2.5), _event_text(event))
		_check("call: the night ran with no fault", _faults.total() == 0, str(_faults.codes()))
	# The line follows the level, and the call comes in step 12 of its tick: after that tick's
	# warning events.
	var sim_order: NightSim = _sim_with(_def([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(3, 120)]), 1)
	var order: Dictionary[int, Array] = _by_tick(sim_order, 121)
	_check("call: on tick 120 the Diver's start comes before the Grappler's call", order.has(120)
			and _kinds(order[120] as Array[NightEvent]) == [STARTED, NightEvent.Kind.CRY_STARTED, CALLED],
			str(order.get(120, [])))


func _test_the_caption_follows_the_line() -> void:
	# UX-26, D7: a line begun on tick S shows its caption for its own length and at least 120 ticks;
	# the ally is busy 18 ticks more. "Below!" is 36 ticks: spoken 150 to 185, shown 150 to 269, the
	# ally free from 288.
	var sim: NightSim = _sim_with(_def([WarningStart.grappler(2, LEFT, 30)]), 1)
	var shown: Array[int] = []
	var spoken: Array[int] = []
	var busy: Array[int] = []
	var other: Array[StringName] = []
	for tick: int in 400:
		sim.advance()
		var caption: StringName = AllyRules.caption(sim.ally, sim.ticks)
		if caption == &"ally_below":
			shown.append(tick)
		elif caption != &"":
			other.append(caption)
		if AllyRules.speaking(sim.ally):
			spoken.append(tick)
		if not AllyRules.is_free(sim.ally):
			busy.append(tick)
	_check("caption: 'Below!' shows on ticks 150 to 269 and on no other", shown == range(150, 270) and other.is_empty(),
			"%s, other %s" % [_span(shown), other])
	_check("caption: it is spoken on ticks 150 to 185", spoken == range(150, 186), _span(spoken))
	_check("caption: the ally is busy on ticks 150 to 287", busy == range(150, 288), _span(busy))
	# Free again, every fact of the ally is at rest: no line, its ticks at 0, nothing queued or asked
	# (the warning ended on 390), nothing to come.
	_check("caption: once free, the ally's facts are all at rest", sim.ally.values() == [&"", 0, [], [], []], str(sim.ally.values()))
	# The long line (180 ticks) shows for its own length: ticks 10 to 189, busy until 207.
	sim = _sim_with(_def([], [AllyLineStart.at(&"lesson_open", 10)]), 1)
	shown = []
	spoken = []
	busy = []
	for tick: int in 300:
		sim.advance()
		if AllyRules.caption(sim.ally, sim.ticks) == &"lesson_open":
			shown.append(tick)
		if AllyRules.speaking(sim.ally):
			spoken.append(tick)
		if not AllyRules.is_free(sim.ally):
			busy.append(tick)
	_check("caption: the 180-tick line shows on ticks 10 to 189, is spoken as long and keeps the ally until 207",
			shown == range(10, 190) and spoken == range(10, 190) and busy == range(10, 208),
			"%s %s %s" % [_span(shown), _span(spoken), _span(busy)])
	# The pure forms, with the numbers written out.
	var ticks: NightTicks = NightTicks.new()
	_check("caption: caption_ticks is 120 for the five short lines and 180 for the long one",
			[AllyRules.caption_ticks(&"ally_below", ticks), AllyRules.caption_ticks(&"ally_above", ticks),
			AllyRules.caption_ticks(&"ally_inside", ticks), AllyRules.caption_ticks(&"lesson_open", ticks),
			AllyRules.caption_ticks(&"lesson_yes", ticks), AllyRules.caption_ticks(&"lesson_again", ticks)]
			== [120, 120, 120, 180, 120, 120])
	_check("caption: busy_ticks is 138 for a short line and 198 for the long one",
			AllyRules.busy_ticks(&"lesson_yes", ticks) == 138 and AllyRules.busy_ticks(&"lesson_open", ticks) == 198)
	var idle: AllyState = AllyState.new()
	_check("caption: an idle ally shows nothing, speaks nothing and is free", AllyRules.caption(idle, ticks) == &""
			and not AllyRules.speaking(idle) and AllyRules.is_free(idle))


func _test_the_gap_between_two_lines() -> void:
	# AC 3, model case B: two Grapplers due on 30 and 120 are called on 150 and 288: the second waits
	# for the first caption (150 to 269) and 18 ticks more, and never starts on 287.
	var sim: NightSim = _sim_with(_def([WarningStart.grappler(2, LEFT, 30), WarningStart.grappler(3, RIGHT, 120)]), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 500)
	_check("gap: two calls due on 150 and 240 start on 150 and 288", _of(run, CALLED) == [[150, &"ally_below", 1],
			[288, &"ally_below", 2]], str(_of(run, CALLED)))
	# Model case F: after the long line (caption 180 ticks) the next starts 198 ticks on.
	sim = _sim_with(_def([], [AllyLineStart.at(&"lesson_open", 0), AllyLineStart.at(&"lesson_yes", 10)]), 1)
	run = _by_tick(sim, 500)
	_check("gap: after the 180-tick line the next line starts on 198", _of(run, CALLED) == [[0, &"lesson_open", 0],
			[198, &"lesson_yes", 0]], str(_of(run, CALLED)))
	# Only one line starts on a tick, and lines due on one tick go in list order.
	sim = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 5), AllyLineStart.at(&"lesson_again", 5),
			AllyLineStart.at(&"ally_above", 5)]), 1)
	run = _by_tick(sim, 500)
	_check("gap: of three lines due on tick 5 the first two are said on 5 and 143, in list order", _of(run, CALLED)
			== [[5, &"lesson_yes", 0], [143, &"lesson_again", 0]], str(_of(run, CALLED)))
	_check("gap: the third could only start on 281, 276 ticks late: it is dropped on 245", _of(run, DROPPED)
			== [[245, &"ally_above", 0]], str(_of(run, DROPPED)))


func _test_the_drop() -> void:
	# AC 3, model case E1: a line that waits exactly 240 ticks still starts. Lines due on 0, 0 and 36
	# are said on 0, 138 and 276.
	var sim: NightSim = _sim_with(_def([], [AllyLineStart.at(&"ally_below", 0), AllyLineStart.at(&"ally_above", 0),
			AllyLineStart.at(&"ally_inside", 36)]), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 600)
	_check("drop: a line that waits exactly 240 ticks is said (0, 138, 276) and nothing is dropped", _of(run, CALLED)
			== [[0, &"ally_below", 0], [138, &"ally_above", 0], [276, &"ally_inside", 0]] and _of(run, DROPPED).is_empty(),
			"%s %s" % [_of(run, CALLED), _of(run, DROPPED)])
	# Model case E2: due one tick earlier it would wait 241: it is dropped on its 240th tick, 275.
	sim = _sim_with(_def([], [AllyLineStart.at(&"ally_below", 0), AllyLineStart.at(&"ally_above", 0),
			AllyLineStart.at(&"ally_inside", 35)]), 1)
	run = _by_tick(sim, 600)
	_check("drop: a line that would wait 241 ticks is dropped on tick 275 and never said", _of(run, CALLED)
			== [[0, &"ally_below", 0], [138, &"ally_above", 0]] and _of(run, DROPPED) == [[275, &"ally_inside", 0]],
			"%s %s" % [_of(run, CALLED), _of(run, DROPPED)])
	var dropped: NightEvent = _first(run, DROPPED)
	_check("drop: the dropped line's event has no sound and no warning", dropped != null and dropped.sound == &""
			and dropped.dead_id == 0 and dropped.dead_kind == -1 and dropped.level == -1 and dropped.section == 0)
	_check("drop: a dropped line leaves the queue", sim.ally.queue.is_empty(), str(sim.ally.queue.size()))
	# Model case C: eight Grapplers due on tick 0. The gate starts them on 0, 90, 180, 270, 361, 451,
	# 541 and 631; their calls are due 120 ticks later each. Six are said, 138 ticks apart; the
	# seventh (due 661) could only start on 948, 287 ticks late: it is dropped on 901; the eighth
	# (due 751) is said on 948.
	var eight: Array[WarningStart] = []
	for section: int in [1, 2, 3, 4]:
		eight.append(WarningStart.grappler(section, LEFT, 0))
		eight.append(WarningStart.grappler(section, RIGHT, 0))
	sim = _sim_with(_def(eight), 1)
	run = _by_tick(sim, 1200)
	_check("drop: eight warnings due at once start on 0, 90, 180, 270, 361, 451, 541, 631", _ticks_of(run, STARTED)
			== [0, 90, 180, 270, 361, 451, 541, 631], str(_ticks_of(run, STARTED)))
	_check("drop: their calls come on 120, 258, 396, 534, 672, 810 and 948, for the dead 1 to 6 and 8", _of(run, CALLED)
			== [[120, &"ally_below", 1], [258, &"ally_below", 2], [396, &"ally_below", 3], [534, &"ally_below", 4],
			[672, &"ally_below", 5], [810, &"ally_below", 6], [948, &"ally_below", 8]], str(_of(run, CALLED)))
	_check("drop: the seventh's call is dropped on 901", _of(run, DROPPED) == [[901, &"ally_below", 7]], str(_of(run, DROPPED)))
	dropped = _first(run, DROPPED)
	_check("drop: the dropped call carries its warning's facts (a Grappler under the left rail of section 4) and no sound",
			dropped != null and dropped.dead_kind == GRAPPLER and dropped.level == BELOW and dropped.section == 4
			and dropped.side == LEFT and is_equal_approx(dropped.along, 17.5) and dropped.sound == &"", _event_or_none(dropped))
	_check("drop: the crowded night ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_waves() -> void:
	# AC 1, AC 2 (GD-39), with waves of 10 s (600 ticks): wave 4 begins on tick 1800. The warden
	# stands mid-span facing the far pier: a Diver over section 2 is faced, one over section 5 is not.
	# A warning that starts on 1799 is wave 3's: called 2 s in, faced or not.
	var sim: NightSim = _sim_with(_def([WarningStart.diver(AHEAD, 1799)], [], 10.0, MID), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 2400)
	_check("waves: a faced warning that starts on 1799 (wave 3) is called on 1919", _of(run, CALLED) == [[1919, &"ally_above", 1]],
			str(_of(run, CALLED)))
	# One that starts on 1800 is wave 4's: nothing at 2 s; faced at 4 s, nothing at all.
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2400)
	_check("waves: a faced warning that starts on 1800 (wave 4) is never called", _of(run, CALLED).is_empty()
			and _of(run, DROPPED).is_empty(), str(_of(run, CALLED)))
	# Not faced at 4 s: called on 2040, and not on 1920.
	sim = _sim_with(_def([WarningStart.diver(BEHIND, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2400)
	_check("waves: a warning of wave 4 that is not faced is called on 2040, 4 s in", _of(run, CALLED) == [[2040, &"ally_above", 1]],
			str(_of(run, CALLED)))
	# A warning's wave is the wave running when it starts (D5): one due on 1799 that the gate holds
	# until 1840 (the last start was on 1750) is wave 4's. Faced, it is never called.
	sim = _sim_with(_def([WarningStart.diver(BEHIND, 1750), WarningStart.diver(AHEAD, 1799)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2400)
	_check("waves: the second warning, due on 1799, starts on 1840", _ticks_of(run, STARTED) == [1750, 1840],
			str(_ticks_of(run, STARTED)))
	_check("waves: it follows wave 4: only the first, of wave 3, is called (on 1870)", _of(run, CALLED) == [[1870, &"ally_above", 1]],
			str(_of(run, CALLED)))
	# Waves past 6 follow the rule of wave 4: tick 3600 is wave 7's first.
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 3600), WarningStart.diver(BEHIND, 3700)], [], 10.0, MID), 1)
	run = _by_tick(sim, 4300)
	_check("waves: in wave 7 the faced warning is not called and the other is, 4 s in (3940)", _of(run, CALLED)
			== [[3940, &"ally_above", 2]], str(_of(run, CALLED)))
	# (The one night's own wave length, 2 minutes, is held on WaveRules.wave_of() in test_waves.gd:
	# ticks 21599 and 21600. A night run that far would cost 15 s of every test run.)


## Runs `sim` to the end of tick `until`, with the view set to `yaw` from tick `from` on (the view is
## taken by the tick after set_view()).
func _run_turning(sim: NightSim, from: int, yaw: float, until: int) -> Dictionary[int, Array]:
	var out: Dictionary[int, Array] = {}
	while sim.tick <= until:
		if sim.tick == from:
			sim.set_view(yaw, 0.0)
		var tick: int = sim.tick
		var events: Array[NightEvent] = sim.advance()
		if not events.is_empty():
			out[tick] = events
	return out


func _test_facing_at_the_mark() -> void:
	# AC 2 (GD-74): what counts is the view on the tick of the 4 s mark, T + 240, and no other. A
	# Diver over section 2 starts on 1800 (wave 4 of 10 s waves); the mark is tick 2040. Yaw 0 faces
	# it, yaw PI faces the town.
	var sim: NightSim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	var run: Dictionary[int, Array] = _run_turning(sim, 2040, PI, 2400)
	_check("facing: turned to it until 2039 and away on 2040: called on 2040", _of(run, CALLED) == [[2040, &"ally_above", 1]],
			str(_of(run, CALLED)))
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	run = _run_turning(sim, 2041, PI, 2400)
	_check("facing: turned away only from 2041: not called", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	# The other way round: away until 2039 and toward it on 2040 is not called.
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	sim.set_view(PI, 0.0)
	run = _run_turning(sim, 2040, 0.0, 2400)
	_check("facing: turned away until 2039 and toward it on 2040: not called", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	sim.set_view(PI, 0.0)
	run = _run_turning(sim, 2041, 0.0, 2400)
	_check("facing: turned toward it only from 2041: called on 2040", _of(run, CALLED) == [[2040, &"ally_above", 1]],
			str(_of(run, CALLED)))
	# The point faced is the flat place of the cry (D4). A nest in the far pier is straight ahead; a
	# Grappler under the right rail of section 3 (2.5 m ahead, 2.5 m to the right: 45 degrees) counts
	# as faced from 0.1 m further back, and not from 0.1 m further on.
	sim = _sim_with(_def([WarningStart.nest(FAR, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2400)
	_check("facing: a nest in the far pier, straight ahead, is faced: no call", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	sim = _sim_with(_def([WarningStart.nest(TOWN, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2400)
	_check("facing: a nest in the town pier, behind, is not: called on 2040", _of(run, CALLED) == [[2040, &"ally_inside", 1]],
			str(_of(run, CALLED)))
	sim = _sim_with(_def([WarningStart.grappler(3, RIGHT, 1800)], [], 10.0, 15.1), 1)
	run = _by_tick(sim, 2400)
	_check("facing: a rail 2.6 m ahead and 2.5 m to the side (under 45 degrees) is faced", _of(run, CALLED).is_empty(),
			str(_of(run, CALLED)))
	sim = _sim_with(_def([WarningStart.grappler(3, RIGHT, 1800)], [], 10.0, 14.9), 1)
	run = _by_tick(sim, 2400)
	_check("facing: the same rail 2.4 m ahead (over 45 degrees) is not: called on 2040", _of(run, CALLED)
			== [[2040, &"ally_below", 1]], str(_of(run, CALLED)))
	# Within 1.5 m flat counts whatever the view (GD-74): on the landing's centre, where a night
	# starts, the town pier's nest is straight below. Facing the far pier there, it is not called.
	sim = _sim_with(_def([WarningStart.nest(TOWN, 1800)], [], 10.0), 1)
	run = _by_tick(sim, 2400)
	_check("facing: a nest straight under the warden counts as faced: no call", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	# The same with the back turned to the span: the point is the pier's centre, straight below, and
	# not the span's end, which is then 2 m behind.
	sim = _sim_with(_def([WarningStart.nest(TOWN, 1800)], [], 10.0), 1)
	sim.set_view(PI, 0.0)
	run = _by_tick(sim, 2400)
	_check("facing: nor with the view turned to the town, the span's end 2 m behind: the pier's centre is the point",
			_of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	# From the span's town end (along 29.7, 2.3 m from the pier's centre) facing the town it is faced
	# by its direction; facing the far pier it is behind, and called.
	sim = _sim_with(_def([WarningStart.nest(TOWN, 1800)], [], 10.0, 29.7), 1)
	run = _by_tick(sim, 2400)
	_check("facing: from 2.3 m short of the town pier's centre, facing the far pier, its nest is behind: called on 2040",
			_of(run, CALLED) == [[2040, &"ally_inside", 1]], str(_of(run, CALLED)))


func _test_cues_everywhere() -> void:
	# AC 4: with the cue mode Everywhere every warning is called 2 s in, all night. A faced warning of
	# wave 4 is called on T + 120.
	var sim: NightSim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	_check("everywhere: a night starts In the light", sim.cue_mode == NightTypes.CueMode.IN_THE_LIGHT)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	_check("everywhere: the option waits for the tick", sim.cue_mode == NightTypes.CueMode.IN_THE_LIGHT)
	var run: Dictionary[int, Array] = _by_tick(sim, 2400)
	_check("everywhere: the option is taken", sim.cue_mode == NightTypes.CueMode.EVERYWHERE)
	_check("everywhere: a faced warning of wave 4 is called on 1920, once", _of(run, CALLED) == [[1920, &"ally_above", 1]],
			str(_of(run, CALLED)))
	# Ears only is In the light for the ally (GDD cue-mode table: "By wave").
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 100), WarningStart.diver(AHEAD, 1800), WarningStart.diver(BEHIND, 2400)],
			[], 10.0, MID), 1)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EARS_ONLY))
	run = _by_tick(sim, 3000)
	_check("everywhere: Ears only is taken", sim.cue_mode == NightTypes.CueMode.EARS_ONLY)
	_check("everywhere: in Ears only wave 1 is called at 2 s, a faced warning of wave 4 not, one not faced at 4 s",
			_of(run, CALLED) == [[220, &"ally_above", 1], [2640, &"ally_above", 3]], str(_of(run, CALLED)))
	# A value that is no mode is sim.bad_input and changes nothing.
	sim = _sim_with(_def([]), 1)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	sim.advance()
	sim.command(NightCommand.set_option(CUE_MODE, 3))
	sim.command(NightCommand.set_option(CUE_MODE, -1))
	_expect_begin()
	var events: Array[NightEvent] = sim.advance()
	_expect_end("everywhere: a value that is no cue mode is sim.bad_input", [["ERROR", "sim.bad_input", 1]])
	_check("everywhere: both were counted and changed nothing", _faults.count(&"sim.bad_input") == 2
			and sim.cue_mode == NightTypes.CueMode.EVERYWHERE and events.is_empty(), str(_faults.count(&"sim.bad_input")))
	# Holds is still taken beside it, and the cue mode does not touch the hands.
	sim.command(NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.IN_THE_LIGHT))
	sim.advance()
	_check("everywhere: Holds and the cue mode are each taken", sim.holds == NightTypes.Holds.PRESS_ONCE
			and sim.cue_mode == NightTypes.CueMode.IN_THE_LIGHT)


func _test_the_mode_changed_between_the_marks() -> void:
	# D6: a change takes effect for every mark reached from that tick on, and no warning is called
	# twice. A Diver behind the warden starts on 1800 (wave 4): its marks are 1920 and 2040.
	# Everywhere at the 2 s mark, In the light before the 4 s mark, not faced: one call, on 1920.
	var sim: NightSim = _sim_with(_def([WarningStart.diver(BEHIND, 1800)], [], 10.0, MID), 1)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	var run: Dictionary[int, Array] = _by_tick(sim, 2000)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.IN_THE_LIGHT))
	run.merge(_by_tick(sim, 400))
	_check("mode: Everywhere at 2 s, In the light at 4 s, not faced: one call, on 1920", _of(run, CALLED)
			== [[1920, &"ally_above", 1]], str(_of(run, CALLED)))
	# In the light at the 2 s mark, Everywhere before the 4 s mark, not faced: one call, on 2040.
	sim = _sim_with(_def([WarningStart.diver(BEHIND, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2000)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	run.merge(_by_tick(sim, 400))
	_check("mode: In the light at 2 s, Everywhere at 4 s, not faced: one call, on 2040", _of(run, CALLED)
			== [[2040, &"ally_above", 1]], str(_of(run, CALLED)))
	# The same, faced: the 4 s mark asks about facing in every mode, so nothing is called.
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 2000)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	run.merge(_by_tick(sim, 400))
	_check("mode: In the light at 2 s, Everywhere at 4 s, faced: no call", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	# The mode taken on the very tick of the 2 s mark counts for it (step 1 comes before step 12).
	sim = _sim_with(_def([WarningStart.diver(AHEAD, 1800)], [], 10.0, MID), 1)
	run = _by_tick(sim, 1920)
	sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	run.merge(_by_tick(sim, 400))
	_check("mode: Everywhere taken on tick 1920 itself calls on 1920", _of(run, CALLED) == [[1920, &"ally_above", 1]],
			str(_of(run, CALLED)))


func _test_a_night_without_the_ally() -> void:
	# D1: whether the ally calls is a fact of the night. A bare def has none; a StartState's line is
	# asked for by name and is still said (D9).
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(2, LEFT, 30)]
	start.lines = [AllyLineStart.at(&"lesson_yes", 400)]
	var def: NightDef = _def_with(start)
	_check("no ally: a bare NightDef has ally_calls false", not def.ally_calls)
	var sim: NightSim = _sim_with(def, 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 700)
	_check("no ally: the warning is not called, and the StartState's line is said on its tick", _of(run, CALLED)
			== [[400, &"lesson_yes", 0]] and _of(run, DROPPED).is_empty(), str(_of(run, CALLED)))
	_check("no ally: nothing was asked", sim.ally.asked.is_empty())
	# In wave 4, not faced, the same: nothing at either mark.
	start = StartState.new()
	start.warnings = [WarningStart.diver(BEHIND, 1800)]
	start.warden_along = MID
	def = _def_with(start)
	def.wave_s = 10.0
	sim = _sim_with(def, 1)
	run = _by_tick(sim, 2400)
	_check("no ally: nor at the 4 s mark of a warning that is not faced", _of(run, CALLED).is_empty(), str(_of(run, CALLED)))
	_check("no ally: the one night has the ally", NightDefs.one_night().ally_calls)


func _test_start_state_lines() -> void:
	# D9: a StartState can have the ally say a line on a tick. A line with no warning carries no
	# warning's facts.
	var sim: NightSim = _sim_with(_def([], [AllyLineStart.at(&"lesson_again", 7)]), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 300)
	_check("lines: a line is said on its tick", _of(run, CALLED) == [[7, &"lesson_again", 0]], str(_of(run, CALLED)))
	var event: NightEvent = _first(run, CALLED)
	_check("lines: its event carries the line as id and sound, and no warning", event != null and event.sound == &"lesson_again"
			and event.dead_id == 0 and event.dead_kind == -1 and event.level == -1 and event.section == 0 and event.along == 0.0)
	_check("lines: a line that was said is no longer to come", sim.ally.lines_due.is_empty())
	# A bad entry (null, a line there is not, a tick under 0) is ally.bad_start and is dropped; the
	# good ones are said.
	var lines: Array[AllyLineStart] = [AllyLineStart.at(&"lesson_yes", 3), null, AllyLineStart.at(&"no_such_line", 5),
			AllyLineStart.at(&"lesson_yes", -1), AllyLineStart.at(&"ally_inside", 200)]
	_expect_begin()
	sim = _sim_with(_def([], lines), 1)
	_expect_end("lines: a bad entry is ally.bad_start", [["ERROR", "ally.bad_start", 1]])
	_check("lines: the three bad entries were counted, and only they", _faults.count(&"ally.bad_start") == 3
			and _faults.total() == 3, str(_faults.codes()))
	_check("lines: the two good ones are kept, in list order", sim.ally.lines_due.size() == 2
			and sim.ally.lines_due[0].values() == [&"lesson_yes", 3] and sim.ally.lines_due[1].values() == [&"ally_inside", 200])
	run = _by_tick(sim, 400)
	_check("lines: and said on 3 and 200", _of(run, CALLED) == [[3, &"lesson_yes", 0], [200, &"ally_inside", 0]],
			str(_of(run, CALLED)))
	# The kept entry is a copy: changing the def's entry afterwards changes nothing in the night.
	var entry: AllyLineStart = AllyLineStart.at(&"lesson_yes", 3)
	sim = _sim_with(_def([], [entry]), 1)
	entry.tick = 50
	run = _by_tick(sim, 100)
	_check("lines: the sim keeps its own copy of an entry", _of(run, CALLED) == [[3, &"lesson_yes", 0]], str(_of(run, CALLED)))
	# A line and a call wait their turn alike: a warning's call due on 150 behind a line said on 140
	# starts on 278.
	sim = _sim_with(_def([WarningStart.grappler(2, LEFT, 30)], [AllyLineStart.at(&"lesson_yes", 140)]), 1)
	run = _by_tick(sim, 400)
	_check("lines: a call due on 150 waits for a line said on 140 until 278", _of(run, CALLED) == [[140, &"lesson_yes", 0],
			[278, &"ally_below", 1]], str(_of(run, CALLED)))
	# On one tick, the calls of the dead come before the StartState's lines.
	sim = _sim_with(_def([WarningStart.grappler(2, LEFT, 30)], [AllyLineStart.at(&"lesson_yes", 150)]), 1)
	run = _by_tick(sim, 400)
	_check("lines: due on the same tick, a warning's call goes first", _of(run, CALLED) == [[150, &"ally_below", 1],
			[288, &"lesson_yes", 0]], str(_of(run, CALLED)))


func _test_a_call_for_a_warning_that_has_ended() -> void:
	# D6, D7: a call asked at the 4 s mark of a 6 s warning can start after that warning has ended;
	# it carries the warning's facts itself. A Grappler under the right rail of section 5 (behind)
	# starts on 1800, wave 4: asked on 2040. The long line is said on 2000 and keeps the ally until
	# 2198; the warning ends on 2160.
	var sim: NightSim = _sim_with(_def([WarningStart.grappler(BEHIND, RIGHT, 1800)], [AllyLineStart.at(&"lesson_open", 2000)],
			10.0, MID), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 2100)
	_check("ended: on tick 2099 the call waits in the queue with its warning's facts", sim.ally.queue.size() == 1
			and sim.ally.queue[0].values() == [&"ally_below", 181, 1, GRAPPLER, BEHIND, RIGHT, FAR], str(sim.ally.queue.size()))
	_check("ended: and its warning's id is among those asked", sim.ally.asked == [1], str(sim.ally.asked))
	run.merge(_by_tick(sim, 400))
	_check("ended: the warning ends on 2160", _ticks_of(run, ENDED) == [2160], str(_ticks_of(run, ENDED)))
	_check("ended: the call starts on 2198, after it", _of(run, CALLED) == [[2000, &"lesson_open", 0], [2198, &"ally_below", 1]],
			str(_of(run, CALLED)))
	var calls: Array[NightEvent] = []
	for tick: int in run:
		for event: NightEvent in run[tick]:
			if event.kind == CALLED:
				calls.append(event)
	_check("ended: it carries the ended warning's kind, level, section, side and along", calls.size() == 2
			and calls[1].dead_kind == GRAPPLER and calls[1].level == BELOW and calls[1].section == BEHIND
			and calls[1].side == RIGHT and is_equal_approx(calls[1].along, 22.5), _event_or_none(calls.back() if not calls.is_empty() else null))
	_check("ended: the night ran with no fault", _faults.total() == 0, str(_faults.codes()))
	_check("ended: once the warning has ended its id is no longer among those asked", sim.ally.asked.is_empty(), str(sim.ally.asked))


func _test_the_checksum_covers_the_ally() -> void:
	# AD-37: every stored fact of the ally is in the checksum. Each pair of nights differs in one.
	# The cue mode.
	var a: NightSim = _sim_with(_def([]), 1)
	var b: NightSim = _sim_with(_def([]), 1)
	b.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	_advance(a, 2)
	_advance(b, 2)
	_check("checksum: two nights that differ in the cue mode alone differ", a.checksum() != b.checksum()
			and a.ally.values() == b.ally.values())
	# The two lists of values differ in one place alone, and there they hold the two modes. (Asking the
	# list for the number 1 could not fail: the next dead's id is 1 too. Code review of story 2.6.)
	var differing: Array[int] = []
	for at: int in a.checksum_values().size():
		if a.checksum_values()[at] != b.checksum_values()[at]:
			differing.append(at)
	_check("checksum: the cue mode is the one value those two nights differ in", differing.size() == 1
			and a.checksum_values()[differing[0]] == NightTypes.CueMode.IN_THE_LIGHT
			and b.checksum_values()[differing[0]] == NightTypes.CueMode.EVERYWHERE, str(differing))
	# The ticks the line has run: the same line said on tick 5 or on tick 6.
	a = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 5)]), 1)
	b = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 6)]), 1)
	_advance(a, 11)
	_advance(b, 11)
	_check("checksum: after tick 10 the lines have run 5 and 4 ticks", a.ally.line_ticks == 5 and b.ally.line_ticks == 4
			and a.ally.line == &"lesson_yes" and b.ally.line == &"lesson_yes", "%d %d" % [a.ally.line_ticks, b.ally.line_ticks])
	_check("checksum: two nights that differ in the line's ticks alone differ", a.checksum() != b.checksum())
	_check("checksum: the checksum takes AllyState.values()", a.checksum_values().has(a.ally.values()))
	var rest_a: Array = a.checksum_values()
	var rest_b: Array = b.checksum_values()
	rest_a.erase(a.ally.values())
	rest_b.erase(b.ally.values())
	_check("checksum: and those two differ in nothing else", rest_a == rest_b)
	# The line itself.
	a = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 5)]), 1)
	b = _sim_with(_def([], [AllyLineStart.at(&"lesson_again", 5)]), 1)
	_advance(a, 11)
	_advance(b, 11)
	_check("checksum: two nights that differ in the line being said differ", a.checksum() != b.checksum()
			and a.ally.line_ticks == b.ally.line_ticks)
	# A queued call: its line, and the ticks it may still wait.
	a = _sim_with(_def([], [AllyLineStart.at(&"lesson_open", 0), AllyLineStart.at(&"lesson_yes", 3)]), 1)
	b = _sim_with(_def([], [AllyLineStart.at(&"lesson_open", 0), AllyLineStart.at(&"lesson_again", 3)]), 1)
	_advance(a, 11)
	_advance(b, 11)
	_check("checksum: two nights that differ in a queued line differ", a.checksum() != b.checksum()
			and a.ally.queue.size() == 1 and b.ally.queue.size() == 1 and a.ally.queue[0].left == b.ally.queue[0].left)
	b = _sim_with(_def([], [AllyLineStart.at(&"lesson_open", 0), AllyLineStart.at(&"lesson_yes", 4)]), 1)
	_advance(b, 11)
	_check("checksum: two nights that differ in how long a queued line may wait differ", a.checksum() != b.checksum()
			and a.ally.queue[0].left == 233 and b.ally.queue[0].left == 234, "%d %d" % [a.ally.queue[0].left, b.ally.queue[0].left])
	# A queued call's warning: the same line for two different rails, once both warnings have ended.
	# Wave 4 (waves of 10 s), a Grappler behind the warden under section 5's left rail in one night
	# and under its right rail in the other: not faced, so asked on 2040, behind the long line said on
	# 2039. On tick 2200 the warning is over (2160) and its call still waits: the two nights differ in
	# the queued call's side and in nothing else.
	a = _sim_with(_def([WarningStart.grappler(BEHIND, LEFT, 1800)], [AllyLineStart.at(&"lesson_open", 2039)], 10.0, MID), 1)
	b = _sim_with(_def([WarningStart.grappler(BEHIND, RIGHT, 1800)], [AllyLineStart.at(&"lesson_open", 2039)], 10.0, MID), 1)
	_advance(a, 2201)
	_advance(b, 2201)
	_check("checksum: on tick 2200 both warnings are over and each night's call still waits, with the same line and wait",
			a.dead.is_empty() and b.dead.is_empty() and a.ally.queue.size() == 1 and b.ally.queue.size() == 1
			and a.ally.queue[0].line == &"ally_below" and b.ally.queue[0].line == &"ally_below"
			and a.ally.queue[0].left == 80 and b.ally.queue[0].left == 80 and a.ally.queue[0].side == LEFT
			and b.ally.queue[0].side == RIGHT, "%s %s" % [a.ally.values(), b.ally.values()])
	_check("checksum: two nights that differ in a queued call's rail alone differ", a.checksum() != b.checksum())
	rest_a = a.checksum_values()
	rest_b = b.checksum_values()
	rest_a.erase(a.ally.values())
	rest_b.erase(b.ally.values())
	_check("checksum: and those two differ in nothing else", rest_a == rest_b)
	# Twins agree while a call waits, and its values are written out.
	a = _sim_with(_def([WarningStart.grappler(2, LEFT, 0), WarningStart.grappler(3, LEFT, 90)]), 1)
	b = _sim_with(_def([WarningStart.grappler(2, LEFT, 0), WarningStart.grappler(3, LEFT, 90)]), 1)
	_advance(a, 215)
	_advance(b, 215)
	_check("checksum: twins agree while a call waits", a.checksum() == b.checksum() and a.ally.queue.size() == 1)
	_check("checksum: a queued call's values are its line, its wait and its warning's five facts", a.ally.queue[0].values()
			== [&"ally_below", 236, 2, GRAPPLER, 3, LEFT, FAR], str(a.ally.queue[0].values()))
	# A line still to come.
	a = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 500)]), 1)
	b = _sim_with(_def([], [AllyLineStart.at(&"lesson_yes", 501)]), 1)
	_advance(a, 2)
	_advance(b, 2)
	_check("checksum: two nights that differ in a line still to come differ", a.checksum() != b.checksum())
	# `asked`: a nest's 40 s warning, called in one night and not in the other (a def without the
	# ally). Once the line and its gap are over, the two differ in `asked` alone.
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.nest(FAR, 0)]
	a = _sim_with(_def([WarningStart.nest(FAR, 0)]), 1)
	b = _sim_with(_def_with(start), 1)
	_advance(a, 400)
	_advance(b, 400)
	_check("checksum: on tick 399 one night has asked for the nest's call and the other has not, and both allies are free",
			a.ally.asked == [1] and b.ally.asked.is_empty() and AllyRules.is_free(a.ally) and AllyRules.is_free(b.ally),
			"%s %s" % [a.ally.asked, b.ally.asked])
	_check("checksum: two nights that differ in what was asked alone differ", a.checksum() != b.checksum())
	rest_a = a.checksum_values()
	rest_b = b.checksum_values()
	rest_a.erase(a.ally.values())
	rest_b.erase(b.ally.values())
	_check("checksum: and in nothing else", rest_a == rest_b)
	# Determinism: a second night of the same seed and inputs has the same checksum on every tick.
	var lines: Array[AllyLineStart] = [AllyLineStart.at(&"lesson_open", 100)]
	a = _sim_with(_def([WarningStart.grappler(2, LEFT, 30), WarningStart.diver(3, 60), WarningStart.nest(FAR, 200)], lines), 9)
	b = _sim_with(_def([WarningStart.grappler(2, LEFT, 30), WarningStart.diver(3, 60), WarningStart.nest(FAR, 200)], lines), 9)
	var same: bool = true
	for i: int in 900:
		a.advance()
		b.advance()
		same = same and a.checksum() == b.checksum()
	_check("checksum: twins agree on every tick of a night with calls, a waiting call and a line", same)


func _test_many_seeded_nights() -> void:
	# AC 9, D21: forty nights, each with twelve warnings of any kind at any place, due anywhere in
	# waves 1 to 5 (waves of 5 s, 300 ticks; a nest, whose warning is 40 s, in the first 100 ticks
	# only, so a night is over in under a minute), two lines of the StartState's, a view that turns at
	# random and a warden who walks up and down the span; one night in four also switches to
	# Everywhere and back. Each night runs until every warning has ended and the ally has nothing
	# left to say. (A sim tick costs about 0.3 ms: the nights are kept short for the test run's sake.)
	# The ally's check (tests/watch/ally_check.gd: its own arithmetic) is handed every tick. The
	# generator here is the test's own, seeded with the night's seed.
	var called: int = 0
	var dropped: int = 0
	var judged: int = 0
	var faced: int = 0
	var bad: PackedStringArray = []
	var faults: int = 0
	var ticks_run: int = 0
	var lines_said: int = 0
	var lines_dropped: int = 0
	for night_seed: int in range(1, 41):
		var rng: RandomNumberGenerator = RandomNumberGenerator.new()
		rng.seed = night_seed
		var warnings: Array[WarningStart] = []
		for i: int in 12:
			var tick: int = rng.randi_range(0, 1450)
			var side: NightTypes.Side = LEFT if rng.randi_range(0, 1) == 0 else RIGHT
			# A nest only in one night of four: its 40 s make a night twice as long.
			match rng.randi_range(0, 3 if night_seed % 4 == 1 else 2):
				0:
					warnings.append(WarningStart.grappler(rng.randi_range(1, 6), side, tick))
				1:
					warnings.append(WarningStart.diver(rng.randi_range(1, 6), tick))
				2:
					warnings.append(WarningStart.returner(rng.randi_range(1, 6), side, tick))
				3:
					warnings.append(WarningStart.nest(FAR if rng.randi_range(0, 1) == 0 else TOWN, tick % 100))
		var lines: Array[AllyLineStart] = [AllyLineStart.at(&"lesson_open", rng.randi_range(0, 1450)),
				AllyLineStart.at(&"lesson_yes", rng.randi_range(0, 1450))]
		var sim: NightSim = _sim_with(_def(warnings, lines, 5.0, MID), night_seed)
		var check: AllyCheck = AllyCheck.new(true, 300)
		check.expect_lines(AllyCheck.lines_due_of(sim.def.start))
		var yaw: float = 0.0
		var mode_on: int = rng.randi_range(0, 1500) if night_seed % 4 == 0 else -1
		# At most 9000 ticks: twelve nests, four at a time, would end by tick 7500.
		for tick: int in 9000:
			if tick > 1500 and sim.dead.is_empty() and sim.waves.held.is_empty() and sim.pending_warnings.is_empty() \
					and sim.ally.queue.is_empty() and sim.ally.lines_due.is_empty() and AllyRules.is_free(sim.ally):
				break
			yaw += rng.randf_range(-0.15, 0.15)
			sim.set_view(yaw, 0.0)
			sim.set_move(Vector2(0.0, -1.0 if tick % 600 < 300 else 1.0))
			if tick == mode_on:
				sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.EVERYWHERE))
			elif tick == mode_on + 300 and mode_on >= 0:
				sim.command(NightCommand.set_option(CUE_MODE, NightTypes.CueMode.IN_THE_LIGHT))
			var events: Array[NightEvent] = sim.advance()
			var found: PackedStringArray = check.problems(tick, AllyCheck.starts_of(events, 6),
					AllyCheck.lines_of(events, CALLED), AllyCheck.lines_of(events, DROPPED), sim.warden.position, sim.yaw,
					sim.cue_mode == NightTypes.CueMode.EVERYWHERE)
			if not found.is_empty() and bad.size() < 5:
				bad.append("seed %d: %s" % [night_seed, found])
		called += check.called()
		dropped += check.dropped()
		judged += check.judged()
		faced += check.faced()
		lines_said += check.lines_said()
		lines_dropped += check.lines_dropped()
		faults += _faults.total()
		ticks_run += sim.tick
		if not sim.dead.is_empty() or not sim.ally.queue.is_empty() or not sim.ally.asked.is_empty():
			bad.append("seed %d: the night did not come to rest by tick 9000" % night_seed)
	_check("seeds: on 40 nights the ally's check found nothing on any tick", bad.is_empty(), " | ".join(bad))
	_check("seeds: no night had a fault", faults == 0, str(faults))
	_check("seeds: the forty nights took under 120,000 ticks in all", ticks_run < 120000, str(ticks_run))
	# What the nights were for, counted by the check itself: every warning has an outcome.
	# Counted on 2026-12-16: 381 called, 40 dropped, 222 judged at 4 s of which 59 faced, over 89,708 ticks.
	_check("seeds: the nights held calls, drops, and warnings judged at 4 s of which some were faced and some not",
			called > 200 and dropped > 20 and judged > 50 and faced > 10 and judged - faced > 10,
			"called %d, dropped %d, judged %d, faced %d over %d ticks" % [called, dropped, judged, faced, ticks_run])
	_check("seeds: of the 480 warnings each was called, dropped, or faced at its 4 s mark", called + dropped + faced == 480,
			"called %d, dropped %d, faced %d" % [called, dropped, faced])
	# The StartState's two lines of each night went through the check's queue too (code review of
	# story 2.6): each was said or dropped, and some of each.
	_check("seeds: of the 80 lines with no warning each was said or dropped, and some were dropped",
			lines_said + lines_dropped == 80 and lines_said > 40 and lines_dropped > 0, "said %d, dropped %d" % [lines_said, lines_dropped])

