## Show-me setups (AD-56): each puts Sonlm in exactly the situation of a manual check.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
## Story 2.5 D13, written out: the seven listening setups that play no wind until their speaker
## listens are in (DW-75).
const NO_BED: Array[StringName] = [&"cry_turn", &"cry_rooms", &"cry_distance", &"warning_grappler", &"warning_diver",
		&"warning_nest", &"warning_tune"]
## Story 2.7 D3, written out: the ten listening setups that run in Ears only, so no sign shows.
const EARS_ONLY: Array[StringName] = [&"cry_turn", &"cry_rooms", &"cry_distance", &"warning_grappler", &"warning_diver",
		&"warning_nest", &"warning_tune", &"four_warnings", &"ambience", &"ally_calls"]
## Story 2.8: what a night whose first wave tolls emits on its first tick, and then nothing more on a setup
## that nobody touches: its start, the first stroke, and the tally that comes with it.
const FIRST_TICK: Array[NightEvent.Kind] = [NightEvent.Kind.NIGHT_STARTED, NightEvent.Kind.BELL_STRUCK, NightEvent.Kind.TALLY_CHALKED]
## AD-17: the warden's wounds. Empty until epic 4.
const NO_WOUNDS: Array[NightTypes.Side] = []


func _before_all() -> void:
	FakeSounds.clear()
	FakeCries.clear()


func _after_all() -> void:
	# The last test opens night screens on the game's bus layout: the ear test's goes back.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeSounds.clear()
	FakeCries.clear()


func _test_span_counts_exists() -> void:
	_check("show: span_counts is a show-me setup", ShowSetups.names().has("span_counts"), str(ShowSetups.names()))
	_check("show: an unknown name gives no def", ShowSetups.def_of(&"no_such_show") == null)


func _test_span_counts_def() -> void:
	var def: NightDef = ShowSetups.def_of(&"span_counts")
	var sim: NightSim = _sim_with(def, 1)
	var counts: Array[int] = []
	for n: int in range(1, sim.span.section_count() + 1):
		counts.append(sim.span.planks(n))
	# M1: sections at 8, 5, 4, 1 and 0 planks; section 6 (nearest the landing) stays full.
	_check("show: span_counts has sections at 8 0 1 4 5 8", counts == [8, 0, 1, 4, 5, 8], str(counts))
	_check("show: building span_counts reports no fault", _faults.total() == 0, str(_faults.codes()))
	_check("show: the parts it takes are in hand (48 - 26 = 22)", sim.span.in_hand(NightTypes.Part.PLANK) == 22,
			str(sim.span.in_hand(NightTypes.Part.PLANK)))


func _test_debug_tools_list() -> void:
	var tools: DebugTools = DebugTools.new()
	_check("show: the debug tools list span_counts, walk, walk_close, strip, forearm, overload, fall_under, gaps, last_plank, readout, readout_walk, cry_gallery, cry_turn, cry_rooms, cry_distance, warning_grappler, warning_diver, warning_nest, warning_tune, four_warnings, ambience, ally_calls, caption, lantern_cues, gate_cues, cues_everywhere, toll, loop",
			tools.show_names() == PackedStringArray(["span_counts", "walk", "walk_close", "strip", "forearm", "overload",
			"fall_under", "gaps", "last_plank", "readout", "readout_walk", "cry_gallery", "cry_turn",
			"cry_rooms", "cry_distance", "warning_grappler", "warning_diver", "warning_nest", "warning_tune",
			"four_warnings", "ambience", "ally_calls", "caption", "lantern_cues", "gate_cues", "cues_everywhere", "toll", "loop"])
			and tools.show_names().size() == 28,
			str(tools.show_names()))
	_check("show: the debug tools give its def", tools.show_def(&"span_counts") is NightDef)
	_check("show: and null for an unknown name", tools.show_def(&"nope") == null)
	_check("show: list line format", ShowSetups.list_line(&"span_counts").begins_with("show: span_counts  "),
			ShowSetups.list_line(&"span_counts"))


func _test_names() -> void:
	# `--show=list` lists the setups, so no setup can be called `list`.
	_check("show: no setup is named list", not ShowSetups.names().has("list"), str(ShowSetups.names()))
	for show_name: String in ShowSetups.names():
		var def: NightDef = ShowSetups.def_of(StringName(show_name))
		if show_name == "cry_gallery":
			# Story 2.1 D1: the one setup that is not a night.
			_check("show: cry_gallery has no night", def == null)
			continue
		_check("show: %s's night carries the setup's name, not a real night's" % show_name,
				def != null and def.name == StringName(show_name), str(def.name) if def != null else "null")
	var sim: NightSim = _sim_with(ShowSetups.def_of(&"span_counts"), 9)
	var first: Array[NightEvent] = sim.advance()
	_check("show: span_counts' NIGHT_STARTED says span_counts", _kinds(first) == FIRST_TICK and first[0].id == &"span_counts",
			str(_kinds(first)))


func _counts(sim: NightSim) -> Array[int]:
	var counts: Array[int] = []
	for n: int in range(1, sim.span.section_count() + 1):
		counts.append(sim.span.planks(n))
	return counts


func _test_walk_setups() -> void:
	# Story 1.3 Dev Notes, "Show-me setups": the same planks in both, 8 1 4 5 8 8.
	for show_name: StringName in [&"walk", &"walk_close"]:
		_check("show: %s is a show-me setup" % show_name, ShowSetups.names().has(show_name))
		var sim: NightSim = _sim_with(ShowSetups.def_of(show_name), 1)
		_check("show: %s has sections at 8 1 4 5 8 8" % show_name, _counts(sim) == [8, 1, 4, 5, 8, 8], str(_counts(sim)))
		_advance(sim, 60)
		_check("show: building and running %s reports no fault" % show_name, _faults.total() == 0, str(_faults.codes()))
	# M1 starts on the landing (along 32: z 2); M2 mid section 5 (along 22.5: z -7.5).
	var walk: NightSim = _sim_with(ShowSetups.def_of(&"walk"), 1)
	_check("show: walk starts on the landing", walk.warden.position.is_equal_approx(Vector3(0.0, 0.0, 2.0)),
			str(walk.warden.position))
	var close: NightSim = _sim_with(ShowSetups.def_of(&"walk_close"), 1)
	_check("show: walk_close starts mid section 5 (along 22.5)", close.warden.position.is_equal_approx(Vector3(0.0, 0.0, -7.5)),
			str(close.warden.position))
	_check("show: walk_close faces the far pier (yaw 0, pitch 0)", close.yaw == 0.0 and close.pitch == 0.0)


func _test_strip_and_forearm_setups() -> void:
	# Story 1.4 Dev Notes, "Show-me setups".
	var strip: NightSim = _sim_with(ShowSetups.def_of(&"strip"), 1)
	_check("show: strip is a full span", _counts(strip) == [8, 8, 8, 8, 8, 8], str(_counts(strip)))
	_check("show: strip has nothing in hand", strip.span.in_hand(NightTypes.Part.PLANK) == 0
			and strip.span.in_hand(NightTypes.Part.ROPE) == 0)
	_check("show: strip starts mid section 5 (along 22.5: z -7.5)",
			strip.warden.position.is_equal_approx(Vector3(0.0, 0.0, -7.5)), str(strip.warden.position))
	_advance(strip, 60)
	_check("show: building and running strip reports no fault", _faults.total() == 0, str(_faults.codes()))
	var forearm: NightSim = _sim_with(ShowSetups.def_of(&"forearm"), 1)
	# M2: 12 planks (8 from section 1, 4 from section 2) and 3 ropes in hand.
	_check("show: forearm has 12 planks and 3 ropes in hand", forearm.span.in_hand(NightTypes.Part.PLANK) == 12
			and forearm.span.in_hand(NightTypes.Part.ROPE) == 3,
			"%d %d" % [forearm.span.in_hand(NightTypes.Part.PLANK), forearm.span.in_hand(NightTypes.Part.ROPE)])
	_check("show: forearm's sections are 0 4 8 8 8 8", _counts(forearm) == [0, 4, 8, 8, 8, 8], str(_counts(forearm)))
	_check("show: forearm starts on the landing", forearm.warden.position.is_equal_approx(Vector3(0.0, 0.0, 2.0)),
			str(forearm.warden.position))
	_advance(forearm, 60)
	_check("show: building and running forearm reports no fault", _faults.total() == 0, str(_faults.codes()))



func _test_overload_and_fall_under_setups() -> void:
	# Story 1.5 Dev Notes, "Show-me setups": section 4 at 4 planks with 3 test weights (not overloaded:
	# 3 < 4, so 120 frames of the CI smoke run see no creak and no fall).
	for show_name: StringName in [&"overload", &"fall_under"]:
		var sim: NightSim = _sim_with(ShowSetups.def_of(show_name), 1)
		_check("show: %s has sections at 8 8 8 4 8 8" % show_name, _counts(sim) == [8, 8, 8, 4, 8, 8], str(_counts(sim)))
		_check("show: %s has 3 weights on section 4 and none elsewhere" % show_name, sim.span.weights(4) == 3
				and sim.span.weights(3) == 0 and sim.span.weights(5) == 0)
		_check("show: %s has the 4 planks taken off in hand" % show_name, sim.span.in_hand(NightTypes.Part.PLANK) == 4)
		var events: Array[NightEvent] = _advance(sim, 120)
		_check("show: %s, 120 ticks untouched: only the night's start and its first toll" % show_name, _kinds(events) == FIRST_TICK,
				str(_kinds(events)))
		_check("show: building and running %s reports no fault" % show_name, _faults.total() == 0, str(_faults.codes()))
	# M1 on section 5 at along 20.4 (z -9.6); M2 on section 4 at along 19.2 (z -10.8).
	var overload: NightSim = _sim_with(ShowSetups.def_of(&"overload"), 1)
	_check("show: overload starts at along 20.4", overload.warden.position.is_equal_approx(Vector3(0.0, 0.0, -9.6)),
			str(overload.warden.position))
	var under: NightSim = _sim_with(ShowSetups.def_of(&"fall_under"), 1)
	_check("show: fall_under starts at along 19.2", under.warden.position.is_equal_approx(Vector3(0.0, 0.0, -10.8)),
			str(under.warden.position))
	# fall_under's feet are clear of every weight box (D3 of the show: no standing inside one).
	var feet: Vector3 = under.warden.position
	var clear: bool = true
	for i: int in 3:
		var box: AABB = under.geometry.weight_box(4, i)
		clear = clear and not (feet.x >= box.position.x and feet.x <= box.end.x and feet.z >= box.position.z
				and feet.z <= box.end.z)
	_check("show: fall_under's warden does not stand in a weight", clear)
	# Each M check's first move: two strips of section 4 from where the show starts, looking down
	# just ahead (pitch -1.2 lands 0.622 m ahead), creak then groan, the fall 120 ticks later.
	for show_name: StringName in [&"overload", &"fall_under"]:
		var sim: NightSim = _sim_with(ShowSetups.def_of(show_name), 1)
		sim.set_view(0.0, -1.2)
		sim.advance()
		var kinds: Array[NightEvent.Kind] = []
		for strip: int in 2:
			sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
			kinds.append_array(_kinds(_advance(sim, 121)))
			sim.command(NightCommand.release(NightTypes.HandInput.HAMMER))
		kinds.append_array(_kinds(_advance(sim, 121)))
		var fell: bool = sim.span.fallen(4)
		_check("show: %s: two strips of section 4 creak, groan and fell it" % show_name, fell
				and kinds.has(NightEvent.Kind.CREAK_STARTED) and kinds.has(NightEvent.Kind.GROAN_STARTED)
				and kinds.has(NightEvent.Kind.SECTION_FELL), str(kinds))
		_check("show: %s: %s" % [show_name, "the warden is caught" if show_name == &"fall_under" else "nobody is caught"],
				kinds.has(NightEvent.Kind.WARDEN_CAUGHT) == (show_name == &"fall_under"), str(kinds))


func _test_gaps_and_last_plank_setups() -> void:
	# Story 1.6 Dev Notes, "Show-me setups". gaps (M1): section 4 fallen, section 2 open, the warden mid
	# section 5 (along 22.5: z -7.5) facing the far pier; section 2's 8 planks in hand, section 4's 8
	# planks and 2 ropes lost.
	var gaps: NightDef = ShowSetups.def_of(&"gaps")
	_check("show: gaps is a show-me setup", gaps != null)
	if gaps == null:
		return
	var sim: NightSim = _sim_with(gaps, 1)
	_check("show: gaps has sections at 8 0 8 0 8 8, section 4 fallen", _counts(sim) == [8, 0, 8, 0, 8, 8]
			and sim.span.fallen(4) and not sim.span.fallen(2), str(_counts(sim)))
	_check("show: gaps has 8 planks in hand, 8 planks and 2 ropes lost", sim.span.in_hand(NightTypes.Part.PLANK) == 8
			and sim.span.count_at(NightTypes.Part.PLANK, PartPlace.lost()) == 8
			and sim.span.count_at(NightTypes.Part.ROPE, PartPlace.lost()) == 2)
	_check("show: gaps starts mid section 5, facing the far pier", sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -7.5))
			and sim.yaw == 0.0 and sim.pitch == 0.0, str(sim.warden.position))
	var events: Array[NightEvent] = _advance(sim, 120)
	_check("show: gaps, 120 ticks untouched: only the night's start and its first toll, no fault", _kinds(events) == FIRST_TICK
			and _faults.total() == 0, "%s %s" % [_kinds(events), _faults.codes()])
	# M1's first move: walk toward the far pier and keep pushing: the gap of section 4 is crossed (8 s)
	# onto section 3, then open section 2 is edged (4 s) onto section 1.
	sim = _sim_with(ShowSetups.def_of(&"gaps"), 1)
	var kinds: Array[NightEvent.Kind] = []
	for i: int in 1200:
		sim.set_move(Vector2(0.0, -1.0))
		kinds.append_array(_kinds(sim.advance()))
	_check("show: gaps: pushing on crosses 4 and edges 2, then section 1 is reached", kinds.count(NightEvent.Kind.CROSSING_ENDED) == 1
			and kinds.count(NightEvent.Kind.EDGING_ENDED) == 1 and sim.warden.position.z + 30.0 < 5.0
			and WardenRules.walking(sim), "%s %s" % [kinds, sim.warden.position])
	# And back the same way ("both ways"; code review 2026-11-22): pushing toward the town from the far
	# pier's stop edges section 2 again and crosses section 4 again, back past where M1 began.
	for i: int in 1300:
		sim.set_move(Vector2(0.0, 1.0))
		kinds.append_array(_kinds(sim.advance()))
	_check("show: gaps: pushing back edges 2 and crosses 4 again, onto section 5 or beyond",
			kinds.count(NightEvent.Kind.CROSSING_ENDED) == 2 and kinds.count(NightEvent.Kind.EDGING_ENDED) == 2
			and sim.warden.position.z + 30.0 > 20.0 and WardenRules.walking(sim) and _faults.total() == 0,
			"%s %s" % [kinds, sim.warden.position])
	# last_plank (M2): section 3 at 1 plank, the warden at along 11.0 (z -19.0) facing the far pier, 7
	# planks in hand; the deck ahead (pitch -1.2 lands at 10.378) is section 3's, in reach.
	var last: NightDef = ShowSetups.def_of(&"last_plank")
	_check("show: last_plank is a show-me setup", last != null)
	if last == null:
		return
	sim = _sim_with(last, 1)
	_check("show: last_plank has sections at 8 8 1 8 8 8", _counts(sim) == [8, 8, 1, 8, 8, 8], str(_counts(sim)))
	_check("show: last_plank has 7 planks in hand", sim.span.in_hand(NightTypes.Part.PLANK) == 7)
	_check("show: last_plank starts at along 11.0, facing the far pier",
			sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -19.0)) and sim.yaw == 0.0, str(sim.warden.position))
	events = _advance(sim, 120)
	_check("show: last_plank, 120 ticks untouched: only the night's start and its first toll, no fault", _kinds(events) == FIRST_TICK
			and _faults.total() == 0, "%s %s" % [_kinds(events), _faults.codes()])
	# M2: strip the deck ahead: GD-68 from along 11.0, 4 m left: 192 ticks (3.2 s) onto section 4.
	sim = _sim_with(ShowSetups.def_of(&"last_plank"), 1)
	sim.set_view(0.0, -1.2)
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	var story: Array[NightEvent] = _advance(sim, 121 + 192)
	var edges: Array[int] = []
	for event: NightEvent in story:
		if event.kind == NightEvent.Kind.EDGING_STARTED or event.kind == NightEvent.Kind.EDGING_ENDED:
			edges.append(roundi(event.t * 60.0))
	_check("show: last_plank: the strip on 120 begins an edging that ends on 312 (3.2 s)", edges == [120, 312], str(edges))
	_check("show: last_plank: on section 4 after it", sim.warden.position.z + 30.0 > 15.0 and WardenRules.walking(sim),
			str(sim.warden.position))


func _test_readout_setups() -> void:
	# Story 1.7 Dev Notes, "Launch and shows": sections at 8, 5, 0 (open), fallen, 1 and 4 planks,
	# section 2's left rail stripped. In hand: 3 + 8 + 7 + 4 = 22 planks and 1 rope; lost with
	# section 4: 8 planks and 2 ropes (48 planks and 12 ropes in all).
	for show_name: StringName in [&"readout", &"readout_walk"]:
		var def: NightDef = ShowSetups.def_of(show_name)
		_check("show: %s is a show-me setup" % show_name, def != null)
		if def == null:
			continue
		var sim: NightSim = _sim_with(def, 1)
		_check("show: %s has sections at 8 5 0 0 1 4, section 4 fallen and section 3 open" % show_name,
				_counts(sim) == [8, 5, 0, 0, 1, 4] and sim.span.fallen(4) and not sim.span.fallen(3)
				and SpanRules.open(3, sim.span), str(_counts(sim)))
		var standing: int = 0
		for n: int in [1, 2, 3, 5, 6]:
			for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
				standing += 1 if sim.span.rail_standing(n, side) else 0
		_check("show: %s has section 2's left rail stripped and the other 9 standing" % show_name,
				not sim.span.rail_standing(2, NightTypes.Side.LEFT) and standing == 9, str(standing))
		_check("show: %s has 22 planks and 1 rope in hand, 8 planks and 2 ropes lost" % show_name,
				sim.span.in_hand(NightTypes.Part.PLANK) == 22 and sim.span.in_hand(NightTypes.Part.ROPE) == 1
				and sim.span.count_at(NightTypes.Part.PLANK, PartPlace.lost()) == 8
				and sim.span.count_at(NightTypes.Part.ROPE, PartPlace.lost()) == 2)
		# What the read-out shows under each standing section: 8, 5, 2 (open), 1, 4.
		var strengths: Array[int] = []
		for n: int in [1, 2, 3, 5, 6]:
			strengths.append(SpanRules.strength(n, sim.span))
		_check("show: %s's strengths read 8 5 2 1 4" % show_name, strengths == [8, 5, 2, 1, 4], str(strengths))
		_check("show: %s starts on the landing" % show_name, sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, 2.0)),
				str(sim.warden.position))
		var events: Array[NightEvent] = _advance(sim, 120)
		_check("show: %s, 120 ticks untouched: only the night's start and its first toll, no fault" % show_name,
				_kinds(events) == FIRST_TICK and _faults.total() == 0,
				"%s %s" % [_kinds(events), _faults.codes()])
	# On a shorter night only the sections it has (as span_counts_start()).
	var four: StartState = ShowSetups.readout_start(4)
	_check("show: readout on 4 sections keeps sections 2 and 3, the stripped rail and the fallen section 4",
			four.planks == {2: 5, 3: 0} and four.stripped_rails == [Vector2i(2, NightTypes.Side.LEFT)] and four.fallen == [4],
			"%s %s %s" % [four.planks, four.stripped_rails, four.fallen])
	var one: StartState = ShowSetups.readout_start(1)
	_check("show: readout on 1 section changes nothing", one.planks.is_empty() and one.stripped_rails.is_empty()
			and one.fallen.is_empty(), "%s %s %s" % [one.planks, one.stripped_rails, one.fallen])
	var sim4: NightSim = _sim_with(_def_with(four, 4), 1)
	_check("show: and builds with no fault", _faults.total() == 0 and _counts(sim4) == [8, 5, 0, 0], str(_faults.codes()))


func _test_readout_walk_is_what_the_read_out_shows() -> void:
	# AC 12 / M2: the two setups open on the same span, so the read-out can be compared with the
	# bridge on foot.
	var readout: NightSim = _sim_with(ShowSetups.def_of(&"readout"), 1)
	var walk: NightSim = _sim_with(ShowSetups.def_of(&"readout_walk"), 1)
	# values() holds what has fallen, creaks, groans and weighs; counts() the planks, the rails and
	# the parts in hand and lost. Both, or two setups differing in planks or a rail would pass.
	_check("show: readout and readout_walk start on the same span", readout.span.values() == walk.span.values()
			and readout.span.counts() == walk.span.counts(), "%s %s" % [readout.span.counts(), walk.span.counts()])
	# Written out, section by section (planks, LEFT rail, RIGHT rail), so the two cannot be wrong
	# together: 8, 5 with no LEFT rail, open, fallen (its 8 planks and 2 ropes lost), 1, 4.
	_check("show: readout_walk's planks and rails are the read-out's, written out",
			walk.span.counts().slice(0, 18) == [8, 1, 1, 5, 0, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 4, 1, 1],
			str(walk.span.counts()))
	# M2's walk: push toward the far pier from the landing. Sections 6 (4 planks) and 5 (1 plank) are
	# walked, the gap of section 4 is crossed, the open section 3 is edged, and section 2 is reached.
	var kinds: Array[NightEvent.Kind] = []
	for i: int in 1500:
		walk.set_move(Vector2(0.0, -1.0))
		kinds.append_array(_kinds(walk.advance()))
	_check("show: readout_walk: pushing on crosses section 4, edges section 3 and reaches the far pier's stop",
			kinds.count(NightEvent.Kind.CROSSING_ENDED) == 1 and kinds.count(NightEvent.Kind.EDGING_ENDED) == 1
			and walk.warden.position.z + 30.0 < 5.0 and WardenRules.walking(walk) and _faults.total() == 0,
			"%s %s" % [kinds, walk.warden.position])


func _test_a_setup_names_its_screen() -> void:
	# Story 1.7: a show-me setup opens the night or planning (AD-56). `readout` is the one that opens
	# planning; an unknown name has no screen.
	var tools: DebugTools = DebugTools.new()
	for show_name: String in ShowSetups.names():
		var want: StringName = &"planning" if show_name == "readout" else &"night"
		if show_name == "cry_gallery":
			want = &"gallery"
		_check("show: %s opens %s" % [show_name, want], ShowSetups.screen_of(StringName(show_name)) == want
				and tools.show_screen(StringName(show_name)) == want, str(ShowSetups.screen_of(StringName(show_name))))
	_check("show: an unknown name has no screen", ShowSetups.screen_of(&"no_such_show") == &""
			and tools.show_screen(&"no_such_show") == &"")
	_check("show: readout's list line says what it shows", ShowSetups.list_line(&"readout").begins_with("show: readout  the overhead read-out"),
			ShowSetups.list_line(&"readout"))
	_check("show: readout_walk's list line", ShowSetups.list_line(&"readout_walk").begins_with("show: readout_walk  the read-out's span on foot"),
			ShowSetups.list_line(&"readout_walk"))


func _test_cry_gallery_setup() -> void:
	# Story 2.1 D1: a third kind of screen, with no NightDef; AD-56's "a setup is a small NightDef"
	# does not hold for this one.
	_check("show: cry_gallery is a show-me setup", ShowSetups.names().has("cry_gallery"), str(ShowSetups.names()))
	_check("show: it has no def", ShowSetups.def_of(&"cry_gallery") == null)
	_check("show: its screen is the gallery", ShowSetups.screen_of(&"cry_gallery") == &"gallery")
	_check("show: its list line says what it shows", ShowSetups.list_line(&"cry_gallery")
			== "show: cry_gallery  every cry clip in turn, straight ahead at its measured gain (M1, M2 of story 2.1)",
			ShowSetups.list_line(&"cry_gallery"))
	# tools/ci.sh reads each line as `show: <name>  ...` and smoke-runs it.
	var line_rule: RegEx = RegEx.create_from_string("^show: ([a-z0-9_]+)( .*)?$")
	for show_name: String in ShowSetups.names():
		var found: RegExMatch = line_rule.search(ShowSetups.list_line(StringName(show_name)))
		_check("show: %s's list line is one CI can read" % show_name, found != null and found.get_string(1) == show_name)
	var tools: DebugTools = DebugTools.new()
	_check("show: the debug tools give no def and the gallery screen for it", tools.show_def(&"cry_gallery") == null
			and tools.show_screen(&"cry_gallery") == &"gallery")
	# Main asks for the node by call (boundary 4): a new gallery each time, holding the session.
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray())
	var first: Node = tools.make_gallery(session)
	var second: Node = tools.make_gallery(session)
	_check("show: make_gallery() gives a new CryGallery each time", first is CryGallery and second is CryGallery
			and first != second)
	_check("show: each gallery holds the session it was made for", (first as CryGallery).session == session
			and (second as CryGallery).session == session)
	first.free()
	second.free()
	# The compare page of story 2.1 is gone (DW-65, 2026-12-10): no setup of that name, and nothing
	# of the debug tools reads the ear test's folder.
	_check("show: there is no cry_compare setup any more", not ShowSetups.names().has("cry_compare")
			and ShowSetups.def_of(&"cry_compare") == null and ShowSetups.screen_of(&"cry_compare") == &"", str(ShowSetups.names()))


# --- Story 2.2 D15: the two cry setups ------------------------------------------------------------

## Each entry of `def` as [kind, section, side, pier, tick], in list order.
func _entries(def: NightDef) -> Array[Array]:
	var out: Array[Array] = []
	for entry: WarningStart in def.start.warnings:
		out.append([entry.kind, entry.section, entry.side, entry.pier, entry.tick])
	return out


## How many of `def`'s entries ask for their warning's first cry only (story 2.4 D6).
func _first_cry_only_count(def: NightDef) -> int:
	var count: int = 0
	for entry: WarningStart in def.start.warnings:
		if entry.first_cry_only:
			count += 1
	return count


## Runs `def` for `ticks` ticks and returns the tick and the sound of each SOUNDED: [[tick, sound], ...].
func _run_sounded(def: NightDef, ticks: int) -> Array[Array]:
	var sim: NightSim = _sim_with(def, 1)
	var out: Array[Array] = []
	for i: int in ticks:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.SOUNDED:
				out.append([i, event.sound])
	return out


## Runs `def` for `ticks` ticks and returns [the CRY_STARTED count, the most slots held at once,
## the tick of each CRY_STARTED].
func _run_cries(def: NightDef, ticks: int) -> Array:
	var sim: NightSim = _sim_with(def, 1)
	var cries: int = 0
	var most: int = 0
	var at: Array[int] = []
	for i: int in ticks:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.CRY_STARTED:
				cries += 1
				at.append(i)
		most = maxi(most, sim.dead.size())
	return [cries, most, at]


func _test_cry_turn_setup() -> void:
	# M1 of story 2.2: the warden mid section 4 (along 17.5: z -12.5) facing the far pier. A
	# Grappler's warning under the left rail of section 3 (5 m ahead, 2.5 m to the left), first on
	# tick 30, then every 390 ticks (6.5 s), 40 times.
	var def: NightDef = ShowSetups.def_of(&"cry_turn")
	_check("show: cry_turn is a show-me setup that opens the night", def != null and ShowSetups.screen_of(&"cry_turn") == &"night")
	if def == null:
		return
	_check("show: cry_turn's line names its check", ShowSetups.list_line(&"cry_turn").contains("M1 of story 2.2"),
			ShowSetups.list_line(&"cry_turn"))
	var want: Array[Array] = []
	for i: int in 40:
		want.append([NightTypes.DeadKind.GRAPPLER, 3, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30 + 390 * i])
	_check("show: cry_turn has 40 Grappler warnings at section 3's left rail, on tick 30 and every 390 after",
			_entries(def) == want, str(_entries(def).slice(0, 3)))
	_check("show: cry_turn changes nothing else of the span", def.start.planks.is_empty() and def.start.fallen.is_empty()
			and def.start.weights.is_empty() and def.start.stripped_rails.is_empty())
	var sim: NightSim = _sim_with(def, 1)
	_check("show: cry_turn starts mid section 4, facing the far pier", sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -12.5))
			and sim.yaw == 0.0 and sim.pitch == 0.0, str(sim.warden.position))
	# The whisper's place: 5 m ahead of the warden (toward the far pier, -Z) and 2.5 m to the left.
	var events: Array[NightEvent] = _advance(sim, 31)
	_check("show: cry_turn's first whisper is on tick 30", _kinds(events) == [NightEvent.Kind.NIGHT_STARTED,
			NightEvent.Kind.WARNING_STARTED, NightEvent.Kind.CRY_STARTED] and events[2].t == 0.5, str(_kinds(events)))
	var place: Vector3 = sim.geometry.cry_place(NightTypes.Level.BELOW, sim.dead[0].section, sim.dead[0].side, sim.dead[0].pier)
	_check("show: it is 5 m ahead of the warden and 2.5 m to the left, under the deck",
			is_equal_approx(place.z - sim.warden.position.z, -5.0) and is_equal_approx(place.x - sim.warden.position.x, -2.5)
			and place.y < 0.0, str(place))
	# 40 whispers in about 4 min 20 s, one slot at a time, then silence.
	var run: Array = _run_cries(def, 40 * 390 + 600)
	_check("show: cry_turn plays 40 whispers, never two warnings at once, the last on tick 15240", run[0] == 40 and run[1] == 1
			and (run[2] as Array)[39] == 15240, "%d %d" % [run[0], run[1]])
	# Story 2.4 D6: each of its warnings sounds its first cry only, so no rope sounds between whispers.
	_check("show: every one of cry_turn's 40 entries asks for its first cry only", _first_cry_only_count(def) == 40,
			str(_first_cry_only_count(def)))
	_check("show: cry_turn sounds no rope", _run_sounded(def, 40 * 390 + 600).is_empty())
	_check("show: building and running cry_turn reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_cry_rooms_setup() -> void:
	# M2 of story 2.2: the warden mid section 2 (along 7.5: z -22.5) facing the far pier, all three
	# places ahead. In turn, the first on tick 30: a whisper under the left rail of section 1, 510
	# ticks later a shriek over section 1, 420 ticks later a sob from the far pier; 12 rounds of
	# 1350 ticks (the whisper again 420 ticks after the sob).
	var def: NightDef = ShowSetups.def_of(&"cry_rooms")
	_check("show: cry_rooms is a show-me setup that opens the night", def != null and ShowSetups.screen_of(&"cry_rooms") == &"night")
	if def == null:
		return
	_check("show: cry_rooms' line names its check", ShowSetups.list_line(&"cry_rooms").contains("M2 of story 2.2"),
			ShowSetups.list_line(&"cry_rooms"))
	var want: Array[Array] = []
	for i: int in 12:
		want.append([NightTypes.DeadKind.GRAPPLER, 1, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30 + 1350 * i])
		want.append([NightTypes.DeadKind.DIVER, 1, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 540 + 1350 * i])
		want.append([NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 960 + 1350 * i])
	_check("show: cry_rooms has 12 rounds of a whisper (tick 30), a shriek (540) and a sob (960), 1350 ticks apart",
			_entries(def) == want, str(_entries(def).slice(0, 4)))
	_check("show: cry_rooms changes nothing else of the span", def.start.planks.is_empty() and def.start.fallen.is_empty()
			and def.start.weights.is_empty() and def.start.stripped_rails.is_empty())
	var sim: NightSim = _sim_with(def, 1)
	_check("show: cry_rooms starts mid section 2, facing the far pier", sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -22.5))
			and sim.yaw == 0.0 and sim.pitch == 0.0, str(sim.warden.position))
	# All three places are ahead of the warden (toward the far pier, -Z), so the rear shadow does
	# not colour the rooms: the rail and the deck 5 m on along the span, the pier 7.5 m on.
	var g: SpanGeometry = sim.geometry
	var z: float = sim.warden.position.z
	_check("show: the whisper and the shriek are 5 m ahead along the span, the pier's edge 7.5 m",
			is_equal_approx(7.5 - g.cry_along(NightTypes.Level.BELOW, 1, NightTypes.Pier.FAR), 5.0)
			and is_equal_approx(7.5 - g.cry_along(NightTypes.Level.ABOVE, 1, NightTypes.Pier.FAR), 5.0)
			and is_equal_approx(7.5 - g.cry_along(NightTypes.Level.INSIDE, 0, NightTypes.Pier.FAR), 7.5))
	_check("show: all three places are ahead of the warden", g.cry_place(NightTypes.Level.BELOW, 1, NightTypes.Side.LEFT,
			NightTypes.Pier.FAR).z < z and g.cry_place(NightTypes.Level.ABOVE, 1, NightTypes.Side.LEFT, NightTypes.Pier.FAR).z < z
			and g.cry_place(NightTypes.Level.INSIDE, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR).z < z)
	var run: Array = _run_cries(def, 12 * 1350 + 3000)
	# Story 2.4 D6: first cries only: no second shriek, no later sob, no rope.
	_check("show: every one of cry_rooms' 36 entries asks for its first cry only", _first_cry_only_count(def) == 36
			and def.start.warnings.size() == 36, str(_first_cry_only_count(def)))
	_check("show: cry_rooms sounds no rope", _run_sounded(def, 12 * 1350 + 3000).is_empty())
	_check("show: cry_rooms plays 36 cries with at most three warnings at once", run[0] == 36 and run[1] == 3,
			"%d %d" % [run[0], run[1]])
	_check("show: its first four cries are on ticks 30, 540, 960 and 1380", (run[2] as Array).slice(0, 4) == [30, 540, 960, 1380],
			str((run[2] as Array).slice(0, 4)))
	_check("show: building and running cry_rooms reports no fault", _faults.total() == 0, str(_faults.codes()))


# --- Story 2.3 D7: the distance setup ----------------------------------------------------------------

func _test_cry_distance_setup() -> void:
	# M1 and M2 of story 2.3: the warden on the landing's centre (along 32: z 2) facing the far pier.
	# Each round of 2580 ticks (43 s), the first on tick 30: the same whisper from under the left
	# rail of section 5, 570 ticks later of section 3, 570 later of section 1; 510 ticks later a
	# shriek over section 3; 420 later the whisper under section 3's left rail again. Six rounds.
	var def: NightDef = ShowSetups.def_of(&"cry_distance")
	_check("show: cry_distance is a show-me setup that opens the night, named by ShowSetups.CRY_DISTANCE", def != null
			and ShowSetups.screen_of(&"cry_distance") == &"night" and ShowSetups.CRY_DISTANCE == &"cry_distance")
	if def == null:
		return
	_check("show: cry_distance's line names its checks", ShowSetups.list_line(&"cry_distance").contains("M1 and M2 of story 2.3"),
			ShowSetups.list_line(&"cry_distance"))
	var grappler: int = NightTypes.DeadKind.GRAPPLER
	var diver: int = NightTypes.DeadKind.DIVER
	var left: int = NightTypes.Side.LEFT
	var far: int = NightTypes.Pier.FAR
	# The first two rounds, written out: [kind, section, side, pier, tick].
	var want: Array[Array] = [
		[grappler, 5, left, far, 30],
		[grappler, 3, left, far, 600],
		[grappler, 1, left, far, 1170],
		[diver, 3, left, far, 1680],
		[grappler, 3, left, far, 2100],
		[grappler, 5, left, far, 2610],
		[grappler, 3, left, far, 3180],
		[grappler, 1, left, far, 3750],
		[diver, 3, left, far, 4260],
		[grappler, 3, left, far, 4680],
	]
	_check("show: cry_distance's first two rounds: whispers at sections 5, 3 and 1, a shriek over 3, a whisper at 3",
			_entries(def).slice(0, 10) == want, str(_entries(def).slice(0, 10)))
	# And the other four the same, 2580 ticks apart: thirty entries in six rounds.
	for i: int in range(2, 6):
		for row: Array in want.slice(0, 5):
			want.append([row[0], row[1], row[2], row[3], (row[4] as int) + 2580 * i])
	_check("show: cry_distance has six rounds of 2580 ticks, thirty entries", _entries(def) == want and _entries(def).size() == 30,
			"%d %s" % [_entries(def).size(), _entries(def).slice(10, 15)])
	_check("show: cry_distance changes nothing else of the span", def.start.planks.is_empty() and def.start.fallen.is_empty()
			and def.start.weights.is_empty() and def.start.stripped_rails.is_empty())
	var sim: NightSim = _sim_with(def, 1)
	_check("show: cry_distance starts on the landing's centre, facing the far pier",
			sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, 2.0)) and sim.yaw == 0.0 and sim.pitch == 0.0,
			str(sim.warden.position))
	# From there (along 32) the three whispers are 9.5, 19.5 and 29.5 m along: 5.7, 11.7 and 15.0 dB
	# down (GDD: 0.6 dB per metre, up to 15 dB; 29.5 m would be 17.7 without the cap). So near to
	# middle is 6.0 dB and middle to far 3.3 dB. The shriek is 19.5 m along, as the middle whisper.
	var g: SpanGeometry = sim.geometry
	var feet_along: float = sim.warden.position.z + 30.0
	var metres: Array[float] = []
	var gains: Array[float] = []
	for section: int in [5, 3, 1]:
		metres.append(feet_along - g.cry_along(NightTypes.Level.BELOW, section, NightTypes.Pier.FAR))
		gains.append(CryMix.distance_db(metres[metres.size() - 1]))
	_check("show: the three whispers are 9.5, 19.5 and 29.5 m along from the warden", is_equal_approx(metres[0], 9.5)
			and is_equal_approx(metres[1], 19.5) and is_equal_approx(metres[2], 29.5), str(metres))
	_check("show: their distance gains are -5.7, -11.7 and -15.0 dB: steps of 6.0 and 3.3 dB", absf(gains[0] + 5.7) < 0.0001
			and absf(gains[1] + 11.7) < 0.0001 and absf(gains[2] + 15.0) < 0.0001 and absf(gains[0] - gains[1] - 6.0) < 0.0001
			and absf(gains[1] - gains[2] - 3.3) < 0.0001, str(gains))
	var shriek_metres: float = feet_along - g.cry_along(NightTypes.Level.ABOVE, 3, NightTypes.Pier.FAR)
	_check("show: the shriek over section 3 is 19.5 m along too, the same -11.7 dB",
			is_equal_approx(shriek_metres, 19.5) and absf(CryMix.distance_db(shriek_metres) + 11.7) < 0.0001,
			"%f %f" % [shriek_metres, CryMix.distance_db(shriek_metres)])
	# All of it is ahead of the warden; the whispers are a little to the left (the rail's line).
	var eye: Vector3 = sim.warden.position + Vector3(0.0, 1.6, 0.0)
	for section: int in [5, 3, 1]:
		var place: Vector3 = g.cry_place(NightTypes.Level.BELOW, section, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
		_check("show: the whisper at section %d is ahead of the warden, 2.5 m to the left" % section, place.z < eye.z
				and is_equal_approx(place.x, -2.5))
	# 30 cries in six rounds, at most two warnings at once (the Diver's 8 s and the last whisper),
	# the last cry on tick 30 + 2580 x 5 + 2070; then silence.
	var run: Array = _run_cries(def, 6 * 2580 + 600)
	_check("show: cry_distance plays 30 cries with at most two warnings at once, the last on tick 15000", run[0] == 30
			and run[1] == 2 and (run[2] as Array)[29] == 15000, "%d %d" % [run[0], run[1]])
	# Story 2.4 D6: first cries only: no second shriek inside the last whisper, no rope.
	_check("show: every one of cry_distance's 30 entries asks for its first cry only", _first_cry_only_count(def) == 30,
			str(_first_cry_only_count(def)))
	_check("show: cry_distance sounds no rope", _run_sounded(def, 6 * 2580 + 600).is_empty())
	_check("show: its first six cries are on ticks 30, 600, 1170, 1680, 2100 and 2610",
			(run[2] as Array).slice(0, 6) == [30, 600, 1170, 1680, 2100, 2610], str((run[2] as Array).slice(0, 6)))
	_check("show: building and running cry_distance reports no fault", _faults.total() == 0, str(_faults.codes()))


# --- Story 2.4 D16: the four warning setups ---------------------------------------------------------

## What the four warning setups share: a night, named in the list with its check, the warden
## mid-span on six sections (along 15: z -15) facing the far pier, nothing else of the span changed,
## and no entry asking for its first cry only (they play whole warnings).
func _check_warning_setup(show_name: StringName, check: String) -> NightDef:
	var def: NightDef = ShowSetups.def_of(show_name)
	_check("show: %s is a show-me setup that opens the night" % show_name, def != null and ShowSetups.screen_of(show_name) == &"night")
	if def == null:
		return null
	_check("show: %s's line names its check, %s" % [show_name, check], ShowSetups.list_line(show_name).contains(check),
			ShowSetups.list_line(show_name))
	_check("show: %s changes nothing else of the span" % show_name, def.start.planks.is_empty() and def.start.fallen.is_empty()
			and def.start.weights.is_empty() and def.start.stripped_rails.is_empty() and def.section_count == 6)
	var sim: NightSim = _sim_with(def, 1)
	_check("show: %s starts mid-span (along 15), facing the far pier" % show_name,
			sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -15.0)) and sim.yaw == 0.0 and sim.pitch == 0.0,
			str(sim.warden.position))
	_check("show: none of %s's entries asks for its first cry only" % show_name, _first_cry_only_count(def) == 0,
			str(_first_cry_only_count(def)))
	return def


func _test_warning_grappler_setup() -> void:
	# M1 of story 2.4: a Grappler under the left rail of section 2, on tick 30 and every 600 ticks
	# (10 s), 25 times. Each: a whisper, the rope 258 ticks later, ended after 360.
	var def: NightDef = _check_warning_setup(&"warning_grappler", "M1 of story 2.4")
	if def == null:
		return
	var want: Array[Array] = []
	for i: int in 25:
		want.append([NightTypes.DeadKind.GRAPPLER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30 + 600 * i])
	_check("show: warning_grappler's first two entries are a Grappler at section 2's left rail on ticks 30 and 630",
			_entries(def).slice(0, 2) == [[NightTypes.DeadKind.GRAPPLER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30],
			[NightTypes.DeadKind.GRAPPLER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 630]], str(_entries(def).slice(0, 2)))
	_check("show: warning_grappler has 25 of them, 600 ticks apart", _entries(def) == want, str(_entries(def).size()))
	# From the warden its rail is 7.5 m along and 2.5 m to the left: 0.6 dB a metre is 4.5 dB down.
	var sim: NightSim = _sim_with(def, 1)
	var place: Vector3 = sim.geometry.cry_place(NightTypes.Level.BELOW, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	_check("show: its rail is 7.5 m ahead of the warden along the span and 2.5 m to the left, under the deck",
			is_equal_approx(place.z - sim.warden.position.z, -7.5) and is_equal_approx(place.x, -2.5) and place.y < 0.0
			and absf(CryMix.distance_db(7.5) + 4.5) < 0.0001, str(place))
	var run: Array = _run_cries(def, 25 * 600 + 600)
	_check("show: warning_grappler plays 25 whispers, one warning at a time, the first two on ticks 30 and 630",
			run[0] == 25 and run[1] == 1 and (run[2] as Array).slice(0, 2) == [30, 630], "%d %d" % [run[0], run[1]])
	var ropes: Array[Array] = _run_sounded(def, 25 * 600 + 600)
	_check("show: and 25 ropes, each 258 ticks after its whisper (the first two on 288 and 888)", ropes.size() == 25
			and ropes.slice(0, 2) == [[288, &"rope_strained"], [888, &"rope_strained"]], str(ropes.slice(0, 2)))
	_check("show: building and running warning_grappler reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_warning_diver_setup() -> void:
	# M2 of story 2.4: a Diver over section 2, on tick 30 and every 720 ticks (12 s), 20 times. Each:
	# two shrieks 222 ticks apart, ended after 480.
	var def: NightDef = _check_warning_setup(&"warning_diver", "M2 of story 2.4")
	if def == null:
		return
	var want: Array[Array] = []
	for i: int in 20:
		want.append([NightTypes.DeadKind.DIVER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30 + 720 * i])
	_check("show: warning_diver's first two entries are a Diver over section 2 on ticks 30 and 750",
			_entries(def).slice(0, 2) == [[NightTypes.DeadKind.DIVER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30],
			[NightTypes.DeadKind.DIVER, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 750]], str(_entries(def).slice(0, 2)))
	_check("show: warning_diver has 20 of them, 720 ticks apart", _entries(def) == want, str(_entries(def).size()))
	var sim: NightSim = _sim_with(def, 1)
	var place: Vector3 = sim.geometry.cry_place(NightTypes.Level.ABOVE, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	_check("show: it is straight ahead of the warden, 7.5 m along, over the deck", is_equal_approx(place.z - sim.warden.position.z, -7.5)
			and is_equal_approx(place.x, 0.0) and place.y > 0.0, str(place))
	var run: Array = _run_cries(def, 20 * 720 + 600)
	_check("show: warning_diver plays 40 shrieks, one warning at a time, the first four on ticks 30, 252, 750 and 972",
			run[0] == 40 and run[1] == 1 and (run[2] as Array).slice(0, 4) == [30, 252, 750, 972], "%d %d %s" % [run[0], run[1],
			(run[2] as Array).slice(0, 4)])
	_check("show: warning_diver sounds no rope", _run_sounded(def, 20 * 720 + 600).is_empty())
	_check("show: building and running warning_diver reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_warning_nest_setup() -> void:
	# M3 of story 2.4: a nest in the far pier, on tick 30 and every 2700 ticks (45 s), 6 times. Each:
	# seven sobs, 0, 456, 872, 1249, 1586, 1884 and 2142 ticks in, ended after 2400.
	var def: NightDef = _check_warning_setup(&"warning_nest", "M3 of story 2.4")
	if def == null:
		return
	var want: Array[Array] = []
	for i: int in 6:
		want.append([NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30 + 2700 * i])
	_check("show: warning_nest's first two entries are a nest in the far pier on ticks 30 and 2730",
			_entries(def).slice(0, 2) == [[NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 30],
			[NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 2730]], str(_entries(def).slice(0, 2)))
	_check("show: warning_nest has 6 of them, 2700 ticks apart", _entries(def) == want, str(_entries(def).size()))
	# The far pier's end of the span is 15 m along from the warden: 9.0 dB down, straight ahead.
	var sim: NightSim = _sim_with(def, 1)
	var place: Vector3 = sim.geometry.cry_place(NightTypes.Level.INSIDE, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	_check("show: the far pier is straight ahead, its end of the span 15 m along: 9.0 dB down", is_equal_approx(place.x, 0.0)
			and place.z < sim.warden.position.z and is_equal_approx(sim.warden.position.z + 30.0, 15.0)
			and sim.geometry.cry_along(NightTypes.Level.INSIDE, 0, NightTypes.Pier.FAR) == 0.0
			and absf(CryMix.distance_db(15.0) + 9.0) < 0.0001, str(place))
	var run: Array = _run_cries(def, 6 * 2700 + 600)
	_check("show: warning_nest plays 42 sobs, one warning at a time", run[0] == 42 and run[1] == 1, "%d %d" % [run[0], run[1]])
	_check("show: its first round's sobs are on ticks 30, 486, 902, 1279, 1616, 1914 and 2172, the next round's first on 2730",
			(run[2] as Array).slice(0, 8) == [30, 486, 902, 1279, 1616, 1914, 2172, 2730], str((run[2] as Array).slice(0, 8)))
	_check("show: warning_nest sounds no rope", _run_sounded(def, 6 * 2700 + 600).is_empty())
	_check("show: building and running warning_nest reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_warning_tune_setup() -> void:
	# M4 of story 2.4: each round a Grappler under the left rail of section 2 (tick 30) and, 600 ticks
	# later, the one who keeps coming back under the same rail; rounds of 1200 ticks (20 s), 12 times.
	var def: NightDef = _check_warning_setup(&"warning_tune", "M4 of story 2.4")
	if def == null:
		return
	var grappler: int = NightTypes.DeadKind.GRAPPLER
	var returner: int = NightTypes.DeadKind.RETURNER
	var left: int = NightTypes.Side.LEFT
	var far: int = NightTypes.Pier.FAR
	_check("show: warning_tune's first two rounds: a Grappler (30), the returner (630), a Grappler (1230), the returner (1830), all at section 2's left rail",
			_entries(def).slice(0, 4) == [[grappler, 2, left, far, 30], [returner, 2, left, far, 630], [grappler, 2, left, far, 1230],
			[returner, 2, left, far, 1830]], str(_entries(def).slice(0, 4)))
	var want: Array[Array] = []
	for i: int in 12:
		want.append([grappler, 2, left, far, 30 + 1200 * i])
		want.append([returner, 2, left, far, 630 + 1200 * i])
	_check("show: warning_tune has 12 rounds of 1200 ticks, 24 entries", _entries(def) == want and _entries(def).size() == 24,
			str(_entries(def).size()))
	# What it sounds: a whisper, its rope, the tune, its rope, one warning at a time.
	var sim: NightSim = _sim_with(def, 1)
	var sounds: Array[Array] = []
	var most: int = 0
	for i: int in 12 * 1200 + 600:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.CRY_STARTED or event.kind == NightEvent.Kind.SOUNDED:
				sounds.append([i, event.sound, event.section, event.side])
		most = maxi(most, sim.dead.size())
	_check("show: its first round sounds a whisper (30), the rope (288), the tune (630) and the rope (888), all from section 2's left rail",
			sounds.slice(0, 4) == [[30, &"cry_below", 2, left], [288, &"rope_strained", 2, left], [630, &"tune", 2, left],
			[888, &"rope_strained", 2, left]], str(sounds.slice(0, 4)))
	_check("show: warning_tune sounds 48 times in all, one warning at a time", sounds.size() == 48 and most == 1,
			"%d %d" % [sounds.size(), most])
	_check("show: building and running warning_tune reports no fault", _faults.total() == 0, str(_faults.codes()))


# --- Story 2.5 D13, D14: the two new setups, and which nights play the wind --------------------------

## `def`'s timetable as plain rows: [wave, second, kind, section, side, pier].
func _timetable(def: NightDef) -> Array[Array]:
	var out: Array[Array] = []
	for entry: TimetableEntry in def.timetable:
		out.append([entry.wave, entry.at_s, entry.kind, entry.section, entry.side, entry.pier])
	return out


## What a cry from `place`, counted to `along` metres from the far pier, plays at for the warden of
## `sim`, eye 1.6 m up, facing the far pier: [dB under its clip's gain, dB of treble cut].
func _heard(sim: NightSim, place: Vector3, along: float) -> Array[float]:
	var eye: Vector3 = sim.warden.position + Vector3(0.0, 1.6, 0.0)
	var mix: CryMix.Mix = CryMix.mix(eye, Vector3(0.0, 0.0, -1.0), place, sim.geometry.world_z(along), 0.0, NO_WOUNDS)
	return [mix.gain_db, 40.0 * log(mix.shelf_gain) / log(10.0)]


func _test_four_warnings_setup() -> void:
	# M1 of story 2.5: each round (a wave of 50 s, 3000 ticks) five warnings due 0.5, 1.0, 1.5, 2.0
	# and 3.0 s in: a Grappler under the left rail of section 2, a Diver over section 5, a nest in
	# the far pier, the returner under the right rail of section 5, a Grappler under the right rail
	# of section 2. Five rounds. The warden mid-span.
	var def: NightDef = _check_warning_setup(&"four_warnings", "M1 of story 2.5")
	if def == null:
		return
	var grappler: int = NightTypes.DeadKind.GRAPPLER
	var diver: int = NightTypes.DeadKind.DIVER
	var nest: int = NightTypes.DeadKind.NEST
	var returner: int = NightTypes.DeadKind.RETURNER
	var left: int = NightTypes.Side.LEFT
	var right: int = NightTypes.Side.RIGHT
	var far: int = NightTypes.Pier.FAR
	_check("show: four_warnings' waves are 50 s long with the lull from 5 s, and it places no warning through its StartState",
			def.wave_s == 50.0 and def.lull_from_s == 5.0 and def.start.warnings.is_empty(), "%s %s" % [def.wave_s, def.lull_from_s])
	_check("show: four_warnings' first two waves: a Grappler (s2 left, 0.5 s), a Diver (s5, 1.0), a nest (far pier, 1.5), the returner (s5 right, 2.0), a Grappler (s2 right, 3.0), twice",
			_timetable(def).slice(0, 10) == [[1, 0.5, grappler, 2, left, far], [1, 1.0, diver, 5, left, far], [1, 1.5, nest, 0, left, far],
			[1, 2.0, returner, 5, right, far], [1, 3.0, grappler, 2, right, far],
			[2, 0.5, grappler, 2, left, far], [2, 1.0, diver, 5, left, far], [2, 1.5, nest, 0, left, far],
			[2, 2.0, returner, 5, right, far], [2, 3.0, grappler, 2, right, far]], str(_timetable(def).slice(0, 10)))
	var want: Array[Array] = []
	for wave: int in range(1, 6):
		want.append_array([[wave, 0.5, grappler, 2, left, far], [wave, 1.0, diver, 5, left, far], [wave, 1.5, nest, 0, left, far],
				[wave, 2.0, returner, 5, right, far], [wave, 3.0, grappler, 2, right, far]])
	_check("show: four_warnings has five such waves, 25 entries", _timetable(def) == want and _timetable(def).size() == 25,
			str(_timetable(def).size()))
	_check("show: its timetable has no problem (nothing is due in a lull)", WaveRules.timetable_problems(def).is_empty(),
			str(WaveRules.timetable_problems(def)))
	# Where each comes from, for the warden at along 15 on the centre line facing the far pier, and
	# what it plays at (GDD: 0.6 dB a metre along the span; behind, 2 dB quieter and 10 dB duller, by
	# (1 - cos) / 2 of the flat angle). The rails of section 2 are 7.5 m ahead and 2.5 m to a side:
	# 18.43 degrees off, 4.5 + 0.0513 dB down. The Diver over section 5 is 7.5 m along and straight
	# behind: 4.5 + 2.0. The far pier's end is 15 m along, straight ahead: 9.0. The right rail of
	# section 5 is 7.5 m behind and 2.5 m to the right: 161.57 degrees round, 4.5 + 1.9487 dB.
	var sim: NightSim = _sim_with(def, 1)
	var g: SpanGeometry = sim.geometry
	var heard: Array[Array] = [
		_heard(sim, g.cry_place(NightTypes.Level.BELOW, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR), 7.5),
		_heard(sim, g.cry_place(NightTypes.Level.ABOVE, 5, NightTypes.Side.LEFT, NightTypes.Pier.FAR), 22.5),
		_heard(sim, g.cry_place(NightTypes.Level.INSIDE, 0, NightTypes.Side.LEFT, NightTypes.Pier.FAR), 0.0),
		_heard(sim, g.cry_place(NightTypes.Level.BELOW, 5, NightTypes.Side.RIGHT, NightTypes.Pier.FAR), 22.5),
		_heard(sim, g.cry_place(NightTypes.Level.BELOW, 2, NightTypes.Side.RIGHT, NightTypes.Pier.FAR), 7.5),
	]
	var want_db: Array[float] = [-4.5513, -6.5, -9.0, -6.4487, -4.5513]
	var want_treble: Array[float] = [-0.2566, -10.0, 0.0, -9.7434, -0.2566]
	var off: PackedStringArray = []
	for i: int in 5:
		if absf((heard[i][0] as float) - want_db[i]) > 0.001 or absf((heard[i][1] as float) - want_treble[i]) > 0.001:
			off.append("warning %d: %.4f dB, treble %.4f" % [i + 1, heard[i][0], heard[i][1]])
	_check("show: from the warden the five play 4.55, 6.50, 9.00, 6.45 and 4.55 dB down, the two behind 10.0 and 9.7 dB duller",
			off.is_empty(), str(off))
	var ahead_left: Vector3 = g.cry_place(NightTypes.Level.BELOW, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	var behind_right: Vector3 = g.cry_place(NightTypes.Level.BELOW, 5, NightTypes.Side.RIGHT, NightTypes.Pier.FAR)
	_check("show: the first Grappler is ahead to the left, the returner behind to the right, each 7.5 m along",
			is_equal_approx(ahead_left.z - sim.warden.position.z, -7.5) and is_equal_approx(ahead_left.x, -2.5)
			and is_equal_approx(behind_right.z - sim.warden.position.z, 7.5) and is_equal_approx(behind_right.x, 2.5))
	# The night itself: in each wave the five start on W + 30, 120, 210, 300 and 391, and four
	# WARNING_HELD come on W + 60, 90, 120 and 180. The nest, the last to end, ends on W + 2610,
	# 390 ticks (6.5 s) before the next wave.
	var starts: Array[Array] = []
	var holds: Array[int] = []
	var ends: Array[int] = []
	var most: int = 0
	for i: int in 5 * 3000 + 600:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.WARNING_STARTED:
				starts.append([i, event.dead_kind, event.section, event.side])
			elif event.kind == NightEvent.Kind.WARNING_HELD:
				holds.append(i)
			elif event.kind == NightEvent.Kind.WARNING_ENDED:
				ends.append(i)
		most = maxi(most, sim.dead.size())
	_check("show: the first round's five start on ticks 30, 120, 210, 300 and 391, in due order",
			starts.slice(0, 5) == [[30, grappler, 2, left], [120, diver, 5, left], [210, nest, 0, left], [300, returner, 5, right],
			[391, grappler, 2, right]], str(starts.slice(0, 5)))
	_check("show: the second round's on 3030, 3120, 3210, 3300 and 3391",
			starts.slice(5, 10) == [[3030, grappler, 2, left], [3120, diver, 5, left], [3210, nest, 0, left],
			[3300, returner, 5, right], [3391, grappler, 2, right]], str(starts.slice(5, 10)))
	var start_ticks: Array[int] = []
	for start: Array in starts:
		start_ticks.append(start[0])
	var want_ticks: Array[int] = []
	var want_holds: Array[int] = []
	for round_index: int in 5:
		for after: int in [30, 120, 210, 300, 391]:
			want_ticks.append(round_index * 3000 + after)
		for after: int in [60, 90, 120, 180]:
			want_holds.append(round_index * 3000 + after)
	_check("show: 25 warnings start in five rounds, each round as the first", start_ticks == want_ticks, str(start_ticks))
	_check("show: 20 WARNING_HELD, four a round, on the round's ticks 60, 90, 120 and 180", holds == want_holds, str(holds))
	_check("show: four sound at once and never five; the last of all ends on tick 14610", most == 4 and ends.size() == 25
			and ends.max() == 14610 and sim.dead.is_empty() and sim.waves.held.is_empty(), "%d %d" % [most, ends.size()])
	# The fifth comes in 6.02 s after the first (391 - 30 = 361 ticks), 91 ticks after the fourth.
	# Every start against the one before it, all 24 pairs.
	var closest: int = 1 << 30
	for i: int in range(1, start_ticks.size()):
		closest = mini(closest, start_ticks[i] - start_ticks[i - 1])
	_check("show: no two of the 25 start within 90 ticks (the closest two are 90 apart), and the fifth 91 ticks after the fourth",
			start_ticks.size() == 25 and closest == 90 and start_ticks[4] - start_ticks[3] == 91, str(closest))
	_check("show: building and running four_warnings reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_ambience_setup() -> void:
	# M2 of story 2.5: the warden mid section 1 (along 2.5: z -27.5) facing the far pier. The wind
	# alone for 10 s; then a Grappler's first cry from under the left rail of section 6, on tick 600
	# and every 900 ticks (15 s), 16 times.
	var def: NightDef = ShowSetups.def_of(&"ambience")
	_check("show: ambience is a show-me setup that opens the night", def != null and ShowSetups.screen_of(&"ambience") == &"night")
	if def == null:
		return
	_check("show: ambience's line names its check", ShowSetups.list_line(&"ambience").contains("M2 of story 2.5"),
			ShowSetups.list_line(&"ambience"))
	var want: Array[Array] = []
	for i: int in 16:
		want.append([NightTypes.DeadKind.GRAPPLER, 6, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 600 + 900 * i])
	_check("show: ambience's first two entries are a Grappler at section 6's left rail on ticks 600 and 1500",
			_entries(def).slice(0, 2) == [[NightTypes.DeadKind.GRAPPLER, 6, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 600],
			[NightTypes.DeadKind.GRAPPLER, 6, NightTypes.Side.LEFT, NightTypes.Pier.FAR, 1500]], str(_entries(def).slice(0, 2)))
	_check("show: ambience has 16 of them, 900 ticks apart", _entries(def) == want, str(_entries(def).size()))
	_check("show: every one of them asks for its first cry only", _first_cry_only_count(def) == 16, str(_first_cry_only_count(def)))
	_check("show: ambience has no timetable and changes nothing else of the span", def.timetable.is_empty()
			and def.start.planks.is_empty() and def.start.fallen.is_empty() and def.start.weights.is_empty()
			and def.start.stripped_rails.is_empty() and def.section_count == 6)
	var sim: NightSim = _sim_with(def, 1)
	_check("show: ambience starts mid section 1 (along 2.5), facing the far pier", sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, -27.5))
			and sim.yaw == 0.0 and sim.pitch == 0.0, str(sim.warden.position))
	# The rail of section 6 is 25 m along behind the warden (its middle is along 27.5) and 2.5 m to the
	# left: 174.29 degrees round. The quietest and dullest a cry can be: the 15 dB cap and 1.995 dB of
	# shadow, 16.995 dB down, and 9.975 dB duller above 2 kHz.
	var place: Vector3 = sim.geometry.cry_place(NightTypes.Level.BELOW, 6, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	_check("show: the whisper's rail is 25 m behind the warden along the span and 2.5 m to the left, under the deck",
			is_equal_approx(place.z - sim.warden.position.z, 25.0) and is_equal_approx(place.x, -2.5) and place.y < 0.0, str(place))
	var heard: Array[float] = _heard(sim, place, 27.5)
	_check("show: it plays 16.995 dB down (the cap of 15 and 1.995 of shadow) and 9.975 dB duller above 2 kHz",
			absf(heard[0] + 16.995) < 0.001 and absf(heard[1] + 9.975) < 0.001, str(heard))
	_check("show: 25 m is the distance cap: 15.0 dB", absf(CryMix.distance_db(25.0) + 15.0) < 0.0001)
	var run: Array = _run_cries(def, 16 * 900 + 600)
	_check("show: ambience plays 16 whispers, one warning at a time, the first on tick 600 (10 s of wind alone) and the last on 14100",
			run[0] == 16 and run[1] == 1 and (run[2] as Array)[0] == 600 and (run[2] as Array)[15] == 14100, "%d %d" % [run[0], run[1]])
	_check("show: ambience sounds no rope", _run_sounded(def, 16 * 900 + 600).is_empty())
	_check("show: building and running ambience reports no fault", _faults.total() == 0, str(_faults.codes()))


func _test_which_nights_play_the_wind() -> void:
	# Story 2.5 AC 5 and D13: every night plays the wind from its first tick, but for the seven
	# listening setups of stories 2.2 to 2.4, which play none until their speaker listens are in
	# (DW-75). Each setup that opens the night screen, as a real night screen prepared by the debug
	# tools under its name; and a night with no setup (`--start=night`), prepared under no name.
	_check("bed: the setups that play no wind are the seven listening setups of stories 2.2 to 2.4", ShowSetups.NO_BED == NO_BED,
			str(ShowSetups.NO_BED))
	_check("bed: each of them is a setup that opens the night", NO_BED.all(func(show_name: StringName) -> bool:
		return ShowSetups.names().has(String(show_name)) and ShowSetups.screen_of(show_name) == &"night"))
	InputActions.register()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null,
			FakeSounds.good())
	var with_bed: PackedStringArray = []
	var silent: PackedStringArray = []
	var wrong: PackedStringArray = []
	var cases: Array[StringName] = [&""]
	for show_name: String in ShowSetups.names():
		if ShowSetups.screen_of(StringName(show_name)) == &"night":
			cases.append(StringName(show_name))
	for show_name: StringName in cases:
		EngineGlobals.apply()
		var port: SubViewport = SubViewport.new()
		root.add_child(port)
		var night: Node = NightScene.instantiate()
		var def: NightDef = ShowSetups.def_of(show_name) if show_name != &"" else NightDefs.one_night()
		night.call(&"setup", session, def, 1)
		DebugTools.new().prepare_night(night, show_name)
		port.add_child(night)
		var bed: AudioStreamPlayer = (night.call(&"ambience_audio") as AmbienceAudio).player()
		if bed.playing:
			wrong.append("%s: the bed plays before the night's first tick" % show_name)
		night.call(&"_physics_process", 1.0 / 60.0)
		if bed.playing:
			with_bed.append(show_name)
			if bed.stream != session.sounds.stream_for(FakeSounds.WIND_CLIP) or bed.bus != &"Ambience":
				wrong.append("%s: the bed plays something else than the wind on Ambience" % show_name)
		else:
			silent.append(show_name)
		root.remove_child(port)
		port.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
	_check("bed: twenty-seven nights were opened: one with no setup, and the twenty-six setups that open the night", cases.size() == 27,
			str(cases.size()))
	_check("bed: the seven listening setups play no wind after their first tick", silent == PackedStringArray(["cry_turn", "cry_rooms",
			"cry_distance", "warning_grappler", "warning_diver", "warning_nest", "warning_tune"]), str(silent))
	_check("bed: the other twenty play it: a night with no setup, the ten older nights, four_warnings, ambience, ally_calls, caption, the three cue setups, toll and loop",
			with_bed == PackedStringArray(["", "span_counts", "walk", "walk_close", "strip", "forearm", "overload", "fall_under", "gaps",
			"last_plank", "readout_walk", "four_warnings", "ambience", "ally_calls", "caption", "lantern_cues", "gate_cues",
			"cues_everywhere", "toll", "loop"]), str(with_bed))
	_check("bed: nothing plays before a night's first tick, and what plays is the wind on Ambience", wrong.is_empty(), str(wrong))


## Every ALLY_CALLED and ALLY_CALL_DROPPED of a night of `def` run for `ticks` ticks with the view
## at `yaw`, each [tick, kind, line, dead kind, section].
func _run_calls(def: NightDef, ticks: int, yaw: float = 0.0) -> Array[Array]:
	var sim: NightSim = _sim_with(def, 1)
	sim.set_view(yaw, 0.0)
	var out: Array[Array] = []
	for i: int in ticks:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.ALLY_CALLED or event.kind == NightEvent.Kind.ALLY_CALL_DROPPED:
				out.append([i, event.kind, event.id, event.dead_kind, event.section])
	return out


func _test_ally_calls_setup() -> void:
	# M1 to M5 of story 2.6 (D19): six waves of 30 s (1800 ticks), the lull from 20 s. Each wave: a
	# Grappler under the left rail of section 2 at 1.0 s and a Diver over section 5 at 10.0 s; wave 2
	# also a nest in the far pier at 19.0 s. The warden mid-span, facing the far pier.
	var def: NightDef = _check_warning_setup(&"ally_calls", "M1 to M5 of story 2.6")
	if def == null:
		return
	var grappler: int = NightTypes.DeadKind.GRAPPLER
	var diver: int = NightTypes.DeadKind.DIVER
	var nest: int = NightTypes.DeadKind.NEST
	var left: int = NightTypes.Side.LEFT
	var far: int = NightTypes.Pier.FAR
	var called: int = NightEvent.Kind.ALLY_CALLED
	_check("show: ally_calls' waves are 30 s long with the lull from 20 s; it has the ally, and its StartState places no warning and no line",
			def.wave_s == 30.0 and def.lull_from_s == 20.0 and def.ally_calls and def.start.warnings.is_empty()
			and def.start.lines.is_empty(), "%s %s" % [def.wave_s, def.lull_from_s])
	var want: Array[Array] = []
	for wave: int in range(1, 7):
		want.append([wave, 1.0, grappler, 2, left, far])
		want.append([wave, 10.0, diver, 5, left, far])
		if wave == 2:
			want.append([wave, 19.0, nest, 0, left, far])
	_check("show: ally_calls has six waves of a Grappler (s2 left, 1.0 s) and a Diver (s5, 10.0 s), the second with a nest (far pier, 19.0 s): 13 entries",
			_timetable(def) == want and _timetable(def).size() == 13, str(_timetable(def)))
	_check("show: its timetable has no problem (nothing is due in a lull)", WaveRules.timetable_problems(def).is_empty(),
			str(WaveRules.timetable_problems(def)))
	# Their due ticks, written out: wave n's clock starts on (n - 1) x 1800.
	var due: Array[int] = []
	for entry: TimetableEntry in def.timetable:
		due.append(WaveRules.due_tick(entry, def))
	_check("show: they are due on 60 and 600, 1860, 2400 and 2940, 3660 and 4200, 5460 and 6000, 7260 and 7800, 9060 and 9600",
			due == [60, 600, 1860, 2400, 2940, 3660, 4200, 5460, 6000, 7260, 7800, 9060, 9600], str(due))
	# The night, standing still and facing the far pier: every warning of waves 1 to 3 is called 2 s
	# in; from wave 4 the whispers ahead (18 degrees to the left) are faced and get no call, and the
	# Divers straight behind are called 4 s in. Nothing waits and nothing is dropped.
	var calls: Array[Array] = _run_calls(def, 11000)
	_check("show: facing the far pier, the calls come on 180, 720, 1980, 2520, 3060, 3780, 4320, then on 6240, 8040 and 9840",
			calls == [[180, called, &"ally_below", grappler, 2], [720, called, &"ally_above", diver, 5],
			[1980, called, &"ally_below", grappler, 2], [2520, called, &"ally_above", diver, 5], [3060, called, &"ally_inside", nest, 0],
			[3780, called, &"ally_below", grappler, 2], [4320, called, &"ally_above", diver, 5],
			[6240, called, &"ally_above", diver, 5], [8040, called, &"ally_above", diver, 5], [9840, called, &"ally_above", diver, 5]],
			str(calls))
	# Turned to face the town for the whole night, it is the other way round from wave 4 on: the
	# Divers behind are now faced, and the whispers are called 4 s in (5700, 7500, 9300).
	calls = _run_calls(def, 11000, PI)
	var late: Array[Array] = calls.filter(func(entry: Array) -> bool: return (entry[0] as int) > 5400)
	_check("show: facing the town, waves 1 to 3 are called as before, and from wave 4 the whispers are, on 5700, 7500 and 9300",
			calls.size() == 10 and calls[6] == [4320, called, &"ally_above", diver, 5]
			and late == [[5700, called, &"ally_below", grappler, 2], [7500, called, &"ally_below", grappler, 2],
			[9300, called, &"ally_below", grappler, 2]], str(calls))
	# Where the two come from, for the warden at along 15 on the centre line: the rail 7.5 m ahead and
	# 2.5 m to the left (18.43 degrees off straight ahead, inside 45), the Diver 7.5 m behind.
	var sim: NightSim = _sim_with(def, 1)
	var rail: Vector3 = sim.geometry.cry_place(NightTypes.Level.BELOW, 2, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	var over: Vector3 = sim.geometry.cry_place(NightTypes.Level.ABOVE, 5, NightTypes.Side.LEFT, NightTypes.Pier.FAR)
	_check("show: the Grappler's rail is 7.5 m ahead and 2.5 m to the left, the Diver 7.5 m straight behind",
			is_equal_approx(rail.z - sim.warden.position.z, -7.5) and is_equal_approx(rail.x, -2.5)
			and is_equal_approx(over.z - sim.warden.position.z, 7.5) and is_equal_approx(over.x, 0.0), "%s %s" % [rail, over])
	# The nest's 40 s end on tick 5340, a second before wave 4 begins on 5400; the last warning of
	# all, wave 6's Diver, ends on 10080.
	var ends: Array[int] = []
	var most: int = 0
	for i: int in 11000:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.WARNING_ENDED:
				ends.append(i)
		most = maxi(most, sim.dead.size())
	_check("show: the nest ends on 5340, the last Diver on 10080; two warnings sound at once at most",
			ends.has(5340) and ends.back() == 10080 and ends.size() == 13 and most == 2, "%s %d" % [ends, most])
	_check("show: ally_calls ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_caption_setup() -> void:
	# M6 to M9 of story 2.6 (D20): no warning; the ally says its six lines in table order, the first
	# on tick 60 and one every 300 ticks, eight times over: 48 lines. The warden mid-span.
	var def: NightDef = _check_warning_setup(&"caption", "M6 to M9 of story 2.6")
	if def == null:
		return
	_check("show: caption has no warning and no timetable", def.start.warnings.is_empty() and def.timetable.is_empty())
	_check("show: its line says that the wind plays and the town's bell rings", ShowSetups.list_line(&"caption").contains("wind")
			and ShowSetups.list_line(&"caption").contains("bell"), ShowSetups.list_line(&"caption"))
	var lines: Array[Array] = []
	for entry: AllyLineStart in def.start.lines:
		lines.append([entry.line, entry.tick])
	_check("show: its first round is the six lines on ticks 60, 360, 660, 960, 1260 and 1560", lines.slice(0, 6)
			== [[&"ally_below", 60], [&"ally_above", 360], [&"ally_inside", 660], [&"lesson_open", 960], [&"lesson_yes", 1260],
			[&"lesson_again", 1560]], str(lines.slice(0, 6)))
	var want: Array[Array] = []
	for round_index: int in 8:
		var at: int = 60 + round_index * 1800
		for line: StringName in [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]:
			want.append([line, at])
			at += 300
	_check("show: caption has eight such rounds of 1800 ticks, 48 lines", lines == want and lines.size() == 48, str(lines.size()))
	# The night: each line is said on its own tick (none waits, none is dropped), and its caption
	# shows for 120 ticks, the long one for 180: on tick 1000 the long line's caption shows.
	var sim: NightSim = _sim_with(def, 1)
	var said: Array[Array] = []
	var shown_ticks: Dictionary[StringName, int] = {}
	var at_1000: StringName = &"none"
	for i: int in 8 * 1800 + 200:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.ALLY_CALLED:
				said.append([event.id, i])
			elif event.kind == NightEvent.Kind.ALLY_CALL_DROPPED or event.kind == NightEvent.Kind.WARNING_STARTED:
				said.append([&"unexpected", i])
		var showing: StringName = AllyRules.caption(sim.ally, sim.ticks)
		if showing != &"" and i < 1800:
			shown_ticks[showing] = shown_ticks.get(showing, 0) + 1
		if i == 1000:
			at_1000 = showing
	_check("show: every line is said on its own tick; nothing waits, is dropped or warns", said == want, str(said.size()))
	_check("show: in the first round each caption shows 120 ticks, the long line's 180", shown_ticks == {&"ally_below": 120,
			&"ally_above": 120, &"ally_inside": 120, &"lesson_open": 180, &"lesson_yes": 120, &"lesson_again": 120}, str(shown_ticks))
	_check("show: on tick 1000 the long line's caption shows", at_1000 == &"lesson_open", str(at_1000))
	_check("show: caption ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_the_caption_night_starts_with_the_forearm_raised() -> void:
	# D20: the debug tools queue two commands for `caption`: Holds to Press once, then a press of the
	# forearm's button. After the night's first two ticks the forearm is raised with no input held;
	# Tab (a press in Press once) lowers it and raises it again. Since story 2.7 (D3, D21) eleven other
	# setups get one command, their cue mode (_test_which_cue_mode_each_night_opens_in); the rest, and
	# a night with no setup, get none.
	InputActions.register()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null,
			FakeSounds.good())
	var cases: Array[StringName] = [&""]
	for show_name: String in ShowSetups.names():
		if ShowSetups.screen_of(StringName(show_name)) == &"night":
			cases.append(StringName(show_name))
	var raised: PackedStringArray = []
	var press_once: PackedStringArray = []
	var commanded: PackedStringArray = []
	for show_name: StringName in cases:
		EngineGlobals.apply()
		var port: SubViewport = SubViewport.new()
		root.add_child(port)
		var night: Node = NightScene.instantiate()
		var def: NightDef = ShowSetups.def_of(show_name) if show_name != &"" else NightDefs.one_night()
		night.call(&"setup", session, def, 1)
		DebugTools.new().prepare_night(night, show_name)
		port.add_child(night)
		var sim: NightSim = night.get(&"_sim") as NightSim
		night.call(&"_physics_process", 1.0 / 60.0)
		if not sim.commands.is_empty():
			commanded.append(show_name)
		night.call(&"_physics_process", 1.0 / 60.0)
		if sim.hands.forearm_raised:
			raised.append(show_name)
		if sim.holds == NightTypes.Holds.PRESS_ONCE:
			press_once.append(show_name)
		if show_name == &"caption":
			var hands: HandsView = night.get_node_or_null("Warden/Camera3D/Hands") as HandsView
			_check("caption night: its first tick took two commands: Holds to Press once, then the forearm's press",
					commanded.has("caption") and hands != null and hands.visible)
			night.call(&"command", NightCommand.press(NightTypes.HandInput.FOREARM))
			night.call(&"_physics_process", 1.0 / 60.0)
			_check("caption night: a press of Tab lowers the forearm", not sim.hands.forearm_raised)
			night.call(&"command", NightCommand.release(NightTypes.HandInput.FOREARM))
			night.call(&"command", NightCommand.press(NightTypes.HandInput.FOREARM))
			night.call(&"_physics_process", 1.0 / 60.0)
			_check("caption night: and the next press raises it again", sim.hands.forearm_raised)
		root.remove_child(port)
		port.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
	_check("caption night: twenty-seven nights were opened", cases.size() == 27, str(cases.size()))
	_check("caption night: only caption starts with the forearm raised", raised == PackedStringArray(["caption"]), str(raised))
	_check("caption night: only caption is a Press once night", press_once == PackedStringArray(["caption"]), str(press_once))
	_check("caption night: caption, the ten listening setups and cues_everywhere were sent a command by the debug tools, and no other",
			commanded == PackedStringArray(["cry_turn", "cry_rooms", "cry_distance", "warning_grappler", "warning_diver", "warning_nest",
			"warning_tune", "four_warnings", "ambience", "ally_calls", "caption", "cues_everywhere"]), str(commanded))


func _test_every_night_the_game_can_open_has_the_ally() -> void:
	# Story 2.6 D1 (Sonlm, 2026-12-16: "Put the ally in all of them"): the one night and every
	# show-me setup that is a night have ally_calls true; the nine older listening setups too.
	_check("ally: the one night has the ally", NightDefs.one_night().ally_calls)
	var nights: PackedStringArray = []
	var without: PackedStringArray = []
	for show_name: String in ShowSetups.names():
		var def: NightDef = ShowSetups.def_of(StringName(show_name))
		if def == null:
			continue
		nights.append(show_name)
		if not def.ally_calls:
			without.append(show_name)
	_check("ally: 27 setups have a night (every one but the cry gallery)", nights.size() == 27 and not nights.has("cry_gallery"),
			str(nights.size()))
	_check("ally: every setup's night has the ally", without.is_empty(), str(without))
	for show_name: StringName in [&"cry_turn", &"cry_rooms", &"cry_distance", &"warning_grappler", &"warning_diver", &"warning_nest",
			&"warning_tune", &"four_warnings", &"ambience"]:
		_check("ally: the older listening setup %s has the ally" % show_name, ShowSetups.def_of(show_name).ally_calls)
	# What that sounds in the first of them (D1): in cry_turn every whisper is called 2 s in, on ticks
	# 150, 540 and 930 for the first three.
	var calls: Array[Array] = _run_calls(ShowSetups.def_of(&"cry_turn"), 1000)
	_check("ally: in cry_turn the first three whispers are called on ticks 150, 540 and 930", calls.size() == 3
			and calls[0][0] == 150 and calls[1][0] == 540 and calls[2][0] == 930 and calls[0][2] == &"ally_below", str(calls))
	# In four_warnings' first wave the five warnings (beginning on ticks 30 to 391) get five calls,
	# on 150, 288, 426, 564 and 702 (below, above, inside, below, below): the first two fall among the
	# five beginnings, the other three after them.
	calls = _run_calls(ShowSetups.def_of(&"four_warnings"), 1000)
	var first_wave: Array[Array] = []
	for entry: Array in calls:
		first_wave.append([entry[0], entry[2]])
	_check("ally: in four_warnings' first wave the calls come on 150, 288, 426, 564 and 702: below, above, inside, below, below",
			first_wave == [[150, &"ally_below"], [288, &"ally_above"], [426, &"ally_inside"], [564, &"ally_below"], [702, &"ally_below"]],
			str(first_wave))


## The entries of one of the three cue setups (story 2.7 D21), written out: five rounds of 4500 ticks,
## each a Grappler (60) and the returner (1260) under the left and right rails of `rails`, a Diver (600)
## over `deck` and a nest (1800) in `pier`.
func _cue_entries(rails: int, deck: int, pier: int) -> Array[Array]:
	var out: Array[Array] = []
	for round_start: int in [0, 4500, 9000, 13500, 18000]:
		out.append([NightTypes.DeadKind.GRAPPLER, rails, NightTypes.Side.LEFT, NightTypes.Pier.FAR, round_start + 60])
		out.append([NightTypes.DeadKind.DIVER, deck, NightTypes.Side.LEFT, NightTypes.Pier.FAR, round_start + 600])
		out.append([NightTypes.DeadKind.RETURNER, rails, NightTypes.Side.RIGHT, NightTypes.Pier.FAR, round_start + 1260])
		out.append([NightTypes.DeadKind.NEST, 0, NightTypes.Side.LEFT, pier, round_start + 1800])
	return out


## Every change of what is shown and of the flame's target over `ticks` ticks of `def` with nobody
## moving, in the cue mode `mode`: [tick, the cues, the lean's dead id].
func _run_cues(def: NightDef, ticks: int, mode: NightTypes.CueMode) -> Array[Array]:
	var sim: NightSim = _sim_with(def, 1)
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, mode))
	var out: Array[Array] = []
	for i: int in ticks:
		sim.advance()
		var words: PackedStringArray = []
		for one: CuePointer in CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks):
			words.append("%s_%d %s" % [one.cue, one.dead_id, NightTypes.CueShow.find_key(one.show)])
		var line: Array = [i, ", ".join(words), LightRules.lean_target(sim.dead, sim.warden.position, sim.def.carried_lantern,
				sim.cue_mode, sim.geometry)]
		if out.is_empty() or out.back()[1] != line[1] or out.back()[2] != line[2]:
			out.append(line)
	return out


## What the three cue setups have in common: a night of its own name with the ally, a full span, no
## timetable, whole warnings and no fault. Null when there is no such setup.
func _check_cue_setup(show_name: StringName, checks: String, along: float) -> NightDef:
	var def: NightDef = ShowSetups.def_of(show_name)
	_check("show: %s is a show-me setup that opens the night" % show_name, def != null and ShowSetups.screen_of(show_name) == &"night")
	if def == null:
		return null
	_check("show: %s's line names its checks and says that the ally calls, the wind plays and the town's bell rings" % show_name,
			ShowSetups.list_line(show_name).contains(checks) and ShowSetups.list_line(show_name).contains("ally")
			and ShowSetups.list_line(show_name).contains("wind") and ShowSetups.list_line(show_name).contains("bell"),
			ShowSetups.list_line(show_name))
	_check("show: %s has a full span, no timetable, whole warnings and the ally" % show_name, def.timetable.is_empty()
			and def.start.planks.is_empty() and def.start.fallen.is_empty() and def.start.weights.is_empty()
			and def.start.stripped_rails.is_empty() and def.section_count == 6 and _first_cry_only_count(def) == 0 and def.ally_calls)
	var no_state: bool = def.start.warnings.all(func(entry: WarningStart) -> bool:
		return entry.lesson_cue == NightTypes.LessonCue.NONE)
	_check("show: no warning of %s has a cue state of the lesson" % show_name, no_state)
	var sim: NightSim = _sim_with(def, 1)
	_check("show: %s starts at along %.1f, facing the far pier" % [show_name, along],
			sim.warden.position.is_equal_approx(Vector3(0.0, 0.0, along - 30.0)) and sim.yaw == 0.0 and sim.pitch == 0.0,
			str(sim.warden.position))
	return def


func _test_lantern_cues_setup() -> void:
	# M1 to M8 of story 2.7: mid-span with the lantern; section 3's rails (3.54 m), its deck (2.5 m) and
	# the far pier (15 m).
	var def: NightDef = _check_cue_setup(&"lantern_cues", "M1 to M8 of story 2.7", 15.0)
	if def == null:
		return
	_check("show: lantern_cues has the lantern", def.carried_lantern)
	_check("show: lantern_cues' 20 warnings: four in each of five rounds of 75 s", _entries(def) == _cue_entries(3, 3, NightTypes.Pier.FAR),
			str(_entries(def)))
	# Standing still: the first three show and the flame leans to each; the nest, 15 m off, does neither.
	var got: Array[Array] = _run_cues(def, 4570, NightTypes.CueMode.IN_THE_LIGHT)
	_check("show: lantern_cues, one round with no step taken: the rope shakes, the slats turn, the rope sways, and the flame leans to each",
			got == [[0, "", 0], [60, "ropes_shake_1 SHOWN", 1], [420, "", 0], [600, "fog_swirls_2 SHOWN", 2], [1080, "", 0],
			[1260, "ropes_sway_3 SHOWN", 3], [1620, "", 0], [4560, "ropes_shake_5 SHOWN", 5]], str(got))
	# A step or two back (0.62 m) puts the rails out of the light: 20 ticks of walking are 1.17 m.
	var sim: NightSim = _sim_with(ShowSetups.def_of(&"lantern_cues"), 1)
	_advance(sim, 100)
	sim.set_move(Vector2(0.0, 1.0))
	_advance(sim, 20)
	_check("show: lantern_cues: a few steps back toward the town during the whisper hide its sign", sim.dead.size() == 1
			and CueRules.pointers(sim.dead, sim.warden.position, true, sim.cue_mode, sim.geometry, sim.ticks).is_empty())
	_check("show: lantern_cues ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_gate_cues_setup() -> void:
	# M9 and M10 of story 2.7: on the middle of section 6 with no lantern.
	var def: NightDef = _check_cue_setup(&"gate_cues", "M9 and M10 of story 2.7", 27.5)
	if def == null:
		return
	_check("show: gate_cues has no lantern", not def.carried_lantern)
	var want: Array[Array] = _cue_entries(6, 6, NightTypes.Pier.TOWN)
	for round_start: int in [0, 4500, 9000, 13500, 18000]:
		want.append([NightTypes.DeadKind.GRAPPLER, 5, NightTypes.Side.LEFT, NightTypes.Pier.FAR, round_start + 960])
	_check("show: gate_cues' 25 warnings: section 6's four and the town pier's, and one under section 5 in each round", _entries(def) == want,
			str(_entries(def)))
	var got: Array[Array] = _run_cues(def, 4570, NightTypes.CueMode.IN_THE_LIGHT)
	_check("show: gate_cues, one round: all four show by the gate's light, the whisper under section 5 (dead 3) never, and nothing leans",
			got == [[0, "", 0], [60, "ropes_shake_1 SHOWN", 0], [420, "", 0], [600, "fog_swirls_2 SHOWN", 0], [1080, "", 0],
			[1260, "ropes_sway_4 SHOWN", 0], [1620, "", 0], [1800, "dust_falls_5 SHOWN", 0], [4200, "", 0], [4560, "ropes_shake_6 SHOWN", 0]],
			str(got))
	_check("show: gate_cues ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_cues_everywhere_setup() -> void:
	# M11 of story 2.7: mid-span with the lantern and every sign far off: section 1's rails (12.5 m
	# along), section 5's deck (7.5 m behind), the far pier (15 m).
	var def: NightDef = _check_cue_setup(&"cues_everywhere", "M11 of story 2.7", 15.0)
	if def == null:
		return
	_check("show: cues_everywhere has the lantern", def.carried_lantern)
	_check("show: cues_everywhere's 20 warnings: section 1's rails, section 5's deck, the far pier",
			_entries(def) == _cue_entries(1, 5, NightTypes.Pier.FAR), str(_entries(def)))
	var got: Array[Array] = _run_cues(def, 4570, NightTypes.CueMode.EVERYWHERE)
	_check("show: cues_everywhere, one round: every sign is self-lit, and the flame leans to each", got == [[0, "", 0],
			[60, "ropes_shake_1 SELF_LIT", 1], [420, "", 0], [600, "fog_swirls_2 SELF_LIT", 2], [1080, "", 0],
			[1260, "ropes_sway_3 SELF_LIT", 3], [1620, "", 0], [1800, "dust_falls_4 SELF_LIT", 4], [4200, "", 0],
			[4560, "ropes_shake_5 SELF_LIT", 5]], str(got))
	# In the light the same night shows nothing from mid-span: every sign is out of the lantern's reach.
	_check("show: in the mode In the light nothing would show from mid-span", _run_cues(ShowSetups.def_of(&"cues_everywhere"), 4570,
			NightTypes.CueMode.IN_THE_LIGHT) == [[0, "", 0]])
	_check("show: cues_everywhere ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_which_cue_mode_each_night_opens_in() -> void:
	# Story 2.7 D3, D21: after its first tick each of the ten listening setups is in Ears only,
	# cues_everywhere in Everywhere, and every other night, one with no setup too, In the light. As real
	# night screens prepared by the debug tools. And D4: who has a lantern, in the def and in the hand.
	_check("mode: the setups that run in Ears only are the ten listening setups", ShowSetups.EARS_ONLY == EARS_ONLY, str(ShowSetups.EARS_ONLY))
	InputActions.register()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null,
			FakeSounds.good())
	var modes: Dictionary[int, Array] = {NightTypes.CueMode.IN_THE_LIGHT: [], NightTypes.CueMode.EVERYWHERE: [], NightTypes.CueMode.EARS_ONLY: []}
	var no_lantern: PackedStringArray = []
	var wrong: PackedStringArray = []
	var cases: Array[StringName] = [&""]
	for show_name: String in ShowSetups.names():
		if ShowSetups.screen_of(StringName(show_name)) == &"night":
			cases.append(StringName(show_name))
	for show_name: StringName in cases:
		EngineGlobals.apply()
		var port: SubViewport = SubViewport.new()
		root.add_child(port)
		var night: Node = NightScene.instantiate()
		var def: NightDef = ShowSetups.def_of(show_name) if show_name != &"" else NightDefs.one_night()
		night.call(&"setup", session, def, 1)
		DebugTools.new().prepare_night(night, show_name)
		port.add_child(night)
		night.call(&"_physics_process", 1.0 / 60.0)
		var sim: NightSim = night.get(&"_sim") as NightSim
		modes[sim.cue_mode].append(String(show_name))
		if not def.carried_lantern:
			no_lantern.append(show_name)
		if (night.call(&"lantern_view") != null) != def.carried_lantern:
			wrong.append(show_name)
		root.remove_child(port)
		port.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
	_check("mode: twenty-seven nights were opened", cases.size() == 27, str(cases.size()))
	_check("mode: the ten listening setups are in Ears only after their first tick", modes[NightTypes.CueMode.EARS_ONLY] == ["cry_turn",
			"cry_rooms", "cry_distance", "warning_grappler", "warning_diver", "warning_nest", "warning_tune", "four_warnings", "ambience",
			"ally_calls"], str(modes))
	_check("mode: cues_everywhere alone is in Everywhere", modes[NightTypes.CueMode.EVERYWHERE] == ["cues_everywhere"], str(modes))
	_check("mode: the other sixteen are In the light", modes[NightTypes.CueMode.IN_THE_LIGHT] == ["", "span_counts", "walk",
			"walk_close", "strip", "forearm", "overload", "fall_under", "gaps", "last_plank", "readout_walk", "caption", "lantern_cues",
			"gate_cues", "toll", "loop"], str(modes))
	_check("lantern: every night but gate_cues has one in its def", no_lantern == PackedStringArray(["gate_cues"]), str(no_lantern))
	_check("lantern: and it is in the hand exactly in those", wrong.is_empty(), str(wrong))
	_check("lantern: readout's def has one too (its span is walked as readout_walk)", ShowSetups.def_of(&"readout").carried_lantern)


func _test_toll_setup() -> void:
	# M1 to M3 of story 2.8 (D13): mid-span facing the far pier, four waves of 20 s (1200 ticks), each tolled, and
	# nothing else: no warning and no line of the ally's, so nothing but the bell is counted.
	var def: NightDef = _check_warning_setup(&"toll", "M1 to M3 of story 2.8")
	if def == null:
		return
	_check("show: toll's line names what sounds in it, the bell and the wind, and the board", ShowSetups.list_line(&"toll").contains("bell")
			and ShowSetups.list_line(&"toll").contains("wind") and ShowSetups.list_line(&"toll").contains("board"),
			ShowSetups.list_line(&"toll"))
	_check("show: toll has four tolled waves of 20 s with the lull from 10 s, which is no problem", def.tolled_waves == 4
			and def.wave_s == 20.0 and def.lull_from_s == 10.0 and WaveRules.toll_problem(def).is_empty(),
			"%d %s %s" % [def.tolled_waves, def.wave_s, def.lull_from_s])
	_check("show: toll has no warning, no timetable and no line of the ally's", def.start.warnings.is_empty()
			and def.timetable.is_empty() and def.start.lines.is_empty())
	# Five waves' worth of night: four tolls, and nothing in the fifth. [tick, kind, its number].
	var struck: int = NightEvent.Kind.BELL_STRUCK
	var chalked: int = NightEvent.Kind.TALLY_CHALKED
	var got: Array[Array] = []
	var sim: NightSim = _sim_with(def, 1)
	for i: int in 6000:
		for event: NightEvent in sim.advance():
			if event.kind != NightEvent.Kind.NIGHT_STARTED:
				got.append([i, event.kind, roundi(event.amount)])
	_check("show: it tolls 1, 2, 3 and 4 as its waves begin, with a tally each, and nothing else happens in 100 s", got == [
			[0, struck, 1], [0, chalked, 1],
			[1200, struck, 1], [1290, struck, 2], [1290, chalked, 2],
			[2400, struck, 1], [2490, struck, 2], [2580, struck, 3], [2580, chalked, 3],
			[3600, struck, 1], [3690, struck, 2], [3780, struck, 3], [3870, struck, 4], [3870, chalked, 4]], str(got))
	_check("show: toll ran with no fault", _faults.total() == 0, str(_faults.codes()))


func _test_which_nights_toll() -> void:
	# Story 2.8 D3 (Sonlm, 2026-12-22: "Keep the bell out of them"): the ten listening setups toll nothing, as
	# their speaker listens are owed (DW-75). Every other night the game can open tolls: the one night and
	# fifteen setups its six waves (GD-23), `toll` its four, and `loop` (story 3.0) its one. By the def, and by the night's first tick.
	var six: PackedStringArray = []
	var none: PackedStringArray = []
	var other: Array[Array] = []
	var wrong: PackedStringArray = []
	for show_name: String in ShowSetups.names():
		var def: NightDef = ShowSetups.def_of(StringName(show_name))
		if def == null:
			continue
		if def.tolled_waves == 6:
			six.append(show_name)
		elif def.tolled_waves == 0:
			none.append(show_name)
		else:
			other.append([show_name, def.tolled_waves])
		var first: Array[NightEvent.Kind] = _kinds(_sim_with(def, 1).advance())
		if first.has(NightEvent.Kind.BELL_STRUCK) != (def.tolled_waves > 0) or first.has(NightEvent.Kind.TALLY_CHALKED) != (def.tolled_waves > 0) \
				or not WaveRules.toll_problem(def).is_empty() or _faults.total() != 0:
			wrong.append("%s: %s %s" % [show_name, first, _faults.codes()])
	_check("tolls: the one night tolls its six waves", NightDefs.one_night().tolled_waves == 6)
	_check("tolls: the ten listening setups toll nothing", none == PackedStringArray(EARS_ONLY), str(none))
	_check("tolls: toll tolls its four waves and loop its one", other == [["toll", 4], ["loop", 1]], str(other))
	_check("tolls: the other fifteen toll six", six == PackedStringArray(["span_counts", "walk", "walk_close", "strip", "forearm",
			"overload", "fall_under", "gaps", "last_plank", "readout", "readout_walk", "caption", "lantern_cues", "gate_cues",
			"cues_everywhere"]), str(six))
	_check("tolls: each night rings on its first tick exactly when it tolls, with no fault", wrong.is_empty(), str(wrong))


func _test_loop_setup() -> void:
	# Story 3.0: what Sonlm plays. Untouched, twelve Grapplers climb up and walk into the town, and nothing fails.
	var def: NightDef = ShowSetups.def_of(&"loop")
	_check("show: loop is the one night's span with the dead that arrive, a trapdoor on section 4 and one tolled wave",
			def.dead_arrive and def.section_count == 6 and def.start.trapdoors == ([4] as Array[int]) and def.tolled_waves == 1)
	var others: Array[TimetableEntry] = def.timetable.filter(func(one: TimetableEntry) -> bool:
		return not one.rolled or one.wave != 1 or one.kind != NightTypes.DeadKind.GRAPPLER)
	_check("show: loop asks for twelve Grapplers in its one wave, each on a rail the night picks", def.timetable.size() == 12
			and others.is_empty(), str(def.timetable.size()))
	var line: String = ShowSetups.list_line(&"loop")
	_check("show: loop's line names the three inputs", line.contains("left mouse") and line.contains("right mouse") and line.contains("1 held"), line)
	var sim: NightSim = _sim_with(def, 1)
	_check("show: loop starts beside the pin with two ropes in hand and the trapdoor flat", sim.span.in_hand(NightTypes.Part.ROPE) == 2
			and sim.span.has_trapdoor(4) and not sim.span.trap_down(4) and absf(sim.warden.position.z + 9.0) < 0.001, str(sim.warden.position))
	var crossed: int = 0
	var rails: Dictionary[Vector2i, bool] = {}
	for i: int in 9000:
		for event: NightEvent in sim.advance():
			if event.kind == NightEvent.Kind.DEAD_CROSSED:
				crossed += 1
			elif event.kind == NightEvent.Kind.HOOK_LANDED:
				rails[Vector2i(event.section, event.side)] = true
	_check("show: loop left alone, all twelve are in the town within 150 s and every window is dark", crossed == 12
			and sim.windows_lit == 0 and sim.dead.is_empty(), "%d %d" % [crossed, sim.windows_lit])
	_check("show: loop's hooks land on more than three rails, none of section 5 or 6", rails.size() > 3
			and rails.keys().all(func(rail: Vector2i) -> bool: return rail.x <= 4), str(rails.keys()))
	_check("show: loop ran with no fault", _faults.total() == 0, str(_faults.codes()))
