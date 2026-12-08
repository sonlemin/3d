## What lasts for one run of the game, from start to quit (AD-10: there are no autoloads).
## Main makes it once and hands it to every screen; screens read it and never keep their own
## globals. Settings, the journal's hints, the last NightPlan and the PlaytestLog join it in
## later epics.
class_name WatchSession
extends RefCounted

## The launch switches, parsed once.
var options: LaunchOptions
## Everything found wrong at start (AD-28), one line each, shown on the title.
var setup_problems: PackedStringArray
## The game's cry clips and their gains (story 2.1 D10), discovered by Main before any screen.
## Never null: a session made without one (a test, a screen run alone) has an empty library.
var cries: WatchCryLibrary
## The game's sounds that are not a level's cry, and their gains (story 2.4 D8), discovered by Main
## before any screen. Never null, as `cries` is not.
var sounds: WatchSoundLibrary


func _init(launch_options: LaunchOptions, problems: PackedStringArray, cry_library: WatchCryLibrary = null,
		sound_library: WatchSoundLibrary = null) -> void:
	options = launch_options
	setup_problems = problems
	cries = cry_library if cry_library != null else WatchCryLibrary.new()
	sounds = sound_library if sound_library != null else WatchSoundLibrary.new()
