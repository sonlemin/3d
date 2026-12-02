## The cry slots' rule numbers (AD-9). The sim cannot name the sound side's constants (boundary 1),
## so its count is its own; a test ties it to the number of cry slot buses.
class_name VoiceConstants
extends RefCounted

## GD-57, AD-5: four cries at most sound at once, each in a slot of its own. A warning holds one
## for its whole length (AD-7).
const CRY_SLOT_COUNT: int = 4
