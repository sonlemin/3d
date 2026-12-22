## The cues of the warnings (story 2.7 AC 2, 3; D6 to D11; CueRules): the architecture's table of
## when a cue shows, and which of the dead have one on a tick. The expected values are written out:
## the table as a dictionary, the ticks from the GDD's lengths (6 s is 360 ticks), the places from the
## span's sizes. A warning is set up by a StartState and run by ticks and commands.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const HIDDEN: NightTypes.CueShow = NightTypes.CueShow.HIDDEN
const SHOWN: NightTypes.CueShow = NightTypes.CueShow.SHOWN
const SELF_LIT: NightTypes.CueShow = NightTypes.CueShow.SELF_LIT
const NightScene := preload("res://watch/night/night.tscn")

## D7's table for a cue with no lesson state: class -> what it is [In the light lit, In the light
## dark, Everywhere lit, Everywhere dark, Ears only lit, Ears only dark]: h hidden, s shown, l
## self-lit. HELD is hidden and REVEALED self-lit in every one of the 30 cells each.
const TABLE: Dictionary[String, String] = {
	"POINTER": "shllhh",
	"PHYSICAL": "shshsh",
	"PHYSICAL_GLOW": "shslsh",
	"ALWAYS": "ssssss",
	"EVERYWHERE_ONLY": "hhsshh",
}
const LETTERS: Dictionary[String, String] = {"h": "HIDDEN", "s": "SHOWN", "l": "SELF_LIT"}


func _before_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()
	EngineGlobals.apply()
	InputActions.register()


func _after_all() -> void:
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()
	FakeSounds.clear()


func _night_def(warnings: Array[WarningStart], along: float, carried: bool = true, sections: int = 6) -> NightDef:
	var start: StartState = StartState.new()
	start.warnings = warnings
	start.warden_along = along
	var def: NightDef = _def_with(start, sections)
	def.carried_lantern = carried
	return def


func _pointers(sim: NightSim) -> Array[CuePointer]:
	return CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks)


## A pointer list in words: `ropes_shake#1 SHOWN run 0`, one for each.
func _words(pointers: Array[CuePointer]) -> PackedStringArray:
	var out: PackedStringArray = []
	for one: CuePointer in pointers:
		out.append("%s#%d %s run %d" % [one.cue, one.dead_id, NightTypes.CueShow.find_key(one.show), one.run])
	return out


func _mode(sim: NightSim, mode: NightTypes.CueMode) -> void:
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, mode))


func _test_the_table() -> void:
	_check("table: there are five classes, three modes and three lesson states", NightTypes.Cue.size() == 5
			and NightTypes.CueMode.size() == 3 and NightTypes.LessonCue.size() == 3 and TABLE.size() == 5)
	var cells: int = 0
	for class_key: String in NightTypes.Cue.keys():
		for mode_key: String in NightTypes.CueMode.keys():
			for lit: bool in [true, false]:
				for lesson_key: String in NightTypes.LessonCue.keys():
					var at: int = ["IN_THE_LIGHT", "EVERYWHERE", "EARS_ONLY"].find(mode_key) * 2 + (0 if lit else 1)
					var want: String = LETTERS[TABLE[class_key][at]]
					if lesson_key == "HELD":
						want = "HIDDEN"
					elif lesson_key == "REVEALED":
						want = "SELF_LIT"
					var got: NightTypes.CueShow = CueRules.show(NightTypes.Cue[class_key], lit, NightTypes.CueMode[mode_key],
							NightTypes.LessonCue[lesson_key])
					var yes: bool = CueRules.is_shown(NightTypes.Cue[class_key], lit, NightTypes.CueMode[mode_key],
							NightTypes.LessonCue[lesson_key])
					cells += 1
					_check("table: %s, %s, %s, %s: %s" % [class_key, mode_key, "lit" if lit else "dark", lesson_key, want],
							NightTypes.CueShow.find_key(got) == want and yes == (want != "HIDDEN"),
							"%s %s" % [NightTypes.CueShow.find_key(got), yes])
	_check("table: all 90 cells were asked", cells == 90, str(cells))


func _test_each_kinds_cue() -> void:
	# The warden stands mid-span (along 15) and the warnings are at section 3 (its middle along 12.5):
	# the rails' points are 3.54 m off, the deck's 2.5 m: all inside the lantern's 4 m.
	var cases: Array[Array] = [
		[WarningStart.grappler(3, LEFT, 5), 15.0, &"ropes_shake", NightTypes.Level.BELOW, 3, LEFT, FAR],
		[WarningStart.returner(3, RIGHT, 5), 15.0, &"ropes_sway", NightTypes.Level.BELOW, 3, RIGHT, FAR],
		[WarningStart.diver(3, 5), 15.0, &"fog_swirls", NightTypes.Level.ABOVE, 3, LEFT, FAR],
		[WarningStart.nest(FAR, 5), 3.0, &"dust_falls", NightTypes.Level.INSIDE, 0, LEFT, FAR],
		[WarningStart.nest(TOWN, 5), 27.0, &"dust_falls", NightTypes.Level.INSIDE, 0, LEFT, TOWN],
	]
	for case: Array in cases:
		var entry: WarningStart = case[0]
		var sim: NightSim = _sim_with(_night_def([entry], case[1]), 1)
		var label: String = "cue: %s" % NightTypes.DeadKind.find_key(entry.kind)
		_advance(sim, 5)
		_check("%s: none before its tick" % label, _pointers(sim).is_empty())
		sim.advance()
		var got: Array[CuePointer] = _pointers(sim)
		_check("%s: one pointer on the tick it starts" % label, got.size() == 1, str(_words(got)))
		if got.size() != 1:
			continue
		var one: CuePointer = got[0]
		_check("%s: %s, SHOWN, of dead 1, with its level and its place" % [label, case[2]], one.cue == case[2] and one.show == SHOWN
				and one.dead_id == 1 and one.level == case[3] and one.section == case[4] and one.side == case[5] and one.pier == case[6],
				"%s %d %d %d %d" % [_words(got), one.level, one.section, one.side, one.pier])
		_check("%s: its run is 0 on that tick" % label, one.run == 0, str(one.run))
		sim.advance()
		_check("%s: and 1 on the next" % label, _pointers(sim).size() == 1 and _pointers(sim)[0].run == 1, str(_words(_pointers(sim))))
		_check("%s: no fault" % label, _faults.total() == 0, str(_faults.codes()))


func _test_it_shows_for_the_whole_warning() -> void:
	# D9: begun on tick T and lasting N ticks, the cue is there on the ticks T to T + N - 1. GDD: 360,
	# 480, 2400 and 360 ticks; with its first cry only, the same.
	var cases: Array[Array] = [
		[WarningStart.grappler(3, LEFT, 30), 15.0, 360], [WarningStart.diver(3, 30), 15.0, 480],
		[WarningStart.nest(FAR, 30), 3.0, 2400], [WarningStart.returner(3, LEFT, 30), 15.0, 360],
		[WarningStart.grappler(3, LEFT, 30).with_first_cry_only(), 15.0, 360],
		[WarningStart.nest(FAR, 30).with_first_cry_only(), 3.0, 2400],
	]
	for case: Array in cases:
		var entry: WarningStart = case[0]
		var length: int = case[2]
		var sim: NightSim = _sim_with(_night_def([entry], case[1]), 1)
		var ticks_with: Array[int] = []
		var runs_right: bool = true
		for tick: int in 30 + length + 5:
			sim.advance()
			var got: Array[CuePointer] = _pointers(sim)
			if not got.is_empty():
				ticks_with.append(tick)
				runs_right = runs_right and got.size() == 1 and got[0].run == tick - 30 and got[0].left == 30 + length - tick
		var label: String = "%s%s" % [NightTypes.DeadKind.find_key(entry.kind), ", first cry only" if entry.first_cry_only else ""]
		_check("whole warning: %s: on every tick from 30 to %d, and on no other" % [label, 30 + length - 1],
				ticks_with == Array(range(30, 30 + length), TYPE_INT, &"", null),
				"%d ticks, %s to %s" % [ticks_with.size(), ticks_with.min(), ticks_with.max()])
		_check("whole warning: %s: its run counts up by one each tick, and what is left down to 1" % label, runs_right)


func _test_walking_the_lantern_away_and_back() -> void:
	# A Diver over section 3, its point at along 12.5. The warden walks from along 15 toward the town
	# at full speed (3.5 / 60 m a tick) and back: the pointer goes on the first tick the feet are more
	# than 4 m from the point (along 16.5) and comes back on the first tick they are not.
	var sim: NightSim = _sim_with(_night_def([WarningStart.diver(3, 0)], 15.0), 1)
	sim.set_move(Vector2(0.0, 1.0))
	var changes: Array[Array] = []
	var had: bool = false
	for tick: int in 100:
		if tick == 50:
			sim.set_move(Vector2(0.0, -1.0))
		sim.advance()
		var has: bool = not _pointers(sim).is_empty()
		if has != had:
			changes.append([tick, has])
			had = has
	# On tick t the feet have made t + 1 steps: 15 + 0.058333 x 26 = 16.517 on tick 25, the first past
	# 16.5. On tick 49 they are at 17.917; back at 16.459 after 25 steps more, on tick 74.
	_check("walking: shown from tick 0, gone on tick 25, back on tick 74", changes == [[0, true], [25, false], [74, true]], str(changes))
	_check("walking: no fault", _faults.total() == 0, str(_faults.codes()))


func _test_the_gates_light_shows_it() -> void:
	# On the last section and at the town pier the gate's light is enough: with the warden at the far
	# end, lantern or none.
	for sections: int in [6, 4]:
		for carried: bool in [true, false]:
			var warnings: Array[WarningStart] = [WarningStart.grappler(sections, LEFT, 0), WarningStart.nest(TOWN, 90),
					WarningStart.diver(sections, 180), WarningStart.diver(sections - 1, 270)]
			var sim: NightSim = _sim_with(_night_def(warnings, 1.0, carried, sections), 1)
			_advance(sim, 271)
			var got: PackedStringArray = _words(_pointers(sim))
			_check("gate: %d sections, %s: the last section's rail and deck and the town pier show, the section before it does not"
					% [sections, "with the lantern" if carried else "no lantern"], sim.dead.size() == 4 and got == PackedStringArray([
					"ropes_shake#1 SHOWN run 270", "dust_falls#2 SHOWN run 180", "fog_swirls#3 SHOWN run 90"]), str(got))
	# With no lantern a warning right beside the feet has no cue away from the gate.
	var dark: NightSim = _sim_with(_night_def([WarningStart.diver(3, 0)], 12.5, false), 1)
	_advance(dark, 1)
	_check("gate: with no lantern a warning over the feet on section 3 has none", dark.dead.size() == 1 and _pointers(dark).is_empty())


func _test_the_far_piers_point_is_the_spans_end() -> void:
	# D6: judged at the span's end (along 0), not at the pier's centre 2 m beyond it: lit with the feet
	# at along 4.0, where the centre is 6 m away, and dark at along 4.05.
	for case: Array in [[4.0, 1], [4.05, 0]]:
		var sim: NightSim = _sim_with(_night_def([WarningStart.nest(FAR, 0)], case[0]), 1)
		sim.advance()
		_check("far pier: with the feet at along %.2f its dust %s" % [case[0], "shows" if case[1] == 1 else "does not show"],
				_pointers(sim).size() == case[1], str(_words(_pointers(sim))))


func _test_the_cue_mode() -> void:
	# From along 15: section 3's Diver is lit, section 1's Grappler is not (12.7 m off).
	var sim: NightSim = _sim_with(_night_def([WarningStart.diver(3, 0), WarningStart.grappler(1, LEFT, 90)], 15.0), 1)
	_advance(sim, 100)
	_check("mode: In the light: the lit one alone", _words(_pointers(sim)) == PackedStringArray(["fog_swirls#1 SHOWN run 99"]),
			str(_words(_pointers(sim))))
	_mode(sim, NightTypes.CueMode.EVERYWHERE)
	sim.advance()
	_check("mode: Everywhere: the lit one and the dark one both SELF_LIT, in the order they started", _words(_pointers(sim))
			== PackedStringArray(["fog_swirls#1 SELF_LIT run 100", "ropes_shake#2 SELF_LIT run 10"]), str(_words(_pointers(sim))))
	_mode(sim, NightTypes.CueMode.EARS_ONLY)
	sim.advance()
	_check("mode: Ears only: none, though two are sounding", _pointers(sim).is_empty() and sim.dead.size() == 2)
	_mode(sim, NightTypes.CueMode.IN_THE_LIGHT)
	sim.advance()
	_check("mode: back In the light: the lit one again", _words(_pointers(sim)) == PackedStringArray(["fog_swirls#1 SHOWN run 102"]),
			str(_words(_pointers(sim))))


func _test_the_lessons_states() -> void:
	# D8: HELD: no cue where light falls. REVEALED: self-lit, in the dark and in the light, whatever
	# the mode.
	for mode_key: String in NightTypes.CueMode.keys():
		for section: int in [3, 1]:
			for state_key: String in ["HELD", "REVEALED"]:
				var entry: WarningStart = WarningStart.diver(section, 0).with_lesson_cue(NightTypes.LessonCue[state_key])
				var sim: NightSim = _sim_with(_night_def([entry], 15.0), 1)
				_mode(sim, NightTypes.CueMode[mode_key])
				sim.advance()
				var want: PackedStringArray = []
				if state_key == "REVEALED":
					want.append("fog_swirls#1 SELF_LIT run 0")
				_check("lesson: %s, %s, %s: %s" % [state_key, mode_key, "in the light" if section == 3 else "in the dark",
						"self-lit" if state_key == "REVEALED" else "none"], sim.dead.size() == 1 and _words(_pointers(sim)) == want,
						str(_words(_pointers(sim))))


func _test_only_a_warning_has_a_cue_and_its_class_is_its_rows() -> void:
	# D9: the phase is asked. Only WARNING exists until epic 3, so one of the dead in no known phase is
	# built by hand for the pure function.
	var sim: NightSim = _sim_with(_night_def([], 15.0), 1)
	var other: DeadState = DeadState.new()
	other.id = 7
	other.kind = NightTypes.DeadKind.DIVER
	other.section = 3
	other.ticks_left = 100
	@warning_ignore("int_as_enum_without_match")
	other.phase = -1 as DeadState.Phase
	_check("phase: one of the dead that is not in its warning phase has no cue", CueRules.pointers([other], sim.warden.position, true,
			NightTypes.CueMode.EVERYWHERE, sim.geometry, sim.ticks).is_empty())
	# The class comes from the sound's row, not from this rule: every row that is a cry is a POINTER
	# today, so nothing the rule returns can tell the two apart. The script's own text can: the class is
	# named in the table's arm and nowhere else.
	var text: String = FileAccess.get_file_as_string("res://watch/sim/cue_rules.gd")
	_check("class: cue_rules.gd names Cue.POINTER once, in the table, and reads SoundCues.CUE_CLASS", text.count("Cue.POINTER") == 1
			and text.contains("SoundCues.CUE_CLASS"), str(text.count("Cue.POINTER")))
	text = FileAccess.get_file_as_string("res://watch/sim/light_rules.gd")
	_check("class: light_rules.gd names no cue class, none of the five", text.contains("SoundCues.CUE_CLASS") and text.count("NightTypes.Cue.") == 0)


func _test_the_cues_do_not_need_the_sound() -> void:
	# AC 3: the cue comes from the sim's state, never from whether audio is playing. What the night screen
	# DRAWS (its cue views' own list) is on every tick what the rule lists for a bare sim, which has no
	# audio node: in a night whose cries play, and in one that has no cry clip to play.
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = FakeCries.library(listed, FakeCries.table_for(listed))
	cries.discover()
	for library: WatchCryLibrary in [cries, null]:
		var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), library, FakeSounds.good())
		var port: SubViewport = SubViewport.new()
		port.size = Vector2i(1280, 720)
		root.add_child(port)
		var night: Node = NightScene.instantiate()
		night.call(&"setup", session, _night_def([WarningStart.grappler(3, LEFT, 2), WarningStart.nest(TOWN, 20)], 15.0), 5)
		port.add_child(night)
		var bare: NightSim = _sim_with(_night_def([WarningStart.grappler(3, LEFT, 2), WarningStart.nest(TOWN, 20)], 15.0), 5)
		var differ: PackedStringArray = []
		var seen: int = 0
		for tick: int in 120:
			night.call(&"_physics_process", 1.0 / 60.0)
			bare.advance()
			var want: Array[StringName] = []
			for one: CuePointer in _pointers(bare):
				want.append(StringName("%s_%d" % [one.cue, one.dead_id]))
			var drawn: Array[StringName] = (night.call(&"cue_views") as CueViews).shown()
			if drawn != want and differ.size() < 3:
				differ.append("tick %d: %s, want %s" % [tick, drawn, want])
			seen = maxi(seen, drawn.size())
		_check("no audio: over 120 ticks a night %s draws the cues a bare sim lists, two at once" % ("with its cries" if library != null else "with no cry clip"),
				differ.is_empty() and seen == 2, "%d %s" % [seen, differ])
		root.remove_child(port)
		port.free()


func _test_nothing_is_stored_or_emitted() -> void:
	# D12: what is lit is worked out when asked. The same night with the lantern and without gives the
	# same events and the same checksum, and asking for the pointers changes neither.
	var texts: Array[PackedStringArray] = [[], []]
	var sums: Array[int] = []
	for which: int in 2:
		var sim: NightSim = _sim_with(_night_def([WarningStart.grappler(3, LEFT, 0), WarningStart.nest(FAR, 90)], 15.0, which == 0), 1)
		for i: int in 400:
			for event: NightEvent in sim.advance():
				texts[which].append(_event_text(event))
			if which == 0:
				_pointers(sim)
		sums.append(sim.checksum())
	_check("no event: a night with the lantern and one without give the same events and checksum", texts[0] == texts[1]
			and texts[0].size() > 5 and sums[0] == sums[1])
