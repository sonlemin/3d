## Every number and name of the game's sound setup (AD-9: one constants script per system): the
## bus order, each bus's send and volume, every value of every effect, and where the cry clips
## and their loudness table live. SoundSetup writes these onto the buses each time
## EngineGlobals.apply() runs, so the layout file's own values never matter (AD-51) and an edit
## in the editor's Audio panel is overwritten: change the constant.
##
## The room values are the ear test's (its trial_plan.gd BUS_FX and rear shadow, copied; IN-19
## and GDD Game Mechanics 1), so the levels sound as they did when gate 1 closed. Where the ear
## test left an engine default, the default is written out here, so nothing depends on the
## engine keeping it. After changing a slot or level value, measure the cries again:
## `tools/measure_watch_loudness.gd -- --write`, then `-- --verify`.
class_name SoundConstants
extends RefCounted

# --- Buses (AD-5) ---------------------------------------------------------------------------------

const MASTER: StringName = &"Master"
## Every cry ends here: the level buses send to it, and it sends to Master. Stream-safe sound
## will lift it (story 2.9).
const CRIES: StringName = &"Cries"
const AMBIENCE: StringName = &"Ambience"
const ALLY: StringName = &"Ally"
const BRIDGE: StringName = &"Bridge"
const TOWN: StringName = &"Town"
const HANDS: StringName = &"Hands"
const SCREENS: StringName = &"Screens"
## The hum of the name (epic 5). Its own bus, with a slot's two effects.
const HUM: StringName = &"Hum"

## Each level's room bus (AD-5). Keyed by the level, never by position: the enum's order, the
## buses' order and the order the ear hears them in are three different orders.
const LEVEL_BUSES: Dictionary[NightTypes.Level, StringName] = {
	NightTypes.Level.BELOW: &"Below",
	NightTypes.Level.ABOVE: &"Above",
	NightTypes.Level.INSIDE: &"Inside",
}
## The levels from the top down, as the ear and the cry folders list them: the order the library,
## the loudness tool and the cry gallery go through them. Nothing in play depends on it.
const LEVEL_ORDER: Array[NightTypes.Level] = [NightTypes.Level.ABOVE, NightTypes.Level.INSIDE, NightTypes.Level.BELOW]

## AD-5, GD-57: four cries at most sound at once, each through a bus of its own, so each has its
## own rear shadow and wound filter.
const CRY_SLOTS: Array[StringName] = [&"CrySlot1", &"CrySlot2", &"CrySlot3", &"CrySlot4"]
## AD-5, GD-57: at most three falling cries at once, outside the four.
const FALL_SLOTS: Array[StringName] = [&"FallSlot1", &"FallSlot2", &"FallSlot3"]

## How left and right reach the ears (AD-18; story 2.2 D5): as mixed, folded to mono, or swapped.
## The Mono sound and swap settings arrive with story 2.9; SoundSetup.set_stereo() is the one way
## to set the mode, and the stereo tool measures through it.
enum Stereo { NORMAL, MONO, SWAPPED }

## The whole layout, left to right (story 2.1 D7). A bus can only send to a bus on its left, or
## Godot quietly sends it to Master: so Cries is left of the level buses, and every slot is right
## of them.
const BUS_ORDER: Array[StringName] = [MASTER, CRIES, AMBIENCE, ALLY, BRIDGE, TOWN, HANDS, SCREENS, &"Above", &"Inside",
		&"Below", &"CrySlot1", &"CrySlot2", &"CrySlot3", &"CrySlot4", &"FallSlot1", &"FallSlot2", &"FallSlot3", HUM]

## Every bus rests at this volume (story 2.1 D7). Loudness is never balanced with a bus volume:
## each clip has its measured gain (GDD Technical Metrics, the 1 LU rule).
const BUS_VOLUME_DB: float = 0.0
## Every bus rests unmuted (story 2.1 D6; AD-51: whatever a night or the editor left is put back).
const BUS_MUTE: bool = false
## No bus rests soloed (story 2.1 D6): one soloed bus would silence all the others.
const BUS_SOLO: bool = false
## No bus rests with its effects bypassed (story 2.1 D6): a level bus bypassed has no room sound.
const BUS_BYPASS_EFFECTS: bool = false
## Every effect the game expects on a bus is switched on (story 2.1 D6).
const EFFECT_ENABLED: bool = true

# --- Effect values (story 2.1 D6) ------------------------------------------------------------------

# Each level's room is the ear test's, value for value (IN-19: the audio rules the ear test
# settled, where a level's room sound is atmosphere and not a cue; GDD Game Mechanics 1). A
# reverb's room size, damping, wet, dry, spread, hipass and predelay feedback are the engine's own
# 0-to-1 scales and carry no unit.

## Above is thin, open air: mostly what is above 1000 Hz (GDD Game Mechanics 1; IN-19).
const ABOVE_HIGH_PASS_HZ: float = 1000.0
## Inside is muffled, boxed in: mostly what is below 650 Hz, so it shares no middle band with
## above (GDD Game Mechanics 1; IN-19).
const INSIDE_LOW_PASS_HZ: float = 650.0
## Below is a cave: mostly what is below 2500 Hz, under the long echo (GDD Game Mechanics 1; IN-19).
const BELOW_LOW_PASS_HZ: float = 2500.0
## The engine's default resonance, which the ear test left on every filter (IN-19; story 2.1 D6).
const FILTER_RESONANCE: float = 0.5
## A filter's gain is used only by a shelf; 1.0 is 0 dB. The engine's default (story 2.1 D6).
const FILTER_GAIN: float = 1.0
## The engine's default slope, 6 dB per octave, which the ear test left on every filter (IN-19;
## story 2.1 D6).
const FILTER_SLOPE: AudioEffectFilter.FilterDB = AudioEffectFilter.FILTER_6DB

## Above's echo is almost dry: a small room (IN-19, the ear test's value).
const ABOVE_REVERB_ROOM_SIZE: float = 0.25
## Above's echo: half damped (IN-19).
const ABOVE_REVERB_DAMPING: float = 0.5
## Above's echo: hardly any of it is mixed in (IN-19).
const ABOVE_REVERB_WET: float = 0.06
## Above's own voice at full level (IN-19).
const ABOVE_REVERB_DRY: float = 1.0
## Above's echo begins 10 ms after the voice (IN-19).
const ABOVE_REVERB_PREDELAY_MS: float = 10.0
## Inside's echo is a tight box: a tiny room (IN-19, the ear test's value).
const INSIDE_REVERB_ROOM_SIZE: float = 0.08
## Inside's echo: heavily damped (IN-19).
const INSIDE_REVERB_DAMPING: float = 0.95
## Inside's echo: nearly half of what is heard (IN-19).
const INSIDE_REVERB_WET: float = 0.45
## Inside's own voice at full level (IN-19).
const INSIDE_REVERB_DRY: float = 1.0
## Inside's echo begins 3 ms after the voice, hardly any wait (IN-19).
const INSIDE_REVERB_PREDELAY_MS: float = 3.0
## Below's echo is the largest room there is (IN-19, the ear test's value).
const BELOW_REVERB_ROOM_SIZE: float = 1.0
## Below's echo: lightly damped, so its tail is long and bright (IN-19). Measured on 2026-11-29,
## it falls by about 6 dB a second after a clip ends.
const BELOW_REVERB_DAMPING: float = 0.15
## Below's echo: most of what is heard (IN-19).
const BELOW_REVERB_WET: float = 0.7
## Below's own voice pulled back under its echo (IN-19).
const BELOW_REVERB_DRY: float = 0.6
## Below's echo begins 120 ms after the voice, a long wait (IN-19).
const BELOW_REVERB_PREDELAY_MS: float = 120.0
## The engine's default spread, which the ear test never set on a reverb (IN-19; story 2.1 D6).
const REVERB_SPREAD: float = 1.0
## The engine's default: no high-pass on a reverb's echo, as in the ear test (IN-19; story 2.1 D6).
const REVERB_HIPASS: float = 0.0
## The engine's default predelay feedback, which the ear test never set (IN-19; story 2.1 D6).
const REVERB_PREDELAY_FEEDBACK: float = 0.4

## The rear shadow's high shelf (IN-19; the ear test's REAR_SHADOW_CUTOFF_HZ): a cry behind is
## duller above this. Each slot has its own shelf, so two cries are shadowed apart (AD-5).
const REAR_SHADOW_CUTOFF_HZ: float = 2000.0
## A slot's shelf at rest: 1.0 is 0 dB, no shadow. Story 2.2's CryAudio moves it per cry; the
## loudness table is measured with it here ("before the rear shadow", GDD validation 26).
const SLOT_SHELF_NEUTRAL_GAIN: float = 1.0
## A slot's low-pass at rest, above anything heard: no wound (GD-62). Story 2.2 moves it.
const SLOT_LOW_PASS_NEUTRAL_HZ: float = 20500.0

## AD-18: Master's stereo effect at rest: nothing changed. The normal mode is this same value.
const MASTER_PAN_PULLOUT: float = 1.0
## AD-18: Master's one effect is an AudioEffectStereoEnhance, and this is its `pan_pullout` for
## each stereo mode: each channel becomes the middle plus this times its distance from the middle,
## so 1 changes nothing, 0 puts the middle on both ears and -1 swaps them. The trial of 2026-12-02
## measured the swap as exact (the other side at the floor of the measurement); on every CI run
## tools/measure_watch_stereo.gd holds AC 6's marks: 20 dB or more between the channels, and the
## two within 0.5 dB in mono.
const STEREO_PAN_PULLOUT: Dictionary[Stereo, float] = {
	Stereo.NORMAL: MASTER_PAN_PULLOUT,
	Stereo.MONO: 0.0,
	Stereo.SWAPPED: -1.0,
}
## AD-18: Master's stereo effect delays no channel (the engine's default, written out).
const MASTER_TIME_PULLOUT_MS: float = 0.0
## AD-18: Master's stereo effect adds no surround (the engine's default, written out).
const MASTER_SURROUND: float = 0.0

## GDD Game Mechanics 1; IN-19 (the ear test's value): a cry straight behind is cut by this much
## above REAR_SHADOW_CUTOFF_HZ; half of it square to a side, none ahead (CryMix).
const REAR_SHADOW_TREBLE_DB: float = -10.0
## GDD Game Mechanics 1; IN-19 (the ear test's value): a cry straight behind is this much quieter
## overall; half of it square to a side, none ahead (CryMix).
const REAR_SHADOW_VOLUME_DB: float = -2.0
## Code review of story 2.2 (Sonlm, 2026-12-03; GDD wording owed, DW-62): within this flat distance
## of a cry's place, in metres, its side and its rear shadow fade together, to none at the point
## straight over or under it (CryMix.near_amount()). The engine pans by the flat direction alone,
## so without the fade a cry overhead flips from ear to ear within a step (measured: 80 dB between
## the channels 0.1 m beside the point under a shriek) and its shadow jumps with it. Beyond this
## distance nothing is changed. A starting value, to tune by ear.
const CRY_NEAR_FADE: float = 2.0
## GD-56, AD-6 (GDD Game Mechanics 1; story 2.3): a cry is this much quieter, in dB, for each metre
## between the listener and the cry along the span (3 dB per 5 m section). Height and sideways offset
## do not count. A rule of the game, in CryMix.distance_db(): the engine's own attenuation is off.
const DISTANCE_LOSS_DB_PER_METRE: float = -0.6
## GD-56, AD-6 (GDD Game Mechanics 1; story 2.3): the most a cry loses to distance, in dB. With
## DISTANCE_LOSS_DB_PER_METRE it is reached 25 m along, so everything farther is equally quiet (from
## the landing's centre on six sections: a cry of section 1 and the far pier's nest; a cry of
## section 2 comes from its middle, 24.5 m along, and is 14.7 dB down).
const DISTANCE_LOSS_MAX_DB: float = -15.0

# --- The cry player and the clips -------------------------------------------------------------------

## The ceiling on a cry player's volume_db, which the engine caps there (story 2.1 D2; AD-6: a
## cry's level is the game's to set). Well above any loudness gain (the ear test's ran from -12.3
## to +6.4 dB); the loudness tool fails on a gain above it.
const CRY_PLAYER_MAX_DB: float = 24.0
## Full stereo panning for a cry (story 2.1 D2; the project's 3d_panning_strength is 1.0 too):
## direction was the easy cue in the ear test (GD-4), and nothing may narrow it but CryMix's fade
## within CRY_NEAR_FADE of the point straight over or under a cry.
const CRY_PLAYER_PANNING_STRENGTH: float = 1.0
## The engine's distance filter on a cry player, in dB: 0 is off (story 2.1 D2; AD-6: how a cry
## changes with distance is a rule of the game, and the engine only pans).
const CRY_PLAYER_DISTANCE_FILTER_DB: float = 0.0
## A cry measured or auditioned "straight ahead at 0 m" (story 2.1 D3) is played this far in front
## of the listener, in metres. With the engine's attenuation off the distance changes nothing; it
## only has to be straight ahead, so the cry is centred.
const AUDITION_AHEAD: float = 1.0

## The game's own cry clips (AD-39): `<level id>/<freesound id>_<author>_<n>.wav` under this.
const CRY_ROOT: String = "res://audio/watch/cries"
## One gain per clip, written by tools/measure_watch_loudness.gd (story 2.1 D4).
const LOUDNESS_TABLE_PATH: String = "res://audio/watch/cries/loudness.json"
## Every cry clip's length (GD-71: a playing is one 4.3 s clip; 258 ticks). The warnings' timing
## assumes it (the sim's own copy is DeadConstants.CRY_CLIP_S; a test holds the two equal), and a
## test reads each clip.
const CRY_CLIP_S: float = 4.3

## Every sound of the game lives in a folder under this (project-context, Assets): the cries in
## `cries/<level>/`, and each other sound as `<folder>/<what>_<n>.wav`, where `<folder>/<what>` is
## its row's clips column in content/sound_cues.gd (story 2.4 D7). WatchSoundLibrary reads the
## folders that are not the cries'.
const SOUND_ROOT: String = "res://audio/watch"
## The name of a folder's loudness table (story 2.4 D8, D12): one gain per clip of that folder,
## the same shape as the cries' table, written by tools/measure_watch_loudness.gd.
const SOUND_TABLE_FILE: String = "loudness.json"
## Story 2.4 D11, D12: how far from a cry's loudness each sound that is not a level's cry sits, in
## LU: the loudness tool brings each of its clips to the cries' target plus this. The tune is a cry
## (FR21; GDD Technical Metrics, the 1 LU rule): 0. The straining rope is as loud as a cry at the
## same distance (Sonlm, 2026-12-03: it is part of a warning, and a warning must be heard for its
## whole length): 0. A sound the tool measures must have its number here.
##
## The wind (story 2.5 D11; Sonlm, 2026-12-10): -26. The rule is the floor below
## (ambience_floor_lu(): 23 LU under a cry straight ahead at 0 m), and it is held at the wind's
## loudest 3 s, not on average. The stand-in swells: its loudest 3 s are 1.78 LU over its whole 20 s
## loop (measured 2026-12-10), so at 26 under over the loop they sit about 24.2 under, 1.2 clear of
## the floor. The loudness tool fails if a swell comes closer than the floor.
##
## The ally's six lines (story 2.6 D13; Sonlm, 2026-12-16: "as loud as a near cry"): 0, measured
## through the Ally bus on a placed player straight ahead. With no distance loss
## (NO_DISTANCE_LOSS_BUSES) a line keeps that loudness anywhere on the span, so a cry 25 m away and
## behind is up to 17 dB under it.
##
## One stroke of the town bell (story 2.8 D10; Sonlm heard it at this level, 2026-12-22): -28.5. The
## floor is the wind's (ambience_floor_lu(): 23 LU), and it is held at the loudest 3 s of the longest
## toll, not at one stroke: a stroke rings for 4 s and the next comes 1.5 s later, so a toll of six is
## about 4.8 LU louder than one stroke. At -28.5 it sits about 23.7 under the cries' target. The
## loudness tool fails if a toll comes closer than the floor.
##
## Story 3.0's three (starting values, to tune by ear): a hook that lands 3 under a cry, a footfall 8 under, so that a
## crowd's walk does not cover a whisper; a trapdoor's drop as loud as a cry.
const SOUND_LEVEL_LU: Dictionary[StringName, float] = {
	&"tune": 0.0, &"rope_strained": 0.0, &"wind": -26.0, &"town_bell": -28.5,
	&"ally_below": 0.0, &"ally_above": 0.0, &"ally_inside": 0.0, &"lesson_open": 0.0, &"lesson_yes": 0.0, &"lesson_again": 0.0,
	&"hook_lands": -3.0, &"deck_step": -8.0, &"trapdoor_drops": 0.0,
}
## GDD Game Mechanics 1 (during the night; FR26): ambience sits at least this many dB under the
## quietest a cry can be.
const AMBIENCE_UNDER_QUIETEST_CRY_DB: float = 6.0
## Story 2.5 D12: the buses whose sounds have no place on the span (AD-17: the wind is given "by
## pan", not by a position). A sound on one of them is played on a plain AudioStreamPlayer set up
## by SoundSetup.configure_unplaced_player(), in the game and in the loudness tool alike: the same
## clip reads 3.0 dB louder there than on a placed player straight ahead (measured 2026-12-10). The
## hands' and the screens' buses join with their stories. The ally's does not: its voice has a
## place, the town pier (story 2.6 D12; Sonlm, 2026-12-16).
const UNPLACED_BUSES: Array[StringName] = [AMBIENCE]
## Story 2.6 D12: the buses whose placed sounds lose nothing with distance. The ally's voice comes
## from the town pier and turns with the head, at the same loudness anywhere on the span (Sonlm,
## 2026-12-16): SfxAudio leaves CryMix.distance_db() out for a sound whose row's bus is here. The
## town bell's bus since story 2.8 (R6: "it loses nothing with distance"): a stroke is as loud at the
## far pier as on the landing.
const NO_DISTANCE_LOSS_BUSES: Array[StringName] = [ALLY, TOWN]
## Story 2.5 D12: a sound with no place plays one stream at a time on its player (the engine's
## default, written out: a second play() starts it over).
const UNPLACED_PLAYER_POLYPHONY: int = 1
## Story 2.4 D10: how many placed players SfxAudio has for the sounds that are not cries. At most six
## sound at once: two ropes (each 1.7 s, and warnings start 1.5 s apart), one line of the ally's, and
## three strokes of the town bell (each rings for 4 s, 1.5 s apart: story 2.8 D9); eight leaves room
## for the placed sounds of later stories. When all are sounding, the one that started first is reused.
const SFX_PLAYER_COUNT: int = 8

# --- What each bus holds ------------------------------------------------------------------------------

## One effect of a bus: its engine class, and every property it has with the value to write.
const ABOVE_EFFECTS: Array[Dictionary] = [
	{"class": &"AudioEffectHighPassFilter", "values": {&"cutoff_hz": ABOVE_HIGH_PASS_HZ, &"resonance": FILTER_RESONANCE,
			&"gain": FILTER_GAIN, &"db": FILTER_SLOPE}},
	{"class": &"AudioEffectReverb", "values": {&"room_size": ABOVE_REVERB_ROOM_SIZE, &"damping": ABOVE_REVERB_DAMPING,
			&"spread": REVERB_SPREAD, &"hipass": REVERB_HIPASS, &"dry": ABOVE_REVERB_DRY, &"wet": ABOVE_REVERB_WET,
			&"predelay_msec": ABOVE_REVERB_PREDELAY_MS, &"predelay_feedback": REVERB_PREDELAY_FEEDBACK}},
]
const INSIDE_EFFECTS: Array[Dictionary] = [
	{"class": &"AudioEffectLowPassFilter", "values": {&"cutoff_hz": INSIDE_LOW_PASS_HZ, &"resonance": FILTER_RESONANCE,
			&"gain": FILTER_GAIN, &"db": FILTER_SLOPE}},
	{"class": &"AudioEffectReverb", "values": {&"room_size": INSIDE_REVERB_ROOM_SIZE, &"damping": INSIDE_REVERB_DAMPING,
			&"spread": REVERB_SPREAD, &"hipass": REVERB_HIPASS, &"dry": INSIDE_REVERB_DRY, &"wet": INSIDE_REVERB_WET,
			&"predelay_msec": INSIDE_REVERB_PREDELAY_MS, &"predelay_feedback": REVERB_PREDELAY_FEEDBACK}},
]
const BELOW_EFFECTS: Array[Dictionary] = [
	{"class": &"AudioEffectLowPassFilter", "values": {&"cutoff_hz": BELOW_LOW_PASS_HZ, &"resonance": FILTER_RESONANCE,
			&"gain": FILTER_GAIN, &"db": FILTER_SLOPE}},
	{"class": &"AudioEffectReverb", "values": {&"room_size": BELOW_REVERB_ROOM_SIZE, &"damping": BELOW_REVERB_DAMPING,
			&"spread": REVERB_SPREAD, &"hipass": REVERB_HIPASS, &"dry": BELOW_REVERB_DRY, &"wet": BELOW_REVERB_WET,
			&"predelay_msec": BELOW_REVERB_PREDELAY_MS, &"predelay_feedback": REVERB_PREDELAY_FEEDBACK}},
]
## A cry slot, a falling-cry slot and Hum: the rear shadow's shelf, then the wound's low-pass, both
## at rest. The same list for every one, so a measurement through one slot holds for all.
const SLOT_EFFECTS: Array[Dictionary] = [
	{"class": &"AudioEffectHighShelfFilter", "values": {&"cutoff_hz": REAR_SHADOW_CUTOFF_HZ, &"resonance": FILTER_RESONANCE,
			&"gain": SLOT_SHELF_NEUTRAL_GAIN, &"db": FILTER_SLOPE}},
	{"class": &"AudioEffectLowPassFilter", "values": {&"cutoff_hz": SLOT_LOW_PASS_NEUTRAL_HZ, &"resonance": FILTER_RESONANCE,
			&"gain": FILTER_GAIN, &"db": FILTER_SLOPE}},
]
## Master: the one stereo effect (AD-18; story 2.2), at rest. Mono and the swap are this effect's
## pan_pullout and nothing else.
const MASTER_EFFECTS: Array[Dictionary] = [
	{"class": &"AudioEffectStereoEnhance", "values": {&"pan_pullout": MASTER_PAN_PULLOUT,
			&"time_pullout_ms": MASTER_TIME_PULLOUT_MS, &"surround": MASTER_SURROUND}},
]
## Cries and the six plain buses hold no effect.
const NO_EFFECTS: Array[Dictionary] = []


## Story 2.5 D11: how far under a cry straight ahead at 0 m (what the loudness table measures)
## ambience must stay, in LU, so that it is AMBIENCE_UNDER_QUIETEST_CRY_DB under the quietest a cry
## can be: a cry at the distance cap and straight behind. 6 + 15 + 2 = 23 with the GDD's numbers.
## Worked out, not written a second time: tuning the cap or the shadow moves the floor with it.
static func ambience_floor_lu() -> float:
	return AMBIENCE_UNDER_QUIETEST_CRY_DB - DISTANCE_LOSS_MAX_DB - REAR_SHADOW_VOLUME_DB


## The effects `bus` must hold, in order.
static func effects_of(bus: StringName) -> Array[Dictionary]:
	if bus == LEVEL_BUSES[NightTypes.Level.ABOVE]:
		return ABOVE_EFFECTS
	if bus == LEVEL_BUSES[NightTypes.Level.INSIDE]:
		return INSIDE_EFFECTS
	if bus == LEVEL_BUSES[NightTypes.Level.BELOW]:
		return BELOW_EFFECTS
	if CRY_SLOTS.has(bus) or FALL_SLOTS.has(bus) or bus == HUM:
		return SLOT_EFFECTS
	if bus == MASTER:
		return MASTER_EFFECTS
	return NO_EFFECTS


## Where `bus` sends at rest (story 2.1 D7). The level buses send to Cries; so does every slot and
## Hum until a cry takes it (SoundSetup.route_slot()); everything else sends to Master.
static func send_of(bus: StringName) -> StringName:
	if LEVEL_BUSES.values().has(bus) or CRY_SLOTS.has(bus) or FALL_SLOTS.has(bus) or bus == HUM:
		return CRIES
	return MASTER
