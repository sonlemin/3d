## CryMix (story 2.2 AC 3, D12; story 2.3 AC 2; AD-6, AD-17, IN-19): the pure mixer of one cry. The rear shadow is
## the ear test's curve: a high shelf above 2 kHz cut by up to 10 dB and the volume by up to 2 dB
## straight behind, each times (1 - cos θ) / 2 of the flat angle θ to the source, so half of each
## square to a side (GDD Game Mechanics 1). The clip's measured gain is added. Spec values are
## written out, to 0.001; nothing is read from the constants under test. Within 2 m (flat) of the
## point straight over or under a cry, its side and its shadow fade together to none (code review
## of story 2.2, Sonlm 2026-12-03); every other case here is 5 m or more away.
##
## Story 2.3: a cry loses 0.6 dB for each metre between the listener and the cry along the span,
## up to 15 dB (GDD Game Mechanics 1; GD-56), and nothing for height or sideways offset. The cry's
## place along the span is its own input (`source_along_z`: a nest's place is in its pier, 2 m
## beyond the span's end it is counted to). The helper _mix_at() hands the listener's own z as
## that input, so every shadow and near-fade case stands at a distance term of 0.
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
	return CryMix.mix(EAR, AHEAD, source, EAR.z, gain_db, NO_WOUNDS)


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


func _test_height_and_flat_distance_do_not_change_the_shadow() -> void:
	# The shadow reads the flat angle only: a source 4 m up at 45 degrees equals one level at 45
	# degrees; so does one 2 m down, and one 25 m away. (The distance term is counted along the
	# span, from its own input: here 0 m. See _test_the_mix_adds_the_distance.)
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
		var mix: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, up, 0.0), EAR.z, -3.0, NO_WOUNDS)
		_check("mix: a source %.0f m straight %s has no shadow" % [absf(up), "over" if up > 0.0 else "under"],
				mix.gain_db == -3.0 and mix.shelf_gain == 1.0, "%f %f" % [mix.gain_db, mix.shelf_gain])
	var no_facing: CryMix.Mix = CryMix.mix(EAR, Vector3.ZERO, EAR + Vector3(0.0, 0.0, 5.0), EAR.z, -3.0, NO_WOUNDS)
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
			var mix: CryMix.Mix = CryMix.mix(EAR, facing, EAR + Vector3(0.0, up, 0.0), EAR.z, -3.0, NO_WOUNDS)
			_check("mix: a source %.1f m straight %s, facing %s: panning 0, no shadow" % [absf(up),
					"over" if up > 0.0 else "under", facing], mix.pan_strength == 0.0 and mix.gain_db == -3.0
					and mix.shelf_gain == 1.0, "%f %f %f" % [mix.pan_strength, mix.gain_db, mix.shelf_gain])
	# Walking under a shriek on its own line: no jump from one tick's step (0.06 m) to the next.
	# (Each listener's own z is handed as the cry's along: the shadow alone, at a distance term of 0.)
	var before: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, 0.06), AHEAD, EAR + Vector3(0.0, 2.4, 0.0), EAR.z + 0.06, 0.0,
			NO_WOUNDS)
	var past: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, -0.06), AHEAD, EAR + Vector3(0.0, 2.4, 0.0), EAR.z - 0.06, 0.0,
			NO_WOUNDS)
	_check("mix: a step short of the point under a shriek and a step past it differ by 0.06 dB of volume, not 2",
			_near(before.gain_db, 0.0) and _near(past.gain_db, -0.06), "%f %f" % [before.gain_db, past.gain_db])


func _test_the_listeners_place_counts() -> void:
	# The angle is to the line from the listener to the source, not to the source's own place: the
	# same source is ahead of one listener and behind another.
	var source: Vector3 = Vector3(-2.5, -2.0, -17.5)
	# With each listener's own z as the cry's along (a distance term of 0): the shadow alone.
	var before: CryMix.Mix = CryMix.mix(Vector3(-2.5, 1.6, -7.5), AHEAD, source, -7.5, 0.0, NO_WOUNDS)
	var past: CryMix.Mix = CryMix.mix(Vector3(-2.5, 1.6, -27.5), AHEAD, source, -27.5, 0.0, NO_WOUNDS)
	_check("mix: a source 10 m ahead has no shadow; walked 10 m past, it is straight behind",
			_near(before.gain_db, 0.0) and _near(before.shelf_gain, 1.0) and _near(past.gain_db, -2.0)
			and _near(past.shelf_gain, 0.5623), "%f %f" % [before.gain_db, past.gain_db])
	# And with the cry's own along (z -17.5), each is 10 m from it along the span: 6 dB less (GDD:
	# 0.6 dB per metre), the same ahead and behind, and the shelf is not moved by it.
	before = CryMix.mix(Vector3(-2.5, 1.6, -7.5), AHEAD, source, -17.5, 0.0, NO_WOUNDS)
	past = CryMix.mix(Vector3(-2.5, 1.6, -27.5), AHEAD, source, -17.5, 0.0, NO_WOUNDS)
	_check("mix: 10 m short of it -6.0 dB with no shadow; 10 m past it -8.0 dB with the full shadow",
			_near(before.gain_db, -6.0) and _near(before.shelf_gain, 1.0) and _near(past.gain_db, -8.0)
			and _near(past.shelf_gain, 0.5623), "%f %f" % [before.gain_db, past.gain_db])


func _test_wounds_are_taken_and_change_nothing_yet() -> void:
	# AD-17: the wounds are an input from now on; they stay empty until epic 4 and change nothing.
	var plain: CryMix.Mix = _mix_at(135.0, -3.0)
	var wounds: Array[NightTypes.Side] = [NightTypes.Side.LEFT]
	var angle: float = deg_to_rad(135.0)
	var wounded: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(sin(angle) * 5.0, 0.0, -cos(angle) * 5.0), EAR.z, -3.0,
			wounds)
	_check("mix: an empty wounds list is taken", plain != null and _near(plain.gain_db, -4.7071))
	_check("mix: a wound changes nothing until epic 4", wounded.gain_db == plain.gain_db
			and wounded.shelf_gain == plain.shelf_gain and wounded.low_pass_hz == plain.low_pass_hz)


# --- Story 2.3: the distance loss -----------------------------------------------------------------

func _test_distance_db() -> void:
	# GDD Game Mechanics 1; GD-56: 0.6 dB per metre along the span, up to 15 dB (so 25 m and beyond).
	# [metres along, the distance gain in dB]
	var cases: Array[Array] = [
		[0.0, 0.0],
		[5.0, -3.0],
		[12.5, -7.5],
		[25.0, -15.0],
		[30.0, -15.0],
		[4.99, -2.994],
		[5.01, -3.006],
		[24.99, -14.994],
		[25.01, -15.0],
		[1.0, -0.6],
		[60.0, -15.0],
		[1000.0, -15.0],
	]
	for case: Array in cases:
		var got: float = CryMix.distance_db(case[0])
		_check("distance: %.2f m along is %.3f dB" % [case[0], case[1]], _near(got, case[1]), str(got))
	# The function is handed an absolute distance, and guards it: a negative one reads 0 dB, never
	# a gain above the clip's own.
	for metres: float in [-0.01, -5.0, -30.0]:
		_check("distance: %.2f m (negative) reads 0 dB" % metres, CryMix.distance_db(metres) == 0.0,
				str(CryMix.distance_db(metres)))
	# Smooth: either side of a section's edge (5 m) the two differ by 0.012 dB, not by a step.
	var apart: float = CryMix.distance_db(4.99) - CryMix.distance_db(5.01)
	_check("distance: 4.99 m and 5.01 m differ by 0.012 dB (under 0.02)", apart < 0.02 and absf(apart - 0.012) < 0.0005,
			str(apart))
	# Over 0 to 60 m in steps of 0.01 m: never above 0 dB or below -15 dB; never louder with more
	# distance; and no step of 0.01 m changes it by more than 0.006 dB (no step anywhere).
	var out_of_range: int = 0
	var louder: int = 0
	var steps: int = 0
	var last: float = CryMix.distance_db(0.0)
	for i: int in range(1, 6001):
		var now: float = CryMix.distance_db(i * 0.01)
		if now > 0.0 or now < -15.0:
			out_of_range += 1
		if now > last:
			louder += 1
		if absf(now - last) > 0.006 + 0.000001:
			steps += 1
		last = now
	_check("distance: 0 to 60 m in steps of 0.01 m: never above 0 dB or below -15 dB", out_of_range == 0, str(out_of_range))
	_check("distance: never louder with more distance", louder == 0, str(louder))
	_check("distance: no step of 0.01 m changes it by more than 0.006 dB", steps == 0, str(steps))
	_check("distance: and it ends on the cap, -15 dB", last == -15.0, str(last))


func _test_the_mix_adds_the_distance() -> void:
	# Mix.gain_db is the clip's gain + the distance gain + the rear shadow's dip. A clip gain of
	# -7.4 dB, 5 m along and straight behind 5 m away: -7.4 - 3.0 - 2.0 = -12.4 dB.
	var behind: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, 5.0), EAR.z + 5.0, -7.4, NO_WOUNDS)
	_check("mix: a clip gain of -7.4 dB, 5 m along and straight behind is -12.4 dB", _near(behind.gain_db, -12.4),
			str(behind.gain_db))
	# Straight ahead there is no shadow: 5 m along is the gain less 3.0, 30 m along the gain less 15.
	var ahead: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, -5.0), EAR.z - 5.0, -7.4, NO_WOUNDS)
	_check("mix: 5 m along and straight ahead is -10.4 dB", _near(ahead.gain_db, -10.4), str(ahead.gain_db))
	var far: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, -30.0), EAR.z - 30.0, -7.4, NO_WOUNDS)
	_check("mix: 30 m along and straight ahead is -22.4 dB (the cap, 15 dB)", _near(far.gain_db, -22.4), str(far.gain_db))
	# At 0 m along and straight ahead it is exactly the chain the loudness tool measured.
	var level_with: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, -5.0), EAR.z, -7.4, NO_WOUNDS)
	_check("mix: at 0 m along and straight ahead it is exactly the clip's gain", level_with.gain_db == -7.4,
			str(level_with.gain_db))
	# The distance is the same toward the far pier and toward the town: an absolute difference.
	var toward_town: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, -5.0), EAR.z + 12.5, 0.0, NO_WOUNDS)
	var toward_pier: CryMix.Mix = CryMix.mix(EAR, AHEAD, EAR + Vector3(0.0, 0.0, -5.0), EAR.z - 12.5, 0.0, NO_WOUNDS)
	_check("mix: 12.5 m along is -7.5 dB either way along the span", _near(toward_town.gain_db, -7.5)
			and _near(toward_pier.gain_db, -7.5), "%f %f" % [toward_town.gain_db, toward_pier.gain_db])
	# The distance term is the same whatever the facing: 5 m along is 3.0 dB under 0 m along, for a
	# listener facing the cry, side on to it either way, away from it, and with no flat facing.
	var source: Vector3 = EAR + Vector3(0.0, 0.0, -5.0)
	for facing: Vector3 in [AHEAD, Vector3(1.0, 0.0, 0.0), Vector3(-1.0, 0.0, 0.0), Vector3(0.0, 0.0, 1.0),
			Vector3(0.7, 0.3, 0.7), Vector3.ZERO]:
		var at_0: CryMix.Mix = CryMix.mix(EAR, facing, source, EAR.z, -3.0, NO_WOUNDS)
		var at_5: CryMix.Mix = CryMix.mix(EAR, facing, source, EAR.z - 5.0, -3.0, NO_WOUNDS)
		_check("mix: facing %s, 5 m along is 3.0 dB under 0 m along" % facing, _near(at_5.gain_db - at_0.gain_db, -3.0),
				"%f %f" % [at_0.gain_db, at_5.gain_db])
	# And the shelf, the low-pass and the panning do not depend on the distance along: the same at
	# 0 m and at 25 m along for one place and facing (side on: half the shadow, 0.7499).
	for facing: Vector3 in [AHEAD, Vector3(1.0, 0.0, 0.0), Vector3(0.0, 0.0, 1.0)]:
		for metres: float in [0.5, 5.0]:
			var here: Vector3 = EAR + Vector3(0.0, 0.0, -metres)
			var at_0: CryMix.Mix = CryMix.mix(EAR, facing, here, EAR.z, -3.0, NO_WOUNDS)
			var at_25: CryMix.Mix = CryMix.mix(EAR, facing, here, EAR.z - 25.0, -3.0, NO_WOUNDS)
			_check("mix: facing %s, %.1f m away: the shelf, the low-pass and the panning are the same at 0 m and at 25 m along"
					% [facing, metres], at_0.shelf_gain == at_25.shelf_gain and at_0.low_pass_hz == at_25.low_pass_hz
					and at_0.pan_strength == at_25.pan_strength and _near(at_25.gain_db - at_0.gain_db, -15.0),
					"%f %f %f" % [at_25.shelf_gain, at_25.low_pass_hz, at_25.pan_strength])
	var side_on: CryMix.Mix = CryMix.mix(EAR, Vector3(1.0, 0.0, 0.0), source, EAR.z - 25.0, -3.0, NO_WOUNDS)
	_check("mix: side on and 25 m along: shelf 0.7499, 20500 Hz, full panning, -3 - 15 - 1 = -19 dB",
			_near(side_on.shelf_gain, 0.7499) and side_on.low_pass_hz == 20500.0 and side_on.pan_strength == 1.0
			and _near(side_on.gain_db, -19.0), "%f %f" % [side_on.shelf_gain, side_on.gain_db])


func _test_only_the_distance_along_the_span_counts() -> void:
	# Story 2.3 AC 2: a cry over a section and a cry under its rail, at the same distance along, are
	# equally loud: height and sideways offset do not count. A listener's eye on the centre line,
	# 10 m short of section 3's middle (z -17.5): a shriek 4 m over the deck (10.28 m away in a
	# straight line) and a whisper 2 m under the left rail (10.92 m away; 10.31 m flat).
	var ear: Vector3 = Vector3(0.0, 1.6, -7.5)
	var over: Vector3 = Vector3(0.0, 4.0, -17.5)
	var under: Vector3 = Vector3(-2.5, -2.0, -17.5)
	# With no flat facing there is no shadow: the distance term alone, -6.0 dB for each.
	var shriek: CryMix.Mix = CryMix.mix(ear, Vector3.ZERO, over, -17.5, 0.0, NO_WOUNDS)
	var whisper: CryMix.Mix = CryMix.mix(ear, Vector3.ZERO, under, -17.5, 0.0, NO_WOUNDS)
	_check("distance: 10 m along, a cry 4 m over the deck is -6.0 dB (not -6.17, the straight line)",
			_near(shriek.gain_db, -6.0), str(shriek.gain_db))
	_check("distance: 10 m along, a cry under the rail is -6.0 dB (not -6.55, the straight line, nor -6.18, the flat one)",
			_near(whisper.gain_db, -6.0), str(whisper.gain_db))
	# Facing the far pier, the whisper has its small shadow (the rail is 14.04 degrees to the left:
	# 2 dB x (1 - cos 14.04) / 2 = 0.0299 dB) and the shriek has none.
	shriek = CryMix.mix(ear, AHEAD, over, -17.5, 0.0, NO_WOUNDS)
	whisper = CryMix.mix(ear, AHEAD, under, -17.5, 0.0, NO_WOUNDS)
	_check("distance: facing the far pier, the shriek is -6.0 dB and the whisper -6.0299 dB (its small shadow)",
			_near(shriek.gain_db, -6.0) and _near(whisper.gain_db, -6.0299), "%f %f" % [shriek.gain_db, whisper.gain_db])
	# Two listeners at the same z and different x, and at different heights: the same distance term.
	for other: Vector3 in [Vector3(2.0, 1.6, -7.5), Vector3(-2.2, 1.6, -7.5), Vector3(0.0, -0.8, -7.5)]:
		for place: Vector3 in [over, under]:
			var mix: CryMix.Mix = CryMix.mix(other, Vector3.ZERO, place, -17.5, 0.0, NO_WOUNDS)
			_check("distance: a listener at %s hears a cry at %s at -6.0 dB too" % [other, place], _near(mix.gain_db, -6.0),
					str(mix.gain_db))
	# A nest is counted to its pier's end of the span, not to its place (story 2.3 D1): the far
	# pier's place is its box centre (0, 0.5, -32), 2 m beyond the span's end at z -30. A listener
	# at z -20 is 10 m along: -6.0 dB (to the place it would be 12 m, -7.2 dB).
	var nest: CryMix.Mix = CryMix.mix(Vector3(0.0, 1.6, -20.0), AHEAD, Vector3(0.0, 0.5, -32.0), -30.0, 0.0, NO_WOUNDS)
	_check("distance: a far-pier nest heard from z -20 is -6.0 dB (to the span's end), not -7.2 (to its place)",
			_near(nest.gain_db, -6.0), str(nest.gain_db))
	# The town pier's (0, -1, 2), counted to z 0: a listener at z -5 is 5 m along, -3.0 dB; it is
	# straight behind, so the full shadow too: -5.0 dB.
	nest = CryMix.mix(Vector3(0.0, 1.6, -5.0), AHEAD, Vector3(0.0, -1.0, 2.0), 0.0, 0.0, NO_WOUNDS)
	_check("distance: a town-pier nest heard from z -5 is -3.0 dB (to the span's end) and -2.0 for its shadow",
			_near(nest.gain_db, -5.0), str(nest.gain_db))


func _test_the_distance_is_not_faded_near_a_cry() -> void:
	# The near fade (within 2 m, flat, of the point over or under a cry) is the side's and the
	# shadow's. The distance term is separate: it is not multiplied by the near amount. 1 m past a
	# shriek on its own line, facing on: half the shadow (-1.0 dB) and all of 0.6 dB: -1.6 dB.
	var source: Vector3 = EAR + Vector3(0.0, 2.4, 0.0)
	var past: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, -1.0), AHEAD, source, EAR.z, 0.0, NO_WOUNDS)
	_check("mix: 1 m past a shriek: -0.6 dB of distance and half the shadow, -1.6 dB, panning 0.5", _near(past.gain_db, -1.6)
			and _near(past.pan_strength, 0.5), "%f %f" % [past.gain_db, past.pan_strength])
	# 0.5 m short of it, facing it: no shadow, a quarter of the panning, and all of 0.3 dB.
	var short: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, 0.5), AHEAD, source, EAR.z, 0.0, NO_WOUNDS)
	_check("mix: 0.5 m short of a shriek: -0.3 dB, panning 0.25", _near(short.gain_db, -0.3) and _near(short.pan_strength, 0.25),
			"%f %f" % [short.gain_db, short.pan_strength])
	# Straight under it: no distance, no shadow, no side.
	var under: CryMix.Mix = CryMix.mix(EAR, AHEAD, source, EAR.z, 0.0, NO_WOUNDS)
	_check("mix: straight under a shriek: 0 dB, panning 0", under.gain_db == 0.0 and under.pan_strength == 0.0)
	# 1 m to the side of that point, level with it along the span: half the side's shadow (-0.5 dB)
	# and no distance at all, though the cry is 1 m away.
	var beside: CryMix.Mix = CryMix.mix(EAR + Vector3(-1.0, 0.0, 0.0), AHEAD, source, EAR.z, 0.0, NO_WOUNDS)
	_check("mix: 1 m beside the point under a shriek, level with it: -0.5 dB (the shadow alone)", _near(beside.gain_db, -0.5),
			str(beside.gain_db))
	# Within the fade's 2 m the distance term is at most 1.2 dB.
	var edge: CryMix.Mix = CryMix.mix(EAR + Vector3(0.0, 0.0, 2.0), AHEAD, source, EAR.z, 0.0, NO_WOUNDS)
	_check("mix: 2 m short of a shriek, facing it: -1.2 dB, full panning", _near(edge.gain_db, -1.2) and edge.pan_strength == 1.0,
			str(edge.gain_db))
