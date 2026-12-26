## The game's loudness tool (story 2.1 AC 4, AD-39): its pure parts, tested without playback. The
## judgement `--verify` makes in tools/ci.sh is verify_ok(), the function fed numbers here. Spec
## values are written out: 1 LU (GDD Technical Metrics), 0.1 dB steps and the mean as target (D4).
## Story 2.4 (D11, D12): the tool also measures the sounds that are not a level's cry (the tune,
## the straining rope), each to the cries' target plus its level, without moving that target.
## Story 2.5 (D11, D12): the wind, on a plain player, over one loop; its loudest 3 s; and the floor
## it must stay under: 6 dB under the quietest a cry can be (far by 15, behind by 2), so 23 LU.
## Story 2.8 (AC 2; D10): the town bell under the same floor, judged on the longest toll and not on
## one stroke: the strokes ring into one another. A stroke every 1.5 s, six in the longest toll.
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
	# Story 2.5 D12: the third part says which player: true the placed one, false the plain one.
	_check("route: the tune plays on CrySlot1, sent into Below, on the placed player", Tool.route_for(&"tune", &"CrySlot1")
			== [&"CrySlot1", NightTypes.Level.BELOW, true], str(Tool.route_for(&"tune", &"CrySlot1")))
	_check("route: through the slot it is given", Tool.route_for(&"tune", &"CrySlot4") == [&"CrySlot4", NightTypes.Level.BELOW, true])
	_check("route: the rope plays on Bridge, on the placed player, and no slot is sent anywhere",
			Tool.route_for(&"rope_strained", &"CrySlot1") == [&"Bridge", -1, true], str(Tool.route_for(&"rope_strained", &"CrySlot1")))
	_check("route: the wind plays on Ambience, on the plain player, whatever the slot", Tool.route_for(&"wind", &"CrySlot1")
			== [&"Ambience", -1, false] and Tool.route_for(&"wind", &"CrySlot3") == [&"Ambience", -1, false],
			str(Tool.route_for(&"wind", &"CrySlot1")))
	_check("route: a route's parts are the bus, the level and the player", Tool.ROUTE_BUS == 0 and Tool.ROUTE_LEVEL == 1
			and Tool.ROUTE_PLACED == 2)
	_check("route: the wind's bus is no level's", Tool.bus_level(&"wind") == -1)
	# Story 2.8 (AC 2): the town bell has a place: straight through Town, on the placed player.
	_check("route: the town bell plays on Town, on the placed player, and no slot is sent anywhere",
			Tool.route_for(&"town_bell", &"CrySlot1") == [&"Town", -1, true] and Tool.bus_level(&"town_bell") == -1,
			str(Tool.route_for(&"town_bell", &"CrySlot1")))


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
	# Story 2.5 D12: the wind is dry (Ambience holds no effect) and is measured with the rope, before
	# any cry.
	sound_of = {"res://t/phrase_1.wav": &"tune", "res://a/wind_1.wav": &"wind", "res://b/strain_1.wav": &"rope_strained"}
	order = Tool.measuring_order(PackedStringArray(["res://c/above_1.wav", "res://c/below_1.wav"]), sound_of)
	_check("order: the wind and the rope before any cry, the tune after the cries", order == [["res://a/wind_1.wav", &"wind"],
			["res://b/strain_1.wav", &"rope_strained"], ["res://c/above_1.wav", &""], ["res://c/below_1.wav", &""],
			["res://t/phrase_1.wav", &"tune"]], str(order))
	_check("order: with no other sound it is the cries alone", Tool.measuring_order(PackedStringArray(["a", "b"]), {})
			== [["a", &""], ["b", &""]])


func _test_a_sound_needs_its_level() -> void:
	# D11 (Sonlm, 2026-12-03): the straining rope is as loud as a cry at the same distance; the tune
	# is a cry. Both sit 0 LU from a cry's loudness.
	# Story 2.5 D11 (Sonlm, 2026-12-10): the wind sits 26 LU under a cry over its loop, so that its
	# loudest 3 s stay clear of the floor of 23.
	# Story 2.6 D13 (Sonlm, 2026-12-16): each of the ally's six lines is as loud as a near cry, 0 LU.
	# Story 2.8 D10 (Sonlm heard it at this level, 2026-12-22): one stroke of the town bell sits 28.5 LU
	# under a cry, so that a toll of six, louder than one stroke, stays clear of the floor of 23.
	_check("level: the tune, the rope and the ally's six lines sit 0 LU from a cry, the wind 26 under, the town bell 28.5",
			SoundConstants.SOUND_LEVEL_LU == {&"tune": 0.0, &"rope_strained": 0.0, &"wind": -26.0, &"town_bell": -28.5, &"ally_below": 0.0,
			&"ally_above": 0.0, &"ally_inside": 0.0, &"lesson_open": 0.0, &"lesson_yes": 0.0, &"lesson_again": 0.0,
			&"hook_lands": -3.0, &"deck_step": -8.0, &"trapdoor_drops": 0.0},
			str(SoundConstants.SOUND_LEVEL_LU))
	_check("level: all three have their number", Tool.unlevelled([&"tune", &"rope_strained", &"wind"]).is_empty())
	_check("level: a sound with none is named", Tool.unlevelled([&"tune", &"bell_tolled", &"rope_strained", &"hum"])
			== PackedStringArray(["bell_tolled", "hum"]), str(Tool.unlevelled([&"tune", &"bell_tolled"])))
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
	# Code review of story 2.5: what a table says of itself. A sound with a place is measured straight
	# ahead; the wind has none and is measured on the plain player, 3 dB louder for the same clip.
	_check("tables: a sound with a place says 'straight ahead', one without says 'no place on a plain player'",
			Tool.SOUND_ABOUT.contains("played straight ahead") and not Tool.UNPLACED_ABOUT.contains("played straight ahead")
			and Tool.UNPLACED_ABOUT.contains("played with no place on a plain player")
			and Tool.UNPLACED_ABOUT.contains("measure_watch_loudness.gd") and Tool.UNPLACED_ABOUT.contains("cries"))
	_check("tables: the wind's table gets the text for a sound with no place; the tune's and the rope's the other",
			Tool.about_for(&"wind") == Tool.UNPLACED_ABOUT and Tool.about_for(&"tune") == Tool.SOUND_ABOUT
			and Tool.about_for(&"rope_strained") == Tool.SOUND_ABOUT)
	var told: Dictionary[String, Dictionary] = Tool.tables_for(cries, sounds, levels, table_of,
			{"res://t/phrase_1.wav": "of the tune", "res://b/strain_1.wav": Tool.SOUND_ABOUT})
	_check("tables: a table says of itself what its clip is given; one given nothing, the text for a placed sound",
			told["res://t/loudness.json"]["about"] == "of the tune" and told["res://b/loudness.json"]["about"] == Tool.SOUND_ABOUT
			and tables["res://t/loudness.json"]["about"] == Tool.SOUND_ABOUT)
	# The tables in the game's folders say what the tool writes: the wind's the one, the tune's, the
	# rope's and (story 2.8) the town bell's the other.
	var real_abouts: Array[String] = []
	for folder: String in ["ambience", "tune", "bridge", "town"]:
		var json: JSON = JSON.new()
		json.parse(FileAccess.get_file_as_string("res://audio/watch/%s/loudness.json" % folder))
		real_abouts.append((json.data as Dictionary).get("about", "") if json.data is Dictionary else "")
	_check("tables: the game's own tables carry those texts (ambience: no place; tune, bridge and town: straight ahead)",
			real_abouts == [Tool.UNPLACED_ABOUT, Tool.SOUND_ABOUT, Tool.SOUND_ABOUT, Tool.SOUND_ABOUT], str(real_abouts))
	# Story 2.5 D11: the wind's table. At level -26 a wind that reads -16.14 LUFS at 0 dB, against a
	# target of -19.4, gets -19.4 - 26 + 16.14 = -29.26: -29.3 dB.
	_check("sounds: at level -26, a wind at -16.14 against a target of -19.4 gets -29.3 dB",
			is_equal_approx(Tool.sound_gain(-19.4, -26.0, -16.14), -29.3), str(Tool.sound_gain(-19.4, -26.0, -16.14)))
	var with_wind: Dictionary[String, Dictionary] = Tool.tables_for(cries, {"res://a/wind_1.wav": -16.14},
			{"res://a/wind_1.wav": -26.0}, {"res://a/wind_1.wav": "res://a/loudness.json"})
	# The cries' target here is -20: -20 - 26 + 16.14 = -29.86: -29.9 dB.
	_check("tables: the wind's table holds its gain for a level of -26 (-29.9 against a target of -20) and its reading (-16.1)",
			with_wind.has("res://a/loudness.json") and is_equal_approx(with_wind["res://a/loudness.json"]["gains_db"]["res://a/wind_1.wav"], -29.9)
			and is_equal_approx(with_wind["res://a/loudness.json"]["measured_lufs"]["res://a/wind_1.wav"], -16.1)
			and with_wind["res://a/loudness.json"]["target_lufs"] == -20.0, str(with_wind.get("res://a/loudness.json")))
	_check("tables: the wind moves neither the cries' target nor a cry's gain",
			JSON.stringify(with_wind["res://audio/watch/cries/loudness.json"]) == JSON.stringify(Tool.table_for(cries)))
	# The game's library reads a table of this shape.
	var listed: Dictionary = FakeSounds.good_listing()
	var real_keys: Dictionary = {FakeSounds.TUNE_CLIP: -8.04}
	var made: Dictionary[String, Dictionary] = Tool.tables_for(cries, real_keys, {FakeSounds.TUNE_CLIP: 0.0}, {FakeSounds.TUNE_CLIP: "t"})
	var library: WatchSoundLibrary = FakeSounds.library(listed, {"tune": made["t"], "bridge": FakeSounds.table_for(listed, "bridge"),
			"ambience": FakeSounds.table_for(listed, "ambience"), "ally": FakeSounds.table_for(listed, "ally"),
			"town": FakeSounds.table_for(listed, "town"),
			"deck": FakeSounds.table_for(listed, "deck")})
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
	# Six folders since story 3.0: the tune's, the rope's, the wind's, the ally's, the town's and the deck's.
	_check("tool: the sounds' folders with no table: six problems", sounds.problems.size() == 6, str(sounds.problems))
	_check("tool: they stop --verify", Tool.blocking(cries.problems + sounds.problems, false).size() == 6)
	_check("tool: and do not stop --write", Tool.blocking(cries.problems + sounds.problems, true).is_empty())
	var no_tune: Dictionary = FakeSounds.good_listing()
	no_tune["tune"] = []
	sounds = FakeSounds.library(no_tune, {"bridge": FakeSounds.table_for(listed, "bridge"),
			"ambience": FakeSounds.table_for(listed, "ambience"), "ally": FakeSounds.table_for(listed, "ally"),
			"town": FakeSounds.table_for(listed, "town"),
			"deck": FakeSounds.table_for(listed, "deck")})
	sounds.discover()
	_check("tool: a sound with no clip stops both", Tool.blocking(cries.problems + sounds.problems, false).size() == 1
			and Tool.blocking(cries.problems + sounds.problems, true).size() == 1, str(sounds.problems))
	var mixed: Dictionary = FakeSounds.good_listing()
	mixed["bridge"] = ["placeholder_strain_1.wav", "strain_2.wav"]
	sounds = FakeSounds.library(mixed, FakeSounds.tables_for(mixed))
	sounds.discover()
	_check("tool: a stand-in beside a real clip stops both", Tool.blocking(cries.problems + sounds.problems, true).size() == 1
			and Tool.blocking(cries.problems + sounds.problems, true)[0].begins_with("sound.placeholder_mixed"), str(sounds.problems))
	_check("tool: two good libraries stop nothing", Tool.blocking(cries.problems + FakeSounds.good().problems, false).is_empty())


# --- Story 2.5 (D11, D12): the wind --------------------------------------------------------------

## A stereo recording at `rate` frames a second, `seconds` long: a 500 Hz tone on both ears at
## `quiet`, and at `loud` over each [from, to) of `loud_spans` (in seconds).
func _tone(seconds: float, rate: float, quiet: float, loud: float, loud_spans: Array[Array]) -> PackedVector2Array:
	var frames: PackedVector2Array = PackedVector2Array()
	frames.resize(roundi(seconds * rate))
	for i: int in frames.size():
		var t: float = i / rate
		var level: float = quiet
		for span: Array in loud_spans:
			if t >= (span[0] as float) and t < (span[1] as float):
				level = loud
		var sample: float = level * sin(TAU * 500.0 * t)
		frames[i] = Vector2(sample, sample)
	return frames


func _test_the_floor_under_the_cries() -> void:
	# AC 6 (GDD Game Mechanics 1): ambience sits at least 6 dB under the quietest a cry can be. A cry
	# is at its quietest at the distance cap (15 dB down) and straight behind (2 dB down): 17 dB under
	# what the loudness table measures, so ambience must stay 6 + 15 + 2 = 23 LU under that.
	_check("floor: ambience is 6 dB under the quietest cry", SoundConstants.AMBIENCE_UNDER_QUIETEST_CRY_DB == 6.0)
	_check("floor: a cry loses 15 dB to distance at most, and 2 dB straight behind", SoundConstants.DISTANCE_LOSS_MAX_DB == -15.0
			and SoundConstants.REAR_SHADOW_VOLUME_DB == -2.0)
	_check("floor: so the floor is 23 LU under a cry straight ahead at 0 m", SoundConstants.ambience_floor_lu() == 23.0,
			str(SoundConstants.ambience_floor_lu()))
	# --verify's judgement: 22.9 fails, 23.0 passes.
	_check("floor: a margin of 22.9 LU fails", not Tool.ambience_ok(22.9))
	_check("floor: a margin of 23.0 LU passes", Tool.ambience_ok(23.0))
	_check("floor: a margin of 24.2 LU passes, one of 0 fails, and one that is no number fails", Tool.ambience_ok(24.2)
			and not Tool.ambience_ok(0.0) and not Tool.ambience_ok(NAN) and not Tool.ambience_ok(-30.0))
	# The margin is counted from the quietest cry (neither first nor last here), not the loudest: a
	# stretch of wind at -43.5 LUFS is 23.5 under the quietest (-20.0) and 24.1 under the loudest (-19.4).
	var cries: PackedFloat64Array = PackedFloat64Array([-19.5, -20.0, -19.4])
	_check("floor: the margin is the quietest cry less the wind's loudest stretch (23.5)",
			is_equal_approx(Tool.ambience_margin_lu(cries, -43.5), 23.5), str(Tool.ambience_margin_lu(cries, -43.5)))
	_check("floor: a stretch at -42.9 is 22.9 under the quietest cry, though 23.5 under the loudest: it fails",
			not Tool.ambience_ok(Tool.ambience_margin_lu(cries, -42.9)))
	_check("floor: a stretch at -43.1 is 23.1 under the quietest cry: it passes", Tool.ambience_ok(Tool.ambience_margin_lu(cries, -43.1)))
	# Which cries it is judged against (Sonlm, code review of story 2.5): the level cries and every
	# other sound that plays in a cry slot, each as loud as it plays. The tune does (the level
	# below's bus); the rope and the wind do not.
	var others: Dictionary = {"t": -20.3, "r": -25.0, "w": -45.0}
	var their_sounds: Dictionary = {"t": &"tune", "r": &"rope_strained", "w": &"wind"}
	var with_tune: PackedFloat64Array = Tool.floor_cries(cries, others, their_sounds)
	_check("floor: the tune joins the cries; the rope and the wind do not", with_tune == PackedFloat64Array([-19.5, -20.0, -19.4, -20.3]),
			str(with_tune))
	_check("floor: with a tune at -20.3 a stretch at -43.5 is 23.2 under the quietest cry, not 23.5",
			is_equal_approx(Tool.ambience_margin_lu(with_tune, -43.5), 23.2), str(Tool.ambience_margin_lu(with_tune, -43.5)))
	_check("floor: a stretch at -43.1 then fails (22.8), though it passes against the level cries alone (23.1)",
			not Tool.ambience_ok(Tool.ambience_margin_lu(with_tune, -43.1)) and Tool.ambience_ok(Tool.ambience_margin_lu(cries, -43.1)))
	_check("floor: with no other sound the cries are the level cries", Tool.floor_cries(cries, {}, {}) == cries)
	# Which sounds it is judged for: those on the Ambience bus.
	_check("floor: the wind is ambience; the rope, the tune, a cry and a made-up sound are not", Tool.is_ambience(&"wind")
			and not Tool.is_ambience(&"rope_strained") and not Tool.is_ambience(&"tune") and not Tool.is_ambience(&"cry_below")
			and not Tool.is_ambience(&"nothing"))


func _test_how_a_looped_clip_is_recorded() -> void:
	# D12: a clip that ends is recorded for its length and 1 s; a looped one for one loop and 3 s.
	_check("loop: a 4.3 s clip that ends is recorded for 5.3 s", is_equal_approx(Tool.recording_seconds(4.3, false), 5.3)
			and Tool.recording_tail_s(false) == 1.0)
	_check("loop: a 20 s loop is recorded for 23 s", Tool.recording_seconds(20.0, true) == 23.0 and Tool.recording_tail_s(true) == 3.0)
	_check("loop: the window is 3 s and slides in steps of 1 s", Tool.AMBIENCE_WINDOW_S == 3.0 and Tool.AMBIENCE_STEP_S == 1.0)
	# 23 s at 44100 frames a second.
	_check("loop: that is 1014300 frames, and one frame fewer is no whole recording", Tool.window_frames(20.0, 44100.0, 3.0) == 1014300
			and Tool.window_complete(1014300, 20.0, 44100.0, 3.0) and not Tool.window_complete(1014299, 20.0, 44100.0, 3.0))
	# The capture must hold the longest recording of the run: a run with the 20 s wind needs 24 s,
	# where 8 s were enough for the cries (a capture too short records a part, and the run stops).
	_check("loop: the capture for recordings of 5.3, 23 and 2.7 s is 24 s", Tool.capture_seconds(PackedFloat64Array([5.3, 23.0, 2.7])) == 24.0,
			str(Tool.capture_seconds(PackedFloat64Array([5.3, 23.0, 2.7]))))
	_check("loop: with the cries alone it is 6.3 s", is_equal_approx(Tool.capture_seconds(PackedFloat64Array([5.3, 5.3])), 6.3))
	# Whether a clip loops is its import setting, read from the stream.
	var looped: AudioStreamWAV = FakeCries.clip(0.5)
	looped.loop_mode = AudioStreamWAV.LOOP_FORWARD
	_check("loop: a stream that loops forward is looped; one that does not, and no stream, are not", Tool.is_looped(looped)
			and not Tool.is_looped(FakeCries.clip(0.5)) and not Tool.is_looped(null))
	# Code review of story 2.5: the one loop the tool can read is a forward loop over the whole clip.
	# A clip of 0.5 s at 44,100 frames a second has frames 0 to 22049.
	var whole: AudioStreamWAV = FakeCries.clip(0.5)
	whole.loop_mode = AudioStreamWAV.LOOP_FORWARD
	whole.loop_begin = 0
	whole.loop_end = 22049
	_check("loop: a forward loop from frame 0 to the last frame is no problem; nor is a clip that does not loop, or no stream",
			Tool.loop_problem(whole) == "" and Tool.loop_problem(FakeCries.clip(0.5)) == "" and Tool.loop_problem(null) == "",
			Tool.loop_problem(whole))
	var partial: Dictionary[String, Array] = {"a loop that begins after frame 0": [AudioStreamWAV.LOOP_FORWARD, 100, 22049, "not the whole clip"],
			"a loop that ends before the last frame": [AudioStreamWAV.LOOP_FORWARD, 0, 22048, "not the whole clip"],
			"a ping-pong loop": [AudioStreamWAV.LOOP_PINGPONG, 0, 22049, "not a forward one"],
			"a backward loop": [AudioStreamWAV.LOOP_BACKWARD, 0, 22049, "not a forward one"]}
	for label: String in partial:
		var wav: AudioStreamWAV = FakeCries.clip(0.5)
		wav.loop_mode = partial[label][0]
		wav.loop_begin = partial[label][1]
		wav.loop_end = partial[label][2]
		_check("loop: %s is a problem (%s)" % [label, partial[label][3]], Tool.loop_problem(wav).contains(partial[label][3]),
				Tool.loop_problem(wav))
	_check("loop: the game's wind loops forward over its whole 20 s (frames 0 to 881999): no problem",
			Tool.loop_problem(load("res://audio/watch/ambience/placeholder_wind_1.wav") as AudioStream) == "",
			Tool.loop_problem(load("res://audio/watch/ambience/placeholder_wind_1.wav") as AudioStream))
	_check("loop: the game's wind is looped, its rope is not",
			Tool.is_looped(load("res://audio/watch/ambience/placeholder_wind_1.wav") as AudioStream)
			and not Tool.is_looped(load("res://audio/watch/bridge/placeholder_strain_1.wav") as AudioStream))


func _test_a_loops_loudness_and_its_loudest_window() -> void:
	# D12. A loop of 6 s at 8000 frames a second, recorded for 9 s: a tone at half level (6 dB down),
	# and at full level over seconds 2 to 5. The loop's loudness is read over its first 6 s exactly;
	# its loudest 3 s are the window that starts on second 2.
	var rate: float = 8000.0
	var middle: PackedVector2Array = _tone(9.0, rate, 0.05, 0.1, [[2.0, 5.0], [8.0, 9.0]])
	var loop: float = Tool.loop_lufs(middle, 6.0, rate)
	_check("loop: its loudness is that of its first loop alone (48000 frames), not of the whole recording",
			loop == Tool.k_weighted_lufs(middle.slice(0, 48000), rate) and loop != Tool.k_weighted_lufs(middle, rate), str(loop))
	var loudest: float = Tool.loudest_window_lufs(middle, 6.0, rate)
	_check("loop: its loudest 3 s are the window from second 2 to second 5",
			loudest == Tool.k_weighted_lufs(middle.slice(16000, 40000), rate), str(loudest))
	# A window at full level throughout is as loud as the tone itself.
	_check("loop: the loudest window is as loud as 3 s of the tone at full level", absf(loudest
			- Tool.k_weighted_lufs(_tone(3.0, rate, 0.1, 0.1, []), rate)) < 0.01, str(loudest))
	# The loop against it. Loudness is the mean power of 400 ms blocks, a tenth of a second apart: a
	# 6 s loop has 57. At full level: the 27 that start on seconds 2.0 to 4.6, and half of each of the
	# 6 that straddle an edge: 30. At a quarter of the power (6 dB down): the other 27. The mean is
	# (30 + 27 / 4) / 57 = 0.645 of the full level's power: 1.91 dB under it.
	_check("loop: the loudest window is 1.91 LU over the whole loop, within 0.05", absf(loudest - loop - 1.91) < 0.05,
			str(loudest - loop))
	# Across the seam: full level over the loop's last second and its first two. No window inside the
	# first loop is at full level throughout; the one that starts on second 5 is (seconds 5 to 8 of the
	# recording: the loop's last second, then the first two of the loop played again).
	var seam: PackedVector2Array = _tone(9.0, rate, 0.05, 0.1, [[0.0, 2.0], [5.0, 8.0]])
	var across: float = Tool.loudest_window_lufs(seam, 6.0, rate)
	_check("loop: a loud stretch across the seam is found: the window from second 5 to second 8",
			across == Tool.k_weighted_lufs(seam.slice(40000, 64000), rate), str(across))
	var best_inside: float = -INF
	for start: int in [0, 8000, 16000, 24000]:
		best_inside = maxf(best_inside, Tool.k_weighted_lufs(seam.slice(start, start + 24000), rate))
	# The best window inside the first loop is the first: 2 s at full level, then 1 s at a quarter of
	# the power. Of its 27 blocks, 17 are at full level and half of each of the 3 that straddle the
	# edge: 18.5; the other 8.5 at a quarter: (18.5 + 8.5 / 4) / 27 = 0.764 of the power, 1.17 dB under.
	_check("loop: it is 1.17 LU louder than any window that stays inside the first loop, within 0.05",
			absf(across - best_inside - 1.17) < 0.05, str(across - best_inside))
	_check("loop: this loop's loudness too is its first 6 s alone", Tool.loop_lufs(seam, 6.0, rate)
			== Tool.k_weighted_lufs(seam.slice(0, 48000), rate))
	# A window that starts on the loop's last step is looked at too, and none beyond it: full level
	# from second 5.5 on. The window from second 5 holds 2.5 s of it; one from second 6 would hold 3.
	var late: PackedVector2Array = _tone(9.0, rate, 0.05, 0.1, [[5.5, 9.0]])
	_check("loop: the last window starts on the loop's last step (second 5), not after the loop's end",
			Tool.loudest_window_lufs(late, 6.0, rate) == Tool.k_weighted_lufs(late.slice(40000, 64000), rate)
			and Tool.loudest_window_lufs(late, 6.0, rate) < Tool.k_weighted_lufs(late.slice(48000, 72000), rate))
	# A short recording is no measurement.
	_check("loop: one frame short of a loop and 3 s, neither is a number", is_nan(Tool.loop_lufs(middle.slice(0, 71999), 6.0, rate))
			and is_nan(Tool.loudest_window_lufs(middle.slice(0, 71999), 6.0, rate)))
	_check("loop: a recording of one loop and 1 s (a clip that ends) is no whole recording of a loop",
			is_nan(Tool.loop_lufs(middle.slice(0, 56000), 6.0, rate)))
	var silence: PackedVector2Array = PackedVector2Array()
	silence.resize(72000)
	_check("loop: a silent loop measures -INF, which a run refuses", Tool.loop_lufs(silence, 6.0, rate) == -INF)


# --- Story 2.8 (AC 2; D10): the town bell's toll ----------------------------------------------------

func _test_a_toll_is_one_stroke_laid_over_itself() -> void:
	# A stroke of 20 frames at 10 frames a second with a click on its first; a toll of three, 1.5 s (15
	# frames) apart: clicks on frames 0, 15 and 30, and 2 x 15 + 20 = 50 frames in all.
	var click: PackedVector2Array = PackedVector2Array()
	click.resize(20)
	click[0] = Vector2(1.0, 0.5)
	var toll: PackedVector2Array = Tool.toll_frames(click, 3, 1.5, 10.0)
	_check("toll: three strokes 1.5 s apart of a stroke 20 frames long at 10 a second are 50 frames", toll.size() == 50, str(toll.size()))
	var lit: Array[int] = []
	for i: int in toll.size():
		if toll[i] != Vector2.ZERO:
			lit.append(i)
	_check("toll: the strokes start on frames 0, 15 and 30, and nothing else sounds", lit == [0, 15, 30], str(lit))
	_check("toll: each as loud as the one stroke, ear by ear", lit.all(func(i: int) -> bool: return toll[i] == Vector2(1.0, 0.5)))
	_check("toll: the stroke it was made of is left as it was", click.size() == 20 and click[0] == Vector2(1.0, 0.5) and click[15] == Vector2.ZERO)
	# A stroke longer than the gap rings into the next ones: where strokes overlap they add. 40 frames
	# of (0.25, 0.5), three of them 15 frames apart: 1, 2, 3, 2 and 1 at a time, and 70 frames in all.
	var ring: PackedVector2Array = PackedVector2Array()
	ring.resize(40)
	ring.fill(Vector2(0.25, 0.5))
	toll = Tool.toll_frames(ring, 3, 1.5, 10.0)
	_check("toll: three strokes of 40 frames are 70", toll.size() == 70, str(toll.size()))
	var sums: Array[Array] = [[0, 15, 1.0], [15, 30, 2.0], [30, 40, 3.0], [40, 55, 2.0], [55, 70, 1.0]]
	for part: Array in sums:
		var wrong: int = 0
		for i: int in range(part[0], mini(part[1], toll.size())):
			if not toll[i].is_equal_approx(Vector2(0.25, 0.5) * (part[2] as float)):
				wrong += 1
		_check("toll: over frames %d to %d they add to %d strokes" % [part[0], (part[1] as int) - 1, part[2]], wrong == 0
				and toll.size() >= part[1], str(wrong))
	# A toll of one is the stroke; of none, and of nothing recorded, nothing.
	_check("toll: a toll of one stroke is that stroke", Tool.toll_frames(ring, 1, 1.5, 10.0) == ring)
	_check("toll: no stroke, or no recording, makes no toll", Tool.toll_frames(ring, 0, 1.5, 10.0).is_empty()
			and Tool.toll_frames(PackedVector2Array(), 3, 1.5, 10.0).is_empty())


## One stroke as a recording at `rate` frames a second: a 500 Hz tone that falls by 60 dB in 3 s, then 1 s of
## nothing: 4 s in all.
func _stroke(rate: float) -> PackedVector2Array:
	var frames: PackedVector2Array = PackedVector2Array()
	frames.resize(roundi(4.0 * rate))
	for i: int in roundi(3.0 * rate):
		var t: float = i / rate
		var sample: float = 0.1 * exp(-6.908 * t / 3.0) * sin(TAU * 500.0 * t)
		frames[i] = Vector2(sample, sample)
	return frames


func _test_the_floor_is_judged_on_the_longest_toll() -> void:
	# D10: which sound is judged on a toll, and which toll: the town bell, by its own id, on six strokes
	# 1.5 s apart (GD-23, GD-24). At 8000 frames a second: 5 x 12000 + 32000 = 92000 frames.
	var rate: float = 8000.0
	var stroke: PackedVector2Array = _stroke(rate)
	var bell: Array = [&"town_bell", "town/bell", &"Town", &"tally_chalked", NightTypes.Cue.ALWAYS]
	var toll: PackedVector2Array = Tool.longest_toll(bell, stroke, rate)
	_check("toll: the town bell is judged on the one night's longest toll: six strokes, 1.5 s apart (92000 frames)",
			toll.size() == 92000 and toll == Tool.toll_frames(stroke, 6, 1.5, rate), str(toll.size()))
	# Judged by the sound's id and not by its bus: a window of the town's (story 3.6) will play on Town.
	_check("toll: another sound on the Town bus is not judged on a toll",
			Tool.longest_toll([&"window_lit", "town/window", &"Town", &"window_lights", NightTypes.Cue.ALWAYS], stroke, rate).is_empty())
	_check("toll: nor is the wind, the rope, a cry, or a sound with no row", Tool.longest_toll(SoundCues.row(&"wind"), stroke, rate).is_empty()
			and Tool.longest_toll(SoundCues.row(&"rope_strained"), stroke, rate).is_empty()
			and Tool.longest_toll(SoundCues.row(&"cry_below"), stroke, rate).is_empty()
			and Tool.longest_toll([], stroke, rate).is_empty())
	_check("toll: the game's own row is the one that is judged", Tool.longest_toll(SoundCues.row(&"town_bell"), stroke, rate).size() == 92000)
	# Its loudest 3 s, found as the wind's are: the window slides over the whole toll, in steps of 1 s
	# (11.5 s of toll: windows that start on seconds 0 to 8).
	var loudest: float = Tool.toll_loudest_lufs(toll, rate)
	var by_hand: float = -INF
	for second: int in 9:
		by_hand = maxf(by_hand, Tool.k_weighted_lufs(toll.slice(second * 8000, second * 8000 + 24000), rate))
	_check("toll: its loudest 3 s are the loudest of the nine windows that start on seconds 0 to 8", loudest == by_hand, "%f %f" % [loudest, by_hand])
	var alone: float = Tool.k_weighted_lufs(stroke, rate)
	_check("toll: a toll of a stroke that rings is louder than the stroke alone, by 1 LU at least", loudest - alone > 1.0
			and loudest - alone < 10.0, "%f over %f" % [loudest, alone])
	# A length that does not come out even in seconds must still be a whole recording, never "no number".
	for odd_rate: float in [44100.0, 48000.0, 44056.0, 11025.0]:
		var odd: PackedVector2Array = PackedVector2Array()
		odd.resize(roundi(4.3 * odd_rate) + 1)
		odd.fill(Vector2(0.1, 0.1))
		_check("toll: %d frames at %d a second have a loudest 3 s" % [odd.size(), roundi(odd_rate)], is_finite(Tool.toll_loudest_lufs(odd, odd_rate)))
	# A toll no longer than the window holds none: no number, and the floor then fails.
	_check("toll: nothing recorded has none, nor has a toll of 2 s, and the floor fails both",
			is_nan(Tool.toll_loudest_lufs(PackedVector2Array(), rate)) and is_nan(Tool.toll_loudest_lufs(stroke.slice(0, 16000), rate))
			and not Tool.ambience_ok(Tool.ambience_margin_lu(PackedFloat64Array([-19.4]), Tool.toll_loudest_lufs(PackedVector2Array(), rate))))
	# --verify's judgement, as the wind's: 23 LU under the quietest cry passes, 22.9 fails.
	var cries: PackedFloat64Array = PackedFloat64Array([-19.4, -19.5, -19.4])
	_check("toll: with the quietest cry at -19.5, a toll at -42.5 passes (23.0 under) and one at -42.4 fails (22.9)",
			Tool.ambience_ok(snappedf(Tool.ambience_margin_lu(cries, -42.5), 0.001)) and not Tool.ambience_ok(Tool.ambience_margin_lu(cries, -42.4)))


func _test_a_quiet_clip_is_read_with_its_gain_taken_off() -> void:
	# Story 2.8: the meter leaves out every block under -70 LUFS, a gate made for silence. The bell is played
	# 27.5 dB down, where the end of a stroke's own ring is under it: read as it was recorded, the stroke
	# comes out louder than the 0 dB reading its gain was made from, though only the gain differs.
	var rate: float = 8000.0
	var stroke: PackedVector2Array = _stroke(rate)
	var played: PackedVector2Array = PackedVector2Array()
	for frame: Vector2 in stroke:
		played.append(frame * 0.0421697)  # 10 ^ (-27.5 / 20)
	var at_rest: float = Tool.measured_lufs(stroke, 3.0, rate)
	_check("quiet: a stroke that rings out, played 27.5 dB down, reads over half a LU too loud as recorded",
			Tool.measured_lufs(played, 3.0, rate) - (at_rest - 27.5) > 0.5, "%f %f" % [Tool.measured_lufs(played, 3.0, rate), at_rest])
	_check("quiet: with its gain taken off it reads what it read at 0 dB, less the 27.5", absf(Tool.lufs_at_gain(played, 3.0, rate, -27.5)
			- (at_rest - 27.5)) < 0.01, "%f %f" % [Tool.lufs_at_gain(played, 3.0, rate, -27.5), at_rest])
	_check("quiet: at 0 dB it is the plain reading", Tool.lufs_at_gain(stroke, 3.0, rate, 0.0) == at_rest)
	_check("quiet: the recording is left as it was (a toll is made of it)", played[1].is_equal_approx(stroke[1] * 0.0421697))
	# What is no measurement, or silence, is that at any gain.
	_check("quiet: a frame short, it is no measurement (NAN)", is_nan(Tool.lufs_at_gain(played.slice(0, 31999), 3.0, rate, -27.5)))
	played.fill(Vector2.ZERO)
	_check("quiet: silence is -INF", Tool.lufs_at_gain(played, 3.0, rate, -27.5) == -INF)
	# Which sounds are read so: one that is meant to lie under the cries and ends. Of the game's own, the
	# town bell alone: a cry, and a sound as loud as one, is read as it was recorded, and the wind over its loop.
	var far_down: PackedStringArray = []
	for row: Array in SoundCues.ROWS:
		var sound: StringName = row[SoundCues.SOUND]
		if SoundConstants.SOUND_LEVEL_LU.has(sound) and Tool.is_far_down(sound, sound == &"wind"):
			far_down.append(sound)
	_check("quiet: of the game's sounds the town bell, the hook and the footfall are read so", far_down == PackedStringArray(["town_bell", "hook_lands", "deck_step"]), str(far_down))
	_check("quiet: no cry is, and no clip that loops", not Tool.is_far_down(Tool.A_CRY, false) and not Tool.is_far_down(&"town_bell", true))
	# The run itself plays in real time: its own text says that it asks.
	var source: String = FileAccess.get_file_as_string("res://tools/measure_watch_loudness.gd")
	var from: int = source.find("func _run() -> void:")
	var run: String = source.substr(from, source.find("\n\n\n", from) - from)
	_check("quiet: the run reads such a sound's recording again, with the gain it was played at", from > 0
			and run.contains("if is_finite(lufs) and is_far_down(sound, is_looped(stream)):")
			and run.contains("lufs = lufs_at_gain(_last_frames, stream.get_length(), AudioServer.get_mix_rate(), gain)"))


func _test_the_run_judges_the_toll() -> void:
	# The run itself plays in real time, so no test here can make one: its own text is read. It hands
	# each sound's recording to longest_toll(), and --verify goes over one list, which the wind's loudest
	# 3 s and the toll's are both put on.
	var source: String = FileAccess.get_file_as_string("res://tools/measure_watch_loudness.gd")
	var from: int = source.find("func _run() -> void:")
	var run: String = source.substr(from, source.find("\n\n\n", from) - from)
	_check("run: it is found", from > 0 and run.contains("if verify:"))
	_check("run: it asks longest_toll() of each sound's row and its recording",
			run.contains("longest_toll(SoundCues.row(sound), _last_frames, "))
	# The recording is the one _measure() has just made: it keeps it, once, and before it reads it.
	var measure_from: int = source.find("func _measure(")
	var measure: String = source.substr(measure_from, source.find("\n\n\n", measure_from) - measure_from)
	var kept: int = measure.find("\t_last_frames = frames\n")
	_check("run: _measure() keeps the recording it reads", measure_from > 0 and kept > 0 and measure.count("_last_frames") == 1
			and kept < measure.find("measured_lufs(frames,"), "%d %d" % [measure_from, kept])
	_check("run: two loudest stretches go on the list the floor is judged over: the wind's and the toll's",
			run.count("floor_judged[clip_path] = ") == 2, str(run.count("floor_judged[clip_path] = ")))
	_check("run: --verify goes over that list, and fails by the floor", run.contains("for clip_path: String in floor_judged:")
			and run.contains("floor_holds = floor_holds and clip_ok") and run.contains("ok and all_ok and floor_holds"))
