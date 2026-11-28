## The game's loudness tool (story 2.1 AC 4, AD-39): its pure parts, tested without playback. The
## judgement `--verify` makes in tools/ci.sh is verify_ok(), the function fed numbers here. Spec
## values are written out: 1 LU (GDD Technical Metrics), 0.1 dB steps and the mean as target (D4).
extends TestCase

const Tool := preload("res://tools/measure_watch_loudness.gd")
## The ear test's tool, for the one comparison of the copied K-weighting. A test may name tools.
const EarTestTool := preload("res://tools/measure_loudness.gd")


func _before_all() -> void:
	FakeCries.clear()


func _after_all() -> void:
	FakeCries.clear()


func _test_gains() -> void:
	# D4: the target is the mean of all measurements; each gain is target - measured.
	var measured: Dictionary = {"a": -20.0, "b": -22.0, "c": -18.0}
	_check("tool: the target of -20, -22, -18 is -20", Tool.target_for(measured) == -20.0, str(Tool.target_for(measured)))
	_check("tool: their gains are 0, +2, -2", Tool.gains_for(measured) == {"a": 0.0, "b": 2.0, "c": -2.0},
			str(Tool.gains_for(measured)))
	# Rounded to 0.1 dB, from the unrounded target (-20.0 here).
	var fine: Dictionary = Tool.gains_for({"a": -21.26, "b": -18.74})
	_check("tool: gains are rounded to 0.1 dB (1.26 -> 1.3, -1.26 -> -1.3)", is_equal_approx(fine["a"], 1.3)
			and is_equal_approx(fine["b"], -1.3), str(fine))
	var tiny: Dictionary = Tool.gains_for({"a": -20.04, "b": -19.96})
	# snappedf() rounds a small negative to 0.0, never to -0.0, so the file never says "-0.0".
	_check("tool: a gain that rounds to nothing is written 0.0, not -0.0", JSON.stringify(tiny) == "{\"a\":0.0,\"b\":0.0}",
			JSON.stringify(tiny))
	_check("tool: no measurement, no target and no gain", Tool.target_for({}) == 0.0 and Tool.gains_for({}).is_empty())


func _test_table() -> void:
	# D4: { about, target_lufs, gains_db, measured_lufs }, numbers to 0.1.
	var table: Dictionary = Tool.table_for({"res://x/a.wav": -20.04, "res://x/b.wav": -24.26})
	var keys: Array = table.keys()
	keys.sort()
	_check("tool: the table has about, gains_db, measured_lufs and target_lufs", keys
			== ["about", "gains_db", "measured_lufs", "target_lufs"], str(keys))
	_check("tool: target_lufs is the mean to 0.1 (-22.15 -> -22.2 or -22.1)", table["target_lufs"] is float
			and absf((table["target_lufs"] as float) + 22.15) <= 0.051, str(table["target_lufs"]))
	_check("tool: measured_lufs is each measurement to 0.1", is_equal_approx(table["measured_lufs"]["res://x/a.wav"], -20.0)
			and is_equal_approx(table["measured_lufs"]["res://x/b.wav"], -24.3), str(table["measured_lufs"]))
	_check("tool: gains_db is target - measured to 0.1 (-2.1 and +2.1)", is_equal_approx(table["gains_db"]["res://x/a.wav"], -2.1)
			and is_equal_approx(table["gains_db"]["res://x/b.wav"], 2.1), str(table["gains_db"]))
	_check("tool: about says what wrote it", (table["about"] as String).contains("measure_watch_loudness.gd"))


func _test_spread() -> void:
	# The quietest is neither first nor last, nor is the loudest.
	_check("tool: the spread of -20.0, -20.3, -19.6, -19.9 is 0.7", is_equal_approx(Tool.spread_lu(PackedFloat64Array([-20.0,
			-20.3, -19.6, -19.9])), 0.7), str(Tool.spread_lu(PackedFloat64Array([-20.0, -20.3, -19.6, -19.9]))))
	_check("tool: one value has no spread, and none has none", Tool.spread_lu(PackedFloat64Array([-20.0])) == 0.0
			and Tool.spread_lu(PackedFloat64Array()) == 0.0)


func _test_verify() -> void:
	# D5: the loudest and the quietest clip at most 1.0 LU apart. 1.0 passes; 1.1 fails.
	_check("verify: a spread of 0.9 LU passes", Tool.verify_ok(PackedFloat64Array([-19.5, -20.0, -19.1, -19.6])))
	_check("verify: a spread of exactly 1.0 LU passes", Tool.verify_ok(PackedFloat64Array([-19.5, -20.0, -19.0, -19.6])))
	_check("verify: a spread of 1.1 LU fails", not Tool.verify_ok(PackedFloat64Array([-19.5, -20.0, -18.9, -19.6])))
	_check("verify: nothing measured fails", not Tool.verify_ok(PackedFloat64Array()))
	# AC 4: a table with one gain 1.1 LU off. Each clip plays at measured + gain.
	var measured: Dictionary = {"a": -20.0, "b": -22.0, "c": -18.0}
	var gains: Dictionary = Tool.gains_for(measured)
	_check("verify: the tool's own gains bring every clip to one loudness", Tool.verify_ok(_played(measured, gains))
			and Tool.spread_lu(_played(measured, gains)) == 0.0)
	gains["b"] = (gains["b"] as float) + 1.1
	_check("verify: with one gain 1.1 LU off it fails", not Tool.verify_ok(_played(measured, gains)),
			str(_played(measured, gains)))
	gains["b"] = (gains["b"] as float) - 2.2
	_check("verify: and 1.1 LU off the other way", not Tool.verify_ok(_played(measured, gains)))
	# The ear test's rule (each within 1 LU of the target) would pass two clips 2 LU apart; D5 does not.
	_check("verify: two clips 1 LU each side of the target fail", not Tool.verify_ok(PackedFloat64Array([-21.0, -19.0])))


## What each clip plays at: its measured loudness plus its gain.
func _played(measured: Dictionary, gains: Dictionary) -> PackedFloat64Array:
	var played: PackedFloat64Array = []
	for key: String in measured:
		played.append((measured[key] as float) + (gains[key] as float))
	return played


func _test_gains_the_player_can_reach() -> void:
	# Story 2.1 Dev Notes: the gain goes on the player's volume_db, which max_db (24 dB) caps. A gain
	# above it is a tool failure, not a silent cap.
	_check("tool: gains up to 24 dB can be played", Tool.gains_playable({"a": 24.0, "b": -30.0}))
	_check("tool: a gain of 24.1 dB cannot", not Tool.gains_playable({"a": 24.1, "b": 0.0}))
	# Code review of story 2.1: a clip that records as silence measures -INF, and its gain is then
	# infinite or no number at all. Neither is above 24, and neither can be played.
	_check("tool: a gain that is no number cannot", not Tool.gains_playable({"a": 0.0, "b": NAN}))
	_check("tool: nor an infinite one, either way", not Tool.gains_playable({"a": -INF, "b": 0.0})
			and not Tool.gains_playable({"a": 0.0, "b": INF}))
	_check("tool: what gains_for() makes of a silent clip cannot be played", not Tool.gains_playable(
			Tool.gains_for({"a": -20.0, "b": -INF})), str(Tool.gains_for({"a": -20.0, "b": -INF})))
	_check("tool: no gains at all can", Tool.gains_playable({}))


func _test_window() -> void:
	# The clip (4.3 s) plus 1.0 s of what rings on after it, at 44100 frames a second.
	_check("tool: a 4.3 s clip is measured over 233730 frames (5.3 s)", Tool.window_frames(4.3, 44100.0) == 233730,
			str(Tool.window_frames(4.3, 44100.0)))
	_check("tool: that many frames read is a whole measurement", Tool.window_complete(233730, 4.3, 44100.0))
	_check("tool: one frame fewer is not", not Tool.window_complete(233729, 4.3, 44100.0))
	_check("tool: nothing read is not", not Tool.window_complete(0, 4.3, 44100.0))


func _test_a_recording_becomes_a_number_only_when_whole() -> void:
	# Code review of story 2.1: the frame-count check is inside the one function that turns a
	# recording into LUFS, so a run cannot leave it out. A 0.5 s clip is measured over 1.5 s:
	# 66150 frames at 44100 a second.
	var frames: PackedVector2Array = PackedVector2Array()
	frames.resize(66150)
	for i: int in frames.size():
		var sample: float = 0.1 * sin(TAU * 1000.0 * i / 44100.0)
		frames[i] = Vector2(sample, sample)
	var whole: float = Tool.measured_lufs(frames, 0.5, 44100.0)
	_check("tool: a whole recording measures as its K-weighted loudness (-20.0 LUFS within 0.1)",
			whole == Tool.k_weighted_lufs(frames, 44100.0) and absf(whole + 20.0) < 0.1, str(whole))
	_check("tool: one frame short, it is no measurement (NAN)", is_nan(Tool.measured_lufs(frames.slice(0, 66149), 0.5, 44100.0)))
	_check("tool: the same frames for a longer clip are no measurement", is_nan(Tool.measured_lufs(frames, 0.6, 44100.0)))
	_check("tool: nothing recorded is no measurement", is_nan(Tool.measured_lufs(PackedVector2Array(), 0.5, 44100.0)))
	var silence: PackedVector2Array = PackedVector2Array()
	silence.resize(66150)
	_check("tool: a whole recording of silence measures -INF, which a run refuses", Tool.measured_lufs(silence, 0.5, 44100.0) == -INF
			and not is_finite(Tool.measured_lufs(silence, 0.5, 44100.0)))


func _test_what_stops_a_run() -> void:
	# A missing or stale entry, or no clips, fails --verify. --write measures afresh and replaces
	# the table, so only what is wrong with the clips themselves stops it.
	var listed: Dictionary = FakeCries.good_listing()
	var table: Dictionary = FakeCries.table_for(listed)
	(table["gains_db"] as Dictionary).erase(FakeCries.path("above", "11_ann_1.wav"))
	var cries: WatchCryLibrary = FakeCries.library(listed, table)
	cries.discover()
	_check("tool: a missing entry stops --verify", Tool.blocking(cries.problems, false).size() == 1
			and Tool.blocking(cries.problems, false)[0].begins_with("sound.no_loudness: "), str(cries.problems))
	_check("tool: and does not stop --write", Tool.blocking(cries.problems, true).is_empty())
	table = FakeCries.table_for(listed)
	(table["gains_db"] as Dictionary)[FakeCries.path("above", "99_gone_1.wav")] = 0.0
	cries = FakeCries.library(listed, table)
	cries.discover()
	_check("tool: a stale entry stops --verify, not --write", Tool.blocking(cries.problems, false).size() == 1
			and Tool.blocking(cries.problems, true).is_empty(), str(cries.problems))
	cries = FakeCries.library(listed, null)
	cries.discover()
	_check("tool: no table stops --verify, not --write", Tool.blocking(cries.problems, false).size() == 1
			and Tool.blocking(cries.problems, true).is_empty(), str(cries.problems))
	listed["inside"] = []
	cries = FakeCries.library(listed, FakeCries.table_for(listed))
	cries.discover()
	_check("tool: a level with no clips stops both", Tool.blocking(cries.problems, false).size() == 1
			and Tool.blocking(cries.problems, true).size() == 1, str(cries.problems))
	listed = FakeCries.good_listing()
	cries = FakeCries.library(listed, FakeCries.table_for(listed), {"below": ["33_cy_1.wav", "34_new_1.wav"]},
			PackedStringArray(["22_bo_1.wav"]))
	cries.discover()
	# Exactly the two: the unloadable clip's own table entry is not a third, stale one.
	_check("tool: a clip not imported and one not loading stop both, as two problems", Tool.blocking(cries.problems, true).size() == 2
			and Tool.blocking(cries.problems, false).size() == 2 and cries.problems.size() == 2, str(cries.problems))
	_check("tool: no problem stops nothing", Tool.blocking(PackedStringArray(), true).is_empty()
			and Tool.blocking(PackedStringArray(), false).is_empty())


func _test_switches() -> void:
	var plain: Dictionary = Tool.options_from(PackedStringArray())
	_check("switches: none: measure only, through CrySlot1, every clip", plain == {"write": false, "verify": false,
			"slot": &"CrySlot1", "only": "", "problem": ""}, str(plain))
	_check("switches: --write", Tool.options_from(PackedStringArray(["--write"]))["write"] == true)
	_check("switches: --verify", Tool.options_from(PackedStringArray(["--verify"]))["verify"] == true)
	_check("switches: --slot=4 measures through CrySlot4", Tool.options_from(PackedStringArray(["--slot=4"]))["slot"]
			== &"CrySlot4")
	_check("switches: --only=vidrik measures the clips so named", Tool.options_from(PackedStringArray(["--only=vidrik"]))["only"]
			== "vidrik")
	for bad: Array in [["--write", "--verify"], ["--nope"], ["--slot=5"], ["--slot=0"], ["--slot=-1"], ["--slot=x"], ["--slot="], ["--write", "--only=vidrik"],
			["--write", "--slot=2"], ["--verify", "--only=a"], ["--only="]]:
		_check("switches: %s is refused" % " ".join(PackedStringArray(bad)),
				not (Tool.options_from(PackedStringArray(bad))["problem"] as String).is_empty())


func _test_switches_before_the_dashes() -> void:
	# Code review of story 2.1: a switch typed before `--` goes to the engine, which ignores it
	# without a word; the run would then only measure and exit 0. The engine's own arguments are
	# looked through for the tool's switches.
	_check("misplaced: the engine's own arguments are no problem", Tool.misplaced(PackedStringArray(["--headless", "--path",
			"game", "-s", "res://tools/measure_watch_loudness.gd"])).is_empty())
	for switch: String in ["--write", "--verify", "--slot=2", "--only=vidrik"]:
		var found: PackedStringArray = Tool.misplaced(PackedStringArray(["--headless", switch, "--path", "game"]))
		_check("misplaced: %s among the engine's arguments is one problem naming it" % switch, found.size() == 1
				and found[0].contains(switch), str(found))
	_check("misplaced: two are two", Tool.misplaced(PackedStringArray(["--write", "--verify"])).size() == 2)
	_check("misplaced: a word that only starts like a switch is not one", Tool.misplaced(PackedStringArray(["--writer",
			"--verify-only", "write"])).is_empty())


func _test_k_weighting_is_the_ear_tests() -> void:
	# The LUFS code is a copy of the ear test's (AD-39: the game's tool preloads nothing of it). On
	# a fixed buffer the two must give the same number: 1 s of a 1 kHz sine at -20 dBFS in both
	# ears, which ITU-R BS.1770 reads as -20.0 LUFS (its weighting is 0 dB there by design).
	var frames: PackedVector2Array = PackedVector2Array()
	frames.resize(44100)
	for i: int in frames.size():
		var sample: float = 0.1 * sin(TAU * 1000.0 * i / 44100.0)
		frames[i] = Vector2(sample, sample)
	var ours: float = Tool.k_weighted_lufs(frames, 44100.0)
	var theirs: float = EarTestTool.k_weighted_lufs(frames, 44100.0)
	_check("lufs: the copy gives the ear test tool's value", ours == theirs, "%f %f" % [ours, theirs])
	_check("lufs: and that value is -20.0 LUFS within 0.1", absf(ours + 20.0) < 0.1, str(ours))
	# 6 dB quieter reads 6 LU lower; silence reads as no loudness.
	for i: int in frames.size():
		frames[i] = frames[i] * 0.5
	_check("lufs: half the amplitude is 6.02 LU lower", absf(Tool.k_weighted_lufs(frames, 44100.0) - (ours - 6.0206)) < 0.01,
			str(Tool.k_weighted_lufs(frames, 44100.0)))
	_check("lufs: an empty buffer has no loudness", Tool.k_weighted_lufs(PackedVector2Array(), 44100.0) == -INF)
	# A buffer as a cry is: loud and soft stretches and gaps, the two ears unlike, tones low and
	# high, so that the weighting, both gates and the block sums all matter. The two tools must
	# still agree to the last digit, at 44.1 and at 48 kHz.
	for rate: float in [44100.0, 48000.0]:
		var cry: PackedVector2Array = PackedVector2Array()
		# [seconds, amplitude left, amplitude right, Hz]
		for part: Array in [[0.6, 0.1, 0.05, 300.0], [0.5, 0.0, 0.0, 0.0], [0.9, 0.004, 0.006, 3000.0], [0.3, 0.00001, 0.0, 80.0],
				[0.8, 0.25, 0.2, 6000.0], [0.4, 0.0, 0.0, 0.0], [0.7, 0.03, 0.03, 1200.0]]:
			for i: int in roundi((part[0] as float) * rate):
				var wave: float = sin(TAU * (part[3] as float) * i / rate)
				cry.append(Vector2((part[1] as float) * wave, (part[2] as float) * wave))
		var ours_cry: float = Tool.k_weighted_lufs(cry, rate)
		_check("lufs: on a cry-like buffer at %d Hz the copy gives the ear test tool's value" % rate,
				ours_cry == EarTestTool.k_weighted_lufs(cry, rate) and ours_cry > -40.0 and ours_cry < -10.0, str(ours_cry))
