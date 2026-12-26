## The wave clock, the timetable and the gate every warning starts through (AD-7, AD-32; story
## 2.5). A warning starts only when WaveConstants.WARNING_GAP_S have passed since the last warning
## started and a cry slot can be had (VoiceRules). One that cannot start waits, whole: its
## DeadState is made when it starts, so nothing of it is shortened. There is one gate for every
## warning, a StartState's and the timetable's alike (D1): both are WarningStart entries in
## sim.pending_warnings, each with the tick it is due on.
##
## The timetable is the NightDef's (D2): entries by wave and second, with the wave's length and the
## start of its lull. The lull only limits what a timetable may schedule (entry_problem()); a
## warning still waiting when it begins starts as soon as it can (settled 2026-11-28). Nothing about
## waves is stored (story 2.5 D7): the wave a tick belongs to is arithmetic on the def (wave_of(), story
## 2.6, which the ally asks).
##
## The toll (GD-24, FR93; story 2.8): as wave n begins, the town's bell rings n times,
## WaveConstants.TOLL_GAP_S apart, the first on the wave's first tick, and on the last the ally chalks
## that wave's tally. Which stroke rings on a tick and how many tallies the board holds are arithmetic on
## the def as well (stroke_at(), tallies_at()); toll() makes the two events of a wave from them.
class_name WaveRules
extends RefCounted

## A stroke's sound on BELL_STRUCK: its row of content/sound_cues.gd (story 2.8 D7).
const TOLL_SOUND: StringName = &"town_bell"


## Pure: the tick a timetable entry is due on. Wave n's clock starts on (n - 1) times the wave's
## length, so wave 1's starts on tick 0 (AD-33); each time is turned into ticks on its own.
static func due_tick(entry: TimetableEntry, def: NightDef) -> int:
	return (entry.wave - 1) * NightTicks.of(def.wave_s) + NightTicks.of(entry.at_s)


## Pure: the wave `at_tick` belongs to on `def`'s clock, 1 for the night's first (story 2.6 D5): wave n
## runs from (n - 1) times the wave's length, in ticks, as due_tick() counts. A def whose wave is
## not a finite number, or under a tick long, has no waves: every tick is wave 1 (a test def with no
## wave length). The ally asks it with the tick a warning started on, not the tick it was due on.
## (A number that is not finite is never turned into ticks: rounding one is not defined. On the
## build server it happens to round to a number under 1, so no test here can tell this check from
## the next: story 2.6's undo pass.)
static func wave_of(at_tick: int, def: NightDef) -> int:
	if not is_finite(def.wave_s) or NightTicks.of(def.wave_s) < 1:
		return 1
	@warning_ignore("integer_division")
	return at_tick / NightTicks.of(def.wave_s) + 1


## Pure: the number of the stroke the town's bell rings on `at_tick` of `def`'s clock, from 1; 0 when it
## does not ring then (story 2.8 D5). Wave n rings n strokes, TOLL_GAP_S apart, the first on the wave's
## first tick, so the wave's clock starts at its first stroke by construction (FR93). 0 for every tick
## of a def that tolls nothing (its wave may be 0 ticks long: nothing is divided by it) and of one whose
## toll has a problem.
static func stroke_at(at_tick: int, def: NightDef) -> int:
	if def.tolled_waves == 0 or not toll_problem(def).is_empty():
		return 0
	var wave: int = wave_of(at_tick, def)
	var into: int = at_tick % NightTicks.of(def.wave_s)
	var gap: int = NightTicks.of(WaveConstants.TOLL_GAP_S)
	if wave > def.tolled_waves or into % gap != 0:
		return 0
	@warning_ignore("integer_division")
	var stroke: int = into / gap + 1
	return stroke if stroke <= wave else 0


## Pure: how many tallies the ally's board holds once `ticks_run` ticks of `def`'s night have run (story
## 2.8 D5): one for each toll whose last stroke has rung. Wave n's rings n - 1 gaps after the wave
## begins, so on tick (n - 1) x (the wave + the gap). A consumer asks with `sim.tick`, which advance()
## has already moved on. 0 where stroke_at() is 0 for every tick.
static func tallies_at(ticks_run: int, def: NightDef) -> int:
	if ticks_run < 1 or def.tolled_waves == 0 or not toll_problem(def).is_empty():
		return 0
	@warning_ignore("integer_division")
	var tolls_ended: int = (ticks_run - 1) / (NightTicks.of(def.wave_s) + NightTicks.of(WaveConstants.TOLL_GAP_S)) + 1
	return mini(tolls_ended, def.tolled_waves)


## Pure: what is wrong with the toll of `def`; empty when it is good, and for a def that tolls nothing,
## whatever its wave (story 2.8 D6). Bad: under 0 tolled waves, or more than the ally's board holds
## (WaveConstants.TOLLED_WAVES_MAX); a wave that is not a finite number (named first and never turned
## into ticks) or is under a tick; and waves so short that two tolls would be heard as one longer count.
## From the last stroke of one toll to the first of the next at least two TOLL_GAP_S must go by, twice
## the gap between two strokes (code review of story 2.8: one gap and a tick was let through). Every
## toll, the last too, then ends inside its own wave.
static func toll_problem(def: NightDef) -> String:
	if def.tolled_waves == 0:
		return ""
	if def.tolled_waves < 0:
		return "%s: %d tolled waves (0 or more)" % [def.name, def.tolled_waves]
	if def.tolled_waves > WaveConstants.TOLLED_WAVES_MAX:
		return "%s: %d tolled waves (the board holds %d strokes)" % [def.name, def.tolled_waves, WaveConstants.TOLLED_WAVES_MAX]
	if not is_finite(def.wave_s):
		return "%s: %d tolled waves of %s s: not a finite number" % [def.name, def.tolled_waves, def.wave_s]
	if NightTicks.of(def.wave_s) < 1:
		return "%s: the tolls of waves %s s long (a tick or longer)" % [def.name, def.wave_s]
	# The toll before the last ends tolled_waves - 2 gaps into its wave, and two more must fit behind it.
	if def.tolled_waves > 1 and def.tolled_waves * NightTicks.of(WaveConstants.TOLL_GAP_S) > NightTicks.of(def.wave_s):
		return "%s: %d tolled waves of %s s: the tolls run into one another" % [def.name, def.tolled_waves, def.wave_s]
	return ""


## Pure: what is wrong with the wave numbers of a def that has a timetable; empty when they make
## sense (D5): both finite, and a lull that starts a tick in or later and not after the wave ends
## (so the wave is a tick long or longer too). Compared in ticks, as the sim counts them. A number
## that is not finite is named first and never turned into ticks: rounding one is not defined.
static func numbers_problem(def: NightDef) -> String:
	if not is_finite(def.wave_s) or not is_finite(def.lull_from_s):
		return "%s: waves of %s s with the lull from %s s: not a finite number" % [def.name, def.wave_s, def.lull_from_s]
	if NightTicks.of(def.lull_from_s) < 1:
		return "%s: a lull from %s s of each wave (a tick in or later)" % [def.name, def.lull_from_s]
	if NightTicks.of(def.lull_from_s) > NightTicks.of(def.wave_s):
		return "%s: a lull from %s s of waves %s s long" % [def.name, def.lull_from_s, def.wave_s]
	return ""


## Pure: what is wrong with one timetable entry of `def`, whose wave numbers make sense; empty when
## it is good (D5). Bad: a null entry, a wave under 1, a second that is not a finite number or is
## under 0, an entry due in the lull (in ticks: the lull's first tick is in it), a bad place
## (DeadRules.start_problem(), as for a StartState's warning). A wave under 1 and a second under 0
## would also come out as a due tick before 0: they are named here for what they are.
static func entry_problem(entry: TimetableEntry, def: NightDef) -> String:
	if entry == null:
		return "a null timetable entry"
	if entry.wave < 1:
		return "a timetable entry of wave %d (1 or later)" % entry.wave
	if not is_finite(entry.at_s):
		return "a timetable entry at %s s of wave %d: not a finite number" % [entry.at_s, entry.wave]
	if entry.at_s < 0.0:
		return "a timetable entry at %s s of wave %d (0 or later)" % [entry.at_s, entry.wave]
	if NightTicks.of(entry.at_s) >= NightTicks.of(def.lull_from_s):
		return "a timetable entry at %s s of wave %d, in the lull (from %s s): nothing new is due in a lull" \
				% [entry.at_s, entry.wave, def.lull_from_s]
	return DeadRules.start_problem(warning_of(entry, def), def.section_count)


## Pure: everything wrong with `def`'s timetable, one line each; empty when it is good, and for a def
## with no timetable (its wave numbers are then not looked at: test defs leave them at 0). With bad
## wave numbers that is the one problem, and no entry is looked at.
static func timetable_problems(def: NightDef) -> PackedStringArray:
	var problems: PackedStringArray = []
	if def.timetable.is_empty():
		return problems
	var numbers: String = numbers_problem(def)
	if not numbers.is_empty():
		problems.append(numbers)
		return problems
	for entry: TimetableEntry in def.timetable:
		var problem: String = entry_problem(entry, def)
		if not problem.is_empty():
			problems.append(problem)
	return problems


## Pure: a timetable entry as a warning due on its tick, with its kind and place as the entry has
## them (DeadRules.at_rest() puts the fields its kind does not use at rest).
static func warning_of(entry: TimetableEntry, def: NightDef) -> WarningStart:
	var start: WarningStart = WarningStart.new()
	start.kind = entry.kind
	start.section = entry.section
	start.side = entry.side
	start.pier = entry.pier
	start.rolled = entry.rolled
	start.tick = due_tick(entry, def)
	return start


## Step 5 (AD-34), after NIGHT_STARTED and before the gate: the toll (story 2.8 D5). A stroke that rings on
## this tick is a BELL_STRUCK; the last of its wave's toll is followed at once by TALLY_CHALKED, the board's
## new count. Before the gate, so a warning due on a wave's first tick comes after the wave's own sound.
static func toll(sim: NightSim) -> void:
	var stroke: int = stroke_at(sim.tick, sim.def)
	if stroke == 0:
		return
	var struck: NightEvent = NightEvent.make(NightEvent.Kind.BELL_STRUCK)
	struck.sound = TOLL_SOUND
	struck.amount = stroke
	sim.emit(struck)
	if stroke == wave_of(sim.tick, sim.def):
		var chalked: NightEvent = NightEvent.make(NightEvent.Kind.TALLY_CHALKED)
		chalked.amount = tallies_at(sim.tick + 1, sim.def)
		sim.emit(chalked)


## Step 5 (AD-34), after the toll: the gate (D3). In this order:
## 1. the gap counts down by one, whether or not anything waits;
## 2. every pending warning due on this tick joins the back of `held`, in list order (the one
##    comparison with the clock: the timetable's);
## 3. if one is held, the gap is over and a cry slot is free, the first held starts
##    (DeadRules.start_warning(): WARNING_STARTED, then CRY_STARTED) and the gap begins again;
## 4. every warning that came due on this tick and did not start on it emits WARNING_HELD, once.
## So at most one warning starts on a tick, the first due starts first, and one that started on tick
## T lets the next start on T + 90 at the earliest. Step 6 frees a slot on a warning's last tick,
## after this step ran: a held warning takes it on the tick after (story 2.2 D10).
static func tick(sim: NightSim) -> void:
	var waves: WaveState = sim.waves
	if waves.gap_left > 0:
		waves.gap_left -= 1
	var came_due: Array[WarningStart] = []
	var later: Array[WarningStart] = []
	for entry: WarningStart in sim.pending_warnings:
		if entry.tick == sim.tick:
			came_due.append(entry)
		else:
			later.append(entry)
	sim.pending_warnings = later
	waves.held.append_array(came_due)
	var started: WarningStart = null
	if not waves.held.is_empty() and waves.gap_left == 0 and VoiceRules.free_slot(sim.voices) > 0:
		started = waves.held.pop_front()
		DeadRules.start_warning(started, sim)
		waves.gap_left = sim.ticks.warning_gap
	for entry: WarningStart in came_due:
		if entry != started:
			sim.emit(DeadRules.event_at(NightEvent.Kind.WARNING_HELD, entry.kind, entry.section, entry.side, entry.pier,
					sim.geometry))
