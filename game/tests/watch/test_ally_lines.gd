## The ally's lines (story 2.6 AC 6, 7; D2): the six lines, their captions and their lengths in ticks,
## written out; each line's row in the sound-and-cue table; the line that calls each level; and each
## length against its real clip's, so a new recording that is longer or shorter is caught.
##
## Written out from the GDD (Game Mechanics 1: "Below!", "Above!", "In the walls!"), GD-76 (the
## lesson's two lines) and the story (D2: the stand-in tones' lengths, at 60 ticks a second).
extends WatchTest

## [line id, caption, ticks].
const LINES: Array[Array] = [
	[&"ally_below", "Below!", 36],
	[&"ally_above", "Above!", 36],
	[&"ally_inside", "In the walls!", 60],
	[&"lesson_open", "Listen. When one calls, turn to it.", 180],
	[&"lesson_yes", "Yes.", 30],
	[&"lesson_again", "Listen again.", 60],
]


func _test_the_six_lines() -> void:
	var ids: Array[StringName] = AllyLines.ids()
	_check("lines: the six ids, in table order", ids == [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open",
			&"lesson_yes", &"lesson_again"], str(ids))
	_check("lines: the table has six rows", AllyLines.ROWS.size() == 6, str(AllyLines.ROWS.size()))
	for want: Array in LINES:
		var id: StringName = want[0]
		_check("lines: %s is a line" % id, AllyLines.has(id))
		_check("lines: %s says '%s'" % [id, want[1]], AllyLines.caption(id) == want[1], AllyLines.caption(id))
		_check("lines: %s lasts %d ticks" % [id, want[2]], AllyLines.ticks(id) == want[2], str(AllyLines.ticks(id)))
	_check("lines: an id that is no line has no caption and no length", not AllyLines.has(&"ally_nowhere")
			and AllyLines.caption(&"ally_nowhere") == "" and AllyLines.ticks(&"ally_nowhere") == 0 and not AllyLines.has(&"")
			and AllyLines.caption(&"") == "" and AllyLines.ticks(&"") == 0)
	# UX-26: a caption says only what the voice says: no speaker name, no arrow, no line break.
	for id: StringName in ids:
		var words: String = AllyLines.caption(id)
		_check("lines: %s's caption is one plain line" % id, not words.is_empty() and not words.contains("\n")
				and not words.contains(":") and words == words.strip_edges(), words)


func _test_the_recording_sheet_has_the_six_lines() -> void:
	# D15: Sonlm records from audio/watch/ally/RECORDING.md, whose table is written by hand. Each
	# line's file name and its words must be a row of it, so a caption reworded later cannot leave
	# the sheet asking for the old words (code review of story 2.6).
	var sheet: String = FileAccess.get_file_as_string("res://audio/watch/ally/RECORDING.md")
	_check("sheet: RECORDING.md is there", not sheet.is_empty())
	var rows: int = 0
	for text: String in sheet.split("\n"):
		if text.begins_with("| `") and text.contains(".wav` |"):
			rows += 1
	_check("sheet: its table has six rows, one per line", rows == 6 and AllyLines.ids().size() == 6, str(rows))
	for id: StringName in AllyLines.ids():
		_check("sheet: it has the row of '%s' with the caption's words" % id,
				sheet.contains("| `%s.wav` | %s |" % [id, AllyLines.caption(id)]), AllyLines.caption(id))


func _test_the_line_that_calls_a_level() -> void:
	# D2 (GDD Game Mechanics 1): below is "Below!", above "Above!", inside "In the walls!". Every level
	# has a line of the table, and none the empty id after the match.
	_check("call line: below is ally_below", AllyRules.call_line(NightTypes.Level.BELOW) == &"ally_below")
	_check("call line: above is ally_above", AllyRules.call_line(NightTypes.Level.ABOVE) == &"ally_above")
	_check("call line: inside is ally_inside", AllyRules.call_line(NightTypes.Level.INSIDE) == &"ally_inside")
	var seen: Dictionary[StringName, bool] = {}
	for level: NightTypes.Level in NightTypes.Level.values():
		var line: StringName = AllyRules.call_line(level)
		_check("call line: level %s has a line of the table" % NightTypes.Level.find_key(level), line != &""
				and AllyLines.has(line), str(line))
		seen[line] = true
	_check("call line: three levels, three different lines", seen.size() == 3 and NightTypes.Level.size() == 3, str(seen.keys()))
	@warning_ignore("int_as_enum_without_match")
	var no_level: NightTypes.Level = -1 as NightTypes.Level
	_check("call line: a value that is no level has the empty id", AllyRules.call_line(no_level) == &"")
	# The tune's warning is level below: it is called "Below!" with no code of its own.
	_check("call line: the returner's level gives ally_below", AllyRules.call_line(DeadRules.level_of(NightTypes.DeadKind.RETURNER))
			== &"ally_below")


## What is wrong with a line of `ticks` ticks whose clip lasts `seconds`; empty when they agree
## within a tick (AC 7). This file's own arithmetic: 60 ticks a second.
func _length_problem(ticks: int, seconds: float) -> String:
	var clip_ticks: int = roundi(seconds * 60.0)
	if absi(ticks - clip_ticks) > 1:
		return "the line is %d ticks and its clip %d" % [ticks, clip_ticks]
	return ""


func _test_each_length_is_its_clips() -> void:
	# AC 7: the sim reads no files, so a line's length is written in the table; it must be its real
	# clip's, within a tick. The game's own folder, as the game reads it.
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	sounds.discover()
	_check("lengths: the game's sound folders have no problem", sounds.problems.is_empty(), str(sounds.problems))
	var looked_at: int = 0
	for id: StringName in AllyLines.ids():
		var clips: PackedStringArray = sounds.clips_of(id)
		_check("lengths: %s has one clip" % id, clips.size() == 1, str(clips))
		if clips.size() != 1:
			continue
		var stream: AudioStream = sounds.stream_for(clips[0])
		_check("lengths: %s's clip loads" % id, stream != null)
		if stream == null:
			continue
		var problem: String = _length_problem(AllyLines.ticks(id), stream.get_length())
		_check("lengths: %s's %d ticks are its clip's length, within a tick" % [id, AllyLines.ticks(id)], problem.is_empty(), problem)
		looked_at += 1
	_check("lengths: all six clips were measured", looked_at == 6, str(looked_at))
	# The check can fail: a clip a tick off passes, one two ticks off does not, longer or shorter.
	_check("lengths: a clip of 0.6 s agrees with 36 ticks", _length_problem(36, 0.6).is_empty())
	_check("lengths: one tick longer or shorter still agrees", _length_problem(36, 37.0 / 60.0).is_empty()
			and _length_problem(36, 35.0 / 60.0).is_empty())
	_check("lengths: two ticks longer does not", _length_problem(36, 38.0 / 60.0) == "the line is 36 ticks and its clip 38",
			_length_problem(36, 38.0 / 60.0))
	_check("lengths: two ticks shorter does not", _length_problem(36, 34.0 / 60.0) == "the line is 36 ticks and its clip 34",
			_length_problem(36, 34.0 / 60.0))
	_check("lengths: a recording of 1.4 s for a 36-tick line does not", not _length_problem(36, 1.4).is_empty())


func _test_no_caption_is_wider_than_the_view_allows() -> void:
	# AC 5 (DESIGN.md, Layout, Caption): a caption is one line, no wider than 60% of the view: 768 of
	# 1280 canvas px. Each line in the theme's caption style, in a 1280 x 720 view; the widths were
	# measured on the build machine (2026-12-16) and are written out.
	var port: SubViewport = SubViewport.new()
	port.size = Vector2i(1280, 720)
	root.add_child(port)
	var holder: Control = Control.new()
	holder.theme = WatchTheme.build()
	port.add_child(holder)
	var widths: Dictionary[StringName, float] = {&"ally_below": 101.0, &"ally_above": 105.0, &"ally_inside": 190.0,
			&"lesson_open": 521.0, &"lesson_yes": 56.0, &"lesson_again": 193.0}
	var widest: float = 0.0
	for id: StringName in AllyLines.ids():
		var label: Label = WatchTheme.make_label(WatchTheme.CAPTION_STYLE)
		holder.add_child(label)
		label.text = AllyLines.caption(id)
		label.reset_size()
		widest = maxf(widest, label.size.x)
		_check("width: '%s' is %d canvas px wide, on one line 40 px high" % [AllyLines.caption(id), widths.get(id, -1.0)],
				is_equal_approx(label.size.x, widths.get(id, -1.0)) and is_equal_approx(label.size.y, 40.0), str(label.size))
		_check("width: '%s' is no wider than 60%% of a 1280 px view (768)" % AllyLines.caption(id), label.size.x <= 768.0,
				str(label.size.x))
	_check("width: the widest of the six is the lesson's opening line, 521 px", widest == 521.0 and widths.size() == 6, str(widest))
	root.remove_child(port)
	port.free()
