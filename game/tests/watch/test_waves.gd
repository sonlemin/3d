## The gate of the warnings and the timetable (story 2.5 AC 1 to 4, 7; D1 to D7, D15; AD-7, GD-57).
## Every warning starts through one rule: never within 1.5 s of the last warning that started, and
## never without a free cry slot. One that cannot start waits, whole, and says so once
## (WARNING_HELD). The timetable says when each is due, wave by wave.
##
## Spec values written out (GDD Game Mechanics 1 and Enemy Wave Design; 60 ticks a second): the gap
## is 1.5 s (90 ticks); four cry slots; a Grappler's and the returner's warning 6 s (360 ticks), a
## Diver's 8 s (480), a nest's 40 s (2400); a Diver's second shriek 222 ticks in, a rope 258, a
## nest's second sob 456; the one night's wave is 2 minutes (7200 ticks) and its lull starts at 75 s
## (4500). A slot freed on a warning's last tick T + N can be taken on T + N + 1 (story 2.2 D10).
##
## Story 2.8 (AC 1, 3; D5, D6): the toll and the tally, worked out from the def's wave length and how
## many waves toll: wave n rings n times, 1.5 s (90 ticks) apart, the first on the wave's first tick,
## and its tally is chalked on the last. In a night they are test_night_sim.gd's and the bot's.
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
const STARTED: NightEvent.Kind = NightEvent.Kind.WARNING_STARTED
const CRY: NightEvent.Kind = NightEvent.Kind.CRY_STARTED
const HELD: NightEvent.Kind = NightEvent.Kind.WARNING_HELD
const ENDED: NightEvent.Kind = NightEvent.Kind.WARNING_ENDED
const SOUNDED: NightEvent.Kind = NightEvent.Kind.SOUNDED
## GDD Game Mechanics 1, written out: each kind's warning in ticks.
const LENGTHS: Dictionary[int, int] = {
	NightTypes.DeadKind.GRAPPLER: 360, NightTypes.DeadKind.DIVER: 480, NightTypes.DeadKind.NEST: 2400,
	NightTypes.DeadKind.RETURNER: 360,
}

## Story 2.8 AC 1, written out: every stroke of six tolls over waves of 10 s (600 ticks), as tick -> the
## stroke's number.
const TOLLS_OF_SIX: Dictionary[int, int] = {
	0: 1,
	600: 1, 690: 2,
	1200: 1, 1290: 2, 1380: 3,
	1800: 1, 1890: 2, 1980: 3, 2070: 4,
	2400: 1, 2490: 2, 2580: 3, 2670: 4, 2760: 5,
	3000: 1, 3090: 2, 3180: 3, 3270: 4, 3360: 5, 3450: 6,
}


func _night(entries: Array[WarningStart], sections: int = 6) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start, sections), 1)


## A test def with a timetable: waves of `wave_s`, the lull from `lull_from_s`.
func _timed(timetable: Array[TimetableEntry], wave_s: float, lull_from_s: float, sections: int = 6) -> NightDef:
	var def: NightDef = _def_with(StartState.new(), sections)
	def.wave_s = wave_s
	def.lull_from_s = lull_from_s
	def.timetable = timetable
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


## Every WARNING_STARTED of a run, in order, each [tick, dead id, kind, the slot of its first cry].
func _starts(run: Dictionary[int, Array]) -> Array[Array]:
	var out: Array[Array] = []
	for tick: int in run:
		var events: Array = run[tick]
		for i: int in events.size():
			var event: NightEvent = events[i]
			if event.kind != STARTED:
				continue
			var slot: int = 0
			if i + 1 < events.size() and (events[i + 1] as NightEvent).kind == CRY \
					and (events[i + 1] as NightEvent).dead_id == event.dead_id:
				slot = (events[i + 1] as NightEvent).slot
			out.append([tick, event.dead_id, event.dead_kind, slot])
	return out


## Every WARNING_HELD of a run, in order, each [tick, kind, section, side, along].
func _holds(run: Dictionary[int, Array]) -> Array[Array]:
	var out: Array[Array] = []
	for tick: int in run:
		for event: NightEvent in run[tick]:
			if event.kind == HELD:
				out.append([tick, event.dead_kind, event.section, event.side, event.along])
	return out


## dead id -> the tick of its WARNING_ENDED, over a run.
func _ends(run: Dictionary[int, Array]) -> Dictionary[int, int]:
	var out: Dictionary[int, int] = {}
	for tick: int in run:
		for event: NightEvent in run[tick]:
			if event.kind == ENDED:
				out[event.dead_id] = tick
	return out


## The ticks of a run's WARNING_STARTED events, in order.
func _start_ticks(run: Dictionary[int, Array]) -> Array[int]:
	var out: Array[int] = []
	for start: Array in _starts(run):
		out.append(start[0])
	return out


## The made-up wave (story 2.5 AC 7, D14): five warnings due inside 3 s, on a span of `sections`: a
## Grappler under the left rail of section 2, a Diver over the last section but one, a nest in the
## far pier, the returner under that section's right rail, a Grappler under the right rail of 2.
func _made_up_wave(wave: int, sections: int) -> Array[TimetableEntry]:
	return [
		TimetableEntry.grappler(wave, 0.5, 2, LEFT),
		TimetableEntry.diver(wave, 1.0, sections - 1),
		TimetableEntry.nest(wave, 1.5, FAR),
		TimetableEntry.returner(wave, 2.0, sections - 1, RIGHT),
		TimetableEntry.grappler(wave, 3.0, 2, RIGHT),
	]


func _test_the_numbers() -> void:
	# GDD Game Mechanics 1, GD-57: 1.5 s between two starts; 90 ticks.
	_check("waves: the gap between two warnings' starts is 1.5 s", WaveConstants.WARNING_GAP_S == 1.5,
			str(WaveConstants.WARNING_GAP_S))
	_check("waves: in ticks it is 90", NightTicks.new().warning_gap == 90, str(NightTicks.new().warning_gap))
	# GD-23: a wave is 2 minutes, its last 45 s the lull. The six waves' entries are story 5.2's.
	var def: NightDef = NightDefs.one_night()
	_check("waves: the one night's wave is 120 s and its lull starts at 75 s", def.wave_s == 120.0 and def.lull_from_s == 75.0,
			"%s %s" % [def.wave_s, def.lull_from_s])
	_check("waves: the one night has no timetable entries yet", def.timetable.is_empty(), str(def.timetable.size()))
	_check("waves: a new NightDef has no timetable and no wave numbers", NightDef.new().timetable.is_empty()
			and NightDef.new().wave_s == 0.0 and NightDef.new().lull_from_s == 0.0)
	_check("waves: a new night has nothing held and no gap running", _night([]).waves.held.is_empty()
			and _night([]).waves.gap_left == 0)


func _test_the_timetable_entry() -> void:
	# D2: a wave, a second of that wave, a kind and its place. A field its kind does not use is at rest.
	var entry: TimetableEntry = TimetableEntry.grappler(2, 1.5, 3, RIGHT)
	_check("entry: grappler() sets the wave, the second, the kind, the section and the side", entry.wave == 2
			and entry.at_s == 1.5 and entry.kind == GRAPPLER and entry.section == 3 and entry.side == RIGHT and entry.pier == FAR)
	entry = TimetableEntry.diver(3, 18.0, 4)
	_check("entry: diver() sets the wave, the second, the kind and the section", entry.wave == 3 and entry.at_s == 18.0
			and entry.kind == DIVER and entry.section == 4 and entry.side == LEFT and entry.pier == FAR)
	entry = TimetableEntry.nest(6, 20.0, TOWN)
	_check("entry: nest() sets the wave, the second, the kind and the pier", entry.wave == 6 and entry.at_s == 20.0
			and entry.kind == NEST and entry.pier == TOWN and entry.section == 0 and entry.side == LEFT)
	entry = TimetableEntry.returner(4, 4.0, 5, RIGHT)
	_check("entry: returner() sets the wave, the second, the kind, the section and the side", entry.wave == 4
			and entry.at_s == 4.0 and entry.kind == RETURNER and entry.section == 5 and entry.side == RIGHT and entry.pier == FAR)
	# Once in the sim it is a WarningStart due on its tick, after the StartState's own, with the
	# fields its kind does not use at rest and never "first cry only" (story 2.4 D6).
	var odd_nest: TimetableEntry = TimetableEntry.nest(1, 2.0, TOWN)
	odd_nest.section = 99
	odd_nest.side = RIGHT
	var def: NightDef = _timed([TimetableEntry.grappler(1, 1.0, 2, RIGHT), odd_nest], 10.0, 5.0)
	def.start.warnings = [WarningStart.diver(3, 60).with_first_cry_only()]
	var sim: NightSim = _sim_with(def, 1)
	var kept: Array[WarningStart] = sim.pending_warnings
	_check("entry: the sim keeps the StartState's warning, then the timetable's, each due on its tick", kept.size() == 3
			and kept[0].kind == DIVER and kept[0].tick == 60 and kept[0].first_cry_only
			and kept[1].kind == GRAPPLER and kept[1].tick == 60 and kept[1].section == 2 and kept[1].side == RIGHT
			and not kept[1].first_cry_only
			and kept[2].kind == NEST and kept[2].tick == 120 and kept[2].pier == TOWN and not kept[2].first_cry_only,
			str(kept.size()))
	_check("entry: a nest's entry with a section and a side is stored at rest, and is no fault", kept.size() == 3
			and kept[2].section == 0 and kept[2].side == LEFT and _faults.total() == 0, str(_faults.codes()))


func _test_due_tick() -> void:
	# AC 1: wave n's clock starts on tick (n - 1) x the wave's length. The one night: 7200 ticks.
	var one: NightDef = NightDefs.one_night()
	_check("due: on the one night, wave 1 at 5 s is tick 300", WaveRules.due_tick(TimetableEntry.diver(1, 5.0, 2), one) == 300,
			str(WaveRules.due_tick(TimetableEntry.diver(1, 5.0, 2), one)))
	_check("due: wave 3 at 5 s is tick 14700", WaveRules.due_tick(TimetableEntry.diver(3, 5.0, 2), one) == 14700,
			str(WaveRules.due_tick(TimetableEntry.diver(3, 5.0, 2), one)))
	_check("due: wave 6 at 64 s is tick 39840", WaveRules.due_tick(TimetableEntry.diver(6, 64.0, 2), one) == 39840,
			str(WaveRules.due_tick(TimetableEntry.diver(6, 64.0, 2), one)))
	_check("due: wave 1 at 0 s is tick 0", WaveRules.due_tick(TimetableEntry.nest(1, 0.0, FAR), one) == 0)
	# The wave's length is the def's: 10 s is 600 ticks.
	var short: NightDef = _timed([], 10.0, 5.0)
	_check("due: with waves of 10 s, wave 2 at 1.0 s is tick 660", WaveRules.due_tick(TimetableEntry.diver(2, 1.0, 2), short) == 660,
			str(WaveRules.due_tick(TimetableEntry.diver(2, 1.0, 2), short)))
	_check("due: with waves of 10 s, wave 4 at 0 s is tick 1800", WaveRules.due_tick(TimetableEntry.diver(4, 0.0, 2), short) == 1800,
			str(WaveRules.due_tick(TimetableEntry.diver(4, 0.0, 2), short)))
	# AD-33: a time in seconds is the nearest tick. 2.33 s is 139.8 ticks (140, not 139); 0.33 s is
	# 19.8 (20, not 19): wave 2 at 0.33 s is tick 160.
	var odd: NightDef = _timed([], 2.33, 2.0)
	_check("due: a wave's length and an entry's second are each rounded to the nearest tick (140 + 20)",
			WaveRules.due_tick(TimetableEntry.diver(2, 0.33, 2), odd) == 160,
			str(WaveRules.due_tick(TimetableEntry.diver(2, 0.33, 2), odd)))


func _test_the_spacing() -> void:
	# AC 2: a warning due 60 ticks after another started waits, and starts 90 ticks after that start.
	var sim: NightSim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.grappler(3, RIGHT, 60)])
	var run: Dictionary[int, Array] = _by_tick(sim, 100)
	_check("spacing: two due on 0 and 60 start on 0 and 90", _starts(run) == [[0, 1, GRAPPLER, 1], [90, 2, GRAPPLER, 2]],
			str(_starts(run)))
	# The WARNING_HELD: on the tick it is due, alone on that tick, with who and where and no id.
	var held: Array = run.get(60, [])
	_check("spacing: on tick 60 one event, WARNING_HELD", held.size() == 1 and (held[0] as NightEvent).kind == HELD,
			str(held.size()))
	if held.size() == 1:
		var event: NightEvent = held[0]
		# Section 3's middle is 12.5 m from the far pier.
		_check("spacing: it carries the kind, the level, the section, the side and along 12.5", event.dead_kind == GRAPPLER
				and event.level == BELOW and event.section == 3 and event.side == RIGHT and event.along == 12.5 and event.t == 1.0,
				"%d %d %d %d %s" % [event.dead_kind, event.level, event.section, event.side, event.along])
		_check("spacing: it carries no id, no slot and no sound (the dead gets its id when the warning starts)",
				event.dead_id == 0 and event.slot == 0 and event.sound == &"")
	_check("spacing: no event between the hold and the start", run.keys() == [0, 60, 90], str(run.keys()))
	_check("spacing: no fault", _faults.total() == 0, str(_faults.codes()))
	# From the last warning that STARTED, not the last that was due: three due on 0, 60 and 70 start
	# on 0, 90 and 180 (150 or 160 would be counting from a due tick).
	sim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.grappler(3, LEFT, 60), WarningStart.grappler(4, LEFT, 70)])
	run = _by_tick(sim, 200)
	_check("spacing: three due on 0, 60 and 70 start on 0, 90 and 180", _start_ticks(run) == [0, 90, 180], str(_start_ticks(run)))
	_check("spacing: each of the two that waited says so on its due tick", _holds(run) == [[60, GRAPPLER, 3, LEFT, 12.5],
			[70, GRAPPLER, 4, LEFT, 17.5]], str(_holds(run)))
	# Exactly 90: one due 90 ticks after a start does not wait; one due 89 after waits one tick.
	sim = _night([WarningStart.grappler(2, LEFT, 10), WarningStart.grappler(3, LEFT, 100)])
	run = _by_tick(sim, 200)
	_check("spacing: due 90 ticks after a start, it starts on its tick and is not held", _start_ticks(run) == [10, 100]
			and _holds(run).is_empty(), "%s %s" % [_start_ticks(run), _holds(run)])
	sim = _night([WarningStart.grappler(2, LEFT, 10), WarningStart.grappler(3, LEFT, 99)])
	run = _by_tick(sim, 200)
	_check("spacing: due 89 ticks after a start, it is held and starts a tick later", _start_ticks(run) == [10, 100]
			and _holds(run) == [[99, GRAPPLER, 3, LEFT, 12.5]], "%s %s" % [_start_ticks(run), _holds(run)])
	# A new night has no gap running: a warning due on tick 0 starts on it, after NIGHT_STARTED.
	sim = _night([WarningStart.diver(2, 0)])
	_check("spacing: a warning due on tick 0 starts on tick 0", _kinds(sim.advance()) == [NightEvent.Kind.NIGHT_STARTED,
			STARTED, CRY])


func _test_the_whole_warning_is_shifted() -> void:
	# AC 2: a held warning is shifted, never shortened. A Diver due on 60 behind a Grappler on 0 starts
	# on 90; its second shriek comes 222 ticks after that (312) and it ends 480 after it (570).
	var sim: NightSim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(4, 60)])
	var run: Dictionary[int, Array] = _by_tick(sim, 700)
	# The Grappler: its rope on 258, its end on 360.
	_check("shifted: events on ticks 0, 60, 90, 258, 312, 360 and 570 only", run.keys() == [0, 60, 90, 258, 312, 360, 570],
			str(run.keys()))
	if run.keys() != [0, 60, 90, 258, 312, 360, 570]:
		return
	_check("shifted: the Diver starts on 90 with its first shriek, as dead 2 in slot 2", _starts(run)[1] == [90, 2, DIVER, 2],
			str(_starts(run)))
	var second: NightEvent = run[312][0]
	_check("shifted: its second shriek on 312", run[312].size() == 1 and second.kind == CRY and second.dead_id == 2
			and second.slot == 2 and second.sound == &"cry_above")
	_check("shifted: it ends on 570, its full 480 ticks after it started", _ends(run) == {1: 360, 2: 570}, str(_ends(run)))
	# Its countdown began when it started, not when it came due.
	sim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(4, 60)])
	_advance(sim, 91)
	_check("shifted: on the tick it starts it has its whole 480 ticks left, and began on 90", sim.dead.size() == 2
			and sim.dead[1].kind == DIVER and sim.dead[1].ticks_left == 480 and sim.dead[1].began == 90)


func _test_the_limit() -> void:
	# AC 3, AC 7: the made-up wave, as a timetable of waves of 50 s (3000 ticks) with the lull from
	# 5 s. Due on 30, 60, 90, 120 and 180. The Grappler starts on 30; the Diver on 120; the nest on
	# 210; the returner on 300. Then all four slots are held. The gap is over on 390, but the first
	# Grappler's slot is freed on 390 in step 6, after step 5 ran: the fifth starts on 391.
	for sections: int in [6, 4]:
		var label: String = "limit, %d sections" % sections
		var b: int = sections - 1
		var b_along: float = (b - 0.5) * 5.0
		var def: NightDef = _timed(_made_up_wave(1, sections) + _made_up_wave(2, sections), 50.0, 5.0, sections)
		var sim: NightSim = _sim_with(def, 1)
		var run: Dictionary[int, Array] = _by_tick(sim, 3000)
		_check("%s: the five start on 30, 120, 210, 300 and 391, in due order, in slots 1, 2, 3, 4 and 1" % label,
				_starts(run) == [[30, 1, GRAPPLER, 1], [120, 2, DIVER, 2], [210, 3, NEST, 3], [300, 4, RETURNER, 4],
				[391, 5, GRAPPLER, 1]], str(_starts(run)))
		_check("%s: four WARNING_HELD, on 60, 90, 120 and 180, each on its own due tick" % label,
				_holds(run) == [[60, DIVER, b, LEFT, b_along], [90, NEST, 0, LEFT, 0.0], [120, RETURNER, b, RIGHT, b_along],
				[180, GRAPPLER, 2, RIGHT, 7.5]], str(_holds(run)))
		# Each ends its full length after it started: 30 + 360, 120 + 480, 210 + 2400, 300 + 360, 391 + 360.
		_check("%s: they end on 390, 600, 2610, 660 and 751" % label, _ends(run) == {1: 390, 2: 600, 4: 660, 5: 751, 3: 2610},
				str(_ends(run)))
		# On tick 120 the Diver starts and the returner comes due and is held: the start's two events
		# come first.
		var on_120: Array = run.get(120, [])
		_check("%s: on tick 120: WARNING_STARTED, CRY_STARTED (the Diver), then WARNING_HELD (the returner)" % label,
				on_120.size() == 3 and (on_120[0] as NightEvent).kind == STARTED and (on_120[1] as NightEvent).kind == CRY
				and (on_120[2] as NightEvent).kind == HELD and (on_120[2] as NightEvent).dead_kind == RETURNER
				and (on_120[2] as NightEvent).level == BELOW, str(on_120.size()))
		# Tick 390: the gap is over and one waits, but no slot is free until the tick after.
		var on_390: Array = run.get(390, [])
		_check("%s: on tick 390 only the first Grappler's WARNING_ENDED: the fifth cannot take its slot yet" % label,
				on_390.size() == 1 and (on_390[0] as NightEvent).kind == ENDED and (on_390[0] as NightEvent).dead_id == 1,
				str(on_390.size()))
		_check("%s: no fault" % label, _faults.total() == 0, str(_faults.codes()))
		# AC 1: wave 2's clock starts on tick 3000, and the same five wait the same way. The first
		# wave's nest ended on 2610, so every slot is free again.
		run = _by_tick(sim, 800)
		_check("%s: wave 2's five start on 3030, 3120, 3210, 3300 and 3391, as dead 6 to 10" % label,
				_starts(run) == [[3030, 6, GRAPPLER, 1], [3120, 7, DIVER, 2], [3210, 8, NEST, 3], [3300, 9, RETURNER, 4],
				[3391, 10, GRAPPLER, 1]], str(_starts(run)))
		var hold_ticks: Array[int] = []
		for hold: Array in _holds(run):
			hold_ticks.append(hold[0])
		_check("%s: wave 2's four WARNING_HELD on 3060, 3090, 3120 and 3180" % label, hold_ticks == [3060, 3090, 3120, 3180],
				str(hold_ticks))
	# Several waiting: the first due starts first, and each needs both a slot and the gap. Four held
	# from 0, 90, 180 and 270 (two nests, a Diver, a Grappler); a Grappler due on 300 and one due on
	# 310 wait. The Grappler of 270 ends on 630: its slot can be taken on 631 (the gap ran out on 360).
	# The next needs 90 ticks after that start and a slot: the Diver of 180 ended on 660: 721.
	var entries: Array[WarningStart] = [WarningStart.nest(FAR, 0), WarningStart.nest(TOWN, 10), WarningStart.diver(2, 20),
			WarningStart.grappler(3, LEFT, 30), WarningStart.grappler(4, LEFT, 40), WarningStart.grappler(5, LEFT, 600)]
	var sim: NightSim = _night(entries)
	var run: Dictionary[int, Array] = _by_tick(sim, 800)
	_check("limit: six due on 0, 10, 20, 30, 40 and 600 start on 0, 90, 180, 270, 631 and 721",
			_starts(run) == [[0, 1, NEST, 1], [90, 2, NEST, 2], [180, 3, DIVER, 3], [270, 4, GRAPPLER, 4], [631, 5, GRAPPLER, 4],
			[721, 6, GRAPPLER, 3]], str(_starts(run)))
	var hold_ticks: Array[int] = []
	for hold: Array in _holds(run):
		hold_ticks.append(hold[0])
	_check("limit: five of them waited, each said so once on its due tick", hold_ticks == [10, 20, 30, 40, 600], str(hold_ticks))
	_check("limit: the two that waited for a slot started in due order (section 4's before section 5's)",
			sim.dead_by_id(5) != null and sim.dead_by_id(5).section == 4 and sim.dead_by_id(6) != null
			and sim.dead_by_id(6).section == 5)
	_check("limit: no fault: a fifth with four sounding waits, it is no fault", _faults.total() == 0, str(_faults.codes()))


func _test_never_more_than_four() -> void:
	# AC 4: on every tick of the made-up wave at most four of the dead are in their warning and at
	# most four slots are held; with four held and one waiting, the count is exactly four.
	var sim: NightSim = _sim_with(_timed(_made_up_wave(1, 6), 50.0, 5.0), 1)
	var most: int = 0
	var ticks_at_four: int = 0
	for i: int in 2700:
		sim.advance()
		var slots_held: int = 0
		for holder: int in sim.voices.values():
			if holder != 0:
				slots_held += 1
		most = maxi(most, maxi(sim.dead.size(), slots_held))
		if sim.dead.size() == 4 and sim.waves.held.size() == 1:
			ticks_at_four += 1
	# Four are sounding with the fifth waiting once tick 300 has run and until tick 389 has: 90
	# ticks. (On 390 the first ends; on 391 the fifth starts.)
	_check("four: never more than 4 in their warning or 4 slots held, over the whole made-up wave", most == 4, str(most))
	_check("four: for 90 ticks four sound while a fifth waits", ticks_at_four == 90, str(ticks_at_four))


func _test_the_tune_counts_and_the_rope_does_not() -> void:
	# AC 4: the tune counts. In the made-up wave the returner's warning holds slot 4, and the fifth
	# waits behind it.
	var sim: NightSim = _sim_with(_timed(_made_up_wave(1, 6), 50.0, 5.0), 1)
	_advance(sim, 301)
	_check("tune: after tick 300 the returner (dead 4) holds slot 4, and the fifth still waits", sim.voices.values() == [1, 2, 3, 4]
			and sim.dead_by_id(4) != null and sim.dead_by_id(4).kind == RETURNER and sim.waves.held.size() == 1
			and sim.waves.held[0].kind == GRAPPLER and sim.waves.held[0].side == RIGHT, str(sim.voices.values()))
	# Four tunes hold the four slots as four cries would: returners due on 0, 90, 180 and 270, and a
	# Grappler due on 300. The first returner's slot is freed on 360: the Grappler starts on 361.
	sim = _night([WarningStart.returner(2, LEFT, 0), WarningStart.returner(3, LEFT, 90), WarningStart.returner(4, LEFT, 180),
			WarningStart.returner(5, LEFT, 270), WarningStart.grappler(2, RIGHT, 300)])
	var run: Dictionary[int, Array] = _by_tick(sim, 400)
	_check("tune: with four tunes sounding a fifth warning waits for a slot: starts on 0, 90, 180, 270 and 361",
			_starts(run) == [[0, 1, RETURNER, 1], [90, 2, RETURNER, 2], [180, 3, RETURNER, 3], [270, 4, RETURNER, 4],
			[361, 5, GRAPPLER, 1]], str(_starts(run)))
	# The rope is not a cry and holds no slot (FR21): in the made-up wave the returner's rope sounds
	# on 558 (300 + 258) with all four slots held (the fifth Grappler, the Diver, the nest and the
	# returner), and nothing waits for it.
	sim = _sim_with(_timed(_made_up_wave(1, 6), 50.0, 5.0), 1)
	run = _by_tick(sim, 559)
	var on_558: Array = run.get(558, [])
	_check("rope: on tick 558 the returner's rope is a SOUNDED with no slot", on_558.size() == 1
			and (on_558[0] as NightEvent).kind == SOUNDED and (on_558[0] as NightEvent).sound == &"rope_strained"
			and (on_558[0] as NightEvent).dead_id == 4 and (on_558[0] as NightEvent).slot == 0, str(on_558.size()))
	_check("rope: it sounds with all four slots held, takes none and makes nothing wait", sim.voices.values() == [5, 2, 3, 4]
			and sim.waves.held.is_empty() and sim.dead.size() == 4, str(sim.voices.values()))


func _test_ties() -> void:
	# AC 3: two due on one tick start in list order: the first on its tick, the second 90 later.
	var sim: NightSim = _night([WarningStart.grappler(2, LEFT, 30), WarningStart.nest(FAR, 30)])
	var run: Dictionary[int, Array] = _by_tick(sim, 200)
	_check("ties: two due on tick 30 start on 30 and 120, in list order", _starts(run) == [[30, 1, GRAPPLER, 1], [120, 2, NEST, 2]],
			str(_starts(run)))
	var on_30: Array = run.get(30, [])
	_check("ties: on tick 30: the first's WARNING_STARTED and CRY_STARTED, then the second's WARNING_HELD", on_30.size() == 3
			and (on_30[0] as NightEvent).kind == STARTED and (on_30[1] as NightEvent).kind == CRY
			and (on_30[2] as NightEvent).kind == HELD and (on_30[2] as NightEvent).dead_kind == NEST
			and (on_30[2] as NightEvent).level == INSIDE and (on_30[2] as NightEvent).section == 0
			and (on_30[2] as NightEvent).along == 0.0, str(on_30.size()))
	# The other way round in the list: the nest first.
	sim = _night([WarningStart.nest(FAR, 30), WarningStart.grappler(2, LEFT, 30)])
	run = _by_tick(sim, 200)
	_check("ties: with the list turned round, the nest starts first", _starts(run) == [[30, 1, NEST, 1], [120, 2, GRAPPLER, 2]],
			str(_starts(run)))
	# Three due on tick 0: 0, 90 and 180, and two holds on tick 0, in list order.
	sim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(2, 0), WarningStart.nest(FAR, 0)])
	run = _by_tick(sim, 200)
	_check("ties: three due on tick 0 start on 0, 90 and 180", _starts(run) == [[0, 1, GRAPPLER, 1], [90, 2, DIVER, 2],
			[180, 3, NEST, 3]], str(_starts(run)))
	_check("ties: the two that wait say so on tick 0, in list order", _holds(run) == [[0, DIVER, 2, LEFT, 7.5],
			[0, NEST, 0, LEFT, 0.0]], str(_holds(run)))
	# D2: a StartState's entry and a timetable's entry due on one tick: the StartState's first.
	var def: NightDef = _timed([TimetableEntry.grappler(1, 1.0, 2, RIGHT)], 10.0, 5.0)
	def.start.warnings = [WarningStart.diver(3, 60)]
	sim = _sim_with(def, 1)
	run = _by_tick(sim, 200)
	_check("ties: a StartState's entry starts before a timetable's entry due on the same tick",
			_starts(run) == [[60, 1, DIVER, 1], [150, 2, GRAPPLER, 2]], str(_starts(run)))
	# Two of the timetable's due on one tick: in timetable order.
	def = _timed([TimetableEntry.nest(1, 1.0, TOWN), TimetableEntry.grappler(1, 1.0, 2, LEFT)], 10.0, 5.0)
	sim = _sim_with(def, 1)
	run = _by_tick(sim, 200)
	_check("ties: two timetable entries due on one tick start in timetable order",
			_starts(run) == [[60, 1, NEST, 1], [150, 2, GRAPPLER, 2]], str(_starts(run)))
	# A later entry in the list that is due earlier starts earlier: due order, not list order.
	sim = _night([WarningStart.grappler(2, LEFT, 50), WarningStart.diver(3, 20)])
	run = _by_tick(sim, 200)
	_check("ties: an entry later in the list but due earlier starts first", _starts(run) == [[20, 1, DIVER, 1],
			[110, 2, GRAPPLER, 2]], str(_starts(run)))


func _test_held_is_emitted_once() -> void:
	# AC 2, D4: a warning that starts on its due tick emits no WARNING_HELD; one that waits emits
	# exactly one, on its due tick, however long it waits. In the made-up wave the fifth waits 211
	# ticks (180 to 391).
	var sim: NightSim = _sim_with(_timed(_made_up_wave(1, 6), 50.0, 5.0), 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 2700)
	var holds: Array[Array] = _holds(run)
	_check("held: four WARNING_HELD in the whole wave, none for the first Grappler", holds.size() == 4
			and holds[0][0] == 60 and holds[3] == [180, GRAPPLER, 2, RIGHT, 7.5], str(holds))
	# A night of warnings spaced 90 apart: none waits, none says so.
	sim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(3, 90), WarningStart.nest(TOWN, 180),
			WarningStart.returner(4, RIGHT, 270)])
	run = _by_tick(sim, 400)
	_check("held: four warnings each due 90 ticks after the one before start on their ticks, and none is held",
			_start_ticks(run) == [0, 90, 180, 270] and _holds(run).is_empty(), "%s %s" % [_start_ticks(run), _holds(run)])


func _test_the_lull_does_not_hold_a_warning_back() -> void:
	# AC 3 (settled 2026-11-28): a warning still waiting when the lull begins starts as soon as it
	# can, lull or not. Waves of 10 s (600 ticks), the lull from 5 s (tick 300): three Grapplers due
	# at 4.5, 4.7 and 4.9 s (270, 282, 294) start on 270, 360 and 450.
	var def: NightDef = _timed([TimetableEntry.grappler(1, 4.5, 2, LEFT), TimetableEntry.grappler(1, 4.7, 3, LEFT),
			TimetableEntry.grappler(1, 4.9, 4, LEFT)], 10.0, 5.0)
	_check("lull: three due just before the lull are a good timetable", WaveRules.timetable_problems(def).is_empty(),
			str(WaveRules.timetable_problems(def)))
	var sim: NightSim = _sim_with(def, 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 600)
	_check("lull: they start on 270, 360 and 450: two of them inside the lull", _start_ticks(run) == [270, 360, 450],
			str(_start_ticks(run)))
	_check("lull: the two that waited said so on 282 and 294", _holds(run) == [[282, GRAPPLER, 3, LEFT, 12.5],
			[294, GRAPPLER, 4, LEFT, 17.5]], str(_holds(run)))
	_check("lull: no fault", _faults.total() == 0, str(_faults.codes()))


func _test_a_second_waves_clock() -> void:
	# AC 1: on waves of 10 s, an entry of wave 2 at 1.0 s starts on tick 660, and one of wave 3 at 0 s
	# on tick 1200.
	var def: NightDef = _timed([TimetableEntry.diver(2, 1.0, 3), TimetableEntry.grappler(3, 0.0, 2, LEFT)], 10.0, 5.0)
	var sim: NightSim = _sim_with(def, 1)
	var run: Dictionary[int, Array] = _by_tick(sim, 1300)
	_check("wave 2: its entry at 1.0 s starts on 660, wave 3's at 0 s on 1200", _starts(run) == [[660, 1, DIVER, 1],
			[1200, 2, GRAPPLER, 1]], str(_starts(run)))
	_check("wave 2: nothing was held, and no fault", _holds(run).is_empty() and _faults.total() == 0)


func _test_timetable_problems() -> void:
	# AC 1, D5. A good def: waves of 120 s, the lull from 75 s, entries before the lull.
	var good: Array[TimetableEntry] = [TimetableEntry.nest(1, 0.0, FAR), TimetableEntry.grappler(1, 8.0, 2, LEFT),
			TimetableEntry.diver(2, 64.0, 5), TimetableEntry.returner(6, 4.0, 3, RIGHT)]
	_check("problems: none for a good timetable", WaveRules.timetable_problems(_timed(good, 120.0, 75.0)).is_empty(),
			str(WaveRules.timetable_problems(_timed(good, 120.0, 75.0))))
	# A def with no timetable is not checked: test defs leave the three at rest.
	_check("problems: none for a def with no timetable and its numbers at 0", WaveRules.timetable_problems(_timed([], 0.0, 0.0)).is_empty())
	# The def's own numbers, once it has a timetable: one problem each, and no entry is looked at.
	var numbers: Dictionary[String, Array] = {
		"a wave of 0 s": [0.0, 75.0],
		"a wave of a negative length": [-120.0, 75.0],
		"a wave under half a tick long": [0.005, 0.005],
		"a lull from 0 s": [120.0, 0.0],
		"a lull from before 0 s": [120.0, -1.0],
		"a lull that starts after the wave ends": [120.0, 120.1],
		"a wave that is not a number": [NAN, 75.0],
		"a wave of endless length": [INF, 75.0],
		"a lull that is not a number": [120.0, NAN],
		"a lull that never starts": [120.0, INF],
	}
	for label: String in numbers:
		var found: PackedStringArray = WaveRules.timetable_problems(_timed(good, numbers[label][0], numbers[label][1]))
		_check("problems: %s is one problem" % label, found.size() == 1, str(found))
	# The earliest a lull can start is the wave's second tick (one tick in): then only tick 0 is free.
	_check("problems: a lull from one tick in (1/60 s) is no problem, with an entry on tick 0",
			WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 0.0, 2)], 120.0, 1.0 / 60.0)).is_empty(),
			str(WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 0.0, 2)], 120.0, 1.0 / 60.0))))
	# A lull that starts on the wave's last tick is allowed (a wave with no lull at all).
	_check("problems: a lull from the wave's own end is no problem",
			WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 119.0, 2)], 120.0, 120.0)).is_empty())
	# Each bad entry alone is one problem, beside good ones.
	var bad_kind: TimetableEntry = TimetableEntry.grappler(1, 8.0, 2, LEFT)
	bad_kind.kind = 7 as NightTypes.DeadKind
	var bad_side: TimetableEntry = TimetableEntry.returner(1, 8.0, 2, LEFT)
	bad_side.side = 5 as NightTypes.Side
	var bad_pier: TimetableEntry = TimetableEntry.nest(1, 8.0, FAR)
	bad_pier.pier = 3 as NightTypes.Pier
	var entries: Dictionary[String, TimetableEntry] = {
		"a null entry": null,
		"wave 0": TimetableEntry.diver(0, 8.0, 2),
		"a negative wave": TimetableEntry.diver(-1, 8.0, 2),
		"a negative second": TimetableEntry.diver(1, -0.5, 2),
		"a second that is not a number": TimetableEntry.diver(1, NAN, 2),
		"a second that never comes": TimetableEntry.diver(1, INF, 2),
		# The lull's first tick: 75.0 s is tick 4500, and the lull is from tick 4500.
		"an entry on the lull's first tick": TimetableEntry.diver(1, 75.0, 2),
		"an entry deep in the lull": TimetableEntry.diver(3, 100.0, 2),
		"a Grappler at section 7 of 6": TimetableEntry.grappler(1, 8.0, 7, LEFT),
		"a Diver at section 0": TimetableEntry.diver(1, 8.0, 0),
		"a kind that is no kind of the dead": bad_kind,
		"a returner at a side that is no side": bad_side,
		"a nest in a pier that is no pier": bad_pier,
	}
	for label: String in entries:
		var timetable: Array[TimetableEntry] = [good[0], entries[label], good[1]]
		var found: PackedStringArray = WaveRules.timetable_problems(_timed(timetable, 120.0, 75.0))
		_check("problems: %s is one problem" % label, found.size() == 1, str(found))
		_check("problems: %s: entry_problem() says so, and says nothing of the good entry beside it" % label,
				not WaveRules.entry_problem(entries[label], _timed(timetable, 120.0, 75.0)).is_empty()
				and WaveRules.entry_problem(good[1], _timed(timetable, 120.0, 75.0)).is_empty())
	# Each problem is named for what it is, whatever a later check would have made of it. A number
	# that is not finite is never turned into ticks (rounding one is not defined): it is "not a finite
	# number". A wave under 1 and a second under 0 would also come out as a due tick before 0: they
	# are named as the wave and as the second.
	var on_time: NightDef = _timed(good, 120.0, 75.0)
	for odd: float in [NAN, INF, -INF]:
		_check("problems: a second of %s is named as not a finite number" % odd,
				WaveRules.entry_problem(TimetableEntry.diver(1, odd, 2), on_time).ends_with("s of wave 1: not a finite number"),
				WaveRules.entry_problem(TimetableEntry.diver(1, odd, 2), on_time))
		_check("problems: a wave length of %s is named as not a finite number" % odd,
				WaveRules.numbers_problem(_timed(good, odd, 75.0)).ends_with("not a finite number"),
				WaveRules.numbers_problem(_timed(good, odd, 75.0)))
		_check("problems: a lull from %s is named as not a finite number" % odd,
				WaveRules.numbers_problem(_timed(good, 120.0, odd)).ends_with("not a finite number"),
				WaveRules.numbers_problem(_timed(good, 120.0, odd)))
	_check("problems: a negative second is named as the second (0 or later), not as a tick before 0",
			WaveRules.entry_problem(TimetableEntry.diver(1, -0.5, 2), on_time).ends_with("s of wave 1 (0 or later)"),
			WaveRules.entry_problem(TimetableEntry.diver(1, -0.5, 2), on_time))
	_check("problems: wave 0 and a negative wave are named as the wave (1 or later), not as a tick before 0",
			WaveRules.entry_problem(TimetableEntry.diver(0, 8.0, 2), on_time).ends_with("of wave 0 (1 or later)")
			and WaveRules.entry_problem(TimetableEntry.diver(-1, 8.0, 2), on_time).ends_with("of wave -1 (1 or later)"),
			WaveRules.entry_problem(TimetableEntry.diver(0, 8.0, 2), on_time))
	_check("problems: a lull from 0 s is named as the lull's start; a lull after the wave's end as that; a wave of 0 s as a lull after it",
			WaveRules.numbers_problem(_timed(good, 120.0, 0.0)).ends_with("(a tick in or later)")
			and WaveRules.numbers_problem(_timed(good, 120.0, 120.1)).ends_with("of waves 120.0 s long")
			and WaveRules.numbers_problem(_timed(good, 0.0, 75.0)).ends_with("of waves 0.0 s long"),
			WaveRules.numbers_problem(_timed(good, 0.0, 75.0)))
	_check("problems: good numbers have no problem", WaveRules.numbers_problem(on_time).is_empty())
	# The lull is compared in ticks, with >=: 74.9 s (tick 4494) is not in it; one tick before it
	# (74.99 s is tick 4499.4, tick 4499) is not; 75.0 s is.
	_check("problems: an entry 0.1 s before the lull is good",
			WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 74.9, 2)], 120.0, 75.0)).is_empty())
	_check("problems: an entry one tick before the lull is good",
			WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 74.99, 2)], 120.0, 75.0)).is_empty())
	# A section the def has on six sections and not on four.
	_check("problems: a Diver over section 5 is good on six sections and a problem on four",
			WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 8.0, 5)], 120.0, 75.0, 6)).is_empty()
			and WaveRules.timetable_problems(_timed([TimetableEntry.diver(1, 8.0, 5)], 120.0, 75.0, 4)).size() == 1)
	# Two bad entries are two problems.
	var two: Array[TimetableEntry] = [TimetableEntry.diver(1, 80.0, 2), good[0], TimetableEntry.diver(0, 8.0, 2)]
	_check("problems: two bad entries are two problems", WaveRules.timetable_problems(_timed(two, 120.0, 75.0)).size() == 2,
			str(WaveRules.timetable_problems(_timed(two, 120.0, 75.0))))


func _test_a_bad_timetable_in_a_night() -> void:
	# D5: when the sim is built, each problem is the fault wave.bad_timetable and that entry is
	# dropped; the good ones start. Waves of 10 s, the lull from 5 s.
	var timetable: Array[TimetableEntry] = [TimetableEntry.grappler(1, 0.5, 2, LEFT), TimetableEntry.grappler(1, 0.5, 7, LEFT),
			TimetableEntry.diver(1, 2.5, 3)]
	_expect_begin()
	var sim: NightSim = _sim_with(_timed(timetable, 10.0, 5.0), 1)
	_expect_end("bad timetable: a Grappler at section 7 of 6 is wave.bad_timetable", [["ERROR", "wave.bad_timetable", 1]])
	_check("bad timetable: reported once, and nothing else", _faults.count(&"wave.bad_timetable") == 1 and _faults.total() == 1,
			str(_faults.codes()))
	var run: Dictionary[int, Array] = _by_tick(sim, 700)
	_check("bad timetable: the two good entries start, on 30 and 150, as dead 1 and 2", _starts(run) == [[30, 1, GRAPPLER, 1],
			[150, 2, DIVER, 2]], str(_starts(run)))
	# AC 1: an entry scheduled in a wave's lull is such a problem.
	timetable = [TimetableEntry.grappler(1, 5.0, 2, LEFT), TimetableEntry.diver(1, 2.5, 3)]
	_expect_begin()
	sim = _sim_with(_timed(timetable, 10.0, 5.0), 1)
	_expect_end("bad timetable: an entry on the lull's first tick is wave.bad_timetable", [["ERROR", "wave.bad_timetable", 1]])
	run = _by_tick(sim, 700)
	_check("bad timetable: the entry in the lull never starts; the good one does, on 150", _starts(run) == [[150, 1, DIVER, 1]]
			and _holds(run).is_empty(), str(_starts(run)))
	# Bad numbers on the def: one fault, and every entry is dropped.
	timetable = [TimetableEntry.grappler(1, 0.5, 2, LEFT), TimetableEntry.diver(1, 2.5, 3)]
	_expect_begin()
	sim = _sim_with(_timed(timetable, 0.0, 5.0), 1)
	_expect_end("bad timetable: a wave of 0 s is wave.bad_timetable, once", [["ERROR", "wave.bad_timetable", 1]])
	run = _by_tick(sim, 700)
	_check("bad timetable: with bad numbers on the def no entry starts", _starts(run).is_empty() and sim.pending_warnings.is_empty()
			and _faults.count(&"wave.bad_timetable") == 1 and _faults.total() == 1, str(_faults.codes()))
	# A StartState's warnings have no wave and are not checked against a lull (boundary 2): one due
	# on tick 400 of a def whose lull is from tick 300 starts, with no fault.
	var def: NightDef = _timed([TimetableEntry.diver(1, 2.5, 3)], 10.0, 5.0)
	def.start.warnings = [WarningStart.grappler(2, LEFT, 400)]
	sim = _sim_with(def, 1)
	run = _by_tick(sim, 700)
	_check("bad timetable: a StartState's warning due in a lull is no problem: it starts on its tick",
			_start_ticks(run) == [150, 400] and _faults.total() == 0, "%s %s" % [_start_ticks(run), _faults.codes()])


func _test_no_def_of_the_game_has_a_timetable_problem() -> void:
	# AC 1's third line: a def the game can open that schedules a warning in a lull fails the suite.
	_check("defs: the one night has no timetable problem", WaveRules.timetable_problems(NightDefs.one_night()).is_empty(),
			str(WaveRules.timetable_problems(NightDefs.one_night())))
	var checked: int = 0
	var with_entries: PackedStringArray = []
	var bad: PackedStringArray = []
	for show_name: String in ShowSetups.names():
		var def: NightDef = ShowSetups.def_of(StringName(show_name))
		if def == null:
			continue
		checked += 1
		if not def.timetable.is_empty():
			with_entries.append(show_name)
		if not WaveRules.timetable_problems(def).is_empty():
			bad.append("%s: %s" % [show_name, WaveRules.timetable_problems(def)])
	# Twenty-seven setups (story 2.7 added three, story 2.8 one), one of them the cry gallery, which has no
	# night.
	_check("defs: no show-me setup's night has a timetable problem (27 nights looked at)", bad.is_empty() and checked == 27,
			"%d looked at; %s" % [checked, bad])
	_check("defs: three of them have a timetable, so the walk looked at entries: four_warnings, ally_calls and loop",
			with_entries == PackedStringArray(["four_warnings", "ally_calls", "loop"]), str(with_entries))


func _test_the_base_facts() -> void:
	# D3: `held` is a base fact and is in the checksum. A night with a Grappler due on 0 and one due
	# on 10, against a night with the first alone: after tick 10 the second is held in one and was
	# never there in the other. Everything else is the same.
	var a: NightSim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.grappler(3, LEFT, 10)])
	var b: NightSim = _night([WarningStart.grappler(2, LEFT, 0)])
	_advance(a, 11)
	_advance(b, 11)
	_check("facts: after tick 10 one night holds a warning and the other does not, and neither has one still to come",
			a.waves.held.size() == 1 and a.waves.held[0].section == 3 and b.waves.held.is_empty() and a.pending_warnings.is_empty()
			and b.pending_warnings.is_empty())
	_check("facts: their checksums differ", a.checksum() != b.checksum())
	var rest_a: Array = a.checksum_values()
	var rest_b: Array = b.checksum_values()
	_check("facts: the checksum takes WaveState.values()", rest_a.has(a.waves.values()) and rest_b.has(b.waves.values()))
	rest_a.erase(a.waves.values())
	rest_b.erase(b.waves.values())
	_check("facts: and they differ in nothing but what is held", rest_a == rest_b and a.waves.values() != b.waves.values())
	# `gap_left` is a base fact too. No two nights reachable through ticks differ in the gap alone (it
	# follows from the warning that just started), so it is read from checksum_values() itself, as
	# story 2.2 did for the slot table: 90 after a start, 89 a tick later, 0 from the 90th tick on.
	var sim: NightSim = _night([WarningStart.grappler(2, LEFT, 0)])
	sim.advance()
	_check("facts: after a start the gap is 90, and it is in the checksum's values", sim.waves.gap_left == 90
			and sim.waves.values() == [90, []] and sim.checksum_values().has([90, []]), str(sim.waves.values()))
	sim.advance()
	_check("facts: a tick later it is 89, with nothing waiting", sim.waves.values() == [89, []]
			and sim.checksum_values().has([89, []]), str(sim.waves.values()))
	_advance(sim, 88)
	_check("facts: after tick 89 it is 1", sim.tick == 90 and sim.waves.values() == [1, []], str(sim.waves.values()))
	sim.advance()
	_check("facts: on tick 90 it reaches 0", sim.waves.values() == [0, []] and sim.checksum_values().has([0, []]),
			str(sim.waves.values()))
	_advance(sim, 30)
	_check("facts: and it stays 0", sim.waves.values() == [0, []], str(sim.waves.values()))
	# What is held is in values() as each entry's own values, in the order they came due.
	sim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(3, 5), WarningStart.nest(TOWN, 6)])
	_advance(sim, 7)
	_check("facts: values() lists the gap, then each held entry's values in the order they came due",
			sim.waves.values() == [84, [WarningStart.diver(3, 5).values(), WarningStart.nest(TOWN, 6).values()]],
			str(sim.waves.values()))


func _test_crowded_timetables() -> void:
	# D15, AC 7: "many seeds". Nothing in this story rolls the sim's generator, so a seed changes no
	# start: instead, timetables made here with this test's own seeded generator. For 40 seeds on six
	# and on four sections: 12 entries of all four kinds at places the def has, due inside 12 s in
	# half-second steps. Each runs until every warning has ended, with the gate's checks on every
	# tick (GateCheck), each warning ending its full length after it started, and every entry
	# starting exactly once.
	var problems: PackedStringArray = []
	var runs: int = 0
	var starts: int = 0
	var holds: int = 0
	var ends: int = 0
	var ticks_checked: int = 0
	var kinds_seen: Dictionary[int, bool] = {}
	var most_in_warning: int = 0
	for sections: int in [6, 4]:
		for timetable_seed: int in range(1, 41):
			var rng: RandomNumberGenerator = RandomNumberGenerator.new()
			rng.seed = timetable_seed
			var timetable: Array[TimetableEntry] = []
			for i: int in 12:
				var at_s: float = rng.randi_range(0, 23) * 0.5
				var kind: int = rng.randi_range(0, 3)
				var section: int = rng.randi_range(1, sections)
				var side: NightTypes.Side = LEFT if rng.randi_range(0, 1) == 0 else RIGHT
				kinds_seen[kind] = true
				if kind == GRAPPLER:
					timetable.append(TimetableEntry.grappler(1, at_s, section, side))
				elif kind == DIVER:
					timetable.append(TimetableEntry.diver(1, at_s, section))
				elif kind == NEST:
					timetable.append(TimetableEntry.nest(1, at_s, FAR if side == LEFT else TOWN))
				else:
					timetable.append(TimetableEntry.returner(1, at_s, section, side))
			var def: NightDef = _timed(timetable, 600.0, 12.0, sections)
			var sim: NightSim = _sim_with(def, timetable_seed)
			var check: GateCheck = GateCheck.new(GateCheck.due_of(def))
			var began: Dictionary[int, Array] = {}
			var label: String = "%d sections, seed %d" % [sections, timetable_seed]
			runs += 1
			# Twelve warnings of at most 2400 ticks through four slots end well inside 12000 ticks.
			while sim.tick < 12000 and (check.started() < 12 or not sim.dead.is_empty()):
				var tick: int = sim.tick
				var events: Array[NightEvent] = sim.advance()
				ticks_checked += 1
				most_in_warning = maxi(most_in_warning, sim.dead.size())
				for problem: String in check.problems(tick, GateCheck.facts_of(events, STARTED), GateCheck.facts_of(events, HELD),
						GateCheck.count_in_warning(sim)):
					problems.append("%s: %s" % [label, problem])
				for event: NightEvent in events:
					if event.kind == STARTED:
						starts += 1
						began[event.dead_id] = [tick, event.dead_kind]
					elif event.kind == HELD:
						holds += 1
					elif event.kind == ENDED:
						ends += 1
						if not began.has(event.dead_id) or tick - (began[event.dead_id][0] as int) != LENGTHS[began[event.dead_id][1]]:
							problems.append("%s: dead %d ended on tick %d, not its full length after it started" % [label,
									event.dead_id, tick])
			if check.started() != 12 or not sim.dead.is_empty() or not sim.waves.held.is_empty() or _faults.total() != 0:
				problems.append("%s: %d of 12 started, %d still warning, %d held, faults %s" % [label, check.started(),
						sim.dead.size(), sim.waves.held.size(), _faults.codes()])
	_check("crowded: 80 timetables of 12 warnings: no two starts within 90 ticks, never more than 4 sounding, each in due order and not before it is due, none later than it could start, each held exactly when it waits, each ending its full length after it starts",
			problems.is_empty(), "%d problems; the first: %s" % [problems.size(), problems[0] if not problems.is_empty() else ""])
	# What the check above looked at, counted where it looked.
	_check("crowded: 80 runs, 960 starts and 960 ends", runs == 80 and starts == 960 and ends == 960,
			"%d runs, %d starts, %d ends" % [runs, starts, ends])
	_check("crowded: the timetables did crowd: most warnings waited, four sounded at once, and all four kinds were drawn",
			holds > 480 and holds < 960 and most_in_warning == 4 and kinds_seen.size() == 4 and ticks_checked > 80 * 2400,
			"%d holds, %d at most, %d kinds, %d ticks" % [holds, most_in_warning, kinds_seen.size(), ticks_checked])


func _test_the_gate_check_can_fail() -> void:
	# The per-tick check is handed wrong values by hand, one line at a time (story 2.5 D15): each
	# must give exactly one problem, of its own kind.
	var grappler: Array = [GRAPPLER, 2, LEFT, 7.5]
	var diver: Array = [DIVER, 3, LEFT, 12.5]
	# A clean pair first: due on 0 and 60, started on 0 and 90, the second held on 60.
	var check: GateCheck = GateCheck.new([[0] + grappler, [60] + diver])
	var clean: PackedStringArray = check.problems(0, [grappler], [], 1) + check.problems(60, [], [diver], 1) \
			+ check.problems(90, [diver], [], 2)
	_check("gate check: a start on 0, a hold on 60 and a start on 90 are no problem", clean.is_empty() and check.started() == 2
			and check.due_count() == 2, str(clean))
	# The gap: the second starts 89 ticks after the first.
	check = GateCheck.new([[0] + grappler, [60] + diver])
	check.problems(0, [grappler], [], 1)
	check.problems(60, [], [diver], 1)
	var found: PackedStringArray = check.problems(89, [diver], [], 2)
	_check("gate check: a start 89 ticks after another is a gap problem", found.size() == 1 and found[0].begins_with("gap:"),
			str(found))
	# Two starts on one tick.
	check = GateCheck.new([[0] + grappler, [0] + diver])
	found = check.problems(0, [grappler, diver], [], 2)
	_check("gate check: two starts on one tick are a gap problem", found.size() == 1 and found[0].begins_with("gap:"), str(found))
	# The limit: five in their warning.
	check = GateCheck.new([])
	found = check.problems(5, [], [], 5)
	_check("gate check: five in their warning is a limit problem", found.size() == 1 and found[0].begins_with("limit:"), str(found))
	_check("gate check: four in their warning is none", check.problems(6, [], [], 4).is_empty())
	# Early: a start a tick before its due tick.
	check = GateCheck.new([[100] + grappler])
	found = check.problems(99, [grappler], [], 1)
	_check("gate check: a start a tick before it is due is an early problem", found.size() == 1 and found[0].begins_with("early:"),
			str(found))
	# The order: the entry due second starts first; and a start nobody asked for.
	check = GateCheck.new([[0] + grappler, [10] + diver])
	found = check.problems(0, [diver], [], 1)
	_check("gate check: the entry due second starting first is an order problem",
			found.size() == 1 and found[0].begins_with("order:"), str(found))
	check = GateCheck.new([[0] + grappler])
	check.problems(0, [grappler], [], 1)
	found = check.problems(200, [diver], [], 2)
	_check("gate check: a start that no entry asked for is an order problem", found.size() == 1 and found[0].begins_with("order:"),
			str(found))
	# Late (code review of story 2.5): the second, due on 60, may start on 90 (the gap is over and
	# three slots are free) and does not.
	check = GateCheck.new([[0] + grappler, [60] + diver])
	check.problems(0, [grappler], [], 1)
	check.problems(60, [], [diver], 1)
	_check("gate check: on tick 89 the second cannot start yet, and that is no problem", check.problems(89, [], [], 1).is_empty())
	found = check.problems(90, [], [], 1)
	_check("gate check: the second not starting on tick 90, when it could, is a late problem", found.size() == 1
			and found[0].begins_with("late:") and found[0].contains("tick 90") and found[0].contains("due on 60"), str(found))
	# A warning due on tick 0 of a new night that does not start on it.
	check = GateCheck.new([[0] + grappler])
	found = check.problems(0, [], [grappler], 0)
	_check("gate check: a warning due on tick 0 that is held is a late problem", found.size() == 1 and found[0].begins_with("late:"),
			str(found))
	# With four in their warning after the tick before, nothing can start: waiting is no problem; on
	# the tick after one of them ended it is.
	check = GateCheck.new([[0] + grappler])
	check.problems(0, [], [], 4)
	_check("gate check: with four in their warning a waiting warning is not late", check.problems(1, [], [], 3).is_empty())
	found = check.problems(2, [], [], 3)
	_check("gate check: on the tick after a slot came free, it is", found.size() == 1 and found[0].begins_with("late:"), str(found))
	# The same kind at another place is another warning.
	check = GateCheck.new([[0] + grappler])
	found = check.problems(0, [[GRAPPLER, 2, RIGHT, 7.5]], [], 1)
	_check("gate check: the right kind at the other rail is an order problem", found.size() == 1 and found[0].begins_with("order:"),
			str(found))
	# WARNING_HELD: for one that started on its due tick; none for one that did not; on another tick.
	check = GateCheck.new([[0] + grappler])
	found = check.problems(0, [grappler], [grappler], 1)
	_check("gate check: a WARNING_HELD for a warning that started on its due tick is a held problem", found.size() == 1
			and found[0].begins_with("held:"), str(found))
	check = GateCheck.new([[0] + grappler, [10] + diver])
	check.problems(0, [grappler], [], 1)
	found = check.problems(10, [], [], 1)
	_check("gate check: no WARNING_HELD for a warning that did not start on its due tick is a held problem", found.size() == 1
			and found[0].begins_with("held:"), str(found))
	found = check.problems(11, [], [diver], 1)
	_check("gate check: a WARNING_HELD on another tick than the due one is a held problem", found.size() == 1
			and found[0].begins_with("held:"), str(found))
	check = GateCheck.new([[0] + grappler, [10] + diver])
	check.problems(0, [grappler], [], 1)
	found = check.problems(10, [], [[DIVER, 4, LEFT, 17.5]], 1)
	_check("gate check: a WARNING_HELD with another place than the entry's is a held problem", found.size() == 1
			and found[0].begins_with("held:"), str(found))
	# The due list is this file's own arithmetic: the StartState's entries, then the timetable's, in
	# due order; wave 2 of waves of 10 s at 1.0 s is 600 + 60.
	var def: NightDef = _timed([TimetableEntry.nest(2, 1.0, TOWN), TimetableEntry.returner(1, 0.5, 5, RIGHT),
			TimetableEntry.diver(1, 1.0, 4)], 10.0, 5.0)
	def.start.warnings = [WarningStart.grappler(2, LEFT, 60), WarningStart.diver(3, 30)]
	_check("gate check: due_of() lists a def's warnings in due order, a StartState's before a timetable's on one tick",
			GateCheck.due_of(def) == [[30, DIVER, 3, LEFT, 12.5], [30, RETURNER, 5, RIGHT, 22.5], [60, GRAPPLER, 2, LEFT, 7.5],
			[60, DIVER, 4, LEFT, 17.5], [660, NEST, 0, LEFT, 30.0]], str(GateCheck.due_of(def)))


func _test_wave_of() -> void:
	# Story 2.6 D5: the wave a tick belongs to, 1 for the first; wave n runs from (n - 1) times the
	# wave's length. The one night's wave is 2 minutes, 7200 ticks.
	var one: NightDef = NightDefs.one_night()
	_check("wave of: tick 0 is wave 1", WaveRules.wave_of(0, one) == 1, str(WaveRules.wave_of(0, one)))
	_check("wave of: tick 7199 is wave 1 and 7200 is wave 2", WaveRules.wave_of(7199, one) == 1 and WaveRules.wave_of(7200, one) == 2,
			"%d %d" % [WaveRules.wave_of(7199, one), WaveRules.wave_of(7200, one)])
	_check("wave of: tick 21599 is wave 3 and 21600 is wave 4", WaveRules.wave_of(21599, one) == 3 and WaveRules.wave_of(21600, one) == 4)
	_check("wave of: tick 43200, past the sixth wave, is wave 7", WaveRules.wave_of(43200, one) == 7)
	# Waves of 10 s (600 ticks).
	var short: NightDef = _timed([], 10.0, 5.0)
	_check("wave of: with waves of 10 s, ticks 599, 600, 1799 and 1800 are waves 1, 2, 3 and 4",
			[WaveRules.wave_of(599, short), WaveRules.wave_of(600, short), WaveRules.wave_of(1799, short),
			WaveRules.wave_of(1800, short)] == [1, 2, 3, 4])
	# A def with no wave length (a test def), one under a tick long, and one that is no number: no
	# waves, every tick is wave 1.
	var bare: NightDef = _def_with(StartState.new())
	_check("wave of: a def with no wave length gives 1 for any tick", WaveRules.wave_of(0, bare) == 1
			and WaveRules.wave_of(99999, bare) == 1)
	bare.wave_s = 0.005
	_check("wave of: a wave under a tick long gives 1", WaveRules.wave_of(99999, bare) == 1)
	bare.wave_s = -10.0
	_check("wave of: a negative wave length gives 1", WaveRules.wave_of(99999, bare) == 1)
	bare.wave_s = INF
	_check("wave of: a wave of INF s gives 1", WaveRules.wave_of(99999, bare) == 1)
	bare.wave_s = NAN
	_check("wave of: a wave of NAN s gives 1", WaveRules.wave_of(99999, bare) == 1)
	bare.wave_s = 1.0 / 60.0
	_check("wave of: a wave exactly a tick long counts: tick 5 is wave 6", WaveRules.wave_of(5, bare) == 6)


## A def of `tolled` tolled waves, each `wave_s` seconds long, with nothing else in it.
func _tolled(tolled: int, wave_s: float) -> NightDef:
	var def: NightDef = _def_with(StartState.new())
	def.wave_s = wave_s
	def.tolled_waves = tolled
	return def


func _test_the_tolls_numbers() -> void:
	# Story 2.8 D4, D5 (GD-24): strokes 1.5 s apart, 90 ticks; the one night tolls its six waves; a bare
	# def tolls none.
	_check("toll: the strokes of a toll are 1.5 s apart", WaveConstants.TOLL_GAP_S == 1.5, str(WaveConstants.TOLL_GAP_S))
	_check("toll: in ticks it is 90", NightTicks.of(WaveConstants.TOLL_GAP_S) == 90, str(NightTicks.of(WaveConstants.TOLL_GAP_S)))
	_check("toll: at most eight waves toll, as many as the board holds", WaveConstants.TOLLED_WAVES_MAX == 8, str(WaveConstants.TOLLED_WAVES_MAX))
	_check("toll: a new NightDef tolls no wave", NightDef.new().tolled_waves == 0, str(NightDef.new().tolled_waves))
	_check("toll: the one night tolls six", NightDefs.one_night().tolled_waves == 6, str(NightDefs.one_night().tolled_waves))


func _test_stroke_at() -> void:
	# AC 1: every tick of eight waves of 10 s, six of them tolled, against the written list: the 21
	# strokes on their ticks with their numbers, nothing on any other tick (so not a tick early or late),
	# and nothing in the seventh and eighth waves.
	var def: NightDef = _tolled(6, 10.0)
	var wrong: PackedStringArray = []
	var strokes: int = 0
	for at_tick: int in 4800:
		var got: int = WaveRules.stroke_at(at_tick, def)
		if got != TOLLS_OF_SIX.get(at_tick, 0):
			wrong.append("tick %d: %d, not %d" % [at_tick, got, TOLLS_OF_SIX.get(at_tick, 0)])
		if got > 0:
			strokes += 1
	_check("stroke: six waves of 10 s: each stroke on its tick with its number, and none on any other tick of eight waves",
			wrong.is_empty(), "%d wrong; the first: %s" % [wrong.size(), wrong[0] if not wrong.is_empty() else ""])
	_check("stroke: 21 of them (1 + 2 + 3 + 4 + 5 + 6)", strokes == 21, str(strokes))
	# The one night: waves of two minutes (7200 ticks). Wave 2 rings on 7200 and 7290; wave 6 from 36000,
	# six times, the last on 36450; a seventh wave (43200) does not ring.
	var one: NightDef = NightDefs.one_night()
	_check("stroke: on the one night wave 1 rings once, on tick 0", [WaveRules.stroke_at(0, one), WaveRules.stroke_at(1, one),
			WaveRules.stroke_at(89, one), WaveRules.stroke_at(90, one), WaveRules.stroke_at(180, one)] == [1, 0, 0, 0, 0])
	_check("stroke: wave 2 rings on 7200 and 7290 and not on 7199, 7201 or 7380", [WaveRules.stroke_at(7199, one),
			WaveRules.stroke_at(7200, one), WaveRules.stroke_at(7201, one), WaveRules.stroke_at(7290, one),
			WaveRules.stroke_at(7380, one)] == [0, 1, 0, 2, 0])
	_check("stroke: wave 6 rings from 36000, its sixth on 36450, and no seventh on 36540", [WaveRules.stroke_at(36000, one),
			WaveRules.stroke_at(36090, one), WaveRules.stroke_at(36180, one), WaveRules.stroke_at(36270, one),
			WaveRules.stroke_at(36360, one), WaveRules.stroke_at(36450, one), WaveRules.stroke_at(36540, one)] == [1, 2, 3, 4, 5, 6, 0])
	_check("stroke: a seventh wave does not ring", WaveRules.stroke_at(43200, one) == 0 and WaveRules.stroke_at(43290, one) == 0)
	# How many waves toll is the def's: with two, the third is silent.
	var two: NightDef = _tolled(2, 10.0)
	_check("stroke: with two tolled waves the third is silent", WaveRules.stroke_at(690, two) == 2 and WaveRules.stroke_at(1200, two) == 0
			and WaveRules.stroke_at(1290, two) == 0)


func _test_tallies_at() -> void:
	# AC 3: one tally a wave, chalked on the last stroke of its toll. In waves of 10 s those are on ticks 0,
	# 690, 1380, 2070, 2760 and 3450. The question is asked with how many ticks have run, so the tally
	# of tick 690 is on the board once 691 have.
	var def: NightDef = _tolled(6, 10.0)
	_check("tallies: before the first tick there is none; once it has run, one", WaveRules.tallies_at(0, def) == 0
			and WaveRules.tallies_at(1, def) == 1, "%d %d" % [WaveRules.tallies_at(0, def), WaveRules.tallies_at(1, def)])
	var last_strokes: Array[int] = [0, 690, 1380, 2070, 2760, 3450]
	for i: int in range(1, 6):
		var at: int = last_strokes[i]
		_check("tallies: tick %d chalks the board's tally %d: %d before it has run, %d after" % [at, i + 1, i, i + 1],
				[WaveRules.tallies_at(at - 1, def), WaveRules.tallies_at(at, def), WaveRules.tallies_at(at + 1, def),
				WaveRules.tallies_at(at + 2, def)] == [i, i, i + 1, i + 1],
				"%d %d %d" % [WaveRules.tallies_at(at, def), WaveRules.tallies_at(at + 1, def), WaveRules.tallies_at(at + 2, def)])
	# Every tick of eight waves, counted off the written strokes: a wave's last is the one whose number is
	# the wave's own.
	var wrong: PackedStringArray = []
	var chalked: int = 0
	for at_tick: int in 4800:
		if WaveRules.tallies_at(at_tick, def) != chalked:
			wrong.append("%d ticks run: %d, not %d" % [at_tick, WaveRules.tallies_at(at_tick, def), chalked])
		if last_strokes.has(at_tick):
			chalked += 1
	_check("tallies: over eight waves of 10 s the board holds one for each toll that has ended, and never a seventh",
			wrong.is_empty() and chalked == 6 and WaveRules.tallies_at(1000000, def) == 6, "%d wrong; the first: %s" % [wrong.size(),
			wrong[0] if not wrong.is_empty() else ""])
	# The one night: wave 2's last stroke on 7290, wave 6's on 36450.
	var one: NightDef = NightDefs.one_night()
	_check("tallies: on the one night the second comes with tick 7290 and the sixth with tick 36450", [WaveRules.tallies_at(7290, one),
			WaveRules.tallies_at(7291, one), WaveRules.tallies_at(36450, one), WaveRules.tallies_at(36451, one)] == [1, 2, 5, 6])
	var two: NightDef = _tolled(2, 10.0)
	_check("tallies: with two tolled waves the board stops at two", WaveRules.tallies_at(4800, two) == 2)


func _test_toll_problem() -> void:
	# D6: a def that tolls nothing has no problem, whatever its wave; nor has the one night.
	_check("toll problem: none for a def that tolls nothing, its wave at 0 s", WaveRules.toll_problem(_def_with(StartState.new())).is_empty()
			and WaveRules.toll_problem(_tolled(0, NAN)).is_empty(), WaveRules.toll_problem(_tolled(0, NAN)))
	_check("toll problem: none for the one night", WaveRules.toll_problem(NightDefs.one_night()).is_empty(),
			WaveRules.toll_problem(NightDefs.one_night()))
	# The sixth toll begins at least two gaps (180 ticks) after the fifth's last stroke, or the two are heard as one
	# of eleven (code review of story 2.8): the fifth ends 4 x 90 ticks into its wave, so waves of 540 ticks (9 s)
	# are long enough and 539 are not. One toll has no other to run into: a wave of a tick will do.
	_check("toll problem: none for six waves of 540 ticks", WaveRules.toll_problem(_tolled(6, 540.0 / 60.0)).is_empty(),
			WaveRules.toll_problem(_tolled(6, 540.0 / 60.0)))
	_check("toll problem: none for two waves of 180 ticks", WaveRules.toll_problem(_tolled(2, 180.0 / 60.0)).is_empty(),
			WaveRules.toll_problem(_tolled(2, 180.0 / 60.0)))
	# By the strokes themselves: from one toll's last to the next one's first, in those shortest waves.
	var last: int = 0
	var least: int = 100000
	for at_tick: int in 540 * 6:
		var stroke: int = WaveRules.stroke_at(at_tick, _tolled(6, 9.0))
		if stroke == 1 and at_tick > 0:
			least = mini(least, at_tick - last)
		if stroke > 0:
			last = at_tick
	_check("toll problem: in the shortest waves for six, two tolls are 180 ticks apart, twice the gap of their strokes", least == 180, str(least))
	# The board holds eight strokes (code review of story 2.8): eight tolled waves are good, and nine are named.
	_check("toll problem: none for eight waves of 120 s", WaveRules.toll_problem(_tolled(8, 120.0)).is_empty(), WaveRules.toll_problem(_tolled(8, 120.0)))
	_check("toll problem: none for one wave of one tick", WaveRules.toll_problem(_tolled(1, 1.0 / 60.0)).is_empty(),
			WaveRules.toll_problem(_tolled(1, 1.0 / 60.0)))
	# Each bad def, and the words its problem ends with: named for what it is.
	var bad: Dictionary[String, Array] = {
		"-1 tolled waves": [_tolled(-1, 10.0), "-1 tolled waves (0 or more)"],
		"a wave of 0 s": [_tolled(6, 0.0), "of waves 0.0 s long (a tick or longer)"],
		"a wave of a negative length": [_tolled(6, -10.0), "of waves -10.0 s long (a tick or longer)"],
		"a wave under half a tick long": [_tolled(1, 0.005), "of waves 0.005 s long (a tick or longer)"],
		"a wave of endless length": [_tolled(6, INF), "not a finite number"],
		"a wave that is not a number": [_tolled(6, NAN), "not a finite number"],
		"nine waves of 120 s": [_tolled(9, 120.0), "9 tolled waves (the board holds 8 strokes)"],
		"six waves of 539 ticks": [_tolled(6, 539.0 / 60.0), "the tolls run into one another"],
		"six waves of 7.5 s": [_tolled(6, 7.5), "the tolls run into one another"],
		"two waves of 1.5 s": [_tolled(2, 1.5), "the tolls run into one another"],
	}
	for label: String in bad:
		var def: NightDef = bad[label][0]
		var problem: String = WaveRules.toll_problem(def)
		_check("toll problem: %s is one, and says which" % label, problem.begins_with("test_night: ")
				and problem.ends_with(bad[label][1] as String), problem)
		# Such a def rings nothing and has no tally, whenever it is asked.
		var rung: int = 0
		for at_tick: int in [0, 1, 90, 450, 451, 540, 600, 690, 3600]:
			rung += absi(WaveRules.stroke_at(at_tick, def)) + absi(WaveRules.tallies_at(at_tick, def))
		_check("toll problem: %s: no stroke and no tally on any tick" % label, rung == 0, str(rung))
	# A def that tolls nothing is asked for a stroke and its tallies like any other: a bare def's wave is 0
	# ticks long, and nothing is divided by it. (A division by 0 gives 0 here too, and an engine error: so the
	# window lets none by.)
	var bare: NightDef = _def_with(StartState.new())
	_expect_begin()
	_check("toll problem: a bare def, whose wave is 0 s long, gives no stroke and no tally", WaveRules.stroke_at(0, bare) == 0
			and WaveRules.stroke_at(90, bare) == 0 and WaveRules.tallies_at(0, bare) == 0 and WaveRules.tallies_at(5000, bare) == 0)
	_expect_end("toll problem: a bare def, whose wave is 0 s long, is not divided by", [])
