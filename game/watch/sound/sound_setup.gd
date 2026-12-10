## Puts the game's bus layout in place and writes every constant onto it (AD-5, AD-51). The one
## code that does so; EngineGlobals.apply() calls it at start, at each night build and on each
## return to a menu, never during a night. It also owns the one way a cry is played outside a
## night (story 2.1 D2): how a cry player is set up and how a slot is sent to its level, shared by
## the loudness tool, the cry gallery and, from story 2.2, CryAudio. So what is measured is what
## is played. Since story 2.2 it also sets the stereo mode (set_stereo(): normal, mono, swapped),
## and since story 2.5 it sets up the player of a sound with no place (configure_unplaced_player()).
##
## Static only. Nothing here pushes a warning: a setup problem is returned as a line starting
## with its code, and Main reports each once (AD-28).
class_name SoundSetup
extends RefCounted


## Replaces every bus with `layout`'s, then writes each bus's volume, send, switches and every
## effect value from SoundConstants, whatever the layout held. Returns the setup problems: a bus
## missing, unknown or out of order; a send that does not go leftward; an effect missing, of the
## wrong type or extra. It writes what it can and lists the rest.
##
## The layout is always replaced whole. Resizing and renaming the buses of the layout already
## loaded (the ear test's is the project's default) keeps their effects, which then sit on the
## game's buses unseen (found by trial, 2026-11-28).
static func install(layout: AudioBusLayout) -> PackedStringArray:
	var problems: PackedStringArray = []
	if layout == null:
		problems.append("sound.no_layout: the game's bus layout did not load; every sound plays through the wrong buses")
		return problems
	AudioServer.set_bus_layout(layout)
	var order: Array[StringName] = SoundConstants.BUS_ORDER
	var left_neighbour: StringName = &""
	for bus_name: StringName in order:
		var bus: int = AudioServer.get_bus_index(bus_name)
		if bus < 0:
			problems.append("sound.bus_missing: the bus layout has no bus '%s'" % bus_name)
			continue
		if not left_neighbour.is_empty() and bus < AudioServer.get_bus_index(left_neighbour):
			problems.append("sound.bus_order: bus '%s' is left of '%s'; the order must be %s"
					% [bus_name, left_neighbour, ", ".join(PackedStringArray(order))])
		left_neighbour = bus_name
		AudioServer.set_bus_volume_db(bus, SoundConstants.BUS_VOLUME_DB)
		AudioServer.set_bus_mute(bus, SoundConstants.BUS_MUTE)
		AudioServer.set_bus_solo(bus, SoundConstants.BUS_SOLO)
		AudioServer.set_bus_bypass_effects(bus, SoundConstants.BUS_BYPASS_EFFECTS)
		if bus > 0:
			var send: StringName = SoundConstants.send_of(bus_name)
			AudioServer.set_bus_send(bus, send)
			if not sends_leftward(bus, send):
				problems.append("sound.bus_send: bus '%s' sends to '%s', which is not on its left; Godot would send it to Master"
						% [bus_name, send])
		problems.append_array(_write_effects(bus, bus_name))
	for bus: int in AudioServer.bus_count:
		var found: StringName = StringName(AudioServer.get_bus_name(bus))
		if not order.has(found):
			problems.append("sound.bus_unknown: the bus layout has a bus '%s' the game does not use" % found)
	return problems


## True when bus `bus` can send to `send`: the target exists and is on its left.
static func sends_leftward(bus: int, send: StringName) -> bool:
	var target: int = AudioServer.get_bus_index(send)
	return target >= 0 and target < bus


## Writes the constants onto `bus`'s effects, in order, and lists what is not as expected.
static func _write_effects(bus: int, bus_name: StringName) -> PackedStringArray:
	var problems: PackedStringArray = []
	var expected: Array[Dictionary] = SoundConstants.effects_of(bus_name)
	var count: int = AudioServer.get_bus_effect_count(bus)
	for slot: int in maxi(count, expected.size()):
		if slot >= count:
			problems.append("sound.effect_missing: bus '%s' has no %s (effect %d)" % [bus_name, expected[slot]["class"], slot])
			continue
		var effect: AudioEffect = AudioServer.get_bus_effect(bus, slot)
		if slot >= expected.size():
			problems.append("sound.effect_extra: bus '%s' has an extra effect %s (effect %d)"
					% [bus_name, effect.get_class(), slot])
			continue
		if effect.get_class() != expected[slot]["class"]:
			problems.append("sound.effect_wrong: bus '%s' has a %s where its %s belongs (effect %d)"
					% [bus_name, effect.get_class(), expected[slot]["class"], slot])
			continue
		var values: Dictionary = expected[slot]["values"]
		for property: StringName in values:
			effect.set(property, values[property])
		AudioServer.set_bus_effect_enabled(bus, slot, SoundConstants.EFFECT_ENABLED)
	return problems


## Sets how left and right reach the ears (AD-18; story 2.2 D5): writes Master's stereo effect's
## pan_pullout for `mode`. The one way to set it: the stereo tool measures through this, and the
## settings layer will call it (story 2.9), so what is measured is what a setting plays. install()
## always leaves NORMAL. Returns an empty string, or a `sound.effect_missing` line when Master's
## first effect is not that effect (the game's layout is not installed, or is broken): nothing is
## changed then.
static func set_stereo(mode: SoundConstants.Stereo) -> String:
	# Master is always bus 0, whatever layout is loaded.
	var effect: AudioEffectStereoEnhance = null
	if AudioServer.get_bus_effect_count(0) > 0:
		effect = AudioServer.get_bus_effect(0, 0) as AudioEffectStereoEnhance
	if effect == null:
		return "sound.effect_missing: bus '%s' has no AudioEffectStereoEnhance (effect 0); mono and the left/right swap cannot be set" \
				% SoundConstants.MASTER
	effect.pan_pullout = SoundConstants.STEREO_PAN_PULLOUT[mode]
	return ""


## Sets `player` up as every cry is played (story 2.1 D2). The engine's distance loss, distance
## filter and doppler are off: how loud a cry is at a distance is a rule (AD-6), and the engine
## only pans. The volume ceiling is raised so a clip's loudness gain is never capped.
static func configure_cry_player(player: AudioStreamPlayer3D) -> void:
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
	player.attenuation_filter_db = SoundConstants.CRY_PLAYER_DISTANCE_FILTER_DB
	player.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED
	player.max_db = SoundConstants.CRY_PLAYER_MAX_DB
	player.panning_strength = SoundConstants.CRY_PLAYER_PANNING_STRENGTH


## Sets `player` up as every sound with no place is played (story 2.5 D12; today the wind bed): on
## both ears alike, one stream at a time. The engine's defaults, written out so nothing depends on
## the engine keeping them. AmbienceAudio and the loudness tool both call it, so what is measured is
## what is played. The player's bus and volume are its caller's.
static func configure_unplaced_player(player: AudioStreamPlayer) -> void:
	player.mix_target = AudioStreamPlayer.MIX_TARGET_STEREO
	player.max_polyphony = SoundConstants.UNPLACED_PLAYER_POLYPHONY


## Sends cry slot `slot` into `level`'s room bus, as a cry taking the slot does (AD-5). Returns
## an empty string, or a `sound.bad_slot` line when `slot` is not a cry slot, is not in the layout
## loaded, or sits left of the level's bus: nothing is changed then. During a night CryAudio is
## the only caller (AD-51); outside one, the loudness tool and the cry gallery.
static func route_slot(slot: StringName, level: NightTypes.Level) -> String:
	if not SoundConstants.CRY_SLOTS.has(slot):
		return "sound.bad_slot: '%s' is not a cry slot (%s)" % [slot, ", ".join(PackedStringArray(SoundConstants.CRY_SLOTS))]
	var bus: int = AudioServer.get_bus_index(slot)
	if bus < 0:
		return "sound.bad_slot: '%s' is not in the bus layout loaded; the game's layout is not installed" % slot
	var send: StringName = SoundConstants.LEVEL_BUSES[level]
	if not sends_leftward(bus, send):
		return "sound.bad_slot: '%s' cannot send to '%s', which is not on its left" % [slot, send]
	AudioServer.set_bus_send(bus, send)
	return ""
