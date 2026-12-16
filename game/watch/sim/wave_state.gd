## The gate's base facts (AD-7, AD-35; story 2.5 D3): the warnings that are due and have not
## started, and how long until another may start. Only WaveRules changes them. Nothing about waves
## is stored: a wave's first tick, and the wave a tick belongs to (WaveRules.wave_of(), story 2.6),
## are arithmetic on the NightDef (D7).
class_name WaveState
extends RefCounted

## The warnings that are due and wait for the gap or for a cry slot, in the order they came due
## (on one tick: list order). The first is the next to start.
var held: Array[WarningStart] = []
## Ticks until another warning may start: NightTicks.warning_gap after a start, counted down by one
## each tick, 0 when one may. A countdown, never a comparison with the clock (AD-33).
var gap_left: int = 0


## For NightSim.checksum(): the gap, then every held entry's own values in order.
func values() -> Array:
	var waiting: Array = []
	for entry: WarningStart in held:
		waiting.append(entry.values())
	return [gap_left, waiting]
