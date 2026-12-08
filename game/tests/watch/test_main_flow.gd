## Main's choice of screen (AD-59, DW-30): which screen a launch opens and the problems it adds,
## through Main.choose(), with the real debug tools or none. The side effects (warnings, quitting,
## opening a screen) stay in Main._ready() and are covered by the smoke runs.
extends TestCase

const MainScript := preload("res://watch/main.gd")
## Story 2.1 D7: Hum is the last of the game's 19 buses, index 18.
const HUM_BUS: int = 18


func _choose(args: PackedStringArray, debug: Object, debug_allowed: bool = true) -> MainScript.Choice:
	return MainScript.choose(LaunchOptions.parse(args), debug, debug_allowed)


func _starting(problems: PackedStringArray, prefix: String) -> int:
	return Array(problems).filter(func(p: String) -> bool: return p.begins_with(prefix)).size()


func _test_nothing_opens_the_title() -> void:
	var choice: MainScript.Choice = _choose([], DebugTools.new())
	_check("main: no switch opens the title with no problem",
			choice.open == MainScript.OPEN_TITLE and choice.def == null and choice.problems.is_empty(), str(choice.problems))


func _test_start_night() -> void:
	var choice: MainScript.Choice = _choose(["--start=night"], DebugTools.new())
	_check("main: --start=night opens the one night", choice.open == MainScript.OPEN_NIGHT and choice.def != null
			and choice.def.name == &"one_night" and choice.problems.is_empty(), str(choice.problems))


func _test_show_wins_over_start() -> void:
	var choice: MainScript.Choice = _choose(["--show=walk", "--start=night"], DebugTools.new())
	_check("main: --show and --start: the show's night opens", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"walk", str(choice.def.name) if choice.def != null else "null")
	_check("main: with exactly one launch.conflict line", choice.problems.size() == 1
			and _starting(choice.problems, "launch.conflict: --show=walk and --start=night") == 1, str(choice.problems))


func _test_unknown_show() -> void:
	var choice: MainScript.Choice = _choose(["--show=nope"], DebugTools.new())
	_check("main: an unknown show opens the title", choice.open == MainScript.OPEN_TITLE and choice.def == null)
	# Story 1.2 and 1.3's setups, written out: the line names every one.
	var named: bool = choice.problems.size() == 1
	for known: String in ["span_counts", "walk", "walk_close"]:
		named = named and choice.problems[0].contains(known)
	_check("main: with one launch.show line naming every known setup", named
			and _starting(choice.problems, "launch.show: 'nope'") == 1, str(choice.problems))


func _test_no_debug() -> void:
	var choice: MainScript.Choice = _choose(["--show=walk", "--start=night"], null, false)
	_check("main: without the debug tools --start still stands", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"one_night")
	_check("main: with one launch.no_debug line and no conflict", choice.problems.size() == 1
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	choice = _choose(["--show=walk"], null, false)
	_check("main: --show alone without the tools opens the title, one launch.no_debug line",
			choice.open == MainScript.OPEN_TITLE and choice.problems.size() == 1
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	choice = _choose(["--trace"], null, false)
	_check("main: --trace without the tools is a launch.no_debug line too",
			_starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	# Allowed but missing from the build: Main reports that once when loading; choose adds nothing.
	choice = _choose(["--show=walk"], null, true)
	_check("main: tools allowed but missing: choose adds no second line", choice.problems.is_empty()
			and choice.open == MainScript.OPEN_TITLE, str(choice.problems))


func _test_show_list() -> void:
	var choice: MainScript.Choice = _choose(["--show=list"], DebugTools.new())
	_check("main: --show=list chooses the list", choice.open == MainScript.OPEN_LIST and choice.def == null
			and choice.problems.is_empty(), str(choice.problems))


func _test_switch_problems_stay_with_the_options() -> void:
	# A switch that is not one is LaunchOptions' problem (Main pushes those itself); choose() must
	# not repeat it.
	var options: LaunchOptions = LaunchOptions.parse(["--nope"])
	_check("main: an unknown switch is one launch.unknown problem of the options", options.problems.size() == 1
			and _starting(options.problems, "launch.unknown: '--nope'") == 1, str(options.problems))
	var choice: MainScript.Choice = MainScript.choose(options, DebugTools.new(), true)
	_check("main: and is not repeated in the choice, which is the title", choice.problems.is_empty()
			and choice.open == MainScript.OPEN_TITLE, str(choice.problems))


func _test_tools_present_but_not_allowed() -> void:
	# The tools are in the build but the build may not use them: --show is refused, not obeyed.
	var choice: MainScript.Choice = _choose(["--show=walk", "--start=night"], DebugTools.new(), false)
	_check("main: tools present but not allowed: --start stands, not the show", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"one_night", str(choice.open))
	_check("main: with one launch.no_debug line and no conflict", choice.problems.size() == 1
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	choice = _choose(["--show=list"], DebugTools.new(), false)
	_check("main: and --show=list opens the title, not the list", choice.open == MainScript.OPEN_TITLE
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))


# --- Story 1.7: planning is a screen a launch can open -------------------------------------------

func _test_start_planning() -> void:
	var choice: MainScript.Choice = _choose(["--start=planning"], DebugTools.new())
	_check("main: --start=planning opens planning on the one night's span", choice.open == MainScript.OPEN_PLANNING
			and choice.def != null and choice.def.name == &"one_night" and choice.problems.is_empty(),
			"%s %s" % [choice.open, choice.problems])
	# --seed is accepted and unused.
	choice = _choose(["--start=planning", "--seed=1"], DebugTools.new())
	_check("main: with --seed=1 too, and no problem", choice.open == MainScript.OPEN_PLANNING and choice.problems.is_empty(),
			str(choice.problems))
	# Planning is not a debug screen: it opens without the debug tools.
	choice = _choose(["--start=planning"], null, false)
	_check("main: --start=planning opens planning without the debug tools", choice.open == MainScript.OPEN_PLANNING
			and choice.def != null and choice.def.name == &"one_night" and choice.problems.is_empty(), str(choice.problems))


func _test_a_show_names_its_screen() -> void:
	# AC 8: `readout` opens the planning screen on its own state; every other setup opens the night.
	var choice: MainScript.Choice = _choose(["--show=readout"], DebugTools.new())
	_check("main: --show=readout opens planning with the setup's def", choice.open == MainScript.OPEN_PLANNING
			and choice.def != null and choice.def.name == &"readout" and choice.problems.is_empty(),
			"%s %s" % [choice.open, choice.problems])
	# AC 12: the same state on foot.
	choice = _choose(["--show=readout_walk"], DebugTools.new())
	_check("main: --show=readout_walk opens the night with the setup's def", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"readout_walk" and choice.problems.is_empty(),
			"%s %s" % [choice.open, choice.problems])
	choice = _choose(["--show=walk"], DebugTools.new())
	_check("main: --show=walk still opens the night", choice.open == MainScript.OPEN_NIGHT and choice.def != null
			and choice.def.name == &"walk")
	# --show wins over --start, also across screens.
	choice = _choose(["--show=readout", "--start=night"], DebugTools.new())
	_check("main: --show=readout --start=night: the show wins, planning opens", choice.open == MainScript.OPEN_PLANNING
			and choice.def != null and choice.def.name == &"readout", str(choice.open))
	_check("main: with exactly one launch.conflict line", choice.problems.size() == 1
			and _starting(choice.problems, "launch.conflict: --show=readout and --start=night") == 1, str(choice.problems))
	choice = _choose(["--show=walk", "--start=planning"], DebugTools.new())
	_check("main: --show=walk --start=planning: the show wins, the night opens", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"walk" and choice.problems.size() == 1, str(choice.problems))
	# Without the tools the show is refused and --start stands.
	choice = _choose(["--show=readout", "--start=night"], null, false)
	_check("main: --show=readout without the tools: --start=night stands", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"one_night"
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))


# --- Story 2.1: the sound's setup at start, and the cry gallery ------------------------------------

func _after_all() -> void:
	# One test renames a bus in the layout EngineGlobals preloaded (see it for why). The name goes
	# back here too, whatever stopped that test: every later apply() in this process hands out the
	# same object.
	EngineGlobals.BUS_LAYOUT.set("bus/%d/name" % HUM_BUS, &"Hum")
	# start_sound() installs the game's buses; the test process is shared with the ear test's.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()
	FakeSounds.clear()


func _test_show_cry_gallery() -> void:
	# D1: the cry gallery is a debug screen of its own, not a night: no def.
	var choice: MainScript.Choice = _choose(["--show=cry_gallery"], DebugTools.new())
	_check("main: --show=cry_gallery opens the gallery with no def and no problem", choice.open == MainScript.OPEN_GALLERY
			and choice.def == null and choice.problems.is_empty(), "%s %s" % [choice.open, choice.problems])
	choice = _choose(["--show=cry_gallery", "--seed=1"], DebugTools.new())
	_check("main: with --seed=1 too (CI's smoke run), and no problem", choice.open == MainScript.OPEN_GALLERY
			and choice.problems.is_empty(), str(choice.problems))
	choice = _choose(["--show=cry_gallery", "--start=night"], DebugTools.new())
	_check("main: --show=cry_gallery --start=night: the show wins, one launch.conflict line",
			choice.open == MainScript.OPEN_GALLERY and choice.def == null and choice.problems.size() == 1
			and _starting(choice.problems, "launch.conflict: --show=cry_gallery and --start=night") == 1, str(choice.problems))
	# Without the debug tools it is a problem and the title opens.
	choice = _choose(["--show=cry_gallery"], null, false)
	_check("main: --show=cry_gallery without the tools opens the title, one launch.no_debug line",
			choice.open == MainScript.OPEN_TITLE and choice.problems.size() == 1
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	choice = _choose(["--show=cry_gallery"], DebugTools.new(), false)
	_check("main: tools present but not allowed: the title too", choice.open == MainScript.OPEN_TITLE
			and _starting(choice.problems, "launch.no_debug") == 1, str(choice.problems))
	# A night's show still needs its def, and an unknown show is still unknown.
	choice = _choose(["--show=walk"], DebugTools.new())
	_check("main: --show=walk still opens the night with its def", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"walk")
	# The compare page (Sonlm, 2026-11-29) is a second setup on the same screen.
	choice = _choose(["--show=cry_compare"], DebugTools.new())
	_check("main: --show=cry_compare opens the gallery with no def and no problem", choice.open == MainScript.OPEN_GALLERY
			and choice.def == null and choice.problems.is_empty(), "%s %s" % [choice.open, choice.problems])
	choice = _choose(["--show=cry_compare", "--seed=1"], DebugTools.new())
	_check("main: with --seed=1 too (CI's smoke run), and no problem", choice.open == MainScript.OPEN_GALLERY
			and choice.problems.is_empty(), str(choice.problems))
	choice = _choose(["--show=gallery"], DebugTools.new())
	_check("main: --show=gallery (the screen's kind, not a setup) is unknown and opens the title",
			choice.open == MainScript.OPEN_TITLE and _starting(choice.problems, "launch.show: 'gallery'") == 1,
			str(choice.problems))


func _test_start_sound_on_the_real_files() -> void:
	# D8, D10: at start Main installs the game's buses and discovers the cry library and, since
	# story 2.4 (D8), the library of the game's other sounds, before any screen. On the project's
	# own files none finds a problem.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	var cries: WatchCryLibrary = WatchCryLibrary.new()
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	var problems: PackedStringArray = MainScript.start_sound(cries, sounds)
	_check("main: the sound's setup finds no problem", problems.is_empty(), str(problems))
	_check("main: the other sounds were discovered (the tune's one clip, the rope's one)",
			sounds.clips_of(&"tune") == PackedStringArray(["res://audio/watch/tune/placeholder_phrase_1.wav"])
			and sounds.clips_of(&"rope_strained") == PackedStringArray(["res://audio/watch/bridge/placeholder_strain_1.wav"]),
			"%s %s" % [sounds.clips_of(&"tune"), sounds.clips_of(&"rope_strained")])
	_check("main: the game's buses are installed (19, CrySlot4 among them)", AudioServer.bus_count == 19
			and AudioServer.get_bus_index(&"CrySlot4") == 14, str(AudioServer.bus_count))
	_check("main: the library was discovered (13 clips)", cries.all_clips().size() == 13, str(cries.all_clips().size()))


func _test_start_sound_problems_reach_the_title() -> void:
	# AC 2: a setup problem is listed on the start page and the game still starts. start_sound()
	# returns the bus problems, then the library's; Main adds them to the session's list.
	var listed: Dictionary = FakeCries.good_listing()
	listed["below"] = []
	var cries: WatchCryLibrary = FakeCries.library(listed, FakeCries.table_for(listed))
	var problems: PackedStringArray = MainScript.start_sound(cries, FakeSounds.good())
	_check("main: a library problem is returned (a level with no clip)", problems.size() == 1
			and problems[0].begins_with("sound.no_clips: "), str(problems))
	# Story 2.4 D8: the other sounds' problems too, after the cries' (the rope's folder has no table).
	var sound_listed: Dictionary = FakeSounds.good_listing()
	var sounds: WatchSoundLibrary = FakeSounds.library(sound_listed, {"tune": FakeSounds.table_for(sound_listed, "tune")})
	problems = MainScript.start_sound(cries, sounds)
	_check("main: a problem of the other sounds is returned after the cries'", problems.size() == 2
			and problems[0].begins_with("sound.no_clips: ") and problems[1].begins_with("sound.no_loudness_table: ")
			and problems[1].contains("bridge"), str(problems))
	var broken: AudioBusLayout = AudioServer.generate_bus_layout().duplicate(true) as AudioBusLayout
	broken.set("bus/14/name", &"Spare")
	problems = MainScript.start_sound(cries, sounds, broken)
	_check("main: a bus problem is returned too, before the libraries'", problems.size() == 4
			and problems[0].begins_with("sound.bus_missing: ") and problems[2].begins_with("sound.no_clips: ")
			and problems[3].begins_with("sound.no_loudness_table: "), str(problems))
	# The session carries the libraries to the screens (D10); one made without them has empty ones.
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), problems, cries, sounds)
	_check("main: the session hands the libraries on", session.cries == cries and session.sounds == sounds
			and session.setup_problems == problems)
	session = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray())
	_check("main: a session made without one has an empty library, never null", session.cries != null
			and session.cries.all_clips().is_empty())
	_check("main: and an empty library of the other sounds, never null", session.sounds != null
			and session.sounds.sounds().is_empty() and session.sounds.clips_of(&"tune").is_empty())


## The real main scene, in the tree: its _ready() has run. It chooses the title (the test run has
## no launch switch) and opens it deferred; _close_main() frees it before that.
func _open_main() -> Node:
	var main: Node = (load("res://watch/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	return main


func _close_main(main: Node) -> void:
	root.remove_child(main)
	main.free()


func _test_main_sets_the_sound_up_at_start() -> void:
	# D8, D10: Main itself, not only start_sound(): after its _ready() the game's buses are in
	# place and the session carries the discovered library.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	var main: Node = _open_main()
	var session: WatchSession = main.get("_session") as WatchSession
	_check("main: started for real, it has a session", session != null)
	if session != null:
		_check("main: with no setup problem on the project's own files", session.setup_problems.is_empty(),
				str(session.setup_problems))
		_check("main: the session's library holds the 13 clips", session.cries.all_clips().size() == 13,
				str(session.cries.all_clips().size()))
		_check("main: the session's other sounds hold the tune's clip and the rope's", session.sounds.clips_of(&"tune").size() == 1
				and session.sounds.clips_of(&"rope_strained").size() == 1, str(session.sounds.sounds()))
	_check("main: the game's 19 buses are installed", AudioServer.bus_count == 19, str(AudioServer.bus_count))
	_close_main(main)
	# AC 2: a sound problem reaches the start page's list and is reported once; the game still
	# starts. The layout Main installs is the one object EngineGlobals preloaded, so a bus
	# renamed in it (in memory only) is a problem the real Main meets. This is the one test that
	# changes the loaded layout itself and not a deep copy: Main has no way in for another. The
	# name is put back below and again in _after_all().
	_check("main: bus %d of the game's layout is Hum" % HUM_BUS, EngineGlobals.BUS_LAYOUT.get("bus/%d/name" % HUM_BUS) == &"Hum",
			str(EngineGlobals.BUS_LAYOUT.get("bus/%d/name" % HUM_BUS)))
	EngineGlobals.BUS_LAYOUT.set("bus/%d/name" % HUM_BUS, &"Drone")
	_expect_begin()
	main = _open_main()
	_expect_end("main: each sound problem is pushed once as a warning",
			[["WARNING", "sound.bus_missing", 1], ["WARNING", "sound.bus_unknown", 1]])
	session = main.get("_session") as WatchSession
	_check("main: and both are in the session's list for the start page", session != null
			and _starting(session.setup_problems, "sound.bus_missing: ") == 1
			and _starting(session.setup_problems, "sound.bus_unknown: ") == 1 and session.setup_problems.size() == 2,
			str(session.setup_problems) if session != null else "no session")
	_check("main: the game still started (the library is there)", session != null and session.cries.all_clips().size() == 13)
	_close_main(main)
	EngineGlobals.BUS_LAYOUT.set("bus/%d/name" % HUM_BUS, &"Hum")
	_check("main: with the layout put right, apply() is clean again", EngineGlobals.apply().is_empty())


func _test_main_opens_what_was_chosen() -> void:
	# Main opens the screen choose() decided on; and at each one the bus constants go back on
	# (AD-51, D8: at each night build and each return to a menu), so what a night left on a bus (a
	# slot's send, a volume) never reaches the next screen.
	var main: Node = _open_main()
	var cries_bus: int = AudioServer.get_bus_index(&"Cries")
	var slot: int = AudioServer.get_bus_index(&"CrySlot2")
	var launches: Dictionary[String, Array] = {
		"the title": [],
		"the night": ["--start=night", "--seed=1"],
		"planning": ["--start=planning"],
		"the cry gallery": ["--show=cry_gallery"],
		"the cry compare page": ["--show=cry_compare"],
	}
	var opened: Array[Node] = []
	for screen: String in launches:
		AudioServer.set_bus_volume_db(cries_bus, -9.0)
		AudioServer.set_bus_send(slot, &"Below")
		var options: LaunchOptions = LaunchOptions.parse(PackedStringArray(launches[screen]))
		var before: int = main.get_child_count()
		main.call(&"_open", MainScript.choose(options, DebugTools.new(), true), options)
		_check("main: opening %s adds one screen" % screen, main.get_child_count() == before + 1)
		opened.append(main.get_child(main.get_child_count() - 1))
		_check("main: opening %s puts Cries back at 0 dB and CrySlot2 back on Cries" % screen,
				AudioServer.get_bus_volume_db(cries_bus) == 0.0 and AudioServer.get_bus_send(slot) == &"Cries",
				"%s %s" % [AudioServer.get_bus_volume_db(cries_bus), AudioServer.get_bus_send(slot)])
	_check("main: the five screens are the title, the night, planning and the cry gallery twice", opened.size() == 5
			and opened[0].get_script() == load("res://watch/screens/title_screen.gd")
			and opened[1].get_script() == load("res://watch/night/night.gd")
			and opened[2].get_script() == load("res://watch/planning/planning.gd") and opened[3] is CryGallery
			and opened[4] is CryGallery)
	if opened.size() == 5 and opened[4] is CryGallery:
		# Main tells the debug tools which setup asked: only cry_compare gets the before clips.
		(opened[4] as CryGallery).tick(1.5, false)
		_check("main: the compare page was handed Main's session and the before clips, and plays a before clip first",
				(opened[4] as CryGallery).session == main.get("_session") and (opened[4] as CryGallery).before != null
				and (opened[4] as CryGallery).current_clip() == "res://audio/cries/above/319258_the-sound-side_1.wav",
				(opened[4] as CryGallery).current_clip())
		_check("main: the plain gallery was handed none", opened[3] is CryGallery and (opened[3] as CryGallery).before == null)
	if opened.size() == 5 and opened[3] is CryGallery:
		(opened[3] as CryGallery).tick(1.5, false)
		_check("main: the gallery was handed Main's session, and plays its first clip after the quiet",
				(opened[3] as CryGallery).session == main.get("_session")
				and (opened[3] as CryGallery).current_clip() == "res://audio/watch/cries/above/319258_the-sound-side_1.wav",
				(opened[3] as CryGallery).current_clip())
	_close_main(main)
	# The night captured the mouse; a menu has it free.
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


# --- Story 2.2 D1 (DW-63): Main owns leaving, and a run never quits while a sound is playing ------

## Stands in for the debug tools where Main only calls them: it notes each trace_leave() and how
## many children Main had at that moment.
class FakeDebug extends RefCounted:
	var left: Array[int] = []

	func trace_leave(main: Node) -> void:
		left.append(main.get_child_count())


func _test_quiet_begun() -> void:
	# Code review of story 2.2: the quiet is counted from the first frame after the one leave() was
	# called on (the screens are freed at that frame's end), never from the call itself.
	_check("leave: on the frame of leave() the quiet has not begun", not MainScript.quiet_begun(240, 240))
	_check("leave: on the next frame it has", MainScript.quiet_begun(240, 241))
	_check("leave: and on any later one", MainScript.quiet_begun(240, 300) and MainScript.quiet_begun(0, 1))
	_check("leave: never on an earlier frame", not MainScript.quiet_begun(240, 239))


func _test_quit_due() -> void:
	# D1: after leave(), 0.3 s of real time before the quit (the audio thread lets go of a stopped
	# stream on its own clock: 100 ms held 20 times of 20 in the trial, and this is three times that).
	_check("leave: 299 ms after leaving, the quit is not due", not MainScript.quit_due(1000, 1299))
	_check("leave: 300 ms after, it is", MainScript.quit_due(1000, 1300))
	_check("leave: and later still", MainScript.quit_due(1000, 1301) and MainScript.quit_due(1000, 9000))
	_check("leave: not on the very millisecond of leaving", not MainScript.quit_due(1000, 1000))
	_check("leave: counted from when it left, not from the run's start", not MainScript.quit_due(50000, 50299)
			and MainScript.quit_due(50000, 50300) and MainScript.quit_due(0, 300) and not MainScript.quit_due(0, 299))


func _test_frames_up() -> void:
	# D1: --frames=N leaves after N drawn frames; without the switch (0) never.
	_check("frames: 119 of 120 is not up", not MainScript.frames_up(119, 120))
	_check("frames: 120 of 120 is", MainScript.frames_up(120, 120))
	_check("frames: nor is it missed a frame late", MainScript.frames_up(121, 120))
	_check("frames: 1 of 1 is up, 0 of 1 is not", MainScript.frames_up(1, 1) and not MainScript.frames_up(0, 1))
	_check("frames: with 0 wanted it is never up", not MainScript.frames_up(0, 0) and not MainScript.frames_up(1, 0)
			and not MainScript.frames_up(1000000, 0))


func _test_leave_frees_every_screen() -> void:
	# D1: leave() frees every child of Main (the screen on show, and every sounding player with it)
	# and from then on Main is leaving. A second call does nothing.
	var main: Node = _open_main()
	_check("leave: a Main that just started is not leaving", main.call(&"is_leaving") == false)
	var opened: Array[Node] = []
	for args: Array in [[], ["--start=night", "--seed=1"], ["--show=cry_gallery"]]:
		var options: LaunchOptions = LaunchOptions.parse(PackedStringArray(args))
		main.call(&"_open", MainScript.choose(options, DebugTools.new(), true), options)
		opened.append(main.get_child(main.get_child_count() - 1))
	_check("leave: three screens are open, none on its way out", main.get_child_count() == 3
			and not opened.any(func(screen: Node) -> bool: return screen.is_queued_for_deletion()))
	# Without the switch, frames going by never leave.
	for i: int in 500:
		main.call(&"_process", 0.016)
	_check("leave: 500 frames with no --frames do not leave", main.call(&"is_leaving") == false
			and not opened.any(func(screen: Node) -> bool: return screen.is_queued_for_deletion()))
	main.call(&"leave")
	_check("leave: leave() turns is_leaving() true", main.call(&"is_leaving") == true)
	_check("leave: and queues every screen it opened for freeing", opened.size() == 3
			and opened.all(func(screen: Node) -> bool: return screen.is_queued_for_deletion()))
	# A second call while leaving does nothing: a node added since is not freed by it.
	var late: Node = Node.new()
	main.add_child(late)
	_check("leave: leave() with no code will quit with 0", main.call(&"leave_code") == 0)
	main.call(&"leave", 3)
	_check("leave: a second leave() changes nothing, the exit code neither", main.call(&"is_leaving") == true
			and not late.is_queued_for_deletion() and main.call(&"leave_code") == 0, str(main.call(&"leave_code")))
	# Nor is a screen opened once the game is leaving (a close request can come before the first
	# frame's deferred _open()).
	var count: int = main.get_child_count()
	for args: Array in [[], ["--start=night", "--seed=1"], ["--start=planning"], ["--show=cry_gallery"]]:
		var options: LaunchOptions = LaunchOptions.parse(PackedStringArray(args))
		main.call(&"_open", MainScript.choose(options, DebugTools.new(), true), options)
	_check("leave: no screen is opened after leave()", main.get_child_count() == count, str(main.get_child_count() - count))
	# On the frame of leave() itself, a _process() neither starts the quiet nor quits (the test
	# runner would end here if it did).
	for i: int in 3:
		main.call(&"_process", 0.016)
	_check("leave: on the frame it left, the quiet has not begun", main.get(&"_quiet_from_ms") == -1,
			str(main.get(&"_quiet_from_ms")))
	_close_main(main)
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


func _test_leave_keeps_its_code_and_wakes_a_paused_tree() -> void:
	# D1: the game quits with the code leave() was given. And a paused tree is set running again:
	# Main's _process() holds the quit and does not run while the tree is paused, so a paused game
	# could otherwise never be closed (code review of story 2.2).
	var tree: SceneTree = root.get_tree()
	var main: Node = _open_main()
	EngineGlobals.set_paused(tree, true)
	_check("leave: the tree is paused", tree.paused)
	main.call(&"leave", 2)
	_check("leave: leave(2) will quit with 2", main.call(&"leave_code") == 2, str(main.call(&"leave_code")))
	_check("leave: and the tree runs again", not tree.paused)
	_close_main(main)
	EngineGlobals.set_paused(tree, false)
	# A close request on a paused tree goes the same way.
	main = _open_main()
	EngineGlobals.set_paused(tree, true)
	main.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_check("leave: a close request on a paused tree leaves and wakes it", main.call(&"is_leaving") == true and not tree.paused)
	_close_main(main)
	EngineGlobals.set_paused(tree, false)
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


func _test_leave_tells_the_trace() -> void:
	# Code review of story 2.2: with --trace, leave() asks the debug tools for the leave line before
	# it frees the screens, once; without --trace, or without the tools, it asks nothing.
	var main: Node = _open_main()
	var session: WatchSession = main.get(&"_session") as WatchSession
	var night_options: LaunchOptions = LaunchOptions.parse(PackedStringArray(["--start=night", "--seed=1"]))
	main.call(&"_open", MainScript.choose(night_options, DebugTools.new(), true), night_options)
	var fake: FakeDebug = FakeDebug.new()
	main.set(&"_debug", fake)
	session.options.trace = true
	main.call(&"leave")
	main.call(&"leave")
	session.options.trace = false
	_check("leave: with --trace the debug tools are asked once, while the screen is still there", fake.left.size() == 1
			and fake.left[0] >= 1, str(fake.left))
	_close_main(main)
	main = _open_main()
	fake = FakeDebug.new()
	main.set(&"_debug", fake)
	main.call(&"leave")
	_check("leave: without --trace they are not asked", fake.left.is_empty(), str(fake.left))
	_close_main(main)
	main = _open_main()
	main.set(&"_debug", null)
	session = main.get(&"_session") as WatchSession
	session.options.trace = true
	main.call(&"leave")
	session.options.trace = false
	_check("leave: with --trace and no debug tools it still leaves", main.call(&"is_leaving") == true)
	_close_main(main)
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


func _test_closing_the_window_leaves() -> void:
	# D1: closing the window goes the same way. While Main is in the tree a close request does not
	# quit the tree at once (auto_accept_quit false): Main leaves in its own time. Out of the tree,
	# the setting is back (tests open Main on the runner's own tree).
	var tree: SceneTree = root.get_tree()
	_check("close: before Main, the tree accepts a quit by itself", tree.auto_accept_quit)
	var main: Node = _open_main()
	_check("close: while Main is in the tree, it does not", not tree.auto_accept_quit)
	main.notification(Node.NOTIFICATION_WM_MOUSE_ENTER)
	main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
	_check("close: another window notification does not start leaving", main.call(&"is_leaving") == false)
	main.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_check("close: a close request starts leaving", main.call(&"is_leaving") == true)
	_close_main(main)
	_check("close: once Main is out of the tree, the tree accepts a quit by itself again", tree.auto_accept_quit)
	# The tree's own setting goes back, whatever it was: a tree that did not accept a quit by
	# itself before Main does not after it.
	tree.auto_accept_quit = false
	main = _open_main()
	_close_main(main)
	_check("close: a tree that did not accept a quit before Main does not after it either", not tree.auto_accept_quit)
	tree.auto_accept_quit = true
