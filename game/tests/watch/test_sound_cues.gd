## The sound-and-cue table (story 2.2 AC 5; D14; AD-45): every sound the game can play is a row,
## and every row names its visual cue. The suite fails if a row has an empty cue id, or if the
## sim can emit a sound id that has no row. The rows are written out here.
extends TestCase

## D14: [sound id, clips, bus, cue id, cue class].
const ROWS: Array[Array] = [
	[&"cry_below", "cries/below", &"Below", &"ropes_shake", NightTypes.Cue.POINTER],
	[&"cry_above", "cries/above", &"Above", &"fog_swirls", NightTypes.Cue.POINTER],
	[&"cry_inside", "cries/inside", &"Inside", &"dust_falls", NightTypes.Cue.POINTER],
]


func _test_the_rows() -> void:
	var ids: Array[StringName] = SoundCues.ids()
	_check("cues: the table has cry_below, cry_above and cry_inside", ids == [&"cry_below", &"cry_above", &"cry_inside"],
			str(ids))
	for want: Array in ROWS:
		var id: StringName = want[0]
		_check("cues: %s has a row" % id, SoundCues.has(id))
		var row: Array = SoundCues.row(id)
		_check("cues: %s is [%s, %s, %s, %s, POINTER]" % [id, want[0], want[1], want[2], want[3]], row == want, str(row))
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
	# AC 5: the sim's sound ids are plain StringNames (it cannot name this table), so each is tied
	# to its row here; and each cry row agrees with where the library and the buses put that level.
	var folders: Dictionary[NightTypes.Level, String] = {NightTypes.Level.BELOW: "cries/below",
			NightTypes.Level.ABOVE: "cries/above", NightTypes.Level.INSIDE: "cries/inside"}
	_check("cues: every level is covered here", folders.size() == NightTypes.Level.size())
	for level: NightTypes.Level in folders:
		var id: StringName = DeadRules.cry_sound(level)
		_check("cues: %s's cry, %s, has a row" % [NightTypes.Level.find_key(level), id], SoundCues.has(id))
		if not SoundCues.has(id):
			continue
		var row: Array = SoundCues.row(id)
		_check("cues: %s's clips are %s" % [id, folders[level]], row[1] == folders[level]
				and row[1] == "cries/%s" % NightTypes.level_id(level), str(row[1]))
		_check("cues: %s's clips folder is the library's for that level" % id,
				SoundConstants.CRY_ROOT.get_base_dir().path_join(row[1]) + "/" == WatchCryLibrary.new().folder_for(level),
				WatchCryLibrary.new().folder_for(level))
		_check("cues: %s's bus is that level's" % id, row[2] == SoundConstants.LEVEL_BUSES[level], str(row[2]))
