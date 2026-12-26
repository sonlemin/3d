## project.godot and the export presets after the game moved in beside the ear test (story 1.1,
## AD-12, AD-43, AD-69). Values are written literally from the story; both files are read as
## text through ConfigFile, so the `.eartest` overrides are checked as written, not as applied.
extends TestCase

const PROJECT_PATH: String = "res://project.godot"
const PRESETS_PATH: String = "res://export_presets.cfg"


func _project() -> ConfigFile:
	var config: ConfigFile = ConfigFile.new()
	var err: Error = config.load(PROJECT_PATH)
	_check("project: project.godot parses", err == OK, error_string(err))
	return config


func _test_game_is_the_main_scene() -> void:
	var config: ConfigFile = _project()
	# Story 1.1 Dev Notes, "project.godot: the exact lines".
	_check("project: main scene is res://watch/main.tscn",
			config.get_value("application", "run/main_scene", "") == "res://watch/main.tscn")
	_check("project: name is The Mourning Watch",
			config.get_value("application", "config/name", "") == "The Mourning Watch")


func _test_ear_test_overrides() -> void:
	var config: ConfigFile = _project()
	# AD-43: the ear test's builds (feature `eartest`) keep their name, scene and user folder.
	_check("project: name.eartest is Ear Test",
			config.get_value("application", "config/name.eartest", "") == "Ear Test")
	_check("project: main_scene.eartest is the ear test's scene",
			config.get_value("application", "run/main_scene.eartest", "") == "res://scenes/ear_test.tscn")
	var custom_off: Variant = config.get_value("application", "config/use_custom_user_dir.eartest", "missing")
	_check("project: use_custom_user_dir.eartest is false (app_userdata/Ear Test as before)",
			custom_off is bool and custom_off == false, str(custom_off))


func _test_user_folder_pinned() -> void:
	var config: ConfigFile = _project()
	# Decision with Sonlm, 2026-11-20: the folder is `mourning_watch`, not the working title.
	var custom_on: Variant = config.get_value("application", "config/use_custom_user_dir", "missing")
	_check("project: use_custom_user_dir is true", custom_on is bool and custom_on == true, str(custom_on))
	_check("project: custom_user_dir_name is mourning_watch",
			config.get_value("application", "config/custom_user_dir_name", "") == "mourning_watch")


func _test_physics_ticks() -> void:
	# AD-52: the physics tick is only the simulation's clock, 60 per second. 60 is also the
	# engine's default, and the editor drops a default value's line when it saves project.godot,
	# so the running value is checked and the line is not (decision at code review, 2026-11-20).
	_check("project: the engine runs 60 physics ticks per second", Engine.physics_ticks_per_second == 60)


func _test_canvas_untouched() -> void:
	var config: ConfigFile = _project()
	# AD-69: 1280x720, canvas_items, expand. Never change those lines.
	_check("project: viewport 1280x720",
			config.get_value("display", "window/size/viewport_width", 0) == 1280
			and config.get_value("display", "window/size/viewport_height", 0) == 720)
	_check("project: stretch mode canvas_items",
			config.get_value("display", "window/stretch/mode", "") == "canvas_items")
	_check("project: stretch aspect expand",
			config.get_value("display", "window/stretch/aspect", "") == "expand")


func _test_ear_test_lines_kept() -> void:
	var config: ConfigFile = _project()
	# The ear test's project.godot as of commit 555918b; every one of these lines is kept.
	_check("project: description kept", config.get_value("application", "config/description", "")
			== "Private gray-box test: can players place a cry's direction and level by ear?")
	_check("project: features 4.7 / Forward Plus kept",
			config.get_value("application", "config/features", PackedStringArray())
			== PackedStringArray(["4.7", "Forward Plus"]))
	_check("project: 3d_panning_strength 1.0 kept",
			config.get_value("audio", "general/3d_panning_strength", 0.0) == 1.0)
	_check("project: default bus layout kept",
			config.get_value("audio", "buses/default_bus_layout", "") == "res://default_bus_layout.tres")
	_check("project: untyped_declaration is an error (2)",
			config.get_value("debug", "gdscript/warnings/untyped_declaration", 0) == 2)
	var wav: Variant = config.get_value("importer_defaults", "wav", {})
	_check("project: WAVs import as mono", wav is Dictionary and (wav as Dictionary).get("force/mono", false) == true)
	_check("project: renderer forward_plus kept",
			config.get_value("rendering", "renderer/rendering_method", "") == "forward_plus")
	# On Windows the Forward+ renderer draws through Direct3D 12, as a project made in Godot 4.6 or
	# later does. Through Vulkan the editor closed on opening this project on Sonlm's laptop
	# (2026-12-22, a crash inside the NVIDIA driver). Other systems are not touched by this line.
	_check("project: Direct3D 12 on Windows",
			config.get_value("rendering", "rendering_device/driver.windows", "") == "d3d12")


func _test_no_autoload_no_input_section() -> void:
	var config: ConfigFile = _project()
	# AD-10: no autoloads. AD-20: the input map is registered in code, never in project.godot.
	_check("project: no [autoload] section", not config.has_section("autoload"))
	_check("project: no [input] section", not config.has_section("input"))


func _test_ear_test_presets() -> void:
	var presets: ConfigFile = ConfigFile.new()
	var err: Error = presets.load(PRESETS_PATH)
	_check("presets: export_presets.cfg parses", err == OK, error_string(err))
	# Story 1.1 AC 3: the ear test's two presets, names kept, feature `eartest` added,
	# include filter kept (the ear test's own test counts that line).
	var expected: Dictionary[String, String] = {"preset.0": "Linux", "preset.1": "Windows"}
	for section: String in expected:
		var preset_name: String = expected[section]
		_check("presets: %s is named %s" % [section, preset_name],
				presets.get_value(section, "name", "") == preset_name)
		_check("presets: %s has custom_features eartest" % preset_name,
				presets.get_value(section, "custom_features", "") == "eartest")
		_check("presets: %s keeps its include filter" % preset_name,
				presets.get_value(section, "include_filter", "") == "audio/cries/loudness.json")
		_check("presets: %s still excludes tests and tools" % preset_name,
				presets.get_value(section, "exclude_filter", "") == "tests/*, tools/*")
	_check("presets: no third preset yet (game presets come in epic 2)", not presets.has_section("preset.2"))


# --- Story 2.1: the game's cries arrive beside the ear test's ---------------------------------------

## The ear test's cry folder as committed at b967573 (story 2.1 D12): SHA-256 of every file. Text
## files (.md, .json, .import) are hashed with carriage returns removed, so a checkout with CRLF
## line endings passes too. A file changed, added or removed fails the test.
const EAR_TEST_CRIES: Dictionary[String, String] = {
	"CREDITS.md": "9a2a75e36245afec1d5f9a747c27dde64a7286ea1243d7a59e5e0cedb2086a70",
	"above/319258_the-sound-side_1.wav": "c38f79623b5babc49d1d1f519c9bcc1792e13939159fa4f82dce35f555a02d60",
	"above/319258_the-sound-side_1.wav.import": "55bb083af7410879197ab5a1f8f6805da92e2a576aaa9bc80b52b92e3c459b65",
	"above/320740_aderumoro_1.wav": "d25a376519a34c496080ddc90d195226d5cb1fdfa55f9929bb51833682377bb0",
	"above/320740_aderumoro_1.wav.import": "56065da1e8edf28cb1358427a2475d12af5eceae539cf1a312c08ef7f91f30c8",
	"above/384213_vidrik_1.wav": "90a3261683676d1c1568a3e5fd6584a7ce7f4a7ce209713da10c76f506e38cf1",
	"above/384213_vidrik_1.wav.import": "9a98896756af61e3ebdfca884aa6f647a26a20c745322e9100b0eefc24c0279a",
	"above/384213_vidrik_2.wav": "cda61b079549e5fc6631be778572e883a32ea93ac2f3cfa42e9a52e103496340",
	"above/384213_vidrik_2.wav.import": "859cf91402d2ab533017ad73333be5b6a86469094c6ae9e483566257c50c5419",
	"above/520285_hisoul_1.wav": "053dfaa6a4a77a6f6475ca8ae33bea846a05e25bd503df0b7609e2475f9db3ba",
	"above/520285_hisoul_1.wav.import": "8806ed728e59b838f7511db4213690d1a351fbd71649b788416570a09e5f2367",
	"below/193812_geoneo0_1.wav": "f917342fc942b250094149e68c9bb79bb9fcbef28eb8e702747771881eee52c0",
	"below/193812_geoneo0_1.wav.import": "db5c6fe70fbfbe7bb49e043635fc2845268cac3dd900cdcc64dba81ed0bdaa16",
	"below/271633_carmsie_1.wav": "6e718f9638bd6f20b24cd98feb00e70691c9d51fdc656780f3f66cda25c55ac3",
	"below/271633_carmsie_1.wav.import": "f0c33c651af232286ead8d82b8c863f16a3f098029606ddf4142b01f721d3dee",
	"below/790475_greasyplastic_1.wav": "8d9ccf5a31267399fa96c0e9cd0b35b01007264f1df0574a3cafaca1335f5c1a",
	"below/790475_greasyplastic_1.wav.import": "bca39d3777d58de5558dda6acba11da0bddf8d15ac6dc8da2bfdcaf7fbfccfb8",
	"below/832739_evamusik_1.wav": "d0d1caec9925e929f7aaa715264703d2f5a5dce4c59cf9fd1618d4efc6f550ca",
	"below/832739_evamusik_1.wav.import": "ea093aab3f6227a01e20d72d3d8240b1e4ea4b5a31cbade5447c6eaabbdfafd6",
	"inside/172738_alucardsbride_1.wav": "9710ab193a093764cf995158a3854020ff6e70c58361618b1b6dc2a6bedc7976",
	"inside/172738_alucardsbride_1.wav.import": "80df9d1bbf4309805c33fed63e0c774be24498d3bb113f54b39c16734531d035",
	"inside/172738_alucardsbride_2.wav": "afb034b5200fc4642c4091b314cc3d509ce2f070e68757135ab2b1bea539a22c",
	"inside/172738_alucardsbride_2.wav.import": "1cf4ed6fd05978b27faf50a79728fb0e39a90c75478680d26928468beede4256",
	"inside/218184_mvvoiceacting_1.wav": "2caaa0efda1a73d3933002d9c9930181492e96cb4d44c79928cc4e87e846a495",
	"inside/218184_mvvoiceacting_1.wav.import": "27a7eb8db80f00dc08213372adea129ec359562bf0619cf62e07d871a7eda63f",
	"inside/849642_iamthecomet_1.wav": "453ba5bec1abe228ab4600185c46899577d738a9777ff8c672dd1cbbd8a5615a",
	"inside/849642_iamthecomet_1.wav.import": "0f2bbcd819011c793209053a8dfa0bf74b3c5fcecfed90cb6d41fa8cc89feee1",
	"loudness.json": "f92fe18f9110fd3369d08117e28567583d6c9a01fab510a742e2dbd78bc45146",
}
const EAR_TEST_CRIES_DIR: String = "res://audio/cries"
const GAME_CRIES_DIR: String = "res://audio/watch/cries"


## Every file under `dir`, at any depth, as a path relative to it, sorted.
func _files_under(dir: String, prefix: String = "") -> PackedStringArray:
	var found: PackedStringArray = []
	for file_name: String in DirAccess.get_files_at(dir):
		found.append(prefix + file_name)
	for sub: String in DirAccess.get_directories_at(dir):
		found.append_array(_files_under(dir.path_join(sub), prefix + sub + "/"))
	found.sort()
	return found


## SHA-256 of `bytes`, as hex; of a text file's bytes with every carriage return removed.
func _sha256(bytes: PackedByteArray, is_text: bool) -> String:
	var data: PackedByteArray = bytes
	if is_text:
		data = PackedByteArray()
		for byte: int in bytes:
			if byte != 13:
				data.append(byte)
	var hashing: HashingContext = HashingContext.new()
	hashing.start(HashingContext.HASH_SHA256)
	if not data.is_empty():
		hashing.update(data)
	return hashing.finish().hex_encode()


func _test_ear_test_cries_unchanged() -> void:
	# Story 2.1 AC 1: nothing under game/audio/cries/ changes, now or in a later commit (AD-39: it
	# is never re-cut, re-measured or added to).
	_check("ear test cries: the list holds 28 files (13 clips, their 13 .import files, the credits, the table)",
			EAR_TEST_CRIES.size() == 28)
	var found: PackedStringArray = _files_under(EAR_TEST_CRIES_DIR)
	var listed: PackedStringArray = PackedStringArray(EAR_TEST_CRIES.keys())
	listed.sort()
	_check("ear test cries: no file was added or removed", found == listed, str(found))
	for file_name: String in EAR_TEST_CRIES:
		var path: String = EAR_TEST_CRIES_DIR.path_join(file_name)
		var sum: String = _sha256(FileAccess.get_file_as_bytes(path), not file_name.ends_with(".wav")) \
				if FileAccess.file_exists(path) else "missing"
		_check("ear test cries: %s is as committed" % file_name, sum == EAR_TEST_CRIES[file_name], sum)
	# The check can fail: one byte changed in a copy of a clip, and a carriage return in a text file.
	var clip: PackedByteArray = FileAccess.get_file_as_bytes(EAR_TEST_CRIES_DIR.path_join("above/384213_vidrik_1.wav"))
	_check("ear test cries: the clip was read", clip.size() > 1000, str(clip.size()))
	if clip.size() > 1000:
		clip[1000] = (clip[1000] + 1) % 256
		_check("ear test cries: one byte changed in a clip changes its sum",
				_sha256(clip, false) != EAR_TEST_CRIES["above/384213_vidrik_1.wav"])
	var credits: PackedByteArray = FileAccess.get_file_as_bytes(EAR_TEST_CRIES_DIR.path_join("CREDITS.md"))
	var crlf: PackedByteArray = PackedByteArray()
	for byte: int in credits:
		if byte == 10:
			crlf.append(13)
		crlf.append(byte)
	_check("ear test cries: a text file with CRLF endings has the same sum", crlf.size() > credits.size()
			and _sha256(crlf, true) == EAR_TEST_CRIES["CREDITS.md"])
	credits.append(33)
	_check("ear test cries: one character added to a text file changes its sum",
			_sha256(credits, true) != EAR_TEST_CRIES["CREDITS.md"])


## The clips of `clips` (paths relative to the cry folder) that have no row of their own in
## `credits` (a CREDITS.md's text: a table line that starts with the clip's name), and every
## placeholder among them. A clip named only inside another row (the originals' table lists the
## clips cut from each) is not credited by that.
func _credit_problems(clips: PackedStringArray, credits: String) -> PackedStringArray:
	var problems: PackedStringArray = []
	for clip: String in clips:
		if clip.get_file().to_lower().begins_with("placeholder_"):
			problems.append("placeholder: " + clip)
		if clip.get_extension().to_lower() == "wav" and not ("\n" + credits).contains("\n| `%s` |" % clip):
			problems.append("not credited: " + clip)
	return problems


## Story 2.4 AC 5: what is wrong with one folder of the game's sounds that are not cries. `names`
## are the folder's file names and `credits` its CREDITS.md's text. Wrong: a `.wav` with no table
## row of its own (a line that starts with the clip's name); a `placeholder_*` whose row does not
## say `until` (that it is a stand-in until story 5.9; for the ally's lines, story 2.6 D14, until
## Sonlm's recording replaces it), or does not say that no AI made it; a stand-in beside a real clip
## in the one folder.
func _sound_folder_problems(names: PackedStringArray, credits: String, until: String = "a stand-in until story 5.9") -> PackedStringArray:
	var problems: PackedStringArray = []
	var stand_ins: PackedStringArray = []
	var real: PackedStringArray = []
	for file_name: String in names:
		if file_name.get_extension().to_lower() != "wav":
			continue
		var is_stand_in: bool = file_name.to_lower().begins_with("placeholder_")
		if is_stand_in:
			stand_ins.append(file_name)
		else:
			real.append(file_name)
		var row: String = ""
		for line: String in credits.split("\n"):
			if line.begins_with("| `%s` |" % file_name):
				row = line
		if row.is_empty():
			problems.append("not credited: " + file_name)
			continue
		if is_stand_in and not row.contains(until):
			problems.append("not called %s: %s" % [until, file_name])
		if is_stand_in and not row.contains("no AI"):
			problems.append("does not say no AI: " + file_name)
	if not stand_ins.is_empty() and not real.is_empty():
		problems.append("a stand-in beside a real clip: %s beside %s" % [", ".join(stand_ins), ", ".join(real)])
	return problems


func _test_game_sound_credits() -> void:
	# Story 2.4 AC 5: every `.wav` under audio/watch/ outside cries/ has a row of its own in its
	# folder's CREDITS.md; a stand-in's row says it is one until story 5.9 and that no AI made it;
	# no folder holds a stand-in beside a real clip. The four folders and their one clip each are
	# written out. Story 2.6 (D14): the ally's folder and its six stand-in tones, whose rows say they
	# are stand-ins until Sonlm's recording replaces each.
	var root_dir: String = "res://audio/watch"
	var until_of: Dictionary[String, String] = {"ally": "a stand-in until Sonlm's recording replaces it"}
	var want: Dictionary[String, PackedStringArray] = {
		"ally": PackedStringArray(["placeholder_ally_above_1.wav", "placeholder_ally_below_1.wav", "placeholder_ally_inside_1.wav",
				"placeholder_lesson_again_1.wav", "placeholder_lesson_open_1.wav", "placeholder_lesson_yes_1.wav"]),
		"ambience": PackedStringArray(["placeholder_wind_1.wav"]),
		"bridge": PackedStringArray(["placeholder_strain_1.wav"]),
		"deck": PackedStringArray(["placeholder_hook_1.wav", "placeholder_step_1.wav", "placeholder_trapdoor_1.wav"]),
		"town": PackedStringArray(["placeholder_bell_1.wav"]),
		"tune": PackedStringArray(["placeholder_phrase_1.wav"]),
	}
	var folders: PackedStringArray = []
	for folder: String in DirAccess.get_directories_at(root_dir):
		if folder != "cries":
			folders.append(folder)
	folders.sort()
	_check("game sounds: beside cries/ the folders are ally, ambience, bridge, deck, town and tune", folders == PackedStringArray(["ally",
			"ambience", "bridge", "deck", "town", "tune"]) and folders == PackedStringArray(want.keys()), str(folders))
	for folder: String in folders:
		var dir: String = root_dir.path_join(folder)
		var names: PackedStringArray = DirAccess.get_files_at(dir)
		var clips: PackedStringArray = []
		for file_name: String in names:
			if file_name.get_extension().to_lower() == "wav":
				clips.append(file_name)
		_check("game sounds: %s holds %s" % [folder, want.get(folder, PackedStringArray())], clips == want.get(folder, PackedStringArray()),
				str(clips))
		var credits_path: String = dir.path_join("CREDITS.md")
		_check("game sounds: %s/CREDITS.md exists" % folder, FileAccess.file_exists(credits_path))
		var credits: String = FileAccess.get_file_as_string(credits_path) if FileAccess.file_exists(credits_path) else ""
		var problems: PackedStringArray = _sound_folder_problems(names, credits, until_of.get(folder, "a stand-in until story 5.9"))
		_check("game sounds: every clip of %s has its row, each stand-in says so and says no AI, and none sits beside a real clip" % folder,
				problems.is_empty(), str(problems))
		_check("game sounds: %s's credits name the script that made its stand-in" % folder,
				credits.contains("tools/make_watch_stand_ins.py"))
	# The check can fail.
	var row: String = "| `placeholder_strain_1.wav` | a rope | synthesised | made for this project; no AI, no recording | a stand-in until story 5.9 |"
	var one: PackedStringArray = ["placeholder_strain_1.wav", "placeholder_strain_1.wav.import", "CREDITS.md", "loudness.json"]
	_check("game sounds: a stand-in with its full row is no problem", _sound_folder_problems(one, "# Credits\n\n| Clip |\n|---|\n" + row + "\n").is_empty(),
			str(_sound_folder_problems(one, row)))
	_check("game sounds: a clip the credits do not name is found", _sound_folder_problems(one, "| `placeholder_hook_1.wav` | x |")
			== PackedStringArray(["not credited: placeholder_strain_1.wav"]))
	_check("game sounds: a clip named only inside another row is not credited", _sound_folder_problems(one,
			"| `other.wav` | made from `placeholder_strain_1.wav` | no AI | a stand-in until story 5.9 |")
			== PackedStringArray(["not credited: placeholder_strain_1.wav"]))
	_check("game sounds: a stand-in whose row does not say until story 5.9 is found", _sound_folder_problems(one,
			row.replace("a stand-in until story 5.9", "a stand-in")) == PackedStringArray(["not called a stand-in until story 5.9: placeholder_strain_1.wav"]))
	_check("game sounds: a stand-in whose row does not say no AI is found", _sound_folder_problems(one,
			row.replace("no AI, ", "")) == PackedStringArray(["does not say no AI: placeholder_strain_1.wav"]))
	# Story 2.6: the ally's rows have their own wording, and the other folders' wording does not pass for it.
	var line_row: String = "| `placeholder_ally_below_1.wav` | a soft tone | synthesised | made for this project; no AI, no recording | a stand-in until Sonlm's recording replaces it |"
	var line_names: PackedStringArray = ["placeholder_ally_below_1.wav", "CREDITS.md", "RECORDING.md", "loudness.json"]
	_check("game sounds: an ally stand-in whose row says until Sonlm's recording replaces it is no problem",
			_sound_folder_problems(line_names, line_row, "a stand-in until Sonlm's recording replaces it").is_empty())
	_check("game sounds: one whose row says until story 5.9 instead is found", _sound_folder_problems(line_names,
			line_row.replace("a stand-in until Sonlm's recording replaces it", "a stand-in until story 5.9"),
			"a stand-in until Sonlm's recording replaces it")
			== PackedStringArray(["not called a stand-in until Sonlm's recording replaces it: placeholder_ally_below_1.wav"]))
	_check("game sounds: and the ally's wording does not pass in another folder", _sound_folder_problems(one,
			row.replace("a stand-in until story 5.9", "a stand-in until Sonlm's recording replaces it"))
			== PackedStringArray(["not called a stand-in until story 5.9: placeholder_strain_1.wav"]))
	var mixed: PackedStringArray = ["placeholder_strain_1.wav", "strain_2.wav"]
	_check("game sounds: a stand-in beside a real clip is found", _sound_folder_problems(mixed, row + "\n| `strain_2.wav` | a rope, recorded |")
			== PackedStringArray(["a stand-in beside a real clip: placeholder_strain_1.wav beside strain_2.wav"]))
	_check("game sounds: real clips alone, each with a row, are no problem", _sound_folder_problems(PackedStringArray(["strain_1.wav",
			"strain_2.wav"]), "| `strain_1.wav` | a rope |\n| `strain_2.wav` | a rope |").is_empty())


func _test_game_cry_credits() -> void:
	# NFR21, story 2.1 D13: every clip the game can play is named in its folder's CREDITS.md, and
	# no stand-in sits beside the real clips.
	var credits_path: String = GAME_CRIES_DIR.path_join("CREDITS.md")
	_check("game cries: CREDITS.md exists", FileAccess.file_exists(credits_path))
	var credits: String = FileAccess.get_file_as_string(credits_path) if FileAccess.file_exists(credits_path) else ""
	var files: PackedStringArray = _files_under(GAME_CRIES_DIR) if DirAccess.dir_exists_absolute(GAME_CRIES_DIR) \
			else PackedStringArray()
	var clips: PackedStringArray = []
	for file_name: String in files:
		if file_name.get_extension().to_lower() == "wav":
			clips.append(file_name)
	_check("game cries: 13 clips in the three level folders", clips.size() == 13, str(clips))
	var problems: PackedStringArray = _credit_problems(files, credits)
	_check("game cries: every clip is named in CREDITS.md and none is a placeholder", problems.is_empty(), str(problems))
	_check("game cries: the credits say CC0 1.0 and no AI", credits.contains("CC0 1.0") and credits.contains("No AI"))
	# The check can fail.
	_check("game cries: a clip the credits do not name is found", _credit_problems(PackedStringArray(["above/1_x_1.wav"]),
			credits) == PackedStringArray(["not credited: above/1_x_1.wav"]))
	_check("game cries: a placeholder is found, named in the credits or not", _credit_problems(PackedStringArray([
			"below/placeholder_whisper_1.wav"]), "| `below/placeholder_whisper_1.wav` | a stand-in |")
			== PackedStringArray(["placeholder: below/placeholder_whisper_1.wav"]))
	_check("game cries: a clip named only inside another row is not credited", _credit_problems(PackedStringArray([
			"above/1_x_1.wav"]), "| `above/1__x__take.wav` | WAV | `above/1_x_1.wav` |")
			== PackedStringArray(["not credited: above/1_x_1.wav"]))
	_check("game cries: a clip with a row of its own is", _credit_problems(PackedStringArray(["above/1_x_1.wav"]),
			"# Credits\n\n| Clip | Sound |\n|---|---|\n| `above/1_x_1.wav` | a shriek |\n").is_empty())
	# Nothing of the ear test's is in the game's folder by another route: no .import was copied
	# (each holds its clip's uid, and a copy would duplicate it).
	var uids: Dictionary[String, String] = {}
	var doubled: PackedStringArray = []
	for dir: String in [EAR_TEST_CRIES_DIR, GAME_CRIES_DIR]:
		if not DirAccess.dir_exists_absolute(dir):
			continue
		for file_name: String in _files_under(dir):
			if not file_name.ends_with(".import"):
				continue
			var config: ConfigFile = ConfigFile.new()
			config.load(dir.path_join(file_name))
			var uid: String = config.get_value("remap", "uid", "")
			if uids.has(uid):
				doubled.append("%s and %s" % [uids[uid], dir.path_join(file_name)])
			uids[uid] = dir.path_join(file_name)
	_check("game cries: 26 .import files, no uid shared between the ear test's clips and the game's",
			doubled.is_empty() and uids.size() == 26, "%s %d" % [doubled, uids.size()])
