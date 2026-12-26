## Show-me setups (AD-56): `--show=<name>` puts Sonlm in exactly the situation a manual check
## needs. One row per setup: a name, what it shows, the builder of its NightDef and, since story
## 1.7, the screen it opens (the night or planning). Since story 2.1 a setup can also open the cry
## gallery, a debug page that is not a night: such a row has no builder and no NightDef (story 2.1
## D1; AD-56's "a setup is a small NightDef" does not hold for it). Since story 2.2 a night's
## StartState can place warnings with their start ticks (cry_turn, cry_rooms; cry_distance since
## story 2.3). Since story 2.4 a warning plays its whole score, and four setups play one kind of
## warning each (warning_grappler, warning_diver, warning_nest, warning_tune); the three older cry
## setups ask for each warning's first cry only (WarningStart.with_first_cry_only(), D6), because
## they were timed around single cries and the numbers measured for them rest on that. Since story
## 2.5 a night can have a timetable (four_warnings: five warnings due inside 3 s, through the gate),
## every night plays the wind, and the seven listening setups of stories 2.2 to 2.4 play none until
## their speaker listens are in (NO_BED; DW-75). Since story 2.6 every night has the ally (each is
## built from NightDefs.one_night(): Sonlm, 2026-12-16), a StartState can have the ally say a line on
## a tick, and two setups are about the ally: ally_calls (waves 1 to 3 call every warning, wave 4 on
## only what is not faced) and caption (the six lines in turn, with the forearm raised). Since story
## 2.7 every night is dim and the warden carries a lantern in it, but for gate_cues; three setups are
## about the cues (lantern_cues, gate_cues, cues_everywhere); and the ten listening setups run in Ears
## only, so no sign shows in them (EARS_ONLY; Sonlm, 2026-12-22). Since story 2.8 the town's bell tolls the
## waves of every night, but for those same ten (def_of(); Sonlm, 2026-12-22), and one setup is about the
## toll and its tally (toll).
##     godot --path game -- --show=span_counts
##     godot --path game -- --show=list
class_name ShowSetups
extends RefCounted


## The screens a setup can open. Main has the same names (OPEN_NIGHT, OPEN_PLANNING, OPEN_GALLERY).
const NIGHT: StringName = &"night"
const PLANNING: StringName = &"planning"
const GALLERY: StringName = &"gallery"
## The night whose whisper the debug tools pin to one clip (DebugTools.prepare_night()).
const CRY_TURN: StringName = &"cry_turn"
## The night whose whisper and whose shriek the debug tools pin to one clip each.
const CRY_DISTANCE: StringName = &"cry_distance"
## The night the debug tools open with the forearm raised and no key held (story 2.6 D20).
const CAPTION: StringName = &"caption"
## Story 2.5 D13 (Sonlm, 2026-12-10): the listening setups that play no wind. They were heard on
## headphones without a bed, and their laptop-speaker listens are owed in one sitting (DW-75): with
## the wind under them that sitting would have differed from the headphone listens in two ways at
## once. Since story 2.6 it differs in two anyway (the ally is in every night, these seven too:
## Sonlm, 2026-12-16), so whether they then also get the wind is Sonlm's to say at that sitting.
## DebugTools.prepare_night() keeps the bed silent for these. An exception to "the wind plays in
## every night" for that time: once the speaker listens are in, this list is emptied (and CI's step
## "a night leaves while a cry sounds", which runs cry_turn, must then ask for two sounding players).
const NO_BED: Array[StringName] = [CRY_TURN, &"cry_rooms", CRY_DISTANCE, &"warning_grappler", &"warning_diver",
		&"warning_nest", &"warning_tune"]
## Story 2.7 D3 (Sonlm, 2026-12-22): the ten setups that exist to judge a sound by ear. They run in the
## game's own cue mode Ears only, so no rope shakes, no slat or dust shows and the flame stands
## straight; their speaker listens are owed (DW-75). The lantern stays in the hand. For the ally Ears
## only is In the light, so its calls are as they were. DebugTools.prepare_night() queues the option.
## Story 2.8 D3 (Sonlm, 2026-12-22): the town's bell does not toll in them either; def_of() sees to it.
const EARS_ONLY: Array[StringName] = [CRY_TURN, &"cry_rooms", CRY_DISTANCE, &"warning_grappler", &"warning_diver",
		&"warning_nest", &"warning_tune", &"four_warnings", &"ambience", &"ally_calls"]
## The night the debug tools open in the cue mode Everywhere (story 2.7 D21).
const CUES_EVERYWHERE: StringName = &"cues_everywhere"

## Story 2.2 D15, cry_turn: the first whisper's tick, the ticks from one to the next (6.5 s: a
## Grappler's warning of 6 s, then half a second with the slot free), and how many there are (about
## 4 min 20 s; then silence). Debug values, not rules of play.
const TURN_FIRST_TICK: int = 30
const TURN_EVERY_TICKS: int = 390
const TURN_COUNT: int = 40
## Story 2.2 D15, cry_rooms: the first whisper's tick; the shriek 510 ticks after the whisper (the
## cave's echo is 26.7 to 37.5 dB under the clip 4 s after it ends, story 2.1); the sob 420 ticks
## after the shriek; the next round's whisper 420 after the sob; and how many rounds (about 4.5 min).
const ROOMS_FIRST_TICK: int = 30
const ROOMS_SHRIEK_AFTER_TICKS: int = 510
const ROOMS_SOB_AFTER_TICKS: int = 420
const ROOMS_ROUND_TICKS: int = 1350
const ROOMS_ROUNDS: int = 12
## Story 2.3 D7, cry_distance: the first whisper's tick; the ticks from one of the three whispers
## to the next (9.5 s: 5.2 s of quiet after a 4.3 s clip, a second more than cry_rooms leaves,
## because each whisper is quieter than the one before it and the cave's echo of the last one sits
## higher under it); the shriek 510 ticks after the far whisper; the last whisper 420 after the
## shriek; a round's length (43 s: the next round's first whisper 510 ticks after the last one);
## and how many rounds (4 min 18 s; then silence). Debug values, not rules of play.
const DISTANCE_FIRST_TICK: int = 30
const DISTANCE_WHISPER_EVERY_TICKS: int = 570
const DISTANCE_SHRIEK_AFTER_TICKS: int = 510
const DISTANCE_LAST_AFTER_TICKS: int = 420
const DISTANCE_ROUND_TICKS: int = 2580
const DISTANCE_ROUNDS: int = 6
## Story 2.3 D7, cry_distance: the sections of the three whispers, near to far from the landing
## (9.5, 19.5 and 29.5 m along from its centre), and the section of the shriek and the last whisper.
const DISTANCE_SECTIONS: Array[int] = [5, 3, 1]
const DISTANCE_PAIR_SECTION: int = 3
## Story 2.4 D16, the four warning setups: where the warden stands (mid-span on six sections,
## facing the far pier), the first warning's tick, and the section the rail warnings and the Diver
## come from (7.5 m along from the warden; its left rail is 18.4 degrees to the left, where a rail
## of section 3 would be 45). Debug values, not rules of play.
const WARNING_ALONG: float = 15.0
const WARNING_FIRST_TICK: int = 30
const WARNING_SECTION: int = 2
## warning_grappler: a round's ticks (10 s: the 6 s warning, then 4 s for the cave's echo) and the
## rounds (4 min 10 s; then silence).
const GRAPPLER_ROUND_TICKS: int = 600
const GRAPPLER_ROUNDS: int = 25
## warning_diver: a round's ticks (12 s: the 8 s warning, then 4 s) and the rounds (4 min).
const DIVER_ROUND_TICKS: int = 720
const DIVER_ROUNDS: int = 20
## warning_nest: a round's ticks (45 s: the 40 s warning, then 5 s) and the rounds (4.5 min).
const NEST_ROUND_TICKS: int = 2700
const NEST_ROUNDS: int = 6
## warning_tune: the returner's warning this long after the Grappler's start (10 s), a round's
## ticks (20 s) and the rounds (4 min).
const TUNE_AFTER_TICKS: int = 600
const TUNE_ROUND_TICKS: int = 1200
const TUNE_ROUNDS: int = 12
## Story 2.5 D14, four_warnings: a round is a wave of its timetable, this long in seconds (50 s: the
## nest's 40 s warning ends 43.5 s in, 6.5 s before the next round), with the lull from this second;
## how many rounds; the seconds of a round its five warnings are due on (all inside 3 s, so that
## four of them must wait: they start 0.5, 2.0, 3.5 and 5.0 s in, and the fifth 6.52 s in, when the
## first one's slot is free); and the section behind the warden that the Diver and the returner come
## from (the Grapplers come from WARNING_SECTION, ahead). Debug values, not rules of play.
const FOUR_WAVE_S: float = 50.0
const FOUR_LULL_FROM_S: float = 5.0
const FOUR_ROUNDS: int = 5
const FOUR_AT_S: Array[float] = [0.5, 1.0, 1.5, 2.0, 3.0]
const FOUR_SECTION_BEHIND: int = 5
## Story 2.5 D14, ambience: where the warden stands (mid section 1), the first whisper's tick (10 s
## of wind alone first), the ticks from one whisper to the next (15 s), and how many (4 min 10 s in
## all). The whisper comes from under the left rail of the span's last section, which the def names
## (AD-42; code review of story 2.5): 25 m along behind the warden on the one night's span, the
## distance cap and nearly the whole rear shadow, the quietest and dullest a cry can be. The wind's
## loop is 20 s, so the whispers fall on its seconds 10, 5, 0 and 15 in turn.
const AMBIENCE_ALONG: float = 2.5
const AMBIENCE_FIRST_TICK: int = 600
const AMBIENCE_EVERY_TICKS: int = 900
const AMBIENCE_COUNT: int = 16
## Story 2.6 D19, ally_calls: six waves of CALLS_WAVE_S with the lull from CALLS_LULL_FROM_S (the
## epic's text says four waves; six give three tries at each of the two things wave 4 is for, in 3
## minutes). Each wave: a Grappler under the left rail of WARNING_SECTION (ahead, 18 degrees to the
## left) CALLS_GRAPPLER_AT_S in, and a Diver over CALLS_SECTION_BEHIND (straight behind)
## CALLS_DIVER_AT_S in. Wave CALLS_NEST_WAVE also has a nest in the far pier (straight ahead)
## CALLS_NEST_AT_S in, so "In the walls!" is called once; its 40 s end a second before wave 4.
## Each wave begins with one whisper, so the fourth whisper is wave 4. Debug values, not rules.
const CALLS_WAVE_S: float = 30.0
const CALLS_LULL_FROM_S: float = 20.0
const CALLS_WAVES: int = 6
const CALLS_GRAPPLER_AT_S: float = 1.0
const CALLS_DIVER_AT_S: float = 10.0
const CALLS_NEST_AT_S: float = 19.0
const CALLS_NEST_WAVE: int = 2
const CALLS_SECTION_BEHIND: int = 5
## Story 2.6 D20, caption: the ally's six lines in table order, the first on CAPTION_FIRST_TICK and
## one every CAPTION_EVERY_TICKS (5 s: each caption shows 2 s, the long one 3 s, with a gap before
## the next), CAPTION_ROUNDS times over (4 minutes). The long line is said 960 ticks into each
## round's 1800 and shows until tick 1139 of it.
const CAPTION_FIRST_TICK: int = 60
const CAPTION_EVERY_TICKS: int = 300
const CAPTION_ROUNDS: int = 8
## Story 2.7 D21, the three cue setups: CUES_ROUNDS rounds of CUES_ROUND_TICKS (75 s; 6 min 15 s in
## all, then quiet under the wind), and the ticks of a round its warnings start on: a Grappler, a
## Diver, the one who keeps coming back, and a nest (its 40 s end on tick 4200 of the round).
## gate_cues also has a Grappler on CUES_DARK_AT, under a rail the gate's light does not reach.
const CUES_ROUND_TICKS: int = 4500
const CUES_ROUNDS: int = 5
const CUES_GRAPPLER_AT: int = 60
const CUES_DIVER_AT: int = 600
const CUES_DARK_AT: int = 960
const CUES_RETURNER_AT: int = 1260
const CUES_NEST_AT: int = 1800
## lantern_cues: the section just ahead of the warden (its middle is 2.5 m off along the span).
const CUES_NEAR_SECTION: int = 3
## cues_everywhere: the section of the two rail warnings (12.5 m ahead) and the Diver's (7.5 m behind).
const CUES_FAR_SECTION: int = 1
const CUES_BEHIND_SECTION: int = 5
## Story 2.8 D13, toll: how many waves toll, how long each is and from which second its lull is. The epic's
## text says waves of 50 s; at 20 the last toll ends 64.5 s in, so the whole check is one short run (Sonlm,
## 2026-12-22). Debug values, not rules of play.
const TOLL_WAVES: int = 4
const TOLL_WAVE_S: float = 20.0
const TOLL_LULL_FROM_S: float = 10.0


## Story 3.0, loop: how far past the trapdoor's edge the warden starts, in metres; the wave's length and the start of its
## lull; and the second each of the twelve warnings is due. Starting values, to tune after Sonlm has played it.
const LOOP_BESIDE_PIN: float = 1.0
const LOOP_WAVE_S: float = 120.0
const LOOP_LULL_FROM_S: float = 90.0
const LOOP_AT_S: Array[float] = [5.0, 14.0, 32.0, 34.0, 37.0, 54.0, 56.0, 58.0, 74.0, 76.0, 78.0, 80.0]

## name -> [description, builder () -> NightDef, screen]. A new setup is one more row. `list` is
## taken: `--show=list` lists the setups (a test checks no row uses it). A gallery row's builder is
## an empty Callable: it has no night.
static func _table() -> Dictionary[StringName, Array]:
	return {
		&"span_counts": ["sections at 8, 5, 4, 1 and 0 planks, seen from the landing", ShowSetups.span_counts, NIGHT],
		&"walk": ["walk the span and back from the landing (M1 of story 1.3)", ShowSetups.walk, NIGHT],
		&"walk_close": ["the span from mid-span: sections ahead at 5, 4 and 1 planks (M2, DW-31)", ShowSetups.walk_close,
				NIGHT],
		&"strip": ["strip planks and a rail, re-lay one, read the forearm (M1 of story 1.4)", ShowSetups.strip, NIGHT],
		&"forearm": ["12 planks and 3 ropes in hand; hold Tab on the landing (M2 of story 1.4)", ShowSetups.forearm, NIGHT],
		&"overload": ["section 4 at 4 planks with 3 weights; strip it from section 5 until it falls (M1 of story 1.5)",
				ShowSetups.overload, NIGHT],
		&"fall_under": ["stand on section 4 (4 planks, 3 weights) and strip it under you (M2 of story 1.5)",
				ShowSetups.fall_under, NIGHT],
		&"gaps": ["section 4 fallen, section 2 open; from section 5, cross the gap and edge round the open section, both ways (M1 of story 1.6)",
				ShowSetups.gaps, NIGHT],
		&"last_plank": ["on section 3 at 1 plank; strip it under you and edge toward the town, then re-lay it (M2 of story 1.6)",
				ShowSetups.last_plank, NIGHT],
		&"readout": ["the overhead read-out: sections at 8, 5, 0, fallen, 1 and 4 planks, section 2's left rail stripped (M1 of story 1.7)",
				ShowSetups.readout, PLANNING],
		&"readout_walk": ["the read-out's span on foot, from the landing (M2 of story 1.7)", ShowSetups.readout_walk, NIGHT],
		&"cry_gallery": ["every cry clip in turn, straight ahead at its measured gain (M1, M2 of story 2.1)", Callable(),
				GALLERY],
		CRY_TURN: ["one whisper repeating from under the left rail, a section ahead; turn through a full circle (M1 of story 2.2)",
				ShowSetups.cry_turn, NIGHT],
		&"cry_rooms": ["a whisper, a shriek and a sob in turn, all from ahead: the three rooms (M2 of story 2.2)",
				ShowSetups.cry_rooms, NIGHT],
		CRY_DISTANCE: ["from the landing: one whisper from under the rail of section 5, then 3, then 1; then a shriek over section 3 and a whisper under its rail (M1 and M2 of story 2.3)",
				ShowSetups.cry_distance, NIGHT],
		&"warning_grappler": ["from mid-span: a Grappler's whole warning from under the left rail of section 2, a whisper and then the straining rope, every 10 s (M1 of story 2.4)",
				ShowSetups.warning_grappler, NIGHT],
		&"warning_diver": ["from mid-span: a Diver's whole warning over section 2, two shrieks, every 12 s (M2 of story 2.4)",
				ShowSetups.warning_diver, NIGHT],
		&"warning_nest": ["from mid-span: a nest's whole warning from the far pier, seven sobs that quicken over 40 s, every 45 s (M3 of story 2.4)",
				ShowSetups.warning_nest, NIGHT],
		&"warning_tune": ["from mid-span: a Grappler's warning, then the warning of the one who keeps coming back (the tune, then the rope), both from under the left rail of section 2 (M4 of story 2.4)",
				ShowSetups.warning_tune, NIGHT],
		&"four_warnings": ["from mid-span, every 50 s: five warnings due inside 3 s (a Grappler ahead left, a Diver behind, a nest far ahead, the tune behind right, a Grappler ahead right); they start 1.5 s apart and the fifth when a place is free, over the wind (M1 of story 2.5)",
				ShowSetups.four_warnings, NIGHT],
		&"ambience": ["from section 1: the wind alone for 10 s, then every 15 s one whisper from far behind, under the left rail of section 6 (M2 of story 2.5)",
				ShowSetups.ambience, NIGHT],
		&"ally_calls": ["from mid-span, six waves of 30 s: a whisper ahead and then a shriek behind in each, seven sobs from far ahead from the second into the third; the ally calls each warning 2 s in for three waves, then only what you are not facing 4 s in (M1 to M5 of story 2.6)",
				ShowSetups.ally_calls, NIGHT],
		CAPTION: ["the ally's six lines in turn, one every 5 s, each a tone and its caption, over the wind; the forearm is raised, Tab lowers and raises it; the town's bell rings too, once as the night starts, twice at 2:00, three times at 4:00, four times at 6:00 (M6 to M9 of story 2.6)",
				ShowSetups.caption, NIGHT],
		&"lantern_cues": ["from mid-span with the lantern, every 75 s: a whisper from the left rail just ahead, a shriek over that section, the tune from its right rail, then 40 s of sobs from the far pier; each has its sign on the bridge where the lantern lights it; the ally calls each one, over the wind; the town's bell rings too, once as the night starts, twice at 2:00, three times at 4:00, four times at 6:00 (M1 to M8 of story 2.7)",
				ShowSetups.lantern_cues, NIGHT],
		&"gate_cues": ["on section 6 with no lantern, by the gate's light: the same four cries from that section and from the town pier behind you, and one whisper from section 5, which the light does not reach; the ally calls each one, over the wind; the town's bell rings too, once as the night starts, twice at 2:00, three times at 4:00, four times at 6:00 (M9 and M10 of story 2.7)",
				ShowSetups.gate_cues, NIGHT],
		CUES_EVERYWHERE: ["from mid-span with every sign shown everywhere (the setting for players who cannot rely on hearing): a whisper and the tune from section 1's rails, a shriek over section 5 behind you, sobs from the far pier; far signs glow faintly in the dark; the ally calls each one, over the wind; the town's bell rings too, once as the night starts, twice at 2:00, three times at 4:00, four times at 6:00 (M11 of story 2.7)",
				ShowSetups.cues_everywhere, NIGHT],
		&"toll": ["from mid-span, facing the far pier: the town's bell tolls four waves, one every 20 s from the moment the night opens, over the wind and nothing else; the ally chalks each on the board at the town end (M1 to M3 of story 2.8)",
				ShowSetups.toll, NIGHT],
		&"loop": ["the small playable loop (story 3.0): one wave of twelve Grapplers that climb up and walk to the town, a trapdoor ready on the section ahead, ropes in hand for a second; left mouse strikes its pin, right mouse held hauls it up, 1 held builds one; about 2 min 30 s",
				ShowSetups.loop, NIGHT],
	}


static func names() -> PackedStringArray:
	return PackedStringArray(_table().keys())


## The setup's night, or null when there is no setup of that name or the setup is not a night
## (the cry gallery). The night carries the setup's name, so NIGHT_STARTED, the trace and the
## playtest log never show it as a real night. A listening setup's night tolls nothing (story 2.8 D3): this
## is the one place every setup's def goes through, so no builder of theirs has to say it.
static func def_of(show_name: StringName) -> NightDef:
	var table: Dictionary[StringName, Array] = _table()
	if not table.has(show_name):
		return null
	var builder: Callable = table[show_name][1]
	if not builder.is_valid():
		return null
	var def: NightDef = builder.call()
	def.name = show_name
	if EARS_ONLY.has(show_name):
		def.tolled_waves = 0
	return def


## The screen the setup opens: NIGHT, PLANNING or GALLERY; empty when there is no setup of that name.
static func screen_of(show_name: StringName) -> StringName:
	var table: Dictionary[StringName, Array] = _table()
	return table[show_name][2] if table.has(show_name) else &""


## `show: <name>  <description>`, as `--show=list` prints it and tools/ci.sh reads it.
static func list_line(show_name: StringName) -> String:
	return "show: %s  %s" % [show_name, _table()[show_name][0]]


## M1 of story 1.2: from the landing the nearest sections are 8 (s6), 5, 4, 1, 0, 8.
static func span_counts() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = span_counts_start(def.section_count)
	return def


## span_counts' StartState, without the sections a shorter night does not have.
static func span_counts_start(section_count: int) -> StartState:
	var all: Dictionary[int, int] = {1: 8, 2: 0, 3: 1, 4: 4, 5: 5}
	var start: StartState = StartState.new()
	for section: int in all:
		if section <= section_count:
			start.planks[section] = all[section]
	return start


## M1 of story 1.3: the whole span can be walked (every section has a plank), and it passes the
## sparse sections up close. From the landing.
static func walk() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = walk_start()
	return def


## M2 of story 1.3 (DW-31): walk's planks, the warden mid section 5 (along 22.5) facing the far
## pier, so the sections ahead at 5 (s4), 4 (s3) and 1 (s2) planks are 2.5 to 17.5 m away.
static func walk_close() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = walk_start()
	def.start.warden_along = 22.5
	return def


## The planks of walk and walk_close: 8, 1, 4, 5, 8 and section 6 full.
static func walk_start() -> StartState:
	var start: StartState = StartState.new()
	start.planks = {1: 8, 2: 1, 3: 4, 4: 5, 5: 8}
	return start


## M1 of story 1.4: a full span, nothing in hand, the warden mid section 5 (along 22.5) facing
## the far pier: strip three planks and a rail, re-lay one, then raise the forearm.
static func strip() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.warden_along = 22.5
	return def


## M2 of story 1.4: 12 planks in hand (section 1 bare, section 2 at 4) and 3 ropes (both rails of
## section 1 and section 2's left), the warden on the landing. 12 reads as two crossed fives and 2.
static func forearm() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.planks = {1: 0, 2: 4}
	def.start.stripped_rails = [Vector2i(1, NightTypes.Side.LEFT), Vector2i(1, NightTypes.Side.RIGHT),
			Vector2i(2, NightTypes.Side.LEFT)]
	return def


## M1 of story 1.5: section 4 at 4 planks under 3 test weights (3 < 4: nothing happens until a
## strip), the warden on section 5 at along 20.4, 0.4 m from section 4, facing the far pier. The 4
## planks taken off start in hand.
static func overload() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.planks = {4: 4}
	def.start.weights = {4: 3}
	def.start.warden_along = 20.4
	return def


## M2 of story 1.5: the same section 4, the warden on it at along 19.2, 0.8 m from section 5: inside
## the 1.25 m end strip that weight_box() keeps clear, so they do not stand in a weight; the deck
## 0.6 m ahead (along 18.6) is clear and in reach.
static func fall_under() -> NightDef:
	var def: NightDef = overload()
	def.start.warden_along = 19.2
	return def


## M1 of story 1.6: section 4 fallen (a gap from the start; its parts lost) and section 2 open (its
## 8 planks start in hand), the warden mid section 5 (along 22.5) facing the far pier. Pushing on
## toward the far pier crosses the gap (8 s) onto section 3, then edges round section 2 (4 s) onto
## section 1; and back. Nothing starts a move by itself, so 120 untouched frames see none.
static func gaps() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.planks = {2: 0}
	def.start.fallen = [4]
	def.start.warden_along = 22.5
	return def


## M2 of story 1.6: section 3 at 1 plank (7 in hand), the warden on it at along 11.0, 1 m from
## section 2, facing the far pier: the deck ahead (about along 10.4) is in reach. Stripping it puts
## them on the side beam, edging toward the town (GD-68: 4 m left of 5, 3.2 s) onto section 4; from
## there, a plank re-laid on section 3 makes it walkable again.
static func last_plank() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.planks = {3: 1}
	def.start.warden_along = 11.0
	return def


## M1 of story 1.7, on the planning screen: mixed counts, an open section, a gap and a stripped
## rail, so every mark of the read-out is on screen at once. Strengths read 8, 5, 2, none, 1, 4.
static func readout() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = readout_start(def.section_count)
	return def


## M2 of story 1.7: readout's span as a night, the warden on the landing, so the read-out can be
## compared with the bridge on foot (left and right included).
static func readout_walk() -> NightDef:
	return readout()


## readout's StartState, without the sections a shorter night does not have: sections 2, 3, 5 and
## 6 at 5, 0, 1 and 4 planks (22 in hand), section 2's left rail stripped (1 rope in hand), section
## 4 fallen (its 8 planks and 2 ropes lost).
static func readout_start(section_count: int) -> StartState:
	var all: Dictionary[int, int] = {2: 5, 3: 0, 5: 1, 6: 4}
	var start: StartState = StartState.new()
	for section: int in all:
		if section <= section_count:
			start.planks[section] = all[section]
	if section_count >= 2:
		start.stripped_rails = [Vector2i(2, NightTypes.Side.LEFT)]
	if section_count >= 4:
		start.fallen = [4]
	return start


## M1 of story 2.2: a full span, the warden mid section 4 (along 17.5) facing the far pier. A
## Grappler's warning under the left rail of section 3 (5 m ahead, 2.5 m to the left), first on
## TURN_FIRST_TICK, then every TURN_EVERY_TICKS, TURN_COUNT times. The debug tools pin its whisper
## to one clip (DebugTools.prepare_night()), so "duller behind" is judged on one voice. Since story
## 2.3 (D9) the whisper plays a steady 3.0 dB down: it is 5 m along the span from the warden.
## Since story 2.4 (D6) each warning sounds its first cry only: no rope between the whispers.
static func cry_turn() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.warden_along = 17.5
	for i: int in TURN_COUNT:
		def.start.warnings.append(WarningStart.grappler(3, NightTypes.Side.LEFT, TURN_FIRST_TICK + TURN_EVERY_TICKS * i)
				.with_first_cry_only())
	return def


## M2 of story 2.2: a full span, the warden mid section 2 (along 7.5) facing the far pier, with all
## three places ahead, so the rear shadow hardly colours the rooms: none on the shriek and the sob,
## which are straight ahead, and on the whisper, whose rail is 26.6 degrees to the left, 0.53 dB
## above 2 kHz and 0.11 dB overall (code review of story 2.2). Each round: a whisper under
## the left rail of section 1, a shriek over section 1, a sob from the far pier. The rail and the
## deck are 5 m on along the span and the pier's edge 7.5 m: not one distance, as the epics word it.
## Since story 2.3 (D9) the distance loss applies here as in every night: the whisper and the
## shriek play 3.0 dB down and the sob 4.5 dB down. At most three slots are held at once.
## Since story 2.4 (D6) each warning sounds its first cry only: with whole warnings the sob would
## start inside the Diver's second shriek, and a nest's later sobs would sound over the next rounds.
static func cry_rooms() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.warden_along = 7.5
	for i: int in ROOMS_ROUNDS:
		var whisper: int = ROOMS_FIRST_TICK + ROOMS_ROUND_TICKS * i
		var shriek: int = whisper + ROOMS_SHRIEK_AFTER_TICKS
		def.start.warnings.append(WarningStart.grappler(1, NightTypes.Side.LEFT, whisper).with_first_cry_only())
		def.start.warnings.append(WarningStart.diver(1, shriek).with_first_cry_only())
		def.start.warnings.append(WarningStart.nest(NightTypes.Pier.FAR, shriek + ROOMS_SOB_AFTER_TICKS).with_first_cry_only())
	return def


## M1 and M2 of story 2.3: a full span, the warden on the landing's centre (the default start)
## facing the far pier. Each round: a Grappler's warning under the left rail of each of
## DISTANCE_SECTIONS in turn, near to far (the same whisper from 9.5, 19.5 and 29.5 m along: 5.7,
## 11.7 and 15.0 dB down, the last on the 15 dB cap, so the steps are 6.0 and 3.3 dB); then a
## Diver's over DISTANCE_PAIR_SECTION and a Grappler's under its left rail, both 19.5 m along (the
## same 11.7 dB down). The debug tools pin the whisper and the shriek to one clip each
## (DebugTools.prepare_night()): near, middle and far cannot be judged across four voices. At most
## two slots are held at once (the Diver's 8 s and the last whisper). Since story 2.4 (D6) each
## warning sounds its first cry only: the last whisper starts 420 ticks after the Diver, inside what
## would be its second shriek (ticks 222 to 480), which M2 of story 2.3 must not have.
static func cry_distance() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	for i: int in DISTANCE_ROUNDS:
		var tick: int = DISTANCE_FIRST_TICK + DISTANCE_ROUND_TICKS * i
		for section: int in DISTANCE_SECTIONS:
			def.start.warnings.append(WarningStart.grappler(section, NightTypes.Side.LEFT, tick).with_first_cry_only())
			tick += DISTANCE_WHISPER_EVERY_TICKS
		var shriek: int = tick - DISTANCE_WHISPER_EVERY_TICKS + DISTANCE_SHRIEK_AFTER_TICKS
		def.start.warnings.append(WarningStart.diver(DISTANCE_PAIR_SECTION, shriek).with_first_cry_only())
		def.start.warnings.append(WarningStart.grappler(DISTANCE_PAIR_SECTION, NightTypes.Side.LEFT,
				shriek + DISTANCE_LAST_AFTER_TICKS).with_first_cry_only())
	return def


## The start of the four warning setups (story 2.4 D16): a full span, the warden mid-span
## (WARNING_ALONG) facing the far pier. No clip is pinned in them: they play what the game plays.
static func _warning_start() -> StartState:
	var start: StartState = StartState.new()
	start.warden_along = WARNING_ALONG
	return start


## M1 of story 2.4: a Grappler's whole warning from under the left rail of WARNING_SECTION, first on
## WARNING_FIRST_TICK, then every GRAPPLER_ROUND_TICKS, GRAPPLER_ROUNDS times: a whisper, the
## straining rope 4.3 s later from the same place, 6 s in all. The rail is 7.5 m along (the whisper
## 4.55 dB down with its small shadow, the rope 4.50). The whisper's cave echo is still sounding
## when the dry rope starts: every below warning sounds so. One slot is held at a time.
static func warning_grappler() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	for i: int in GRAPPLER_ROUNDS:
		def.start.warnings.append(WarningStart.grappler(WARNING_SECTION, NightTypes.Side.LEFT,
				WARNING_FIRST_TICK + GRAPPLER_ROUND_TICKS * i))
	return def


## M2 of story 2.4: a Diver's whole warning over WARNING_SECTION (straight ahead, 7.5 m along, 4.5 dB
## down), every DIVER_ROUND_TICKS, DIVER_ROUNDS times: two shrieks, the second 3.7 s after the first
## and before it has ended, 8 s in all.
static func warning_diver() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	for i: int in DIVER_ROUNDS:
		def.start.warnings.append(WarningStart.diver(WARNING_SECTION, WARNING_FIRST_TICK + DIVER_ROUND_TICKS * i))
	return def


## M3 of story 2.4: a nest's whole warning from the far pier (straight ahead, 15 m along, 9.0 dB
## down), every NEST_ROUND_TICKS, NEST_ROUNDS times: seven sobs over 40 s, the quiet between them
## closing from 3.3 s to none.
static func warning_nest() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	for i: int in NEST_ROUNDS:
		def.start.warnings.append(WarningStart.nest(NightTypes.Pier.FAR, WARNING_FIRST_TICK + NEST_ROUND_TICKS * i))
	return def


## M4 of story 2.4: each round, a Grappler's warning from under the left rail of WARNING_SECTION and,
## TUNE_AFTER_TICKS later, the warning of the one who keeps coming back from under the same rail (a
## phrase of the tune, then the rope): so the tune is judged against a whisper with everything
## else equal. Every TUNE_ROUND_TICKS, TUNE_ROUNDS times.
static func warning_tune() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	for i: int in TUNE_ROUNDS:
		var whisper: int = WARNING_FIRST_TICK + TUNE_ROUND_TICKS * i
		def.start.warnings.append(WarningStart.grappler(WARNING_SECTION, NightTypes.Side.LEFT, whisper))
		def.start.warnings.append(WarningStart.returner(WARNING_SECTION, NightTypes.Side.LEFT, whisper + TUNE_AFTER_TICKS))
	return def


## M1 of story 2.5: a full span, the warden mid-span (WARNING_ALONG) facing the far pier, and a
## timetable: waves of FOUR_WAVE_S with the lull from FOUR_LULL_FROM_S, and in each of FOUR_ROUNDS
## waves five warnings due on FOUR_AT_S: a Grappler under the left rail of WARNING_SECTION (ahead, to
## the left), a Diver over FOUR_SECTION_BEHIND (behind and above), a nest in the far pier (far
## ahead), the one who keeps coming back under the right rail of FOUR_SECTION_BEHIND (behind, to the
## right) and a Grappler under the right rail of WARNING_SECTION (ahead, to the right). Through the
## gate they start on ticks 30, 120, 210, 300 and 391 of each wave: four of them say they wait
## (WARNING_HELD on 60, 90, 120 and 180), and the fifth starts on the tick after the first
## Grappler's slot is freed. No clip is pinned, and the wind plays under it.
static func four_warnings() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	def.wave_s = FOUR_WAVE_S
	def.lull_from_s = FOUR_LULL_FROM_S
	for i: int in FOUR_ROUNDS:
		var wave: int = i + 1
		def.timetable.append(TimetableEntry.grappler(wave, FOUR_AT_S[0], WARNING_SECTION, NightTypes.Side.LEFT))
		def.timetable.append(TimetableEntry.diver(wave, FOUR_AT_S[1], FOUR_SECTION_BEHIND))
		def.timetable.append(TimetableEntry.nest(wave, FOUR_AT_S[2], NightTypes.Pier.FAR))
		def.timetable.append(TimetableEntry.returner(wave, FOUR_AT_S[3], FOUR_SECTION_BEHIND, NightTypes.Side.RIGHT))
		def.timetable.append(TimetableEntry.grappler(wave, FOUR_AT_S[4], WARNING_SECTION, NightTypes.Side.RIGHT))
	return def


## M2 of story 2.5: a full span, the warden mid section 1 (AMBIENCE_ALONG) facing the far pier. The
## wind alone until AMBIENCE_FIRST_TICK; then a Grappler's warning under the left rail of the span's
## last section every AMBIENCE_EVERY_TICKS, AMBIENCE_COUNT times, its first cry only (no rope: the
## question is one whisper over the wind). The rail is 25 m along behind the warden: the whisper
## plays 17.0 dB down (the 15 dB cap and 2.0 of shadow) and 10.0 dB duller above 2 kHz. No clip is
## pinned.
static func ambience() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = StartState.new()
	def.start.warden_along = AMBIENCE_ALONG
	for i: int in AMBIENCE_COUNT:
		def.start.warnings.append(WarningStart.grappler(def.section_count, NightTypes.Side.LEFT,
				AMBIENCE_FIRST_TICK + AMBIENCE_EVERY_TICKS * i).with_first_cry_only())
	return def


## M1 to M5 of story 2.6: a full span, the warden mid-span (WARNING_ALONG) facing the far pier, and a
## timetable of CALLS_WAVES waves (the constants above say what each holds). Standing still and
## facing the far pier, the ally calls on ticks 180 and 720 (wave 1), 1980, 2520 and 3060 (wave 2),
## 3780 and 4320 (wave 3); from wave 4 the whispers ahead are faced and get no call, and the Divers
## behind are called at their 4 s marks, on 6240, 8040 and 9840. Whole warnings, no clip pinned,
## over the wind: it plays what a night plays. 3 minutes, then quiet under the wind.
static func ally_calls() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	def.wave_s = CALLS_WAVE_S
	def.lull_from_s = CALLS_LULL_FROM_S
	for i: int in CALLS_WAVES:
		var wave: int = i + 1
		def.timetable.append(TimetableEntry.grappler(wave, CALLS_GRAPPLER_AT_S, WARNING_SECTION, NightTypes.Side.LEFT))
		def.timetable.append(TimetableEntry.diver(wave, CALLS_DIVER_AT_S, CALLS_SECTION_BEHIND))
		if wave == CALLS_NEST_WAVE:
			def.timetable.append(TimetableEntry.nest(wave, CALLS_NEST_AT_S, NightTypes.Pier.FAR))
	return def


## M6 to M9 of story 2.6: a full span, the warden mid-span facing the far pier, no warning. The
## StartState has the ally say its six lines in table order, one every CAPTION_EVERY_TICKS,
## CAPTION_ROUNDS times: each a tone from the landing and its caption. The debug tools raise the
## forearm from the first tick with no key held (DebugTools.prepare_night(): the night is made a
## Press once night, in which Tab toggles the forearm), so the caption is seen beside it and a frame
## can be captured with both.
static func caption() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	var tick: int = CAPTION_FIRST_TICK
	for i: int in CAPTION_ROUNDS:
		for line: StringName in AllyLines.ids():
			def.start.lines.append(AllyLineStart.at(line, tick))
			tick += CAPTION_EVERY_TICKS
	return def


## M1 to M8 of story 2.7: a full span, the warden mid-span (WARNING_ALONG) facing the far pier with the
## lantern. Each round's rail warnings and Diver are at CUES_NEAR_SECTION: from where the warden starts
## its rails' points are 3.54 m off and its deck's middle 2.5 m, so all three are lit with no step
## taken, and the rails are dark after a step or two back toward the town. The nest is in the far
## pier, 15 m off: its dust shows once the warden is within 4 m of the span's far end.
static func lantern_cues() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	_add_cue_rounds(def.start, CUES_NEAR_SECTION, CUES_NEAR_SECTION, NightTypes.Pier.FAR)
	return def


## M9 and M10 of story 2.7: a full span, the warden on the middle of the last section (which the def
## names), facing the far pier, with no lantern: the gate's lamp is the only light. Each round's four
## warnings are on that section and in the town pier (behind the warden), all in the gate's light; and a
## Grappler on CUES_DARK_AT under the left rail of the section before it gets no sign.
static func gate_cues() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	var last: int = def.section_count
	def.carried_lantern = false
	def.start = StartState.new()
	def.start.warden_along = (last - 0.5) * SpanConstants.SECTION_LENGTH
	_add_cue_rounds(def.start, last, last, NightTypes.Pier.TOWN)
	for i: int in CUES_ROUNDS:
		def.start.warnings.append(WarningStart.grappler(last - 1, NightTypes.Side.LEFT, CUES_ROUND_TICKS * i + CUES_DARK_AT))
	return def


## M11 of story 2.7: lantern_cues with every sign out of the lantern's light: the rail warnings at
## CUES_FAR_SECTION, the Diver over CUES_BEHIND_SECTION, the nest in the far pier. The debug tools set the
## cue mode to Everywhere (DebugTools.prepare_night()), so each is drawn self-lit and the flame leans
## to the nearest cry anywhere.
static func cues_everywhere() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	_add_cue_rounds(def.start, CUES_FAR_SECTION, CUES_BEHIND_SECTION, NightTypes.Pier.FAR)
	return def


## M1 to M3 of story 2.8: a full span, the warden mid-span (WARNING_ALONG) facing the far pier, the town
## 15 m behind them, and TOLL_WAVES waves of TOLL_WAVE_S, each tolled. No warning and no line of the ally's:
## nothing sounds but the bell, over the wind. The tolls begin on ticks 0, 1200, 2400 and 3600; the last
## stroke is on 3870.
static func toll() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	def.start = _warning_start()
	def.wave_s = TOLL_WAVE_S
	def.lull_from_s = TOLL_LULL_FROM_S
	def.tolled_waves = TOLL_WAVES
	return def


## The rounds the three cue setups share: in each a Grappler under the left rail of `rails`, a Diver
## over `deck`, the one who keeps coming back under the right rail of `rails`, and a nest in `pier`.
static func _add_cue_rounds(start: StartState, rails: int, deck: int, pier: NightTypes.Pier) -> void:
	for i: int in CUES_ROUNDS:
		var tick: int = CUES_ROUND_TICKS * i
		start.warnings.append(WarningStart.grappler(rails, NightTypes.Side.LEFT, tick + CUES_GRAPPLER_AT))
		start.warnings.append(WarningStart.diver(deck, tick + CUES_DIVER_AT))
		start.warnings.append(WarningStart.returner(rails, NightTypes.Side.RIGHT, tick + CUES_RETURNER_AT))
		start.warnings.append(WarningStart.nest(pier, tick + CUES_NEST_AT))


## Story 3.0, the small playable loop: one wave of twelve Grapplers that arrive, each under a rail the night picks. A
## trapdoor is up on the section two before the last; the warden stands at its pin on the next one, whose two rails are
## stripped, as the last one's are: two ropes are in the trap and two in hand, enough for a second. They come one and
## one, then in threes and more, so that waiting for one more is a choice.
static func loop() -> NightDef:
	var def: NightDef = NightDefs.one_night()
	var last: int = def.section_count
	def.dead_arrive = true
	def.start = StartState.new()
	for n: int in [last - 1, last]:
		for side: NightTypes.Side in [NightTypes.Side.LEFT, NightTypes.Side.RIGHT]:
			def.start.stripped_rails.append(Vector2i(n, side))
	def.start.trapdoors = [last - 2]
	def.start.warden_along = (last - 2) * SpanConstants.SECTION_LENGTH + LOOP_BESIDE_PIN
	def.wave_s = LOOP_WAVE_S
	def.lull_from_s = LOOP_LULL_FROM_S
	def.tolled_waves = 1
	for at_s: float in LOOP_AT_S:
		def.timetable.append(TimetableEntry.grappler_anywhere(1, at_s))
	return def
