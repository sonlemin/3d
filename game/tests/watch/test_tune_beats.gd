## The tune's beats (story 2.7 D19): where the stand-in phrase's five notes begin, in ticks, so that
## the ropes of its rail sway in time with it. Held against the script that makes the clip, read as
## text: a phrase made anew with other notes fails here until the beats follow it.
extends WatchTest

const SCRIPT_PATH: String = "res://tools/make_watch_stand_ins.py"


## Where the notes of a `PHRASE_NOTES = [[hz, seconds], ...]` line begin, in ticks of 60 a second:
## each at the sum of the lengths before it. Empty when `text` has no such line.
func _starts_in(text: String) -> Array[int]:
	var out: Array[int] = []
	for line: String in text.split("\n"):
		if not line.begins_with("PHRASE_NOTES = "):
			continue
		var notes: Variant = JSON.parse_string(line.trim_prefix("PHRASE_NOTES = "))
		var seconds: float = 0.0
		if notes is Array:
			for note: Array in notes:
				out.append(roundi(seconds * 60.0))
				seconds += note[1] as float
	return out


func _test_the_beats() -> void:
	_check("beats: 0, 51, 93, 153 and 198, in a phrase of 258 ticks", TuneBeats.TICKS == [0, 51, 93, 153, 198]
			and TuneBeats.PHRASE_TICKS == 258, "%s %d" % [TuneBeats.TICKS, TuneBeats.PHRASE_TICKS])
	_check("beats: the phrase is as long as the sim's cry clip", TuneBeats.PHRASE_TICKS == NightTicks.new().cry_clip,
			str(NightTicks.new().cry_clip))
	var starts: Array[int] = _starts_in(FileAccess.get_file_as_string(SCRIPT_PATH))
	_check("beats: they are where the stand-in phrase's five notes begin", starts.size() == 5 and starts == TuneBeats.TICKS, str(starts))
	# The reading can fail: a phrase with a longer first note gives other beats, and no line none.
	_check("beats: a phrase with other notes gives other beats", _starts_in("x = 1\nPHRASE_NOTES = [[110.0, 0.95], [130.0, 0.7]]\n") == [0, 57]
			and _starts_in("NOTES = [[110.0, 0.95]]").is_empty())


func _test_which_beat_and_how_far() -> void:
	# The beats counted without end: 0 to 4 in the first phrase, 5 at the top of the second (tick 258).
	var cases: Dictionary[int, int] = {0: 0, 50: 0, 51: 1, 92: 1, 93: 2, 153: 3, 197: 3, 198: 4, 257: 4, 258: 5, 308: 5, 309: 6, 516: 10}
	var wrong: PackedStringArray = []
	for run: int in cases:
		if TuneBeats.beat_at(run) != cases[run]:
			wrong.append("%d: %d" % [run, TuneBeats.beat_at(run)])
	_check("beats: which beat it is on written-out ticks", wrong.is_empty(), str(wrong))
	# Between tick 51 and tick 93 there are 42 ticks: tick 72 is halfway. From 198 the next is 258.
	_check("beats: how much of the way to the next has gone", TuneBeats.part_at(51) == 0.0 and is_equal_approx(TuneBeats.part_at(72), 0.5)
			and is_equal_approx(TuneBeats.part_at(92), 41.0 / 42.0) and is_equal_approx(TuneBeats.part_at(228), 0.5)
			and TuneBeats.part_at(258) == 0.0 and is_equal_approx(TuneBeats.part_at(330), 0.5), "%f %f" % [TuneBeats.part_at(72), TuneBeats.part_at(228)])
