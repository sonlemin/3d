## The lantern in the warden's hand (story 2.7 D16; UX-27, UX-29): its gray-box body, its flame and
## its light. The night makes one only when its def says the warden carries a lantern
## (NightDef.carried_lantern). A consumer (`on_tick(events, sim)`) that reads state and decides
## nothing: which cry the flame leans toward is LightRules.lean_target(), and how far the light
## reaches is LightConstants.CARRIED_REACH.
##
## Two places. The body and the flame are this node, a child of the warden's camera, as the forearm
## (HandsView): they stay at the lower right of the view, drawn over the world. The light (light())
## is a child of the warden's node, over the feet, where every rule has the lantern: it follows the
## blended place and does not nod with the view.
##
## The flame leans to the side of the view its cry is on (Sonlm, 2026-12-22, code review of story 2.7).
## The lean is eased toward the cry in the world and then turned into the view by the view's yaw, so a
## turn of the head does not swing it off its cry; looking up or down does not change it. The lantern
## hangs right of the eye, so a lean straight away from the viewer would be drawn toward the middle of
## the view: the lean is turned by the lantern's own line of sight too (sight_turn()). So left is drawn
## left and right right, all the way round, and a cry straight ahead or straight behind leans the flame
## along that line, where it looks upright. Eased in on_tick(), so a pause freezes it: how far it has
## come depends on the ticks before, unlike the cues' movements (CueViews). It does not flicker, shrink or sputter (NFR17; epic 4's oil brings the sputter). Gray
## box until epic 7: where the lantern is held and how far the flame must lean to be read are DW-6.
class_name LanternView
extends Node3D

## Where the lantern sits in the camera's space, in metres: right of centre and low, clear of the
## raised forearm and of the band the ally's caption sits in (test_lantern_view.gd projects it).
const PLACE: Vector3 = Vector3(0.40, -0.22, -0.6)
## The dark body, a box centred on PLACE.
const BODY_SIZE: Vector3 = Vector3(0.05, 0.08, 0.05)
## The flame, a box standing on the body's top; it leans about its foot.
const FLAME_SIZE: Vector3 = Vector3(0.02, 0.055, 0.02)
const BODY_COLOR: Color = Color(0.25, 0.22, 0.2)
const FLAME_COLOR: Color = Color(1.0, 0.82, 0.45)
## Drawn after the world and before the forearm (HandsView's priorities are 10 and 11).
const BODY_PRIORITY: int = 8
const FLAME_PRIORITY: int = 9
## How far the flame leans toward a cry, in degrees from upright. A gray-box value (DW-6).
const LEAN_MAX_DEG: float = 35.0
## The part of the remaining way the lean goes each tick: a cry's whole lean is there in half a second.
## A gray-box value (DW-6).
const LEAN_EASE: float = 0.15
## The light's height over the feet, in metres. A gray-box value.
const LIGHT_HEIGHT: float = 1.15
const LIGHT_COLOR: Color = Color(1.0, 0.78, 0.5)
## Gray-box look, tuned on frames: how strong the light is, and how evenly it lies inside its reach.
const LIGHT_ENERGY: float = 1.6
const LIGHT_ATTENUATION: float = 0.5

var _flame: Node3D
var _light: OmniLight3D
## The lean as it is now, in the world's x and z: as long as the share of LEAN_MAX_DEG it has.
var _lean: Vector2 = Vector2.ZERO


func _init() -> void:
	position = PLACE
	add_child(_box("Body", BODY_SIZE, Vector3.ZERO, _material(BODY_COLOR, BODY_PRIORITY)))
	_flame = Node3D.new()
	_flame.name = "Flame"
	_flame.position = Vector3(0.0, BODY_SIZE.y / 2.0, 0.0)
	_flame.add_child(_box("FlameBox", FLAME_SIZE, Vector3(0.0, FLAME_SIZE.y / 2.0, 0.0), _material(FLAME_COLOR, FLAME_PRIORITY)))
	add_child(_flame)
	_light = OmniLight3D.new()
	_light.name = "LanternLight"
	_light.position = Vector3(0.0, LIGHT_HEIGHT, 0.0)
	_light.light_color = LIGHT_COLOR
	_light.light_energy = LIGHT_ENERGY
	_light.omni_attenuation = LIGHT_ATTENUATION
	_light.omni_range = light_range()
	# No shadow: gray boxes do not need one, and a software renderer pays for it.
	_light.shadow_enabled = false


## The light, for the night to put under the warden's node.
func light() -> OmniLight3D:
	return _light


## Pure: the light's range, so that its pool on the deck ends where the rule's reach does, 4 m flat
## from the feet: the slant from LIGHT_HEIGHT up. 4.162 m. (Higher up than the light the pool is a
## little smaller: 3.73 m at the top of the far pier's wall. The rule is the deck's 4 m.)
static func light_range() -> float:
	return sqrt(LightConstants.CARRIED_REACH * LightConstants.CARRIED_REACH + LIGHT_HEIGHT * LIGHT_HEIGHT)


## A consumer of the night: one tick's ease of the flame toward the cry the sim's rule names, or back
## upright when it names none.
func on_tick(_events: Array[NightEvent], sim: NightSim) -> void:
	var wanted: Vector2 = Vector2.ZERO
	var target: DeadState = sim.dead_by_id(LightRules.lean_target(sim.dead, sim.warden.position, sim.def.carried_lantern,
			sim.cue_mode, sim.geometry))
	if target != null:
		wanted = LightRules.lean_bearing(sim.warden.position, DeadRules.sign_point_of(target, sim.geometry))
	_lean += (wanted - _lean) * LEAN_EASE
	_flame.basis = flame_basis(_lean, sim.yaw)


## Pure: how far to the right of straight ahead the lantern is seen from the eye, in radians: 33.7
## degrees at PLACE.
static func sight_turn() -> float:
	return atan2(PLACE.x, -PLACE.z)


## Pure: the flame's turn in the lantern's own space for a lean `lean` (world x and z, 1 long at the
## full LEAN_MAX_DEG) seen by a view turned to `yaw` (AD-67: 0 faces -Z, positive turns left). A lean
## straight ahead points away from the eye along the line to the lantern, not along the view.
static func flame_basis(lean: Vector2, yaw: float) -> Basis:
	if lean.is_zero_approx():
		return Basis.IDENTITY
	var seen: Vector3 = Vector3(lean.x, 0.0, lean.y).rotated(Vector3.UP, -yaw - sight_turn())
	return Basis(Vector3.UP.cross(seen).normalized(), deg_to_rad(LEAN_MAX_DEG) * lean.length())


static func _box(node_name: String, size: Vector3, center: Vector3, material: StandardMaterial3D) -> MeshInstance3D:
	var node: MeshInstance3D = SpanView.box(node_name, AABB(center - size / 2.0, size), material)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## Unshaded and never cut by a rail, drawn after the world, as the forearm's materials are.
static func _material(color: Color, priority: int) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.no_depth_test = true
	material.render_priority = priority
	return material
