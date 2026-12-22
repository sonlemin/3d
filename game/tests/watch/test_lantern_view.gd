## The lantern in the warden's hand (story 2.7 AC 1, 4; D16; LanternView): where it sits in the view,
## and that its flame leans to the side of the view on which the cry the sim's rule names is. Driven by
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


## The flame's lean as the eye has it, along the line from the eye to the lantern: x to the right of that
## line, y away from the eye. The lantern hangs 0.40 m right and 0.60 m ahead, so away is (0.5547,
## -0.8321) in x and z, and right of it (0.8321, 0.5547).
func _seen(view: LanternView) -> Vector2:
	var up: Vector3 = _flame_up(view)
	return Vector2(up.x * 0.83205 + up.z * 0.55470, up.x * 0.55470 - up.z * 0.83205)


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
	# Every way the flame can lean, a degree apart: a corner of it reaches farther out on a diagonal.
	var leans: Array[Vector2] = [Vector2.ZERO]
	for degree: int in 360:
		leans.append(Vector2.from_angle(deg_to_rad(degree)))
	var normal: Array[float] = _on_canvas(Vector2i(1280, 720), leans)
	_check("place: at 1280 x 720 its lowest point is on row 589 or higher up", normal[3] <= 589.0, str(normal))
	_check("place: and it lies right of the raised forearm (column 833.4) and inside the view", normal[0] > 833.4 and normal[2] < 1280.0, str(normal))
	# Measured on the built boxes, every corner of the flame at its full lean every way included. (The
	# story's trial gave columns 921.5 to 986.8 for a thinner reckoning of the leaning flame.)
	_check("place: upright and leaning every way it covers columns 914.1 to 995.0 and rows 456.1 to 572.1", absf(normal[0] - 914.1) < 0.1
			and absf(normal[2] - 995.0) < 0.1 and absf(normal[1] - 456.1) < 0.1 and absf(normal[3] - 572.1) < 0.1, str(normal))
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
	_check("lean: after 60 ticks it leans 35 degrees, within 1", absf(_lean_deg(view) - 35.0) < 1.0, str(_lean_deg(view)))
	# sin 35 x cos 45 = 0.4056 to the left and as much away from the eye.
	_check("lean: to the left and ahead, as the cry lies", absf(_seen(view).x + 0.4056) < 0.01 and absf(_seen(view).y - 0.4056) < 0.01,
			str(_seen(view)))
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
	_check("lean: a cry at the right rail leans it as far to the right", absf(_seen(view).x - 0.4056) < 0.01 and absf(_seen(view).y - 0.4056) < 0.01,
			str(_seen(view)))
	view.free()


func _test_left_is_drawn_left_and_right_right() -> void:
	# Sonlm, 2026-12-22 (code review of story 2.7): on the screen the flame leans to the side its cry is
	# on, all the way round. Projected by a camera of the game's own angle on 1920 x 1080: the flame's top
	# against its foot, in px, + to the right. Without the turn by the lantern's line of sight a cry up to
	# 33 degrees right of ahead was drawn leaning left.
	var port: SubViewport = SubViewport.new()
	port.size = Vector2i(1920, 1080)
	root.add_child(port)
	var warden: Node = (load("res://watch/night/night.tscn") as PackedScene).instantiate()
	var camera: Camera3D = Camera3D.new()
	camera.fov = (warden.get_node("Warden/Camera3D") as Camera3D).fov
	warden.free()
	port.add_child(camera)
	camera.current = true
	var view: LanternView = LanternView.new()
	view.add_child(view.light())
	camera.add_child(view)
	var flame: Node3D = view.get_node("Flame") as Node3D
	var off: Array[float] = []
	var tall: Array[float] = []
	for degree: int in 360:
		var way: float = deg_to_rad(degree)
		flame.basis = LanternView.flame_basis(Vector2(sin(way), -cos(way)), 0.0)
		var foot: Vector2 = camera.unproject_position(flame.global_position)
		var top: Vector2 = camera.unproject_position(flame.global_transform * Vector3(0.0, 0.055, 0.0))
		off.append(top.x - foot.x)
		tall.append(foot.y - top.y)
	var wrong: Array[int] = []
	for degree: int in 360:
		if degree % 180 != 0 and signf(off[degree]) != (1.0 if degree < 180 else -1.0):
			wrong.append(degree)
	_check("side: a cry right of the view is drawn right and one left of it left, at every degree but ahead and behind", wrong.is_empty(), str(wrong))
	_check("side: 45 degrees right is 31 px right, 45 left 30 px left, 11 right 8 px right", absf(off[45] - 31.1) < 0.2
			and absf(off[315] + 29.9) < 0.2 and absf(off[11] - 8.2) < 0.2, "%.1f %.1f %.1f" % [off[45], off[315], off[11]])
	_check("side: straight ahead and straight behind it stands upright on the screen", absf(off[0]) < 0.5 and absf(off[180]) < 0.5,
			"%.2f %.2f, %.1f and %.1f px high" % [off[0], off[180], tall[0], tall[180]])
	root.remove_child(port)
	port.free()


func _test_a_town_nest_leans_it_to_the_gate() -> void:
	# Sonlm, 2026-12-22 (code review of story 2.7): the flame points where the dust falls. A night starts
	# on the landing 2 m behind the span's end; the town pier's dust falls 3.3 m behind it, in the gate. A
	# view turned left (yaw 90 degrees) has the gate on its left and the bridge on its right.
	var view: LanternView = _view()
	var sim: NightSim = _night([WarningStart.nest(NightTypes.Pier.TOWN, 0)], 32.0)
	sim.set_view(PI / 2.0, 0.0)
	_feed(view, sim, 60)
	_check("town nest: from the landing, 2 m behind the span's end, the flame leans to the gate", absf(sim.warden.position.z - 2.0) < 0.001
			and absf(_seen(view).x + 0.5736) < 0.01, "%s %s" % [sim.warden.position, _seen(view)])
	view.free()
	# The far pier's: ahead of a warden on the span who looks along it to the right (yaw -90): on the left.
	view = _view()
	sim = _night([WarningStart.nest(NightTypes.Pier.FAR, 0)], 3.0)
	sim.set_view(-PI / 2.0, 0.0)
	_feed(view, sim, 60)
	_check("far nest: from 3 m off the far end the flame leans to the far pier", absf(_seen(view).x + 0.5736) < 0.01, str(_seen(view)))
	view.free()


func _test_the_lean_stays_on_its_cry_as_the_head_turns() -> void:
	# A Diver over section 3 from along 15: straight toward the far pier. Facing it the flame leans away
	# from the eye; with the view turned left (yaw 90 degrees, looking along -x) the cry is to the right;
	# turned right, to the left; facing the town, toward the eye. (x right, y away: _seen().)
	var ways: Dictionary[float, Vector2] = {0.0: Vector2(0.0, 1.0), PI / 2.0: Vector2(1.0, 0.0), -PI / 2.0: Vector2(-1.0, 0.0),
			PI: Vector2(0.0, -1.0)}
	for yaw: float in ways:
		var view: LanternView = _view()
		var sim: NightSim = _night([WarningStart.diver(3, 0)])
		sim.set_view(yaw, 0.0)
		_feed(view, sim, 60)
		_check("world: with the view at yaw %.2f the flame leans toward %s in the view" % [yaw, ways[yaw]],
				_seen(view).normalized().distance_to(ways[yaw]) < 0.001 and absf(_seen(view).length() - 0.5736) < 0.01, str(_seen(view)))
		view.free()
	# The view turned a quarter turn at once, with the lean already there: the lean turns with it on
	# the next tick, and is not eased round again.
	var turned: LanternView = _view()
	var night: NightSim = _night([WarningStart.diver(3, 0)])
	_feed(turned, night, 60)
	night.set_view(PI / 2.0, 0.0)
	_feed(turned, night, 1)
	_check("world: a turn of the head carries the lean to the new side within one tick", absf(_lean_deg(turned) - 35.0) < 1.0
			and _seen(turned).x > 0.57 and absf(_seen(turned).y) < 0.01, str(_seen(turned)))
	# Looking up or down leaves the lean as it is: only the yaw is read.
	night.set_view(PI / 2.0, -0.8)
	_feed(turned, night, 1)
	_check("world: looking down does not change it", _seen(turned).x > 0.57 and absf(_seen(turned).y) < 0.01, str(_seen(turned)))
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
