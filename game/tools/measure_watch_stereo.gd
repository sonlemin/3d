extends SceneTree
## The game's stereo tool (AD-18; story 2.2 AC 6, D6). It proves by measurement that the one
## AudioEffectStereoEnhance on Master gives mono and the left/right swap:
##
##     godot --headless --path game -s res://tools/measure_watch_stereo.gd
##
## A sound that is hard left (and one that is hard right) is played through the game's own bus
## layout in each stereo mode, set the one way the game sets it (SoundSetup.set_stereo()), and the
## Master output is recorded after the effect:
## - normal: the near channel carries at least NEAR_FAR_MIN_DB more than the far one;
## - swapped: the far channel carries at least that much more than the near one;
## - mono: the two channels are within MONO_MAX_DB.
## The run also fails when the side that should carry the sound is under HEARD_MIN_DB: nothing
## played would otherwise pass as mono.
##
## Two kinds of source: a 1 kHz tone made in code on one channel only, on a plain player on
## Screens; and a real cry clip on a cry player SOURCE_AWAY square to the listener's left or right,
## through CrySlot1 and its own level's bus at its measured gain (left: each level; right: above).
## A clip never plays through another level's bus.
##
## It prints one line per case and `stereo: ok` last, or the failures; exit 0 or 1. tools/ci.sh
## runs it. It takes no switch. Nothing here is heard: what mono and the swap sound like is
## Sonlm's to judge when the settings arrive (story 2.9).
##
## Real time: about 33 s in all (18 cases of 1.6 s of the mix, and the start). The waits are
## counted in frames of the mix, as the loudness tool's are, so a slow or busy machine measures
## the same window.
##
## The order of the cases matters. The effect is the same sum on every sample, so an echo still
## ringing from the last case is swapped or folded like the rest, as long as the next source is on
## the same side. Below is a cave whose echo falls by about 6 dB a second: a source on the other
## side measured straight after it reads that echo on its far channel (measured on 2026-12-02: a
## hard-right cry after below's hard-left one read only 8 dB between the channels, with nothing
## changed). So the one hard-right cry comes before the hard-left ones, which go from the top down
## (SoundConstants.LEVEL_ORDER) and end with below; nothing is measured after the cave.

## AC 6: with nothing changed, the near channel is at least this much over the far one; with the
## swap, the far one over the near one.
const NEAR_FAR_MIN_DB: float = 20.0
## AC 6: in mono the two channels are at most this far apart.
const MONO_MAX_DB: float = 0.5
## D6: a channel that should carry the sound and reads under this was not played.
const HEARD_MIN_DB: float = -60.0
## What silence reads: the floor of channel_db().
const FLOOR_DB: float = -120.0
## How far into a sound the measured second starts, in seconds of the mix (below's echo begins
## 120 ms after the voice).
const LEAD_S: float = 0.3
## D6: each case is measured over this long, inside the clip.
const MEASURE_S: float = 1.0
## The quiet between two cases, in seconds of the mix: it keeps the lines apart. No longer wait is
## needed, given the order of the cases (see above).
const BETWEEN_S: float = 0.3
## The capture's length in seconds: more than one case's lead and measured second.
const CAPTURE_S: float = 4.0
## How many times a wait's own length the clock may run before the wait is given up.
const PATIENCE: float = 4.0
## D6: the tone. One channel silent, the other a sine of this pitch and level, this long.
const TONE_HZ: float = 1000.0
const TONE_AMPLITUDE: float = 0.25
const TONE_S: float = 2.0
const TONE_RATE: int = 44100
## D6: a cry is played this far square to the listener's side, in metres. With the engine's
## attenuation off the distance changes nothing; it only has to be square to the side.
const SOURCE_AWAY: float = 5.0
## Switches of the game's other tool, which mean nothing here: typed before `--` the engine takes
## them and says nothing, so they are named.
const OTHER_SWITCHES: PackedStringArray = ["--write", "--verify", "--slot", "--only"]
const MODES: Array[SoundConstants.Stereo] = [SoundConstants.Stereo.NORMAL, SoundConstants.Stereo.SWAPPED,
		SoundConstants.Stereo.MONO]

var _library: WatchCryLibrary
var _listener: Camera3D
var _tone_player: AudioStreamPlayer
var _cry_player: AudioStreamPlayer3D
var _capture: AudioEffectCapture
## One line per failed case.
var _failures: PackedStringArray = []
## What kept the case being recorded from being measured (the mode not set, the mix standing
## still); empty when it was measured. _judge() puts it on the case's one failure line.
var _trouble: String = ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var switch_lines: PackedStringArray = switch_problems(OS.get_cmdline_user_args(), OS.get_cmdline_args())
	if not switch_lines.is_empty():
		_stop(switch_lines)
		return
	var bus_problems: PackedStringArray = EngineGlobals.apply()
	if not bus_problems.is_empty():
		_stop(bus_problems)
		return
	_library = WatchCryLibrary.new()
	_library.discover()
	if not _library.problems.is_empty():
		_stop(_library.problems)
		return
	_build()
	print("Measuring left and right through the game's buses in %d stereo modes (about %d s)..."
			% [MODES.size(), roundi(6 * MODES.size() * (LEAD_S + MEASURE_S + BETWEEN_S))])
	for left: bool in [true, false]:
		for mode: SoundConstants.Stereo in MODES:
			await _measure_tone(left, mode)
	# The hard-right cry comes before below's: see the note on the order above.
	for mode: SoundConstants.Stereo in MODES:
		await _measure_cry(NightTypes.Level.ABOVE, false, mode)
	for level: NightTypes.Level in SoundConstants.LEVEL_ORDER:
		for mode: SoundConstants.Stereo in MODES:
			await _measure_cry(level, true, mode)
	SoundSetup.set_stereo(SoundConstants.Stereo.NORMAL)
	# DW-63: nothing sounds any more; the audio thread gets its time before the run ends.
	var until_ms: int = Time.get_ticks_msec() + roundi(EngineGlobals.QUIET_BEFORE_QUIT_S * 1000.0)
	while Time.get_ticks_msec() < until_ms:
		await process_frame
	if _failures.is_empty():
		print("stereo: ok")
		quit(0)
		return
	for line: String in _failures:
		printerr("measure_watch_stereo: " + line)
	print("stereo: %d of the cases FAILED" % _failures.size())
	quit(1)


## The listener, the two players, and a capture on Master added after the layout is installed, so
## it sits after Master's stereo effect and records what reaches the ears.
func _build() -> void:
	_listener = Camera3D.new()
	_listener.position = Vector3(0.0, WardenConstants.EYE_HEIGHT, 0.0)
	root.add_child(_listener)
	_listener.current = true
	_tone_player = AudioStreamPlayer.new()
	_tone_player.bus = SoundConstants.SCREENS
	root.add_child(_tone_player)
	_cry_player = AudioStreamPlayer3D.new()
	SoundSetup.configure_cry_player(_cry_player)
	_cry_player.bus = SoundConstants.CRY_SLOTS[0]
	root.add_child(_cry_player)
	_capture = AudioEffectCapture.new()
	_capture.buffer_length = CAPTURE_S
	AudioServer.add_bus_effect(AudioServer.get_bus_index(SoundConstants.MASTER), _capture)


## One case: the tone on the left or the right channel, in `mode`.
func _measure_tone(left: bool, mode: SoundConstants.Stereo) -> void:
	_tone_player.stream = tone(left)
	_tone_player.volume_db = 0.0
	_tone_player.play()
	var db: Vector2 = await _record(mode)
	_tone_player.stop()
	await _judge("a %s-only tone on Screens" % ("left" if left else "right"), left, mode, db)


## One case: `level`'s first clip, hard left or hard right of the listener, in `mode`.
func _measure_cry(level: NightTypes.Level, left: bool, mode: SoundConstants.Stereo) -> void:
	var label: String = "a cry hard %s through %s" % ["left" if left else "right", SoundConstants.LEVEL_BUSES[level]]
	var clips: PackedStringArray = _library.clips_for(level)
	var problem: String = SoundSetup.route_slot(SoundConstants.CRY_SLOTS[0], level)
	if clips.is_empty() or not problem.is_empty():
		_failures.append("%s: %s" % [label, problem if not problem.is_empty() else "no clip"])
		return
	# LEFT is -X; the listener faces -Z, so its left is -X too.
	_cry_player.position = _listener.position + Vector3(-SOURCE_AWAY if left else SOURCE_AWAY, 0.0, 0.0)
	_cry_player.stream = _library.stream_for(clips[0])
	_cry_player.volume_db = _library.gain_db(clips[0])
	_cry_player.play()
	var db: Vector2 = await _record(mode)
	_cry_player.stop()
	await _judge(label, left, mode, db)


## Sets `mode`, lets LEAD_S of the sound go by, and returns the level of each channel over the
## next MEASURE_S. Both floors when the mode could not be set or the mix stood still, with the
## reason in _trouble: the case then fails once, in _judge().
func _record(mode: SoundConstants.Stereo) -> Vector2:
	_trouble = SoundSetup.set_stereo(mode)
	if not _trouble.is_empty():
		return Vector2(FLOOR_DB, FLOOR_DB)
	var rate: float = AudioServer.get_mix_rate()
	_capture.clear_buffer()
	await _frames_arrive(ceili(LEAD_S * rate), rate)
	_capture.clear_buffer()
	var window: int = ceili(MEASURE_S * rate)
	if not await _frames_arrive(window, rate):
		_trouble = "the mix stood still while measuring"
		return Vector2(FLOOR_DB, FLOOR_DB)
	return channel_db(_capture.get_buffer(window))


## Prints the case's line, notes a failure, and waits BETWEEN_S of the mix.
func _judge(label: String, left: bool, mode: SoundConstants.Stereo, db: Vector2) -> void:
	var near_db: float = db.x if left else db.y
	var far_db: float = db.y if left else db.x
	var ok: bool = case_ok(mode, near_db, far_db, _trouble)
	var mode_name: String = (SoundConstants.Stereo.find_key(mode) as String).to_lower()
	var line: String = "%-34s %-8s L %8.2f dB   R %8.2f dB   near - far %+8.2f dB   %s" % [label, mode_name, db.x, db.y,
			near_db - far_db, "pass" if ok else "FAIL"]
	if not _trouble.is_empty():
		line += "   (%s)" % _trouble
	print("  " + line)
	if not ok:
		_failures.append(line)
	var rate: float = AudioServer.get_mix_rate()
	_capture.clear_buffer()
	await _frames_arrive(ceili(BETWEEN_S * rate), rate)


## Waits until the capture holds `count` frames. False when the clock ran PATIENCE times the
## wait's own length first. (The loudness tool's pattern, copied, not shared.)
func _frames_arrive(count: int, rate: float) -> bool:
	var give_up_ms: int = Time.get_ticks_msec() + roundi(1000.0 * PATIENCE * count / rate) + 2000
	while _capture.get_frames_available() < count:
		if Time.get_ticks_msec() > give_up_ms:
			return false
		await process_frame
		OS.delay_msec(5)
	return true


## A problem before anything was played: printed, and the run ends with exit 1.
func _stop(lines: PackedStringArray) -> void:
	for line: String in lines:
		printerr("measure_watch_stereo: " + line)
	print("stereo: not measured")
	quit(1)


# --- The pure parts (tests/watch/test_measure_watch_stereo.gd) --------------------------------------

## The level of each channel of `frames` (x left, y right) in dB of its RMS; FLOOR_DB for silence
## and for no frames.
static func channel_db(frames: PackedVector2Array) -> Vector2:
	if frames.is_empty():
		return Vector2(FLOOR_DB, FLOOR_DB)
	var left: float = 0.0
	var right: float = 0.0
	for frame: Vector2 in frames:
		left += frame.x * frame.x
		right += frame.y * frame.y
	return Vector2(_db(left / frames.size()), _db(right / frames.size()))


static func _db(mean_square: float) -> float:
	return maxf(10.0 * log(mean_square) / log(10.0), FLOOR_DB) if mean_square > 0.0 else FLOOR_DB


## AC 6's judgement for a source on one side: `near_db` is the channel of its own side, `far_db`
## the other. NORMAL: near over far by NEAR_FAR_MIN_DB or more. SWAPPED: far over near by as much.
## MONO: the two within MONO_MAX_DB.
static func passes(mode: SoundConstants.Stereo, near_db: float, far_db: float) -> bool:
	match mode:
		SoundConstants.Stereo.NORMAL:
			return near_db - far_db >= NEAR_FAR_MIN_DB
		SoundConstants.Stereo.SWAPPED:
			return far_db - near_db >= NEAR_FAR_MIN_DB
		_:
			return absf(near_db - far_db) <= MONO_MAX_DB


## A case's whole verdict: it was measured (no `trouble`), the side that should carry the sound
## did (D6: nothing played would otherwise pass as mono), and the channels are as far apart, or as
## close, as AC 6 asks.
static func case_ok(mode: SoundConstants.Stereo, near_db: float, far_db: float, trouble: String = "") -> bool:
	return trouble.is_empty() and carried(mode, near_db, far_db) and passes(mode, near_db, far_db)


## True when a channel reading `db` carried a sound.
static func heard(db: float) -> bool:
	return db >= HEARD_MIN_DB


## True when the side that should carry the sound in `mode` did: the near one, the far one for
## the swap, both for mono.
static func carried(mode: SoundConstants.Stereo, near_db: float, far_db: float) -> bool:
	match mode:
		SoundConstants.Stereo.NORMAL:
			return heard(near_db)
		SoundConstants.Stereo.SWAPPED:
			return heard(far_db)
		_:
			return heard(near_db) and heard(far_db)


## The tool takes no switch: one line per argument after `--`, and per switch of the game's other
## tool found among the engine's own arguments.
static func switch_problems(user_args: PackedStringArray, engine_args: PackedStringArray) -> PackedStringArray:
	var found: PackedStringArray = []
	for arg: String in user_args:
		found.append("'%s': this tool takes no switch" % arg)
	for arg: String in engine_args:
		if OTHER_SWITCHES.has(arg.get_slice("=", 0)):
			found.append("'%s' was ignored by the engine, and this tool takes no switch" % arg)
	return found


## D6: a tone on the left channel only, or on the right only: 16-bit stereo at 44100 Hz, made in
## code so that no file is added.
static func tone(left: bool) -> AudioStreamWAV:
	var wav: AudioStreamWAV = AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = TONE_RATE
	wav.stereo = true
	var count: int = roundi(TONE_S * TONE_RATE)
	var data: PackedByteArray = PackedByteArray()
	data.resize(count * 4)
	for i: int in count:
		var sample: int = roundi(sin(TAU * TONE_HZ * i / TONE_RATE) * TONE_AMPLITUDE * 32767.0)
		data.encode_s16(i * 4 + (0 if left else 2), sample)
	wav.data = data
	return wav
