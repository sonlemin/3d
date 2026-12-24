extends Node3D
## Sets up the effects of fx.json: a draft for the game (Godot 4.7), with nothing in it that is not in that file.
## The folder `folder` holds fx.json, the pictures and the two shaders. All places are Godot's: x to the right, y up, the far pier at -z.
##
##     var fx := preload("res://fx/fx.gd").new(); add_child(fx); fx.begin("res://fx", low, everywhere)
##     var turning := fx.swirl(Vector3(0, 0, -7.5))      # the middle of the section, on the deck;   turning.go() when the Diver lands
##     var dust := fx.dust_fall("far pier");  fx.sob(dust, 0) ... fx.sob(dust, 6);   dust.go()
##     fx.dust_burst(place, "nest");   var plume := fx.smoke(mouth, 1.7);   plume.go()
##     fx.fog_cards(places)   or   fx.fog_volume(middle, size)
##     fx.fog_lamp(lamp)      # once for every lamp that shall light the fog 1.4 times as far as the planks
## With "Cues everywhere":
##     var glow := fx.cue(rope, its_lines);   glow.go()       # a rope that shakes, a plank that bows or rattles; its_lines: <name>_lines.exr
##     var halo := fx.lantern_halo(lantern, cry);   halo.lean(another_cry);   halo.go()      # a lantern that is shut and leans
##     fx.footfall(planks_near, lines_of, place, way, "grappler")         # one step of the dead; place on the wood, way = Vector2(x, z)

const LAYER := 1 << 10                          ## the cards alone are seen by the lamps' twins for fog

var facts: Dictionary
var low := false
var everywhere := false
var _folder := ""
var _materials: Dictionary[String, ShaderMaterial] = {}
var _signs: Array[Sign] = []
var _twins: Array[Array] = []
var _volume: ShaderMaterial
var _halo: ShaderMaterial
var _inks: Dictionary[Texture2D, ShaderMaterial] = {}
var _glows: Array[Glow] = []
var _steps: Array[Vector4] = []                 ## place and age of the last steps
var _ways: Array[Vector4] = []


## One effect that is there now. It comes, stays, and goes.
class Sign extends Node3D:
	var cards: Array[MeshInstance3D] = []
	var about: Array[Dictionary] = []           ## each card's own numbers: second, pace, turned
	var turns := 0.0
	var second := 0.0
	var length := INF                           ## seconds after which it is over by itself
	var there := 0.0
	var wanted := 1.0
	var comes := 0.0
	var goes := 0.0
	var amount := 1.0                           ## how much of it there is, once it has come (the sobs change it)
	var settles := 1.0                          ## where `amount` sinks to
	var sinks := 0.0                            ## and in how many seconds
	var falls := 0.0                            ## metres a second it goes down after what fell, once it has caught up ...
	var late := 0.5                             ## ... which takes about so many seconds
	var leaves := false

	func go() -> void:
		wanted = 0.0
		leaves = true

	func step(delta: float) -> bool:
		second += delta
		var slow := comes if wanted > there else goes
		there = wanted if slow <= 0.0 else move_toward(there, wanted, delta / slow)
		if sinks > 0.0:
			amount = lerpf(amount, settles, 1.0 - exp(-3.0 * delta / sinks))
		if falls > 0.0:
			position.y -= falls * (1.0 - exp(-second / late)) * delta
		for k in cards.size():
			var pace: float = about[k]["pace"]
			cards[k].set_instance_shader_parameter(&"second", second * pace + float(about[k]["second"]))
			cards[k].set_instance_shader_parameter(&"much", smoothstep(0.0, 1.0, there) * amount * float(about[k].get("much", 1.0)))
			if turns != 0.0:
				cards[k].basis = Basis(Vector3.UP, float(about[k]["turned"]) + TAU * turns * pace * second) * Basis(Vector3.RIGHT, PI / 2.0)
		return second > length or (leaves and there <= 0.0)


## A thing that is a sign itself, and glows: only its own ink.
class Glow extends RefCounted:
	var item: MeshInstance3D
	var there := 0.0
	var wanted := 1.0
	var comes := 0.5
	var goes := 0.8

	func go() -> void:
		wanted = 0.0

	func step(delta: float) -> bool:
		there = move_toward(there, wanted, delta / (comes if wanted > there else goes))
		item.set_instance_shader_parameter(&"there", smoothstep(0.0, 1.0, there))
		return there <= 0.0 and wanted <= 0.0


## The soft light round a shut lantern's seams. It leans toward the cry.
class Halo extends Glow:
	var turns := 0.4                             ## seconds to turn to another cry
	var _way := Vector3.ZERO
	var _to := Vector3.ZERO

	func lean(cry: Vector3) -> void:
		_to = (cry - item.global_position).normalized()
		if there <= 0.0:
			_way = _to

	func step(delta: float) -> bool:
		_way = _way.move_toward(_to, 2.0 * delta / turns)
		item.set_instance_shader_parameter(&"toward", _way)
		var over := super.step(delta)
		if over:
			item.queue_free()
		return over


func begin(folder: String, low_: bool, everywhere_: bool) -> void:
	_folder = folder
	low = low_
	everywhere = everywhere_
	facts = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("fx.json")))


func _process(delta: float) -> void:
	for one: Sign in _signs.duplicate():
		if one.step(delta):
			_signs.erase(one)
			one.queue_free()
	for one: Glow in _glows.duplicate():
		if one.step(delta):
			_glows.erase(one)
	_age(delta)
	for pair: Array in _twins:
		var lamp: OmniLight3D = pair[0]
		var twin: OmniLight3D = pair[1]
		twin.light_energy = lamp.light_energy
		twin.visible = lamp.visible
	if _volume != null:
		_volume.set_shader_parameter(&"clock", float(_volume.get_shader_parameter(&"clock")) + delta)


## The fog that turns over a section, for as long as the Diver shrieks. `middle`: of the section, on the deck.
func swirl(middle: Vector3) -> Sign:
	var it := _sign("swirl", middle)
	var own := _effect("swirl")
	it.turns = own["turns"]
	for card: Dictionary in _cards("swirl"):
		var wide: float = float(own["metres"][0]) * float(card["size"])
		var item := _card(it, "swirl", _bowl(wide, own), card)
		item.position.y = card["up"]
	return it


## Dust out of a pier's joints. `place`: "far pier" or "town's gate". It is thin until the first sob.
func dust_fall(place: String) -> Sign:
	var own := _effect("dust_fall")
	var where: Dictionary = own["places"][place]
	var it := _sign("dust_fall", _place(where["foot"]))
	var ways: Array = where["faces"]
	it.rotation.y = atan2(float(ways[0]), -float(ways[1]))
	var size: float = float(where["high"]) / float(own["metres"][1])
	for card: Dictionary in _cards("dust_fall"):
		var much: float = size * float(where["sizes"][it.cards.size()])
		var own_card: Dictionary = card.duplicate()
		own_card["pace"] = float(card["pace"]) * float(where["pace"])
		var item := _card(it, "dust_fall", _quad(own, much, bool(card["mirror"])), own_card)
		item.position.x = float(where["at"][it.cards.size() - 1]) * -float(ways[1])
		if not low:
			var some := _grains(own["grains"], much * float(own["metres"][1]), _cards("dust_fall").size())
			some.position.x = item.position.x + (-0.1 if bool(card["mirror"]) else 0.1) * size
			it.add_child(some)
	it.amount = 0.0
	it.settles = 0.0
	return it


## Sob number `k`, 0 to 6: a little more dust each time.
func sob(dust: Sign, k: int) -> void:
	var sobs: Dictionary = _effect("dust_fall")["sobs"]
	var much: float = sobs["amount"][clampi(k, 0, 6)]
	dust.sinks = 0.0
	var rise := create_tween()
	rise.tween_property(dust, "amount", much, float(sobs["comes"]))
	rise.tween_callback(func() -> void:
		dust.settles = much * float(sobs["between"])
		dust.sinks = sobs["goes"])


## Something breaks at `place`; what: "nest" (in the pier's wall), "slab" (the town's nest, in the paving), "section" or "trapdoor".
func dust_burst(place: Vector3, what: String) -> Sign:
	var own := _effect("dust_burst")
	var size: float = own["sizes"][what]
	var it := _sign("dust_burst", place + Vector3.DOWN * float(own["under"][what]) * size)
	for card: Dictionary in _cards("dust_burst"):
		var own_card: Dictionary = card.duplicate()
		own_card["pace"] = float(card["pace"]) / sqrt(size)
		var item := _card(it, "dust_burst", _quad(own, size, false), own_card)
		item.set_instance_shader_parameter(&"ahead", float(own["before"]) * size)      # the shader sets it before the break, on the eye's side
		item.extra_cull_margin = float(own["before"]) * size
		if what in own["hole"]["at"]:
			item.set_instance_shader_parameter(&"hem", float(own["hole"]["hem"]))
	it.length = float(own["pictures"]) / float(own["fps"]) * sqrt(size)
	if what in own["hole"]["at"]:
		it.falls = own["hole"]["falls"]
		it.late = own["hole"]["late"]
	return it


## Smoke over a chimney; `mouth`: the middle of its mouth. `late`: another number for each chimney, so that no two smoke alike.
func smoke(mouth: Vector3, late: float, size: float = 1.0) -> Sign:
	var it := _sign("smoke", mouth)
	for card: Dictionary in _cards("smoke"):
		_card(it, "smoke", _quad(_effect("smoke"), size, false), card)
	it.second = late
	return it


## The weak card's fog: one bank for each place, the four kinds in turn.
func fog_cards(places: Array[Vector3], size: float = 1.0) -> Array[Sign]:
	var own := _effect("fog_card")
	var many: int = mini(places.size(), int(own["low"]["many"] if low else own["many"]))
	var banks: Array[Sign] = []
	for k in many:
		var it := _sign("fog_card", places[k])
		var item := _card(it, "fog_card", _quad(own, size * (1.0 + 0.13 * float(k % 3)), k % 2 == 1, true), {"second": 2.9 * k, "pace": 1.0})
		item.set_instance_shader_parameter(&"first", float(k % int(own["banks"])) * float(own["each"]))
		banks.append(it)
	return banks


## The strong card's fog: one volume over the gorge.
func fog_volume(middle: Vector3, size: Vector3) -> FogVolume:
	var own := _effect("fog_noise")
	_volume = ShaderMaterial.new()
	_volume.shader = load(_folder.path_join("fx_fog.gdshader"))
	_volume.set_shader_parameter(&"noise", _layers(_folder.path_join(own["files"]["volume"])))
	_volume.set_shader_parameter(&"clock", 0.0)
	var wide: float = own["metres_a_tile"]
	_volume.set_shader_parameter(&"tile", Vector3(wide, wide * 0.7, wide))
	var fog := FogVolume.new()
	fog.size = size
	fog.position = middle
	fog.material = _volume
	add_child(fog)
	return fog


## Fog throws light back from farther away than planks do: the lamp gets a twin that only the cards see.
func fog_lamp(lamp: OmniLight3D) -> void:
	var twin := OmniLight3D.new()
	twin.omni_range = lamp.omni_range * 1.4
	twin.omni_attenuation = lamp.omni_attenuation
	twin.light_color = lamp.light_color
	twin.light_energy = lamp.light_energy
	twin.light_specular = 0.0
	twin.light_volumetric_fog_energy = 0.0
	twin.light_cull_mask = LAYER
	lamp.light_cull_mask &= ~LAYER
	lamp.add_child(twin)
	_twins.append([lamp, twin])


## "Cues everywhere": the thing's own ink begins to glow. `lines`: the picture of its ink, <name>_lines.exr.
func cue(item: MeshInstance3D, lines: Texture2D) -> Glow:
	var about: Dictionary = facts["cues_everywhere"]["thing"]
	var it := Glow.new()
	it.item = item
	it.comes = about["comes"]
	it.goes = about["goes"]
	item.material_overlay = _ink(lines)
	_glows.append(it)
	return it


## "Cues everywhere": the lantern is shut and leans toward `cry`. `lantern`: the model, its origin is the ring it hangs on; the light goes with it.
func lantern_halo(lantern: Node3D, cry: Vector3) -> Halo:
	var about: Dictionary = facts["cues_everywhere"]["halo"]
	if _halo == null:
		_halo = ShaderMaterial.new()
		_halo.shader = load(_folder.path_join(about["shader"]))
		for word: String in ["glow", "wide", "moved", "square", "before", "least"]:
			_halo.set_shader_parameter(word, float(about[word]))
	var it := Halo.new()
	it.item = MeshInstance3D.new()
	it.item.mesh = QuadMesh.new()
	it.item.material_override = _halo
	it.item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	it.item.extra_cull_margin = 0.3
	it.item.position = Vector3(0.0, -float(about["under"]), 0.0)
	it.comes = about["comes"]
	it.goes = about["goes"]
	it.turns = about["turns"]
	lantern.add_child(it.item)
	it.lean(cry)
	_glows.append(it)
	return it


## "Cues everywhere": a foot of the dead comes down. `planks`: those near it; `lines_of`: gives a plank's <name>_lines.exr; `who`: "grappler", "hatchling" or "diver".
func footfall(planks: Array[MeshInstance3D], lines_of: Callable, place: Vector3, way: Vector2, who: String) -> void:
	var about: Dictionary = facts["cues_everywhere"]["footfall"]
	for item: MeshInstance3D in planks:
		if (item.global_transform * item.get_aabb()).grow(0.05).has_point(place + Vector3(0.0, -0.02, 0.0)):
			item.material_overlay = _ink(lines_of.call(item))
	if _steps.size() >= 8:
		_steps.pop_front()
		_ways.pop_front()
	_steps.append(Vector4(place.x, place.y, place.z, 0.0))
	var to := way.normalized()
	_ways.append(Vector4(to.x, to.y, about["strong"][who], about["sizes"][who]))
	_age(0.0)


func _age(delta: float) -> void:
	if _steps.is_empty():
		return
	var steps: PackedVector4Array = []
	var ways: PackedVector4Array = []
	for k in 8:
		if k < _steps.size():
			_steps[k].w += delta
			steps.append(_steps[k])
			ways.append(_ways[k])
		else:
			steps.append(Vector4(0.0, 0.0, 0.0, -1.0))
			ways.append(Vector4.ZERO)
	for ink: ShaderMaterial in _inks.values():
		ink.set_shader_parameter(&"steps", steps)
		ink.set_shader_parameter(&"ways", ways)
	if _steps[0].w > 2.0:
		_steps.pop_front()
		_ways.pop_front()


func _ink(lines: Texture2D) -> ShaderMaterial:
	if _inks.has(lines):
		return _inks[lines]
	var thing: Dictionary = facts["cues_everywhere"]["thing"]
	var foot: Dictionary = facts["cues_everywhere"]["footfall"]
	var made := ShaderMaterial.new()
	made.shader = load(_folder.path_join("cue_glow.gdshader"))
	made.set_shader_parameter(&"lines", lines)
	made.set_shader_parameter(&"footfall", load(_folder.path_join(foot["file"])))
	for word: String in ["glow", "grain", "wide", "every"]:
		made.set_shader_parameter(word, float(thing[word]))
	made.set_shader_parameter(&"step_glow", float(foot["glow"]))
	made.set_shader_parameter(&"step_even", Vector2(foot["even"][0], foot["even"][1]))
	made.set_shader_parameter(&"step_far", Vector2(foot["far"][0], foot["far"][1]))
	made.set_shader_parameter(&"footfall_metres", Vector2(foot["metres"][0], foot["metres"][1]))
	made.set_shader_parameter(&"footfall_times", Vector3(foot["comes"], foot["goes"], foot["rolls"]))
	_inks[lines] = made
	return made


func _effect(kind: String) -> Dictionary:
	return facts["effects"][kind]


func _cards(kind: String) -> Array:
	var all: Array = _effect(kind)["cards"]
	return all.slice(0, int(_effect(kind)["low"]["cards"])) if low else all


func _sign(kind: String, at: Vector3) -> Sign:
	var it := Sign.new()
	it.comes = _effect(kind)["comes"]
	it.goes = _effect(kind)["goes"]
	it.there = 1.0 if it.comes <= 0.0 else 0.0
	it.position = at
	add_child(it)
	_signs.append(it)
	return it


func _card(it: Sign, kind: String, mesh: Mesh, numbers: Dictionary) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.material_override = _material(kind)
	item.layers = LAYER
	item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if everywhere and _effect(kind).has("everywhere"):
		item.set_instance_shader_parameter(&"glow", float(_effect(kind)["everywhere"]["glow"]))
	it.add_child(item)
	it.cards.append(item)
	it.about.append(numbers)
	return item


func _material(kind: String) -> ShaderMaterial:
	if _materials.has(kind):
		return _materials[kind]
	var own := _effect(kind)
	var made := ShaderMaterial.new()
	made.shader = load(_folder.path_join("fx.gdshader"))
	for which: String in ["thick", "light_a", "light_b", "move"]:
		made.set_shader_parameter(which, load(_folder.path_join(own["files"][which])))
	made.set_shader_parameter(&"sheet", Vector2(own["across"], own["down"]))
	made.set_shader_parameter(&"rim", Vector2(float(own["border"]) / float(own["cell"][0]), float(own["border"]) / float(own["cell"][1])))
	made.set_shader_parameter(&"many", float(own.get("each", own["pictures"])))
	made.set_shader_parameter(&"fps", float(own["fps"]))
	made.set_shader_parameter(&"loops", bool(own["loops"]))
	made.set_shader_parameter(&"slides", not low)
	made.set_shader_parameter(&"slide", Vector2(float(own["move"]) / float(own["fps"]) / float(own["metres"][0]), float(own["move"]) / float(own["fps"]) / float(own["metres"][1])))
	made.set_shader_parameter(&"stands", {"upright": 0 if kind == "dust_fall" else 1, "to the eye": 1}.get(own["stands"], 0))
	for word: String in ["white", "even", "soft"]:
		made.set_shader_parameter(word, float(own[word]))
	for word: String in ["sharp", "nearest"]:
		if own.has(word):
			made.set_shader_parameter(word, float(own[word]))
	if own.has("tint"):
		made.set_shader_parameter(&"tint", Vector3(own["tint"][0], own["tint"][1], own["tint"][2]))
	if own.has("near"):
		made.set_shader_parameter(&"near", Vector2(own["near"][0], own["near"][1]))
	_materials[kind] = made
	return made


## An upright card. Its origin is the middle of its lower edge, or the spot `foot` of fx.json, or its middle.
func _quad(own: Dictionary, size: float, mirror: bool, middle: bool = false) -> Mesh:
	var foot: Array = [0.5, 0.5] if middle else own.get("foot", [0.5, 0.0])
	var wide: float = float(own["metres"][0]) * size
	var high: float = float(own["metres"][1]) * size
	return _sheet(1, func(u: float, v: float) -> Vector3:
		return Vector3((u - float(foot[0])) * wide * (-1.0 if mirror else 1.0), (v - float(foot[1])) * high, 0.0))


## The swirl's card: a flat bowl that heaves (`shape` in fx.json). It looks along its own z, as every card does; Sign.step() lays it over the head, so that it looks down.
func _bowl(wide: float, own: Dictionary) -> Mesh:
	return _sheet(24, func(u: float, v: float) -> Vector3:
		var a := u - 0.5
		var b := v - 0.5
		var angle := atan2(-b, a)
		var over: float = float(own["bowl"]) + float(own["heaves"]) * (cos(angle - float(own["heaves_at"])) + 0.5 * cos(2.0 * angle + 1.0))
		return Vector3(a * wide, b * wide, -minf(a * a + b * b, 0.32) * over * wide))


func _sheet(parts: int, spot: Callable) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in parts + 1:
		for c in parts + 1:
			var u := float(c) / parts
			var v := float(r) / parts
			tool.set_uv(Vector2(u, 1.0 - v))
			tool.add_vertex(spot.call(u, v))
	for r in parts:
		for c in parts:
			var k := r * (parts + 1) + c
			for step: int in [0, 1, parts + 2, 0, parts + 2, parts + 1]:
				tool.add_index(k + step)
	return tool.commit()


## Sixty grains at most that one sees fall. They are lit as everything is.
func _grains(own: Dictionary, high: float, shared: int) -> GPUParticles3D:
	var many := GPUParticles3D.new()
	many.amount = int(own["many"]) / shared
	many.lifetime = own["for"]
	many.position.y = high * 0.97
	var way := ParticleProcessMaterial.new()
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	way.emission_box_extents = Vector3(float(own["within"]), 0.02, 0.02)
	way.direction = Vector3(0.0, -1.0, 0.25)
	way.spread = 12.0
	way.initial_velocity_min = 0.05
	way.initial_velocity_max = 0.5
	way.gravity = Vector3(0.0, -float(own["falls"]), 0.0)
	way.scale_min = 0.5
	way.scale_max = 1.6
	many.process_material = way
	var grain := QuadMesh.new()
	grain.size = Vector2.ONE * float(own["size"])
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color(0.42, 0.39, 0.35)
	stone.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	grain.material = stone
	many.draw_pass_1 = grain
	return many


## The volume out of its 8 x 8 layers.
func _layers(file: String) -> ImageTexture3D:
	var whole: Image = (load(file) as Texture2D).get_image()
	if whole.is_compressed():
		whole.decompress()
	whole.clear_mipmaps()
	whole.convert(Image.FORMAT_L8)
	var layers: Array[Image] = []
	for k in 64:
		@warning_ignore("integer_division")
		layers.append(whole.get_region(Rect2i(k % 8 * 64, k / 8 * 64, 64, 64)))
	var made := ImageTexture3D.new()
	made.create(Image.FORMAT_L8, 64, 64, 64, false, layers)
	return made


func _place(at: Array) -> Vector3:
	return Vector3(at[0], at[2], -float(at[1]))
