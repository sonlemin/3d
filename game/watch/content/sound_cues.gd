## The sound-and-cue table (AD-45): every sound the game can play is a row here, and every row
## names its visual cue, so no sound exists without one. A sound that is not a row cannot be
## played: the audio nodes check before they play. Cues are drawn from sim state by CueRules
## (story 2.7), never from whether audio is playing; nothing draws one until then.
##
## Story 2.2 brings the first rows, the three cries. Every other sound joins with its story.
## Bus names are written out: content/ names nothing in sound/, and a test checks each is a bus
## of the game's layout and that each cry row agrees with its level's folder and bus.
class_name SoundCues
extends RefCounted

## A row's columns.
const SOUND: int = 0
const CLIPS: int = 1
const BUS: int = 2
const CUE: int = 3
const CUE_CLASS: int = 4

## [sound id, clips (a folder under audio/watch/), bus, cue id, cue class]. The cries' cues are
## UX's pointers: the ropes of that rail shake (below), the fog over that deck swirls (above), dust
## falls from that pier (inside).
const ROWS: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"cry_above", "cries/above", &"Above", &"fog_swirls", NightTypes.Cue.POINTER],
	[&"cry_inside", "cries/inside", &"Inside", &"dust_falls", NightTypes.Cue.POINTER],
]


## True when `id` is a sound the game can play.
static func has(id: StringName) -> bool:
	return not row(id).is_empty()


## The row of `id`; empty when it has none.
static func row(id: StringName) -> Array:
	for one: Array in ROWS:
		if one[SOUND] == id:
			return one
	return []


## Every sound id, in table order.
static func ids() -> Array[StringName]:
	var out: Array[StringName] = []
	for one: Array in ROWS:
		out.append(one[SOUND])
	return out
