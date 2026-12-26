## What just happened in a tick (AD-30): one typed class, a `kind` and a fixed set of fields.
## Unused fields keep their defaults. One event is one row of the playtest log. Each kind's `##`
## comment ends with "Fields: ..." naming the fields it sets; a test checks every emitted event
## against it. Kinds are past tense, upper snake, and name who did it.
class_name NightEvent
extends RefCounted

enum Kind {
	NIGHT_STARTED,  ## The night began: its first tick, step 5 (AD-33); `id` is the def's name. Fields: t, id, seed.
	HOLD_STARTED,  ## The warden began a hold (step 1); `id` the action, `side` set for a rail. Fields: t, section, side, id.
	HOLD_CANCELLED,  ## Let go, pressed again (Press once), moved over 0.5 m, or impossible on its target. Fields: t, section, side, id.
	PLANK_STRIPPED,  ## A strip completed (step 2): one plank from that deck to the hand. Fields: t, section.
	RAIL_STRIPPED,  ## A rail strip completed: that rail's rope to the hand. Fields: t, section, side.
	PLANK_RELAID,  ## A re-lay completed: one plank from the hand to that deck. Fields: t, section.
	REFUSED,  ## A designed "no" (AD-28), from sim.refuse(); NO_ACTION_HERE leaves section 0 and id empty. Fields: t, reason, section, side, id.
	CREAK_STARTED,  ## Step 7: the section's load came to equal its strength, above 0. Fields: t, section.
	CREAK_STOPPED,  ## Step 7: its load no longer equals its strength (or it began to groan). Fields: t, section.
	GROAN_STARTED,  ## Step 7: its load went above its strength; it falls in 2 s unless the load drops. Fields: t, section.
	GROAN_STOPPED,  ## Step 7: its load came back to or under its strength before the fall. Fields: t, section.
	SECTION_FELL,  ## Step 7: 2 s of groan; a gap for the rest of the night (ConsequenceRules settles the rest). Fields: t, section.
	WEIGHT_LIFTED,  ## Step 6: a lift of story 1.5's D1 took one test weight off the section. Fields: t, section.
	WARDEN_CAUGHT,  ## Step 8: the section under the warden fell; they hang from the edge and the climb begins. Fields: t, section.
	WARDEN_CLIMBED,  ## Step 1: the climb ended; `section` is where they stand now, 0 for the landing. Fields: t, section.
	EDGING_STARTED,  ## Step 1 (pushed into, chained, turned back) or 4 or 8 (ConsequenceRules: the last plank underfoot, GD-68; step 4 in epic 1): the warden edges round the open section along the `side` beam. Fields: t, section, side.
	EDGING_ENDED,  ## Step 1: the edging of that section is done; the next section decides what follows. Fields: t, section, side.
	CROSSING_STARTED,  ## Step 1 (pushed into, chained, turned back): the warden crosses the gap of that fallen section hand over hand. Fields: t, section.
	CROSSING_ENDED,  ## Step 1: the crossing of that gap is done; the next section decides what follows. Fields: t, section.
	WARNING_STARTED,  ## Step 5: one of the dead began its warning at its place; `section` 0 and `along` 0 or the span's length for a pier, `side` set for a Grappler and the returner. Fields: t, dead_id, dead_kind, level, section, side, along.
	CRY_STARTED,  ## Step 5 (a warning's first cry) or step 6 (a later one: a Diver's second shriek, a nest's later sobs; story 2.4): a cry of that warning begins in the slot the warning holds; `sound` is a row of content/sound_cues.gd. Fields: t, dead_id, dead_kind, level, section, side, along, slot, sound.
	WARNING_ENDED,  ## Step 6: its warning ran its full length; its slot is free and nothing arrives (epic 3). Fields: t, dead_id, dead_kind, level, section, side, along, slot.
	SOUNDED,  ## Step 6 (story 2.4 D5): a sound of that warning that is not a cry (the straining rope), from the warning's own place; it holds no slot; `sound` is a row of content/sound_cues.gd. Fields: t, dead_id, dead_kind, level, section, side, along, sound.
	WARNING_HELD,  ## Step 5 (story 2.5 D4): a warning is due and cannot start on this tick (the 1.5 s since the last start are not over, or no cry slot is free); emitted once, on its due tick, and not again while it waits; no `dead_id`: the dead gets its id when the warning starts. Fields: t, dead_kind, level, section, side, along.
	ALLY_CALLED,  ## Step 12 (story 2.6 D8): the ally began to speak a line; `id` is the line (content/ally_lines.gd) and `sound` the same id, its row in content/sound_cues.gd; the call of a warning also carries that warning's facts, which may have ended by now; a line with no warning leaves them unset (`dead_id` 0, `level` -1). Fields: t, id, sound, dead_id, dead_kind, level, section, side, along.
	ALLY_CALL_DROPPED,  ## Step 12 (story 2.6 D8): a line that was due could not start within 4 s and will not be said; `id` is the line, with its warning's facts as ALLY_CALLED has them; nothing sounds. Fields: t, id, dead_id, dead_kind, level, section, side, along.
	BELL_STRUCK,  ## Step 5 (story 2.8 D7): the town's bell rang one stroke of a wave's toll, the first on the wave's first tick; `sound` is its row of content/sound_cues.gd, `amount` the stroke's number in that toll, from 1. Fields: t, sound, amount.
	TALLY_CHALKED,  ## Step 5 (story 2.8 D7): on the last stroke of a wave's toll, right after it, the ally chalked that wave's line on the board; `amount` is how many the board now holds. Fields: t, amount.
	HOOK_LANDED,  ## Step 6 (story 3.0): a Grappler's warning is over and its hook holds: on its rail, or on the deck's edge (`amount` 1, the plank it tore off). Fields: t, dead_id, dead_kind, level, section, side, along, sound, amount.
	CLIMBED_ON_DECK,  ## Step 6 (story 3.0): its haul is over; it is on that section and its hook is gone. Fields: t, dead_id, dead_kind, section, side, along.
	DEAD_TOOK_BEAMS,  ## Step 6, 4 or 8 (story 3.0): it goes along the side beams of that open section. Fields: t, dead_id, dead_kind, section, side, along.
	DEAD_TOOK_GAP,  ## Step 6 (story 3.0): it crosses the gap of that fallen section on its hook. Fields: t, dead_id, dead_kind, section, side, along.
	DEAD_STEPPED,  ## Step 6 (story 3.0): a footfall of one that walks the deck. Fields: t, dead_id, dead_kind, section, side, along, sound.
	DEAD_FELL,  ## Step 2, 4, 6 or 8 (story 3.0): it fell from that section and is gone until dawn. Fields: t, dead_id, dead_kind, section, side, along.
	DEAD_CROSSED,  ## Step 9 (story 3.0): it stepped onto the landing and put a window out; `amount` is how many still burn. Fields: t, dead_id, dead_kind, side, along, amount.
	TRAPDOOR_BUILT,  ## Step 2 (story 3.0): two ropes from the hand to that section's trapdoor, which is up. Fields: t, section.
	TRAPDOOR_DROPPED,  ## Step 2 (story 3.0): the blow landed on its pin: its planks hang and one is lost; `amount` is how many of the dead stood on it. Fields: t, section, along, sound, amount.
	TRAPDOOR_HAULED,  ## Step 2 (story 3.0): that trapdoor is up again. Fields: t, section.
}

var kind: Kind = Kind.NIGHT_STARTED
## Seconds since the night began: the tick / 60. Set by NightSim.emit().
var t: float = 0.0
## 1 to n; 0 for none.
var section: int = 0
var side: NightTypes.Side = NightTypes.Side.LEFT
## Metres from the far pier.
var along: float = 0.0
## A cry's level, set from NightTypes.Level. It stays a plain int with -1 for none: an event with
## no level must not read as BELOW (the enum's 0).
var level: int = -1
## 0 for none.
var dead_id: int = 0
## Set from NightTypes.DeadKind. A plain int with -1 for none: an event about nobody must not read
## as a Grappler (the enum's 0).
var dead_kind: int = -1
## A cry slot, 1 to 4; 0 for none.
var slot: int = 0
## A sound id of content/sound_cues.gd (AD-45).
var sound: StringName = &""
## Why a press was refused, on REFUSED; NONE on every other kind.
var reason: NightTypes.Reason = NightTypes.Reason.NONE
## A stroke's number on BELL_STRUCK, the board's count on TALLY_CHALKED; since story 3.0 the planks a hook tore off,
## the windows still lit and who stood on a trapdoor; 0 on every other kind.
var amount: float = 0.0
## A line, hint, name, night or fault code.
var id: StringName = &""
## The night's seed (AD-3: the seed is logged), on NIGHT_STARTED; 0 on every other kind.
var seed: int = 0


static func make(event_kind: Kind) -> NightEvent:
	var event: NightEvent = NightEvent.new()
	event.kind = event_kind
	return event
