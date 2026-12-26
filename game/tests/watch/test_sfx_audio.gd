## SfxAudio (story 2.4 AC 1, 4; D10; AD-6, AD-17, AD-45): the node that carries out SOUNDED, the
## straining rope of a Grappler's and the returner's warning. It is fed events here and what it set
## is checked: the player, its bus, its place, its clip and its volume. What a rope sounds like is
## M1 and M4: nothing here hears it.
##
## Written out from the story and the GDD: a rope comes from its warning's own place (under the
## rail's middle, 2 m under the deck's top), dry on the Bridge bus, 258 ticks after its warning
## starts; it is 0.6 dB quieter for each metre between the listener and it along the span, up to
## 15 dB, as a cry is (R2), whatever the facing (no rear shadow); its panning narrows within 2 m
## (flat) of the point over it. Each case opens the node in a SubViewport of its own, on a library
## of fakes whose rope clip has a gain of 1.7 dB.
##
## Story 2.6 (AC 5; D12): it also carries out ALLY_CALLED. The ally's line plays on the Ally bus
## from the ally's place beside the landing, (2.9, 1.6, 2.75) on six sections (the figure's head, story
## 2.8 D11, on the pier's stone); its volume is its clip's gain and nothing else, wherever the listener stands and faces
## (no distance loss, no rear shadow, and no wound's cut when epic 4 brings one); its panning narrows
## within 2 m (flat) of the ally. Nobody among the dead is looked up. The fake lines' clips have a
## gain of -0.4 dB.
##
## Story 2.8 (AC 2; D8, D9): and BELL_STRUCK. A stroke of the town's bell plays on the Town bus from
## one place in the town, (0, 1.6, 24) on every night: on the centre line, 20 m past the landing's town
## edge. It loses nothing with distance and has no rear shadow (R6). The fake bell's gain is -26.3 dB.
extends WatchTest

const NightScene := preload("res://watch/night/night.tscn")
const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT
const ROPE: StringName = &"rope_strained"
const ROPE_CLIP: String = "res://audio/watch/bridge/placeholder_strain_1.wav"
## The fake rope clip's gain (FakeSounds.good()), written out.
const ROPE_GAIN_DB: float = 1.7
## Under section 3's right rail on six sections: x 2.5, 2 m down, along 12.5 (z -17.5).
const S3_RIGHT_BELOW: Vector3 = Vector3(2.5, -2.0, -17.5)
const TOL: float = 0.001
## Story 2.6: the ally's place on six sections (since story 2.8 the figure's head: 2.9 m to the right,
## 1.25 m in from the landing's town edge, 1.6 m up), the Ally bus, and the fake lines' gain
## (FakeSounds.good()), written out.
const ALLY_PLACE: Vector3 = Vector3(2.9, 1.6, 2.75)
const ALLY_BUS: StringName = &"Ally"
const LINE_GAIN_DB: float = -0.4
## Story 2.8: the town bell's place on every night, its bus, its clip and the fake clip's gain
## (FakeSounds.good()), written out.
const BELL_PLACE: Vector3 = Vector3(0.0, 1.6, 24.0)
const TOWN_BUS: StringName = &"Town"
const BELL_CLIP: String = "res://audio/watch/town/placeholder_bell_1.wav"
const BELL_GAIN_DB: float = -26.3

var _port: SubViewport
var _sounds: WatchSoundLibrary
## The faults SfxAudio reports to (the night's own WatchFaults in the game).
var _audio_faults: WatchFaults


func _before_all() -> void:
	FakeCries.clear()
	FakeSounds.clear()
	EngineGlobals.apply()
	# A night that ticks reads the move keys (Main registers the actions at start).
	InputActions.register()


func _after_all() -> void:
	# CryAudio (opened beside SfxAudio in two cases) writes on the installed layout's own effects:
	# the constants go back on them before the ear test's layout is put back.
	EngineGlobals.apply()
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()
	FakeSounds.clear()


func _open(sounds: WatchSoundLibrary = null) -> SfxAudio:
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	_audio_faults = WatchFaults.new()
	_sounds = sounds if sounds != null else FakeSounds.good()
	var sfx: SfxAudio = SfxAudio.new()
	sfx.setup(_sounds, _audio_faults)
	_port.add_child(sfx)
	return sfx


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


func _night(entries: Array[WarningStart], night_seed: int = 1) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start), night_seed)


func _feed(sfx: SfxAudio, sim: NightSim, ticks: int) -> void:
	for i: int in ticks:
		sfx.on_tick(sim.advance(), sim)


func _playing(sfx: SfxAudio) -> Array[AudioStreamPlayer3D]:
	var out: Array[AudioStreamPlayer3D] = []
	for player: AudioStreamPlayer3D in sfx.players():
		if player.playing:
			out.append(player)
	return out


## A listener at `origin` turned by `yaw` (0 faces the far pier, -Z; positive turns left).
func _listener(origin: Vector3, yaw: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, yaw), origin)


## A SOUNDED made by hand, as the sim would emit it for `dead_id`, from `along` metres from the far pier.
func _sounded(dead_id: int, sound: StringName = ROPE, along: float = 12.5) -> NightEvent:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.SOUNDED)
	event.dead_id = dead_id
	event.sound = sound
	event.along = along
	return event


func _events(list: Array) -> Array[NightEvent]:
	var out: Array[NightEvent] = []
	out.assign(list)
	return out


func _test_eight_players_set_up_as_cry_players() -> void:
	# D10: eight players, each set up as every cry player is (story 2.1 D2: no attenuation, distance
	# filter 0 dB, no doppler, 24 dB, panning 1). A fresh player is not: the engine's own distance
	# loss and its 5 kHz distance filter are on, and would stack on the game's rule (AD-6).
	var fresh: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	_check("sfx: a fresh AudioStreamPlayer3D has the engine's own distance loss and distance filter on",
			fresh.attenuation_model != AudioStreamPlayer3D.ATTENUATION_DISABLED and fresh.attenuation_filter_db < 0.0
			and fresh.max_db < 24.0, "%d %f %f" % [fresh.attenuation_model, fresh.attenuation_filter_db, fresh.max_db])
	fresh.free()
	var sfx: SfxAudio = _open()
	var players: Array[AudioStreamPlayer3D] = sfx.players()
	_check("sfx: eight players", players.size() == 8 and SoundConstants.SFX_PLAYER_COUNT == 8, str(players.size()))
	var seen: Dictionary[AudioStreamPlayer3D, bool] = {}
	for player: AudioStreamPlayer3D in players:
		seen[player] = true
		_check("sfx: %s is a child of the node, set up as a cry player, silent at first" % player.name,
				player.get_parent() == sfx and player.attenuation_model == AudioStreamPlayer3D.ATTENUATION_DISABLED
				and player.attenuation_filter_db == 0.0 and player.doppler_tracking == AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED
				and player.max_db == 24.0 and player.panning_strength == 1.0 and not player.playing and player.stream == null
				and player.max_polyphony == 1,
				"%d %f %f" % [player.attenuation_model, player.attenuation_filter_db, player.max_db])
	_check("sfx: eight different players", seen.size() == 8)
	_check("sfx: the node is at the origin, unturned, so a player's position is a world place", sfx.transform == Transform3D.IDENTITY)
	_check("sfx: a player that never played has no clip", sfx.clip_of(players[0]) == "")
	_close()


func _test_a_grapplers_rope() -> void:
	# AC 1: a Grappler's warning starts on tick 0 under section 3's right rail; its rope is a
	# SOUNDED on tick 258, from the same rail, on the Bridge bus.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
	_check("sfx: the test's own viewport has no camera", _port.get_camera_3d() == null)
	_feed(sfx, sim, 258)
	_check("sfx: nothing plays through tick 257 (the whisper is CryAudio's)", _playing(sfx).is_empty() and sim.tick == 258)
	_feed(sfx, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("sfx: on tick 258 one player plays", playing.size() == 1, str(playing.size()))
	if playing.size() == 1:
		_check("sfx: on the Bridge bus, not a cry slot's", playing[0].bus == &"Bridge", str(playing[0].bus))
		_check("sfx: under section 3's right rail, 2 m under the deck: the whisper's own place",
				playing[0].position.is_equal_approx(S3_RIGHT_BELOW) and playing[0].position.is_equal_approx(
				sim.geometry.cry_place(NightTypes.Level.BELOW, 3, RIGHT, NightTypes.Pier.FAR)), str(playing[0].position))
		_check("sfx: its clip is the rope's stand-in, bridge/placeholder_strain_1.wav, and its stream the library's",
				sfx.clip_of(playing[0]) == ROPE_CLIP and playing[0].stream == _sounds.stream_for(ROPE_CLIP)
				and playing[0].stream != null, sfx.clip_of(playing[0]))
	# AC 1, D10: WARNING_ENDED (tick 360) does not stop it. No sound time passes here, so a player
	# that was not stopped still reads as playing.
	_feed(sfx, sim, 102)
	_check("sfx: the warning has ended (tick 360) and the rope's player was not stopped", sim.dead.is_empty() and sim.tick == 361
			and _playing(sfx).size() == 1)
	_check("sfx: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()
	# AC 4: the returner's rope, from its own rail (section 2's left: x -2.5, z -22.5).
	sfx = _open()
	sim = _night([WarningStart.returner(2, LEFT, 0)])
	_feed(sfx, sim, 259)
	playing = _playing(sfx)
	_check("sfx: the returner's rope plays on tick 258 too, on Bridge, under section 2's left rail", playing.size() == 1
			and playing[0].bus == &"Bridge" and playing[0].position.is_equal_approx(Vector3(-2.5, -2.0, -22.5))
			and sfx.clip_of(playing[0]) == ROPE_CLIP, str(playing[0].position) if playing.size() == 1 else "none")
	_close()
	# A Diver and a nest have no rope: nothing of theirs is SfxAudio's.
	sfx = _open()
	# The nest is due 90 ticks after the Diver (story 2.5: no two warnings start closer) and ends on 2490.
	sim = _night([WarningStart.diver(3, 0), WarningStart.nest(NightTypes.Pier.FAR, 90)])
	_feed(sfx, sim, 2491)
	_check("sfx: a Diver's and a nest's whole warnings play nothing here", _playing(sfx).is_empty() and sim.dead.is_empty()
			and _audio_faults.total() == 0)
	_close()


func _test_the_bus_is_the_rows() -> void:
	# D10: the player's bus is its sound's row's bus. No warning sounds the tune as a SOUNDED (it is
	# a cry); fed by hand, it shows the bus comes from the row: Below for the tune, Bridge for the rope.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
	sim.advance()
	sfx.on_tick(_events([_sounded(1, &"tune"), _sounded(1, ROPE)]), sim)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("sfx: two sounds fed: the first on its row's bus, Below, the second on its own, Bridge", playing.size() == 2
			and playing[0].bus == &"Below" and playing[1].bus == &"Bridge" and sfx.clip_of(playing[0]) == FakeSounds.TUNE_CLIP,
			"%s %s" % [playing[0].bus, playing[1].bus] if playing.size() == 2 else str(playing.size()))
	_check("sfx: each at its own clip's gain (-2.6 and 1.7 dB) less the distance from the origin (17.5 m: 10.5 dB)",
			playing.size() == 2 and absf(playing[0].volume_db - (-2.6 - 10.5)) < TOL and absf(playing[1].volume_db - (1.7 - 10.5)) < TOL)
	_close()


func _test_the_distance_rule() -> void:
	# AC 1 (R2): the rope's volume is its clip's gain less 0.6 dB per metre between the listener and
	# it along the span, up to 15 dB (GDD Game Mechanics 1): 0, 5, 12.5, 25 and 30 m give 0, -3.0,
	# -7.5, -15.0 and -15.0 dB. Whatever the facing: the rope has no rear shadow. Height and sideways
	# offset do not count.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
	_feed(sfx, sim, 259)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	if playing.size() != 1:
		_check("distance: the rope plays", false)
		_close()
		return
	var rope: AudioStreamPlayer3D = playing[0]
	var cases: Array[Array] = [[0.0, 0.0], [5.0, -3.0], [12.5, -7.5], [25.0, -15.0], [30.0, -15.0]]
	for case: Array in cases:
		var metres: float = case[0]
		for yaw: float in [0.0, PI / 2.0, PI, -PI / 2.0]:
			# Toward the town from the rope, and then toward the far pier: the same loss either way.
			for way: float in [1.0, -1.0]:
				sfx.mix_now(_listener(Vector3(2.5, 1.6, -17.5 + way * metres), yaw))
				if absf(rope.volume_db - (ROPE_GAIN_DB + (case[1] as float))) > TOL:
					_check("distance: %.1f m along, yaw %.2f: the rope is its gain %+.1f dB" % [metres, yaw, case[1]], false,
							str(rope.volume_db))
		_check("distance: at %.1f m along the rope is %.1f dB under its gain, whichever way it is faced" % [metres, -(case[1] as float)],
				absf(rope.volume_db - (ROPE_GAIN_DB + (case[1] as float))) < TOL, str(rope.volume_db))
	# Only the distance along the span counts.
	sfx.mix_now(_listener(Vector3(-2.0, 9.0, -7.5), 0.0))
	_check("distance: 10 m along, 4.5 m to the side and 11 m above: still 6.0 dB down", absf(rope.volume_db - (ROPE_GAIN_DB - 6.0)) < TOL,
			str(rope.volume_db))
	# It follows the listener with no step: a walk of 25 m toward the town in steps of 0.05 m.
	var last: float = INF
	var greatest_step: float = 0.0
	var off: int = 0
	for i: int in 501:
		var z: float = -17.5 + 0.05 * i
		sfx.mix_now(_listener(Vector3(0.0, 1.6, z), 0.0))
		if absf(rope.volume_db - (ROPE_GAIN_DB + maxf(-0.6 * 0.05 * i, -15.0))) > TOL:
			off += 1
		if last != INF:
			greatest_step = maxf(greatest_step, absf(rope.volume_db - last))
		last = rope.volume_db
	_check("distance: over a 25 m walk in 0.05 m steps every volume is the rule's, and no step is over 0.03 dB",
			off == 0 and greatest_step < 0.0301 and greatest_step > 0.0299, "%d %f" % [off, greatest_step])
	# mix_now() writes nothing on a player that is not playing.
	var idle: AudioStreamPlayer3D = sfx.players()[7]
	idle.volume_db = 11.0
	sfx.mix_now(_listener(Vector3(0.0, 1.6, 0.0), 0.0))
	_check("distance: a mix leaves a silent player alone", idle.volume_db == 11.0 and not idle.playing)
	# Nor on one that played and has stopped: its last volume stays as it was left.
	rope.stop()
	rope.volume_db = 7.0
	sfx.mix_now(_listener(Vector3(0.0, 1.6, -5.0), 0.0))
	_check("distance: a mix leaves a player that has stopped alone too", rope.volume_db == 7.0 and not rope.playing)
	_close()


func _test_a_rope_and_its_whisper_share_the_distance_rule_and_not_the_rear_shadow() -> void:
	# AC 1 (R2), as D10 reads it: one listener on the centre line, 10 m along from the rail's place
	# and facing the far pier; a Grappler's whole warning through a real CryAudio and a real SfxAudio.
	# The whisper reads its clip's gain less 6.0 dB less its small shadow (the rail is 2.5 m to the
	# side: (1 - cos) / 2 of the flat angle is 0.01493, times 2 dB: 0.0299 dB); the rope reads its own
	# gain less 6.0 dB exactly: the same distance rule, to the same place along the span. Turned away
	# they part (Sonlm, code review of story 2.4, 2026-12-10: D10 is kept and pinned): the whisper
	# takes the rear shadow and the rope does not, so with the rail behind the rope is up to 2 dB
	# louder against its whisper than with the rail ahead.
	var sfx: SfxAudio = _open()
	var listed: Dictionary = {"above": ["11_ann_1.wav"], "inside": ["22_bo_1.wav"], "below": ["33_cy_1.wav"]}
	var table: Dictionary = FakeCries.table_for(listed, -4.2)
	var cries: WatchCryLibrary = FakeCries.library(listed, table)
	cries.discover()
	var cry_audio: CryAudio = CryAudio.new()
	cry_audio.setup(cries, _sounds, 1, _audio_faults)
	_port.add_child(cry_audio)
	var ear: Transform3D = _listener(Vector3(0.0, 1.6, -7.5), 0.0)
	cry_audio.mix_now(ear)
	sfx.mix_now(ear)
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	for i: int in 259:
		var events: Array[NightEvent] = sim.advance()
		cry_audio.on_tick(events, sim)
		sfx.on_tick(events, sim)
	var whisper: Array[AudioStreamPlayer3D] = []
	for player: AudioStreamPlayer3D in cry_audio.players_of(1):
		if player.playing:
			whisper.append(player)
	var rope: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("R2: the whisper plays in slot 1 and the rope on its own player", whisper.size() == 1 and rope.size() == 1)
	if whisper.size() == 1 and rope.size() == 1:
		_check("R2: both come from one place, under section 3's left rail", whisper[0].position.is_equal_approx(Vector3(-2.5, -2.0, -17.5))
				and rope[0].position.is_equal_approx(whisper[0].position), "%s %s" % [whisper[0].position, rope[0].position])
		_check("R2: the whisper reads its clip's gain (-4.2) less 6.0 dB less 0.0299 dB of shadow",
				absf(whisper[0].volume_db - (-4.2 - 6.0 - 0.0299)) < TOL, str(whisper[0].volume_db))
		_check("R2: the rope reads its own clip's gain (1.7) less 6.0 dB exactly, straight after its SOUNDED, before any mix",
				absf(rope[0].volume_db - (1.7 - 6.0)) < TOL, str(rope[0].volume_db))
		# The same listener turned right round, the rail now behind (yaw PI, facing the town): the flat
		# angle to the rail is 180 degrees less the 14.04 it was, so the shadow is (1 + 0.97014) / 2 =
		# 0.98507 of 2 dB: the whisper reads 1.9701 dB under its distance, and the rope reads as before.
		var away: Transform3D = _listener(Vector3(0.0, 1.6, -7.5), PI)
		cry_audio.mix_now(away)
		sfx.mix_now(away)
		_check("D10: turned away, the whisper is its gain (-4.2) less 6.0 dB less 1.9701 dB of rear shadow",
				absf(whisper[0].volume_db - (-4.2 - 6.0 - 1.9701)) < TOL, str(whisper[0].volume_db))
		_check("D10: turned away, the rope is still its gain (1.7) less 6.0 dB: no rear shadow, so 1.9701 dB up against its whisper",
				absf(rope[0].volume_db - (1.7 - 6.0)) < TOL, str(rope[0].volume_db))
		cry_audio.mix_now(ear)
		sfx.mix_now(ear)
		# The listener walks 5 m toward them: both gain 3.0 dB of distance.
		var whisper_before: float = whisper[0].volume_db
		var nearer: Transform3D = _listener(Vector3(0.0, 1.6, -12.5), 0.0)
		cry_audio.mix_now(nearer)
		sfx.mix_now(nearer)
		_check("R2: 5 m nearer along the span the rope is 3.0 dB up, and the whisper 3.0 dB up but for its shadow",
				absf(rope[0].volume_db - (1.7 - 3.0)) < TOL and absf(whisper[0].volume_db - whisper_before - 3.0) < 0.1
				and whisper[0].volume_db < whisper_before + 3.0, "%f %f" % [rope[0].volume_db, whisper[0].volume_db - whisper_before])
	_check("R2: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_the_panning_narrows_over_the_rope() -> void:
	# D10: the panning strength is 1 at 2 m of flat distance and beyond, 0.5 at 1 m, 0 over the
	# point: a rope right under the warden does not jump from ear to ear. The volume is not changed.
	var cases: Array[Array] = [[0.0, 0.0], [0.5, 0.25], [1.0, 0.5], [2.0, 1.0], [3.0, 1.0]]
	for case: Array in cases:
		var sfx: SfxAudio = _open()
		var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
		# Beside the point over the rope, `case[0]` metres along x: written before the rope plays.
		sfx.mix_now(_listener(S3_RIGHT_BELOW + Vector3(case[0], 3.6, 0.0), 0.0))
		_feed(sfx, sim, 259)
		var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
		_check("pan: %.1f m beside the point over the rope it starts with panning %.2f, at its gain" % [case[0], case[1]],
				playing.size() == 1 and absf(playing[0].panning_strength - (case[1] as float)) < TOL
				and absf(playing[0].volume_db - ROPE_GAIN_DB) < TOL,
				"%f %f" % [playing[0].panning_strength, playing[0].volume_db] if playing.size() == 1 else "no player")
		if playing.size() == 1:
			# And as the listener moves: 1 m along the span from the point is half too.
			sfx.mix_now(_listener(S3_RIGHT_BELOW + Vector3(0.0, 3.6, 1.0), 0.0))
			_check("pan: moved to 1 m along from the point: half, whatever it started with",
					absf(playing[0].panning_strength - 0.5) < TOL, str(playing[0].panning_strength))
		_close()


func _test_a_rope_is_mixed_as_it_starts() -> void:
	# D10: a player never starts a clip at the last sound's distance: the volume is right straight
	# after on_tick(), before any mix_now(), for the last listener known.
	var sfx: SfxAudio = _open()
	# Two Grapplers due 90 ticks apart (story 2.5: no two warnings start closer): their ropes start on
	# ticks 258 and 348. No mix is made between the two.
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0), WarningStart.grappler(6, LEFT, 90)])
	_feed(sfx, sim, 258)
	sfx.mix_now(_listener(Vector3(0.0, 1.6, -7.5), 0.0))
	_feed(sfx, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	# Section 3's rail is 10 m along from z -7.5 (6.0 dB), section 6's (z -2.5) 5 m (3.0 dB).
	_check("start: the first rope starts on tick 258, already at its own distance: 6.0 dB under its gain",
			playing.size() == 1 and absf(playing[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL,
			"%f" % playing[0].volume_db if playing.size() == 1 else str(playing.size()))
	_feed(sfx, sim, 89)
	_check("start: until tick 347 the second has not started", _playing(sfx).size() == 1 and sim.tick == 348)
	_feed(sfx, sim, 1)
	playing = _playing(sfx)
	_check("start: the second rope starts on tick 348, at its own distance and not the first's: 3.0 dB under its gain",
			playing.size() == 2 and absf(playing[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL
			and absf(playing[1].volume_db - (ROPE_GAIN_DB - 3.0)) < TOL and playing[1].position.is_equal_approx(Vector3(-2.5, -2.0, -2.5)),
			"%f %f" % [playing[0].volume_db, playing[1].volume_db] if playing.size() == 2 else str(playing.size()))
	_close()
	# Before any mix_now() the listener is at the origin: a rope under section 3 (17.5 m) is 10.5 dB down.
	sfx = _open()
	sim = _night([WarningStart.grappler(3, RIGHT, 0)])
	_feed(sfx, sim, 259)
	_check("start: with no listener known yet, the origin: 17.5 m along, 10.5 dB down", _playing(sfx).size() == 1
			and absf(_playing(sfx)[0].volume_db - (ROPE_GAIN_DB - 10.5)) < TOL)
	_close()


func _test_faults_and_what_plays_nothing() -> void:
	var sfx: SfxAudio = _open()
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
	sim.advance()
	_expect_begin()
	sfx.on_tick(_events([_sounded(1, &"creak_nowhere"), _sounded(1, &"")]), sim)
	_expect_end("sfx: a sound that is not a row of the table is sound.no_row", [["ERROR", "sound.no_row", 1]])
	_check("sfx: counted for both; nothing plays", _audio_faults.count(&"sound.no_row") == 2 and _playing(sfx).is_empty(),
			str(_audio_faults.codes()))
	_expect_begin()
	sfx.on_tick(_events([_sounded(99)]), sim)
	_expect_end("sfx: a SOUNDED whose dead is not in the night is sound.unknown_dead", [["ERROR", "sound.unknown_dead", 1]])
	_check("sfx: counted once; nothing plays", _audio_faults.count(&"sound.unknown_dead") == 1 and _playing(sfx).is_empty()
			and _audio_faults.total() == 3, str(_audio_faults.codes()))
	# Events of other kinds are not SfxAudio's: a cry, a warning's start and its end.
	var cry: NightEvent = NightEvent.make(NightEvent.Kind.CRY_STARTED)
	cry.dead_id = 1
	cry.slot = 1
	cry.sound = ROPE
	sfx.on_tick(_events([cry, NightEvent.make(NightEvent.Kind.WARNING_STARTED), NightEvent.make(NightEvent.Kind.WARNING_ENDED)]), sim)
	_check("sfx: other kinds play nothing and report nothing", _playing(sfx).is_empty() and _audio_faults.total() == 3)
	# The good event plays after all that.
	sfx.on_tick(_events([_sounded(1)]), sim)
	_check("sfx: the good event plays, with no new fault", _playing(sfx).size() == 1 and _audio_faults.total() == 3)
	_close()
	# A sound with no clip in the library plays nothing and reports nothing (a setup problem at start).
	sfx = _open(WatchSoundLibrary.new())
	sim = _night([WarningStart.grappler(3, RIGHT, 0)])
	_feed(sfx, sim, 259)
	_check("sfx: a rope with no clip plays nothing and reports nothing; no player was placed", _playing(sfx).is_empty()
			and _audio_faults.total() == 0 and sfx.players()[0].stream == null and sfx.players()[0].position == Vector3.ZERO,
			str(_audio_faults.codes()))
	_close()


func _test_a_ninth_sound_takes_the_player_that_started_first() -> void:
	# D10: with every player sounding, the one that started first is reused (its play() starts it
	# over: a player plays one sound at a time). A night has at most six sounds here at once (three
	# strokes, two ropes, one line: story 2.8 D9), so only events fed by hand reach it. Each sound is fed
	# from its own place along the span, so its player is known by its volume: the listener at the
	# origin (z 0), six sections (30 m), a sound from `along` is 0.6 x (30 - along) dB down.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _night([WarningStart.grappler(3, RIGHT, 0)])
	sim.advance()
	for i: int in 8:
		sfx.on_tick(_events([_sounded(1, ROPE, 29.0 - i)]), sim)
	var players: Array[AudioStreamPlayer3D] = sfx.players()
	var in_order: bool = _playing(sfx).size() == 8
	for i: int in 8:
		in_order = in_order and absf(players[i].volume_db - (ROPE_GAIN_DB - 0.6 * (1.0 + i))) < TOL
	_check("ninth: eight sounds take the eight players in order, each at its own distance", in_order)
	sfx.on_tick(_events([_sounded(1, ROPE, 20.0)]), sim)
	_check("ninth: a ninth takes the first player (now 10 m: 6.0 dB down); eight still play, the others untouched",
			_playing(sfx).size() == 8 and absf(players[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL
			and absf(players[1].volume_db - (ROPE_GAIN_DB - 1.2)) < TOL and absf(players[7].volume_db - (ROPE_GAIN_DB - 4.8)) < TOL,
			str(players[0].volume_db))
	sfx.on_tick(_events([_sounded(1, ROPE, 15.0)]), sim)
	_check("ninth: a tenth takes the second player (15 m: 9.0 dB down), not the one just reused",
			absf(players[1].volume_db - (ROPE_GAIN_DB - 9.0)) < TOL and absf(players[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL,
			"%f %f" % [players[0].volume_db, players[1].volume_db])
	# A player that was stopped is free again, before any that is sounding is taken.
	players[5].stop()
	sfx.on_tick(_events([_sounded(1, ROPE, 25.0)]), sim)
	_check("ninth: a stopped player is taken first (25 m along: 3.0 dB down)", absf(players[5].volume_db - (ROPE_GAIN_DB - 3.0)) < TOL
			and players[5].playing and absf(players[2].volume_db - (ROPE_GAIN_DB - 1.8)) < TOL, str(players[5].volume_db))
	_check("ninth: no fault", _audio_faults.total() == 0, str(_audio_faults.codes()))
	_close()


func _test_the_night_has_it_after_the_warden_and_the_cries() -> void:
	# D10: the night makes SfxAudio after CryAudio and feeds it each tick. It reads the viewport's
	# camera each drawn frame, as CryAudio does, so the warden's node comes before it among the
	# night's children and at no later process priority (DW-67).
	var listed: Dictionary = FakeCries.good_listing()
	var cries: WatchCryLibrary = FakeCries.library(listed, FakeCries.table_for(listed))
	cries.discover()
	var sounds: WatchSoundLibrary = FakeSounds.good()
	var start: StartState = StartState.new()
	start.warden_along = 22.5
	# The returner is due 90 ticks after the Grappler (story 2.5: no two warnings start closer).
	start.warnings = [WarningStart.grappler(3, RIGHT, 0), WarningStart.returner(2, LEFT, 90)]
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries, sounds)
	EngineGlobals.apply()
	_port = SubViewport.new()
	_port.size = Vector2i(1280, 720)
	root.add_child(_port)
	var night: Node = NightScene.instantiate()
	_check("night: before setup() it has no SfxAudio", night.call(&"sfx_audio") == null)
	night.call(&"setup", session, _def_with(start), 5)
	_port.add_child(night)
	var sfx: SfxAudio = night.call(&"sfx_audio") as SfxAudio
	var cry_audio: CryAudio = night.call(&"cry_audio") as CryAudio
	var warden: Warden = night.get_node_or_null("Warden") as Warden
	var camera: Camera3D = night.get_node_or_null("Warden/Camera3D") as Camera3D
	_check("night: it has an SfxAudio, a child named SfxAudio at the night's origin", sfx != null and sfx.get_parent() == night
			and sfx.name == &"SfxAudio" and sfx.transform == Transform3D.IDENTITY)
	_check("night: the warden's node comes before SfxAudio among the night's children", warden != null and sfx != null
			and warden.get_parent() == night and warden.get_index() < sfx.get_index(),
			"%d %d" % [warden.get_index() if warden != null else -1, sfx.get_index() if sfx != null else -1])
	_check("night: and its process priority is not after SfxAudio's", warden != null and sfx != null
			and warden.process_priority <= sfx.process_priority)
	_check("night: SfxAudio comes after CryAudio", cry_audio != null and sfx != null and cry_audio.get_index() < sfx.get_index())
	if sfx == null or warden == null or camera == null or cry_audio == null:
		_close()
		return
	# Ticks 0 to 90: the night's CryAudio has the session's other sounds too (story 2.4 D9): the
	# returner, started on tick 90 in slot 2, sings the session's tune clip.
	for i: int in 91:
		night.call(&"_physics_process", 1.0 / 60.0)
	var singing: Array[AudioStreamPlayer3D] = []
	for player: AudioStreamPlayer3D in cry_audio.players_of(2):
		if player.playing:
			singing.append(player)
	_check("night: the night's CryAudio plays the session's tune clip for the returner", singing.size() == 1
			and cry_audio.clip_of(singing[0]) == FakeSounds.TUNE_CLIP and singing[0].stream == sounds.stream_for(FakeSounds.TUNE_CLIP),
			str(singing.size()))
	# 349 ticks in all: both ropes have started (ticks 258 and 348), the Grappler's under section 3's
	# right rail (z -17.5) first; the warden stands mid section 5 (z -7.5): 10 m along. The night's
	# own faults are its SfxAudio's.
	for i: int in 258:
		night.call(&"_physics_process", 1.0 / 60.0)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("night: fed by the night, both ropes play by tick 348 with the session's clip, on Bridge; the first is the Grappler's",
			playing.size() == 2 and sfx.clip_of(playing[0]) == ROPE_CLIP and playing[0].bus == &"Bridge"
			and playing[0].stream == sounds.stream_for(ROPE_CLIP) and playing[0].position.is_equal_approx(S3_RIGHT_BELOW)
			and playing[1].position.is_equal_approx(Vector3(-2.5, -2.0, -22.5)), str(playing.size()))
	if playing.size() == 2:
		_check("night: 10 m along from the camera: its gain -6.0 dB", absf(camera.global_position.z + 7.5) < TOL
				and absf(playing[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL, "%f %f" % [camera.global_position.z, playing[0].volume_db])
		# Two ticks of walking toward it with no frame drawn: the sim's feet have moved, the camera
		# has not. A frame's mix reads the camera, not the sim.
		Input.action_press(&"watch_move_forward")
		night.call(&"_physics_process", 1.0 / 60.0)
		night.call(&"_physics_process", 1.0 / 60.0)
		Input.action_release(&"watch_move_forward")
		var feet_z: float = (night.get(&"_sim") as NightSim).warden.position.z
		_check("night: after two ticks' walk the feet are 0.1167 m on and the camera, not yet drawn, is where it was",
				absf(feet_z + 7.6167) < TOL and absf(camera.global_position.z + 7.5) < TOL, "%f %f" % [feet_z, camera.global_position.z])
		sfx._process(0.016)
		_check("night: a mix before the node is drawn is the camera's: still -6.0 dB (the feet's would be -5.93)",
				absf(playing[0].volume_db - (ROPE_GAIN_DB - 6.0)) < TOL, str(playing[0].volume_db))
		warden._process(0.016)
		sfx._process(0.016)
		_check("night: after the warden's frame the mix is the one for the camera's new place",
				absf(camera.global_position.z + 7.5) > 0.05
				and absf(playing[0].volume_db - (ROPE_GAIN_DB - 0.6 * absf(camera.global_position.z + 17.5))) < TOL,
				"%f %f" % [camera.global_position.z, playing[0].volume_db])
	var night_faults: WatchFaults = night.get(&"_faults") as WatchFaults
	_check("night: no fault", night_faults != null and night_faults.total() == 0)
	# The faults the night's SfxAudio reports to are the night's own: a SOUNDED with no row, fed to
	# it by hand, is counted there.
	_expect_begin()
	sfx.on_tick(_events([_sounded(1, &"creak_nowhere")]), night.get(&"_sim") as NightSim)
	_expect_end("night: a sound with no row, fed to the night's SfxAudio, is sound.no_row", [["ERROR", "sound.no_row", 1]])
	_check("night: and it is counted in the night's own faults", night_faults != null and night_faults.count(&"sound.no_row") == 1
			and night_faults.total() == 1, str(night_faults.codes()) if night_faults != null else "none")
	_close()
	EngineGlobals.enter_screen(root.get_tree(), EngineGlobals.ScreenKind.MENU)


## An ALLY_CALLED made by hand for `line`, as the sim would emit it for a line with no warning; with
## `dead_id` and `along` set, as for the call of that warning.
func _called(line: StringName, dead_id: int = 0, along: float = 0.0) -> NightEvent:
	var event: NightEvent = NightEvent.make(NightEvent.Kind.ALLY_CALLED)
	event.id = line
	event.sound = line
	event.dead_id = dead_id
	event.along = along
	return event


## A night with the ally: `entries` as its warnings.
func _ally_night(entries: Array[WarningStart]) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	var def: NightDef = _def_with(start)
	def.ally_calls = true
	return _sim_with(def, 1)


func _test_the_allys_line() -> void:
	# AC 5, D12: a real call through the sim. A Grappler under section 3's right rail starts on tick
	# 0; its call comes on tick 120. One player plays the line's first clip on the Ally bus at the
	# ally's place, at the clip's gain.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _ally_night([WarningStart.grappler(3, RIGHT, 0)])
	_feed(sfx, sim, 120)
	_check("line: nothing plays before the call", _playing(sfx).is_empty())
	_feed(sfx, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("line: on the call's tick one player plays", playing.size() == 1, str(playing.size()))
	if playing.size() != 1:
		_close()
		return
	var voice: AudioStreamPlayer3D = playing[0]
	_check("line: it plays 'Below!', the line's first clip", sfx.clip_of(voice) == FakeSounds.line_clip(&"ally_below")
			and voice.stream == _sounds.stream_for(FakeSounds.line_clip(&"ally_below")), sfx.clip_of(voice))
	_check("line: on the Ally bus", voice.bus == ALLY_BUS, str(voice.bus))
	_check("line: at the ally's place beside the landing, not at the warning's", voice.position.is_equal_approx(ALLY_PLACE),
			str(voice.position))
	_check("line: at its clip's gain", absf(voice.volume_db - LINE_GAIN_DB) < TOL, str(voice.volume_db))
	# No distance loss, no rear shadow: the volume is the clip's gain with the listener 0, 15 and 34 m
	# from the ally along the span (the rule of a cry would take 0, 9 and 15 dB), facing any way.
	for metres: float in [0.0, 15.0, 34.0]:
		for yaw: float in [0.0, PI / 2.0, PI, -PI / 2.0]:
			sfx.mix_now(_listener(Vector3(0.0, 1.6, ALLY_PLACE.z - metres), yaw))
			_check("line: %.0f m from the ally, turned %.2f: still the clip's gain" % [metres, yaw],
					absf(voice.volume_db - LINE_GAIN_DB) < TOL, str(voice.volume_db))
	# The rope of the same warning, on tick 258, takes another player and still loses 0.6 dB a metre:
	# from 15 m along the span from its rail (z -17.5), 9.0 dB.
	_feed(sfx, sim, 138)
	playing = _playing(sfx)
	_check("line: the rope then plays beside it", playing.size() == 2 and playing[1].bus == &"Bridge", str(playing.size()))
	if playing.size() == 2:
		sfx.mix_now(_listener(Vector3(0.0, 1.6, -2.5), 0.0))
		_check("line: 15 m along from the rope it is 9.0 dB down, and the line beside it is not",
				absf(playing[1].volume_db - (ROPE_GAIN_DB - 9.0)) < TOL and absf(voice.volume_db - LINE_GAIN_DB) < TOL,
				"%f %f" % [playing[1].volume_db, voice.volume_db])
	_check("line: no fault", _audio_faults.total() == 0 and _faults.total() == 0, str(_audio_faults.codes()))
	_close()
	# Each line plays its own clip.
	for line: StringName in [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]:
		sfx = _open()
		sim = _ally_night([])
		sim.advance()
		sfx.on_tick(_events([_called(line)]), sim)
		playing = _playing(sfx)
		_check("line: %s plays its own clip on the Ally bus at the ally's place" % line, playing.size() == 1
				and sfx.clip_of(playing[0]) == FakeSounds.line_clip(line) and playing[0].bus == ALLY_BUS
				and playing[0].position.is_equal_approx(ALLY_PLACE), sfx.clip_of(playing[0]) if playing.size() == 1 else "none")
		_close()


func _test_the_allys_line_needs_nobody() -> void:
	# D12: a call may be for a warning that has ended, or for none: an ALLY_CALLED with no dead in the
	# night plays and reports nothing.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _ally_night([])
	sim.advance()
	sfx.on_tick(_events([_called(&"ally_above", 99, 12.5)]), sim)
	_check("nobody: an ALLY_CALLED for a dead that is not in the night plays, and reports nothing", _playing(sfx).size() == 1
			and _audio_faults.total() == 0, str(_audio_faults.codes()))
	# The event's `along` (its warning's) is not what the voice's volume is counted from: the listener
	# at that very spot along the span, and 30 m from it, hears the clip's gain.
	var voice: AudioStreamPlayer3D = _playing(sfx)[0] if _playing(sfx).size() == 1 else null
	if voice != null:
		sfx.mix_now(_listener(Vector3(0.0, 1.6, -17.5), 0.0))
		var near: float = voice.volume_db
		sfx.mix_now(_listener(Vector3(0.0, 1.6, -30.0), 0.0))
		_check("nobody: its volume is its clip's gain at the warning's own spot and far from it",
				absf(near - LINE_GAIN_DB) < TOL and absf(voice.volume_db - LINE_GAIN_DB) < TOL, "%f %f" % [near, voice.volume_db])
	# A line that is not a row is sound.no_row, named as an ALLY_CALLED's.
	_expect_begin()
	sfx.on_tick(_events([_called(&"ally_nowhere")]), sim)
	_expect_end("nobody: an ALLY_CALLED whose sound is no row is sound.no_row", [["ERROR", "sound.no_row: ALLY_CALLED", 1]])
	_check("nobody: counted once; nothing more plays", _audio_faults.count(&"sound.no_row") == 1 and _audio_faults.total() == 1
			and _playing(sfx).size() == 1, str(_audio_faults.codes()))
	_close()
	# A line with no clip in the library plays nothing and reports nothing (a setup problem at start).
	sfx = _open(WatchSoundLibrary.new())
	sim = _ally_night([])
	sim.advance()
	sfx.on_tick(_events([_called(&"ally_below")]), sim)
	_check("nobody: a line with no clip plays nothing and reports nothing; no player was placed", _playing(sfx).is_empty()
			and _audio_faults.total() == 0 and sfx.players()[0].stream == null and sfx.players()[0].position == Vector3.ZERO,
			str(_audio_faults.codes()))
	_close()


func _test_the_panning_narrows_near_the_ally() -> void:
	# D12: within 2 m flat of the ally the panning narrows, as a rope's does, so the voice does not
	# jump from ear to ear as the warden walks past: 1 at 2 m and beyond, 0.5 at 1 m, 0 on the spot.
	# The volume is not changed.
	var cases: Array[Array] = [[0.0, 0.0], [0.5, 0.25], [1.0, 0.5], [2.0, 1.0], [10.0, 1.0]]
	for case: Array in cases:
		var sfx: SfxAudio = _open()
		var sim: NightSim = _ally_night([])
		sim.advance()
		# Toward the far pier from the ally, `case[0]` metres along z, at any height: written before
		# the line plays.
		sfx.mix_now(_listener(ALLY_PLACE + Vector3(0.0, 0.3, -(case[0] as float)), 0.0))
		sfx.on_tick(_events([_called(&"lesson_yes")]), sim)
		var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
		_check("ally pan: %.1f m from the ally it starts with panning %.2f, at its gain" % [case[0], case[1]],
				playing.size() == 1 and absf(playing[0].panning_strength - (case[1] as float)) < TOL
				and absf(playing[0].volume_db - LINE_GAIN_DB) < TOL,
				"%f %f" % [playing[0].panning_strength, playing[0].volume_db] if playing.size() == 1 else "no player")
		_close()


func _test_a_player_takes_the_rule_of_the_sound_it_plays() -> void:
	# D12: whether a sound loses with distance is noted when it starts, on the player that plays it.
	# A player that played the ally's line and then plays a rope loses with distance again; one that
	# played a rope and then the line does not. In the game the first idle player is taken, so the
	# tone on tick 180 of `ally_calls` and the rope on tick 318 land on the same player.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _ally_night([WarningStart.grappler(3, RIGHT, 0)])
	sim.advance()
	var first: AudioStreamPlayer3D = sfx.players()[0]
	var far: Transform3D = _listener(Vector3(0.0, 1.6, -27.5), 0.0)
	# The line, then (once it is stopped) a rope from section 3 (along 12.5, z -17.5): 10 m from the
	# listener along the span, 6.0 dB down.
	sfx.on_tick(_events([_called(&"ally_below")]), sim)
	sfx.mix_now(far)
	_check("rule: the line on the first player is at its gain 31 m from the ally", first.playing
			and absf(first.volume_db - LINE_GAIN_DB) < TOL and first.bus == ALLY_BUS, str(first.volume_db))
	first.stop()
	sfx.on_tick(_events([_sounded(1)]), sim)
	sfx.mix_now(far)
	_check("rule: a rope on that same player is 6.0 dB down 10 m along from it, on Bridge, at the rail", first.playing
			and absf(first.volume_db - (ROPE_GAIN_DB - 6.0)) < TOL and first.bus == &"Bridge"
			and first.position.is_equal_approx(S3_RIGHT_BELOW), "%f %s" % [first.volume_db, first.bus])
	# And back: the line again on the player that just played the rope.
	first.stop()
	sfx.on_tick(_events([_called(&"ally_inside")]), sim)
	sfx.mix_now(far)
	_check("rule: the line on the player that played the rope is at its gain again, on Ally, at the ally's place",
			first.playing and absf(first.volume_db - LINE_GAIN_DB) < TOL and first.bus == ALLY_BUS
			and first.position.is_equal_approx(ALLY_PLACE), "%f %s" % [first.volume_db, first.bus])
	# It is mixed as it starts: with the last listener known 10 m along from the rope, a rope that
	# starts on a player the line just used is 6.0 dB down before any frame is drawn.
	first.stop()
	sfx.on_tick(_events([_sounded(1)]), sim)
	_check("rule: a rope that starts after the line is mixed with its own rule at once", absf(first.volume_db - (ROPE_GAIN_DB - 6.0)) < TOL,
			str(first.volume_db))
	_check("rule: no fault", _audio_faults.total() == 0, str(_audio_faults.codes()))
	_close()


## A night whose first three waves toll, waves of 10 s (600 ticks), with the ally and `entries` as its
## warnings: the third toll's strokes ring on ticks 1200, 1290 and 1380.
func _tolling_night(entries: Array[WarningStart]) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	var def: NightDef = _def_with(start)
	def.wave_s = 10.0
	def.tolled_waves = 3
	def.ally_calls = true
	return _sim_with(def, 1)


func _test_the_town_bells_strokes() -> void:
	# AC 2; D8, D9: the third toll of a real night, with a Grappler's call and rope beside it. The Grappler
	# starts on tick 1122: its call (120 later) is on 1242, its rope (258 later) on 1380, the third stroke's
	# own tick.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _tolling_night([WarningStart.grappler(3, RIGHT, 1122)])
	_feed(sfx, sim, 1)
	var playing: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("bell: on the night's first tick one player plays: the first wave's one stroke", playing.size() == 1, str(playing.size()))
	_feed(sfx, sim, 1199)
	# No sound time passes here, so the strokes of the first two tolls still read as playing.
	_check("bell: by the third wave three strokes have been played: one, then two", _playing(sfx).size() == 3 and sim.tick == 1200,
			str(_playing(sfx).size()))
	for player: AudioStreamPlayer3D in sfx.players():
		player.stop()
	var strokes: Array[AudioStreamPlayer3D] = []
	# [the tick a stroke rings on, how many then sound]
	for step: Array in [[1200, 1], [1290, 2], [1380, 3]]:
		_feed(sfx, sim, (step[0] as int) - sim.tick)
		strokes.assign(_playing(sfx).filter(func(player: AudioStreamPlayer3D) -> bool: return player.bus == TOWN_BUS))
		_check("bell: before tick %d the next stroke has not rung" % step[0], strokes.size() == (step[1] as int) - 1, str(strokes.size()))
		_feed(sfx, sim, 1)
		strokes.assign(_playing(sfx).filter(func(player: AudioStreamPlayer3D) -> bool: return player.bus == TOWN_BUS))
		_check("bell: on tick %d it has: %d strokes play, each on a player of its own" % step, strokes.size() == step[1], str(strokes.size()))
	playing = _playing(sfx)
	var line: Array[AudioStreamPlayer3D] = []
	line.assign(playing.filter(func(player: AudioStreamPlayer3D) -> bool: return player.bus == ALLY_BUS))
	var rope: Array[AudioStreamPlayer3D] = []
	rope.assign(playing.filter(func(player: AudioStreamPlayer3D) -> bool: return player.bus == &"Bridge"))
	_check("bell: beside them one line of the ally's and one rope, five players in all", playing.size() == 5 and line.size() == 1
			and rope.size() == 1, "%d %d %d" % [playing.size(), line.size(), rope.size()])
	if strokes.size() != 3 or line.size() != 1 or rope.size() != 1:
		_close()
		return
	for stroke: AudioStreamPlayer3D in strokes:
		_check("bell: a stroke comes from the town, (0, 1.6, 24), and plays the bell's clip", stroke.position.is_equal_approx(BELL_PLACE)
				and sfx.clip_of(stroke) == BELL_CLIP and stroke.stream == _sounds.stream_for(BELL_CLIP) and stroke.stream != null,
				"%s %s" % [stroke.position, sfx.clip_of(stroke)])
	_check("bell: the line keeps the ally's place and the rope its rail's", line[0].position.is_equal_approx(ALLY_PLACE)
			and rope[0].position.is_equal_approx(S3_RIGHT_BELOW), "%s %s" % [line[0].position, rope[0].position])
	# R6: nothing lost with distance, and no rear shadow: from the landing (24 m from the bell), mid-span
	# and the far pier's end (54 m), facing any way, a stroke is at its clip's gain; so is the line. The
	# rope beside them loses 0.6 dB a metre along the span, up to 15.
	for z: float in [0.0, -15.0, -30.0]:
		for yaw: float in [0.0, PI / 2.0, PI, -PI / 2.0]:
			sfx.mix_now(_listener(Vector3(0.0, 1.6, z), yaw))
			var as_told: int = 0
			for stroke: AudioStreamPlayer3D in strokes:
				if absf(stroke.volume_db - BELL_GAIN_DB) < TOL and stroke.panning_strength == 1.0:
					as_told += 1
			_check("bell: from z %.0f, turned %.2f, all three strokes are at the clip's gain, and panned in full" % [z, yaw],
					as_told == 3, "%f %f" % [strokes[0].volume_db, strokes[0].panning_strength])
		_check("bell: from z %.0f the line is at its own gain and the rope at its distance" % z,
				absf(line[0].volume_db - LINE_GAIN_DB) < TOL
				and absf(rope[0].volume_db - (ROPE_GAIN_DB - minf(0.6 * absf(z + 17.5), 15.0))) < TOL,
				"%f %f" % [line[0].volume_db, rope[0].volume_db])
	_check("bell: no fault", _audio_faults.total() == 0 and _faults.total() == 0, "%s %s" % [_audio_faults.codes(), _faults.codes()])
	_close()


func _test_a_stroke_with_no_row_or_no_clip() -> void:
	# AD-45: a stroke whose sound is no row is sound.no_row, named as a BELL_STRUCK's. With no clip in the
	# library it plays nothing and reports nothing (a setup problem at start).
	var sfx: SfxAudio = _open()
	var sim: NightSim = _tolling_night([])
	sim.advance()
	var event: NightEvent = NightEvent.make(NightEvent.Kind.BELL_STRUCK)
	event.sound = &"bell_nowhere"
	event.amount = 1.0
	_expect_begin()
	sfx.on_tick(_events([event]), sim)
	_expect_end("bell: a stroke whose sound is no row is sound.no_row", [["ERROR", "sound.no_row: BELL_STRUCK", 1]])
	_check("bell: counted once; nothing plays", _audio_faults.count(&"sound.no_row") == 1 and _audio_faults.total() == 1
			and _playing(sfx).is_empty(), str(_audio_faults.codes()))
	# A chalked tally is not its business: the board draws it, and it has no sound.
	var tally: NightEvent = NightEvent.make(NightEvent.Kind.TALLY_CHALKED)
	tally.amount = 1.0
	sfx.on_tick(_events([tally]), sim)
	_check("bell: a TALLY_CHALKED plays nothing and reports nothing", _playing(sfx).is_empty() and _audio_faults.total() == 1)
	_close()
	sfx = _open(WatchSoundLibrary.new())
	sim = _tolling_night([])
	_feed(sfx, sim, 1)
	_check("bell: with no clip a stroke plays nothing and reports nothing", _playing(sfx).is_empty() and _audio_faults.total() == 0,
			str(_audio_faults.codes()))
	_close()
	# Code review of story 2.8: a stroke whose clip no table gives a gain (no table at all, or one that does not name
	# it) does not ring, and reports nothing: at the library's 0 dB it would ring about 27 dB over its level and over
	# every cry (DW-68). It is a setup problem at start. A rope with no gain sounds as before, at 0 dB.
	var listed: Dictionary = FakeSounds.good_listing()
	var tables: Dictionary = FakeSounds.tables_for(listed, -3.0)
	tables.erase("town")
	tables.erase("bridge")
	var no_table: WatchSoundLibrary = FakeSounds.library(listed, tables)
	tables = FakeSounds.tables_for(listed, -3.0)
	tables["town"] = {"gains_db": {}}
	var not_named: WatchSoundLibrary = FakeSounds.library(listed, tables)
	var without: Array[WatchSoundLibrary] = [no_table, not_named]
	for library: WatchSoundLibrary in without:
		library.discover()
		sfx = _open(library)
		sim = _tolling_night([])
		_feed(sfx, sim, 1)
		_check("bell: a clip with no gain is there and does not ring, with nothing reported", library.clips_of(&"town_bell").size() == 1
				and not library.has_gain(FakeSounds.BELL_CLIP) and _playing(sfx).is_empty() and _audio_faults.total() == 0,
				"%s %s" % [library.clips_of(&"town_bell"), _audio_faults.codes()])
		_close()
	sfx = _open(no_table)
	sim = _night([WarningStart.grappler(3, RIGHT, 0)])
	sim.advance()
	sfx.on_tick(_events([_sounded(1, ROPE)]), sim)
	var strained: Array[AudioStreamPlayer3D] = _playing(sfx)
	_check("bell: a rope with no gain sounds all the same, at 0 dB less its distance (17.5 m: 10.5 dB)", strained.size() == 1
			and absf(strained[0].volume_db + 10.5) < TOL, str(strained[0].volume_db) if strained.size() == 1 else str(strained.size()))
	_close()


func _test_the_deck_sounds_come_from_their_places() -> void:
	# Story 3.0: a hook sounds at its rail, a footfall and a trapdoor's drop from the middle of the deck, each `along` the span.
	var sfx: SfxAudio = _open()
	var sim: NightSim = _sim_with(_def_with(StartState.new(), 6), 1)
	var kinds: Array[NightEvent.Kind] = [NightEvent.Kind.HOOK_LANDED, NightEvent.Kind.DEAD_STEPPED, NightEvent.Kind.TRAPDOOR_DROPPED]
	var sounds: Array[StringName] = [&"hook_lands", &"deck_step", &"trapdoor_drops"]
	var events: Array[NightEvent] = []
	for i: int in 3:
		var event: NightEvent = NightEvent.make(kinds[i])
		event.sound = sounds[i]
		event.section = 3
		event.side = NightTypes.Side.RIGHT
		event.along = 11.0 + i
		events.append(event)
	sfx.on_tick(events, sim)
	var at: Array[Vector3] = []
	for player: AudioStreamPlayer3D in _playing(sfx):
		at.append(player.position)
	_check("deck: three sounds at 11, 12 and 13 m along; the hook alone is at the right rail", at.size() == 3
			and absf(at[0].z + 19.0) < 0.01 and absf(at[1].z + 18.0) < 0.01 and absf(at[2].z + 17.0) < 0.01
			and at[0].x > 2.0 and at[1].x == 0.0 and at[2].x == 0.0, str(at))
	_close()
