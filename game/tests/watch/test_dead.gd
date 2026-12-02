## The dead in their warning phase (story 2.2 AC 1, 2; D3, D7, D10, D11): a StartState entry starts
## a warning on its tick, with its cry; the warning holds a slot for its whole length and ends on
## tick T + N; nothing arrives. Spec values are written out: a Grappler's warning lasts 6 s (360
## ticks), a Diver's 8 s (480), a nest's 40 s (2400) (GDD Game Mechanics 1, warnings); whispers
## below at a rail, shrieks above over a deck, sobs inside in a pier (FR13).
extends WatchTest

const BELOW: int = NightTypes.Level.BELOW
const ABOVE: int = NightTypes.Level.ABOVE
const INSIDE: int = NightTypes.Level.INSIDE
const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const STARTED: NightEvent.Kind = NightEvent.Kind.WARNING_STARTED
const CRY: NightEvent.Kind = NightEvent.Kind.CRY_STARTED
const ENDED: NightEvent.Kind = NightEvent.Kind.WARNING_ENDED


func _night(entries: Array[WarningStart], sections: int = 6, night_seed: int = 1) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start, sections), night_seed)


## The events of each tick from the sim's next tick on, for `ticks` ticks: tick -> its events.
func _by_tick(sim: NightSim, ticks: int) -> Dictionary[int, Array]:
	var out: Dictionary[int, Array] = {}
	for i: int in ticks:
		var tick: int = sim.tick
		var events: Array[NightEvent] = sim.advance()
		if not events.is_empty():
			out[tick] = events
	return out


## The dead's facts on `event`, as one line.
func _facts(event: NightEvent) -> String:
	return "id %d kind %d level %d s%d side %d along %.2f slot %d sound '%s'" % [event.dead_id, event.dead_kind,
			event.level, event.section, event.side, event.along, event.slot, event.sound]


func _is(event: NightEvent, kind: NightEvent.Kind, dead_id: int, dead_kind: int, level: int, section: int,
		side: NightTypes.Side, along: float, slot: int, sound: StringName) -> bool:
	return event.kind == kind and event.dead_id == dead_id and event.dead_kind == dead_kind and event.level == level \
			and event.section == section and event.side == side and is_equal_approx(event.along, along) \
			and event.slot == slot and event.sound == sound


func _test_the_shared_enums() -> void:
	# D7: three kinds of the dead in this story; two piers; D14: the one cue class these rows use.
	_check("dead: DeadKind is GRAPPLER, DIVER, NEST", NightTypes.DeadKind.keys() == ["GRAPPLER", "DIVER", "NEST"],
			str(NightTypes.DeadKind.keys()))
	_check("dead: Pier is FAR, TOWN", NightTypes.Pier.keys() == ["FAR", "TOWN"], str(NightTypes.Pier.keys()))
	_check("dead: Cue has POINTER", NightTypes.Cue.keys() == ["POINTER"], str(NightTypes.Cue.keys()))
	_check("dead: the kinds' ids are grappler, diver, nest",
			NightTypes.dead_kind_id(NightTypes.DeadKind.GRAPPLER) == &"grappler"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.DIVER) == &"diver"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.NEST) == &"nest")


func _test_one_kind_per_level() -> void:
	# AC 2 (FR13): the level is the kind's own and is never given; the sound is the level's own.
	_check("dead: a Grappler is below", DeadRules.level_of(NightTypes.DeadKind.GRAPPLER) == NightTypes.Level.BELOW)
	_check("dead: a Diver is above", DeadRules.level_of(NightTypes.DeadKind.DIVER) == NightTypes.Level.ABOVE)
	_check("dead: a nest is inside", DeadRules.level_of(NightTypes.DeadKind.NEST) == NightTypes.Level.INSIDE)
	_check("dead: below's cry is cry_below", DeadRules.cry_sound(NightTypes.Level.BELOW) == &"cry_below")
	_check("dead: above's cry is cry_above", DeadRules.cry_sound(NightTypes.Level.ABOVE) == &"cry_above")
	_check("dead: inside's cry is cry_inside", DeadRules.cry_sound(NightTypes.Level.INSIDE) == &"cry_inside")
	# GDD Game Mechanics 1: 6 s, 8 s and 40 s, at 60 ticks a second.
	var ticks: NightTicks = NightTicks.new()
	_check("dead: the warnings last 360, 480 and 2400 ticks",
			DeadRules.warning_ticks(NightTypes.DeadKind.GRAPPLER, ticks) == 360
			and DeadRules.warning_ticks(NightTypes.DeadKind.DIVER, ticks) == 480
			and DeadRules.warning_ticks(NightTypes.DeadKind.NEST, ticks) == 2400,
			"%d %d %d" % [ticks.grappler_warning, ticks.diver_warning, ticks.nest_warning])
	# No entry can ask for a kind at another level: an entry has no level, and whatever else it
	# holds, each kind's warning and cry carry its own level and its level's sound.
	var wanted: Dictionary[NightTypes.DeadKind, Array] = {
		NightTypes.DeadKind.GRAPPLER: [BELOW, &"cry_below"],
		NightTypes.DeadKind.DIVER: [ABOVE, &"cry_above"],
		NightTypes.DeadKind.NEST: [INSIDE, &"cry_inside"],
	}
	_check("dead: every DeadKind is covered here", wanted.size() == NightTypes.DeadKind.size())
	# A kind added later must not fall into another kind's arm unseen (story 2.4 adds one): every
	# kind has an id of its own, and the three of today have the ids the trace prints.
	var ids: Dictionary[StringName, bool] = {}
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		ids[NightTypes.dead_kind_id(kind)] = true
	_check("dead: every kind has an id of its own", ids.size() == NightTypes.DeadKind.size(), str(ids.keys()))
	_check("dead: the ids are grappler, diver and nest", NightTypes.dead_kind_id(NightTypes.DeadKind.GRAPPLER) == &"grappler"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.DIVER) == &"diver"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.NEST) == &"nest")
	for kind: NightTypes.DeadKind in wanted:
		for section: int in [1, 4]:
			for side: NightTypes.Side in [LEFT, RIGHT]:
				for pier: NightTypes.Pier in [FAR, TOWN]:
					var entry: WarningStart = WarningStart.new()
					entry.kind = kind
					entry.section = section
					entry.side = side
					entry.pier = pier
					entry.tick = 3
					var sim: NightSim = _night([entry])
					var events: Array = _by_tick(sim, 10).get(3, [])
					var ok: bool = events.size() == 2 and _faults.total() == 0
					for event: NightEvent in events:
						ok = ok and event.level == wanted[kind][0] and event.dead_kind == kind
					ok = ok and events.size() == 2 and (events[1] as NightEvent).sound == wanted[kind][1]
					if not ok:
						_check("dead: %s with section %d, side %d, pier %d keeps its level and sound"
								% [NightTypes.DeadKind.find_key(kind), section, side, pier], false, str(_faults.codes()))
						return
	_check("dead: every kind keeps its own level and its level's sound, whatever else its entry holds", true)


func _test_a_grappler_warns() -> void:
	# AC 1: section 3, the right rail (right, because left is the field's default), due on tick 30.
	for sections: int in [6, 4]:
		var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 30)], sections)
		var early: Dictionary[int, Array] = _by_tick(sim, 30)
		_check("grappler, %d sections: before tick 30 only NIGHT_STARTED, and no dead" % sections, early.size() == 1
				and early.has(0) and _kinds(early[0]) == [NightEvent.Kind.NIGHT_STARTED] and sim.dead.is_empty(), str(early.keys()))
		_check("grappler, %d sections: until then its entry waits among the warnings to start" % sections,
				sim.pending_warnings.size() == 1 and sim.pending_warnings[0].tick == 30)
		var events: Array[NightEvent] = sim.advance()
		_check("grappler, %d sections: once started, no entry is left to start" % sections, sim.pending_warnings.is_empty(),
				str(sim.pending_warnings.size()))
		_check("grappler, %d sections: on tick 30 WARNING_STARTED then CRY_STARTED, nothing else" % sections,
				_kinds(events) == [STARTED, CRY], str(_kinds(events)))
		if _kinds(events) != [STARTED, CRY]:
			continue
		# Section 3's middle is 12.5 m from the far pier on both spans.
		_check("grappler, %d sections: WARNING_STARTED: dead 1, grappler, below, s3 right, along 12.5, no slot, no sound" % sections,
				_is(events[0], STARTED, 1, NightTypes.DeadKind.GRAPPLER, BELOW, 3, RIGHT, 12.5, 0, &""), _facts(events[0]))
		_check("grappler, %d sections: CRY_STARTED: the same, with slot 1 and cry_below" % sections,
				_is(events[1], CRY, 1, NightTypes.DeadKind.GRAPPLER, BELOW, 3, RIGHT, 12.5, 1, &"cry_below"), _facts(events[1]))
		_check("grappler, %d sections: both at t 0.5" % sections, events[0].t == 0.5 and events[1].t == 0.5)
		# The DeadState: the warning phase only (AC 1).
		var dead: DeadState = sim.dead[0] if sim.dead.size() == 1 else null
		_check("grappler, %d sections: one of the dead, in its warning phase, with its place and slot" % sections,
				dead != null and dead.id == 1 and dead.kind == NightTypes.DeadKind.GRAPPLER
				and dead.phase == DeadState.Phase.WARNING and dead.section == 3 and dead.side == RIGHT and dead.pier == FAR
				and dead.slot == 1 and dead.began == 30 and dead.ticks_left == 360)
		_check("grappler, %d sections: only the warning phase exists" % sections, DeadState.Phase.keys() == ["WARNING"])
		_check("grappler, %d sections: dead_by_id(1) is it, and (2) is nobody" % sections, sim.dead_by_id(1) == dead
				and dead != null and sim.dead_by_id(2) == null and sim.dead_by_id(0) == null)
		# GDD: 6 s. Begun on tick 30, it ends on tick 390 exactly (AD-33), not on 389.
		var later: Dictionary[int, Array] = _by_tick(sim, 359)
		_check("grappler, %d sections: nothing from tick 31 to 389, the slot held throughout" % sections, later.is_empty()
				and sim.tick == 390 and sim.voices.holder(1) == 1 and sim.dead.size() == 1, str(later.keys()))
		events = sim.advance()
		_check("grappler, %d sections: WARNING_ENDED on tick 390: dead 1, s3 right, along 12.5, slot 1, no sound" % sections,
				events.size() == 1 and _is(events[0], ENDED, 1, NightTypes.DeadKind.GRAPPLER, BELOW, 3, RIGHT, 12.5, 1, &"")
				and events[0].t == 6.5, _facts(events[0]) if events.size() == 1 else str(_kinds(events)))
		# Nothing arrives when the warning ends (epic 3).
		_check("grappler, %d sections: the dead is gone and the slot is free" % sections, sim.dead.is_empty()
				and sim.dead_by_id(1) == null and sim.voices.holder(1) == 0)
		_check("grappler, %d sections: 600 more ticks emit nothing" % sections, _advance(sim, 600).is_empty())
		_check("grappler, %d sections: no fault" % sections, _faults.total() == 0, str(_faults.codes()))


func _test_a_diver_warns() -> void:
	# Over section 4's deck (its middle: along 17.5), due on tick 10. GDD: 8 s, so it ends on 490.
	var sim: NightSim = _night([WarningStart.diver(4, 10)])
	var events: Dictionary[int, Array] = _by_tick(sim, 1200)
	_check("diver: events on ticks 0, 10 and 490 only", events.keys() == [0, 10, 490], str(events.keys()))
	if events.keys() != [0, 10, 490]:
		return
	_check("diver: WARNING_STARTED: dead 1, diver, above, s4, side left, along 17.5", events[10].size() == 2
			and _is(events[10][0], STARTED, 1, NightTypes.DeadKind.DIVER, ABOVE, 4, LEFT, 17.5, 0, &""), _facts(events[10][0]))
	_check("diver: CRY_STARTED: slot 1, cry_above", events[10].size() == 2
			and _is(events[10][1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 4, LEFT, 17.5, 1, &"cry_above"),
			_facts(events[10][1]) if events[10].size() == 2 else "")
	_check("diver: WARNING_ENDED 480 ticks after it began", events[490].size() == 1
			and _is(events[490][0], ENDED, 1, NightTypes.DeadKind.DIVER, ABOVE, 4, LEFT, 17.5, 1, &""), _facts(events[490][0]))
	_check("diver: no fault", _faults.total() == 0, str(_faults.codes()))


func _test_a_nest_warns() -> void:
	# In a pier: section 0; along 0.0 for the far pier and the span's length for the town pier (30 m
	# on six sections, 20 m on four). GDD: 40 s, so one begun on tick 20 ends on 2420.
	var cases: Array[Array] = [[FAR, 6, 0.0], [TOWN, 6, 30.0], [FAR, 4, 0.0], [TOWN, 4, 20.0]]
	for case: Array in cases:
		var label: String = "nest, %s pier, %d sections" % ["far" if case[0] == FAR else "town", case[1]]
		var sim: NightSim = _night([WarningStart.nest(case[0], 20)], case[1])
		var events: Dictionary[int, Array] = _by_tick(sim, 3100)
		_check("%s: events on ticks 0, 20 and 2420 only" % label, events.keys() == [0, 20, 2420], str(events.keys()))
		if events.keys() != [0, 20, 2420] or events[20].size() != 2 or events[2420].size() != 1:
			continue
		_check("%s: WARNING_STARTED: dead 1, nest, inside, section 0, along %.1f" % [label, case[2]],
				_is(events[20][0], STARTED, 1, NightTypes.DeadKind.NEST, INSIDE, 0, LEFT, case[2], 0, &""), _facts(events[20][0]))
		_check("%s: CRY_STARTED: slot 1, cry_inside" % label,
				_is(events[20][1], CRY, 1, NightTypes.DeadKind.NEST, INSIDE, 0, LEFT, case[2], 1, &"cry_inside"),
				_facts(events[20][1]))
		_check("%s: WARNING_ENDED 2400 ticks after it began" % label,
				_is(events[2420][0], ENDED, 1, NightTypes.DeadKind.NEST, INSIDE, 0, LEFT, case[2], 1, &""), _facts(events[2420][0]))
		_check("%s: no fault" % label, _faults.total() == 0, str(_faults.codes()))


func _test_unused_fields_are_ignored() -> void:
	# D7: a field its kind does not use is ignored, whatever it holds, and is never a fault; the
	# DeadState stores it at rest, so the events' "section 0" and "side left" hold for an entry
	# built by hand too.
	var diver: WarningStart = WarningStart.new()
	diver.kind = NightTypes.DeadKind.DIVER
	diver.section = 2
	diver.side = RIGHT
	diver.pier = TOWN
	diver.tick = 5
	var sim: NightSim = _night([diver])
	var events: Array = _by_tick(sim, 10).get(5, [])
	_check("unused: a Diver built by hand with a side and a pier still shrieks above over its section, side left",
			events.size() == 2 and _is(events[0], STARTED, 1, NightTypes.DeadKind.DIVER, ABOVE, 2, LEFT, 7.5, 0, &"")
			and _is(events[1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 2, LEFT, 7.5, 1, &"cry_above")
			and _faults.total() == 0, "%s %s" % [events.size(), _faults.codes()])
	_check("unused: its DeadState holds side left and the far pier", sim.dead.size() == 1 and sim.dead[0].side == LEFT
			and sim.dead[0].pier == FAR and sim.dead[0].section == 2)
	var nest: WarningStart = WarningStart.new()
	nest.kind = NightTypes.DeadKind.NEST
	nest.section = 99
	nest.side = RIGHT
	nest.pier = TOWN
	nest.tick = 5
	sim = _night([nest])
	events = _by_tick(sim, 10).get(5, [])
	_check("unused: a nest built by hand with section 99 and a side is no fault; its events carry section 0, side left",
			events.size() == 2 and _is(events[0], STARTED, 1, NightTypes.DeadKind.NEST, INSIDE, 0, LEFT, 30.0, 0, &"")
			and _is(events[1], CRY, 1, NightTypes.DeadKind.NEST, INSIDE, 0, LEFT, 30.0, 1, &"cry_inside")
			and _faults.total() == 0, "%s %s" % [events.size(), _faults.codes()])
	_check("unused: its DeadState holds section 0, side left and the town pier", sim.dead.size() == 1
			and sim.dead[0].section == 0 and sim.dead[0].side == LEFT and sim.dead[0].pier == TOWN)
	var grappler: WarningStart = WarningStart.new()
	grappler.kind = NightTypes.DeadKind.GRAPPLER
	grappler.section = 6
	grappler.side = RIGHT
	grappler.pier = TOWN
	grappler.tick = 5
	sim = _night([grappler])
	events = _by_tick(sim, 10).get(5, [])
	# The last section is allowed here ("every section but the last" is a rule for later stories).
	_check("unused: a Grappler built by hand with a pier whispers below at its rail (section 6, right, along 27.5)",
			events.size() == 2 and _is(events[0], STARTED, 1, NightTypes.DeadKind.GRAPPLER, BELOW, 6, RIGHT, 27.5, 0, &"")
			and _faults.total() == 0 and sim.dead[0].pier == FAR, "%s %s" % [events.size(), _faults.codes()])
	# Whatever it holds: a value that is no Side or no Pier at all, in a field the kind does not
	# use, is still no fault.
	var odd_diver: WarningStart = WarningStart.diver(2, 5)
	odd_diver.side = 5 as NightTypes.Side
	odd_diver.pier = 7 as NightTypes.Pier
	var odd_nest: WarningStart = WarningStart.nest(TOWN, 5)
	odd_nest.side = -2 as NightTypes.Side
	odd_nest.section = -3
	var odd_grappler: WarningStart = WarningStart.grappler(4, RIGHT, 5)
	odd_grappler.pier = 9 as NightTypes.Pier
	sim = _night([odd_diver, odd_nest, odd_grappler])
	events = _by_tick(sim, 10).get(5, [])
	_check("unused: a Diver with a side and a pier that are no values, a nest with such a side, a Grappler with such a pier: no fault, all three start",
			_faults.total() == 0 and events.size() == 6 and sim.dead.size() == 3, "%s %d" % [_faults.codes(), events.size()])
	if sim.dead.size() == 3:
		_check("unused: and each is stored at rest", sim.dead[0].side == LEFT and sim.dead[0].pier == FAR
				and sim.dead[1].side == LEFT and sim.dead[1].section == 0 and sim.dead[1].pier == TOWN
				and sim.dead[2].pier == FAR and sim.dead[2].side == RIGHT and sim.dead[2].section == 4)
	# The makers leave the unused fields at rest.
	var made: WarningStart = WarningStart.nest(TOWN, 7)
	_check("unused: WarningStart.nest() sets the kind, the pier and the tick", made.kind == NightTypes.DeadKind.NEST
			and made.pier == TOWN and made.tick == 7 and made.section == 0 and made.side == LEFT)
	made = WarningStart.diver(4, 8)
	_check("unused: WarningStart.diver() sets the kind, the section and the tick", made.kind == NightTypes.DeadKind.DIVER
			and made.section == 4 and made.tick == 8 and made.side == LEFT and made.pier == FAR)
	made = WarningStart.grappler(2, RIGHT, 9)
	_check("unused: WarningStart.grappler() sets the kind, the section, the side and the tick",
			made.kind == NightTypes.DeadKind.GRAPPLER and made.section == 2 and made.side == RIGHT and made.tick == 9
			and made.pier == FAR)


func _test_two_on_one_tick() -> void:
	# D10: entries due on one tick start in list order: ids 1 and 2, slots 1 and 2.
	var sim: NightSim = _night([WarningStart.diver(2, 40), WarningStart.grappler(5, RIGHT, 40)])
	var events: Array = _by_tick(sim, 41).get(40, [])
	var kinds: Array[NightEvent.Kind] = []
	for event: NightEvent in events:
		kinds.append(event.kind)
	_check("two: on their tick, WARNING_STARTED, CRY_STARTED, WARNING_STARTED, CRY_STARTED",
			kinds == [STARTED, CRY, STARTED, CRY], str(kinds))
	if events.size() == 4:
		_check("two: the first in the list is dead 1 in slot 1 (the Diver)",
				_is(events[1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 2, LEFT, 7.5, 1, &"cry_above"), _facts(events[1]))
		_check("two: the second is dead 2 in slot 2 (the Grappler)",
				_is(events[3], CRY, 2, NightTypes.DeadKind.GRAPPLER, BELOW, 5, RIGHT, 22.5, 2, &"cry_below"), _facts(events[3]))
	_check("two: neither is left among the warnings to start", sim.pending_warnings.is_empty())
	_check("two: both are among the dead, each by its id", sim.dead.size() == 2 and sim.dead_by_id(1) != null
			and sim.dead_by_id(1).kind == NightTypes.DeadKind.DIVER and sim.dead_by_id(2) != null
			and sim.dead_by_id(2).kind == NightTypes.DeadKind.GRAPPLER)
	# An entry due on tick 0 starts after NIGHT_STARTED (step 5).
	sim = _night([WarningStart.grappler(1, LEFT, 0)])
	_check("two: an entry due on tick 0 starts after NIGHT_STARTED",
			_kinds(sim.advance()) == [NightEvent.Kind.NIGHT_STARTED, STARTED, CRY])


func _test_ids_are_never_reused() -> void:
	# D10: ids count from 1 and are never reused, also after the first of the dead is gone.
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.grappler(2, LEFT, 400)])
	var first: Array[NightEvent] = sim.advance()
	_check("ids: with the first started, the second still waits to start", first.size() == 3
			and sim.pending_warnings.size() == 1 and sim.pending_warnings[0].tick == 400 and sim.pending_warnings[0].section == 2)
	var events: Dictionary[int, Array] = _by_tick(sim, 799)
	_check("ids: the first ends on 360, the second starts on 400 and ends on 760", events.keys() == [360, 400, 760],
			str(events.keys()))
	if events.keys() == [360, 400, 760]:
		_check("ids: the second is dead 2, in slot 1 again", (events[400][1] as NightEvent).dead_id == 2
				and (events[400][1] as NightEvent).slot == 1 and (events[760][0] as NightEvent).dead_id == 2)
	_check("ids: the next id after two of the dead is 3", sim.next_dead_id == 3, str(sim.next_dead_id))


func _test_bad_entries() -> void:
	# D7: each bad entry alone is one dead.bad_start and is dropped; the good entry beside it starts.
	var bad_kind: WarningStart = WarningStart.grappler(2, LEFT, 5)
	bad_kind.kind = 7 as NightTypes.DeadKind
	var negative_kind: WarningStart = WarningStart.grappler(2, LEFT, 5)
	negative_kind.kind = -1 as NightTypes.DeadKind
	var bad_side: WarningStart = WarningStart.grappler(2, LEFT, 5)
	bad_side.side = 5 as NightTypes.Side
	var bad_pier: WarningStart = WarningStart.nest(FAR, 5)
	bad_pier.pier = 3 as NightTypes.Pier
	var cases: Dictionary[String, Array] = {
		"a null entry": [null, 6],
		"a kind that is not a DeadKind": [bad_kind, 6],
		"a negative kind": [negative_kind, 6],
		"a Grappler at section 0": [WarningStart.grappler(0, LEFT, 5), 6],
		"a Grappler at section 7 of 6": [WarningStart.grappler(7, LEFT, 5), 6],
		"a Grappler at section 5 of 4": [WarningStart.grappler(5, LEFT, 5), 4],
		"a Diver at section 0": [WarningStart.diver(0, 5), 6],
		"a Diver at section 7 of 6": [WarningStart.diver(7, 5), 6],
		"a Grappler with a side that is not a Side": [bad_side, 6],
		"a nest with a pier that is not a Pier": [bad_pier, 6],
		"a Grappler due before tick 0": [WarningStart.grappler(2, LEFT, -1), 6],
		"a Diver due before tick 0": [WarningStart.diver(2, -1), 6],
		"a nest due before tick 0": [WarningStart.nest(FAR, -1), 6],
	}
	for label: String in cases:
		var entries: Array[WarningStart] = [cases[label][0], WarningStart.diver(3, 5)]
		_expect_begin()
		var sim: NightSim = _night(entries, cases[label][1])
		_expect_end("bad: %s is dead.bad_start" % label, [["ERROR", "dead.bad_start", 1]])
		var events: Dictionary[int, Array] = _by_tick(sim, 3000)
		_check("bad: %s: reported once, and nothing else" % label, _faults.count(&"dead.bad_start") == 1
				and _faults.total() == 1, str(_faults.codes()))
		_check("bad: %s: the good entry beside it still starts, as dead 1, and nothing else ever does" % label,
				events.keys() == [0, 5, 485] and (events[5] as Array).size() == 2
				and _is(events[5][1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 3, LEFT, 12.5, 1, &"cry_above"), str(events.keys()))
	# The edges that are good: section 1, the last section, tick 0, each pier.
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(6, 0), WarningStart.nest(FAR, 0),
			WarningStart.nest(TOWN, 0)])
	_check("bad: section 1, the last section, tick 0 and both piers are good", _faults.total() == 0
			and _kinds(sim.advance()).count(CRY) == 4, str(_faults.codes()))


func _test_same_night_twice_and_the_checksum() -> void:
	var entries: Array[WarningStart] = [WarningStart.grappler(3, RIGHT, 30), WarningStart.nest(TOWN, 50),
			WarningStart.diver(2, 400)]
	var a: NightSim = _night(entries, 6, 7)
	var b: NightSim = _night(entries, 6, 7)
	var events_a: Array[NightEvent] = _advance(a, 1000)
	var events_b: Array[NightEvent] = _advance(b, 1000)
	# NIGHT_STARTED; two starts and two cries (ticks 30, 50); the Grappler's end (390); the Diver's
	# start and cry (400) and its end (880): nine events in 1000 ticks.
	_check("same: the same seed and inputs give the same events (every field) and checksum",
			events_a.map(_event_text) == events_b.map(_event_text) and events_a.size() == 9 and a.checksum() == b.checksum(),
			str(events_a.size()))
	# The checksum: a night with a warning against one without, before it (the entry still to come),
	# during it (one of the dead, a slot held) and after it (the next id).
	var with: NightSim = _night([WarningStart.grappler(3, RIGHT, 30)], 6, 7)
	var without: NightSim = _night([], 6, 7)
	_check("checksum: differs before the warning is due", with.checksum() != without.checksum())
	_advance(with, 100)
	_advance(without, 100)
	_check("checksum: differs during it", with.dead.size() == 1 and with.checksum() != without.checksum())
	_advance(with, 400)
	_advance(without, 400)
	_check("checksum: differs after it", with.dead.is_empty() and with.checksum() != without.checksum())
