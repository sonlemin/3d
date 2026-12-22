## SpanGeometry (AD-42, AD-62, architecture "The span's numbers", decision D2). Every expected
## number is written literally: the GDD's where it gives one, D2's gray-box sizes otherwise.
extends WatchTest

const LEFT: NightTypes.Side = NightTypes.Side.LEFT
const RIGHT: NightTypes.Side = NightTypes.Side.RIGHT


func _geometry(sections: int = 6) -> SpanGeometry:
	return _sim_with(_def_with(StartState.new(), sections), 1).geometry


func _aabb_is(box: AABB, from: Vector3, to: Vector3) -> bool:
	return box.position.is_equal_approx(from) and box.end.is_equal_approx(to)


func _test_sections_along() -> void:
	var g: SpanGeometry = _geometry()
	var ok: bool = true
	for n: int in range(1, 7):
		ok = ok and is_equal_approx(g.section_start(n), (n - 1) * 5.0) and is_equal_approx(g.section_end(n), n * 5.0)
	_check("geometry: section n covers along (n - 1) x 5 to n x 5", ok)
	_check("geometry: length 30", is_equal_approx(g.length(), 30.0))


func _test_world_z() -> void:
	var g: SpanGeometry = _geometry()
	_check("geometry: the town pier's edge (along 30) is z 0", is_equal_approx(g.world_z(30.0), 0.0))
	_check("geometry: the far pier's edge (along 0) is z -30", is_equal_approx(g.world_z(0.0), -30.0))


func _test_left_is_minus_x() -> void:
	var g: SpanGeometry = _geometry()
	var left: AABB = g.rail_box(1, LEFT)
	var right: AABB = g.rail_box(1, RIGHT)
	_check("geometry: LEFT is -X", left.get_center().x < 0.0 and right.get_center().x > 0.0,
			"%s %s" % [left.get_center(), right.get_center()])


func _test_deck_and_planks() -> void:
	var g: SpanGeometry = _geometry()
	_check("geometry: deck of section 2 is 5 x 0.08 at y 0, along 5 to 10",
			_aabb_is(g.deck_box(2), Vector3(-2.5, -0.08, -25.0), Vector3(2.5, 0.0, -20.0)), str(g.deck_box(2)))
	_check("geometry: a plank is 5.0 x 0.08 x 0.5", g.plank_size().is_equal_approx(Vector3(5.0, 0.08, 0.5)))


func _test_rails_beams_posts() -> void:
	var g: SpanGeometry = _geometry()
	# D2: rope 0.05 thick at 1.0 m along the side edge, end to end of the section.
	_check("geometry: section 1 left rail", _aabb_is(g.rail_box(1, LEFT),
			Vector3(-2.525, 0.975, -30.0), Vector3(-2.475, 1.025, -25.0)), str(g.rail_box(1, LEFT)))
	# D2: beam 0.25 wide x 0.3 deep under the plank ends.
	_check("geometry: section 1 right beam", _aabb_is(g.side_beam_box(1, RIGHT),
			Vector3(2.25, -0.38, -30.0), Vector3(2.5, -0.08, -25.0)), str(g.side_beam_box(1, RIGHT)))
	var posts: Array[AABB] = g.rail_posts(1, LEFT)
	_check("geometry: two posts per rail, 0.1 x 1.1 at each section end", posts.size() == 2
			and _aabb_is(posts[0], Vector3(-2.55, 0.0, -30.0), Vector3(-2.45, 1.1, -29.9))
			and _aabb_is(posts[1], Vector3(-2.55, 0.0, -25.1), Vector3(-2.45, 1.1, -25.0)), str(posts))


func _test_piers_landing_start() -> void:
	var g: SpanGeometry = _geometry()
	# D2: far pier 7 x 4, along -4 to 0, 20 m below to 3 m above the deck.
	_check("geometry: far pier", _aabb_is(g.far_pier_box(), Vector3(-3.5, -2.0, -34.0), Vector3(3.5, 3.0, -30.0)),
			str(g.far_pier_box()))
	# D2: town pier 7 x 4, along 30 to 34, 20 m below up to the deck.
	_check("geometry: town pier", _aabb_is(g.town_pier_box(), Vector3(-3.5, -2.0, 0.0), Vector3(3.5, 0.0, 4.0)),
			str(g.town_pier_box()))
	# D2: the landing, 5 x 4 at deck level, the town pier's walkable top.
	_check("geometry: landing", _aabb_is(g.landing_box(), Vector3(-2.5, 0.0, 0.0), Vector3(2.5, 0.0, 4.0)),
			str(g.landing_box()))
	_check("geometry: the warden starts at the landing's centre (along 32)",
			g.warden_start().is_equal_approx(Vector3(0.0, 0.0, 2.0)), str(g.warden_start()))


func _test_four_sections() -> void:
	# AD-42: no literal 6 or 30; a 4-section def is 20 m and its landing starts at along 20.
	var g: SpanGeometry = _geometry(4)
	_check("geometry: 4 sections are 20 m", is_equal_approx(g.length(), 20.0))
	_check("geometry: the 4-section landing starts at along 20 (z 0)",
			_aabb_is(g.landing_box(), Vector3(-2.5, 0.0, 0.0), Vector3(2.5, 0.0, 4.0)))
	_check("geometry: section 1 of 4 starts at z -20", is_equal_approx(g.world_z(g.section_start(1)), -20.0))
	_check("geometry: no fault on 4 sections", _faults.total() == 0, str(_faults.codes()))


func _test_other_plank_count_falls_back() -> void:
	# Only 8 planks per section is used; anything else reports once and keeps the first places.
	var def: NightDef = _def_with(StartState.new())
	def.planks_per_section = 6
	_expect_begin()
	var sim: NightSim = _sim_with(def, 1)
	_expect_end("geometry: 6 planks per section is span.plank_order, once", [["ERROR", "span.plank_order", 1]])
	_check("geometry: the fallback keeps the first places", sim.geometry.places_kept(4) == [1, 2, 3, 4],
			str(sim.geometry.places_kept(4)))
	_check("geometry: reported once only", _faults.count(&"span.plank_order") == 1)


func _test_the_moves_of_story_1_6() -> void:
	# Story 1.6 D2: the beam line is the standable band's edge, the 5 m deck less the 0.3 m clearance
	# (story 1.3 D1): x -2.2 on the left, 2.2 on the right. A move over section n toward the town (+1)
	# runs from its far-pier end (along (n - 1) x 5) to its town end (n x 5); toward the far pier (-1)
	# the other way. A crossing hangs 2.4 m below the deck under the gap's rope, on the centre line
	# (x 0; Sonlm's play of M1). A move ends on the next floor, 0.3 m in.
	var g: SpanGeometry = _geometry()
	_check("moves: the beam lines are x -2.2 (left) and 2.2 (right)", is_equal_approx(g.beam_line_x(LEFT), -2.2)
			and is_equal_approx(g.beam_line_x(RIGHT), 2.2), "%f %f" % [g.beam_line_x(LEFT), g.beam_line_x(RIGHT)])
	_check("moves: section 3's near and far edges toward the far pier are along 15 and 10",
			is_equal_approx(g.near_edge(3, -1), 15.0) and is_equal_approx(g.far_edge(3, -1), 10.0))
	_check("moves: and toward the town 10 and 15", is_equal_approx(g.near_edge(3, 1), 10.0)
			and is_equal_approx(g.far_edge(3, 1), 15.0))
	# L2: the edging of section 3 toward the far pier ends at (2.2, 0, -20.0), and steps off at
	# (2.2, 0, -20.3); toward the town (2.2, 0, -15.0), off at (2.2, 0, -14.7).
	_check("moves: an edging point on the right beam at along 10: (2.2, 0, -20)",
			g.edging_point(RIGHT, 10.0).is_equal_approx(Vector3(2.2, 0.0, -20.0)), str(g.edging_point(RIGHT, 10.0)))
	_check("moves: on the left beam at along 15: (-2.2, 0, -15)",
			g.edging_point(LEFT, 15.0).is_equal_approx(Vector3(-2.2, 0.0, -15.0)), str(g.edging_point(LEFT, 15.0)))
	# Sonlm's play of M1 (2026-11-22): a crossing hangs under the gap's one rope, on the centre line,
	# the feet 2.4 m below deck level.
	_check("moves: a crossing point at along 15: (0, -2.4, -15)",
			g.crossing_point(15.0).is_equal_approx(Vector3(0.0, -2.4, -15.0)), str(g.crossing_point(15.0)))
	_check("moves: at along 12.5: (0, -2.4, -17.5)", g.crossing_point(12.5).is_equal_approx(Vector3(0.0, -2.4, -17.5)),
			str(g.crossing_point(12.5)))
	var ends: Dictionary[String, Array] = {
		"section 3 toward the far pier, x 2.2": [g.move_end(3, -1, 2.2), Vector3(2.2, 0.0, -20.3)],
		"section 3 toward the town, x 2.2": [g.move_end(3, 1, 2.2), Vector3(2.2, 0.0, -14.7)],
		"section 3 toward the far pier, x 0": [g.move_end(3, -1, 0.0), Vector3(0.0, 0.0, -20.3)],
		"section 6 toward the town (the landing), x 2.2": [g.move_end(6, 1, 2.2), Vector3(2.2, 0.0, 0.3)],
		"section 2 toward the far pier, x -2.4 (kept in)": [g.move_end(2, -1, -2.4), Vector3(-2.2, 0.0, -25.3)],
	}
	var sim: NightSim = _sim_with(_def_with(StartState.new()), 1)
	for what: String in ends:
		var got: Vector3 = ends[what][0]
		_check("moves: a move over %s ends at %s" % [what, ends[what][1]], got.is_equal_approx(ends[what][1]), str(got))
		_check("moves: which can be stood on (%s)" % what, WardenRules.can_stand(got, sim))


func _test_the_rope_across_a_gap() -> void:
	# Sonlm's play of M1 (2026-11-22): one rope stays strung across a fallen section, on its centre
	# line, from 0.1 m under the deck top at each end, sagging 0.4 m at mid-gap (a parabola), drawn as
	# 10 straight pieces (11 points). Gray box; no rule but the crossing uses it.
	var g: SpanGeometry = _geometry()
	var points: Array[Vector3] = g.gap_rope_points(3)
	_check("rope: 11 points", points.size() == 11, str(points.size()))
	if points.size() != 11:
		return
	_check("rope: from (0, -0.1, -20) to (0, -0.1, -15)", points[0].is_equal_approx(Vector3(0.0, -0.1, -20.0))
			and points[10].is_equal_approx(Vector3(0.0, -0.1, -15.0)), "%s %s" % [points[0], points[10]])
	_check("rope: lowest at mid-gap, (0, -0.5, -17.5)", points[5].is_equal_approx(Vector3(0.0, -0.5, -17.5)), str(points[5]))
	# u = 0.2: -0.1 - 0.4 x 4 x 0.2 x 0.8 = -0.356.
	_check("rope: a fifth of the way, (0, -0.356, -19)", points[2].is_equal_approx(Vector3(0.0, -0.356, -19.0)), str(points[2]))
	# The crossing's eye (1.6 m above the feet) is always under the rope.
	_check("rope: the crossing eye (-0.8) is 0.3 m under its lowest point", is_equal_approx(g.crossing_point(17.5).y + 1.6,
			points[5].y - 0.3), str(g.crossing_point(17.5)))



# --- Story 1.7: the plan look's shapes (Dev Notes "Plan shapes"; plan-view sizes, not rules) ------
# A standing rail's line is 0.2 m across, its inner edge on the deck's edge (x 2.5 or -2.5) and the
# rest outside it, and stops 0.15 m short of each end of its section (decision D3: a joint shows as
# a break). A dashed line is 0.1 m across, in dashes of 0.25 m every 0.5 m, centred in each step
# (the first starts 0.125 m in). Section 2 of 6 is along 5 to 10: z -25 to -20. The two widths are
# Sonlm's M1 (2026-11-27, option C: 0.12 and 0.05 were too thin to read on the laptop).

func _test_plan_backing() -> void:
	var g: SpanGeometry = _geometry()
	var backing: AABB = g.plan_backing_box(2)
	_check("plan: section 2's backing is the deck's footprint (x -2.5 to 2.5, z -25 to -20)",
			is_equal_approx(backing.position.x, -2.5) and is_equal_approx(backing.end.x, 2.5)
			and is_equal_approx(backing.position.z, -25.0) and is_equal_approx(backing.end.z, -20.0), str(backing))
	# A plank is 0.08 m thick under the deck top (y 0): the backing lies wholly under the planks.
	_check("plan: its top is the planks' underside (y -0.08), and it has some thickness",
			is_equal_approx(backing.end.y, -0.08) and backing.size.y > 0.0, str(backing))


func _test_plan_rail_line() -> void:
	var g: SpanGeometry = _geometry()
	# At the rope's height (1.0 m, 0.05 thick), so it lies over the planks seen from above.
	_check("plan: section 2's right rail line is x 2.5 to 2.7, z -24.85 to -20.15, at the rope's height",
			_aabb_is(g.plan_rail_box(2, RIGHT), Vector3(2.5, 0.975, -24.85), Vector3(2.7, 1.025, -20.15)),
			str(g.plan_rail_box(2, RIGHT)))
	_check("plan: its left rail line is x -2.7 to -2.5",
			_aabb_is(g.plan_rail_box(2, LEFT), Vector3(-2.7, 0.975, -24.85), Vector3(-2.5, 1.025, -20.15)),
			str(g.plan_rail_box(2, LEFT)))
	# D3: two neighbours' lines are 0.3 m apart at their joint.
	_check("plan: section 3's line starts 0.3 m after section 2's ends",
			is_equal_approx(g.plan_rail_box(3, RIGHT).position.z - g.plan_rail_box(2, RIGHT).end.z, 0.3))
	var short: SpanGeometry = _geometry(4)
	_check("plan: section 1 of 4's right rail line is z -19.85 to -15.15",
			_aabb_is(short.plan_rail_box(1, RIGHT), Vector3(2.5, 0.975, -19.85), Vector3(2.7, 1.025, -15.15)),
			str(short.plan_rail_box(1, RIGHT)))


func _test_plan_rail_dashes() -> void:
	var g: SpanGeometry = _geometry()
	var dashes: Array[AABB] = g.plan_rail_dashes(2, LEFT)
	_check("plan: a stripped rail is 10 dashes on a 5 m section", dashes.size() == 10, str(dashes.size()))
	if dashes.size() != 10:
		return
	_check("plan: section 2's left dashes: the first is x -2.6 to -2.5, z -24.875 to -24.625, at the rope's height",
			_aabb_is(dashes[0], Vector3(-2.6, 0.975, -24.875), Vector3(-2.5, 1.025, -24.625)), str(dashes[0]))
	_check("plan: the last is z -20.375 to -20.125", _aabb_is(dashes[9], Vector3(-2.6, 0.975, -20.375),
			Vector3(-2.5, 1.025, -20.125)), str(dashes[9]))
	var ok: bool = true
	for i: int in dashes.size():
		ok = ok and is_equal_approx(dashes[i].size.z, 0.25) and is_equal_approx(dashes[i].size.x, 0.1) \
				and is_equal_approx(dashes[i].position.z, -24.875 + 0.5 * i)
	_check("plan: every dash is 0.25 m long and 0.1 m across, one every 0.5 m", ok, str(dashes))
	var right: Array[AABB] = g.plan_rail_dashes(2, RIGHT)
	_check("plan: the right rail's dashes are x 2.5 to 2.6, outside the deck's edge", right.size() == 10
			and _aabb_is(right[0], Vector3(2.5, 0.975, -24.875), Vector3(2.6, 1.025, -24.625)), str(right))


func _test_plan_outline() -> void:
	# A fallen section's outline: the four edges of the deck's footprint, each dashed as above, the
	# line centred on the edge, its top at the deck's top (y 0). Section 4 is along 15 to 20: z -15
	# to -10. Order: the right (+X) edge, the left edge, the far-pier end, the town end.
	var g: SpanGeometry = _geometry()
	var dashes: Array[AABB] = g.plan_outline_dashes(4)
	_check("plan: a fallen section's outline is 40 dashes (10 an edge)", dashes.size() == 40, str(dashes.size()))
	if dashes.size() != 40:
		return
	var ok: bool = true
	for i: int in 10:
		ok = ok and _aabb_is(dashes[i], Vector3(2.45, -0.1, -14.875 + 0.5 * i), Vector3(2.55, 0.0, -14.625 + 0.5 * i))
	_check("plan: the +X edge's dashes are x 2.45 to 2.55, from z -14.875, top at y 0", ok, str(dashes.slice(0, 10)))
	ok = true
	for i: int in 10:
		ok = ok and _aabb_is(dashes[10 + i], Vector3(-2.55, -0.1, -14.875 + 0.5 * i), Vector3(-2.45, 0.0, -14.625 + 0.5 * i))
	_check("plan: the -X edge's are x -2.55 to -2.45", ok, str(dashes.slice(10, 20)))
	ok = true
	for i: int in 10:
		ok = ok and _aabb_is(dashes[20 + i], Vector3(-2.375 + 0.5 * i, -0.1, -15.05), Vector3(-2.125 + 0.5 * i, 0.0, -14.95))
	_check("plan: the far-pier end's are z -15.05 to -14.95, from x -2.375", ok, str(dashes.slice(20, 30)))
	ok = true
	for i: int in 10:
		ok = ok and _aabb_is(dashes[30 + i], Vector3(-2.375 + 0.5 * i, -0.1, -10.05), Vector3(-2.125 + 0.5 * i, 0.0, -9.95))
	_check("plan: the town end's are z -10.05 to -9.95", ok, str(dashes.slice(30, 40)))
	_check("plan: the plan shapes report no fault", _faults.total() == 0, str(_faults.codes()))


# --- Story 2.2 D8: where a cry comes from ---------------------------------------------------------

func _test_cry_places() -> void:
	# Below: under the middle of that rail, 2 m under the deck's top. Above: 4 m over the middle of
	# that deck. Inside: the centre of that pier's box. Section 3's middle is along 12.5: z -17.5 on
	# six sections (30 m) and z -7.5 on four (20 m).
	var below: NightTypes.Level = NightTypes.Level.BELOW
	var above: NightTypes.Level = NightTypes.Level.ABOVE
	var inside: NightTypes.Level = NightTypes.Level.INSIDE
	var far: NightTypes.Pier = NightTypes.Pier.FAR
	var town: NightTypes.Pier = NightTypes.Pier.TOWN
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var length: float = sections * 5.0
		var z3: float = 12.5 - length
		var place: Vector3 = g.cry_place(below, 3, LEFT, far)
		_check("cry, %d sections: below section 3's left rail is x -2.5 (the rail's line), y -2.0, along 12.5" % sections,
				place.is_equal_approx(Vector3(-2.5, -2.0, z3)), str(place))
		_check("cry, %d sections: its x is the left rail's own" % sections,
				is_equal_approx(place.x, g.rail_box(3, LEFT).get_center().x))
		place = g.cry_place(below, 3, RIGHT, far)
		_check("cry, %d sections: below the right rail is x 2.5" % sections, place.is_equal_approx(Vector3(2.5, -2.0, z3)),
				str(place))
		place = g.cry_place(below, 1, LEFT, town)
		_check("cry, %d sections: below section 1 is along 2.5, whatever the pier says" % sections,
				place.is_equal_approx(Vector3(-2.5, -2.0, 2.5 - length)), str(place))
		place = g.cry_place(above, 3, RIGHT, town)
		_check("cry, %d sections: above section 3 is x 0, y 4.0, along 12.5, whatever the side and the pier say" % sections,
				place.is_equal_approx(Vector3(0.0, 4.0, z3)), str(place))
		place = g.cry_place(above, sections, LEFT, far)
		_check("cry, %d sections: above the last section is along %.1f" % [sections, length - 2.5],
				place.is_equal_approx(Vector3(0.0, 4.0, -2.5)), str(place))
		# The far pier: 7 m wide, from 2 m under the deck to 3 m over it, 4 m long beyond along 0.
		place = g.cry_place(inside, 3, RIGHT, far)
		_check("cry, %d sections: inside the far pier is its box's centre, whatever the section and the side say" % sections,
				place.is_equal_approx(Vector3(0.0, 0.5, -length - 2.0)) and place.is_equal_approx(g.far_pier_box().get_center()),
				str(place))
		# The town pier: 7 m wide, 2 m deep under the landing, 4 m long from the span's town end.
		place = g.cry_place(inside, 0, LEFT, town)
		_check("cry, %d sections: inside the town pier is its box's centre" % sections,
				place.is_equal_approx(Vector3(0.0, -1.0, 2.0)) and place.is_equal_approx(g.town_pier_box().get_center()), str(place))
		# Along the span: the section's middle; 0.0 for the far pier and the span's length for the town's.
		_check("cry, %d sections: along is 12.5 below and above section 3" % sections,
				is_equal_approx(g.cry_along(below, 3, far), 12.5) and is_equal_approx(g.cry_along(above, 3, town), 12.5),
				"%f %f" % [g.cry_along(below, 3, far), g.cry_along(above, 3, town)])
		_check("cry, %d sections: along is 2.5 at section 1 and %.1f at the last" % [sections, length - 2.5],
				is_equal_approx(g.cry_along(below, 1, town), 2.5) and is_equal_approx(g.cry_along(above, sections, far), length - 2.5))
		_check("cry, %d sections: along is 0.0 for the far pier and %.1f for the town pier" % [sections, length],
				g.cry_along(inside, 3, far) == 0.0 and is_equal_approx(g.cry_along(inside, 3, town), length),
				"%f %f" % [g.cry_along(inside, 3, far), g.cry_along(inside, 3, town)])


func _test_the_allys_place() -> void:
	# Story 2.8 D1, D11 (Sonlm, 2026-12-22: the ally stands beside the big board): the ally's feet are on the
	# town pier's stone, 2.9 m to the warden's right of the centre line and 1.25 m in from the landing's
	# town edge (z 4): past x 2.2, where the warden can walk no farther. The voice comes from the figure's
	# head, 1.6 m up. (Story 2.6 had the voice at (2.0, 1.6, 3.5), with nobody drawn.) On four sections
	# (20 m) the landing is at the same world place, so the ally is too.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var label: String = "ally, %d sections" % sections
		_check("%s: the feet are at (2.9, 0, 2.75)" % label, g.ally_feet().is_equal_approx(Vector3(2.9, 0.0, 2.75)), str(g.ally_feet()))
		_check("%s: the voice comes from (2.9, 1.6, 2.75), the head over those feet" % label,
				g.ally_place().is_equal_approx(Vector3(2.9, 1.6, 2.75)), str(g.ally_place()))
		var pier: AABB = g.town_pier_box()
		_check("%s: on the pier's stone, past the landing's edge and past x 2.2" % label, g.ally_feet().x < pier.end.x
				and g.ally_feet().z > pier.position.z and g.ally_feet().z < pier.end.z and g.ally_feet().x > g.landing_box().end.x
				and is_equal_approx(g.ally_feet().y, pier.end.y), str(g.ally_feet()))
		_check("%s: %.2f m from the far pier's end of the span along z" % [label, sections * 5.0 + 2.75],
				is_equal_approx(g.ally_place().z - g.world_z(0.0), sections * 5.0 + 2.75))


func _test_the_tally_boards_place() -> void:
	# Story 2.8 D1 (Sonlm, 2026-12-22: the big board): its middle 2.85 m to the warden's right, 1.5 m up and
	# 2.65 m in from the landing's town edge (z 4); 1.5 m by 1.05 m; turned -115 degrees from facing the
	# town (+z), so its front looks across the landing and a little toward the bridge.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var label: String = "board, %d sections" % sections
		_check("%s: its middle is at (2.85, 1.5, 1.35)" % label, g.tally_board_place().is_equal_approx(Vector3(2.85, 1.5, 1.35)),
				str(g.tally_board_place()))
		# It is as wide as the frame the view draws round it: 1.6 m. Both ends stand past x 2.2 and on the pier
		# (7 m wide, 4 m long from the span's town end), and clear of the ally's feet.
		var turned: Basis = Basis(Vector3.UP, SpanGeometry.TALLY_BOARD_TURN)
		for end: float in [-0.8, 0.8]:
			var at: Vector3 = g.tally_board_place() + turned * Vector3(end, 0.0, 0.0)
			_check("%s: its end at %.1f m stands past x 2.2, on the pier, over 0.5 m from the ally" % [label, end], at.x > 2.2 and at.x < 3.5
					and at.z > 0.0 and at.z < 4.0 and Vector2(at.x - g.ally_feet().x, at.z - g.ally_feet().z).length() > 0.5, str(at))
			# AC 3: the board stands in the gate's light, by story 2.7's own rule.
			_check("%s: its end at %.1f m is in the gate's light" % [label, end], LightRules.in_gate_light(at, g), str(at))
	_check("board: it is 1.5 m by 1.05 m", SpanGeometry.TALLY_BOARD_SIZE.is_equal_approx(Vector2(1.5, 1.05)), str(SpanGeometry.TALLY_BOARD_SIZE))
	# -115 degrees: its front looks along (sin, cos) = (-0.906, -0.423): to the warden's left across the
	# landing, and toward the far pier.
	var front: Vector3 = Basis(Vector3.UP, SpanGeometry.TALLY_BOARD_TURN) * Vector3(0.0, 0.0, 1.0)
	_check("board: its front looks to (-0.906, 0, -0.423)", front.distance_to(Vector3(-0.9063, 0.0, -0.4226)) < 0.001, str(front))


func _test_the_town_bells_place() -> void:
	# Story 2.8 D8 (R6: "the centre line, 20 m beyond the landing"): the landing's town edge is z 4, so the
	# bell is at z 24, at the height of the warden's eye, on a night of any length.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		_check("bell, %d sections: the town's bell is at (0, 1.6, 24), 20 m past the landing's town edge" % sections,
				g.town_bell_place().is_equal_approx(Vector3(0.0, 1.6, 24.0))
				and is_equal_approx(g.town_bell_place().z - g.landing_box().end.z, 20.0), str(g.town_bell_place()))


func _test_the_cue_points() -> void:
	# Story 2.7 D6 (R3): the point on the span at or under a cry, at deck level. Section 3's middle is
	# along 12.5: z -17.5 of 30 m and -7.5 of 20 m. A nest's is the span's end at its pier.
	var below: NightTypes.Level = NightTypes.Level.BELOW
	var above: NightTypes.Level = NightTypes.Level.ABOVE
	var inside: NightTypes.Level = NightTypes.Level.INSIDE
	var far: NightTypes.Pier = NightTypes.Pier.FAR
	var town: NightTypes.Pier = NightTypes.Pier.TOWN
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var length: float = sections * 5.0
		var label: String = "cue point, %d sections" % sections
		_check("%s: below section 3's left rail is the deck's left edge, (-2.5, 0, along 12.5)" % label,
				g.cue_point(below, 3, LEFT, far).is_equal_approx(Vector3(-2.5, 0.0, 12.5 - length)), str(g.cue_point(below, 3, LEFT, far)))
		_check("%s: below its right rail (2.5, 0, along 12.5)" % label,
				g.cue_point(below, 3, RIGHT, far).is_equal_approx(Vector3(2.5, 0.0, 12.5 - length)))
		_check("%s: above section 3 the deck's middle, (0, 0, along 12.5), whatever the side says" % label,
				g.cue_point(above, 3, RIGHT, town).is_equal_approx(Vector3(0.0, 0.0, 12.5 - length)))
		_check("%s: inside the far pier the span's far end, (0, 0, %.0f), not the pier's centre" % [label, -length],
				g.cue_point(inside, 0, LEFT, far).is_equal_approx(Vector3(0.0, 0.0, -length)), str(g.cue_point(inside, 0, LEFT, far)))
		_check("%s: inside the town pier the span's town end, (0, 0, 0)" % label,
				g.cue_point(inside, 0, LEFT, town).is_equal_approx(Vector3.ZERO), str(g.cue_point(inside, 0, LEFT, town)))
		_check("%s: the last section is %d" % [label, sections], g.last_section() == sections)


func _test_the_sign_points() -> void:
	# Sonlm, 2026-12-22 (code review of story 2.7): the flame points where the sign is seen. A rail's and a
	# deck's are their cue points; a nest's is the middle of its dust: 0.1 m in front of the far pier's
	# wall, and in the gate's opening, 3.3 m behind the span's town end.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var length: float = sections * 5.0
		var label: String = "sign point, %d sections" % sections
		_check("%s: under section 3's right rail the deck's edge, over section 2 its middle" % label,
				g.sign_point(NightTypes.Level.BELOW, 3, RIGHT, NightTypes.Pier.FAR).is_equal_approx(Vector3(2.5, 0.0, 12.5 - length))
				and g.sign_point(NightTypes.Level.ABOVE, 2, LEFT, NightTypes.Pier.FAR).is_equal_approx(Vector3(0.0, 0.0, 7.5 - length)))
		_check("%s: the far pier's (0, 0, 0.1 m before its wall), the town pier's (0, 0, 3.3)" % label,
				g.sign_point(NightTypes.Level.INSIDE, 0, LEFT, NightTypes.Pier.FAR).is_equal_approx(Vector3(0.0, 0.0, 0.1 - length))
				and g.sign_point(NightTypes.Level.INSIDE, 0, LEFT, NightTypes.Pier.TOWN).is_equal_approx(Vector3(0.0, 0.0, 3.3)),
				str(g.sign_point(NightTypes.Level.INSIDE, 0, LEFT, NightTypes.Pier.TOWN)))


func _test_where_the_fog_and_the_dust_are_drawn() -> void:
	# Story 2.7 D18, gray-box places. The slats' ring: over the deck's middle, 2.4 m up.
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var length: float = sections * 5.0
		var label: String = "%d sections" % sections
		_check("fog, %s: over section 2's middle, 2.4 m up" % label,
				g.fog_swirl_place(2).is_equal_approx(Vector3(0.0, 2.4, 7.5 - length)), str(g.fog_swirl_place(2)))
		# The far pier's dust: 12 places 0.4 m apart, from x -2.2 to 2.2, at the top of the wall (3 m), 0.1 m
		# in front of its face (the span's far end).
		var dust: Array[Vector3] = g.dust_line(NightTypes.Pier.FAR)
		var steps: bool = true
		for i: int in range(1, dust.size()):
			steps = steps and is_equal_approx(dust[i].x - dust[i - 1].x, 0.4)
		_check("dust, %s: the far pier's 12 places, 0.4 m apart, 3.0 m up, 0.1 m in front of the wall" % label, dust.size() == 12 and steps
				and dust[0].is_equal_approx(Vector3(-2.2, 3.0, 0.1 - length)) and dust[11].is_equal_approx(Vector3(2.2, 3.0, 0.1 - length)),
				str(dust))
		_check("dust, %s: all inside the pier's 7 m" % label, dust.all(func(place: Vector3) -> bool: return absf(place.x) < 3.5))
		# The town's: 8 places 0.63 m apart under the gate's beam (3.2 m up), 0.1 m in front of its face
		# (z 3.4), between the posts (their inner faces at x -2.5 and 2.5).
		dust = g.dust_line(NightTypes.Pier.TOWN)
		steps = true
		for i: int in range(1, dust.size()):
			steps = steps and is_equal_approx(dust[i].x - dust[i - 1].x, 0.63)
		_check("dust, %s: the town pier's 8 places, 0.63 m apart, under the beam, 0.1 m in front of the gate" % label, dust.size() == 8
				and steps and dust[0].is_equal_approx(Vector3(-2.205, 3.2, 3.3)) and dust[7].is_equal_approx(Vector3(2.205, 3.2, 3.3)),
				str(dust))
		_check("dust, %s: all between the gate's posts" % label, dust.all(func(place: Vector3) -> bool: return absf(place.x) < 2.5))


func _test_the_gate() -> void:
	# Story 2.7 D17, gray boxes: two posts 0.6 x 3.2 x 0.6 centred at x -2.8 and 2.8, their town-side
	# faces on the landing's town edge (z 4); a beam 6.2 x 0.5 x 0.6 on their tops; the lamp at (0, 2.9, 3.1).
	for sections: int in [6, 4]:
		var g: SpanGeometry = _geometry(sections)
		var label: String = "gate, %d sections" % sections
		var posts: Array[AABB] = g.gate_post_boxes()
		_check("%s: two posts, the left first" % label, posts.size() == 2
				and _aabb_is(posts[0], Vector3(-3.1, 0.0, 3.4), Vector3(-2.5, 3.2, 4.0))
				and _aabb_is(posts[1], Vector3(2.5, 0.0, 3.4), Vector3(3.1, 3.2, 4.0)), str(posts))
		var beam: AABB = g.gate_beam_box()
		_check("%s: the beam across their tops, its middle 3.45 m up" % label,
				_aabb_is(beam, Vector3(-3.1, 3.2, 3.4), Vector3(3.1, 3.7, 4.0)) and is_equal_approx(beam.get_center().y, 3.45), str(beam))
		var pier: AABB = g.town_pier_box()
		var landing: AABB = g.landing_box()
		for box: AABB in [posts[0], posts[1], beam]:
			_check("%s: a box stands wholly on the town pier, flat" % label, box.position.x >= pier.position.x and box.end.x <= pier.end.x
					and box.position.z >= pier.position.z and box.end.z <= pier.end.z + 0.0001, str(box))
		_check("%s: the posts are outside the landing's walkable 5 m" % label, posts[0].end.x <= landing.position.x + 0.0001
				and posts[1].position.x >= landing.end.x - 0.0001)
		var lamp: Vector3 = g.gate_lamp_place()
		_check("%s: the lamp hangs at (0, 2.9, 3.1), over the landing" % label, lamp.is_equal_approx(Vector3(0.0, 2.9, 3.1))
				and landing.has_point(Vector3(lamp.x, 0.0, lamp.z)), str(lamp))
