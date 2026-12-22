## One of the dead: its base facts (AD-35). Since story 2.2 the dead exist only in their warning
## phase: a kind, a place, a countdown and the cry slot the warning holds. Nothing arrives when a
## warning ends (epic 3 brings the phases after it). Only DeadRules makes and changes one.
##
## Never stored, always worked out: its level (DeadRules.level_of()), its cry's sound id, its
## place in the world and along the span (SpanGeometry.cry_place(), cry_along()), and how far its
## warning's score has run (story 2.4 D2: its length less ticks_left, so a warning that is made to
## wait keeps its whole sequence).
class_name DeadState
extends RefCounted

## What it is doing. Only the warning until epic 3.
enum Phase { WARNING }

## From 1, in the order the dead start; never reused in a night.
var id: int = 0
var kind: NightTypes.DeadKind = NightTypes.DeadKind.GRAPPLER
var phase: Phase = Phase.WARNING
## Ticks of the warning still to run; it ends on the tick this reaches 0.
var ticks_left: int = 0
## The tick the warning began on: it is not counted down on that tick (AD-33: begun on T and
## lasting N means done on T + N).
var began: int = 0
## Its place's three facts; one its kind does not use is at rest (section 0, side LEFT, pier FAR).
var section: int = 0
var side: NightTypes.Side = NightTypes.Side.LEFT
var pier: NightTypes.Pier = NightTypes.Pier.FAR
## The cry slot its warning holds, 1 to 4, until WARNING_ENDED.
var slot: int = 0
## Story 2.4 D6: its warning sounds its first cry and nothing after it (its WarningStart asked).
var first_cry_only: bool = false
## Story 2.7 D8: the lesson's hold on its cue (its WarningStart asked). NONE in a night. Whether the
## cue shows is worked out from this, the light and the cue mode (CueRules), and never stored.
var lesson_cue: NightTypes.LessonCue = NightTypes.LessonCue.NONE


## For NightSim.checksum(): every base fact, in a fixed order.
func values() -> Array:
	return [id, kind, phase, ticks_left, began, section, side, pier, slot, first_cry_only, lesson_cue]
