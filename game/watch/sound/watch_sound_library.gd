## The game's sounds that are not a level's cry (story 2.4 D8): the tune's phrase and the straining
## rope first; every later sound of the game joins through its row. The cries have their own
## library (WatchCryLibrary), which is not widened: its "no stand-in here" rule stays as it is.
##
## For every row of the sound-and-cue table whose clips are not a cry folder, the clips column is
## `<folder>/<what>` (story 2.4 D7): the row's clips are the `.wav` files named `<what>_<n>.wav`, or
## `placeholder_<what>_<n>.wav` while they are stand-ins, in `audio/watch/<folder>/`. Each is loaded
## once, and one gain per clip is read from that folder's own `loudness.json` (the cries' table's
## shape, written by tools/measure_watch_loudness.gd).
##
## Main makes one at start, runs discover() before any screen (AD-25: no load() during play) and
## hands it on as WatchSession.sounds. Everything wrong is a line in `problems`, starting with its
## code; nothing is pushed here, because Main reports every setup problem once (AD-28).
##
## A stand-in alone is no problem: until story 5.9 these folders hold only stand-ins, and a smoke
## run fails on any warning. A stand-in beside a real clip in one folder is one
## (`sound.placeholder_mixed`): a stand-in never sits beside a real sound.
##
## It does not pick a clip: which clip plays is the audio node's choice.
class_name WatchSoundLibrary
extends RefCounted

## A synthesised stand-in's name starts with this (tools/make_watch_stand_ins.py).
const PLACEHOLDER_PREFIX: String = "placeholder_"

## The folder the sounds' folders are in. The tests keep it and swap the Callables below.
var root: String = SoundConstants.SOUND_ROOT
## The folder the loudness tables' folders are in: a folder's table is
## `<table_root>/<folder>/loudness.json`. The tests swap in one of their own.
var table_root: String = SoundConstants.SOUND_ROOT
## The rows read, as content/sound_cues.gd has them. The tests swap in rows of their own.
var rows: Array[Array] = SoundCues.ROWS
## Everything found wrong by the last discover(), one line each, starting with its code.
var problems: PackedStringArray = []
## Lists one folder as ResourceLoader.list_directory() does. The tests swap in fakes.
var list_folder: Callable = ResourceLoader.list_directory
## Loads one clip path. Empty means load(); the tests swap in fakes.
var load_clip: Callable = Callable()

## sound id -> the paths of its clips that loaded, in file-name order, for every row read.
var _clips: Dictionary[StringName, PackedStringArray] = {}
## clip path -> its stream, for the clips that loaded.
var _streams: Dictionary[String, AudioStream] = {}
## clip path -> its gain in dB, for the clips its folder's table has a number for.
var _gains: Dictionary[String, float] = {}


## Pure: the folder name of a row's clips column (`bridge` of `bridge/strain`).
static func folder_of(clips: String) -> String:
	return clips.get_slice("/", 0)


## Pure: what a row's clips are called (`strain` of `bridge/strain`).
static func what_of(clips: String) -> String:
	return clips.get_slice("/", 1)


## Pure: true when `file_name` is a clip of `what`: `<what>_<n>.wav` or
## `placeholder_<what>_<n>.wav`, n being digits only. So a row never takes another sound's clip
## from the folder they share (`strain_1.wav` is not a clip of `hook`, nor `strain_low_1.wav` of
## `strain`).
static func is_clip_of(file_name: String, what: String) -> bool:
	if file_name.get_extension().to_lower() != "wav":
		return false
	var stem: String = file_name.get_basename().trim_prefix(PLACEHOLDER_PREFIX)
	if not stem.begins_with(what + "_"):
		return false
	var number: String = stem.trim_prefix(what + "_")
	if number.is_empty():
		return false
	for i: int in number.length():
		if not "0123456789".contains(number[i]):
			return false
	return true


## Finds and loads every clip, reads the tables and fills `problems`. Calling it again starts over.
func discover() -> void:
	problems.clear()
	_clips.clear()
	_streams.clear()
	_gains.clear()
	# folder -> its clips that loaded and those that did not, over every row that names the folder:
	# a folder's table is read once, however many sounds share it.
	var loaded: Dictionary[String, PackedStringArray] = {}
	var unloadable: Dictionary[String, Dictionary] = {}
	for row: Array in rows:
		var clips: String = row[SoundCues.CLIPS]
		if clips.begins_with(SoundCues.CRY_CLIPS_PREFIX):
			continue
		var folder: String = folder_of(clips)
		if not loaded.has(folder):
			loaded[folder] = PackedStringArray()
			unloadable[folder] = {}
			_note_mixed(folder)
		var failed: PackedStringArray = _discover_row(row[SoundCues.SOUND], folder, what_of(clips))
		loaded[folder] = loaded[folder] + clips_of(row[SoundCues.SOUND])
		for clip_path: String in failed:
			unloadable[folder][clip_path] = true
	for folder: String in loaded:
		if loaded[folder].is_empty() and unloadable[folder].is_empty():
			# A folder with no clip of any row: each row is a sound.no_clips already, and there is
			# nothing for a table to give a gain to.
			continue
		var bad: Dictionary[String, bool] = {}
		bad.assign(unloadable[folder])
		problems.append_array(WatchCryLibrary.read_gains(table_path_of(folder), loaded[folder], bad, _gains))


## One row: lists its folder, loads the clips that are its own and notes the problems. Returns the
## paths of its clips that did not load.
func _discover_row(sound: StringName, folder: String, what: String) -> PackedStringArray:
	var folder_path: String = folder_path_of(folder)
	var paths: PackedStringArray = []
	var failed: PackedStringArray = []
	var failed_names: PackedStringArray = []
	for file_name: String in WatchCryLibrary.wav_names(list_folder.call(folder_path)):
		if not is_clip_of(file_name, what):
			continue
		var clip_path: String = folder_path.path_join(file_name)
		var stream: Variant = load_clip.call(clip_path) if load_clip.is_valid() else load(clip_path)
		if stream is AudioStream:
			paths.append(clip_path)
			_streams[clip_path] = stream
		else:
			failed.append(clip_path)
			failed_names.append(file_name)
	_clips[sound] = paths
	if paths.is_empty():
		problems.append("sound.no_clips: no clip for '%s' (%s_<n>.wav or %s%s_<n>.wav) in %s"
				% [sound, what, PLACEHOLDER_PREFIX, what, folder_path])
	if not failed.is_empty():
		problems.append("sound.unloadable: %s in %s did not load; open the project in the editor (or run  %s)"
				% [", ".join(failed_names), folder_path, WatchCryLibrary.IMPORT_COMMAND])
	return failed


## A folder that holds a stand-in and a real clip side by side is `sound.placeholder_mixed`,
## whichever sounds they belong to.
func _note_mixed(folder: String) -> void:
	var folder_path: String = folder_path_of(folder)
	var stand_ins: PackedStringArray = []
	var real: PackedStringArray = []
	for file_name: String in WatchCryLibrary.wav_names(list_folder.call(folder_path)):
		if file_name.to_lower().begins_with(PLACEHOLDER_PREFIX):
			stand_ins.append(file_name)
		else:
			real.append(file_name)
	if not stand_ins.is_empty() and not real.is_empty():
		problems.append("sound.placeholder_mixed: %s holds the stand-in %s beside %s; a stand-in never sits beside a real sound"
				% [folder_path, ", ".join(stand_ins), ", ".join(real)])


## The path of the folder named `folder`, with its closing slash.
func folder_path_of(folder: String) -> String:
	return root.path_join(folder) + "/"


## The path of the loudness table of the folder named `folder`.
func table_path_of(folder: String) -> String:
	return table_root.path_join(folder).path_join(SoundConstants.SOUND_TABLE_FILE)


## The sounds read: every row that is not a level's cry, in table order.
func sounds() -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(_clips.keys())
	return out


## `sound`'s clips that loaded, in file-name order; none for a sound it did not read.
func clips_of(sound: StringName) -> PackedStringArray:
	return _clips.get(sound, PackedStringArray())


## The stream loaded for `clip_path` by discover(), or null if it has none.
func stream_for(clip_path: String) -> AudioStream:
	return _streams.get(clip_path, null)


## The gain in dB that brings `clip_path` to its sound's loudness; 0 for a path with no number (a
## missing entry was already a setup problem).
func gain_db(clip_path: String) -> float:
	return _gains.get(clip_path, 0.0)


## True when a table gave `clip_path` a gain: gain_db()'s 0 is then a measured 0, not a gap.
func has_gain(clip_path: String) -> bool:
	return _gains.has(clip_path)
