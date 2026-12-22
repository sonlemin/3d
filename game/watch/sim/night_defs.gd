## The nights there are (AD-9). The only runtime file that writes the span's counts.
class_name NightDefs
extends RefCounted


## The one-night game's night: six sections of eight planks, full (GD-19); waves of two minutes,
## the last 45 s of each its lull (GD-23). Its timetable has no entries yet: the six waves are story
## 5.2's, and every show-me setup is built from this def, so entries here would sound in all of them.
## The ally calls its warnings (story 2.6 D1; Sonlm, 2026-12-16: the ally is in every night, the
## listening setups too), and the warden carries a lantern (story 2.7 D4).
static func one_night() -> NightDef:
	var def: NightDef = NightDef.new()
	def.name = &"one_night"
	def.section_count = 6  # GD-19
	def.planks_per_section = 8  # GD-19
	def.start = StartState.new()
	def.wave_s = 120.0  # GD-23
	def.lull_from_s = 75.0  # GD-23
	def.tolled_waves = 6  # GD-23, GD-24
	def.ally_calls = true
	def.carried_lantern = true
	return def
