## The dead in their warning phase (story 2.2 AC 1, 2; D3, D7, D10, D11): a StartState entry starts
## a warning on its tick, with its cry; the warning holds a slot for its whole length and ends on
## tick T + N; nothing arrives. Spec values are written out: a Grappler's warning lasts 6 s (360
## ticks), a Diver's 8 s (480), a nest's 40 s (2400) (GDD Game Mechanics 1, warnings); whispers
## below at a rail, shrieks above over a deck, sobs inside in a pier (FR13).
##
## Story 2.4 (AC 1 to 4; D1 to D6): each warning's whole score, and the fourth kind. Written out
## from the GDD (Game Mechanics 1, warnings; 60 ticks a second): a cry clip is 4.3 s (258 ticks); a
## Grappler's straining rope starts when its whisper's clip ends (258 ticks in) and is a SOUNDED
## event, not a cry; a Diver's second shriek starts 3.7 s in (222); a nest's seven sobs start 0,
## 456, 872, 1249, 1586, 1884 and 2142 ticks in (gaps of 198, 158, 119, 79, 40 and 0 ticks between
## clips: 3.3 s closing to none); the one who keeps coming back sings the tune from a rail, below,
## then the rope, in a Grappler's 6 s.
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
const SOUNDED: NightEvent.Kind = NightEvent.Kind.SOUNDED
const GRAPPLER: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
const DIVER: NightTypes.DeadKind = NightTypes.DeadKind.DIVER
const NEST: NightTypes.DeadKind = NightTypes.DeadKind.NEST
const RETURNER: NightTypes.DeadKind = NightTypes.DeadKind.RETURNER
## GDD Game Mechanics 1, written out (story 2.4 D2): what each kind's warning sounds after its first
## cry, as [ticks after the start, sound id].
const SCORES: Dictionary[int, Array] = {
	NightTypes.DeadKind.GRAPPLER: [[258, &"rope_strained"]],
	NightTypes.DeadKind.DIVER: [[222, &"cry_above"]],
	NightTypes.DeadKind.NEST: [[456, &"cry_inside"], [872, &"cry_inside"], [1249, &"cry_inside"], [1586, &"cry_inside"],
			[1884, &"cry_inside"], [2142, &"cry_inside"]],
	NightTypes.DeadKind.RETURNER: [[258, &"rope_strained"]],
}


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
	# D7: three kinds of the dead in story 2.2, and the one who keeps coming back since story 2.4
	# (D1); two piers; D14: the one cue class these rows use.
	_check("dead: DeadKind is GRAPPLER, DIVER, NEST, RETURNER",
			NightTypes.DeadKind.keys() == ["GRAPPLER", "DIVER", "NEST", "RETURNER"], str(NightTypes.DeadKind.keys()))
	_check("dead: Pier is FAR, TOWN", NightTypes.Pier.keys() == ["FAR", "TOWN"], str(NightTypes.Pier.keys()))
	# Story 2.5 D8: the wind's row brought the class "the event itself, seen where light falls".
	# Story 2.6 D11: the ally's lines brought the class "shown in every cue mode".
	# Story 2.7 D7, D8: the last two classes of the architecture's table, its answers, the lesson's states.
	_check("dead: Cue has POINTER, PHYSICAL, ALWAYS, PHYSICAL_GLOW and EVERYWHERE_ONLY",
			NightTypes.Cue.keys() == ["POINTER", "PHYSICAL", "ALWAYS", "PHYSICAL_GLOW", "EVERYWHERE_ONLY"], str(NightTypes.Cue.keys()))
	_check("dead: CueShow is HIDDEN, SHOWN, SELF_LIT and LessonCue is NONE, HELD, REVEALED",
			NightTypes.CueShow.keys() == ["HIDDEN", "SHOWN", "SELF_LIT"] and NightTypes.LessonCue.keys() == ["NONE", "HELD", "REVEALED"],
			"%s %s" % [NightTypes.CueShow.keys(), NightTypes.LessonCue.keys()])
	_check("dead: the kinds' ids are grappler, diver, nest, returner",
			NightTypes.dead_kind_id(NightTypes.DeadKind.GRAPPLER) == &"grappler"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.DIVER) == &"diver"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.NEST) == &"nest"
			and NightTypes.dead_kind_id(NightTypes.DeadKind.RETURNER) == &"returner")


func _test_one_kind_per_level() -> void:
	# AC 2 (FR13): the level is the kind's own and is never given; the cry's sound is the kind's own
	# (story 2.4 D4: the level below has two voices, a Grappler's whisper and the returner's tune).
	_check("dead: a Grappler is below", DeadRules.level_of(GRAPPLER) == NightTypes.Level.BELOW)
	_check("dead: a Diver is above", DeadRules.level_of(DIVER) == NightTypes.Level.ABOVE)
	_check("dead: a nest is inside", DeadRules.level_of(NEST) == NightTypes.Level.INSIDE)
	_check("dead: the one who keeps coming back is below", DeadRules.level_of(RETURNER) == NightTypes.Level.BELOW)
	_check("dead: a Grappler's cry is cry_below", DeadRules.cry_sound(GRAPPLER) == &"cry_below")
	_check("dead: a Diver's cry is cry_above", DeadRules.cry_sound(DIVER) == &"cry_above")
	_check("dead: a nest's cry is cry_inside", DeadRules.cry_sound(NEST) == &"cry_inside")
	_check("dead: the returner's cry is the tune", DeadRules.cry_sound(RETURNER) == &"tune")
	# GDD Game Mechanics 1: 6 s, 8 s and 40 s, at 60 ticks a second; the returner "behaves as a
	# Grappler" (Game Mechanics 5): 6 s.
	var ticks: NightTicks = NightTicks.new()
	_check("dead: the warnings last 360, 480, 2400 and 360 ticks",
			DeadRules.warning_ticks(GRAPPLER, ticks) == 360 and DeadRules.warning_ticks(DIVER, ticks) == 480
			and DeadRules.warning_ticks(NEST, ticks) == 2400 and DeadRules.warning_ticks(RETURNER, ticks) == 360,
			"%d %d %d %d" % [DeadRules.warning_ticks(GRAPPLER, ticks), DeadRules.warning_ticks(DIVER, ticks),
			DeadRules.warning_ticks(NEST, ticks), DeadRules.warning_ticks(RETURNER, ticks)])
	# D1: the returner's length is the Grappler's own number, not a second one.
	var tuned: NightTicks = NightTicks.new()
	tuned.grappler_warning = 300
	_check("dead: tuning the Grappler's warning moves the returner's with it",
			DeadRules.warning_ticks(RETURNER, tuned) == 300 and DeadRules.warning_ticks(GRAPPLER, tuned) == 300)
	# No entry can ask for a kind at another level: an entry has no level, and whatever else it
	# holds, each kind's warning and cry carry its own level and its level's sound.
	var wanted: Dictionary[NightTypes.DeadKind, Array] = {
		NightTypes.DeadKind.GRAPPLER: [BELOW, &"cry_below"],
		NightTypes.DeadKind.DIVER: [ABOVE, &"cry_above"],
		NightTypes.DeadKind.NEST: [INSIDE, &"cry_inside"],
		NightTypes.DeadKind.RETURNER: [BELOW, &"tune"],
	}
	_check("dead: every DeadKind is covered here", wanted.size() == NightTypes.DeadKind.size())
	# A kind added later must not fall into another kind's arm unseen (story 2.4 added one): every
	# kind has an id of its own, and the four of today have the ids the trace prints.
	var ids: Dictionary[StringName, bool] = {}
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		ids[NightTypes.dead_kind_id(kind)] = true
	_check("dead: every kind has an id of its own, and none is empty", ids.size() == NightTypes.DeadKind.size()
			and not ids.has(&""), str(ids.keys()))
	_check("dead: the ids are grappler, diver, nest and returner", NightTypes.dead_kind_id(GRAPPLER) == &"grappler"
			and NightTypes.dead_kind_id(DIVER) == &"diver" and NightTypes.dead_kind_id(NEST) == &"nest"
			and NightTypes.dead_kind_id(RETURNER) == &"returner")
	# No two kinds share a cry, and every kind's warning has a length and a level (a kind added later
	# with no arm of its own, or a kind whose arm is taken out, would read 0 ticks, no sound or no
	# level: level_of()'s return after its match is -1, which is none of the three levels).
	var cries: Dictionary[StringName, bool] = {}
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		cries[DeadRules.cry_sound(kind)] = true
		_check("dead: %s's level is one of the three levels" % NightTypes.DeadKind.find_key(kind),
				NightTypes.Level.values().has(DeadRules.level_of(kind)), str(DeadRules.level_of(kind)))
		_check("dead: %s's warning has a length and its cry a name" % NightTypes.DeadKind.find_key(kind),
				DeadRules.warning_ticks(kind, ticks) > 0 and DeadRules.cry_sound(kind) != &"")
	_check("dead: every kind has a cry of its own", cries.size() == NightTypes.DeadKind.size(), str(cries.keys()))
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
		_check("grappler, %d sections: a night in which nobody arrives never leaves the warning phase" % sections,
				not sim.def.dead_arrive and not dead.has_body())
		_check("grappler, %d sections: dead_by_id(1) is it, and (2) is nobody" % sections, sim.dead_by_id(1) == dead
				and dead != null and sim.dead_by_id(2) == null and sim.dead_by_id(0) == null)
		# GDD: 6 s. Begun on tick 30, it ends on tick 390 exactly (AD-33), not on 389. Story 2.4 AC 1:
		# its straining rope sounds when the whisper's 4.3 s clip ends, 258 ticks in: tick 288.
		var later: Dictionary[int, Array] = _by_tick(sim, 359)
		_check("grappler, %d sections: from tick 31 to 389 only tick 288 has an event, the slot held throughout" % sections,
				later.keys() == [288] and sim.tick == 390 and sim.voices.holder(1) == 1 and sim.dead.size() == 1,
				str(later.keys()))
		var rope: Array = later.get(288, [])
		_check("grappler, %d sections: SOUNDED on tick 288: rope_strained, dead 1, grappler, below, s3 right, along 12.5, no slot" % sections,
				rope.size() == 1 and _is(rope[0], SOUNDED, 1, GRAPPLER, BELOW, 3, RIGHT, 12.5, 0, &"rope_strained")
				and (rope[0] as NightEvent).t == 4.8, _facts(rope[0]) if rope.size() == 1 else str(rope.size()))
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
	# Story 2.4 AC 2: its second shriek starts 3.7 s in (222 ticks): tick 232, in the same slot.
	var events: Dictionary[int, Array] = _by_tick(sim, 1200)
	_check("diver: events on ticks 0, 10, 232 and 490 only", events.keys() == [0, 10, 232, 490], str(events.keys()))
	if events.keys() != [0, 10, 232, 490]:
		return
	_check("diver: the second shriek on tick 232: CRY_STARTED, the same dead and place, slot 1, cry_above",
			events[232].size() == 1 and _is(events[232][0], CRY, 1, DIVER, ABOVE, 4, LEFT, 17.5, 1, &"cry_above"),
			_facts(events[232][0]))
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
		# Story 2.4 AC 3: seven sobs, starting 0, 456, 872, 1249, 1586, 1884 and 2142 ticks in.
		var events: Dictionary[int, Array] = _by_tick(sim, 3100)
		var want_ticks: Array = [0, 20, 476, 892, 1269, 1606, 1904, 2162, 2420]
		_check("%s: events on ticks 0, 20, 476, 892, 1269, 1606, 1904, 2162 and 2420 only" % label,
				events.keys() == want_ticks, str(events.keys()))
		if events.keys() != want_ticks or events[20].size() != 2 or events[2420].size() != 1:
			continue
		var sobs_ok: bool = true
		for tick: int in [476, 892, 1269, 1606, 1904, 2162]:
			sobs_ok = sobs_ok and events[tick].size() == 1 \
					and _is(events[tick][0], CRY, 1, NEST, INSIDE, 0, LEFT, case[2], 1, &"cry_inside")
		_check("%s: each later sob is one CRY_STARTED: the same dead and place, slot 1, cry_inside" % label, sobs_ok)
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
	# Due 90 ticks apart (story 2.5: no two warnings start closer), on 5, 95 and 185.
	var odd_diver: WarningStart = WarningStart.diver(2, 5)
	odd_diver.side = 5 as NightTypes.Side
	odd_diver.pier = 7 as NightTypes.Pier
	var odd_nest: WarningStart = WarningStart.nest(TOWN, 95)
	odd_nest.side = -2 as NightTypes.Side
	odd_nest.section = -3
	var odd_grappler: WarningStart = WarningStart.grappler(4, RIGHT, 185)
	odd_grappler.pier = 9 as NightTypes.Pier
	sim = _night([odd_diver, odd_nest, odd_grappler])
	var odd_run: Dictionary[int, Array] = _by_tick(sim, 190)
	events = odd_run.get(5, []) + odd_run.get(95, []) + odd_run.get(185, [])
	_check("unused: a Diver with a side and a pier that are no values, a nest with such a side, a Grappler with such a pier: no fault, all three start",
			_faults.total() == 0 and events.size() == 6 and sim.dead.size() == 3 and odd_run.keys() == [0, 5, 95, 185],
			"%s %d %s" % [_faults.codes(), events.size(), odd_run.keys()])
	if sim.dead.size() == 3:
		_check("unused: and each is stored at rest", sim.dead[0].side == LEFT and sim.dead[0].pier == FAR
				and sim.dead[1].side == LEFT and sim.dead[1].section == 0 and sim.dead[1].pier == TOWN
				and sim.dead[2].pier == FAR and sim.dead[2].side == RIGHT and sim.dead[2].section == 4)
	# Story 2.4 D1: the returner uses a section and a side, as a Grappler does; its pier is ignored.
	var odd_returner: WarningStart = WarningStart.returner(4, RIGHT, 5)
	odd_returner.pier = 9 as NightTypes.Pier
	sim = _night([odd_returner])
	events = _by_tick(sim, 10).get(5, [])
	_check("unused: a returner with a pier that is no value sings below at its rail (section 4, right, along 17.5), no fault",
			events.size() == 2 and _is(events[0], STARTED, 1, RETURNER, BELOW, 4, RIGHT, 17.5, 0, &"")
			and _faults.total() == 0 and sim.dead[0].pier == FAR and sim.dead[0].side == RIGHT and sim.dead[0].section == 4,
			"%s %s" % [events.size(), _faults.codes()])
	# The makers leave the unused fields at rest.
	var made: WarningStart = WarningStart.returner(2, RIGHT, 9)
	_check("unused: WarningStart.returner() sets the kind, the section, the side and the tick",
			made.kind == RETURNER and made.section == 2 and made.side == RIGHT and made.tick == 9 and made.pier == FAR
			and not made.first_cry_only)
	made = WarningStart.nest(TOWN, 7)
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
	# D10: entries due on one tick start in list order. Since story 2.5 only one warning starts on a
	# tick: the first in the list starts on 40, as dead 1 in slot 1; the second says it waits
	# (WARNING_HELD) and starts 90 ticks later, on 130, as dead 2 in slot 2.
	var sim: NightSim = _night([WarningStart.diver(2, 40), WarningStart.grappler(5, RIGHT, 40)])
	var run: Dictionary[int, Array] = _by_tick(sim, 131)
	_check("two: events on ticks 0, 40 and 130 only", run.keys() == [0, 40, 130], str(run.keys()))
	var events: Array = run.get(40, [])
	var kinds: Array[NightEvent.Kind] = []
	for event: NightEvent in events:
		kinds.append(event.kind)
	_check("two: on their tick, WARNING_STARTED and CRY_STARTED of the first, then WARNING_HELD of the second",
			kinds == [STARTED, CRY, NightEvent.Kind.WARNING_HELD], str(kinds))
	if events.size() == 3:
		_check("two: the first in the list is dead 1 in slot 1 (the Diver)",
				_is(events[1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 2, LEFT, 7.5, 1, &"cry_above"), _facts(events[1]))
		_check("two: the second is held: a Grappler, below, s5 right, along 22.5, with no id, no slot and no sound",
				_is(events[2], NightEvent.Kind.WARNING_HELD, 0, NightTypes.DeadKind.GRAPPLER, BELOW, 5, RIGHT, 22.5, 0, &""),
				_facts(events[2]))
	events = run.get(130, [])
	_check("two: 90 ticks later the second starts: dead 2 in slot 2 (the Grappler)", events.size() == 2
			and _is(events[0], STARTED, 2, NightTypes.DeadKind.GRAPPLER, BELOW, 5, RIGHT, 22.5, 0, &"")
			and _is(events[1], CRY, 2, NightTypes.DeadKind.GRAPPLER, BELOW, 5, RIGHT, 22.5, 2, &"cry_below"),
			str(events.size()))
	_check("two: neither is left among the warnings not yet due, and none is held any more", sim.pending_warnings.is_empty()
			and sim.waves.held.is_empty())
	_check("two: both are among the dead, each by its id", sim.dead.size() == 2 and sim.dead_by_id(1) != null
			and sim.dead_by_id(1).kind == NightTypes.DeadKind.DIVER and sim.dead_by_id(2) != null
			and sim.dead_by_id(2).kind == NightTypes.DeadKind.GRAPPLER)
	# On the tick it comes due an entry leaves the list of those not yet due, whether it starts or is held.
	sim = _night([WarningStart.diver(2, 40), WarningStart.grappler(5, RIGHT, 40), WarningStart.nest(FAR, 500)])
	_advance(sim, 41)
	_check("two: after their due tick one is among the dead, one is held, and the entry due later still waits its tick",
			sim.dead.size() == 1 and sim.waves.held.size() == 1 and sim.waves.held[0].kind == NightTypes.DeadKind.GRAPPLER
			and sim.pending_warnings.size() == 1 and sim.pending_warnings[0].tick == 500)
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
	# Each Grappler's rope sounds 258 ticks in: ticks 258 and 658.
	_check("ids: the first ends on 360, the second starts on 400 and ends on 760", events.keys() == [258, 360, 400, 658, 760],
			str(events.keys()))
	if events.keys() == [258, 360, 400, 658, 760]:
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
	var bad_returner_side: WarningStart = WarningStart.returner(2, LEFT, 5)
	bad_returner_side.side = 5 as NightTypes.Side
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
		# Story 2.4 D1: the returner's entry is checked as a Grappler's is.
		"a returner at section 0": [WarningStart.returner(0, LEFT, 5), 6],
		"a returner at section 7 of 6": [WarningStart.returner(7, LEFT, 5), 6],
		"a returner at section 5 of 4": [WarningStart.returner(5, LEFT, 5), 4],
		"a returner with a side that is not a Side": [bad_returner_side, 6],
		"a returner due before tick 0": [WarningStart.returner(2, LEFT, -1), 6],
	}
	# Story 2.7 D8: a lesson's cue state that is none, on a kind with a section and on a nest.
	@warning_ignore("int_as_enum_without_match")
	cases["a grappler with a lesson cue that is none"] = [WarningStart.grappler(2, LEFT, 5).with_lesson_cue(3 as NightTypes.LessonCue), 6]
	@warning_ignore("int_as_enum_without_match")
	cases["a nest with a lesson cue that is none"] = [WarningStart.nest(FAR, 5).with_lesson_cue(-1 as NightTypes.LessonCue), 6]
	for label: String in cases:
		var entries: Array[WarningStart] = [cases[label][0], WarningStart.diver(3, 5)]
		_expect_begin()
		var sim: NightSim = _night(entries, cases[label][1])
		_expect_end("bad: %s is dead.bad_start" % label, [["ERROR", "dead.bad_start", 1]])
		var events: Dictionary[int, Array] = _by_tick(sim, 3000)
		_check("bad: %s: reported once, and nothing else" % label, _faults.count(&"dead.bad_start") == 1
				and _faults.total() == 1, str(_faults.codes()))
		# The good Diver: its start on 5, its second shriek on 227, its end on 485.
		_check("bad: %s: the good entry beside it still starts, as dead 1, and nothing else ever does" % label,
				events.keys() == [0, 5, 227, 485] and (events[5] as Array).size() == 2
				and _is(events[5][1], CRY, 1, NightTypes.DeadKind.DIVER, ABOVE, 3, LEFT, 12.5, 1, &"cry_above"), str(events.keys()))
	# The edges that are good: section 1, the last section, tick 0, each pier. All four are due on
	# tick 0; one starts on it and the others 90 ticks apart (story 2.5): 0, 90, 180 and 270.
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(6, 0), WarningStart.nest(FAR, 0),
			WarningStart.nest(TOWN, 0)])
	var first_tick: Array[NightEvent.Kind] = _kinds(sim.advance())
	_check("bad: section 1, the last section, tick 0 and both piers are good: one cries on tick 0, three are held",
			_faults.total() == 0 and first_tick.count(CRY) == 1 and first_tick.count(NightEvent.Kind.WARNING_HELD) == 3,
			str(_faults.codes()))
	_check("bad: and all four have started by tick 270", _kinds(_advance(sim, 269)).count(STARTED) == 2
			and _kinds(_advance(sim, 1)).count(STARTED) == 1 and sim.dead.size() == 4 and _faults.total() == 0, str(sim.dead.size()))
	sim = _night([WarningStart.returner(1, LEFT, 0), WarningStart.returner(6, RIGHT, 0)])
	_check("bad: a returner at section 1 and at the last section, on tick 0, is good: both sing by tick 90", _faults.total() == 0
			and _kinds(sim.advance()).count(CRY) == 1 and _kinds(_advance(sim, 90)).count(CRY) == 1 and sim.dead.size() == 2,
			str(_faults.codes()))


func _test_same_night_twice_and_the_checksum() -> void:
	var entries: Array[WarningStart] = [WarningStart.grappler(3, RIGHT, 30), WarningStart.nest(TOWN, 50),
			WarningStart.diver(2, 400)]
	var a: NightSim = _night(entries, 6, 7)
	var b: NightSim = _night(entries, 6, 7)
	var events_a: Array[NightEvent] = _advance(a, 1000)
	var events_b: Array[NightEvent] = _advance(b, 1000)
	# NIGHT_STARTED; the Grappler's start and cry (30); the nest, due 20 ticks later, held (50) and
	# started with its cry 90 ticks after the Grappler (120); the Grappler's rope (288) and end (390);
	# the Diver's start and cry (400), its second shriek (622) and its end (880); the nest's second
	# and third sobs (576, 992): fourteen events in 1000 ticks.
	_check("same: the same seed and inputs give the same events (every field) and checksum",
			events_a.map(_event_text) == events_b.map(_event_text) and events_a.size() == 14 and a.checksum() == b.checksum(),
			str(events_a.size()))
	_check("same: one of them is the nest's WARNING_HELD", _kinds(events_a).count(NightEvent.Kind.WARNING_HELD) == 1)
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


func _test_the_score_of_each_warning() -> void:
	# Story 2.4 D2, D3: what each kind's warning sounds after its first cry, written out in SCORES.
	var ticks: NightTicks = NightTicks.new()
	_check("score: every DeadKind is covered here", SCORES.size() == NightTypes.DeadKind.size())
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		var label: String = NightTypes.DeadKind.find_key(kind)
		var got: Array[Array] = DeadRules.warning_sounds(kind, ticks)
		_check("score: %s's warning sounds %s after its first cry" % [label, SCORES[kind]], got == SCORES[kind], str(got))
		var inside: bool = true
		var before: int = 0
		for entry: Array in got:
			inside = inside and entry.size() == 2 and entry[0] is int and entry[1] is StringName \
					and entry[0] > before and entry[0] < DeadRules.warning_ticks(kind, ticks)
			before = entry[0]
		_check("score: %s's later sounds are in rising order, after the first tick and before the end" % label, inside, str(got))
	# GDD: a cry clip is 4.3 s; the Diver's second shriek 3.7 s in; seven sobs, the first gap 3.3 s.
	_check("score: the constants are 4.3 s, 3.7 s, 7 sobs and 3.3 s", DeadConstants.CRY_CLIP_S == 4.3
			and DeadConstants.DIVER_SECOND_SHRIEK_S == 3.7 and DeadConstants.NEST_SOB_COUNT == 7
			and DeadConstants.NEST_FIRST_GAP_S == 3.3)
	_check("score: in ticks they are 258, 222 and 198", ticks.cry_clip == 258 and ticks.diver_second_shriek == 222
			and ticks.nest_first_gap == 198, "%d %d %d" % [ticks.cry_clip, ticks.diver_second_shriek, ticks.nest_first_gap])
	# The sim's own copy of a cry clip's length (it cannot name SoundConstants) is the sound side's.
	_check("score: the sim's cry clip length is the sound side's", DeadConstants.CRY_CLIP_S == SoundConstants.CRY_CLIP_S)
	# The rope starts one clip in, and what is left of a Grappler's warning is 102 ticks (1.7 s).
	_check("score: 258 ticks of whisper and 102 of rope are the Grappler's 360", ticks.cry_clip == 258
			and ticks.grappler_warning - ticks.cry_clip == 102 and ticks.grappler_warning == 360,
			"%d %d" % [ticks.cry_clip, ticks.grappler_warning])
	# The nest's gaps between one sob's clip and the next sob: 3.3 s closing by a fifth each time.
	var starts: Array[int] = [0]
	for entry: Array in DeadRules.warning_sounds(NEST, ticks):
		starts.append(entry[0])
	var gaps: Array[int] = []
	for i: int in range(1, starts.size()):
		gaps.append(starts[i] - starts[i - 1] - 258)
	_check("score: a nest has seven sobs with gaps of 198, 158, 119, 79, 40 and 0 ticks", starts.size() == 7
			and gaps == [198, 158, 119, 79, 40, 0], "%s %s" % [starts, gaps])
	_check("score: the seventh sob's clip ends on the warning's last tick (2142 + 258 = 2400)", starts.size() == 7
			and starts[6] + 258 == 2400)
	# The sequence follows the tuned numbers, not literals: a longer clip moves the rope.
	var tuned: NightTicks = NightTicks.new()
	tuned.cry_clip = 200
	tuned.diver_second_shriek = 100
	tuned.nest_first_gap = 50
	_check("score: the rope follows the clip's ticks", DeadRules.warning_sounds(GRAPPLER, tuned) == [[200, &"rope_strained"]]
			and DeadRules.warning_sounds(RETURNER, tuned) == [[200, &"rope_strained"]])
	_check("score: the second shriek follows its own ticks", DeadRules.warning_sounds(DIVER, tuned) == [[100, &"cry_above"]])
	# Gaps of 50, 40, 30, 20, 10 and 0 after clips of 200: 250, 490, 720, 940, 1150, 1350.
	var tuned_sobs: Array[int] = []
	for entry: Array in DeadRules.warning_sounds(NEST, tuned):
		tuned_sobs.append(entry[0])
	_check("score: the sobs follow the clip's and the first gap's ticks", tuned_sobs == [250, 490, 720, 940, 1150, 1350],
			str(tuned_sobs))


func _test_the_returner_warns() -> void:
	# Story 2.4 AC 4: one phrase of the tune from a rail, below, in a cry slot; the rope 258 ticks
	# in; 6 s in all. Section 2's right rail (right, because left is the field's default), due on 30.
	for sections: int in [6, 4]:
		var sim: NightSim = _night([WarningStart.returner(2, RIGHT, 30)], sections)
		var events: Dictionary[int, Array] = _by_tick(sim, 1000)
		_check("returner, %d sections: events on ticks 0, 30, 288 and 390 only" % sections, events.keys() == [0, 30, 288, 390],
				str(events.keys()))
		if events.keys() != [0, 30, 288, 390] or events[30].size() != 2 or events[288].size() != 1 or events[390].size() != 1:
			_check("returner, %d sections: two events on 30, one on 288, one on 390" % sections, false)
			continue
		# Section 2's middle is 7.5 m from the far pier.
		_check("returner, %d sections: WARNING_STARTED: dead 1, returner, below, s2 right, along 7.5" % sections,
				_is(events[30][0], STARTED, 1, RETURNER, BELOW, 2, RIGHT, 7.5, 0, &""), _facts(events[30][0]))
		_check("returner, %d sections: CRY_STARTED: the same, slot 1, the tune" % sections,
				_is(events[30][1], CRY, 1, RETURNER, BELOW, 2, RIGHT, 7.5, 1, &"tune"), _facts(events[30][1]))
		_check("returner, %d sections: SOUNDED on 288: rope_strained from the same rail, no slot" % sections,
				_is(events[288][0], SOUNDED, 1, RETURNER, BELOW, 2, RIGHT, 7.5, 0, &"rope_strained"), _facts(events[288][0]))
		_check("returner, %d sections: WARNING_ENDED on 390, slot 1" % sections,
				_is(events[390][0], ENDED, 1, RETURNER, BELOW, 2, RIGHT, 7.5, 1, &""), _facts(events[390][0]))
		_check("returner, %d sections: no fault, nobody left, the slot free" % sections, _faults.total() == 0
				and sim.dead.is_empty() and sim.voices.holder(1) == 0, str(_faults.codes()))
	# It holds a slot as any cry does (FR21): while it sings, slot 1 is its own.
	var sim: NightSim = _night([WarningStart.returner(2, RIGHT, 30)])
	_advance(sim, 100)
	_check("returner: it is one of the dead, in its warning phase, holding slot 1", sim.dead.size() == 1
			and sim.dead[0].kind == RETURNER and sim.dead[0].section == 2 and sim.dead[0].side == RIGHT
			and sim.dead[0].pier == FAR and sim.dead[0].slot == 1 and sim.voices.holder(1) == 1
			and not sim.dead[0].first_cry_only)


func _test_first_cry_only() -> void:
	# Story 2.4 D6: an entry can ask for a warning as stories 2.2 and 2.3 built it: its full length,
	# its slot, and only its first cry. GDD lengths: 360, 480, 2400 and 360 ticks.
	var cases: Array[Array] = [
		[WarningStart.grappler(3, RIGHT, 30), 360, &"cry_below"],
		[WarningStart.diver(4, 30), 480, &"cry_above"],
		[WarningStart.nest(TOWN, 30), 2400, &"cry_inside"],
		[WarningStart.returner(3, RIGHT, 30), 360, &"tune"],
	]
	_check("first cry only: every DeadKind is covered here", cases.size() == NightTypes.DeadKind.size())
	for case: Array in cases:
		var entry: WarningStart = case[0]
		var label: String = NightTypes.DeadKind.find_key(entry.kind)
		_check("first cry only: %s's maker leaves it off" % label, not entry.first_cry_only)
		var same: WarningStart = entry.with_first_cry_only()
		_check("first cry only: with_first_cry_only() sets it and hands the same entry back", same == entry
				and entry.first_cry_only)
		_check("first cry only: %s: at_rest() keeps it" % label, DeadRules.at_rest(entry).first_cry_only
				and DeadRules.at_rest(entry) != entry)
		var sim: NightSim = _night([entry])
		_check("first cry only: %s: the sim's own entry keeps it" % label, sim.pending_warnings.size() == 1
				and sim.pending_warnings[0].first_cry_only)
		var events: Dictionary[int, Array] = _by_tick(sim, 3000)
		var end: int = 30 + (case[1] as int)
		_check("first cry only: %s: events on ticks 0, 30 and %d only" % [label, end], events.keys() == [0, 30, end],
				str(events.keys()))
		if events.keys() != [0, 30, end]:
			continue
		_check("first cry only: %s: its start and its first cry on 30, its end alone on %d" % [label, end],
				_kinds(events[30]) == [STARTED, CRY] and (events[30][1] as NightEvent).sound == case[2]
				and (events[30][1] as NightEvent).slot == 1 and _kinds(events[end]) == [ENDED], str(_kinds(events[30])))
		_check("first cry only: %s: no fault" % label, _faults.total() == 0, str(_faults.codes()))
	# The DeadState keeps it; one placed without it does not have it, and at_rest() does not add it.
	# Two Divers, due on 0 and 90 (story 2.5: no two warnings start closer).
	var sim: NightSim = _night([WarningStart.diver(2, 0).with_first_cry_only(), WarningStart.diver(3, 90)])
	_advance(sim, 91)
	_check("first cry only: the dead keep it, each its own", sim.dead.size() == 2 and sim.dead[0].first_cry_only
			and not sim.dead[1].first_cry_only)
	_check("first cry only: at_rest() of a plain entry leaves it off", not DeadRules.at_rest(WarningStart.diver(3, 0)).first_cry_only)
	# Side by side: the one with it stays silent on 222, where its second shriek would be; the plain
	# one shrieks again 222 ticks after its own start, on 312.
	var later: Dictionary[int, Array] = _by_tick(sim, 300)
	_check("first cry only: of two Divers, only the plain one shrieks again, on tick 312",
			later.keys() == [312] and later[312].size() == 1 and (later[312][0] as NightEvent).dead_id == 2
			and (later[312][0] as NightEvent).kind == CRY, str(later.keys()))
	# A warning that had to wait keeps what it asked for (story 2.5: the whole entry is held): a Diver
	# due on 10 behind a Grappler on 0 starts on 90 and never shrieks again (312 would be its second).
	sim = _night([WarningStart.grappler(2, LEFT, 0), WarningStart.diver(3, 10).with_first_cry_only()])
	later = _by_tick(sim, 600)
	# The Grappler's rope on 258 and end on 360; the Diver's end on 570.
	_check("first cry only: a held warning that asked for it still sounds its first cry only",
			later.keys() == [0, 10, 90, 258, 360, 570], str(later.keys()))


func _test_the_order_within_a_tick() -> void:
	# Story 2.4 D2: step 6 goes through the dead once, in the order they started: each one's sound of
	# this tick, or its end. A Grappler due on 0 ends on 360, the tick the rope of one due on 102
	# sounds (102 + 258).
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.grappler(2, RIGHT, 102)])
	var events: Array = _by_tick(sim, 400).get(360, [])
	_check("order: the first's end, then the second's rope, on tick 360", events.size() == 2
			and (events[0] as NightEvent).kind == ENDED and (events[0] as NightEvent).dead_id == 1
			and (events[1] as NightEvent).kind == SOUNDED and (events[1] as NightEvent).dead_id == 2,
			str(_kinds(_events_of(events))))
	# The other way round: a nest due on 0 sobs again on 456, the tick a Grappler due on 96 ends.
	sim = _night([WarningStart.nest(FAR, 0), WarningStart.grappler(2, RIGHT, 96)])
	events = _by_tick(sim, 500).get(456, [])
	_check("order: the first's sob, then the second's end, on tick 456", events.size() == 2
			and (events[0] as NightEvent).kind == CRY and (events[0] as NightEvent).dead_id == 1
			and (events[0] as NightEvent).slot == 1 and (events[1] as NightEvent).kind == ENDED
			and (events[1] as NightEvent).dead_id == 2, str(_kinds(_events_of(events))))
	# A warning due on the tick another's later sound comes: the start (step 5) is first.
	sim = _night([WarningStart.diver(1, 0), WarningStart.grappler(2, RIGHT, 222)])
	events = _by_tick(sim, 300).get(222, [])
	_check("order: a start (step 5) comes before another's later cry (step 6) on one tick",
			_kinds(_events_of(events)) == [STARTED, CRY, CRY] and events.size() == 3
			and (events[1] as NightEvent).dead_id == 2 and (events[2] as NightEvent).dead_id == 1,
			str(_kinds(_events_of(events))))


func _events_of(list: Array) -> Array[NightEvent]:
	var out: Array[NightEvent] = []
	out.assign(list)
	return out


func _test_the_lessons_cue_state() -> void:
	# Story 2.7 D8: an entry can ask for one of the lesson's cue states; the sim's own entry keeps it
	# and so does the DeadState. It changes nothing that sounds. Every maker leaves it at NONE.
	var held: NightTypes.LessonCue = NightTypes.LessonCue.HELD
	var revealed: NightTypes.LessonCue = NightTypes.LessonCue.REVEALED
	var none: NightTypes.LessonCue = NightTypes.LessonCue.NONE
	var makers: Array[Callable] = [func() -> WarningStart: return WarningStart.grappler(3, RIGHT, 30),
			func() -> WarningStart: return WarningStart.diver(4, 30), func() -> WarningStart: return WarningStart.nest(TOWN, 30),
			func() -> WarningStart: return WarningStart.returner(3, RIGHT, 30)]
	for make: Callable in makers:
		var plain: WarningStart = make.call()
		var label: String = NightTypes.DeadKind.find_key(plain.kind)
		_check("lesson cue: %s's maker leaves it at NONE, and so does at_rest()" % label, plain.lesson_cue == none
				and DeadRules.at_rest(plain).lesson_cue == none)
		for state: NightTypes.LessonCue in [held, revealed]:
			var entry: WarningStart = make.call()
			var same: WarningStart = entry.with_lesson_cue(state)
			_check("lesson cue: %s: with_lesson_cue(%s) sets it and hands the same entry back; at_rest() keeps it"
					% [label, NightTypes.LessonCue.find_key(state)], same == entry and entry.lesson_cue == state
					and DeadRules.at_rest(entry).lesson_cue == state and DeadRules.at_rest(entry) != entry)
			var asked: NightSim = _night([entry])
			var bare: NightSim = _night([make.call()])
			var texts: Array[PackedStringArray] = [[], []]
			for i: int in 40:
				for event: NightEvent in asked.advance():
					texts[0].append(_event_text(event))
				for event: NightEvent in bare.advance():
					texts[1].append(_event_text(event))
			_check("lesson cue: %s, %s: the DeadState has it, a plain one has NONE, and both sound the same" % [label,
					NightTypes.LessonCue.find_key(state)], asked.dead.size() == 1 and asked.dead[0].lesson_cue == state
					and bare.dead.size() == 1 and bare.dead[0].lesson_cue == none and texts[0] == texts[1] and texts[0].size() == 3,
					str(texts[0].size()))
	# A timetable entry never has it: its warning is a night's.
	var def: NightDef = _def_with(StartState.new())
	def.wave_s = 10.0
	def.lull_from_s = 8.0
	def.timetable = [TimetableEntry.grappler(1, 0.0, 3, LEFT), TimetableEntry.nest(1, 1.5, FAR)]
	var timed: NightSim = _sim_with(def, 1)
	var waiting_none: bool = timed.pending_warnings.all(func(entry: WarningStart) -> bool: return entry.lesson_cue == none)
	_check("lesson cue: a timetable's warnings have NONE, waiting and started", timed.pending_warnings.size() == 2 and waiting_none
			and _advance(timed, 91).size() > 0 and timed.dead.size() == 2
			and timed.dead.all(func(dead: DeadState) -> bool: return dead.lesson_cue == none), str(timed.dead.size()))
