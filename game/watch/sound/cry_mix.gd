## The mix of one cry (AD-6, AD-17; story 2.2 D12): pure. Given where the listener is and faces
## and where the cry comes from, it returns the cry player's volume and its slot's two filter
## values. CryAudio writes them; the engine only pans (players use ATTENUATION_DISABLED).
##
## The rear shadow is the ear test's curve, copied (IN-19; nothing of the ear test is named): a
## high shelf above 2 kHz and a small dip in volume, each growing with (1 - cos θ) / 2 of the flat
## angle θ between the facing and the line to the source: nothing ahead, half at the side, all of
## it straight behind. Left and right give the same amount: the shadow tells front from back, and
## the engine's panning tells the side.
##
## No distance term yet (story 2.3), and the wounds change nothing until epic 4.
class_name CryMix
extends RefCounted


## What CryAudio writes for one cry.
class Mix extends RefCounted:
	## The player's volume_db: the clip's measured gain plus the shadow's dip.
	var gain_db: float = 0.0
	## The slot's high shelf `gain` (the effect's own scale: see shelf_gain_for_db()).
	var shelf_gain: float = SoundConstants.SLOT_SHELF_NEUTRAL_GAIN
	## The slot's low-pass cutoff: neutral until a wound dulls it (epic 4).
	var low_pass_hz: float = SoundConstants.SLOT_LOW_PASS_NEUTRAL_HZ


## How far behind the listener a source is: 0 straight ahead, 0.5 square to either side, 1
## straight behind, from the cosine of the flat angle; height is ignored. 0 when either flat
## vector is zero: a source straight over or under the listener has no shadow.
static func rear_amount(facing: Vector3, to_source: Vector3) -> float:
	var ahead: Vector2 = Vector2(facing.x, facing.z)
	var toward: Vector2 = Vector2(to_source.x, to_source.z)
	if ahead.is_zero_approx() or toward.is_zero_approx():
		return 0.0
	return clampf((1.0 - ahead.normalized().dot(toward.normalized())) * 0.5, 0.0, 1.0)


## The AudioEffectHighShelfFilter `gain` that cuts the treble by `treble_db`. Godot's shelf
## changes the treble by 40 x log10(gain) dB (measured by the ear test: gain 0.5 gives -12 dB), so
## db_to_linear() would cut half as much as asked.
static func shelf_gain_for_db(treble_db: float) -> float:
	return pow(10.0, treble_db / 40.0)


## The mix of a cry at `source` for a listener at `listener` facing `facing`, whose clip has the
## measured gain `clip_gain_db` (loudness.json). Straight ahead it is exactly the chain the
## loudness tool measured: the clip's gain, shelf 1.0, low-pass 20500 Hz. `wounds` (AD-17: the
## sides of the head that are wounded) is passed empty by every caller until epic 4 and changes
## nothing yet.
static func mix(listener: Vector3, facing: Vector3, source: Vector3, clip_gain_db: float,
		_wounds: Array[NightTypes.Side]) -> Mix:
	var behind: float = rear_amount(facing, source - listener)
	var out: Mix = Mix.new()
	out.gain_db = clip_gain_db + SoundConstants.REAR_SHADOW_VOLUME_DB * behind
	out.shelf_gain = shelf_gain_for_db(SoundConstants.REAR_SHADOW_TREBLE_DB * behind)
	out.low_pass_hz = SoundConstants.SLOT_LOW_PASS_NEUTRAL_HZ
	return out
