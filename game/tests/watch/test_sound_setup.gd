## SoundSetup and the game's bus layout (story 2.1 AC 3; AD-5, AD-51): the buses in their order,
## every send leftward, the ear test's room effects on the level buses, identical slots, and every
## value written from a constant whatever the file says. Values are written out here from the
## story and the ear test (GDD Game Mechanics 1, IN-19), never read from SoundConstants.
##
## Each test installs a layout, so _after_all() puts the ear test's default back: the test process
## is shared. A changed layout is always a deep copy: AudioServer keeps the very effect objects of
## the layout it is handed, and the file's own are the ones EngineGlobals preloads.
extends TestCase

const LAYOUT_PATH: String = "res://watch/sound/watch_bus_layout.tres"
const DEFAULT_LAYOUT_PATH: String = "res://default_bus_layout.tres"
## D7: the bus order, left to right.
const ORDER: Array[StringName] = [&"Master", &"Cries", &"Ambience", &"Ally", &"Bridge", &"Town", &"Hands", &"Screens",
		&"Above", &"Inside", &"Below", &"CrySlot1", &"CrySlot2", &"CrySlot3", &"CrySlot4", &"FallSlot1", &"FallSlot2",
		&"FallSlot3", &"Hum"]
const LEVELS: Array[StringName] = [&"Above", &"Inside", &"Below"]
const CRY_SLOTS: Array[StringName] = [&"CrySlot1", &"CrySlot2", &"CrySlot3", &"CrySlot4"]
const FALL_SLOTS: Array[StringName] = [&"FallSlot1", &"FallSlot2", &"FallSlot3"]
const FILTER_KEYS: Array[StringName] = [&"cutoff_hz", &"resonance", &"gain", &"db"]
const REVERB_KEYS: Array[StringName] = [&"room_size", &"damping", &"spread", &"hipass", &"dry", &"wet", &"predelay_msec",
		&"predelay_feedback"]


func _after_all() -> void:
	AudioServer.set_bus_layout(load(DEFAULT_LAYOUT_PATH) as AudioBusLayout)


## The game's layout as the file has it, in a copy of its own.
func _fresh() -> AudioBusLayout:
	return (load(LAYOUT_PATH) as AudioBusLayout).duplicate(true) as AudioBusLayout


func _install_real() -> PackedStringArray:
	return SoundSetup.install(_fresh())


## What AudioServer holds now, in a copy of its own, for a test to hand back to install().
func _snapshot() -> AudioBusLayout:
	return AudioServer.generate_bus_layout().duplicate(true) as AudioBusLayout


func _bus(bus_name: StringName) -> int:
	return AudioServer.get_bus_index(bus_name)


func _codes(problems: PackedStringArray) -> PackedStringArray:
	var codes: PackedStringArray = []
	for problem: String in problems:
		codes.append(problem.get_slice(":", 0))
	return codes


func _near(a: Variant, b: float) -> bool:
	return (a is float or a is int) and absf(float(a) - b) < 0.00001


## The values of `keys` on effect `slot` of `bus_name`.
func _values(bus_name: StringName, slot: int, keys: Array[StringName]) -> Array[float]:
	var effect: AudioEffect = AudioServer.get_bus_effect(_bus(bus_name), slot)
	var values: Array[float] = []
	for key: StringName in keys:
		values.append(float(effect.get(key)))
	return values


func _all_near(got: Array[float], want: Array[float]) -> bool:
	if got.size() != want.size():
		return false
	for i: int in got.size():
		if absf(got[i] - want[i]) >= 0.00001:
			return false
	return true


func _classes(bus_name: StringName) -> PackedStringArray:
	var classes: PackedStringArray = []
	for i: int in AudioServer.get_bus_effect_count(_bus(bus_name)):
		classes.append(AudioServer.get_bus_effect(_bus(bus_name), i).get_class())
	return classes


func _test_the_file_installs_clean() -> void:
	var problems: PackedStringArray = _install_real()
	_check("layout: the game's file installs with no problem", problems.is_empty(), str(problems))
	var names: Array[StringName] = []
	for i: int in AudioServer.bus_count:
		names.append(StringName(AudioServer.get_bus_name(i)))
	_check("layout: 19 buses in D7's order", names == ORDER, str(names))
	# Story 2.5 AC 6: there is no music. The game's layout has no bus for it: the installed names are
	# the 19 written out (the check above), and none of the buses installed is named for it. (Code
	# review of story 2.5: this check reads the installed names only, not the test's own list.)
	var for_music: Array[StringName] = names.filter(func(bus_name: StringName) -> bool:
		return String(bus_name).to_lower().contains("music"))
	_check("layout: none of the installed buses is named for music", for_music.is_empty(), str(for_music))
	problems = _install_real()
	_check("layout: installing again changes nothing and finds nothing", problems.is_empty()
			and AudioServer.bus_count == 19, str(problems))


func _test_sends() -> void:
	_install_real()
	# AC 3: level buses send to Cries; the six others to Master; D7: Cries to Master, every slot
	# and Hum rest on Cries.
	var want: Dictionary[StringName, StringName] = {&"Cries": &"Master", &"Ambience": &"Master", &"Ally": &"Master",
			&"Bridge": &"Master", &"Town": &"Master", &"Hands": &"Master", &"Screens": &"Master", &"Above": &"Cries",
			&"Inside": &"Cries", &"Below": &"Cries", &"CrySlot1": &"Cries", &"CrySlot2": &"Cries", &"CrySlot3": &"Cries",
			&"CrySlot4": &"Cries", &"FallSlot1": &"Cries", &"FallSlot2": &"Cries", &"FallSlot3": &"Cries", &"Hum": &"Cries"}
	_check("layout: the send table covers every bus but Master", want.size() == AudioServer.bus_count - 1)
	for bus_name: StringName in want:
		var send: StringName = AudioServer.get_bus_send(_bus(bus_name))
		_check("layout: %s sends to %s" % [bus_name, want[bus_name]], send == want[bus_name], str(send))
	# A bus can only send to a bus on its left, or Godot quietly sends it to Master.
	for i: int in range(1, AudioServer.bus_count):
		var target: int = _bus(AudioServer.get_bus_send(i))
		_check("layout: %s sends leftward" % AudioServer.get_bus_name(i), target >= 0 and target < i, str(target))
	# AC 3: every slot bus sits to the right of every level bus, so a slot can send to any level.
	var last_level: int = maxi(_bus(&"Above"), maxi(_bus(&"Inside"), _bus(&"Below")))
	for slot: StringName in CRY_SLOTS + FALL_SLOTS + [&"Hum"]:
		_check("layout: %s is right of the level buses" % slot, _bus(slot) > last_level, "%d %d" % [_bus(slot), last_level])


func _test_plain_values() -> void:
	_install_real()
	# D7: every volume 0 dB; D6: mute, solo and bypass off. Master's one effect is story 2.2's
	# (_test_master_stereo_effect).
	for i: int in AudioServer.bus_count:
		_check("layout: %s is at 0 dB, not muted, soloed or bypassed" % AudioServer.get_bus_name(i),
				AudioServer.get_bus_volume_db(i) == 0.0 and not AudioServer.is_bus_mute(i)
				and not AudioServer.is_bus_solo(i) and not AudioServer.is_bus_bypassing_effects(i))
	for bus_name: StringName in [&"Cries", &"Ambience", &"Ally", &"Bridge", &"Town", &"Hands", &"Screens"]:
		_check("layout: %s has no effect" % bus_name, AudioServer.get_bus_effect_count(_bus(bus_name)) == 0,
				str(_classes(bus_name)))


func _test_level_effects() -> void:
	_install_real()
	# The ear test's room effects (trial_plan.gd BUS_FX; GDD Game Mechanics 1): above mostly above
	# 1000 Hz, inside mostly below 650 Hz, below mostly below 2500 Hz with the long cave echo.
	var filters: Dictionary[StringName, String] = {&"Above": "AudioEffectHighPassFilter",
			&"Inside": "AudioEffectLowPassFilter", &"Below": "AudioEffectLowPassFilter"}
	var cutoffs: Dictionary[StringName, float] = {&"Above": 1000.0, &"Inside": 650.0, &"Below": 2500.0}
	# room_size, damping, spread, hipass, dry, wet, predelay_msec, predelay_feedback. The ear test
	# set room, damping, wet, dry and predelay; spread 1, hipass 0 and feedback 0.4 are the engine's
	# defaults, which it left (D6).
	var reverbs: Dictionary[StringName, Array] = {
		&"Above": [0.25, 0.5, 1.0, 0.0, 1.0, 0.06, 10.0, 0.4],
		&"Inside": [0.08, 0.95, 1.0, 0.0, 1.0, 0.45, 3.0, 0.4],
		&"Below": [1.0, 0.15, 1.0, 0.0, 0.6, 0.7, 120.0, 0.4],
	}
	for level: StringName in LEVELS:
		_check("level: %s holds a %s then a reverb" % [level, filters[level]],
				_classes(level) == PackedStringArray([filters[level], "AudioEffectReverb"]), str(_classes(level)))
		if _classes(level).size() != 2:
			continue
		# cutoff, resonance 0.5, gain 1.0 and slope 6 dB (db = 0): the last three are the engine's
		# defaults, which the ear test left.
		var filter: Array[float] = _values(level, 0, FILTER_KEYS)
		_check("level: %s's filter is at %d Hz, resonance 0.5, gain 1, 6 dB" % [level, cutoffs[level]],
				_all_near(filter, [cutoffs[level], 0.5, 1.0, 0.0]), str(filter))
		var want: Array[float] = []
		want.assign(reverbs[level])
		var reverb: Array[float] = _values(level, 1, REVERB_KEYS)
		_check("level: %s's reverb is %s" % [level, want], _all_near(reverb, want), str(reverb))
		for slot: int in 2:
			_check("level: %s's effect %d is enabled" % [level, slot], AudioServer.is_bus_effect_enabled(_bus(level), slot))


func _test_slot_effects() -> void:
	_install_real()
	# AC 3: each slot and Hum has a high shelf (the rear shadow, 2000 Hz as in the ear test) and a
	# low-pass (the wound). D6: at rest the shelf's gain is 1.0 (0 dB) and the low-pass is at 20500 Hz.
	for bus_name: StringName in CRY_SLOTS + FALL_SLOTS + [&"Hum"]:
		_check("slot: %s holds a high shelf then a low-pass" % bus_name, _classes(bus_name)
				== PackedStringArray(["AudioEffectHighShelfFilter", "AudioEffectLowPassFilter"]), str(_classes(bus_name)))
		if _classes(bus_name).size() != 2:
			continue
		var shelf: Array[float] = _values(bus_name, 0, FILTER_KEYS)
		_check("slot: %s's shelf is at 2000 Hz, resonance 0.5, gain 1.0, 6 dB" % bus_name,
				_all_near(shelf, [2000.0, 0.5, 1.0, 0.0]), str(shelf))
		var low_pass: Array[float] = _values(bus_name, 1, FILTER_KEYS)
		_check("slot: %s's low-pass is at 20500 Hz, resonance 0.5, gain 1.0, 6 dB" % bus_name,
				_all_near(low_pass, [20500.0, 0.5, 1.0, 0.0]), str(low_pass))
		for slot: int in 2:
			_check("slot: %s's effect %d is enabled" % [bus_name, slot], AudioServer.is_bus_effect_enabled(_bus(bus_name), slot))


## Everything that makes one bus sound as it does: volume, send, switches, and each effect's class,
## enabled flag and every stored value.
func _signature(bus_name: StringName) -> Array:
	var bus: int = _bus(bus_name)
	var signature: Array = [AudioServer.get_bus_volume_db(bus), AudioServer.get_bus_send(bus), AudioServer.is_bus_mute(bus),
			AudioServer.is_bus_solo(bus), AudioServer.is_bus_bypassing_effects(bus), AudioServer.get_bus_effect_count(bus)]
	for i: int in AudioServer.get_bus_effect_count(bus):
		var effect: AudioEffect = AudioServer.get_bus_effect(bus, i)
		signature.append(effect.get_class())
		signature.append(AudioServer.is_bus_effect_enabled(bus, i))
		for key: StringName in FILTER_KEYS:
			signature.append(effect.get(key))
	return signature


func _test_slots_identical_and_separate() -> void:
	_install_real()
	# AC 3: the four cry slots are identical, and so are the three falling-cry slots, so a
	# measurement through one slot holds for all.
	for group: Array in [CRY_SLOTS, FALL_SLOTS]:
		for slot: StringName in group.slice(1):
			_check("slots: %s is identical to %s" % [slot, group[0]], _signature(slot) == _signature(group[0]),
					"%s %s" % [_signature(slot), _signature(group[0])])
	# And each has effects of its own: one object shared by two slots would let story 2.2's shadow
	# on one cry dull another.
	var seen: Dictionary[int, StringName] = {}
	var shared: PackedStringArray = []
	for bus_name: StringName in LEVELS + CRY_SLOTS + FALL_SLOTS + [&"Hum"]:
		for i: int in AudioServer.get_bus_effect_count(_bus(bus_name)):
			var id: int = AudioServer.get_bus_effect(_bus(bus_name), i).get_instance_id()
			if seen.has(id):
				shared.append("%s and %s" % [seen[id], bus_name])
			seen[id] = bus_name
	_check("slots: no two buses share an effect object", shared.is_empty() and seen.size() == 22, "%s %d" % [shared, seen.size()])
	# The identity check can fail: one value off in CrySlot3 only.
	(AudioServer.get_bus_effect(_bus(&"CrySlot3"), 0) as AudioEffectFilter).gain = 0.5
	_check("slots: a shelf changed on CrySlot3 alone is seen", _signature(&"CrySlot3") != _signature(&"CrySlot1")
			and _signature(&"CrySlot2") == _signature(&"CrySlot1"))


func _test_the_constant_wins() -> void:
	# AC 3: every value comes from a constant, never from the .tres: a layout whose every value is
	# wrong installs with the constants' values. (Nothing is written to disk.)
	var layout: AudioBusLayout = _fresh()
	var below: int = ORDER.find(&"Below")
	var above: int = ORDER.find(&"Above")
	var inside: int = ORDER.find(&"Inside")
	var slot: int = ORDER.find(&"CrySlot2")
	var fall: int = ORDER.find(&"FallSlot3")
	var hum: int = ORDER.find(&"Hum")
	# Every property of every kind of effect, set to a value no constant has.
	for bus: int in [above, inside, below]:
		var reverb: AudioEffectReverb = layout.get("bus/%d/effect/1/effect" % bus) as AudioEffectReverb
		for key: StringName in REVERB_KEYS:
			reverb.set(key, 0.33)
	for bus_and_effect: Array in [[above, 0], [inside, 0], [below, 0], [slot, 0], [slot, 1], [fall, 0], [fall, 1], [hum, 0], [hum, 1]]:
		var filter: AudioEffectFilter = layout.get("bus/%d/effect/%d/effect" % bus_and_effect) as AudioEffectFilter
		filter.cutoff_hz = 777.0
		filter.resonance = 1.5
		filter.gain = 0.2
		filter.db = AudioEffectFilter.FILTER_24DB
	layout.set("bus/%d/effect/0/enabled" % slot, false)
	layout.set("bus/%d/effect/1/enabled" % below, false)
	layout.set("bus/%d/volume_db" % below, -6.0)
	layout.set("bus/%d/mute" % above, true)
	layout.set("bus/%d/solo" % slot, true)
	layout.set("bus/%d/bypass_fx" % below, true)
	layout.set("bus/%d/send" % above, &"Master")
	layout.set("bus/%d/send" % slot, &"Below")
	layout.set("bus/0/volume_db", -3.0)
	# Read from the layout about to be handed over, before the install writes the constants onto
	# its own effect objects (code review of story 2.1: read after it, from a fresh copy of the
	# file, this could not fail).
	var wet_handed_over: float = (layout.get("bus/%d/effect/1/effect" % below) as AudioEffectReverb).wet
	var cutoff_handed_over: float = (layout.get("bus/%d/effect/0/effect" % slot) as AudioEffectFilter).cutoff_hz
	var volume_handed_over: float = layout.get("bus/%d/volume_db" % below)
	var problems: PackedStringArray = SoundSetup.install(layout)
	_check("constant: a layout with wrong values installs with no problem", problems.is_empty(), str(problems))
	_check("constant: the wrong values were really in the layout handed over (Below's reverb wet 0.33, CrySlot2's shelf at 777 Hz, Below at -6 dB)",
			_near(wet_handed_over, 0.33) and _near(cutoff_handed_over, 777.0) and _near(volume_handed_over, -6.0),
			"%f %f %f" % [wet_handed_over, cutoff_handed_over, volume_handed_over])
	var reverbs: Dictionary[StringName, Array] = {
		&"Above": [0.25, 0.5, 1.0, 0.0, 1.0, 0.06, 10.0, 0.4],
		&"Inside": [0.08, 0.95, 1.0, 0.0, 1.0, 0.45, 3.0, 0.4],
		&"Below": [1.0, 0.15, 1.0, 0.0, 0.6, 0.7, 120.0, 0.4],
	}
	var cutoffs: Dictionary[StringName, float] = {&"Above": 1000.0, &"Inside": 650.0, &"Below": 2500.0}
	for level: StringName in LEVELS:
		var want: Array[float] = []
		want.assign(reverbs[level])
		_check("constant: %s's reverb is the constants', every value" % level, _all_near(_values(level, 1, REVERB_KEYS), want),
				str(_values(level, 1, REVERB_KEYS)))
		_check("constant: %s's filter is back at %d Hz, 0.5, gain 1, 6 dB" % [level, cutoffs[level]],
				_all_near(_values(level, 0, FILTER_KEYS), [cutoffs[level], 0.5, 1.0, 0.0]), str(_values(level, 0, FILTER_KEYS)))
	for bus_name: StringName in [&"CrySlot2", &"FallSlot3", &"Hum"]:
		_check("constant: %s's shelf is back at 2000 Hz, 0.5, gain 1.0, 6 dB" % bus_name,
				_all_near(_values(bus_name, 0, FILTER_KEYS), [2000.0, 0.5, 1.0, 0.0]), str(_values(bus_name, 0, FILTER_KEYS)))
		_check("constant: %s's low-pass is back at 20500 Hz, 0.5, gain 1.0, 6 dB" % bus_name,
				_all_near(_values(bus_name, 1, FILTER_KEYS), [20500.0, 0.5, 1.0, 0.0]), str(_values(bus_name, 1, FILTER_KEYS)))
	_check("constant: CrySlot2's shelf and Below's reverb are enabled again",
			AudioServer.is_bus_effect_enabled(_bus(&"CrySlot2"), 0) and AudioServer.is_bus_effect_enabled(_bus(&"Below"), 1))
	_check("constant: Below and Master are at 0 dB", AudioServer.get_bus_volume_db(_bus(&"Below")) == 0.0
			and AudioServer.get_bus_volume_db(0) == 0.0)
	_check("constant: Above is not muted", not AudioServer.is_bus_mute(_bus(&"Above")))
	_check("constant: CrySlot2 is not soloed", not AudioServer.is_bus_solo(_bus(&"CrySlot2")))
	_check("constant: Below is not bypassed", not AudioServer.is_bus_bypassing_effects(_bus(&"Below")))
	_check("constant: Above sends to Cries and CrySlot2 rests on Cries",
			AudioServer.get_bus_send(_bus(&"Above")) == &"Cries" and AudioServer.get_bus_send(_bus(&"CrySlot2")) == &"Cries")
	# The file itself was not touched by the copy's changes.
	var file_wet: float = (ResourceLoader.load(LAYOUT_PATH, "", ResourceLoader.CACHE_MODE_IGNORE).get(
			"bus/%d/effect/1/effect" % below) as AudioEffectReverb).wet
	_check("constant: nothing was written to the file", _near(file_wet, 0.7), str(file_wet))


func _test_a_slot_change_does_not_outlive_an_install() -> void:
	# AD-51: what a night left on a slot (story 2.2's CryAudio) is put back to neutral by the next
	# install: the send, the shelf, the low-pass.
	_install_real()
	SoundSetup.route_slot(&"CrySlot3", NightTypes.Level.BELOW)
	(AudioServer.get_bus_effect(_bus(&"CrySlot3"), 0) as AudioEffectFilter).gain = 0.3
	(AudioServer.get_bus_effect(_bus(&"CrySlot3"), 1) as AudioEffectFilter).cutoff_hz = 1200.0
	AudioServer.set_bus_volume_db(_bus(&"Cries"), 6.0)
	_install_real()
	_check("install: a routed, shadowed slot is back at rest", AudioServer.get_bus_send(_bus(&"CrySlot3")) == &"Cries"
			and _all_near(_values(&"CrySlot3", 0, FILTER_KEYS), [2000.0, 0.5, 1.0, 0.0])
			and _all_near(_values(&"CrySlot3", 1, FILTER_KEYS), [20500.0, 0.5, 1.0, 0.0])
			and AudioServer.get_bus_volume_db(_bus(&"Cries")) == 0.0)


func _test_broken_layouts() -> void:
	# A setup problem is a line with a code; install() writes what it can and lists the rest.
	_install_real()
	AudioServer.remove_bus(_bus(&"CrySlot3"))
	var problems: PackedStringArray = SoundSetup.install(_snapshot())
	_check("broken: a layout missing CrySlot3 is one sound.bus_missing problem naming it",
			_codes(problems) == PackedStringArray(["sound.bus_missing"]) and problems[0].contains("CrySlot3"), str(problems))
	_check("broken: the rest was still written (Below's reverb wet 0.7)", _near(_values(&"Below", 1, [&"wet"])[0], 0.7))

	_install_real()
	AudioServer.move_bus(_bus(&"CrySlot2"), _bus(&"Above"))
	problems = SoundSetup.install(_snapshot())
	_check("broken: a slot moved left of Above is one sound.bus_order problem naming it",
			_codes(problems) == PackedStringArray(["sound.bus_order"]) and problems[0].contains("CrySlot2"), str(problems))

	_install_real()
	AudioServer.move_bus(_bus(&"Cries"), AudioServer.bus_count)
	problems = SoundSetup.install(_snapshot())
	var send_lines: PackedStringArray = []
	for problem: String in problems:
		if problem.begins_with("sound.bus_send: "):
			send_lines.append(problem)
	_check("broken: with Cries at the far right, each bus that sends to it has a sound.bus_send problem (11 of them)",
			send_lines.size() == 11 and send_lines[0].contains("Above") and send_lines[0].contains("Cries"), str(problems))
	# And the order itself is one problem: Ambience, the next bus of the order, is now left of Cries.
	var order_lines: PackedStringArray = []
	for problem: String in problems:
		if problem.begins_with("sound.bus_order: "):
			order_lines.append(problem)
	_check("broken: and one sound.bus_order problem, saying 'Ambience' is left of 'Cries'; nothing else (12 lines)",
			order_lines.size() == 1 and order_lines[0].contains("bus 'Ambience' is left of 'Cries'") and problems.size() == 12,
			str(problems))

	_install_real()
	AudioServer.remove_bus(_bus(&"Cries"))
	problems = SoundSetup.install(_snapshot())
	_check("broken: with no Cries bus, it is missing and the 11 buses that send to it have nowhere to send",
			_codes(problems).count("sound.bus_missing") == 1 and _codes(problems).count("sound.bus_send") == 11
			and problems.size() == 12, str(problems))

	_install_real()
	AudioServer.set_bus_name(_bus(&"Hum"), "Humm")
	problems = SoundSetup.install(_snapshot())
	_check("broken: a misnamed bus is a missing bus and an unknown one", _codes(problems)
			== PackedStringArray(["sound.bus_missing", "sound.bus_unknown"]) and problems[0].contains("'Hum'")
			and problems[1].contains("Humm"), str(problems))

	_install_real()
	AudioServer.add_bus_effect(_bus(&"Inside"), AudioEffectDelay.new())
	problems = SoundSetup.install(_snapshot())
	_check("broken: an extra effect is one sound.effect_extra problem naming its bus",
			_codes(problems) == PackedStringArray(["sound.effect_extra"]) and problems[0].contains("Inside")
			and problems[0].contains("AudioEffectDelay"), str(problems))

	_install_real()
	AudioServer.add_bus_effect(0, AudioEffectDelay.new())
	problems = SoundSetup.install(_snapshot())
	_check("broken: an effect on Master is extra too", _codes(problems) == PackedStringArray(["sound.effect_extra"])
			and problems[0].contains("Master"), str(problems))

	_install_real()
	AudioServer.remove_bus_effect(_bus(&"Below"), 1)
	problems = SoundSetup.install(_snapshot())
	_check("broken: a level bus without its reverb is one sound.effect_missing problem",
			_codes(problems) == PackedStringArray(["sound.effect_missing"]) and problems[0].contains("Below")
			and problems[0].contains("AudioEffectReverb"), str(problems))

	_install_real()
	AudioServer.remove_bus_effect(_bus(&"Above"), 0)
	AudioServer.add_bus_effect(_bus(&"Above"), AudioEffectLowPassFilter.new(), 0)
	problems = SoundSetup.install(_snapshot())
	_check("broken: a low-pass where Above's high-pass belongs is one sound.effect_wrong problem",
			_codes(problems) == PackedStringArray(["sound.effect_wrong"]) and problems[0].contains("Above")
			and problems[0].contains("AudioEffectHighPassFilter"), str(problems))
	_check("broken: and the wrong effect is not written to", _near(_values(&"Above", 0, [&"cutoff_hz"])[0], 2000.0),
			str(_values(&"Above", 0, [&"cutoff_hz"])))

	_install_real()
	AudioServer.swap_bus_effects(_bus(&"CrySlot1"), 0, 1)
	problems = SoundSetup.install(_snapshot())
	_check("broken: a slot's two effects in the wrong order are two sound.effect_wrong problems",
			_codes(problems) == PackedStringArray(["sound.effect_wrong", "sound.effect_wrong"]), str(problems))

	problems = SoundSetup.install(null)
	_check("broken: no layout at all is one sound.no_layout problem, not a crash",
			_codes(problems) == PackedStringArray(["sound.no_layout"]), str(problems))
	_check("after: the real file still installs clean", _install_real().is_empty())


func _test_sends_leftward() -> void:
	# A bus can send only to a bus that exists and is on its left: not to itself, not rightward.
	_install_real()
	_check("leftward: Above (8) can send to Cries (1) and to Master", SoundSetup.sends_leftward(_bus(&"Above"), &"Cries")
			and SoundSetup.sends_leftward(_bus(&"Above"), &"Master"))
	_check("leftward: Above cannot send to CrySlot1, on its right", not SoundSetup.sends_leftward(_bus(&"Above"), &"CrySlot1"))
	_check("leftward: Above cannot send to itself", not SoundSetup.sends_leftward(_bus(&"Above"), &"Above"))
	_check("leftward: nothing can send to a bus that is not there", not SoundSetup.sends_leftward(_bus(&"Hum"), &"Shadow"))


func _test_level_wiring() -> void:
	# D9: three orders exist (the enum's, the buses', the ear's). A swapped pair would measure and
	# verify cleanly while whispers played in the wrong room, so each link is written out.
	_check("wiring: the enum is BELOW, ABOVE, INSIDE (architecture)", NightTypes.Level.keys()
			== ["BELOW", "ABOVE", "INSIDE"], str(NightTypes.Level.keys()))
	var folders: Dictionary[NightTypes.Level, StringName] = {NightTypes.Level.BELOW: &"below",
			NightTypes.Level.ABOVE: &"above", NightTypes.Level.INSIDE: &"inside"}
	var buses: Dictionary[NightTypes.Level, StringName] = {NightTypes.Level.BELOW: &"Below",
			NightTypes.Level.ABOVE: &"Above", NightTypes.Level.INSIDE: &"Inside"}
	_install_real()
	for level: NightTypes.Level in folders:
		_check("wiring: %s's folder is %s" % [NightTypes.Level.find_key(level), folders[level]],
				NightTypes.level_id(level) == folders[level], str(NightTypes.level_id(level)))
		_check("wiring: %s's bus is %s" % [NightTypes.Level.find_key(level), buses[level]],
				SoundConstants.LEVEL_BUSES[level] == buses[level], str(SoundConstants.LEVEL_BUSES[level]))
		SoundSetup.route_slot(&"CrySlot1", level)
		_check("wiring: a slot routed to %s sends to %s" % [NightTypes.Level.find_key(level), buses[level]],
				AudioServer.get_bus_send(_bus(&"CrySlot1")) == buses[level], str(AudioServer.get_bus_send(_bus(&"CrySlot1"))))
	_check("wiring: the ear's order is above, inside, below", SoundConstants.LEVEL_ORDER
			== [NightTypes.Level.ABOVE, NightTypes.Level.INSIDE, NightTypes.Level.BELOW], str(SoundConstants.LEVEL_ORDER))


func _test_route_slot() -> void:
	_install_real()
	var levels: Dictionary[NightTypes.Level, StringName] = {NightTypes.Level.ABOVE: &"Above",
			NightTypes.Level.INSIDE: &"Inside", NightTypes.Level.BELOW: &"Below"}
	for slot: StringName in CRY_SLOTS:
		for level: NightTypes.Level in levels:
			var problem: String = SoundSetup.route_slot(slot, level)
			_check("route: %s to %s: no problem, and it sends there" % [slot, levels[level]], problem.is_empty()
					and AudioServer.get_bus_send(_bus(slot)) == levels[level], problem)
	_check("route: the other buses' sends did not move", AudioServer.get_bus_send(_bus(&"FallSlot1")) == &"Cries"
			and AudioServer.get_bus_send(_bus(&"Hum")) == &"Cries" and AudioServer.get_bus_send(_bus(&"Above")) == &"Cries")
	# D2: only a cry slot is routed. A fall slot or an unknown name is a problem, not a crash.
	for bad: StringName in [&"FallSlot1", &"Hum", &"Above", &"CrySlot5", &"Master", &""]:
		var before: StringName = AudioServer.get_bus_send(_bus(bad)) if _bus(bad) > 0 else &""
		var problem: String = SoundSetup.route_slot(bad, NightTypes.Level.BELOW)
		_check("route: '%s' is refused with a sound.bad_slot line" % bad, problem.begins_with("sound.bad_slot: ")
				and problem.contains("'%s'" % bad), problem)
		if _bus(bad) > 0:
			_check("route: and %s's send did not move" % bad, AudioServer.get_bus_send(_bus(bad)) == before)
	# With another layout loaded (the ear test's), a cry slot is not there: a problem, not a crash.
	AudioServer.set_bus_layout(load(DEFAULT_LAYOUT_PATH) as AudioBusLayout)
	var not_there: String = SoundSetup.route_slot(&"CrySlot1", NightTypes.Level.ABOVE)
	_check("route: with the game's layout not installed, a cry slot is refused, and the line says why",
			not_there.begins_with("sound.bad_slot: ") and not_there.contains("not installed"), not_there)
	# A level bus that is not on the slot's left cannot be sent to.
	_install_real()
	AudioServer.move_bus(_bus(&"CrySlot4"), _bus(&"Below"))
	var leftward: String = SoundSetup.route_slot(&"CrySlot4", NightTypes.Level.BELOW)
	_check("route: a slot left of its level bus is refused, and its send does not move",
			leftward.begins_with("sound.bad_slot: ") and leftward.contains("not on its left")
			and AudioServer.get_bus_send(_bus(&"CrySlot4")) == &"Cries", leftward)
	_check("route: but it can still send to a level on its left", SoundSetup.route_slot(&"CrySlot4",
			NightTypes.Level.ABOVE).is_empty())


func _test_configure_cry_player() -> void:
	# D2: what is measured is what is played. The engine's distance, filter and doppler are off
	# (AD-6: distance loudness is a rule); the ceiling is 24 dB; panning is full.
	var player: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	player.attenuation_filter_db = -24.0
	player.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_IDLE_STEP
	player.max_db = 3.0
	player.panning_strength = 0.3
	SoundSetup.configure_cry_player(player)
	_check("player: attenuation is disabled", player.attenuation_model == AudioStreamPlayer3D.ATTENUATION_DISABLED)
	_check("player: the distance filter is at 0 dB", player.attenuation_filter_db == 0.0, str(player.attenuation_filter_db))
	_check("player: doppler is off", player.doppler_tracking == AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED)
	_check("player: max_db is 24", player.max_db == 24.0, str(player.max_db))
	_check("player: panning strength is 1", player.panning_strength == 1.0, str(player.panning_strength))
	player.free()


func _test_configure_unplaced_player() -> void:
	# Story 2.5 D12: a sound with no place (the wind) plays on a plain player, on both ears alike, one
	# stream at a time. What the loudness tool measures on such a player is what the game plays.
	var player: AudioStreamPlayer = AudioStreamPlayer.new()
	player.mix_target = AudioStreamPlayer.MIX_TARGET_CENTER
	player.max_polyphony = 4
	player.volume_db = -7.0
	player.bus = &"Ambience"
	SoundSetup.configure_unplaced_player(player)
	_check("unplaced: the mix target is stereo", player.mix_target == AudioStreamPlayer.MIX_TARGET_STEREO, str(player.mix_target))
	_check("unplaced: one stream at a time", player.max_polyphony == 1 and SoundConstants.UNPLACED_PLAYER_POLYPHONY == 1,
			str(player.max_polyphony))
	_check("unplaced: its volume and its bus are its caller's and are left alone", player.volume_db == -7.0
			and player.bus == &"Ambience")
	player.free()
	_check("unplaced: the buses whose sounds have no place are Ambience alone", SoundConstants.UNPLACED_BUSES == [&"Ambience"],
			str(SoundConstants.UNPLACED_BUSES))


# --- Story 2.2: the one stereo effect on Master (AD-18) -------------------------------------------

func _master_effect() -> AudioEffectStereoEnhance:
	return AudioServer.get_bus_effect(0, 0) as AudioEffectStereoEnhance if AudioServer.get_bus_effect_count(0) > 0 else null


func _test_master_stereo_effect() -> void:
	# AD-18: one AudioEffectStereoEnhance on Master: pan_pullout 1 changes nothing, 0 is mono, -1
	# swaps left and right. At rest: 1.0, no time pullout, no surround.
	_install_real()
	_check("master: Master holds exactly one effect, an AudioEffectStereoEnhance",
			_classes(&"Master") == PackedStringArray(["AudioEffectStereoEnhance"]), str(_classes(&"Master")))
	var effect: AudioEffectStereoEnhance = _master_effect()
	if effect == null:
		return
	_check("master: at rest pan_pullout is 1.0, time_pullout_ms 0.0, surround 0.0", effect.pan_pullout == 1.0
			and effect.time_pullout_ms == 0.0 and effect.surround == 0.0,
			"%f %f %f" % [effect.pan_pullout, effect.time_pullout_ms, effect.surround])
	_check("master: the effect is enabled", AudioServer.is_bus_effect_enabled(0, 0))
	_check("master: it is no other bus's object", effect != AudioServer.get_bus_effect(_bus(&"CrySlot1"), 0))
	# The constant wins over the file for it too: every value wrong, and switched off.
	var layout: AudioBusLayout = _fresh()
	var in_file: AudioEffectStereoEnhance = layout.get("bus/0/effect/0/effect") as AudioEffectStereoEnhance
	_check("master: the layout file itself holds the effect on bus 0", in_file != null)
	if in_file == null:
		return
	in_file.pan_pullout = -1.0
	in_file.time_pullout_ms = 7.0
	in_file.surround = 0.4
	layout.set("bus/0/effect/0/enabled", false)
	var problems: PackedStringArray = SoundSetup.install(layout)
	effect = _master_effect()
	_check("master: a layout with every value of it wrong installs with the constants' values, switched on",
			problems.is_empty() and effect != null and effect.pan_pullout == 1.0 and effect.time_pullout_ms == 0.0
			and effect.surround == 0.0 and AudioServer.is_bus_effect_enabled(0, 0), str(problems))


func _test_set_stereo() -> void:
	# D5: the one way to set the stereo mode. NORMAL 1.0, MONO 0.0, SWAPPED -1.0 (AD-18).
	_install_real()
	var effect: AudioEffectStereoEnhance = _master_effect()
	if effect == null:
		_check("stereo: Master has its effect", false)
		return
	var wanted: Dictionary[SoundConstants.Stereo, float] = {SoundConstants.Stereo.MONO: 0.0,
			SoundConstants.Stereo.SWAPPED: -1.0, SoundConstants.Stereo.NORMAL: 1.0}
	_check("stereo: there are three modes", SoundConstants.Stereo.keys() == ["NORMAL", "MONO", "SWAPPED"],
			str(SoundConstants.Stereo.keys()))
	for mode: SoundConstants.Stereo in wanted:
		var problem: String = SoundSetup.set_stereo(mode)
		_check("stereo: set_stereo(%s) writes pan_pullout %.1f, with no problem" % [SoundConstants.Stereo.find_key(mode),
				wanted[mode]], problem.is_empty() and effect.pan_pullout == wanted[mode], "%s %f" % [problem, effect.pan_pullout])
		_check("stereo: and nothing else of the effect", effect.time_pullout_ms == 0.0 and effect.surround == 0.0)
	# install() always ends in NORMAL: a mode never outlives a screen change (AD-51) until the
	# settings layer writes it again (story 2.9).
	SoundSetup.set_stereo(SoundConstants.Stereo.SWAPPED)
	_check("stereo: swapped reads -1.0", _master_effect().pan_pullout == -1.0)
	SoundSetup.install(_snapshot())
	_check("stereo: install() puts 1.0 back", _master_effect() != null and _master_effect().pan_pullout == 1.0,
			str(_master_effect().pan_pullout) if _master_effect() != null else "no effect")
	SoundSetup.set_stereo(SoundConstants.Stereo.MONO)
	_check("stereo: and so does EngineGlobals.apply()", EngineGlobals.apply().is_empty() and _master_effect().pan_pullout == 1.0)
	# It moves no other bus's effect.
	SoundSetup.set_stereo(SoundConstants.Stereo.SWAPPED)
	_check("stereo: a slot's shelf is not touched", _all_near(_values(&"CrySlot1", 0, FILTER_KEYS), [2000.0, 0.5, 1.0, 0.0]))
	SoundSetup.set_stereo(SoundConstants.Stereo.NORMAL)


func _test_master_without_its_effect() -> void:
	# A layout with no effect on Master is one sound.effect_missing problem, and set_stereo() then
	# answers with that line too: mono and the swap would silently do nothing.
	_install_real()
	AudioServer.remove_bus_effect(0, 0)
	var problems: PackedStringArray = SoundSetup.install(_snapshot())
	_check("master: a layout with no effect on Master is one sound.effect_missing problem naming it",
			_codes(problems) == PackedStringArray(["sound.effect_missing"]) and problems[0].contains("Master")
			and problems[0].contains("AudioEffectStereoEnhance"), str(problems))
	var problem: String = SoundSetup.set_stereo(SoundConstants.Stereo.MONO)
	_check("master: set_stereo() without the effect is a sound.effect_missing line", problem.begins_with("sound.effect_missing: ")
			and problem.contains("Master"), problem)
	# Another effect where it belongs: refused the same way, and that effect is not written to.
	_install_real()
	AudioServer.remove_bus_effect(0, 0)
	AudioServer.add_bus_effect(0, AudioEffectDelay.new(), 0)
	problem = SoundSetup.set_stereo(SoundConstants.Stereo.MONO)
	_check("master: set_stereo() with another effect in its place is a sound.effect_missing line too",
			problem.begins_with("sound.effect_missing: "), problem)
	# With the ear test's layout loaded (no effect on its Master) it answers the same.
	AudioServer.set_bus_layout(load(DEFAULT_LAYOUT_PATH) as AudioBusLayout)
	problem = SoundSetup.set_stereo(SoundConstants.Stereo.SWAPPED)
	_check("master: and with the game's layout not installed", problem.begins_with("sound.effect_missing: "), problem)
	_check("after: the real file still installs clean", _install_real().is_empty())
