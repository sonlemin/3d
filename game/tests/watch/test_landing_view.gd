## The town's landing (story 2.8 AC 3; D1, D11, D12): the tally board and the ally beside it at the
## places SpanGeometry gives, and the strokes on the board: one for each toll that has ended, worked
## out from the clock on every tick and never counted from events. Whether they are read is M3.
##
## Written out from the story: the board's middle is at (2.85, 1.5, 1.35), turned -115 degrees; wave
## n's tally is on the board from tick (n - 1) x 690 of a night of 10 s waves (600 for each wave
## before it, 90 for each stroke before its last). The gate's own test is in test_night_look.gd.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const TOL: float = 0.001
## The first tick each tally is on the board in a night of 10 s waves, by tally.
const CHALKED_ON: Array[int] = [0, 690, 1380, 2070, 2760, 3450]


func _before_all() -> void:
	FakeSounds.clear()
	EngineGlobals.apply()
	InputActions.register()


func _after_all() -> void:
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeSounds.clear()


## A night of waves of `wave_s` seconds whose first `tolled` waves toll.
func _tolling(tolled: int, sections: int = 6, wave_s: float = 10.0) -> NightSim:
	var def: NightDef = _def_with(StartState.new(), sections)
	def.wave_s = wave_s
	def.tolled_waves = tolled
	return _sim_with(def, 1)


## The strokes on `view`'s board, in the order they were chalked.
func _strokes(view: LandingView) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for node: Node in view.get_node("TallyBoard").get_children():
		if node.name.begins_with("Tally"):
			out.append(node as MeshInstance3D)
	return out


## The one plain colour a piece is drawn in; clear when it has none of its own or is not shaded.
func _color(piece: MeshInstance3D) -> Color:
	var material: StandardMaterial3D = (piece.mesh as BoxMesh).material as StandardMaterial3D
	return material.albedo_color if material != null and material.shading_mode == BaseMaterial3D.SHADING_MODE_PER_PIXEL else Color.TRANSPARENT


func _test_the_board_and_the_ally_stand_where_the_geometry_says() -> void:
	# D1, D11: the same world places on six sections and on four. Sizes and colours are the gray box Sonlm
	# picked on 2026-12-22.
	for sections: int in [6, 4]:
		var view: LandingView = LandingView.new(_sim_with(_def_with(StartState.new(), sections), 1).geometry)
		var board: Node3D = view.get_node_or_null("TallyBoard") as Node3D
		_check("board, %d sections: its middle is at (2.85, 1.5, 1.35)" % sections, board != null
				and board.position.is_equal_approx(Vector3(2.85, 1.5, 1.35)), str(board.position) if board != null else "none")
		if board == null:
			view.free()
			continue
		# Its front (+z) turned -115 degrees from facing the town: (-0.906, 0, -0.423), across the landing and a
		# little toward the bridge. Its +x is then a reader's right.
		_check("board, %d sections: its front looks across the landing and a little toward the bridge" % sections,
				board.basis.z.distance_to(Vector3(-0.9063, 0.0, -0.4226)) < TOL, str(board.basis.z))
		# [the piece, its middle on the board, its size, its colour]
		var slate: Color = Color(0.07, 0.07, 0.075)
		var wood: Color = Color(0.2, 0.17, 0.14)
		var pieces: Array[Array] = [
			["Slate", Vector3.ZERO, Vector3(1.5, 1.05, 0.03), slate],
			["BoardFrame", Vector3(0.0, 0.0, -0.03), Vector3(1.6, 1.15, 0.04), wood],
			["BoardLegL", Vector3(-0.75, -0.75, -0.06), Vector3(0.07, 1.5, 0.07), wood],
			["BoardLegR", Vector3(0.75, -0.75, -0.06), Vector3(0.07, 1.5, 0.07), wood],
		]
		for want: Array in pieces:
			var piece: MeshInstance3D = board.get_node_or_null(want[0] as String) as MeshInstance3D
			_check("board, %d sections: %s is %s m at %s on the board, shaded" % [sections, want[0], want[2], want[1]], piece != null
					and piece.position.is_equal_approx(want[1]) and (piece.mesh as BoxMesh).size.is_equal_approx(want[2])
					and _color(piece).is_equal_approx(want[3]), "%s %s" % [piece.position, (piece.mesh as BoxMesh).size] if piece != null else "none")
		# AC 3: the gate's lamp lights it: the lamp is on the side of its front, and the drawn light reaches
		# every corner of the slate. (The strokes are shaded: behind the lamp's back they would be dark.)
		var lamps: Array[Node] = view.find_children("*", "OmniLight3D", true, false)
		var lamp: OmniLight3D = lamps[0] as OmniLight3D if lamps.size() == 1 else null
		var farthest: float = 0.0
		for corner: Vector3 in [Vector3(-0.75, -0.525, 0.0), Vector3(-0.75, 0.525, 0.0), Vector3(0.75, -0.525, 0.0), Vector3(0.75, 0.525, 0.0)]:
			farthest = maxf(farthest, (board.transform * corner).distance_to(lamp.position) if lamp != null else INF)
		_check("board, %d sections: the gate's lamp shines on its front and reaches all of the slate" % sections, lamp != null
				and board.basis.z.dot(lamp.position - board.position) > 0.0 and farthest < lamp.omni_range, str(farthest))
		# The legs stand on the pier's stone, whose top is at height 0.
		var leg: MeshInstance3D = board.get_node_or_null("BoardLegL") as MeshInstance3D
		_check("board, %d sections: its legs reach down to the stone" % sections, leg != null
				and absf((board.transform * leg.position).y - 0.75) < TOL)
		var body: MeshInstance3D = view.get_node_or_null("AllyBody") as MeshInstance3D
		var head: MeshInstance3D = view.get_node_or_null("AllyHead") as MeshInstance3D
		_check("ally, %d sections: a body 1.46 m tall with its middle at (2.9, 0.73, 2.75), up to the head" % sections, body != null
				and body.position.is_equal_approx(Vector3(2.9, 0.73, 2.75)) and (body.mesh as BoxMesh).size.is_equal_approx(Vector3(0.46, 1.46, 0.3))
				and _color(body).is_equal_approx(Color(0.1, 0.1, 0.11)), str(body.position) if body != null else "none")
		_check("ally, %d sections: a head at (2.9, 1.6, 2.75), where its voice comes from" % sections, head != null
				and head.position.is_equal_approx(Vector3(2.9, 1.6, 2.75)) and (head.mesh as BoxMesh).size.is_equal_approx(Vector3(0.24, 0.28, 0.24))
				and _color(head).is_equal_approx(Color(0.1, 0.1, 0.11)), str(head.position) if head != null else "none")
		# D1: the ally holds no lantern: the gate's lamp is the landing's only light.
		_check("ally, %d sections: it holds no light" % sections, view.find_children("*", "Light3D", true, false).size() == 1)
		_check("board, %d sections: it is empty before the first tick" % sections, _strokes(view).is_empty())
		view.free()


func _test_the_board_holds_one_stroke_a_toll() -> void:
	# AC 3; D5, D12: on every tick of a night of six waves of 10 s, and 250 ticks beyond the last toll. The
	# view is handed no events at all: the clock says what is on the board (AD-49).
	var sim: NightSim = _tolling(6)
	var view: LandingView = LandingView.new(sim.geometry)
	var none: Array[NightEvent] = []
	var wrong: PackedStringArray = []
	var first_seen: Array[int] = []
	var ids: Array[int] = []
	for tick: int in 3700:
		sim.advance()
		view.on_tick(none, sim)
		var want: int = 0
		for from: int in CHALKED_ON:
			if tick >= from:
				want += 1
		var strokes: Array[MeshInstance3D] = _strokes(view)
		if strokes.size() != want and wrong.size() < 5:
			wrong.append("tick %d: %d strokes, not %d" % [tick, strokes.size(), want])
		# A stroke that is drawn is not made again: each keeps the instance it was first drawn with.
		for i: int in strokes.size():
			if i == ids.size():
				ids.append(strokes[i].get_instance_id())
				first_seen.append(tick)
			elif strokes[i].get_instance_id() != ids[i] and wrong.size() < 5:
				wrong.append("tick %d: stroke %d was made again" % [tick, i + 1])
			if not strokes[i].visible and wrong.size() < 5:
				wrong.append("tick %d: stroke %d is hidden" % [tick, i + 1])
	_check("strokes: on every tick of the night the board holds one stroke for each toll that has ended", wrong.is_empty(), str(wrong))
	_check("strokes: each is first there on its toll's last stroke: ticks 0, 690, 1380, 2070, 2760 and 3450", first_seen == CHALKED_ON,
			str(first_seen))
	_check("strokes: no fault", _faults.total() == 0, str(_faults.codes()))
	# The state can say fewer than are drawn (another night's sim): strokes are taken away, and the ones that stay are
	# the ones that were there.
	var earlier: NightSim = _tolling(6)
	for i: int in 700:
		earlier.advance()
	view.on_tick(none, earlier)
	var left: Array[MeshInstance3D] = _strokes(view)
	_check("strokes: a clock that says two leaves the first two and takes the rest away", left.size() == 2
			and left[0].get_instance_id() == ids[0] and left[1].get_instance_id() == ids[1], str(left.size()))
	view.free()
	# A night that tolls nothing leaves the board empty.
	sim = _tolling(0)
	view = LandingView.new(sim.geometry)
	for i: int in 700:
		sim.advance()
		view.on_tick(none, sim)
	_check("strokes: a night with no tolled wave leaves the board empty", _strokes(view).is_empty())
	view.free()


func _test_the_strokes_are_the_forearms_tally_bigger() -> void:
	# D12: upright strokes of 0.6 x 0.06 m, 0.18 m apart, the first 0.51 m left of the middle; the fifth across
	# the four, leaning 1.05 from upright and 1.3 times as long, as on the forearm; the sixth begins a new group,
	# 0.315 m after the fourth. All on the slate's front, chalk white.
	var sim: NightSim = _tolling(6)
	for i: int in 3451:
		sim.advance()
	var view: LandingView = LandingView.new(sim.geometry)
	view.on_tick([] as Array[NightEvent], sim)
	var strokes: Array[MeshInstance3D] = _strokes(view)
	_check("tally: a board first asked late in the night shows all six at once", strokes.size() == 6, str(strokes.size()))
	if strokes.size() != 6:
		view.free()
		return
	# [across from the board's middle, whether it lies across the others]
	var want: Array[Array] = [[-0.51, false], [-0.33, false], [-0.15, false], [0.03, false], [-0.24, true], [0.345, false]]
	for i: int in 6:
		var stroke: MeshInstance3D = strokes[i]
		var across: bool = want[i][1]
		_check("tally: stroke %d is 0.6 m tall and 0.06 wide, %.3f m from the middle, on the slate's front, in chalk" % [i + 1, want[i][0]],
				stroke.position.distance_to(Vector3(want[i][0], 0.0, 0.025)) < TOL
				and (stroke.mesh as BoxMesh).size.is_equal_approx(Vector3(0.06, 0.6, 0.02))
				and _color(stroke).is_equal_approx(Color(0.92, 0.91, 0.86)), "%s %s" % [stroke.position, (stroke.mesh as BoxMesh).size])
		_check("tally: stroke %d %s" % [i + 1, "lies across the four: leaning 1.05, 1.3 times as long" if across else "stands upright"],
				absf(stroke.rotation.z - (-1.05 if across else 0.0)) < TOL and absf(stroke.scale.y - (1.3 if across else 1.0)) < TOL
				and absf(stroke.scale.x - 1.0) < TOL, "%s %s" % [stroke.rotation, stroke.scale])
		# Whatever its lean, no part of it leaves the slate (0.75 m each way across, 0.525 up and down).
		var box: AABB = stroke.transform * (stroke.mesh as BoxMesh).get_aabb()
		_check("tally: stroke %d lies on the slate, whole" % (i + 1), box.position.x > -0.75 and box.end.x < 0.75 and box.position.y > -0.525
				and box.end.y < 0.525 and absf(box.position.z - 0.015) < TOL, str(box))
	view.free()


func _test_the_slate_holds_as_many_strokes_as_may_toll() -> void:
	# Code review of story 2.8: WaveConstants.TOLLED_WAVES_MAX is the slate's own room. That many strokes lie on it,
	# whole, and one more would not; a longer night is refused by WaveRules.toll_problem(), so nothing hangs beside the board.
	var most: int = WaveConstants.TOLLED_WAVES_MAX
	var sim: NightSim = _tolling(most, 6, 12.0)
	for i: int in 720 * most:
		sim.advance()
	var view: LandingView = LandingView.new(sim.geometry)
	view.on_tick([] as Array[NightEvent], sim)
	var strokes: Array[MeshInstance3D] = _strokes(view)
	var beside: PackedStringArray = []
	for stroke: MeshInstance3D in strokes:
		var box: AABB = stroke.transform * (stroke.mesh as BoxMesh).get_aabb()
		if box.position.x <= -0.75 or box.end.x >= 0.75 or box.position.y <= -0.525 or box.end.y >= 0.525:
			beside.append("%s %s" % [stroke.name, box])
	_check("tally: eight strokes stand on the slate, whole", strokes.size() == 8 and beside.is_empty(), "%d %s" % [strokes.size(), beside])
	# The next one, where the forearm's layout puts it: past the slate's edge.
	var next: HandsView.Stroke = HandsView.strokes(most + 1)[most]
	_check("tally: a ninth would hang beside it", -0.51 + next.x * 0.18 / HandsView.STROKE_GAP + 0.03 > 0.75, str(next.x))
	view.free()


func _test_it_shows_in_every_cue_mode() -> void:
	# AC 3: the tally is a cue of the class "shown in every cue mode", and CueRules is asked. Each mode is set by a
	# command, and the next one while the tally shows.
	for mode_key: String in NightTypes.CueMode.keys():
		var sim: NightSim = _tolling(2)
		var view: LandingView = LandingView.new(sim.geometry)
		sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode[mode_key]))
		view.on_tick(sim.advance(), sim)
		_check("mode: %s: the first tally is on the board from the first tick" % mode_key, sim.cue_mode == NightTypes.CueMode[mode_key]
				and _strokes(view).size() == 1, str(_strokes(view).size()))
		var next: NightTypes.CueMode = ((NightTypes.CueMode[mode_key] as int) + 1) % 3 as NightTypes.CueMode
		sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, next))
		view.on_tick(sim.advance(), sim)
		_check("mode: %s: it stays when the mode changes under it" % mode_key, sim.cue_mode == next and _strokes(view).size() == 1)
		view.free()
	# The answer is always yes, so nothing above can tell a board that asks from one that does not. The script's own
	# text can (the review of story 2.7 found the caption had never had to ask).
	var text: String = FileAccess.get_file_as_string("res://watch/night/landing_view.gd")
	_check("mode: landing_view.gd asks CueRules.is_shown() with the toll's own row's class", text.contains(
			"CueRules.is_shown(SoundCues.row(WaveRules.TOLL_SOUND)[SoundCues.CUE_CLASS]"))
	_check("mode: and it never reads TALLY_CHALKED or BELL_STRUCK", not text.contains("Kind.TALLY_CHALKED") and not text.contains("Kind.BELL_STRUCK"))


func _test_the_night_feeds_it() -> void:
	# D12: in the real night screen the board has the first wave's tally after the first tick, and the second's
	# after the second toll.
	var start: StartState = StartState.new()
	var def: NightDef = _def_with(start)
	def.wave_s = 10.0
	def.tolled_waves = 6
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null, FakeSounds.good())
	var port: SubViewport = SubViewport.new()
	port.size = Vector2i(1280, 720)
	root.add_child(port)
	var night: Node = NightScene.instantiate()
	night.call(&"setup", session, def, 1)
	port.add_child(night)
	var view: LandingView = night.get_node("LandingView") as LandingView
	_check("night: before the first tick the board is empty", _strokes(view).is_empty())
	night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: after it, one stroke", _strokes(view).size() == 1, str(_strokes(view).size()))
	for i: int in 689:
		night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: after 690 ticks still one", _strokes(view).size() == 1, str(_strokes(view).size()))
	night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: and one more tick brings the second, with the second toll's last stroke", _strokes(view).size() == 2, str(_strokes(view).size()))
	root.remove_child(port)
	port.free()
