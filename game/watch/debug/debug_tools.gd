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
## plays every clip of `session`'s library in turn. A new one each time. For `show_name`
## `cry_compare` it is handed the "before" clips too, loaded here, before the page is on screen.
func make_gallery(session: WatchSession, show_name: StringName = &"cry_gallery") -> Node:
	var gallery: CryGallery = CryGallery.new()
	gallery.session = session
	if show_name == ShowSetups.CRY_COMPARE:
		gallery.before = CryGallery.before_library()
	return gallery


## What a show-me night needs beyond its NightDef (story 2.2 D15), done to the night screen before
## it runs. For `cry_turn` the level below is pinned to its first clip: "duller behind" cannot be
## judged across four different voices. For any other name, nothing. Main calls it by name for
## every night it opens; `night` is the night screen (asked by call, as Main is not named here).
func prepare_night(night: Node, show_name: StringName) -> void:
	if show_name != ShowSetups.CRY_TURN:
		return
	var audio: Variant = night.call(&"cry_audio")
	if audio is CryAudio:
		(audio as CryAudio).pin_first_clip(NightTypes.Level.BELOW)
