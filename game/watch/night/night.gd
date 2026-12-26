## The night screen (AD-2, AD-30): builds the night's NightSim and its views, ticks the sim once
## per physics tick and hands every tick's events, in order, to each consumer. It holds no rule.
## The scene is thin (AD-62): the warden (with its camera) and the environment;
## everything on the span is built in code and placed by asking SpanGeometry.
##
## Each tick (architecture, Novel Pattern 3): the warden's move wish and view go in, the sim
## advances, and the consumers read what came out: the span view, then the landing (LandingView,
## story 2.8: the tallies on the board by the gate), then the warden's node, which follows the sim's
## position through its TickBlend, then the forearm (HandsView), then the lantern in
## the hand (LanternView, story 2.7: only in a night whose def has one), then the ally's
## caption (NightCaption, story 2.6: the one line drawn over the view, from the sim's state), then the
## cues of the warnings (CueViews, story 2.7: after the span view, whose ropes it moves), then the cries
## (CryAudio, story 2.2: it plays each CRY_STARTED in its slot and mixes it as the warden turns),
## then the placed sounds that are not cries (SfxAudio, story 2.4: the straining rope of a warning;
## story 2.6: the ally's line, from the figure by the board; story 2.8: the town bell's strokes),
## then the bed (AmbienceAudio, story 2.5: the wind, from the night's first tick).
## The two placed audio nodes read the warden's camera each drawn frame, so the warden's node comes
## before them among the night's children; the bed has no place and reads no camera.
## Between ticks,
## each night button's press and release goes in as a NightCommand: button states, never
## meanings (the sim decides what a press does).
##
## The night is dim (story 2.7 D1; Sonlm, 2026-12-22): a black sky, so gaps read as the abyss, and an
## ambient light of 0.06, chosen so that the bridge's shapes are just made out (whether they are, on a
## laptop's screen, is M13), standing in for the glow of epic 7's fog (DW-81). Only the carried lantern and the town gate's lamp (LandingView) light
## anything more. Gray boxes until epic 7.
extends Node3D

var _session: WatchSession
var _faults: WatchFaults
var _sim: NightSim
var _consumers: Array[Callable] = []
var _warden: Warden
var _hands: HandsView
var _lantern: LanternView
var _cue_views: CueViews
var _caption: NightCaption
var _cry_audio: CryAudio
var _sfx_audio: SfxAudio
var _ambience_audio: AmbienceAudio


## Called by Main before the screen is added to the tree.
func setup(session: WatchSession, def: NightDef, night_seed: int) -> void:
	_session = session
	_faults = WatchFaults.new()
	_sim = NightSim.new(def, night_seed, _faults)
	var span_view: SpanView = SpanView.new()
	span_view.name = "SpanView"
	add_child(span_view)
	add_consumer(span_view.on_tick)
	# Story 2.7: the town gate and its lamp. Story 2.8: the tally board and the ally beside it; a
	# consumer, because a toll that ends leaves a stroke on the board.
	var landing_view: LandingView = LandingView.new(_sim.geometry)
	landing_view.name = "LandingView"
	add_child(landing_view)
	add_consumer(landing_view.on_tick)
	_warden = $Warden as Warden
	_warden.start_at(_sim)
	add_consumer(_warden.on_tick)
	_hands = HandsView.new()
	_hands.name = "Hands"
	$Warden/Camera3D.add_child(_hands)
	add_consumer(_hands.on_tick)
	# Story 3.0: the dead that arrive, and the hammer in the left hand; only in a night where they do.
	if def.dead_arrive:
		var dead_views: DeadViews = DeadViews.new()
		dead_views.name = "DeadViews"
		add_child(dead_views)
		add_consumer(dead_views.on_tick)
		var hammer: HammerView = HammerView.new()
		hammer.name = "Hammer"
		$Warden/Camera3D.add_child(hammer)
		add_consumer(hammer.on_tick)
	# Story 2.7: the lantern, when the warden carries one: in the hand under the camera, as the
	# forearm; its light under the warden's node, over the feet.
	if def.carried_lantern:
		_lantern = LanternView.new()
		_lantern.name = "Lantern"
		$Warden/Camera3D.add_child(_lantern)
		$Warden.add_child(_lantern.light())
		add_consumer(_lantern.on_tick)
	# Story 2.6: the ally's caption, after the forearm and before the sounds: a layer over the view
	# that shows what the sim's state says.
	_caption = NightCaption.new()
	_caption.name = "Caption"
	add_child(_caption)
	add_consumer(_caption.on_tick)
	# Story 2.7: the cues of the warnings, a child at the night's origin, so its places are the
	# world's. It moves the span view's ropes, so it comes after it.
	_cue_views = CueViews.new(span_view)
	_cue_views.name = "CueViews"
	add_child(_cue_views)
	add_consumer(_cue_views.on_tick)
	# Story 2.2: the cries. A child of the night at its origin, so a player's position is a world
	# place; it gets the session's library, this night's seed (its clip choice) and this night's
	# faults.
	_cry_audio = CryAudio.new()
	_cry_audio.name = "CryAudio"
	_cry_audio.setup(_session.cries, _session.sounds, night_seed, _faults)
	add_child(_cry_audio)
	add_consumer(_cry_audio.on_tick)
	# Story 2.4: the placed sounds that are not cries, after the cries: the same kind of child, with
	# the session's other sounds and this night's faults.
	_sfx_audio = SfxAudio.new()
	_sfx_audio.name = "SfxAudio"
	_sfx_audio.setup(_session.sounds, _faults)
	add_child(_sfx_audio)
	add_consumer(_sfx_audio.on_tick)
	# Story 2.5: the bed, after the placed sounds: the wind, started by the night's first tick.
	_ambience_audio = AmbienceAudio.new()
	_ambience_audio.name = "AmbienceAudio"
	_ambience_audio.setup(_session.sounds)
	add_child(_ambience_audio)
	add_consumer(_ambience_audio.on_tick)


## The ally's caption (story 2.6); null before setup(). Tests and the debug tools read it.
func caption() -> NightCaption:
	return _caption


## The lantern in the warden's hand (story 2.7); null before setup() and in a night with none. Tests
## and the debug tools read it.
func lantern_view() -> LanternView:
	return _lantern


## The cues of the warnings (story 2.7); null before setup(). Tests and the debug tools read it.
func cue_views() -> CueViews:
	return _cue_views


## Queues one command into the night's sim, as a button press is queued (story 2.6 D22): for the
## debug tools, which set a show-me night up with commands (`caption`: the forearm raised with no
## key held), and for tests. A night that was never set up has no sim, and nothing is queued.
func command(cmd: NightCommand) -> void:
	if _sim == null:
		return
	_sim.command(cmd)


## The night's cries (story 2.2); null before setup(). The debug tools prepare a show-me night
## through it, and tests read it.
func cry_audio() -> CryAudio:
	return _cry_audio


## The night's placed sounds that are not cries (story 2.4); null before setup(). Tests read it.
func sfx_audio() -> SfxAudio:
	return _sfx_audio


## The night's bed (story 2.5); null before setup(). The debug tools keep it silent for the
## listening setups that were heard without one, and tests read it.
func ambience_audio() -> AmbienceAudio:
	return _ambience_audio


## A consumer is `(events: Array[NightEvent], sim: NightSim)`, called after every tick in the
## order added. It reads state and never calls the sim while handling events.
func add_consumer(consumer: Callable) -> void:
	_consumers.append(consumer)


## Opened without setup() (the scene run on its own from the editor): nothing to tick.
func _ready() -> void:
	if _sim == null:
		push_warning("night.no_setup: the night screen was opened without setup(); start it with --start=night")
		set_physics_process(false)


func _physics_process(_delta: float) -> void:
	_sim.set_move(_warden.move_direction())
	_sim.set_view(_warden.yaw(), _warden.pitch())
	var events: Array[NightEvent] = _sim.advance()
	for consumer: Callable in _consumers:
		consumer.call(events, _sim)


## Architecture, Novel Pattern 3: input becomes a command, nothing more. Only once setup() has
## run. The warden's node sees an event first (a child, in reverse tree order): the click that
## takes the mouse back is handled there (story 1.3 D2) and never reaches this. Nothing here is
## marked handled. A key's echo is not a press (is_action_pressed ignores echoes).
func _unhandled_input(event: InputEvent) -> void:
	if _sim == null:
		return
	for input: NightTypes.HandInput in InputActions.NIGHT_INPUTS:
		var action: StringName = InputActions.action_of(input)
		if event.is_action_pressed(action):
			_sim.command(NightCommand.press(input))
		elif event.is_action_released(action):
			_sim.command(NightCommand.release(input))
