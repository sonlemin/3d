## The ally's base facts (AD-35; story 2.6 D6, D7, D9). Only AllyRules changes them. Never stored,
## always worked out (AllyRules): whether a caption shows and which, whether the ally is speaking,
## whether it is free, and the wave a warning belongs to (WaveRules.wave_of()).
class_name AllyState
extends RefCounted

## The line that is being spoken, or whose caption or the gap after it still runs; empty when the
## ally is free.
var line: StringName = &""
## The ticks since `line` began: 0 on the tick it began. 0 when the ally is free.
var line_ticks: int = 0
## The lines that are due and have not started, in the order they came due. The first is the next
## to start.
var queue: Array[AllyCall] = []
## The ids of the dead whose call was asked while their warning runs (D6): the 4 s mark asks only
## for a warning not in here, so a cue mode changed between the two marks cannot call one warning
## twice. An id leaves when its dead is no longer in the night, which until epic 3 is the tick its
## warning ends (DW-79: once the dead outlive their warning, it must leave when the warning ends).
var asked: Array[int] = []
## The StartState's good lines that are not due yet (D9), in list order.
var lines_due: Array[AllyLineStart] = []


## For NightSim.checksum(): every base fact, in a fixed order.
func values() -> Array:
	var queued: Array = []
	for one: AllyCall in queue:
		queued.append(one.values())
	var to_come: Array = []
	for entry: AllyLineStart in lines_due:
		to_come.append(entry.values())
	return [line, line_ticks, queued, asked.duplicate(), to_come]
