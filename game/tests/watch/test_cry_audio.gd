## CryAudio (story 2.2 AC 4, 8; D13; AD-5, AD-6, AD-45): the node that carries out CRY_STARTED and
## WARNING_ENDED. It is fed events here and the slots it set are checked: the send, the players,
## the clip, the place, the shelf and the volume from CryMix. It decides nothing else. What a cry
## sounds like is M1 to M3: nothing here hears it.
##
## Each case opens it in a SubViewport of its own (so no other test's camera is its listener), on
## a library of fakes. The game's buses are installed first, as Main does before any screen;
## _after_all() puts the ear test's back. Places are written out from the story (D8): below, under
## the rail's middle, 2 m under the deck top; above, 4 m over the deck's middle; inside, the centre
## of the pier's box.
##
## Story 2.3 (AC 2, 3; D3, D5): the player's volume also carries the distance loss, 0.6 dB for each
## metre between the listener and the cry along the span, up to 15 dB (GDD Game Mechanics 1), counted
## to the cry's place along the span (a nest's: its pier's end of the span). Every volume here is
## written out as the clip's gain, less the distance, less the shadow.
##
## Story 2.4 (AC 2, 3, 4; D9, D15): the clip comes from the event's sound, not from the level (the
## returner's tune is a cry of the level below with clips of its own, from WatchSoundLibrary), and
## whole warnings come from the sim: a Diver's second shriek 222 ticks in, a nest's seven sobs.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const MainScript := preload("res://watch/main.gd")
const BELOW: NightTypes.Level = NightTypes.Level.BELOW
const ABOVE: NightTypes.Level = NightTypes.Level.ABOVE
const INSIDE: NightTypes.Level = NightTypes.Level.INSIDE
const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const SLOTS: Array[StringName] = [&"CrySlot1", &"CrySlot2", &"CrySlot3", &"CrySlot4"]
const LISTED: Dictionary = {
	"above": ["11_ann_1.wav", "11_ann_2.wav", "11_ann_3.wav"],
	"inside": ["22_bo_1.wav", "22_bo_2.wav"],
	"below": ["33_cy_1.wav", "33_cy_2.wav", "33_cy_3.wav", "33_cy_4.wav"],
}
## Under section 3's left rail on six sections: x -2.5, 2 m down, along 12.5 (z -17.5).
const S3_LEFT_BELOW: Vector3 = Vector3(-2.5, -2.0, -17.5)
## The far pier's box centre on six sections: 7 m wide, from 2 m under the deck to 3 m over it,
## 4 m long beyond the span's far end (z -34 to -30).
const FAR_PIER_CENTRE: Vector3 = Vector3(0.0, 0.5, -32.0)
const TOL: float = 0.001
## FR13, written out: the sound of each level's own cry.
const LEVEL_CRY: Dictionary[NightTypes.Level, StringName] = {NightTypes.Level.BELOW: &"cry_below",
		NightTypes.Level.ABOVE: &"cry_above", NightTypes.Level.INSIDE: &"cry_inside"}

var _port: SubViewport
## The library of the sounds that are not a level's cry that _open() hands CryAudio: the tune's
## one stand-in clip at -2.6 dB (FakeSounds.good()).
var _sounds: WatchSoundLibrary
## The faults CryAudio reports to (the night's own WatchFaults in the game).
var _audio_faults: WatchFaults


func _before_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()
	EngineGlobals.apply()
	# A night that ticks reads the move keys (Main registers the actions at start).
	InputActions.register()


func _after_all() -> void:
	# The cases here write on the installed layout's own effect objects, as CryAudio does in a
	# night (the audio server keeps the very objects of the layout it is handed): the constants go
	# back on them before the ear test's layout is put back.
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()
	FakeSounds.clear()


## A discovered library of `listed`, every clip with a gain of its own: -7.4 dB for the first
## (above's first), 0.9 dB more for each one after it.
func _cries(listed: Dictionary = LISTED) -> WatchCryLibrary:
	var table: Dictionary = FakeCries.table_for(listed)
	var cries: WatchCryLibrary = FakeCries.library(listed, table)
	cries.discover()
	var gains: Dictionary = table["gains_db"]
	var i: int = 0
	for clip_path: String in cries.all_clips():
		gains[clip_path] = -7.4 + 0.9 * i
		i += 1
	cries = FakeCries.library(listed, table)
	cries.discover()
	return cries


func _open(cries: WatchCryLibrary, night_seed: int = 1, sounds: WatchSoundLibrary = null) -> CryAudio:
	# Every case starts from the buses at rest (AD-51: as each night build does).
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	_audio_faults = WatchFaults.new()
	var audio: CryAudio = CryAudio.new()
	_sounds = sounds if sounds != null else FakeSounds.good()
	audio.setup(cries, _sounds, night_seed, _audio_faults)
	_port.add_child(audio)
	return audio


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


func _night(entries: Array[WarningStart], night_seed: int = 1) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start), night_seed)


func _feed(audio: CryAudio, sim: NightSim, ticks: int) -> void:
	for i: int in ticks:
		audio.on_tick(sim.advance(), sim)


func _playing(audio: CryAudio, slot: int) -> Array[AudioStreamPlayer3D]:
	var out: Array[AudioStreamPlayer3D] = []
	for player: AudioStreamPlayer3D in audio.players_of(slot):
		if player.playing:
			out.append(player)
	return out


func _send(slot: int) -> StringName:
	return AudioServer.get_bus_send(AudioServer.get_bus_index(SLOTS[slot - 1]))


func _shelf(slot: int) -> float:
	return (AudioServer.get_bus_effect(AudioServer.get_bus_index(SLOTS[slot - 1]), 0) as AudioEffectFilter).gain


func _low_pass(slot: int) -> float:
	return (AudioServer.get_bus_effect(AudioServer.get_bus_index(SLOTS[slot - 1]), 1) as AudioEffectFilter).cutoff_hz


## A listener at `origin` turned by `yaw` (0 faces the far pier, -Z; positive turns left).
func _listener(origin: Vector3, yaw: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, yaw), origin)


## A CRY_STARTED made by hand, as the sim would emit it for `dead_id` in `slot`.
func _cry(dead_id: int, slot: int, sound: StringName = &"cry_below", level: NightTypes.Level = BELOW) -> NightEvent:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.CRY_STARTED)
	event.dead_id = dead_id
	event.slot = slot
	event.sound = sound
	event.level = level
	return event


func _ended(dead_id: int, slot: int) -> NightEvent:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.WARNING_ENDED)
	event.dead_id = dead_id
	event.slot = slot
	return event


func _events(list: Array) -> Array[NightEvent]:
	var out: Array[NightEvent] = []
	out.assign(list)
	return out


func _test_eight_players() -> void:
	# D13: two players per slot, eight in all, each on its slot's bus and set up as every cry player
	# is (story 2.1 D2: no attenuation, distance filter 0 dB, no doppler, 24 dB, panning 1).
	var audio: CryAudio = _open(_cries())
	var total: int = 0
	for slot: int in range(1, 5):
		var players: Array[AudioStreamPlayer3D] = audio.players_of(slot)
		total += players.size()
		_check("audio: slot %d has two players, each a child of the node" % slot, players.size() == 2
				and players[0] != players[1] and players[0].get_parent() == audio and players[1].get_parent() == audio)
		for player: AudioStreamPlayer3D in players:
			_check("audio: a player of slot %d plays on %s, set up as a cry player, silent at first" % [slot, SLOTS[slot - 1]],
					player.bus == SLOTS[slot - 1] and player.attenuation_model == AudioStreamPlayer3D.ATTENUATION_DISABLED
					and player.attenuation_filter_db == 0.0 and player.doppler_tracking == AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED
					and player.max_db == 24.0 and player.panning_strength == 1.0 and not player.playing
					and player.max_polyphony == 1, str(player.bus))
	_check("audio: eight players in all", total == 8, str(total))
	_check("audio: a slot outside 1 to 4 has no players", audio.players_of(0).is_empty() and audio.players_of(5).is_empty())
	# The node sits at the night scene's origin unturned, so a player's position is a world place.
	_check("audio: the node is at the origin, unturned", audio.transform == Transform3D.IDENTITY)
	_close()


func _test_a_cry_starts_in_its_slot() -> void:
	# AC 4: a Grappler takes slot 1 on tick 0 and a nest slot 2 on tick 90 (story 2.5: no two warnings
	# start within 90 ticks); slot 2's cry is at level inside.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.nest(FAR, 90)])
	_feed(audio, sim, 91)
	_check("audio: CrySlot2 sends to Inside, CrySlot1 to Below", _send(2) == &"Inside" and _send(1) == &"Below",
			"%s %s" % [_send(1), _send(2)])
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 2)
	_check("audio: one player of slot 2 plays", playing.size() == 1, str(playing.size()))
	if playing.size() == 1:
		var clip: String = audio.clip_of(playing[0])
		_check("audio: a clip of inside, and its stream", cries.clips_for(INSIDE).has(clip)
				and playing[0].stream == cries.stream_for(clip) and playing[0].stream != null, clip)
		_check("audio: at the far pier's centre", playing[0].position.is_equal_approx(FAR_PIER_CENTRE), str(playing[0].position))
		_check("audio: at SpanGeometry.cry_place() of that dead", playing[0].position.is_equal_approx(
				sim.geometry.cry_place(INSIDE, 0, LEFT, FAR)))
	playing = _playing(audio, 1)
	_check("audio: one player of slot 1 plays a clip of below, under section 3's left rail", playing.size() == 1
			and cries.clips_for(BELOW).has(audio.clip_of(playing[0])) and playing[0].position.is_equal_approx(S3_LEFT_BELOW),
			str(playing[0].position) if playing.size() == 1 else "")
	# No other slot's send or player changed.
	_check("audio: slots 3 and 4 still rest on Cries, with no player sounding", _send(3) == &"Cries" and _send(4) == &"Cries"
			and _playing(audio, 3).is_empty() and _playing(audio, 4).is_empty())
	_check("audio: a player that never played has no clip", audio.clip_of(audio.players_of(4)[0]) == "")
	_check("audio: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_each_level_plays_its_own_clips_in_its_own_room() -> void:
	# One kind per level (FR13), carried out: each level's cry plays a clip of its own folder
	# through its own bus, at its own place.
	var cries: WatchCryLibrary = _cries()
	var cases: Array[Array] = [
		[WarningStart.grappler(3, RIGHT, 0), BELOW, &"Below", Vector3(2.5, -2.0, -17.5)],
		[WarningStart.diver(3, 0), ABOVE, &"Above", Vector3(0.0, 4.0, -17.5)],
		# The town pier's box: 7 m wide, 2 m deep under the landing, 4 m long from the span's end.
		[WarningStart.nest(TOWN, 0), INSIDE, &"Inside", Vector3(0.0, -1.0, 2.0)],
	]
	for case: Array in cases:
		var audio: CryAudio = _open(cries)
		var entries: Array[WarningStart] = [case[0]]
		var sim: NightSim = _night(entries)
		_feed(audio, sim, 1)
		var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
		var label: String = NightTypes.level_id(case[1])
		_check("audio: %s: slot 1 sends to %s" % [label, case[2]], _send(1) == case[2], str(_send(1)))
		_check("audio: %s: one player plays one of its level's clips at %s" % [label, case[3]], playing.size() == 1
				and cries.clips_for(case[1]).has(audio.clip_of(playing[0])) and playing[0].position.is_equal_approx(case[3]),
				str(playing[0].position) if playing.size() == 1 else "none")
		_close()


func _test_the_mix_follows_the_listener() -> void:
	# AC 4: the slot's shelf and the player's volume are CryMix's, as the warden turns. A whisper
	# under section 3's left rail, the listener 10 m short of it on the same line: facing it, side
	# on (both ways) and facing away. GDD: 0, -5 and -10 dB above 2 kHz; 0, -1 and -2 dB overall.
	# Story 2.3: and 6.0 dB less for the 10 m along the span (0.6 dB per metre): -6, -7 and -8 dB.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	var ear: Vector3 = Vector3(-2.5, 1.6, -7.5)
	audio.mix_now(_listener(ear, 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	if playing.size() != 1:
		_check("audio: a player of slot 1 plays", false)
		_close()
		return
	var gain: float = cries.gain_db(audio.clip_of(playing[0]))
	_check("audio: the clip has a gain of its own (between -3 and 1 dB here)", cries.has_gain(audio.clip_of(playing[0]))
			and gain > -3.0 and gain < 1.0, str(gain))
	# [yaw, shelf gain, the volume under the clip's gain]
	var cases: Array[Array] = [[0.0, 1.0, -6.0], [PI / 2.0, 0.7499, -7.0], [-PI / 2.0, 0.7499, -7.0], [PI, 0.5623, -8.0],
			[0.0, 1.0, -6.0]]
	for case: Array in cases:
		# A wound's low-pass is not this story's, but the slot's neutral value is written every mix.
		(AudioServer.get_bus_effect(AudioServer.get_bus_index(&"CrySlot1"), 1) as AudioEffectFilter).cutoff_hz = 1200.0
		# Nor is the panning this case's, 10 m from the cry: it is written full every mix.
		playing[0].panning_strength = 0.4
		audio.mix_now(_listener(ear, case[0]))
		_check("audio: yaw %.2f: shelf %.4f, volume the clip's gain %+.1f dB, low-pass 20500 Hz, panning 1.0"
				% [case[0], case[1], case[2]], absf(_shelf(1) - (case[1] as float)) < TOL
				and absf(playing[0].volume_db - (gain + (case[2] as float))) < TOL and _low_pass(1) == 20500.0
				and playing[0].panning_strength == 1.0,
				"%f %f %f %f" % [_shelf(1), playing[0].volume_db, _low_pass(1), playing[0].panning_strength])
	# Walking counts too: 20 m on, past the cry and still facing the far pier, it is straight behind,
	# and 10 m along from it again: -6.0 - 2.0.
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -27.5), 0.0))
	_check("audio: walked past it, facing on: the full shadow, the clip's gain -8 dB", absf(_shelf(1) - 0.5623) < TOL
			and absf(playing[0].volume_db - (gain - 8.0)) < TOL, "%f %f" % [_shelf(1), playing[0].volume_db])
	# Near the point straight over the cry, its side and its shadow fade together (code review of
	# story 2.2, Sonlm 2026-12-03: within 2 m of flat distance). 1 m past it and facing on, it is
	# straight behind: half the shadow (-5 dB above 2 kHz, -1 dB) and half the panning. Straight
	# over it: no shadow and no panning. 2 m past it: all of both again. The distance loss is not
	# faded with them (story 2.3): 0.6 dB at 1 m, none straight over, 1.2 dB at 2 m.
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -18.5), 0.0))
	_check("audio: 1 m past the cry: shelf 0.7499, the clip's gain -0.6 - 1.0 dB, panning 0.5", absf(_shelf(1) - 0.7499) < TOL
			and absf(playing[0].volume_db - (gain - 1.6)) < TOL and absf(playing[0].panning_strength - 0.5) < TOL,
			"%f %f %f" % [_shelf(1), playing[0].volume_db, playing[0].panning_strength])
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -17.5), 0.0))
	_check("audio: straight over the cry: shelf 1.0, the clip's gain, panning 0", absf(_shelf(1) - 1.0) < TOL
			and absf(playing[0].volume_db - gain) < TOL and playing[0].panning_strength == 0.0,
			"%f %f %f" % [_shelf(1), playing[0].volume_db, playing[0].panning_strength])
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -19.5), 0.0))
	_check("audio: 2 m past the cry: the full shadow and the full panning, the clip's gain -1.2 - 2.0 dB",
			absf(_shelf(1) - 0.5623) < TOL
			and absf(playing[0].volume_db - (gain - 3.2)) < TOL and playing[0].panning_strength == 1.0,
			"%f %f %f" % [_shelf(1), playing[0].volume_db, playing[0].panning_strength])
	# A pitched view: the flat facing still decides (80 degrees up, facing the cry).
	audio.mix_now(Transform3D(Basis(Vector3.RIGHT, deg_to_rad(80.0)), ear))
	_check("audio: looking 80 degrees up toward it: no shadow, the clip's gain -6 dB", absf(_shelf(1) - 1.0) < TOL
			and absf(playing[0].volume_db - (gain - 6.0)) < TOL, "%f %f" % [_shelf(1), playing[0].volume_db])
	# Only a sounding slot is mixed: the three silent ones were never written.
	(AudioServer.get_bus_effect(AudioServer.get_bus_index(&"CrySlot3"), 0) as AudioEffectFilter).gain = 0.3
	audio.mix_now(_listener(ear, 0.0))
	_check("audio: a silent slot's shelf is left alone", absf(_shelf(3) - 0.3) < TOL, str(_shelf(3)))
	_close()


func _test_a_cry_is_mixed_as_it_starts() -> void:
	# D13: a slot never starts a clip on the last cry's shelf. Slot 1 is left at 0.5623 by a cry
	# faced away from; its warning ends (tick 360); a new cry takes slot 1 on tick 361, with the
	# last listener known facing it: the shelf reads 1.0 straight after on_tick(), before any mix.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.diver(3, 361)])
	_check("audio: the test's own viewport has no camera", _port.get_camera_3d() == null)
	_feed(audio, sim, 1)
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -7.5), PI))
	_check("audio: faced away from, slot 1's shelf is 0.5623", absf(_shelf(1) - 0.5623) < TOL, str(_shelf(1)))
	_feed(audio, sim, 360)
	_check("audio: the warning ended; the slot is silent and its shelf was left where it was", _playing(audio, 1).is_empty()
			and absf(_shelf(1) - 0.5623) < TOL and sim.voices.holder(1) == 0, str(_shelf(1)))
	# The listener now faces the far pier from the centre line: the Diver over section 3 is ahead.
	audio.mix_now(_listener(Vector3(0.0, 1.6, -7.5), 0.0))
	_check("audio: a mix with no slot sounding writes no shelf", absf(_shelf(1) - 0.5623) < TOL, str(_shelf(1)))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	_check("audio: the new cry plays in slot 1", playing.size() == 1 and sim.voices.holder(1) == 2)
	if playing.size() == 1:
		# 10 m along from the last listener known (z -7.5 to z -17.5): the clip's gain less 6.0 dB.
		_check("audio: its shelf reads 1.0 and its volume its own gain -6 dB, straight after on_tick()",
				absf(_shelf(1) - 1.0) < TOL
				and absf(playing[0].volume_db - (cries.gain_db(audio.clip_of(playing[0])) - 6.0)) < TOL,
				"%f %f" % [_shelf(1), playing[0].volume_db])
	_close()
	# Before any mix_now() the listener is at the origin, facing -Z: a cry on the span (all of it at
	# -Z) starts with nearly no shadow, a nest in the town pier (+Z) with the full one.
	audio = _open(cries)
	sim = _night([WarningStart.diver(3, 0), WarningStart.nest(TOWN, 90)])
	_feed(audio, sim, 91)
	_check("audio: with no listener known yet, the origin facing -Z: a cry ahead starts at shelf 1.0, one behind at 0.5623",
			absf(_shelf(1) - 1.0) < TOL and absf(_shelf(2) - 0.5623) < TOL, "%f %f" % [_shelf(1), _shelf(2)])
	_close()
	# The panning too is written before the clip plays: a sob from the town pier, whose centre is
	# straight under the night's start (x 0, z 2 on six sections), starts with none for a listener
	# standing there, and with half of it for one 1 m to the side.
	for case: Array in [[Vector3(0.0, 1.6, 2.0), 0.0], [Vector3(1.0, 1.6, 2.0), 0.5], [Vector3(0.0, 1.6, -3.0), 1.0]]:
		audio = _open(cries)
		sim = _night([WarningStart.nest(TOWN, 0)])
		audio.mix_now(_listener(case[0], 0.0))
		_feed(audio, sim, 1)
		playing = _playing(audio, 1)
		_check("audio: a town-pier sob heard from %s starts with panning %.1f" % [case[0], case[1]], playing.size() == 1
				and absf(playing[0].panning_strength - (case[1] as float)) < TOL,
				str(playing[0].panning_strength) if playing.size() == 1 else "no player")
		_close()


func _test_the_camera_is_the_listener() -> void:
	# D13: the mix at a CRY_STARTED, and every frame's mix, use the viewport's current camera (the
	# engine's own listener) when there is one.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var camera: Camera3D = Camera3D.new()
	_port.add_child(camera)
	camera.current = true
	camera.global_transform = _listener(Vector3(-2.5, 1.6, -7.5), PI)
	_check("audio: the viewport's camera is the one added", _port.get_camera_3d() == camera)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	# The last listener given is the other way round, and 5 m farther from the cry: the camera wins.
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -2.5), 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	_check("audio: started with the camera facing away: the full shadow at once", playing.size() == 1
			and absf(_shelf(1) - 0.5623) < TOL, str(_shelf(1)))
	if playing.size() != 1:
		_close()
		return
	var gain: float = cries.gain_db(audio.clip_of(playing[0]))
	# Story 2.3: and from the camera's place, 10 m along from the cry (the last listener given was
	# 15 m): the clip's gain -6.0 - 2.0 dB at once.
	_check("audio: started 10 m along from the camera: the clip's gain -8 dB at once", absf(playing[0].volume_db - (gain - 8.0)) < TOL,
			str(playing[0].volume_db - gain))
	# Each drawn frame: _process() mixes with the camera as it is now.
	camera.global_transform = _listener(Vector3(-2.5, 1.6, -7.5), PI / 2.0)
	audio._process(0.016)
	_check("audio: a frame later, the camera side on: half the shadow, the clip's gain -7 dB", absf(_shelf(1) - 0.7499) < TOL
			and absf(playing[0].volume_db - (gain - 7.0)) < TOL, "%f %f" % [_shelf(1), playing[0].volume_db - gain])
	camera.global_transform = _listener(Vector3(-2.5, 1.6, -7.5), 0.0)
	audio._process(0.016)
	_check("audio: and facing it: none, the clip's gain -6 dB", absf(_shelf(1) - 1.0) < TOL
			and absf(playing[0].volume_db - (gain - 6.0)) < TOL, "%f %f" % [_shelf(1), playing[0].volume_db - gain])
	# The camera walked 5 m toward the cry (z -12.5): 5 m along, the clip's gain -3 dB.
	camera.global_transform = _listener(Vector3(-2.5, 1.6, -12.5), 0.0)
	audio._process(0.016)
	_check("audio: the camera 5 m nearer: the clip's gain -3 dB", absf(playing[0].volume_db - (gain - 3.0)) < TOL,
			str(playing[0].volume_db - gain))
	# With no camera, a frame mixes nothing (a headless test calls mix_now() itself).
	_port.remove_child(camera)
	camera.free()
	(AudioServer.get_bus_effect(AudioServer.get_bus_index(&"CrySlot1"), 0) as AudioEffectFilter).gain = 0.3
	audio._process(0.016)
	_check("audio: with no camera a frame writes nothing", absf(_shelf(1) - 0.3) < TOL, str(_shelf(1)))
	_close()


func _test_two_clips_in_one_slot() -> void:
	# AC 4: a slot can play two clips at once, so a second cry of the same warning does not cut the
	# first. Since story 2.4 (AC 2) the sim's own Diver does it: its second shriek starts 3.7 s
	# (222 ticks) after its first, 0.6 s before the first's 4.3 s clip ends.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.diver(3, 0)])
	_feed(audio, sim, 1)
	var first: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	var first_clip: String = audio.clip_of(first[0]) if first.size() == 1 else ""
	_feed(audio, sim, 221)
	_check("audio: until the Diver's second shriek (tick 222) one player sounds in its slot", _playing(audio, 1).size() == 1
			and sim.tick == 222, str(_playing(audio, 1).size()))
	_feed(audio, sim, 1)
	var both: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	_check("audio: the Diver's second shriek, on tick 222: both players of its slot play", first.size() == 1 and both.size() == 2)
	# What the trace prints as the game leaves (code review of story 2.2): the players sounding
	# under a node, counted by the debug tools. Two here; one that is not playing is not counted.
	_check("debug: two players are sounding under the viewport, of the eight there", DebugTools.sounding_players(_port) == 2
			and _port.find_children("*", "AudioStreamPlayer3D", true, false).size() == 8, str(DebugTools.sounding_players(_port)))
	var plain: AudioStreamPlayer = AudioStreamPlayer.new()
	_port.add_child(plain)
	_check("debug: a silent player of another kind adds none", DebugTools.sounding_players(_port) == 2)
	plain.stream = cries.stream_for(cries.clips_for(ABOVE)[0])
	plain.play()
	_check("debug: a sounding one is counted too", DebugTools.sounding_players(_port) == 3, str(DebugTools.sounding_players(_port)))
	plain.stop()
	_port.remove_child(plain)
	plain.free()
	if both.size() != 2:
		_close()
		return
	var second: AudioStreamPlayer3D = both[1] if both[0] == first[0] else both[0]
	var second_clip: String = audio.clip_of(second)
	_check("audio: the first was not cut: it still plays its own clip", first[0].playing and audio.clip_of(first[0]) == first_clip
			and first[0].stream == cries.stream_for(first_clip))
	_check("audio: the second plays another clip of above, at the same place, at its own gain",
			cries.clips_for(ABOVE).has(second_clip) and second_clip != first_clip
			and second.position.is_equal_approx(Vector3(0.0, 4.0, -17.5))
			and absf(second.volume_db - first[0].volume_db - (cries.gain_db(second_clip) - cries.gain_db(first_clip))) < TOL,
			"%s %s" % [second_clip, first_clip])
	# Each playing player keeps its own clip's gain through a mix.
	audio.mix_now(_listener(Vector3(0.0, 1.6, -7.5), PI))
	# (10 m along from the shriek and faced away from: -6.0 - 2.0 dB under each clip's own gain.)
	_check("audio: a mix sets each player's volume from its own clip's gain (both 8 dB down, 10 m along and faced away from)",
			absf(first[0].volume_db - (cries.gain_db(first_clip) - 8.0)) < TOL
			and absf(second.volume_db - (cries.gain_db(second_clip) - 8.0)) < TOL,
			"%f %f" % [first[0].volume_db - cries.gain_db(first_clip), second.volume_db - cries.gain_db(second_clip)])
	# A third while both sound (it cannot happen with 4.3 s clips 3.7 s apart): the one that started
	# first is stopped and plays the new clip.
	audio.on_tick(_events([_cry(1, 1, &"cry_above", ABOVE)]), sim)
	_check("audio: a third while both sound takes the player that started first; still two playing",
			_playing(audio, 1).size() == 2 and audio.clip_of(second) == second_clip and audio.clip_of(first[0]) != second_clip)
	_check("audio: no fault", _audio_faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_a_warning_ends() -> void:
	# AC 8: on WARNING_ENDED both players of that slot stop; the other slots play on.
	var audio: CryAudio = _open(_cries())
	# The Diver is due 90 ticks after the Grappler (story 2.5: no two warnings start closer).
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.diver(2, 90)])
	_feed(audio, sim, 91)
	audio.on_tick(_events([_cry(1, 1)]), sim)
	_check("audio: two players sound in slot 1 and one in slot 2", _playing(audio, 1).size() == 2
			and _playing(audio, 2).size() == 1)
	_feed(audio, sim, 269)
	_check("audio: on tick 359 they still sound", _playing(audio, 1).size() == 2 and sim.tick == 360)
	_feed(audio, sim, 1)
	_check("audio: after the Grappler's WARNING_ENDED (tick 360) both players of slot 1 are stopped",
			_playing(audio, 1).is_empty())
	# Story 2.4: the Diver's second shriek came on tick 312 (90 + 222), and no sound time passes here: two.
	_check("audio: slot 2's two players (the Diver's two shrieks) play on", _playing(audio, 2).size() == 2,
			str(_playing(audio, 2).size()))
	_feed(audio, sim, 210)
	_check("audio: and stops with the Diver's WARNING_ENDED (tick 570)", _playing(audio, 2).is_empty() and sim.tick == 571)
	_check("audio: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_a_whole_fed_night() -> void:
	# AC 8: over a whole night of warnings, no player sounds in a slot the sim says is free, and a
	# slot that is held sounds (no time passes here, so a clip never runs out: a held slot sounds one
	# player until its warning's second cry, and both from then on, story 2.4). The bot path's six
	# warnings, due on 30, 90, 150, 420, 600 and 700. Since story 2.5 the second and the third wait
	# for the 90 ticks after the start before: they start on 30, 120, 210, 420, 600 and 700. Four
	# are held at once from tick 700 to 780.
	# Story 2.3 AC 2, on every tick: the warden walks the span and back as the bot's cries path does
	# (0.4 of full speed toward the far pier for half the ticks, then back), the listener is put at
	# the warden's eye facing the far pier, and every playing player's volume less its clip's gain is
	# this test's own sum: 0.6 dB per metre along the span, up to 15 dB, plus the shadow's dip (2 dB
	# straight behind) times the near amount (the flat distance over 2 m, at most 1).
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(2, LEFT, 30), WarningStart.diver(5, 90), WarningStart.nest(FAR, 150),
			WarningStart.grappler(5, RIGHT, 420), WarningStart.nest(TOWN, 600), WarningStart.diver(2, 700)])
	# Each warning's place and the world z its distance is counted to, by dead id, written out for
	# six sections (D1, D8 of story 2.2): under a rail 2 m down, over the deck 4 m up, at the
	# section's middle; a nest in its pier's box centre, counted to its pier's end of the span.
	var places: Dictionary[int, Array] = {
		1: [Vector3(-2.5, -2.0, -22.5), -22.5],
		2: [Vector3(0.0, 4.0, -7.5), -7.5],
		3: [Vector3(0.0, 0.5, -32.0), -30.0],
		4: [Vector3(2.5, -2.0, -7.5), -7.5],
		5: [Vector3(0.0, -1.0, 2.0), 0.0],
		6: [Vector3(0.0, 4.0, -22.5), -22.5],
	}
	var wrong: PackedStringArray = []
	var off: PackedStringArray = []
	var most: int = 0
	var mixed: Dictionary[int, int] = {}
	var least_db: float = INF
	var greatest_db: float = -INF
	var levels: Dictionary[StringName, StringName] = {&"cry_below": &"Below", &"cry_above": &"Above", &"cry_inside": &"Inside"}
	# dead id -> the cries its warning has started so far, counted here from the sim's events.
	var cried: Dictionary[int, int] = {}
	for i: int in 3060:
		sim.set_move(Vector2(0.0, -0.4 if i < 1530 else 0.4))
		var events: Array[NightEvent] = sim.advance()
		# The eye, 1.6 m over the feet, facing the far pier: handed in before the tick's events, so
		# a cry that starts on this tick is mixed from it as well.
		var ear: Vector3 = sim.warden.position + Vector3(0.0, 1.6, 0.0)
		audio.mix_now(_listener(ear, 0.0))
		audio.on_tick(events, sim)
		for event: NightEvent in events:
			if event.kind == NightEvent.Kind.CRY_STARTED:
				cried[event.dead_id] = cried.get(event.dead_id, 0) + 1
		var sounding: int = 0
		for slot: int in range(1, 5):
			var playing: int = _playing(audio, slot).size()
			if sim.voices.holder(slot) == 0 and playing != 0:
				wrong.append("tick %d: slot %d is free and sounds" % [i, slot])
			elif sim.voices.holder(slot) != 0 and playing != mini(cried.get(sim.voices.holder(slot), 0), 2):
				wrong.append("tick %d: slot %d is held, its warning has cried %d times and %d players sound"
						% [i, slot, cried.get(sim.voices.holder(slot), 0), playing])
			sounding += mini(playing, 1)
			for player: AudioStreamPlayer3D in _playing(audio, slot):
				var facts: Array = places.get(sim.voices.holder(slot), [Vector3.INF, INF])
				var place: Vector3 = facts[0]
				var distance_db: float = maxf(-0.6 * absf(ear.z - (facts[1] as float)), -15.0)
				var flat: Vector2 = Vector2(place.x - ear.x, place.z - ear.z)
				# Facing -Z: (1 - cos) / 2 of the flat angle is (1 + z / length) / 2.
				var behind: float = 0.0 if flat.length() < 0.00001 else (1.0 + flat.y / flat.length()) / 2.0
				var want: float = distance_db - 2.0 * behind * minf(flat.length() / 2.0, 1.0)
				var got: float = player.volume_db - cries.gain_db(audio.clip_of(player))
				mixed[sim.voices.holder(slot)] = mixed.get(sim.voices.holder(slot), 0) + 1
				least_db = minf(least_db, distance_db)
				greatest_db = maxf(greatest_db, distance_db)
				if absf(got - want) > TOL or not player.position.is_equal_approx(place):
					off.append("tick %d, slot %d: %.4f dB at %s, wanted %.4f at %s" % [i, slot, got, player.position, want, place])
		most = maxi(most, sounding)
		for event: NightEvent in events:
			if event.kind == NightEvent.Kind.CRY_STARTED and _send(event.slot) != levels.get(event.sound, &""):
				wrong.append("tick %d: slot %d sends to %s for %s" % [i, event.slot, _send(event.slot), event.sound])
	_check("audio: on every tick of a fed night, a free slot is silent and a held one sounds, in its level's room",
			wrong.is_empty(), " | ".join(wrong.slice(0, 5)))
	_check("audio: four slots sounded at once, and none at the end", most == 4 and sim.dead.is_empty(), str(most))
	_check("audio: on every tick, every playing player's volume is its clip's gain, less 0.6 dB per metre along (up to 15), less its shadow",
			off.is_empty(), " | ".join(off.slice(0, 5)))
	# What that check saw: each of the six warnings on every tick of its length (360, 480, 2400, 360,
	# 2400 and 480 ticks), from the cap (the far pier's nest heard from the landing) to a cry the
	# warden is level with. Since story 2.4 a second player sounds from a warning's second cry to
	# its end, and each playing player is one look: a Diver's second shriek comes 222 ticks in (258
	# more looks: 738), a nest's second sob 456 ticks in (1944 more: 4344). A Grappler has one cry.
	_check("audio: all six warnings were checked on every tick of their lengths, each playing player once",
			mixed == {1: 360, 2: 738, 3: 4344, 4: 360, 5: 4344, 6: 738}, str(mixed))
	_check("audio: the sim's own count of cries: one for a Grappler, two for a Diver, seven for a nest",
			cried == {1: 1, 2: 2, 3: 7, 4: 1, 5: 7, 6: 2}, str(cried))
	_check("audio: the distance loss seen ran from the cap, -15 dB, to under 0.1 dB", least_db == -15.0 and greatest_db > -0.1
			and greatest_db <= 0.0, "%f %f" % [least_db, greatest_db])
	# CryAudio writes no bus volume (loudness is never balanced with one).
	var loud: PackedStringArray = []
	for bus: int in AudioServer.bus_count:
		if AudioServer.get_bus_volume_db(bus) != 0.0:
			loud.append(AudioServer.get_bus_name(bus))
	_check("audio: every bus is still at 0 dB", loud.is_empty() and AudioServer.bus_count == 19, str(loud))
	_check("audio: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()


# --- Story 2.3: the distance loss, as CryAudio plays it ----------------------------------------------

func _test_a_shriek_and_a_whisper_at_one_distance_along() -> void:
	# AC 2: a Diver over section 3 and a Grappler under its left rail, heard by one listener at
	# z -7.5 facing the far pier from the centre line. Both are 10 m along (the two places are 6.5 m
	# apart in a straight line): each player's volume less its own clip's gain is -6.0 dB, less its
	# own shadow: none for the shriek, straight ahead; 0.0299 dB for the whisper, whose rail is
	# 14.04 degrees to the left (2 dB x (1 - cos 14.04) / 2).
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	# The Grappler is due 90 ticks after the Diver (story 2.5: no two warnings start closer); the
	# listener has not moved when it starts.
	var sim: NightSim = _night([WarningStart.diver(3, 0), WarningStart.grappler(3, LEFT, 90)])
	audio.mix_now(_listener(Vector3(0.0, 1.6, -7.5), 0.0))
	_feed(audio, sim, 91)
	var shriek: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	var whisper: Array[AudioStreamPlayer3D] = _playing(audio, 2)
	if shriek.size() != 1 or whisper.size() != 1:
		_check("audio: a player of each slot plays", false)
		_close()
		return
	var shriek_db: float = shriek[0].volume_db - cries.gain_db(audio.clip_of(shriek[0]))
	var whisper_db: float = whisper[0].volume_db - cries.gain_db(audio.clip_of(whisper[0]))
	_check("audio: the shriek over section 3 is at (0, 4, -17.5), the whisper under its left rail at (-2.5, -2, -17.5)",
			shriek[0].position.is_equal_approx(Vector3(0.0, 4.0, -17.5)) and whisper[0].position.is_equal_approx(S3_LEFT_BELOW))
	_check("audio: 10 m along, the shriek is its clip's gain -6.0 dB, as it starts", absf(shriek_db + 6.0) < TOL, str(shriek_db))
	_check("audio: 10 m along, the whisper is its clip's gain -6.0 dB less its small shadow (-6.0299), as it starts",
			absf(whisper_db + 6.0299) < TOL, str(whisper_db))
	# And a frame later, from 5 m nearer on the left rail's own line: both 5 m along, the whisper
	# now straight ahead (no shadow), the shriek 26.57 degrees to the right (0.1056 dB).
	audio.mix_now(_listener(Vector3(-2.5, 1.6, -12.5), 0.0))
	shriek_db = shriek[0].volume_db - cries.gain_db(audio.clip_of(shriek[0]))
	whisper_db = whisper[0].volume_db - cries.gain_db(audio.clip_of(whisper[0]))
	_check("audio: 5 m along, the whisper is -3.0 dB and the shriek -3.1056 dB", absf(whisper_db + 3.0) < TOL
			and absf(shriek_db + 3.1056) < TOL, "%f %f" % [whisper_db, shriek_db])
	_close()


func _test_a_nest_is_counted_to_its_piers_end_of_the_span() -> void:
	# D1: a nest's place is its pier's box centre, 2 m beyond the span's end, and its distance is
	# counted to the span's end. The far pier's (0, 0.5, -32), counted to z -30: heard from z -20
	# facing it, 10 m along: the clip's gain -6.0 dB (to the place it would be 12 m, -7.2 dB).
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.nest(FAR, 0)])
	audio.mix_now(_listener(Vector3(0.0, 1.6, -20.0), 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	_check("audio: a far-pier sob plays from the pier's centre", playing.size() == 1
			and playing[0].position.is_equal_approx(FAR_PIER_CENTRE))
	if playing.size() == 1:
		var got: float = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
		_check("audio: heard from z -20, it is its clip's gain -6.0 dB (to the span's end), not -7.2 (to its place)",
				absf(got + 6.0) < TOL, str(got))
	_close()
	# The town pier's (0, -1, 2), counted to z 0: heard from z -5 facing the far pier, it is 5 m
	# along and straight behind: -3.0 - 2.0 dB (to the place it would be 7 m: -4.2 - 2.0).
	audio = _open(cries)
	sim = _night([WarningStart.nest(TOWN, 0)])
	audio.mix_now(_listener(Vector3(0.0, 1.6, -5.0), 0.0))
	_feed(audio, sim, 1)
	playing = _playing(audio, 1)
	if playing.size() == 1:
		var got: float = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
		_check("audio: a town-pier sob heard from z -5 is its clip's gain -5.0 dB (5 m to the span's end, and behind)",
				absf(got + 5.0) < TOL, str(got))
	else:
		_check("audio: a town-pier sob plays", false)
	_close()
	# On four sections the far pier's end is z -20: heard from z -10 it is 10 m along.
	audio = _open(cries)
	var start: StartState = StartState.new()
	start.warnings = [WarningStart.nest(FAR, 0), WarningStart.grappler(1, RIGHT, 90)]
	sim = _sim_with(_def_with(start, 4), 1)
	audio.mix_now(_listener(Vector3(0.0, 1.6, -10.0), 0.0))
	_feed(audio, sim, 91)
	playing = _playing(audio, 1)
	var rail: Array[AudioStreamPlayer3D] = _playing(audio, 2)
	if playing.size() == 1 and rail.size() == 1:
		var got: float = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
		_check("audio: on four sections, a far-pier sob heard from z -10 is its clip's gain -6.0 dB", absf(got + 6.0) < TOL,
				str(got))
		# Section 1's middle is z -17.5 there: 7.5 m along (-4.5 dB), its right rail 18.43 degrees
		# to the right (2 dB x (1 - cos 18.43) / 2 = 0.0513 dB).
		got = rail[0].volume_db - cries.gain_db(audio.clip_of(rail[0]))
		_check("audio: and a whisper under section 1's right rail is -4.5513 dB", absf(got + 4.5513) < TOL, str(got))
	else:
		_check("audio: on four sections, both cries play", false)
	_close()


func _test_each_slot_keeps_its_own_crys_distance() -> void:
	# D3: CryAudio notes each slot's place along the span at the CRY_STARTED, before that cry's
	# first mix. A listener mid section 6 (z -2.5) facing the far pier. A whisper under section 1's
	# left rail (z -27.5) is 25 m along: the cap, -15.0 dB, less its small shadow (5.71 degrees to
	# the left: 0.0050 dB). Its warning ends on tick 360; on tick 361 a shriek over section 5
	# (z -7.5) takes the same slot, 5 m along: its volume reads the clip's gain -3.0 dB straight
	# after on_tick(), before any mix_now().
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(5, 361)])
	var ear: Transform3D = _listener(Vector3(0.0, 1.6, -2.5), 0.0)
	audio.mix_now(ear)
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	if playing.size() != 1:
		_check("audio: a player of slot 1 plays", false)
		_close()
		return
	var got: float = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
	_check("audio: the whisper 25 m along starts at its clip's gain -15.005 dB", absf(got + 15.005) < TOL, str(got))
	_feed(audio, sim, 360)
	_check("audio: its warning ended and the slot is silent", _playing(audio, 1).is_empty() and sim.voices.holder(1) == 0)
	_feed(audio, sim, 1)
	playing = _playing(audio, 1)
	_check("audio: the shriek plays in the same slot", playing.size() == 1 and sim.voices.holder(1) == 2)
	if playing.size() == 1:
		got = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
		_check("audio: 5 m along, it starts at its clip's gain -3.0 dB, straight after on_tick() (not the last cry's -15)",
				absf(got + 3.0) < TOL, str(got))
		audio.mix_now(ear)
		got = playing[0].volume_db - cries.gain_db(audio.clip_of(playing[0]))
		_check("audio: and stays there at the next mix", absf(got + 3.0) < TOL, str(got))
	_close()
	# Two slots sounding at once keep a distance each: the same two cries started 90 ticks apart
	# (story 2.5: no two warnings start closer), then mixed again (a later cry's start must not move
	# an earlier slot's distance).
	audio = _open(cries)
	sim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(5, 90)])
	audio.mix_now(ear)
	_feed(audio, sim, 91)
	var far: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	var near: Array[AudioStreamPlayer3D] = _playing(audio, 2)
	if far.size() == 1 and near.size() == 1:
		audio.mix_now(ear)
		var far_db: float = far[0].volume_db - cries.gain_db(audio.clip_of(far[0]))
		var near_db: float = near[0].volume_db - cries.gain_db(audio.clip_of(near[0]))
		_check("audio: two slots at once: the whisper 25 m along -15.005 dB, the shriek 5 m along -3.0 dB",
				absf(far_db + 15.005) < TOL and absf(near_db + 3.0) < TOL, "%f %f" % [far_db, near_db])
		# And a second cry in the far warning's slot (a Grappler has one cry, so it is fed by hand)
		# keeps slot 1's own distance.
		audio.on_tick(_events([_cry(1, 1)]), sim)
		var both: Array[AudioStreamPlayer3D] = _playing(audio, 1)
		var all_far: bool = both.size() == 2
		for player: AudioStreamPlayer3D in both:
			all_far = all_far and absf(player.volume_db - cries.gain_db(audio.clip_of(player)) + 15.005) < TOL
		_check("audio: a second cry in the far slot starts at its own clip's gain -15.005 dB too", all_far)
	else:
		_check("audio: a player of each slot plays", false)
	_close()


func _test_the_distance_follows_the_listener_with_no_step() -> void:
	# AC 3: the gain follows the listener's place with no step at a section's edge. A shriek over
	# section 3 (z -17.5), the listener on the centre line facing it (no shadow).
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.diver(3, 0)])
	audio.mix_now(_listener(Vector3(0.0, 1.6, -7.5), 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	if playing.size() != 1:
		_check("audio: a player of slot 1 plays", false)
		_close()
		return
	var gain: float = cries.gain_db(audio.clip_of(playing[0]))
	var at_start: float = playing[0].volume_db
	_check("audio: 10 m along it starts at its clip's gain -6.0 dB", absf(at_start - (gain - 6.0)) < TOL, str(at_start - gain))
	# A twentieth of a walking tick's step (3.5 m/s at 60 ticks a second: 0.0583 m; a twentieth,
	# 0.0029 m) nearer moves the volume by 0.0018 dB: what a drawn frame between two ticks does.
	audio.mix_now(_listener(Vector3(0.0, 1.6, -7.5029), 0.0))
	_check("audio: 0.0029 m nearer, the volume is 0.0018 dB up", absf(playing[0].volume_db - at_start - 0.0018) < 0.0002,
			str(playing[0].volume_db - at_start))
	# Either side of a section's edge (z -5: sections 5 and 6 meet there) the two differ by 0.012 dB,
	# not by 3.
	audio.mix_now(_listener(Vector3(0.0, 1.6, -4.99), 0.0))
	var town_side: float = playing[0].volume_db
	audio.mix_now(_listener(Vector3(0.0, 1.6, -5.01), 0.0))
	var pier_side: float = playing[0].volume_db
	_check("audio: 1 cm either side of a section's edge the volume differs by 0.012 dB", absf(pier_side - town_side - 0.012) < 0.001,
			str(pier_side - town_side))
	# A whole walk from the landing (z 2) to the far pier's end, a tick's step at a time: no two
	# neighbouring mixes differ by more than 0.1 dB (0.035 dB of distance; under the shriek, where
	# its shadow fades in behind, 0.058 dB more), and it is loudest level with the shriek.
	var worst: float = 0.0
	var loudest: float = -INF
	var loudest_z: float = 0.0
	audio.mix_now(_listener(Vector3(0.0, 1.6, 2.0), 0.0))
	var last: float = playing[0].volume_db
	_check("audio: from the landing's centre (19.5 m along) it is its clip's gain -11.7 dB", absf(last - (gain - 11.7)) < TOL,
			str(last - gain))
	for i: int in range(1, 544):
		var z: float = 2.0 - i * (3.5 / 60.0)
		audio.mix_now(_listener(Vector3(0.0, 1.6, z), 0.0))
		worst = maxf(worst, absf(playing[0].volume_db - last))
		last = playing[0].volume_db
		if last > loudest:
			loudest = last
			loudest_z = z
	_check("audio: walking the span a tick's step at a time, no mix differs from the last by more than 0.1 dB", worst < 0.1
			and worst > 0.03, str(worst))
	_check("audio: and it is loudest within a step of the point under the shriek, less than 0.05 dB under its clip's gain",
			absf(loudest_z + 17.5) < 0.06 and gain - loudest < 0.05 and gain - loudest >= 0.0, "%f %f" % [loudest_z, gain - loudest])
	_close()


func _test_the_night_mixes_from_its_camera() -> void:
	# D5: AC 3 is met by the camera CryAudio already reads. The night's camera is a child of the
	# warden's node, which _process() moves to its blend's value each drawn frame; CryAudio mixes
	# each drawn frame from the viewport's current camera. The warden's node comes before CryAudio
	# among the night's children and at no later process priority (the engine runs a frame's
	# _process() calls by priority first, then by tree order), so in one frame it has moved before
	# the cries are mixed.
	var cries: WatchCryLibrary = _cries()
	var start: StartState = StartState.new()
	start.warden_along = 22.5
	start.warnings = [WarningStart.diver(3, 0)]
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries)
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node = NightScene.instantiate()
	night.call(&"setup", session, _def_with(start), 5)
	_port.add_child(night)
	var audio: CryAudio = night.call(&"cry_audio") as CryAudio
	var warden: Warden = night.get_node_or_null("Warden") as Warden
	var camera: Camera3D = night.get_node_or_null("Warden/Camera3D") as Camera3D
	_check("night: the warden's node comes before CryAudio among the night's children", warden != null and audio != null
			and warden.get_parent() == night and audio.get_parent() == night and warden.get_index() < audio.get_index(),
			"%d %d" % [warden.get_index() if warden != null else -1, audio.get_index() if audio != null else -1])
	_check("night: and its process priority is not after CryAudio's, so the engine runs its frame first",
			warden != null and audio != null and warden.process_priority <= audio.process_priority,
			"%d %d" % [warden.process_priority if warden != null else -1, audio.process_priority if audio != null else -1])
	_check("night: the viewport's current camera is the warden's", camera != null and _port.get_camera_3d() == camera)
	if audio == null or warden == null or camera == null:
		_close()
		return
	# Tick 0: the shriek starts over section 3 (z -17.5), the warden mid section 5 (z -7.5), the eye
	# on the centre line facing it: 10 m along, no shadow.
	night.call(&"_physics_process", 1.0 / 60.0)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	if playing.size() != 1:
		_check("night: the shriek plays in slot 1", false)
		_close()
		EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
		return
	var gain: float = cries.gain_db(audio.clip_of(playing[0]))
	_check("night: the shriek starts 10 m along from the camera: its clip's gain -6.0 dB", absf(camera.global_position.z + 7.5) < TOL
			and absf(playing[0].volume_db - (gain - 6.0)) < TOL, "%f %f" % [camera.global_position.z, playing[0].volume_db - gain])
	# Two ticks of walking toward it (3.5 m/s: 0.1167 m), with no frame drawn: the sim's feet have
	# moved and the node, with its camera, has not. A frame's mix reads the camera, not the sim.
	Input.action_press(&"watch_move_forward")
	night.call(&"_physics_process", 1.0 / 60.0)
	night.call(&"_physics_process", 1.0 / 60.0)
	Input.action_release(&"watch_move_forward")
	var feet_z: float = (night.get(&"_sim") as NightSim).warden.position.z
	_check("night: after two ticks' walk the feet are 0.1167 m on and the camera, not yet drawn, is where it was",
			absf(feet_z + 7.6167) < TOL and absf(camera.global_position.z + 7.5) < TOL,
			"%f %f" % [feet_z, camera.global_position.z])
	audio._process(0.016)
	_check("night: a mix before the node is drawn is the camera's: still the clip's gain -6.0 dB (the feet's would be -5.93)",
			absf(playing[0].volume_db - (gain - 6.0)) < TOL, str(playing[0].volume_db - gain))
	# A drawn frame: the warden's node first, to its blend's value at the engine's fraction, then
	# CryAudio: the volume is the one for the camera's new z. While the tests run that fraction is
	# 1.0 (project-context.md, Testing Rules), so the place drawn here is the newest tick's. A place
	# between two ticks is never drawn in a test (DW-67); the code review of story 2.3 measured it
	# once in a real frame loop.
	var drawn_z: float = lerpf(-7.5 - 3.5 / 60.0, -7.5 - 7.0 / 60.0, clampf(Engine.get_physics_interpolation_fraction(), 0.0, 1.0))
	warden._process(0.016)
	audio._process(0.016)
	_check("night: after the node's frame the camera is at the blend's place for the engine's fraction, and the mix is the one for that place",
			absf(camera.global_position.z - drawn_z) < TOL and absf(camera.global_position.z + 7.5) > 0.05
			and absf(playing[0].volume_db - (gain - 0.6 * absf(drawn_z + 17.5))) < TOL,
			"%f %f %f" % [camera.global_position.z, drawn_z, playing[0].volume_db - gain])
	var night_faults: WatchFaults = night.get(&"_faults") as WatchFaults
	_check("night: no fault", night_faults != null and night_faults.total() == 0)
	_close()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


## The clip each of `count` cries of `level` plays, fed by hand one after another (each ended
## before the next) as cries of `dead_id`, one of the dead of that level, in `slot`.
func _clip_order(audio: CryAudio, sim: NightSim, level: NightTypes.Level, count: int, dead_id: int = 1,
		slot: int = 1) -> PackedStringArray:
	var sound: StringName = LEVEL_CRY[level]
	var order: PackedStringArray = []
	for i: int in count:
		audio.on_tick(_events([_cry(dead_id, slot, sound, level)]), sim)
		var playing: Array[AudioStreamPlayer3D] = _playing(audio, slot)
		order.append(audio.clip_of(playing[0]) if playing.size() == 1 else "none")
		audio.on_tick(_events([_ended(dead_id, slot)]), sim)
	return order


func _test_the_clip_is_cry_audios_choice() -> void:
	# R1: which clip of the level plays is CryAudio's choice, from its own generator seeded from the
	# night's seed: never the same clip twice running on a level, over many cries.
	var cries: WatchCryLibrary = _cries()
	var orders: Dictionary[int, PackedStringArray] = {}
	var seeds: Array[int] = [1]
	seeds.append_array(range(1, 21))
	for night_seed: int in seeds:
		var audio: CryAudio = _open(cries, night_seed)
		var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)], night_seed)
		_feed(audio, sim, 1)
		audio.on_tick(_events([_ended(1, 1)]), sim)
		var order: PackedStringArray = _clip_order(audio, sim, BELOW, 200)
		var repeats: int = 0
		var used: Dictionary[String, bool] = {}
		for i: int in order.size():
			used[order[i]] = true
			if i > 0 and order[i] == order[i - 1]:
				repeats += 1
		_check("audio: seed %d: 200 whispers, never the same clip twice running" % night_seed, repeats == 0, str(repeats))
		_check("audio: seed %d: every one of below's four clips is used, and nothing else" % night_seed, used.size() == 4
				and Array(used.keys()).all(func(clip: String) -> bool: return cries.clips_for(BELOW).has(clip)), str(used.keys()))
		if orders.has(night_seed):
			_check("audio: the same seed gives the same order", orders[night_seed] == order)
		orders[night_seed] = order
		_close()
	# Seeds 1 to 20: no two of them give the same 200 clips in the same order.
	var distinct: Dictionary[PackedStringArray, bool] = {}
	for night_seed: int in orders:
		distinct[orders[night_seed]] = true
	_check("audio: 20 seeds give 20 different orders", orders.size() == 20 and distinct.size() == 20,
			"%d %d" % [orders.size(), distinct.size()])


func _test_the_clip_rule_is_per_level() -> void:
	# "Never the same clip twice running on a level": cries of another level in between do not
	# reset it. Whisper, shriek, whisper... over 100 rounds, in slots 1 and 2.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries, 4)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.diver(3, 90)], 4)
	_feed(audio, sim, 91)
	var last: Dictionary[int, String] = {}
	var repeats: int = 0
	for i: int in 100:
		for slot: int in [1, 2]:
			audio.on_tick(_events([_ended(slot, slot)]), sim)
			audio.on_tick(_events([_cry(slot, slot, &"cry_below" if slot == 1 else &"cry_above", BELOW if slot == 1 else ABOVE)]),
					sim)
			var playing: Array[AudioStreamPlayer3D] = _playing(audio, slot)
			var clip: String = audio.clip_of(playing[0]) if playing.size() == 1 else "none"
			if clip == last.get(slot, ""):
				repeats += 1
			last[slot] = clip
	_check("audio: whispers and shrieks in turn: neither level repeats a clip", repeats == 0, str(repeats))
	_close()


# --- Story 2.4: the clip comes from the event's sound; whole warnings ------------------------------

func _test_the_returner_sings_the_tune() -> void:
	# AC 4 (D9): the one who keeps coming back is below, at a rail, in a cry slot: its slot is sent
	# to Below, its player is at the rail's place, and its clip is the tune's, from the sound
	# library, at that library's gain (-2.6 dB here; the cry library has no number for it).
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.returner(3, RIGHT, 0)])
	# Straight ahead of its rail's place and 10 m along from it: 6.0 dB of distance, no shadow.
	audio.mix_now(_listener(Vector3(2.5, 1.6, -7.5), 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	_check("tune: the returner's slot sends to Below, and one player plays", _send(1) == &"Below" and playing.size() == 1,
			"%s %d" % [_send(1), playing.size()])
	if playing.size() == 1:
		_check("tune: its clip is the tune's stand-in, tune/placeholder_phrase_1.wav",
				audio.clip_of(playing[0]) == "res://audio/watch/tune/placeholder_phrase_1.wav", audio.clip_of(playing[0]))
		_check("tune: its stream is the sound library's, not a whisper's", playing[0].stream == _sounds.stream_for(FakeSounds.TUNE_CLIP)
				and playing[0].stream != null and cries.stream_for(audio.clip_of(playing[0])) == null)
		_check("tune: under section 3's right rail, 2 m under the deck", playing[0].position.is_equal_approx(Vector3(2.5, -2.0, -17.5)),
				str(playing[0].position))
		_check("tune: its volume is the tune's own gain less the distance (-2.6 - 6.0 dB), mixed as any cry",
				absf(playing[0].volume_db - (-2.6 - 6.0)) < TOL, str(playing[0].volume_db))
		# Faced away from it, the rear shadow applies as to any cry: 2 dB more, and the shelf at -10 dB.
		audio.mix_now(_listener(Vector3(2.5, 1.6, -7.5), PI))
		_check("tune: behind the listener it has the cries' rear shadow (2 dB more, the shelf at -10 dB)",
				absf(playing[0].volume_db - (-2.6 - 6.0 - 2.0)) < TOL and absf(_shelf(1) - pow(10.0, -10.0 / 40.0)) < TOL,
				"%f %f" % [playing[0].volume_db, _shelf(1)])
	_check("tune: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	# Its WARNING_ENDED stops it as it stops any cry (tick 360).
	_feed(audio, sim, 360)
	_check("tune: its player stops with its warning", _playing(audio, 1).is_empty() and sim.dead.is_empty())
	_close()


func _test_a_whisper_is_never_the_tune_and_the_tune_never_a_whisper() -> void:
	# D9: both are below. The clip is chosen by the event's sound: over many cries a Grappler plays
	# only below's four whispers and the returner only the tune's clip.
	var cries: WatchCryLibrary = _cries()
	for night_seed: int in [1, 2, 3]:
		var audio: CryAudio = _open(cries, night_seed)
		var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.returner(4, RIGHT, 90)], night_seed)
		_feed(audio, sim, 91)
		var whispers: Dictionary[String, bool] = {}
		var tunes: Dictionary[String, bool] = {}
		var wrong_stream: int = 0
		for i: int in 80:
			for clip: String in [audio.clip_of(_playing(audio, 1)[0])]:
				whispers[clip] = true
				wrong_stream += 0 if _playing(audio, 1)[0].stream == cries.stream_for(clip) else 1
			for clip: String in [audio.clip_of(_playing(audio, 2)[0])]:
				tunes[clip] = true
				wrong_stream += 0 if _playing(audio, 2)[0].stream == _sounds.stream_for(clip) else 1
			audio.on_tick(_events([_ended(1, 1), _ended(2, 2)]), sim)
			audio.on_tick(_events([_cry(1, 1, &"cry_below", BELOW), _cry(2, 2, &"tune", BELOW)]), sim)
		_check("clips, seed %d: 80 whispers play below's four clips and nothing else" % night_seed, whispers.size() == 4
				and Array(whispers.keys()).all(func(clip: String) -> bool: return cries.clips_for(BELOW).has(clip)), str(whispers.keys()))
		_check("clips, seed %d: 80 tunes play the tune's one clip and nothing else" % night_seed,
				tunes.keys() == ["res://audio/watch/tune/placeholder_phrase_1.wav"], str(tunes.keys()))
		_check("clips, seed %d: each plays the stream of its own library" % night_seed, wrong_stream == 0, str(wrong_stream))
		_close()


func _test_the_clip_rule_is_per_sound() -> void:
	# D9: "never the same clip twice running" is kept per sound. A whisper and a tune in turn, both
	# below: neither resets the other's last clip. The tune has two clips here, so it has a choice.
	var cries: WatchCryLibrary = _cries()
	var listed: Dictionary = {"tune": ["placeholder_phrase_1.wav", "placeholder_phrase_2.wav"], "bridge": ["placeholder_strain_1.wav"]}
	var sounds: WatchSoundLibrary = FakeSounds.library(listed, {"tune": FakeSounds.table_for(listed, "tune"),
			"bridge": FakeSounds.table_for(listed, "bridge")})
	sounds.discover()
	var audio: CryAudio = _open(cries, 4, sounds)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.returner(4, RIGHT, 90)], 4)
	_feed(audio, sim, 91)
	var last: Dictionary[int, String] = {}
	var repeats: Dictionary[int, int] = {1: 0, 2: 0}
	var used: Dictionary[String, bool] = {}
	for i: int in 200:
		for slot: int in [1, 2]:
			audio.on_tick(_events([_ended(slot, slot)]), sim)
			audio.on_tick(_events([_cry(slot, slot, &"cry_below" if slot == 1 else &"tune", BELOW)]), sim)
			var clip: String = audio.clip_of(_playing(audio, slot)[0])
			used[clip] = true
			if clip == last.get(slot, ""):
				repeats[slot] += 1
			last[slot] = clip
	_check("clips: whispers and tunes in turn, 200 rounds: no whisper repeats", repeats[1] == 0, str(repeats))
	_check("clips: and no tune repeats", repeats[2] == 0, str(repeats))
	_check("clips: all four whispers and both tune clips were used", used.size() == 6, str(used.keys()))
	_close()
	# A pin is a level's own cry's (D9): pinning below does not pin the tune.
	audio = _open(cries, 4, sounds)
	audio.pin_first_clip(BELOW)
	sim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.returner(4, RIGHT, 90)], 4)
	_feed(audio, sim, 91)
	var whispers: Dictionary[String, bool] = {}
	var tunes: Dictionary[String, bool] = {}
	for i: int in 40:
		whispers[audio.clip_of(_playing(audio, 1)[0])] = true
		tunes[audio.clip_of(_playing(audio, 2)[0])] = true
		audio.on_tick(_events([_ended(1, 1), _ended(2, 2)]), sim)
		audio.on_tick(_events([_cry(1, 1, &"cry_below", BELOW), _cry(2, 2, &"tune", BELOW)]), sim)
	_check("clips: with below pinned, every whisper is below's first clip, and the tune still plays both of its own",
			whispers.keys() == [FakeCries.path("below", "33_cy_1.wav")] and tunes.size() == 2, "%s %s" % [whispers.keys(), tunes.keys()])
	_close()


func _test_a_sound_with_no_clip_plays_nothing() -> void:
	# D9: a tune with no clip in the library plays nothing and reports nothing (it was a setup
	# problem at start); nothing of its slot's players is placed.
	var audio: CryAudio = _open(_cries(), 1, WatchSoundLibrary.new())
	var sim: NightSim = _night([WarningStart.returner(3, RIGHT, 0), WarningStart.grappler(2, LEFT, 90)])
	_feed(audio, sim, 91)
	_check("no clip: the returner's slot plays nothing, and nothing is reported", _playing(audio, 1).is_empty()
			and _audio_faults.total() == 0 and audio.players_of(1)[0].stream == null and audio.players_of(1)[1].stream == null
			and audio.players_of(1)[0].position == Vector3.ZERO, str(_audio_faults.codes()))
	_check("no clip: the Grappler beside it whispers as ever", _playing(audio, 2).size() == 1)
	_close()


func _test_a_nests_seven_sobs() -> void:
	# AC 3 (D15): a nest's seven sobs start 0, 456, 872, 1249, 1586, 1884 and 2142 ticks into its
	# warning, in its one slot, and every sob is mixed alike: for a listener who does not move, the
	# player's volume less its clip's own gain is the same for all seven (they quicken; they do not
	# get louder). The far pier's nest heard from mid-span, straight ahead: 15 m along, 9.0 dB down.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.nest(FAR, 20)])
	audio.mix_now(_listener(Vector3(0.0, 1.6, -15.0), 0.0))
	var started: Array[int] = []
	var mixes: Array[float] = []
	var clips: PackedStringArray = []
	var most: int = 0
	for i: int in 2440:
		# A mark on both players' volume: the one a cry starts on is mixed as it starts, and so is
		# the only one whose mark is gone after the tick.
		for player: AudioStreamPlayer3D in audio.players_of(1):
			player.volume_db = 23.0
		var events: Array[NightEvent] = sim.advance()
		audio.on_tick(events, sim)
		for event: NightEvent in events:
			if event.kind != NightEvent.Kind.CRY_STARTED:
				continue
			started.append(i - 20)
			for player: AudioStreamPlayer3D in audio.players_of(1):
				if player.volume_db != 23.0:
					mixes.append(player.volume_db - cries.gain_db(audio.clip_of(player)))
					clips.append(audio.clip_of(player))
		most = maxi(most, _playing(audio, 1).size())
	_check("nest: its seven sobs start 0, 456, 872, 1249, 1586, 1884 and 2142 ticks in", started == [0, 456, 872, 1249, 1586,
			1884, 2142], str(started))
	_check("nest: each start mixed exactly one player", mixes.size() == 7, str(mixes.size()))
	var same: bool = mixes.size() == 7
	for mix: float in mixes:
		same = same and absf(mix - (-9.0)) < TOL
	_check("nest: every sob's volume less its clip's gain is the same -9.0 dB (15 m along)", same, str(mixes))
	var repeats: int = 0
	for i: int in range(1, clips.size()):
		if clips[i] == clips[i - 1]:
			repeats += 1
	_check("nest: no two sobs running are the same clip, and every one is a clip of inside", repeats == 0 and clips.size() == 7
			and Array(clips).all(func(clip: String) -> bool: return cries.clips_for(INSIDE).has(clip)), str(clips))
	_check("nest: at most its slot's two players ever sound, and none after its end", most == 2 and _playing(audio, 1).is_empty()
			and sim.dead.is_empty(), str(most))
	var others: PackedStringArray = []
	for slot: int in [2, 3, 4]:
		for player: AudioStreamPlayer3D in audio.players_of(slot):
			if player.playing or audio.clip_of(player) != "":
				others.append("slot %d: %s" % [slot, audio.clip_of(player)])
	_check("nest: slots 2 to 4 never sounded, on either player of each", others.is_empty()
			and audio.players_of(2).size() == 2 and audio.players_of(3).size() == 2 and audio.players_of(4).size() == 2, str(others))
	_check("nest: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_levels_with_one_clip_or_none() -> void:
	# A level with one clip repeats it; a level with none plays nothing and reports nothing (it was a
	# setup problem at start).
	var listed: Dictionary = {"above": ["11_ann_1.wav"], "inside": [], "below": ["33_cy_1.wav", "33_cy_2.wav"]}
	var cries: WatchCryLibrary = _cries(listed)
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.diver(3, 0), WarningStart.nest(FAR, 90)])
	(AudioServer.get_bus_effect(AudioServer.get_bus_index(&"CrySlot2"), 0) as AudioEffectFilter).gain = 0.3
	_feed(audio, sim, 91)
	_check("audio: a level with no clip plays nothing, and reports nothing", _playing(audio, 2).is_empty()
			and _audio_faults.total() == 0, str(_audio_faults.codes()))
	_check("audio: and nothing of its slot is mixed or placed: the shelf is as it was, no player has a stream or a place",
			absf(_shelf(2) - 0.3) < TOL and audio.players_of(2)[0].stream == null and audio.players_of(2)[1].stream == null
			and audio.players_of(2)[0].position == Vector3.ZERO, "%f" % _shelf(2))
	audio.on_tick(_events([_ended(1, 1)]), sim)
	var order: PackedStringArray = _clip_order(audio, sim, ABOVE, 5)
	var only: String = FakeCries.path("above", "11_ann_1.wav")
	_check("audio: a level with one clip repeats it", order == PackedStringArray([only, only, only, only, only]), str(order))
	_close()


func _test_pin_first_clip() -> void:
	# D15: for `cry_turn` the debug tools pin a level to its first clip (in file-name order), so
	# "duller behind" is judged on one voice. The other levels are not changed.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries, 3)
	audio.pin_first_clip(BELOW)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.diver(3, 90)], 3)
	_feed(audio, sim, 91)
	var first: String = FakeCries.path("below", "33_cy_1.wav")
	_check("audio: pinned, the first whisper is below's first clip", _playing(audio, 1).size() == 1
			and audio.clip_of(_playing(audio, 1)[0]) == first, audio.clip_of(audio.players_of(1)[0]))
	audio.on_tick(_events([_ended(1, 1), _ended(2, 2)]), sim)
	var order: PackedStringArray = _clip_order(audio, sim, BELOW, 20)
	_check("audio: and so is every whisper after it", Array(order).all(func(clip: String) -> bool: return clip == first),
			str(order))
	var above: PackedStringArray = _clip_order(audio, sim, ABOVE, 20, 2, 2)
	var used: Dictionary[String, bool] = {}
	var repeats: int = 0
	for i: int in above.size():
		used[above[i]] = true
		if i > 0 and above[i] == above[i - 1]:
			repeats += 1
	_check("audio: above is not pinned: its three clips all play, none twice running", used.size() == 3 and repeats == 0,
			str(above))
	_close()


func _test_faults() -> void:
	# D13: each is reported to the night's WatchFaults, skipped, and nothing plays.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	sim.advance()
	_expect_begin()
	audio.on_tick(_events([_cry(1, 0), _cry(1, 5), _ended(1, 0), _ended(1, 5)]), sim)
	_expect_end("audio: a slot outside 1 to 4 is sound.unknown_slot", [["ERROR", "sound.unknown_slot", 1]])
	_check("audio: counted for each of the four events (two cries, two ends); nothing plays",
			_audio_faults.count(&"sound.unknown_slot") == 4 and _nothing_plays(audio), str(_audio_faults.codes()))
	_expect_begin()
	audio.on_tick(_events([_cry(99, 1)]), sim)
	_expect_end("audio: a CRY_STARTED whose dead is not in sim.dead is sound.unknown_dead", [["ERROR", "sound.unknown_dead", 1]])
	_check("audio: counted once; nothing plays, and the slot was not routed", _audio_faults.count(&"sound.unknown_dead") == 1
			and _nothing_plays(audio) and _send(1) == &"Cries", str(_audio_faults.codes()))
	_expect_begin()
	audio.on_tick(_events([_cry(1, 1, &"cry_nowhere"), _cry(1, 1, &"")]), sim)
	_expect_end("audio: a sound that is not a row of the table is sound.no_row", [["ERROR", "sound.no_row", 1]])
	_check("audio: counted for both; nothing plays, and the slot was not routed", _audio_faults.count(&"sound.no_row") == 2
			and _nothing_plays(audio) and _send(1) == &"Cries", str(_audio_faults.codes()))
	# The game's layout not installed (the ear test's is the project's default): the routing refuses.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	_expect_begin()
	audio.on_tick(_events([_cry(1, 1)]), sim)
	audio.mix_now(_listener(Vector3.ZERO, 0.0))
	_expect_end("audio: a slot the routing refuses is sound.bad_slot", [["ERROR", "sound.bad_slot", 1]])
	_check("audio: counted once; nothing plays", _audio_faults.count(&"sound.bad_slot") == 1 and _nothing_plays(audio),
			str(_audio_faults.codes()))
	EngineGlobals.apply()
	# With the layout back, the same event plays: the faults above were the events', not the node's.
	audio.on_tick(_events([_cry(1, 1)]), sim)
	_check("audio: the good event plays after all that, with no new fault", _playing(audio, 1).size() == 1
			and _audio_faults.total() == 8, str(_audio_faults.total()))
	# An event of another kind is not CryAudio's.
	audio.on_tick(_events([NightEvent.make(NightEvent.Kind.NIGHT_STARTED), NightEvent.make(NightEvent.Kind.WARNING_STARTED)]),
			sim)
	_check("audio: other kinds change nothing", _playing(audio, 1).size() == 1 and _audio_faults.total() == 8)
	_close()


func _test_a_mix_without_its_buses_or_effects() -> void:
	# A broken or missing layout is a setup problem reported at start (AD-28), and the game still
	# runs: a cry that is sounding is mixed without an error, its volume still written, whatever
	# of its slot is there.
	var cries: WatchCryLibrary = _cries()
	var audio: CryAudio = _open(cries)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	var ear: Vector3 = Vector3(-2.5, 1.6, -7.5)
	audio.mix_now(_listener(ear, 0.0))
	_feed(audio, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
	if playing.size() != 1:
		_check("audio: a player of slot 1 plays", false)
		_close()
		return
	var gain: float = cries.gain_db(audio.clip_of(playing[0]))
	var bus: int = AudioServer.get_bus_index(&"CrySlot1")
	# The slot's shelf is not a filter (another effect sits where it belongs).
	AudioServer.remove_bus_effect(bus, 0)
	AudioServer.add_bus_effect(bus, AudioEffectDelay.new(), 0)
	(AudioServer.get_bus_effect(bus, 1) as AudioEffectFilter).cutoff_hz = 1200.0
	audio.mix_now(_listener(ear, PI / 2.0))
	# (Every volume here is 10 m along from the cry: 6.0 dB under the gain, less the shadow.)
	_check("audio: with no shelf in the slot, the volume and the low-pass are still written, and nothing is logged",
			absf(playing[0].volume_db - (gain - 7.0)) < TOL and _low_pass(1) == 20500.0,
			"%f %f" % [playing[0].volume_db, _low_pass(1)])
	# The slot's low-pass is not a filter.
	EngineGlobals.apply()
	bus = AudioServer.get_bus_index(&"CrySlot1")
	AudioServer.remove_bus_effect(bus, 1)
	AudioServer.add_bus_effect(bus, AudioEffectDelay.new(), 1)
	audio.mix_now(_listener(ear, PI))
	_check("audio: with no low-pass in the slot, the volume and the shelf are still written",
			absf(playing[0].volume_db - (gain - 8.0)) < TOL and absf(_shelf(1) - 0.5623) < TOL,
			"%f %f" % [playing[0].volume_db, _shelf(1)])
	# The slot's two filters are in each other's place (a low-pass first, then a shelf): neither is
	# written, so a shelf's gain never lands on a low-pass nor a cutoff on a shelf.
	EngineGlobals.apply()
	bus = AudioServer.get_bus_index(&"CrySlot1")
	AudioServer.remove_bus_effect(bus, 1)
	AudioServer.remove_bus_effect(bus, 0)
	var stray_low_pass: AudioEffectLowPassFilter = AudioEffectLowPassFilter.new()
	stray_low_pass.gain = 0.9
	stray_low_pass.cutoff_hz = 3000.0
	var stray_shelf: AudioEffectHighShelfFilter = AudioEffectHighShelfFilter.new()
	stray_shelf.gain = 0.8
	stray_shelf.cutoff_hz = 777.0
	AudioServer.add_bus_effect(bus, stray_low_pass, 0)
	AudioServer.add_bus_effect(bus, stray_shelf, 1)
	audio.mix_now(_listener(ear, PI))
	_check("audio: with the two filters in each other's place, the volume is written and neither filter is",
			absf(playing[0].volume_db - (gain - 8.0)) < TOL and absf(stray_low_pass.gain - 0.9) < TOL
			and stray_low_pass.cutoff_hz == 3000.0 and absf(stray_shelf.gain - 0.8) < TOL and stray_shelf.cutoff_hz == 777.0,
			"%f %f %f %f %f" % [playing[0].volume_db, stray_low_pass.gain, stray_low_pass.cutoff_hz, stray_shelf.gain,
			stray_shelf.cutoff_hz])
	# The slot has only one effect.
	EngineGlobals.apply()
	bus = AudioServer.get_bus_index(&"CrySlot1")
	AudioServer.remove_bus_effect(bus, 1)
	audio.mix_now(_listener(ear, PI / 2.0))
	_check("audio: with one effect missing from the slot, the volume is still written and the shelf is left alone",
			absf(playing[0].volume_db - (gain - 7.0)) < TOL and absf(_shelf(1) - 1.0) < TOL,
			"%f %f" % [playing[0].volume_db, _shelf(1)])
	# The game's layout is not there at all (the ear test's is the project's default).
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	audio.mix_now(_listener(ear, PI))
	_check("audio: with the game's buses gone, the volume is still written and nothing is logged",
			absf(playing[0].volume_db - (gain - 8.0)) < TOL, str(playing[0].volume_db))
	EngineGlobals.apply()
	_close()
	# The debug tools prepare a night that was never set up (the scene run on its own): nothing
	# to pin, and no error.
	var bare: Node = NightScene.instantiate()
	DebugTools.new().prepare_night(bare, &"cry_turn")
	_check("debug: preparing a night that was never set up does nothing", bare.call(&"cry_audio") == null)
	bare.free()


func _nothing_plays(audio: CryAudio) -> bool:
	for slot: int in range(1, 5):
		if not _playing(audio, slot).is_empty():
			return false
	return true


func _test_the_night_feeds_it() -> void:
	# T7: the night screen makes it after the hands, hands it the session's library, the night's
	# seed and the night's faults, and registers it as a consumer. Six whispers, one every 361
	# ticks: the night's CryAudio plays the same clips as one made here with the same seed.
	var cries: WatchCryLibrary = _cries()
	var entries: Array[WarningStart] = []
	for i: int in 6:
		entries.append(WarningStart.grappler(3, LEFT, i * 361))
	var start: StartState = StartState.new()
	start.warnings = entries
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries)
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node = NightScene.instantiate()
	night.call(&"setup", session, _def_with(start), 5)
	_port.add_child(night)
	var audio: CryAudio = night.call(&"cry_audio") as CryAudio
	_check("night: it has a CryAudio, a child named CryAudio, and its hands", audio != null
			and audio == night.get_node_or_null("CryAudio") and night.get_node_or_null("Warden/Camera3D/Hands") != null)
	if audio == null:
		_close()
		return
	var heard: PackedStringArray = []
	for i: int in 6 * 361:
		night.call(&"_physics_process", 1.0 / 60.0)
		if i % 361 == 0:
			var playing: Array[AudioStreamPlayer3D] = _playing(audio, 1)
			heard.append(audio.clip_of(playing[0]) if playing.size() == 1 else "none")
	var night_faults: WatchFaults = night.get(&"_faults") as WatchFaults
	_check("night: the night ran with no fault", night_faults != null and night_faults.total() == 0,
			str(night_faults.codes()) if night_faults != null else "")
	# (That a cry is mixed with the viewport's camera as its listener is
	# _test_the_camera_is_the_listener's.)
	_check("night: the cries play through slot 1 into Below", _send(1) == &"Below")
	_close()
	var twin: CryAudio = _open(cries, 5)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)], 5)
	_feed(twin, sim, 1)
	var wanted: PackedStringArray = [twin.clip_of(_playing(twin, 1)[0])]
	twin.on_tick(_events([_ended(1, 1)]), sim)
	wanted.append_array(_clip_order(twin, sim, BELOW, 5))
	_check("night: its clips are those of a CryAudio seeded with the night's seed (5)", heard == wanted
			and not heard.has("none"), "%s %s" % [heard, wanted])
	_close()
	# And its faults go to the night's WatchFaults: a CRY_STARTED for a dead that is not there.
	_port = SubViewport.new()
	root.add_child(_port)
	night = NightScene.instantiate()
	night.call(&"setup", session, _def_with(StartState.new()), 5)
	_port.add_child(night)
	audio = night.call(&"cry_audio") as CryAudio
	_expect_begin()
	audio.on_tick(_events([_cry(99, 1)]), _night([]))
	_expect_end("night: a fault of its CryAudio is reported", [["ERROR", "sound.unknown_dead", 1]])
	_check("night: to the night's own WatchFaults", (night.get(&"_faults") as WatchFaults).count(&"sound.unknown_dead") == 1)
	_close()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


func _test_show_cry_turn_is_pinned_by_the_debug_tools() -> void:
	# Story 2.2 D15: `cry_turn` is a night, opened by Main like any show-me night; Main asks the
	# debug tools to prepare it by name, and they pin the level below to its first clip. Two
	# whispers running (ticks 30 and 420) are the same clip, which the clip rule forbids unpinned.
	var main: Node = (load("res://watch/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	var options: LaunchOptions = LaunchOptions.parse(PackedStringArray(["--show=cry_turn", "--seed=1"]))
	var choice: MainScript.Choice = MainScript.choose(options, DebugTools.new(), true)
	_check("main: --show=cry_turn opens the night with the setup's def", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"cry_turn" and choice.problems.is_empty(), str(choice.problems))
	# The real Main holds its own debug tools only when the run may have them; hand its night the
	# parts as Main does.
	main.set(&"_debug", DebugTools.new())
	var real_options: LaunchOptions = (main.get(&"_session") as WatchSession).options
	real_options.show = &"cry_turn"
	main.call(&"_open", choice, options)
	real_options.show = &""
	var night: Node = main.get_child(main.get_child_count() - 1)
	var audio: CryAudio = night.call(&"cry_audio") as CryAudio
	var clips: PackedStringArray = []
	for i: int in 421:
		night.call(&"_physics_process", 1.0 / 60.0)
		if i == 30 or i == 420:
			for player: AudioStreamPlayer3D in _playing(audio, 1):
				clips.append(audio.clip_of(player))
	_check("main: cry_turn's first two whispers are both the first clip of below",
			clips == PackedStringArray(["res://audio/watch/cries/below/193812_geoneo0_1.wav",
			"res://audio/watch/cries/below/193812_geoneo0_1.wav"]), str(clips))
	root.remove_child(main)
	main.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
	# The other name does nothing: prepared for `walk`, a night's whispers are not pinned.
	var cries: WatchCryLibrary = _cries()
	var entries: Array[WarningStart] = [WarningStart.grappler(3, LEFT, 0), WarningStart.grappler(3, LEFT, 361)]
	var start: StartState = StartState.new()
	start.warnings = entries
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries)
	for show_name: StringName in [&"walk", &"cry_rooms", &"cry_turn"]:
		EngineGlobals.apply()
		_port = SubViewport.new()
		root.add_child(_port)
		night = NightScene.instantiate()
		night.call(&"setup", session, _def_with(start), 2)
		DebugTools.new().prepare_night(night, show_name)
		_port.add_child(night)
		audio = night.call(&"cry_audio") as CryAudio
		clips = []
		for i: int in 362:
			night.call(&"_physics_process", 1.0 / 60.0)
			if i == 0 or i == 361:
				clips.append(audio.clip_of(_playing(audio, 1)[0]) if _playing(audio, 1).size() == 1 else "none")
		if show_name == &"cry_turn":
			_check("debug: prepared for cry_turn, a night's whispers are both below's first clip",
					clips == PackedStringArray([FakeCries.path("below", "33_cy_1.wav"), FakeCries.path("below", "33_cy_1.wav")]),
					str(clips))
		else:
			_check("debug: prepared for %s, a night's whispers are not pinned (two running differ)" % show_name,
					clips.size() == 2 and clips[0] != clips[1] and not clips.has("none"), str(clips))
		_close()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


func _test_show_cry_distance_pins_its_whisper_and_its_shriek() -> void:
	# Story 2.3 D7: for `cry_distance` the debug tools pin the level below and the level above to
	# their first clips ("near, middle and far" cannot be judged across four voices), and nothing
	# else; `cry_turn` still pins below only, and no other night pins anything. Six cries of each
	# level, fed by hand to a night prepared under each name: every name the debug tools list (Main
	# hands prepare_night() the launch switch's name whatever it opens) and no name at all, which is
	# what a night without `--show` is prepared under.
	var cries: WatchCryLibrary = _cries()
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries)
	# The names that pin, written out: [is below pinned, is above pinned]; inside never is.
	var pins: Dictionary[StringName, Array] = {&"cry_turn": [true, false], &"cry_distance": [true, true]}
	var cases: Array[Array] = [[&"", false, false]]
	for show_name: String in DebugTools.new().show_names():
		var pinned: Array = pins.get(StringName(show_name), [false, false])
		cases.append([StringName(show_name), pinned[0], pinned[1]])
	# Story 2.4 D16: the four warning setups are among them, and pin nothing.
	# Story 2.6: ally_calls and caption joined the list, and pin nothing either.
	# Story 2.7: lantern_cues, gate_cues and cues_everywhere did, and pin nothing.
	# Story 2.8: toll did, and pins nothing; nor does story 3.0's loop.
	_check("debug: twenty-nine names are tried: none, and the twenty-eight the debug tools list, cry_turn and cry_distance among them",
			cases.size() == 29 and cases.has([&"toll", false, false]) and cases.has([&"loop", false, false]) and cases.has([&"lantern_cues", false, false]) and cases.has([&"gate_cues", false, false]) and cases.has([&"cues_everywhere", false, false]) and cases.has([&"ally_calls", false, false]) and cases.has([&"caption", false, false]) and cases.has([&"four_warnings", false, false]) and cases.has([&"ambience", false, false]) and cases.has([&"warning_grappler", false, false]) and cases.has([&"warning_tune", false, false]) and cases.has([&"cry_turn", true, false]) and cases.has([&"cry_distance", true, true]), str(cases.size()))
	# [the setup's name, is below pinned, is above pinned].
	for case: Array in cases:
		EngineGlobals.apply()
		_port = SubViewport.new()
		root.add_child(_port)
		var night: Node = NightScene.instantiate()
		night.call(&"setup", session, _def_with(StartState.new()), 2)
		DebugTools.new().prepare_night(night, case[0])
		_port.add_child(night)
		var audio: CryAudio = night.call(&"cry_audio") as CryAudio
		# Three of the dead, one of each level, in slots 1 to 3: due 90 ticks apart (story 2.5), so all
		# three have started once tick 180 has run.
		var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0), WarningStart.diver(3, 90), WarningStart.nest(FAR, 180)], 2)
		_advance(sim, 181)
		for facts: Array in [[BELOW, 1, case[1], "below", "33_cy_1.wav", 4], [ABOVE, 2, case[2], "above", "11_ann_1.wav", 3],
				[INSIDE, 3, false, "inside", "22_bo_1.wav", 2]]:
			var order: PackedStringArray = _clip_order(audio, sim, facts[0], 6, facts[1], facts[1])
			var used: Dictionary[String, bool] = {}
			var repeats: int = 0
			for i: int in order.size():
				used[order[i]] = true
				if i > 0 and order[i] == order[i - 1]:
					repeats += 1
			if facts[2]:
				_check("debug: prepared for %s, every cry of %s is its first clip" % [case[0], facts[3]], used.size() == 1
						and order[0] == FakeCries.path(facts[3], facts[4]), str(order))
			else:
				_check("debug: prepared for %s, %s is not pinned: no clip twice running, more than one used" % [case[0], facts[3]],
						repeats == 0 and used.size() > 1 and used.size() <= (facts[5] as int) and not used.has("none"), str(order))
		_close()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
	# And through Main, as `cry_turn` is: `--show=cry_distance` opens the night with the setup's def
	# and Main asks the debug tools to prepare it by name. One round, read on the tick each cry
	# starts (30, 600, 1170, 1680, 2100; no time passes, so the shriek still plays on tick 2100 and
	# is read again, before the last whisper). The whispers are the real library's first clip of
	# below and the shriek its first of above, both file names written out.
	# Each player's volume less its clip's gain (code review of story 2.3: what M1 and M2 play, held
	# on the real night and not on a render alone). The camera is on the landing's centre (z 2), on
	# the centre line, facing the far pier; a whisper is under the left rail (x -2.5) of section 5,
	# 3 or 1 (z -7.5, -17.5, -27.5), so 9.5, 19.5 and 29.5 m along: 5.7, 11.7 and 15.0 dB down (the
	# cap; GDD: 0.6 dB per metre, up to 15 dB), less its small shadow, 2 dB x (1 - cos) / 2 of the
	# flat angle off the facing: cos is 9.5 / sqrt(9.5^2 + 2.5^2) = 0.967075, 19.5 / sqrt(19.5^2 +
	# 2.5^2) = 0.991882 and 29.5 / sqrt(29.5^2 + 2.5^2) = 0.996428, so 0.0329, 0.0081 and 0.0036 dB.
	# The shriek is over section 3 on the centre line, straight ahead: 11.7 dB down and no shadow.
	var main: Node = (load("res://watch/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	var options: LaunchOptions = LaunchOptions.parse(PackedStringArray(["--show=cry_distance", "--seed=1"]))
	var choice: MainScript.Choice = MainScript.choose(options, DebugTools.new(), true)
	_check("main: --show=cry_distance opens the night with the setup's def", choice.open == MainScript.OPEN_NIGHT
			and choice.def != null and choice.def.name == &"cry_distance" and choice.problems.is_empty(), str(choice.problems))
	main.set(&"_debug", DebugTools.new())
	var real_options: LaunchOptions = (main.get(&"_session") as WatchSession).options
	real_options.show = &"cry_distance"
	main.call(&"_open", choice, options)
	real_options.show = &""
	var real_night: Node = main.get_child(main.get_child_count() - 1)
	var real_audio: CryAudio = real_night.call(&"cry_audio") as CryAudio
	var real_cries: WatchCryLibrary = (main.get(&"_session") as WatchSession).cries
	var heard: PackedStringArray = []
	var down_db: Array[float] = []
	for i: int in 2101:
		real_night.call(&"_physics_process", 1.0 / 60.0)
		if i == 30 or i == 600 or i == 1170 or i == 1680 or i == 2100:
			for slot: int in range(1, 5):
				for player: AudioStreamPlayer3D in _playing(real_audio, slot):
					heard.append(real_audio.clip_of(player))
					down_db.append(player.volume_db - real_cries.gain_db(real_audio.clip_of(player)))
	var whisper: String = "res://audio/watch/cries/below/193812_geoneo0_1.wav"
	var shriek: String = "res://audio/watch/cries/above/319258_the-sound-side_1.wav"
	_check("main: cry_distance's whispers are all the first clip of below, and its shriek the first of above",
			heard == PackedStringArray([whisper, whisper, whisper, shriek, shriek, whisper]), str(heard))
	var want_db: Array[float] = [-5.7329, -11.7081, -15.0036, -11.7, -11.7, -11.7081]
	var off_db: PackedStringArray = []
	for i: int in mini(down_db.size(), want_db.size()):
		if absf(down_db[i] - want_db[i]) > TOL:
			off_db.append("cry %d: %.4f dB, wanted %.4f" % [i, down_db[i], want_db[i]])
	_check("main: in the real cry_distance night the three whispers play 5.7, 11.7 and 15.0 dB down (less 0.03, 0.01 and 0.00 of shadow), and the shriek and the whisper at section 3 both 11.7",
			down_db.size() == 6 and off_db.is_empty(), "%s %s" % [down_db, off_db])
	root.remove_child(main)
	main.free()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)
