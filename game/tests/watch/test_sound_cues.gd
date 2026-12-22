## The sound-and-cue table (story 2.2 AC 5; D14; AD-45): every sound the game can play is a row,
## and every row names its visual cue. The suite fails if a row has an empty cue id, or if the
## sim can emit a sound id that has no row. The rows are written out here. Story 2.4 (D7) added the
## tune and the straining rope, and what the clips column means for a sound that is not a level's
## cry: `<folder>/<what>`. Story 2.5 (D8) added the wind, the first row whose cue is not a pointer.
## Story 2.6 (D2, D11, D14) added the ally's six lines: on the Ally bus, their cue the caption, of
## the class "shown in every cue mode".
extends TestCase

## D14: [sound id, clips, bus, cue id, cue class].
const ROWS: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"cry_above", "cries/above", &"Above", &"fog_swirls", NightTypes.Cue.POINTER],
	[&"cry_inside", "cries/inside", &"Inside", &"dust_falls", NightTypes.Cue.POINTER],
	# Story 2.4 D7: the tune through the level below's bus, its rail's ropes swaying; the straining
	# rope dry on Bridge, the architecture's own example row.
	[&"tune", "tune/phrase", &"Below", &"ropes_sway", NightTypes.Cue.POINTER],
	[&"rope_strained", "bridge/strain", &"Bridge", &"ropes_shake", NightTypes.Cue.POINTER],
	# Story 2.5 D8 (Sonlm, 2026-12-10): the wind on Ambience; its cue is the fog's own drift, of the
	# class "the event itself, seen where light falls".
	[&"wind", "ambience/wind", &"Ambience", &"fog_drifts", NightTypes.Cue.PHYSICAL],
	# Story 2.6 D14: the clips column keeps the line's whole id, so a file says which line it is.
	[&"ally_below", "ally/ally_below", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"ally_above", "ally/ally_above", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"ally_inside", "ally/ally_inside", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_open", "ally/lesson_open", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_yes", "ally/lesson_yes", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
	[&"lesson_again", "ally/lesson_again", &"Ally", &"caption", NightTypes.Cue.ALWAYS],
]


func _test_the_rows() -> void:
	var ids: Array[StringName] = SoundCues.ids()
	_check("cues: the table has cry_below, cry_above, cry_inside, tune, rope_strained, wind and the ally's six lines",
			ids == [&"cry_below", &"cry_above", &"cry_inside", &"tune", &"rope_strained", &"wind", &"ally_below", &"ally_above",
			&"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"], str(ids))
	_check("cues: the table has twelve rows", SoundCues.ROWS.size() == 12, str(SoundCues.ROWS.size()))
	for want: Array in ROWS:
		var id: StringName = want[0]
		_check("cues: %s has a row" % id, SoundCues.has(id))
		var row: Array = SoundCues.row(id)
		_check("cues: %s is [%s, %s, %s, %s, %s]" % [id, want[0], want[1], want[2], want[3], NightTypes.Cue.find_key(want[4])],
				row == want, str(row))
	_check("cues: a made-up id has no row", not SoundCues.has(&"cry_nowhere") and SoundCues.row(&"cry_nowhere").is_empty()
			and not SoundCues.has(&""))


func _test_no_row_is_incomplete() -> void:
	# AC 5: a row with an empty cue id fails the suite; so does an empty sound id, clips or bus, a
	# sound id used twice, a bus the layout does not have, or a class that is not a NightTypes.Cue.
	var seen: Dictionary[StringName, bool] = {}
	for id: StringName in SoundCues.ids():
		var row: Array = SoundCues.row(id)
		_check("cues: %s's row has five columns" % id, row.size() == 5, str(row))
		if row.size() != 5:
			continue
		_check("cues: %s's sound id is a StringName, not empty, and its key" % id, row[0] is StringName and row[0] == id
				and id != &"")
		_check("cues: %s is listed once" % id, not seen.has(id))
		seen[id] = true
		_check("cues: %s names its clips" % id, row[1] is String and not (row[1] as String).is_empty())
		_check("cues: %s's bus is one of the game's buses" % id, row[2] is StringName
				and SoundConstants.BUS_ORDER.has(row[2]), str(row[2]))
		_check("cues: %s's cue id is not empty" % id, row[3] is StringName and row[3] != &"", str(row[3]))
		_check("cues: %s's cue class is a NightTypes.Cue" % id, row[4] is int and NightTypes.Cue.values().has(row[4]),
				str(row[4]))
	_check("cues: every row was looked at", seen.size() == ROWS.size(), str(seen.keys()))


func _test_every_cry_the_sim_can_emit_has_a_row() -> void:
	# AC 5: the sim's sound ids are plain StringNames, and CueRules and LightRules read their rows, so each
	# is tied to its row here; and each level's cry row agrees with where the library and the buses put that
	# level. Since story 2.4 a cry's sound is its kind's (D4): the three level cries, written out by
	# kind, and the returner's tune.
	var level_cries: Dictionary[NightTypes.DeadKind, Array] = {
		NightTypes.DeadKind.GRAPPLER: [NightTypes.Level.BELOW, &"cry_below", "cries/below"],
		NightTypes.DeadKind.DIVER: [NightTypes.Level.ABOVE, &"cry_above", "cries/above"],
		NightTypes.DeadKind.NEST: [NightTypes.Level.INSIDE, &"cry_inside", "cries/inside"],
	}
	var levels: Dictionary[NightTypes.Level, bool] = {}
	for kind: NightTypes.DeadKind in level_cries:
		var level: NightTypes.Level = level_cries[kind][0]
		levels[level] = true
		var id: StringName = DeadRules.cry_sound(kind)
		_check("cues: %s's cry is %s, and it has a row" % [NightTypes.DeadKind.find_key(kind), level_cries[kind][1]],
				id == level_cries[kind][1] and SoundCues.has(id), str(id))
		if not SoundCues.has(id):
			continue
		var row: Array = SoundCues.row(id)
		_check("cues: %s's clips are %s" % [id, level_cries[kind][2]], row[1] == level_cries[kind][2]
				and row[1] == "cries/%s" % NightTypes.level_id(level), str(row[1]))
		_check("cues: %s's clips folder is the library's for that level" % id,
				SoundConstants.CRY_ROOT.get_base_dir().path_join(row[1]) + "/" == WatchCryLibrary.new().folder_for(level),
				WatchCryLibrary.new().folder_for(level))
		_check("cues: %s's bus is that level's" % id, row[2] == SoundConstants.LEVEL_BUSES[level], str(row[2]))
		_check("cues: %s is a level's cry" % id, SoundCues.is_level_cry(id))
	_check("cues: every level is covered here", levels.size() == NightTypes.Level.size())


func _test_every_sound_of_a_warning_has_a_row() -> void:
	# Story 2.4 D2, D7: every kind's cry and every later sound of its warning is a row; the tune goes
	# through the bus of the returner's own level (below, as a whisper goes; AD-17).
	var ticks: NightTicks = NightTicks.new()
	var named: Dictionary[StringName, bool] = {}
	for kind: NightTypes.DeadKind in NightTypes.DeadKind.values():
		var label: String = NightTypes.DeadKind.find_key(kind)
		_check("cues: %s's cry has a row" % label, SoundCues.has(DeadRules.cry_sound(kind)), str(DeadRules.cry_sound(kind)))
		named[DeadRules.cry_sound(kind)] = true
		for entry: Array in DeadRules.warning_sounds(kind, ticks):
			_check("cues: %s's later sound %s has a row" % [label, entry[1]], SoundCues.has(entry[1]))
			named[entry[1]] = true
	# The three cries, the tune and the rope: every row but the wind (story 2.5) and the ally's lines
	# (story 2.6: the six ids written out) is a sound some warning names (until other sounds join the
	# table with their stories).
	var lines: Array[StringName] = [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]
	_check("cues: the warnings name five sounds: every row of the table but the wind and the ally's six lines", named.size() == 5
			and not named.has(&"wind") and SoundCues.ids().all(
			func(id: StringName) -> bool: return named.has(id) or id == &"wind" or lines.has(id)), str(named.keys()))
	_check("cues: the returner's cry is the tune, through the level below's bus",
			DeadRules.cry_sound(NightTypes.DeadKind.RETURNER) == &"tune"
			and DeadRules.level_of(NightTypes.DeadKind.RETURNER) == NightTypes.Level.BELOW
			and SoundCues.row(&"tune")[SoundCues.BUS] == SoundConstants.LEVEL_BUSES[NightTypes.Level.BELOW]
			and SoundCues.row(&"tune")[SoundCues.BUS] == &"Below")
	_check("cues: the rope's name is the sim's own", DeadRules.ROPE_SOUND == &"rope_strained")
	_check("cues: the rope is not on a level's bus", not SoundConstants.LEVEL_BUSES.values().has(SoundCues.row(&"rope_strained")[SoundCues.BUS])
			and SoundCues.row(&"rope_strained")[SoundCues.BUS] == SoundConstants.BRIDGE)
	# D7: which rows are a level's cry (a folder of the cry library), and which name their clips.
	_check("cues: the tune and the rope are not a level's cry; a made-up id is not one either",
			not SoundCues.is_level_cry(&"tune") and not SoundCues.is_level_cry(&"rope_strained")
			and not SoundCues.is_level_cry(&"cry_nowhere") and not SoundCues.is_level_cry(&""))
	for id: StringName in [&"tune", &"rope_strained"]:
		var clips: String = SoundCues.row(id)[SoundCues.CLIPS]
		_check("cues: %s's clips are <folder>/<what>, outside the cry folders" % id, clips.get_slice_count("/") == 2
				and not clips.begins_with("cries/") and not clips.get_slice("/", 0).is_empty()
				and not clips.get_slice("/", 1).is_empty(), clips)


func _test_the_wind() -> void:
	# Story 2.5 D8: the bed's row. Ambience is a bus of the game's layout; the wind has no level and
	# is no cry; its clips are a folder and a name, as every sound's that is not a level's cry.
	var row: Array = SoundCues.row(&"wind")
	_check("wind: it has a row", row.size() == 5, str(row))
	if row.size() != 5:
		return
	_check("wind: its bus is Ambience, a bus of the game's layout", row[SoundCues.BUS] == &"Ambience"
			and SoundConstants.AMBIENCE == &"Ambience" and SoundConstants.BUS_ORDER.has(&"Ambience"), str(row[SoundCues.BUS]))
	_check("wind: Ambience is no level's bus", not SoundConstants.LEVEL_BUSES.values().has(row[SoundCues.BUS]))
	_check("wind: its clips are ambience/wind", row[SoundCues.CLIPS] == "ambience/wind", str(row[SoundCues.CLIPS]))
	_check("wind: its cue is fog_drifts, of the class PHYSICAL", row[SoundCues.CUE] == &"fog_drifts"
			and row[SoundCues.CUE_CLASS] == NightTypes.Cue.PHYSICAL, "%s %s" % [row[SoundCues.CUE], row[SoundCues.CUE_CLASS]])
	# Story 2.6 D11: the ally's lines brought the third class, "shown in every cue mode".
	# Story 2.7 D7: and the last two classes of the architecture's table.
	_check("wind: the cue classes POINTER, PHYSICAL and ALWAYS are three different values of five",
			NightTypes.Cue.size() == 5 and NightTypes.Cue.POINTER != NightTypes.Cue.PHYSICAL
			and NightTypes.Cue.ALWAYS != NightTypes.Cue.POINTER and NightTypes.Cue.ALWAYS != NightTypes.Cue.PHYSICAL,
			str(NightTypes.Cue.keys()))
	_check("wind: it is not a level's cry", not SoundCues.is_level_cry(&"wind"))
	_check("wind: the bed the night plays is this row", AmbienceAudio.BED == &"wind" and SoundCues.has(AmbienceAudio.BED))
	_check("wind: no kind of the dead cries it", NightTypes.DeadKind.values().all(
			func(kind: NightTypes.DeadKind) -> bool: return DeadRules.cry_sound(kind) != &"wind"))


func _test_the_allys_lines() -> void:
	# Story 2.6 D2, D8, D11: every sound an ALLY_CALLED can carry is a row: the line that calls each
	# level, and every line of the ally's table (a StartState can ask for any by name). Each is on the
	# Ally bus, its cue the caption, shown in every cue mode; and no other row is on that bus.
	for level: NightTypes.Level in NightTypes.Level.values():
		var line: StringName = AllyRules.call_line(level)
		_check("cues: the call of level %s has a row" % NightTypes.Level.find_key(level), SoundCues.has(line), str(line))
	_check("cues: the ally has six lines", AllyLines.ids().size() == 6, str(AllyLines.ids()))
	for line: StringName in AllyLines.ids():
		_check("cues: the line %s has a row" % line, SoundCues.has(line))
		if not SoundCues.has(line):
			continue
		var row: Array = SoundCues.row(line)
		_check("cues: %s is on the Ally bus, with the cue `caption` of the class ALWAYS" % line, row[SoundCues.BUS] == &"Ally"
				and row[SoundCues.BUS] == SoundConstants.ALLY and row[SoundCues.CUE] == &"caption"
				and row[SoundCues.CUE_CLASS] == NightTypes.Cue.ALWAYS, str(row))
		_check("cues: %s's clips are ally/%s: the file carries the line's whole id" % [line, line],
				row[SoundCues.CLIPS] == "ally/%s" % line, str(row[SoundCues.CLIPS]))
		_check("cues: %s is not a level's cry" % line, not SoundCues.is_level_cry(line))
	var on_ally: Array[StringName] = []
	for id: StringName in SoundCues.ids():
		if SoundCues.row(id)[SoundCues.BUS] == &"Ally":
			on_ally.append(id)
	_check("cues: every row on the Ally bus is a line of the ally's", on_ally == AllyLines.ids(), str(on_ally))
	_check("cues: the Ally bus loses nothing with distance, and is not a bus of sounds with no place",
			SoundConstants.NO_DISTANCE_LOSS_BUSES == [&"Ally"] and not SoundConstants.UNPLACED_BUSES.has(&"Ally"),
			str(SoundConstants.NO_DISTANCE_LOSS_BUSES))
	# D13 (Sonlm, 2026-12-16): a line is as loud as a near cry: 0 LU from a cry's loudness.
	for line: StringName in [&"ally_below", &"ally_above", &"ally_inside", &"lesson_open", &"lesson_yes", &"lesson_again"]:
		_check("cues: %s sits 0 LU from a cry's loudness" % line, SoundConstants.SOUND_LEVEL_LU.get(line, -99.0) == 0.0,
				str(SoundConstants.SOUND_LEVEL_LU.get(line, -99.0)))


func _test_who_draws_each_cue() -> void:
	# Story 2.7: every cue id a row names is drawn by the cue views, or by another, or is in the list of
	# those not drawn yet, written out. A new row whose cue nobody draws fails here.
	var by_cue_views: Array[StringName] = [&"ropes_shake", &"ropes_sway", &"fog_swirls", &"dust_falls"]
	var by_another: Array[StringName] = [&"caption"]
	# The fog's own drift: the fog is epic 7's.
	var not_yet: Array[StringName] = [&"fog_drifts"]
	var named: Dictionary[StringName, bool] = {}
	for id: StringName in SoundCues.ids():
		var cue: StringName = SoundCues.row(id)[SoundCues.CUE]
		named[cue] = true
		_check("cues: %s's cue %s has someone who draws it, or is known to be undrawn" % [id, cue],
				by_cue_views.has(cue) or by_another.has(cue) or not_yet.has(cue))
	_check("cues: and every cue on those lists is named by a row", named.size() == 6, str(named.keys()))
	_check("cues: the cue views say they draw those four", CueViews.CUES == by_cue_views, str(CueViews.CUES))
	_check("cues: no row is of the classes PHYSICAL_GLOW and EVERYWHERE_ONLY yet", SoundCues.ids().all(func(id: StringName) -> bool:
			return not [NightTypes.Cue.PHYSICAL_GLOW, NightTypes.Cue.EVERYWHERE_ONLY].has(SoundCues.row(id)[SoundCues.CUE_CLASS])))
