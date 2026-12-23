## What is lit, and where the carried flame leans (AD-16, AD-35; R3; story 2.7 D5, D11). Everything
## here is worked out when asked and never stored, from the places the sim holds: nothing drawn is
## read, and the drawn lights are sized to end where these rules end (LanternView, LandingView).
##
## Lit is measured flat: only x and z are read, so a cry's cue is asked about at the point on the
## span at or under it (SpanGeometry.cue_point()). The lantern's place is the warden's feet, also
## while they climb, edge or cross: the lantern stays in hand (GDD Game Mechanics 6).
##
## Pure and static: each function takes the pieces it reads (AD-67).
class_name LightRules
extends RefCounted

## Float slack on "within 4 m", in metres: a place's x and z are single-precision numbers, so a point
## built exactly 4 m away on a slant measures a few ten-millionths more or less, and the rule counts
## the 4 m itself. A tenth of a millimetre; not a rule number (as LookRules.FACING_SLACK).
const REACH_SLACK: float = 0.0001
## Closer than this, flat, a cry has no direction from the lantern, in metres: it is straight over or
## under it, and the flame stands straight. Here and not in LightConstants because it tunes nothing: it
## keeps a direction from being asked of two places that are one. DW-62 owes the GDD the sentence.
const NO_BEARING_UNDER: float = 0.01


## Pure: whether `point` lies in the light of the lantern carried at `feet`: 4 m flat or less
## (LightConstants.CARRIED_REACH). With no lantern `carried` is false and nothing is.
static func in_carried_light(point: Vector3, feet: Vector3, carried: bool) -> bool:
	if not carried:
		return false
	var reach: float = LightConstants.CARRIED_REACH + REACH_SLACK
	return _flat_squared(feet, point) <= reach * reach


## Pure: whether `point` lies in the light of the town gate's lamp, which cannot be moved or shuttered
## (GDD Game Mechanics 2 and 6): from the far edge of the span's last section to the landing's town
## edge, both counted. Only z is read: the gate lights the bridge from rail to rail, and none of the dead's
## signs lies beside it. The tally board and the ally do (story 2.8): nobody asks this rule about them, and
## that the drawn light reaches them is LandingView's to hold (its test).
static func in_gate_light(point: Vector3, geometry: SpanGeometry) -> bool:
	return point.z >= geometry.world_z(geometry.section_start(geometry.last_section())) \
			and point.z <= geometry.landing_box().end.z


## Pure: whether `point` is lit at all: by the carried lantern or by the gate.
static func lit(point: Vector3, feet: Vector3, carried: bool, geometry: SpanGeometry) -> bool:
	return in_carried_light(point, feet, carried) or in_gate_light(point, geometry)


## Pure: the id of the one of the dead the carried flame leans toward, 0 for none (D11). The lean
## points at a cry, so it follows the table of CueRules.show(): one of the dead counts while its
## warning runs, its cue point is in the lantern's own light (the gate's does not count) and the
## table would show its cue where light falls. In the cue mode Everywhere its point may be anywhere.
## The nearest to the feet wins, flat; of two equally near, the one with the lower id. Which way the
## flame then points is asked at the sign's own place (DeadRules.sign_point_of()).
static func lean_target(dead: Array[DeadState], feet: Vector3, carried: bool, cue_mode: NightTypes.CueMode,
		geometry: SpanGeometry) -> int:
	if not carried:
		return 0
	var best: int = 0
	var nearest: float = INF
	for one: DeadState in dead:
		# Ask the phase: a later phase (epic 3) must not inherit a warning's cue (DW-79).
		if one.phase != DeadState.Phase.WARNING:
			continue
		var row: Array = SoundCues.row(DeadRules.cry_sound(one.kind))
		if not CueRules.is_shown(row[SoundCues.CUE_CLASS], true, cue_mode, one.lesson_cue):
			continue
		var point: Vector3 = DeadRules.cue_point_of(one, geometry)
		if cue_mode != NightTypes.CueMode.EVERYWHERE and not in_carried_light(point, feet, carried):
			continue
		var off: float = _flat_squared(feet, point)
		if off < nearest or (off == nearest and one.id < best):
			nearest = off
			best = one.id
	return best


## Pure: the flat direction from `feet` to `point`, one long, as (x, z) in the world. Zero when they
## are under NO_BEARING_UNDER apart: the flame then stands straight.
static func lean_bearing(feet: Vector3, point: Vector3) -> Vector2:
	var to: Vector2 = Vector2(point.x - feet.x, point.z - feet.z)
	if to.length() < NO_BEARING_UNDER:
		return Vector2.ZERO
	return to.normalized()


## The squared flat distance between two places, in square metres: x and z only.
static func _flat_squared(from: Vector3, to: Vector3) -> float:
	var x: float = to.x - from.x
	var z: float = to.z - from.z
	return x * x + z * z
