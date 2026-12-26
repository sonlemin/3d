## The sound-and-cue table (AD-45): every sound the game can play is a row here, and every row
## names its visual cue, so no sound exists without one. A sound that is not a row cannot be
## played: the audio nodes check before they play. A cry's cue comes from sim state, never from
## whether audio is playing: CueRules says when it shows and CueViews draws it (story 2.7).
##
## Story 2.2 brought the first rows, the three cries; story 2.4 the tune and the straining rope;
## story 2.5 the wind; story 2.6 the ally's six lines; story 2.8 the town bell. Every other sound
## joins with its story. Bus names are written out: content/ names nothing in sound/, and a test
## checks each is a bus of the game's layout and that each cry row agrees with its level's folder and
## bus.
##
## What the clips column means (story 2.4 D7): for a level's cry it is the level's folder under
## audio/watch/ (`cries/below`: every clip in it, read by WatchCryLibrary). For every other sound
## it is `<folder>/<what>`: its clips are `audio/watch/<folder>/<what>_<n>.wav`, or
## `placeholder_<what>_<n>.wav` while they are stand-ins (read by WatchSoundLibrary).
class_name SoundCues
extends RefCounted

## A row's columns.
const SOUND: int = 0
const CLIPS: int = 1
const BUS: int = 2
const CUE: int = 3
const CUE_CLASS: int = 4

## The start of a row's clips column when the row is a level's cry.
const CRY_CLIPS_PREFIX: String = "cries/"

## [sound id, clips, bus, cue id, cue class]. The cries' cues are UX's pointers: the ropes of that
## rail shake (below), the fog over that deck swirls (above), dust falls from that pier (inside).
## The tune: its rail's ropes sway in time with it (GDD; EXPERIENCE.md), through the level below's
## bus as a whisper goes (AD-17). The straining rope is the architecture's own example row (Novel
## Pattern 2): dry, on the Bridge bus. The wind (story 2.5 D8; Sonlm, 2026-12-10) is the bed under a
## night, on Ambience: it warns of nothing and the GDD's cue table has no line for it, so its cue is
## the fog's own drift (the architecture calls this sound the "wind and fog bed"), of the class
## "the event itself, seen where light falls". The fog is epic 7's. The ally's lines (story 2.6 D2,
## D11, D14): one row per line of content/ally_lines.gd, on the Ally bus; the cue of each is its
## caption, of the class "shown in every cue mode". The clips column keeps the line's whole id
## (`ally/ally_below`: the file is `ally_below_1.wav`, or `placeholder_ally_below_1.wav` while it is
## a stand-in tone), so a file says which line it is. The town bell (story 2.8 D9): one stroke of the
## town's toll, on the Town bus. Its cue is the tally the ally chalks on the board at the town pier
## (LandingView draws it), of the class "shown in every cue mode": the strokes pass, the board stays.
const ROWS: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"cry_above", "cries/above", &"Above", &"fog_swirls", NightTypes.Cue.POINTER],
	[&"cry_inside", "cries/inside", &"Inside", &"dust_falls", NightTypes.Cue.POINTER],
	[&"tune", "tune/phrase", &"Below", &"ropes_sway", NightTypes.Cue.POINTER],
	[&"rope_strained", "bridge/strain", &"Bridge", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"wind", "ambience/wind", &"Ambience", &"fog_drifts", NightTypes.Cue.PHYSICAL],
	[&"ally_below", "ally/ally_below", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"ally_above", "ally/ally_above", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"ally_inside", "ally/ally_inside", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_open", "ally/lesson_open", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_yes", "ally/lesson_yes", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_again", "ally/lesson_again", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"town_bell", "town/bell", &"Town", &"tally_chalked", NightTypes.Cue.ALWAYS],
	# Story 3.0, stand-ins until 3.5, 4.2 and 5.9: what the ear needs to wait for the right moment. Each one's cue is the
	# event itself, seen where light falls: the hook on its rail, the one who walks, the planks that drop.
	[&"hook_lands", "deck/hook", &"Bridge", &"hook_set", NightTypes.Cue.PHYSICAL],
	[&"deck_step", "deck/step", &"Bridge", &"dead_walks", NightTypes.Cue.PHYSICAL],
	[&"trapdoor_drops", "deck/trapdoor", &"Bridge", &"planks_drop", NightTypes.Cue.PHYSICAL],
]


## True when `id`'s row is a level's cry: its clips are a folder of the cry library. False for any
## other row, and for an id with no row.
static func is_level_cry(id: StringName) -> bool:
	var found: Array = row(id)
	return not found.is_empty() and (found[CLIPS] as String).begins_with(CRY_CLIPS_PREFIX)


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
