## The ally's lines (AD-32; story 2.6 D2): each line's id, its caption and its length in ticks. The
## sim reads no files, so it times a line (its caption, the gap before the next line, the lesson's
## next step in story 2.9) from the length written here, and test_ally_lines.gd fails if a length
## differs from its clip's by more than a tick: a new recording that is longer or shorter is caught.
##
## A caption says exactly what the voice says (UX-26): no speaker name, no arrow, no level word
## added. The first three are the GDD's level calls (Game Mechanics 1), the lesson's first two are
## GD-76's, and `Listen again.` is the GDD's "listen again" as a sentence; final wording is story
## 5.10's. Each line is also a row of content/sound_cues.gd, on the Ally bus (a test holds the two
## tables together). The lengths are the stand-in tones' until Sonlm's recordings arrive
## (game/WATCH.md says what to change then).
class_name AllyLines
extends RefCounted

## A row's columns.
const LINE: int = 0
const CAPTION: int = 1
const TICKS: int = 2

## [line id, caption, ticks at 60 a second].
const ROWS: Array[Array] = [
	[&"ally_below", "Below!", 36],
	[&"ally_above", "Above!", 36],
	[&"ally_inside", "In the walls!", 60],
	[&"lesson_open", "Listen. When one calls, turn to it.", 180],
	[&"lesson_yes", "Yes.", 30],
	[&"lesson_again", "Listen again.", 60],
]


## True when `id` is a line the ally can say.
static func has(id: StringName) -> bool:
	return not _row(id).is_empty()


## The words of `id`, as the voice says them; empty for an id that is no line.
static func caption(id: StringName) -> String:
	var found: Array = _row(id)
	return "" if found.is_empty() else found[CAPTION]


## How long `id` takes to say, in ticks; 0 for an id that is no line.
static func ticks(id: StringName) -> int:
	var found: Array = _row(id)
	return 0 if found.is_empty() else found[TICKS]


## Every line id, in table order.
static func ids() -> Array[StringName]:
	var out: Array[StringName] = []
	for one: Array in ROWS:
		out.append(one[LINE])
	return out


## The row of `id`; empty when it has none.
static func _row(id: StringName) -> Array:
	for one: Array in ROWS:
		if one[LINE] == id:
			return one
	return []
