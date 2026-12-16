## One line the ally is to say on a tick (story 2.6 D9; R10's pattern): a StartState places them, for
## a test or a show-me setup. It is what lets the lesson's three lines be said, shown and heard
## before story 2.9 has the rules that say them. On its tick the line joins the ally's queue like a
## warning's call: it waits its turn, and is dropped if it cannot start within 4 s. It is asked for
## by name, so NightDef.ally_calls (whether warnings are called) is not asked.
class_name AllyLineStart
extends RefCounted

## The line, an id of content/ally_lines.gd.
var line: StringName = &""
## The tick the line is due on, 0 or later.
var tick: int = 0


## `line_id`, due on `on_tick`.
static func at(line_id: StringName, on_tick: int) -> AllyLineStart:
	var entry: AllyLineStart = AllyLineStart.new()
	entry.line = line_id
	entry.tick = on_tick
	return entry


## For NightSim.checksum(): every fact, in a fixed order.
func values() -> Array:
	return [line, tick]
