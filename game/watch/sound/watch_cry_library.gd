## The game's cry library (AD-65): its own copy of the ear test's, for the game's own clips
## (AD-39). It finds the `.wav` clips of each level under `audio/watch/cries/<level>/`, loads each
## once so no level ever offers a clip that would play as silence, and reads one gain per clip
## from the loudness table (story 2.1 D4: a clip plays only through its own level, one kind per
## level, so there is one number per clip).
##
## Main makes one at start, runs discover() before any screen (AD-25: no load() during play) and
## hands it on as WatchSession.cries. Everything wrong is a line in `problems`, starting with its
## code; nothing is pushed here, because Main reports every setup problem once (AD-28).
##
## It does not pick a clip: which clip a cry plays is the cry player's choice (story 2.2), and
## kinds are never mixed across levels.
##
## ResourceLoader.list_directory() lists only files Godot has imported, so outside exported builds
## the raw files of each folder are compared with it: a `.wav` dropped in and not yet imported is a
## problem, not a clip that silently is not there.
class_name WatchCryLibrary
extends RefCounted

## A synthesized stand-in's name starts with this (the ear test's make_placeholder_cries.py). One
## never sits in a game cry folder (NFR21: every clip is a credited human recording).
const PLACEHOLDER_PREFIX: String = "placeholder_"
## What an agent runs to fix an import problem (Sonlm opens the project in the editor instead).
const IMPORT_COMMAND: String = "godot --headless --path game --import"
const MEASURE_COMMAND: String = "godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write"

## The cry folder. The tests keep it and swap the Callables below.
var root: String = SoundConstants.CRY_ROOT
## The loudness table's file. The tests swap in one of their own.
var table_path: String = SoundConstants.LOUDNESS_TABLE_PATH
## Everything found wrong by the last discover(), one line each, starting with its code.
var problems: PackedStringArray = []
## Compare the raw files with the imported ones (an exported build has no raw files).
var check_raw_files: bool = not OS.has_feature("template")
## Lists one folder as ResourceLoader.list_directory() does. The tests swap in fakes.
var list_folder: Callable = ResourceLoader.list_directory
## Lists the raw file names in one folder. Empty means DirAccess.get_files_at(); tests swap it.
var list_raw_files: Callable = Callable()
## Loads one clip path. Empty means load(); the tests swap in fakes.
var load_clip: Callable = Callable()

## level -> the paths of its clips that loaded, in file-name order.
var _clips: Dictionary[NightTypes.Level, PackedStringArray] = {}
## clip path -> its stream, for the clips that loaded.
var _streams: Dictionary[String, AudioStream] = {}
## clip path -> its level.
var _levels: Dictionary[String, NightTypes.Level] = {}
## clip path -> its gain in dB, for the clips the table has a number for.
var _gains: Dictionary[String, float] = {}
## The paths of the listed clips that did not load: each is already a sound.unloadable problem,
## so its table entry is not also called stale.
var _unloadable: Dictionary[String, bool] = {}


## The `.wav` names among `names` (any case), sorted. Every other file is left out, and so is a
## folder (listed with a `/` at its end, which leaves it no extension).
static func wav_names(names: PackedStringArray) -> PackedStringArray:
	var clips: PackedStringArray = []
	for file_name: String in names:
		if file_name.get_extension().to_lower() == "wav":
			clips.append(file_name)
	clips.sort()
	return clips


## Finds and loads every clip, reads the table and fills `problems`. Calling it again starts over.
func discover() -> void:
	problems.clear()
	_clips.clear()
	_streams.clear()
	_levels.clear()
	_gains.clear()
	_unloadable.clear()
	for level: NightTypes.Level in SoundConstants.LEVEL_ORDER:
		_discover_level(level)
	_read_table()


func _discover_level(level: NightTypes.Level) -> void:
	var folder: String = folder_for(level)
	var listed: PackedStringArray = wav_names(list_folder.call(folder))
	var paths: PackedStringArray = []
	var unloadable: PackedStringArray = []
	for file_name: String in listed:
		var clip_path: String = folder.path_join(file_name)
		var loaded: Variant = load_clip.call(clip_path) if load_clip.is_valid() else load(clip_path)
		if loaded is AudioStream:
			paths.append(clip_path)
			_streams[clip_path] = loaded
			_levels[clip_path] = level
		else:
			unloadable.append(file_name)
			_unloadable[clip_path] = true
	_clips[level] = paths
	var not_imported: PackedStringArray = []
	if check_raw_files:
		for raw_name: String in wav_names(_raw_files(folder)):
			if not listed.has(raw_name):
				not_imported.append(raw_name)
	var placeholders: PackedStringArray = []
	for file_name: String in listed + not_imported:
		if file_name.to_lower().begins_with(PLACEHOLDER_PREFIX):
			placeholders.append(file_name)
	if paths.is_empty():
		problems.append("sound.no_clips: no cry clip for '%s' in %s" % [NightTypes.level_id(level), folder])
	if not not_imported.is_empty():
		problems.append("sound.not_imported: %s in %s is not imported yet; open the project in the editor (or run  %s)"
				% [", ".join(not_imported), folder, IMPORT_COMMAND])
	if not unloadable.is_empty():
		problems.append("sound.unloadable: %s in %s did not load; open the project in the editor (or run  %s)"
				% [", ".join(unloadable), folder, IMPORT_COMMAND])
	if not placeholders.is_empty():
		problems.append("sound.placeholder: %s in %s is a stand-in; the game's cry folders hold only credited recordings"
				% [", ".join(placeholders), folder])


## Reads one gain per clip. A value from JSON is a Variant, so each is checked before use: a clip
## whose entry is missing or not a finite number plays at 0 dB and is a problem, because it would
## be louder or quieter than the rest (a level giveaway).
func _read_table() -> void:
	problems.append_array(read_gains(table_path, all_clips(), _unloadable, _gains))


## Reads the loudness table at `at_path` for `clips` (the clips that loaded), writing each one's
## gain into `into`, and returns what is wrong, each line starting with its code: no file, a file
## that is not a table (`sound.no_loudness_table`), a clip with no finite number
## (`sound.no_loudness`), an entry for a path that is neither among `clips` nor in `unloadable`
## (`sound.stale_loudness`). The one way a table is read: this library and WatchSoundLibrary (story
## 2.4 D8) both call it, so a table of either is judged the same way. Nothing is pushed.
static func read_gains(at_path: String, clips: PackedStringArray, unloadable: Dictionary[String, bool],
		into: Dictionary[String, float]) -> PackedStringArray:
	var found: PackedStringArray = []
	if not FileAccess.file_exists(at_path):
		found.append("sound.no_loudness_table: no loudness table at %s; run  %s" % [at_path, MEASURE_COMMAND])
		return found
	# JSON.parse_string() logs an engine error on text that does not parse; nothing is pushed here
	# (AD-28), so the file is parsed by an instance, which only answers.
	var json: JSON = JSON.new()
	if json.parse(FileAccess.get_file_as_string(at_path)) != OK:
		found.append("sound.no_loudness_table: %s is not valid JSON (line %d: %s); run  %s"
				% [at_path, json.get_error_line() + 1, json.get_error_message(), MEASURE_COMMAND])
		return found
	var table: Variant = json.data
	if not table is Dictionary or not (table as Dictionary).get("gains_db") is Dictionary:
		found.append("sound.no_loudness_table: %s holds no table of gains (gains_db); run  %s" % [at_path, MEASURE_COMMAND])
		return found
	var gains: Dictionary = (table as Dictionary)["gains_db"]
	var missing: PackedStringArray = []
	for clip_path: String in clips:
		var gain: Variant = gains.get(clip_path)
		# 1e999 is a number to JSON and infinite here: no gain at all.
		if (gain is float or gain is int) and is_finite(float(gain)):
			into[clip_path] = float(gain)
		else:
			missing.append(clip_path.get_file())
	var stale: PackedStringArray = []
	for key: Variant in gains:
		# An entry for a clip that is gone, or a key from outside the folder. A clip that is there
		# and did not load is not gone: it is a sound.unloadable problem already.
		if not key is String or not (clips.has(key) or unloadable.has(key)):
			stale.append(str(key))
	if not missing.is_empty():
		found.append("sound.no_loudness: no measured gain for %s in %s; run  %s"
				% [", ".join(missing), at_path, MEASURE_COMMAND])
	if not stale.is_empty():
		found.append("sound.stale_loudness: %s has an entry with no clip: %s; run  %s"
				% [at_path, ", ".join(stale), MEASURE_COMMAND])
	return found


## The gain in dB that brings `clip_path` to the common loudness; 0 for a path with no number (a
## missing entry was already a setup problem).
func gain_db(clip_path: String) -> float:
	return _gains.get(clip_path, 0.0)


## True when the table gave `clip_path` a gain: gain_db()'s 0 is then a measured 0, not a gap.
func has_gain(clip_path: String) -> bool:
	return _gains.has(clip_path)


func folder_for(level: NightTypes.Level) -> String:
	return root.path_join(NightTypes.level_id(level)) + "/"


## `level`'s clips that loaded, in file-name order.
func clips_for(level: NightTypes.Level) -> PackedStringArray:
	return _clips.get(level, PackedStringArray())


## Every clip that loaded: above's, then inside's, then below's.
func all_clips() -> PackedStringArray:
	var all: PackedStringArray = []
	for level: NightTypes.Level in SoundConstants.LEVEL_ORDER:
		all.append_array(clips_for(level))
	return all


## True when `clip_path` is a clip discover() loaded.
func has(clip_path: String) -> bool:
	return _streams.has(clip_path)


## The stream loaded for `clip_path` by discover(), or null if it has none.
func stream_for(clip_path: String) -> AudioStream:
	return _streams.get(clip_path, null)


## The level whose folder `clip_path` was found in. Ask only about a clip has() knows: any other
## path gives BELOW.
func level_of(clip_path: String) -> NightTypes.Level:
	return _levels.get(clip_path, NightTypes.Level.BELOW)


func _raw_files(folder: String) -> PackedStringArray:
	if list_raw_files.is_valid():
		return list_raw_files.call(folder)
	if not DirAccess.dir_exists_absolute(folder):
		return PackedStringArray()
	return DirAccess.get_files_at(folder)
