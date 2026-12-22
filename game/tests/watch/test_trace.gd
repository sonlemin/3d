## The trace (AD-29): every NightEvent as one line, time, kind, who, where. Only line() is
## tested; on_tick() prints it.
extends WatchTest


func _test_night_started_line() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	var events: Array[NightEvent] = sim.advance()
	# Story 2.8: the first wave's one stroke and its tally come on the night's first tick, after it.
	_check("trace: three events on the first tick", events.size() == 3, str(events.size()))
	if events.size() == 3:
		var line: String = NightTrace.line(events[0])
		_check("trace: NIGHT_STARTED prints '  0.000 NIGHT_STARTED     one_night seed=1'",
				line == "  0.000 NIGHT_STARTED     one_night seed=1", "'%s'" % line)
		line = NightTrace.line(events[1])
		_check("trace: the first stroke prints '  0.000 BELL_STRUCK       stroke 1'",
				line == "  0.000 BELL_STRUCK       stroke 1", "'%s'" % line)
		line = NightTrace.line(events[2])
		_check("trace: the first tally prints '  0.000 TALLY_CHALKED     tally 1'",
				line == "  0.000 TALLY_CHALKED     tally 1", "'%s'" % line)


func _test_time_and_where() -> void:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.NIGHT_STARTED)
	event.t = 12.5
	event.section = 3
	event.id = &"x"
	event.seed = 7
	_check("trace: time is 7 wide with 3 decimals, where is the section",
			NightTrace.line(event) == " 12.500 NIGHT_STARTED     x seed=7 s3", "'%s'" % NightTrace.line(event))


func _event(kind: NightEvent.Kind, t: float, section: int, id: StringName = &"",
		side: NightTypes.Side = NightTypes.Side.LEFT) -> NightEvent:
	var event: NightEvent = NightEvent.make(kind)
	event.t = t
	event.section = section
	event.id = id
	event.side = side
	return event


func _test_hand_lines() -> void:
	# DW-28: who is `warden` for the hands' kinds, then the action; where carries the side for a
	# rail. Story 1.4 Dev Notes, "Trace".
	var right: NightTypes.Side = NightTypes.Side.RIGHT
	var cases: Array[Array] = [
		[_event(NightEvent.Kind.PLANK_STRIPPED, 4.0, 3), "  4.000 PLANK_STRIPPED    warden s3"],
		[_event(NightEvent.Kind.RAIL_STRIPPED, 7.0, 5), "  7.000 RAIL_STRIPPED     warden s5 L"],
		[_event(NightEvent.Kind.RAIL_STRIPPED, 7.0, 5, &"", right), "  7.000 RAIL_STRIPPED     warden s5 R"],
		[_event(NightEvent.Kind.PLANK_RELAID, 9.5, 1), "  9.500 PLANK_RELAID      warden s1"],
		[_event(NightEvent.Kind.HOLD_STARTED, 1.0, 4, &"strip_plank"), "  1.000 HOLD_STARTED      warden strip_plank s4"],
		[_event(NightEvent.Kind.HOLD_STARTED, 1.0, 4, &"strip_rail", right),
				"  1.000 HOLD_STARTED      warden strip_rail s4 R"],
		[_event(NightEvent.Kind.HOLD_CANCELLED, 2.0, 2, &"relay_plank"),
				"  2.000 HOLD_CANCELLED    warden relay_plank s2"],
	]
	for case: Array in cases:
		var got: String = NightTrace.line(case[0])
		_check("trace: '%s'" % case[1], got == case[1], "'%s'" % got)
	var refused: NightEvent = _event(NightEvent.Kind.REFUSED, 9.0, 6, &"strip_plank")
	refused.reason = NightTypes.Reason.LAST_SECTION_MINIMUM
	_check("trace: a refusal names the action, the section and the reason",
			NightTrace.line(refused) == "  9.000 REFUSED           warden strip_plank s6 LAST_SECTION_MINIMUM",
			"'%s'" % NightTrace.line(refused))
	var nothing: NightEvent = _event(NightEvent.Kind.REFUSED, 0.5, 0)
	nothing.reason = NightTypes.Reason.NO_ACTION_HERE
	_check("trace: a refusal with no action has no section",
			NightTrace.line(nothing) == "  0.500 REFUSED           warden NO_ACTION_HERE", "'%s'" % NightTrace.line(nothing))
	# Every kind name fits the 17-wide column (the longest today is 16, CROSSING_STARTED).
	var widest: int = 0
	for kind_name: String in NightEvent.Kind.keys():
		widest = maxi(widest, kind_name.length())
	_check("trace: every kind fits the 17 column", widest <= 17, str(widest))


func _test_load_and_climb_lines() -> void:
	# Story 1.5 Dev Notes, "Trace": the section's kinds have no who; the weight's who is `weight`;
	# the catch and the climb are the warden's, and a climb onto the landing says `landing`.
	var cases: Array[Array] = [
		[_event(NightEvent.Kind.CREAK_STARTED, 1.0, 4), "  1.000 CREAK_STARTED     s4"],
		[_event(NightEvent.Kind.CREAK_STOPPED, 1.5, 4), "  1.500 CREAK_STOPPED     s4"],
		[_event(NightEvent.Kind.GROAN_STARTED, 0.0, 3), "  0.000 GROAN_STARTED     s3"],
		[_event(NightEvent.Kind.GROAN_STOPPED, 1.0, 3), "  1.000 GROAN_STOPPED     s3"],
		[_event(NightEvent.Kind.SECTION_FELL, 2.0, 4), "  2.000 SECTION_FELL      s4"],
		[_event(NightEvent.Kind.WEIGHT_LIFTED, 1.0, 3), "  1.000 WEIGHT_LIFTED     weight s3"],
		[_event(NightEvent.Kind.WARDEN_CAUGHT, 2.0, 4), "  2.000 WARDEN_CAUGHT     warden s4"],
		[_event(NightEvent.Kind.WARDEN_CLIMBED, 7.0, 5), "  7.000 WARDEN_CLIMBED    warden s5"],
		[_event(NightEvent.Kind.WARDEN_CLIMBED, 7.0, 0), "  7.000 WARDEN_CLIMBED    warden landing"],
		# Story 1.6: the moves are the warden's; the edging kinds carry their side, as a rail action.
		[_event(NightEvent.Kind.EDGING_STARTED, 0.5, 3, &"", NightTypes.Side.RIGHT), "  0.500 EDGING_STARTED    warden s3 R"],
		[_event(NightEvent.Kind.EDGING_ENDED, 4.5, 3, &"", NightTypes.Side.LEFT), "  4.500 EDGING_ENDED      warden s3 L"],
		[_event(NightEvent.Kind.CROSSING_STARTED, 0.5, 3), "  0.500 CROSSING_STARTED  warden s3"],
		[_event(NightEvent.Kind.CROSSING_ENDED, 8.5, 3), "  8.500 CROSSING_ENDED    warden s3"],
	]
	for case: Array in cases:
		var got: String = NightTrace.line(case[0])
		_check("trace: '%s'" % case[1], got == case[1], "'%s'" % got)


func _test_traced_strip() -> void:
	# A real strip through the sim, traced: section 4 from along 17.5 (GD-19: 2 s = 120 ticks).
	var start: StartState = StartState.new()
	start.warden_along = 17.5
	var sim: NightSim = _sim_with(_def_with(start), 1)
	sim.set_view(0.0, -1.2)
	sim.advance()
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	var lines: PackedStringArray = []
	for event: NightEvent in _advance(sim, 121):
		lines.append(NightTrace.line(event))
	_check("trace: a strip traced as begun on tick 1 and done on tick 121", lines == PackedStringArray([
			"  0.017 HOLD_STARTED      warden strip_plank s4", "  2.017 PLANK_STRIPPED    warden s4"]), str(lines))


func _dead_event(kind: NightEvent.Kind, t: float, dead_id: int, dead_kind: NightTypes.DeadKind, section: int,
		side: NightTypes.Side = NightTypes.Side.LEFT, along: float = 0.0, slot: int = 0) -> NightEvent:
	var event: NightEvent = NightEvent.make(kind)
	event.t = t
	event.dead_id = dead_id
	event.dead_kind = dead_kind
	event.level = DeadRules.level_of(dead_kind)
	event.section = section
	event.side = side
	event.along = along
	event.slot = slot
	return event


func _test_warning_lines() -> void:
	# Story 2.2 D11: who is `<kind id>#<dead id>`; where is the section, with the rail for a
	# Grappler, or the pier; a cry names its slot.
	var grappler: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
	var diver: NightTypes.DeadKind = NightTypes.DeadKind.DIVER
	var nest: NightTypes.DeadKind = NightTypes.DeadKind.NEST
	var returner: NightTypes.DeadKind = NightTypes.DeadKind.RETURNER
	var right: NightTypes.Side = NightTypes.Side.RIGHT
	# Story 2.4 D1, D5: the returner prints its rail as a Grappler does; SOUNDED prints the sound,
	# then where it comes from (the architecture's example: `SOUNDED rope_strained s3 L`).
	var tune: NightEvent = _dead_event(NightEvent.Kind.CRY_STARTED, 0.5, 4, returner, 2, NightTypes.Side.LEFT, 7.5, 2)
	tune.sound = &"tune"
	var rope: NightEvent = _dead_event(NightEvent.Kind.SOUNDED, 4.8, 1, grappler, 3, NightTypes.Side.LEFT, 12.5)
	rope.sound = &"rope_strained"
	var rope_right: NightEvent = _dead_event(NightEvent.Kind.SOUNDED, 9.3, 4, returner, 2, right, 7.5)
	rope_right.sound = &"rope_strained"
	var cry: NightEvent = _dead_event(NightEvent.Kind.CRY_STARTED, 0.5, 1, grappler, 3, NightTypes.Side.LEFT, 12.5, 1)
	cry.sound = &"cry_below"
	var nest_cry: NightEvent = _dead_event(NightEvent.Kind.CRY_STARTED, 2.5, 3, nest, 0, NightTypes.Side.LEFT, 30.0, 4)
	nest_cry.sound = &"cry_inside"
	var cases: Array[Array] = [
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 0.5, 1, grappler, 3, NightTypes.Side.LEFT, 12.5),
				"  0.500 WARNING_STARTED   grappler#1 s3 L"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 0.5, 12, grappler, 5, right, 22.5),
				"  0.500 WARNING_STARTED   grappler#12 s5 R"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 1.5, 2, diver, 4, NightTypes.Side.LEFT, 17.5),
				"  1.500 WARNING_STARTED   diver#2 s4"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 2.5, 3, nest, 0, NightTypes.Side.LEFT, 0.0),
				"  2.500 WARNING_STARTED   nest#3 far pier"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 2.5, 4, nest, 0, NightTypes.Side.LEFT, 30.0),
				"  2.500 WARNING_STARTED   nest#4 town pier"],
		[cry, "  0.500 CRY_STARTED       grappler#1 slot1"],
		[nest_cry, "  2.500 CRY_STARTED       nest#3 slot4"],
		[_dead_event(NightEvent.Kind.WARNING_ENDED, 6.5, 1, grappler, 3, NightTypes.Side.LEFT, 12.5, 1),
				"  6.500 WARNING_ENDED     grappler#1 s3 L"],
		[_dead_event(NightEvent.Kind.WARNING_ENDED, 9.5, 2, diver, 4, NightTypes.Side.LEFT, 17.5, 2),
				"  9.500 WARNING_ENDED     diver#2 s4"],
		[_dead_event(NightEvent.Kind.WARNING_ENDED, 42.5, 4, nest, 0, NightTypes.Side.LEFT, 20.0, 3),
				" 42.500 WARNING_ENDED     nest#4 town pier"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 0.5, 4, returner, 2, NightTypes.Side.LEFT, 7.5),
				"  0.500 WARNING_STARTED   returner#4 s2 L"],
		[_dead_event(NightEvent.Kind.WARNING_STARTED, 0.5, 4, returner, 2, right, 7.5),
				"  0.500 WARNING_STARTED   returner#4 s2 R"],
		[tune, "  0.500 CRY_STARTED       returner#4 slot2"],
		[_dead_event(NightEvent.Kind.WARNING_ENDED, 6.5, 4, returner, 2, right, 7.5, 2),
				"  6.500 WARNING_ENDED     returner#4 s2 R"],
		[rope, "  4.800 SOUNDED           rope_strained s3 L"],
		[rope_right, "  9.300 SOUNDED           rope_strained s2 R"],
		# Story 2.5 D4: a warning that waits prints who without an id (it has none yet), then where.
		[_dead_event(NightEvent.Kind.WARNING_HELD, 1.0, 0, diver, 5, NightTypes.Side.LEFT, 22.5),
				"  1.000 WARNING_HELD      diver s5"],
		[_dead_event(NightEvent.Kind.WARNING_HELD, 3.0, 0, grappler, 2, right, 7.5),
				"  3.000 WARNING_HELD      grappler s2 R"],
		[_dead_event(NightEvent.Kind.WARNING_HELD, 3.0, 0, grappler, 2, NightTypes.Side.LEFT, 7.5),
				"  3.000 WARNING_HELD      grappler s2 L"],
		[_dead_event(NightEvent.Kind.WARNING_HELD, 2.0, 0, returner, 5, right, 22.5),
				"  2.000 WARNING_HELD      returner s5 R"],
		[_dead_event(NightEvent.Kind.WARNING_HELD, 1.5, 0, nest, 0, NightTypes.Side.LEFT, 0.0),
				"  1.500 WARNING_HELD      nest far pier"],
		[_dead_event(NightEvent.Kind.WARNING_HELD, 1.5, 0, nest, 0, NightTypes.Side.LEFT, 30.0),
				"  1.500 WARNING_HELD      nest town pier"],
	]
	for case: Array in cases:
		var got: String = NightTrace.line(case[0])
		_check("trace: '%s'" % case[1], got == case[1], "'%s'" % got)


func _test_traced_warning() -> void:
	# A real warning through the sim, traced: a Grappler under section 3's right rail and a nest in
	# the town pier, both due on tick 30 (GDD: a Grappler's warning lasts 6 s; its rope sounds 4.3 s
	# in, story 2.4). Story 2.5: one warning starts on a tick, so the nest is held on 30 and starts
	# 1.5 s after the Grappler, on tick 120.
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.RIGHT, 30), WarningStart.nest(NightTypes.Pier.TOWN, 30)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	var lines: PackedStringArray = []
	for event: NightEvent in _advance(sim, 391):
		lines.append(NightTrace.line(event))
	_check("trace: two warnings due on one tick traced from the first's start to its end", lines == PackedStringArray([
			"  0.000 NIGHT_STARTED     test_night seed=1",
			"  0.500 WARNING_STARTED   grappler#1 s3 R", "  0.500 CRY_STARTED       grappler#1 slot1",
			"  0.500 WARNING_HELD      nest town pier",
			"  2.000 WARNING_STARTED   nest#2 town pier", "  2.000 CRY_STARTED       nest#2 slot2",
			"  4.800 SOUNDED           rope_strained s3 R",
			"  6.500 WARNING_ENDED     grappler#1 s3 R"]), str(lines))


func _test_leave_line() -> void:
	# Code review of story 2.2: with --trace the game prints how many players were sounding as it
	# left; tools/ci.sh greps this line, so it is kept exactly. No time: Main does not know the
	# night's.
	_check("trace: the leave line with one player sounding", NightTrace.leave_line(1) == "        GAME_LEFT         sounding=1",
			"'%s'" % NightTrace.leave_line(1))
	_check("trace: with none", NightTrace.leave_line(0) == "        GAME_LEFT         sounding=0", "'%s'" % NightTrace.leave_line(0))
	_check("trace: its word starts in the kinds' column, as an event's kind does",
			NightTrace.leave_line(3).find("GAME_LEFT") == NightTrace.line(NightEvent.make(NightEvent.Kind.NIGHT_STARTED)).find("NIGHT_STARTED"))


func _test_ally_lines() -> void:
	# Story 2.6 D8: the ally's two kinds print the line, then the warning the call is for as that
	# warning's own lines print it; a line with no warning prints the line alone.
	var cases: Array[Array] = []
	var rail: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALLED, 2.5, 1, NightTypes.DeadKind.GRAPPLER, 2, NightTypes.Side.LEFT, 7.5)
	rail.id = &"ally_below"
	rail.sound = &"ally_below"
	cases.append([rail, "  2.500 ALLY_CALLED       ally_below grappler#1 s2 L"])
	var right: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALLED, 3.0, 4, NightTypes.DeadKind.RETURNER, 5, NightTypes.Side.RIGHT, 22.5)
	right.id = &"ally_below"
	cases.append([right, "  3.000 ALLY_CALLED       ally_below returner#4 s5 R"])
	var over: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALLED, 4.0, 2, NightTypes.DeadKind.DIVER, 5, NightTypes.Side.LEFT, 22.5)
	over.id = &"ally_above"
	cases.append([over, "  4.000 ALLY_CALLED       ally_above diver#2 s5"])
	var far: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALLED, 51.0, 3, NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, 0.0)
	far.id = &"ally_inside"
	cases.append([far, " 51.000 ALLY_CALLED       ally_inside nest#3 far pier"])
	var town: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALL_DROPPED, 51.0, 12, NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, 30.0)
	town.id = &"ally_inside"
	cases.append([town, " 51.000 ALLY_CALL_DROPPED ally_inside nest#12 town pier"])
	var dropped: NightEvent = _dead_event(NightEvent.Kind.ALLY_CALL_DROPPED, 15.017, 7, NightTypes.DeadKind.GRAPPLER, 4, NightTypes.Side.RIGHT, 17.5)
	dropped.id = &"ally_below"
	cases.append([dropped, " 15.017 ALLY_CALL_DROPPED ally_below grappler#7 s4 R"])
	# No warning: the line alone, though section 0 and along 0.0 are what a far-pier nest has.
	var alone: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALLED)
	alone.t = 1.0
	alone.id = &"lesson_open"
	alone.sound = &"lesson_open"
	cases.append([alone, "  1.000 ALLY_CALLED       lesson_open"])
	var alone_dropped: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALL_DROPPED)
	alone_dropped.t = 4.583
	alone_dropped.id = &"lesson_yes"
	cases.append([alone_dropped, "  4.583 ALLY_CALL_DROPPED lesson_yes"])
	for case: Array in cases:
		var got: String = NightTrace.line(case[0])
		_check("trace: '%s'" % case[1], got == case[1], "'%s'" % got)


func _test_traced_call() -> void:
	# A real call through the sim, traced (story 2.6): a nest in the far pier due on tick 30 of a
	# night with the ally, and a line of the StartState's on tick 200, which waits for the caption
	# (the nest's call began on 150, so the line is said on 288).
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.nest(NightTypes.Pier.FAR, 30)]
	start.lines = [AllyLineStart.at(&"lesson_yes", 200)]
	var def: NightDef = _def_with(start)
	def.ally_calls = true
	var sim: NightSim = _sim_with(def, 1)
	var lines: PackedStringArray = []
	for event: NightEvent in _advance(sim, 300):
		lines.append(NightTrace.line(event))
	_check("trace: a nest's call 2 s in, then a line once the caption and its gap are over", lines == PackedStringArray([
			"  0.000 NIGHT_STARTED     test_night seed=1",
			"  0.500 WARNING_STARTED   nest#1 far pier", "  0.500 CRY_STARTED       nest#1 slot1",
			"  2.500 ALLY_CALLED       ally_inside nest#1 far pier",
			"  4.800 ALLY_CALLED       lesson_yes"]), str(lines))


func _test_traced_toll() -> void:
	# Story 2.8 D7: a real toll through the sim, traced: the second wave's, in waves of 10 s with a Diver due as it
	# ends. A stroke prints its number, a tally how many the board holds, both whole.
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.diver(2, 690)]
	var def: NightDef = _def_with(start)
	def.wave_s = 10.0
	def.tolled_waves = 2
	var sim: NightSim = _sim_with(def, 1)
	_advance(sim, 600)
	var lines: PackedStringArray = []
	for event: NightEvent in _advance(sim, 91):
		lines.append(NightTrace.line(event))
	_check("trace: the second wave's toll: two strokes 1.5 s apart, the tally with the second, then the warning due on it",
			lines == PackedStringArray([" 10.000 BELL_STRUCK       stroke 1", " 11.500 BELL_STRUCK       stroke 2",
			" 11.500 TALLY_CHALKED     tally 2", " 11.500 WARNING_STARTED   diver#1 s2", " 11.500 CRY_STARTED       diver#1 slot1"]),
			str(lines))
