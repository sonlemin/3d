## The ally (AD-32; story 2.6; GDD Game Mechanics 8; GD-39): the one other living person, at the town
## end of the span, who calls out the level of a warning. A rule of the sim: a pause freezes it, the
## log scores it (story 2.11) and the caption follows it.
##
## When a call is asked (D6): two marks on a warning's own countdown, and nothing else.
## - 2 s in: if the cue mode is Everywhere, or the warning started in waves 1 to 3, its call is asked.
## - 4 s in: if no call was asked for it yet and the warden is not facing its cry's place on that
##   tick (LookRules.faces(), GD-74), its call is asked.
## So waves 1 to 3 call every warning, and from wave 4 the ally is a safety net for what the warden
## has not turned toward. Ears only is In the light here (GDD cue-mode table: "By wave"). A night
## whose def has `ally_calls` false asks nothing.
##
## One line at a time (D7): a line that is asked joins a queue and starts when the ally is free,
## which is 0.3 s after the caption before it went; a caption stays for its line's length and at
## least 2 s. A line that has not started 4 s after it was due is dropped. say() is the one place a
## line starts, for a warning's call, a StartState's line (D9) and, in story 2.9, the lesson's.
class_name AllyRules
extends RefCounted


## Pure: the line that calls a level (GDD Game Mechanics 1: "Below!", "Above!", "In the walls!"), an
## id of content/ally_lines.gd. The tune's warning is level below, so it is called "Below!" with no
## code of its own. Every level is named and there is no `_:` arm; the empty id after the match is
## one no level has (test_ally_lines.gd walks every Level and fails on it).
static func call_line(level: NightTypes.Level) -> StringName:
	match level:
		NightTypes.Level.BELOW:
			return &"ally_below"
		NightTypes.Level.ABOVE:
			return &"ally_above"
		NightTypes.Level.INSIDE:
			return &"ally_inside"
	return &""


## Pure: how long `line`'s caption shows, in ticks: the line's own length, and at least
## NightTicks.caption_min (UX-26).
static func caption_ticks(line: StringName, ticks: NightTicks) -> int:
	return maxi(AllyLines.ticks(line), ticks.caption_min)


## Pure: how long `line` keeps the ally from starting another, in ticks: its caption and the gap
## after it (EXPERIENCE.md, caption-line).
static func busy_ticks(line: StringName, ticks: NightTicks) -> int:
	return caption_ticks(line, ticks) + ticks.caption_gap


## Pure: the line whose caption shows now; empty when none does (the ally is free, or in the gap
## after a caption). What the caption view draws: it follows this, never an event (AD-49).
static func caption(ally: AllyState, ticks: NightTicks) -> StringName:
	if ally.line_ticks < caption_ticks(ally.line, ticks):
		return ally.line
	return &""


## Pure: true while the voice itself is still saying the line (story 2.9's lesson waits on it).
static func speaking(ally: AllyState) -> bool:
	return ally.line_ticks < AllyLines.ticks(ally.line)


## Pure: true when a line can start: none is being said, shown or followed by its gap. (Not
## `free()`: that name is Object's own.)
static func is_free(ally: AllyState) -> bool:
	return ally.line == &""


## The one place a line starts (D7): the ally is busy with `due`'s line from this tick, and
## ALLY_CALLED says so, with the line as its id and its sound and, for a warning's call, that
## warning's facts. Called only when the ally is free: its `line_ticks` are 0 then, which is the
## tick a line begins on.
static func say(due: AllyCall, sim: NightSim) -> void:
	sim.ally.line = due.line
	var event: NightEvent = _event(NightEvent.Kind.ALLY_CALLED, due, sim.geometry)
	event.sound = due.line
	sim.emit(event)


## Step 1, from HoldRules.take(): the cue mode option (D10; UX-25). A value that is no CueMode is
## `sim.bad_input` and changes nothing. A change counts for every mark reached from this tick on,
## and cancels nothing that is queued.
static func set_cue_mode(value: int, sim: NightSim) -> void:
	if not NightTypes.CueMode.values().has(value):
		sim.faults.report(&"sim.bad_input", "set_option(%d, %d)" % [NightTypes.Option.CUE_MODE, value])
		return
	sim.cue_mode = value as NightTypes.CueMode


## Step 12 (AD-34), in this order (D7):
## 1. a line that runs is one tick older; when its caption and the gap after it are over, the ally
##    is free;
## 2. every queued line has one tick less to wait;
## 3. the marks (D6) over the dead in order: each call asked joins the back of the queue; then the
##    StartState's lines due on this tick, in list order (D9);
## 4. if the ally is free and a line is queued, the first queued line starts (say()): one a tick;
## 5. every line still queued with no tick left to wait is dropped (ALLY_CALL_DROPPED).
## Steps 5 and 6 ran before: a warning that began on tick T has run exactly 120 ticks here on
## T + 120, and one that ended this tick is no longer among the dead.
static func tick(sim: NightSim) -> void:
	var ally: AllyState = sim.ally
	if not is_free(ally):
		ally.line_ticks += 1
		if ally.line_ticks >= busy_ticks(ally.line, sim.ticks):
			ally.line = &""
			ally.line_ticks = 0
	for one: AllyCall in ally.queue:
		one.left -= 1
	_ask(sim)
	var later: Array[AllyLineStart] = []
	for entry: AllyLineStart in ally.lines_due:
		if entry.tick == sim.tick:
			ally.queue.append(AllyCall.of_line(entry.line, sim.ticks.ally_drop))
		else:
			later.append(entry)
	ally.lines_due = later
	if is_free(ally) and not ally.queue.is_empty():
		say(ally.queue.pop_front(), sim)
	var waiting: Array[AllyCall] = []
	for one: AllyCall in ally.queue:
		if one.left > 0:
			waiting.append(one)
		else:
			sim.emit(_event(NightEvent.Kind.ALLY_CALL_DROPPED, one, sim.geometry))
	ally.queue = waiting


## The marks (D6). First the ids of warnings that have ended leave `asked`; then, for each of the
## dead in order, the ticks its warning has run (its length less the ticks left, as
## DeadRules._sound_due() counts them) are held against the two marks.
static func _ask(sim: NightSim) -> void:
	var ally: AllyState = sim.ally
	var still: Array[int] = []
	for id: int in ally.asked:
		if sim.dead_by_id(id) != null:
			still.append(id)
	ally.asked = still
	if not sim.def.ally_calls:
		return
	for dead: DeadState in sim.dead:
		if dead.phase != DeadState.Phase.WARNING:
			continue
		var run: int = DeadRules.warning_ticks(dead.kind, sim.ticks) - dead.ticks_left
		var level: NightTypes.Level = DeadRules.level_of(dead.kind)
		var due: bool = false
		if run == sim.ticks.ally_call:
			due = sim.cue_mode == NightTypes.CueMode.EVERYWHERE \
					or WaveRules.wave_of(dead.began, sim.def) <= AllyConstants.EVERY_WARNING_UNTIL_WAVE
		elif run == sim.ticks.ally_late_call:
			due = not ally.asked.has(dead.id) and not LookRules.faces(sim.warden.position, sim.yaw,
					sim.geometry.cry_place(level, dead.section, dead.side, dead.pier))
		if due:
			ally.asked.append(dead.id)
			ally.queue.append(AllyCall.of_warning(call_line(level), sim.ticks.ally_drop, dead))


## An event of `kind` about `due`'s line: the line as `id`, and for a warning's call that warning's
## kind, level, place and id (DeadRules.event_at(), as every event of a warning is built). Pure.
static func _event(kind: NightEvent.Kind, due: AllyCall, geometry: SpanGeometry) -> NightEvent:
	var event: NightEvent = NightEvent.make(kind)
	if due.dead_id != 0:
		event = DeadRules.event_at(kind, due.dead_kind as NightTypes.DeadKind, due.section, due.side, due.pier, geometry)
		event.dead_id = due.dead_id
	event.id = due.line
	return event
