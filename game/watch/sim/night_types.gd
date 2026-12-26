## The night's shared enums (AD-47). No value is added here before a rule needs it: `DeadKind`,
## `Pier` and `Cue` arrived with story 2.2, each with only the values that story uses; story 2.4
## added the fourth kind of the dead, story 2.5 the cue class of the wind's row, story 2.6 the cue
## mode (all three values: the setting is one three-way value, and each has its rule for the ally)
## and the cue class of the ally's lines; story 2.7 the last two cue classes (CueRules' table needs all
## five), its three answers and the lesson's cue states.
class_name NightTypes
extends RefCounted

## Where a cry comes from (GDD Game Mechanics 1; IN-6): below the deck (whispers), above it
## (shrieks) or inside the walls (sobs). Story 2.1 brought it for the cry folders and the level
## buses; since story 2.2 a kind of the dead has its level (DeadRules.level_of()). Nothing depends
## on the order.
enum Level { BELOW, ABOVE, INSIDE }

## The kinds of the dead (story 2.2 D7): a Grappler climbs a rail from below, a Diver dives from
## above, a nest bursts from inside a pier. RETURNER (story 2.4 D1) is the one who keeps coming
## back: it behaves as a Grappler but sings the tune (GDD Game Mechanics 5; the timetable's R).
## What it does after its warning is epics 3 and 5. Every `match` on a kind names all four: no kind
## may fall into another's arm.
enum DeadKind { GRAPPLER, DIVER, NEST, RETURNER }

## The two piers a nest can be in (story 2.2 D7): the far one, at along 0, and the town's, at the
## span's length.
enum Pier { FAR, TOWN }

## A visual cue's class, the last column of content/sound_cues.gd (AD-45, AD-16). POINTER: it
## points at where a cry comes from. PHYSICAL (story 2.5 D8): the event itself, seen where light
## falls (the wind's row: the fog's own drift). ALWAYS (story 2.6 D11): shown in every cue mode
## (the ally's lines: their captions). PHYSICAL_GLOW (story 2.7 D7): the event itself, which also glows
## by itself in the cue mode Everywhere (a deck hook's rattling planks, footsteps: epics 3 and 8).
## EVERYWHERE_ONLY: drawn in that mode alone. No row has either of the last two yet. When each class
## shows is CueRules.show()'s table, and written nowhere else.
enum Cue { POINTER, PHYSICAL, ALWAYS, PHYSICAL_GLOW, EVERYWHERE_ONLY }

## What CueRules.show() answers for a cue (story 2.7 D7): not drawn; drawn as an ordinary shaded
## object, which the light that falls on it shows; or drawn self-lit, an unshaded copy in one steady
## colour, whether light falls on it or not.
enum CueShow { HIDDEN, SHOWN, SELF_LIT }

## The lesson's hold on one warning's cue (story 2.7 D8; R12). NONE: a night's warning, the cue mode
## and the light decide. HELD: no cue, whatever they say (the lesson lets the ear work alone).
## REVEALED: the cue is shown self-lit, whatever they say. Story 2.9's lesson rules will set the last
## two; until then a StartState's entry does (WarningStart.with_lesson_cue()).
enum LessonCue { NONE, HELD, REVEALED }

## The warden's left and right when facing the far pier; LEFT is -X (architecture, "The span's
## numbers"), in planning too.
enum Side { LEFT, RIGHT }

## What the parts ledger counts (Novel Pattern 1).
enum Part { PLANK, ROPE }

## The warden's buttons, as NightCommand sends them (AD-47). What a button does here is the
## sim's decision, never the node's.
enum HandInput { HAMMER, ROPE, USE, SHUTTER, BUILD_TRAPDOOR, BUILD_BEAM, DISMANTLE, FOREARM }

## Why a press was refused (AD-28: a designed "no" is a REFUSED event, never an error). UX-6's
## "can't" will show it; the playtest log counts it (epic 6).
enum Reason {
	NONE,  ## Not refused: HandRules.check() returns it when the action can start.
	NO_ACTION_HERE,  ## That button does nothing at what is looked at (or at nothing).
	NO_PLANKS_LEFT,  ## A strip of a deck with no plank.
	LAST_SECTION_MINIMUM,  ## GD-19: the town section keeps its last 4 planks.
	DECK_FULL,  ## A re-lay onto a deck that has all its planks.
	NO_PLANK_IN_HAND,  ## A re-lay with no plank carried.
	RAIL_LOCKED,  ## Story 3.0: a rail a Grappler warns under or hangs from cannot be stripped.
	TOO_FEW_PLANKS,  ## Story 3.0: a trapdoor is neither built nor sprung on fewer than 4 planks.
	NOT_ENOUGH_ROPES,  ## Story 3.0: a trapdoor with fewer than 2 ropes carried.
}

## What a hand does (HandRules.action_for()); `NONE` when nothing is running.
enum HandAction { NONE, STRIP_PLANK, STRIP_RAIL, RELAY_PLANK, STRIKE_PIN, BUILD_TRAPDOOR, HAUL_TRAPDOOR }

## The options that are rules (Data Patterns), set by NightCommand.set_option(): UX-39's Holds, and
## since story 2.6 the cue mode.
enum Option { HOLDS, CUE_MODE }

## UX-39: how a hold is held. HOLD: keep the button down. PRESS_ONCE: a press starts it and it
## runs its full time; a second press of the same button stops it; Tab toggles.
enum Holds { HOLD, PRESS_ONCE }

## UX-25: where the visual cues of sounds are drawn, one setting of three values (story 2.6 D10; the
## setting itself is story 5.8's). IN_THE_LIGHT: where light falls, the default. EVERYWHERE: all
## over the span; the ally then calls every warning, all night (AllyRules). EARS_ONLY: no pointer
## cues; for the ally it is IN_THE_LIGHT (GDD cue-mode table: "By wave").
enum CueMode { IN_THE_LIGHT, EVERYWHERE, EARS_ONLY }


## A level's lower-case id: the name of its cry folder (`audio/watch/cries/<id>/`), and what a
## log or a debug line calls it.
static func level_id(level: Level) -> StringName:
	match level:
		Level.BELOW:
			return &"below"
		Level.ABOVE:
			return &"above"
		_:
			return &"inside"


## A kind's lower-case id: what a trace line and the playtest log call it. All four kinds are named
## and there is no `_:` arm; the parser asks for the return after the match, and its empty id is
## one no kind has (test_dead.gd walks every DeadKind and fails on it).
static func dead_kind_id(kind: DeadKind) -> StringName:
	match kind:
		DeadKind.GRAPPLER:
			return &"grappler"
		DeadKind.DIVER:
			return &"diver"
		DeadKind.NEST:
			return &"nest"
		DeadKind.RETURNER:
			return &"returner"
	return &""
