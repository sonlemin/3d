## The bridge shows where a warning's cry comes from (story 2.7 D18; UX-25; GDD Game Mechanics 1):
## a rail's rope shakes (a Grappler below) or sways in time with the tune (the one who keeps coming
## back), the fog swirls over a section (a Diver above), dust falls from a pier's stones (a nest
## inside). Gray boxes until epic 7: pale slats stand in for the fog and small pieces for the dust.
##
## A consumer (`on_tick(events, sim)`) that decides nothing and reads no event (AD-49): each tick it
## draws exactly what CueRules.pointers() lists for the sim's state, and takes away what is no longer
## listed. Whether a sound is playing is never asked.
##
## Every movement is a pure function of how many ticks the warning has run (CuePointer.run), and for
## the sway of how many it still has (CuePointer.left), so that the rope is at rest when the tune ends:
## no timer, no _process(), no random draw, so a pause freezes it and two runs draw the same. Nothing
## changes its own brightness, and no movement repeats more than 3 times a second (NFR17; every rate
## is a `_HZ` constant here, or the length of the dust's fall). Every size is a gray-box size, not a
## rule.
##
## SHOWN: ordinary shaded boxes, so the light that falls on them is what shows them. SELF_LIT (every
## sign in the cue mode Everywhere): the same object unshaded, in one steady colour (SELF_LIT_COLOR),
## as bright near the lantern as far from it, and nothing else is lit by it.
class_name CueViews
extends Node3D

## The cues this view draws, by the ids of content/sound_cues.gd: the arms of on_tick()'s match, listed
## for the test that asks who draws each cue. test_cue_views.gd holds that each of them draws something.
const CUES: Array[StringName] = [&"ropes_shake", &"ropes_sway", &"fog_swirls", &"dust_falls"]
## A shaking rope's farthest place to either side of its rest, in metres, and how often it goes out
## and back, a second.
const SHAKE_REACH: float = 0.06
const SHAKE_HZ: float = 2.5
## The shake swells and eases between 0.6 and 1.0 of its reach, this often a second.
const SHAKE_SWELL: float = 0.2
const SHAKE_SWELL_HZ: float = 0.7
## A swaying rope's farthest place, in metres: slower and wider than the shake (TuneBeats says when).
const SWAY_REACH: float = 0.10
## The last part of the tune's warning, in seconds, over which the sway dies down to the rope's rest
## (Sonlm, 2026-12-22, code review of story 2.7: it jumped 9 cm there).
const SWAY_SETTLE_S: float = 0.5
## The slats: how many, their size, the ring they stand on and how far the ring tilts up and down.
const SLAT_COUNT: int = 5
const SLAT_SIZE: Vector3 = Vector3(0.7, 0.04, 0.25)
const SWIRL_RADIUS: float = 1.0
const SWIRL_LIFT: float = 0.1
## How many times the ring turns, a second.
const SWIRL_HZ: float = 0.2
## A piece of dust, across; how long it takes from its place to the deck; and how far apart in time
## two neighbours are, as a part of a fall.
const DUST_SIZE: float = 0.1
const DUST_FALL_S: float = 2.2
const DUST_PHASE: float = 0.37
## How much thicker than the rope its self-lit copy is, in metres, so that the copy hides it.
const COPY_GROWTH: float = 0.004
const SLAT_COLOR: Color = Color(0.78, 0.78, 0.8)
const DUST_COLOR: Color = Color(0.7, 0.68, 0.64)
## The one steady colour of everything self-lit. A starting value: the GDD's "made out from 15 m" is
## tuned on the muted night (epic 8).
const SELF_LIT_COLOR: Color = Color(0.42, 0.42, 0.45)

var _span_view: SpanView
var _slat_material: StandardMaterial3D
var _dust_material: StandardMaterial3D
var _self_lit_material: StandardMaterial3D
## The cue's name -> its node: slats, dust and the self-lit copies of ropes.
var _nodes: Dictionary[StringName, Node3D] = {}
## The ropes that are off their rest place now, each Vector2i(section, NightTypes.Side).
var _shifted: Array[Vector2i] = []
var _shown: Array[StringName] = []


## `span_view` has the ropes: it must be a consumer before this one, so that it has made them.
func _init(span_view: SpanView) -> void:
	_span_view = span_view
	_slat_material = _material(SLAT_COLOR, false)
	_dust_material = _material(DUST_COLOR, false)
	_self_lit_material = _material(SELF_LIT_COLOR, true)


## The name of every cue drawn after the last tick (`fog_swirls_3`: the cue's id and the dead's), in
## the order the rule lists them: each node this view holds, and each rope it moved. Each name is added
## beside the drawing it stands for, never copied from the rule's list, so a test can hold the two
## against each other, and a cue this view cannot draw is not named.
func shown() -> Array[StringName]:
	return _shown


## A consumer of the night: draws what the rule lists, and takes away the rest.
func on_tick(_events: Array[NightEvent], sim: NightSim) -> void:
	var pointers: Array[CuePointer] = _pointers(sim)
	_shown = []
	var moved: Dictionary[Vector2i, float] = _move_ropes(rope_shifts(pointers))
	var kept: Array[StringName] = []
	for pointer: CuePointer in pointers:
		var cue_name: StringName = StringName("%s_%d" % [pointer.cue, pointer.dead_id])
		match pointer.cue:
			&"ropes_shake", &"ropes_sway":
				var rope: Vector2i = Vector2i(pointer.section, pointer.side)
				# A rail with no rope, or a fallen section: nothing to shake (D15; DW-80).
				if not moved.has(rope):
					continue
				if pointer.show == NightTypes.CueShow.SELF_LIT:
					_draw_rope_copy(cue_name, sim.geometry.rail_box(pointer.section, pointer.side), moved[rope])
					kept.append(cue_name)
				_shown.append(cue_name)
			&"fog_swirls":
				_draw_slats(cue_name, pointer, sim.geometry)
				kept.append(cue_name)
				_shown.append(cue_name)
			&"dust_falls":
				_draw_dust(cue_name, pointer, sim.geometry)
				kept.append(cue_name)
				_shown.append(cue_name)
	for cue_name: StringName in _nodes.keys():
		if not kept.has(cue_name):
			remove_child(_nodes[cue_name])
			_nodes[cue_name].queue_free()
			_nodes.erase(cue_name)


## What to draw: the rule's list for the sim's state. The one place this view asks. (A test makes a
## careless copy that answers for itself, and must catch it.)
func _pointers(sim: NightSim) -> Array[CuePointer]:
	return CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks)


## Pure: where each rope named by `pointers` is this tick, in metres to the right of its rest place.
## Two of the dead under one rail move one rope: it sways if any of them is the tune's, else it
## shakes; the first of the kind that wins says when (D14).
static func rope_shifts(pointers: Array[CuePointer]) -> Dictionary[Vector2i, float]:
	var out: Dictionary[Vector2i, float] = {}
	var sways: Dictionary[Vector2i, bool] = {}
	for pointer: CuePointer in pointers:
		var rope: Vector2i = Vector2i(pointer.section, pointer.side)
		if pointer.cue == &"ropes_sway" and not sways.has(rope):
			sways[rope] = true
			out[rope] = sway_at(pointer.run, pointer.left)
		elif pointer.cue == &"ropes_shake" and not out.has(rope):
			out[rope] = shake_at(pointer.run)
	return out


## Pure: a shaking rope's place `run` ticks into its warning, in metres to the right of its rest.
static func shake_at(run: int) -> float:
	var seconds: float = run / float(NightTicks.TICKS_PER_SECOND)
	var swell: float = 1.0 - SHAKE_SWELL + SHAKE_SWELL * sin(TAU * SHAKE_SWELL_HZ * seconds)
	return SHAKE_REACH * swell * sin(TAU * SHAKE_HZ * seconds)


## Pure: a swaying rope's place `run` ticks into the tune, with `left` ticks of its warning still to run
## (1 on the last): from rest on the first beat, at one side on the second, at the other on the third
## and so on, eased with a cosine between two beats; over the last SWAY_SETTLE_S it dies down to rest.
static func sway_at(run: int, left: int) -> float:
	var beat: int = TuneBeats.beat_at(run)
	var settle: float = _eased(minf(left / (SWAY_SETTLE_S * NightTicks.TICKS_PER_SECOND), 1.0))
	return lerpf(_sway_side(beat), _sway_side(beat + 1), _eased(TuneBeats.part_at(run))) * SWAY_REACH * settle


## Pure: 0 to 1 as `part` goes from 0 to 1, slow at both ends (a cosine).
static func _eased(part: float) -> float:
	return 0.5 - 0.5 * cos(PI * part)


## Which side the rope is at on beat `beat`: 0 on the first (it hangs still as the tune begins), then
## right and left in turn.
static func _sway_side(beat: int) -> float:
	if beat == 0:
		return 0.0
	return 1.0 if beat % 2 == 1 else -1.0


## Pure: slat `i`'s place on the ring `run` ticks into the warning, from the ring's middle, lying
## along the ring.
static func slat_place(run: int, i: int) -> Transform3D:
	var angle: float = TAU * (SWIRL_HZ * run / float(NightTicks.TICKS_PER_SECOND) + float(i) / SLAT_COUNT)
	return Transform3D(Basis(Vector3.UP, -angle - PI / 2.0),
			Vector3(cos(angle) * SWIRL_RADIUS, SWIRL_LIFT * sin(angle), sin(angle) * SWIRL_RADIUS))


## Pure: how much of its height piece `i` of the dust still has `run` ticks into the warning: 1 at its
## place, 0 at the deck, faster as it falls; then it starts again.
static func dust_height(run: int, i: int) -> float:
	var fallen: float = fposmod(run / float(NightTicks.TICKS_PER_SECOND) / DUST_FALL_S + DUST_PHASE * i, 1.0)
	return 1.0 - fallen * fallen


## Puts every rope that is no longer named back at its rest, and each named one at its place. Returns
## those that are there to move: a stripped rail and a fallen section have no rope.
func _move_ropes(shifts: Dictionary[Vector2i, float]) -> Dictionary[Vector2i, float]:
	var moved: Dictionary[Vector2i, float] = {}
	for rope: Vector2i in _shifted:
		if not shifts.has(rope):
			_span_view.section_view(rope.x).shift_rail(rope.y as NightTypes.Side, 0.0)
	_shifted = []
	for rope: Vector2i in shifts:
		if _span_view.section_view(rope.x).shift_rail(rope.y as NightTypes.Side, shifts[rope]):
			moved[rope] = shifts[rope]
			_shifted.append(rope)
	return moved


## The unshaded copy of a rope, `shift` metres from the rope's rest place, a hair thicker so that it
## hides the rope itself, which moves with it.
func _draw_rope_copy(cue_name: StringName, rope: AABB, shift: float) -> void:
	if not _nodes.has(cue_name):
		var node: Node3D = _new_node(cue_name)
		node.add_child(SpanView.box("Rope", rope.grow(COPY_GROWTH / 2.0), _self_lit_material))
	_nodes[cue_name].position.x = shift


func _draw_slats(cue_name: StringName, pointer: CuePointer, geometry: SpanGeometry) -> void:
	if not _nodes.has(cue_name):
		var node: Node3D = _new_node(cue_name)
		node.position = geometry.fog_swirl_place(pointer.section)
		for i: int in SLAT_COUNT:
			node.add_child(SpanView.box("Slat%d" % (i + 1), AABB(-SLAT_SIZE / 2.0, SLAT_SIZE), _slat_material))
	for i: int in SLAT_COUNT:
		var slat: MeshInstance3D = _nodes[cue_name].get_child(i) as MeshInstance3D
		slat.transform = slat_place(pointer.run, i)
		_light_piece(slat, pointer)


func _draw_dust(cue_name: StringName, pointer: CuePointer, geometry: SpanGeometry) -> void:
	var places: Array[Vector3] = geometry.dust_line(pointer.pier)
	if not _nodes.has(cue_name):
		var node: Node3D = _new_node(cue_name)
		var size: Vector3 = Vector3.ONE * DUST_SIZE
		for i: int in places.size():
			node.add_child(SpanView.box("Dust%d" % (i + 1), AABB(places[i] - size / 2.0, size), _dust_material))
	for i: int in places.size():
		var piece: MeshInstance3D = _nodes[cue_name].get_child(i) as MeshInstance3D
		piece.position.y = places[i].y * dust_height(pointer.run, i)
		_light_piece(piece, pointer)


## SELF_LIT covers the piece's own shaded material with the unshaded one; SHOWN uncovers it.
func _light_piece(piece: MeshInstance3D, pointer: CuePointer) -> void:
	piece.material_override = _self_lit_material if pointer.show == NightTypes.CueShow.SELF_LIT else null


func _new_node(cue_name: StringName) -> Node3D:
	var node: Node3D = Node3D.new()
	node.name = cue_name
	add_child(node)
	_nodes[cue_name] = node
	return node


static func _material(color: Color, unshaded: bool) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	if unshaded:
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return material
