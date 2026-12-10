## AmbienceAudio (story 2.5 AC 5; D9, D13; AD-17, AD-45): the bed under a night, the wind. It is fed
## events here and what it set is checked: the player, its bus, its clip and its volume. Whether the
## wind reads as wind, and whether a far whisper is heard over it, is M2: nothing here hears it.
##
## Written out from the story: the bed is the row `wind`, on the Ambience bus; it starts on the
## night's first tick (NIGHT_STARTED), at the gain its table gives the clip, on a plain player (the
## wind has no place); it loops by the clip's own import setting and stops when the night is freed.
## In the test runner no sound time passes: a player that was started reads as playing until it is
## stopped or freed, so that the sound goes on past its 20 s is a measurement on a render, not a test.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const WIND: StringName = &"wind"
const WIND_CLIP: String = "res://audio/watch/ambience/placeholder_wind_1.wav"
## The fake wind clip's gain (FakeSounds.good()), written out.
const WIND_GAIN_DB: float = -28.4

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


func _open(sounds: WatchSoundLibrary = null) -> AmbienceAudio:
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var ambience: AmbienceAudio = AmbienceAudio.new()
	ambience.setup(sounds if sounds != null else FakeSounds.good())
	_port.add_child(ambience)
	return ambience


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


func _events(kinds: Array[NightEvent.Kind]) -> Array[NightEvent]:
	var out: Array[NightEvent] = []
	for kind: NightEvent.Kind in kinds:
		out.append(NightEvent.make(kind))
	return out


func _test_the_bed_is_the_winds_row() -> void:
	# D8, D9: the bed is a row of the table (AD-45), and its bus is Ambience.
	_check("bed: the bed is the sound `wind`", AmbienceAudio.BED == &"wind")
	_check("bed: it is a row of the sound-and-cue table, on the Ambience bus", SoundCues.has(AmbienceAudio.BED)
			and SoundCues.row(AmbienceAudio.BED)[SoundCues.BUS] == &"Ambience")
	_check("bed: Ambience is a bus of the layout installed", AudioServer.get_bus_index(&"Ambience") >= 0)
	_check("bed: Ambience holds no effect and rests at 0 dB (the gain is the player's)",
			AudioServer.get_bus_effect_count(AudioServer.get_bus_index(&"Ambience")) == 0
			and AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Ambience")) == 0.0)


func _test_it_starts_with_the_night() -> void:
	# AC 5: from the night's first tick. Before it, nothing plays.
	var sounds: WatchSoundLibrary = FakeSounds.good()
	var ambience: AmbienceAudio = _open(sounds)
	var bed: AudioStreamPlayer = ambience.player()
	_check("start: one player, named Bed, a child of the node", bed != null and bed.name == "Bed" and bed.get_parent() == ambience
			and ambience.get_child_count() == 1)
	_check("start: before the first tick nothing plays, and no clip is set", not bed.playing and bed.stream == null)
	_check("start: its bus is Ambience from the start", bed.bus == &"Ambience", str(bed.bus))
	# A tick without NIGHT_STARTED starts nothing.
	var sim: NightSim = _sim_with(_def_with(StartState.new()), 1)
	ambience.on_tick(_events([NightEvent.Kind.WARNING_STARTED, NightEvent.Kind.CRY_STARTED, NightEvent.Kind.SOUNDED]), sim)
	ambience.on_tick(_events([]), sim)
	_check("start: a tick without NIGHT_STARTED starts nothing", not bed.playing and bed.stream == null)
	# The night's own first tick.
	var first: Array[NightEvent] = sim.advance()
	_check("start: the sim's first tick has NIGHT_STARTED", _has(first, NightEvent.Kind.NIGHT_STARTED))
	ambience.on_tick(first, sim)
	_check("start: after the first tick the bed plays", bed.playing)
	_check("start: the wind's clip, the library's own stream for it, and not the rope's", bed.stream != null
			and bed.stream == sounds.stream_for(WIND_CLIP) and bed.stream != sounds.stream_for(FakeSounds.ROPE_CLIP))
	_check("start: at the table's gain for that clip, -28.4 dB", is_equal_approx(bed.volume_db, WIND_GAIN_DB), str(bed.volume_db))
	_check("start: on the Ambience bus", bed.bus == &"Ambience", str(bed.bus))
	_check("start: the Ambience bus's own volume is left at 0 dB",
			AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Ambience")) == 0.0)
	_close()


func _test_which_clip_and_gain() -> void:
	# The clip is the first of the sound's clips, and the gain is that clip's own: a library whose
	# wind has two clips at different gains.
	var listed: Dictionary = {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav"],
			"ambience": ["placeholder_wind_1.wav", "placeholder_wind_2.wav"]}
	var tables: Dictionary = FakeSounds.tables_for(listed)
	tables["ambience"] = {"gains_db": {FakeSounds.path("ambience", "placeholder_wind_1.wav"): -31.5,
			FakeSounds.path("ambience", "placeholder_wind_2.wav"): -12.0}}
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, tables)
	sounds.discover()
	_check("clip: the library has two wind clips and no problem", sounds.clips_of(WIND).size() == 2 and sounds.problems.is_empty(),
			str(sounds.problems))
	var ambience: AmbienceAudio = _open(sounds)
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	var bed: AudioStreamPlayer = ambience.player()
	_check("clip: the bed plays the first clip, the library's own stream", bed.playing and bed.stream == sounds.stream_for(WIND_CLIP)
			and bed.stream != sounds.stream_for(FakeSounds.path("ambience", "placeholder_wind_2.wav")))
	_check("clip: at that clip's own gain, -31.5 dB", is_equal_approx(bed.volume_db, -31.5), str(bed.volume_db))
	_close()


func _test_it_is_not_started_over() -> void:
	# A second NIGHT_STARTED (only a test can hand one in) does not start the bed over: a value
	# written on the player by hand after the first start is still there.
	var ambience: AmbienceAudio = _open()
	var bed: AudioStreamPlayer = ambience.player()
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("again: it plays after the first", bed.playing and is_equal_approx(bed.volume_db, WIND_GAIN_DB))
	bed.volume_db = -50.0
	var first_stream: AudioStream = bed.stream
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("again: a second NIGHT_STARTED leaves the playing bed as it is", bed.playing and bed.volume_db == -50.0
			and bed.stream == first_stream, str(bed.volume_db))
	# Later ticks of other kinds change nothing either.
	ambience.on_tick(_events([NightEvent.Kind.WARNING_ENDED, NightEvent.Kind.SECTION_FELL]), null)
	_check("again: later ticks leave it playing", bed.playing and bed.volume_db == -50.0)
	_close()


func _test_keep_silent() -> void:
	# D13: a night that plays no bed. Asked before the first tick: nothing ever plays.
	var ambience: AmbienceAudio = _open()
	var bed: AudioStreamPlayer = ambience.player()
	ambience.keep_silent()
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("silent: asked before the first tick, nothing plays and no clip is set", not bed.playing and bed.stream == null)
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("silent: and it stays so", not bed.playing)
	_close()
	# Asked once the bed plays: it stops, and stays stopped.
	ambience = _open()
	bed = ambience.player()
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("silent: a bed that plays", bed.playing)
	ambience.keep_silent()
	_check("silent: asked while it plays, it stops", not bed.playing)
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("silent: and is not started again", not bed.playing)
	_close()


func _test_no_clip() -> void:
	# A library with no wind clip (a setup problem at start, reported there): nothing plays, nothing
	# is logged and nothing fails.
	var listed: Dictionary = {"tune": ["placeholder_phrase_1.wav"], "bridge": ["placeholder_strain_1.wav"], "ambience": []}
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, FakeSounds.tables_for(listed))
	sounds.discover()
	_check("no clip: the library says so at start (sound.no_clips for the wind)", sounds.clips_of(WIND).is_empty()
			and sounds.problems.size() == 1 and sounds.problems[0].begins_with("sound.no_clips"), str(sounds.problems))
	var ambience: AmbienceAudio = _open(sounds)
	_expect_begin()
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_expect_end("no clip: a bed with no clip logs nothing", [])
	_check("no clip: nothing plays", not ambience.player().playing and ambience.player().stream == null)
	_close()


func _test_no_gain() -> void:
	# Code review of story 2.5: a wind clip that no table gives a gain (the table is missing: a setup
	# problem at start, reported there). The library's gain for it is 0 dB, 29 dB over the wind's
	# level: no bed plays, nothing is logged and nothing fails.
	var listed: Dictionary = FakeSounds.good_listing()
	var tables: Dictionary = FakeSounds.tables_for(listed)
	tables.erase("ambience")
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, tables)
	sounds.discover()
	_check("no gain: the library has the wind's clip, says at start that it has no table, and gives it 0 dB",
			sounds.clips_of(WIND) == PackedStringArray([WIND_CLIP]) and not sounds.has_gain(WIND_CLIP)
			and sounds.gain_db(WIND_CLIP) == 0.0 and sounds.problems.size() == 1
			and sounds.problems[0].begins_with("sound.no_loudness_table"), str(sounds.problems))
	var ambience: AmbienceAudio = _open(sounds)
	_expect_begin()
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_expect_end("no gain: a bed with no gain logs nothing", [])
	_check("no gain: nothing plays", not ambience.player().playing and ambience.player().stream == null)
	_close()
	# A table that names another clip and not the wind's: the same.
	tables = FakeSounds.tables_for(listed)
	tables["ambience"] = {"gains_db": {FakeSounds.path("ambience", "placeholder_wind_9.wav"): -28.4}}
	sounds = FakeSounds.library(listed, tables)
	sounds.discover()
	ambience = _open(sounds)
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	_check("no gain: nor with a table that does not name the clip", not sounds.has_gain(WIND_CLIP)
			and not ambience.player().playing and ambience.player().stream == null, str(sounds.problems))
	_close()


func _test_a_plain_player() -> void:
	# D12: never a placed player (the same clip is 3 dB quieter there than the tool measured it):
	# a plain AudioStreamPlayer, set up as SoundSetup.configure_unplaced_player() does.
	var ambience: AmbienceAudio = _open()
	var bed: Node = ambience.player()
	_check("plain: the bed's player is an AudioStreamPlayer", bed.get_class() == "AudioStreamPlayer", bed.get_class())
	_check("plain: the node has no placed player at all", ambience.find_children("*", "AudioStreamPlayer3D", true, false).is_empty()
			and ambience.find_children("*", "AudioStreamPlayer2D", true, false).is_empty())
	_check("plain: stereo mix target, one stream at a time", (bed as AudioStreamPlayer).mix_target == AudioStreamPlayer.MIX_TARGET_STEREO
			and (bed as AudioStreamPlayer).max_polyphony == 1)
	_check("plain: the node itself has no place (a Node, not a Node3D)", not (ambience as Node) is Node3D)
	_close()


func _test_the_real_wind() -> void:
	# The game's own library: the bed plays the stand-in wind, which loops, at its measured gain.
	var sounds: WatchSoundLibrary = WatchSoundLibrary.new()
	sounds.discover()
	var ambience: AmbienceAudio = _open(sounds)
	ambience.on_tick(_events([NightEvent.Kind.NIGHT_STARTED]), null)
	var bed: AudioStreamPlayer = ambience.player()
	var wav: AudioStreamWAV = bed.stream as AudioStreamWAV
	_check("real: the bed plays ambience/placeholder_wind_1.wav", bed.playing and wav != null and wav.resource_path == WIND_CLIP,
			wav.resource_path if wav != null else "no stream")
	_check("real: the clip loops forward (its import setting; nothing sets a loop in code)", wav != null
			and wav.loop_mode == AudioStreamWAV.LOOP_FORWARD)
	_check("real: at the gain of its table", sounds.has_gain(WIND_CLIP) and is_equal_approx(bed.volume_db, sounds.gain_db(WIND_CLIP)),
			str(bed.volume_db))
	_close()


func _test_in_a_night_screen() -> void:
	# AC 5: a night screen makes the bed after SfxAudio, as a consumer, and hands it the session's
	# sounds. One tick of the night starts it; freeing the night frees the player.
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), null,
			FakeSounds.good())
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node3D = NightScene.instantiate()
	night.call(&"setup", session, _def_with(StartState.new()), 1)
	_port.add_child(night)
	var ambience: AmbienceAudio = night.call(&"ambience_audio") as AmbienceAudio
	_check("night: the night screen has an AmbienceAudio, named so, among its children", ambience != null
			and ambience.name == "AmbienceAudio" and ambience.get_parent() == night)
	if ambience == null:
		_close()
		return
	var sfx: Node = night.call(&"sfx_audio") as Node
	_check("night: it comes after SfxAudio among the night's children", sfx != null and ambience.get_index() > sfx.get_index(),
			"%d" % ambience.get_index())
	var bed: AudioStreamPlayer = ambience.player()
	_check("night: before the night's first tick nothing plays", not bed.playing)
	night.call(&"_physics_process", 1.0 / 60.0)
	_check("night: one tick of the night starts the bed: the session's wind at its gain", bed.playing
			and bed.stream == session.sounds.stream_for(WIND_CLIP) and is_equal_approx(bed.volume_db, WIND_GAIN_DB),
			str(bed.volume_db))
	# The debug tools count it among the sounding players (the GAME_LEFT line of a traced night).
	_check("night: it is the one sounding player of a night with no warning", DebugTools.sounding_players(night) == 1,
			str(DebugTools.sounding_players(night)))
	var bed_id: int = bed.get_instance_id()
	root.remove_child(_port)
	_port.free()
	_port = null
	_check("night: freeing the night frees the bed's player", not is_instance_id_valid(bed_id))
