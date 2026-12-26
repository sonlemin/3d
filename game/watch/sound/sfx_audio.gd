## The placed sounds that are not cries (AD-17, AD-45; story 2.4 D10): a consumer of the night. It
## carries out SOUNDED (story 2.4: the straining rope of a Grappler's and the returner's warning),
## ALLY_CALLED (story 2.6 D12: the ally's line) and BELL_STRUCK (story 2.8 D9: one stroke of the
## town's bell). It decides nothing: the sim says when a sound starts and whose it is, and the sound's
## row says which bus it plays on. It holds no cry slot (the rope is not a cry, FR21), and
## WARNING_ENDED does not stop it: a 1.7 s rope that starts 258 ticks into a 360-tick warning ends with
## it, and a call may be for a warning that has ended.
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
## On ALLY_CALLED the line plays from where the ally stands (SpanGeometry.ally_place(), on the town
## pier's stone beside the landing; Sonlm, 2026-12-16: the voice comes from the town pier and turns with the head). Nobody
## among the dead is looked up: the call may be for a warning that has ended, or for none. The
## voice loses nothing with distance: a sound whose row's bus is one of
## SoundConstants.NO_DISTANCE_LOSS_BUSES (Ally, Town) plays at its clip's gain wherever the warden stands
## and faces, which each player notes when it starts. Its panning narrows near the ally as a rope's
## does, and it has no rear shadow either. The wound's cut (epic 4) must leave a player on the Ally
## bus out (AD-17: the ally's voice is never cut), though it has a place.
##
## On BELL_STRUCK the stroke plays from the town (SpanGeometry.town_bell_place(): one point past the
## landing, the same on every night), on the Town bus, by the same rule as the voice: nothing lost with
## distance (R6), no rear shadow, turned with the head by the engine's panning alone. So a listener who
## stands still on the centre line gets the same signal from a bell ahead and from one behind (measured);
## as the head turns, the one moves to the other ear than the other would (whether a listener can tell
## by that is M2 of story 2.8). A stroke rings for 4 s and the next comes 1.5 s later: up to three players
## at once. A stroke that no table gives a gain does not ring.
##
## It plays a sound's first clip in file-name order; variety among several clips of one sound
## arrives with the real recordings (story 5.9).
##
## The listener is the viewport's current camera, as for CryAudio: the warden's node comes before
## this node among the night's children, so the distance follows the blended place.
class_name SfxAudio
extends Node3D

## The events this node plays a sound for. _start() has an arm for each, which says where it plays.
const CARRIED_OUT: Array[NightEvent.Kind] = [NightEvent.Kind.SOUNDED, NightEvent.Kind.ALLY_CALLED, NightEvent.Kind.BELL_STRUCK,
		NightEvent.Kind.HOOK_LANDED, NightEvent.Kind.DEAD_STEPPED, NightEvent.Kind.TRAPDOOR_DROPPED]

var _sounds: WatchSoundLibrary
var _faults: WatchFaults
var _players: Array[AudioStreamPlayer3D] = []
## Each player's place along the span, as a world z: its sound's `along`, written at every start
## before that sound's first mix.
var _along_z: Dictionary[AudioStreamPlayer3D, float] = {}
## Whether the sound each player last started loses with distance (story 2.6 D12): false for a row
## on one of SoundConstants.NO_DISTANCE_LOSS_BUSES. Written at every start, so a player that played
## the ally's line or a stroke of the bell and then a rope does not keep their rule, nor the other way
## round.
var _loses: Dictionary[AudioStreamPlayer3D, bool] = {}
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


## A consumer of the night (`on_tick(events, sim)`): its three kinds, in the order they came.
func on_tick(events: Array[NightEvent], sim: NightSim) -> void:
	for event: NightEvent in events:
		if CARRIED_OUT.has(event.kind):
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


## Carries out one event of a kind in CARRIED_OUT. A sound that is not a row of the table is
## `sound.no_row` (AD-45); for a SOUNDED, a dead that is not in the night is `sound.unknown_dead`.
## Each is skipped with nothing played. An ALLY_CALLED and a BELL_STRUCK look nobody up: their places
## are the ally's and the town bell's. A sound with no clip plays nothing and reports nothing: it was a
## setup problem at start.
func _start(event: NightEvent, sim: NightSim) -> void:
	if not SoundCues.has(event.sound):
		_faults.report(&"sound.no_row", "%s with the sound '%s', which is not in the sound-and-cue table"
				% [NightEvent.Kind.find_key(event.kind), event.sound])
		return
	var place: Vector3 = Vector3.ZERO
	match event.kind:
		NightEvent.Kind.SOUNDED:
			var dead: DeadState = sim.dead_by_id(event.dead_id)
			if dead == null:
				_faults.report(&"sound.unknown_dead", "SOUNDED for dead %d, who is not in the night" % event.dead_id)
				return
			place = sim.geometry.cry_place(DeadRules.level_of(dead.kind), dead.section, dead.side, dead.pier)
		NightEvent.Kind.ALLY_CALLED:
			place = sim.geometry.ally_place()
		NightEvent.Kind.BELL_STRUCK:
			place = sim.geometry.town_bell_place()
		NightEvent.Kind.HOOK_LANDED:
			place = Vector3(sim.geometry.rail_box(event.section, event.side).get_center().x, 0.0, sim.geometry.world_z(event.along))
		NightEvent.Kind.DEAD_STEPPED, NightEvent.Kind.TRAPDOOR_DROPPED:
			place = Vector3(0.0, 0.0, sim.geometry.world_z(event.along))
	var clips: PackedStringArray = _sounds.clips_of(event.sound)
	if clips.is_empty():
		return
	# A bell that no table gives a gain (sound.no_loudness_table or sound.no_loudness at start; an exported build
	# without the table, DW-68) does not ring: the library's 0 dB for it is about 27 dB over its level and over every
	# cry. AmbienceAudio keeps the wind silent for the same reason. A rope or a line sounds on at 0 dB: it is a sign.
	if event.kind == NightEvent.Kind.BELL_STRUCK and not _sounds.has_gain(clips[0]):
		return
	var player: AudioStreamPlayer3D = _free_player()
	var bus: StringName = SoundCues.row(event.sound)[SoundCues.BUS]
	player.bus = bus
	player.position = place
	_along_z[player] = sim.geometry.world_z(event.along)
	_loses[player] = not SoundConstants.NO_DISTANCE_LOSS_BUSES.has(bus)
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
## (its play() starts it over: a player plays one sound at a time, `max_polyphony` 1). A night has at
## most six sounds here at once (SoundConstants.SFX_PLAYER_COUNT), so only events fed by hand reach
## that.
func _free_player() -> AudioStreamPlayer3D:
	var oldest: AudioStreamPlayer3D = _players[0]
	for player: AudioStreamPlayer3D in _players:
		if not player.playing:
			return player
		if _starts[player] < _starts[oldest]:
			oldest = player
	return oldest


## Writes one player's mix for the last listener: its clip's gain plus the distance loss for the
## metres between the listener and the sound along the span (none for a sound that loses nothing
## with distance: the ally's line and the town bell, whose volume is their clip's gain and nothing
## else), and its panning strength, full at SoundConstants.CRY_NEAR_FADE of flat distance and beyond
## and falling to none at the point straight over or under the sound. The facing is not read: there is
## no rear shadow here.
func _write_mix(player: AudioStreamPlayer3D) -> void:
	var loss_db: float = CryMix.distance_db(absf(_listener.origin.z - _along_z[player])) if _loses[player] else 0.0
	player.volume_db = _gains[player] + loss_db
	player.panning_strength = SoundConstants.CRY_PLAYER_PANNING_STRENGTH * CryMix.near_amount(player.position - _listener.origin)
