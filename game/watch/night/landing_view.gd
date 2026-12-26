## The town's landing as the night draws it (AD-62; story 2.7 D17): the plain gate at its town edge,
## the gate's lamp and the lamp's light; and since story 2.8 the tally board with the ally beside it
## (D1, D12). Gray boxes until epic 7, every shape and place asked of SpanGeometry. The night look
## only: the plan look draws no landing, so nothing of this is under SpanView.
##
## A consumer of the night that reconciles with state every tick (AD-49): the board shows one stroke
## for each toll that has ended, and WaveRules.tallies_at() says from the clock how many that is. It
## reads no event, so a missed one cannot leave the board wrong. The tally is a cue like any other, of
## the class its row names (the town bell's: shown in every cue mode), so CueRules is asked, as the
## caption asks it. Nothing else here changes: the gate, the lamp and the ally stand as they are built.
##
## The light is drawn to end where the rule ends: LightRules.in_gate_light() says what is lit, and no
## rule reads this node. The board stands in that light; far down the span it cannot be read, and there
## the toll's count of rings says which wave it is (DW-31).
class_name LandingView
extends Node3D

## Gray box until epic 7: the gate's stone, lighter than the piers so its shape reads by its lamp.
const STONE_COLOR: Color = Color(0.3, 0.3, 0.3)
## Gray box: the lamp's cube, across; it stands on the lamp's place and is drawn unshaded.
const LAMP_SIZE: float = 0.2
## Gray-box look, tuned on frames: how strong the lamp's light is.
const LIGHT_ENERGY: float = 4.0

# --- The tally board and the ally (story 2.8 D1): gray-box sizes and colours as rendered for Sonlm's
# pick, 2026-12-22 ("Big board, with the ally"); not rules. All shaded: the gate's lamp lights them.

const SLATE_COLOR: Color = Color(0.07, 0.07, 0.075)
const WOOD_COLOR: Color = Color(0.2, 0.17, 0.14)
const CHALK_COLOR: Color = Color(0.92, 0.91, 0.86)
const ALLY_COLOR: Color = Color(0.1, 0.1, 0.11)
## The slate's thickness; across and up it is SpanGeometry.TALLY_BOARD_SIZE.
const SLATE_THICKNESS: float = 0.03
## The wooden frame shows this much round the slate, both sides together, and its middle is this far
## behind the slate's.
const FRAME_ROUND: float = 0.1
const FRAME_THICKNESS: float = 0.04
const FRAME_BEHIND: float = 0.03
## The two legs, square, under the slate's edges and this far behind its middle: from the stone up to
## the board's middle.
const LEG_WIDTH: float = 0.07
const LEG_BEHIND: float = 0.06
## The ally: a body from the stone up to the head, and a head round the place the voice comes from
## (SpanGeometry.ally_place()). It holds no lantern: a lit one was tried and reads as the warden's own
## flame.
const ALLY_BODY_SIZE: Vector3 = Vector3(0.46, 1.46, 0.3)
const ALLY_HEAD_SIZE: Vector3 = Vector3(0.24, 0.28, 0.24)
## One chalk stroke, upright.
const STROKE_SIZE: Vector3 = Vector3(0.06, 0.6, 0.02)
## Between the upright strokes of a group. The layout is the forearm's own (HandsView.strokes()), made
## bigger until its gap is this.
const STROKE_GAP: float = 0.18
## Where the first stroke stands, across from the board's middle: to a reader's left.
const FIRST_STROKE_X: float = -0.51
## Story 3.0, gray box: a window's depth, and its colour once it is out.
const WINDOW_DEPTH: float = 0.1
const WINDOW_DARK: Color = Color(0.05, 0.05, 0.06)

var _shown_lit: int = 0
var _board: Node3D
var _chalk: StandardMaterial3D
## The strokes on the board, in the order they were chalked.
var _strokes: Array[MeshInstance3D] = []
## Story 3.0: the town's windows, lit from the first; the last to be lit goes dark first.
var _windows: Array[MeshInstance3D] = []


func _init(geometry: SpanGeometry) -> void:
	var stone: StandardMaterial3D = _material(STONE_COLOR)
	var posts: Array[AABB] = geometry.gate_post_boxes()
	add_child(SpanView.box("GatePostL", posts[0], stone))
	add_child(SpanView.box("GatePostR", posts[1], stone))
	add_child(SpanView.box("GateBeam", geometry.gate_beam_box(), stone))
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.albedo_color = LanternView.FLAME_COLOR
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var place: Vector3 = geometry.gate_lamp_place()
	add_child(SpanView.box("GateLamp", AABB(place - Vector3(LAMP_SIZE / 2.0, 0.0, LAMP_SIZE / 2.0), Vector3.ONE * LAMP_SIZE), glow))
	var light: OmniLight3D = OmniLight3D.new()
	light.name = "GateLight"
	light.position = place
	light.light_color = LanternView.LIGHT_COLOR
	light.light_energy = LIGHT_ENERGY
	light.omni_range = light_range(geometry)
	# No shadow: gray boxes do not need one, and a software renderer pays for it.
	light.shadow_enabled = false
	add_child(light)
	_build_board(geometry)
	_build_ally(geometry)


## A consumer of the night (`on_tick(events, sim)`): chalks or takes away strokes until the board
## holds as many as the clock says. A stroke that is there is left as it is, and none is ever hidden.
func on_tick(_events: Array[NightEvent], sim: NightSim) -> void:
	if sim.def.dead_arrive:
		_show_windows(sim)
	var count: int = WaveRules.tallies_at(sim.tick, sim.def)
	if not CueRules.is_shown(SoundCues.row(WaveRules.TOLL_SOUND)[SoundCues.CUE_CLASS], false, sim.cue_mode, NightTypes.LessonCue.NONE):
		count = 0
	while _strokes.size() > count:
		var gone: MeshInstance3D = _strokes.pop_back()
		_board.remove_child(gone)
		gone.queue_free()
	if _strokes.size() == count:
		return
	var layout: Array[HandsView.Stroke] = HandsView.strokes(count)
	for i: int in range(_strokes.size(), count):
		_chalk_stroke(i + 1, layout[i])


## Pure: how far the lamp's light reaches: from the lamp to the deck's middle at the far edge of the
## last section, which is where LightRules.in_gate_light() ends. 8.60 m on the one-night span.
static func light_range(geometry: SpanGeometry) -> float:
	var edge: Vector3 = Vector3(0.0, 0.0, geometry.world_z(geometry.section_start(geometry.last_section())))
	return geometry.gate_lamp_place().distance_to(edge)


## The board, in a node of its own at the slate's middle and turned as the board is, so every part of
## it, and every stroke, is placed as a reader sees it: x to the reader's right, y up, z toward them.
## Story 3.0, gray box (story 3.6 owns them): a dark house front beyond the gate with the town's windows in it. Only in a
## night where the dead arrive.
func _show_windows(sim: NightSim) -> void:
	if _windows.is_empty():
		var size: Vector3 = Vector3(SpanGeometry.WINDOW_SIZE.x, SpanGeometry.WINDOW_SIZE.y, WINDOW_DEPTH)
		for i: int in DeadConstants.TOWN_WINDOWS:
			var window: MeshInstance3D = _box_at("Window%d" % (i + 1), sim.geometry.window_place(i), size, _window(true))
			add_child(window)
			_windows.append(window)
		_shown_lit = _windows.size()
	while _shown_lit > sim.windows_lit:
		_shown_lit -= 1
		(_windows[_shown_lit].mesh as BoxMesh).material = _window(false)


static func _window(lit: bool) -> StandardMaterial3D:
	var material: StandardMaterial3D = _material(LanternView.FLAME_COLOR if lit else WINDOW_DARK)
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return material


func _build_board(geometry: SpanGeometry) -> void:
	_board = Node3D.new()
	_board.name = "TallyBoard"
	_board.position = geometry.tally_board_place()
	_board.rotation = Vector3(0.0, SpanGeometry.TALLY_BOARD_TURN, 0.0)
	add_child(_board)
	_chalk = _material(CHALK_COLOR)
	var wood: StandardMaterial3D = _material(WOOD_COLOR)
	var size: Vector2 = SpanGeometry.TALLY_BOARD_SIZE
	_board.add_child(_box_at("Slate", Vector3.ZERO, Vector3(size.x, size.y, SLATE_THICKNESS), _material(SLATE_COLOR)))
	_board.add_child(_box_at("BoardFrame", Vector3(0.0, 0.0, -FRAME_BEHIND),
			Vector3(size.x + FRAME_ROUND, size.y + FRAME_ROUND, FRAME_THICKNESS), wood))
	var leg: Vector3 = Vector3(LEG_WIDTH, SpanGeometry.TALLY_BOARD_HEIGHT, LEG_WIDTH)
	_board.add_child(_box_at("BoardLegL", Vector3(-size.x / 2.0, -leg.y / 2.0, -LEG_BEHIND), leg, wood))
	_board.add_child(_box_at("BoardLegR", Vector3(size.x / 2.0, -leg.y / 2.0, -LEG_BEHIND), leg, wood))


## The ally: a body on the stone and a head where the voice comes from.
func _build_ally(geometry: SpanGeometry) -> void:
	var dark: StandardMaterial3D = _material(ALLY_COLOR)
	add_child(_box_at("AllyBody", geometry.ally_feet() + Vector3(0.0, ALLY_BODY_SIZE.y / 2.0, 0.0), ALLY_BODY_SIZE, dark))
	add_child(_box_at("AllyHead", geometry.ally_place(), ALLY_HEAD_SIZE, dark))


## Chalks the `number`-th stroke on the slate's front, where the forearm's layout puts it.
func _chalk_stroke(number: int, stroke: HandsView.Stroke) -> void:
	var x: float = FIRST_STROKE_X + stroke.x * STROKE_GAP / HandsView.STROKE_GAP
	var node: MeshInstance3D = _box_at("Tally%d" % number, Vector3(x, 0.0, (SLATE_THICKNESS + STROKE_SIZE.z) / 2.0), STROKE_SIZE, _chalk)
	if stroke.across:
		node.rotation = Vector3(0.0, 0.0, -HandsView.ACROSS_ANGLE)
		node.scale = Vector3(1.0, HandsView.ACROSS_LENGTH, 1.0)
	_board.add_child(node)
	_strokes.append(node)


## A box of `size` round `middle`.
static func _box_at(node_name: String, middle: Vector3, size: Vector3, material: StandardMaterial3D) -> MeshInstance3D:
	return SpanView.box(node_name, AABB(middle - size / 2.0, size), material)


## A plain colour, shaded.
static func _material(color: Color) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	return material
