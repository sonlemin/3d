## The mix of one cry (AD-6, AD-17; story 2.2 D12; story 2.3 D2): pure. Given where the listener
## is and faces, where the cry comes from and where it is along the span, it returns the cry
## player's volume and its slot's two filter values. CryAudio writes them; the engine only pans
## (players use ATTENUATION_DISABLED).
##
## The distance loss (GD-56; GDD Game Mechanics 1) is a rule of the game, not the engine's: a cry
## loses SoundConstants.DISTANCE_LOSS_DB_PER_METRE for each metre between the listener and the cry
## along the span, down to DISTANCE_LOSS_MAX_DB. Only the distance along the span counts: height
## and sideways offset do not, so a cry over a section and one under its rail are equally loud. It
## is counted to the cry's place along the span, which is its own input: a nest's place is inside
## its pier, beyond the span's end, and its distance is counted to that end (story 2.3 D1).
##
## The rear shadow is the ear test's curve, copied (IN-19; nothing of the ear test is named): a
## high shelf above 2 kHz and a small dip in volume, each growing with (1 - cos θ) / 2 of the flat
## angle θ between the facing and the line to the source: nothing ahead, half at the side, all of
## it straight behind. Left and right give the same amount: the shadow tells front from back, and
## the engine's panning tells the side.
##
## Near the point straight over or under a cry there is no flat direction to speak of: within
## SoundConstants.CRY_NEAR_FADE of it (flat), the side and the shadow fade together to none (code
## review of story 2.2, Sonlm 2026-12-03). Beyond that distance the mix is exactly the curve above.
## The distance loss is not part of that fade: it does not depend on the facing or on the flat
## direction, and the shadow, the shelf and the panning do not depend on the distance along.
##
## The wounds change nothing until epic 4.
class_name CryMix
extends RefCounted


## What CryAudio writes for one cry.
class Mix extends RefCounted:
	## The player's volume_db: the clip's measured gain, plus the distance loss, plus the shadow's dip.
	var gain_db: float = 0.0
	## The slot's high shelf `gain` (the effect's own scale: see shelf_gain_for_db()).
	var shelf_gain: float = SoundConstants.SLOT_SHELF_NEUTRAL_GAIN
	## The slot's low-pass cutoff: neutral until a wound dulls it (epic 4).
	var low_pass_hz: float = SoundConstants.SLOT_LOW_PASS_NEUTRAL_HZ
	## The player's `panning_strength`: full, and narrowed near the point straight over or under
	## the cry (near_amount()).
	var pan_strength: float = SoundConstants.CRY_PLAYER_PANNING_STRENGTH


## How far behind the listener a source is: 0 straight ahead, 0.5 square to either side, 1
## straight behind, from the cosine of the flat angle; height is ignored. 0 when either flat
## vector is zero: a source straight over or under the listener has no shadow.
static func rear_amount(facing: Vector3, to_source: Vector3) -> float:
	var ahead: Vector2 = Vector2(facing.x, facing.z)
	var toward: Vector2 = Vector2(to_source.x, to_source.z)
	if ahead.is_zero_approx() or toward.is_zero_approx():
		return 0.0
	return clampf((1.0 - ahead.normalized().dot(toward.normalized())) * 0.5, 0.0, 1.0)


## How much of its direction a cry keeps for a listener `to_source` away from it: 1 at
## SoundConstants.CRY_NEAR_FADE of flat distance and beyond, falling in a straight line to 0 at the
## point straight over or under it. Height is ignored: the engine pans by the flat direction, and
## that direction turns right round within a step there. Both the side (the player's panning) and
## the rear shadow are multiplied by it.
static func near_amount(to_source: Vector3) -> float:
	return clampf(Vector2(to_source.x, to_source.z).length() / SoundConstants.CRY_NEAR_FADE, 0.0, 1.0)


## The AudioEffectHighShelfFilter `gain` that cuts the treble by `treble_db`. Godot's shelf
## changes the treble by 40 x log10(gain) dB (measured by the ear test: gain 0.5 gives -12 dB), so
## db_to_linear() would cut half as much as asked.
static func shelf_gain_for_db(treble_db: float) -> float:
	return pow(10.0, treble_db / 40.0)


## The distance loss of a sound `along_m` metres from the listener along the span, in dB (GD-56;
## story 2.3 D2): 0 at no distance, falling in a straight line (no step at a section's edge), and
## never under SoundConstants.DISTANCE_LOSS_MAX_DB. It is handed an absolute distance; a negative
## one reads as none, so the answer is never a gain. A function of its own, not folded into mix():
## a warning's other sounds follow the same rule (the straining rope, story 2.4).
static func distance_db(along_m: float) -> float:
	return maxf(SoundConstants.DISTANCE_LOSS_DB_PER_METRE * maxf(along_m, 0.0), SoundConstants.DISTANCE_LOSS_MAX_DB)


## The mix of a cry at `source` for a listener at `listener` facing `facing`, whose clip has the
## measured gain `clip_gain_db` (loudness.json). `source` is where the engine pans from and what
## the rear shadow and the near fade read; `source_along_z` is the world z of the cry's place
## along the span (SpanGeometry.world_z() of its cry_along()), which the distance loss is counted
## to: the distance is how far the listener's z is from it, and nothing else of either place.
## Straight ahead and level with the cry along the span (0 m), it is exactly the chain the
## loudness tool measured: the clip's gain, shelf 1.0, low-pass 20500 Hz, full panning. Within
## CRY_NEAR_FADE of the point over or under the cry, the shadow and the panning are both
## multiplied by near_amount(); the distance loss is not. `wounds` (AD-17: the sides of the head
## that are wounded) is passed empty by every caller until epic 4 and changes nothing yet.
static func mix(listener: Vector3, facing: Vector3, source: Vector3, source_along_z: float, clip_gain_db: float,
		_wounds: Array[NightTypes.Side]) -> Mix:
	var near: float = near_amount(source - listener)
	var behind: float = rear_amount(facing, source - listener) * near
	var out: Mix = Mix.new()
	out.gain_db = clip_gain_db + distance_db(absf(listener.z - source_along_z)) + SoundConstants.REAR_SHADOW_VOLUME_DB * behind
	out.shelf_gain = shelf_gain_for_db(SoundConstants.REAR_SHADOW_TREBLE_DB * behind)
	out.low_pass_hz = SoundConstants.SLOT_LOW_PASS_NEUTRAL_HZ
	out.pan_strength = SoundConstants.CRY_PLAYER_PANNING_STRENGTH * near
	return out
