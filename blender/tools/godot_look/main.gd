extends Node3D
# Not the game: a photo of dressed models (tools/dress.py) in Godot, lit by the values of the game's carried lantern.
#
#     godot --path tools/godot_look -- <tools|dead> <pack>/work/dressed <picture.png> [grey]
#
# tools: needs plank_a, lantern_a, hammer_b, and work/_finish_tools.json, which make/look_finish.py writes for "tools".
# dead: needs plank_a and grappler_a; "grey" gives the dead a shader that takes no colour from the light.

const PALE := "shader_type spatial;
render_mode specular_disabled;
uniform sampler2D colour_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D bump_map : hint_normal, filter_linear_mipmap_anisotropic;
void fragment() {
	ALBEDO = texture(colour_map, UV).rgb;
	NORMAL_MAP = texture(bump_map, UV).rgb;
	ROUGHNESS = 0.95;
}
void light() {
	float strength = max(LIGHT_COLOR.r, max(LIGHT_COLOR.g, LIGHT_COLOR.b));
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * strength / PI * vec3(0.93, 0.95, 1.0);
}"

var _folder: String
var _picture: String
var _frames := 0


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	_folder = words[1]
	_picture = words[2]
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.0191, 0.0191, 0.0228).linear_to_srgb()
	world.environment.ambient_light_energy = 1.0
	add_child(world)
	for k in 10:
		var plank := _load("plank_a")
		plank.position = _place(0.0, 20.0 - 0.3125 - 0.625 * k, -0.04)
		plank.rotation.y = PI if k % 2 == 1 else 0.0
	var camera := Camera3D.new()
	add_child(camera)
	camera.near = 0.02
	if words[0] == "tools":
		_lamp(_place(1.02, 13.62, 1.15), 4.162, 1.6, 0.5)
		var lantern := _load("lantern_a")
		lantern.transform = _from_blender("lantern_a") * lantern.transform
		var hammer := _load("hammer_b")
		hammer.transform = _from_blender("hammer_b") * hammer.transform
		var flame := lantern.find_child("flame*", true, false) as Node3D
		_lamp((flame as MeshInstance3D).global_transform * (flame as MeshInstance3D).get_aabb().get_center(), 1.6, 0.42, 0.8)
		camera.fov = 37.0
		camera.look_at_from_position(_place(1.22, 13.92, 0.94), _place(1.95, 14.99, 0.125))
	else:
		_lamp(_place(0.0, 13.2, 1.15), 4.162, 1.6, 0.5)
		var dead := _load("grappler_a")
		dead.position = _place(-0.42, 14.95, 0.0)
		dead.rotation.y = deg_to_rad(30.0)
		if words.size() > 3:
			_grey(dead)
		camera.fov = rad_to_deg(2.0 * atan(0.625 * tan(deg_to_rad(37.5))))
		camera.look_at_from_position(_place(0.0, 13.2, 1.6), _place(0.0, 15.0, 0.8))


func _process(_delta: float) -> void:
	_frames += 1
	if _frames == 6:
		get_viewport().get_texture().get_image().save_png(_picture)
		print("saved ", _picture)
		get_tree().quit()


func _from_blender(key: String) -> Transform3D:
	# The place that Blender gave a model, in Godot's axes.
	var m: Array = JSON.parse_string(FileAccess.get_file_as_string(_folder.path_join("../_finish_tools.json")))[key]
	var column := func(k: int) -> Vector3: return _place(m[0][k], m[1][k], m[2][k])
	return Transform3D(Basis(column.call(0), column.call(2), -(column.call(1) as Vector3)), column.call(3))


func _place(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


func _lamp(at: Vector3, reach: float, energy: float, decay: float) -> void:
	var lamp := OmniLight3D.new()
	add_child(lamp)
	lamp.position = at
	lamp.omni_range = reach
	lamp.light_energy = energy
	lamp.omni_attenuation = decay
	lamp.light_color = Color(1.0, 0.78, 0.5)


func _load(file: String) -> Node3D:
	var state := GLTFState.new()
	var document := GLTFDocument.new()
	var fault := document.append_from_file(_folder.path_join(file + ".glb"), state)
	assert(fault == OK, "cannot read " + file)
	var model := document.generate_scene(state) as Node3D
	add_child(model)
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in mesh.mesh.get_surface_count():
			var material := mesh.mesh.surface_get_material(k) as BaseMaterial3D
			if material != null:
				material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				material.albedo_texture = _smaller_too(material.albedo_texture, false)
				material.normal_texture = _smaller_too(material.normal_texture, true)
				material.roughness_texture = _smaller_too(material.roughness_texture, false)
				material.metallic_texture = material.roughness_texture
				if not has_meta("told_" + file) and material.albedo_texture != null:
					set_meta("told_" + file, true)
					print(file, ": colour ", material.albedo_texture.get_size(), ", mipmaps ", material.albedo_texture.get_image().has_mipmaps(), ", normal ", material.normal_enabled, ", rough ", material.roughness_texture != null, ", metal ", material.metallic_texture != null)
	return model


func _smaller_too(texture: Texture2D, normals: bool) -> Texture2D:
	# The game's import makes the small copies of each texture; read straight from a file, they are missing.
	if texture == null or texture.get_image().has_mipmaps():
		return texture
	var image := texture.get_image()
	image.generate_mipmaps(normals)
	return ImageTexture.create_from_image(image)


func _grey(model: Node3D) -> void:
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for k in mesh.mesh.get_surface_count():
			var old := mesh.mesh.surface_get_material(k) as BaseMaterial3D
			var made := ShaderMaterial.new()
			made.shader = Shader.new()
			made.shader.code = PALE
			made.set_shader_parameter("colour_map", old.albedo_texture)
			made.set_shader_parameter("bump_map", old.normal_texture)
			mesh.set_surface_override_material(k, made)
