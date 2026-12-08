## The game's main scene: the flow between screens and nothing else (AD-59). It parses the
## launch switches, registers the input actions, collects the setup problems found at start,
## makes the one WatchSession (there are no autoloads, AD-10) and opens the first screen: the
## title, the night (`--start=night`), planning (`--start=planning`) or a show-me setup
## (`--show=<name>`), which opens the night, planning or the debug tools' cry gallery as the
## setup says. At start it also puts the game's audio buses in place and discovers the cry
## library (story 2.1) and the library of the game's other sounds (story 2.4), before any screen.
## It holds no rule of play and draws nothing; screens report back to it with signals.
##
## Main also owns leaving (story 2.2 D1, DW-63): leave() frees every screen, and every sounding
## player with it, waits EngineGlobals.QUIET_BEFORE_QUIT_S of real time and only then quits, so a
## run never quits while a sound is playing. `--frames=N` leaves after N drawn frames, and closing
## the window goes the same way.
##
## The debug tools are loaded by path, never named (boundary 4), and only when run from source
## or in a playtest build, before any screen (AD-25: no load() during play).
extends Node

const TitleScreen := preload("res://watch/screens/title_screen.gd")
const TitleScene := preload("res://watch/screens/title_screen.tscn")
const NightScreen := preload("res://watch/night/night.gd")
const NightScene := preload("res://watch/night/night.tscn")
const PlanningScreen := preload("res://watch/planning/planning.gd")
const PlanningScene := preload("res://watch/planning/planning.tscn")
const DEBUG_TOOLS_PATH: String = "res://watch/debug/debug_tools.gd"
## `--show=list` lists the show-me setups and quits.
const SHOW_LIST: StringName = &"list"

## What a launch opens (choose()).
const OPEN_TITLE: StringName = &"title"
const OPEN_NIGHT: StringName = &"night"
const OPEN_PLANNING: StringName = &"planning"
## The debug tools' cry gallery (story 2.1 D1): a show-me screen that is not a night.
const OPEN_GALLERY: StringName = &"gallery"
const OPEN_LIST: StringName = &"list"


## What choose() decided: the screen to open, its night if any, and the problems the choice
## added (the switches' own problems and the debug load's are Main's).
class Choice extends RefCounted:
	var open: StringName = OPEN_TITLE
	var def: NightDef = null
	var problems: PackedStringArray = []


var _session: WatchSession
## The loaded debug tools, or null when debug is not allowed. Kept for the whole run: the
## trace's Callable lives in it.
var _debug: Object = null
## True from leave() on: the screens are freed and the quit is waited for.
var _leaving: bool = false
## Engine.get_process_frames() when leave() was called: the screens are freed at that frame's end.
var _left_on_frame: int = 0
## Time.get_ticks_msec() on the first frame after that one, when the quiet began; -1 before it.
var _quiet_from_ms: int = -1
## The exit code leave() was given.
var _leave_code: int = 0
## The tree's own auto_accept_quit, as it was before Main came into it: put back in _exit_tree().
var _accept_quit_before: bool = true
## Frames drawn since the first _process(), until leaving.
var _frames_drawn: int = 0
## `--frames=N`: leave after this many drawn frames; 0 for never.
var _frames_wanted: int = 0


func _ready() -> void:
	# A close request must not quit the tree at once (a cry may be sounding): Main gets the
	# request and leaves in its own time. Put back in _exit_tree().
	_accept_quit_before = get_tree().auto_accept_quit
	get_tree().auto_accept_quit = false
	var options: LaunchOptions = LaunchOptions.from_command_line()
	_frames_wanted = options.frames
	var problems: PackedStringArray = options.problems.duplicate()
	problems.append_array(InputActions.register())
	var cries: WatchCryLibrary = WatchCryLibrary.new()
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	problems.append_array(start_sound(cries, sounds))
	var debug_allowed: bool = OS.has_feature("playtest") or OS.has_feature("editor")
	if debug_allowed:
		# A build that left watch/debug/ out has no file to load: a setup problem, not a crash.
		var tools: GDScript = load(DEBUG_TOOLS_PATH) as GDScript if ResourceLoader.exists(DEBUG_TOOLS_PATH) else null
		if tools != null:
			_debug = tools.new()
		else:
			problems.append("launch.no_debug: the debug tools (%s) are missing from this build" % DEBUG_TOOLS_PATH)
	var choice: Choice = choose(options, _debug, debug_allowed)
	problems.append_array(choice.problems)
	if choice.open == OPEN_LIST:
		_debug.call(&"print_show_list")

	_session = WatchSession.new(options, problems, cries, sounds)
	# Each setup problem is reported once, here; smoke runs fail on any warning (AD-28).
	for problem: String in problems:
		push_warning(problem)
	if choice.open == OPEN_LIST:
		# The list was asked for, not a screen: quit, failing when the launch had a problem.
		get_tree().quit(0 if problems.is_empty() else 1)
		return
	# Screen changes happen at the end of the frame (AD-51).
	_open.call_deferred(choice, options)


## Tests open Main on the runner's own tree: the tree's own setting goes back when Main leaves it.
func _exit_tree() -> void:
	get_tree().auto_accept_quit = _accept_quit_before


## Closing the window is leaving (story 2.2 D1): otherwise every listen closed mid-cry would end
## with the engine's leak lines.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		leave()


## Counts drawn frames for `--frames`, and once leaving, quits when the quiet has lasted. The
## quiet is counted from the first frame after the one leave() was called on: the screens, and the
## sounding players with them, are freed at that frame's end, however long it took. The one line
## that quits is reached only by real runs; tests reach the judgement through quiet_begun(),
## quit_due() and frames_up().
func _process(_delta: float) -> void:
	if _leaving:
		if _quiet_from_ms < 0:
			if quiet_begun(_left_on_frame, Engine.get_process_frames()):
				_quiet_from_ms = Time.get_ticks_msec()
		elif quit_due(_quiet_from_ms, Time.get_ticks_msec()):
			get_tree().quit(_leave_code)
		return
	_frames_drawn += 1
	if frames_up(_frames_drawn, _frames_wanted):
		leave()


## The one way the game quits once a screen is open (story 2.2 D1, DW-63): frees every child of
## Main, the screen on show and every sounding player with it (at the end of the frame, AD-51),
## then _process() quits with `code` after EngineGlobals.QUIET_BEFORE_QUIT_S of real time. A second
## call while leaving does nothing, and no screen is opened from then on (_open()). A paused tree
## is set running again: Main's _process() holds the quit, and it does not run while the tree is
## paused, so a paused game could otherwise never be closed (code review of story 2.2). With
## `--trace` the debug tools first print how many players were sounding (CI's cry step reads it).
func leave(code: int = 0) -> void:
	if _leaving:
		return
	_leaving = true
	_leave_code = code
	_left_on_frame = Engine.get_process_frames()
	if _debug != null and _session.options.trace:
		_debug.call(&"trace_leave", self)
	EngineGlobals.set_paused(get_tree(), false)
	for child: Node in get_children():
		child.queue_free()


## True from leave() on.
func is_leaving() -> bool:
	return _leaving


## The exit code the game will quit with: the first leave()'s. For tests.
func leave_code() -> int:
	return _leave_code


## Pure: whether the quiet has begun, for a leave() on process frame `left_on_frame` seen on
## `now_frame`: only on a later frame, when the screens that frame queued for freeing are gone.
static func quiet_begun(left_on_frame: int, now_frame: int) -> bool:
	return now_frame > left_on_frame


## Pure: whether the quiet before the quit has lasted, for a quiet that began at `quiet_from_ms`
## seen at `now_ms`. Counted in real time, never in frames: the audio thread lets go of a stopped
## stream on its own clock.
static func quit_due(quiet_from_ms: int, now_ms: int) -> bool:
	return now_ms - quiet_from_ms >= roundi(EngineGlobals.QUIET_BEFORE_QUIT_S * 1000.0)


## Pure: whether `--frames=wanted` is up after `drawn` frames. Never when the switch was not given
## (`wanted` 0).
static func frames_up(drawn: int, wanted: int) -> bool:
	return wanted > 0 and drawn >= wanted


## Opens the screen choose() decided on. Not once the game is leaving: a close request can come
## before the first frame's deferred call of this, and a screen opened then would outlive leave().
func _open(choice: Choice, options: LaunchOptions) -> void:
	if _leaving:
		return
	if choice.open == OPEN_NIGHT:
		_show_night(choice.def, options.seed if options.seed_given else _fresh_seed())
	elif choice.open == OPEN_PLANNING:
		# --seed is accepted and unused: nothing in planning is random.
		_show_planning(choice.def)
	elif choice.open == OPEN_GALLERY:
		_show_gallery(options.show)
	else:
		_show_title()


## The sound's setup at start (story 2.1 D8, D10): the game's buses are put in place with every
## constant on them, then `cries` finds and loads its clips, and `sounds` the clips of every other
## sound (story 2.4 D8), before any screen (AD-25). Returns what any of them found wrong, the
## buses' problems first, then the cries', then the other sounds'; Main adds them to the start
## page's list and the game still starts. `layout` is the game's own unless a test hands in another.
static func start_sound(cries: WatchCryLibrary, sounds: WatchSoundLibrary,
		layout: AudioBusLayout = EngineGlobals.BUS_LAYOUT) -> PackedStringArray:
	var problems: PackedStringArray = EngineGlobals.apply(layout)
	cries.discover()
	problems.append_array(cries.problems)
	sounds.discover()
	problems.append_array(sounds.problems)
	return problems


## Which screen the launch opens (DW-30: a test can call this). `debug` is the loaded debug
## tools or null; `debug_allowed` is whether this run may have them (from source or a playtest
## build). --show wins over --start; without the debug tools --show is only a problem and
## --start still stands; an unknown show opens the title. A show-me setup names its screen
## (story 1.7): the debug tools say whether it opens the night, planning or the cry gallery
## (story 2.1 D1), which has no night and so no def. Logs nothing; Main reports the problems.
static func choose(options: LaunchOptions, debug: Object, debug_allowed: bool) -> Choice:
	var choice: Choice = Choice.new()
	if not debug_allowed and (not options.show.is_empty() or options.trace):
		choice.problems.append("launch.no_debug: --show and --trace work only from source and in playtest builds")
	var show_name: StringName = options.show if debug != null and debug_allowed else &""
	if not show_name.is_empty() and options.start != &"":
		choice.problems.append("launch.conflict: --show=%s and --start=%s were both given; --show wins"
				% [show_name, options.start])
	if show_name == SHOW_LIST:
		choice.open = OPEN_LIST
	elif not show_name.is_empty():
		var screen: Variant = debug.call(&"show_screen", show_name)
		var found: Variant = debug.call(&"show_def", show_name)
		if screen == OPEN_GALLERY:
			choice.open = OPEN_GALLERY
		elif found is NightDef:
			choice.def = found
			choice.open = OPEN_PLANNING if screen == OPEN_PLANNING else OPEN_NIGHT
		else:
			choice.problems.append("launch.show: '%s' is not a show-me setup (known: %s)"
					% [show_name, ", ".join(debug.call(&"show_names") as PackedStringArray)])
	elif options.start == &"night":
		choice.def = NightDefs.one_night()
		choice.open = OPEN_NIGHT
	elif options.start == &"planning":
		choice.def = NightDefs.one_night()
		choice.open = OPEN_PLANNING
	return choice


## A seed for a night started without --seed: 0 to 2^32 - 1, so NIGHT_STARTED's seed can be
## typed back as --seed=N (AD-3). A new generator starts from a random state.
static func _fresh_seed() -> int:
	var picker: RandomNumberGenerator = RandomNumberGenerator.new()
	return picker.randi()


func _show_title() -> void:
	# AD-51: the bus constants go back on at each return to a menu and each night build. What
	# apply() finds wrong was reported at start; here its answer is the same and is left.
	EngineGlobals.apply()
	EngineGlobals.enter_screen(get_tree(), EngineGlobals.ScreenKind.MENU)
	var title: TitleScreen = TitleScene.instantiate() as TitleScreen
	title.session = _session
	add_child(title)


## The night screen: first person, the mouse captured for mouse look (story 1.3).
func _show_night(def: NightDef, night_seed: int) -> void:
	EngineGlobals.apply()
	EngineGlobals.enter_screen(get_tree(), EngineGlobals.ScreenKind.FIRST_PERSON)
	var night: NightScreen = NightScene.instantiate() as NightScreen
	night.setup(_session, def, night_seed)
	add_debug_parts(night, _debug, _session.options)
	add_child(night)


## The planning screen (story 1.7: the overhead read-out of `def`'s span). A menu screen: the
## mouse is visible. It has no debug parts: no trace (nothing ticks) and no aim aid.
func _show_planning(def: NightDef) -> void:
	EngineGlobals.apply()
	EngineGlobals.enter_screen(get_tree(), EngineGlobals.ScreenKind.MENU)
	var planning: PlanningScreen = PlanningScene.instantiate() as PlanningScreen
	planning.setup(_session, def)
	add_child(planning)


## The debug tools' cry gallery (story 2.1 D1; `--show=cry_gallery`): a menu screen, the mouse
## visible. The node is asked for by call and never named (boundary 4). The tools are told which
## setup asked: more than one opens the gallery.
func _show_gallery(show_name: StringName) -> void:
	EngineGlobals.apply()
	EngineGlobals.enter_screen(get_tree(), EngineGlobals.ScreenKind.MENU)
	var gallery: Variant = _debug.call(&"make_gallery", _session, show_name) if _debug != null else null
	if gallery is Node:
		add_child(gallery as Node)


## The debug tools' parts of a night, asked for by call and never by name (boundary 4): the
## trace with `--trace`, and the temporary aim aid (DW-41, until epic 4's hands) on every night
## that has the tools. `debug` is the loaded debug tools or null. After the night's own
## consumers, so each reads the tick the views have already shown. Since story 2.2 the tools also
## prepare the night for the show-me setup that opened it (`--show=cry_turn` pins its whisper).
static func add_debug_parts(night: NightScreen, debug: Object, options: LaunchOptions) -> void:
	if debug == null:
		return
	debug.call(&"prepare_night", night, options.show)
	if options.trace:
		var trace: Variant = debug.call(&"make_trace")
		if trace is Callable:
			night.add_consumer(trace)
	var aid: Variant = debug.call(&"make_aim_aid")
	if aid is Node:
		night.add_child(aid as Node)
		night.add_consumer(Callable(aid as Node, &"on_tick"))
