## What a Grappler does once its warning is over (GDD Game Mechanics 2 and 3; story 3.0, the small playable version of
## stories 3.1, 3.2 and 3.9): its hook lands, it hauls itself up, walks to the town, goes along the side beams of an open
## section and over the gap of a fallen one, and falls. DeadRules owns the warning and the list of the dead; it asks this
## for every one that has a body. Only in a night whose def says the dead arrive (NightDef.dead_arrive).
##
## Whatever falls is gone until dawn (GD-13): it leaves `sim.dead` where it falls. Nobody falls inside tick(), while
## DeadRules walks that list.
class_name GrapplerRules
extends RefCounted

## Their rows in content/sound_cues.gd.
const HOOK_SOUND: StringName = &"hook_lands"
const STEP_SOUND: StringName = &"deck_step"


## Pure: its load on its section: from the moment its hook lands, but none over a gap, where there is no section.
static func load_of(dead: DeadState) -> float:
	if not dead.has_body() or dead.phase == DeadState.Phase.CROSSING:
		return 0.0
	return DeadConstants.GRAPPLER_LOAD


## Pure: who stands on section `n`: walking its deck or edging along its beams. One that hangs from a hook does not.
static func standing_on(n: int, dead: Array[DeadState]) -> Array[DeadState]:
	return dead.filter(func(one: DeadState) -> bool: return one.section == n \
			and (one.phase == DeadState.Phase.WALKING or one.phase == DeadState.Phase.EDGING))


## Pure: the hooks at that rail, counting a warning that has started under it (GD-20).
static func hooks_at(section: int, side: NightTypes.Side, dead: Array[DeadState]) -> int:
	var count: int = 0
	for one: DeadState in dead:
		var at_a_rail: bool = one.kind == NightTypes.DeadKind.GRAPPLER or one.kind == NightTypes.DeadKind.RETURNER
		if at_a_rail and not one.deck_hook and one.section == section and one.side == side \
				and (one.phase == DeadState.Phase.WARNING or one.phase == DeadState.Phase.HAULING):
			count += 1
	return count


## Pure: a rail is locked from the start of a Grappler's warning under it until that Grappler is on the deck or fell.
static func rail_locked(section: int, side: NightTypes.Side, dead: Array[DeadState]) -> bool:
	return hooks_at(section, side, dead) > 0


## Pure: the rails (section, side) a new Grappler can hook: standing, on every section but the last, with room for one
## more hook, and not `last` unless it is the only one (GD-20).
static func free_rails(span: SpanState, dead: Array[DeadState], last: Vector2i) -> Array[Vector2i]:
	var free: Array[Vector2i] = []
	for n: int in range(1, span.section_count()):
		for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
			if span.rail_standing(n, side) and hooks_at(n, side, dead) < DeadConstants.HOOKS_PER_RAIL:
				free.append(Vector2i(n, side))
	if free.size() > 1:
		free.erase(last)
	return free


## Pure: the section whose deck a Grappler with no free rail hooks: the one with the most planks, the nearer the far pier
## of equals; the last section only when no other has planks; 0 when nothing has.
static func deck_to_hook(span: SpanState) -> int:
	var best: int = 0
	var most: int = 0
	for n: int in range(1, span.section_count()):
		if not span.fallen(n) and span.planks(n) > most:
			best = n
			most = span.planks(n)
	return best if best > 0 else span.section_count()


## Picks the place of a Grappler whose warning starts: a free rail, else a deck's edge. The night's own dice.
static func pick_rail(dead: DeadState, sim: NightSim) -> void:
	var free: Array[Vector2i] = free_rails(sim.span, sim.dead, sim.last_rail)
	if not free.is_empty():
		var rail: Vector2i = free[sim.rng.randi_range(0, free.size() - 1)]
		dead.section = rail.x
		dead.side = rail.y as NightTypes.Side
		return
	dead.deck_hook = true
	dead.section = deck_to_hook(sim.span)
	dead.side = sim.rng.randi_range(0, 1) as NightTypes.Side


## Its warning is over: the hook lands and it hangs from it. Returns false when there is nothing to hook any more (the
## section fell under the warning): then it falls. A hook on the deck tears one plank off as it lands.
static func land_hook(dead: DeadState, sim: NightSim) -> bool:
	dead.along = sim.geometry.section_start(dead.section) + SpanConstants.SECTION_LENGTH / 2.0
	dead.x = sim.geometry.rail_box(dead.section, dead.side).get_center().x
	if sim.span.fallen(dead.section):
		sim.emit(_event(NightEvent.Kind.DEAD_FELL, dead))
		return false
	dead.phase = DeadState.Phase.HAULING
	dead.ticks_total = sim.ticks.grappler_haul
	dead.ticks_left = dead.ticks_total
	var event: NightEvent = _event(NightEvent.Kind.HOOK_LANDED, dead)
	event.level = DeadRules.level_of(dead.kind)
	event.sound = HOOK_SOUND
	if dead.deck_hook and sim.span.planks(dead.section) > 0:
		SpanRules.move_parts(NightTypes.Part.PLANK, 1, PartPlace.deck(dead.section), PartPlace.lost(), sim)
		event.amount = 1
	sim.emit(event)
	return true


## One tick of one that has a body (step 6).
static func tick(dead: DeadState, sim: NightSim) -> void:
	match dead.phase:
		DeadState.Phase.HAULING:
			dead.ticks_left -= 1
			if dead.ticks_left <= 0:
				_climb_on_deck(dead, sim)
		DeadState.Phase.WALKING:
			_walk(dead, sim)
		DeadState.Phase.EDGING, DeadState.Phase.CROSSING:
			dead.ticks_left -= 1
			var end: float = sim.geometry.section_end(dead.section)
			dead.along = lerpf(end, dead.from_along, float(dead.ticks_left) / maxi(dead.ticks_total, 1))
			if dead.ticks_left <= 0:
				dead.along = end
				_enter(dead, dead.section + 1, sim)


## Everyone who stands on section `n` falls (a trapdoor's drop; GDD: "Everything on the section falls").
static func fall_from(n: int, sim: NightSim) -> void:
	_fall(standing_on(n, sim.dead), sim)


## After the span changed (ConsequenceRules): who was on a fallen section falls with it, hanging or standing; one over a
## gap or still warning does not. Who walks a section whose last plank went goes on along its side beams, toward the
## town, in the share of the crossing's time that the way left is of the section (GD-68).
static func settle_footing(sim: NightSim) -> void:
	if sim.dead.is_empty():
		return
	_fall(sim.dead.filter(func(one: DeadState) -> bool: return load_of(one) > 0.0 and one.section > 0 \
			and sim.span.fallen(one.section)), sim)
	for dead: DeadState in sim.dead:
		if dead.phase == DeadState.Phase.WALKING and dead.section > 0 and SpanRules.open(dead.section, sim.span):
			_take_beams(dead, sim)


## Step 9: each who has walked off the last section onto the landing is gone into the town, and puts out one window.
static func cross_into_town(sim: NightSim) -> void:
	var length: float = sim.geometry.length()
	var staying: Array[DeadState] = []
	for dead: DeadState in sim.dead:
		if not dead.has_body() or dead.section > 0:
			staying.append(dead)
			continue
		sim.windows_lit = maxi(sim.windows_lit - 1, 0)
		dead.along = length
		var event: NightEvent = _event(NightEvent.Kind.DEAD_CROSSED, dead)
		event.amount = sim.windows_lit
		sim.emit(event)
	sim.dead = staying


## Its haul is over: it stands on the deck, and its hook is gone. On an open section it is on the side beams at once.
static func _climb_on_deck(dead: DeadState, sim: NightSim) -> void:
	dead.phase = DeadState.Phase.WALKING
	dead.ticks_total = 0
	dead.ticks_left = sim.ticks.dead_step
	dead.deck_hook = false
	sim.emit(_event(NightEvent.Kind.CLIMBED_ON_DECK, dead))
	if SpanRules.open(dead.section, sim.span):
		_take_beams(dead, sim)


## One tick's walk toward the town and toward its lane, a footfall every so often, and the next section when it gets there.
static func _walk(dead: DeadState, sim: NightSim) -> void:
	dead.along += DeadConstants.GRAPPLER_WALK_SPEED / NightTicks.TICKS_PER_SECOND
	var lane: float = -DeadConstants.WALK_LANE_X if dead.side == NightTypes.Side.LEFT else DeadConstants.WALK_LANE_X
	dead.x = move_toward(dead.x, lane, DeadConstants.LANE_SPEED / NightTicks.TICKS_PER_SECOND)
	if dead.along >= sim.geometry.section_end(dead.section):
		_enter(dead, dead.section + 1, sim)
	if dead.phase != DeadState.Phase.WALKING or dead.section == 0:
		return
	dead.ticks_left -= 1
	if dead.ticks_left <= 0:
		dead.ticks_left = sim.ticks.dead_step
		var event: NightEvent = _event(NightEvent.Kind.DEAD_STEPPED, dead)
		event.sound = STEP_SOUND
		sim.emit(event)


## It comes to the start of section `n`; past the last one it is on the landing, section 0, for cross_into_town(). A
## crossing begins exactly at the edge, so it lasts its whole 12 s.
static func _enter(dead: DeadState, n: int, sim: NightSim) -> void:
	if n > sim.def.section_count:
		dead.section = 0
		return
	dead.section = n
	if sim.span.fallen(n):
		dead.along = sim.geometry.section_start(n)
		_begin_crossing(dead, DeadState.Phase.CROSSING, sim.ticks.grappler_gap, sim)
	elif SpanRules.open(n, sim.span):
		dead.along = sim.geometry.section_start(n)
		_take_beams(dead, sim)
	elif dead.phase != DeadState.Phase.WALKING:
		dead.phase = DeadState.Phase.WALKING
		dead.ticks_total = 0
		dead.ticks_left = sim.ticks.dead_step


## Onto the side beams of its section, from where it is.
static func _take_beams(dead: DeadState, sim: NightSim) -> void:
	var left: float = sim.geometry.section_end(dead.section) - dead.along
	_begin_crossing(dead, DeadState.Phase.EDGING, roundi(sim.ticks.grappler_edge * left / SpanConstants.SECTION_LENGTH), sim)


static func _begin_crossing(dead: DeadState, phase: DeadState.Phase, length: int, sim: NightSim) -> void:
	dead.phase = phase
	dead.from_along = dead.along
	dead.ticks_total = maxi(length, 1)
	dead.ticks_left = dead.ticks_total
	if phase == DeadState.Phase.EDGING:
		dead.x = sim.geometry.beam_line_x(dead.side)
	sim.emit(_event(NightEvent.Kind.DEAD_TOOK_BEAMS if phase == DeadState.Phase.EDGING else NightEvent.Kind.DEAD_TOOK_GAP, dead))


static func _fall(falling: Array[DeadState], sim: NightSim) -> void:
	if falling.is_empty():
		return
	for dead: DeadState in falling:
		sim.emit(_event(NightEvent.Kind.DEAD_FELL, dead))
	sim.dead = sim.dead.filter(func(one: DeadState) -> bool: return not falling.has(one))


static func _event(kind: NightEvent.Kind, dead: DeadState) -> NightEvent:
	var event: NightEvent = NightEvent.make(kind)
	event.dead_id = dead.id
	event.dead_kind = dead.kind
	event.section = dead.section
	event.side = dead.side
	event.along = dead.along
	return event
