## The ally's caption (story 2.6 AC 5; D16, D22; UX-26, UX-42, UX-66): one line at the bottom centre
## of the night view, shown from the sim's state and from nothing else. It is opened here in a
## SubViewport of the size each case is about, fed ticks of a sim, and what it shows and where is
## checked. Whether the line is easy to read is M6 and M7: nothing here reads it.
##
## Written out from DESIGN.md (Layout, Caption): the baseline `spacing.5` (81 px at 1080p, 54 on the
## canvas) above the bottom safe margin (48 px, 32): on a canvas 720 px high, row 634; the line
## centred; one line in the caption style (32 canvas px, ascent 30: the label's top on row 604).
## A caption stays for its line and at least 2 s (120 ticks).
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const FOREARM: NightTypes.HandInput = NightTypes.HandInput.FOREARM

var _port: SubViewport


func _before_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()
	EngineGlobals.apply()
	# A night that ticks reads the move keys (Main registers the actions at start).
	InputActions.register()


func _after_all() -> void:
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()
	FakeSounds.clear()


## A caption alone in a SubViewport of `size`.
func _open(size: Vector2i = Vector2i(1280, 720)) -> NightCaption:
	_port = SubViewport.new()
	_port.size = size
	root.add_child(_port)
	var caption: NightCaption = NightCaption.new()
	_port.add_child(caption)
	return caption


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


## A night whose StartState has the ally say `lines`.
func _night(lines: Array[AllyLineStart]) -> NightSim:
	var start: StartState = StartState.new()
	start.lines = lines
	return _sim_with(_def_with(start), 1)


## Ticks `sim` `ticks` times, handing the caption every tick with no events at all: it must follow
## the state alone.
func _feed(caption: NightCaption, sim: NightSim, ticks: int) -> void:
	for i: int in ticks:
		sim.advance()
		caption.on_tick([], sim)


## The row of the label's baseline and the column of its middle.
func _baseline(label: Label) -> float:
	return label.position.y + WatchTheme.text_rise(label)


func _middle(label: Label) -> float:
	return label.position.x + label.size.x / 2.0


func _test_hidden_until_a_line_shows() -> void:
	var caption: NightCaption = _open()
	var label: Label = caption.label()
	_check("caption: with no line it is hidden", not label.visible and caption.shown_line() == &"")
	var sim: NightSim = _night([AllyLineStart.at(&"ally_below", 5)])
	_feed(caption, sim, 5)
	_check("caption: through tick 4 it stays hidden", not label.visible and caption.shown_line() == &"")
	_feed(caption, sim, 1)
	_check("caption: after the tick the line begins on, it shows 'Below!'", label.visible and label.text == "Below!"
			and caption.shown_line() == &"ally_below", label.text)
	# DESIGN.md, Layout: the baseline on row 634, the line centred on column 640, the text's start on
	# an even canvas pixel (sharp in a 1080p window).
	_check("caption: its baseline is on row 634 and the label's top on row 604", _baseline(label) == 634.0
			and label.position.y == 604.0, "%f %f" % [_baseline(label), label.position.y])
	_check("caption: it is centred on column 640, within a pixel", absf(_middle(label) - 640.0) <= 1.0, str(_middle(label)))
	_check("caption: its text starts on an even canvas pixel, across and down", fposmod(label.position.x, 2.0) == 0.0
			and fposmod(_baseline(label), 2.0) == 0.0, str(label.position))
	_check("caption: 'Below!' is 101 px wide: the label is at (590, 604)", label.position == Vector2(590.0, 604.0)
			and label.size.is_equal_approx(Vector2(101.0, 40.0)), "%s %s" % [label.position, label.size])
	# The words are set, and the line placed, only when the line changes: a label moved by hand while
	# the same line shows is left where it is by the ticks that follow.
	label.position = Vector2(10.0, 10.0)
	_feed(caption, sim, 1)
	_check("caption: a tick with the same line does not place the label again", label.position == Vector2(10.0, 10.0),
			str(label.position))
	label.position = Vector2(590.0, 604.0)
	# UX-26: it stays at least 2 s: shown on ticks 5 to 124, hidden on the tick the sim's caption ends.
	_feed(caption, sim, 118)
	_check("caption: on tick 124 it still shows", label.visible and caption.shown_line() == &"ally_below")
	_feed(caption, sim, 1)
	_check("caption: on tick 125 it is hidden again", not label.visible and caption.shown_line() == &"")
	_check("caption: the night ran with no fault", _faults.total() == 0, str(_faults.codes()))
	_close()


func _test_it_follows_the_state_and_not_events() -> void:
	# AD-49: a view reconciles with state. A caption that was not told of the tick its line began on,
	# nor of the tick it ended on, is right as soon as it is handed any tick.
	var caption: NightCaption = _open()
	var label: Label = caption.label()
	var sim: NightSim = _night([AllyLineStart.at(&"lesson_yes", 5), AllyLineStart.at(&"lesson_again", 200)])
	for i: int in 30:
		sim.advance()
	_check("follows: not handed ticks 0 to 29, it shows nothing yet", not label.visible)
	caption.on_tick([], sim)
	_check("follows: handed tick 29 with no event, it shows 'Yes.'", label.visible and label.text == "Yes."
			and caption.shown_line() == &"lesson_yes", label.text)
	for i: int in 120:
		sim.advance()
	_check("follows: not handed the tick the caption ended on, it still shows", label.visible)
	caption.on_tick([], sim)
	_check("follows: handed tick 149 with no event, it is hidden", not label.visible and caption.shown_line() == &"")
	# An event without the state shows nothing: an ALLY_CALLED handed with a sim whose ally is free.
	var called: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALLED)
	called.id = &"ally_above"
	called.sound = &"ally_above"
	var events: Array[NightEvent] = [called]
	caption.on_tick(events, sim)
	_check("follows: an ALLY_CALLED event alone, with the sim's ally free, shows nothing", not label.visible
			and caption.shown_line() == &"")
	# The next line replaces the words, placed anew: 'Listen again.' is wider than 'Yes.'.
	_feed(caption, sim, 51)
	_check("follows: on tick 200 it shows 'Listen again.', centred", label.visible and label.text == "Listen again."
			and absf(_middle(label) - 640.0) <= 1.0 and _baseline(label) == 634.0 and fposmod(label.position.x, 2.0) == 0.0,
			"%s %f" % [label.text, _middle(label)])
	_close()


func _test_each_line_says_its_words() -> void:
	# UX-26: a caption says only what the voice says. The six lines, written out.
	var words: Dictionary[StringName, String] = {&"ally_below": "Below!", &"ally_above": "Above!", &"ally_inside": "In the walls!",
			&"lesson_open": "Listen. When one calls, turn to it.", &"lesson_yes": "Yes.", &"lesson_again": "Listen again."}
	for line: StringName in words:
		var caption: NightCaption = _open()
		var sim: NightSim = _night([AllyLineStart.at(line, 0)])
		_feed(caption, sim, 1)
		var label: Label = caption.label()
		_check("words: %s shows '%s', on one line, centred on column 640 with its baseline on row 634" % [line, words[line]],
				label.visible and label.text == words[line] and label.get_line_count() == 1 and label.size.y == 40.0
				and absf(_middle(label) - 640.0) <= 1.0 and _baseline(label) == 634.0, "%s %s" % [label.text, label.position])
		_check("words: %s starts on an even canvas pixel and stays inside the middle 60%% of the view" % line,
				fposmod(label.position.x, 2.0) == 0.0 and label.position.x >= 256.0 and label.position.x + label.size.x <= 1024.0,
				"%s %s" % [label.position, label.size])
		_close()


func _test_the_style_is_the_themes() -> void:
	# D16: one Label in the theme's caption style under a full-rect Control that carries the theme.
	# No font, size or colour override; no box, no bar; it takes no click from the night.
	var caption: NightCaption = _open()
	var label: Label = caption.label()
	var holder: Control = label.get_parent() as Control
	_check("style: the label sits under a Control that carries the theme and fills the view", holder != null
			and holder.theme != null and holder.get_parent() == caption and holder.size == Vector2(1280.0, 720.0),
			str(holder.size) if holder != null else "no holder")
	_check("style: it is the layer's only drawn thing: one Control with one Label", caption.get_child_count() == 1
			and holder != null and holder.get_child_count() == 1)
	_check("style: the label is in the WatchCaption style, not in capitals", label.theme_type_variation == &"WatchCaption"
			and not label.uppercase)
	_check("style: it has no font, size, colour or outline override", not label.has_theme_font_override(&"font")
			and not label.has_theme_font_size_override(&"font_size") and not label.has_theme_color_override(&"font_color")
			and not label.has_theme_constant_override(&"outline_size") and not label.has_theme_color_override(&"font_outline_color"))
	_check("style: it draws at 32 px in #e9e2d2 with the halo's outline (outline_size 8: 2 px on each side) in #000000",
			label.get_theme_font_size(&"font_size") == 32
			and label.get_theme_color(&"font_color").to_html(false) == "e9e2d2" and label.get_theme_constant(&"outline_size") == 8
			and label.get_theme_color(&"font_outline_color").to_html(false) == "000000")
	_check("style: neither the label nor its holder takes a click", label.mouse_filter == Control.MOUSE_FILTER_IGNORE
			and holder != null and holder.mouse_filter == Control.MOUSE_FILTER_IGNORE)
	_check("style: one line, never wrapped or cut", label.autowrap_mode == TextServer.AUTOWRAP_OFF and not label.clip_text)
	_close()


func _test_its_place_comes_from_the_views_size() -> void:
	# D16: in a wider view the line is centred on that view's middle column and the baseline stays
	# `spacing.5` above the bottom safe margin: at 1680 x 720, column 840 and row 634; at 1280 x 960,
	# column 640 and row 874.
	var cases: Array[Array] = [[Vector2i(1680, 720), 840.0, 634.0], [Vector2i(1280, 960), 640.0, 874.0],
			[Vector2i(1920, 1080), 960.0, 994.0]]
	for case: Array in cases:
		var caption: NightCaption = _open(case[0])
		var sim: NightSim = _night([AllyLineStart.at(&"lesson_open", 0)])
		_feed(caption, sim, 1)
		var label: Label = caption.label()
		_check("place: in a %s view the line is centred on column %d, its baseline on row %d" % [case[0], case[1], case[2]],
				label.visible and absf(_middle(label) - (case[1] as float)) <= 1.0 and _baseline(label) == (case[2] as float)
				and fposmod(label.position.x, 2.0) == 0.0, "%f %f" % [_middle(label), _baseline(label)])
		_close()
	# The view's size changes while a caption shows: it is placed again at once, with no tick.
	var resized: NightCaption = _open()
	_feed(resized, _night([AllyLineStart.at(&"lesson_open", 0)]), 1)
	var line: Label = resized.label()
	_check("place: shown in a 1280 x 720 view, centred on column 640", absf(_middle(line) - 640.0) <= 1.0 and _baseline(line) == 634.0)
	_port.size = Vector2i(1680, 960)
	_check("place: the view made 1680 x 960: centred on column 840, its baseline on row 874, with no tick between",
			absf(_middle(line) - 840.0) <= 1.0 and _baseline(line) == 874.0, "%f %f" % [_middle(line), _baseline(line)])
	_close()


func _test_the_night_has_it_after_the_forearm() -> void:
	# D22: the night makes the caption after the forearm and before the cries, feeds it each tick, and
	# takes a command from outside for the debug tools.
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = FakeCries.library(listed, FakeCries.table_for(listed))
	cries.discover()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries, FakeSounds.good())
	var start: StartState = StartState.new()
	start.lines = [AllyLineStart.at(&"ally_inside", 3)]
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node = NightScene.instantiate()
	_check("night: before setup() it has no caption", night.call(&"caption") == null)
	# A command before setup() has no sim to go to: nothing happens, and nothing is logged.
	night.call(&"command", NightCommand.press(FOREARM))
	night.call(&"setup", session, _def_with(start), 5)
	_port.add_child(night)
	var caption: NightCaption = night.call(&"caption") as NightCaption
	_check("night: it has a caption, a child of the night named Caption", caption != null and caption.get_parent() == night
			and caption.name == &"Caption")
	if caption == null:
		_close()
		return
	var consumers: Array[Callable] = night.get(&"_consumers")
	var hands: HandsView = night.get_node_or_null("Warden/Camera3D/Hands") as HandsView
	var cry_audio: CryAudio = night.call(&"cry_audio") as CryAudio
	var at: int = consumers.find(caption.on_tick)
	_check("night: the caption is a consumer, after the forearm and before the cries", at >= 0 and hands != null
			and cry_audio != null and consumers.find(hands.on_tick) >= 0 and consumers.find(hands.on_tick) < at
			and at < consumers.find(cry_audio.on_tick), str(at))
	# Story 2.7 D20: the cue views come after the caption and before the cries; a night whose def has no
	# lantern has no consumer for one (test_night_look.gd has the order with it).
	var cues: CueViews = night.call(&"cue_views") as CueViews
	_check("night: this night has nine consumers: span view, landing, warden, forearm, caption, cue views, cries, placed sounds, bed",
			consumers.size() == 9 and at == 4 and cues != null and consumers.find(cues.on_tick) == 5, str(consumers.size()))
	for i: int in 3:
		night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: through tick 2 the caption is hidden", not caption.label().visible)
	night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: fed by the night, it shows 'In the walls!' on tick 3, at the bottom centre", caption.label().visible
			and caption.label().text == "In the walls!" and absf(_middle(caption.label()) - 640.0) <= 1.0
			and _baseline(caption.label()) == 634.0, caption.label().text)
	# command(): one command into the night's sim, taken by the next tick, as a button press is.
	var sim: NightSim = night.get(&"_sim") as NightSim
	_check("night: the command sent before setup() went nowhere: the forearm is down", not sim.hands.forearm_raised)
	night.call(&"command", NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
	night.call(&"command", NightCommand.press(FOREARM))
	_check("night: a command waits for the tick", sim.holds == NightTypes.Holds.HOLD and not sim.hands.forearm_raised)
	night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: after the tick, Holds is Press once and the forearm is raised, with no key held", sim.holds == NightTypes.Holds.PRESS_ONCE
			and sim.hands.forearm_raised and hands.visible)
	var night_faults: WatchFaults = night.get(&"_faults") as WatchFaults
	_check("night: no fault", night_faults != null and night_faults.total() == 0)
	_close()


func _test_it_shows_in_every_cue_mode() -> void:
	# Story 2.7 D13: a caption is a cue of the class "shown in every cue mode", and CueRules is asked.
	# Each mode is set by a command before the line begins, and the next one while it shows.
	for mode_key: String in NightTypes.CueMode.keys():
		var caption: NightCaption = _open()
		var sim: NightSim = _night([AllyLineStart.at(&"ally_below", 2)])
		sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode[mode_key]))
		_feed(caption, sim, 3)
		_check("mode: %s: the caption shows on the tick its line begins" % mode_key, sim.cue_mode == NightTypes.CueMode[mode_key]
				and caption.label().visible and caption.label().text == "Below!" and caption.shown_line() == &"ally_below")
		_feed(caption, sim, 59)
		var next: NightTypes.CueMode = ((NightTypes.CueMode[mode_key] as int) + 1) % 3 as NightTypes.CueMode
		sim.command(NightCommand.set_option(NightTypes.Option.CUE_MODE, next))
		_feed(caption, sim, 1)
		_check("mode: %s: it stays when the mode changes under it" % mode_key, sim.cue_mode == next and caption.label().visible)
		_feed(caption, sim, 59)
		_check("mode: %s: and shows for its 120 ticks" % mode_key, caption.label().visible)
		_feed(caption, sim, 1)
		_check("mode: %s: and is gone after them" % mode_key, not caption.label().visible)
		_close()
	# The answer is always yes, so nothing above can tell a caption that asks from one that does not. The
	# script's own text can.
	var text: String = FileAccess.get_file_as_string("res://watch/night/caption.gd")
	_check("mode: caption.gd asks CueRules.is_shown() with its line's own class", text.contains(
			"not CueRules.is_shown(SoundCues.row(line)[SoundCues.CUE_CLASS]"))
