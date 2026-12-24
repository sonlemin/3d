class_name SkyFiles
extends Node3D
## Sets a whole sky from sky.json: the sky itself, the far light (sun, moon, lightning), the even light, fog, rain, snow, and lightning.
##
##     var sky := SkyFiles.new()
##     add_child(sky)
##     sky.set_sky(&"rain")                # one of sky.names(); `true` behind it: the low setting
##     sky.cover(bridge)                   # lays water or snow over the models below this node; not over the dead, not over hands
##
## It makes what it needs as its own children. It sets no loudness, and it does not touch the lamps: what the gate and the lantern burn with
## under this sky is in `now["lamps"]`. `struck` tells the second of a stroke of lightning, and when its thunder may come.

signal struck(strength: float, thunder_after: float)

@export_dir var folder := "res://out/sky"
## The storm strikes by itself, as sky.json says. Off: only strike() does.
@export var strikes_by_itself := true

var now: Dictionary = {}                                         ## the settings of this sky
var setting: Dictionary = {}                                     ## "low" or "high" of sky.json
var environment: Environment
var far_light: DirectionalLight3D

var _all: Dictionary = {}
var _pictures: Dictionary[String, Texture2D] = {}
var _sky_paint: ShaderMaterial
var _sheet: ShaderMaterial                                       # water or snow over things
var _falls: Array[Node3D] = []                                   # these follow the eye
var _fog: FogVolume
var _storm: Dictionary = {}
var _strokes: Array[Dictionary] = []                             # those that are still to come or still glow
var _clock := 0.0
var _chance := RandomNumberGenerator.new()


func _init() -> void:
	environment = Environment.new()
	far_light = DirectionalLight3D.new()


func _ready() -> void:
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	add_child(far_light)
	far_light.visible = false


func names() -> PackedStringArray:
	return PackedStringArray((_read()["skies"] as Dictionary).keys())


func set_sky(id: StringName, low := false) -> void:
	var all := _read()
	assert((all["skies"] as Dictionary).has(String(id)), "no such sky: %s" % id)
	now = all["skies"][String(id)]
	setting = all["low" if low else "high"]
	_pictures.clear()                                            # one sky's pictures at a time
	_strokes.clear()
	_clock = 0.0
	_paint_sky()
	_set_far_light()
	_set_air()
	_set_falls()
	_storm = now.get("lightning", {})
	if not _storm.is_empty() and strikes_by_itself:
		for stroke: Dictionary in _storm["strokes"]:
			_strokes.append({"at": stroke["second"], "strength": stroke["strength"], "bolt": stroke["bolt"], "told": false})
	_dress_sheet()


## One stroke of lightning, now. `bolt`: "a", "b", "c", or nothing for a light behind the clouds. It swells and dies in 1.35 seconds, and none begins
## within 1.5 seconds of the last: nothing in this game may flicker faster than three times a second.
func strike(strength := 1.0, bolt := "") -> bool:
	if _storm.is_empty():
		return false
	for other in _strokes:
		if absf(float(other["at"]) - _clock) < float(_storm["never_closer_than"]):
			return false
	_strokes.append({"at": _clock + 0.06, "strength": strength, "bolt": bolt if bolt != "" else null, "told": false})
	return true


## Lays water or snow over every mesh below `root`: each of them is drawn a second time. In the low setting only snow is laid, no water.
func cover(root: Node) -> void:
	if _sheet == null:
		_sheet = ShaderMaterial.new()
		_sheet.shader = _shader("wet.gdshader")
		_dress_sheet()
	var surfaces: Dictionary = now["surfaces"]
	var needed := float(surfaces["snow"]) > 0.0 or (bool(setting["overlay"]) and float(surfaces["wet"]) > 0.0)
	for mesh: GeometryInstance3D in root.find_children("*", "GeometryInstance3D", true, false):
		mesh.material_overlay = _sheet if needed else null


func _process(delta: float) -> void:
	_clock += delta
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		var at := camera.global_position
		if _fog != null:
			(_fog.material as ShaderMaterial).set_shader_parameter("eye", at)
		for fall in _falls:
			var ground: Array = fall.get_meta(&"ground", [])
			fall.global_position = at if ground.is_empty() else Vector3(ground[0], ground[1], clampf(at.z, ground[2], ground[3]))
	if not _storm.is_empty():
		_lighten()


# ---------------------------------------------------------------------------------------------------------- the sky
func _paint_sky() -> void:
	_sky_paint = ShaderMaterial.new()
	_sky_paint.shader = _shader("sky.gdshader", "" if bool(setting["clouds_move"]) else "#define STILL\n")
	var even: Dictionary = now["even_light"]
	_give({
		"panorama": _picture(now["panorama"]), "multiply": now["multiply"],
		"even_share": even["share"], "even_middle": _vector(even["middle"]), "even_up": _vector(even["up"]),
	})
	var clouds: Dictionary = now["clouds"]
	if clouds.has("wind"):
		_give({"wind": Vector2(clouds["wind"][0], clouds["wind"][1]), "period": clouds["period"], "still_at": _vector(clouds["still_at"]), "still_wide": clouds["still_wide"]})
	else:
		_give({"turns": clouds["whole_turns_an_hour"]})
	if now.has("open"):
		_give({"open_map": _picture(now["open"])})
	if now.has("stars"):
		_give({"stars_map": _picture(now["stars"]["picture"]), "stars": now["stars"]["strength"]})
	if now.has("moon"):
		var moon: Dictionary = now["moon"]
		_give({"moon_map": _picture(moon["picture"]), "moon": moon["strength"], "moon_way": _vector(moon["at"]), "moon_right": _vector(moon["right"]),
			"moon_up": _vector(moon["up"]), "moon_size": sin(deg_to_rad(float(moon["half_width_degrees"])))})
	if now.has("rainbow"):
		var bow: Dictionary = now["rainbow"]
		_give({"bow_map": _picture(bow["picture"]), "bow": bow["strength"], "bow_middle": _vector(bow["middle"]), "bow_scale": bow["picture_times"]})
	if now.has("lightning"):
		var storm: Dictionary = now["lightning"]
		_give({"flash_map": _picture(storm["flash_picture"]), "flash_multiply": Vector3.ONE * float(storm["flash_multiply"])})
	var sky := Sky.new()
	sky.sky_material = _sky_paint
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	sky.radiance_size = {32: Sky.RADIANCE_SIZE_32, 64: Sky.RADIANCE_SIZE_64, 128: Sky.RADIANCE_SIZE_128}[int(setting["sky_size"])]
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_sky_contribution = 1.0
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR


func _give(values: Dictionary) -> void:
	for word: String in values:
		_sky_paint.set_shader_parameter(word, values[word])


func _set_far_light() -> void:
	far_light.visible = now.has("light") and not now.has("lightning")
	if not now.has("light"):
		return
	var light: Dictionary = now["light"]
	var from := _vector(light["from"])
	far_light.basis = Basis.looking_at(-from, Vector3.UP)
	far_light.light_energy = float(light["energy"])
	far_light.light_color = _colour(light["colour"])
	far_light.light_angular_distance = float(light["angular_distance"])
	far_light.light_volumetric_fog_energy = float(light["in_the_fog"])
	far_light.light_specular = float(light["specular"])
	far_light.shadow_enabled = bool(light["shadow"])
	far_light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	far_light.directional_shadow_max_distance = 80.0
	far_light.shadow_normal_bias = 1.0
	far_light.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY


func _set_air() -> void:
	if _fog != null:
		_fog.queue_free()
		_fog = null
	environment.fog_enabled = false
	environment.volumetric_fog_enabled = false
	if bool(setting["fog_body"]) and now.has("fog_body"):
		_fog_body(now["fog_body"])
		return
	var air: Dictionary = now["fog_plain"]
	environment.fog_enabled = true
	environment.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	environment.fog_density = float(air["density"])
	environment.fog_light_color = _colour(air["colour"])
	environment.fog_light_energy = 1.0
	environment.fog_sun_scatter = 0.0
	environment.fog_sky_affect = 0.0                             # the panorama has its own mist at the horizon
	environment.fog_height_density = 0.0
	if air["sea_top"] != null:
		environment.fog_height = float(air["sea_top"])
		environment.fog_height_density = float(air["sea"])


func _fog_body(body: Dictionary) -> void:
	environment.volumetric_fog_enabled = true
	environment.volumetric_fog_density = float(body["thin"])
	environment.volumetric_fog_albedo = _colour(body["colour"])
	if float(body["beyond"]) > 0.0:                              # what lies farther off than the fog's body reaches: the far ridge
		environment.fog_enabled = true
		environment.fog_mode = Environment.FOG_MODE_DEPTH
		environment.fog_light_color = _colour(now["fog_plain"]["colour"])
		environment.fog_density = 1.0
		environment.fog_height_density = 0.0
		environment.fog_sky_affect = 0.0
		environment.fog_depth_begin = float(body["length"])
		environment.fog_depth_end = float(body["beyond"])
		environment.fog_depth_curve = 0.6
	environment.volumetric_fog_emission_energy = 0.0
	environment.volumetric_fog_length = float(body["length"])
	environment.volumetric_fog_anisotropy = float(body["along"])
	environment.volumetric_fog_ambient_inject = float(body["sky_in_the_fog"])
	environment.volumetric_fog_gi_inject = 0.0
	environment.volumetric_fog_sky_affect = float(body["on_the_sky"])
	var paint := ShaderMaterial.new()
	paint.shader = _shader("sky_fog.gdshader")
	for word: String in ["bank", "bank_foot", "bank_high", "gorge", "gorge_top", "gorge_soft", "gorge_fall", "gorge_light", "town", "deck", "size", "torn", "billows", "billow"]:
		paint.set_shader_parameter(word, body[word])
	paint.set_shader_parameter("body", _colour(body["colour"]))
	paint.set_shader_parameter("wind", Vector2(body["wind"][0], body["wind"][1]))
	paint.set_shader_parameter("noise", _noise_block())
	_fog = FogVolume.new()
	_fog.shape = RenderingServer.FOG_VOLUME_SHAPE_WORLD
	_fog.material = paint
	add_child(_fog)


# ---------------------------------------------------------------------------------------------------------- what falls
func _set_falls() -> void:
	for fall in _falls:
		fall.queue_free()
	_falls.clear()
	var share := float(setting["falls_share"])
	if now.has("rain"):
		var rain: Dictionary = now["rain"]
		_near_rain(rain, share)
		for ring: Dictionary in rain["far"]["rings"]:
			if bool(setting["near_ring"]) or not (rain["far"]["only_low"] as Array).has(ring["channel"]):
				_ring_of_rain(rain, ring)
		_splashes(rain, share)
	if now.has("snow"):
		for depth: Dictionary in now["snow"]["depths"]:
			_snowfall(now["snow"], depth, share)


func _near_rain(rain: Dictionary, share: float) -> void:
	var near: Dictionary = rain["near"]
	var box := _vector(near["box"])
	var speed := float(rain["speed"])
	var way := Vector3(rain["wind"][0], -speed, rain["wind"][1])
	var life := box.y / speed
	var made := _particles(int(float(near["count"]) * share), life, box, Vector3(-way.x * life * 0.5, box.y * 0.5, -way.z * life * 0.5), 0.0)
	var work := made.process_material as ParticleProcessMaterial
	work.direction = way.normalized()
	work.initial_velocity_min = way.length() * 0.92
	work.initial_velocity_max = way.length() * 1.08
	var paint := _fall_paint(rain, float(near["strength"]))
	paint.set_shader_parameter("strokes", true)
	work.particle_flag_align_y = true
	_leaf(made, Vector2(float(near["wide"]) * 2.0, float(near["long"])), paint)


func _ring_of_rain(rain: Dictionary, ring: Dictionary) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var radius := float(ring["radius"])
	var high := float(ring["high"])
	for k in 49:
		var a := TAU * k / 48.0
		for v in 2:
			tool.set_uv(Vector2(k / 48.0, v))
			tool.set_uv2(Vector2(0.0, high * v))
			tool.add_vertex(Vector3(sin(a) * radius, high * (v - 0.42), -cos(a) * radius))
	var made := MeshInstance3D.new()
	made.mesh = tool.commit()
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := ShaderMaterial.new()
	paint.shader = _shader("rain_far.gdshader")
	paint.set_shader_parameter("picture", _picture(rain["far"]["picture"]))
	paint.set_shader_parameter("depth", int(ring["channel"]))
	paint.set_shader_parameter("tile", Vector2(ring["tile"][0], ring["tile"][1]))
	paint.set_shader_parameter("around", TAU * radius)
	paint.set_shader_parameter("speed", rain["speed"])
	paint.set_shader_parameter("wind", Vector2(rain["wind"][0], rain["wind"][1]))
	paint.set_shader_parameter("cut", ring["cut"])
	paint.set_shader_parameter("much", float(ring["strength"]) * float(setting["far_rain_times"]))
	paint.set_shader_parameter("gain", rain["lamps"])
	paint.set_shader_parameter("air", now["fog_plain"]["density"])
	paint.set_shader_parameter("even", _vector(rain["even"]))
	made.material_override = paint
	_keep(made)


func _splashes(rain: Dictionary, share: float) -> void:
	var about: Dictionary = rain["splashes"]
	var size := float(about["size"])
	var made := _particles(int(float(about["alive"]) * share), float(about["life"]), Vector3(about["box"][0], 0.0, about["box"][1]), Vector3.ZERO, 0.3)
	var ground: Array = about["ground"]                          # where the deck is: they land there and nowhere else; the crown's foot stands a little under its picture's middle
	made.set_meta(&"ground", [ground[0], float(ground[1]) + size * 0.36, ground[2], ground[3]])
	var work := made.process_material as ParticleProcessMaterial
	work.anim_speed_min = 1.0
	work.anim_speed_max = 1.0
	work.scale_min = 0.6
	work.scale_max = 1.25
	var paint := _fall_paint(rain, float(about["strength"]))
	paint.set_shader_parameter("picture", _picture(about["picture"]))
	_leaf(made, Vector2(size, size), paint)


func _snowfall(snow: Dictionary, depth: Dictionary, share: float) -> void:
	var box := _vector(depth["box"])
	var speed := float(snow["speed"])
	var life := box.y / speed
	var made := _particles(int(float(depth["count"]) * share), life, box, Vector3(-float(snow["wind"][0]) * life * 0.5, box.y * 0.5, -float(snow["wind"][1]) * life * 0.5), 0.0)
	var work := made.process_material as ParticleProcessMaterial
	work.direction = Vector3(snow["wind"][0], -speed, snow["wind"][1]).normalized()
	work.initial_velocity_min = speed * 0.85
	work.initial_velocity_max = speed * 1.15
	work.spread = 6.0
	work.anim_offset_min = 0.0
	work.anim_offset_max = 0.999
	work.angle_min = -180.0
	work.angle_max = 180.0
	work.scale_min = 0.6
	work.scale_max = 1.4
	var paint := _fall_paint(snow, float(depth["strength"]))
	paint.set_shader_parameter("pixels", 3.4)
	paint.set_shader_parameter("sway", 0.12)                     # Godot's own turbulence would take the falling out of them: they stayed at the top
	paint.set_shader_parameter("picture", _picture(snow["picture"]))
	_leaf(made, Vector2.ONE * float(depth["size"]), paint)


func _particles(count: int, life: float, box: Vector3, over: Vector3, uneven: float) -> GPUParticles3D:
	var made := GPUParticles3D.new()
	made.amount = maxi(1, count)
	made.lifetime = life
	made.preprocess = life
	made.local_coords = false
	made.randomness = uneven
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	made.visibility_aabb = AABB(-box * 1.5, box * 3.0).grow(4.0)
	var work := ParticleProcessMaterial.new()
	work.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	work.emission_box_extents = Vector3(box.x * 0.5, 0.02, box.z * 0.5)
	work.emission_shape_offset = over
	work.gravity = Vector3.ZERO
	work.spread = 0.0
	made.process_material = work
	_keep(made)
	return made


func _fall_paint(about: Dictionary, strength: float) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = _shader("falls.gdshader")
	paint.set_shader_parameter("even", _vector(about["even"]))
	paint.set_shader_parameter("gain", about["lamps"])
	paint.set_shader_parameter("air", now["fog_plain"]["density"])
	paint.set_shader_parameter("much", strength)
	return paint


func _leaf(made: GPUParticles3D, size: Vector2, paint: ShaderMaterial) -> void:
	var leaf := QuadMesh.new()
	leaf.size = Vector2.ONE                                      # the shader makes the leaf, and turns it to the eye
	paint.set_shader_parameter("leaf", size)
	leaf.material = paint
	made.draw_pass_1 = leaf


func _keep(made: Node3D) -> void:
	add_child(made)
	_falls.append(made)


# ---------------------------------------------------------------------------------------------------------- lightning
func _lighten() -> void:
	var flash := 0.0
	var bolt := 0.0
	for k in range(_strokes.size() - 1, -1, -1):
		var stroke := _strokes[k]
		var since := _clock - float(stroke["at"])
		if since > 1.4:
			_strokes.remove_at(k)
			if _strokes.is_empty() and strikes_by_itself:
				var letter: Variant = [null, "a", "b", "c"][_chance.randi_range(0, 3)]
				_strokes.append({"at": _clock + _chance.randf_range(_storm["then_every"][0], _storm["then_every"][1]), "strength": _chance.randf_range(0.6, 1.0), "bolt": letter, "told": false})
			continue
		if since < -0.06:
			continue
		if not stroke["told"]:
			stroke["told"] = true
			if stroke["bolt"] != null:
				var about: Dictionary = _storm["bolts"][stroke["bolt"]]
				var high := float(_storm["high"]) / float(_storm["far_away"])
				var a := deg_to_rad(float(_storm["across"]))
				_give({"bolt_map": _picture(about["picture"]), "bolt_glow_map": _picture(about["glow"]), "bolt_way": Vector3(sin(a), 0.0, -cos(a)),
					"bolt_size": Vector2(high * float(about["wide_by_high"]) * 0.5, high)})
			struck.emit(float(stroke["strength"]), float(_storm["thunder_after"]))
		flash = maxf(flash, _swell(since) * float(stroke["strength"]))
		if stroke["bolt"] != null and since < float(_storm["bolt_seen"][1]):
			bolt = maxf(bolt, minf(1.0, _swell(since) * 1.6))
	_give({"flash": flash, "bolt": bolt})
	far_light.visible = flash > 0.001
	far_light.light_energy = float(now["light"]["energy"]) * flash


func _swell(since: float) -> float:
	var points: Array = _storm["swell"]
	for k in points.size() - 1:
		if since <= float(points[k + 1][0]):
			return lerpf(points[k][1], points[k + 1][1], smoothstep(points[k][0], points[k + 1][0], since))
	return 0.0


# ---------------------------------------------------------------------------------------------------------- water and snow on things
func _dress_sheet() -> void:
	if _sheet == null:
		return
	var about: Dictionary = now["surfaces"]
	_sheet.set_shader_parameter("air", now["fog_plain"]["density"])
	_sheet.set_shader_parameter("film", about["wet"])
	_sheet.set_shader_parameter("rings", about["rings"])
	_sheet.set_shader_parameter("snow", about["snow"])
	_sheet.set_shader_parameter("snow_colour", _vector(about["snow_colour"]))
	_sheet.set_shader_parameter("noise", _noise_sheet())
	if float(about["rings"]) > 0.0:
		_sheet.set_shader_parameter("ring_maps", _cut(about["rings_picture"]))


## The sixteen pictures of rings.png as layers, so that each repeats by itself.
func _cut(file: String) -> Texture2DArray:
	var whole := _image(file)
	@warning_ignore("integer_division")
	var side := whole.get_width() / 4
	var layers: Array[Image] = []
	for k in 16:
		@warning_ignore("integer_division")
		var one := whole.get_region(Rect2i(k % 4 * side, k / 4 * side, side, side))
		one.convert(Image.FORMAT_RGB8)
		one.generate_mipmaps(true)
		layers.append(one)
	var made := Texture2DArray.new()
	made.create_from_images(layers)
	return made


# ---------------------------------------------------------------------------------------------------------- small things
func _read() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("sky.json")))
	return _all


func _shader(file: String, before := "") -> Shader:
	if before == "" and ResourceLoader.exists(folder.path_join(file)):
		return load(folder.path_join(file)) as Shader
	var made := Shader.new()
	var code := FileAccess.get_file_as_string(folder.path_join(file))
	made.code = code.replace("shader_type sky;", "shader_type sky;\n" + before)
	return made


func _picture(file: String) -> Texture2D:
	if not _pictures.has(file):
		var path := folder.path_join(file)
		if ResourceLoader.exists(path):
			_pictures[file] = load(path) as Texture2D
		else:
			_pictures[file] = ImageTexture.create_from_image(_image(file))
	return _pictures[file]


func _image(file: String) -> Image:
	var path := folder.path_join(file)
	var image: Image
	if ResourceLoader.exists(path):
		image = (load(path) as Texture2D).get_image()
		if image.is_compressed():
			image.decompress()
	else:
		image = Image.load_from_file(path)
	if not image.has_mipmaps():
		image.generate_mipmaps()
	return image


func _noise_block() -> NoiseTexture3D:
	var made := NoiseTexture3D.new()
	made.width = 48
	made.height = 48
	made.depth = 48
	made.seamless = true
	made.noise = _noise(3, 0.125)
	return made


func _noise_sheet() -> NoiseTexture2D:
	var made := NoiseTexture2D.new()
	made.width = 256
	made.height = 256
	made.seamless = true
	made.generate_mipmaps = true
	made.noise = _noise(3, 0.02)
	return made


func _noise(octaves: int, often: float) -> FastNoiseLite:
	var made := FastNoiseLite.new()
	made.noise_type = FastNoiseLite.TYPE_PERLIN
	made.frequency = often
	made.fractal_octaves = octaves
	return made


func _vector(v: Array) -> Vector3:
	return Vector3(v[0], v[1], v[2])


## sky.json counts in light; a Color for Godot's own settings is counted as on a screen.
func _colour(v: Array) -> Color:
	return Color(v[0], v[1], v[2]).linear_to_srgb()
