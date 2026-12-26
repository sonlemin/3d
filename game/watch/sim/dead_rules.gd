## The rules of the dead (AD-32). A warning starts with its first cry (story 2.2) when the gate lets
## it (WaveRules.tick(), story 2.5: on its due tick, or later if it must wait), holds a cry slot for
## its whole length, sounds the rest of its score on its ticks (story 2.4), and ends;
## nothing arrives (epic 3). One file for all four kinds: a warning's later sounds turned out to be
## one table (warning_sounds()), not rule code per kind, so the per-kind rule scripts of the
## architecture arrive in epic 3 with the phases after the warning (story 2.4 D2).
##
## One kind of cry per level (FR13): the level is the kind's own and so is the cry's sound, so
## nothing can start a kind at another level or sounding another kind's cry. The level below has two
## voices: a Grappler's whisper and the tune of the one who keeps coming back (story 2.4 D4).
##
## Every `match` on a kind names all four kinds, with no `_:` arm (story 2.4 D2). The parser asks a
## function that returns a value for a return after such a match; each of those returns is a value
## no kind has (no level, an empty sound, 0 ticks, no later sounds), and test_dead.gd walks every
## DeadKind and fails on any of them, so a fifth kind cannot go unseen, and neither can an arm that
## is taken out (code review of story 2.4: level_of() returned BELOW there, the level of two kinds).
class_name DeadRules
extends RefCounted

## The sound of the straining rope, a row of content/sound_cues.gd (AD-45, Novel Pattern 2): what a
## Grappler's and the returner's warning sound when the first cry's clip ends. Not a cry: it is a
## SOUNDED event and holds no slot (FR21).
const ROPE_SOUND: StringName = &"rope_strained"


## Pure: where a kind's cry comes from: a Grappler below (whispers at a rail), a Diver above
## (shrieks over a deck), a nest inside (sobs in a pier), the one who keeps coming back below (the
## tune, from a rail). GDD Game Mechanics 1 and 5; IN-6.
static func level_of(kind: NightTypes.DeadKind) -> NightTypes.Level:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return NightTypes.Level.BELOW
		NightTypes.DeadKind.DIVER:
			return NightTypes.Level.ABOVE
		NightTypes.DeadKind.NEST:
			return NightTypes.Level.INSIDE
		NightTypes.DeadKind.RETURNER:
			return NightTypes.Level.BELOW
	# No level: the engine warns about a cast to an enum that has no such value, which is the point here.
	@warning_ignore("int_as_enum_without_match")
	return -1 as NightTypes.Level


## Pure: the sound id of a kind's cry, a row of content/sound_cues.gd (AD-45). By kind, not by
## level (story 2.4 D4): below, a Grappler whispers and the returner sings the tune. Plain names, and a
## test ties each to its row; CueRules and LightRules read the cue and its class from that row.
static func cry_sound(kind: NightTypes.DeadKind) -> StringName:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return &"cry_below"
		NightTypes.DeadKind.DIVER:
			return &"cry_above"
		NightTypes.DeadKind.NEST:
			return &"cry_inside"
		NightTypes.DeadKind.RETURNER:
			return &"tune"
	return &""


## Pure: the point on the span that is lit or dark for the cue of `dead` (SpanGeometry.cue_point()).
static func cue_point_of(dead: DeadState, geometry: SpanGeometry) -> Vector3:
	return geometry.cue_point(level_of(dead.kind), dead.section, dead.side, dead.pier)


## Pure: the place the carried flame points to for the cry of `dead` (SpanGeometry.sign_point()).
static func sign_point_of(dead: DeadState, geometry: SpanGeometry) -> Vector3:
	return geometry.sign_point(level_of(dead.kind), dead.section, dead.side, dead.pier)


## Pure: how long a kind's warning lasts, in ticks. The returner's is the Grappler's own number
## (story 2.4 D1): tuning the Grappler's 6 s moves both.
static func warning_ticks(kind: NightTypes.DeadKind, ticks: NightTicks) -> int:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return ticks.grappler_warning
		NightTypes.DeadKind.DIVER:
			return ticks.diver_warning
		NightTypes.DeadKind.NEST:
			return ticks.nest_warning
		NightTypes.DeadKind.RETURNER:
			return ticks.grappler_warning
	return 0


## Pure: what a kind's warning sounds after its first cry, in order, each `[ticks after the
## warning's start, sound id]` (story 2.4 D2; GDD Game Mechanics 1, warnings):
## - a Grappler and the returner: the straining rope when the first cry's clip ends;
## - a Diver: its second shriek;
## - a nest: its second to seventh sob. A sob starts one clip and one gap after the sob before it,
##   and the gap after sob i is the first gap times (6 - i) / 5, rounded to a tick (D3): 198, 158,
##   119, 79, 40 and 0 ticks, so the sobs start 456, 872, 1249, 1586, 1884 and 2142 ticks in and the
##   seventh ends with the warning.
## An entry whose sound is the kind's own cry is a CRY_STARTED in the warning's slot; any other is
## a SOUNDED (tick()). Every entry lies after the first tick and before the warning's end.
static func warning_sounds(kind: NightTypes.DeadKind, ticks: NightTicks) -> Array[Array]:
	match kind:
		NightTypes.DeadKind.GRAPPLER:
			return [[ticks.cry_clip, ROPE_SOUND]]
		NightTypes.DeadKind.DIVER:
			return [[ticks.diver_second_shriek, cry_sound(kind)]]
		NightTypes.DeadKind.NEST:
			var sobs: Array[Array] = []
			var gaps: int = DeadConstants.NEST_SOB_COUNT - 1
			var at: int = 0
			for i: int in range(1, DeadConstants.NEST_SOB_COUNT):
				at += ticks.cry_clip + roundi(ticks.nest_first_gap * (gaps - i) / float(gaps - 1))
				sobs.append([at, cry_sound(kind)])
			return sobs
		NightTypes.DeadKind.RETURNER:
			return [[ticks.cry_clip, ROPE_SOUND]]
	return []


## Pure: what is wrong with a StartState entry on a span of `section_count` sections; empty when
## it is good (story 2.2 D7). Only the fields its kind uses are looked at: a pier for a nest; a
## section for the three others, and a side for a Grappler and the returner (story 2.4 D1). The
## lesson's cue state (story 2.7 D8) is every kind's.
static func start_problem(entry: WarningStart, section_count: int) -> String:
	if entry == null:
		return "a null warning"
	if not NightTypes.DeadKind.values().has(entry.kind):
		return "a warning of kind %d, which is no kind of the dead" % entry.kind
	if entry.tick < 0:
		return "a %s's warning due on tick %d (0 or later)" % [NightTypes.dead_kind_id(entry.kind), entry.tick]
	if not NightTypes.LessonCue.values().has(entry.lesson_cue):
		return "a %s with the lesson's cue state %d, which is none" % [NightTypes.dead_kind_id(entry.kind), entry.lesson_cue]
	if entry.kind == NightTypes.DeadKind.NEST:
		if not NightTypes.Pier.values().has(entry.pier):
			return "a nest in pier %d, which is no pier" % entry.pier
		return ""
	if entry.rolled:
		return "" if entry.kind == NightTypes.DeadKind.GRAPPLER \
				else "a %s with a rolled rail (only a Grappler has one)" % NightTypes.dead_kind_id(entry.kind)
	if entry.section < 1 or entry.section > section_count:
		return "a %s at section %d (1 to %d)" % [NightTypes.dead_kind_id(entry.kind), entry.section, section_count]
	var at_a_rail: bool = entry.kind == NightTypes.DeadKind.GRAPPLER or entry.kind == NightTypes.DeadKind.RETURNER
	if at_a_rail and not NightTypes.Side.values().has(entry.side):
		return "a %s at side %d, which is no side" % [NightTypes.dead_kind_id(entry.kind), entry.side]
	return ""


## Pure: a good entry as the sim keeps it: a copy, with every field its kind does not use at rest
## (section 0 for a nest, side LEFT for a Diver and a nest, pier FAR for all but a nest). What the
## entry asks of its warning (first_cry_only, story 2.4 D6; lesson_cue, story 2.7 D8) is kept.
static func at_rest(entry: WarningStart) -> WarningStart:
	var kept: WarningStart = null
	match entry.kind:
		NightTypes.DeadKind.GRAPPLER:
			kept = WarningStart.grappler(entry.section, entry.side, entry.tick)
		NightTypes.DeadKind.DIVER:
			kept = WarningStart.diver(entry.section, entry.tick)
		NightTypes.DeadKind.NEST:
			kept = WarningStart.nest(entry.pier, entry.tick)
		NightTypes.DeadKind.RETURNER:
			kept = WarningStart.returner(entry.section, entry.side, entry.tick)
	kept.first_cry_only = entry.first_cry_only
	kept.lesson_cue = entry.lesson_cue
	kept.rolled = entry.rolled
	return kept


## Starts one warning now (story 2.5 D3): WaveRules.tick() calls it in step 5 for the held warning
## whose turn it is, once the gap is over and a cry slot is free. The dead takes the lowest free slot,
## joins the dead with the next id and its whole length to run, and emits WARNING_STARTED then
## CRY_STARTED (its first cry; the rest of its score is tick()'s, from the next tick on). The one
## place a DeadState is made.
static func start_warning(entry: WarningStart, sim: NightSim) -> void:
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
	if entry.rolled:
		GrapplerRules.pick_rail(dead, sim)
	if sim.def.dead_arrive and dead.kind == NightTypes.DeadKind.GRAPPLER:
		sim.last_rail = Vector2i(dead.section, dead.side)
	dead.slot = VoiceRules.take(dead.id, sim)
	dead.first_cry_only = entry.first_cry_only
	dead.lesson_cue = entry.lesson_cue
	sim.dead.append(dead)
	sim.emit(_event(NightEvent.Kind.WARNING_STARTED, dead, sim))
	_emit_sound(cry_sound(dead.kind), dead, sim)


## Step 6 (AD-34): each warning counts down, in the order the dead started. One begun on tick T of
## N ticks ends on tick T + N exactly (AD-33): it is not counted on the tick it began. After the
## count, what its score has for this tick is emitted (story 2.4 D2: the ticks run are its length
## less the ticks left, so nothing is compared with the clock, and no fact is stored for it); a
## warning that asked for its first cry only (D6) sounds nothing more. On its last tick it emits
## WARNING_ENDED, frees its slot and leaves the dead: nothing arrives (epic 3).
static func tick(sim: NightSim) -> void:
	if sim.dead.is_empty():
		return
	var staying: Array[DeadState] = []
	for dead: DeadState in sim.dead:
		if dead.has_body():
			GrapplerRules.tick(dead, sim)
			staying.append(dead)
			continue
		if dead.began != sim.tick:
			dead.ticks_left -= 1
			if not dead.first_cry_only:
				_sound_due(dead, sim)
		if dead.ticks_left > 0 or dead.began == sim.tick:
			staying.append(dead)
			continue
		var ended: NightEvent = _event(NightEvent.Kind.WARNING_ENDED, dead, sim)
		ended.slot = dead.slot
		sim.emit(ended)
		VoiceRules.release(dead.slot, sim)
		if sim.def.dead_arrive and dead.kind == NightTypes.DeadKind.GRAPPLER and GrapplerRules.land_hook(dead, sim):
			staying.append(dead)
	sim.dead = staying


## Emits what `dead`'s warning sounds on this tick, if anything: the entries of its kind's score
## whose ticks after the start are the ticks its warning has run.
static func _sound_due(dead: DeadState, sim: NightSim) -> void:
	var run: int = warning_ticks(dead.kind, sim.ticks) - dead.ticks_left
	for entry: Array in warning_sounds(dead.kind, sim.ticks):
		if entry[0] == run:
			_emit_sound(entry[1], dead, sim)


## Emits one sound of `dead`'s warning: its kind's own cry is a CRY_STARTED in the slot the warning
## holds; any other sound (the straining rope) is a SOUNDED, with no slot (story 2.4 D2, D5).
static func _emit_sound(sound: StringName, dead: DeadState, sim: NightSim) -> void:
	var is_cry: bool = sound == cry_sound(dead.kind)
	var event: NightEvent = _event(NightEvent.Kind.CRY_STARTED if is_cry else NightEvent.Kind.SOUNDED, dead, sim)
	if is_cry:
		event.slot = dead.slot
	event.sound = sound
	sim.emit(event)


## An event of `kind` about `dead`, with who and where: the fields every event of a warning shares.
static func _event(kind: NightEvent.Kind, dead: DeadState, sim: NightSim) -> NightEvent:
	var event: NightEvent = event_at(kind, dead.kind, dead.section, dead.side, dead.pier, sim.geometry)
	event.dead_id = dead.id
	return event


## An event of `kind` about a warning of `dead_kind` at that place, with no id: its kind, its level,
## its section and side, and its place along the span. For a warning that has not started
## (WARNING_HELD, story 2.5 D4), and the base of every event about one that has. Pure: it takes
## the geometry it reads, not the sim (AD-67; code review of story 2.5).
static func event_at(kind: NightEvent.Kind, dead_kind: NightTypes.DeadKind, section: int, side: NightTypes.Side,
		pier: NightTypes.Pier, geometry: SpanGeometry) -> NightEvent:
	var level: NightTypes.Level = level_of(dead_kind)
	var event: NightEvent = NightEvent.make(kind)
	event.dead_kind = dead_kind
	event.level = level
	event.section = section
	event.side = side
	# Story 3.0: a rolled rail that waits has no place yet.
	event.along = 0.0 if section == 0 and level != NightTypes.Level.INSIDE else geometry.cry_along(level, section, pier)
	return event
