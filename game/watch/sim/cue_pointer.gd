## One cue to draw on this tick, as CueRules.pointers() lists it (story 2.7 D10): which of the dead
## it points at, what it is, how it is drawn and where. Plain data, made when asked and never stored:
## the night's state is the dead, the feet, the lantern and the cue mode.
class_name CuePointer
extends RefCounted

var dead_id: int = 0
## The cue's id, from the row of the dead's cry in content/sound_cues.gd (`ropes_shake`).
var cue: StringName = &""
## SHOWN or SELF_LIT: a cue that is HIDDEN is not listed.
var show: NightTypes.CueShow = NightTypes.CueShow.HIDDEN
var level: NightTypes.Level = NightTypes.Level.BELOW
## Its place, as the DeadState has it: the facts its kind does not use are at rest.
var section: int = 0
var side: NightTypes.Side = NightTypes.Side.LEFT
var pier: NightTypes.Pier = NightTypes.Pier.FAR
## How many ticks its warning has run: 0 on the tick it starts. Every movement of a drawn cue is a
## function of this and, for the sway's end, of `left` (CueViews).
var run: int = 0
## How many ticks its warning still has, this one counted: 1 on the last tick the cue is listed.
var left: int = 0
