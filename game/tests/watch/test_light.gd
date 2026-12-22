## What is lit, and where the carried flame leans (story 2.7 AC 1, 4; D5, D11; R3; LightRules). Every
## expected number is written out: the lantern the warden carries lights 4 m (GDD Game Mechanics 6,
## GD-44), measured flat; the town gate's light covers the last section and the landing.
##
## The dead are set up by a StartState and ticks, as in every test; the feet and the lantern are
## handed to the pure functions as they are, so one night serves many places.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const IN_THE_LIGHT: NightTypes.CueMode = NightTypes.CueMode.IN_THE_LIGHT
const EVERYWHERE: NightTypes.CueMode = NightTypes.CueMode.EVERYWHERE
const EARS_ONLY: NightTypes.CueMode = NightTypes.CueMode.EARS_ONLY
const HELD: NightTypes.LessonCue = NightTypes.LessonCue.HELD
const REVEALED: NightTypes.LessonCue = NightTypes.LessonCue.REVEALED


func _geometry(sections: int = 6) -> SpanGeometry:
	return _sim_with(_def_with(StartState.new(), sections), 1).geometry


## A night with `warnings`, run for `ticks` ticks.
func _night(warnings: Array[WarningStart], ticks: int) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = warnings
	var sim: NightSim = _sim_with(_def_with(start), 1)
	_advance(sim, ticks)
	return sim


## The lean's target in `sim` for a warden on the centre line at `along` with the lantern in hand.
func _target(sim: NightSim, along: float, mode: NightTypes.CueMode = IN_THE_LIGHT, carried: bool = true) -> int:
	return LightRules.lean_target(sim.dead, Vector3(0.0, 0.0, along - 30.0), carried, mode, sim.geometry)


func _test_the_carried_light() -> void:
	_check("light: the carried lantern reaches 4 m", LightConstants.CARRIED_REACH == 4.0, str(LightConstants.CARRIED_REACH))
	var feet: Vector3 = Vector3(0.7, 0.0, -14.3)
	# Along x, along z, and on two diagonals (3-4-5, and every whole degree round the feet).
	var ways: Array[Vector2] = [Vector2(1.0, 0.0), Vector2(-1.0, 0.0), Vector2(0.0, 1.0), Vector2(0.0, -1.0), Vector2(0.6, 0.8),
			Vector2(-0.8, 0.6)]
	for way: Vector2 in ways:
		var lit: Array[bool] = []
		for metres: float in [3.99, 4.0, 4.01]:
			lit.append(LightRules.in_carried_light(feet + Vector3(way.x * metres, 0.0, way.y * metres), feet, true))
		_check("light: toward %s, 3.99 m and 4.0 m from the feet are lit and 4.01 m is dark" % way, lit == [true, true, false], str(lit))
	var dark_at_4: int = 0
	var lit_past_4: int = 0
	for degree: int in 360:
		var way: Vector2 = Vector2.from_angle(deg_to_rad(degree))
		if not LightRules.in_carried_light(feet + Vector3(way.x * 4.0, 0.0, way.y * 4.0), feet, true):
			dark_at_4 += 1
		if LightRules.in_carried_light(feet + Vector3(way.x * 4.001, 0.0, way.y * 4.001), feet, true):
			lit_past_4 += 1
	_check("light: exactly 4.0 m is lit in every one of 360 directions, and 4.001 m in none", dark_at_4 == 0 and lit_past_4 == 0,
			"%d dark at 4.0, %d lit at 4.001" % [dark_at_4, lit_past_4])
	# Height is not read (R3: flat).
	_check("light: a point 4 m up over the feet is lit, and one 9 m up", LightRules.in_carried_light(feet + Vector3(0.0, 4.0, 0.0), feet, true)
			and LightRules.in_carried_light(feet + Vector3(0.0, 9.0, 0.0), feet, true))
	_check("light: a point 3 m down under a spot 5 m off is dark",
			not LightRules.in_carried_light(feet + Vector3(5.0, -3.0, 0.0), feet, true))
	_check("light: a point 3.9 m off flat is lit though 3 m down and the feet hang 2.4 m down",
			LightRules.in_carried_light(Vector3(0.0, -3.0, -10.0), Vector3(3.9, -2.4, -10.0), true))
	_check("light: with no lantern nothing is lit, the feet's own place neither",
			not LightRules.in_carried_light(feet, feet, false)
			and not LightRules.in_carried_light(feet + Vector3(1.0, 0.0, 0.0), feet, false))


func _test_the_gates_light() -> void:
	# On six sections the last is section 6: along 25 to 30, z -5 to 0; the landing z 0 to 4. On four
	# it is section 4, at the same world places.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var label: String = "gate light, %d sections" % sections
		_check("%s: the middle of the last section is lit (z -2.5)" % label, LightRules.in_gate_light(Vector3(0.0, 0.0, -2.5), g))
		_check("%s: its far edge is lit (z -5)" % label, LightRules.in_gate_light(Vector3(0.0, 0.0, -5.0), g))
		_check("%s: 0.01 m onto the section before it is dark" % label, not LightRules.in_gate_light(Vector3(0.0, 0.0, -5.01), g))
		_check("%s: the span's town end, the landing's middle and its town edge are lit (z 0, 2, 4)" % label,
				LightRules.in_gate_light(Vector3.ZERO, g) and LightRules.in_gate_light(Vector3(0.0, 0.0, 2.0), g)
				and LightRules.in_gate_light(Vector3(0.0, 0.0, 4.0), g))
		_check("%s: 0.01 m beyond the landing is dark" % label, not LightRules.in_gate_light(Vector3(0.0, 0.0, 4.01), g))
		_check("%s: at the rails, x -2.5 and 2.5, it is lit, up and down too" % label,
				LightRules.in_gate_light(Vector3(-2.5, 0.0, -2.5), g) and LightRules.in_gate_light(Vector3(2.5, -2.0, -2.5), g)
				and LightRules.in_gate_light(Vector3(0.0, 4.0, -2.5), g))
		_check("%s: the middle of the first section is dark" % label,
				not LightRules.in_gate_light(Vector3(0.0, 0.0, 2.5 - sections * 5.0), g))


func _test_either_light_is_enough() -> void:
	var g: SpanGeometry = _geometry()
	var mid: Vector3 = Vector3(0.0, 0.0, -15.0)
	_check("lit: by the lantern alone (3 m from the feet mid-span)", LightRules.lit(Vector3(0.0, 0.0, -18.0), mid, true, g))
	_check("lit: by the gate alone, with the lantern 12.5 m off", LightRules.lit(Vector3(0.0, 0.0, -2.5), mid, true, g))
	_check("lit: by the gate with no lantern at all", LightRules.lit(Vector3(0.0, 0.0, -2.5), mid, false, g))
	_check("lit: by both", LightRules.lit(Vector3(0.0, 0.0, -2.5), Vector3(0.0, 0.0, -1.0), true, g))
	_check("lit: by neither, 5 m from the feet mid-span", not LightRules.lit(Vector3(0.0, 0.0, -20.0), mid, true, g))
	_check("lit: 3 m from the feet with no lantern is dark", not LightRules.lit(Vector3(0.0, 0.0, -18.0), mid, false, g))


func _test_many_places() -> void:
	# 2,000 random feet and points against this file's own arithmetic, on the 30 m span: lit within
	# 4 m flat of a carried lantern, or from z -5 to z 4. Places within 1 mm of the reach are left to
	# _test_the_carried_light().
	var g: SpanGeometry = _geometry()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 27
	var wrong: PackedStringArray = []
	var lit_count: int = 0
	var looked: int = 0
	for i: int in 2000:
		var feet: Vector3 = Vector3(rng.randf_range(-2.2, 2.2), rng.randf_range(-2.4, 0.0), rng.randf_range(-30.0, 4.0))
		var point: Vector3 = Vector3(rng.randf_range(-2.5, 2.5), rng.randf_range(-2.0, 4.0),
				clampf(feet.z + rng.randf_range(-8.0, 8.0), -32.0, 4.5))
		var carried: bool = rng.randi_range(0, 3) > 0
		var off: float = Vector2(point.x - feet.x, point.z - feet.z).length()
		if absf(off - 4.0) < 0.001:
			continue
		looked += 1
		var want: bool = (carried and off <= 4.0) or (point.z >= -5.0 and point.z <= 4.0)
		lit_count += 1 if want else 0
		if LightRules.lit(point, feet, carried, g) != want and wrong.size() < 5:
			wrong.append("%s from %s, lantern %s" % [point, feet, carried])
	_check("lit: 2,000 random places agree with this file's own arithmetic", wrong.is_empty() and looked > 1950, str(wrong))
	_check("lit: of them more than 400 are lit and more than 400 dark", lit_count > 400 and looked - lit_count > 400,
			"%d of %d" % [lit_count, looked])


func _test_the_lean_takes_the_nearest_in_the_light() -> void:
	# A Diver over section 3: its point is the deck's middle, along 12.5.
	var one: NightSim = _night([WarningStart.diver(3, 0)], 1)
	_check("lean: a warning 3.5 m off is the target", _target(one, 16.0) == 1, str(_target(one, 16.0)))
	_check("lean: at 4.0 m it still is", _target(one, 16.5) == 1)
	_check("lean: at 4.5 m there is none", _target(one, 17.0) == 0, str(_target(one, 17.0)))
	_check("lean: with no lantern there is none, right under the cry neither", _target(one, 16.0, IN_THE_LIGHT, false) == 0
			and _target(one, 12.5, IN_THE_LIGHT, false) == 0 and _target(one, 12.5, EVERYWHERE, false) == 0)
	_check("lean: nobody among the dead, no target", LightRules.lean_target([], Vector3.ZERO, true, IN_THE_LIGHT, one.geometry) == 0)
	# Two: Divers over sections 3 and 4 (along 12.5 and 17.5), due on 0 and 90.
	var two: NightSim = _night([WarningStart.diver(3, 0), WarningStart.diver(4, 90)], 91)
	_check("lean: two of the dead are in their warning", two.dead.size() == 2)
	_check("lean: of two in the light, the nearer: from along 14.8 the first, from 15.2 the second",
			_target(two, 14.8) == 1 and _target(two, 15.2) == 2, "%d %d" % [_target(two, 14.8), _target(two, 15.2)])
	_check("lean: of two equally near (2.5 m each, from along 15) the one with the lower id", _target(two, 15.0) == 1)
	var turned: Array[DeadState] = [two.dead[1], two.dead[0]]
	_check("lean: the lower id, not the first in the list", LightRules.lean_target(turned, Vector3(0.0, 0.0, -15.0), true,
			IN_THE_LIGHT, two.geometry) == 1)
	# By flat distance to the cue's own point: a rail's is at the deck's edge. From (2, along 12.5) the
	# right rail of section 3 is 0.5 m off and the deck's middle 2 m.
	var rail: NightSim = _night([WarningStart.diver(3, 0), WarningStart.grappler(3, RIGHT, 90)], 91)
	_check("lean: from beside the right rail, the Grappler under it and not the Diver over the deck",
			LightRules.lean_target(rail.dead, Vector3(2.0, 0.0, -17.5), true, IN_THE_LIGHT, rail.geometry) == 2)
	# A nest is judged at the span's end, not at the pier's centre 2 m beyond it: from along 3.9 lit.
	var nest: NightSim = _night([WarningStart.nest(FAR, 0)], 1)
	_check("lean: a nest in the far pier is the target from 3.9 m off the span's end, and not from 4.1 m",
			_target(nest, 3.9) == 1 and _target(nest, 4.1) == 0)


func _test_the_gates_light_does_not_lean_a_flame() -> void:
	# A Diver over the last section, lit by the gate: from mid-span it is 12.5 m off.
	var sim: NightSim = _night([WarningStart.diver(6, 0)], 1)
	_check("lean: a warning in the gate's light is lit", LightRules.lit(Vector3(0.0, 0.0, -2.5), Vector3(0.0, 0.0, -15.0), true, sim.geometry))
	_check("lean: and is no target from mid-span: the lantern's own light counts, not the gate's", _target(sim, 15.0) == 0)
	_check("lean: it is one from 3 m off", _target(sim, 24.5) == 1)


func _test_the_lean_by_mode_and_lesson_state() -> void:
	# Everywhere: the nearest cry anywhere. Divers over sections 1 and 6 from along 14: 11.5 and 13.5 m.
	var far_off: NightSim = _night([WarningStart.diver(6, 0), WarningStart.diver(1, 90)], 91)
	_check("lean: In the light neither far warning is a target", _target(far_off, 14.0) == 0)
	_check("lean: Everywhere takes the nearest of all, however far", _target(far_off, 14.0, EVERYWHERE) == 2
			and _target(far_off, 16.0, EVERYWHERE) == 1, "%d %d" % [_target(far_off, 14.0, EVERYWHERE), _target(far_off, 16.0, EVERYWHERE)])
	_check("lean: Ears only has none, right under a cry neither", _target(far_off, 2.5, EARS_ONLY) == 0
			and _target(far_off, 14.0, EARS_ONLY) == 0)
	# HELD: the nearer one loses to a farther one that is not. From along 14: section 3's Diver 1.5 m
	# off, section 4's 3.5 m.
	var held: NightSim = _night([WarningStart.diver(3, 0).with_lesson_cue(HELD), WarningStart.diver(4, 90)], 91)
	_check("lean: a nearer HELD cry loses to a farther one", _target(held, 14.0) == 2, str(_target(held, 14.0)))
	_check("lean: a HELD cry alone in the light is no target, in no mode", _target(held, 12.5) == 0
			and _target(_night([WarningStart.diver(3, 0).with_lesson_cue(HELD)], 1), 12.5, EVERYWHERE) == 0)
	# REVEALED: one inside the lantern's light, like any other; not outside it.
	var revealed: NightSim = _night([WarningStart.diver(3, 0).with_lesson_cue(REVEALED)], 1)
	_check("lean: a REVEALED cry 3.5 m off is a target, in Ears only too", _target(revealed, 16.0) == 1
			and _target(revealed, 16.0, EARS_ONLY) == 1)
	_check("lean: a REVEALED cry 4.5 m off is none, but in Everywhere", _target(revealed, 17.0) == 0
			and _target(revealed, 17.0, EARS_ONLY) == 0 and _target(revealed, 17.0, EVERYWHERE) == 1)


func _test_only_a_warning_leans_the_flame() -> void:
	# D9: the phase is asked, so a later phase (epic 3) does not inherit a warning's cue. Only WARNING
	# exists today, so one of the dead in no known phase is built by hand for the pure function.
	var sim: NightSim = _night([WarningStart.diver(3, 0)], 1)
	var other: DeadState = DeadState.new()
	other.id = 7
	other.kind = NightTypes.DeadKind.DIVER
	other.section = 3
	other.ticks_left = 100
	@warning_ignore("int_as_enum_without_match")
	other.phase = -1 as DeadState.Phase
	_check("lean: one of the dead that is not in its warning phase is no target",
			LightRules.lean_target([other], Vector3(0.0, 0.0, -17.5), true, IN_THE_LIGHT, sim.geometry) == 0)


func _test_the_leans_bearing() -> void:
	# Ahead and to the left of the feet: toward -z and -x. (-3, -4) is 5 m: (-0.6, -0.8).
	var feet: Vector3 = Vector3(1.0, 0.0, -10.0)
	var bearing: Vector2 = LightRules.lean_bearing(feet, Vector3(-2.0, 0.0, -14.0))
	_check("bearing: a point 3 m left and 4 m ahead is (-0.6, -0.8), one long", bearing.is_equal_approx(Vector2(-0.6, -0.8))
			and is_equal_approx(bearing.length(), 1.0), str(bearing))
	bearing = LightRules.lean_bearing(Vector3(0.0, -2.4, 0.0), Vector3(2.0, 4.0, 0.0))
	_check("bearing: flat, whatever the heights: a point to the right is (1, 0)", bearing.is_equal_approx(Vector2(1.0, 0.0)), str(bearing))
	_check("bearing: 0.009 m apart, and straight over the feet, there is none", LightRules.lean_bearing(feet, feet + Vector3(0.009, 0.0, 0.0)) == Vector2.ZERO
			and LightRules.lean_bearing(feet, feet + Vector3(0.0, 4.0, 0.0)) == Vector2.ZERO)
	_check("bearing: 0.011 m apart there is one", LightRules.lean_bearing(feet, feet + Vector3(0.011, 0.0, 0.0)).is_equal_approx(Vector2(1.0, 0.0)))
