## Story 3.0, the small playable loop: a Grappler that arrives, and the trapdoor under it. The numbers are the GDD's,
## written out (Game Mechanics 2 to 4, Enemy Wave Design), in ticks of 1/60 s.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const HAMMER: NightTypes.HandInput = NightTypes.HandInput.HAMMER
const ROPE: NightTypes.HandInput = NightTypes.HandInput.ROPE
const BUILD: NightTypes.HandInput = NightTypes.HandInput.BUILD_TRAPDOOR
## 6 s of warning, 6 s of haul, 12 s along the beams or over a gap, 8 s to build, 6 s to haul up, 0.5 s for a blow.
const WARN: int = 360
const HAUL: int = 360
const PASS: int = 720
const BUILD_TICKS: int = 480
const UP_TICKS: int = 360
const BLOW: int = 30
## Eye to pin from 1 m past the edge: down at it.
const PIN_PITCH: float = -0.85


## A night in which the dead arrive, with `trapdoors` up, the last section's two rails (and `more`) stripped for them.
func _night(trapdoors: Array[int] = [], more: Array[Vector2i] = []) -> NightDef:
	var start: StartState = StartState.new()
	start.stripped_rails = [Vector2i(6, LEFT), Vector2i(6, RIGHT)]
	start.stripped_rails.append_array(more)
	start.trapdoors = trapdoors
	start.warden_along = 21.0
	var def: NightDef = _def_with(start)
	def.dead_arrive = true
	return def


## A Grappler at that rail, warning from tick 0.
func _with(def: NightDef, section: int, side: NightTypes.Side = LEFT, at: int = 0) -> NightDef:
	def.start.warnings.append(WarningStart.grappler(section, side, at))
	return def


func _of(events: Array[NightEvent], kind: NightEvent.Kind) -> Array[NightEvent]:
	return events.filter(func(event: NightEvent) -> bool: return event.kind == kind)


## The tick of the first event of `kind`, -1 for none.
func _when(events: Array[NightEvent], kind: NightEvent.Kind) -> int:
	var found: Array[NightEvent] = _of(events, kind)
	return -1 if found.is_empty() else roundi(found[0].t * 60.0)


func _whole(sim: NightSim) -> bool:
	return sim.span.total(NightTypes.Part.PLANK) == 48 and sim.span.total(NightTypes.Part.ROPE) == 12 and _faults.total() == 0


func _test_a_grappler_arrives() -> void:
	var sim: NightSim = _sim_with(_with(_night(), 5, RIGHT), 1)
	var events: Array[NightEvent] = _advance(sim, WARN + 1)
	_check("arrive: the hook lands 6 s after the warning starts", _when(events, NightEvent.Kind.HOOK_LANDED) == WARN,
			str(_when(events, NightEvent.Kind.HOOK_LANDED)))
	_check("arrive: it hangs from section 5 with a load of 1", sim.dead.size() == 1 and sim.dead[0].phase == DeadState.Phase.HAULING
			and SpanRules.load_on(5, sim.span, sim.dead) == 1.0)
	_check("arrive: its cry slot is free again", sim.voices.values() == [0, 0, 0, 0], str(sim.voices.values()))
	events = _advance(sim, HAUL)
	_check("arrive: it is on the deck after 6 s of haul", _when(events, NightEvent.Kind.CLIMBED_ON_DECK) == WARN + HAUL)
	# From the middle of section 5 it is 7.5 m to the landing: 6.25 s at 1.2 m/s, 375 ticks.
	events = _advance(sim, 380)
	var crossed: int = _when(events, NightEvent.Kind.DEAD_CROSSED)
	_check("arrive: it is in the town 7.5 m later at 1.2 m/s", absi(crossed - (WARN + HAUL + 375)) <= 1, str(crossed))
	_check("arrive: it is gone and one window of 12 is dark", sim.dead.is_empty() and sim.windows_lit == 11
			and _of(events, NightEvent.Kind.DEAD_CROSSED)[0].amount == 11.0)
	_check("arrive: its footfalls sound on the deck", _of(events, NightEvent.Kind.DEAD_STEPPED).size() >= 7)
	_check("arrive: parts whole, no fault", _whole(sim), str(_faults.codes()))


func _test_nothing_arrives_in_an_older_night() -> void:
	var def: NightDef = _with(_night(), 5)
	def.dead_arrive = false
	var sim: NightSim = _sim_with(def, 1)
	var events: Array[NightEvent] = _advance(sim, WARN + 2)
	_check("older: the warning ends and nobody comes", sim.dead.is_empty() and _has(events, NightEvent.Kind.WARNING_ENDED)
			and not _has(events, NightEvent.Kind.HOOK_LANDED))


func _test_the_rail_is_locked() -> void:
	var sim: NightSim = _sim_with(_with(_night(), 4), 1)
	var rail: LookTarget = LookTarget.rail(4, LEFT, 0.5)
	var other: LookTarget = LookTarget.rail(4, RIGHT, 0.5)
	var strip: NightTypes.HandAction = NightTypes.HandAction.STRIP_RAIL
	_advance(sim, 1)
	_check("lock: from the first tick of the warning", HandRules.check(strip, rail, sim.def, sim.span, sim.dead) == NightTypes.Reason.RAIL_LOCKED)
	_check("lock: not the other rail", HandRules.check(strip, other, sim.def, sim.span, sim.dead) == NightTypes.Reason.NONE)
	_advance(sim, WARN + HAUL - 1)
	_check("lock: still, on the last tick of its haul", HandRules.check(strip, rail, sim.def, sim.span, sim.dead) == NightTypes.Reason.RAIL_LOCKED)
	_advance(sim, 1)
	_check("lock: free once it is on the deck", HandRules.check(strip, rail, sim.def, sim.span, sim.dead) == NightTypes.Reason.NONE)


func _test_which_rail() -> void:
	# GD-20: sections 1 to 5, at most 2 hooks a rail, never the same rail twice running unless only one is free.
	var span: SpanState = SpanState.new(6, 8, WatchFaults.new())
	var none: Array[DeadState] = []
	var free: Array[Vector2i] = GrapplerRules.free_rails(span, none, Vector2i.ZERO)
	_check("rail: ten can be hooked, none of section 6", free.size() == 10 and free.all(func(r: Vector2i) -> bool: return r.x <= 5))
	free = GrapplerRules.free_rails(span, none, Vector2i(3, RIGHT))
	_check("rail: not the last one again", free.size() == 9 and not free.has(Vector2i(3, RIGHT)))
	var two: Array[DeadState] = []
	for i: int in 2:
		var one: DeadState = DeadState.new()
		one.section = 2
		two.append(one)
	_check("rail: two hooks fill one", not GrapplerRules.free_rails(span, two, Vector2i.ZERO).has(Vector2i(2, LEFT)))
	var bare: Array[Vector2i] = []
	for n: int in range(1, 6):
		for side: NightTypes.Side in [LEFT, RIGHT]:
			if not (n == 3 and side == LEFT):
				bare.append(Vector2i(n, side))
	var def: NightDef = _night([], bare)
	for i: int in 3:
		def.start.warnings.append(WarningStart.grappler_anywhere(i * 90))
	def.start.planks = {1: 6, 2: 7, 3: 7, 4: 7, 5: 2}
	var sim: NightSim = _sim_with(def, 3)
	var events: Array[NightEvent] = _advance(sim, 181)
	var starts: Array[NightEvent] = _of(events, NightEvent.Kind.WARNING_STARTED)
	_check("rail: the only one is picked twice", starts.size() == 3 and starts[0].section == 3 and starts[1].section == 3
			and starts[0].side == LEFT and starts[1].side == LEFT)
	_check("deck: with none free, the most planks nearest the far pier", starts[2].section == 2, str(starts[2].section))
	events = _advance(sim, WARN)
	_check("deck: its hook tears one plank off", sim.span.planks(2) == 6
			and _of(events, NightEvent.Kind.HOOK_LANDED)[2].amount == 1.0, str(sim.span.planks(2)))
	_check("deck: parts whole, no fault", _whole(sim), str(_faults.codes()))


func _test_seeds_pick_different_rails() -> void:
	var picked: Dictionary[Vector2i, bool] = {}
	for night_seed: int in 40:
		var def: NightDef = _night()
		def.start.warnings.append(WarningStart.grappler_anywhere(0))
		var event: NightEvent = _of(_advance(_sim_with(def, night_seed), 1), NightEvent.Kind.WARNING_STARTED)[0]
		picked[Vector2i(event.section, event.side)] = true
	_check("rail: forty nights use most of the ten rails", picked.size() >= 7, str(picked.keys()))


## Looks at the pin of section 4 from section 5 and presses.
func _at_the_pin(sim: NightSim) -> void:
	sim.set_view(0.0, PIN_PITCH)
	_advance(sim, 1)


func _test_the_blow() -> void:
	var sim: NightSim = _sim_with(_with(_night([4]), 4), 1)
	_at_the_pin(sim)
	_check("pin: it is what is looked at from section 5", sim.look.kind == LookTarget.Kind.PIN and sim.look.section == 4, str(sim.look.values()))
	# On the deck at tick 720; struck a second later.
	_advance(sim, WARN + HAUL + 60 - sim.tick)
	sim.command(NightCommand.press(HAMMER))
	var events: Array[NightEvent] = _advance(sim, 1)
	sim.command(NightCommand.release(HAMMER))
	events.append_array(_advance(sim, BLOW - 1))
	_check("blow: letting go does not stop it, and it has not landed yet", sim.hands.holding() and not sim.span.trap_down(4))
	events = _advance(sim, 1)
	_check("blow: it lands 0.5 s after the press", _when(events, NightEvent.Kind.TRAPDOOR_DROPPED) == WARN + HAUL + 60 + BLOW)
	_check("blow: who stood on it falls", sim.dead.is_empty() and _of(events, NightEvent.Kind.DEAD_FELL).size() == 1
			and _of(events, NightEvent.Kind.TRAPDOOR_DROPPED)[0].amount == 1.0)
	_check("blow: it costs one plank and the section is open", sim.span.planks(4) == 7 and SpanRules.open(4, sim.span)
			and SpanRules.strength(4, sim.span) == 2)
	_check("blow: parts whole, no fault", _whole(sim), str(_faults.codes()))
	sim.command(NightCommand.press(HAMMER))
	events = _advance(sim, 1)
	_check("blow: a sprung trapdoor cannot be struck", _of(events, NightEvent.Kind.REFUSED).size() == 1)


func _test_a_hanging_one_is_not_dropped() -> void:
	var sim: NightSim = _sim_with(_with(_night([4]), 4), 1)
	_at_the_pin(sim)
	_advance(sim, WARN + 60 - sim.tick)
	sim.command(NightCommand.press(HAMMER))
	_advance(sim, BLOW + 1)
	_check("hang: the drop does nothing to one on its hook", sim.span.trap_down(4) and sim.dead.size() == 1)
	var events: Array[NightEvent] = _advance(sim, HAUL)
	_check("hang: it climbs onto the side beams", _has(events, NightEvent.Kind.DEAD_TOOK_BEAMS) and sim.dead[0].phase == DeadState.Phase.EDGING)
	# From the middle of the section: half of the 12 s.
	_check("hang: half the way takes half the time", sim.dead[0].ticks_total == PASS / 2, str(sim.dead[0].ticks_total))


func _test_haul_up_and_drop_from_the_beams() -> void:
	var sim: NightSim = _sim_with(_with(_night([4]), 3), 1)
	_at_the_pin(sim)
	sim.command(NightCommand.press(HAMMER))
	_advance(sim, BLOW + 1)
	# It comes up on 3 at tick 720, walks 2.5 m (125 ticks) and goes along the beams of 4.
	var events: Array[NightEvent] = _advance(sim, 850 - sim.tick)
	_check("beams: it goes round an open section", _has(events, NightEvent.Kind.DEAD_TOOK_BEAMS) and sim.dead[0].section == 4)
	_check("beams: the whole way takes 12 s", sim.dead[0].ticks_total == PASS)
	sim.command(NightCommand.press(ROPE))
	events = _advance(sim, UP_TICKS + 1)
	_check("haul: the right button held 6 s brings it up", _has(events, NightEvent.Kind.TRAPDOOR_HAULED) and not sim.span.trap_down(4)
			and SpanRules.stands(4, sim.span))
	sim.command(NightCommand.release(ROPE))
	sim.command(NightCommand.press(HAMMER))
	events = _advance(sim, BLOW + 1)
	_check("haul: the next drop takes it off the beams", sim.dead.is_empty() and _has(events, NightEvent.Kind.DEAD_FELL))
	_check("haul: two drops cost two planks", sim.span.planks(4) == 6 and _whole(sim))


func _test_build() -> void:
	var more: Array[Vector2i] = [Vector2i(5, LEFT), Vector2i(5, RIGHT)]
	var sim: NightSim = _sim_with(_night([], more), 1)
	_at_the_pin(sim)
	_check("build: section 4 is the one ahead", sim.ahead.kind == LookTarget.Kind.AHEAD and sim.ahead.section == 4)
	sim.command(NightCommand.press(BUILD))
	var events: Array[NightEvent] = _advance(sim, BUILD_TICKS)
	_check("build: not before 8 s", not sim.span.has_trapdoor(4))
	events = _advance(sim, 1)
	_check("build: 8 s and two ropes make a trapdoor, up", _has(events, NightEvent.Kind.TRAPDOOR_BUILT) and sim.span.has_trapdoor(4)
			and not sim.span.trap_down(4) and sim.span.in_hand(NightTypes.Part.ROPE) == 2 and _whole(sim))
	sim.set_view(PI, 0.0)
	_advance(sim, 1)
	_check("build: turned to the town there is no section ahead", sim.ahead.kind == LookTarget.Kind.NONE)


func _test_what_is_refused() -> void:
	var def: NightDef = _night([4])
	def.start.planks = {4: 4}
	var sim: NightSim = _sim_with(def, 1)
	var pin: LookTarget = LookTarget.pin(4, 1.0)
	var strike: NightTypes.HandAction = NightTypes.HandAction.STRIKE_PIN
	var build: NightTypes.HandAction = NightTypes.HandAction.BUILD_TRAPDOOR
	_check("refuse: 4 planks are enough", HandRules.check(strike, pin, sim.def, sim.span) == NightTypes.Reason.NONE)
	_check("refuse: one rig a section", HandRules.check(build, LookTarget.ahead(4), sim.def, sim.span) == NightTypes.Reason.NO_ACTION_HERE)
	_check("refuse: no ropes in hand", HandRules.check(build, LookTarget.ahead(3), sim.def, sim.span) == NightTypes.Reason.NOT_ENOUGH_ROPES)
	_at_the_pin(sim)
	sim.command(NightCommand.press(HAMMER))
	_advance(sim, BLOW + 1)
	sim.command(NightCommand.press(ROPE))
	_advance(sim, UP_TICKS + 1)
	sim.command(NightCommand.release(ROPE))
	sim.command(NightCommand.press(HAMMER))
	var refused: Array[NightEvent] = _of(_advance(sim, 1), NightEvent.Kind.REFUSED)
	_check("refuse: 3 planks cannot be sprung", refused.size() == 1 and refused[0].reason == NightTypes.Reason.TOO_FEW_PLANKS
			and refused[0].id == &"strike_pin" and refused[0].section == 4)


func _test_the_warden_on_it() -> void:
	# GDD Game Mechanics 4: a warden on it when it drops catches the edge and climbs back in 5 s.
	var def: NightDef = _night([4])
	def.start.warden_along = 18.9
	var sim: NightSim = _sim_with(def, 1)
	sim.set_view(PI, PIN_PITCH)
	_advance(sim, 1)
	_check("own: the pin can be struck from its own section", sim.look.kind == LookTarget.Kind.PIN, str(sim.look.values()))
	sim.command(NightCommand.press(HAMMER))
	var events: Array[NightEvent] = _advance(sim, BLOW + 1)
	_check("own: the warden hangs from section 5", _has(events, NightEvent.Kind.WARDEN_CAUGHT)
			and sim.warden.move == WardenState.Move.CLIMBING)
	events = _advance(sim, 300)
	_check("own: and is on it 5 s later", _has(events, NightEvent.Kind.WARDEN_CLIMBED) and WardenRules.can_stand(sim.warden.position, sim))
	_check("own: a down trapdoor is no floor", not WardenRules.can_stand(Vector3(0.0, 0.0, sim.geometry.world_z(17.5)), sim))


func _test_overload() -> void:
	# The third answer: two Grapplers on one plank. Their weight breaks the section and both fall.
	var def: NightDef = _with(_with(_night(), 3, LEFT), 3, RIGHT, 90)
	def.start.planks = {3: 1}
	var sim: NightSim = _sim_with(def, 1)
	var events: Array[NightEvent] = _advance(sim, WARN + 90 + 120 + 2)
	_check("load: the section groans 2 s from the second hook and falls", _when(events, NightEvent.Kind.SECTION_FELL) == WARN + 90 + 120,
			str(_when(events, NightEvent.Kind.SECTION_FELL)))
	_check("load: both fall with it", sim.dead.is_empty() and _of(events, NightEvent.Kind.DEAD_FELL).size() == 2)
	_check("load: parts whole, no fault", _whole(sim), str(_faults.codes()))


func _test_a_section_falls_with_what_is_on_it() -> void:
	# The rig's ropes go with it, and one that still warns under it finds nothing to hook.
	var def: NightDef = _with(_night([3]), 3, LEFT, 60)
	def.start.planks = {3: 4}
	def.start.weights = {3: 5}
	var sim: NightSim = _sim_with(def, 1)
	_advance(sim, 130)
	_check("fell: the trapdoor went with the section", sim.span.fallen(3) and not sim.span.has_trapdoor(3) and _whole(sim))
	_check("fell: one that warns has no body to fall", sim.dead.size() == 1)
	var events: Array[NightEvent] = _advance(sim, WARN)
	_check("fell: its hook finds no rail and it is gone", sim.dead.is_empty() and _has(events, NightEvent.Kind.DEAD_FELL)
			and not _has(events, NightEvent.Kind.HOOK_LANDED))


func _test_a_gap() -> void:
	var def: NightDef = _with(_night(), 3)
	def.start.fallen = [4]
	var sim: NightSim = _sim_with(def, 1)
	var events: Array[NightEvent] = _advance(sim, WARN + HAUL + 130)
	_check("gap: it crosses a fallen section on its hook", _has(events, NightEvent.Kind.DEAD_TOOK_GAP)
			and sim.dead[0].phase == DeadState.Phase.CROSSING and GrapplerRules.load_of(sim.dead[0]) == 0.0)
	var began: int = _when(events, NightEvent.Kind.DEAD_TOOK_GAP)
	_advance(sim, began + PASS + 1 - sim.tick)
	_check("gap: 12 s later it walks section 5", sim.dead[0].section == 5 and sim.dead[0].phase == DeadState.Phase.WALKING)


func _test_the_last_plank_under_it() -> void:
	# GD-68: stripped bare under it, it goes on along the beams from where it is.
	var def: NightDef = _with(_night(), 4)
	def.start.planks = {4: 1}
	def.start.warden_along = 20.4
	var sim: NightSim = _sim_with(def, 1)
	sim.set_view(0.0, -0.95)
	_advance(sim, WARN + HAUL - 100)
	sim.command(NightCommand.press(HAMMER))
	var events: Array[NightEvent] = _advance(sim, 122)
	_check("bare: the last plank was taken", _has(events, NightEvent.Kind.PLANK_STRIPPED), str(sim.look.values()))
	_check("bare: it is on the side beams", sim.dead.size() == 1 and sim.dead[0].phase == DeadState.Phase.EDGING
			and sim.dead[0].ticks_total * 2 < PASS, str(sim.dead[0].ticks_total if not sim.dead.is_empty() else -1))


func _test_never_the_same_rail_twice_running() -> void:
	# GD-20, with two rails free and room for two hooks on each: they take turns, whatever the seed.
	var start: StartState = StartState.new()
	for n: int in range(1, 7):
		for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
			if n != 3:
				start.stripped_rails.append(Vector2i(n, side))
	for tick: int in [0, 100, 200, 300]:
		start.warnings.append(WarningStart.grappler_anywhere(tick))
	var def: NightDef = _def_with(start, 6)
	def.dead_arrive = true
	var wrong: Array[Array] = []
	for night_seed: int in range(1, 11):
		var sim: NightSim = _sim_with(def, night_seed)
		_advance(sim, 302)
		var sides: Array[int] = []
		for one: DeadState in sim.dead:
			sides.append(one.side)
		if sides.size() != 4 or sides[0] == sides[1] or sides[1] == sides[2] or sides[2] == sides[3]:
			wrong.append(sides)
	_check("rail: with two free, four take turns on ten seeds", wrong.is_empty(), str(wrong))


func _test_on_the_side_beam() -> void:
	# Section 3 has no planks: who climbs up there stands on the beam, 0.3 m in from the 5 m deck's edge.
	var start: StartState = StartState.new()
	start.planks = {3: 0}
	start.warnings = [WarningStart.grappler(3, NightTypes.Side.LEFT, 0)]
	var def: NightDef = _def_with(start, 6)
	def.dead_arrive = true
	var sim: NightSim = _sim_with(def, 1)
	_advance(sim, 730)
	_check("beams: it goes along its own side's beam", sim.dead.size() == 1 and sim.dead[0].phase == DeadState.Phase.EDGING
			and absf(sim.dead[0].x + 2.2) < 0.001, str(sim.dead[0].x if not sim.dead.is_empty() else 0.0))
