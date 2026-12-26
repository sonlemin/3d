## WatchSoundLibrary (story 2.4 AC 4, 5; D7, D8): the game's sounds that are not a level's cry. For
## each such row of the sound-and-cue table it finds the clips named `<what>_<n>.wav` or
## `placeholder_<what>_<n>.wav` in the row's folder, loads each once, reads one gain per clip from
## that folder's loudness table, and collects every setup problem without pushing any. Fakes stand
## in for the folder listing, the loader and the tables; the last tests read the real folders.
## Written out from the story: the tune's phrase is tune/placeholder_phrase_1.wav, 4.3 s (258
## ticks); the straining rope is bridge/placeholder_strain_1.wav, 1.7 s (102 ticks); both, the
## bell and the wind are 16-bit, mono, 44,100 Hz, imported uncompressed (D14).
extends TestCase

const TUNE: StringName = &"tune"
const ROPE: StringName = &"rope_strained"
## The rows the cases on fakes are run on: the tune and the rope as the game has them (story 2.4),
## after a cry's row, which the library must pass over. The game's own table has the wind too since
## story 2.5 (the good library and the real folders below read it); a case here is about one
## folder's clips or one table, and a third folder in each would say nothing more.
const TUNE_AND_ROPE: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"tune", "tune/phrase", &"Below", &"ropes_sway", NightTypes.Cue.POINTER],
	[&"rope_strained", "bridge/strain", &"Bridge", &"ropes_shake", NightTypes.Cue.POINTER],
]
## Two sounds in one folder, for the cases the game's own rows do not have yet.
const TWO_IN_BRIDGE: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"hook_struck", "bridge/hook", &"Bridge", &"hook_flashes", NightTypes.Cue.POINTER],
	[&"rope_strained", "bridge/strain", &"Bridge", &"ropes_shake", NightTypes.Cue.POINTER],
]


func _before_all() -> void:
	FakeSounds.clear()
	FakeCries.clear()


func _after_all() -> void:
	FakeSounds.clear()
	FakeCries.clear()


## The code of each problem line: the text before its first colon.
func _codes(problems: PackedStringArray) -> PackedStringArray:
	var codes: PackedStringArray = []
	for problem: String in problems:
		codes.append(problem.get_slice(":", 0))
	return codes


func _discovered(listed: Dictionary, tables: Dictionary, unloadable: PackedStringArray = PackedStringArray(),
		rows: Array[Array] = TUNE_AND_ROPE) -> WatchSoundLibrary:
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, tables, unloadable, rows)
	sounds.discover()
	return sounds


## Both folders' tables for `listed`, every clip at `gain_db`.
func _tables(listed: Dictionary, gain_db: float = 0.0) -> Dictionary:
	var tables: Dictionary = {}
	for folder: String in listed:
		tables[folder] = FakeSounds.table_for(listed, folder, gain_db)
	return tables


func _test_which_file_is_a_clip_of_a_sound() -> void:
	# D7: `<what>_<n>.wav`, or `placeholder_<what>_<n>.wav` while it is a stand-in.
	var yes: PackedStringArray = ["strain_1.wav", "strain_2.wav", "strain_12.wav", "placeholder_strain_1.wav",
			"strain_1.WAV", "strain_007.wav"]
	for file_name: String in yes:
		_check("names: %s is a clip of strain" % file_name, WatchSoundLibrary.is_clip_of(file_name, "strain"))
	var no: PackedStringArray = ["hook_1.wav", "placeholder_hook_1.wav", "strain_low_1.wav", "strain_.wav", "strain.wav",
			"strain_1a.wav", "strain_-1.wav", "strain_1.ogg", "strain_1.wav.import", "restrain_1.wav",
			"placeholder_placeholder_strain_1.wav", "strain_1_2.wav", "_1.wav", "strain_1"]
	for file_name: String in no:
		_check("names: %s is not a clip of strain" % file_name, not WatchSoundLibrary.is_clip_of(file_name, "strain"))
	_check("names: bridge/strain is the folder bridge and the clips strain", WatchSoundLibrary.folder_of("bridge/strain") == "bridge"
			and WatchSoundLibrary.what_of("bridge/strain") == "strain")
	_check("names: tune/phrase is the folder tune and the clips phrase", WatchSoundLibrary.folder_of("tune/phrase") == "tune"
			and WatchSoundLibrary.what_of("tune/phrase") == "phrase")


func _test_a_good_library_has_no_problem() -> void:
	var sounds: WatchSoundLibrary = FakeSounds.good()
	_check("sounds: every sound of the game's as a stand-in, each with a gain: no problem", sounds.problems.is_empty(),
			str(sounds.problems))
	_check("sounds: the tune has its one clip, tune/placeholder_phrase_1.wav",
			sounds.clips_of(TUNE) == PackedStringArray(["res://audio/watch/tune/placeholder_phrase_1.wav"]), str(sounds.clips_of(TUNE)))
	_check("sounds: the rope has its one clip, bridge/placeholder_strain_1.wav",
			sounds.clips_of(ROPE) == PackedStringArray(["res://audio/watch/bridge/placeholder_strain_1.wav"]), str(sounds.clips_of(ROPE)))
	# Story 2.5: the wind's row is read as the other two are, from its own folder and table.
	_check("sounds: the wind has its one clip, ambience/placeholder_wind_1.wav, at its own table's gain (-28.4 dB)",
			sounds.clips_of(&"wind") == PackedStringArray(["res://audio/watch/ambience/placeholder_wind_1.wav"])
			and is_equal_approx(sounds.gain_db(FakeSounds.WIND_CLIP), -28.4) and sounds.has_gain(FakeSounds.WIND_CLIP),
			str(sounds.clips_of(&"wind")))
	# Story 2.6: the ally's six lines are six more rows it reads, from their one folder and its table.
	# Story 2.8: the town bell's row is one more, from the folder town and its own table; story 3.0's three are from deck.
	_check("sounds: it read the thirteen rows that are not a level's cry, in table order", sounds.sounds() == [TUNE, ROPE, &"wind",
			&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again", &"town_bell",
			&"hook_lands", &"deck_step", &"trapdoor_drops"], str(sounds.sounds()))
	_check("sounds: the town bell has its one clip, town/placeholder_bell_1.wav, at its own table's gain (-26.3 dB)",
			sounds.clips_of(&"town_bell") == PackedStringArray(["res://audio/watch/town/placeholder_bell_1.wav"])
			and is_equal_approx(sounds.gain_db(FakeSounds.BELL_CLIP), -26.3) and sounds.has_gain(FakeSounds.BELL_CLIP),
			str(sounds.clips_of(&"town_bell")))
	for line: StringName in [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]:
		var clip: String = "res://audio/watch/ally/placeholder_%s_1.wav" % line
		_check("sounds: the line %s has its one clip, ally/placeholder_%s_1.wav, at the ally's table's gain (-0.4 dB)" % [line, line],
				sounds.clips_of(line) == PackedStringArray([clip]) and is_equal_approx(sounds.gain_db(clip), -0.4)
				and sounds.has_gain(clip), str(sounds.clips_of(line)))
	_check("sounds: a level's cry is not its to read", sounds.clips_of(&"cry_below").is_empty()
			and sounds.clips_of(&"cry_above").is_empty() and sounds.clips_of(&"cry_inside").is_empty())
	_check("sounds: each clip was loaded once and is kept", sounds.stream_for(FakeSounds.TUNE_CLIP) is AudioStreamWAV
			and sounds.stream_for(FakeSounds.ROPE_CLIP) is AudioStreamWAV
			and sounds.stream_for(FakeSounds.TUNE_CLIP) != sounds.stream_for(FakeSounds.ROPE_CLIP))
	_check("sounds: each clip's gain is its own folder's table's (-2.6 and 1.7 dB)",
			is_equal_approx(sounds.gain_db(FakeSounds.TUNE_CLIP), -2.6) and is_equal_approx(sounds.gain_db(FakeSounds.ROPE_CLIP), 1.7)
			and sounds.has_gain(FakeSounds.TUNE_CLIP) and sounds.has_gain(FakeSounds.ROPE_CLIP),
			"%f %f" % [sounds.gain_db(FakeSounds.TUNE_CLIP), sounds.gain_db(FakeSounds.ROPE_CLIP)])
	_check("sounds: an unknown path has no stream, no gain and reads 0 dB; an unknown sound has no clip",
			sounds.stream_for(FakeSounds.path("tune", "nope.wav")) == null and not sounds.has_gain(FakeSounds.path("tune", "nope.wav"))
			and sounds.gain_db(FakeSounds.path("tune", "nope.wav")) == 0.0 and sounds.clips_of(&"nothing").is_empty())
	# A measured 0 dB is a gain, not a gap.
	var listed: Dictionary = FakeSounds.good_listing()
	sounds = _discovered(listed, _tables(listed, 0.0))
	_check("sounds: a measured 0 dB is a gain", sounds.problems.is_empty() and sounds.has_gain(FakeSounds.TUNE_CLIP)
			and sounds.gain_db(FakeSounds.TUNE_CLIP) == 0.0)
	# A new library reads the game's own rows, folder and tables.
	var fresh: WatchSoundLibrary = WatchSoundLibrary.new()
	_check("sounds: a new library reads res://audio/watch and the game's rows", fresh.root == "res://audio/watch"
			and fresh.table_root == "res://audio/watch" and fresh.rows == SoundCues.ROWS and fresh.sounds().is_empty()
			and fresh.folder_path_of("tune") == "res://audio/watch/tune/"
			and fresh.table_path_of("bridge") == "res://audio/watch/bridge/loudness.json")


func _test_real_names_and_stand_in_names() -> void:
	# A real clip is `<what>_<n>.wav`; several are kept in file-name order; other files are left out.
	var listed: Dictionary = {"tune": ["phrase_2.wav", "notes.txt", "phrase_1.wav", "phrase_1.wav.import", "CREDITS.md"],
			"bridge": ["strain_1.wav"]}
	var tables: Dictionary = {"tune": {"gains_db": {FakeSounds.path("tune", "phrase_1.wav"): -1.0,
			FakeSounds.path("tune", "phrase_2.wav"): -2.0}}, "bridge": FakeSounds.table_for(listed, "bridge")}
	var sounds: WatchSoundLibrary = _discovered(listed, tables)
	_check("sounds: real clips alone: no problem", sounds.problems.is_empty(), str(sounds.problems))
	_check("sounds: the tune's two clips, in file-name order", sounds.clips_of(TUNE) == PackedStringArray([
			FakeSounds.path("tune", "phrase_1.wav"), FakeSounds.path("tune", "phrase_2.wav")]), str(sounds.clips_of(TUNE)))
	_check("sounds: each with its own gain", sounds.gain_db(FakeSounds.path("tune", "phrase_1.wav")) == -1.0
			and sounds.gain_db(FakeSounds.path("tune", "phrase_2.wav")) == -2.0)
	# Two sounds in one folder: each finds its own clips and never the other's; the folder has one
	# table, read once for both.
	listed = {"bridge": ["hook_1.wav", "hook_2.wav", "strain_1.wav", "strain_low_1.wav"]}
	tables = {"bridge": {"gains_db": {FakeSounds.path("bridge", "hook_1.wav"): 1.0, FakeSounds.path("bridge", "hook_2.wav"): 2.0,
			FakeSounds.path("bridge", "strain_1.wav"): 3.0}}}
	sounds = _discovered(listed, tables, PackedStringArray(), TWO_IN_BRIDGE)
	_check("sounds: two sounds in one folder: no problem", sounds.problems.is_empty(), str(sounds.problems))
	_check("sounds: the hook has hook_1 and hook_2 only", sounds.clips_of(&"hook_struck") == PackedStringArray([
			FakeSounds.path("bridge", "hook_1.wav"), FakeSounds.path("bridge", "hook_2.wav")]), str(sounds.clips_of(&"hook_struck")))
	_check("sounds: the rope has strain_1 only (strain_low_1 is nobody's)", sounds.clips_of(ROPE) == PackedStringArray([
			FakeSounds.path("bridge", "strain_1.wav")]), str(sounds.clips_of(ROPE)))
	_check("sounds: all three gains come from the folder's one table", sounds.gain_db(FakeSounds.path("bridge", "hook_2.wav")) == 2.0
			and sounds.gain_db(FakeSounds.path("bridge", "strain_1.wav")) == 3.0 and sounds.sounds() == [&"hook_struck", ROPE])
	_check("sounds: a file that is no row's clip is not loaded", sounds.stream_for(FakeSounds.path("bridge", "strain_low_1.wav")) == null)


func _test_no_clips() -> void:
	# sound.no_clips: a row with no clip that loads. Its folder's table is not asked for: there is
	# nothing to give a gain to.
	var listed: Dictionary = {"tune": [], "bridge": ["placeholder_strain_1.wav"]}
	var sounds: WatchSoundLibrary = _discovered(listed, {"bridge": FakeSounds.table_for(listed, "bridge")})
	_check("problems: a sound with no clip is sound.no_clips, and nothing else", _codes(sounds.problems) == PackedStringArray(["sound.no_clips"])
			and sounds.problems[0].contains("'tune'") and sounds.problems[0].contains("res://audio/watch/tune/"), str(sounds.problems))
	_check("problems: it has no clip; the other sound is whole", sounds.clips_of(TUNE).is_empty() and sounds.clips_of(ROPE).size() == 1)
	# A folder that holds only another sound's clips: still no clip of this one.
	listed = {"tune": ["phrase_1.wav"], "bridge": ["hook_1.wav"]}
	sounds = _discovered(listed, _tables(listed))
	_check("problems: a folder with only another sound's clip: sound.no_clips for the rope",
			_codes(sounds.problems) == PackedStringArray(["sound.no_clips"]) and sounds.problems[0].contains("'rope_strained'"),
			str(sounds.problems))


func _test_unloadable() -> void:
	var listed: Dictionary = {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav", "placeholder_strain_2.wav"]}
	# One of two does not load: sound.unloadable only. Its table entry is not stale, and its
	# missing gain is not a second problem.
	var sounds: WatchSoundLibrary = _discovered(listed, _tables(listed), PackedStringArray(["placeholder_strain_2.wav"]))
	_check("problems: a clip that does not load is sound.unloadable, and nothing else",
			_codes(sounds.problems) == PackedStringArray(["sound.unloadable"]) and sounds.problems[0].contains("placeholder_strain_2.wav"),
			str(sounds.problems))
	_check("problems: the one that loaded is the rope's only clip", sounds.clips_of(ROPE) == PackedStringArray([
			FakeSounds.path("bridge", "placeholder_strain_1.wav")]) and sounds.stream_for(FakeSounds.path("bridge", "placeholder_strain_2.wav")) == null)
	var tables: Dictionary = _tables(listed)
	(tables["bridge"]["gains_db"] as Dictionary).erase(FakeSounds.path("bridge", "placeholder_strain_2.wav"))
	sounds = _discovered(listed, tables, PackedStringArray(["placeholder_strain_2.wav"]))
	_check("problems: with no table entry for it either, still only sound.unloadable",
			_codes(sounds.problems) == PackedStringArray(["sound.unloadable"]), str(sounds.problems))
	# A sound whose only clip does not load has no clip: both lines; its entry is still not stale.
	listed = FakeSounds.good_listing()
	sounds = _discovered(listed, _tables(listed), PackedStringArray(["placeholder_phrase_1.wav"]))
	_check("problems: a sound whose only clip does not load: sound.no_clips and sound.unloadable",
			_codes(sounds.problems) == PackedStringArray(["sound.no_clips", "sound.unloadable"]), str(sounds.problems))


func _test_the_table() -> void:
	var listed: Dictionary = FakeSounds.good_listing()
	# No table file for one folder.
	var sounds: WatchSoundLibrary = _discovered(listed, {"tune": FakeSounds.table_for(listed, "tune", -3.0)})
	_check("table: a folder with clips and no table is sound.no_loudness_table", _codes(sounds.problems) == PackedStringArray(["sound.no_loudness_table"])
			and sounds.problems[0].contains("bridge/loudness.json"), str(sounds.problems))
	_check("table: its clip plays at 0 dB and has no gain; the other folder's has", not sounds.has_gain(FakeSounds.ROPE_CLIP)
			and sounds.gain_db(FakeSounds.ROPE_CLIP) == 0.0 and sounds.gain_db(FakeSounds.TUNE_CLIP) == -3.0)
	# A file that is not a table.
	for text: String in ["not json {", "[1, 2]", "{\"gains\": {}}", "{\"gains_db\": [1]}", ""]:
		_expect_begin()
		sounds = _discovered(listed, {"tune": FakeSounds.table_for(listed, "tune"), "bridge": text})
		_expect_end("table: a table file holding %s logs nothing" % JSON.stringify(text), [])
		_check("table: a table file holding %s is sound.no_loudness_table" % JSON.stringify(text),
				_codes(sounds.problems) == PackedStringArray(["sound.no_loudness_table"]), str(sounds.problems))
	# An entry missing, or not a finite number.
	var bad_values: Array = ["{\"gains_db\": {}}", "{\"gains_db\": {\"%s\": \"loud\"}}" % FakeSounds.ROPE_CLIP,
			"{\"gains_db\": {\"%s\": null}}" % FakeSounds.ROPE_CLIP, "{\"gains_db\": {\"%s\": 1e999}}" % FakeSounds.ROPE_CLIP]
	for text: String in bad_values:
		_expect_begin()
		sounds = _discovered(listed, {"tune": FakeSounds.table_for(listed, "tune"), "bridge": text})
		var logged: Array = [["WARNING", "Exponent too high", 1]] if text.contains("1e999") else []
		_expect_end("table: %s logs nothing of the library's" % text, logged)
		_check("table: %s is sound.no_loudness for the rope's clip" % text, _codes(sounds.problems) == PackedStringArray(["sound.no_loudness"])
				and sounds.problems[0].contains("placeholder_strain_1.wav") and not sounds.has_gain(FakeSounds.ROPE_CLIP), str(sounds.problems))
	# An entry with no clip: a path that is gone, another folder's clip, a key that is no path.
	var stale: Dictionary = FakeSounds.table_for(listed, "bridge")
	(stale["gains_db"] as Dictionary)[FakeSounds.path("bridge", "placeholder_strain_9.wav")] = 1.0
	sounds = _discovered(listed, {"tune": FakeSounds.table_for(listed, "tune"), "bridge": stale})
	_check("table: an entry for a clip that is gone is sound.stale_loudness", _codes(sounds.problems) == PackedStringArray(["sound.stale_loudness"])
			and sounds.problems[0].contains("placeholder_strain_9.wav"), str(sounds.problems))
	stale = FakeSounds.table_for(listed, "bridge")
	(stale["gains_db"] as Dictionary)[FakeSounds.TUNE_CLIP] = 1.0
	sounds = _discovered(listed, {"tune": FakeSounds.table_for(listed, "tune", -4.0), "bridge": stale})
	_check("table: another folder's clip in a folder's table is stale there, and its own table still gives its gain",
			_codes(sounds.problems) == PackedStringArray(["sound.stale_loudness"]) and sounds.gain_db(FakeSounds.TUNE_CLIP) == -4.0,
			str(sounds.problems))


func _test_stand_ins() -> void:
	# D8: a stand-in alone is no problem (until story 5.9 these folders hold only stand-ins, and CI
	# fails on any warning); a stand-in beside a real clip in one folder is sound.placeholder_mixed.
	var listed: Dictionary = FakeSounds.good_listing()
	var sounds: WatchSoundLibrary = _discovered(listed, _tables(listed))
	_check("stand-ins: a folder of stand-ins alone is no problem", sounds.problems.is_empty(), str(sounds.problems))
	listed = {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav", "strain_2.wav"]}
	sounds = _discovered(listed, _tables(listed))
	_check("stand-ins: a stand-in beside a real clip of the same sound is sound.placeholder_mixed, and nothing else",
			_codes(sounds.problems) == PackedStringArray(["sound.placeholder_mixed"]) and sounds.problems[0].contains("res://audio/watch/bridge/")
			and sounds.problems[0].contains("placeholder_strain_1.wav") and sounds.problems[0].contains("strain_2.wav"),
			str(sounds.problems))
	_check("stand-ins: both still load and are the rope's clips", sounds.clips_of(ROPE).size() == 2)
	# Beside a real clip of another sound in the same folder: reported once for the folder.
	listed = {"bridge": ["placeholder_strain_1.wav", "hook_1.wav"]}
	sounds = _discovered(listed, _tables(listed), PackedStringArray(), TWO_IN_BRIDGE)
	_check("stand-ins: a stand-in beside another sound's real clip is sound.placeholder_mixed, once",
			_codes(sounds.problems) == PackedStringArray(["sound.placeholder_mixed"]), str(sounds.problems))
	# Real clips alone are no problem either.
	listed = {"bridge": ["strain_1.wav", "hook_1.wav"]}
	sounds = _discovered(listed, _tables(listed), PackedStringArray(), TWO_IN_BRIDGE)
	_check("stand-ins: real clips alone are no problem", sounds.problems.is_empty(), str(sounds.problems))


func _test_problems_are_collected_not_pushed() -> void:
	# AD-28: Main reports each setup problem once; the library pushes nothing, whatever it finds.
	var listed: Dictionary = {"tune": [], "bridge": ["placeholder_strain_1.wav", "strain_2.wav", "strain_3.wav"]}
	var tables: Dictionary = {"bridge": {"gains_db": {FakeSounds.path("bridge", "gone_1.wav"): 0.0}}}
	_expect_begin()
	var sounds: WatchSoundLibrary = _discovered(listed, tables, PackedStringArray(["strain_3.wav"]))
	_expect_end("sounds: a discovery with every kind of problem logs nothing", [])
	_check("sounds: no_clips, placeholder_mixed, unloadable, no_loudness and stale_loudness were all found",
			_codes(sounds.problems) == PackedStringArray(["sound.no_clips", "sound.placeholder_mixed", "sound.unloadable",
			"sound.no_loudness", "sound.stale_loudness"]), str(_codes(sounds.problems)))
	# Calling discover() again starts over: the same problems, not twice as many.
	var before: int = sounds.problems.size()
	sounds.discover()
	_check("sounds: discover() again starts over", sounds.problems.size() == before and sounds.clips_of(ROPE).size() == 2,
			str(sounds.problems.size()))
	# The gains start over too: a clip whose table is gone at the second discovery has no gain left.
	listed = FakeSounds.good_listing()
	sounds = _discovered(listed, _tables(listed, -3.0))
	_check("sounds: discovered with its table, the rope's clip has its gain", sounds.has_gain(FakeSounds.ROPE_CLIP)
			and sounds.gain_db(FakeSounds.ROPE_CLIP) == -3.0)
	DirAccess.remove_absolute(sounds.table_path_of("bridge"))
	sounds.discover()
	_check("sounds: discovered again with that table gone, it has none, and the tune's stays", not sounds.has_gain(FakeSounds.ROPE_CLIP)
			and sounds.gain_db(FakeSounds.ROPE_CLIP) == 0.0 and sounds.gain_db(FakeSounds.TUNE_CLIP) == -3.0
			and _codes(sounds.problems) == PackedStringArray(["sound.no_loudness_table"]), str(sounds.problems))


func _test_the_real_folders() -> void:
	# AC 5: the game's own files. The tune's phrase is 258 ticks and the rope 102, give or take 1.
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	sounds.discover()
	_check("real: the game's sound folders have no problem", sounds.problems.is_empty(), str(sounds.problems))
	_check("real: the tune has one clip, tune/placeholder_phrase_1.wav",
			sounds.clips_of(TUNE) == PackedStringArray(["res://audio/watch/tune/placeholder_phrase_1.wav"]), str(sounds.clips_of(TUNE)))
	_check("real: the rope has one clip, bridge/placeholder_strain_1.wav",
			sounds.clips_of(ROPE) == PackedStringArray(["res://audio/watch/bridge/placeholder_strain_1.wav"]), str(sounds.clips_of(ROPE)))
	# Story 2.5: the wind's row reads its one clip, 20 s (1200 ticks) as the stand-in script makes it.
	_check("real: the wind has one clip, ambience/placeholder_wind_1.wav",
			sounds.clips_of(&"wind") == PackedStringArray(["res://audio/watch/ambience/placeholder_wind_1.wav"]),
			str(sounds.clips_of(&"wind")))
	# Story 2.8: the bell's row reads its one clip, one stroke of 4.0 s (240 ticks).
	_check("real: the town bell has one clip, town/placeholder_bell_1.wav",
			sounds.clips_of(&"town_bell") == PackedStringArray(["res://audio/watch/town/placeholder_bell_1.wav"]),
			str(sounds.clips_of(&"town_bell")))
	var lengths: Dictionary[String, Array] = {
		"res://audio/watch/tune/placeholder_phrase_1.wav": [257, 259],
		"res://audio/watch/bridge/placeholder_strain_1.wav": [101, 103],
		"res://audio/watch/ambience/placeholder_wind_1.wav": [1200, 1200],
		"res://audio/watch/town/placeholder_bell_1.wav": [240, 240],
	}
	for clip_path: String in lengths:
		var stream: AudioStream = sounds.stream_for(clip_path)
		var ticks: int = roundi(stream.get_length() * 60.0) if stream != null else -1
		_check("real: %s is %d to %d ticks long" % [clip_path.get_file(), lengths[clip_path][0], lengths[clip_path][1]],
				ticks >= lengths[clip_path][0] and ticks <= lengths[clip_path][1], str(ticks))
		_check("real: %s has its gain in its folder's table" % clip_path.get_file(), sounds.has_gain(clip_path)
				and is_finite(sounds.gain_db(clip_path)) and sounds.gain_db(clip_path) <= 24.0, str(sounds.gain_db(clip_path)))
	# Story 2.5 D11: the wind's gain puts it 26 LU under a cry: the cries' target (-19.4 LUFS) less 26,
	# less what the wind reads at 0 dB on a plain player (-16.1 LUFS), is -29.3 dB (the tool, with
	# its unrounded numbers, writes -29.2). A wind left anywhere near a cry's level, or measured on a
	# placed player (3 dB off), is outside 0.5 dB of it.
	_check("real: the wind's gain is -29.3 dB, within 0.5", absf(sounds.gain_db("res://audio/watch/ambience/placeholder_wind_1.wav") + 29.3) <= 0.5,
			str(sounds.gain_db("res://audio/watch/ambience/placeholder_wind_1.wav")))
	# Story 2.8 D10: the bell's gain puts one stroke 28.5 LU under a cry: the target (-19.4 LUFS) less
	# 28.5, less what a stroke reads at 0 dB through Town (-20.35 LUFS), is -27.55 dB. With no table
	# the bell would play at 0 dB, louder than most cries (DW-68).
	_check("real: the town bell's gain is -27.55 dB, within 0.5", absf(sounds.gain_db("res://audio/watch/town/placeholder_bell_1.wav") + 27.55) <= 0.5,
			str(sounds.gain_db("res://audio/watch/town/placeholder_bell_1.wav")))
	# Story 2.6 D13, D14: the ally's six stand-in tones, one clip a line, each with its gain in the
	# ally folder's own table. A line is as loud as a near cry: its gain brings a tone that reads
	# -18.7 to -19.5 LUFS at 0 dB to the cries' target (-19.4), so each is within 1 dB of 0. A tone
	# left 6 LU over or under, or measured on a plain player (3 dB off), is outside that.
	var line_clips: PackedStringArray = []
	for line: StringName in [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]:
		var clip: String = "res://audio/watch/ally/placeholder_%s_1.wav" % line
		line_clips.append(clip)
		_check("real: the line %s has one clip, ally/placeholder_%s_1.wav" % [line, line],
				sounds.clips_of(line) == PackedStringArray([clip]), str(sounds.clips_of(line)))
		_check("real: %s has its gain in the ally folder's table, within 1 dB of 0" % clip.get_file(), sounds.has_gain(clip)
				and absf(sounds.gain_db(clip)) <= 1.0, str(sounds.gain_db(clip)))
	# D14 (DW-64): the four stand-ins are imported uncompressed: a new clip's .import is written
	# with Godot's lossy default (Quite OK Audio), and one left at it fails here. Read from their paths,
	# written out. Story 2.6 D14: the ally's six too.
	var all_four: PackedStringArray = ["res://audio/watch/tune/placeholder_phrase_1.wav",
			"res://audio/watch/bridge/placeholder_strain_1.wav", "res://audio/watch/town/placeholder_bell_1.wav",
			"res://audio/watch/ambience/placeholder_wind_1.wav"]
	all_four.append_array(line_clips)
	_check("real: ten stand-ins are read for their format", all_four.size() == 10, str(all_four.size()))
	for clip_path: String in all_four:
		var wav: AudioStreamWAV = load(clip_path) as AudioStreamWAV
		_check("real: %s loads as a WAV stream" % clip_path.get_file(), wav != null)
		if wav == null:
			continue
		_check("real: %s is imported uncompressed (16-bit PCM)" % clip_path.get_file(), wav.format == AudioStreamWAV.FORMAT_16_BITS,
				str(wav.format))
		_check("real: %s is mono at 44100 Hz" % clip_path.get_file(), not wav.stereo and wav.mix_rate == 44100,
				"%s %d" % [wav.stereo, wav.mix_rate])
		# Story 2.5 D10: the wind loops forward over its whole length, by its import setting
		# (`edit/loop_mode=2`): 882,000 frames, from frame 0 to frame 881999. The others do not loop.
		if clip_path.contains("wind"):
			_check("real: the wind loops forward", wav.loop_mode == AudioStreamWAV.LOOP_FORWARD, str(wav.loop_mode))
			_check("real: its loop is its whole length, frames 0 to 881999", wav.loop_begin == 0 and wav.loop_end == 881999,
					"%d %d" % [wav.loop_begin, wav.loop_end])
		else:
			_check("real: %s does not loop" % clip_path.get_file(), wav.loop_mode == AudioStreamWAV.LOOP_DISABLED, str(wav.loop_mode))
	# The bell is 4.0 s and the wind 20 s as the script makes them.
	_check("real: the bell is 240 ticks and the wind 1200", roundi((load(all_four[2]) as AudioStream).get_length() * 60.0) == 240
			and roundi((load(all_four[3]) as AudioStream).get_length() * 60.0) == 1200)
