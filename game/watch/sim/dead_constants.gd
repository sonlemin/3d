## The rule numbers of the dead (AD-9). GDD values are starting values; tuning is a commit. Story
## 2.2 brought the warnings' lengths; story 2.4 the numbers of what each warning sounds inside its
## length (DeadRules.warning_sounds()). The one who keeps coming back has no length of its own: it
## "behaves as a Grappler" (GDD Game Mechanics 5) and uses GRAPPLER_WARNING_S (story 2.4 D1).
class_name DeadConstants
extends RefCounted

## GDD Game Mechanics 1 (warnings): a Grappler's warning lasts 6 s, from its whisper to the hook.
const GRAPPLER_WARNING_S: float = 6.0
## GDD Game Mechanics 1 (warnings): a Diver's warning lasts 8 s, from its first shriek to the dive.
const DIVER_WARNING_S: float = 8.0
## GDD Game Mechanics 1 (warnings): a nest's warning lasts 40 s, seven sobs, before it bursts.
const NEST_WARNING_S: float = 40.0
## GD-71; GDD Game Mechanics 1 (warnings): a cry clip lasts 4.3 s. The straining rope starts when
## the whisper's (or the tune's) clip ends, and a nest's next sob one clip and one gap after the
## sob before it. The sim's own copy: it cannot name SoundConstants.CRY_CLIP_S (boundary 1), and a
## test holds the two equal.
const CRY_CLIP_S: float = 4.3
## GDD Game Mechanics 1 (warnings): a Diver's second shriek starts 3.7 s after its first.
const DIVER_SECOND_SHRIEK_S: float = 3.7
## GDD Game Mechanics 1 (warnings): a nest sobs seven times before it bursts.
const NEST_SOB_COUNT: int = 7
## GDD Game Mechanics 1 (warnings): the quiet between a nest's first sob and its second is about
## 3.3 s; each quiet after it is a fifth of that shorter, down to none before the seventh sob
## (story 2.4 D3: 7 clips of 4.3 s and 3.3 s x (5 + 4 + 3 + 2 + 1) / 5 are the warning's 40 s).
const NEST_FIRST_GAP_S: float = 3.3
## GDD Game Mechanics 3, "A Grappler, step by step": from the hook's landing to the deck.
const GRAPPLER_HAUL_S: float = 6.0
## GDD Enemy Wave Design: a Grappler's walk, in metres a second.
const GRAPPLER_WALK_SPEED: float = 1.2
## GDD Game Mechanics 2: a Grappler along the side beams of an open section, and over the gap of a fallen one.
const GRAPPLER_EDGE_S: float = 12.0
const GRAPPLER_GAP_S: float = 12.0
## GD-20: the hooks a rail holds at most, counting a warning that has started under it.
const HOOKS_PER_RAIL: int = 2
## GDD Game Mechanics 2: the load of a Grappler, from the moment its hook lands.
const GRAPPLER_LOAD: float = 1.0
## GDD Win and Loss: the town's windows.
const TOWN_WINDOWS: int = 12
## Story 3.0: from one footfall on the deck to the next. A starting value (story 3.5 owns the footsteps).
const STEP_EVERY_S: float = 0.7
## Story 3.0, gray box: how far from the middle of the deck a Grappler walks, on the side it came up, and how fast it
## goes there from the edge, in metres a second.
const WALK_LANE_X: float = 1.2
const LANE_SPEED: float = 0.8
