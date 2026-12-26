## Story 3.0's gray boxes: the dead with a body, the hammer, the trapdoor's planks and pin, the town's windows. Runs
## synchronously under `root`.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const LEFT: NightTypes.Side = NightTypes.Side.LEFT


## A 6-section night where the dead arrive, a trapdoor on 4 and the warden at its pin, one Grappler under 4's left rail.
func _sim() -> NightSim:
	var start: StartState = StartState.new()
	start.stripped_rails = [Vector2i(5, LEFT), Vector2i(5, NightTypes.Side.RIGHT)]
	start.trapdoors = [4]
	start.warden_along = 21.0
	start.warnings = [WarningStart.grappler(4, LEFT, 0)]
	var def: NightDef = _def_with(start, 6)
	def.dead_arrive = true
	return _sim_with(def, 1)


func _test_a_figure_for_each_with_a_body() -> void:
	var sim: NightSim = _sim()
	var view: DeadViews = DeadViews.new()
	root.add_child(view)
	for i: int in 360:
		view.on_tick(sim.advance(), sim)
	_check("dead view: one that only warns is not shown", view.shown().is_empty() and view.get_child_count() == 0)
	view.on_tick(sim.advance(), sim)
	_check("dead view: from the hook's landing it is there", view.shown().size() == 1 and view.get_child_count() == 1)
	for i: int in 400:
		view.on_tick(sim.advance(), sim)
	_check("dead view: on the deck its hook is gone", sim.dead[0].phase == DeadState.Phase.WALKING
			and not (view.get_child(0).get_node("Hook") as Node3D).visible)
	sim.set_view(0.0, -0.85)
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	for i: int in 40:
		view.on_tick(sim.advance(), sim)
	_check("dead view: one that fell is no longer one of the dead, and its figure still falls", sim.dead.is_empty()
			and view.shown().is_empty() and view.get_child_count() == 1, str(sim.dead.size()))
	view._process(DeadViews.FALL_S + 0.1)
	_check("dead view: and is gone after its fall", view.get_child_count() == 0)
	view.free()


func _test_hammer() -> void:
	var sim: NightSim = _sim()
	var hammer: HammerView = HammerView.new()
	root.add_child(hammer)
	sim.set_view(0.0, 0.3)
	for i: int in 60:
		hammer.on_tick(sim.advance(), sim)
	_check("hammer: low while it looks at nothing", hammer.position.is_equal_approx(HammerView.REST) and not HammerView.is_ready(sim))
	sim.set_view(0.0, -0.85)
	for i: int in 60:
		hammer.on_tick(sim.advance(), sim)
	_check("hammer: raised at a pin it can strike", HammerView.is_ready(sim) and hammer.position.distance_to(HammerView.READY) < 0.01)
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	for i: int in 14:
		hammer.on_tick(sim.advance(), sim)
	var back: float = hammer.rotation.x
	for i: int in 15:
		hammer.on_tick(sim.advance(), sim)
	_check("hammer: a strike draws back, then comes down", back > 0.4 and hammer.rotation.x < -0.9, "%.2f %.2f" % [back, hammer.rotation.x])
	_check("hammer: the swing's ends", is_equal_approx(HammerView.strike_turn(0.0), HammerView.TURN_REST)
			and is_equal_approx(HammerView.strike_turn(1.0), HammerView.TURN_DOWN))
	hammer.free()


func _test_trapdoor_in_the_span_view() -> void:
	var sim: NightSim = _sim()
	var view: SpanView = SpanView.new()
	root.add_child(view)
	view.on_tick([], sim)
	var section: Node3D = view.find_child("Pin", true, false).get_parent() as Node3D
	var plank: Node3D = section.get_node("Plank1") as Node3D
	var flat: Vector3 = plank.position
	_check("trap view: one pin is drawn, and flat planks lie where they lay", view.find_children("Pin*", "", true, false).size() == 1)
	sim.set_view(0.0, -0.85)
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	for i: int in 60:
		view.on_tick(sim.advance(), sim)
	_check("trap view: dropped planks hang under the deck", sim.span.trap_down(4) and plank.position.y < flat.y - 0.4, str(plank.position))
	sim.command(NightCommand.release(NightTypes.HandInput.HAMMER))
	sim.command(NightCommand.press(NightTypes.HandInput.ROPE))
	for i: int in 400:
		view.on_tick(sim.advance(), sim)
	_check("trap view: hauled up they lie flat again", not sim.span.trap_down(4) and plank.position.is_equal_approx(flat), str(plank.position))
	view.free()


func _test_windows_and_what_a_night_gets() -> void:
	InputActions.register()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null,
			FakeSounds.good())
	for arrive: bool in [true, false]:
		EngineGlobals.apply()
		var def: NightDef = _def_with(StartState.new(), 6)
		def.dead_arrive = arrive
		var port: SubViewport = SubViewport.new()
		root.add_child(port)
		var night: Node = NightScene.instantiate()
		night.call(&"setup", session, def, 1)
		port.add_child(night)
		night.call(&"_physics_process", 1.0 / 60.0)
		var windows: int = night.find_children("Window*", "MeshInstance3D", true, false).size()
		_check("night: dead that arrive %s bring figures, hammer and 12 windows" % arrive, windows == (12 if arrive else 0)
				and (night.find_child("DeadViews", true, false) != null) == arrive
				and (night.find_child("Hammer", true, false) != null) == arrive, str(windows))
		if arrive:
			var sim: NightSim = night.get(&"_sim") as NightSim
			sim.windows_lit = 9
			night.call(&"_physics_process", 1.0 / 60.0)
			var dark: int = 0
			for node: Node in night.find_children("Window*", "MeshInstance3D", true, false):
				var material: StandardMaterial3D = ((node as MeshInstance3D).mesh as BoxMesh).material as StandardMaterial3D
				dark += 1 if material.albedo_color.v < 0.2 else 0
			_check("night: three windows are dark when nine are lit", dark == 3, str(dark))
		root.remove_child(port)
		port.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
