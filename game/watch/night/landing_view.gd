## The town's landing as the night draws it (AD-62; story 2.7 D17): the plain gate at its town edge,
## the gate's lamp and the lamp's light. Gray boxes until epic 7, every shape and place asked of
## SpanGeometry. The night look only: the plan look draws no landing, so nothing of this is under
## SpanView. Nothing on it changes, so it is no consumer yet; story 2.8 brings the tally board.
##
## The light is drawn to end where the rule ends: LightRules.in_gate_light() says what is lit, and no
## rule reads this node.
class_name LandingView
extends Node3D

## Gray box until epic 7: the gate's stone, lighter than the piers so its shape reads by its lamp.
const STONE_COLOR: Color = Color(0.3, 0.3, 0.3)
## Gray box: the lamp's cube, across; it stands on the lamp's place and is drawn unshaded.
const LAMP_SIZE: float = 0.2
## Gray-box look, tuned on frames: how strong the lamp's light is.
const LIGHT_ENERGY: float = 4.0


func _init(geometry: SpanGeometry) -> void:
	var stone: StandardMaterial3D = StandardMaterial3D.new()
	stone.albedo_color = STONE_COLOR
	var posts: Array[AABB] = geometry.gate_post_boxes()
	add_child(SpanView.box("GatePostL", posts[0], stone))
	add_child(SpanView.box("GatePostR", posts[1], stone))
	add_child(SpanView.box("GateBeam", geometry.gate_beam_box(), stone))
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.albedo_color = LanternView.FLAME_COLOR
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var place: Vector3 = geometry.gate_lamp_place()
	add_child(SpanView.box("GateLamp", AABB(place - Vector3(LAMP_SIZE / 2.0, 0.0, LAMP_SIZE / 2.0), Vector3.ONE * LAMP_SIZE), glow))
	var light: OmniLight3D = OmniLight3D.new()
	light.name = "GateLight"
	light.position = place
	light.light_color = LanternView.LIGHT_COLOR
	light.light_energy = LIGHT_ENERGY
	light.omni_range = light_range(geometry)
	# No shadow: gray boxes do not need one, and a software renderer pays for it.
	light.shadow_enabled = false
	add_child(light)


## Pure: how far the lamp's light reaches: from the lamp to the deck's middle at the far edge of the
## last section, which is where LightRules.in_gate_light() ends. 8.60 m on the one-night span.
static func light_range(geometry: SpanGeometry) -> float:
	var edge: Vector3 = Vector3(0.0, 0.0, geometry.world_z(geometry.section_start(geometry.last_section())))
	return geometry.gate_lamp_place().distance_to(edge)
