---
baseline_commit: 276224e
---

# Story 3.0: A small playable version of the loop

Status: review

## Story

As Sonlm,
I want to play the loop once in gray boxes, hear, wait, strike, haul,
so that I know whether waiting for the right moment is fun before more is built on it.

Not in `epics.md` draft 0.9: added by GD-86 (2026-12-26, Sonlm: "Build the small version before 2.9"). It judges fun only. No look is judged here (gray boxes until gate 2).

## Acceptance Criteria

1. In a night whose def says `dead_arrive`, a Grappler warns for 6 s, lands its hook, hauls itself up for 6 s and walks to the town at 1.2 m/s with load 1; it goes along the side beams of an open section and across a gap in 12 s each; in the town it puts out one of 12 windows. In every other night nothing changed.
2. The night can pick a Grappler's rail as it starts: a free one of sections 1 to 5, never the same twice running unless it is the only one; with none free the hook takes a deck edge and tears one plank. A rail with a Grappler on it cannot be stripped.
3. A trapdoor is built on the section ahead with 1 held for 8 s, at least 4 planks and 2 ropes. A tap of the hammer on its pin drops it 0.5 s later: all who stand on it fall, those who hang do not, one plank is lost. Held right mouse hauls it up in 6 s. A warden on it catches the edge.
4. `--show=loop` opens it: about two and a half minutes.
5. Bot nights reach every new event, and every older night plays as before.

## What Sonlm judges

One run of `--show=loop`:

- [ ] M1. Was waiting for the right moment fun, or only waiting?
- [ ] M2. Did you want to move, or did you stay in one place?
- [ ] M3. How did the holds feel (building, hauling up)?

Answers: (owed)

## What the later stories still owe

| Story | Still to do |
|---|---|
| 3.1 | the hook struck off a rail, the Grappler's cry as it falls, wounds near one |
| 3.2 | the rail rule in the seeded waves of the whole night |
| 3.5 | the real hook and footfalls, the falling cry |
| 3.6, 3.7 | the town as drawn, losing the night when the windows are dark |
| 3.9 | divers and nests on open sections and gaps |
| 4.1 | the right hand, the lantern on its strap, the hammer at other things than a pin |
| 4.2, 4.4 | taking a trapdoor apart, its real sounds and look |

## Dev Agent Record

### Notes

- Four ways to play, without a screen, six seeds each: never striking, 12 cross; striking at the first on the trapdoor, 5 fall and 7 cross; waiting for two, 7 fall and 5 cross, for the same five planks. So waiting pays, and one trapdoor alone does not hold the wave.
- The gray figures give off a little of their colour, so that those beyond the lantern can be counted. This is for the test, not a look.
- Three sounds are stand-ins made by script (`tools/make_watch_stand_ins.py`): the hook, a footfall, the drop. Their levels are starting values nobody has judged by ear.

### Checks

- New: `test_loop.gd` (61 checks), `test_dead_views.gd` (16), the bot path `loop` on 6 and 4 sections, three seeds.
- Undo pass: ten rules taken out one at a time. Six were noticed at once, four were not (the beam's place, never the same rail twice, the dark windows, where the deck sounds come from); each got a check, and all ten are noticed now.
- Pictures on a virtual display, looked at: the start, a Grappler hauling itself up, two on the trapdoor, the blow, the drop, the haul up, the town. Found and fixed: the lower row of windows was behind the gate's beam; figures beyond the lantern were too dark to count.
- The setup was run to its end through the real start scene: no error, no warning.
- Agent time: 2026-12-26, from about 16:12 to the commit.

### File List

- `game/watch/sim/`: `grappler_rules.gd`, `trapdoor_rules.gd` (new); `dead_rules.gd`, `dead_state.gd`, `dead_constants.gd`, `span_rules.gd`, `span_state.gd`, `span_constants.gd`, `span_geometry.gd`, `hand_rules.gd`, `hand_constants.gd`, `hold_rules.gd`, `look_rules.gd`, `look_target.gd`, `part_place.gd`, `warden_rules.gd`, `consequence_rules.gd`, `ally_rules.gd`, `wave_rules.gd`, `night_*.gd`, `warning_start.gd`, `timetable_entry.gd`, `start_state.gd`
- `game/watch/night/`: `dead_views.gd`, `hammer_view.gd` (new); `night.gd`, `span_view.gd`, `section_view.gd`, `landing_view.gd`
- `game/watch/content/sound_cues.gd`, `game/watch/sound/`, `game/audio/watch/deck/` (new), `game/tools/make_watch_stand_ins.py`
- `game/watch/debug/`: `aim_aid.gd`, `trace.gd`, `bot/night_bot.gd`, `show/show_setups.gd`
- `game/tests/watch/`: `test_loop.gd`, `test_dead_views.gd` (new) and the older tests that list events, sounds, setups and paths
- `game/WATCH.md`
