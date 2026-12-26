## NightSim and its tick (AD-33, AD-34, AD-37, AD-30): one tick per advance(), the 13 steps in
## order, typed events, the same seed and inputs giving the same events and checksum.
extends WatchTest

## AD-34, written literally.
const STEPS: Array[StringName] = [
	&"_step_inputs", &"_step_holds", &"_step_rigs", &"_step_consequences_of_actions", &"_step_clock",
	&"_step_dead", &"_step_loads", &"_step_consequences_of_loads", &"_step_crossings_and_windows",
	&"_step_lanterns", &"_step_wounds_and_name", &"_step_voices_and_ally", &"_step_ending",
]
## The fields of NightEvent (AD-30, plus `seed` for AD-3), written literally: a field added to
## the class has to be added here, and so to the architecture's list.
const FIELDS: PackedStringArray = [
	"t", "section", "side", "along", "level", "dead_id", "dead_kind", "slot", "sound", "reason",
	"amount", "id", "seed",
]


func _test_advance_moves_one_tick() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	_check("sim: tick starts at 0", sim.tick == 0, str(sim.tick))
	sim.advance()
	_check("sim: advance() moves exactly one tick", sim.tick == 1, str(sim.tick))
	_advance(sim, 9)
	_check("sim: ten calls, tick 10", sim.tick == 10, str(sim.tick))


func _test_thirteen_steps_in_order() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	var names: Array = sim._steps.map(func(c: Callable) -> StringName: return c.get_method())
	_check("sim: the 13 steps of AD-34 in order", names == STEPS, str(names))


func _test_night_started() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	var first: Array[NightEvent] = sim.advance()
	# Story 2.8: the one night's first wave tolls once, and its tally is chalked, on the same tick.
	var on_the_first: Array[NightEvent.Kind] = [NightEvent.Kind.NIGHT_STARTED, NightEvent.Kind.BELL_STRUCK, NightEvent.Kind.TALLY_CHALKED]
	_check("sim: the first tick emits exactly NIGHT_STARTED, the first stroke and its tally", _kinds(first) == on_the_first,
			str(_kinds(first)))
	if _kinds(first) == on_the_first:
		_check("sim: NIGHT_STARTED at t 0.0 with the def's name", first[0].t == 0.0 and first[0].id == &"one_night",
				"%f %s" % [first[0].t, first[0].id])
		_check("sim: NIGHT_STARTED carries the night's seed (AD-3)", first[0].seed == 1, str(first[0].seed))
	var other: NightSim = _sim_with(NightDefs.one_night(), 4242)
	var first_other: Array[NightEvent] = other.advance()
	_check("sim: and another seed is carried as itself", _kinds(first_other) == on_the_first and first_other[0].seed == 4242)
	var later: Array[NightEvent] = _advance(sim, 599)
	_check("sim: NIGHT_STARTED never again", not _has(later, NightEvent.Kind.NIGHT_STARTED))


## The same inputs, fed tick by tick.
func _drive(sim: NightSim, ticks: int) -> Array[NightEvent]:
	var all: Array[NightEvent] = []
	for i: int in ticks:
		sim.set_move(Vector2.from_angle(i * 0.1) * (0.5 + 0.5 * sin(i * 0.07)))
		sim.set_view(i * 0.01, -0.2)
		if i % 50 == 0:
			sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
		if i % 50 == 20:
			sim.command(NightCommand.release(NightTypes.HandInput.HAMMER))
		all.append_array(sim.advance())
	return all


func _test_same_seed_same_night() -> void:
	var a: NightSim = _sim_with(NightDefs.one_night(), 7)
	var events_a: Array[NightEvent] = _drive(a, 600)
	var b: NightSim = _sim_with(NightDefs.one_night(), 7)
	var events_b: Array[NightEvent] = _drive(b, 600)
	_check("sim: same seed and inputs, same events (every field)",
			events_a.map(_event_text) == events_b.map(_event_text) and not events_a.is_empty())
	_check("sim: same seed and inputs, same checksum after 600 ticks", a.checksum() == b.checksum())
	var c: NightSim = _sim_with(NightDefs.one_night(), 8)
	_check("sim: a different seed gives a different rng state", c.rng.state != a.rng.state)


func _test_other_inputs_other_checksum() -> void:
	# DW-26: the warden walks, so the inputs reach the checksum. Toward the far pier at full and
	# at half speed for 600 ticks ends at two different places (along 0.3 and 14.5).
	var a: NightSim = _sim_with(NightDefs.one_night(), 7)
	var b: NightSim = _sim_with(NightDefs.one_night(), 7)
	for i: int in 600:
		a.set_move(Vector2(0.0, -1.0))
		b.set_move(Vector2(0.0, -0.5))
		a.advance()
		b.advance()
	_check("sim: same seed, different move wishes, different checksums", a.checksum() != b.checksum())
	var c: NightSim = _sim_with(NightDefs.one_night(), 7)
	for i: int in 600:
		c.set_move(Vector2(0.0, -1.0))
		c.advance()
	_check("sim: and the same wishes again give the same checksum", a.checksum() == c.checksum())
	# The view is an input too (story 1.4's look target reads it): same wishes, another view.
	var d: NightSim = _sim_with(NightDefs.one_night(), 7)
	for i: int in 600:
		d.set_move(Vector2(0.0, -1.0))
		d.set_view(0.5, 0.0)
		d.advance()
	_check("sim: same seed and wishes, a different yaw, different checksums", a.checksum() != d.checksum())
	var e: NightSim = _sim_with(NightDefs.one_night(), 7)
	for i: int in 600:
		e.set_move(Vector2(0.0, -1.0))
		e.set_view(0.0, 0.5)
		e.advance()
	_check("sim: and a different pitch too", a.checksum() != e.checksum() and d.checksum() != e.checksum())


func _test_inputs_are_taken_in_step_1() -> void:
	# AD-34 step 1: the wish, the view and the commands set before a tick are that tick's.
	var sim: NightSim = _sim_with(NightDefs.one_night(), 3)
	sim.set_move(Vector2(0.6, -0.3))
	sim.set_view(0.75, -0.25)
	var first: NightCommand = NightCommand.press(NightTypes.HandInput.USE)
	var second: NightCommand = NightCommand.release(NightTypes.HandInput.USE)
	var third: NightCommand = NightCommand.press(NightTypes.HandInput.HAMMER)
	sim.command(first)
	sim.command(second)
	sim.command(third)
	_check("sim: nothing is taken before the tick",
			sim.move_wish == Vector2.ZERO and sim.yaw == 0.0 and sim.pitch == 0.0 and sim.commands.is_empty())
	sim.advance()
	_check("sim: the tick takes the move wish", sim.move_wish.is_equal_approx(Vector2(0.6, -0.3)), str(sim.move_wish))
	_check("sim: the tick takes yaw and pitch, each as itself",
			is_equal_approx(sim.yaw, 0.75) and is_equal_approx(sim.pitch, -0.25), "%f %f" % [sim.yaw, sim.pitch])
	_check("sim: the tick takes the commands in arrival order",
			sim.commands.size() == 3 and sim.commands[0] == first and sim.commands[1] == second
			and sim.commands[2] == third, str(sim.commands.size()))
	sim.advance()
	_check("sim: the next tick has no command left, and the wish and view stand",
			sim.commands.is_empty() and sim.move_wish.is_equal_approx(Vector2(0.6, -0.3)) and is_equal_approx(sim.yaw, 0.75))
	_check("sim: taking inputs reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_bad_inputs_are_faults() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 3)
	sim.set_move(Vector2(0.5, 0.0))
	sim.set_view(0.4, 0.1)
	sim.advance()
	_expect_begin()
	sim.set_move(Vector2(NAN, 0.0))
	sim.set_move(Vector2(INF, 0.0))
	sim.set_view(NAN, 0.0)
	sim.set_view(0.0, INF)
	sim.command(null)
	_expect_end("sim: a wish or view that is not finite, and a null command, are sim.bad_input",
			[["ERROR", "sim.bad_input", 1]])
	_check("sim: all five were counted", _faults.count(&"sim.bad_input") == 5, str(_faults.count(&"sim.bad_input")))
	sim.advance()
	_check("sim: a wish that is not finite counts as standing still", sim.move_wish == Vector2.ZERO, str(sim.move_wish))
	_check("sim: a view that is not finite leaves the last view",
			is_equal_approx(sim.yaw, 0.4) and is_equal_approx(sim.pitch, 0.1), "%f %f" % [sim.yaw, sim.pitch])
	_check("sim: a null command is not queued", sim.commands.is_empty(), str(sim.commands.size()))


func _test_bad_def() -> void:
	var def: NightDef = _def_with(StartState.new(), 0)
	_expect_begin()
	var sim: NightSim = _sim_with(def, 1)
	_expect_end("sim: a night with no section is sim.bad_def", [["ERROR", "sim.bad_def", 1]])
	_check("sim: and gets one section", sim.span.section_count() == 1 and sim.geometry.length() > 0.0,
			"%d %f" % [sim.span.section_count(), sim.geometry.length()])
	def = _def_with(StartState.new(), -2)
	_expect_begin()
	sim = _sim_with(def, 1)
	_expect_end("sim: a negative section count is sim.bad_def too", [["ERROR", "sim.bad_def", 1]])
	_check("sim: and also gets one section", sim.span.section_count() == 1, str(sim.span.section_count()))


func _test_quiet_night_has_no_fault() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 3)
	_advance(sim, 600)
	_check("sim: 600 ticks of nothing, no fault", _faults.total() == 0, str(_faults.codes()))


func _test_move_too_long() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 3)
	_expect_begin()
	sim.set_move(Vector2(3.0, 4.0))
	_expect_end("sim: a move wish longer than 1 is sim.move_too_long", [["ERROR", "sim.move_too_long", 1]])
	sim.advance()
	_check("sim: the wish is clamped to length 1", is_equal_approx(sim.move_wish.length(), 1.0), str(sim.move_wish))


func _test_event_fields_match_comments() -> void:
	# Architecture, Event System: each kind's ## comment lists the fields it sets.
	var named: Dictionary[String, PackedStringArray] = _fields_per_kind()
	_check("sim: every NightEvent kind has a Fields: comment", named.size() == NightEvent.Kind.size(), str(named))
	_check("sim: every Fields: comment belongs to a real kind",
			Array(named.keys()).all(func(n: String) -> bool: return NightEvent.Kind.has(n)), str(named.keys()))
	_check("sim: NIGHT_STARTED names t, id and seed",
			named.get("NIGHT_STARTED", PackedStringArray()) == PackedStringArray(["t", "id", "seed"]),
			str(named.get("NIGHT_STARTED")))
	# Story 2.2 D11: the three kinds of a warning.
	var of_the_dead: PackedStringArray = ["t", "dead_id", "dead_kind", "level", "section", "side", "along"]
	_check("sim: WARNING_STARTED names t, dead_id, dead_kind, level, section, side, along",
			named.get("WARNING_STARTED", PackedStringArray()) == of_the_dead, str(named.get("WARNING_STARTED")))
	_check("sim: CRY_STARTED names those and slot, sound",
			named.get("CRY_STARTED", PackedStringArray()) == of_the_dead + PackedStringArray(["slot", "sound"]),
			str(named.get("CRY_STARTED")))
	_check("sim: WARNING_ENDED names those and slot",
			named.get("WARNING_ENDED", PackedStringArray()) == of_the_dead + PackedStringArray(["slot"]),
			str(named.get("WARNING_ENDED")))
	# Story 2.4 D5: a warning's sound that is not a cry carries the dead's facts and the sound, no slot.
	_check("sim: SOUNDED names those and sound, and no slot",
			named.get("SOUNDED", PackedStringArray()) == of_the_dead + PackedStringArray(["sound"]),
			str(named.get("SOUNDED")))
	# Story 2.5 D4: a warning that waits has no id yet: who it is and where, and nothing else.
	_check("sim: WARNING_HELD names t, dead_kind, level, section, side, along, and no dead_id",
			named.get("WARNING_HELD", PackedStringArray()) == PackedStringArray(["t", "dead_kind", "level", "section", "side", "along"]),
			str(named.get("WARNING_HELD")))
	# Story 2.6 D8: the ally's line as id and sound, and the facts of the warning it calls; a dropped
	# line has no sound.
	_check("sim: ALLY_CALLED names t, id, sound and the warning's facts",
			named.get("ALLY_CALLED", PackedStringArray()) == PackedStringArray(["t", "id", "sound"]) + of_the_dead.slice(1),
			str(named.get("ALLY_CALLED")))
	_check("sim: ALLY_CALL_DROPPED names t, id and the warning's facts, and no sound",
			named.get("ALLY_CALL_DROPPED", PackedStringArray()) == PackedStringArray(["t", "id"]) + of_the_dead.slice(1),
			str(named.get("ALLY_CALL_DROPPED")))
	# Story 2.8 D7: a stroke as its sound and its number; a tally as how many the board now holds.
	_check("sim: BELL_STRUCK names t, sound and amount",
			named.get("BELL_STRUCK", PackedStringArray()) == PackedStringArray(["t", "sound", "amount"]), str(named.get("BELL_STRUCK")))
	_check("sim: TALLY_CHALKED names t and amount, and no sound",
			named.get("TALLY_CHALKED", PackedStringArray()) == PackedStringArray(["t", "amount"]), str(named.get("TALLY_CHALKED")))
	# The class's own fields, so one added to NightEvent cannot be missed below.
	var fields: PackedStringArray = _event_fields()
	_check("sim: NightEvent has exactly the fields of AD-30 and the seed", fields == FIELDS, str(fields))
	for kind_name: String in named:
		for field: String in named[kind_name]:
			_check("sim: %s names a real field '%s'" % [kind_name, field], fields.has(field))
	# Every event the sim emits sets only the fields its kind names.
	# The other direction (a named field left unset) cannot be told from a value: a set field
	# may hold its default (side LEFT, seed 0). Each kind's own test checks the fields it sets.
	# The strip bot's night emits every kind of story 1.4, with a right rail (a side that is not
	# the default) among them; the overload bot's every kind of story 1.5; gaps' and beams' story 1.6's.
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	var unset: NightEvent = NightEvent.new()
	var bad: PackedStringArray = []
	var all: Array[NightEvent] = _drive(sim, 600)
	var strip_faults: WatchFaults = WatchFaults.new()
	NightBot.strip(NightDefs.one_night(), 1, strip_faults,
			func(events: Array[NightEvent], _sim: NightSim) -> void: all.append_array(events))
	_check("sim: the strip night whose events are checked ran with no fault", strip_faults.total() == 0,
			str(strip_faults.codes()))
	# Story 1.5: the overload bot's night emits the load and climb kinds.
	var overload_faults: WatchFaults = WatchFaults.new()
	NightBot.overload(NightDefs.one_night(), 1, overload_faults,
			func(events: Array[NightEvent], _sim: NightSim) -> void: all.append_array(events))
	_check("sim: the overload night whose events are checked ran with no fault", overload_faults.total() == 0,
			str(overload_faults.codes()))
	# Story 1.6: the gaps and beams bots' nights emit the edging and crossing kinds.
	# Story 2.2: the cries bot's night emits the warning and cry kinds (a Grappler at a right rail and
	# a nest in the town pier among them, so side, section and along are not all at their defaults).
	# Story 2.4: the warnings bot's night emits SOUNDED (a rope from a right rail and one from a left)
	# and the fourth kind's events.
	# Story 2.5: the crowd bot's night emits WARNING_HELD from the timetable (as cries' and warnings'
	# do from a StartState), with a Diver, a nest, the returner at a right rail and a Grappler held.
	# Story 2.6: the calls bot's night emits ALLY_CALLED (for a rail on each side, a Diver and a nest)
	# and ALLY_CALL_DROPPED (for a Grappler at a right rail).
	# Story 2.8: each of these nights is the one night, whose first tick emits BELL_STRUCK and TALLY_CHALKED.
	for path: Callable in [NightBot.gaps, NightBot.beams, NightBot.cries, NightBot.warnings, NightBot.crowd, NightBot.calls,
			NightBot.loop]:
		var path_faults: WatchFaults = WatchFaults.new()
		path.call(NightDefs.one_night(), 1, path_faults,
				func(events: Array[NightEvent], _sim: NightSim) -> void: all.append_array(events))
		_check("sim: the %s night whose events are checked ran with no fault" % path.get_method(), path_faults.total() == 0,
				str(path_faults.codes()))
	var kinds: Dictionary[NightEvent.Kind, bool] = {}
	for event: NightEvent in all:
		kinds[event.kind] = true
	_check("sim: the events checked include every kind", kinds.size() == NightEvent.Kind.size(), str(kinds.keys()))
	for event: NightEvent in all:
		var kind_name: String = NightEvent.Kind.find_key(event.kind)
		for field: String in fields:
			if field == "t" or named.get(kind_name, PackedStringArray()).has(field):
				continue
			if event.get(field) != unset.get(field):
				bad.append("%s sets %s" % [kind_name, field])
	_check("sim: no event sets a field its kind does not name", bad.is_empty(), str(bad))


## Kind name -> the fields of its "Fields: a, b." comment, read from the source. The name is
## the line's leading identifier, so `NAME = 3,` and a last entry without a comma both read right.
func _fields_per_kind() -> Dictionary[String, PackedStringArray]:
	var source: String = FileAccess.get_file_as_string("res://watch/sim/night_event.gd")
	var out: Dictionary[String, PackedStringArray] = {}
	var leading_name: RegEx = RegEx.create_from_string("^[A-Za-z_][A-Za-z0-9_]*")
	var in_kind: bool = false
	for line: String in source.split("\n"):
		var code: String = line.strip_edges()
		if code.begins_with("enum Kind"):
			in_kind = true
			continue
		if in_kind and code.begins_with("}"):
			break
		if not in_kind or not code.contains("Fields:"):
			continue
		var found: RegExMatch = leading_name.search(code)
		var kind_name: String = found.get_string() if found != null else code
		var list: String = code.get_slice("Fields:", 1).get_slice(".", 0)
		var fields: PackedStringArray = []
		for field: String in list.split(","):
			fields.append(field.strip_edges())
		out[kind_name] = fields
	return out


func _test_checksum_covers_the_hands() -> void:
	# Story 1.4: the hold, the forearm and the Holds option are state, so they reach the checksum.
	var plain: NightSim = _sim_with(NightDefs.one_night(), 7)
	var raised: NightSim = _sim_with(NightDefs.one_night(), 7)
	raised.command(NightCommand.press(NightTypes.HandInput.FOREARM))
	plain.advance()
	raised.advance()
	_check("sim: a raised forearm changes the checksum", plain.checksum() != raised.checksum())
	var again: NightSim = _sim_with(NightDefs.one_night(), 7)
	again.command(NightCommand.press(NightTypes.HandInput.FOREARM))
	again.advance()
	_check("sim: and the same command again gives the same checksum", raised.checksum() == again.checksum())
	var option: NightSim = _sim_with(NightDefs.one_night(), 7)
	option.command(NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
	option.advance()
	_check("sim: the Holds option alone changes the checksum", plain.checksum() != option.checksum())
	# A hold in progress: the warden mid section 6, looking down at its full deck (8 planks, above
	# the town section's floor of 4, so the strip may start).
	var start: StartState = StartState.new()
	start.warden_along = 27.5
	var a: NightSim = _sim_with(_def_with(start), 7)
	var b: NightSim = _sim_with(_def_with(start), 7)
	for sim: NightSim in [a, b]:
		sim.set_view(0.0, -1.2)
		sim.advance()
	a.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	a.advance()
	b.advance()
	_check("sim: a hold in progress changes the checksum", a.hands.holding() and a.checksum() != b.checksum())


func _test_set_option() -> void:
	var sim: NightSim = _sim_with(NightDefs.one_night(), 3)
	_check("sim: Holds starts as Hold", sim.holds == NightTypes.Holds.HOLD)
	sim.command(NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
	_check("sim: set_option waits for the tick", sim.holds == NightTypes.Holds.HOLD)
	sim.advance()
	_check("sim: set_option(HOLDS, PRESS_ONCE) is taken on the tick", sim.holds == NightTypes.Holds.PRESS_ONCE)
	sim.command(NightCommand.set_option(NightTypes.Option.HOLDS, 7))
	sim.command(NightCommand.set_option(NightTypes.Option.HOLDS, -1))
	sim.command(NightCommand.set_option(5 as NightTypes.Option, NightTypes.Holds.HOLD))
	_expect_begin()
	var events: Array[NightEvent] = sim.advance()
	_expect_end("sim: a value or option outside its enum is sim.bad_input", [["ERROR", "sim.bad_input", 1]])
	_check("sim: all three were counted", _faults.count(&"sim.bad_input") == 3, str(_faults.count(&"sim.bad_input")))
	_check("sim: and changed nothing", sim.holds == NightTypes.Holds.PRESS_ONCE and events.is_empty())
	var sim_faults: WatchFaults = _faults
	var twin: NightSim = _sim_with(NightDefs.one_night(), 3)
	twin.command(NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
	twin.advance()
	twin.advance()
	_check("sim: the checksum is a twin's that got no bad option", sim.checksum() == twin.checksum())
	# Story 2.6 D10: the cue mode is the second option. Each option takes only its own values: Holds
	# has two, the cue mode three.
	_check("sim: the options are HOLDS and CUE_MODE", NightTypes.Option.keys() == ["HOLDS", "CUE_MODE"], str(NightTypes.Option.keys()))
	_check("sim: the cue modes are IN_THE_LIGHT, EVERYWHERE and EARS_ONLY", NightTypes.CueMode.keys()
			== ["IN_THE_LIGHT", "EVERYWHERE", "EARS_ONLY"], str(NightTypes.CueMode.keys()))
	_check("sim: the cue mode starts In the light", sim.cue_mode == NightTypes.CueMode.IN_THE_LIGHT)
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EARS_ONLY))
	sim.advance()
	_check("sim: set_option(CUE_MODE, EARS_ONLY) is taken on the tick, and Holds is not touched",
			sim.cue_mode == NightTypes.CueMode.EARS_ONLY and sim.holds == NightTypes.Holds.PRESS_ONCE)
	sim.command(NightCommand.set_option(NightTypes.Option.HOLDS, 2))
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, 3))
	sim.advance()
	_check("sim: a Holds value of 2 (a cue mode's) and a cue mode of 3 are each sim.bad_input and change nothing",
			sim_faults.count(&"sim.bad_input") == 5 and sim.cue_mode == NightTypes.CueMode.EARS_ONLY
			and sim.holds == NightTypes.Holds.PRESS_ONCE, str(sim_faults.count(&"sim.bad_input")))



func _test_checksum_covers_the_load_facts() -> void:
	# Story 1.5: weights, the lifts still to come and fallen are state. Creak and groan follow from
	# the counts at every tick's end and the warden's timed move from where the feet are, so no two
	# nights reachable through ticks differ in those alone: they are checked on SpanState.values()
	# (test_span.gd) and WardenState.values() (test_warden.gd), which checksum() takes whole.
	var one: StartState = StartState.new()
	one.weights = {2: 1}
	var two: StartState = StartState.new()
	two.weights = {2: 2}
	var a: NightSim = _sim_with(_def_with(one), 7)
	var b: NightSim = _sim_with(_def_with(two), 7)
	a.advance()
	b.advance()
	_check("sim: the weights change the checksum", a.checksum() != b.checksum())
	var soon: StartState = StartState.new()
	soon.weights = {2: 1}
	soon.lifts = [Vector2i(2, 50)]
	var later: StartState = StartState.new()
	later.weights = {2: 1}
	later.lifts = [Vector2i(2, 60)]
	a = _sim_with(_def_with(soon), 7)
	b = _sim_with(_def_with(later), 7)
	a.advance()
	b.advance()
	_check("sim: a lift still to come changes the checksum", a.checksum() != b.checksum())
	# Section 4 bare with both ropes in hand from the start: with 3 weights it falls on tick 120 (over
	# the side beams' load of 2, story 1.6; nothing left to lose; the weights go with it), without
	# any it stands. After tick 120 the two differ only in "fallen".
	var rails: Array[Vector2i] = [Vector2i(4, NightTypes.Side.LEFT), Vector2i(4, NightTypes.Side.RIGHT)]
	var weighted: StartState = StartState.new()
	weighted.planks = {4: 0}
	weighted.stripped_rails = rails
	weighted.weights = {4: 3}
	var bare: StartState = StartState.new()
	bare.planks = {4: 0}
	bare.stripped_rails = rails
	a = _sim_with(_def_with(weighted), 7)
	b = _sim_with(_def_with(bare), 7)
	_advance(a, 121)
	_advance(b, 121)
	_check("sim: the two nights differ only in section 4 having fallen", a.span.fallen(4) and not b.span.fallen(4)
			and a.span.weights(4) == 0 and a.span.counts() == b.span.counts())
	_check("sim: fallen changes the checksum", a.checksum() != b.checksum())


func _test_checksum_covers_the_push_and_a_fallen_start() -> void:
	# Story 1.6 D1: the push is state. Two nights at the stop by open section 3 (along 15.3), one
	# pushing into it for 10 ticks and one standing still: the feet, view and all else the same.
	var start: StartState = StartState.new()
	start.planks = {3: 0}
	start.warden_along = 15.3
	var a: NightSim = _sim_with(_def_with(start), 7)
	var b: NightSim = _sim_with(_def_with(start), 7)
	for i: int in 10:
		a.set_move(Vector2(0.0, -1.0))
		a.advance()
		b.advance()
	_check("sim: pushing at the stop moved nothing", a.warden.position == b.warden.position)
	_check("sim: the push alone changes the checksum", a.warden.pushed != b.warden.pushed and a.checksum() != b.checksum(),
			"%d %d" % [a.warden.pushed, b.warden.pushed])
	# AC 11: a section that starts fallen.
	var fallen: StartState = StartState.new()
	fallen.fallen = [2]
	a = _sim_with(_def_with(fallen), 7)
	b = _sim_with(_def_with(StartState.new()), 7)
	_check("sim: a fallen start changes the checksum", a.checksum() != b.checksum())


## A six-section night on seed 7 whose StartState places `entries` (story 2.2).
func _warned(entries: Array[WarningStart]) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start), 7)


func _test_checksum_covers_the_dead_and_the_slots() -> void:
	# Story 2.2: the dead, the slots, the entries still to come and the next id are base facts.
	# Each addition to the checksum, with two nights that differ in that fact alone.
	# The pending entries: the same warning due on tick 500 or on tick 600, seen on tick 1.
	var a: NightSim = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 500)])
	var b: NightSim = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 600)])
	a.advance()
	b.advance()
	_check("checksum: an entry still to come is in it", a.dead.is_empty() and b.dead.is_empty()
			and a.checksum() != b.checksum())
	# The dead: the same warning at the left rail or the right. Nothing is pending in either, the
	# slot table and the next id are the same.
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0)])
	b = _warned([WarningStart.grappler(3, NightTypes.Side.RIGHT, 0)])
	a.advance()
	b.advance()
	_check("checksum: the dead are in it", a.voices.values() == b.voices.values() and a.next_dead_id == b.next_dead_id
			and a.checksum() != b.checksum())
	# The next id: one whose only warning has ended against a night that never had one.
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0)])
	b = _warned([])
	_advance(a, 400)
	_advance(b, 400)
	_check("checksum: the next id is in it", a.dead.is_empty() and a.voices.values() == b.voices.values()
			and a.next_dead_id == 2 and b.next_dead_id == 1 and a.checksum() != b.checksum())
	# The slot table follows from the dead in this story (each of the dead stores its slot), so no
	# two nights reachable through ticks differ in it alone: it is checked on the values the
	# checksum hashes.
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0)])
	a.advance()
	_check("checksum: the slot table is among the values it hashes", a.voices.values() == [1, 0, 0, 0]
			and a.checksum_values().has(a.voices.values()), str(a.checksum_values()))
	# Story 2.4 D6: whether a warning sounds its first cry only is a base fact, of the entry still
	# to come and of the dead once started. Two nights that differ in that alone.
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 500)])
	b = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 500).with_first_cry_only()])
	a.advance()
	b.advance()
	_check("checksum: an entry's first_cry_only is in it while the entry waits", a.pending_warnings.size() == 1
			and b.pending_warnings.size() == 1 and a.checksum() != b.checksum())
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0)])
	b = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0).with_first_cry_only()])
	_advance(a, 2)
	_advance(b, 2)
	_check("checksum: the dead's first_cry_only is in it on the tick after the warning starts",
			a.pending_warnings.is_empty() and b.pending_warnings.is_empty() and a.dead.size() == 1 and b.dead.size() == 1
			and a.checksum() != b.checksum())
	# Story 2.7 D8: the lesson's hold on a warning's cue, of the entry still to come and of the dead.
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 500)])
	b = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 500).with_lesson_cue(NightTypes.LessonCue.HELD)])
	a.advance()
	b.advance()
	_check("checksum: an entry's lesson_cue is in it while the entry waits", a.pending_warnings.size() == 1
			and b.pending_warnings.size() == 1 and a.checksum() != b.checksum())
	a = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0).with_lesson_cue(NightTypes.LessonCue.HELD)])
	b = _warned([WarningStart.grappler(3, NightTypes.Side.LEFT, 0).with_lesson_cue(NightTypes.LessonCue.REVEALED)])
	_advance(a, 2)
	_advance(b, 2)
	_check("checksum: the dead's lesson_cue is in it once the warning has started",
			a.pending_warnings.is_empty() and b.pending_warnings.is_empty() and a.dead.size() == 1 and b.dead.size() == 1
			and a.checksum() != b.checksum())


func _test_the_carried_lantern_is_the_defs() -> void:
	# Story 2.7 D4, D12: a bare def has no lantern, the one night has. Step 10 ticks nothing and emits
	# nothing for it: 600 ticks of a night with the lantern give NIGHT_STARTED and, since story 2.8, the
	# first wave's one stroke and its tally, and no other event.
	_check("lantern: a new NightDef has none; the one night has it", not NightDef.new().carried_lantern
			and NightDefs.one_night().carried_lantern)
	var sim: NightSim = _sim_with(NightDefs.one_night(), 1)
	var kinds: Array[NightEvent.Kind] = _kinds(_advance(sim, 600))
	_check("lantern: 600 ticks with it emit NIGHT_STARTED, a stroke and its tally, and nothing else", kinds == [NightEvent.Kind.NIGHT_STARTED,
			NightEvent.Kind.BELL_STRUCK, NightEvent.Kind.TALLY_CHALKED] and _faults.total() == 0, str(kinds))


## A def of `tolled` tolled waves of `wave_s` seconds, whose StartState places `entries` (story 2.8).
func _tolling(tolled: int, wave_s: float, entries: Array[WarningStart] = []) -> NightDef:
	var start: StartState = StartState.new()
	start.warnings = entries
	var def: NightDef = _def_with(start)
	def.wave_s = wave_s
	def.tolled_waves = tolled
	return def


## The BELL_STRUCK and TALLY_CHALKED among `events`, each as [its time in ticks, its kind, its amount].
func _toll_of(events: Array[NightEvent]) -> Array[Array]:
	var out: Array[Array] = []
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.BELL_STRUCK or event.kind == NightEvent.Kind.TALLY_CHALKED:
			out.append([roundi(event.t * 60.0), event.kind, event.amount])
	return out


func _test_the_toll_in_a_night() -> void:
	# Story 2.8 AC 1, AC 3; D5: on a wave's first tick its first stroke, then a stroke every 90 ticks; the
	# tally on the last one, right after it; and all of it before the gate, so a warning due on the same
	# tick comes last.
	var bell: NightEvent.Kind = NightEvent.Kind.BELL_STRUCK
	var tally: NightEvent.Kind = NightEvent.Kind.TALLY_CHALKED
	var sim: NightSim = _sim_with(_tolling(6, 10.0, [WarningStart.grappler(3, NightTypes.Side.LEFT, 0),
			WarningStart.diver(2, 690)]), 1)
	var first: Array[NightEvent] = sim.advance()
	_check("toll: tick 0 with a warning due at once: NIGHT_STARTED, the stroke, the tally, WARNING_STARTED, CRY_STARTED",
			_kinds(first) == [NightEvent.Kind.NIGHT_STARTED, bell, tally, NightEvent.Kind.WARNING_STARTED, NightEvent.Kind.CRY_STARTED],
			str(_kinds(first)))
	_check("toll: the first stroke is number 1 and the board then holds 1", _toll_of(first) == [[0, bell, 1.0], [0, tally, 1.0]],
			str(_toll_of(first)))
	var struck: Array[NightEvent] = first.filter(func(event: NightEvent) -> bool: return event.kind == bell)
	_check("toll: a stroke's sound is town_bell", struck.size() == 1 and struck[0].sound == &"town_bell",
			str(struck[0].sound) if struck.size() == 1 else "no stroke")
	# The second toll: 600 and 690; its tally with the second stroke, before the Diver due on 690.
	var second: Array[NightEvent] = _advance(sim, 689)
	_check("toll: until tick 689 one more stroke, on 600, and no tally", _toll_of(second) == [[600, bell, 1.0]], str(_toll_of(second)))
	var on_690: Array[NightEvent] = sim.advance()
	_check("toll: on tick 690: the second stroke, the second tally, then the Diver's WARNING_STARTED and CRY_STARTED",
			_kinds(on_690) == [bell, tally, NightEvent.Kind.WARNING_STARTED, NightEvent.Kind.CRY_STARTED]
			and _toll_of(on_690) == [[690, bell, 2.0], [690, tally, 2.0]], "%s %s" % [_kinds(on_690), _toll_of(on_690)])
	# The rest: waves 3 to 6, and nothing in the two waves after them.
	_check("toll: then waves 3 to 6, each its number of strokes and one tally on the last, and nothing after",
			_toll_of(_advance(sim, 4109)) == [
			[1200, bell, 1.0], [1290, bell, 2.0], [1380, bell, 3.0], [1380, tally, 3.0],
			[1800, bell, 1.0], [1890, bell, 2.0], [1980, bell, 3.0], [2070, bell, 4.0], [2070, tally, 4.0],
			[2400, bell, 1.0], [2490, bell, 2.0], [2580, bell, 3.0], [2670, bell, 4.0], [2760, bell, 5.0], [2760, tally, 5.0],
			[3000, bell, 1.0], [3090, bell, 2.0], [3180, bell, 3.0], [3270, bell, 4.0], [3360, bell, 5.0], [3450, bell, 6.0],
			[3450, tally, 6.0]] and sim.tick == 4800, str(sim.tick))
	_check("toll: no fault", _faults.total() == 0, str(_faults.codes()))
	# A def that tolls nothing (every test def but these) has no stroke and no tally.
	sim = _sim_with(_tolling(0, 10.0), 1)
	_check("toll: with no tolled wave there is none", _toll_of(_advance(sim, 700)).is_empty() and _faults.total() == 0)


func _test_a_bad_toll() -> void:
	# D6: a def whose tolls would run together is wave.bad_toll, once, as the sim is built; then nothing
	# tolls. The night goes on: a warning of its timetable still starts.
	var def: NightDef = _tolling(6, 7.5)
	def.lull_from_s = 5.0
	def.timetable = [TimetableEntry.diver(1, 1.0, 3)]
	_expect_begin()
	var sim: NightSim = _sim_with(def, 1)
	_expect_end("bad toll: six tolled waves of 7.5 s are wave.bad_toll", [["ERROR", "wave.bad_toll", 1]])
	_check("bad toll: reported once, and nothing else", _faults.count(&"wave.bad_toll") == 1 and _faults.total() == 1, str(_faults.codes()))
	var events: Array[NightEvent] = _advance(sim, 3600)
	_check("bad toll: no stroke and no tally in the whole night, and no more faults", _toll_of(events).is_empty() and _faults.total() == 1,
			str(_toll_of(events)))
	_check("bad toll: the timetable's warning starts all the same", _has(events, NightEvent.Kind.WARNING_STARTED))
	# The one night's own def has none.
	sim = _sim_with(NightDefs.one_night(), 1)
	_check("bad toll: the one night reports nothing", _faults.total() == 0, str(_faults.codes()))


func _test_the_toll_is_not_stored() -> void:
	# D5 (AD-35): what has rung is worked out from the clock, so two nights that differ only in how many
	# waves toll have the same checksum on every tick.
	var tolling: NightSim = _sim_with(_tolling(6, 10.0), 7)
	var silent: NightSim = _sim_with(_tolling(0, 10.0), 7)
	var strokes: int = 0
	var differ: int = 0
	for i: int in 1400:
		strokes += _toll_of(tolling.advance()).size()
		silent.advance()
		if tolling.checksum() != silent.checksum():
			differ += 1
	_check("stored: a night that has rung six strokes and chalked three tallies has the checksum of a silent one", differ == 0
			and strokes == 9, "%d ticks differ, %d events" % [differ, strokes])
