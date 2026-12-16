## The ally's rule numbers (AD-9: one constants script per system; story 2.6 D3). GDD values are
## starting values; tuning is a commit. The facing rule's two numbers are the warden's
## (WardenConstants.FACING_WITHIN_DEG, FACING_NEAR): stories 2.9 to 2.11 ask the same question.
class_name AllyConstants
extends RefCounted

## GD-39; GDD Game Mechanics 8: the ally calls a warning's level 2 s after the warning starts.
const CALL_AFTER_S: float = 2.0
## GD-39: from wave 4 a warning is judged 4 s after it starts, and called only if the warden is not
## facing it then.
const LATE_CALL_AFTER_S: float = 4.0
## GDD Game Mechanics 8: a call that cannot start within 4 s of when it was due is dropped (one call
## at a time).
const DROP_AFTER_S: float = 4.0
## GD-39: in waves 1 to 3 every warning is called; from the wave after this one only those not faced.
const EVERY_WARNING_UNTIL_WAVE: int = 3
## UX-26: a caption stays for as long as its line plays and at least 2 s.
const CAPTION_MIN_S: float = 2.0
## EXPERIENCE.md, caption-line: at least 0.3 s between one caption going and the next coming.
const CAPTION_GAP_S: float = 0.3
