## The event trace (AD-29): with `--trace`, every NightEvent prints as one line: time, kind,
## who, where. A consumer of the night screen; debug only, so it may print.
##     godot --path game -- --start=night --trace --seed=7
class_name NightTrace
extends RefCounted

## The kinds the warden emits (the hands, story 1.4; the catch and the climb, story 1.5; the
## edging and the crossing, story 1.6): their "who" is `warden`.
const WARDEN_KINDS: Array[NightEvent.Kind] = [
	NightEvent.Kind.HOLD_STARTED, NightEvent.Kind.HOLD_CANCELLED, NightEvent.Kind.PLANK_STRIPPED,
	NightEvent.Kind.RAIL_STRIPPED, NightEvent.Kind.PLANK_RELAID, NightEvent.Kind.REFUSED,
	NightEvent.Kind.WARDEN_CAUGHT, NightEvent.Kind.WARDEN_CLIMBED, NightEvent.Kind.EDGING_STARTED,
	NightEvent.Kind.EDGING_ENDED, NightEvent.Kind.CROSSING_STARTED, NightEvent.Kind.CROSSING_ENDED,
]
## The kinds that carry a side and print it, as a rail action does (story 1.6: the beam edged along).
const SIDE_KINDS: Array[NightEvent.Kind] = [
	NightEvent.Kind.RAIL_STRIPPED, NightEvent.Kind.EDGING_STARTED, NightEvent.Kind.EDGING_ENDED,
]
## The kinds about one of the dead (story 2.2 D11): their "who" is `<kind id>#<dead id>`, but for
## SOUNDED (story 2.4), whose "who" is the sound, and for WARNING_HELD (story 2.5), whose "who" is
## the kind alone: the one it warns of has no id until the warning starts.
const DEAD_KINDS: Array[NightEvent.Kind] = [
	NightEvent.Kind.WARNING_STARTED, NightEvent.Kind.CRY_STARTED, NightEvent.Kind.WARNING_ENDED,
	NightEvent.Kind.SOUNDED, NightEvent.Kind.WARNING_HELD, NightEvent.Kind.HOOK_LANDED, NightEvent.Kind.CLIMBED_ON_DECK,
	NightEvent.Kind.DEAD_TOOK_BEAMS, NightEvent.Kind.DEAD_TOOK_GAP, NightEvent.Kind.DEAD_STEPPED, NightEvent.Kind.DEAD_FELL,
	NightEvent.Kind.DEAD_CROSSED,
]
## The ally's kinds (story 2.6 D8): their "who" is the line, followed by the warning the call is
## for, as that warning's own lines print it; a line with no warning prints the line alone.
const ALLY_KINDS: Array[NightEvent.Kind] = [NightEvent.Kind.ALLY_CALLED, NightEvent.Kind.ALLY_CALL_DROPPED]
## The toll's kinds (story 2.8 D7): the word each prints before its count. They have no "who" and no
## "where": the town's bell and the board are one each.
const TOLL_WORDS: Dictionary[NightEvent.Kind, String] = {NightEvent.Kind.BELL_STRUCK: "stroke", NightEvent.Kind.TALLY_CHALKED: "tally"}


func on_tick(events: Array[NightEvent], _sim: NightSim) -> void:
	for event: NightEvent in events:
		print(line(event))


## One event as `"%7.3f %-17s "` (time, kind) then who, where and, on REFUSED, the reason, each
## separated by a space; trailing spaces trimmed. Pure.
## Who: `warden` for the warden's kinds, followed by the event's id (the action) where it has one;
## `weight` for WEIGHT_LIFTED (story 1.5); none for a section's own kinds (creak, groan, fall); the
## event's id otherwise (the dead join with their stories). Where: `s3`, plus ` L` or ` R` when the
## event carries a side (a rail action: RAIL_STRIPPED, or a hand event whose id is `strip_rail`; an
## edging, story 1.6: the beam);
## `landing` for WARDEN_CLIMBED onto the landing (section 0). NIGHT_STARTED's line is kept exactly:
## `one_night seed=7` (AD-3), so any traced night can be run again with `--seed`; tools/ci.sh greps
## it.
## One of the dead (story 2.2 D11): who is its kind and id, `grappler#1`; where is its section, with
## the rail for a Grappler (`s3 L`), or its pier for a nest (`far pier`, `town pier`: an event
## carries no pier, so along 0.0 is the far one); a cry names its slot instead (`slot1`). The one
## who keeps coming back prints its rail as a Grappler does (`returner#4 s2 L`). SOUNDED (story 2.4
## D5) prints the sound, then where it comes from, as the architecture's example does:
## `rope_strained s3 L`. WARNING_HELD (story 2.5 D4) prints who without an id, then where:
## `diver s5`, `grappler s2 R`, `nest far pier`. The ally (story 2.6 D8): the line, then the warning
## it calls, who and where: `ally_below grappler#1 s2 L`, `ally_inside nest#3 far pier`; a line with
## no warning (the event's `dead_id` is 0: a nest's section is 0 too, so the id decides) prints the
## line alone, `lesson_open`. ALLY_CALL_DROPPED the same way. The toll (story 2.8 D7): `stroke 2`, the
## second of its toll; `tally 2`, the board now holds two (an event's amount is a float, printed whole).
static func line(event: NightEvent) -> String:
	var kind_name: String = NightEvent.Kind.find_key(event.kind)
	var parts: PackedStringArray = []
	if TOLL_WORDS.has(event.kind):
		return "%7.3f %-17s %s %d" % [event.t, kind_name, TOLL_WORDS[event.kind], roundi(event.amount)]
	if ALLY_KINDS.has(event.kind):
		parts.append(String(event.id))
		if event.dead_id != 0:
			parts.append(_dead_line(event))
		return "%7.3f %-17s %s" % [event.t, kind_name, " ".join(parts)]
	if DEAD_KINDS.has(event.kind):
		return ("%7.3f %-17s %s" % [event.t, kind_name, _dead_line(event)]).strip_edges(false, true)
	if WARDEN_KINDS.has(event.kind):
		parts.append("warden")
		if event.id != &"":
			parts.append(String(event.id))
	elif event.kind == NightEvent.Kind.WEIGHT_LIFTED:
		parts.append("weight")
	elif event.kind == NightEvent.Kind.NIGHT_STARTED:
		parts.append("%s seed=%d" % [event.id, event.seed])
	elif event.id != &"":
		parts.append(String(event.id))
	if event.section > 0:
		var where: String = "s%d" % event.section
		if event.kind in SIDE_KINDS or event.id == &"strip_rail":
			where += " L" if event.side == NightTypes.Side.LEFT else " R"
		parts.append(where)
	elif event.kind == NightEvent.Kind.WARDEN_CLIMBED:
		parts.append("landing")
	if event.kind == NightEvent.Kind.REFUSED:
		parts.append(NightTypes.Reason.find_key(event.reason))
	return ("%7.3f %-17s %s" % [event.t, kind_name, " ".join(parts)]).strip_edges(false, true)


## The line printed when the game leaves (Main.leave(), code review of story 2.2): no time (Main
## does not know the night's), the word `GAME_LEFT` in the kinds' column, and how many sound
## players were sounding, `sounding=1`. Not an event: nothing in the sim knows the game left.
## tools/ci.sh greps it. Pure.
static func leave_line(sounding: int) -> String:
	return "%7s %-17s sounding=%d" % ["", "GAME_LEFT", sounding]


## Who and where for a kind about one of the dead (DEAD_KINDS), and for the warning an ally's call
## is for.
static func _dead_line(event: NightEvent) -> String:
	var who: String = "%s#%d" % [NightTypes.dead_kind_id(event.dead_kind as NightTypes.DeadKind), event.dead_id]
	if event.kind == NightEvent.Kind.CRY_STARTED:
		return "%s slot%d" % [who, event.slot]
	if event.kind == NightEvent.Kind.SOUNDED:
		who = String(event.sound)
	if event.kind == NightEvent.Kind.WARNING_HELD:
		who = String(NightTypes.dead_kind_id(event.dead_kind as NightTypes.DeadKind))
	# Story 3.0: who crossed is in the town; a Grappler whose rail is not picked yet waits anywhere.
	if event.kind == NightEvent.Kind.DEAD_CROSSED:
		return "%s town, %d windows" % [who, roundi(event.amount)]
	if event.section == 0 and event.dead_kind != NightTypes.DeadKind.NEST:
		return "%s anywhere" % who
	if event.section == 0:
		return "%s %s pier" % [who, "far" if event.along == 0.0 else "town"]
	var where: String = "s%d" % event.section
	if event.dead_kind == NightTypes.DeadKind.GRAPPLER or event.dead_kind == NightTypes.DeadKind.RETURNER:
		where += " L" if event.side == NightTypes.Side.LEFT else " R"
	return "%s %s" % [who, where]
