## The rule numbers of the dead (AD-9). GDD values are starting values; tuning is a commit. In
## story 2.2 only the warnings' lengths: until story 2.4 a warning has its full length and only
## its first cry (story 2.2 D3), and 2.4 adds the rest of each inside these same lengths.
class_name DeadConstants
extends RefCounted

## GDD Game Mechanics 1 (warnings): a Grappler's warning lasts 6 s, from its whisper to the hook.
const GRAPPLER_WARNING_S: float = 6.0
## GDD Game Mechanics 1 (warnings): a Diver's warning lasts 8 s, from its first shriek to the dive.
const DIVER_WARNING_S: float = 8.0
## GDD Game Mechanics 1 (warnings): a nest's warning lasts 40 s, seven sobs, before it bursts.
const NEST_WARNING_S: float = 40.0
