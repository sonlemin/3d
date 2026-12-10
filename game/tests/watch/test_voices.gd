## The cry slots (story 2.2 AC 1, 7; D9; AD-5, AD-7, GD-57): four slots; a warning takes the
## lowest free one when it starts and holds it until its WARNING_ENDED. Since story 2.5 a warning
## due with all four held waits for one (and no two warnings start within 90 ticks of each other):
## the gate's own tests are test_waves.gd's; here, which slot each start gets. Spec values written
## out: four slots (GD-57); 1.5 s between two starts (90 ticks); a Grappler's warning 360 ticks, a
## Diver's 480, a nest's 2400 (GDD).
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const FAR: NightTypes.Pier = NightTypes.Pier.FAR
const TOWN: NightTypes.Pier = NightTypes.Pier.TOWN
const CRY: NightEvent.Kind = NightEvent.Kind.CRY_STARTED


func _night(entries: Array[WarningStart]) -> NightSim:
	var start: StartState = StartState.new()
	start.warnings = entries
	return _sim_with(_def_with(start), 1)


## tick -> the slot of each CRY_STARTED of that tick, over the next `ticks` ticks.
func _slots_by_tick(sim: NightSim, ticks: int) -> Dictionary[int, Array]:
	var out: Dictionary[int, Array] = {}
	for i: int in ticks:
		var tick: int = sim.tick
		for event: NightEvent in sim.advance():
			if event.kind == CRY:
				if not out.has(tick):
					out[tick] = []
				out[tick].append(event.slot)
	return out


func _test_four_slots() -> void:
	# GD-57: four cries at most. The sim's own count, tied to the sound side's buses here (the sim
	# cannot name SoundConstants).
	_check("voices: the sim has 4 cry slots", VoiceConstants.CRY_SLOT_COUNT == 4, str(VoiceConstants.CRY_SLOT_COUNT))
	_check("voices: as many as the sound side has cry slot buses", VoiceConstants.CRY_SLOT_COUNT == SoundConstants.CRY_SLOTS.size())
	var sim: NightSim = _night([])
	_check("voices: a night starts with all four free", sim.voices.values() == [0, 0, 0, 0] and sim.voices.slot_count() == 4,
			str(sim.voices.values()))
	_check("voices: a slot outside 1 to 4 has no holder", sim.voices.holder(0) == 0 and sim.voices.holder(5) == 0
			and sim.voices.holder(-1) == 0)


func _test_the_lowest_free_slot() -> void:
	# Three warnings due on tick 0 start 90 ticks apart (story 2.5) and hold 1, 2 and 3: a Grappler
	# from 0 to 360, a Diver from 90 to 570, a nest from 180 to 2580. A warning due on 361 finds 1 and
	# 4 free and gets 1; one due on 481 finds only 4 free.
	var sim: NightSim = _night([WarningStart.grappler(1, LEFT, 0), WarningStart.diver(2, 0), WarningStart.nest(FAR, 0),
			WarningStart.grappler(3, LEFT, 361), WarningStart.grappler(4, LEFT, 481)])
	# Story 2.4: a warning's later cries come in its own slot: the Diver's second shriek on 312 (90 +
	# 222) in slot 2. (The nest's second sob comes on 636, and a Grappler's rope is not a cry.)
	var slots: Dictionary[int, Array] = _slots_by_tick(sim, 500)
	_check("voices: the lowest free slot is given, and a freed slot is given again",
			slots == {0: [1], 90: [2], 180: [3], 312: [2], 361: [1], 481: [4]}, str(slots))
	_check("voices: the table names each holder (the fourth of the dead in 1, the Diver in 2, the nest in 3, the fifth in 4)",
			sim.voices.values() == [4, 2, 3, 5], str(sim.voices.values()))
	_check("voices: no fault", _faults.total() == 0, str(_faults.codes()))


func _test_held_for_the_whole_warning() -> void:
	# A Grappler's warning begun on tick 30 of 360 ticks: its slot reads held after tick 389 and
	# free after tick 390 (AD-33: begun on T, done on T + N).
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 30)])
	_advance(sim, 30)
	_check("voices: free before the warning starts", sim.voices.holder(1) == 0)
	sim.advance()
	_check("voices: held from its first tick, by dead 1", sim.voices.holder(1) == 1)
	_advance(sim, 359)
	_check("voices: still held after tick 389", sim.tick == 390 and sim.voices.holder(1) == 1)
	sim.advance()
	_check("voices: free after tick 390", sim.voices.holder(1) == 0)


func _test_the_tick_a_slot_comes_free() -> void:
	# D10: a warning due on the very tick another ends (T + N) finds that slot still held (step 5
	# runs before step 6); one due on T + N + 1 gets it. A Grappler from 30 ends on 390.
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 30), WarningStart.grappler(4, LEFT, 390)])
	var slots: Dictionary[int, Array] = _slots_by_tick(sim, 400)
	_check("voices: due on T + N it gets slot 2", slots == {30: [1], 390: [2]}, str(slots))
	sim = _night([WarningStart.grappler(3, LEFT, 30), WarningStart.grappler(5, LEFT, 391)])
	slots = _slots_by_tick(sim, 400)
	_check("voices: due on T + N + 1 it gets slot 1", slots == {30: [1], 391: [1]}, str(slots))
	# All three in one night (story 2.5): the one due on 391 comes one tick after a start, waits
	# until 480, and by then slot 1 is long free.
	sim = _night([WarningStart.grappler(3, LEFT, 30), WarningStart.grappler(4, LEFT, 390),
			WarningStart.grappler(5, LEFT, 391)])
	slots = _slots_by_tick(sim, 500)
	_check("voices: due on 30, 390 and 391 they start on 30, 390 and 480, in slots 1, 2 and 1", slots == {30: [1], 390: [2],
			480: [1]}, str(slots))


func _test_a_fifth_waits() -> void:
	# Story 2.5 (D1): four warnings hold 1 to 4 (two nests, a Diver and a Grappler, due on 0, 10, 20
	# and 30, starting 90 ticks apart: 0, 90, 180, 270). A fifth due on 40 is no fault: it waits, and
	# nothing is heard of it until a slot is free.
	var entries: Array[WarningStart] = [WarningStart.nest(FAR, 0), WarningStart.nest(TOWN, 10), WarningStart.diver(2, 20),
			WarningStart.grappler(3, LEFT, 30), WarningStart.grappler(4, LEFT, 40), WarningStart.grappler(5, LEFT, 600)]
	var sim: NightSim = _night(entries)
	var slots: Dictionary[int, Array] = _slots_by_tick(sim, 300)
	_check("voices: four warnings hold slots 1 to 4, each taken as it starts", slots == {0: [1], 90: [2], 180: [3], 270: [4]}
			and sim.voices.values() == [1, 2, 3, 4], "%s %s" % [slots, sim.voices.values()])
	_check("voices: with all four held, a slot outside 1 to 4 still has no holder", sim.voices.holder(0) == 0
			and sim.voices.holder(5) == 0 and sim.voices.holder(-1) == 0 and sim.voices.holder(4) == 4 and sim.voices.holder(1) == 1,
			"%d %d" % [sim.voices.holder(0), sim.voices.holder(5)])
	# Code review of story 2.5: the allocator itself, asked with every slot held, gives 0 and changes
	# nothing. The gate never asks then (it reads free_slot() first); a deck cry without a slot will
	# (epic 3).
	_check("voices: take() with all four held gives no slot and the table does not change", VoiceRules.take(9, sim) == 0
			and sim.voices.values() == [1, 2, 3, 4], str(sim.voices.values()))
	_check("voices: the fifth has no id, no slot and is not among the dead: it waits", sim.dead.size() == 4
			and sim.next_dead_id == 5 and sim.waves.held.size() == 1 and sim.waves.held[0].section == 4)
	# The Grappler of 270 ends on 630, so its slot 4 is taken on 631; the Diver of 180 ended on 660,
	# and the sixth, due on 600, starts 90 ticks after 631 in its slot 3. Meanwhile the held warnings
	# cry on in their own slots: the Diver's second shriek on 402 (slot 3), the nests' second sobs on
	# 456 (slot 1) and 546 (slot 2).
	var later: Dictionary[int, Array] = _slots_by_tick(sim, 500)
	_check("voices: the fifth takes the slot the Grappler freed, on the tick after; the sixth the Diver's",
			later == {402: [3], 456: [1], 546: [2], 631: [4], 721: [3]}, str(later))
	_check("voices: the table names the fifth in slot 4 and the sixth in slot 3", sim.voices.values() == [1, 2, 6, 5]
			and sim.dead_by_id(5) != null and sim.dead_by_id(5).section == 4 and sim.dead_by_id(6) != null
			and sim.dead_by_id(6).section == 5, str(sim.voices.values()))
	_check("voices: no fault: a warning with no slot waits", _faults.total() == 0, str(_faults.codes()))


func _test_release_of_a_bad_slot() -> void:
	# A release of a slot outside 1 to 4, or of one that is free, is voice.bad_slot: nothing changes.
	var sim: NightSim = _night([WarningStart.grappler(3, LEFT, 0)])
	sim.advance()
	_expect_begin()
	VoiceRules.release(0, sim)
	VoiceRules.release(5, sim)
	VoiceRules.release(2, sim)
	_expect_end("voices: releasing slot 0, slot 5 or a free slot is voice.bad_slot", [["ERROR", "voice.bad_slot", 1]])
	_check("voices: all three were counted, and the table did not change", _faults.count(&"voice.bad_slot") == 3
			and sim.voices.values() == [1, 0, 0, 0], str(sim.voices.values()))


func _test_the_table_is_a_base_fact() -> void:
	# VoiceState.values() is what the checksum takes: one holder per slot, in slot order.
	# The nest starts on 0, the Diver 90 ticks later (story 2.5).
	var sim: NightSim = _night([WarningStart.nest(FAR, 0), WarningStart.diver(2, 90)])
	_advance(sim, 91)
	_check("voices: values() is the holder of each slot, in order", sim.voices.values() == [1, 2, 0, 0],
			str(sim.voices.values()))
	_check("voices: each of the dead knows its slot, and the table names it back", sim.dead.size() == 2
			and sim.dead[0].slot == 1 and sim.dead[1].slot == 2 and sim.voices.holder(sim.dead[1].slot) == sim.dead[1].id)
