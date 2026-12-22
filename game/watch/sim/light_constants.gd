## The rule numbers of light (story 2.7 D5). GDD values are starting values; tuning is a commit.
class_name LightConstants
extends RefCounted

## GDD Game Mechanics 6, GD-44: light reaches 4 m from the lantern the warden carries, in metres,
## measured flat; exactly 4 m is lit. (A hung lantern's 5 m arrives with epic 4.) The drawn light is
## sized from this number (LanternView), never the other way round.
const CARRIED_REACH: float = 4.0
