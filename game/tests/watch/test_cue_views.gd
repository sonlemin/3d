## The cue objects on the bridge (story 2.7 AC 2, 3, 5, 8; D14, D15, D18, D19; CueViews): what is drawn
## is exactly what CueRules lists, on every tick of a scripted night; how each cue moves, written out;
## and that nothing moves or changes faster than 3 times a second. Driven by a StartState, commands and
## ticks, with the span view the ropes belong to. What a person sees is M1 to M5, M8 and M11.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN


## A careless cue view: it reads sim.dead itself and draws a cue for every one of the dead, as a view
## that never asked CueRules would. The check below must catch it.
class Careless:
	extends CueViews

	func _pointers(sim: NightSim) -> Array[CuePointer]:
		var cues: Dictionary[NightTypes.DeadKind, StringName] = {NightTypes.DeadKind.GRAPPLER: &"ropes_shake", NightTypes.DeadKind.DIVER: &"fog_swirls",
				NightTypes.DeadKind.NEST: &"dust_falls", NightTypes.DeadKind.RETURNER: &"ropes_sway"}
		var out: Array[CuePointer] = []
		for one: DeadState in sim.dead:
			var pointer: CuePointer = CuePointer.new()
			pointer.dead_id = one.id
			pointer.cue = cues[one.kind]
			pointer.show = NightTypes.CueShow.SHOWN
			pointer.section = one.section
			pointer.side = one.side
			pointer.pier = one.pier
			pointer.run = DeadRules.warning_ticks(one.kind, sim.ticks) - one.ticks_left
			pointer.left = one.ticks_left
			out.append(pointer)
		return out


## A cue view that draws the pointers it is handed, whatever the night says.
class HandFed:
	extends CueViews
	var fed: Array[CuePointer] = []

	func _pointers(_sim: NightSim) -> Array[CuePointer]:
		return fed


var _span: SpanView
var _cues: CueViews


func _open(careless: bool = false) -> void:
	_span = SpanView.new()
	root.add_child(_span)
	_cues = Careless.new(_span) if careless else CueViews.new(_span)
	root.add_child(_cues)


func _close() -> void:
	_cues.free()
	_span.free()


func _night(warnings: Array[WarningStart], along: float = 15.0, start: StartState = StartState.new()) -> NightSim:
	start.warnings = warnings
	start.warden_along = along
	var def: NightDef = _def_with(start)
	def.carried_lantern = true
	return _sim_with(def, 1)


func _tick(sim: NightSim, ticks: int = 1) -> void:
	for i: int in ticks:
		var events: Array[NightEvent] = sim.advance()
		_span.on_tick(events, sim)
		_cues.on_tick(events, sim)


func _mode(sim: NightSim, mode: NightTypes.CueMode) -> void:
	sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, mode))


## How far the rope of `section`'s `side` rail is from its rest place, in metres to the right.
func _rope_off(sim: NightSim, section: int, side: NightTypes.Side) -> float:
	var rope: Node3D = _span.section_view(section).get_node("RailL" if side == LEFT else "RailR") as Node3D
	return rope.position.x - sim.geometry.rail_box(section, side).get_center().x


## Where a rope is to be `run` ticks into its warning with `left` still to run, in metres to the right:
## D18's formulas written out here, not asked of the view. The shake: 0.06 m at 2.5 a second, swelling
## between 0.6 and 1.0 at 0.7 a second. The sway: 0.10 m to a side at each beat of the tune, a cosine
## between two beats, dying down over the last 30 ticks.
func _want_off(cue: StringName, run: int, left: int) -> float:
	var seconds: float = run / 60.0
	if cue == &"ropes_shake":
		return 0.06 * (0.8 + 0.2 * sin(TAU * 0.7 * seconds)) * sin(TAU * 2.5 * seconds)
	var beats: Array[int] = [0, 51, 93, 153, 198, 258, 309, 351, 411]
	var sides: Array[float] = [0.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0]
	var at: int = 0
	while beats[at + 1] <= run:
		at += 1
	var part: float = (run - beats[at]) / float(beats[at + 1] - beats[at])
	var settle: float = 0.5 - 0.5 * cos(PI * minf(left / 30.0, 1.0))
	return 0.10 * settle * (sides[at] + (sides[at + 1] - sides[at]) * (0.5 - 0.5 * cos(PI * part)))


## What is wrong with what is drawn on this tick against the rule's own list (criterion 8): a name for
## every pointer but one at a rail with no rope; a node for each slat ring, dust line and self-lit rope;
## the look each pointer asks for; every rope with a pointer, and its self-lit copy, where its movement
## has it; and every rope without a pointer at rest.
func _wrong(sim: NightSim) -> PackedStringArray:
	var out: PackedStringArray = []
	var names: Array[StringName] = []
	var nodes: Array[StringName] = []
	# Each rope with a pointer -> the pointer that moves it: the first of the tune's, else the first (D14).
	var roped: Dictionary[Vector2i, CuePointer] = {}
	for one: CuePointer in CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks):
		var cue_name: StringName = StringName("%s_%d" % [one.cue, one.dead_id])
		var self_lit: bool = one.show == NightTypes.CueShow.SELF_LIT
		if one.cue == &"ropes_shake" or one.cue == &"ropes_sway":
			if not sim.span.rail_standing(one.section, one.side) or sim.span.fallen(one.section):
				continue
			var rope: Vector2i = Vector2i(one.section, one.side)
			if not roped.has(rope) or (one.cue == &"ropes_sway" and roped[rope].cue != &"ropes_sway"):
				roped[rope] = one
			if self_lit:
				nodes.append(cue_name)
		else:
			nodes.append(cue_name)
		names.append(cue_name)
		var node: Node = _cues.get_node_or_null(NodePath(cue_name))
		if nodes.has(cue_name) and node != null:
			for piece: Node in node.get_children():
				if _is_self_lit(piece as MeshInstance3D) != self_lit:
					out.append("%s is drawn %s" % [cue_name, "shaded" if self_lit else "self-lit"])
					break
	for rope: Vector2i in roped:
		var want: float = _want_off(roped[rope].cue, roped[rope].run, roped[rope].left)
		if absf(_rope_off(sim, rope.x, rope.y as NightTypes.Side) - want) > 0.00001:
			out.append("the rope of s%d %d is %f off its rest, not %f" % [rope.x, rope.y, _rope_off(sim, rope.x, rope.y as NightTypes.Side), want])
		var copy: Node3D = _cues.get_node_or_null("%s_%d" % [roped[rope].cue, roped[rope].dead_id]) as Node3D
		if copy != null and absf(copy.position.x - want) > 0.00001:
			out.append("the copy of the rope of s%d %d is %f off its rest, not %f" % [rope.x, rope.y, copy.position.x, want])
	if _cues.shown() != names:
		out.append("shown %s, the rule says %s" % [_cues.shown(), names])
	var children: Array[StringName] = []
	for child: Node in _cues.get_children():
		children.append(child.name)
	children.sort()
	nodes.sort()
	if children != nodes:
		out.append("nodes %s, want %s" % [children, nodes])
	for section: int in range(1, sim.span.section_count() + 1):
		for side: NightTypes.Side in [LEFT, RIGHT]:
			if sim.span.rail_standing(section, side) and not sim.span.fallen(section) and not roped.has(Vector2i(section, side)) \
					and absf(_rope_off(sim, section, side)) > 0.000001:
				out.append("the rope of s%d %d is off its rest with no cue" % [section, side])
	return out


## Whether `piece` is drawn unshaded in the one self-lit colour, (0.42, 0.42, 0.45).
func _is_self_lit(piece: MeshInstance3D) -> bool:
	var material: StandardMaterial3D = piece.material_override as StandardMaterial3D
	if material == null:
		material = (piece.mesh as BoxMesh).material as StandardMaterial3D
	return material.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED and material.albedo_color.is_equal_approx(Color(0.42, 0.42, 0.45))


## The scripted night: from along 15, warnings of every kind: a Grappler at section 3's left rail (lit
## at first), a Diver over section 4, a nest in the town pier (the gate's light), a returner under section 2's
## right rail, which has no rope, another at section 3, a HELD one and a REVEALED one. The warden walks toward the
## far pier and back; the mode goes to Everywhere, Ears only and back.
func _script(careless: bool) -> Array:
	_open(careless)
	var start: StartState = StartState.new()
	start.stripped_rails = [Vector2i(2, RIGHT)]
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 5), WarningStart.diver(4, 95), WarningStart.nest(TOWN, 185),
			WarningStart.returner(2, RIGHT, 275), WarningStart.returner(3, RIGHT, 370), WarningStart.diver(6, 580).with_lesson_cue(NightTypes.LessonCue.HELD),
			WarningStart.diver(1, 740).with_lesson_cue(NightTypes.LessonCue.REVEALED)], 15.0, start)
	var broken: PackedStringArray = []
	var seen: Dictionary[StringName, int] = {}
	for tick: int in 900:
		if tick == 100:
			sim.set_move(Vector2(0.0, -1.0))
		elif tick == 220:
			sim.set_move(Vector2(0.0, 1.0))
		elif tick == 340:
			sim.set_move(Vector2.ZERO)
		elif tick == 400:
			_mode(sim, NightTypes.CueMode.EVERYWHERE)
		elif tick == 640:
			_mode(sim, NightTypes.CueMode.EARS_ONLY)
		elif tick == 700:
			_mode(sim, NightTypes.CueMode.IN_THE_LIGHT)
		_tick(sim)
		for cue_name: StringName in _cues.shown():
			seen[cue_name] = seen.get(cue_name, 0) + 1
		var wrong: PackedStringArray = _wrong(sim)
		if not wrong.is_empty() and broken.size() < 5:
			broken.append("tick %d: %s" % [tick, wrong])
	_close()
	return [broken, seen]


func _test_every_cue_is_drawn_exactly_when_the_rule_says() -> void:
	var result: Array = _script(false)
	var broken: PackedStringArray = result[0]
	var seen: Dictionary = result[1]
	_check("drawn: over 900 ticks the view draws exactly what CueRules lists", broken.is_empty(), str(broken))
	_check("drawn: no fault", _faults.total() == 0, str(_faults.codes()))
	# The night had something to draw, and something to leave out: the Grappler, the Diver, the nest and
	# the second returner were seen, and the revealed one; the one at the stripped rail (4) and the held
	# one (6) never.
	_check("drawn: five of the seven were seen, and never the one at a rail with no rope nor the HELD one", seen.size() == 5
			and seen.has(&"ropes_shake_1") and seen.has(&"fog_swirls_2") and seen.has(&"dust_falls_3") and seen.has(&"ropes_sway_5")
			and seen.has(&"fog_swirls_7"), str(seen))
	_check("drawn: the Grappler's was hidden for a part of its 360 ticks, as the lantern went away", (seen.get(&"ropes_shake_1", 0) as int) > 60
			and (seen.get(&"ropes_shake_1", 0) as int) < 330, str(seen))


func _test_a_view_that_ignores_the_rule_is_caught() -> void:
	# The Diver over section 4 is 2.5 m ahead of along 15. The warden walks away from it from tick 100, 0.0583 m
	# a tick: over 4 m off after 26 steps, on tick 125. The Grappler's rope is rightly drawn there.
	var broken: PackedStringArray = _script(true)[0]
	# The list is printed inside another: without the marks it puts round its names.
	var first: String = broken[0].replace("\\", "").replace("\"", "").replace("&", "") if not broken.is_empty() else ""
	_check("caught: a view that draws every one of the dead fails the same check on tick 125, for the Diver's slats", broken.size() == 5
			and first.begins_with("tick 125:") and first.contains("shown [ropes_shake_1, fog_swirls_2], the rule says [ropes_shake_1]")
			and first.contains("nodes [fog_swirls_2], want []"), first)


func _test_it_names_only_what_it_draws() -> void:
	# Each cue the view says it draws (CUES) does draw something when it is listed: a node, or its rope off
	# its rest. A cue it does not know (a deck hook's rattling planks, epic 3) draws nothing, and is not named.
	for cue: StringName in CueViews.CUES + ([&"planks_rattle"] as Array[StringName]):
		_span = SpanView.new()
		root.add_child(_span)
		var view: HandFed = HandFed.new(_span)
		_cues = view
		root.add_child(_cues)
		var one: CuePointer = CuePointer.new()
		one.dead_id = 1
		one.cue = cue
		one.show = NightTypes.CueShow.SHOWN
		one.section = 3
		one.run = 30
		one.left = 100
		view.fed = [one]
		var sim: NightSim = _night([])
		_tick(sim)
		var drawn: bool = _cues.get_child_count() == 1 or absf(_rope_off(sim, 3, LEFT)) > 0.03
		if CueViews.CUES.has(cue):
			_check("named: %s is drawn, and named" % cue, drawn and _cues.shown() == ([StringName("%s_1" % cue)] as Array[StringName]), str(_cues.shown()))
		else:
			_check("named: %s, which this view cannot draw, is neither drawn nor named" % cue, not drawn and _cues.shown().is_empty(), str(_cues.shown()))
		_close()


func _test_shaded_and_self_lit() -> void:
	# D18: SHOWN is an ordinary shaded box; SELF_LIT the same object unshaded in one colour. A Diver over
	# section 3, 2.5 m off; then the same with the warden 12.5 m off, Everywhere.
	_open()
	var sim: NightSim = _night([WarningStart.diver(3, 0)])
	_tick(sim)
	var slats: Node = _cues.get_node_or_null("fog_swirls_1")
	_check("look: five slats, 0.7 x 0.04 x 0.25", slats != null and slats.get_child_count() == 5
			and ((slats.get_child(0) as MeshInstance3D).mesh as BoxMesh).size.is_equal_approx(Vector3(0.7, 0.04, 0.25)))
	var material: StandardMaterial3D = ((slats.get_child(0) as MeshInstance3D).mesh as BoxMesh).material as StandardMaterial3D
	_check("look: SHOWN, they are shaded and pale (0.78, 0.78, 0.8)", material.shading_mode == BaseMaterial3D.SHADING_MODE_PER_PIXEL
			and material.albedo_color.is_equal_approx(Color(0.78, 0.78, 0.8)) and (slats.get_child(0) as MeshInstance3D).material_override == null)
	_check("look: over the deck's middle, 2.4 m up", (slats as Node3D).position.is_equal_approx(Vector3(0.0, 2.4, -17.5)))
	_close()
	_open()
	sim = _night([WarningStart.diver(1, 0), WarningStart.grappler(1, LEFT, 90), WarningStart.nest(FAR, 180)])
	_mode(sim, NightTypes.CueMode.EVERYWHERE)
	_tick(sim, 193)
	_check("look: Everywhere, three far cues are drawn self-lit", _cues.shown() == [&"fog_swirls_1", &"ropes_shake_2", &"dust_falls_3"]
			and _cues.get_child_count() == 3, str(_cues.shown()))
	var all_lit: bool = true
	for node: Node in _cues.get_children():
		for piece: Node in node.get_children():
			all_lit = all_lit and _is_self_lit(piece as MeshInstance3D)
	_check("look: every piece of them in the one self-lit colour", all_lit)
	# The rope's copy hides the rope: at its place, moved as it is, 4 mm thicker each way.
	var copy: MeshInstance3D = _cues.get_node("ropes_shake_2").get_child(0) as MeshInstance3D
	var rope: MeshInstance3D = _span.section_view(1).get_node("RailL") as MeshInstance3D
	var at: Vector3 = (_cues.get_node("ropes_shake_2") as Node3D).position + copy.position
	_check("look: the self-lit rope lies on the rope, moved with it, and covers it", at.is_equal_approx(rope.position)
			and absf(_rope_off(sim, 1, LEFT)) > 0.01 and ((copy.mesh as BoxMesh).size - (rope.mesh as BoxMesh).size).is_equal_approx(Vector3.ONE * 0.004),
			"%s %s" % [at, rope.position])
	# Back In the light: far off, all three go within the tick, and the rope is at rest.
	_mode(sim, NightTypes.CueMode.IN_THE_LIGHT)
	_tick(sim)
	_check("look: back In the light nothing is drawn and the rope is at rest", _cues.shown().is_empty() and _cues.get_child_count() == 0
			and absf(_rope_off(sim, 1, LEFT)) < 0.000001)
	_close()


func _test_a_piece_keeps_its_glow_and_changes_with_the_mode() -> void:
	# Everywhere, walking up to a Diver over section 3 from along 18 (5.5 m off) to 3.2 m: self-lit all the
	# way, also where the lantern's light begins (Sonlm, 2026-12-22). Then In the light: the same node,
	# shaded; and Everywhere again: self-lit.
	_open()
	var sim: NightSim = _night([WarningStart.diver(3, 0)], 18.0)
	_mode(sim, NightTypes.CueMode.EVERYWHERE)
	_tick(sim)
	var piece: MeshInstance3D = _cues.get_node("fog_swirls_1").get_child(2) as MeshInstance3D
	var glows: bool = _is_self_lit(piece)
	sim.set_move(Vector2(0.0, -1.0))
	for i: int in 40:
		_tick(sim)
		glows = glows and _is_self_lit(piece)
	_check("change: Everywhere it is self-lit from 5.5 m off to 3.2 m", glows and LightRules.lit(Vector3(0.0, 0.0, -17.5), sim.warden.position,
			true, sim.geometry), str(sim.warden.position))
	sim.set_move(Vector2.ZERO)
	_mode(sim, NightTypes.CueMode.IN_THE_LIGHT)
	_tick(sim)
	_check("change: In the light the same piece is shaded", is_instance_valid(piece) and _cues.get_node("fog_swirls_1").get_child(2) == piece
			and not _is_self_lit(piece))
	_mode(sim, NightTypes.CueMode.EVERYWHERE)
	_tick(sim)
	_check("change: and Everywhere again it glows", _cues.get_node("fog_swirls_1").get_child(2) == piece and _is_self_lit(piece))
	_close()


func _test_the_ropes_shake() -> void:
	# 0.06 m x sin(TAU x 2.5 x t) x (0.8 + 0.2 x sin(TAU x 0.7 x t)), t = run / 60. A quarter of a shake is
	# 6 ticks: 0.06 x (0.8 + 0.2 x 0.4258) = 0.0531. Half is 12: 0. Three quarters 18: -0.06 x 0.9937.
	_check("shake: run 0 is at rest", absf(CueViews.shake_at(0)) < 0.000001)
	_check("shake: run 6 is 0.0531 m to the right, 12 at rest, 18 at 0.0596 to the left", absf(CueViews.shake_at(6) - 0.0531) < 0.0001
			and absf(CueViews.shake_at(12)) < 0.0001 and absf(CueViews.shake_at(18) + 0.0596) < 0.0001,
			"%f %f %f" % [CueViews.shake_at(6), CueViews.shake_at(12), CueViews.shake_at(18)])
	_open()
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 4)])
	_tick(sim, 5)
	_check("shake: on the warning's first tick the rope is named and still at rest", _cues.shown() == [&"ropes_shake_1"]
			and absf(_rope_off(sim, 3, LEFT)) < 0.000001)
	_tick(sim, 6)
	_check("shake: 6 ticks in it is 0.0531 m off, its neighbours at rest", absf(_rope_off(sim, 3, LEFT) - 0.0531) < 0.0001
			and _rope_off(sim, 3, RIGHT) == 0.0 and _rope_off(sim, 2, LEFT) == 0.0, str(_rope_off(sim, 3, LEFT)))
	_check("shake: nothing new is drawn: no node", _cues.get_child_count() == 0)
	_tick(sim, 353)
	_check("shake: on the warning's last tick it is still named", _cues.shown() == [&"ropes_shake_1"] and sim.dead.size() == 1)
	_tick(sim)
	_check("shake: the tick the warning ends the rope is put back", _cues.shown().is_empty() and absf(_rope_off(sim, 3, LEFT)) < 0.000001
			and sim.dead.is_empty())
	_close()


func _test_the_ropes_sway_with_the_tune() -> void:
	# At a side on each beat after the first (51 right, 93 left, 153 right, 198 left, 258 right), 0.10 m
	# off, from rest on tick 0; halfway between two beats at the middle.
	var at: Dictionary[int, float] = {0: 0.0, 51: 0.10, 72: 0.0, 93: -0.10, 123: 0.0, 153: 0.10, 198: -0.10, 228: 0.0, 258: 0.10, 309: -0.10,
			# The last half second (30 of the warning's 360 ticks) lets it settle (Sonlm, 2026-12-22): from 330 on.
			# On 320 it is where the beats have it, -0.10 x cos 47.1. On 345 it would be 0.0901 to the right:
			# half of that. On the last tick, 359, 0.0914: 0.0027 of it.
			320: -0.0680, 330: 0.0, 345: 0.0450, 359: 0.0003}
	var wrong: PackedStringArray = []
	for run: int in at:
		if absf(CueViews.sway_at(run, 360 - run) - at[run]) > 0.0001:
			wrong.append("%d: %f" % [run, CueViews.sway_at(run, 360 - run)])
	_check("sway: its place on written-out ticks: a side at each beat of the tune, and at rest as the warning ends", wrong.is_empty(), str(wrong))
	# Eased with a cosine: a quarter of the way from tick 153 (right) to 198 (left) it has made
	# (1 - cos 45) / 2 of the way; it never jumps: no tick moves it 1.2 cm, nor does the one after the last,
	# on which the rope is put back to its rest.
	var biggest: float = absf(CueViews.sway_at(359, 1))
	for run: int in range(1, 360):
		biggest = maxf(biggest, absf(CueViews.sway_at(run, 360 - run) - CueViews.sway_at(run - 1, 361 - run)))
	_check("sway: it never jumps, its end included (under 1.2 cm a tick)", biggest < 0.012 and biggest > 0.004, str(biggest))
	_open()
	var sim: NightSim = _night([WarningStart.returner(3, RIGHT, 0)])
	_tick(sim, 52)
	_check("sway: the returner's rope, 51 ticks in, is 0.10 m to the right", _cues.shown() == [&"ropes_sway_1"]
			and absf(_rope_off(sim, 3, RIGHT) - 0.10) < 0.0001, str(_rope_off(sim, 3, RIGHT)))
	_tick(sim, 258)
	_check("sway: it sways on under the straining rope: 309 ticks in, 0.10 m to the left", absf(_rope_off(sim, 3, RIGHT) + 0.10) < 0.0001)
	_tick(sim, 50)
	_check("sway: on the warning's last tick it is within a millimetre of its rest", sim.dead.size() == 1 and _cues.shown() == [&"ropes_sway_1"]
			and absf(_rope_off(sim, 3, RIGHT)) < 0.001, str(_rope_off(sim, 3, RIGHT)))
	_tick(sim)
	_check("sway: and then at rest", sim.dead.is_empty() and _cues.shown().is_empty() and absf(_rope_off(sim, 3, RIGHT)) < 0.000001)
	_close()


func _test_two_under_one_rope() -> void:
	# D14: a Grappler and the returner under one rail: the rope sways, whichever came first, by the
	# returner's own run; and both cues are named.
	for tune_first: bool in [true, false]:
		_open()
		var pair: Array[WarningStart] = [WarningStart.returner(3, LEFT, 0), WarningStart.grappler(3, LEFT, 90)]
		if not tune_first:
			pair = [WarningStart.grappler(3, LEFT, 0), WarningStart.returner(3, LEFT, 90)]
		var sim: NightSim = _night(pair)
		_tick(sim, 154 if tune_first else 142)
		# Tune first: run 153, right. Tune second: run 51, right. The shake would be under 0.06 m.
		_check("two: %s first: the rope sways" % ("the tune" if tune_first else "the whisper"), absf(_rope_off(sim, 3, LEFT) - 0.10) < 0.0001,
				str(_rope_off(sim, 3, LEFT)))
		_check("two: both are named", _cues.shown() == ([&"ropes_sway_1", &"ropes_shake_2"] if tune_first else [&"ropes_shake_1", &"ropes_sway_2"]),
				str(_cues.shown()))
		_close()


func _test_a_cry_at_a_rail_with_no_rope() -> void:
	# D15, DW-80: nothing is drawn, In the light and self-lit, and nothing is reported. A stripped rail and
	# a fallen section. The rule itself lists them.
	var start: StartState = StartState.new()
	start.stripped_rails = [Vector2i(3, LEFT)]
	start.fallen = [2]
	_open()
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.grappler(2, RIGHT, 90)], 15.0, start)
	_tick(sim, 97)
	var listed: Array[CuePointer] = CueRules.pointers(sim.dead, sim.warden.position, true, sim.cue_mode, sim.geometry, sim.ticks)
	_check("no rope: In the light the rule lists the near one, shown, and the view draws nothing", sim.dead.size() == 2 and listed.size() == 1
			and listed[0].show == NightTypes.CueShow.SHOWN and _cues.shown().is_empty() and _cues.get_child_count() == 0, str(_cues.shown()))
	_mode(sim, NightTypes.CueMode.EVERYWHERE)
	_tick(sim)
	listed = CueRules.pointers(sim.dead, sim.warden.position, true, sim.cue_mode, sim.geometry, sim.ticks)
	_check("no rope: Everywhere it lists both, self-lit", listed.size() == 2 and listed[0].show == NightTypes.CueShow.SELF_LIT
			and listed[1].show == NightTypes.CueShow.SELF_LIT)
	_check("no rope: the view draws neither, and reports no fault", _cues.shown().is_empty() and _cues.get_child_count() == 0
			and _faults.total() == 0, str(_cues.shown()))
	_close()


func _test_a_rope_stripped_under_its_cue() -> void:
	# The rope is taken in the middle of its warning (a 3 s strip, 180 ticks, through the hands): the
	# cue goes with it, and nothing is reported.
	_open()
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)], 12.5)
	# To x -1.46, the left rail 1.04 m off and 0.6 m under the eye.
	sim.set_move(Vector2(-1.0, 0.0))
	sim.set_view(PI / 2.0, -0.52)
	_tick(sim, 25)
	sim.set_move(Vector2.ZERO)
	_tick(sim)
	_check("stripped: at first the rope shakes, and the eye is on it", _cues.shown() == [&"ropes_shake_1"]
			and sim.look.kind == LookTarget.Kind.RAIL, str(sim.look.kind))
	sim.command(NightCommand.press(NightTypes.HandInput.ROPE))
	_tick(sim, 185)
	_check("stripped: once the rope is in the hand, with the warning still running, its cue is gone", not sim.span.rail_standing(3, LEFT)
			and sim.dead.size() == 1 and _cues.shown().is_empty() and _faults.total() == 0, "%s %s" % [_cues.shown(), _faults.codes()])
	_close()


func _test_the_slats_turn() -> void:
	# On a ring 1 m round the deck's middle, a fifth of a turn apart, 0.2 turns a second: slat 0 is at
	# +x on run 0 and a quarter turn on at run 75 (1.25 s); slat 1 is 72 degrees on.
	var first: Vector3 = CueViews.slat_place(0, 0).origin
	_check("slats: on run 0 the first is 1 m to the right, level", first.is_equal_approx(Vector3(1.0, 0.0, 0.0)), str(first))
	first = CueViews.slat_place(75, 0).origin
	_check("slats: on run 75, a quarter turn on: 1 m toward the town, 0.1 m up", first.is_equal_approx(Vector3(0.0, 0.1, 1.0)), str(first))
	first = CueViews.slat_place(300, 0).origin
	_check("slats: on run 300 it is back", first.is_equal_approx(Vector3(1.0, 0.0, 0.0)), str(first))
	first = CueViews.slat_place(0, 1).origin
	_check("slats: the second stands 72 degrees on", first.is_equal_approx(Vector3(0.309017, 0.0951057, 0.951057)), str(first))
	_check("slats: each lies along the ring: on run 0 the first's long side points along z", absf(CueViews.slat_place(0, 0).basis.x.z) > 0.9999)
	_open()
	var sim: NightSim = _night([WarningStart.diver(3, 0)])
	_tick(sim, 76)
	var node: Node3D = _cues.get_node("fog_swirls_1") as Node3D
	_check("slats: the view puts them there: 75 ticks in the first is at (0, 2.5, 1 m toward the town of the deck's middle)",
			(node.position + (node.get_child(0) as Node3D).position).is_equal_approx(Vector3(0.0, 2.5, -16.5)))
	_close()


func _test_the_dust_falls() -> void:
	# A piece falls its height in 2.2 s (132 ticks), 1 - p x p of it left; the next is 0.37 of a fall on.
	_check("dust: piece 0 is at the top on run 0, at 3/4 of its height halfway (66), and starts again on 132",
			CueViews.dust_height(0, 0) == 1.0 and absf(CueViews.dust_height(66, 0) - 0.75) < 0.0001
			and CueViews.dust_height(131, 0) < 0.02 and absf(CueViews.dust_height(132, 0) - 1.0) < 0.0001,
			"%f %f %f" % [CueViews.dust_height(66, 0), CueViews.dust_height(131, 0), CueViews.dust_height(132, 0)])
	_check("dust: piece 1 is 0.37 of a fall on: 0.8631 of its height on run 0", absf(CueViews.dust_height(0, 1) - 0.8631) < 0.0001)
	# The far pier's: 12 pieces from 3 m up, 0.1 m in front of the wall. The town's: 8 from 3.2 m.
	_open()
	var sim: NightSim = _night([WarningStart.nest(FAR, 0), WarningStart.nest(TOWN, 90)], 2.0)
	_tick(sim, 157)
	var far_dust: Node = _cues.get_node_or_null("dust_falls_1")
	var town_dust: Node = _cues.get_node_or_null("dust_falls_2")
	_check("dust: twelve pieces at the far pier, eight at the gate", far_dust != null and town_dust != null and far_dust.get_child_count() == 12
			and town_dust.get_child_count() == 8)
	# Run 156 of the first: 24 ticks into its second fall: p = 0.1818, 0.9669 x 3 m = 2.9008. Run 66 of the
	# second: 0.75 x 3.2 = 2.4.
	var piece: Vector3 = (far_dust.get_child(0) as Node3D).position
	_check("dust: the first piece at the far pier is at (-2.2, 2.9008, -29.9)", piece.distance_to(Vector3(-2.2, 2.9008, -29.9)) < 0.001, str(piece))
	piece = (town_dust.get_child(0) as Node3D).position
	_check("dust: the first piece at the gate is at (-2.205, 2.4, 3.3)", piece.distance_to(Vector3(-2.205, 2.4, 3.3)) < 0.001, str(piece))
	var inside: bool = true
	for child: Node in far_dust.get_children():
		inside = inside and (child as Node3D).position.y >= -0.0001 and (child as Node3D).position.y <= 3.0001
	_check("dust: every piece is between the deck and the wall's top", inside)
	_check("dust: shaded, (0.7, 0.68, 0.64), 0.1 m across", (((far_dust.get_child(0) as MeshInstance3D).mesh as BoxMesh).material as StandardMaterial3D)
			.albedo_color.is_equal_approx(Color(0.7, 0.68, 0.64)) and not _is_self_lit(far_dust.get_child(0) as MeshInstance3D)
			and ((far_dust.get_child(0) as MeshInstance3D).mesh as BoxMesh).size.is_equal_approx(Vector3.ONE * 0.1))
	_close()


func _test_nothing_is_faster_than_three_a_second() -> void:
	# AC 5, NFR17. Every constant of the view that is a rate ends in _HZ and is a whole cycle's; the
	# dust's fall and the tune's beats are lengths. Counted in whole cycles throughout (D18): a rope out
	# and back, a slat once round, a piece of dust from its place to its place. That nothing changes its
	# brightness is held in test_night_look.gd, over whole warnings and with the lantern and the gate.
	var constants: Dictionary = (CueViews as Script).get_script_constant_map()
	var rates: PackedStringArray = []
	var fast: PackedStringArray = []
	for constant_name: String in constants:
		if constant_name.ends_with("_HZ"):
			rates.append(constant_name)
			if (constants[constant_name] as float) > 3.0:
				fast.append(constant_name)
	rates.sort()
	_check("comfort: the view's rates are SHAKE_HZ, SHAKE_SWELL_HZ and SWIRL_HZ, none over 3 a second",
			rates == PackedStringArray(["SHAKE_HZ", "SHAKE_SWELL_HZ", "SWIRL_HZ"]) and fast.is_empty(), "%s %s" % [rates, fast])
	_check("comfort: they are 2.5, 0.7 and 0.2", CueViews.SHAKE_HZ == 2.5 and CueViews.SHAKE_SWELL_HZ == 0.7 and CueViews.SWIRL_HZ == 0.2)
	# The slats look alike, so for the eye the ring repeats when the next one takes a slat's place: 5 x 0.2
	# = once a second, where one slat goes round in 5 s.
	_check("comfort: the ring of slats looks the same again at most 3 times a second", CueViews.SLAT_COUNT * CueViews.SWIRL_HZ <= 3.0)
	_check("comfort: a piece of dust falls for 2.2 s, a third of a second or more", CueViews.DUST_FALL_S == 2.2 and CueViews.DUST_FALL_S >= 1.0 / 3.0)
	# The sway goes out and back over two beats: the two shortest in a row are 42 and 45 ticks or more.
	var shortest: int = 1000
	var ticks: Array[int] = TuneBeats.TICKS.duplicate()
	ticks.append(TuneBeats.PHRASE_TICKS)
	for i: int in range(1, ticks.size()):
		shortest = mini(shortest, ticks[i] - ticks[i - 1])
	_check("comfort: the sway's shortest swing is 42 ticks: under one whole cycle a second", shortest == 42, str(shortest))


func _test_two_runs_draw_the_same() -> void:
	# No timer, no random draw: the same night twice, and once with the view fed no tick for a while
	# (a pause, or a missed tick), draws the same pieces at the same places.
	var places: Array[PackedVector3Array] = []
	for run: int in 3:
		_open()
		var sim: NightSim = _night([WarningStart.diver(3, 0), WarningStart.nest(TOWN, 90)])
		var out: PackedVector3Array = []
		for tick: int in 150:
			var events: Array[NightEvent] = sim.advance()
			_span.on_tick(events, sim)
			if run != 2 or tick < 40 or tick > 100:
				_cues.on_tick(events, sim)
		for node: Node in _cues.get_children():
			for piece: Node in node.get_children():
				out.append((node as Node3D).position + (piece as Node3D).position)
		places.append(out)
		_close()
	_check("same: two runs draw 13 pieces at the same places, and so does a view that missed 61 ticks", places[0].size() == 13
			and places[0] == places[1] and places[0] == places[2], str(places[0].size()))


func _test_a_night_with_no_lantern_draws_by_the_gates_light_alone() -> void:
	# The view asks the def whether the warden has a lantern: with none, a Diver 2.5 m off in mid-span
	# draws nothing, and one over the last section is drawn by the gate's light.
	_open()
	var start: StartState = StartState.new()
	start.warden_along = 15.0
	start.warnings = [WarningStart.diver(3, 0), WarningStart.diver(6, 90)]
	var sim: NightSim = _sim_with(_def_with(start), 1)
	_tick(sim, 100)
	_check("no lantern: the near Diver has no sign, the one over the last section has", sim.dead.size() == 2
			and _cues.shown() == [&"fog_swirls_2"] and _cues.get_child_count() == 1, str(_cues.shown()))
	_close()
