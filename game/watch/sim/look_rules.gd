## What the warden looks at (AD-15, AD-47): maths on SpanGeometry's boxes, no physics and no ray
## (AD-52). The view line runs from the eye along the view for HandConstants.REACH; the nearest
## shape it meets wins. Decks (planked or not) and standing rails' grab boxes (story 1.4 D1) are
## targets; the landing and the far pier only block. A fallen section (story 1.5) has no deck and no
## rails: it is neither a target nor a blocker. Pure: it emits nothing.
##
## Since story 2.6 it also says whether the warden faces a place (faces(), GD-74): the one home of
## the facing rule, for the ally's call from wave 4, the lesson, the round and the log.
class_name LookRules
extends RefCounted

## Float slack on "within 45 degrees": the cosines of a view and a place built at exactly that angle
## differ in their last digit, and GD-74's "within" counts the angle itself. Not a rule number:
## 0.00001 of a cosine is under a thousandth of a degree.
const FACING_SLACK: float = 0.00001


## Pure: the target of the view from `eye` (world, metres) at `yaw` and `pitch` (radians, AD-67:
## yaw 0 faces -Z and positive turns left; pitch positive up), on `span`'s state.
static func target(eye: Vector3, yaw: float, pitch: float, geometry: SpanGeometry, span: SpanState) -> LookTarget:
	var to: Vector3 = eye + view_direction(yaw, pitch) * HandConstants.REACH
	var best: LookTarget = LookTarget.none()
	var nearest: float = INF
	# The far pier hides nothing from anywhere the warden can stand today (every target lies on
	# the town side of it); it blocks for a view line that crosses it, as test_look.gd builds one.
	for blocker: AABB in [geometry.landing_box(), geometry.far_pier_box()]:
		nearest = minf(nearest, _hit(blocker, eye, to))
	for n: int in range(1, span.section_count() + 1):
		if span.fallen(n):
			continue
		var at: float = _hit(geometry.deck_box(n), eye, to)
		if at < nearest:
			nearest = at
			best = LookTarget.deck(n, at)
		for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
			if not span.rail_standing(n, side):
				continue
			at = _hit(geometry.rail_grab_box(n, side), eye, to)
			if at < nearest:
				nearest = at
				best = LookTarget.rail(n, side, at)
	return best


## Pure: the unit view direction for `yaw` and `pitch` (AD-67).
static func view_direction(yaw: float, pitch: float) -> Vector3:
	return Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))


## Pure: whether a warden whose feet are at `feet`, with the view turned to `yaw`, faces `point`
## (GD-74, settled 2026-11-28; story 2.6 D4). Measured flat, by turning only: of the feet and the
## point only x and z are read, and the pitch is not asked for. Within
## WardenConstants.FACING_NEAR metres flat of the point is facing whatever the view (a place
## straight over or under the feet has no flat direction). Otherwise the point lies within
## WardenConstants.FACING_WITHIN_DEG of the flat view (`(-sin yaw, -cos yaw)` in x and z, as
## view_direction() has it), the angle itself included: cosines are compared, no angle is built.
## For a warning the point is the flat place of its cry (SpanGeometry.cry_place()).
static func faces(feet: Vector3, yaw: float, point: Vector3) -> bool:
	var to_x: float = point.x - feet.x
	var to_z: float = point.z - feet.z
	var distance: float = sqrt(to_x * to_x + to_z * to_z)
	if distance < WardenConstants.FACING_NEAR:
		return true
	var along_view: float = -sin(yaw) * to_x - cos(yaw) * to_z
	return along_view >= (cos(deg_to_rad(WardenConstants.FACING_WITHIN_DEG)) - FACING_SLACK) * distance


## The distance from `from` to where the segment first meets `box`, or INF when it misses.
## AABB.intersects_segment returns `from` itself when `from` is inside.
static func _hit(box: AABB, from: Vector3, to: Vector3) -> float:
	var point: Variant = box.intersects_segment(from, to)
	if point is Vector3:
		return from.distance_to(point as Vector3)
	return INF
