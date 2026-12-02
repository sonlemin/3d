## The rules of the dead (AD-32). In story 2.2: a warning starts on its tick with its first cry,
## holds a cry slot for its whole length, and ends; nothing arrives (epic 3). One file for all
## three kinds: until story 2.4 a warning is one countdown, and the per-kind rule scripts of the
## architecture arrive with the sequences that differ (story 2.2, T4).
##
## One kind of cry per level (FR13): the level is the kind's own and the sound is the level's own,
## so nothing can start a kind at another level.
class_name DeadRules
extends RefCounted


## Pure: where a kind's cry comes from: a Grappler below (whispers at a rail), a Diver above
## (shrieks over a deck), a nest inside (sobs in a pier). GDD Game Mechanics 1; IN-6.
static func level_of(kind: NightTypes.DeadKind) -> NightTypes.Level:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return NightTypes.Level.BELOW
		NightTypes.DeadKind.DIVER:
			return NightTypes.Level.ABOVE
		_:
			return NightTypes.Level.INSIDE


## Pure: the sound id of a level's cry, a row of content/sound_cues.gd (AD-45). Plain names: the
## sim cannot name the table, and a test ties each to its row.
static func cry_sound(level: NightTypes.Level) -> StringName:
	match level:
		NightTypes.Level.BELOW:
			return &"cry_below"
		NightTypes.Level.ABOVE:
			return &"cry_above"
		_:
			return &"cry_inside"


## Pure: how long a kind's warning lasts, in ticks.
static func warning_ticks(kind: NightTypes.DeadKind, ticks: NightTicks) -> int:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return ticks.grappler_warning
		NightTypes.DeadKind.DIVER:
			return ticks.diver_warning
		_:
			return ticks.nest_warning


## Pure: what is wrong with a StartState entry on a span of `section_count` sections; empty when
## it is good (story 2.2 D7). Only the fields its kind uses are looked at.
static func start_problem(entry: WarningStart, section_count: int) -> String:
	if entry == null:
		return "a null warning"
	if not NightTypes.DeadKind.values().has(entry.kind):
		return "a warning of kind %d, which is no kind of the dead" % entry.kind
	if entry.tick < 0:
		return "a %s's warning due on tick %d (0 or later)" % [NightTypes.dead_kind_id(entry.kind), entry.tick]
	if entry.kind == NightTypes.DeadKind.NEST:
		if not NightTypes.Pier.values().has(entry.pier):
			return "a nest in pier %d, which is no pier" % entry.pier
		return ""
	if entry.section < 1 or entry.section > section_count:
		return "a %s at section %d (1 to %d)" % [NightTypes.dead_kind_id(entry.kind), entry.section, section_count]
	if entry.kind == NightTypes.DeadKind.GRAPPLER and not NightTypes.Side.values().has(entry.side):
		return "a grappler at side %d, which is no side" % entry.side
	return ""


## Pure: a good entry as the sim keeps it: a copy, with every field its kind does not use at rest
## (section 0 for a nest, side LEFT for a Diver and a nest, pier FAR for a Grappler and a Diver).
static func at_rest(entry: WarningStart) -> WarningStart:
	match entry.kind:
		NightTypes.DeadKind.GRAPPLER:
			return WarningStart.grappler(entry.section, entry.side, entry.tick)
		NightTypes.DeadKind.DIVER:
			return WarningStart.diver(entry.section, entry.tick)
		_:
			return WarningStart.nest(entry.pier, entry.tick)


## Step 5 (AD-34): each pending warning due on this tick starts, in list order. It takes the
## lowest free slot, joins the dead with the next id, and emits WARNING_STARTED then CRY_STARTED
## (its first cry; the rest of each warning is story 2.4's). With all four slots held it is
## `voice.no_slot` and is dropped: it never sounds late or without a slot (story 2.2 D9; story 2.5
## replaces the fault with the waiting).
static func start_due(sim: NightSim) -> void:
	if sim.pending_warnings.is_empty():
		return
	var waiting: Array[WarningStart] = []
	for entry: WarningStart in sim.pending_warnings:
		if entry.tick != sim.tick:
			waiting.append(entry)
			continue
		var slot: int = VoiceRules.take(sim.next_dead_id, sim)
		if slot == 0:
			sim.faults.report(&"voice.no_slot", "a %s's warning due on tick %d with every cry slot held; dropped"
					% [NightTypes.dead_kind_id(entry.kind), sim.tick])
			continue
		var dead: DeadState = DeadState.new()
		dead.id = sim.next_dead_id
		sim.next_dead_id += 1
		dead.kind = entry.kind
		dead.phase = DeadState.Phase.WARNING
		dead.ticks_left = warning_ticks(entry.kind, sim.ticks)
		dead.began = sim.tick
		dead.section = entry.section
		dead.side = entry.side
		dead.pier = entry.pier
		dead.slot = slot
		sim.dead.append(dead)
		sim.emit(_event(NightEvent.Kind.WARNING_STARTED, dead, sim))
		var cry: NightEvent = _event(NightEvent.Kind.CRY_STARTED, dead, sim)
		cry.slot = slot
		cry.sound = cry_sound(level_of(dead.kind))
		sim.emit(cry)
	sim.pending_warnings = waiting


## Step 6 (AD-34): each warning counts down. One begun on tick T of N ticks ends on tick T + N
## exactly (AD-33): it is not counted on the tick it began. Then it emits WARNING_ENDED, frees its
## slot and leaves the dead: nothing arrives (epic 3).
static func tick(sim: NightSim) -> void:
	if sim.dead.is_empty():
		return
	var staying: Array[DeadState] = []
	for dead: DeadState in sim.dead:
		if dead.began != sim.tick:
			dead.ticks_left -= 1
		if dead.ticks_left > 0 or dead.began == sim.tick:
			staying.append(dead)
			continue
		var ended: NightEvent = _event(NightEvent.Kind.WARNING_ENDED, dead, sim)
		ended.slot = dead.slot
		sim.emit(ended)
		VoiceRules.release(dead.slot, sim)
	sim.dead = staying


## An event of `kind` about `dead`, with who and where: the fields all three warning kinds share.
static func _event(kind: NightEvent.Kind, dead: DeadState, sim: NightSim) -> NightEvent:
	var level: NightTypes.Level = level_of(dead.kind)
	var event: NightEvent = NightEvent.make(kind)
	event.dead_id = dead.id
	event.dead_kind = dead.kind
	event.level = level
	event.section = dead.section
	event.side = dead.side
	event.along = sim.geometry.cry_along(level, dead.section, dead.pier)
	return event
