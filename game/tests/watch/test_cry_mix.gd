## CryMix (story 2.2 AC 3; D12; AD-6, AD-17, IN-19): the pure mixer of one cry. The rear shadow is
## the ear test's curve: a high shelf above 2 kHz cut by up to 10 dB and the volume by up to 2 dB
## straight behind, each times (1 - cos θ) / 2 of the flat angle θ to the source, so half of each
## square to a side (GDD Game Mechanics 1). The clip's measured gain is added. Spec values are
## written out, to 0.001; nothing is read from the constants under test. Within 2 m (flat) of the
## point straight over or under a cry, its side and its shadow fade together to none (code review
## of story 2.2, Sonlm 2026-12-03); every other case here is 5 m or more away.
extends TestCase

const NO_WOUNDS: Array[NightTypes.Side] = []
const TOL: float = 0.001
## The listener's eye, mid section 4 (along 17.5 of 30): any place does.
const EAR: Vector3 = Vector3(0.0, 1.6, -12.5)
## Facing the far pier (-Z), level.
const AHEAD: Vector3 = Vector3(0.0, 0.0, -1.0)


func _near(a: float, b: float) -> bool:
	return absf(a - b) < TOL


## The mix of a source `metres` away at `degrees` off the facing (positive to the right), `up`
## metres above the ear, with a clip gain of `gain_db`.
func _mix_at(degrees: float, gain_db: float = 0.0, up: float = 0.0, metres: float = 5.0) -> CryMix.Mix:
	var angle: float = deg_to_rad(degrees)
	var source: Vector3 = EAR + Vector3(sin(angle) * metres, up, -cos(angle) * metres)
	return CryMix.mix(EAR, AHEAD, source, gain_db, NO_WOUNDS)


func _test_rear_amount() -> void:
	# 0 straight ahead, 0.5 square to a side, 1 straight behind: (1 - cos θ) / 2.
	var cases: Dictionary[String, Array] = {
		"straight ahead": [Vector3(0.0, 0.0, -3.0), 0.0],
		"square to the left": [Vector3(-3.0, 0.0, 0.0), 0.5],
		"square to the right": [Vector3(3.0, 0.0, 0.0), 0.5],
		"straight behind": [Vector3(0.0, 0.0, 3.0), 1.0],
		"45 degrees off": [Vector3(2.0, 0.0, -2.0), 0.146447],
		"135 degrees off": [Vector3(-2.0, 0.0, 2.0), 0.853553],
		"60 degrees off": [Vector3(sin(PI / 3.0), 0.0, -cos(PI / 3.0)), 0.25],
	}
	for label: String in cases:
		var got: float = CryMix.rear_amount(AHEAD, cases[label][0])
		_check("mix: rear amount %s is %.4f" % [label, cases[label][1]], absf(got - (cases[label][1] as float)) < 0.0001,
				str(got))
	# The facing's own length and a pitched view change nothing: only the flat direction counts.
	_check("mix: a long facing and a pitched one give the same amount",
			absf(CryMix.rear_amount(Vector3(0.0, 0.0, -9.0), Vector3(3.0, 0.0, 0.0)) - 0.5) < 0.0001
			and absf(CryMix.rear_amount(Vector3(0.0, 0.98, -0.17), Vector3(0.0, 0.0, 3.0)) - 1.0) < 0.0001)
	# A source straight over or under has no flat direction, and so no shadow; nor has a zero facing.
	_check("mix: a source straight over or under gives 0", CryMix.rear_amount(AHEAD, Vector3(0.0, 4.0, 0.0)) == 0.0
			and CryMix.rear_amount(AHEAD, Vector3(0.0, -2.0, 0.0)) == 0.0)
	_check("mix: a zero facing, or one straight up, gives 0", CryMix.rear_amount(Vector3.ZERO, Vector3(0.0, 0.0, 3.0)) == 0.0
			and CryMix.rear_amount(Vector3(0.0, 1.0, 0.0), Vector3(0.0, 0.0, 3.0)) == 0.0)


func _test_shelf_gain_for_db() -> void:
	# Godot's shelf changes the treble by 40 x log10(gain) dB (the ear test measured gain 0.5 as
	# -12 dB): db_to_linear() would cut half as much as asked.
	_check("mix: shelf_gain_for_db(-12) is 0.5012", _near(CryMix.shelf_gain_for_db(-12.0), 0.5012),
			str(CryMix.shelf_gain_for_db(-12.0)))
	_check("mix: shelf_gain_for_db(0) is 1", CryMix.shelf_gain_for_db(0.0) == 1.0)
	_check("mix: shelf_gain_for_db(-10) is 0.5623 and (-5) is 0.7499", _near(CryMix.shelf_gain_for_db(-10.0), 0.5623)
			and _near(CryMix.shelf_gain_for_db(-5.0), 0.7499))
	_check("mix: shelf_gain_for_db(-40) is 0.1", _near(CryMix.shelf_gain_for_db(-40.0), 0.1))


func _test_the_shadow() -> void:
	# GDD: up to 10 dB above 2 kHz and 2 dB overall behind, half at the side.
	# [degrees off, the volume's dip in dB, the treble's cut in dB, the shelf's gain]
	var cases: Array[Array] = [
		[0.0, 0.0, 0.0, 1.0],
		[90.0, -1.0, -5.0, 0.7499],
		[180.0, -2.0, -10.0, 0.5623],
		[45.0, -0.2929, -1.4645, 0.9192],
		[135.0, -1.7071, -8.5355, 0.6118],
	]
	for case: Array in cases:
		var mix: CryMix.Mix = _mix_at(case[0])
		_check("mix: %d degrees off: gain %.4f dB" % [case[0], case[1]], _near(mix.gain_db, case[1]), str(mix.gain_db))
		# The treble's cut, read back from the shelf: 40 x log10(gain).
		var treble_db: float = 40.0 * log(mix.shelf_gain) / log(10.0)
		_check("mix: %d degrees off: treble %.4f dB (shelf %.4f)" % [case[0], case[2], case[3]],
				_near(treble_db, case[2]) and _near(mix.shelf_gain, case[3]), "%f %f" % [treble_db, mix.shelf_gain])
		# Left and right the same: the shadow tells front from back, the engine's panning the side.
		var mirrored: CryMix.Mix = _mix_at(-(case[0] as float))
		_check("mix: %d degrees off to the left is the same" % case[0], _near(mirrored.gain_db, mix.gain_db)
				and _near(mirrored.shelf_gain, mix.shelf_gain))
		_check("mix: %d degrees off: the low-pass stays at 20500 Hz (no wound until epic 4)" % case[0],
				mix.low_pass_hz == 20500.0, str(mix.low_pass_hz))
		_check("mix: %d degrees off, 5 m away: the panning is full (1.0)" % case[0], mix.pan_strength == 1.0,
				str(mix.pan_strength))


func _test_the_clips_gain_is_added() -> void:
	# The clip's measured gain from loudness.json is added to the shadow's dip.
	_check("mix: a clip gain of -7.4 dB straight behind is -9.4 dB", _near(_mix_at(180.0, -7.4).gain_db, -9.4),
			str(_mix_at(180.0, -7.4).gain_db))
	_check("mix: a clip gain of +6.4 dB square to a side is +5.4 dB", _near(_mix_at(90.0, 6.4).gain_db, 5.4),
			str(_mix_at(90.0, 6.4).gain_db))
	_check("mix: the clip's gain does not move the shelf", _near(_mix_at(180.0, -7.4).shelf_gain, 0.5623))
	# Straight ahead is exactly the chain the loudness tool measured: the gain, shelf 1.0, 20500 Hz.
	var ahead: CryMix.Mix = _mix_at(0.0, -7.4)
	_check("mix: straight ahead is exactly the clip's gain, shelf 1.0, 20500 Hz and full panning", ahead.gain_db == -7.4
			and ahead.shelf_gain == 1.0 and ahead.low_pass_hz == 20500.0 and ahead.pan_strength == 1.0,
			"%f %f %f %f" % [ahead.gain_db, ahead.shelf_gain, ahead.low_pass_hz, ahead.pan_strength])


func _test_height_and_distance_change_nothing() -> void:
	# The flat angle only: a source 4 m up at 45 degrees equals one level at 45 degrees; so does one
	# 2 m down. No distance term in this story (story 2.3 adds it).
	var level: CryMix.Mix = _mix_at(45.0, -3.0)
	for up: float in [4.0, -2.0]:
		var raised: CryMix.Mix = _mix_at(45.0, -3.0, up)
		_check("mix: a source %.0f m up at 45 degrees equals one level at 45 degrees" % up,
				_near(raised.gain_db, level.gain_db) and _near(raised.shelf_gain, level.shelf_gain),
				"%f %f" % [raised.gain_db, raised.shelf_gain])
	var far: CryMix.Mix = _mix_at(45.0, -3.0, 0.0, 25.0)
	_check("mix: 25 m away at 45 degrees equals 5 m away", _near(far.gain_db, level.gain_db)
			and _near(far.shelf_gain, level.shelf_gain))
	# Straight over and straight under the ear: no shadow at all.
	for up: float in [4.0, -2.0]:
		var mix: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, up, 0.0), -3.0, NO_WOUNDS)
		_check("mix: a source %.0f m straight %s has no shadow" % [absf(up), "over" if up > 0.0 else "under"],
				mix.gain_db == -3.0 and mix.shelf_gain == 1.0, "%f %f" % [mix.gain_db, mix.shelf_gain])
	var no_facing: CryMix.Mix = CryMix.mix(EAR, Vector3.ZERO, EAR + Vector3(0.0, 0.0, 5.0), -3.0, NO_WOUNDS)
	_check("mix: a zero facing gives no shadow", no_facing.gain_db == -3.0 and no_facing.shelf_gain == 1.0)


func _test_near_amount() -> void:
	# Code review of story 2.2 (Sonlm, 2026-12-03): 1 at 2 m of flat distance and beyond, falling in
	# a straight line to 0 at the point straight over or under the cry. Height is not counted.
	# [to the source, the amount]
	var cases: Array[Array] = [
		[Vector3(0.0, 0.0, 0.0), 0.0],
		[Vector3(0.0, 4.0, 0.0), 0.0],
		[Vector3(0.0, -2.0, 0.0), 0.0],
		[Vector3(0.1, 2.4, 0.0), 0.05],
		[Vector3(0.0, 0.0, -0.5), 0.25],
		[Vector3(1.0, 0.0, 0.0), 0.5],
		[Vector3(-1.0, 4.0, 0.0), 0.5],
		[Vector3(0.6, -2.0, 0.8), 0.5],
		[Vector3(0.0, 0.0, 1.5), 0.75],
		[Vector3(0.0, 0.0, -2.0), 1.0],
		[Vector3(2.0, 9.0, 0.0), 1.0],
		[Vector3(0.0, 0.0, 2.1), 1.0],
		[Vector3(3.0, 0.0, -4.0), 1.0],
		[Vector3(0.0, 0.0, 30.0), 1.0],
	]
	for case: Array in cases:
		var got: float = CryMix.near_amount(case[0])
		_check("mix: near amount for a source %s away is %.2f" % [case[0], case[1]], absf(got - (case[1] as float)) < 0.0001,
				str(got))


func _test_near_a_cry_its_side_and_its_shadow_fade() -> void:
	# Within 2 m of the point over or under a cry, the shadow and the panning are both multiplied by
	# the near amount; at 2 m and beyond, nothing is changed (GDD: 10 dB and 2 dB behind).
	# [degrees off, metres of flat distance, the volume's dip, the treble's cut, the panning strength]
	var cases: Array[Array] = [
		[180.0, 2.0, -2.0, -10.0, 1.0],
		[180.0, 1.0, -1.0, -5.0, 0.5],
		[180.0, 0.5, -0.5, -2.5, 0.25],
		[180.0, 0.06, -0.06, -0.3, 0.03],
		[90.0, 1.0, -0.5, -2.5, 0.5],
		[90.0, 0.1, -0.05, -0.25, 0.05],
		[90.0, 3.0, -1.0, -5.0, 1.0],
		[0.0, 1.0, 0.0, 0.0, 0.5],
		[0.0, 0.06, 0.0, 0.0, 0.03],
	]
	for case: Array in cases:
		# A shriek's height over the ear (4 m over the deck, the ear 1.6 m up): it changes nothing.
		for up: float in [0.0, 2.4, -3.6]:
			var mix: CryMix.Mix = _mix_at(case[0], -3.0, up, case[1])
			var treble_db: float = 40.0 * log(mix.shelf_gain) / log(10.0)
			_check("mix: %d degrees off, %.2f m away, %.1f m up: gain -3 %+.2f dB, treble %+.2f dB, panning %.2f"
					% [case[0], case[1], up, case[2], case[3], case[4]], _near(mix.gain_db, -3.0 + (case[2] as float))
					and _near(treble_db, case[3]) and _near(mix.pan_strength, case[4]),
					"%f %f %f" % [mix.gain_db, treble_db, mix.pan_strength])
	# Straight over and straight under: no side and no shadow at all, whatever way the listener faces.
	for facing: Vector3 in [AHEAD, Vector3(0.0, 0.0, 1.0), Vector3(1.0, 0.0, 0.0)]:
		for up: float in [2.4, -3.6]:
			var mix: CryMix.Mix = CryMix.mix(EAR, facing, EAR + Vector3(0.0, up, 0.0), -3.0, NO_WOUNDS)
			_check("mix: a source %.1f m straight %s, facing %s: panning 0, no shadow" % [absf(up),
					"over" if up > 0.0 else "under", facing], mix.pan_strength == 0.0 and mix.gain_db == -3.0
					and mix.shelf_gain == 1.0, "%f %f %f" % [mix.pan_strength, mix.gain_db, mix.shelf_gain])
	# Walking under a shriek on its own line: no jump from one tick's step (0.06 m) to the next.
	var before: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, 0.06), AHEAD, EAR + Vector3(0.0, 2.4, 0.0), 0.0, NO_WOUNDS)
	var past: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, -0.06), AHEAD, EAR + Vector3(0.0, 2.4, 0.0), 0.0, NO_WOUNDS)
	_check("mix: a step short of the point under a shriek and a step past it differ by 0.06 dB of volume, not 2",
			_near(before.gain_db, 0.0) and _near(past.gain_db, -0.06), "%f %f" % [before.gain_db, past.gain_db])


func _test_the_listeners_place_counts() -> void:
	# The angle is to the line from the listener to the source, not to the source's own place: the
	# same source is ahead of one listener and behind another.
	var source: Vector3 = Vector3(-2.5, -2.0, -17.5)
	var before: CryMix.Mix = CryMix.mix(Vector3(-2.5, 1.6, -7.5), AHEAD, source, 0.0, NO_WOUNDS)
	var past: CryMix.Mix = CryMix.mix(Vector3(-2.5, 1.6, -27.5), AHEAD, source, 0.0, NO_WOUNDS)
	_check("mix: a source 10 m ahead has no shadow; walked 10 m past, it is straight behind",
			_near(before.gain_db, 0.0) and _near(before.shelf_gain, 1.0) and _near(past.gain_db, -2.0)
			and _near(past.shelf_gain, 0.5623), "%f %f" % [before.gain_db, past.gain_db])


func _test_wounds_are_taken_and_change_nothing_yet() -> void:
	# AD-17: the wounds are an input from now on; they stay empty until epic 4 and change nothing.
	var plain: CryMix.Mix = _mix_at(135.0, -3.0)
	var wounds: Array[NightTypes.Side] = [NightTypes.Side.LEFT]
	var angle: float = deg_to_rad(135.0)
	var wounded: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(sin(angle) * 5.0, 0.0, -cos(angle) * 5.0), -3.0, wounds)
	_check("mix: an empty wounds list is taken", plain != null and _near(plain.gain_db, -4.7071))
	_check("mix: a wound changes nothing until epic 4", wounded.gain_db == plain.gain_db
			and wounded.shelf_gain == plain.shelf_gain and wounded.low_pass_hz == plain.low_pass_hz)
