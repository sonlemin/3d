## How a night's span differs from full at the start (AD-9): the only way a test or a show-me
## setup sets a situation up. Parts it takes off the span start in the warden's hand, so the
## ledger's totals always equal the def's (and a re-lay in story 1.4 has parts to use).
class_name StartState
extends RefCounted

## Section -> planks left on its deck. A section with no key is full.
var planks: Dictionary[int, int] = {}
## Rails whose rope starts in hand, each `Vector2i(section, NightTypes.Side)`.
var stripped_rails: Array[Vector2i] = []
## Story 1.3 decision D3: where the warden starts, in metres from the far pier along the centre
## line. -1.0 means the landing's centre (SpanGeometry.warden_start()). A start that cannot be
## stood on is `warden.bad_start`, and the warden starts on the landing.
var warden_along: float = -1.0
## Story 1.5: section -> test weights standing on it, each a load of SpanConstants.TEST_WEIGHT_LOAD.
## They stand in for the dead until epic 3; only a StartState places them.
var weights: Dictionary[int, int] = {}
## Story 1.5 decision D1: one weight leaves a section on a set tick, each `Vector2i(section, tick)`
## (step 6, WEIGHT_LIFTED). It stands in for one of the dead walking off a section (epic 3), so a
## groan that holds can be reached through ticks.
var lifts: Array[Vector2i] = []
## Story 1.6 (AC 11): sections that start as gaps. Their planks and ropes go to lost through the
## ledger (what `planks` and `stripped_rails` take off first is in hand), so the def's totals still
## hold. A section outside 1 to n is `span.bad_start` and skipped; a repeat is ignored. Weights or
## lifts on a section that starts fallen are `span.bad_start` and skipped.
var fallen: Array[int] = []
## Story 2.2 (R10, D7): the dead placed in their warning phase, each with its kind, its place and
## the tick its warning is due on (WarningStart.grappler(), .diver(), .nest() and, since story 2.4,
## .returner()). A test's and a show-me setup's tool; a night's own warnings are its timetable's
## (NightDef.timetable, story 2.5). Both start through the same gate, so two of these due within
## 1.5 s of each other, or a fifth with four sounding, wait (WaveRules.tick()). These have no wave
## and are not checked against a lull. A bad entry is
## `dead.bad_start` and is dropped when the sim is built: a null entry, a kind that is not a
## DeadKind, a section outside 1 to n for a Grappler, a Diver or the returner, a side that is not a
## Side for a Grappler or the returner, a pier that is not a Pier for a nest, a tick below 0. A field
## its kind does not use is ignored. An entry can ask for its warning's first cry only
## (WarningStart.with_first_cry_only(), story 2.4 D6), and for one of the lesson's cue states
## (with_lesson_cue(), story 2.7 D8; a value that is none is a bad entry too).
var warnings: Array[WarningStart] = []
## Story 2.6 D9: lines the ally is to say, each on its tick (AllyLineStart.at()). A test's and a
## show-me setup's tool: the lesson's lines are said by story 2.9's rules. On its tick a line joins
## the ally's queue as a warning's call does. A bad entry is `ally.bad_start` and is dropped when the
## sim is built: a null entry, a line content/ally_lines.gd does not have, a tick below 0.
var lines: Array[AllyLineStart] = []
## Story 3.0: sections that start with a trapdoor, up, as planning will leave them (epic 5). Its two ropes come out of
## the hand, so two rails must be stripped for each. A section with too few planks or ropes is `span.bad_start`.
var trapdoors: Array[int] = []
