## The cry gallery (`--show=cry_gallery`; story 2.1 D1): a dark debug page that plays every clip
## of the session's cry library in turn, for Sonlm's ear (M1 and M2 of story 2.1: are they equally
## loud, does each sound like its kind, are the re-cut ones cleaner). It is not a night: no rule
## plays a cry until story 2.2, and nothing here ticks a sim.
##
## Each clip plays from straight ahead through CrySlot1 and its own level's bus at its measured
## gain, on a player set up as every cry player is (SoundSetup, story 2.1 D2): the chain the
## loudness tool measured through. Above's clips come first, then inside's, then below's, each
## folder in file-name order, with GALLERY_GAP_S of quiet before each, and
## GALLERY_GAP_AFTER_BELOW_S after a below clip, whose cave echo rings on (Sonlm's choice at the
## code review, 2026-11-29); then it starts over. One line names what is playing, with its gain,
## or `no gain` for a clip the table has no number for. It handles no input: leaving is closing
## the window.
##
## `--show=cry_compare` is the same page with a second library, `before`: the 13 clips as they
## were before story 2.1's re-cut (Sonlm, 2026-11-29: M1 heard beside M2, on one commit). Each of
## the game's clips is then led by its "before" twin, the clip of the same name and level, at the
## gain it had then, and the line starts with `before` or `after`. It is the one place the game's
## code reads the ear test's folder, and it goes when M1 and M2 are answered (DW-65).
##
## The page opens on that quiet, not on a clip. Besides giving the ear a moment, it keeps the
## smoke run clean: Godot 4.7.2 logs "ObjectDB instances were leaked at exit" when the game quits
## while a stream is sounding (the audio server lets go of a stopped stream only on a later frame,
## and `--quit-after` gives it none), and CI's 120 frames end inside the first quiet (DW-63).
##
## Debug code: nothing outside watch/debug/ names this class (Main asks DebugTools for the node).
## No pixel size is written here (AD-69): the line is in the theme's label style, and it is placed
## by measuring it.
class_name CryGallery
extends Node

## The quiet before each clip, the first included, in seconds: long enough to tell two clips apart.
## Above's and inside's echoes are gone well before it ends (measured: more than 115 dB under the
## clip by 1.5 s). A debug value, not a rule of play.
const GALLERY_GAP_S: float = 1.5
## The quiet after a below clip, in seconds. Below is a cave: measured on 2026-11-29 through the
## game's buses, its echo is still 13.1 to 18.1 dB under the clip after 1.5 s, and 26.7 to 37.5 dB
## under it after this long. Not silence, but the next clip no longer starts over it.
const GALLERY_GAP_AFTER_BELOW_S: float = 4.0
## The slot every clip plays through. The four cry slots are identical (a test compares them), so
## what is heard through one holds for all.
const SLOT: StringName = &"CrySlot1"
## The line when the library has no clip (a setup problem, listed on the title).
const NO_CLIPS: String = "no cry clips"
## The line during the first quiet, before any clip has played.
const CLIP_COUNT: String = "%d cry clips"
## What the line says in place of a gain for a clip with no entry in the loudness table.
const NO_GAIN: String = "no gain"
## The "before" clips of `--show=cry_compare`: the ear test's cry folder. Its 13 clips are, byte
## for byte, the ones the game played at commit 39d5ff8 (M1's commit), imported as they were
## then (Quite OK Audio); test_project_setup.gd holds every file of that folder to its sum.
const BEFORE_ROOT: String = "res://audio/cries"
## Their gains: the game's loudness table at 39d5ff8, with only the folder in each key changed.
## Measured again on 2026-11-29 through the game's buses, each clip is within 0.05 LU of it.
const BEFORE_TABLE_PATH: String = "res://watch/debug/show/cries_before_loudness.json"
## What the line starts with on the compare page.
const BEFORE: String = "before"
const AFTER: String = "after"
## The compare page's line during the first quiet: how many clips have a "before" twin, and how
## many clips the game has. Two different numbers mean a clip plays with nothing before it.
const CLIP_COUNT_COMPARE: String = "%d cry clips before · %d after"

## Handed over by DebugTools.make_gallery() before the node enters the tree.
var session: WatchSession
## The library of the "before" clips, discovered; null on the plain gallery. Handed over with
## `session` on the compare page.
var before: WatchCryLibrary

var _clips: PackedStringArray = []
## The clip playing, as an index into _clips; -1 before the first and while none could be played.
var _index: int = -1
## How long nothing has sounded, since the page opened or the last clip ended.
var _quiet_s: float = 0.0
## How long the quiet must be before the next clip: gap_after() of the clip that last played.
var _gap_s: float = GALLERY_GAP_S
var _player: AudioStreamPlayer3D
var _line: Label


func _ready() -> void:
	_build()
	var own: int = 0
	if session != null:
		_clips = playlist(session.cries, before)
		own = session.cries.all_clips().size()
	get_viewport().size_changed.connect(_place_line)
	if _clips.is_empty():
		_show(NO_CLIPS)
	elif before != null:
		_show(CLIP_COUNT_COMPARE % [_clips.size() - own, own])
	else:
		_show(CLIP_COUNT % own)


func _process(delta: float) -> void:
	tick(delta, _player.playing)


## One frame: `delta` seconds went by, and a clip is sounding or not. After the quiet the last
## clip asks for, the next clip starts (or, when none could be played, the first is tried again,
## once per quiet). A test calls this with times of its own.
func tick(delta: float, playing: bool) -> void:
	if playing:
		_quiet_s = 0.0
		return
	_quiet_s += delta
	if _quiet_s >= _gap_s:
		_play_next()


## The quiet after a clip of `level`, in seconds.
static func gap_after(level: NightTypes.Level) -> float:
	return GALLERY_GAP_AFTER_BELOW_S if level == NightTypes.Level.BELOW else GALLERY_GAP_S


## The library holding the "before" clips, discovered: BEFORE_ROOT's clips with BEFORE_TABLE_PATH's
## gains. What it finds wrong is not reported: a clip of the game with no twin there plays with
## nothing before it (the first line counts both), and a twin with no gain reads `no gain`.
static func before_library() -> WatchCryLibrary:
	var library: WatchCryLibrary = WatchCryLibrary.new()
	library.root = BEFORE_ROOT
	library.table_path = BEFORE_TABLE_PATH
	library.discover()
	return library


## The clips in the order they play: `cries`' own, above's first. With a `before` library, each
## is led by its twin there (the clip of the same file name in the same level's folder) when
## there is one. A clip of `before` with no twin in `cries` is not played.
static func playlist(cries: WatchCryLibrary, before_cries: WatchCryLibrary) -> PackedStringArray:
	if before_cries == null:
		return cries.all_clips()
	var clips: PackedStringArray = []
	for clip_path: String in cries.all_clips():
		var twin: String = before_cries.folder_for(cries.level_of(clip_path)).path_join(clip_path.get_file())
		if twin != clip_path and before_cries.has(twin):
			clips.append(twin)
		clips.append(clip_path)
	return clips


## The path of the clip playing (or just played), or "" before the first and when there is none.
func current_clip() -> String:
	return _clips[_index] if _index >= 0 else ""


## The listener, the player 1 m straight ahead of it, and the page with its one line.
func _build() -> void:
	var world: Environment = Environment.new()
	world.background_mode = Environment.BG_COLOR
	world.background_color = WatchTheme.WORLD
	var listener: Camera3D = Camera3D.new()
	listener.name = "Listener"
	listener.environment = world
	# At ear height, unturned: Godot's forward is -Z.
	listener.position = Vector3(0.0, WardenConstants.EYE_HEIGHT, 0.0)
	# The only camera of the page: the engine makes it the current one, and so the listener.
	add_child(listener)
	_player = AudioStreamPlayer3D.new()
	_player.name = "Player"
	SoundSetup.configure_cry_player(_player)
	_player.bus = SLOT
	_player.position = listener.position + Vector3(0.0, 0.0, -SoundConstants.AUDITION_AHEAD)
	add_child(_player)
	var page: Control = Control.new()
	page.name = "Page"
	page.theme = WatchTheme.build()
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(page)
	_line = WatchTheme.make_label(WatchTheme.LABEL_STYLE)
	_line.name = "Line"
	page.add_child(_line)


## Starts the clip after the current one (the first after the last), or says why none plays.
func _play_next() -> void:
	# The quiet starts over whatever happens next: a clip that cannot be played is tried again
	# after another quiet, not on every frame.
	_quiet_s = 0.0
	if _clips.is_empty():
		_show(NO_CLIPS)
		return
	var next: int = (_index + 1) % _clips.size()
	var clip_path: String = _clips[next]
	# The two libraries' folders differ, so a path belongs to one of them only.
	var is_before: bool = before != null and before.has(clip_path)
	var cries: WatchCryLibrary = before if is_before else session.cries
	var level: NightTypes.Level = cries.level_of(clip_path)
	var problem: String = SoundSetup.route_slot(SLOT, level)
	if not problem.is_empty():
		# The game's buses are not in place: playing would be heard unmeasured. Stop here.
		_index = -1
		_show(problem)
		return
	_index = next
	_gap_s = gap_after(level)
	_player.stream = cries.stream_for(clip_path)
	_player.volume_db = cries.gain_db(clip_path)
	_player.play()
	var in_level: PackedStringArray = cries.clips_for(level)
	# A clip the table has no number for plays at 0 dB, unmeasured: the line must not read as a
	# measured +0.0 (the page does not show the start page's list of problems).
	var gain_text: String = NO_GAIN
	if cries.has_gain(clip_path):
		gain_text = "gain %s dB" % ("%+.1f" % cries.gain_db(clip_path)).replace("-", "−")
	var line: String = "%s %d of %d · %s · %s" % [NightTypes.level_id(level), in_level.find(clip_path) + 1, in_level.size(),
			clip_path.get_file().get_basename(), gain_text]
	if before != null:
		line = "%s · %s" % [BEFORE if is_before else AFTER, line]
	_show(line)


func _show(text: String) -> void:
	_line.text = text
	_place_line()


## Centres the line on the canvas, moved by at most 1 px so that its text starts on an even canvas
## pixel and is sharp in a 1080p window too (WatchTheme.sharp_px()). Again whenever the text or
## the canvas changes.
func _place_line() -> void:
	_line.reset_size()
	var canvas: Vector2 = get_viewport().get_visible_rect().size
	_line.position = WatchTheme.sharp_px((canvas - _line.size) / 2.0, Vector2(0.0, WatchTheme.text_rise(_line)))
