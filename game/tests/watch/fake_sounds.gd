## Test help: a WatchSoundLibrary on fakes (a folder listing, a loader and table files), for the
## tests of the library, the two audio nodes and Main (story 2.4 D8). Not a test file: it has no
## `_test_` function. The tables are written under user://watch_sounds_selftest/, which clear()
## empties; each library made here has a table folder of its own under it.
class_name FakeSounds
extends RefCounted

const SELFTEST_DIR: String = "user://watch_sounds_selftest"
## The game's sound folder, written out: fake clips get the keys real ones have.
const ROOT: String = "res://audio/watch"
## The fake tune's, the fake rope's, (story 2.5) the fake wind's and (story 2.8) the fake town bell's
## clip and gain in good(), written out for the tests.
const TUNE_CLIP: String = "res://audio/watch/tune/placeholder_phrase_1.wav"
const ROPE_CLIP: String = "res://audio/watch/bridge/placeholder_strain_1.wav"
const WIND_CLIP: String = "res://audio/watch/ambience/placeholder_wind_1.wav"
const BELL_CLIP: String = "res://audio/watch/town/placeholder_bell_1.wav"
const TUNE_GAIN_DB: float = -2.6
const ROPE_GAIN_DB: float = 1.7
const WIND_GAIN_DB: float = -28.4
const BELL_GAIN_DB: float = -26.3
## Story 2.6: the ally's six lines as stand-ins, one clip each, all at this gain in good().
const LINE_IDS: Array[StringName] = [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]
const LINE_GAIN_DB: float = -0.4

static var _libraries_made: int = 0


## Removes every table a test wrote. Called before and after a file's tests.
static func clear() -> void:
	_remove(SELFTEST_DIR)


static func _remove(dir: String) -> void:
	if not DirAccess.dir_exists_absolute(dir):
		return
	for sub: String in DirAccess.get_directories_at(dir):
		_remove(dir.path_join(sub))
	for file_name: String in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(file_name))
	DirAccess.remove_absolute(dir)


## The path a clip named `file_name` in the folder named `folder` has.
static func path(folder: String, file_name: String) -> String:
	return "%s/%s/%s" % [ROOT, folder, file_name]


## A table giving every `.wav` of `listed`'s `folder` the gain `gain_db`.
static func table_for(listed: Dictionary, folder: String, gain_db: float = 0.0) -> Dictionary:
	var gains: Dictionary = {}
	for file_name: String in listed.get(folder, []):
		if file_name.get_extension().to_lower() == "wav":
			gains[path(folder, file_name)] = gain_db
	return {"gains_db": gains}


## A library, not yet discovered, whose folders hold `listed` ({folder name: [file names]}, as
## ResourceLoader.list_directory() gives them). `tables` is {folder name: the table's JSON value, or
## a String written as it is}; a folder with no key has no table file. `unloadable` names files the
## loader returns nothing for. `rows` are the rows it reads; the game's own unless given.
static func library(listed: Dictionary, tables: Dictionary, unloadable: PackedStringArray = PackedStringArray(),
		rows: Array[Array] = SoundCues.ROWS) -> WatchSoundLibrary:
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	sounds.rows = rows
	sounds.list_folder = func(folder: String) -> PackedStringArray:
		return PackedStringArray(listed.get(folder.trim_suffix("/").get_file(), []))
	sounds.load_clip = func(clip_path: String) -> Variant:
		return null if unloadable.has(clip_path.get_file()) else FakeCries.clip(0.5)
	_libraries_made += 1
	sounds.table_root = SELFTEST_DIR.path_join("library_%d" % _libraries_made)
	for folder: String in tables:
		var table: Variant = tables[folder]
		DirAccess.make_dir_recursive_absolute(sounds.table_root.path_join(folder))
		var file: FileAccess = FileAccess.open(sounds.table_path_of(folder), FileAccess.WRITE)
		file.store_string(table if table is String else JSON.stringify(table))
		file.close()
	return sounds


## The path the fake stand-in clip of the ally's line `id` has.
static func line_clip(id: StringName) -> String:
	return path("ally", "placeholder_%s_1.wav" % id)


## The game's sounds that are not cries as stand-ins, one clip each (the tune, the rope, the wind,
## since story 2.6 the ally's six lines, and since story 2.8 the town bell): a listing with no problem.
static func good_listing() -> Dictionary:
	var lines: Array = []
	for id: StringName in LINE_IDS:
		lines.append("placeholder_%s_1.wav" % id)
	return {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav"],
			"ambience": ["placeholder_wind_1.wav"], "ally": lines, "town": ["placeholder_bell_1.wav"],
			"deck": ["placeholder_hook_1.wav", "placeholder_step_1.wav", "placeholder_trapdoor_1.wav"]}


## A table for each folder of `listed`, every clip at `gain_db`: what library() takes as `tables`.
static func tables_for(listed: Dictionary, gain_db: float = 0.0) -> Dictionary:
	var tables: Dictionary = {}
	for folder: String in listed:
		tables[folder] = table_for(listed, folder, gain_db)
	return tables


## A discovered library of good_listing() with no problem: the tune's clip at TUNE_GAIN_DB, the
## rope's at ROPE_GAIN_DB, the wind's at WIND_GAIN_DB, each of the ally's lines at LINE_GAIN_DB, the
## town bell's at BELL_GAIN_DB.
static func good() -> WatchSoundLibrary:
	var listed: Dictionary = good_listing()
	var sounds: WatchSoundLibrary = library(listed, {"tune": table_for(listed, "tune", TUNE_GAIN_DB),
			"bridge": table_for(listed, "bridge", ROPE_GAIN_DB), "ambience": table_for(listed, "ambience", WIND_GAIN_DB),
			"ally": table_for(listed, "ally", LINE_GAIN_DB), "town": table_for(listed, "town", BELL_GAIN_DB),
			"deck": table_for(listed, "deck")})
	sounds.discover()
	return sounds
