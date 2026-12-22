## The ally's caption (UX-26, UX-42, UX-66; story 2.6 D16): the one thing drawn over the night view
## (and the debug aim aid until epic 4). One line at the bottom centre, in the theme's caption
## style, with the halo's solid outline: no box, no bar, no speaker name.
##
## A consumer of the night that reconciles with state every tick (AD-49): it shows the words of the
## line AllyRules.caption() gives for the sim's state, or nothing. It keeps no timer and counts no
## events, so a missed event cannot leave a caption up, and a pause freezes it with the sim. Cues
## come from sim state, never from whether a sound is playing (AD-45). A caption is a cue like any
## other, of the class its line's row names (shown in every cue mode), so CueRules is asked (story 2.7
## D13): the table of what shows when is written there alone.
##
## Its place comes from the view's own size (DESIGN.md, Layout, Caption): the baseline
## `spacing.5` above the bottom safe margin, the line centred, the text's start on an even canvas
## pixel (WatchTheme.sharp_px()), so it is sharp in a 1080p window. One line, never wrapped: that no
## line is wider than 60% of the view is held by a test over the ally's lines, not here. The Caption
## size setting, the caption backing (DW-13) and the halo's soft spread (DW-21) are not built.
##
## The class is NightCaption, not Caption: no bare generic word as a class name (AD-41).
class_name NightCaption
extends CanvasLayer

var _root: Control
var _label: Label
## The line whose words are shown; empty when the caption is hidden.
var _line: StringName = &""


func _init() -> void:
	_root = Control.new()
	_root.name = "Root"
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = WatchTheme.build()
	add_child(_root)
	_label = WatchTheme.make_label(WatchTheme.CAPTION_STYLE)
	_label.name = "Line"
	_label.visible = false
	_root.add_child(_label)


## The view can change its size while a caption shows (a window resized): the line is placed again.
func _ready() -> void:
	get_viewport().size_changed.connect(_place)


## A consumer of the night (`on_tick(events, sim)`): the state alone decides what shows. The text is
## set only when the line changes.
func on_tick(_events: Array[NightEvent], sim: NightSim) -> void:
	var line: StringName = AllyRules.caption(sim.ally, sim.ticks)
	if line != &"" and not CueRules.is_shown(SoundCues.row(line)[SoundCues.CUE_CLASS], false, sim.cue_mode, NightTypes.LessonCue.NONE):
		line = &""
	if line == _line:
		return
	_line = line
	_label.visible = line != &""
	if _label.visible:
		_label.text = AllyLines.caption(line)
		_place()


## The line whose caption shows; empty when none does. For tests and the debug tools.
func shown_line() -> StringName:
	return _line


## The label the words are drawn in. For tests.
func label() -> Label:
	return _label


## Puts the line at the bottom centre of the view as it is now: the baseline `spacing.5` above the
## bottom safe margin, the label's top the font's ascent above that, then moved by at most a pixel
## so that the text starts on an even canvas pixel.
func _place() -> void:
	_label.reset_size()
	var view: Vector2 = get_viewport().get_visible_rect().size
	var rise: float = WatchTheme.text_rise(_label)
	var baseline: float = view.y - WatchTheme.canvas_px(WatchTheme.SAFE_MARGIN_PX) - WatchTheme.canvas_px(WatchTheme.SPACING_5_PX)
	_label.position = WatchTheme.sharp_px(Vector2((view.x - _label.size.x) / 2.0, baseline - rise), Vector2(0.0, rise))
