## One night (AD-1, AD-2, AD-32): every rule and all state, node-free. Into it go only the move
## wish, the view and button commands; out of it come the events of each tick and state read
## through its fields. Only the sim changes night state: the fields below are read-only outside
## watch/sim/.
##
## advance() runs the 13 steps of AD-34 for the current tick, then adds 1: the first call is
## tick 0 (AD-33), and its events carry t = 0.0. Begun on tick T and lasting N ticks means done
## on tick T + N.
class_name NightSim
extends RefCounted

## AD-67: a move wish a little over length 1 from float rounding is not a fault.
const MOVE_SLACK: float = 0.00001

var def: NightDef
## The seed the night was built from (AD-3); NIGHT_STARTED carries it.
var night_seed: int = 0
var geometry: SpanGeometry
var span: SpanState
## The night's one generator (AD-33), seeded once; used only inside the sim.
var rng: RandomNumberGenerator = RandomNumberGenerator.new()
var faults: WatchFaults
## The tick advance() runs next.
var tick: int = 0
## This tick's move wish: world X/Z, length <= 1. WardenRules.walk() reads it.
var move_wish: Vector2 = Vector2.ZERO
## This tick's view in radians: yaw 0 faces -Z, positive turns left; pitch 0 is level, positive up.
var yaw: float = 0.0
var pitch: float = 0.0
## The commands taken this tick, in arrival order, each already handed to HoldRules; kept for
## the night recording (epic 6).
var commands: Array[NightCommand] = []
## Where the warden stands (AD-67). Only WardenRules moves it.
var warden: WardenState = WardenState.new()
## GD-19's walking speed in metres a tick, converted once (AD-33).
var walk_step: float = 0.0
## Every duration in ticks, converted once (AD-33, Data Patterns).
var ticks: NightTicks
## What the warden looks at this tick (LookRules, step 1): derived each tick, never carried over.
var look: LookTarget = LookTarget.none()
## Story 3.0: the section ahead whose rig could be worked from here (LookRules.ahead()).
var ahead: LookTarget = LookTarget.none()
## The hands: the hold in progress and the forearm (Novel Pattern 3). Only HoldRules changes them.
var hands: HandsState = HandsState.new()
## UX-39's Holds option, a rule: set by NightCommand.set_option(). Hold until then.
var holds: NightTypes.Holds = NightTypes.Holds.HOLD
## The dead that exist (story 2.2: in their warning phase only), in the order they started. Only
## DeadRules adds, changes and removes them.
var dead: Array[DeadState] = []
## Which of the dead holds each cry slot (AD-5, AD-7). Only VoiceRules changes it.
var voices: VoiceState = VoiceState.new()
## The warnings that are not due yet (story 2.2 D7; story 2.5 D2): the StartState's good entries in
## list order, then the timetable's good entries in timetable order, each with the tick it is due on
## and the fields its kind does not use at rest. One list and one way to start: WaveRules.tick()
## takes each as its tick comes, and from then on it is held or started.
var pending_warnings: Array[WarningStart] = []
## The gate's base facts (story 2.5 D3): the warnings that are due and wait, and the countdown to
## the next start. Only WaveRules changes them.
var waves: WaveState = WaveState.new()
## The id the next of the dead gets: from 1, never reused in a night.
var next_dead_id: int = 1
## Story 3.0: the rail (section, side) of the last Grappler's warning, which the next does not pick again (GD-20); a
## section of 0 before the first. And the town's windows that still burn.
var last_rail: Vector2i = Vector2i.ZERO
var windows_lit: int = DeadConstants.TOWN_WINDOWS
## The ally's base facts (story 2.6 D7): the line being said, the lines that wait, the warnings whose
## call was asked, the StartState's lines still to come. Only AllyRules changes them.
var ally: AllyState = AllyState.new()
## UX-25's cue mode, a rule (story 2.6 D10): set by NightCommand.set_option(). In the light until
## then; the setting and its copy into a new night are story 5.8's. The ally reads it (AllyRules), and
## since story 2.7 so do the cues' rule and the flame's lean (CueRules, LightRules).
var cue_mode: NightTypes.CueMode = NightTypes.CueMode.IN_THE_LIGHT

## The 13 steps of AD-34, in order.
var _steps: Array[Callable] = []
var _next_move: Vector2 = Vector2.ZERO
var _next_yaw: float = 0.0
var _next_pitch: float = 0.0
var _queued: Array[NightCommand] = []
## This tick's events, handed out by advance().
var _events: Array[NightEvent] = []
## Set by the ending step's rule (none yet); after it advance() returns nothing.
var _ended: bool = false


## A full span of `night`, then its StartState applied through the parts ledger. Nothing is
## emitted while building; NIGHT_STARTED comes on the first tick.
## A def without at least one section of one plank is `sim.bad_def`, raised to 1.
func _init(night: NightDef, from_seed: int, night_faults: WatchFaults) -> void:
	def = night
	faults = night_faults
	night_seed = from_seed
	rng.seed = from_seed
	if def.section_count < 1 or def.planks_per_section < 1:
		faults.report(&"sim.bad_def", "%s: %d sections of %d planks (at least 1 of each)"
				% [def.name, def.section_count, def.planks_per_section])
		def.section_count = maxi(def.section_count, 1)
		def.planks_per_section = maxi(def.planks_per_section, 1)
	geometry = SpanGeometry.new(def, faults)
	span = SpanState.new(def.section_count, def.planks_per_section, faults)
	_apply_start(def.start)
	_apply_timetable()
	_look_at_toll()
	walk_step = WardenConstants.WALK_SPEED / NightTicks.TICKS_PER_SECOND
	ticks = NightTicks.new()
	_place_warden(def.start)
	_steps = [
		_step_inputs, _step_holds, _step_rigs, _step_consequences_of_actions, _step_clock,
		_step_dead, _step_loads, _step_consequences_of_loads, _step_crossings_and_windows,
		_step_lanterns, _step_wounds_and_name, _step_voices_and_ally, _step_ending,
	]


## The move wish for the next tick (AD-67). Longer than 1 is a fault, clamped; a wish that is
## not a finite number is a fault and counts as standing still.
func set_move(direction: Vector2) -> void:
	if not direction.is_finite():
		faults.report(&"sim.bad_input", "move wish %s" % direction)
		direction = Vector2.ZERO
	if direction.length() > 1.0 + MOVE_SLACK:
		faults.report(&"sim.move_too_long", "length %.3f" % direction.length())
	_next_move = direction.limit_length(1.0)


## The view for the next tick, in radians. A view that is not a finite number is a fault and
## the last view stands.
func set_view(view_yaw: float, view_pitch: float) -> void:
	if not is_finite(view_yaw) or not is_finite(view_pitch):
		faults.report(&"sim.bad_input", "view %f, %f" % [view_yaw, view_pitch])
		return
	_next_yaw = view_yaw
	_next_pitch = view_pitch


## Queued for the next advance(), in arrival order. A null command is a fault and is dropped.
func command(cmd: NightCommand) -> void:
	if cmd == null:
		faults.report(&"sim.bad_input", "a null command")
		return
	_queued.append(cmd)


## Runs one tick and returns its events in order.
func advance() -> Array[NightEvent]:
	if _ended:
		return []
	for step: Callable in _steps:
		step.call()
	tick += 1
	var out: Array[NightEvent] = _events
	_events = []
	return out


## The one of the dead with that id; null when there is none (it is gone, or never was).
func dead_by_id(id: int) -> DeadState:
	for one: DeadState in dead:
		if one.id == id:
			return one
	return null


## How a rule reports what happened (AD-67): stamps the time and keeps the event for advance().
func emit(event: NightEvent) -> void:
	event.t = float(tick) / NightTicks.TICKS_PER_SECOND
	_events.append(event)


## A designed "no" (AD-28, AD-67): emits REFUSED with its reason. For an action that has a
## target (every reason but NO_ACTION_HERE) the event also names the section, the action as `id`
## and, for a rail, the side.
func refuse(reason: NightTypes.Reason, target: LookTarget, action: NightTypes.HandAction) -> void:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.REFUSED)
	event.reason = reason
	if action != NightTypes.HandAction.NONE:
		event.section = target.section
		event.id = HandRules.id_of(action)
		if action == NightTypes.HandAction.STRIP_RAIL:
			event.side = target.side
	emit(event)


## A hash of the tick, every part count, the warden's base facts (the feet, the timed move and,
## since story 1.6, its section, way, ends and length, and the push),
## the view, the hands (the hold and the forearm), the Holds option, the span's load facts (weights,
## lifts to come, fallen, creak and groan, story 1.5), the dead (since story 2.7 with the lesson's hold on
## each one's cue), the cry slots, the warnings not yet due and the next dead id (story 2.2), the gate's facts (the warnings held and the gap left, story
## 2.5), the cue mode and the ally's facts (the line and its ticks, the lines queued, the warnings
## asked, the lines to come; story 2.6), and the generator's state (AD-37): the determinism test
## now, the replay check in epic 6.
func checksum() -> int:
	return hash(checksum_values())


## Every value the checksum hashes, in a fixed order. Apart from checksum(), only a test reads it,
## for a base fact that no two nights reachable through ticks differ in alone (the slot table,
## which follows from the dead; the gap left, which follows from the warning that started last).
func checksum_values() -> Array:
	var values: Array = [tick, rng.state, yaw, pitch, holds]
	values.append_array(warden.values())
	values.append_array(span.counts())
	values.append_array(hands.values())
	values.append_array(span.values())
	for one: DeadState in dead:
		values.append(one.values())
	values.append(voices.values())
	for entry: WarningStart in pending_warnings:
		values.append(entry.values())
	values.append(waves.values())
	values.append(next_dead_id)
	values.append(cue_mode)
	values.append(ally.values())
	values.append(last_rail)
	values.append(windows_lit)
	return values


## 1. Inputs (AD-34): the move wish and the view; the warden's timed move counts down (AD-52: the
## climb back of story 1.5; story 1.6's edging and crossing, which end here and may chain the next
## section's move or turn back), then the warden walks and the push of story 1.6 D1 is counted (it
## may begin an edging or a crossing) (WardenRules); the look target is worked out from the eye
## (AD-47, LookRules); then each queued command, in the order it arrived, goes to HoldRules, which
## starts, refuses or cancels a hold, or ignores it while the warden is not walking.
func _step_inputs() -> void:
	move_wish = _next_move
	yaw = _next_yaw
	pitch = _next_pitch
	WardenRules.tick_moves(self)
	WardenRules.walk(self)
	look = LookRules.target(warden.position + Vector3(0.0, WardenConstants.EYE_HEIGHT, 0.0), yaw, pitch,
			geometry, span)
	ahead = LookRules.ahead(warden.position, yaw, geometry, span) if WardenRules.walking(self) else LookTarget.none()
	commands = _queued
	_queued = []
	for cmd: NightCommand in commands:
		HoldRules.take(cmd, self)


## 2. Holds and taps (AD-34): first whether the running action is still possible, then
## progress, then completion (HoldRules). Taps arrive in epic 4.
func _step_holds() -> void:
	HoldRules.tick(self)


## 3. Rigs in motion (AD-34): a trapdoor's drop, a beam's sweep. No rule yet (epic 4).
func _step_rigs() -> void:
	pass


## 4. Consequences of what steps 2 and 3 changed (AD-34, AD-48): ConsequenceRules.settle(). Since
## story 1.6 a strip that takes the warden's last plank puts them on its side beam here (GD-68,
## warden_on_beams), and one beside it steps back (D3).
func _step_consequences_of_actions() -> void:
	ConsequenceRules.settle(self)


## 5. The wave clock and the timetable (AD-34): warnings that are due start, or wait (AD-7).
## Tick 0 is the night's first toll (AD-33): NIGHT_STARTED. Then the toll (WaveRules.toll(), story 2.8): a
## stroke of the town's bell if one rings on this tick (BELL_STRUCK), and on the last of its wave's the
## tally (TALLY_CHALKED). Then the gate (WaveRules.tick(), story 2.5): every warning due on this tick, a
## StartState's or the timetable's, joins those held; the first held starts if 1.5 s have passed since the
## last start and a cry slot is free (it takes the slot and emits WARNING_STARTED, then CRY_STARTED, its
## first cry); each one that came due on this tick and did not start on it emits WARNING_HELD.
func _step_clock() -> void:
	if tick == 0:
		var started: NightEvent = NightEvent.make(NightEvent.Kind.NIGHT_STARTED)
		started.id = def.name
		started.seed = night_seed
		emit(started)
	WaveRules.toll(self)
	WaveRules.tick(self)


## 6. The dead, including one reaching the warden (AD-34). The lifts of story 1.5's D1, which stand
## in for one of them walking off a section, run here; then, since story 2.2, each warning counts
## down and ends on its tick (DeadRules.tick(): WARNING_ENDED, its slot freed). So a warning due, or
## waiting, on the very tick another ends finds that slot still held (step 5 ran first) and can take
## it on the tick after. Since story 2.4 a
## warning also sounds the rest of its score here, each part on its tick after the count: a later
## cry (CRY_STARTED: a Diver's second shriek, a nest's later sobs) or the straining rope (SOUNDED).
## Nothing arrives when a warning ends, and nobody walks the deck, until epic 3.
func _step_dead() -> void:
	SpanRules.take_lifts(self)
	DeadRules.tick(self)


## 7. Loads, creaks, groans and collapses (AD-34): SpanRules.tick_loads(). An open section's
## strength is its side beams' 2 (story 1.6).
func _step_loads() -> void:
	SpanRules.tick_loads(self)


## 8. Consequences of what step 7 changed (AD-34, AD-48): ConsequenceRules.settle(). Since story
## 1.6 a warden edging along a section that fell catches the edge here (AC 10).
func _step_consequences_of_loads() -> void:
	ConsequenceRules.settle(self)


## 9. Crossings and windows (AD-34). No rule yet (epic 3).
func _step_crossings_and_windows() -> void:
	GrapplerRules.cross_into_town(self)


## 10. Lanterns, oil and what is lit (AD-34). Nothing to tick: what is lit, which cues show and where
## the flame leans are worked out when asked and never stored (AD-35; LightRules, CueRules, story 2.7),
## and no event is made of them. Oil, the shutter and hung lanterns arrive in epic 4.
func _step_lanterns() -> void:
	pass


## 11. Wounds, the name (the hum's range, reading it), and the night-wide countdowns (the dead
## standing still, hurrying) (AD-34). No rule yet (epics 4 and 5).
func _step_wounds_and_name() -> void:
	pass


## 12. Voices, the ally, and the scoring marks for the log (AD-34). The ally (AllyRules.tick(), story
## 2.6): the line being said grows a tick older, the marks 2 s and 4 s into each warning ask for its
## call, a StartState's lines come due, the first line waiting starts if the ally is free
## (ALLY_CALLED) and one that has waited 4 s is dropped (ALLY_CALL_DROPPED). Steps 1, 5 and 6 ran
## before it: this tick's view and place, this tick's starts, and every warning's countdown. No voice
## rule here yet: a warning's slot is taken in step 5 and freed in step 6 (story 2.2), its later
## cries are emitted in step 6 with its countdown (story 2.4), and the limit and the spacing of
## warnings are step 5's gate (story 2.5); the voices of the dead on the deck are epic 3's, the
## log's marks story 2.11's.
func _step_voices_and_ally() -> void:
	AllyRules.tick(self)


## 13. The ending (AD-34): always the last event of its tick; dawn wins a tie. No rule yet:
## nothing ends a night in this story.
func _step_ending() -> void:
	pass


## Moves what `start` takes off the span into the warden's hand, fells the sections that start
## fallen (story 1.6), and places its test weights and lifts (story 1.5). A section outside 1 to n,
## or a count outside 0 to the planks per section, is `span.bad_start`: skipped or clamped. So is a
## negative count of weights (clamped to 0); a lift on a bad section or before tick 0, or more lifts
## on a section than its weights, is `span.bad_start` and that lift is dropped. Weights or a lift on
## a section that starts fallen are `span.bad_start` and skipped. Then the warnings it places
## (story 2.2: _apply_warnings()); the timetable's follow them (_apply_timetable()). Last, the lines
## it has the ally say (story 2.6: _apply_lines()).
func _apply_start(start: StartState) -> void:
	for section: int in start.planks:
		var left: int = start.planks[section]
		if section < 1 or section > def.section_count:
			faults.report(&"span.bad_start", "planks of section %d (1 to %d)" % [section, def.section_count])
			continue
		if left < 0 or left > def.planks_per_section:
			faults.report(&"span.bad_start", "section %d at %d planks (0 to %d)"
					% [section, left, def.planks_per_section])
			left = clampi(left, 0, def.planks_per_section)
		SpanRules.move_parts(NightTypes.Part.PLANK, def.planks_per_section - left,
				PartPlace.deck(section), PartPlace.hand(), self)
	for rail: Vector2i in start.stripped_rails:
		if rail.x < 1 or rail.x > def.section_count or not NightTypes.Side.values().has(rail.y):
			faults.report(&"span.bad_start", "stripped rail %s" % rail)
			continue
		SpanRules.move_parts(NightTypes.Part.ROPE, 1, PartPlace.rail(rail.x, rail.y as NightTypes.Side),
				PartPlace.hand(), self)
	_apply_trapdoors(start.trapdoors)
	_apply_fallen(start.fallen)
	for section: int in start.weights:
		var count: int = start.weights[section]
		if section < 1 or section > def.section_count:
			faults.report(&"span.bad_start", "weights on section %d (1 to %d)" % [section, def.section_count])
			continue
		if span.fallen(section):
			faults.report(&"span.bad_start", "weights on section %d, which starts fallen" % section)
			continue
		if count < 0:
			faults.report(&"span.bad_start", "%d weights on section %d" % [count, section])
			count = 0
		span.add_weights(section, count)
	var lifted: Dictionary[int, int] = {}
	for lift: Vector2i in start.lifts:
		if lift.x < 1 or lift.x > def.section_count or lift.y < 0:
			faults.report(&"span.bad_start", "lift %s (section 1 to %d, tick 0 or later)" % [lift, def.section_count])
			continue
		if span.fallen(lift.x):
			faults.report(&"span.bad_start", "lift %s on section %d, which starts fallen" % [lift, lift.x])
			continue
		if lifted.get(lift.x, 0) >= span.weights(lift.x):
			faults.report(&"span.bad_start", "lift %s: more lifts than weights on section %d" % [lift, lift.x])
			continue
		lifted[lift.x] = lifted.get(lift.x, 0) + 1
		span.add_lift(lift)
	_apply_warnings(start.warnings)
	_apply_lines(start.lines)


## Story 3.0: the trapdoors the night starts with.
func _apply_trapdoors(trapdoors: Array[int]) -> void:
	for section: int in trapdoors:
		if section < 1 or section >= def.section_count or HandRules.check(NightTypes.HandAction.BUILD_TRAPDOOR,
				LookTarget.ahead(section), def, span) != NightTypes.Reason.NONE:
			faults.report(&"span.bad_start", "a trapdoor on section %d (1 to %d, with 4 planks, and 2 ropes in hand)"
					% [section, def.section_count - 1])
			continue
		SpanRules.move_parts(NightTypes.Part.ROPE, SpanConstants.TRAPDOOR_ROPES, PartPlace.hand(), PartPlace.rig(section), self)


## Story 2.2 D7: keeps the StartState's warnings, in list order, for step 5's gate to take on the
## ticks they are due. A bad entry (DeadRules.start_problem()) is `dead.bad_start` and is dropped; a
## good one is kept as a copy with the fields its kind does not use at rest.
func _apply_warnings(warnings: Array[WarningStart]) -> void:
	for entry: WarningStart in warnings:
		var problem: String = DeadRules.start_problem(entry, def.section_count)
		if not problem.is_empty():
			faults.report(&"dead.bad_start", problem)
			continue
		pending_warnings.append(DeadRules.at_rest(entry))


## Story 2.6 D9: keeps the StartState's lines for the ally, in list order, for step 12 to take on the
## ticks they are due. A bad entry (null, a line content/ally_lines.gd does not have, a tick below
## 0) is `ally.bad_start` and is dropped; a good one is kept as a copy.
func _apply_lines(lines: Array[AllyLineStart]) -> void:
	for entry: AllyLineStart in lines:
		if entry == null or not AllyLines.has(entry.line) or entry.tick < 0:
			faults.report(&"ally.bad_start", "a null line" if entry == null
					else "the line '%s' due on tick %d (a line of the ally's, on tick 0 or later)" % [entry.line, entry.tick])
			continue
		ally.lines_due.append(AllyLineStart.at(entry.line, entry.tick))


## Story 2.5 D2, D5: the def's timetable, after the StartState's warnings. Each good entry is kept as
## a warning due on its tick (WaveRules.warning_of()), at rest as a StartState's is. A def with no
## timetable is not looked at. Wave numbers that make no sense are `wave.bad_timetable`, once, and
## every entry is dropped; a bad entry (WaveRules.entry_problem(): one due in a lull, too) is
## `wave.bad_timetable` and is dropped.
func _apply_timetable() -> void:
	if def.timetable.is_empty():
		return
	var numbers: String = WaveRules.numbers_problem(def)
	if not numbers.is_empty():
		faults.report(&"wave.bad_timetable", numbers)
		return
	for entry: TimetableEntry in def.timetable:
		var problem: String = WaveRules.entry_problem(entry, def)
		if not problem.is_empty():
			faults.report(&"wave.bad_timetable", problem)
			continue
		pending_warnings.append(DeadRules.at_rest(WaveRules.warning_of(entry, def)))


## Story 2.8 D6: a def whose waves cannot hold its tolls (WaveRules.toll_problem()) is `wave.bad_toll`,
## said once here; WaveRules then rings nothing and counts no tally for it, and the rest of the night runs.
func _look_at_toll() -> void:
	var problem: String = WaveRules.toll_problem(def)
	if not problem.is_empty():
		faults.report(&"wave.bad_toll", problem)


## Story 1.6 AC 11: each section of `fallen` starts as a gap. What is still on its deck and its
## rails goes to lost through the ledger (what the StartState took off first is in hand already), so
## the def's totals hold. A section outside 1 to n is `span.bad_start` and skipped; a repeat is
## ignored. Nothing is emitted: the night begins with the gap.
func _apply_fallen(fallen: Array[int]) -> void:
	for section: int in fallen:
		if section < 1 or section > def.section_count:
			faults.report(&"span.bad_start", "fallen section %d (1 to %d)" % [section, def.section_count])
			continue
		if span.fallen(section):
			continue
		span.set_fallen(section)
		SpanRules.move_parts(NightTypes.Part.PLANK, span.planks(section), PartPlace.deck(section), PartPlace.lost(), self)
		for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
			if span.rail_standing(section, side):
				SpanRules.move_parts(NightTypes.Part.ROPE, 1, PartPlace.rail(section, side), PartPlace.lost(), self)


## Story 1.3 decision D3: the warden starts at `start.warden_along` on the centre line, or on the
## landing's centre for -1.0. A start that cannot be stood on is `warden.bad_start`, and the
## warden starts on the landing. Runs after the planks are set, which decide what can be stood on.
func _place_warden(start: StartState) -> void:
	warden.position = geometry.warden_start()
	if start.warden_along == -1.0:
		return
	var placed: Vector3 = Vector3(0.0, 0.0, geometry.world_z(start.warden_along))
	if not WardenRules.can_stand(placed, self):
		faults.report(&"warden.bad_start", "along %f cannot be stood on; the warden starts on the landing"
				% start.warden_along)
		return
	warden.position = placed
