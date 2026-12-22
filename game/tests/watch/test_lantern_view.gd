## The lantern in the warden's hand (story 2.7 AC 1, 4; D16; LanternView): where it sits in the view,
## and that its flame leans toward the cry the sim's rule names, by the world's directions. Driven by
## commands, a view and ticks on a sim. Whether the lean can be read is M6 and M7.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT


## A night with `warnings`, the warden mid-span with the lantern.
func _night(warnings: Array[WarningStart], along: float = 15.0) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = warnings
	start.warden_along = along
	var def: NightDef = _def_with(start)
	def.carried_lantern = true
	return _sim_with(def, 1)


## The lantern alone, with its light under it so that freeing it frees both.
func _view() -> LanternView:
	var view: LanternView = LanternView.new()
	view.add_child(view.light())
	root.add_child(view)
	return view


func _feed(view: LanternView, sim: NightSim, ticks: int) -> void:
	for i: int in ticks:
		view.on_tick(sim.advance(), sim)


## The way the flame points, in the lantern's own space (x right, y up, z toward the eye).
func _flame_up(view: LanternView) -> Vector3:
	return (view.get_node("Flame") as Node3D).basis.y


## How far the flame leans from upright, in degrees.
func _lean_deg(view: LanternView) -> float:
	return rad_to_deg(acos(clampf(_flame_up(view).normalized().y, -1.0, 1.0)))


## The rows and columns `view`'s boxes cover on a canvas of `size`, as [left, top, right, bottom], the
## flame at `lean` (world, the view facing the far pier) included.
func _on_canvas(size: Vector2i, leans: Array[Vector2]) -> Array[float]:
	var port: SubViewport = SubViewport.new()
	port.size = size
	root.add_child(port)
	var camera: Camera3D = Camera3D.new()
	port.add_child(camera)
	camera.current = true
	var view: LanternView = LanternView.new()
	view.add_child(view.light())
	camera.add_child(view)
	var out: Array[float] = [INF, INF, -INF, -INF]
	for lean: Vector2 in leans:
		(view.get_node("Flame") as Node3D).basis = LanternView.flame_basis(lean, 0.0)
		for path: String in ["Body", "Flame/FlameBox"]:
			var node: MeshInstance3D = view.get_node(path) as MeshInstance3D
			var half: Vector3 = (node.mesh as BoxMesh).size / 2.0
			for x: float in [-1.0, 1.0]:
				for y: float in [-1.0, 1.0]:
					for z: float in [-1.0, 1.0]:
						var at: Vector2 = camera.unproject_position(node.global_transform * Vector3(half.x * x, half.y * y, half.z * z))
						out = [minf(out[0], at.x), minf(out[1], at.y), maxf(out[2], at.x), maxf(out[3], at.y)]
	root.remove_child(port)
	port.free()
	return out


func _test_its_place_in_the_view() -> void:
	# D16. The caption's band begins on row 595 of a canvas 720 high (835 of 960), so the lantern's
	# lowest point is on row 589 or higher up (829); the raised forearm ends on column 833.4 of 1280.
	var leans: Array[Vector2] = [Vector2.ZERO, Vector2(-1.0, 0.0), Vector2(1.0, 0.0), Vector2(0.0, -1.0), Vector2(0.0, 1.0)]
	var normal: Array[float] = _on_canvas(Vector2i(1280, 720), leans)
	_check("place: at 1280 x 720 its lowest point is on row 589 or higher up", normal[3] <= 589.0, str(normal))
	_check("place: and it lies right of the raised forearm (column 833.4) and inside the view", normal[0] > 833.4 and normal[2] < 1280.0, str(normal))
	# Measured on the built boxes, every corner of the flame leaning fully to each side included. (The
	# story's trial gave columns 921.5 to 986.8 for a thinner reckoning of the leaning flame.)
	var sides: Array[Vector2] = [Vector2.ZERO, Vector2(-1.0, 0.0), Vector2(1.0, 0.0)]
	var measured: Array[float] = _on_canvas(Vector2i(1280, 720), sides)
	_check("place: upright and leaning to each side it covers columns 917.1 to 989.7 and rows 456.1 to 572.1", absf(measured[0] - 917.1) < 0.1
			and absf(measured[2] - 989.7) < 0.1 and absf(measured[1] - 456.1) < 0.1 and absf(measured[3] - 572.1) < 0.1, str(measured))
	var wide: Array[float] = _on_canvas(Vector2i(1680, 720), leans)
	_check("place: at 1680 x 720 the same rows, clear of the band and of the forearm (its right edge 200 px further: 1033.4)",
			wide[3] <= 589.0 and wide[0] > 1033.4 and wide[2] < 1680.0, str(wide))
	var tall: Array[float] = _on_canvas(Vector2i(1280, 960), leans)
	_check("place: at 1280 x 960 its lowest point is on row 829 or higher up, right of the forearm", tall[3] <= 829.0 and tall[0] > 897.9
			and tall[2] < 1280.0, str(tall))
	_check("place: it sits 0.40 m right, 0.22 m down, 0.6 m in front of the eye", LanternView.PLACE.is_equal_approx(Vector3(0.40, -0.22, -0.6)))


func _test_the_flame_stands_straight_with_no_cry() -> void:
	var view: LanternView = _view()
	var sim: NightSim = _night([])
	_feed(view, sim, 60)
	_check("flame: with nobody sounding it stands straight", _flame_up(view).is_equal_approx(Vector3.UP), str(_flame_up(view)))
	view.free()


func _test_the_flame_leans_to_the_cry() -> void:
	# A Grappler under section 3's left rail from along 15: its point is 2.5 m left and 2.5 m ahead.
	var view: LanternView = _view()
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	_feed(view, sim, 1)
	# LEAN_EASE: 0.15 of the way on the first tick: 5.25 of 35 degrees; then 0.15 of what is left: 9.71.
	_check("lean: after one tick it leans 5.25 degrees", absf(_lean_deg(view) - 5.25) < 0.01, str(_lean_deg(view)))
	_feed(view, sim, 1)
	_check("lean: after two 9.7125", absf(_lean_deg(view) - 9.7125) < 0.01, str(_lean_deg(view)))
	_feed(view, sim, 58)
	var up: Vector3 = _flame_up(view)
	_check("lean: after 60 ticks it leans 35 degrees, within 1", absf(_lean_deg(view) - 35.0) < 1.0, str(_lean_deg(view)))
	# sin 35 x cos 45 = 0.4056 to the left and as much away from the eye.
	_check("lean: to the left and ahead, as the cry lies", absf(up.x + 0.4056) < 0.01 and absf(up.z + 0.4056) < 0.01, str(up))
	# Back upright after the warning ends on tick 360.
	_feed(view, sim, 300)
	_check("lean: on the warning's last tick it still leans", sim.tick == 360 and absf(_lean_deg(view) - 35.0) < 1.0)
	_feed(view, sim, 60)
	_check("lean: 60 ticks after the warning ended it stands straight again, within 1 degree", sim.dead.is_empty() and _lean_deg(view) < 1.0,
			str(_lean_deg(view)))
	view.free()
	# To the right for a cry at the right rail.
	view = _view()
	sim = _night([WarningStart.grappler(3, RIGHT, 0)])
	_feed(view, sim, 60)
	_check("lean: a cry at the right rail leans it right", _flame_up(view).x > 0.39 and _flame_up(view).z < -0.39, str(_flame_up(view)))
	view.free()


func _test_the_lean_is_a_direction_in_the_world() -> void:
	# A Diver over section 3 from along 15: straight toward the far pier. Facing it the flame leans away
	# from the eye; with the view turned left (yaw 90 degrees, looking along -x) the cry is to the right;
	# turned right, to the left; facing the town, toward the eye.
	var ways: Dictionary[float, Vector3] = {0.0: Vector3(0.0, 0.0, -1.0), PI / 2.0: Vector3(1.0, 0.0, 0.0), -PI / 2.0: Vector3(-1.0, 0.0, 0.0),
			PI: Vector3(0.0, 0.0, 1.0)}
	for yaw: float in ways:
		var view: LanternView = _view()
		var sim: NightSim = _night([WarningStart.diver(3, 0)])
		sim.set_view(yaw, 0.0)
		_feed(view, sim, 60)
		var flat: Vector3 = Vector3(_flame_up(view).x, 0.0, _flame_up(view).z)
		_check("world: with the view at yaw %.2f the flame leans toward %s in the view" % [yaw, ways[yaw]],
				flat.normalized().is_equal_approx(ways[yaw]) and absf(flat.length() - 0.5736) < 0.01, str(flat))
		view.free()
	# The view turned a quarter turn at once, with the lean already there: the lean turns with it on
	# the next tick, and is not eased round again.
	var turned: LanternView = _view()
	var night: NightSim = _night([WarningStart.diver(3, 0)])
	_feed(turned, night, 60)
	night.set_view(PI / 2.0, 0.0)
	_feed(turned, night, 1)
	_check("world: a turn of the head carries the lean to the new side within one tick", absf(_lean_deg(turned) - 35.0) < 1.0
			and _flame_up(turned).x > 0.57 and absf(_flame_up(turned).z) < 0.01, str(_flame_up(turned)))
	turned.free()


func _test_straight_under_a_cry_it_stands_straight() -> void:
	# A Diver over section 3 with the feet on its very point: no flat direction.
	var view: LanternView = _view()
	var sim: NightSim = _night([WarningStart.diver(3, 0)], 12.5)
	_feed(view, sim, 30)
	_check("flame: straight under the cry it leans toward (it is the target) the flame is upright", LightRules.lean_target(sim.dead,
			sim.warden.position, true, sim.cue_mode, sim.geometry) == 1 and _flame_up(view).is_equal_approx(Vector3.UP))
	view.free()


func _test_ears_only_and_everywhere() -> void:
	# A Diver over section 1, 12.5 m off: no lean In the light, a lean Everywhere, none in Ears only.
	var view: LanternView = _view()
	var sim: NightSim = _night([WarningStart.diver(1, 0)])
	_feed(view, sim, 60)
	_check("mode: In the light a far cry leans nothing", _lean_deg(view) < 0.01)
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	_feed(view, sim, 60)
	_check("mode: Everywhere the flame leans to it", absf(_lean_deg(view) - 35.0) < 1.0, str(_lean_deg(view)))
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EARS_ONLY))
	_feed(view, sim, 60)
	_check("mode: Ears only it stands straight", _lean_deg(view) < 1.0, str(_lean_deg(view)))
	view.free()


func _test_how_it_is_drawn() -> void:
	# As the forearm: unshaded, over the world, no shadow; under the forearm in the drawing order. And
	# the flame is one steady thing: the same colour and size after 200 ticks beside a cry.
	var view: LanternView = _view()
	var body: MeshInstance3D = view.get_node("Body") as MeshInstance3D
	var flame: MeshInstance3D = view.get_node("Flame/FlameBox") as MeshInstance3D
	for node: MeshInstance3D in [body, flame]:
		var material: StandardMaterial3D = (node.mesh as BoxMesh).material as StandardMaterial3D
		_check("drawn: %s is unshaded, never cut by a rail, and drawn before the forearm" % node.name,
				material.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED and material.no_depth_test and material.render_priority > 0
				and material.render_priority < HandsView.SKIN_PRIORITY)
	var flame_material: StandardMaterial3D = (flame.mesh as BoxMesh).material as StandardMaterial3D
	_check("drawn: the body is dark and the flame bright", ((body.mesh as BoxMesh).material as StandardMaterial3D).albedo_color.is_equal_approx(Color(0.25, 0.22, 0.2))
			and flame_material.albedo_color.is_equal_approx(Color(1.0, 0.82, 0.45)))
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	var steady: bool = true
	var energy: float = view.light().light_energy
	for i: int in 200:
		_feed(view, sim, 1)
		steady = steady and flame_material.albedo_color.is_equal_approx(Color(1.0, 0.82, 0.45)) and flame.scale == Vector3.ONE \
				and is_equal_approx((view.get_node("Flame") as Node3D).basis.get_scale().y, 1.0) and view.light().light_energy == energy
	_check("drawn: over 200 ticks neither the flame's colour and size nor the light's strength changes", steady)
	view.free()


func _test_no_lean_is_upright_and_logs_nothing() -> void:
	# A lean of zero has no axis to turn about: the basis is the upright one, and the engine is not
	# asked to turn about nothing (it would log an error on every tick with no cry).
	_expect_begin()
	var upright: Basis = LanternView.flame_basis(Vector2.ZERO, 0.7)
	_expect_end("lean: no lean asks the engine for no turn, so it logs no error", [])
	_check("lean: no lean is upright at any yaw", upright == Basis.IDENTITY)
