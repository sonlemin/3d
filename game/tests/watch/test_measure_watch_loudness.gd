## The game's loudness tool (story 2.1 AC 4, AD-39): its pure parts, tested without playback. The
## judgement `--verify` makes in tools/ci.sh is verify_ok(), the function fed numbers here. Spec
## values are written out: 1 LU (GDD Technical Metrics), 0.1 dB steps and the mean as target (D4).
## Story 2.4 (D11, D12): the tool also measures the sounds that are not a level's cry (the tune,
## the straining rope), each to the cries' target plus its level, without moving that target.
extends TestCase

const Tool := preload("res://tools/measure_watch_loudness.gd")
## The ear test's tool, for the one comparison of the copied K-weighting. A test may name tools.
const EarTestTool := preload("res://tools/measure_loudness.gd")


func _before_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()


func _after_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()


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


# --- Story 2.4 (D11, D12): the sounds that are not a level's cry ---------------------------------

func _test_how_a_sound_is_played_for_its_measurement() -> void:
	# D12: a sound whose row's bus is a level's bus goes through a cry slot into that bus, as a cry
	# does (the tune, through Below); any other straight through its row's bus (the rope, Bridge).
	_check("route: the tune's bus is the level below's", Tool.bus_level(&"tune") == NightTypes.Level.BELOW)
	_check("route: the rope's bus is no level's", Tool.bus_level(&"rope_strained") == -1)
	_check("route: a cry's bus is its level's; a made-up sound has none", Tool.bus_level(&"cry_above") == NightTypes.Level.ABOVE
			and Tool.bus_level(&"cry_inside") == NightTypes.Level.INSIDE and Tool.bus_level(&"nothing") == -1)
	_check("route: the tune plays on CrySlot1, sent into Below", Tool.route_for(&"tune", &"CrySlot1") == [&"CrySlot1",
			NightTypes.Level.BELOW], str(Tool.route_for(&"tune", &"CrySlot1")))
	_check("route: through the slot it is given", Tool.route_for(&"tune", &"CrySlot4") == [&"CrySlot4", NightTypes.Level.BELOW])
	_check("route: the rope plays on Bridge, and no slot is sent anywhere", Tool.route_for(&"rope_strained", &"CrySlot1")
			== [&"Bridge", -1], str(Tool.route_for(&"rope_strained", &"CrySlot1")))


func _test_the_order_clips_are_measured_in() -> void:
	# D12: the capture is on Master, and a clip measured after a Below clip has the cave's echo in its
	# window: the dry sounds first, then the cries (below last), then the sounds on a level's bus.
	var sound_of: Dictionary = {"res://t/phrase_1.wav": &"tune", "res://b/strain_1.wav": &"rope_strained",
			"res://b/strain_2.wav": &"rope_strained"}
	var order: Array[Array] = Tool.measuring_order(PackedStringArray(["res://c/above_1.wav", "res://c/below_1.wav"]), sound_of)
	_check("order: the rope's clips, the cries as listed, then the tune", order == [["res://b/strain_1.wav", &"rope_strained"],
			["res://b/strain_2.wav", &"rope_strained"], ["res://c/above_1.wav", &""], ["res://c/below_1.wav", &""],
			["res://t/phrase_1.wav", &"tune"]], str(order))
	_check("order: a cry carries no sound id of the other library", Tool.A_CRY == &"")
	_check("order: with no other sound it is the cries alone", Tool.measuring_order(PackedStringArray(["a", "b"]), {})
			== [["a", &""], ["b", &""]])


func _test_a_sound_needs_its_level() -> void:
	# D11 (Sonlm, 2026-12-03): the straining rope is as loud as a cry at the same distance; the tune
	# is a cry. Both sit 0 LU from a cry's loudness.
	_check("level: the tune and the rope sit 0 LU from a cry", SoundConstants.SOUND_LEVEL_LU == {&"tune": 0.0, &"rope_strained": 0.0},
			str(SoundConstants.SOUND_LEVEL_LU))
	_check("level: both have their number", Tool.unlevelled([&"tune", &"rope_strained"]).is_empty())
	_check("level: a sound with none is named", Tool.unlevelled([&"tune", &"bell_tolled", &"rope_strained", &"wind"])
			== PackedStringArray(["bell_tolled", "wind"]), str(Tool.unlevelled([&"tune", &"bell_tolled"])))
	_check("level: every sound the library reads from the game's rows has one", Tool.unlevelled(FakeSounds.good().sounds()).is_empty())


func _test_sound_gains_and_tables() -> void:
	# D12: a sound's gain brings it to the cries' target plus its level, to 0.1 dB.
	_check("sounds: at level 0, a clip at -7.58 against a target of -19.4 gets -11.8 dB",
			is_equal_approx(Tool.sound_gain(-19.4, 0.0, -7.58), -11.8), str(Tool.sound_gain(-19.4, 0.0, -7.58)))
	_check("sounds: a level of -3 LU is added to the target (-19.4 - 3 + 18.5 = -3.9)",
			is_equal_approx(Tool.sound_gain(-19.4, -3.0, -18.5), -3.9), str(Tool.sound_gain(-19.4, -3.0, -18.5)))
	_check("sounds: a level of +2 LU raises it (-19.4 + 2 + 18.5 = 1.1)", is_equal_approx(Tool.sound_gain(-19.4, 2.0, -18.5), 1.1))
	# The tables: the cries' own is table_for() of the cries alone, whatever the other sounds read.
	var cries: Dictionary = {"res://c/a.wav": -20.0, "res://c/b.wav": -22.0, "res://c/c.wav": -18.0}
	var sounds: Dictionary = {"res://t/phrase_1.wav": -8.04, "res://b/strain_1.wav": -18.52, "res://b/hook_1.wav": -30.0}
	var levels: Dictionary = {"res://t/phrase_1.wav": 0.0, "res://b/strain_1.wav": 0.0, "res://b/hook_1.wav": -6.0}
	var table_of: Dictionary = {"res://t/phrase_1.wav": "res://t/loudness.json", "res://b/strain_1.wav": "res://b/loudness.json",
			"res://b/hook_1.wav": "res://b/loudness.json"}
	var tables: Dictionary[String, Dictionary] = Tool.tables_for(cries, sounds, levels, table_of)
	_check("tables: the cries' table, and one per folder of the other sounds", tables.keys() == ["res://audio/watch/cries/loudness.json",
			"res://t/loudness.json", "res://b/loudness.json"], str(tables.keys()))
	_check("tables: the cries' own is what table_for() makes of the cries alone",
			JSON.stringify(tables["res://audio/watch/cries/loudness.json"]) == JSON.stringify(Tool.table_for(cries)))
	# The cries' target is -20; a far louder tune and a far quieter hook do not move it.
	_check("tables: the cries' target is -20 and their gains 0, +2, -2, whatever the other sounds read",
			tables["res://audio/watch/cries/loudness.json"]["target_lufs"] == -20.0
			and tables["res://audio/watch/cries/loudness.json"]["gains_db"] == {"res://c/a.wav": 0.0, "res://c/b.wav": 2.0, "res://c/c.wav": -2.0},
			str(tables["res://audio/watch/cries/loudness.json"]["gains_db"]))
	var tune: Dictionary = tables.get("res://t/loudness.json", {})
	var keys: Array = tune.keys()
	keys.sort()
	_check("tables: a sound table has about, gains_db, measured_lufs and target_lufs", keys == ["about", "gains_db", "measured_lufs",
			"target_lufs"], str(keys))
	_check("tables: its target is the cries' (-20.0), its measurement to 0.1 (-8.0), its gain -20 + 8.04 to 0.1 (-12.0)",
			tune["target_lufs"] == -20.0 and is_equal_approx(tune["measured_lufs"]["res://t/phrase_1.wav"], -8.0)
			and is_equal_approx(tune["gains_db"]["res://t/phrase_1.wav"], -12.0) and (tune["gains_db"] as Dictionary).size() == 1,
			str(tune))
	var bridge: Dictionary = tables.get("res://b/loudness.json", {})
	_check("tables: two sounds of one folder share its table: the rope -1.5 dB, the hook at -6 LU +4.0 dB",
			(bridge["gains_db"] as Dictionary).size() == 2 and is_equal_approx(bridge["gains_db"]["res://b/strain_1.wav"], -1.5)
			and is_equal_approx(bridge["gains_db"]["res://b/hook_1.wav"], 4.0) and bridge["target_lufs"] == -20.0, str(bridge))
	_check("tables: a sound table's about says what wrote it and that the target is the cries'",
			(tune["about"] as String).contains("measure_watch_loudness.gd") and (tune["about"] as String).contains("cries"))
	_check("tables: with no other sound, only the cries' table", Tool.tables_for(cries, {}, {}, {}).keys()
			== ["res://audio/watch/cries/loudness.json"])
	# The game's library reads a table of this shape.
	var listed: Dictionary = FakeSounds.good_listing()
	var real_keys: Dictionary = {FakeSounds.TUNE_CLIP: -8.04}
	var made: Dictionary[String, Dictionary] = Tool.tables_for(cries, real_keys, {FakeSounds.TUNE_CLIP: 0.0}, {FakeSounds.TUNE_CLIP: "t"})
	var library: WatchSoundLibrary = FakeSounds.library(listed, {"tune": made["t"], "bridge": FakeSounds.table_for(listed, "bridge")})
	library.discover()
	_check("tables: the sound library reads the gain the tool wrote", library.problems.is_empty()
			and is_equal_approx(library.gain_db(FakeSounds.TUNE_CLIP), -12.0), str(library.problems))


func _test_verify_with_the_other_sounds() -> void:
	# D12: --verify's second judgement: the cries together with the other sounds, each sound's
	# loudness taken less its level; over 1.0 LU fails.
	var cries: PackedFloat64Array = PackedFloat64Array([-19.5, -20.0, -19.6])
	var levels: Dictionary = {"tune": 0.0, "rope": 0.0}
	_check("verify: a tune 1.1 LU over the quietest cry fails", not Tool.verify_ok(Tool.levelled(cries, {"tune": -18.9}, levels)))
	_check("verify: a tune exactly 1.0 LU over the quietest cry passes", Tool.verify_ok(Tool.levelled(cries, {"tune": -19.0}, levels)))
	_check("verify: a rope 1.1 LU under the loudest cry fails", not Tool.verify_ok(Tool.levelled(cries, {"rope": -20.6}, levels)))
	_check("verify: a rope exactly 1.0 LU under the loudest cry passes", Tool.verify_ok(Tool.levelled(cries, {"rope": -20.5}, levels)))
	_check("verify: the values are the cries', then each sound's", Tool.levelled(cries, {"tune": -19.0, "rope": -20.5}, levels)
			== PackedFloat64Array([-19.5, -20.0, -19.6, -19.0, -20.5]))
	# A level other than 0 is taken off first: a sound meant to sit 3 LU under a cry, and doing so.
	_check("verify: a sound at -3 LU that reads 3 LU under the cries passes", Tool.verify_ok(Tool.levelled(cries, {"hook": -22.7},
			{"hook": -3.0})) and Tool.levelled(cries, {"hook": -22.7}, {"hook": -3.0})[3] == -19.7)
	_check("verify: the same reading at level 0 fails", not Tool.verify_ok(Tool.levelled(cries, {"hook": -22.7}, {"hook": 0.0})))
	_check("verify: a sound at -3 LU that reads as loud as a cry fails", not Tool.verify_ok(Tool.levelled(cries, {"hook": -19.7},
			{"hook": -3.0})))
	_check("verify: with no other sound it is the cries' own judgement", Tool.levelled(cries, {}, {}) == cries)
	# The cries' own values are not changed by the call.
	Tool.levelled(cries, {"tune": -10.0}, levels)
	_check("verify: the cries' own values are left as they were", cries == PackedFloat64Array([-19.5, -20.0, -19.6]))


func _test_what_stops_a_run_with_two_libraries() -> void:
	# D12: the two libraries' problems are judged together. A fresh --write puts a table right, so a
	# table problem of either stops only --verify; anything else stops both.
	var listed: Dictionary = FakeSounds.good_listing()
	var cry_listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = FakeCries.library(cry_listed, FakeCries.table_for(cry_listed))
	cries.discover()
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, {})
	sounds.discover()
	_check("tool: the sounds' folders with no table: two problems", sounds.problems.size() == 2, str(sounds.problems))
	_check("tool: they stop --verify", Tool.blocking(cries.problems + sounds.problems, false).size() == 2)
	_check("tool: and do not stop --write", Tool.blocking(cries.problems + sounds.problems, true).is_empty())
	sounds = FakeSounds.library({"tune": [], "bridge": ["placeholder_strain_1.wav"]}, {"bridge": FakeSounds.table_for(listed, "bridge")})
	sounds.discover()
	_check("tool: a sound with no clip stops both", Tool.blocking(cries.problems + sounds.problems, false).size() == 1
			and Tool.blocking(cries.problems + sounds.problems, true).size() == 1, str(sounds.problems))
	var mixed: Dictionary = {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav", "strain_2.wav"]}
	sounds = FakeSounds.library(mixed, {"tune": FakeSounds.table_for(mixed, "tune"), "bridge": FakeSounds.table_for(mixed, "bridge")})
	sounds.discover()
	_check("tool: a stand-in beside a real clip stops both", Tool.blocking(cries.problems + sounds.problems, true).size() == 1
			and Tool.blocking(cries.problems + sounds.problems, true)[0].begins_with("sound.placeholder_mixed"), str(sounds.problems))
	_check("tool: two good libraries stop nothing", Tool.blocking(cries.problems + FakeSounds.good().problems, false).is_empty())
