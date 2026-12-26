## A night's content (AD-9): plain data built in code by NightDefs, never a `.tres`. Every count
## of the span comes from here (AD-42: no literal 6 or 30 outside night_defs.gd and tests).
class_name NightDef
extends RefCounted

## Names the night in NIGHT_STARTED, the trace and the playtest log.
var name: StringName = &""
var section_count: int = 0
var planks_per_section: int = 0
var start: StartState = StartState.new()
## Story 2.5 D2: a wave's length in seconds. Wave n's clock starts on (n - 1) times this
## (WaveRules.due_tick()). Only a def with a timetable needs it; 0 otherwise.
var wave_s: float = 0.0
## Story 2.5 D2 (GD-23): the second of each wave from which nothing new is due, its lull. A
## timetable entry at or after it is a problem (WaveRules.entry_problem()).
var lull_from_s: float = 0.0
## Story 2.5 D2: the warnings of the night, by wave and second (TimetableEntry's factories). Each
## good one becomes a warning due on its tick when the sim is built; a bad one is the fault
## `wave.bad_timetable` and is dropped.
var timetable: Array[TimetableEntry] = []
## Story 2.8 D4 (GD-24): how many of this night's waves the town's bell tolls, from the first: wave n
## rings n times as it begins, and the ally then chalks its tally (WaveRules.stroke_at(),
## tallies_at()). A count, because the toll must end with the last wave; not a count of the
## timetable's waves, which nothing states yet (DW-76). 0 on a bare def, so nothing tolls in the lesson
## (story 2.9), the listening round (2.10) or most tests; NightDefs.one_night() sets it. A def whose
## waves are too short for its tolls is the fault `wave.bad_toll` and tolls nothing
## (WaveRules.toll_problem()).
var tolled_waves: int = 0
## Story 2.6 D1: whether the ally calls this night's warnings (AllyRules). False on a bare def;
## NightDefs.one_night() sets it, so every night the game can open has the ally. The lesson (story
## 2.9) and the listening round (2.10) are defs that leave it false. A StartState's own lines
## (StartState.lines) are said whatever this holds.
var ally_calls: bool = false
## Story 2.7 D4: whether the warden carries a lantern this night. It is lit whenever it is carried, at
## the warden's feet for every rule (LightRules). False on a bare def; NightDefs.one_night() sets it, so
## every night the game can open has it but a def that says otherwise (`gate_cues`; the listening round
## of story 2.10). Epic 4 replaces this switch with the lanterns' own state (oil, the shutter, poles).
var carried_lantern: bool = false
## Story 3.0: whether what a Grappler's warning announces arrives: its hook lands, it hauls itself up and walks
## to the town (GrapplerRules). False on a bare def, so every night and setup made before it only warns. Story
## 3.1 makes it the rule of the one night and takes this out.
var dead_arrive: bool = false
