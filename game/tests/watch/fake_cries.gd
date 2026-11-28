## Test help: a WatchCryLibrary on fakes (a folder listing, raw files, a loader and a table file),
## for the tests of the library, the cry gallery and Main. Not a test file: it has no `_test_`
## function. The table is written under user://watch_cries_selftest/, which clear() empties.
class_name FakeCries
extends RefCounted

const SELFTEST_DIR: String = "user://watch_cries_selftest"
## The game's cry folder, written out (story 2.1 AC 1): fake clips get the keys real ones have.
const ROOT: String = "res://audio/watch/cries"

static var _tables_written: int = 0


## Removes every table a test wrote. Called before and after a file's tests.
static func clear() -> void:
	if not DirAccess.dir_exists_absolute(SELFTEST_DIR):
		return
	for file_name: String in DirAccess.get_files_at(SELFTEST_DIR):
		DirAccess.remove_absolute(SELFTEST_DIR.path_join(file_name))
	DirAccess.remove_absolute(SELFTEST_DIR)


## The path a clip named `file_name` in `level`'s folder has.
static func path(level: String, file_name: String) -> String:
	return "%s/%s/%s" % [ROOT, level, file_name]


## A silent clip of `seconds`, as the importer makes them: 16-bit, mono, 44.1 kHz.
static func clip(seconds: float) -> AudioStreamWAV:
	var wav: AudioStreamWAV = AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = 44100
	wav.stereo = false
	var data: PackedByteArray = PackedByteArray()
	data.resize(2 * roundi(seconds * 44100.0))
	wav.data = data
	return wav


## Writes `table` (any JSON value) to a new file and returns its path.
static func write_table(table: Variant) -> String:
	return write_text(JSON.stringify(table))


## Writes `text` as it is to a new table file and returns its path: for a file that is not JSON,
## or that holds a number JSON.stringify() would not write (1e999).
static func write_text(text: String) -> String:
	DirAccess.make_dir_recursive_absolute(SELFTEST_DIR)
	_tables_written += 1
	var table_path: String = SELFTEST_DIR.path_join("table_%d.json" % _tables_written)
	var file: FileAccess = FileAccess.open(table_path, FileAccess.WRITE)
	file.store_string(text)
	file.close()
	return table_path


## A table giving every `.wav` of `listed` the gain `gain_db`.
static func table_for(listed: Dictionary, gain_db: float = 0.0) -> Dictionary:
	var gains: Dictionary = {}
	for level: String in listed:
		for file_name: String in listed[level]:
			if file_name.get_extension().to_lower() == "wav":
				gains[path(level, file_name)] = gain_db
	return {"gains_db": gains}


## A library, not yet discovered, whose folders hold `listed` ({level folder: [file names]}, as
## ResourceLoader.list_directory() gives them). `table` is the loudness table's JSON value; null
## means no file. `raw` gives a folder's raw files where they differ from the listing.
## `unloadable` names files the loader returns nothing for.
static func library(listed: Dictionary, table: Variant, raw: Dictionary = {},
		unloadable: PackedStringArray = PackedStringArray()) -> WatchCryLibrary:
	var cries: WatchCryLibrary = WatchCryLibrary.new()
	cries.check_raw_files = true
	cries.list_folder = func(folder: String) -> PackedStringArray:
		return PackedStringArray(listed.get(folder.trim_suffix("/").get_file(), []))
	cries.list_raw_files = func(folder: String) -> PackedStringArray:
		var level: String = folder.trim_suffix("/").get_file()
		return PackedStringArray(raw.get(level, listed.get(level, [])))
	cries.load_clip = func(clip_path: String) -> Variant:
		return null if unloadable.has(clip_path.get_file()) else FakeCries.clip(0.5)
	cries.table_path = SELFTEST_DIR.path_join("no_such_table.json") if table == null else write_table(table)
	return cries


## Three levels with one, two and one clips, each with a gain: a library with no problem.
static func good_listing() -> Dictionary:
	return {"above": ["11_ann_1.wav"], "inside": ["22_bo_1.wav", "22_bo_2.wav"], "below": ["33_cy_1.wav"]}
