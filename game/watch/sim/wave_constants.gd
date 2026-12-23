## The waves' rule numbers (AD-9: one constants script per system). The wave's own length and the
## start of its lull are not here: they are a night's content, on its NightDef (story 2.5 D2).
class_name WaveConstants
extends RefCounted

## GDD Game Mechanics 1, GD-57, AD-7: two warnings never start within this many seconds of each
## other, so each start can be heard as its own. Counted from the last warning that started, not
## from the last that was due (WaveRules.tick()).
const WARNING_GAP_S: float = 1.5
## GD-24: the town bell's strokes in a toll come this far apart, in seconds, so they can be counted
## (tuned at gate 2). The same number as WARNING_GAP_S and another rule: neither follows the other.
const TOLL_GAP_S: float = 1.5
## Code review of story 2.8: the most waves a night may toll. So many strokes stand on the slate of the
## ally's board (SpanGeometry.TALLY_BOARD_SIZE; a test lays them there); the next one would hang beside it.
const TOLLED_WAVES_MAX: int = 8
