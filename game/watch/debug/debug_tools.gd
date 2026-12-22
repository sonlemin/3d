## The debug tools Main loads by path (AD-31, boundary 4): nothing outside watch/debug/ and
## tests/ names this class, so public builds can leave the folder out. Main loads it only from
## source or in a playtest build, before any screen (AD-25).
class_name DebugTools
extends RefCounted

## Kept so the trace's Callable stays valid for the whole run.
var _trace: NightTrace = NightTrace.new()


func show_names() -> PackedStringArray:
	return ShowSetups.names()


## The show-me setup's night, or null when there is none of that name.
func show_def(show_name: StringName) -> NightDef:
	return ShowSetups.def_of(show_name)


## The screen the show-me setup opens (story 1.7): `night`, `planning` or, since story 2.1,
## `gallery`; empty when there is no setup of that name. Main compares it with its own screen names.
func show_screen(show_name: StringName) -> StringName:
	return ShowSetups.screen_of(show_name)


## `--show=list`: one line per setup, then `shows: <how many>` for tools/ci.sh to check.
func print_show_list() -> void:
	for show_name: String in ShowSetups.names():
		print(ShowSetups.list_line(StringName(show_name)))
	print("shows: %d" % ShowSetups.names().size())


## The trace consumer for the night screen (`--trace`).
func make_trace() -> Callable:
	return _trace.on_tick


## The temporary aim aid for the night screen (DW-41): a node to add to the night, whose
## `on_tick` is a consumer of it. A new one per night.
func make_aim_aid() -> Node:
	return AimAid.new()


## The cry gallery (`--show=cry_gallery`, story 2.1 D1): a node for Main to add as its screen. It
## plays every clip of `session`'s library in turn. A new one each time.
func make_gallery(session: WatchSession) -> Node:
	var gallery: CryGallery = CryGallery.new()
	gallery.session = session
	return gallery


## What a show-me night needs beyond its NightDef (story 2.2 D15), done to the night screen before
## it runs. For `cry_turn` the level below is pinned to its first clip: "duller behind" cannot be
## judged across four different voices. For `cry_distance` (story 2.3 D7) the level below and the
## level above are both pinned: "near, middle and far" cannot be judged across four voices either.
## For the seven listening setups of stories 2.2 to 2.4 (ShowSetups.NO_BED; story 2.5 D13) the
## night's bed is kept silent: they were heard without the wind, and their speaker listens are owed
## (DW-75). For `caption` (story 2.6 D20) two commands are queued into the night, taken by its first
## tick: the Holds option set to Press once, then a press of the forearm's button. In Press once
## that press raises the forearm and it stays up with no key held, so the caption is seen beside
## it; Tab lowers and raises it. For the ten listening setups (ShowSetups.EARS_ONLY; story 2.7 D3) one
## command: the cue mode Ears only, so no sign shows in a night that is judged by ear. For
## `cues_everywhere` (story 2.7 D21) one: the cue mode Everywhere. Both are in force from the first
## tick, before it starts any warning. For any other name, nothing: every other night plays the wind,
## gets no command and is In the light. Main calls it by name for every night it opens; `night` is the night screen
## (asked by call, as Main is not named here).
func prepare_night(night: Node, show_name: StringName) -> void:
	if show_name == ShowSetups.CAPTION:
		night.call(&"command", NightCommand.set_option(NightTypes.Option.HOLDS, NightTypes.Holds.PRESS_ONCE))
		night.call(&"command", NightCommand.press(NightTypes.HandInput.FOREARM))
	if ShowSetups.EARS_ONLY.has(show_name):
		night.call(&"command", NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EARS_ONLY))
	elif show_name == ShowSetups.CUES_EVERYWHERE:
		night.call(&"command", NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EVERYWHERE))
	if show_name == ShowSetups.CRY_TURN:
		_pin(night, [NightTypes.Level.BELOW])
	elif show_name == ShowSetups.CRY_DISTANCE:
		_pin(night, [NightTypes.Level.BELOW, NightTypes.Level.ABOVE])
	if ShowSetups.NO_BED.has(show_name):
		var bed: Variant = night.call(&"ambience_audio")
		if bed is AmbienceAudio:
			(bed as AmbienceAudio).keep_silent()


## Pins each of `levels` to its first clip on `night`'s CryAudio. A night that was never set up
## (the scene run on its own) has none, and nothing is pinned.
func _pin(night: Node, levels: Array[NightTypes.Level]) -> void:
	var audio: Variant = night.call(&"cry_audio")
	if audio is CryAudio:
		for level: NightTypes.Level in levels:
			(audio as CryAudio).pin_first_clip(level)


## With `--trace`: the line Main.leave() asks for before it frees the screens (code review of story
## 2.2), saying how many sound players under `main` are sounding at that moment. CI's step "a
## night leaves while a cry sounds" reads it: the sim's CRY_STARTED line alone is printed whether
## or not anything plays.
func trace_leave(main: Node) -> void:
	print(NightTrace.leave_line(sounding_players(main)))


## How many of the sound players under `node` are playing: the plain ones and the placed ones (the
## game has no 2D player).
static func sounding_players(node: Node) -> int:
	var count: int = 0
	for class_id: String in ["AudioStreamPlayer", "AudioStreamPlayer3D"]:
		for player: Node in node.find_children("*", class_id, true, false):
			if player.get(&"playing") == true:
				count += 1
	return count
