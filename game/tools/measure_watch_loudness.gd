extends SceneTree
## The game's loudness tool (AD-39; story 2.1 AC 4; story 2.4 D12). It measures how loud every cry
## clip of the game, and every clip of its other sounds, comes out through the game's own buses,
## and writes the gain that evens them out:
##
##     godot --headless --path game -s res://tools/measure_watch_loudness.gd              (measure only)
##     godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write   (save the tables)
##     godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --verify  (check them)
##
## Each cry clip is played from straight ahead at 0 m (story 2.1 D3), before the rear shadow: through
## CrySlot1 with its shelf and low-pass at rest, into its own level's bus, on a player set up as
## every cry player is (SoundSetup.configure_cry_player(), route_slot()). The Master output is
## recorded for the clip's length and MEASURE_TAIL_S more and measured as ITU-R BS.1770 integrated
## loudness (K-weighted, gated, both ears summed, LUFS).
##
## The other sounds (WatchSoundLibrary: the tune, the straining rope, the wind, the ally's lines, the
## town bell) are played as the game plays them: a sound whose row's bus is a level's bus goes through
## CrySlot1 into that bus, as a cry does (the tune, through Below); any other straight through its
## row's bus (the rope through Bridge, the town bell through Town), on the same placed player. A sound
## with no place (story 2.5 D12: its bus is one of SoundConstants.UNPLACED_BUSES, today the wind on
## Ambience) is played on a second, plain player, set up as the game's own is
## (SoundSetup.configure_unplaced_player()): the same clip reads 3 dB louder there than on the placed
## player straight ahead.
##
## A looped clip (the wind) never ends by itself. It is recorded for one loop and AMBIENCE_WINDOW_S
## more and then stopped. Its loudness is read over the first loop exactly; its loudest stretch by
## sliding a window of AMBIENCE_WINDOW_S over the loop in steps of a second, across the seam.
##
## The town bell's clip is one stroke, and its gain and its level are the stroke's (story 2.8 D10). A
## toll is louder than one stroke: each rings for 4 s and the next comes 1.5 s later. So the tool lays
## the stroke it recorded over itself, as often and as far apart as the longest toll of the one night
## rings (toll_frames(); no second recording is needed: Town holds no effect and Master's is at rest,
## so strokes only add), and reads the toll's loudest AMBIENCE_WINDOW_S as it reads the wind's.
##
## A sound that is meant to lie under the cries, and that ends (the town bell), is read with the gain it was
## played at taken off again, and the gain added to the number (lufs_at_gain()): played that far down, it
## would lose the end of its ring to the meter's own gate.
##
## The order matters. The capture is on Master, and a clip measured after a Below clip has the
## cave's echo in its window. So the sounds that are not on a level's bus are measured first,
## before any cry (the rope, the wind, the ally's lines and the town bell: all dry); then the cries (above, inside, below); then the
## sounds on a level's bus, which follow the below cries as those follow one another (story 2.1
## measured that this moves no number).
##
## --write saves SoundConstants.LOUDNESS_TABLE_PATH: one gain per cry clip (story 2.1 D4), the gain
## that brings it to the mean of all the cries' measurements: the target. The other sounds do not
## move that target. It also saves each other folder's `loudness.json`: the gain that brings each
## of its clips to the target plus its sound's SoundConstants.SOUND_LEVEL_LU.
## --verify plays every clip at its gain and fails (exit 1) if the loudest and the quietest cry are
## more than VERIFY_SPREAD_LU apart (D5; GDD Technical Metrics, the 1 LU rule), or if they are with
## the other sounds counted in, each less its SOUND_LEVEL_LU. Since story 2.5 it also fails if the
## loudest stretch of a sound on the Ambience bus is less than SoundConstants.ambience_floor_lu()
## (23 LU) under the quietest cry (GDD Game Mechanics 1: ambience 6 dB under the quietest a cry can
## be), and since story 2.8 if the loudest stretch of the town bell's longest toll is. Each is judged
## by itself: the wind and a toll at once are louder than either. tools/ci.sh runs --verify. Run
## --write, then --verify, after changing a clip, a slot or level effect, or a sound setting.
##
## For a trial: `-- --slot=4` measures through CrySlot4 instead, and `-- --only=<text>` measures
## only the clips whose path holds <text>. Neither goes with --write or --verify.
##
## Real time: about 8 s per clip, and 26 s for the 20 s wind. The waits are counted in frames of the
## mix, not on the clock, so a slow or busy machine measures the same window.
##
## The game's own tool: it preloads nothing of the ear test's. The LUFS code is a copy of
## tools/measure_loudness.gd's, and a test checks the two give the same number.

## The quiet before each clip, in seconds of the mix, for the last clip's echo to fall away.
## Above's and inside's are gone by then. Below is a cave: measured on 2026-11-29, its echo is
## still 17.7 to 26.9 dB under the clip after 2.5 s, falling by about 6 dB a second. That changes
## no number: three below clips measured alone, after no other clip, read the same to 0.01 LU as
## in the full run, where each follows another below clip.
const SETTLE_S: float = 2.5
## How much is recorded after the clip's own length, so the room's tail is measured with it.
const MEASURE_TAIL_S: float = 1.0
## D5: the loudest and the quietest clip, each at its gain, may be this far apart at most.
const VERIFY_SPREAD_LU: float = 1.0
## Story 2.5 D12: a looped clip is recorded for its one loop and this much more, and its loudest
## stretch is the loudest window of this length: 3 s, the length loudness meters call "short-term".
const AMBIENCE_WINDOW_S: float = 3.0
## Story 2.5 D12: the window of AMBIENCE_WINDOW_S slides over the loop in steps of this.
const AMBIENCE_STEP_S: float = 1.0
## The capture holds the longest recording of the run and this much more (capture_seconds()).
const CAPTURE_SPARE_S: float = 1.0
## After a clip is stopped, this much of the mix goes by before the next one. (Before the run
## ends it waits EngineGlobals.QUIET_BEFORE_QUIT_S of real time: _leave().)
const RELEASE_S: float = 0.1
## How many times a wait's own length the clock may run before the wait is given up.
const PATIENCE: float = 4.0
const UNPLAYABLE: String = "a gain is above the cry player's ceiling of %.0f dB, or is not a number; it would be capped in silence"
const ABOUT: String = "One gain per cry clip of the game, written by tools/measure_watch_loudness.gd -- --write. gains_db: the gain in dB that brings each clip to target_lufs, played straight ahead through a cry slot and its own level's bus. measured_lufs: its loudness there at 0 dB gain."
## The `about` of a table of sounds that are not cries (story 2.4 D12).
const SOUND_ABOUT: String = "One gain per clip of this folder, written by tools/measure_watch_loudness.gd -- --write. target_lufs: the game's cries' target. gains_db: the gain in dB that brings each clip to target_lufs plus its sound's level (SoundConstants.SOUND_LEVEL_LU), played straight ahead as the game plays it. measured_lufs: its loudness there at 0 dB gain."
## The `about` of a table of sounds that have no place (story 2.5 D12; code review of story 2.5):
## they are measured on the plain player, where the same clip reads about 3 dB louder than on a
## placed one straight ahead, so the table must not say "straight ahead".
const UNPLACED_ABOUT: String = "One gain per clip of this folder, written by tools/measure_watch_loudness.gd -- --write. target_lufs: the game's cries' target. gains_db: the gain in dB that brings each clip to target_lufs plus its sound's level (SoundConstants.SOUND_LEVEL_LU), played with no place on a plain player, as the game plays it (a placed player straight ahead reads the same clip about 3 dB quieter). measured_lufs: its loudness there at 0 dB gain, over one loop for a clip that loops."
## The libraries' problems that a fresh --write puts right: they do not stop it.
const TABLE_CODES: PackedStringArray = ["sound.no_loudness_table", "sound.no_loudness", "sound.stale_loudness"]
## The tool's switches, by name. They go after `--`; before it the engine takes them and says nothing.
const SWITCHES: PackedStringArray = ["--write", "--verify", "--slot", "--only"]
## A cry in the measuring order: it has no sound id of the other library's.
const A_CRY: StringName = &""
## A route's parts (route_for()): the player's bus; the level whose room bus that bus is sent into,
## or -1 when it is not a cry slot; whether the sound has a place (the placed player) or none (the
## plain one).
const ROUTE_BUS: int = 0
const ROUTE_LEVEL: int = 1
const ROUTE_PLACED: int = 2

var _library: WatchCryLibrary
var _sounds: WatchSoundLibrary
var _player: AudioStreamPlayer3D
## Story 2.5 D12: the player of the sounds with no place, set up as AmbienceAudio's is.
var _plain: AudioStreamPlayer
var _capture: AudioEffectCapture
## The loudest window of the last recording, in LUFS, when it was a looped clip's; NAN otherwise.
var _last_loudest: float = NAN
## The last recording itself, as read off Master (story 2.8 D10: a toll is made of its one stroke).
var _last_frames: PackedVector2Array = PackedVector2Array()


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var misplaced_switches: PackedStringArray = misplaced(OS.get_cmdline_args())
	if not misplaced_switches.is_empty():
		_fail(misplaced_switches)
		return
	var options: Dictionary = options_from(OS.get_cmdline_user_args())
	if not (options["problem"] as String).is_empty():
		_fail([options["problem"]])
		return
	var verify: bool = options["verify"]
	var bus_problems: PackedStringArray = EngineGlobals.apply()
	if not bus_problems.is_empty():
		_fail(bus_problems)
		return
	_library = WatchCryLibrary.new()
	_library.discover()
	_sounds = WatchSoundLibrary.new()
	_sounds.discover()
	var stopping: PackedStringArray = blocking(_library.problems + _sounds.problems, not verify)
	if not stopping.is_empty():
		_fail(stopping)
		return
	# clip path -> its sound, for the clips that are not cries.
	var sound_of: Dictionary[String, StringName] = {}
	for sound: StringName in _sounds.sounds():
		for clip_path: String in _sounds.clips_of(sound):
			sound_of[clip_path] = sound
	var no_level: PackedStringArray = unlevelled(_sounds.sounds())
	if not no_level.is_empty():
		_fail(["no SoundConstants.SOUND_LEVEL_LU for %s: how loud it is against a cry is not decided" % ", ".join(no_level)])
		return
	var plan: Array[Array] = []
	for entry: Array in measuring_order(_library.all_clips(), sound_of):
		if (options["only"] as String).is_empty() or (entry[0] as String).contains(options["only"]):
			plan.append(entry)
	if plan.is_empty():
		_fail(["no clip to measure under %s" % SoundConstants.SOUND_ROOT])
		return
	if verify:
		# A gain above the player's ceiling plays capped, and could still land inside the spread.
		var table_gains: Dictionary = {}
		for entry: Array in plan:
			table_gains[entry[0]] = _gain_of(entry[0], entry[1])
		if not gains_playable(table_gains):
			_fail([UNPLAYABLE % SoundConstants.CRY_PLAYER_MAX_DB])
			return
	var recordings: PackedFloat64Array = []
	var seconds: float = 0.0
	for entry: Array in plan:
		var stream: AudioStream = _stream_of(entry[0], entry[1])
		var loop: String = loop_problem(stream)
		if not loop.is_empty():
			_fail(["%s: %s; only a forward loop over the whole clip can be measured" % [entry[0], loop]])
			return
		recordings.append(recording_seconds(stream.get_length(), is_looped(stream)))
		seconds += SETTLE_S + recordings[-1]
	_build(capture_seconds(recordings))
	print("%s %d clips through %s (about %d s)..." % ["Verifying" if verify else "Measuring", plan.size(),
			options["slot"], roundi(seconds)])
	var measured: Dictionary = {}
	var sounds_measured: Dictionary = {}
	# clip path -> [what the floor under the cries is judged on, in words; its loudest AMBIENCE_WINDOW_S
	# in LUFS]: a looped clip on the Ambience bus, and the town bell's longest toll (story 2.8 D10).
	var floor_judged: Dictionary[String, Array] = {}
	for entry: Array in plan:
		var clip_path: String = entry[0]
		var sound: StringName = entry[1]
		var gain: float = _gain_of(clip_path, sound) if verify else 0.0
		var route: Array = [options["slot"], _library.level_of(clip_path), true] if sound == A_CRY else route_for(sound, options["slot"])
		var stream: AudioStream = _stream_of(clip_path, sound)
		var lufs: float = await _measure(stream, route, gain)
		if is_finite(lufs) and is_far_down(sound, is_looped(stream)):
			lufs = lufs_at_gain(_last_frames, stream.get_length(), AudioServer.get_mix_rate(), gain)
		# NAN: it could not be measured whole. -INF: it recorded as silence, and would make the
		# target and every gain infinite.
		if not is_finite(lufs):
			_fail(["%s was not measured%s" % [clip_path, "" if is_nan(lufs) else " (it recorded as silence)"]])
			return
		if sound == A_CRY:
			measured[clip_path] = lufs
		else:
			sounds_measured[clip_path] = lufs
		print("  %-44s %-7s %7.2f LUFS%s" % [clip_path.trim_prefix(SoundConstants.CRY_ROOT + "/").trim_prefix(SoundConstants.SOUND_ROOT + "/"),
				NightTypes.level_id(_library.level_of(clip_path)) if sound == A_CRY else sound, lufs,
				("  (gain %+.1f dB)" % gain) if verify else ""])
		if sound != A_CRY and is_ambience(sound):
			if not is_finite(_last_loudest):
				_fail(["%s is on the %s bus and does not loop: its loudest %.0f s cannot be read" % [clip_path,
						SoundConstants.AMBIENCE, AMBIENCE_WINDOW_S]])
				return
			floor_judged[clip_path] = ["Ambience: the loudest %.0f s of %s" % [AMBIENCE_WINDOW_S, clip_path.get_file()], _last_loudest]
			print("  %-44s its loudest %.0f s: %7.2f LUFS (%+.2f LU against its whole loop)" % ["", AMBIENCE_WINDOW_S,
					_last_loudest, _last_loudest - lufs])
		var toll: PackedVector2Array = longest_toll(SoundCues.row(sound), _last_frames, AudioServer.get_mix_rate())
		if not toll.is_empty():
			var strokes: int = NightDefs.one_night().tolled_waves
			var toll_loudest: float = toll_loudest_lufs(toll, AudioServer.get_mix_rate())
			floor_judged[clip_path] = ["The toll: the loudest %.0f s of %d strokes of %s" % [AMBIENCE_WINDOW_S, strokes,
					clip_path.get_file()], toll_loudest]
			print("  %-44s a toll of %d strokes, its loudest %.0f s: %7.2f LUFS (%+.2f LU against one stroke)" % ["", strokes,
					AMBIENCE_WINDOW_S, toll_loudest, toll_loudest - lufs])
	var values: PackedFloat64Array = PackedFloat64Array(measured.values())
	print("spread: %.2f LU" % spread_lu(values))
	var levels: Dictionary = {}
	for clip_path: String in sounds_measured:
		levels[clip_path] = SoundConstants.SOUND_LEVEL_LU[sound_of[clip_path]]
	if verify:
		var ok: bool = verify_ok(values)
		print("The loudest and the quietest clip are %.2f LU apart at their gains (limit %.1f): %s"
				% [spread_lu(values), VERIFY_SPREAD_LU, "OK" if ok else "FAIL"])
		var together: PackedFloat64Array = levelled(values, sounds_measured, levels)
		var all_ok: bool = verify_ok(together)
		print("With the other sounds (%d clips, each less its level against a cry): %.2f LU apart (limit %.1f): %s"
				% [sounds_measured.size(), spread_lu(together), VERIFY_SPREAD_LU, "OK" if all_ok else "FAIL"])
		# Story 2.5 D12: the floor under the cries. The quietest cry at its gain, less the loudest
		# stretch of each ambience clip at its gain, and (story 2.8 D10) of the town bell's longest
		# toll. The tune is a cry here (Sonlm, code review of story 2.5): floor_cries().
		var floor_holds: bool = true
		var cries_for_floor: PackedFloat64Array = floor_cries(values, sounds_measured, sound_of)
		for clip_path: String in floor_judged:
			var margin: float = ambience_margin_lu(cries_for_floor, floor_judged[clip_path][1])
			var clip_ok: bool = ambience_ok(margin)
			floor_holds = floor_holds and clip_ok
			print("%s are %.2f LU under the quietest cry (at least %.1f): %s"
					% [floor_judged[clip_path][0], margin, SoundConstants.ambience_floor_lu(), "OK" if clip_ok else "FAIL"])
		await _leave(0 if ok and all_ok and floor_holds else 1)
		return
	if measured.is_empty():
		# A trial that measured no cry (--only): there is no target to bring a sound to.
		await _leave(0)
		return
	# clip path -> the path of its folder's table, for the clips that are not cries.
	var table_of: Dictionary = {}
	for clip_path: String in sounds_measured:
		table_of[clip_path] = _sounds.table_path_of(WatchSoundLibrary.folder_of(SoundCues.row(sound_of[clip_path])[SoundCues.CLIPS]))
	# clip path -> the `about` its folder's table gets.
	var abouts: Dictionary = {}
	for clip_path: String in sounds_measured:
		abouts[clip_path] = about_for(sound_of[clip_path])
	var tables: Dictionary[String, Dictionary] = tables_for(measured, sounds_measured, levels, table_of, abouts)
	var table: Dictionary = tables[SoundConstants.LOUDNESS_TABLE_PATH]
	var gains: Array = (table["gains_db"] as Dictionary).values()
	print("Target (the mean of all) %.1f LUFS; gains from %+.1f to %+.1f dB." % [table["target_lufs"], gains.min(), gains.max()])
	for table_path: String in tables:
		var table_gains: Dictionary = tables[table_path]["gains_db"]
		if table_path != SoundConstants.LOUDNESS_TABLE_PATH:
			for clip_path: String in table_gains:
				print("  %-44s gain %+.1f dB" % [clip_path.trim_prefix(SoundConstants.SOUND_ROOT + "/"), table_gains[clip_path]])
		if not gains_playable(table_gains):
			_fail([UNPLAYABLE % SoundConstants.CRY_PLAYER_MAX_DB])
			return
	if options["write"]:
		for table_path: String in tables:
			var file: FileAccess = FileAccess.open(table_path, FileAccess.WRITE)
			if file == null:
				_fail(["could not write %s" % table_path])
				return
			file.store_string(JSON.stringify(tables[table_path], "\t", true) + "\n")
			file.close()
			print("Wrote %s" % table_path)
	await _leave(0)


## The stream of `clip_path`: a cry's from the cry library, any other sound's from its own.
func _stream_of(clip_path: String, sound: StringName) -> AudioStream:
	return _library.stream_for(clip_path) if sound == A_CRY else _sounds.stream_for(clip_path)


## The gain `clip_path` has in its table: a cry's from the cry library, any other sound's from its own.
func _gain_of(clip_path: String, sound: StringName) -> float:
	return _library.gain_db(clip_path) if sound == A_CRY else _sounds.gain_db(clip_path)


## The listener, one cry player straight ahead of it, one plain player for the sounds with no
## place (story 2.5 D12), and a capture on Master `capture_s` seconds long, added after the layout is
## installed and so after Master's own stereo effect (AD-18), which at rest changes nothing
## (measured: every clip within 0.05 LU with it and without).
func _build(capture_s: float) -> void:
	var listener: Camera3D = Camera3D.new()
	listener.position = Vector3(0.0, WardenConstants.EYE_HEIGHT, 0.0)
	root.add_child(listener)
	listener.current = true
	_player = AudioStreamPlayer3D.new()
	SoundSetup.configure_cry_player(_player)
	_player.position = listener.position + Vector3(0.0, 0.0, -SoundConstants.AUDITION_AHEAD)
	root.add_child(_player)
	_plain = AudioStreamPlayer.new()
	SoundSetup.configure_unplaced_player(_plain)
	root.add_child(_plain)
	_capture = AudioEffectCapture.new()
	# The length is set before the effect joins the bus: the buffer is made then.
	_capture.buffer_length = capture_s
	AudioServer.add_bus_effect(0, _capture)


## Plays `stream` at `gain_db` through `route` (a cry's slot and level on the placed player, or
## route_for() of another sound) and returns its loudness in LUFS, or NAN when it could not be
## measured whole. A looped clip is recorded for one loop and AMBIENCE_WINDOW_S more, its loudness
## is its first loop's, and `_last_loudest` gets its loudest window; any other clip is recorded for
## its length and MEASURE_TAIL_S, and `_last_loudest` is NAN. `_last_frames` gets the recording either
## way. Whatever was played is stopped.
func _measure(stream: AudioStream, route: Array, gain_db: float) -> float:
	var rate: float = AudioServer.get_mix_rate()
	var looped: bool = is_looped(stream)
	_last_loudest = NAN
	_player.stop()
	_plain.stop()
	if route[ROUTE_PLACED]:
		_player.bus = route[ROUTE_BUS]
		if route[ROUTE_LEVEL] >= 0:
			var problem: String = SoundSetup.route_slot(route[ROUTE_BUS], route[ROUTE_LEVEL])
			if not problem.is_empty():
				printerr("measure_watch_loudness: " + problem)
				return NAN
		_player.stream = stream
		_player.volume_db = gain_db
	else:
		_plain.bus = route[ROUTE_BUS]
		_plain.stream = stream
		_plain.volume_db = gain_db
	_capture.clear_buffer()
	if not await _frames_arrive(ceili(SETTLE_S * rate), rate):
		printerr("measure_watch_loudness: the mix stood still while waiting for quiet")
		return NAN
	_capture.clear_buffer()
	if route[ROUTE_PLACED]:
		_player.play()
	else:
		_plain.play()
	var window: int = window_frames(stream.get_length(), rate, recording_tail_s(looped))
	await _frames_arrive(window, rate)
	var frames: PackedVector2Array = _capture.get_buffer(mini(window, _capture.get_frames_available()))
	_last_frames = frames
	_player.stop()
	_plain.stop()
	_capture.clear_buffer()
	await _frames_arrive(ceili(RELEASE_S * rate), rate)
	var lufs: float = loop_lufs(frames, stream.get_length(), rate) if looped else measured_lufs(frames, stream.get_length(), rate)
	if is_nan(lufs):
		printerr("measure_watch_loudness: only %d of %d frames were recorded for %s" % [frames.size(), window, stream.resource_path])
	elif looped:
		_last_loudest = loudest_window_lufs(frames, stream.get_length(), rate)
	return lufs


## Waits until the capture holds `count` frames. False when the clock ran PATIENCE times the
## wait's own length first.
func _frames_arrive(count: int, rate: float) -> bool:
	var give_up_ms: int = Time.get_ticks_msec() + roundi(1000.0 * PATIENCE * count / rate) + 2000
	while _capture.get_frames_available() < count:
		if Time.get_ticks_msec() > give_up_ms:
			return false
		await process_frame
		OS.delay_msec(5)
	return true


## Ends a run that played sound (DW-63; the rule for every tool since story 2.2): the audio thread
## lets go of a stopped stream on its own clock, so the run waits EngineGlobals.QUIET_BEFORE_QUIT_S
## of real time after the last stop before it quits. 0.1 s of the mix, as it was until the code
## review of story 2.2, is the shortest wait the trial never saw leak (50 ms leaked in 9 of 20).
func _leave(code: int) -> void:
	var until_ms: int = Time.get_ticks_msec() + roundi(EngineGlobals.QUIET_BEFORE_QUIT_S * 1000.0)
	while Time.get_ticks_msec() < until_ms:
		await process_frame
	quit(code)


## A run that failed, before or after anything was played: it leaves the same way.
func _fail(lines: PackedStringArray) -> void:
	for line: String in lines:
		printerr("measure_watch_loudness: " + line)
	_leave(1)


# --- The pure parts (tests/watch/test_measure_watch_loudness.gd) -------------------------------------

## The switches after `--`: {write, verify, slot, only, problem}. `problem` is empty when they
## make sense together.
static func options_from(args: PackedStringArray) -> Dictionary:
	var options: Dictionary = {"write": false, "verify": false, "slot": SoundConstants.CRY_SLOTS[0], "only": "", "problem": ""}
	for arg: String in args:
		if arg == "--write":
			options["write"] = true
		elif arg == "--verify":
			options["verify"] = true
		elif arg.begins_with("--slot="):
			var number: String = arg.trim_prefix("--slot=")
			if number.is_valid_int() and int(number) >= 1 and int(number) <= SoundConstants.CRY_SLOTS.size():
				options["slot"] = SoundConstants.CRY_SLOTS[int(number) - 1]
			else:
				options["problem"] = "'%s': the cry slots are 1 to %d" % [arg, SoundConstants.CRY_SLOTS.size()]
		elif arg.begins_with("--only=") and arg != "--only=":
			options["only"] = arg.trim_prefix("--only=")
		else:
			options["problem"] = "'%s' is not a switch (--write, --verify, --slot=<1 to 4>, --only=<text>)" % arg
	if options["write"] and options["verify"]:
		options["problem"] = "--write and --verify are two runs: --write first, then --verify"
	elif (options["write"] or options["verify"]) and (options["slot"] != SoundConstants.CRY_SLOTS[0]
			or not (options["only"] as String).is_empty()):
		options["problem"] = "--write and --verify measure every clip through %s; --slot and --only are for trials" \
				% SoundConstants.CRY_SLOTS[0]
	return options


## One line per switch of the tool found among the engine's own arguments (those before `--`). Pure.
static func misplaced(engine_args: PackedStringArray) -> PackedStringArray:
	var found: PackedStringArray = []
	for arg: String in engine_args:
		if SWITCHES.has(arg.get_slice("=", 0)):
			found.append("'%s' was ignored by the engine: the tool's switches go after `--`" % arg)
	return found


## The libraries' problems that stop a run (the cries' and, since story 2.4, the other sounds',
## handed in together). --verify stops on any. A run that measures afresh
## (--write, or no switch) is not stopped by what is wrong with the table it replaces.
static func blocking(problems: PackedStringArray, measuring_afresh: bool) -> PackedStringArray:
	var stopping: PackedStringArray = []
	for problem: String in problems:
		if not (measuring_afresh and TABLE_CODES.has(problem.get_slice(":", 0))):
			stopping.append(problem)
	return stopping


## Story 2.4 D12: the level whose room bus `sound`'s row plays through (a NightTypes.Level), or -1
## when its bus is not a level's (or it has no row).
static func bus_level(sound: StringName) -> int:
	var row: Array = SoundCues.row(sound)
	if row.is_empty():
		return -1
	for level: NightTypes.Level in SoundConstants.LEVEL_BUSES:
		if SoundConstants.LEVEL_BUSES[level] == row[SoundCues.BUS]:
			return level
	return -1


## Story 2.4 D12, story 2.5 D12: how a sound that is not a level's cry is played for its
## measurement, as the game plays it: [the player's bus, the level that bus is sent into or -1, true
## for the placed player and false for the plain one]. A sound on a level's bus goes through the cry
## slot `slot` into that bus, as a cry does (the tune: through Below); any other straight through
## its row's bus (the rope: Bridge). A sound whose bus is one of SoundConstants.UNPLACED_BUSES has no
## place and takes the plain player (the wind: Ambience).
static func route_for(sound: StringName, slot: StringName) -> Array:
	var level: int = bus_level(sound)
	if level >= 0:
		return [slot, level, true]
	var bus: StringName = SoundCues.row(sound)[SoundCues.BUS]
	return [bus, -1, not SoundConstants.UNPLACED_BUSES.has(bus)]


## Code review of story 2.5: what the table of `sound`'s folder says of itself: UNPLACED_ABOUT for a
## sound with no place (route_for()'s third part is false: it is measured on the plain player),
## SOUND_ABOUT for any other.
static func about_for(sound: StringName) -> String:
	return SOUND_ABOUT if route_for(sound, SoundConstants.CRY_SLOTS[0])[2] else UNPLACED_ABOUT


## Story 2.5 D12: true when `sound`'s row plays on the Ambience bus: the sounds the floor under the
## cries is judged for. False for a sound with no row.
static func is_ambience(sound: StringName) -> bool:
	var row: Array = SoundCues.row(sound)
	return not row.is_empty() and row[SoundCues.BUS] == SoundConstants.AMBIENCE


## Story 2.5 D12: true when `stream` loops by its import setting: it never ends by itself.
static func is_looped(stream: AudioStream) -> bool:
	return stream is AudioStreamWAV and (stream as AudioStreamWAV).loop_mode != AudioStreamWAV.LOOP_DISABLED


## Code review of story 2.5: what is wrong with `stream`'s loop; empty for a clip that does not
## loop, and for one that loops forward from frame 0 to its last frame. That is the one loop
## loop_lufs() and loudest_window_lufs() can read: they take the first clip length of a recording
## for one loop and what follows it for the seam. A ping-pong or backward loop, or a loop over a
## part of the clip, would be read at the wrong place: the run stops on it.
static func loop_problem(stream: AudioStream) -> String:
	if not is_looped(stream):
		return ""
	var wav: AudioStreamWAV = stream as AudioStreamWAV
	if wav.loop_mode != AudioStreamWAV.LOOP_FORWARD:
		return "its loop is not a forward one (loop mode %d)" % wav.loop_mode
	var last: int = roundi(wav.get_length() * wav.mix_rate) - 1
	if wav.loop_begin != 0 or wav.loop_end < last:
		return "its loop is frames %d to %d of 0 to %d, not the whole clip" % [wav.loop_begin, wav.loop_end, last]
	return ""


## Story 2.5 D12: how much is recorded after a clip's own length: MEASURE_TAIL_S for a clip that
## ends (the room's tail), AMBIENCE_WINDOW_S for a looped one (so the window can slide across the seam).
static func recording_tail_s(looped: bool) -> float:
	return AMBIENCE_WINDOW_S if looped else MEASURE_TAIL_S


## Story 2.5 D12: how long one clip's recording is, in seconds.
static func recording_seconds(clip_s: float, looped: bool) -> float:
	return clip_s + recording_tail_s(looped)


## Story 2.5 D12: the capture's length for a run whose recordings are `recordings` seconds long: the
## longest of them and CAPTURE_SPARE_S more. A capture shorter than a recording can never hold it,
## and that clip is then not measured (the run stops).
static func capture_seconds(recordings: PackedFloat64Array) -> float:
	var longest: float = 0.0
	for seconds: float in recordings:
		longest = maxf(longest, seconds)
	return longest + CAPTURE_SPARE_S


## Story 2.5 D12: the loudness of a looped clip `clip_s` long, in LUFS, read over its first loop
## exactly: the first `clip_s` of `frames`. NAN when `frames` are not the whole recording (one loop
## and AMBIENCE_WINDOW_S more), -INF when the loop is silence.
static func loop_lufs(frames: PackedVector2Array, clip_s: float, rate: float) -> float:
	if not window_complete(frames.size(), clip_s, rate, AMBIENCE_WINDOW_S):
		return NAN
	return k_weighted_lufs(frames.slice(0, roundi(clip_s * rate)), rate)


## Story 2.5 D12: the loudest window of a looped clip, in LUFS: a window of AMBIENCE_WINDOW_S slid
## over the recording in steps of AMBIENCE_STEP_S, from the loop's start to its last step, so the
## last windows lie across the seam (the recording holds AMBIENCE_WINDOW_S of the second loop). NAN
## when `frames` are not the whole recording.
static func loudest_window_lufs(frames: PackedVector2Array, clip_s: float, rate: float) -> float:
	if not window_complete(frames.size(), clip_s, rate, AMBIENCE_WINDOW_S):
		return NAN
	var size: int = roundi(AMBIENCE_WINDOW_S * rate)
	var loudest: float = -INF
	var start_s: float = 0.0
	while start_s < clip_s:
		var from: int = roundi(start_s * rate)
		loudest = maxf(loudest, k_weighted_lufs(frames.slice(from, from + size), rate))
		start_s += AMBIENCE_STEP_S
	return loudest


## Story 2.8 D10: a toll of `strokes` strokes, `gap_s` seconds apart, made of the recording of one
## (`stroke`, at `rate` frames a second): the stroke laid over itself, added where strokes ring into
## one another, and as long as its last stroke's recording lasts. Empty with no stroke or no recording.
static func toll_frames(stroke: PackedVector2Array, strokes: int, gap_s: float, rate: float) -> PackedVector2Array:
	var toll: PackedVector2Array = PackedVector2Array()
	if strokes < 1 or stroke.is_empty():
		return toll
	var gap: int = roundi(gap_s * rate)
	toll.resize((strokes - 1) * gap + stroke.size())
	for i: int in strokes:
		for k: int in stroke.size():
			toll[i * gap + k] += stroke[k]
	return toll


## Story 2.8 D10: what the floor under the cries is judged on for the sound of `row`, of which `stroke`
## is the recording: for the town bell the longest toll of the one night, as many strokes as it has
## tolled waves, WaveConstants.TOLL_GAP_S apart. Empty for any other sound. The sound's id decides, not
## its bus: the town's windows will sound through Town too (story 3.6), and are no toll.
static func longest_toll(row: Array, stroke: PackedVector2Array, rate: float) -> PackedVector2Array:
	if row.is_empty() or row[SoundCues.SOUND] != WaveRules.TOLL_SOUND:
		return PackedVector2Array()
	return toll_frames(stroke, NightDefs.one_night().tolled_waves, WaveConstants.TOLL_GAP_S, rate)


## Story 2.8 D10: the loudest AMBIENCE_WINDOW_S of a toll, in LUFS, found as a looped clip's is
## (loudest_window_lufs(), which wants the length without its AMBIENCE_WINDOW_S of tail). The length
## handed on is half a frame short, so that rounding never asks for a frame the toll does not have.
## NAN for a toll no longer than the window: no window lies in it, and the floor must fail, not pass.
static func toll_loudest_lufs(toll: PackedVector2Array, rate: float) -> float:
	var length_s: float = (toll.size() - 0.5) / rate - AMBIENCE_WINDOW_S
	return loudest_window_lufs(toll, length_s, rate) if length_s > 0.0 else NAN


## Story 2.5 D12: how far under the quietest cry an ambience clip's loudest stretch sits, in LU:
## the least of `cry_values` (the cries' loudness, each at its gain: floor_cries()) less
## `loudest_lufs`.
static func ambience_margin_lu(cry_values: PackedFloat64Array, loudest_lufs: float) -> float:
	var quietest: float = INF
	for value: float in cry_values:
		quietest = minf(quietest, value)
	return quietest - loudest_lufs


## The cries the floor is judged against (Sonlm, code review of story 2.5, 2026-12-11): the level
## cries' loudness (`cry_values`, each at its gain) and that of every other clip whose sound plays in
## a cry slot, on a level's bus: the tune, the returner's cry, which counts for the four-cry limit
## too. Each as loud as it plays (`sounds_measured`: clip path -> LUFS at its gain), not less its
## level: the floor is under the quietest a cry is. `sound_of` is clip path -> sound id.
static func floor_cries(cry_values: PackedFloat64Array, sounds_measured: Dictionary, sound_of: Dictionary) -> PackedFloat64Array:
	var values: PackedFloat64Array = cry_values.duplicate()
	for key: Variant in sounds_measured:
		if bus_level(sound_of[key]) >= 0:
			values.append(sounds_measured[key] as float)
	return values


## Story 2.5 D12 (AC 6): --verify's judgement of the floor: the margin is at least
## SoundConstants.ambience_floor_lu() (23). A margin that is not a number fails.
static func ambience_ok(margin_lu: float) -> bool:
	return margin_lu >= SoundConstants.ambience_floor_lu()


## Story 2.4 D12: every clip in the order it is measured, each [clip path, its sound id, or A_CRY
## for a cry]. `sound_of` is clip path -> sound id for the clips that are not cries. First the
## sounds that are not on a level's bus (dry: nothing may follow the cave's echo into their
## window), then the cries as the library lists them (the below ones last), then the sounds on a
## level's bus.
static func measuring_order(cry_clips: PackedStringArray, sound_of: Dictionary) -> Array[Array]:
	var order: Array[Array] = []
	for clip_path: String in sound_of:
		if bus_level(sound_of[clip_path]) < 0:
			order.append([clip_path, sound_of[clip_path]])
	for clip_path: String in cry_clips:
		order.append([clip_path, A_CRY])
	for clip_path: String in sound_of:
		if bus_level(sound_of[clip_path]) >= 0:
			order.append([clip_path, sound_of[clip_path]])
	return order


## Story 2.4 D11: the sounds among `sounds` with no SoundConstants.SOUND_LEVEL_LU: how loud each is
## against a cry has not been decided, so it cannot be measured to anything.
static func unlevelled(sounds: Array[StringName]) -> PackedStringArray:
	var missing: PackedStringArray = []
	for sound: StringName in sounds:
		if not SoundConstants.SOUND_LEVEL_LU.has(sound):
			missing.append(sound)
	return missing


## Story 2.4 D12: the gain of a clip that is not a cry: what brings it to the cries' target plus its
## sound's level, rounded to 0.1 dB.
static func sound_gain(target_lufs: float, level_lu: float, measured: float) -> float:
	return snappedf(target_lufs + level_lu - measured, 0.1)


## Story 2.4 D12: every table --write saves, by its path: the cries' own (table_for() of the cries'
## measurements and of nothing else: the other sounds do not move the target or any cry's gain),
## and one per folder of sounds that are not cries. `cry_measured` and `sounds_measured` are clip
## path -> LUFS at 0 dB, `levels` clip path -> its sound's level in LU, and `table_of` clip path ->
## the path of its folder's table, for the clips that are not cries. Each of those tables holds the
## cries' target and, per clip, the gain that brings it to that target plus its level. `abouts` is
## clip path -> the text its table says of itself (about_for() of its sound); SOUND_ABOUT for a
## clip it does not name.
static func tables_for(cry_measured: Dictionary, sounds_measured: Dictionary, levels: Dictionary,
		table_of: Dictionary, abouts: Dictionary = {}) -> Dictionary[String, Dictionary]:
	var tables: Dictionary[String, Dictionary] = {SoundConstants.LOUDNESS_TABLE_PATH: table_for(cry_measured)}
	var target: float = target_for(cry_measured)
	for key: Variant in sounds_measured:
		var table_path: String = table_of[key]
		if not tables.has(table_path):
			tables[table_path] = {"about": abouts.get(key, SOUND_ABOUT), "target_lufs": snappedf(target, 0.1), "gains_db": {},
					"measured_lufs": {}}
		tables[table_path]["gains_db"][key] = sound_gain(target, levels[key] as float, sounds_measured[key] as float)
		tables[table_path]["measured_lufs"][key] = snappedf(sounds_measured[key] as float, 0.1)
	return tables


## Story 2.4 D12: the values --verify's second judgement is made over: the cries' loudness, then
## each other clip's loudness less its sound's level (`levels`: clip path -> LU), so a sound meant
## to sit 3 LU under a cry counts as a cry when it does.
static func levelled(cry_values: PackedFloat64Array, sounds_measured: Dictionary, levels: Dictionary) -> PackedFloat64Array:
	var values: PackedFloat64Array = cry_values.duplicate()
	for key: Variant in sounds_measured:
		values.append((sounds_measured[key] as float) - (levels[key] as float))
	return values


## D4: the target is the mean of all measurements (0 when there is none).
static func target_for(measured: Dictionary) -> float:
	var total: float = 0.0
	for key: Variant in measured:
		total += measured[key] as float
	return total / measured.size() if not measured.is_empty() else 0.0


## D4: each clip's gain is target - measured, rounded to 0.1 dB (the ear test's method).
static func gains_for(measured: Dictionary) -> Dictionary:
	var target: float = target_for(measured)
	var gains: Dictionary = {}
	for key: Variant in measured:
		gains[key] = snappedf(target - (measured[key] as float), 0.1)
	return gains


## D4: what --write saves.
static func table_for(measured: Dictionary) -> Dictionary:
	var rounded: Dictionary = {}
	for key: Variant in measured:
		rounded[key] = snappedf(measured[key] as float, 0.1)
	return {
		"about": ABOUT,
		"target_lufs": snappedf(target_for(measured), 0.1),
		"gains_db": gains_for(measured),
		"measured_lufs": rounded,
	}


## The loudest value less the quietest, in LU; 0 for fewer than two.
static func spread_lu(values: PackedFloat64Array) -> float:
	if values.is_empty():
		return 0.0
	var low: float = values[0]
	var high: float = values[0]
	for value: float in values:
		low = minf(low, value)
		high = maxf(high, value)
	return high - low


## D5: --verify's judgement. A spread of exactly VERIFY_SPREAD_LU passes; nothing measured fails.
static func verify_ok(values: PackedFloat64Array) -> bool:
	return not values.is_empty() and spread_lu(values) <= VERIFY_SPREAD_LU


## True when every gain can be played: each is a finite number, and none is above
## CRY_PLAYER_MAX_DB, where the player's volume_db is capped. A gain of exactly the ceiling plays.
static func gains_playable(gains: Dictionary) -> bool:
	for key: Variant in gains:
		var gain: float = gains[key]
		if not is_finite(gain) or gain > SoundConstants.CRY_PLAYER_MAX_DB:
			return false
	return true


## How many frames one measurement holds: the clip and `tail_s` after it (MEASURE_TAIL_S for a clip
## that ends; AMBIENCE_WINDOW_S for a looped one, story 2.5).
static func window_frames(clip_s: float, rate: float, tail_s: float = MEASURE_TAIL_S) -> int:
	return ceili((clip_s + tail_s) * rate)


## True when `frames_read` frames are a whole measurement of a clip `clip_s` long. A short read
## (the mix fell behind and the wait was given up, or the capture was too short to hold it) would
## measure a different stretch than the other clips', so it is no measurement.
static func window_complete(frames_read: int, clip_s: float, rate: float, tail_s: float = MEASURE_TAIL_S) -> bool:
	return frames_read >= window_frames(clip_s, rate, tail_s)


## The loudness of `frames`, recorded for a clip `clip_s` long, in LUFS: NAN when they are not a
## whole measurement, -INF when they are silence. The one way a recording becomes a number, so the
## frame-count check cannot be left out of a run.
static func measured_lufs(frames: PackedVector2Array, clip_s: float, rate: float) -> float:
	if not window_complete(frames.size(), clip_s, rate):
		return NAN
	return k_weighted_lufs(frames, rate)


## Pure: whether a recording of `sound` is read with its gain taken off (lufs_at_gain()): a sound that is
## meant to lie under the cries (its SOUND_LEVEL_LU under 0) and that ends. Today the town bell alone. A cry,
## and a sound as loud as one, is read as it was recorded: the two ways differ by up to 0.1 LU there, by the
## room's echo after the clip. A looped clip is as loud all along: loop_lufs() reads it.
static func is_far_down(sound: StringName, looped: bool) -> bool:
	return sound != A_CRY and not looped and SoundConstants.SOUND_LEVEL_LU[sound] < 0.0


## Pure: measured_lufs() of a recording played at `gain_db`, read with that gain taken off again, and the
## gain added to the number (story 2.8). k_weighted_lufs() leaves out every block under -70 LUFS, a gate
## made for silence. The town bell is played 27.5 dB down, where the end of a stroke's own ring is under
## it: read as recorded, a stroke comes out 2.3 LU louder (measured 2026-12-22) than the reading at 0 dB
## that its gain was made from, and --verify would fail a bell that is right. `frames` is left as it is.
static func lufs_at_gain(frames: PackedVector2Array, clip_s: float, rate: float, gain_db: float) -> float:
	var at_rest: PackedVector2Array = frames.duplicate()
	var gain_off: float = db_to_linear(-gain_db)
	for i: int in at_rest.size():
		at_rest[i] *= gain_off
	return measured_lufs(at_rest, clip_s, rate) + gain_db


## ITU-R BS.1770 integrated loudness of a stereo buffer: K-weighted, both channels summed,
## over 400 ms blocks (75% overlap) gated at -70 LUFS and then 10 LU below the ungated level,
## so the gaps in a cry don't pull its loudness down. Buffers under 400 ms count as one block.
static func k_weighted_lufs(frames: PackedVector2Array, rate: float) -> float:
	if frames.is_empty():
		return -INF
	var shelf: PackedFloat64Array = _shelf_coeffs(rate)
	var high_pass: PackedFloat64Array = _high_pass_coeffs(rate)
	var power: PackedFloat64Array = PackedFloat64Array()  # K-weighted power per frame, channels summed
	power.resize(frames.size())
	for channel: int in 2:
		var stage1: Array[float] = [0.0, 0.0, 0.0, 0.0]  # Array, not Packed: updated in place
		var stage2: Array[float] = [0.0, 0.0, 0.0, 0.0]
		for i: int in frames.size():
			var x: float = frames[i].x if channel == 0 else frames[i].y
			var z: float = _biquad(high_pass, stage2, _biquad(shelf, stage1, x))
			power[i] += z * z
	var block: int = mini(int(0.4 * rate), frames.size())
	var step: int = maxi(1, block / 4)
	var prefix: PackedFloat64Array = PackedFloat64Array()
	prefix.resize(frames.size() + 1)
	for i: int in frames.size():
		prefix[i + 1] = prefix[i] + power[i]
	var blocks: PackedFloat64Array = PackedFloat64Array()
	for start: int in range(0, frames.size() - block + 1, step):
		blocks.append((prefix[start + block] - prefix[start]) / block)
	var gated: float = _mean_above(blocks, _lufs_to_power(-70.0))
	if gated <= 0.0:
		return -INF
	return _power_to_lufs(_mean_above(blocks, gated * _lufs_to_power(-10.0 + 0.691) / _lufs_to_power(0.691)))


static func _mean_above(blocks: PackedFloat64Array, threshold: float) -> float:
	var total: float = 0.0
	var count: int = 0
	for b: float in blocks:
		if b > threshold:
			total += b
			count += 1
	return total / count if count > 0 else 0.0


static func _lufs_to_power(lufs: float) -> float:
	return pow(10.0, (lufs + 0.691) / 10.0)


static func _power_to_lufs(power: float) -> float:
	return -0.691 + 10.0 * log(power + 1e-20) / log(10.0)


## Stage 1: the head's high shelf, +4 dB above ~1.7 kHz. Returns [b0, b1, b2, a1, a2].
static func _shelf_coeffs(rate: float) -> PackedFloat64Array:
	var f0: float = 1681.974450955533
	var gain_db: float = 3.999843853973347
	var q: float = 0.7071752369554196
	var k: float = tan(PI * f0 / rate)
	var vh: float = pow(10.0, gain_db / 20.0)
	var vb: float = pow(vh, 0.4996667741545416)
	var a0: float = 1.0 + k / q + k * k
	return PackedFloat64Array([(vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0,
			(vh - vb * k / q + k * k) / a0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0])


## Stage 2: the RLB high-pass at ~38 Hz. Returns [b0, b1, b2, a1, a2].
static func _high_pass_coeffs(rate: float) -> PackedFloat64Array:
	var f0: float = 38.13547087602444
	var q: float = 0.5003270373238773
	var k: float = tan(PI * f0 / rate)
	var a0: float = 1.0 + k / q + k * k
	return PackedFloat64Array([1.0, -2.0, 1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0])


## One sample through a biquad; `state` is [x1, x2, y1, y2] and is updated in place.
static func _biquad(c: PackedFloat64Array, state: Array[float], x: float) -> float:
	var y: float = c[0] * x + c[1] * state[0] + c[2] * state[1] - c[3] * state[2] - c[4] * state[3]
	state[1] = state[0]
	state[0] = x
	state[3] = state[2]
	state[2] = y
	return y
