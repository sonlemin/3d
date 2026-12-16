## The forearm (UX-11, story 1.4 decision D2; HandsView): tallies in fives, two rows each with its
## sign, shown only while the sim says the forearm is raised, redrawn when the hand's counts change.
## Driven by commands and ticks on a sim, never by writing sim fields. What it looks like is M2.
extends WatchTest

const FOREARM: NightTypes.HandInput = NightTypes.HandInput.FOREARM
const NightScene := preload("res://watch/night/night.tscn")


func _view(sim: NightSim) -> HandsView:
	var view: HandsView = HandsView.new()
	root.add_child(view)
	view.on_tick([], sim)
	return view


func _strokes_in(view: HandsView, holder: String) -> int:
	return view.get_node(holder).get_child_count()


func _test_strokes_layout() -> void:
	_check("forearm: strokes(0) is empty", HandsView.strokes(0).is_empty())
	var five: Array[HandsView.Stroke] = HandsView.strokes(5)
	var upright: int = five.filter(func(s: HandsView.Stroke) -> bool: return not s.across).size()
	_check("forearm: strokes(5) is four upright and one across", five.size() == 5 and upright == 4 and five[4].across)
	var xs: Array = five.map(func(s: HandsView.Stroke) -> float: return s.x)
	_check("forearm: the one across lies over the four (between the first and the last)",
			five[4].x > five[0].x and five[4].x < five[3].x, str(xs))
	var twelve: Array[HandsView.Stroke] = HandsView.strokes(12)
	var across: int = twelve.filter(func(s: HandsView.Stroke) -> bool: return s.across).size()
	_check("forearm: strokes(12) is two fives and two", twelve.size() == 12 and across == 2
			and not twelve[10].across and not twelve[11].across and twelve[10].x > twelve[9].x)
	var all: Array[HandsView.Stroke] = HandsView.strokes(48)
	var rows: Dictionary[int, bool] = {}
	for s: HandsView.Stroke in all:
		rows[s.row] = true
	# 5 groups of five to a row: 48 is 25 + 23, two rows.
	_check("forearm: strokes(48) wraps to two rows", rows.keys() == [0, 1] and all[24].row == 0 and all[25].row == 1,
			str(rows.keys()))
	_check("forearm: a new row starts at the row's start", is_equal_approx(all[25].x, all[0].x))
	_check("forearm: rows_for 0, 25, 26, 48 is 1, 1, 2, 2", HandsView.rows_for(0) == 1 and HandsView.rows_for(25) == 1
			and HandsView.rows_for(26) == 2 and HandsView.rows_for(48) == 2)


func _test_shown_only_while_raised() -> void:
	var sim: NightSim = _sim_with(_def_with(StartState.new()), 1)
	var view: HandsView = _view(sim)
	view.on_tick(sim.advance(), sim)
	_check("forearm: hidden while down", not view.visible)
	sim.command(NightCommand.press(FOREARM))
	view.on_tick(sim.advance(), sim)
	_check("forearm: shown once raised (a Tab press)", view.visible)
	sim.command(NightCommand.release(FOREARM))
	view.on_tick(sim.advance(), sim)
	_check("forearm: hidden again on its release", not view.visible)
	view.free()


func _test_counts_and_signs() -> void:
	# M2's numbers: 12 planks (section 1 bare, section 2 at 4) and 3 ropes.
	var start: StartState = StartState.new()
	start.planks = {1: 0, 2: 4}
	start.stripped_rails = [Vector2i(1, NightTypes.Side.LEFT), Vector2i(1, NightTypes.Side.RIGHT),
			Vector2i(2, NightTypes.Side.LEFT)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	var view: HandsView = _view(sim)
	_check("forearm: 12 plank strokes and 3 rope strokes",
			_strokes_in(view, "PlankStrokes") == 12 and _strokes_in(view, "RopeStrokes") == 3,
			"%d %d" % [_strokes_in(view, "PlankStrokes"), _strokes_in(view, "RopeStrokes")])
	var bar: MeshInstance3D = view.get_node_or_null("PlankSign") as MeshInstance3D
	var ring: MeshInstance3D = view.get_node_or_null("RopeSign") as MeshInstance3D
	_check("forearm: D2, the plank row has its filled bar, the rope row its ring",
			bar != null and bar.mesh is BoxMesh and ring != null and ring.mesh is TorusMesh)
	_check("forearm: the plank sign is above the rope sign", bar != null and ring != null and bar.position.y > ring.position.y)
	var first_plank: Node3D = view.get_node("PlankStrokes").get_child(0) as Node3D
	var first_rope: Node3D = view.get_node("RopeStrokes").get_child(0) as Node3D
	_check("forearm: planks on the upper row, ropes below", first_plank.position.y > first_rope.position.y
			and is_equal_approx(first_plank.position.y, bar.position.y) and is_equal_approx(first_rope.position.y, ring.position.y))
	view.free()


func _test_redrawn_when_the_hand_changes() -> void:
	# A strip through the sim (GD-19: 2 s = 120 ticks) adds one plank stroke; nothing else does.
	var start: StartState = StartState.new()
	start.warden_along = 17.5
	var sim: NightSim = _sim_with(_def_with(start), 1)
	sim.set_view(0.0, -1.2)
	var view: HandsView = _view(sim)
	view.on_tick(sim.advance(), sim)
	_check("forearm: nothing in hand, no strokes", _strokes_in(view, "PlankStrokes") == 0 and _strokes_in(view, "RopeStrokes") == 0)
	sim.command(NightCommand.press(NightTypes.HandInput.HAMMER))
	for i: int in 121:
		view.on_tick(sim.advance(), sim)
	_check("forearm: after a strip, one plank stroke", _strokes_in(view, "PlankStrokes") == 1 and sim.span.in_hand(NightTypes.Part.PLANK) == 1)
	var stroke: Node = view.get_node("PlankStrokes").get_child(0)
	view.on_tick(sim.advance(), sim)
	_check("forearm: not rebuilt while the counts stand", view.get_node("PlankStrokes").get_child(0) == stroke)
	view.free()


func _test_drawn_over_the_world() -> void:
	# EXPERIENCE.md: readable with no lantern lit (unshaded) and never cut by a rail (no depth test),
	# ink over skin. Whether it reads is M2.
	var sim: NightSim = _sim_with(_def_with(StartState.new()), 1)
	var view: HandsView = _view(sim)
	var skin: StandardMaterial3D = ((view.get_node("Skin") as MeshInstance3D).mesh as BoxMesh).material as StandardMaterial3D
	var ink: StandardMaterial3D = ((view.get_node("PlankSign") as MeshInstance3D).mesh as BoxMesh).material as StandardMaterial3D
	_check("forearm: skin and ink unshaded, not depth tested",
			skin.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED and ink.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED
			and skin.no_depth_test and ink.no_depth_test)
	_check("forearm: ink drawn after the skin", ink.render_priority > skin.render_priority)
	_check("forearm: in front of the eye, below centre", view.position.z < 0.0 and view.position.y < 0.0)
	view.free()


## The forearm's skin plate, raised, as the canvas shows it in a view of `size` under a camera of
## field of view `fov`: the rows and columns its eight corners project to, as [left, top, right,
## bottom] in canvas px. The forearm is the camera's child, so the view's turn changes nothing.
func _forearm_on_canvas(size: Vector2i, fov: float) -> Array[float]:
	var port: SubViewport = SubViewport.new()
	port.size = size
	root.add_child(port)
	var camera: Camera3D = Camera3D.new()
	camera.fov = fov
	port.add_child(camera)
	camera.current = true
	var view: HandsView = HandsView.new()
	camera.add_child(view)
	var skin: MeshInstance3D = view.get_node("Skin") as MeshInstance3D
	var half: Vector3 = (skin.mesh as BoxMesh).size / 2.0
	var out: Array[float] = [INF, INF, -INF, -INF]
	for x: float in [-1.0, 1.0]:
		for y: float in [-1.0, 1.0]:
			for z: float in [-1.0, 1.0]:
				var at: Vector2 = camera.unproject_position(skin.global_transform * Vector3(half.x * x, half.y * y, half.z * z))
				out = [minf(out[0], at.x), minf(out[1], at.y), maxf(out[2], at.x), maxf(out[3], at.y)]
	root.remove_child(port)
	port.free()
	return out


func _test_the_raised_forearm_stays_clear_of_the_caption_band() -> void:
	# Story 2.6 AC 8, D18 (EXPERIENCE.md, "Over the caption band"). The band is the caption at its
	# largest size (caption-large, 40 px on the canvas, ascent 37, descent 12, with its 2 px outline)
	# around the baseline on row 634 of a 1280 x 720 canvas: rows 595 to 648; across, the middle 60%
	# of the view. The forearm's lowest projected point must be 6 px (spacing.1) or more above it: on
	# row 589 or higher up (a row number of 589 or less; rows count downward).
	var night: Node = NightScene.instantiate()
	var night_camera: Camera3D = night.get_node("Warden/Camera3D") as Camera3D
	# The night's one field of view: the engine's default, 75 degrees, keeping the height.
	_check("band: the night's camera has a field of view of 75 degrees and keeps the height", night_camera != null
			and night_camera.fov == 75.0 and night_camera.keep_aspect == Camera3D.KEEP_HEIGHT, str(night_camera.fov))
	var fov: float = night_camera.fov
	night.free()
	var band_top: float = 595.0
	var room: float = 6.0
	var on_canvas: Array[float] = _forearm_on_canvas(Vector2i(1280, 720), fov)
	_check("band: in a 1280 x 720 view the forearm's lowest point is on row 589 or higher up", on_canvas[3] <= band_top - room,
			str(on_canvas))
	# Measured (story 2.6, at PLACE.y -0.10): columns 446.6 to 833.4, rows 414.7 to 583.0.
	_check("band: it covers columns 446.6 to 833.4 and rows 414.7 to 583.0", absf(on_canvas[0] - 446.6) < 0.1
			and absf(on_canvas[2] - 833.4) < 0.1 and absf(on_canvas[1] - 414.7) < 0.1 and absf(on_canvas[3] - 583.0) < 0.1,
			str(on_canvas))
	# Across, the forearm lies inside the band's width (columns 256 to 1024): clearing it is a matter
	# of rows.
	_check("band: across, the forearm is inside the middle 60% of the view", on_canvas[0] >= 256.0 and on_canvas[2] <= 1024.0,
			str(on_canvas))
	# The same in a wider view (the height decides: the same rows) and in a taller one (the band
	# 240 rows further down, from 835: the forearm ends on row 777.3).
	var wide: Array[float] = _forearm_on_canvas(Vector2i(1680, 720), fov)
	_check("band: in a 1680 x 720 view its lowest point is on the same row, 583.0", absf(wide[3] - 583.0) < 0.1
			and wide[3] <= band_top - room, str(wide))
	var tall: Array[float] = _forearm_on_canvas(Vector2i(1280, 960), fov)
	_check("band: in a 1280 x 960 view its lowest point is on row 777.3, above the band from row 835", absf(tall[3] - 777.3) < 0.1
			and tall[3] <= 835.0 - room, str(tall))
	_check("band: the forearm sits 0.10 m below the view's centre, 0.35 m in front of the eye",
			HandsView.PLACE.is_equal_approx(Vector3(0.0, -0.10, -0.35)), str(HandsView.PLACE))
