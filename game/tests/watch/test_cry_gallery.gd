## The cry gallery (story 2.1 AC 7, D1): the debug page `--show=cry_gallery` opens, for Sonlm's
## M1 and M2. It plays every clip of the session's library in turn from straight ahead, each at its
## measured gain through CrySlot1 and its level's bus, 1.5 s of quiet before each (4 s after a
## below clip, whose echo rings on; Sonlm's choice at the code review, 2026-11-29), with no end,
## and names what is playing in one line. What it sounds like is M1 and M2: nothing here hears it.
##
## Each case opens it in a SubViewport of the canvas size, on a library of fakes. The game's buses
## are installed first, as Main does before any screen; _after_all() puts the ear test's back.
extends TestCase

## Story 2.1 AC 1: the 13 clips in hand, written out, for the widest line and the characters.
const REAL_NAMES: PackedStringArray = ["319258_the-sound-side_1", "320740_aderumoro_1", "384213_vidrik_1", "384213_vidrik_2",
		"520285_hisoul_1", "172738_alucardsbride_1", "172738_alucardsbride_2", "218184_mvvoiceacting_1", "849642_iamthecomet_1",
		"193812_geoneo0_1", "271633_carmsie_1", "790475_greasyplastic_1", "832739_evamusik_1"]

var _port: SubViewport


func _before_all() -> void:
	FakeCries.clear()
	EngineGlobals.apply()


func _after_all() -> void:
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	FakeCries.clear()


func _session(listed: Dictionary, gains: Dictionary = {}) -> WatchSession:
	var table: Dictionary = FakeCries.table_for(listed)
	for clip_path: String in gains:
		(table["gains_db"] as Dictionary)[clip_path] = gains[clip_path]
	var cries: WatchCryLibrary = FakeCries.library(listed, table)
	cries.discover()
	return WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries)


func _open(session: WatchSession, size: Vector2i = Vector2i(1280, 720)) -> CryGallery:
	_port = SubViewport.new()
	_port.size = size
	root.add_child(_port)
	var gallery: CryGallery = DebugTools.new().make_gallery(session) as CryGallery
	_port.add_child(gallery)
	return gallery


## The gallery opened and its first quiet (1.5 s) over: the first clip is playing.
func _open_playing(session: WatchSession) -> CryGallery:
	var gallery: CryGallery = _open(session)
	gallery.tick(1.5, false)
	return gallery


func _close() -> void:
	root.remove_child(_port)
	_port.free()
	_port = null


func _player(gallery: CryGallery) -> AudioStreamPlayer3D:
	return gallery.get_node_or_null("Player") as AudioStreamPlayer3D


func _line(gallery: CryGallery) -> Label:
	return gallery.get_node_or_null("Page/Line") as Label


func _send(bus_name: StringName) -> StringName:
	return AudioServer.get_bus_send(AudioServer.get_bus_index(bus_name))


func _test_opens_on_quiet_then_the_first_clip() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var gallery: CryGallery = _open(_session(listed, {FakeCries.path("above", "11_ann_1.wav"): -1.4}))
	var player: AudioStreamPlayer3D = _player(gallery)
	_check("gallery: it has a player and a line", player != null and _line(gallery) != null)
	if player == null or _line(gallery) == null:
		_close()
		return
	# It opens on 1.5 s of quiet: nothing sounds when a 120-frame smoke run quits (Godot logs a
	# leak when the game quits while a stream is sounding).
	_check("gallery: it opens on quiet: no clip yet, nothing playing, the line says how many clips there are",
			gallery.current_clip().is_empty() and not player.playing and player.stream == null
			and _line(gallery).text == "4 cry clips", _line(gallery).text)
	gallery.tick(1.4, false)
	_check("gallery: after 1.4 s, still quiet", gallery.current_clip().is_empty() and not player.playing)
	gallery.tick(0.1, false)
	_check("gallery: after 1.5 s, above's first clip", gallery.current_clip() == FakeCries.path("above", "11_ann_1.wav"),
			gallery.current_clip())
	_check("gallery: the player holds that clip's stream and is playing", player.stream
			== gallery.session.cries.stream_for(FakeCries.path("above", "11_ann_1.wav")) and player.playing)
	_check("gallery: at its measured gain (-1.4 dB)", is_equal_approx(player.volume_db, -1.4), str(player.volume_db))
	_check("gallery: through CrySlot1, routed to Above", player.bus == &"CrySlot1" and _send(&"CrySlot1") == &"Above",
			"%s %s" % [player.bus, _send(&"CrySlot1")])
	# The line names what is playing; the label style shows it in capitals.
	_check("gallery: the line reads 'above 1 of 1 · 11_ann_1 · gain −1.4 dB'", _line(gallery).text
			== "above 1 of 1 · 11_ann_1 · gain −1.4 dB", _line(gallery).text)
	_close()


func _test_plays_every_clip_in_turn() -> void:
	var listed: Dictionary = FakeCries.good_listing()
	var gallery: CryGallery = _open_playing(_session(listed, {FakeCries.path("inside", "22_bo_2.wav"): 3.0}))
	var player: AudioStreamPlayer3D = _player(gallery)
	# While the clip sounds, nothing moves on, however long.
	gallery.tick(30.0, true)
	_check("gallery: while a clip plays the gallery waits", gallery.current_clip() == FakeCries.path("above", "11_ann_1.wav"))
	# 1.5 s of quiet between two clips (GALLERY_GAP_S).
	gallery.tick(1.4, false)
	_check("gallery: after 1.4 s of quiet, still the same clip", gallery.current_clip() == FakeCries.path("above", "11_ann_1.wav"))
	gallery.tick(0.1, false)
	_check("gallery: after 1.5 s of quiet, inside's first clip", gallery.current_clip() == FakeCries.path("inside", "22_bo_1.wav"),
			gallery.current_clip())
	_check("gallery: routed to Inside, playing, at its gain (0 dB)", _send(&"CrySlot1") == &"Inside" and player.playing
			and player.volume_db == 0.0 and player.stream == gallery.session.cries.stream_for(FakeCries.path("inside", "22_bo_1.wav")))
	_check("gallery: the line reads 'inside 1 of 2 · 22_bo_1 · gain +0.0 dB'", _line(gallery).text
			== "inside 1 of 2 · 22_bo_1 · gain +0.0 dB", _line(gallery).text)
	# The quiet is counted afresh after each clip: a clip heard again restarts it.
	gallery.tick(1.0, false)
	gallery.tick(0.1, true)
	gallery.tick(1.0, false)
	_check("gallery: quiet broken by sound does not add up", gallery.current_clip() == FakeCries.path("inside", "22_bo_1.wav"))
	gallery.tick(0.5, false)
	_check("gallery: then inside's second clip, at +3.0 dB", gallery.current_clip() == FakeCries.path("inside", "22_bo_2.wav")
			and is_equal_approx(player.volume_db, 3.0) and _line(gallery).text == "inside 2 of 2 · 22_bo_2 · gain +3.0 dB",
			_line(gallery).text)
	gallery.tick(1.5, false)
	_check("gallery: then below's, routed to Below", gallery.current_clip() == FakeCries.path("below", "33_cy_1.wav")
			and _send(&"CrySlot1") == &"Below" and _line(gallery).text == "below 1 of 1 · 33_cy_1 · gain +0.0 dB",
			_line(gallery).text)
	# After a below clip the quiet is 4 s, not 1.5: the cave's echo rings on under what comes next
	# (measured 13 to 18 dB under the clip at 1.5 s; Sonlm's choice at the code review).
	gallery.tick(1.5, false)
	_check("gallery: 1.5 s after a below clip, still that clip", gallery.current_clip() == FakeCries.path("below", "33_cy_1.wav"),
			gallery.current_clip())
	gallery.tick(2.4, false)
	_check("gallery: 3.9 s after it, still that clip", gallery.current_clip() == FakeCries.path("below", "33_cy_1.wav"),
			gallery.current_clip())
	# No end: it starts over.
	gallery.tick(0.1, false)
	_check("gallery: 4 s after the last clip it starts over at above's first", gallery.current_clip()
			== FakeCries.path("above", "11_ann_1.wav") and _send(&"CrySlot1") == &"Above" and player.playing)
	# The longer quiet belongs to the below clip only: after above's, 1.5 s again.
	gallery.tick(1.5, false)
	_check("gallery: and 1.5 s after that above clip, inside's first again", gallery.current_clip()
			== FakeCries.path("inside", "22_bo_1.wav"), gallery.current_clip())
	_check("gallery: the quiet after a clip is 1.5 s above and inside, 4 s below",
			CryGallery.gap_after(NightTypes.Level.ABOVE) == 1.5 and CryGallery.gap_after(NightTypes.Level.INSIDE) == 1.5
			and CryGallery.gap_after(NightTypes.Level.BELOW) == 4.0)
	_check("gallery: only CrySlot1 was routed; the other slots rest on Cries", _send(&"CrySlot2") == &"Cries"
			and _send(&"CrySlot3") == &"Cries" and _send(&"CrySlot4") == &"Cries")
	_close()


func _test_the_player_is_the_games() -> void:
	# D2, D3: the same player type and settings the game plays with and the tool measures with,
	# 1 m straight ahead of the listener at ear height (1.6 m), the listener facing -Z.
	var gallery: CryGallery = _open_playing(_session(FakeCries.good_listing()))
	var player: AudioStreamPlayer3D = _player(gallery)
	var listener: Camera3D = gallery.get_node_or_null("Listener") as Camera3D
	_check("gallery: it has a listener camera, the current one", listener != null and listener.current)
	if listener != null:
		_check("gallery: the listener is at ear height, unturned (facing -Z)", listener.global_position.is_equal_approx(
				Vector3(0.0, 1.6, 0.0)) and listener.global_basis.is_equal_approx(Basis.IDENTITY), str(listener.global_position))
		_check("gallery: the player is 1 m straight ahead of it", player.global_position.is_equal_approx(Vector3(0.0, 1.6, -1.0)),
				str(player.global_position))
		_check("gallery: the page behind is the world colour #070707", listener.environment != null
				and listener.environment.background_mode == Environment.BG_COLOR
				and listener.environment.background_color.is_equal_approx(Color("#070707")))
	_check("gallery: the player is set up as a cry player (no attenuation, no filter, no doppler, 24 dB, full panning)",
			player.attenuation_model == AudioStreamPlayer3D.ATTENUATION_DISABLED and player.attenuation_filter_db == 0.0
			and player.doppler_tracking == AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED and player.max_db == 24.0
			and player.panning_strength == 1.0)
	_close()


func _test_the_line_is_the_themes() -> void:
	# The two longest real names, each in its own level, at the lowest gain the ear test ever gave
	# (-12.3 dB), at 1280 x 720: `319258_the-sound-side_1` (23 characters, above) and
	# `172738_alucardsbride_2` (22, after the longer word "inside").
	var listed: Dictionary = {"above": ["319258_the-sound-side_1.wav"], "inside": ["172738_alucardsbride_2.wav"],
			"below": ["33_cy_1.wav"]}
	var gallery: CryGallery = _open_playing(_session(listed, {FakeCries.path("inside", "172738_alucardsbride_2.wav"): -12.3,
			FakeCries.path("above", "319258_the-sound-side_1.wav"): -12.3}))
	var first: Label = _line(gallery)
	_check("line: the first line reads 'above 1 of 1 · 319258_the-sound-side_1 · gain −12.3 dB'", first.text
			== "above 1 of 1 · 319258_the-sound-side_1 · gain −12.3 dB", first.text)
	_check("line: the first line is centred and on an even pixel too", first.text.begins_with("above 1 of 1")
			and absf(first.position.x + first.size.x / 2.0 - 640.0) <= 1.0
			and absf(fposmod(first.position.x + 0.001, 2.0)) < 0.002 and absf(fposmod(first.position.y + 25.0 + 0.001, 2.0)) < 0.002,
			"%s %s" % [first.position, first.size])
	_check("line: with the longest real name it fits inside the safe margins (32 px each side)", first.position.x >= 32.0
			and first.position.x + first.size.x <= 1280.0 - 32.0, "%s %s" % [first.position, first.size])
	gallery.tick(1.5, false)
	var line: Label = _line(gallery)
	_check("line: it reads 'inside 1 of 1 · 172738_alucardsbride_2 · gain −12.3 dB'", line.text
			== "inside 1 of 1 · 172738_alucardsbride_2 · gain −12.3 dB", line.text)
	_check("line: it is in the label style with no font, size or colour override", line.theme_type_variation == &"WatchLabel"
			and line.uppercase and not line.has_theme_font_override(&"font") and not line.has_theme_font_size_override(&"font_size")
			and not line.has_theme_color_override(&"font_color") and line.custom_minimum_size == Vector2.ZERO)
	var page: Control = gallery.get_node("Page") as Control
	_check("line: the page carries the game's theme and fills the canvas", page.theme != null
			and page.theme.get_type_variation_base(&"WatchLabel") == &"Label" and page.size == Vector2(1280.0, 720.0),
			str(page.size))
	# Inside the safe margin (48 px at 1080p: 32 px on the canvas), centred on the canvas.
	_check("line: it fits inside the safe margins (32 px each side)", line.position.x >= 32.0
			and line.position.x + line.size.x <= 1280.0 - 32.0, "%s %s" % [line.position, line.size])
	_check("line: it is centred, within the 1 px an even start may take",
			absf(line.position.x + line.size.x / 2.0 - 640.0) <= 1.0 and absf(line.position.y + line.size.y / 2.0 - 360.0) <= 1.0,
			"%s %s" % [line.position, line.size])
	# Sonlm, 2026-11-26: hand-placed text starts on an even canvas pixel (a whole screen pixel at
	# 1080p). The label style's ascent is 25 px (test_watch_theme.gd).
	var start: Vector2 = line.position + Vector2(0.0, 25.0)
	_check("line: its text starts on an even canvas pixel", absf(fposmod(start.x + 0.001, 2.0)) < 0.002
			and absf(fposmod(start.y + 0.001, 2.0)) < 0.002, str(start))
	# Every character the page can show is in the typeface: each real clip's name (the hyphen and
	# the underscore), the three levels, the middle dot, a gain of either sign (the minus sign),
	# `no gain`, the two lines of the first quiet, and the line of a slot that cannot be routed.
	# The label style shows capitals, so both cases are asked for.
	var font: Font = line.get_theme_font(&"font")
	var shown: String = " ".join(REAL_NAMES) + " above inside below 1 of 5 · gain −12.3 dB +0456789 no gain no cry clips 13 cry clips " \
			+ SoundSetup.route_slot(&"FallSlot1", NightTypes.Level.ABOVE)
	_check("line: the characters asked about include a hyphen, an underscore, a colon and a quote", shown.contains("-")
			and shown.contains("_") and shown.contains(":") and shown.contains("'"), shown)
	var missing: PackedStringArray = []
	for character: String in (shown + shown.to_upper()).split(""):
		if not font.has_char(character.unicode_at(0)) and not missing.has(character):
			missing.append(character)
	_check("line: the typeface has every character the page can show", missing.is_empty(), str(missing))
	# A line of another length is placed again; a canvas of another size too.
	gallery.tick(1.5, false)
	_check("line: the next, shorter line is centred and on an even pixel too", _line(gallery).text.begins_with("below 1 of 1")
			and absf(line.position.x + line.size.x / 2.0 - 640.0) <= 1.0
			and absf(fposmod(line.position.x + 0.001, 2.0)) < 0.002 and absf(fposmod(line.position.y + 25.0 + 0.001, 2.0)) < 0.002,
			"%s %s" % [line.position, line.size])
	_port.size = Vector2i(1280, 960)
	_check("line: on a taller canvas it is centred again", absf(line.position.y + line.size.y / 2.0 - 480.0) <= 1.0,
			str(line.position))
	_close()


func _test_no_input_is_handled() -> void:
	# D1: it handles no input; leaving is closing the window, as on planning.
	var gallery: CryGallery = _open_playing(_session(FakeCries.good_listing()))
	_check("gallery: it has no input handler", not gallery.has_method("_input") and not gallery.has_method("_unhandled_input")
			and not gallery.has_method("_unhandled_key_input") and not gallery.has_method("_shortcut_input"))
	var press: InputEventKey = InputEventKey.new()
	press.keycode = KEY_ESCAPE
	press.pressed = true
	_port.push_input(press)
	_check("gallery: Esc changes nothing", gallery.current_clip() == FakeCries.path("above", "11_ann_1.wav")
			and _player(gallery).playing and gallery.is_inside_tree())
	_check("gallery: its page and line take no pointer input", (gallery.get_node("Page") as Control).mouse_filter
			== Control.MOUSE_FILTER_IGNORE and _line(gallery).mouse_filter == Control.MOUSE_FILTER_IGNORE)
	_close()


func _test_no_clips() -> void:
	# A setup problem at start (shown on the title), not a crash here: nothing plays.
	var session: WatchSession = WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray())
	var gallery: CryGallery = _open(session)
	_check("gallery: with no clips the line says so at once, not '0 cry clips'", _line(gallery).text == "no cry clips",
			_line(gallery).text)
	gallery.tick(1.5, false)
	_check("gallery: with no clips nothing plays and the line says so", gallery.current_clip().is_empty()
			and not _player(gallery).playing and _line(gallery).text == "no cry clips", _line(gallery).text)
	gallery.tick(5.0, false)
	_check("gallery: and waiting changes nothing", gallery.current_clip().is_empty() and not _player(gallery).playing)
	_close()


func _test_buses_not_installed() -> void:
	# Opened without the game's buses (the scene run alone): the slot cannot be routed. The line
	# says why and nothing plays into Master unmeasured.
	AudioServer.set_bus_layout(load("res://default_bus_layout.tres") as AudioBusLayout)
	var gallery: CryGallery = _open_playing(_session(FakeCries.good_listing()))
	_check("gallery: without the game's buses nothing plays and the line gives the problem",
			not _player(gallery).playing and _line(gallery).text.begins_with("sound.bad_slot: "), _line(gallery).text)
	# The first clip is tried again after another quiet, not on every frame (code review of story
	# 2.1): with the buses now in place, a frame later nothing plays yet; 1.5 s later it does.
	EngineGlobals.apply()
	gallery.tick(0.1, false)
	_check("gallery: a frame after a refusal, the clip is not tried again yet", not _player(gallery).playing
			and gallery.current_clip().is_empty() and _line(gallery).text.begins_with("sound.bad_slot: "), _line(gallery).text)
	gallery.tick(1.3, false)
	_check("gallery: nor 1.4 s after it", not _player(gallery).playing and gallery.current_clip().is_empty())
	gallery.tick(0.1, false)
	_check("gallery: 1.5 s after it, the first clip is tried again and plays", _player(gallery).playing
			and gallery.current_clip() == FakeCries.path("above", "11_ann_1.wav"), gallery.current_clip())
	_close()
	EngineGlobals.apply()


func _test_a_clip_with_no_gain_says_so() -> void:
	# Code review of story 2.1: a clip the table has no number for plays at 0 dB, unmeasured. The
	# line must not read `gain +0.0 dB`, which is what a measured 0.0 reads as.
	var listed: Dictionary = FakeCries.good_listing()
	var table: Dictionary = FakeCries.table_for(listed)
	(table["gains_db"] as Dictionary).erase(FakeCries.path("above", "11_ann_1.wav"))
	var cries: WatchCryLibrary = FakeCries.library(listed, table)
	cries.discover()
	var gallery: CryGallery = _open_playing(WatchSession.new(LaunchOptions.parse(PackedStringArray()), PackedStringArray(), cries))
	_check("gallery: a clip with no entry in the table reads 'above 1 of 1 · 11_ann_1 · no gain'", _line(gallery).text
			== "above 1 of 1 · 11_ann_1 · no gain", _line(gallery).text)
	_check("gallery: it plays, at 0 dB", _player(gallery).playing and _player(gallery).volume_db == 0.0)
	gallery.tick(1.5, false)
	_check("gallery: the next clip, measured at 0.0, reads 'gain +0.0 dB'", _line(gallery).text
			== "inside 1 of 2 · 22_bo_1 · gain +0.0 dB", _line(gallery).text)
	_close()
