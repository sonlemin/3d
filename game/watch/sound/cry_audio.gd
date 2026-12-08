## The cries' audio node (AD-5, AD-6, AD-32, AD-45; story 2.2 D13): a consumer of the night. It
## carries out CRY_STARTED and WARNING_ENDED and decides nothing but which clip of a sound plays
## (R1). The sim says when a cry starts and in which slot; CryMix says how it is mixed.
##
## Which clips a cry can play comes from its event's sound, not from its level (story 2.4 D9): the
## level below has two voices. A row that is a level's cry plays a clip of that level from the cry
## library; any other row (the tune of the one who keeps coming back) plays a clip of that sound
## from WatchSoundLibrary, at that library's gain. Everything else is the same for both: the slot
## is sent to the dead's level bus (Below for the tune), and CryMix mixes the tune as any cry
## (AD-17 names the tune beside the cries).
##
## Two players per cry slot, eight in all, each set up as every cry player is and playing on its
## slot's bus: so a second cry of the same warning (the Diver's second shriek, a nest's seventh sob
## starting on the tick its sixth ends) does not cut the first. Two players and not
## `max_polyphony`: each clip has its own measured gain, and a player has one volume_db.
##
## On CRY_STARTED the slot's send is switched to the cry's level bus, a free player of the slot is
## put at the dead's place (SpanGeometry.cry_place()), the slot's place along the span is noted
## (SpanGeometry.cry_along(), story 2.3 D3: the distance loss is counted to it, and for a nest it
## is not the player's own z), the slot is mixed once, and the clip plays.
## Each drawn frame every sounding slot is mixed again as the warden turns and walks: the slot's
## shelf and low-pass, and each playing player's volume and panning strength (CryMix narrows the
## panning near the point straight over or under a cry). The volume carries the clip's gain, the
## distance loss and the rear shadow's dip; it goes on the player, never on a bus volume. On
## WARNING_ENDED both players of the slot stop.
##
## The listener is the viewport's current camera, the engine's own. In a night that is the
## warden's camera, which the warden's node moves to its TickBlend's value each drawn frame, before
## this node's _process() (the warden's node comes first among the night's children): so the
## distance loss follows the blended place with no step between ticks (story 2.3 D5).
##
## The node sits at the night scene's origin, unturned, so a player's position is a world place.
## When the night is freed the players go with it; EngineGlobals.apply() at the next night build
## puts every slot's send and filters back to rest (AD-51), so nothing is put back here.
class_name CryAudio
extends Node3D

## A slot can play two clips at once (story 2.2 AC 4).
const PLAYERS_PER_SLOT: int = 2
## The slot's two effects, in the order SoundConstants.SLOT_EFFECTS lists them.
const SHELF_EFFECT: int = 0
const LOW_PASS_EFFECT: int = 1
## AD-17: the warden's wounds. Empty until epic 4.
const NO_WOUNDS: Array[NightTypes.Side] = []

var _cries: WatchCryLibrary
var _sounds: WatchSoundLibrary
var _faults: WatchFaults
## The clip choice's own generator, seeded from the night's seed (a consumer never rolls the sim's).
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
## The players of each slot, slot 1 first.
var _players: Array[Array] = []
## Each slot's place along the span, as a world z, slot 1 first (story 2.3 D3): its cry's
## cry_along(), written at every CRY_STARTED before that cry's first mix. Both players of a slot
## belong to one warning, so one value per slot is enough. 0.0 until a slot's first cry.
var _along_z: Array[float] = []
## The clip each player last started, and its measured gain.
var _clips: Dictionary[AudioStreamPlayer3D, String] = {}
var _gains: Dictionary[AudioStreamPlayer3D, float] = {}
## A count that grows with every clip started: the order the players started in.
var _starts: Dictionary[AudioStreamPlayer3D, int] = {}
var _started: int = 0
## The clip last played of each sound (a row's id): the next one of that sound is another. For the
## three level cries a sound is its level, as it was keyed before story 2.4.
var _last_clip: Dictionary[StringName, String] = {}
## Levels pinned to their first clip by the debug tools (pin_first_clip()).
var _pinned: Dictionary[NightTypes.Level, bool] = {}
## The last listener mix_now() was given: at the origin facing -Z before any.
var _listener: Transform3D = Transform3D.IDENTITY


## Called by the night screen before it is in the tree: the session's cry library and its library
## of the other sounds (the tune), the night's seed and the night's faults. Builds the eight players.
func setup(cries: WatchCryLibrary, sounds: WatchSoundLibrary, night_seed: int, faults: WatchFaults) -> void:
	_cries = cries
	_sounds = sounds
	_faults = faults
	_rng.seed = night_seed
	for slot_bus: StringName in SoundConstants.CRY_SLOTS:
		var of_slot: Array[AudioStreamPlayer3D] = []
		for i: int in PLAYERS_PER_SLOT:
			var player: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
			player.name = "%s_%d" % [slot_bus, i + 1]
			SoundSetup.configure_cry_player(player)
			player.bus = slot_bus
			add_child(player)
			of_slot.append(player)
		_players.append(of_slot)
		_along_z.append(0.0)


## A consumer of the night (`on_tick(events, sim)`): its two kinds, in the order they came.
func on_tick(events: Array[NightEvent], sim: NightSim) -> void:
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.CRY_STARTED:
			_start(event, sim)
		elif event.kind == NightEvent.Kind.WARNING_ENDED:
			_end(event)


## Each drawn frame: the engine's own listener is the viewport's current camera. With none (a
## headless test) nothing is mixed here, and the test calls mix_now() itself.
func _process(_delta: float) -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		mix_now(camera.global_transform)


## Mixes every sounding slot for `listener` (its place and its facing, -Z of its basis), and keeps
## it as the last listener known.
func mix_now(listener: Transform3D) -> void:
	_listener = listener
	for slot: int in range(1, _players.size() + 1):
		_mix_slot(slot)


## For the debug tools (`--show=cry_turn`, story 2.2 D15; `--show=cry_distance`, story 2.3 D7):
## `level`'s own cry plays its first clip, in file-name order, every time. R1 holds everywhere else
## (the tune is not a level's cry, and no pin reaches it).
func pin_first_clip(level: NightTypes.Level) -> void:
	_pinned[level] = true


## The players of `slot` (1 to 4); none for any other number. For tests.
func players_of(slot: int) -> Array[AudioStreamPlayer3D]:
	var out: Array[AudioStreamPlayer3D] = []
	if slot >= 1 and slot <= _players.size():
		out.assign(_players[slot - 1])
	return out


## The path of the clip `player` last started; empty when it never played. For tests.
func clip_of(player: AudioStreamPlayer3D) -> String:
	return _clips.get(player, "")


## Carries out one CRY_STARTED. A slot outside 1 to 4 is `sound.unknown_slot`; a dead that is not
## in the sim `sound.unknown_dead`; a sound that is not a row of the table `sound.no_row` (AD-45);
## a slot the routing refuses `sound.bad_slot`. Each is skipped with nothing played.
func _start(event: NightEvent, sim: NightSim) -> void:
	if event.slot < 1 or event.slot > _players.size():
		_faults.report(&"sound.unknown_slot", "CRY_STARTED in slot %d (1 to %d)" % [event.slot, _players.size()])
		return
	var dead: DeadState = sim.dead_by_id(event.dead_id)
	if dead == null:
		_faults.report(&"sound.unknown_dead", "CRY_STARTED for dead %d, who is not in the night" % event.dead_id)
		return
	if not SoundCues.has(event.sound):
		_faults.report(&"sound.no_row", "CRY_STARTED with the sound '%s', which is not in the sound-and-cue table" % event.sound)
		return
	var level: NightTypes.Level = DeadRules.level_of(dead.kind)
	var problem: String = SoundSetup.route_slot(SoundConstants.CRY_SLOTS[event.slot - 1], level)
	if not problem.is_empty():
		_faults.report(&"sound.bad_slot", problem)
		return
	var of_level: bool = SoundCues.is_level_cry(event.sound)
	var clip: String = _choose(event.sound, level)
	if clip.is_empty():
		# A sound with no clip was a setup problem at start; nothing can play.
		return
	var player: AudioStreamPlayer3D = _free_player(event.slot)
	player.position = sim.geometry.cry_place(level, dead.section, dead.side, dead.pier)
	_along_z[event.slot - 1] = sim.geometry.world_z(sim.geometry.cry_along(level, dead.section, dead.pier))
	player.stream = _cries.stream_for(clip) if of_level else _sounds.stream_for(clip)
	_clips[player] = clip
	_gains[player] = _cries.gain_db(clip) if of_level else _sounds.gain_db(clip)
	_started += 1
	_starts[player] = _started
	# Mixed before it plays, so a slot never starts a clip on the last cry's shelf or distance: with
	# the viewport's camera when there is one, else the last listener known.
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera != null:
		_listener = camera.global_transform
	_write_mix(event.slot, player.position, [player])
	player.play()


## Carries out one WARNING_ENDED: both players of its slot stop. (A cut, with its fade, is story
## 2.10's.)
func _end(event: NightEvent) -> void:
	if event.slot < 1 or event.slot > _players.size():
		_faults.report(&"sound.unknown_slot", "WARNING_ENDED in slot %d (1 to %d)" % [event.slot, _players.size()])
		return
	for player: AudioStreamPlayer3D in players_of(event.slot):
		player.stop()


## Which clip of `sound` plays, for one of the dead at `level` (R1): never the same clip twice
## running of one sound. A level's cry chooses among its level's clips in the cry library, any
## other sound among its own in the sound library (story 2.4 D9). A sound with one clip repeats
## it; one with none gives an empty path; a pinned level's cry gives its first. The generator is
## drawn once for a choice among several clips and not at all otherwise.
func _choose(sound: StringName, level: NightTypes.Level) -> String:
	var of_level: bool = SoundCues.is_level_cry(sound)
	var clips: PackedStringArray = _cries.clips_for(level) if of_level else _sounds.clips_of(sound)
	if clips.is_empty():
		return ""
	var clip: String = clips[0]
	if not (of_level and _pinned.has(level)) and clips.size() > 1:
		var others: PackedStringArray = []
		for one: String in clips:
			if one != _last_clip.get(sound, ""):
				others.append(one)
		clip = others[_rng.randi_range(0, others.size() - 1)]
	_last_clip[sound] = clip
	return clip


## A player of `slot` to start a clip on: one that is not playing; if both are, the one that
## started first, stopped (it cannot happen with 4.3 s clips 3.7 s apart, so it is no fault).
func _free_player(slot: int) -> AudioStreamPlayer3D:
	var oldest: AudioStreamPlayer3D = null
	for player: AudioStreamPlayer3D in players_of(slot):
		if not player.playing:
			return player
		if oldest == null or _starts.get(player, 0) < _starts.get(oldest, 0):
			oldest = player
	oldest.stop()
	return oldest


## Mixes `slot` when one of its players sounds: the slot's filters from where its cry is (both
## players of a slot are at one place, the same dead's), each playing player's volume from its
## own clip's gain.
func _mix_slot(slot: int) -> void:
	var sounding: Array[AudioStreamPlayer3D] = []
	for player: AudioStreamPlayer3D in players_of(slot):
		if player.playing:
			sounding.append(player)
	if not sounding.is_empty():
		_write_mix(slot, sounding[0].position, sounding)


## Writes CryMix's answer for a cry at `source`, counted along the span to the slot's own place
## (_along_z): each of `players`' volume (its own clip's gain, the distance loss, the shadow's dip)
## and panning strength, then, once, `slot`'s shelf and low-pass (the same for both players: they
## are at one place). `players` is never empty: the one starting, or those sounding. Each filter
## is written only when the effect in its place is that kind of filter: a slot whose bus or
## effects are not there, or are not in SoundConstants.SLOT_EFFECTS' order (the game's layout is
## not installed, or is broken: a setup problem at start), is left alone, so a shelf's gain never
## lands on a low-pass.
func _write_mix(slot: int, source: Vector3, players: Array[AudioStreamPlayer3D]) -> void:
	var facing: Vector3 = -_listener.basis.z
	var mix: CryMix.Mix = null
	for player: AudioStreamPlayer3D in players:
		mix = CryMix.mix(_listener.origin, facing, source, _along_z[slot - 1], _gains.get(player, 0.0), NO_WOUNDS)
		player.volume_db = mix.gain_db
		player.panning_strength = mix.pan_strength
	var bus: int = AudioServer.get_bus_index(SoundConstants.CRY_SLOTS[slot - 1])
	if bus < 0 or AudioServer.get_bus_effect_count(bus) <= LOW_PASS_EFFECT:
		return
	var shelf: AudioEffectHighShelfFilter = AudioServer.get_bus_effect(bus, SHELF_EFFECT) as AudioEffectHighShelfFilter
	var low_pass: AudioEffectLowPassFilter = AudioServer.get_bus_effect(bus, LOW_PASS_EFFECT) as AudioEffectLowPassFilter
	if shelf != null:
		shelf.gain = mix.shelf_gain
	if low_pass != null:
		low_pass.cutoff_hz = mix.low_pass_hz
