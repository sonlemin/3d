## WatchCryLibrary (story 2.1 AC 2, AD-65): the game's own cry library. It finds the `.wav` clips
## of each level, loads each once, reads one gain per clip from the loudness table, and collects
## every setup problem without pushing any (Main reports them once). Fakes stand in for the folder
## listing, the raw files, the loader and the table; the last tests read the real folder.
extends TestCase

const ABOVE: NightTypes.Level = NightTypes.Level.ABOVE
const INSIDE: NightTypes.Level = NightTypes.Level.INSIDE
const BELOW: NightTypes.Level = NightTypes.Level.BELOW
## Story 2.1 AC 1: the 13 clips in hand, by level (5 shrieks, 4 sobs, 4 whispers), written out.
const REAL_CLIPS: Dictionary[String, Array] = {
	"above": ["319258_the-sound-side_1.wav", "320740_aderumoro_1.wav", "384213_vidrik_1.wav", "384213_vidrik_2.wav",
			"520285_hisoul_1.wav"],
	"inside": ["172738_alucardsbride_1.wav", "172738_alucardsbride_2.wav", "218184_mvvoiceacting_1.wav",
			"849642_iamthecomet_1.wav"],
	"below": ["193812_geoneo0_1.wav", "271633_carmsie_1.wav", "790475_greasyplastic_1.wav", "832739_evamusik_1.wav"],
}


func _before_all() -> void:
	FakeCries.clear()


func _after_all() -> void:
	FakeCries.clear()


## The code of each problem line: the text before its first colon.
func _codes(problems: PackedStringArray) -> PackedStringArray:
	var codes: PackedStringArray = []
	for problem: String in problems:
		codes.append(problem.get_slice(":", 0))
	return codes


func _discovered(listed: Dictionary, table: Variant, raw: Dictionary = {},
		unloadable: PackedStringArray = PackedStringArray()) -> WatchCryLibrary:
	var cries: WatchCryLibrary = FakeCries.library(listed, table, raw, unloadable)
	cries.discover()
	return cries


func _test_a_good_folder_has_no_problem() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed, -1.5))
	_check("library: three levels with clips and gains: no problem", cries.problems.is_empty(), str(cries.problems))
	_check("library: above has its one clip", cries.clips_for(ABOVE) == PackedStringArray([FakeCries.path("above", "11_ann_1.wav")]),
			str(cries.clips_for(ABOVE)))
	_check("library: inside has its two, in name order", cries.clips_for(INSIDE) == PackedStringArray([
			FakeCries.path("inside", "22_bo_1.wav"), FakeCries.path("inside", "22_bo_2.wav")]), str(cries.clips_for(INSIDE)))
	_check("library: below has its one", cries.clips_for(BELOW) == PackedStringArray([FakeCries.path("below", "33_cy_1.wav")]),
			str(cries.clips_for(BELOW)))
	# D9: ears hear the folders above, inside, below.
	_check("library: all_clips() runs above, inside, below", cries.all_clips() == PackedStringArray([
			FakeCries.path("above", "11_ann_1.wav"), FakeCries.path("inside", "22_bo_1.wav"),
			FakeCries.path("inside", "22_bo_2.wav"), FakeCries.path("below", "33_cy_1.wav")]), str(cries.all_clips()))
	_check("library: each clip was loaded once and is kept",
			cries.stream_for(FakeCries.path("inside", "22_bo_2.wav")) is AudioStreamWAV)
	_check("library: an unknown path has no stream", cries.stream_for(FakeCries.path("inside", "nope.wav")) == null)
	_check("library: a clip's level is its folder's", cries.level_of(FakeCries.path("above", "11_ann_1.wav")) == ABOVE
			and cries.level_of(FakeCries.path("inside", "22_bo_1.wav")) == INSIDE
			and cries.level_of(FakeCries.path("below", "33_cy_1.wav")) == BELOW)
	_check("library: has() knows its clips only", cries.has(FakeCries.path("below", "33_cy_1.wav"))
			and not cries.has(FakeCries.path("below", "nope.wav")))
	# D4: one gain per clip.
	_check("library: a clip's gain is the table's (-1.5 dB)", cries.gain_db(FakeCries.path("below", "33_cy_1.wav")) == -1.5,
			str(cries.gain_db(FakeCries.path("below", "33_cy_1.wav"))))
	_check("library: an unknown path's gain is 0", cries.gain_db(FakeCries.path("below", "nope.wav")) == 0.0)
	_check("library: has_gain() knows a measured clip from an unknown path", cries.has_gain(FakeCries.path("below", "33_cy_1.wav"))
			and not cries.has_gain(FakeCries.path("below", "nope.wav")))
	# A measured gain of exactly 0 is still a gain.
	cries = _discovered(listed, FakeCries.table_for(listed, 0.0))
	_check("library: a gain of 0.0 in the table is a gain", cries.has_gain(FakeCries.path("below", "33_cy_1.wav"))
			and cries.gain_db(FakeCries.path("below", "33_cy_1.wav")) == 0.0)


func _test_wav_only_and_other_files_skipped() -> void:
	# AC 2: it finds every `.wav` (any case) and skips other files, with no problem for them.
	var listed: Dictionary = FakeCries.good_listing()
	listed["above"] = ["22_zed_1.wav", "11_ann_1.WAV", "old_take.ogg", "notes.mp3", "CREDITS.md", "sub/",
			"11_ann_1.WAV.import"]
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed))
	_check("library: only the .wav files of a folder are clips, sorted, whatever their case",
			cries.clips_for(ABOVE) == PackedStringArray([FakeCries.path("above", "11_ann_1.WAV"),
			FakeCries.path("above", "22_zed_1.wav")]), str(cries.clips_for(ABOVE)))
	_check("library: other files are skipped with no problem", cries.problems.is_empty(), str(cries.problems))


func _test_no_clips() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	listed["inside"] = ["CREDITS.md"]
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed))
	_check("library: a level with no clip is one sound.no_clips problem naming it", _codes(cries.problems)
			== PackedStringArray(["sound.no_clips"]) and cries.problems[0].contains("inside"), str(cries.problems))
	_check("library: and that level has no clips", cries.clips_for(INSIDE).is_empty())
	listed.erase("inside")
	cries = _discovered(listed, FakeCries.table_for(listed))
	_check("library: a level with no folder is the same problem", _codes(cries.problems)
			== PackedStringArray(["sound.no_clips"]), str(cries.problems))


func _test_not_imported() -> void:
	# A .wav dropped in but never imported is in the raw files and not in the listing.
	var listed: Dictionary = FakeCries.good_listing()
	var raw: Dictionary = {"below": ["33_cy_1.wav", "44_dee_1.WAV", "notes.txt"]}
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed), raw)
	_check("library: a raw .wav that is not imported is one sound.not_imported problem naming it",
			_codes(cries.problems) == PackedStringArray(["sound.not_imported"]) and cries.problems[0].contains("44_dee_1.WAV"),
			str(cries.problems))
	# Exported builds have no raw files: the check is off there.
	cries = FakeCries.library(listed, FakeCries.table_for(listed), raw)
	cries.check_raw_files = false
	cries.discover()
	_check("library: with the raw-file check off there is no such problem", cries.problems.is_empty(), str(cries.problems))


func _test_unloadable() -> void:
	# The table has an entry for every listed clip, the one that does not load too, as the real
	# table would: that entry is not stale (code review of story 2.1), the clip is only unloadable.
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed), {}, PackedStringArray(["22_bo_2.wav"]))
	_check("library: a listed clip that does not load is one sound.unloadable problem naming it, and nothing else",
			_codes(cries.problems) == PackedStringArray(["sound.unloadable"]) and cries.problems[0].contains("22_bo_2.wav"),
			str(cries.problems))
	_check("library: and it is not offered as a clip", cries.clips_for(INSIDE)
			== PackedStringArray([FakeCries.path("inside", "22_bo_1.wav")]), str(cries.clips_for(INSIDE)))
	_check("library: nor does it have a gain or a stream", not cries.has_gain(FakeCries.path("inside", "22_bo_2.wav"))
			and not cries.has(FakeCries.path("inside", "22_bo_2.wav")))
	# A second discovery forgets the first one's unloadable clips: with the clip gone from the folder
	# its entry is stale.
	listed["inside"] = ["22_bo_1.wav"]
	cries.list_folder = func(folder: String) -> PackedStringArray:
		return PackedStringArray(listed.get(folder.trim_suffix("/").get_file(), []))
	cries.list_raw_files = cries.list_folder
	cries.discover()
	_check("library: once that clip is gone from the folder, its entry is stale", _codes(cries.problems)
			== PackedStringArray(["sound.stale_loudness"]) and cries.problems[0].contains("22_bo_2.wav"), str(cries.problems))


func _test_no_loudness_table() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = _discovered(listed, null)
	_check("library: no table file is one sound.no_loudness_table problem (not one per clip)",
			_codes(cries.problems) == PackedStringArray(["sound.no_loudness_table"]), str(cries.problems))
	_check("library: and every gain is 0", cries.gain_db(FakeCries.path("above", "11_ann_1.wav")) == 0.0)
	_check("library: its line says there is no file", cries.problems[0].contains("no loudness table at"), cries.problems[0])
	for bad: Variant in [[1, 2], "text", {"target_lufs": -20.0}, {"gains_db": [1.0]}]:
		cries = _discovered(listed, bad)
		_check("library: a table that is %s is the same problem" % JSON.stringify(bad),
				_codes(cries.problems) == PackedStringArray(["sound.no_loudness_table"]), str(cries.problems))
		_check("library: and its line says the file holds no gains", cries.problems[0].contains("holds no table of gains"),
				cries.problems[0])


func _test_table_that_is_not_json() -> void:
	# Code review of story 2.1: a file cut short, emptied or left with merge markers. The engine's
	# JSON.parse_string() logs an error on such text; the library logs nothing and lists a problem.
	var listed: Dictionary = FakeCries.good_listing()
	for text: String in ["{", "", "{\"gains_db\": {\"a\": 1.0,}", "<<<<<<< HEAD\n{}"]:
		var cries: WatchCryLibrary = FakeCries.library(listed, {})
		cries.table_path = FakeCries.write_text(text)
		_expect_begin()
		cries.discover()
		_expect_end("library: a table file holding %s logs nothing" % JSON.stringify(text), [])
		_check("library: it is one sound.no_loudness_table problem saying the file is not valid JSON",
				_codes(cries.problems) == PackedStringArray(["sound.no_loudness_table"])
				and cries.problems[0].contains("is not valid JSON") and not cries.problems[0].contains("\n"), str(cries.problems))
		_check("library: and every gain is 0", cries.gain_db(FakeCries.path("above", "11_ann_1.wav")) == 0.0
				and not cries.has_gain(FakeCries.path("above", "11_ann_1.wav")))


func _test_no_loudness_entry() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var table: Dictionary = FakeCries.table_for(listed, 2.0)
	(table["gains_db"] as Dictionary).erase(FakeCries.path("inside", "22_bo_2.wav"))
	var cries: WatchCryLibrary = _discovered(listed, table)
	_check("library: a clip with no entry is one sound.no_loudness problem naming it",
			_codes(cries.problems) == PackedStringArray(["sound.no_loudness"]) and cries.problems[0].contains("22_bo_2.wav")
			and not cries.problems[0].contains("22_bo_1.wav"), str(cries.problems))
	_check("library: its gain is 0, the others keep theirs", cries.gain_db(FakeCries.path("inside", "22_bo_2.wav")) == 0.0
			and cries.gain_db(FakeCries.path("inside", "22_bo_1.wav")) == 2.0)


func _test_gain_that_is_not_a_number() -> void:
	# A value from JSON is a Variant: checked before use.
	var listed: Dictionary = FakeCries.good_listing()
	for bad: Variant in ["loud", null, {"above": 1.0}, [1.0], true]:
		var table: Dictionary = FakeCries.table_for(listed, 2.0)
		(table["gains_db"] as Dictionary)[FakeCries.path("above", "11_ann_1.wav")] = bad
		var cries: WatchCryLibrary = _discovered(listed, table)
		_check("library: a gain of %s is a sound.no_loudness problem for that clip, and plays at 0" % JSON.stringify(bad),
				_codes(cries.problems) == PackedStringArray(["sound.no_loudness"]) and cries.problems[0].contains("11_ann_1.wav")
				and cries.gain_db(FakeCries.path("above", "11_ann_1.wav")) == 0.0, str(cries.problems))
		_check("library: has_gain() says it has none, and the others have theirs",
				not cries.has_gain(FakeCries.path("above", "11_ann_1.wav")) and cries.has_gain(FakeCries.path("below", "33_cy_1.wav")))
	# A number too large for a float is a number to JSON and infinite once read: no gain either
	# (code review of story 2.1). Written as text: JSON.stringify() would not write it this way.
	# The engine itself warns while it reads such a number ("Exponent too high"); that one line is
	# the engine's and cannot be kept back, so it is expected here. The library adds nothing to it.
	for huge: String in ["1e999", "-1e999"]:
		var cries: WatchCryLibrary = FakeCries.library(listed, {})
		cries.table_path = FakeCries.write_text("{\"gains_db\": {\"%s\": %s, \"%s\": 2.0, \"%s\": 2.0, \"%s\": 2.0}}" % [
				FakeCries.path("above", "11_ann_1.wav"), huge, FakeCries.path("inside", "22_bo_1.wav"),
				FakeCries.path("inside", "22_bo_2.wav"), FakeCries.path("below", "33_cy_1.wav")])
		_expect_begin()
		cries.discover()
		_expect_end("library: reading a gain of %s, the engine warns once and the library logs nothing more" % huge,
				[["WARNING", "Exponent too high", 1]])
		_check("library: a gain of %s is a sound.no_loudness problem for that clip, and plays at 0" % huge,
				_codes(cries.problems) == PackedStringArray(["sound.no_loudness"]) and cries.problems[0].contains("11_ann_1.wav")
				and cries.gain_db(FakeCries.path("above", "11_ann_1.wav")) == 0.0
				and not cries.has_gain(FakeCries.path("above", "11_ann_1.wav"))
				and cries.gain_db(FakeCries.path("below", "33_cy_1.wav")) == 2.0, str(cries.problems))


func _test_stale_loudness() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var table: Dictionary = FakeCries.table_for(listed)
	(table["gains_db"] as Dictionary)[FakeCries.path("above", "99_gone_1.wav")] = 1.0
	var cries: WatchCryLibrary = _discovered(listed, table)
	_check("library: an entry with no clip is one sound.stale_loudness problem naming it",
			_codes(cries.problems) == PackedStringArray(["sound.stale_loudness"]) and cries.problems[0].contains("99_gone_1.wav"),
			str(cries.problems))
	# A key outside the cry folder: the ear test's clip of the same name is not the game's.
	table = FakeCries.table_for(listed)
	(table["gains_db"] as Dictionary)["res://audio/cries/above/11_ann_1.wav"] = 1.0
	cries = _discovered(listed, table)
	_check("library: a key outside the game's cry folder is stale too",
			_codes(cries.problems) == PackedStringArray(["sound.stale_loudness"])
			and cries.problems[0].contains("res://audio/cries/above/11_ann_1.wav"), str(cries.problems))


func _test_placeholder() -> void:
	# D13: a placeholder_*.wav never sits in a game cry folder, imported or not.
	var listed: Dictionary = FakeCries.good_listing()
	listed["below"] = ["33_cy_1.wav", "placeholder_whisper_1.wav"]
	var cries: WatchCryLibrary = _discovered(listed, FakeCries.table_for(listed))
	_check("library: a placeholder in a cry folder is one sound.placeholder problem naming it",
			_codes(cries.problems) == PackedStringArray(["sound.placeholder"])
			and cries.problems[0].contains("placeholder_whisper_1.wav"), str(cries.problems))
	listed = FakeCries.good_listing()
	cries = _discovered(listed, FakeCries.table_for(listed), {"above": ["11_ann_1.wav", "Placeholder_shriek_1.wav"]})
	_check("library: one that is not imported yet is listed as both", _codes(cries.problems)
			== PackedStringArray(["sound.not_imported", "sound.placeholder"]), str(cries.problems))


func _test_problems_are_collected_not_pushed() -> void:
	# D10: Main reports every setup problem once; the library logs nothing itself.
	var listed: Dictionary = {"above": ["placeholder_a.wav"], "inside": ["22_bo_1.wav"]}
	var cries: WatchCryLibrary = FakeCries.library(listed, {"gains_db": {"res://elsewhere/x.wav": "loud"}},
			{"inside": ["22_bo_1.wav", "23_new_1.wav"]}, PackedStringArray(["22_bo_1.wav"]))
	_expect_begin()
	cries.discover()
	_expect_end("library: a discovery with problems logs nothing", [])
	var codes: PackedStringArray = _codes(cries.problems)
	codes.sort()
	_check("library: and holds every one of them", codes == PackedStringArray(["sound.no_clips", "sound.no_clips",
			"sound.no_loudness", "sound.not_imported", "sound.placeholder", "sound.stale_loudness", "sound.unloadable"]),
			str(cries.problems))
	for problem: String in cries.problems:
		_check("library: '%s' is one line starting with its code" % problem.get_slice(":", 0),
				problem.begins_with("sound.") and problem.contains(": ") and not problem.contains("\n"), problem)
	cries.discover()
	_check("library: a second discovery does not double them", cries.problems.size() == 7, str(cries.problems.size()))


func _test_before_discovery() -> void:
	var cries: WatchCryLibrary = WatchCryLibrary.new()
	_check("library: before discover() it has no clip and no problem", cries.all_clips().is_empty()
			and cries.problems.is_empty() and cries.clips_for(ABOVE).is_empty())


# --- The real folder (AC 1, AC 2) -------------------------------------------------------------------

func _real() -> WatchCryLibrary:
	var cries: WatchCryLibrary = WatchCryLibrary.new()
	cries.discover()
	return cries


func _test_real_folder() -> void:
	var cries: WatchCryLibrary = _real()
	_check("real: no setup problem", cries.problems.is_empty(), str(cries.problems))
	# 5 shrieks above, 4 sobs inside, 4 whispers below (GDD Game Mechanics 1: one kind per level).
	var levels: Dictionary[String, NightTypes.Level] = {"above": ABOVE, "inside": INSIDE, "below": BELOW}
	for folder: String in levels:
		var want: PackedStringArray = []
		for file_name: String in REAL_CLIPS[folder]:
			want.append("res://audio/watch/cries/%s/%s" % [folder, file_name])
		_check("real: %s holds exactly its %d clips" % [folder, want.size()], cries.clips_for(levels[folder]) == want,
				str(cries.clips_for(levels[folder])))
	_check("real: 13 clips in all", cries.all_clips().size() == 13, str(cries.all_clips().size()))
	var name_rule: RegEx = RegEx.create_from_string("^\\d+_[a-z0-9-]+_\\d+\\.wav$")
	for clip_path: String in cries.all_clips():
		_check("real: %s follows <freesound id>_<author>_<n>.wav" % clip_path.get_file(),
				name_rule.search(clip_path.get_file()) != null)


func _test_real_clip_lengths() -> void:
	# AC 1: every cry clip is 4.3 s, 258 ticks give or take 1 (GDD: the warnings' ticks assume it).
	var cries: WatchCryLibrary = _real()
	# GD-71: a playing is one 4.3 s clip. Since story 2.4 the warnings' timing rests on it: the sim
	# has its own copy (DeadConstants.CRY_CLIP_S), and test_dead.gd holds the two equal.
	_check("real: the constant for a clip's length is 4.3 s", SoundConstants.CRY_CLIP_S == 4.3, str(SoundConstants.CRY_CLIP_S))
	_check("real: there are clips to measure", not cries.all_clips().is_empty())
	for clip_path: String in cries.all_clips():
		var ticks: int = roundi(cries.stream_for(clip_path).get_length() * 60.0)
		_check("real: %s is 257 to 259 ticks long" % clip_path.get_file(), ticks >= 257 and ticks <= 259, str(ticks))


func _test_real_clip_format() -> void:
	# Sonlm's choice at the code review (2026-11-29): the game's cry clips are imported
	# uncompressed, 16-bit, so what is played is the re-cut itself (DW-11). Godot's own default for
	# a .wav is Quite OK Audio, a lossy format: a clip added without `compress/mode=0` in its
	# .import fails here. Mono at 44,100 Hz is the cutting tool's output; a clip that loops would
	# never end.
	var cries: WatchCryLibrary = _real()
	_check("real: there are clips to look at", cries.all_clips().size() == 13)
	for clip_path: String in cries.all_clips():
		var wav: AudioStreamWAV = cries.stream_for(clip_path) as AudioStreamWAV
		_check("real: %s is a WAV stream" % clip_path.get_file(), wav != null)
		if wav == null:
			continue
		_check("real: %s is held uncompressed, 16-bit (not QOA, not ADPCM, not 8-bit)" % clip_path.get_file(),
				wav.format == AudioStreamWAV.FORMAT_16_BITS, str(wav.format))
		_check("real: %s is mono at 44100 Hz" % clip_path.get_file(), not wav.stereo and wav.mix_rate == 44100,
				"%s %d" % [wav.stereo, wav.mix_rate])
		_check("real: %s does not loop" % clip_path.get_file(), wav.loop_mode == AudioStreamWAV.LOOP_DISABLED, str(wav.loop_mode))
		# 4.3 s of 16-bit mono at 44,100 Hz is 189,630 samples of 2 bytes.
		_check("real: %s holds 379260 bytes of samples" % clip_path.get_file(), wav.data.size() == 379260, str(wav.data.size()))


func _test_real_gains() -> void:
	# AC 4: the tool wrote one gain per clip, and nothing else, into loudness.json.
	var cries: WatchCryLibrary = _real()
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://audio/watch/cries/loudness.json"))
	_check("real: loudness.json parses to a table", parsed is Dictionary)
	if not parsed is Dictionary:
		return
	var table: Dictionary = parsed
	var gains: Variant = table.get("gains_db")
	_check("real: it has gains_db, measured_lufs, target_lufs and about (D4)", gains is Dictionary
			and table.get("measured_lufs") is Dictionary and table.get("target_lufs") is float and table.get("about") is String,
			str(table.keys()))
	if not gains is Dictionary:
		return
	var keys: PackedStringArray = PackedStringArray((gains as Dictionary).keys())
	keys.sort()
	var clips: PackedStringArray = cries.all_clips()
	clips.sort()
	_check("real: its keys are exactly the 13 clips", keys == clips and keys.size() == 13, str(keys))
	var measured_keys: PackedStringArray = PackedStringArray((table["measured_lufs"] as Dictionary).keys())
	measured_keys.sort()
	_check("real: and so are measured_lufs' keys", measured_keys == clips, str(measured_keys))
	for clip_path: String in cries.all_clips():
		var gain: Variant = (gains as Dictionary).get(clip_path)
		# Story 2.1 Dev Notes: a gain above the player's 24 dB ceiling would be capped in silence.
		# Exactly 24.0 plays, as the tool's gains_playable() has it.
		_check("real: %s has a finite number gain of at most 24 dB that the library gives" % clip_path.get_file(),
				gain is float and is_finite(gain) and gain <= 24.0 and cries.gain_db(clip_path) == gain
				and cries.has_gain(clip_path), str(gain))
		# D4: gain = target - measured, to 0.1 dB.
		var measured: Variant = (table["measured_lufs"] as Dictionary).get(clip_path)
		_check("real: %s's gain is target - measured, within the 0.1 dB rounding" % clip_path.get_file(),
				measured is float and gain is float
				and absf((table["target_lufs"] as float) - (measured as float) - (gain as float)) <= 0.151,
				"%s %s" % [measured, gain])
