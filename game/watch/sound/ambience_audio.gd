## The bed under a night (AD-17, AD-45; story 2.5 D9; FR26): the wind, looped, from the night's
## first tick until the night screen is freed. A consumer of the night. It decides nothing: the sim
## says the night started, the sound's row says which bus it plays on, the library gives the clip
## and the gain the loudness tool measured for it. It reads no camera and has no per-frame work.
##
## One plain AudioStreamPlayer, `Bed`: the wind has no place on the span (AD-17 gives it "by pan"),
## and a placed player would play the same clip 3 dB quieter than the tool measured it (D12). So it
## is set up by SoundSetup.configure_unplaced_player(), as the tool's own plain player is. The gain
## goes on the player's volume, never on the Ambience bus (a bus value has one owner, AD-51).
##
## The loop is the clip's own (its import setting, D10): nothing sets one here, the stream is one
## shared resource. No rule stops the bed in this story: it ends when the night is freed (the
## silence before the sixth toll is story 5.2's; the wound's pan and filter epic 4's).
class_name AmbienceAudio
extends Node

## The bed's sound, a row of content/sound_cues.gd (AD-45). A test ties it to its row and to the
## Ambience bus.
const BED: StringName = &"wind"

var _sounds: WatchSoundLibrary
var _bed: AudioStreamPlayer
## Set by keep_silent(): this night plays no bed.
var _silent: bool = false


## Called by the night screen before it is in the tree: the session's library of the sounds that
## are not cries. Builds the player.
func setup(sounds: WatchSoundLibrary) -> void:
	_sounds = sounds
	_bed = AudioStreamPlayer.new()
	_bed.name = "Bed"
	SoundSetup.configure_unplaced_player(_bed)
	_bed.bus = SoundCues.row(BED)[SoundCues.BUS]
	add_child(_bed)


## A consumer of the night (`on_tick(events, sim)`): the bed starts when the night does.
func on_tick(events: Array[NightEvent], _sim: NightSim) -> void:
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.NIGHT_STARTED:
			_start()


## This night plays no bed (story 2.5 D13): the debug tools call it for the listening setups that
## were heard without one, before the night runs. A bed already playing stops.
func keep_silent() -> void:
	_silent = true
	_bed.stop()


## The bed's player. For tests.
func player() -> AudioStreamPlayer:
	return _bed


## Starts the bed: the first clip of BED at its measured gain. A bed that is playing is not started
## over. A sound with no clip plays nothing and reports nothing: it was a setup problem at start.
## So does a clip no table gives a gain (sound.no_loudness_table or sound.no_loudness at start; an
## exported build without the table, DW-68): the library's gain for it is 0 dB, about 29 dB over
## the wind's level and over every cry, so no bed plays (code review of story 2.5).
func _start() -> void:
	if _silent or _bed.playing:
		return
	var clips: PackedStringArray = _sounds.clips_of(BED)
	if clips.is_empty() or not _sounds.has_gain(clips[0]):
		return
	_bed.stream = _sounds.stream_for(clips[0])
	_bed.volume_db = _sounds.gain_db(clips[0])
	_bed.play()
