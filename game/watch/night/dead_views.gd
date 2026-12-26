## The dead that have a body, in gray boxes (story 3.0; stories 3.1 and epic 7 bring the real ones). A consumer of the
## night: first the tick's events (who fell drops out of sight), then it makes, moves and frees one figure for each of
## the dead (AD-8, AD-49). It decides nothing: where one is and what it does is DeadState's.
class_name DeadViews
extends Node3D

## Gray box: pale, so that a figure reads against the black and beside the planks.
const BODY_COLOR: Color = Color(0.46, 0.56, 0.5)
const HOOK_COLOR: Color = Color(0.75, 0.72, 0.62)
## Gray box: how much of its colour a part gives off by itself, so that who stands beyond the lantern can be counted.
const GLOW: float = 0.3
const BODY_SIZE: Vector3 = Vector3(0.5, 0.95, 0.3)
const HEAD_SIZE: Vector3 = Vector3(0.26, 0.3, 0.26)
const LEG_SIZE: Vector3 = Vector3(0.18, 0.7, 0.2)
const ARM_SIZE: Vector3 = Vector3(0.13, 0.75, 0.13)
const HOOK_SIZE: Vector3 = Vector3(0.3, 0.3, 0.12)
## One that fell is freed after this long.
const FALL_S: float = 1.6
const FALL_GRAVITY: float = 9.8
## How far a leg swings, in radians, and how much the body sways over the side beams.
const STRIDE: float = 0.5
const SWAY: float = 0.15


## One figure: its parts, and its place blended between ticks (AD-44).
class Figure:
	extends RefCounted
	var root: Node3D
	var legs: Array[Node3D] = []
	var arms: Array[Node3D] = []
	var hook: MeshInstance3D
	var blend: TickBlend = TickBlend.new()
	var fall_time: float = 0.0


var _figures: Dictionary[int, Figure] = {}
var _falling: Array[Figure] = []
var _skin: StandardMaterial3D = _material(BODY_COLOR)
var _iron: StandardMaterial3D = _material(HOOK_COLOR)


## How many figures stand for one of the dead now, for tests.
func shown() -> Array[int]:
	return _figures.keys()


func on_tick(events: Array[NightEvent], sim: NightSim) -> void:
	for event: NightEvent in events:
		if event.kind == NightEvent.Kind.DEAD_FELL and _figures.has(event.dead_id):
			_falling.append(_figures[event.dead_id])
			_figures.erase(event.dead_id)
	var here: Dictionary[int, bool] = {}
	for dead: DeadState in sim.dead:
		if not dead.has_body():
			continue
		here[dead.id] = true
		var made: bool = not _figures.has(dead.id)
		if made:
			_figures[dead.id] = _make(dead.id)
		_pose(_figures[dead.id], dead, sim, made)
	for id: int in _figures.keys():
		if not here.has(id):
			_free(_figures[id])
			_figures.erase(id)


func _process(delta: float) -> void:
	var share: float = Engine.get_physics_interpolation_fraction()
	for id: int in _figures:
		_figures[id].root.position = _figures[id].blend.value(share)
	for figure: Figure in _falling.duplicate():
		figure.fall_time += delta
		figure.root.position = figure.blend.value(1.0) + Vector3.DOWN * 0.5 * FALL_GRAVITY * figure.fall_time * figure.fall_time
		figure.root.rotation.x = -figure.fall_time
		if figure.fall_time >= FALL_S:
			_free(figure)
			_falling.erase(figure)


## Where `dead` is and what its limbs do on this tick. `snap`: it has only now appeared.
func _pose(figure: Figure, dead: DeadState, sim: NightSim, snap: bool) -> void:
	var hang: float = 0.0
	var beat: float = 0.0
	var reach: float = 0.35
	figure.hook.visible = dead.phase == DeadState.Phase.HAULING or dead.phase == DeadState.Phase.CROSSING
	match dead.phase:
		DeadState.Phase.HAULING:
			# Hand over hand: up in pulls, out of the black to the deck.
			hang = SpanGeometry.HAUL_DROP * float(dead.ticks_left) / maxi(dead.ticks_total, 1)
			beat = float(dead.ticks_left) / NightTicks.TICKS_PER_SECOND * TAU
			reach = PI
		DeadState.Phase.WALKING:
			beat = float(dead.ticks_left) / sim.ticks.dead_step * PI
		DeadState.Phase.EDGING:
			beat = float(dead.ticks_left) / sim.ticks.dead_step * PI
			reach = PI / 2.0
		DeadState.Phase.CROSSING:
			hang = SpanGeometry.HAUL_DROP
			beat = float(dead.ticks_left) / NightTicks.TICKS_PER_SECOND * TAU
			reach = PI
	var place: Vector3 = sim.geometry.dead_place(dead.along, dead.x, hang)
	if snap:
		figure.blend.snap(place)
	else:
		figure.blend.push(place)
	figure.root.rotation = Vector3(0.0, 0.0, sin(beat) * SWAY if dead.phase == DeadState.Phase.EDGING else 0.0)
	figure.hook.position.y = hang + SpanGeometry.RAIL_HEIGHT if dead.phase == DeadState.Phase.HAULING else hang
	for i: int in 2:
		var way: float = 1.0 if i == 0 else -1.0
		figure.legs[i].rotation.x = sin(beat) * STRIDE * way
		figure.arms[i].rotation.x = -reach + sin(beat) * 0.25 * way


func _make(id: int) -> Figure:
	var figure: Figure = Figure.new()
	figure.root = Node3D.new()
	figure.root.name = "Dead%d" % id
	add_child(figure.root)
	var hip: float = LEG_SIZE.y
	var shoulder: float = hip + BODY_SIZE.y
	figure.root.add_child(_part("Body", Vector3(0.0, hip + BODY_SIZE.y / 2.0, 0.0), BODY_SIZE, _skin))
	figure.root.add_child(_part("Head", Vector3(0.0, shoulder + HEAD_SIZE.y / 2.0, 0.05), HEAD_SIZE, _skin))
	for side: float in [-1.0, 1.0]:
		figure.legs.append(_limb(figure.root, Vector3(side * 0.14, hip, 0.0), LEG_SIZE))
		figure.arms.append(_limb(figure.root, Vector3(side * 0.32, shoulder - 0.05, 0.0), ARM_SIZE))
	figure.hook = _part("Hook", Vector3.ZERO, HOOK_SIZE, _iron)
	figure.root.add_child(figure.hook)
	return figure


## A limb that hangs from `joint` and turns about it.
func _limb(root: Node3D, joint: Vector3, size: Vector3) -> Node3D:
	var pivot: Node3D = Node3D.new()
	pivot.position = joint
	pivot.add_child(_part("Limb", Vector3(0.0, -size.y / 2.0, 0.0), size, _skin))
	root.add_child(pivot)
	return pivot


func _free(figure: Figure) -> void:
	remove_child(figure.root)
	figure.root.queue_free()


static func _part(node_name: String, middle: Vector3, size: Vector3, material: StandardMaterial3D) -> MeshInstance3D:
	return SpanView.box(node_name, AABB(middle - size / 2.0, size), material)


static func _material(color: Color) -> StandardMaterial3D:
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = color
	material.emission_enabled = true
	material.emission = color * GLOW
	return material
