## How the night is lit (story 2.7 AC 1; D1, D16, D17): dim, with the lantern in the warden's hand and
## the lamp of the town's gate as its only lights, each drawn to end where its rule ends. Whether the
## dark is right on a screen is M13 and M14: nothing here looks at a picture.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")

var _port: SubViewport


func _before_all() -> void:
	FakeSounds.clear()
	EngineGlobals.apply()
	InputActions.register()


func _after_all() -> void:
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeSounds.clear()


## A night screen on `def` in a SubViewport, fed one tick.
func _open(def: NightDef) -> Node:
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null, FakeSounds.good())
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node = NightScene.instantiate()
	night.call(&"setup", session, def, 1)
	_port.add_child(night)
	night.call(&"_physics_process", 1.0 / 60.0)
	return night


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


func _test_the_scene_is_dim() -> void:
	# D1 (Sonlm, 2026-12-22): no directional light, an ambient light of 0.06, a black sky.
	var scene: Node = NightScene.instantiate()
	_check("dim: the scene has no light of its own", scene.find_children("*", "Light3D", true, false).is_empty())
	var worlds: Array[Node] = scene.find_children("*", "WorldEnvironment", true, false)
	var environment: Environment = (worlds[0] as WorldEnvironment).environment if worlds.size() == 1 else null
	_check("dim: it has one environment", environment != null)
	if environment != null:
		_check("dim: the ambient light's energy is 0.06, from its own colour (0.6, 0.6, 0.65)",
				is_equal_approx(environment.ambient_light_energy, 0.06) and environment.ambient_light_source == Environment.AMBIENT_SOURCE_COLOR
				and environment.ambient_light_color.is_equal_approx(Color(0.6, 0.6, 0.65)), str(environment.ambient_light_energy))
		_check("dim: the sky is black", environment.background_mode == Environment.BG_COLOR
				and environment.background_color.is_equal_approx(Color(0.0, 0.0, 0.0)), str(environment.background_color))
	scene.free()


func _test_a_nights_two_lights() -> void:
	var def: NightDef = _def_with(StartState.new())
	def.carried_lantern = true
	var night: Node = _open(def)
	var lights: Array[Node] = night.find_children("*", "Light3D", true, false)
	_check("lights: a night with the lantern has exactly two", lights.size() == 2, str(lights))
	var lantern: OmniLight3D = night.get_node_or_null("Warden/LanternLight") as OmniLight3D
	var gate: OmniLight3D = night.get_node_or_null("LandingView/GateLight") as OmniLight3D
	_check("lights: one under the warden's node, one in the landing's view", lantern != null and gate != null)
	if lantern == null or gate == null:
		_close()
		return
	# The lantern: 1.15 m over the feet; sqrt(4 x 4 + 1.15 x 1.15) = 4.162, so its pool ends 4 m off on
	# the deck.
	_check("lights: the lantern's is 1.15 m over the feet and reaches 4.162 m, the slant to 4 m on the deck",
			lantern.position.is_equal_approx(Vector3(0.0, 1.15, 0.0)) and absf(lantern.omni_range - 4.162) < 0.001, str(lantern.omni_range))
	# The gate's: from (0, 2.9, 3.1) to the deck at z -5: sqrt(2.9 x 2.9 + 8.1 x 8.1) = 8.603.
	_check("lights: the gate's hangs at (0, 2.9, 3.1) and reaches 8.60 m, the slant to section 6's far edge",
			gate.position.is_equal_approx(Vector3(0.0, 2.9, 3.1)) and absf(gate.omni_range - 8.603) < 0.001, str(gate.omni_range))
	_check("lights: neither casts a shadow", not lantern.shadow_enabled and not gate.shadow_enabled)
	_check("lights: energies 1.6 and 4.0, one warm colour, the lantern's falling off at 0.5", is_equal_approx(lantern.light_energy, 1.6)
			and is_equal_approx(gate.light_energy, 4.0) and lantern.light_color.is_equal_approx(Color(1.0, 0.78, 0.5))
			and gate.light_color == lantern.light_color and is_equal_approx(lantern.omni_attenuation, 0.5) and is_equal_approx(gate.omni_attenuation, 1.0))
	_check("lights: none is under the span view, which planning draws too",
			night.get_node("SpanView").find_children("*", "Light3D", true, false).is_empty())
	_check("lights: the lantern's view is handed out", night.call(&"lantern_view") is LanternView)
	_close()


func _test_a_night_with_no_lantern() -> void:
	var night: Node = _open(_def_with(StartState.new()))
	var lights: Array[Node] = night.find_children("*", "Light3D", true, false)
	_check("no lantern: the gate's is the only light", lights.size() == 1 and lights[0].name == &"GateLight", str(lights))
	_check("no lantern: nothing is held, and lantern_view() is null", night.call(&"lantern_view") == null
			and night.get_node_or_null("Warden/Camera3D/Lantern") == null)
	_close()
	var bare: Node = NightScene.instantiate()
	_check("no lantern: before setup() there is no lantern and no cue view", bare.call(&"lantern_view") == null and bare.call(&"cue_views") == null)
	bare.free()


func _test_nothing_changes_its_brightness() -> void:
	# AC 5, NFR17: over the whole of one warning of each kind, In the light and Everywhere, every piece the
	# cue views, the lantern and the gate draw keeps the one plain colour it was first drawn with, and the
	# two lights their strength. No shader, no glow, no second pass, no particles: what a number read off a
	# material could not show. What a person makes of it is M8.
	for mode: NightTypes.CueMode in [NightTypes.CueMode.IN_THE_LIGHT, NightTypes.CueMode.EVERYWHERE]:
		var start: StartState = StartState.new()
		start.warden_along = 15.0
		# Section 3's rails and deck, in the lantern's light, and the town pier, in the gate's: over by tick
		# 540, but for the nest, which sounds on.
		start.warnings = [WarningStart.diver(3, 0), WarningStart.grappler(3, NightTypes.Side.LEFT, 90), WarningStart.returner(3, NightTypes.Side.RIGHT, 180),
				WarningStart.nest(NightTypes.Pier.TOWN, 270)]
		var def: NightDef = _def_with(start)
		def.carried_lantern = true
		var night: Node = _open(def)
		night.call(&"command", NightCommand.set_option(NightTypes.Option.CUE_MODE, mode))
		var views: Array[Node] = [night.call(&"cue_views") as Node, night.call(&"lantern_view") as Node, night.get_node("LandingView")]
		var first_look: Dictionary[int, Array] = {}
		var wrong: PackedStringArray = []
		var most: int = 0
		var lights: Array = []
		for tick: int in range(1, 560):
			night.call(&"_physics_process", 1.0 / 60.0)
			var pieces: int = 0
			for view: Node in views:
				for node: Node in view.find_children("*", "VisualInstance3D", true, false):
					if node is Light3D:
						continue
					pieces += 1
					var look: Array = _look_of(node)
					if look.is_empty():
						wrong.append("tick %d: %s is not one plain colour" % [tick, node.name])
					elif first_look.get_or_add(node.get_instance_id(), look) != look:
						wrong.append("tick %d: %s changed to %s" % [tick, node.name, look])
			most = maxi(most, pieces)
			var now: Array = []
			for node: Node in night.find_children("*", "Light3D", true, false):
				var light: Light3D = node as Light3D
				now.append([light.name, light.light_energy, light.light_color, (light as OmniLight3D).omni_range, light.visible])
			if lights.is_empty():
				lights = now
			elif now != lights:
				wrong.append("tick %d: the lights are %s" % [tick, now])
			if wrong.size() >= 5:
				break
		_check("steady: %s: over 560 ticks no piece and no light changes its colour or strength" % NightTypes.CueMode.find_key(mode), wrong.is_empty(),
				str(wrong))
		# At once at the most: 5 slats, 8 pieces of dust, the lantern's 2, the gate's 4 boxes, and (story 2.8) the
		# tally board's 4 and the ally's 2; Everywhere the two ropes' copies as well. This night tolls nothing.
		_check("steady: %s: and it looked at every piece, %d at once, and at two lights" % [NightTypes.CueMode.find_key(mode), most],
				most == (25 if mode == NightTypes.CueMode.IN_THE_LIGHT else 27) and lights.size() == 2, "%d %s" % [most, lights])
		_close()


## The one plain colour `node` is drawn in, as [its instance's material, its colour, whether it is shaded];
## empty when it is drawn any other way: not a box, a shader, a glow, a second pass or an overlay.
func _look_of(node: Node) -> Array:
	var piece: MeshInstance3D = node as MeshInstance3D
	if piece == null or not piece.mesh is BoxMesh or piece.material_overlay != null or piece.transparency != 0.0 or not piece.visible:
		return []
	var material: Material = piece.material_override if piece.material_override != null else (piece.mesh as BoxMesh).material
	var plain: StandardMaterial3D = material as StandardMaterial3D
	if plain == null or plain.emission_enabled or plain.next_pass != null or plain.albedo_texture != null:
		return []
	return [plain.get_instance_id(), plain.albedo_color, plain.shading_mode]


func _test_the_gate_is_drawn_from_the_geometry() -> void:
	# On four sections the gate stands at the same world place and its light still ends at the last
	# section's far edge, 5 m from the landing: 8.603.
	for sections: int in [6, 4]:
		var geometry: SpanGeometry = _sim_with(_def_with(StartState.new(), sections), 1).geometry
		var view: LandingView = LandingView.new(geometry)
		var posts: Array[AABB] = geometry.gate_post_boxes()
		var boxes: Dictionary[String, AABB] = {"GatePostL": posts[0], "GatePostR": posts[1], "GateBeam": geometry.gate_beam_box()}
		for box_name: String in boxes:
			var node: MeshInstance3D = view.get_node_or_null(box_name) as MeshInstance3D
			_check("gate, %d sections: %s is SpanGeometry's box" % [sections, box_name], node != null
					and node.position.is_equal_approx(boxes[box_name].get_center()) and (node.mesh as BoxMesh).size.is_equal_approx(boxes[box_name].size))
		var lamp: MeshInstance3D = view.get_node_or_null("GateLamp") as MeshInstance3D
		_check("gate, %d sections: the lamp stands on its place, unshaded, clear of the beam" % sections, lamp != null
				and lamp.position.is_equal_approx(Vector3(0.0, 3.0, 3.1))
				and ((lamp.mesh as BoxMesh).material as StandardMaterial3D).shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED)
		_check("gate, %d sections: its light reaches 8.603 m" % sections, absf(LandingView.light_range(geometry) - 8.603) < 0.001)
		view.free()


func _test_the_order_of_the_nights_consumers() -> void:
	# D20: span view, (story 2.8 D12) the landing, warden, forearm, the lantern, caption, the cue views,
	# cries, placed sounds, bed; and among the night's children the warden still before the two audio
	# nodes that read its camera.
	var def: NightDef = _def_with(StartState.new())
	def.carried_lantern = true
	var night: Node = _open(def)
	var consumers: Array[Callable] = night.get(&"_consumers")
	var want: Array[Object] = [night.get_node("SpanView"), night.get_node("LandingView"), night.get_node("Warden"), night.get_node("Warden/Camera3D/Hands"),
			night.call(&"lantern_view"), night.call(&"caption"), night.call(&"cue_views"), night.call(&"cry_audio"), night.call(&"sfx_audio"),
			night.call(&"ambience_audio")]
	var got: Array[Object] = []
	for consumer: Callable in consumers:
		got.append(consumer.get_object())
	_check("order: ten consumers: span view, landing, warden, forearm, lantern, caption, cue views, cries, placed sounds, bed", got == want
			and got.size() == 10, str(got))
	var warden_at: int = night.get_node("Warden").get_index()
	_check("order: the landing comes after the span view, and the warden is before the cries and the placed sounds",
			night.get_node("LandingView").get_index() == night.get_node("SpanView").get_index() + 1
			and warden_at < (night.call(&"cry_audio") as Node).get_index() and warden_at < (night.call(&"sfx_audio") as Node).get_index())
	_check("order: the lantern hangs under the warden's camera", (night.call(&"lantern_view") as Node).get_parent() == night.get_node("Warden/Camera3D"))
	_close()
