## The cry gallery (`--show=cry_gallery`; story 2.1 D1): a dark debug page that plays every clip
## of the session's cry library in turn, for Sonlm's ear (M1 and M2 of story 2.1: are they equally
## loud, does each sound like its kind, are the re-cut ones cleaner). It is not a night: no rule
## plays a cry until story 2.2, and nothing here ticks a sim.
##
## Each clip plays from straight ahead through CrySlot1 and its own level's bus at its measured
## gain, on a player set up as every cry player is (SoundSetup, story 2.1 D2), so what is heard
## here is what the loudness tool measured. Above's clips come first, then inside's, then below's,
## each folder in file-name order, with GALLERY_GAP_S of quiet before each; then it starts over.
## One line names what is playing. It handles no input: leaving is closing the window.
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

## The quiet before each clip, the first included, in seconds: long enough to tell two clips apart
## and for most of a room's tail to fall away. A debug value, not a rule of play.
const GALLERY_GAP_S: float = 1.5
## The slot every clip plays through. The four cry slots are identical (a test compares them), so
## what is heard through one holds for all.
const SLOT: StringName = &"CrySlot1"
## The line when the library has no clip (a setup problem, listed on the title).
const NO_CLIPS: String = "no cry clips"
## The line during the first quiet, before any clip has played.
const CLIP_COUNT: String = "%d cry clips"

## Handed over by DebugTools.make_gallery() before the node enters the tree.
var session: WatchSession

var _clips: PackedStringArray = []
## The clip playing, as an index into _clips; -1 before the first and while none could be played.
var _index: int = -1
## How long nothing has sounded, since the page opened or the last clip ended.
var _quiet_s: float = 0.0
var _player: AudioStreamPlayer3D
var _line: Label


func _ready() -> void:
	_build()
	if session != null:
		_clips = session.cries.all_clips()
	get_viewport().size_changed.connect(_place_line)
	_show(NO_CLIPS if _clips.is_empty() else CLIP_COUNT % _clips.size())


func _process(delta: float) -> void:
	tick(delta, _player.playing)


## One frame: `delta` seconds went by, and a clip is sounding or not. After GALLERY_GAP_S without
## sound the next clip starts (or, when none could be played, the first is tried again). A test
## calls this with times of its own.
func tick(delta: float, playing: bool) -> void:
	if playing:
		_quiet_s = 0.0
		return
	_quiet_s += delta
	if _quiet_s >= GALLERY_GAP_S:
		_play_next()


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
	if _clips.is_empty():
		_show(NO_CLIPS)
		return
	var next: int = (_index + 1) % _clips.size()
	var clip_path: String = _clips[next]
	var cries: WatchCryLibrary = session.cries
	var level: NightTypes.Level = cries.level_of(clip_path)
	var problem: String = SoundSetup.route_slot(SLOT, level)
	if not problem.is_empty():
		# The game's buses are not in place: playing would be heard unmeasured. Stop here.
		_index = -1
		_show(problem)
		return
	_index = next
	_quiet_s = 0.0
	_player.stream = cries.stream_for(clip_path)
	_player.volume_db = cries.gain_db(clip_path)
	_player.play()
	var in_level: PackedStringArray = cries.clips_for(level)
	_show("%s %d of %d · %s · gain %s dB" % [NightTypes.level_id(level), in_level.find(clip_path) + 1, in_level.size(),
			clip_path.get_file().get_basename(), ("%+.1f" % cries.gain_db(clip_path)).replace("-", "−")])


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
