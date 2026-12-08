## The placed sounds that are not cries (AD-17, AD-45; story 2.4 D10): a consumer of the night. In
## story 2.4 it carries out SOUNDED: the straining rope of a Grappler's and the returner's warning.
## It decides nothing: the sim says when a sound starts and whose it is, and the sound's row says
## which bus it plays on. It holds no cry slot (the rope is not a cry, FR21), and WARNING_ENDED
## does not stop it: a 1.7 s rope that starts 258 ticks into a 360-tick warning ends with it.
##
## SoundConstants.SFX_PLAYER_COUNT players, each set up as every cry player is
## (SoundSetup.configure_cry_player()): a fresh AudioStreamPlayer3D has the engine's own distance
## loss and distance filter on, which would stack on the game's rule (AD-6). With that setup the
## engine only pans.
##
## On SOUNDED a free player is given the row's bus, put at the dead's own place
## (SpanGeometry.cry_place(): the same point its whisper or its tune came from) with that place
## along the span noted, mixed once, and played. Each drawn frame every playing player is mixed
## again as the warden walks: its volume is the clip's gain plus the distance loss
## (CryMix.distance_db(), the one rule, counted along the span as a cry's is: R2), and its panning
## is narrowed near the point straight over or under it (CryMix.near_amount()), so a rope right
## under the warden does not jump from ear to ear. No rear shadow: "behind is duller" is a rule of
## cries, the Bridge bus has no shelf, and AD-17 gives this node only the wound's cut (epic 4).
##
## It plays a sound's first clip in file-name order; variety among several clips of one sound
## arrives with the real recordings (story 5.9).
##
## The listener is the viewport's current camera, as for CryAudio: the warden's node comes before
## this node among the night's children, so the distance follows the blended place.
class_name SfxAudio
extends Node3D

var _sounds: WatchSoundLibrary
var _faults: WatchFaults
var _players: Array[AudioStreamPlayer3D] = []
## Each player's place along the span, as a world z: its sound's `along`, written at every
## SOUNDED before that sound's first mix.
var _along_z: Dictionary[AudioStreamPlayer3D, float] = {}
## The clip each player last started, and its measured gain.
var _clips: Dictionary[AudioStreamPlayer3D, String] = {}
var _gains: Dictionary[AudioStreamPlayer3D, float] = {}
## A count that grows with every clip started: the order the players started in.
var _starts: Dictionary[AudioStreamPlayer3D, int] = {}
var _started: int = 0
## The last listener mix_now() was given: at the origin facing -Z before any.
var _listener: Transform3D = Transform3D.IDENTITY


## Called by the night screen before it is in the tree: the session's library of the sounds that
## are not cries, and the night's faults. Builds the players.
func setup(sounds: WatchSoundLibrary, faults: WatchFaults) -> void:
	_sounds = sounds
	_faults = faults
	for i: int in SoundConstants.SFX_PLAYER_COUNT:
		var player: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
		player.name = "Sfx_%d" % (i + 1)
		SoundSetup.configure_cry_player(player)
		add_child(player)
		_players.append(player)


## A consumer of the night (`on_tick(events, sim)`): its one kind, in the order they came.
func on_tick(events: Array[NightEvent], sim: NightSim) -> void:
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.SOUNDED:
			_start(event, sim)


## Each drawn frame: the engine's own listener is the viewport's current camera. With none (a
## headless test) nothing is mixed here, and the test calls mix_now() itself.
func _process(_delta: float) -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		mix_now(camera.global_transform)


## Mixes every playing player for `listener`, and keeps it as the last listener known.
func mix_now(listener: Transform3D) -> void:
	_listener = listener
	for player: AudioStreamPlayer3D in _players:
		if player.playing:
			_write_mix(player)


## The players, in the order they were built. For tests.
func players() -> Array[AudioStreamPlayer3D]:
	return _players.duplicate()


## The path of the clip `player` last started; empty when it never played. For tests.
func clip_of(player: AudioStreamPlayer3D) -> String:
	return _clips.get(player, "")


## Carries out one SOUNDED. A sound that is not a row of the table is `sound.no_row` (AD-45); a
## dead that is not in the night `sound.unknown_dead`. Each is skipped with nothing played. A sound
## with no clip plays nothing and reports nothing: it was a setup problem at start.
func _start(event: NightEvent, sim: NightSim) -> void:
	if not SoundCues.has(event.sound):
		_faults.report(&"sound.no_row", "SOUNDED with the sound '%s', which is not in the sound-and-cue table" % event.sound)
		return
	var dead: DeadState = sim.dead_by_id(event.dead_id)
	if dead == null:
		_faults.report(&"sound.unknown_dead", "SOUNDED for dead %d, who is not in the night" % event.dead_id)
		return
	var clips: PackedStringArray = _sounds.clips_of(event.sound)
	if clips.is_empty():
		return
	var player: AudioStreamPlayer3D = _free_player()
	player.bus = SoundCues.row(event.sound)[SoundCues.BUS]
	player.position = sim.geometry.cry_place(DeadRules.level_of(dead.kind), dead.section, dead.side, dead.pier)
	_along_z[player] = sim.geometry.world_z(event.along)
	player.stream = _sounds.stream_for(clips[0])
	_clips[player] = clips[0]
	_gains[player] = _sounds.gain_db(clips[0])
	_started += 1
	_starts[player] = _started
	# Mixed before it plays, so a player never starts a clip at the last sound's distance: with the
	# viewport's camera when there is one, else the last listener known.
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		_listener = camera.global_transform
	_write_mix(player)
	player.play()


## A player to start a clip on: one that is not playing; if all are, the one that started first
## (its play() starts it over: a player plays one sound at a time, `max_polyphony` 1). Four cry
## slots mean at most four ropes at once, so only events fed by hand reach that.
func _free_player() -> AudioStreamPlayer3D:
	var oldest: AudioStreamPlayer3D = _players[0]
	for player: AudioStreamPlayer3D in _players:
		if not player.playing:
			return player
		if _starts[player] < _starts[oldest]:
			oldest = player
	return oldest


## Writes one player's mix for the last listener: its clip's gain plus the distance loss for the
## metres between the listener and the sound along the span, and its panning strength, full at
## SoundConstants.CRY_NEAR_FADE of flat distance and beyond and falling to none at the point
## straight over or under the sound. The facing is not read: there is no rear shadow here.
func _write_mix(player: AudioStreamPlayer3D) -> void:
	player.volume_db = _gains[player] + CryMix.distance_db(absf(_listener.origin.z - _along_z[player]))
	player.panning_strength = SoundConstants.CRY_PLAYER_PANNING_STRENGTH * CryMix.near_amount(player.position - _listener.origin)
