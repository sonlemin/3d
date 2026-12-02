## The slot table's base facts (AD-5, AD-7, AD-35): which of the dead holds each cry slot. Only
## VoiceRules changes it. Slots are 1 to VoiceConstants.CRY_SLOT_COUNT; 0 means none.
class_name VoiceState
extends RefCounted

## The dead id holding each slot, slot 1 first; 0 for a free slot.
var _holders: Array[int] = []


func _init() -> void:
	_holders.resize(VoiceConstants.CRY_SLOT_COUNT)
	_holders.fill(0)


func slot_count() -> int:
	return _holders.size()


## True when `slot` is one of the slots there are.
func has_slot(slot: int) -> bool:
	return slot >= 1 and slot <= _holders.size()


## The dead id holding `slot`; 0 when it is free, and for a slot that is not one.
func holder(slot: int) -> int:
	return _holders[slot - 1] if has_slot(slot) else 0


## For VoiceRules only: `dead_id` holds `slot` from now on (0 frees it). The caller has checked
## the slot.
func set_holder(slot: int, dead_id: int) -> void:
	_holders[slot - 1] = dead_id


## For NightSim.checksum(): the holder of each slot, in slot order.
func values() -> Array:
	var out: Array = []
	out.assign(_holders)
	return out
