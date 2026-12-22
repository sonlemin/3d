## Where the tune's notes begin (story 2.7 D19): the ropes of the rail the tune comes from swing in
## time with it (CueViews, `ropes_sway`). Content, read from the clip and written out: the five notes
## of the stand-in phrase (tools/make_watch_stand_ins.py, PHRASE_NOTES) last 0.85, 0.70, 1.00, 0.75
## and 1.00 s, at 60 ticks a second. test_tune_beats.gd holds these numbers to that line. The real
## tune (story 5.9) brings its own beats (DW-69).
class_name TuneBeats
extends RefCounted

## The tick of the phrase each note begins on.
const TICKS: Array[int] = [0, 51, 93, 153, 198]
## The phrase's whole length in ticks: a cry clip's 4.3 s. The beats begin again after it, so a rope
## keeps swaying under the straining rope that follows the tune.
const PHRASE_TICKS: int = 258


## Pure: how many beats have begun `run` ticks after the tune's start, less one: 0 from the first
## note, 1 from the second, 5 from the top of the second time round.
static func beat_at(run: int) -> int:
	@warning_ignore("integer_division")
	var beat: int = (run / PHRASE_TICKS) * TICKS.size() - 1
	for tick: int in TICKS:
		if run % PHRASE_TICKS >= tick:
			beat += 1
	return beat


## Pure: how much of the way from that beat to the next has gone, 0 on the beat and under 1 before
## the next.
static func part_at(run: int) -> float:
	var at: int = run % PHRASE_TICKS
	var from: int = 0
	var to: int = PHRASE_TICKS
	for tick: int in TICKS:
		if tick <= at:
			from = tick
		else:
			to = tick
			break
	return float(at - from) / (to - from)
