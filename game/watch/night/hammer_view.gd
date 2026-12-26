## The hammer in the warden's left hand, in gray boxes (story 3.0; story 4.1 brings both hands). A child of the camera and
## a consumer of the night that reads state and decides nothing (UX-2): low at rest; raised when a blow would start now;
## swung by a strike, down on the tick the blow lands; tapping while planks or a trapdoor are worked on; out of sight
## behind the raised forearm and while the warden hangs or edges.
class_name HammerView
extends Node3D

## Where it is held in the camera's space, mirrored to the lantern's place on the right.
const REST: Vector3 = Vector3(-0.40, -0.44, -0.6)
const READY: Vector3 = Vector3(-0.30, -0.26, -0.6)
const HANDLE_SIZE: Vector3 = Vector3(0.028, 0.30, 0.028)
const HEAD_SIZE: Vector3 = Vector3(0.06, 0.06, 0.15)
const HANDLE_COLOR: Color = Color(0.5, 0.4, 0.28)
const HEAD_COLOR: Color = Color(0.42, 0.43, 0.46)
## Drawn after the world and before the forearm, as the lantern is.
const PRIORITY: int = 8
## The turn about the wrist in radians: at rest, drawn back, and at the end of a blow.
const TURN_REST: float = -0.25
const TURN_BACK: float = 0.7
const TURN_DOWN: float = -1.5
## The share of a strike spent drawing back.
const BACK_SHARE: float = 0.45
## The part of the way it goes each tick when no blow runs, and the ticks of one tap while a hold runs.
const EASE: float = 0.2
const TAP_TICKS: int = 24


func _init() -> void:
	position = REST
	rotation.x = TURN_REST
	add_child(_box("Handle", HANDLE_SIZE, Vector3(0.0, HANDLE_SIZE.y / 2.0, 0.0), HANDLE_COLOR))
	add_child(_box("Head", HEAD_SIZE, Vector3(0.0, HANDLE_SIZE.y, 0.0), HEAD_COLOR))


func on_tick(_events: Array[NightEvent], sim: NightSim) -> void:
	var hands: HandsState = sim.hands
	visible = WardenRules.walking(sim) and not hands.forearm_raised
	if hands.action == NightTypes.HandAction.STRIKE_PIN:
		position = position.lerp(READY, EASE)
		rotation.x = strike_turn(HoldRules.progress(hands))
		return
	var raised: bool = is_ready(sim)
	var turn: float = TURN_REST
	if hands.action == NightTypes.HandAction.STRIP_PLANK or hands.action == NightTypes.HandAction.RELAY_PLANK \
			or hands.action == NightTypes.HandAction.BUILD_TRAPDOOR:
		raised = true
		turn = lerpf(TURN_REST, TURN_DOWN, absf(sin(PI * hands.ticks_left / TAP_TICKS)))
	position = position.lerp(READY if raised else REST, EASE)
	rotation.x = lerpf(rotation.x, turn, EASE)


## Pure: whether a hammer blow on a pin would start now.
static func is_ready(sim: NightSim) -> bool:
	return sim.look.kind == LookTarget.Kind.PIN and HandRules.check(NightTypes.HandAction.STRIKE_PIN, sim.look, sim.def,
			sim.span, sim.dead) == NightTypes.Reason.NONE


## Pure: the hammer's turn `share` (0 to 1) of the way through a strike: back, then down.
static func strike_turn(share: float) -> float:
	if share < BACK_SHARE:
		return lerpf(TURN_REST, TURN_BACK, share / BACK_SHARE)
	var down: float = (share - BACK_SHARE) / (1.0 - BACK_SHARE)
	return lerpf(TURN_BACK, TURN_DOWN, down * down)


static func _box(node_name: String, size: Vector3, middle: Vector3, color: Color) -> MeshInstance3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.no_depth_test = true
	material.render_priority = PRIORITY
	var node: MeshInstance3D = SpanView.box(node_name, AABB(middle - size / 2.0, size), material)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node
