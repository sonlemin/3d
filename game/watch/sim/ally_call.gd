## One line the ally is due to say and has not started (story 2.6 D7): plain data in
## AllyState.queue. A call for a warning carries that warning's facts itself, because the dead may
## be gone when the call starts: a call asked 4 s into a 6 s warning can wait past its end. A line
## with no warning (a StartState's, the lesson's in story 2.9) has `dead_id` 0, `dead_kind` -1 and
## the place at rest. Only AllyRules makes and changes one.
class_name AllyCall
extends RefCounted

## The line, an id of content/ally_lines.gd.
var line: StringName = &""
## Ticks it may still wait: NightTicks.ally_drop when it comes due, one less each tick; still queued
## at 0, it is dropped.
var left: int = 0
## The warning it is for: the dead's id, 0 for none.
var dead_id: int = 0
## Set from NightTypes.DeadKind; -1 for none (a plain int, as NightEvent.dead_kind is).
var dead_kind: int = -1
## The warning's place, as its DeadState had it.
var section: int = 0
var side: NightTypes.Side = NightTypes.Side.LEFT
var pier: NightTypes.Pier = NightTypes.Pier.FAR


## A line with no warning, with `wait` ticks to start in.
static func of_line(line_id: StringName, wait: int) -> AllyCall:
	var made: AllyCall = AllyCall.new()
	made.line = line_id
	made.left = wait
	return made


## The call of `dead`'s warning: `line_id`, with `wait` ticks to start in and the warning's facts.
static func of_warning(line_id: StringName, wait: int, dead: DeadState) -> AllyCall:
	var made: AllyCall = of_line(line_id, wait)
	made.dead_id = dead.id
	made.dead_kind = dead.kind
	made.section = dead.section
	made.side = dead.side
	made.pier = dead.pier
	return made


## For NightSim.checksum(): every fact, in a fixed order.
func values() -> Array:
	return [line, left, dead_id, dead_kind, section, side, pier]
