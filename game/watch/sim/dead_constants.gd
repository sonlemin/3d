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
