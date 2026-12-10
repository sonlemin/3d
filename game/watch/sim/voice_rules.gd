## The voice allocator (AD-5, AD-7, AD-32; story 2.2 D9): which cry holds which slot is a rule,
## because it decides what is heard. A warning takes the lowest free slot when it starts and holds
## it until its WARNING_ENDED. Since story 2.5 a warning with no free slot waits (WaveRules.tick()
## asks free_slot() before it starts one). A deck cry cut or skipped for a warning is epic 3's.
class_name VoiceRules
extends RefCounted


## Pure: the lowest free slot of `voices`, 1 to 4; 0 when all are held.
static func free_slot(voices: VoiceState) -> int:
	for slot: int in range(1, voices.slot_count() + 1):
		if voices.holder(slot) == 0:
			return slot
	return 0


## Gives `dead_id` the lowest free slot and returns it; 0 when all are held, and nothing changes.
## A warning never asks with all four held: the gate starts one only when free_slot() gives a slot.
static func take(dead_id: int, sim: NightSim) -> int:
	var slot: int = free_slot(sim.voices)
	if slot > 0:
		sim.voices.set_holder(slot, dead_id)
	return slot


## Frees `slot`. A slot outside 1 to 4, or one that is free already, is `voice.bad_slot`: nothing
## changes.
static func release(slot: int, sim: NightSim) -> void:
	if not sim.voices.has_slot(slot) or sim.voices.holder(slot) == 0:
		sim.faults.report(&"voice.bad_slot", "release of slot %d, which is %s" % [slot,
				"free" if sim.voices.has_slot(slot) else "not a slot (1 to %d)" % sim.voices.slot_count()])
		return
	sim.voices.set_holder(slot, 0)
