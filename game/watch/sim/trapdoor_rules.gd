## The trapdoor (GDD Game Mechanics 4; story 3.0, the small playable version; story 4.2 finishes it: the wound of a warden
## who stood on it, dismantling). Built and hauled up through HoldRules, struck through a tap; this is what the blow does.
class_name TrapdoorRules
extends RefCounted

## Its row in content/sound_cues.gd.
const DROP_SOUND: StringName = &"trapdoor_drops"


## The blow landed on section `n`'s pin: from this tick the section is open, and one of its planks is lost. Returns the
## event, for HoldRules to emit with the hold's end. Who stood on it falls after it (GrapplerRules.fall_from()); a warden
## on it is caught by ConsequenceRules.
static func drop(n: int, sim: NightSim) -> NightEvent:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.TRAPDOOR_DROPPED)
	event.along = sim.geometry.section_start(n) + SpanConstants.SECTION_LENGTH / 2.0
	event.sound = DROP_SOUND
	event.amount = GrapplerRules.standing_on(n, sim.dead).size()
	sim.span.set_trap_down(n, true)
	SpanRules.move_parts(NightTypes.Part.PLANK, SpanConstants.TRAPDOOR_DROP_COST, PartPlace.deck(n), PartPlace.lost(), sim)
	return event
