## When a sound's visual cue shows (AD-16, AD-45; Novel Pattern 2; story 2.7 D7 to D10). Two
## questions, both pure and worked out when asked:
## - show(): the architecture's table, from a cue's class, whether its place is lit, the cue mode and
##   the lesson's state, to hidden, shown or self-lit. This is the only place that table is written:
##   the views, the flame's lean and the caption all ask it.
## - pointers(): the cues of the warnings that are sounding, one for each of the dead whose cue is not
##   hidden. The cue comes from the sim's state, never from whether audio is playing.
##
## "Sounding" means that the warning is running, not that a clip plays at that moment: a nest's dust
## does not stop in the quiet between two sobs, and a warning that sounds its first cry only keeps
## its cue for its whole length (D9).
class_name CueRules
extends RefCounted


## Pure: how a cue of `cue_class` is drawn, where `lit` says whether light falls on its place. The
## lesson's state wins over everything; without one:
##
## | Class           | In the light    | Everywhere        | Ears only       |
## |-----------------|-----------------|-------------------|-----------------|
## | POINTER         | where lit       | self-lit          | hidden          |
## | PHYSICAL        | where lit       | where lit         | where lit       |
## | PHYSICAL_GLOW   | where lit       | lit, or self-lit  | where lit       |
## | ALWAYS          | shown           | shown             | shown           |
## | EVERYWHERE_ONLY | hidden          | shown             | hidden          |
##
## In Everywhere a pointer is self-lit where light falls too (Sonlm, 2026-12-22, code review of story
## 2.7): drawn by the lantern's light it went from 107 of 255 to about 26 where that light begins.
## Every value is named and there is no `_:` arm; the HIDDEN after each match is reached by none
## (test_cues.gd walks all 90 cells).
static func show(cue_class: NightTypes.Cue, lit: bool, cue_mode: NightTypes.CueMode,
		lesson_cue: NightTypes.LessonCue) -> NightTypes.CueShow:
	match lesson_cue:
		NightTypes.LessonCue.HELD:
			return NightTypes.CueShow.HIDDEN
		NightTypes.LessonCue.REVEALED:
			return NightTypes.CueShow.SELF_LIT
		NightTypes.LessonCue.NONE:
			return _at_night(cue_class, lit, cue_mode)
	return NightTypes.CueShow.HIDDEN


## Pure: show()'s table with no lesson state.
static func _at_night(cue_class: NightTypes.Cue, lit: bool, cue_mode: NightTypes.CueMode) -> NightTypes.CueShow:
	var where_lit: NightTypes.CueShow = NightTypes.CueShow.SHOWN if lit else NightTypes.CueShow.HIDDEN
	var or_self_lit: NightTypes.CueShow = NightTypes.CueShow.SHOWN if lit else NightTypes.CueShow.SELF_LIT
	match cue_class:
		NightTypes.Cue.POINTER:
			match cue_mode:
				NightTypes.CueMode.IN_THE_LIGHT:
					return where_lit
				NightTypes.CueMode.EVERYWHERE:
					return NightTypes.CueShow.SELF_LIT
				NightTypes.CueMode.EARS_ONLY:
					return NightTypes.CueShow.HIDDEN
		NightTypes.Cue.PHYSICAL:
			return where_lit
		NightTypes.Cue.PHYSICAL_GLOW:
			return or_self_lit if cue_mode == NightTypes.CueMode.EVERYWHERE else where_lit
		NightTypes.Cue.ALWAYS:
			return NightTypes.CueShow.SHOWN
		NightTypes.Cue.EVERYWHERE_ONLY:
			return NightTypes.CueShow.SHOWN if cue_mode == NightTypes.CueMode.EVERYWHERE else NightTypes.CueShow.HIDDEN
	return NightTypes.CueShow.HIDDEN


## Pure: whether the cue is drawn at all: show(), as yes or no.
static func is_shown(cue_class: NightTypes.Cue, lit: bool, cue_mode: NightTypes.CueMode,
		lesson_cue: NightTypes.LessonCue) -> bool:
	return show(cue_class, lit, cue_mode, lesson_cue) != NightTypes.CueShow.HIDDEN


## Pure: the cue of every one of the dead whose warning is running and whose cue is not hidden, in the
## order they started (D9, D10): from the tick of its WARNING_STARTED to the tick before its
## WARNING_ENDED. Which cue, and its class, are the row of its cry (content/sound_cues.gd); whether its
## place is lit is asked at its cue point (DeadRules.cue_point_of()). The span's state is not read: a Grappler under a
## rail with no rope is listed, and the view has nothing to shake (DW-80).
## Ask the phase: a later phase (epic 3) must not inherit a warning's cue, as DW-79 found for the
## ally's marks.
static func pointers(dead: Array[DeadState], feet: Vector3, carried: bool, cue_mode: NightTypes.CueMode,
		geometry: SpanGeometry, ticks: NightTicks) -> Array[CuePointer]:
	var out: Array[CuePointer] = []
	for one: DeadState in dead:
		if one.phase != DeadState.Phase.WARNING:
			continue
		var row: Array = SoundCues.row(DeadRules.cry_sound(one.kind))
		var lit: bool = LightRules.lit(DeadRules.cue_point_of(one, geometry), feet, carried, geometry)
		var how: NightTypes.CueShow = show(row[SoundCues.CUE_CLASS], lit, cue_mode, one.lesson_cue)
		if how == NightTypes.CueShow.HIDDEN:
			continue
		var pointer: CuePointer = CuePointer.new()
		pointer.dead_id = one.id
		pointer.cue = row[SoundCues.CUE]
		pointer.show = how
		pointer.level = DeadRules.level_of(one.kind)
		pointer.section = one.section
		pointer.side = one.side
		pointer.pier = one.pier
		pointer.run = DeadRules.warning_ticks(one.kind, ticks) - one.ticks_left
		pointer.left = one.ticks_left
		out.append(pointer)
	return out
