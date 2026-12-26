# The Mourning Watch: running, testing, launch switches

The game lives in `game/watch/` and is the project's main scene (`res://watch/main.tscn`). The
closed ear test shares the project; see `EAR_TEST.md` for it. All commands run from the repo
root with Godot 4.7.2 (`godot` on PATH, or set `GODOT`).

## Running the game

```
godot --headless --path game --import     # once after a fresh checkout, and after adding assets
godot --path game                         # the game
```

Or open `game/` in the editor and press **F5**. Today the game opens on a bare start page that
lists every setup problem found at start (a bad launch switch, an input action already defined
elsewhere, a cry clip, bus or loudness entry that is missing), or says "No setup problems."

The import is not optional on a fresh checkout: the game's typeface (`fonts/cormorant_garamond.ttf`,
Cormorant Garamond, SIL Open Font License; see `fonts/CREDITS.md`) is usable only once imported,
and the planning screen's scripts do not load without it. Opening the project in the editor
imports it too.

## Planning (the overhead read-out)

```
godot --path game -- --start=planning             # the one-night span from above, full
godot --path game -- --show=readout               # the same view on a span with every mark in it
godot --path game -- --show=readout_walk          # that span as a night, to compare on foot
```

`--start=planning` shows the whole span from straight above (story 1.7). It is the first form of
the planning view: it shows, and does nothing yet. No key or click does anything, Esc included;
close the window to leave. Building by click, the tray and the bell come in epic 5.

How to read it:

- The **far pier is at the left** and the **town at the right** (the two words at the ends).
  Section 1 is at the far pier.
- The view is not mirrored: **your left rail, walking toward the far pier, is the bottom edge**,
  and your right rail the top edge.
- Each section is drawn with its planks where the night has them. Where a plank is missing the
  deck is black.
- A **standing rail** is a bright solid line along that edge; a **stripped rail** is a dashed line
  in the same place. Each line stops a little short of its section's ends, so every joint between
  two sections shows as a break in both lines.
- **Above** each section is its number; **below** it is its strength: its planks while it has
  any. An **open section** (no planks, not fallen) is an all-black deck with its rails, and reads
  **2**: its side beams still carry that much.
- A **fallen section** (a gap) is a dashed outline with nothing in it. It keeps its number and
  has no strength.

`--show=readout` opens it on sections at 8, 5, 0 (open), fallen, 1 and 4 planks with section 2's
left rail stripped, so the strengths read 8, 5, 2, none, 1, 4. `--show=readout_walk` opens the
night on the same span, from the landing: walking toward the far pier, section 6 has 4 planks,
section 5 has 1, section 4 is a gap, section 3 is open, section 2 has 5 planks and no rail on your
left, and section 1 is full.

## The night

```
godot --path game -- --start=night --seed=1       # the one-night span
godot --path game -- --show=span_counts           # a show-me setup
godot --path game -- --show=walk                  # walk the span and back from the landing
godot --path game -- --show=walk_close            # stand mid-span, facing the far pier
godot --path game -- --show=strip                 # mid section 5, nothing in hand: strip and re-lay
godot --path game -- --show=forearm               # 12 planks and 3 ropes in hand, on the landing
godot --path game -- --show=overload              # strip section 4 from section 5 until it falls
godot --path game -- --show=fall_under            # stand on section 4 and strip it under you
godot --path game -- --show=gaps                  # cross a gap and edge round an open section
godot --path game -- --show=last_plank            # strip your last plank and edge off it, then re-lay it
godot --path game -- --show=readout_walk          # the read-out's span on foot (see Planning)
godot --path game -- --show=lantern_cues          # the signs of the cries (its own part below)
godot --path game -- --show=toll                  # the town's bell and the tally board (its own part below)
godot --path game -- --show=loop                  # the small playable loop (its own part below)
godot --path game -- --show=list                  # list the show-me setups, then quit
godot --path game -- --start=night --trace        # print every event of the night
```

`--start=night` opens the one-night span as gray boxes, and you stand on the landing at the
town end, facing the far pier: six sections of 5 m, each with its eight planks, two side beams,
posts and two rail ropes, the far pier beyond and the town pier under you.

**The night is dim since story 2.7** (your choice of 2026-12-22), in every setup below that opens the
night. You carry a lantern (in every one but `gate_cues`), seen at the lower right of the view, which
lights 4 m round you; behind the landing stands a plain gate whose lamp lights the landing and section
6; beyond the two lights the bridge's shapes are meant to be just made out (M13 below asks whether
they are). What was judged on the older setups was judged in a plain
light. "The lantern, the gate's light and the cues" below has the rest.

The night is first person. Walk with **W A S D** (by key position, so the same keys on AZERTY
and other layouts) at 3.5 m/s; there is no sprint and no jump. Look with the mouse, which the
night captures. You stop 0.3 m short of the rails, the far pier, the landing's edges and any
section with no planks (see below for crossing one). Until the pause
screen arrives in epic 5, **Esc** only frees the mouse (the night keeps running, and you can
still walk), and a **left click** captures it again (that click does nothing else).

The hands act on what you look at within 2 m (measured along the view from the eye), and every
action is a hold:

| Button | Looking at | Hold | Does |
|---|---|---|---|
| Left mouse | a section's deck | 2 s | strips one plank into your hands |
| Right mouse | a standing rail rope | 3 s | strips the rope |
| E | a deck with room, a plank in hand | 3 s | re-lays one plank (an open deck takes one too) |
| Tab | | held | raises the forearm: planks and ropes in hand as tally strokes in fives |

A part moves only when the hold completes. Letting go, walking more than 0.5 m from where you
began, or the action becoming impossible cancels it; looking around does not. One action at a
time: another button pressed during a hold is ignored, and with the forearm up neither hand acts
(you can still walk and look). A press that can't be done (nothing in hand, a full deck, the town
section at its last 4 planks, a bare deck, or nothing there) is refused: nothing happens yet (the
hands' "can't" gesture is epic 4), but `--trace` prints a `REFUSED` line with the reason. There is
no carry limit. Holds have a Press once option (a press starts it, a second press stops it, Tab
toggles); its setting arrives in epic 8.

**The aim aid (temporary, debug only).** Until the hands show what a click will do (epic 4), a
small mark sits at the centre of the night view whenever the game runs from the editor or a
playtest build:

| The mark | Means |
|---|---|
| a dim dot | nothing in reach |
| the word `deck` or `rail` under the dot | that is what the hands reach (left mouse and E act on a deck, right mouse on a rail) |
| a bright dot | one of those buttons would start a hold now |
| a ring closing round the dot | a hold is running; a part moves when the ring closes |

The deck is in reach only close to your feet (within about 1.2 m): look well down. The word
`rail` shows a little before the dot touches the rope, as the rope is grabbed through a 0.3 m
box around it. The aid is not part of the game: it is removed with epic 4's hands (DW-41).

**Open sections and gaps (story 1.6).** A section with no planks that has not fallen is open; a
fallen one is a gap. Neither can be stood on, but neither traps you. Walk up to one and keep
pushing straight into it (within 45 degrees of straight) for half a second: you edge round an open
section along its side beam in 4 s (a sidestep onto the beam in the first half second while you
move along it, then straight along it, at one steady pace to 0.3 m onto the next floor), or cross a
gap hand over hand in 8 s, hanging under the one rope left strung across it (ten pulls of half a
metre).
Meanwhile you can look around but not walk or act; a hold you had running is cancelled and the
forearm is lowered (what you carry stays in hand), and a button still held when the move ends does
nothing until you press it again. Several in a row are crossed one after another, each at its own time.
Toward the far pier a run only begins if there is something to stand on at its end; if the section
beyond falls while you cross, you turn back toward the town. Strip the last plank of the section
you stand on and you are on its side beam at once, edging toward the town for the share of 4 s
that is left (with under about 0.6 m left that share is shorter than the sidestep, and you step
off before you reach the beam's line). Strip it from the next section, standing within 0.3 m of it, and you are moved back
to 0.3 m from it. Re-lay a plank on an open section (E, looking at its deck from the next section)
and it can be walked again. An open section's side beams carry a load of 2: more for 2 s and it
falls, so taking a section's last plank can stop its groan (1 plank holds 1, the beams hold 2).
The other side of that: re-laying one plank on an open section that carries 2 makes it groan, and
it falls 2 s later with the plank; a second re-lay takes 3 s and cannot save it. (Story 1.6's
decision D4, to be judged at gate 2: DW-49.) If it falls while you edge along it, you catch the
edge and climb back as below, wherever along the edging you are: from the moment an edging begins
you are on that section's beam, also for the first and last 0.3 m, when you are still over the
section beside it.

**Weight, creak, groan and fall (story 1.5).** A section's strength is its planks (or 2, its side
beams, once it has none: see above); its load is
what stands on it. Until the dead arrive (epics 2 and 3) the only load is gray test weights, 1
each, placed by the show-me setups and the tests (never in a plain `--start=night`); you add no
load yourself. When the load equals the strength the section creaks (its planks bow a little);
when it is more, it groans (the bow deepens) and falls for good 2 s later, unless the load drops
back first. Strip planks from under weights to overload a section. When it falls, everything on it
drops out of sight but one rope strung across it, and the gap reads black; it can never be re-laid, and aiming into it reaches
nothing. If you stand on it, you catch the edge of the next section toward the town that still
has planks (or the landing; an open section is passed) and hang there for 5 s. At the catch your
view is turned to face that edge, so you look along its deck; after that you can look around but
not walk or act. Then you are up on it, 0.3 m in, with everything you carried. If the edge you
hang from falls too, you are cut to the next one, and the 5 s keep running. A button still held
when you come up does nothing until you press it again. Standing on the next section within
0.3 m of the gap, you are moved back to 0.3 m from it, and a hold you had running goes on.
Nothing is heard yet (sound is epic 2). To see the bow, look along the section, not straight down
at its near end: the sag is deepest at mid-section and close to nothing at the ends.

Show-me setups for story 1.3: `walk` (the landing, every section walkable, with sparse sections
at 1, 4 and 5 planks on the way) and `walk_close` (the same planks, standing mid section 5). For
story 1.4: `strip` (mid section 5 of a full span, nothing in hand) and `forearm` (12 planks and 3
ropes in hand, on the landing). For story 1.5: `overload` (section 4 at 4 planks under 3 weights,
standing on section 5 just short of it: look down at section 4 and strip it twice, looking up
along it after each strip to see the bow) and
`fall_under` (the same section 4, standing on it near its town end: strip your own deck twice).
For story 1.6: `gaps` (section 4 fallen and section 2 open, standing mid section 5 facing the far
pier: walk on and keep pushing, then come back) and `last_plank` (on section 3 at its last plank,
1 m from section 2: strip the deck ahead, then re-lay it from section 4). For story 1.7: `readout`
(the planning screen, not a night) and `readout_walk` (its span on foot); see Planning above.
In each of them that is a night it is dim now and you carry the lantern (story 2.7), so planks are
read close by, in its light: M14 of story 2.7 asks how far, on `walk_close`.

With `--trace`, story 1.5 adds lines like these (one of each kind, not one run):

```
  0.000 GROAN_STARTED     s3
  1.000 WEIGHT_LIFTED     weight s3
  1.000 GROAN_STOPPED     s3
  1.000 CREAK_STARTED     s3
  2.000 SECTION_FELL      s4
  2.000 WARDEN_CAUGHT     warden s4
  7.000 WARDEN_CLIMBED    warden s5
  7.000 WARDEN_CLIMBED    warden landing
```

Story 1.6 adds the moves; an edging names the side beam it goes along:

```
  0.500 EDGING_STARTED    warden s3 R
  4.500 EDGING_ENDED      warden s3 R
  0.500 CROSSING_STARTED  warden s3
  8.500 CROSSING_ENDED    warden s3
```

## The lantern, the gate's light and the cues

Story 2.7. **A cue** is a sign on the bridge that shows where a warning cry comes from, for the
eye beside the ear:

| The cry comes from | Its sign |
|---|---|
| below (a whisper) | that rail's rope shakes |
| below, the one who keeps coming back (the tune) | that rail's rope sways, slower and wider, in time with the tune |
| above (a shriek) | pale slats turn over that section (they stand in for swirling fog) |
| inside a pier (sobbing) | small pieces fall down that pier's wall, or in the gate's opening for the town pier (they stand in for dust) |

The lantern's **flame leans** to the side of your view on which the nearest cry in the lantern's own
light is, and stands straight when there is none. **Straight ahead and straight behind look alike, and
almost like no cry:** the flame then leans away from you or toward you, which hardly shows. Turn your
head a little and it leans to the cry's side. (Your choice of 2026-12-22, from pictures: before it, the
flame leaned left also for a cry a little to the right.)

A sign shows only where light falls: within 4 m of you, measured flat, while you carry the
lantern, or anywhere on section 6 and the landing, which the gate's lamp lights. In the dark there
is only the sound. A sign shows for as long as its warning runs, also in the quiet between two
sobs, and goes at once when you walk its light away. The swaying rope dies down over the last half
second of the tune's warning.

In the editor, open *Debug > Customize Run Instances*, put one of these in *Main Run Args*, and
press **F5**. In all three **the ally calls every warning** 2 s in (a short tone from the town pier
and its words at the bottom of the view) and **the wind plays**. No clip is pinned. Each is five
rounds of 75 s, a little over 6 minutes. Since story 2.8 **the town's bell rings in them too**,
quietly, from the town: once as the night starts, twice at 2:00, three times at 4:00 and four times at
6:00, in the last round (then five times at 8:00 and six at 10:00, over nothing but the wind). It is no
sign of a cry: it says which wave it is. From 2:00 on it falls under a cry here (the sobs at 2:00 and
6:00, the shriek at 4:00; seen in the trace), so do not judge the bell in these three.

```
-- --show=lantern_cues
```

Run A. You stand mid-span with the lantern, facing the far pier. In each round:

| Seconds into the round | What sounds | Where | How long |
|---|---|---|---|
| 1 | a whisper, then a straining rope | under the left rail just ahead (section 3) | 6 s |
| 10 | two shrieks | over the section just ahead (section 3) | 8 s |
| 21 | the tune, then a straining rope | under the right rail just ahead (section 3) | 6 s |
| 30 | seven sobs that quicken | the far pier, 15 m ahead | 40 s |

The first three are in your light where you stand. The far pier is not: walk to the far end (hold
**W** about 4 seconds) while the sobbing lasts. **When it ends, walk back to where you began** (hold
**S** about 4 seconds: the middle of the bridge, three sections ahead of you and three behind) before
the next round's whisper, 6 seconds later. From anywhere else its first three signs may lie outside
your light. After M2's steps back, walk the same steps forward again for the same reason.

- **M1:** while the whisper sounded, did the rope of the left rail ahead shake?
- **M2:** when you stepped back a few steps toward the town during a whisper, did that rope stop
  shaking?
- **M3:** while the shriek sounded, did you see the pale slats turning over the section ahead?
- **M4:** when you walked to the far end during the sobbing, did small pieces fall down the pier's
  wall once you were close, and not before?
- **M5:** during the tune, did the right rail's rope move differently from the left rail's shake?
- **M6:** did the lantern's flame lean left for the whisper and right for the tune? (For the shriek,
  straight ahead, it is meant to stand almost upright.)
- **M7:** did the flame stand straight when no cry was within your light?
- **M8:** did anything flash, or flicker fast enough to bother you?

```
-- --show=gate_cues
```

Run B. You stand on the middle of section 6 with **no lantern**: the only light is the gate's lamp,
behind you. The same four, at the same seconds: section 6's left rail, over section 6 (right over
your head), section 6's right rail, and the town pier behind you. And 16 s into each round a whisper
from under the left rail of section 5, which the gate's light does not reach. **Walk back onto the
landing first** (hold **S** about a second) and look along the bridge: from the middle of section 6 you
look at the dark sections, and the lit deck is under and behind you. For the sobbing, turn round to
the gate.

- **M9:** did the rope shake, the slats turn and the dust fall at the gate, with no lantern in your
  hand?
- **M10:** a whisper also comes from the next section toward the far pier. Did its rope stay still?

```
-- --show=cues_everywhere
```

Run C. You stand mid-span with the lantern, in the setting for players who cannot rely on hearing:
every sign shows wherever it is, as a faint steady shape that glows by itself, near you and far off
alike. The same four at the same seconds, all far off: the left rail of section 1, over section 5 (behind
you), the right rail of section 1, the far pier. (The setting itself arrives with the settings
screen, story 5.8.)

- **M11:** could you see each far sign as a faint steady shape in the dark, with nothing else lit
  around it? Did the flame lean a little left for the whisper and a little right for the tune, though
  they were far away? (Both are nearly ahead of you, so it is a small lean. For the shriek behind you
  and the sobbing straight ahead it is meant to stand almost upright; turn your head and it leans to
  their side.)

In any run:

- **M12:** is the lantern at the lower right of the view in a good place? (It is 4 cm higher and
  farther right than on the page you chose from, to stay clear of the ally's words.)
- **M13:** on your laptop, is the night's darkness right: can you find your way and see a gap before
  you reach it? (`-- --show=gaps` has a gap and an open section.)
- **M14:** run `-- --show=walk_close` once: how far ahead can you tell a section with missing planks
  now? (In the plain light it was about 10 m.)

What is built, so you know what you are looking at:

- **Everything here is a gray box.** The slats, the falling pieces and the gate are stand-ins until
  epic 7 brings fog, dust and stone (your choice of 2026-12-22), and the night's faint gray stands in
  for the fog's glow. None of it is art.
- **The three cue modes.** *In the light* (every night unless something says otherwise): signs show
  where light falls. *Everywhere*: every sign shows, self-lit, in the light as in the dark (your choice
  of 2026-12-22: drawn by the lantern's light a sign nearly went out where that light begins, 4 m from
  you), and the flame leans to the nearest cry anywhere. *Ears only*: no sign shows and the flame stands
  straight. (One exception, not in any setup yet: a cry the dusk lesson has revealed shows its sign, and
  leans the flame when it is in your light, in Ears only too. The lesson is story 2.9's.)
- **The ten listening setups run in Ears only** (your choice of 2026-12-22): `cry_turn`, `cry_rooms`,
  `cry_distance`, the four `warning_*`, `four_warnings`, `ambience` and `ally_calls`. They are there to
  judge a sound by ear, so no rope shakes and nothing shows where a cry is. They are dim, and you
  carry the lantern in them. What they sound like has not changed by an event.
- A cry from below at a rail whose rope is gone, or on a fallen section, has no sign yet: there is
  nothing to shake until the hook of epic 3 (DW-80).
- The gate's light does not make the flame lean: only the lantern's own light counts for that.
- For a cry inside the town pier the flame points to the gate, where its dust falls (your choice of
  2026-12-22). No setup plays one with a lantern in your hand yet.

Measured on frames (1920 x 1080, `--seed=1`, a virtual display and a software renderer: Forward+ on
llvmpipe), not seen by a person:

- **The pool of light.** Down the middle of the deck, red channel of 0 to 255: 142 at 2.5 m from
  your feet, 85 at 3 m, 53 at 3.5 m, and 24 from 4 m on, which is what the same deck has with the
  lantern's light switched off.
- **The gate's light**, from the landing: 123 at the span's town end, 101 at 2 m onto section 6, 48 at
  4 m, 34 at 4.5 m, and 24, the dim night alone, at its far edge and beyond. Beside the rails the drawn
  light ends 0.4 m sooner than down the middle (worked out); the rule counts the whole section.
- **The lantern** covers columns 1382 to 1479 and rows 685 to 857 with the flame leaning left, and
  rows 689 to 857 with it leaning right. The band kept for the ally's words (story 2.6; worked out, not measured here) begins on
  row 892.
- **The flame's lean on the screen**, its top against its foot (worked out with the game's own camera,
  and seen on frames): 30 px left for run A's whisper, 31 px right for its tune, 8 px to either side for
  run C's, and none for a cry straight ahead or straight behind. With no cry the flame is 64 px high; for
  one straight ahead 59 px, straight behind 46 px. Whether any of it is read is M6's and M7's to say.
- **The far pier's dust**, In the light: from 3.9 m off the wall's end all twelve pieces are brighter
  than the wall behind them (1), but only four of them by the lantern's light and the rest barely (23);
  from 3.0 m all twelve by the lantern (61 to 143). The light ends sooner higher up. Everywhere they are
  107 at every distance; so are the slats over section 6 (27 to 159 when the gate's light draws them) and
  the dust in the gate (mostly over 68, and 255 beside the lamp).
- **The far signs of run C**: the pier's dust is 331 pixels, and section 1's rope 208, that are
  brighter than in the same frame in the mode In the light.
- **Nothing repeats more than 3 times a second** (counted in whole cycles over 120 frames each): the
  shaking rope goes out and back 2 to 2.5 times a second, the swaying one once in 2 s; of the slats and
  the falling pieces that could be followed, none came by its middle the same way twice in the 2 s (a
  slat takes 5 s to go round, a piece 2.2 s to fall). The mean brightness of a window
  round each sign never steps by more than 4.5% from one frame to the next.

Empty *Main Run Args* again afterwards.

**The lantern, the light and the cues (for an agent).** `NightDef.carried_lantern` says whether the
warden has a lantern (false on a bare def; `NightDefs.one_night()` sets it). `LightRules`
(`watch/sim/light_rules.gd`) answers what is lit, by flat distance, and where the flame leans;
`CueRules` (`watch/sim/cue_rules.gd`) holds the table of what shows when (`show()`: `HIDDEN`, `SHOWN` or
`SELF_LIT`) and lists the running warnings' cues (`pointers()`). Both are pure functions: nothing is
stored, ticked or emitted, so a trace prints nothing new. The views: `LanternView` (the lantern in the
hand and its light), `LandingView` (the gate and its lamp; since story 2.8 also the tally board and the
ally, its own part below), `CueViews` (slats, dust, self-lit copies,
and the ropes it moves through `SectionView.shift_rail()`). Each light's range is worked out from the
rule's distance, never written. Every movement of a sign is a function of how many ticks its warning
has run and still has (`CuePointer.run`, `left`); the flame's lean is eased from tick to tick, so it
depends on the ticks before. The flame points to `SpanGeometry.sign_point()`, where the sign is drawn;
what is lit and which cry is nearest are asked at `cue_point()`.
The tune's beats are in `watch/content/tune_beats.gd`, read off the stand-in's script: the real tune
brings its own (DW-69).

## The town bell and the tally

Story 2.8. **The town's bell** is a big bell somewhere in the town behind the gate, which you never
see. When a wave of the dead begins, it rings: once for the first wave, twice for the second, up to
six times. **The tally** is a line of chalk: after each ringing the ally, the helper who stays at the
town end of the bridge, draws one on a board there. So anywhere on the bridge the number of rings is
to tell you which wave it is, and the side they come from which way is home; back at the town end the
board says which wave it is as well.

This is not the warden's own bell. That one will hang on the landing, and you will ring it by its rope
(epic 5).

In the editor, open *Debug > Customize Run Instances*, put this in *Main Run Args*, **have the sound
on**, and press **F5**:

```
-- --show=toll
```

You stand mid-span with the lantern, facing the far pier. Nothing attacks and nobody calls: all there
is to hear is the wind and the bell. It takes about 75 seconds; then only the wind.

The bell rings the moment the night opens, and again every 20 seconds, four times in all.

1. Stand still. Count the rings each time.
2. From the third time on (40 seconds in), turn slowly all the way round while it rings. Notice what you
   are facing when the bell seems to come from straight ahead of you.
3. After the fourth time, walk to the town end, where the gate's lamp is (hold **W** about 5 seconds),
   and look at the board on your left.

- **M1:** how many rings did you hear each time? (And was it on headphones or on the laptop's
  speakers?)
- **M2:** when the bell seemed to come from straight ahead, what were you facing?
- **M3:** how many lines were on the board?

**Read this only after you have played.** It rang once as the night opened (easy to miss), twice at 20 s,
three times at 40 s and four times at 60 s, always from the town behind the lit gate. The board then had
four lines, one for each time.

What is built, so you know what you are listening to and looking at:

- **When it rings.** The first ring is on the wave's first tick, the next ones follow 1.5 s apart. Each
  ring sounds for 4 s, so the rings of one toll run into one another. The line is chalked as the last
  ring begins. Chalk makes no sound.
- **Where it comes from:** one point in the town, 20 m behind the landing's town edge. It turns with
  your head as a cry does, it is as loud at the far pier as on the landing, and it is not duller behind
  you. **If you stand still on the bridge's middle line, a bell straight behind you and one straight
  ahead reach your ears as the same signal** (measured). Turning your head should tell them apart; whether
  it does is what M2 asks.
- **How loud:** quiet on purpose, under the cries as the wind is (the loudness part below has the
  numbers). A single ring is 2.5 LU quieter than the wind it rings over, so the first one may be hard to
  hear; M1 asks that too.
- **The bell is a stand-in**, made by a script (no AI, no recording) until the real one arrives with
  story 5.9. It is the higher of the two you heard on 2026-12-22, and your choice.
- **The board and the ally are gray boxes** until epic 7: the big board with the ally beside it, your
  choice of 2026-12-22. They stand on the pier's stone at the right edge of the landing as you face the
  far pier, where you cannot walk, and the gate's lamp lights them. The board shows its lines in every
  cue mode; from the fifth on they are grouped in fives, as on the forearm.
- **Which nights ring.** Every night, up to its sixth wave (this setup: up to its fourth), but the ten
  listening setups: the bell is kept out of the listens you still owe (your choice of 2026-12-22), and the
  figure stands there beside an empty board. In every other setup but this one a wave is 2 minutes long, so the bell rings once at the
  start, twice at 2:00 and three times at 4:00.

Measured on frames (1920 x 1080, a virtual display and a software renderer: Forward+ on llvmpipe), not
seen by a person:

- **From how far the board can be read.** The four lines of this setup stand apart from the landing (each
  13 to 14 px wide, 29 to 33 px from one to the next), from the middle of section 6 (8 to 9 px, 23 to 26
  apart) and from the middle of section 5 (3 px, 9 to 10 apart), and so do the six of a sixth wave: a group
  of five and one more. From the middle of section 4 a line is 1 to 2 px wide, 5 to 6 from the next: apart
  on an enlarged frame, and nobody has tried to count them at that size. It is meant so: far out, the rings
  say which wave it is.

Empty *Main Run Args* again afterwards.

**The toll (for an agent).** `NightDef.tolled_waves` says how many waves the town's bell tolls, from the
first (0 on a bare def, 6 in `NightDefs.one_night()`; `ShowSetups.def_of()` sets 0 for `EARS_ONLY`).
Nothing about it is stored: `WaveRules.stroke_at(tick, def)` gives the number of the stroke that rings
on a tick (0 for none) and `tallies_at(ticks_run, def)` how many tallies the board holds, both from the
def's wave length and `WaveConstants.TOLL_GAP_S`. Step 5 of the tick emits them (`WaveRules.toll()`),
after `NIGHT_STARTED` and before the warnings' gate: `BELL_STRUCK` (`sound`, and the stroke's number as
`amount`), and right after a toll's last stroke `TALLY_CHALKED` (`amount`: how many the board now holds).
A def whose waves cannot keep its tolls apart (at least 3 s, two gaps, from one toll's last stroke to the
next one's first) or that tolls more waves than the board holds (`WaveConstants.TOLLED_WAVES_MAX`, 8) is
the fault `wave.bad_toll` and rings nothing. `SfxAudio` plays a stroke on the `Town` bus at
`SpanGeometry.town_bell_place()`, with no distance loss, and none that has no gain in a table. `LandingView`
is a consumer that asks `tallies_at()` every tick and draws that many strokes in the forearm's own layout
(`HandsView.strokes()`, made bigger); it reads no event. The bot path is `NightBot.toll`, and
`tests/watch/toll_check.gd` (`TollCheck`) checks the toll on every tick of every bot night with its own
arithmetic. With `--trace` the first 25 s of `toll` print as:

```
  0.000 NIGHT_STARTED     toll seed=1
  0.000 BELL_STRUCK       stroke 1
  0.000 TALLY_CHALKED     tally 1
 20.000 BELL_STRUCK       stroke 1
 21.500 BELL_STRUCK       stroke 2
 21.500 TALLY_CHALKED     tally 2
```

## The small playable loop

Story 3.0. Twelve Grapplers come in one wave. Each whispers under a rail, hooks it, climbs up and walks to the
town, where it puts out a window. A trapdoor is ready on the section ahead of you.

In the editor, open *Debug > Customize Run Instances*, put this in *Main Run Args*, **have the sound on**, and
press **F5**:

```
-- --show=loop
```

- **Drop it:** look at the pin at your feet and click the **left mouse** button. All who stand on the planks fall,
  and one plank is lost.
- **Haul it up:** look at the trapdoor and hold the **right mouse** button for 6 s.
- **Build a second one:** face a section with at least 4 planks and hold **1** for 8 s. It costs 2 ropes, and you
  start with 2.

It lasts about two and a half minutes.

**For an agent.** `NightDef.dead_arrive` turns it on; every other night leaves the dead in their warning. The rules
are `GrapplerRules` and `TrapdoorRules`, the views `DeadViews` and `HammerView`, the bot path `NightBot.loop`.

## Sound: the cries

Story 2.1 brought what a cry needs: the game's own clips, its own audio buses, the table that
makes every clip equally loud, and a page to hear them on. Since story 2.2 a cry plays in a
night. It is built to come from its place, to stay there as the warden's head turns, to be
duller behind and to sound in its level's room. That has been measured, not heard: whether it
does is M1 to M4 of story 2.2, Sonlm's to judge on the two setups below. Since story 2.3 a cry
is also built to be quieter the farther along the span it is: 0.6 dB for each metre between you
and the cry along the span, up to 15 dB (so everything 25 m or more away is equally quiet).
Height and sideways distance do not count. That too is measured, not heard: whether near, middle
and far can be told apart is M1 to M3 of story 2.3, on the third setup below.

**Hearing a cry in a night (story 2.2).** In the editor, open *Debug > Customize Run Instances*,
put one of these in *Main Run Args*, and press **F5**:

```
-- --show=cry_turn
```

M1 of story 2.2. You stand mid-span facing the far pier. A whisper comes from under the left
rail, one section ahead (5 m on, 2.5 m to the left), first after half a second and then every
6.5 s, 40 times (about 4 min 20 s; then silence). It is the same whisper clip every time, so
only your turning changes it. Turn slowly through a full circle, more than once. Listen for:
does it stay where it is as the head turns, and is it duller when it is behind? (Since story 2.3
the whisper is 3.0 dB quieter than before, steadily: it is 5 m along the span from you. Nothing
about the check changes while you stand still.) Since story 2.6 the ally is in this setup too
(your choice of 2026-12-16): 2 s into each whisper a short tone comes from the town pier, which
is behind you as you start, and its words show at the bottom of the view. Your headphone listen
of 2026-12-10 did not have it.

```
-- --show=cry_rooms
```

M2 of story 2.2. You stand on section 2 facing the far pier, and all three places are ahead of
you: a whisper from under the left rail of section 1, 8.5 s later a shriek from over section 1,
7 s later a sob from the far pier, 7 s later the whisper again; 12 rounds (about 4.5 min). Listen
for: above thin and open, inside muffled and close, below far off with a long echo. (The shriek
and the sob are straight ahead and carry no rear shadow. The whisper's rail is 27° to the left,
so it alone carries a little: 0.5 dB less above 2 kHz, 0.1 dB less overall. Since story 2.3 the
distance counts too: the whisper and the shriek are 5 m along the span from you, 3.0 dB down; the
sob is counted to the far pier's end of the span, 7.5 m, 4.5 dB down. So the sob plays 1.5 dB
under the other two.) Since story 2.6 the ally calls each of the three: 2 s into each cry a short
tone comes from the town pier, behind you, with its words on screen. Your headphone listen of
2026-12-10 did not have it.

M3: do both once on headphones and once on the laptop's speakers.

M4 of story 2.2 (added by its code review), in `cry_rooms`: when the shriek starts, walk straight
on (hold **W**) so that you pass under it; it is over the middle of the next section, 5 m ahead.
Listen for: does it stay overhead as you pass, without snapping into one ear, and does it grow
duller smoothly once it is behind you? Within 2 m of the point under (or over) a cry, its side
and its dullness fade together to nothing; before the review a cry flipped from ear to ear there
within a step. Since story 2.3 the shriek also grows by 3 dB over the 5 m you walk up to it (0.6 dB
for each metre), and falls again as you walk on past it.

```
-- --show=cry_distance
```

M1 and M2 of story 2.3. You stand on the landing facing the far pier and do not need to move.
Each round is 43 s, and there are 6 (4 min 18 s; then silence):

1. The same whisper three times, 9.5 s apart, from under the left rail of section 5, then
   section 3, then section 1: 9.5 m, 19.5 m and 29.5 m along the span from you. **M1: can you
   tell near, middle and far apart?**
2. Then a shriek from over section 3, and 7 s later a whisper from under section 3's left rail:
   both 19.5 m along. **M2: do the two sound equally loud?**

Since story 2.6 the ally calls each of the five cries of a round: 2 s into each, a short tone
comes from where the ally stands, at the landing's edge beside you: 2.9 m to your right and a little
behind (until story 2.8 it was 2 m to your right and farther behind). Its words show on screen. Your
headphone listens of 2026-12-10 did not have it.

M3: do both once on headphones and once on the laptop's speakers.

What is built, so you know what you are listening to:

- The three whispers play 5.7 dB, 11.7 dB and 15.0 dB down. So near to middle is a step of
  6.0 dB, and middle to far only 3.3 dB: from the landing, section 1 is past 25 m, where the
  loss stops growing (without that cap it would be 17.7 dB down, a second step of 6.0). The far
  step is the smaller one by the rule itself.
- It is one whisper clip and one shriek clip every time (the debug tools pin them for this
  setup), so the three whispers differ only by where they come from.
- With the distance, the side moves a little too: a rail cannot be on the centre line, so the
  near whisper is 15° to the left, the middle one 7° and the far one 5°.
- The shriek and the last whisper get the same 11.7 dB of distance loss. Each clip's own
  loudness is the loudness table's work (every clip within 1 LU of the others at no distance).
- Between the three whispers there are 5.2 s of quiet, because each is quieter than the one
  before it and the cave's echo rings on. Measured on a render, not heard: when the second
  whisper starts, the echo of the first is 28.1 dB under it; when the third starts, the echo of
  the second is 30.9 dB under it. (After the third there are 4.2 s before the shriek, whose
  start has the echo 29.5 dB under it.)

Empty *Main Run Args* again afterwards.

Since story 2.7 it is dim in these three nights and you carry the lantern, and no sign shows where a
cry is (they run in the cue mode Ears only, your choice of 2026-12-22): they are judged by ear.

With `--trace`, a warning prints lines like these:

```
  0.000 NIGHT_STARTED     cry_rooms seed=1
  0.500 WARNING_STARTED   grappler#1 s1 L
  0.500 CRY_STARTED       grappler#1 slot1
  2.500 ALLY_CALLED       ally_below grappler#1 s1 L
  6.500 WARNING_ENDED     grappler#1 s1 L
  9.000 WARNING_STARTED   diver#2 s1
  9.000 CRY_STARTED       diver#2 slot1
 11.000 ALLY_CALLED       ally_above diver#2 s1
 16.000 WARNING_STARTED   nest#3 far pier
 16.000 CRY_STARTED       nest#3 slot2
        GAME_LEFT         sounding=4
```

(What `godot --headless --path game --fixed-fps 60 -- --frames=970 --show=cry_rooms --trace --seed=1`
printed: the first 16 s of `cry_rooms`. The last line is printed when the game leaves, by
`--frames` or a closed window: how many sound players were sounding at that moment. Four here,
because that run draws its frames faster than the clock, so clips that began earlier had not
ended; the number changes from run to run. Played at the clock's pace only the sob would be
sounding then. The two `ALLY_CALLED` lines are the ally's calls, in every night since story 2.6.)

In these three nights nothing arrives when a warning ends, and **each warning still plays only
its first cry**, also now that story 2.4 has given every warning its whole sequence: the three
setups were timed around single cries, and the listens of stories 2.2 and 2.3 are judged on them.
(With whole warnings the last whisper of `cry_distance` would start inside the Diver's second
shriek, and a nest's later sobs in `cry_rooms` would sound over the next rounds.) Their entries
ask for it (`WarningStart.with_first_cry_only()`), and what was measured for them stays true.
Whole warnings are heard in the four setups of the next part. You can walk and use the hands as in
any night, and a cry gets louder as you walk toward it along the span and quieter as you walk
away (story 2.3), in these three nights as in any other.

**Hearing a whole warning (story 2.4).** Each kind of threat now announces itself with its whole
warning: a Grappler's whisper and then a straining rope, a Diver's two shrieks, a nest's seven
sobs that quicken, and, for the one who keeps coming back, a phrase of the tune and then the
rope. In the editor, open *Debug > Customize Run Instances*, put one of these in *Main Run Args*,
and press **F5**. In all four you stand mid-span facing the far pier and do not need to move;
each runs about 4 minutes and then falls silent. No clip is pinned: they play what the game
plays, so a warning's cries are several voices.

```
-- --show=warning_grappler
```

M1 of story 2.4. Every 10 s, 25 times: a whisper from ahead and a little to the left (under the
left rail of section 2, 7.5 m along the span, 18° to the left), then, 4.3 s after it began, a
straining rope from the same place; 6 s in all. Listen for: does the rope read as a rope under
strain, and not as a second cry? Does it seem to come from where the whisper came from, neither
nearer nor farther?

```
-- --show=warning_diver
```

M2 of story 2.4. Every 12 s, 20 times: two shrieks from straight ahead and above (over section 2,
7.5 m along), the second starting 3.7 s after the first and before the first has ended; 8 s in
all. Listen for: does it read as one threat overhead?

```
-- --show=warning_nest
```

M3 of story 2.4. Every 45 s, 6 times: seven sobs from the far pier, straight ahead (15 m along),
over 40 s. The quiet between two sobs closes from 3.3 s to none: the seventh starts as the sixth
ends. Listen for: are they heard to quicken? Do they stay as loud as they began?

```
-- --show=warning_tune
```

M4 of story 2.4. Every 20 s, 12 times: a Grappler's warning (a whisper, then the rope) and, 10 s
after it began, the warning of the one who keeps coming back from under the same rail (a phrase
of the tune, then the rope). Listen for: does the tune read as a different voice from the
whispers? Does it read as coming from below?

Since story 2.6 the ally is in all four (your choice of 2026-12-16): 2 s into each warning a short
tone comes from the town pier, behind you, with its words on screen (in `warning_tune` twice a
round, once for each of its two warnings). Your headphone listens of 2026-12-10 did not have it.
Since story 2.7 it is dim in all four and you carry the lantern, and no sign shows where a cry is
(your choice of 2026-12-22): they are judged by ear.

M5: do all four once on headphones and once on the laptop's speakers.

What is built, so you know what you are listening to:

- **The tune and the rope are stand-ins**, made by a script (no AI, no recording), until the real
  sounds arrive with story 5.9. The tune's phrase is a low hummed melody of five notes, 4.3 s
  long; the rope is 1.7 s of creaks that come faster. They are meant to be told apart from a
  whisper (the tune has pitch, a whisper has none) and from a cry (the rope has no voice in it):
  whether they are is M1 and M4.
- The rope is built **as loud as a cry at the same distance** (Sonlm, 2026-12-03), and it follows
  the same distance rule as the whisper before it: 0.6 dB for each metre along the span. It is
  dry (no room sound), where the whisper before it has the cave's long echo, which is still
  ringing when the rope starts: every warning from below will sound so.
- The rope is not made duller behind you, as a cry is: turned away from it, the whisper is 2 dB
  quieter and duller, and the rope is not.
- The seven sobs are mixed alike: nothing makes a later sob louder. Each clip has its own
  measured gain, which brings all of them within 1 LU of one another by the loudness tool's
  measure; they are different recordings, and whether they are heard to stay as loud is M3.
- In `warning_grappler` and `warning_tune` the whisper plays 4.55 dB down and the rope 4.50; in
  `warning_diver` the shrieks 4.50 dB down; in `warning_nest` the sobs 9.00 dB down (the far
  pier's end of the span is 15 m from you).

Measured on renders of one round of each (60 frames a second, `--seed=1`), not heard:

- **The Grappler's warning.** The rope starts 4.303 s after the whisper begins and ends 5.999 s
  after it (4.3 s and 6.0 s by the rule). Its level over its 1.7 s is -26.4 dBFS (RMS), the
  whisper's over its 4.3 s -26.7 dBFS (RMS is not loudness; the loudness tool is what makes them
  equal). The cave's echo of the whisper under the rope is 8.5 dB under the rope.
- **The Diver's warning.** The second shriek starts 3.701 s after the first, and it is another
  clip. The second clip ends by itself 5 ms before the warning's end stops the slot.
- **The nest's warning.** The seven sobs start 0, 7.605, 14.539, 20.821, 26.443, 31.403 and
  35.701 s after the first (by the rule: 7.600, 14.533, 20.817, 26.433, 31.400, 35.700), and no
  two running are the same clip. Nothing is said here about how loud each is: they are different
  recordings, each brought to the same loudness by its own gain.
- **The tune.** It begins on its tick (to 0.05 s), and its rope starts 4.30 s after it.
  **After the tune, what is left of the tune in the cave is as loud as the rope that follows it**:
  over the rope's 1.7 s, the tune's echo is 1.0 dB louder than the rope (2.6 dB louder in the left
  ear), where a whisper's echo is 8.5 dB under its rope. The stand-in hums its last note almost
  to the end of the clip, and a held low note fills the cave. Whether the rope after the tune
  still reads as a rope is part of M4; if it does not, the choices are in DW-70.
- In every render the sound track is about 0.04 s behind the tick's own time, the whisper as much
  as the rope; the times above are counted from where the first sound begins in the track.

**Warnings that crowd, and the wind (story 2.5).** Two things are new in every night. Warnings no
longer start on top of each other: one starts 1.5 s after the one before at the earliest, and
never while four are already sounding. One that cannot start waits, and then plays whole. And a
bed of wind plays under the night from its first moment. (Story 2.8 brought a third: the town's bell,
in every night but the ten listening setups, so not in the two below. It has its own part above.) In
the editor, open *Debug > Customize Run Instances*, put one of these in *Main Run Args*, and press
**F5**:

```
-- --show=four_warnings
```

M1 of story 2.5, on headphones. You stand mid-span facing the far pier and do not need to move.
Every 50 s, five times, five warnings come due within 3 s: a whisper ahead to the left, a shriek
behind and above, a sob far ahead, the tune behind to the right, a whisper ahead to the right.
They begin 1.5 s apart (0.5, 2.0, 3.5 and 5.0 s into the round), and the last whisper 6.5 s in,
when the first whisper's warning has ended and its place is free. The wind plays under it. About
4 minutes; then only the wind.

Each warning plays whole, as in a night, so two more sounds fall among those five beginnings, and
neither is a beginning: the first whisper's **rope** strains at 4.8 s, ahead to the left, 0.2 s
before the tune begins; and the **shriek comes a second time** at 5.7 s, behind and above, between
the tune and the last whisper. (Later come the other two ropes, at 9.3 and 10.8 s, and the far sob
again from 11.1 s.) The 1.5 s rule spaces beginnings only; these follow from each warning's own
score. Listen for: can each of the five beginnings be heard as its own, with the rope and the
second shriek among them? Does the last whisper come in after the others, not on top of them?

Since story 2.6 the ally is in this setup too (your choice of 2026-12-16), so in rounds one to
three two tones from the town pier, each with its words on screen, also fall among the five
beginnings: at 2.5 s, and at 4.8 s together with the rope. Three more tones follow at 7.1, 9.4 and
11.7 s. In rounds four and five only the two warnings behind you are called, at 6.0 and 9.0 s. Your
listen of this setup is still owed, so it will have those tones in it.

```
-- --show=ambience
```

M2 of story 2.5, on headphones. You stand at the far end of the span (mid section 1) facing the
far pier. Wind alone for 10 s; then every 15 s, sixteen times, one whisper from far behind you
(under the left rail of section 6, 25 m back). Listen for: is the whisper clearly heard over the
wind? Does the wind sound like wind? Since story 2.6 the ally calls each whisper: 2 s into it a
short tone comes from the town pier, far behind you, as loud as a near cry, with its words on
screen.

M3: both once on the laptop's speakers, in the same sitting as the speaker listens still owed
for stories 2.2 to 2.4 (DW-75).

Since story 2.7 it is dim in both and you carry the lantern, and no sign shows where a cry is (your
choice of 2026-12-22): they are judged by ear. In `ambience` the whisper's rail is on section 6, in
the gate's light, and still shows nothing.

What is built, so you know what you are listening to:

- **The wind is a stand-in**, made by a script (no AI, no recording), until the real one arrives
  with story 5.9: 20 s of noise that swells and falls, looped. It is one channel, played alike in
  both ears, and it has no place: turning your head changes nothing.
- It is built quiet. Over its loop it sits 26 LU under a cry heard near and straight ahead, and at
  its loudest 3 s about 24 under. The rule (GDD) is that ambience stays at least 6 dB under the
  quietest a cry can be; a cry is at its quietest 25 m or more away and straight behind (17 dB
  down), so the floor is 23 under a near cry, and it is held at the wind's loudest 3 s (your choice
  of 2026-12-10). The whisper in `ambience` is that quietest cry: 17.0 dB down and 10 dB duller.
- The wind starts with the night at its full level (no fade in) and plays until the night closes.
- **Seven older setups play no wind:** `cry_turn`, `cry_rooms`, `cry_distance` and the four
  `warning_*` setups. You heard them on headphones without it, and their speaker listens are
  still owed; they get the wind after that sitting. Every other night plays it.
- **With no measured gain the wind does not play** (code review of story 2.5). If its loudness
  table is missing (the start page says so), a night has no wind: at the 0 dB it would otherwise
  get, the wind would be about 29 dB too loud, over every cry.
- A warning that has to wait is not shortened: it plays its whole length from when it starts.
- The limit is four warnings at once, the tune among them. A Diver's two shrieks overlap for
  0.6 s in its one place, so for that long five clips can sound. A rope is not a cry and is not
  counted.
- In `four_warnings` the two whispers play 4.55 dB down, the shriek 6.50 (straight behind: 2 dB of
  it is the rear shadow, and it is 10 dB duller), the sobs 9.00, the tune 6.45 (behind: 9.7 dB
  duller). No clip is pinned: each round can be other voices.

Measured on renders (60 frames a second, `--seed=1`), not heard:

- **One round of `four_warnings`.** The five warnings start 0.500, 2.000, 3.500, 5.000 and 6.517 s
  into the round, and the four that wait say so 1.000, 1.500, 2.000 and 3.000 s in, when each was
  due. They end 6.5, 10.0, 43.5, 11.0 and 12.517 s in: each its full length after it started. The
  next round's first whisper starts at 50.5 s. Among the five starts (traced 2026-12-11): the
  first whisper's rope at 4.800 s and the shriek's second call at 5.700 s.
- **40 s of `ambience`**, rendered twice: as it is, and from a copy whose wind is switched off, so
  that the difference of the two sound tracks is the wind alone.
  - For the first 10 s the track without the wind is silence, and the wind is at -48.3 dBFS (RMS)
    in each ear, the two ears the same.
  - The wind does not stop when its 20 s are over: its level over each 5 s is -48.6, -47.4, -45.9
    and -47.2 dBFS, and then the same four again.
  - The first whisper (10 s in, in the wind's loudest stretch) is at -39.1 dBFS in the left ear
    and -40.9 in the right over its 4.3 s, and the wind at -45.9 meanwhile. The second (25 s in,
    in a quieter stretch; another voice) is at -39.0 and -39.7, the wind at -48.0.
  - These are RMS levels, which count the pauses inside a whisper; they are not the loudness the
    23 LU rule is written in, and they say nothing about what is heard. That is M2.

Empty *Main Run Args* again afterwards.

**The ally and the caption (story 2.6).** The ally is the one other living person in the game: a
survivor who stands at the town end of the bridge. About 2 seconds after one of the dead starts its
warning cry, the ally shouts which level it comes from ("Below!", "Above!" or "In the walls!"), and
those words are shown at the bottom of the view. Until you record the six lines
(`game/audio/watch/ally/RECORDING.md` says how), each line is a short soft tone, the same tone for
every line, as long as the line takes to say: the words on screen tell which line it is. In the
editor, open *Debug > Customize Run Instances*, put one of these in *Main Run Args*, and press
**F5**:

```
-- --show=ally_calls
```

Run A, on headphones. You stand mid-span facing the far pier. Six rounds of 30 s. Each round is a
whisper ahead of you (a little to the left), then 9 s later a shriek behind you. In round two a
sobbing also begins from far ahead, 19 s in, and goes on through round three: seven sobs over
40 s. They are one warning, so the ally calls it once, 2 s after the first sob, and not again
(five of the seven sobs are heard in round three, with no call). Each round begins with one
whisper, so the fourth whisper is round four
(1 min 30 s in). Stand still facing the far pier for the first three rounds. From the fourth
whisper on, try both: turn to face a cry as soon as you hear it, and keep your back to one. The
wind plays under it. About 3 minutes; then only the wind.

- **M1:** in the first three rounds, did a short tone and its words come about 2 seconds after each
  whisper, each shriek and the first sob began? (The later sobs are the same warning and get none.)
- **M2:** from the fourth whisper on, when you turned to face a cry within about 4 seconds, did the
  tone stay away?
- **M3:** from the fourth whisper on, when you kept your back to the shriek, did the tone still
  come?
- **M4:** facing the far pier, where did the tone seem to come from?
- **M5:** after turning to face the town, where did the tone seem to come from?

```
-- --show=caption
```

Run B, with the window filling the laptop's 1080p screen. No cry. Six lines of text come and go at
the bottom of the view, one every 5 seconds, each with its tone. The forearm is raised from the
start with no key held; Tab lowers it and raises it again. About 4 minutes. The wind plays, and since
story 2.8 the town's bell rings: once as the night starts, twice at 2:00, three times at 4:00 (when the
run is over).

- **M6:** looking down at the deck, is each line easy to read? (The small word `deck` under the
  aim dot is the debug aid's, not the ally's words.)
- **M7:** looking up into the dark, is each line easy to read?
- **M8:** does the raised forearm stay clear of the words?
- **M9:** the forearm now sits a little higher in the view than it did. Is that all right?

**M10:** run A once more on the laptop's speakers, with M1 to M5 asked again, in the same sitting
as the speaker listens still owed for stories 2.2 to 2.5 (DW-75).

Since story 2.7 it is dim in both and you carry the lantern. In `ally_calls` no sign shows where a cry
is (your choice of 2026-12-22); `caption` has no cry, so there is none to show.

What is built, so you know what you are listening to and looking at:

- **When a call comes.** In rounds (waves) 1 to 3 every warning is called 2 s after it starts. From
  wave 4 the ally is a safety net: 4 s after a warning starts, it is called only if you are not
  facing the place its cry comes from at that moment. Facing means within 45 degrees, measured
  flat, by turning only (looking up or down does not count); within 1.5 m of the place you count
  as facing it whichever way you look.
- **One line at a time.** A line that is due while another is being said, or while its words are
  still shown, waits. It starts 0.3 s after those words have gone. If it cannot start within 4 s of
  when it was due, it is dropped and never said.
- **The words** stay for as long as the line plays and at least 2 s, and say only what the voice
  says. They are the one thing the game draws over the night view. The debug aid's marks are there
  too until epic 4: the small aim dot, the word `deck` or `rail` under it when one is within
  reach, and a ring while a hold runs.
- **Where the voice comes from** (your choice of 2026-12-16): from where the ally stands, at the
  landing's edge at the town end, to the right as you face the far pier. It turns with your head like
  a cry, and it is equally loud wherever you stand on the bridge. Unlike a cry, it is not duller
  from behind. **Since story 2.8 the ally is drawn there**, a gray figure beside the tally board, and
  the voice comes from its head: 1.17 m from where it came before. From where you stand in the listening
  setups that is 1.8 to 3.6 degrees farther to the side, and 22 in `cry_distance`, which you hear from
  the landing.
- **How loud** (your choice of 2026-12-16): as loud as a cry heard near and straight ahead. A cry
  from 25 m away and behind is up to 17 dB quieter than the ally.
- **The ally is in every night** (your choice of 2026-12-16), the nine older listening setups too.
  So each warning in `cry_turn`, `cry_rooms`, `cry_distance`, the four `warning_*` setups,
  `four_warnings` and `ambience` now also has a tone from the town pier and its words on screen,
  2 s in. **The listens still owed on those setups will have that in them; your headphone listens
  of 2026-12-10 did not.** In `cry_turn` that is a tone 2 s into each 4.3 s whisper. In
  `four_warnings` each of the first three rounds has five tones, at 2.5, 4.8, 7.1, 9.4 and 11.7 s.
  Two of them fall among the five beginnings (which run from 0.5 to 6.5 s): the one at 2.5 s, and
  the one at 4.8 s, which starts in the same instant as the first rope. The other three come after
  the last beginning. Counted on a trace, fifteen sounds start in the first 12 s of such a round:
  the five beginnings, the five tones, three ropes (4.8, 9.3 and 10.8 s), the second shriek
  (5.7 s) and the second sob (11.1 s). Those setups run in waves of 2 minutes (`four_warnings`:
  50 s), so for their first three waves every warning is called, which covers the whole of each
  setup but `four_warnings`: in its fourth and fifth rounds, if you keep facing the far pier, the
  ally calls only the two warnings behind you (the shriek and the tune), 6.0 and 9.0 s into the
  round (traced). The seven that played no wind still play none.
- **The forearm sits 3 cm higher** in the view than it did (it reached into the words).
- A night can also run with cues set to Everywhere, in which the ally calls every warning all
  night (`cues_everywhere` does, story 2.7). The setting itself arrives with the settings screen
  (story 5.8); the rule is built.

Measured on renders and by tests, not heard and not read by a person:

- **`ally_calls`, traced** (60 frames a second, `--seed=1`, standing still): the ally calls at
  3.0 and 12.0 s (wave 1), 33.0, 42.0 and 51.0 s (wave 2), 63.0 and 72.0 s (wave 3), and then only
  for the shrieks behind: 104.0 s (and, by a test, 134.0 and 164.0 s). The whispers of waves 4 to
  6 are faced and get no call. Nothing is dropped.
- **The first tone, in each ear** (two renders, with and without the ally; their difference is the
  tone alone; made before story 2.8 moved the voice, and not made again). Facing the far pier, the
  ally was 18.5 m behind and 2 m to the right (now 17.75 and 2.9): the tone is at
  -21.6 dBFS (RMS) in the left ear and -20.7 in the right, 0.9 dB apart. From a copy in which you
  start turned a quarter turn, the town on your right: -43.5 in the left ear and -18.1 in the
  right. That says which ear is louder, not where the tone seems to come from: M4 and M5 are yours.
- **The caption on a 1080p frame** (1920 x 1080, the lesson's long line, the forearm up): the line
  is centred (on column 961), its text covers rows 917 to 957, and its black edge is 3.0 px wide
  on each side of a stroke. The forearm ends on row 873, 41 rows above the edge of the words.
  Nothing else is drawn over the view on that frame but the debug aid's aim dot. Whether it is
  easy to read is M6 and M7.
- The renders are made on a virtual display with a software renderer (Forward+ on llvmpipe), not a
  real graphics card.

Empty *Main Run Args* again afterwards.

**Closing the window** now takes a third of a second: the game stops every sound, waits 0.3 s
and then quits, so that the engine does not print its two leak lines when a window is closed
mid-cry (DW-63). Measured with a close request sent by a script, headless (0 of 20 runs printed
them); a real window's close button is still to be seen: close the window in the middle of a
whisper once and look for red lines in the editor's output.

**How a cry is mixed (for an agent).** The night's `CryAudio` node (`watch/sound/cry_audio.gd`)
plays each `CRY_STARTED` event: it sends that cry slot to the level's bus, puts one of the slot's
two players at the cry's place (`SpanGeometry.cry_place()`) and plays a clip of that level, never
the same clip twice running on a level. Every frame it asks `CryMix` (`watch/sound/cry_mix.gd`,
pure) for the mix from where the camera is and faces: nothing changed straight ahead; straight
behind, 10 dB less above 2 kHz (the slot's shelf) and 2 dB less overall (the player's volume);
half of each at the side. The clip's measured gain is added on the player, and so is the
distance loss (story 2.3; `CryMix.distance_db()`): 0.6 dB for each metre between the camera and
the cry along the span, up to 15 dB (`SoundConstants.DISTANCE_LOSS_DB_PER_METRE`,
`DISTANCE_LOSS_MAX_DB`). Only the world z counts, never height or sideways offset, and it is
counted to the cry's place along the span (`SpanGeometry.cry_along()`, which `CryAudio` notes
for each slot when its cry starts): for a nest that is its pier's end of the span, not the
pier's centre 2 m beyond it. It is never a bus volume, and the engine's own attenuation stays
off. The warning's other sounds use the same function (the rope, below). The engine only
pans, and it pans by the flat direction alone, which turns right round within a step at the point
straight over or under a cry: so within 2 m (flat) of that point `CryMix` fades the side (the
player's `panning_strength`) and the shadow together, in a straight line, to none at the point
itself (`SoundConstants.CRY_NEAR_FADE`; Sonlm, code review of story 2.2); the distance loss is not
part of that fade. Measured walking past
0.1 m beside the point under a shriek: 80 dB between the channels without the fade, 0.5 dB at
most with it. On `WARNING_ENDED` the slot's players stop.

**A whole warning (story 2.4, for an agent).** The sim emits every part of a warning on its tick
(`DeadRules.warning_sounds()`, step 6): a later cry is another `CRY_STARTED` in the warning's own
slot (a Diver's second shriek 222 ticks in; a nest's sobs 456, 872, 1249, 1586, 1884 and 2142
ticks in), and the straining rope is a `SOUNDED` event with no slot (258 ticks into a Grappler's
or the returner's warning). `CryAudio` chooses its clip by the event's sound, not by the level:
the returner's cry is `tune`, which plays a clip of `audio/watch/tune/` through the level below's
bus and is mixed as any cry (distance, rear shadow, near fade); a level's own cry plays a clip of
that level, as before. A slot has two players, so a second cry never cuts the first. A new node,
`SfxAudio` (`watch/sound/sfx_audio.gd`), plays each `SOUNDED`: one of its eight players, set up as
a cry player (the engine's own distance loss off), on the row's bus (`Bridge` for the rope), at
the warning's own place. Every frame its volume is the clip's gain plus `CryMix.distance_db()`,
counted along the span as a cry's is, and its panning narrows within 2 m of the point over it
(`CryMix.near_amount()`). It has no rear shadow, holds no slot, and `WARNING_ENDED` does not stop
it. With `--trace` the rope prints as `  4.800 SOUNDED           rope_strained s2 L`, and the
returner as `returner#2 s2 L`.

**How warnings wait (story 2.5, for an agent).** Every warning starts through one gate, step 5
of the tick (`WaveRules.tick()`, `watch/sim/wave_rules.gd`): a `StartState`'s warnings and the
timetable's alike. Each is a `WarningStart` with the tick it is due on. On each tick the gap
counts down (`sim.waves.gap_left`; 90 ticks after a start, `WaveConstants.WARNING_GAP_S`); the
warnings due on this tick join those held (`sim.waves.held`); the first held starts if the gap
is over and a cry slot is free; and each warning that came due and did not start emits
`WARNING_HELD`, once (who and where, no id: `  1.000 WARNING_HELD      diver s5`). So no two
warnings start within 1.5 s, never more than four sound, the first due starts first, and a held
warning is shifted whole. A slot freed on a warning's last tick can be taken on the tick after.
The fault `voice.no_slot` is gone: nothing can ask for a slot that is not there. A test that
needs two warnings sounding together gives the second a due tick 90 after the first.

The timetable is the `NightDef`'s: `wave_s`, `lull_from_s` and `timetable`, a list of
`TimetableEntry.grappler(wave, at_s, section, side)`, `.diver(wave, at_s, section)`,
`.nest(wave, at_s, pier)` and `.returner(wave, at_s, section, side)`. Wave *n*'s clock starts on
tick (*n* - 1) x the wave's length. The one night has 120 s and 75 s and no entries yet (story
5.2 writes the six waves); `four_warnings` has waves of 50 s. An entry due in a wave's lull, or
otherwise bad, is the fault `wave.bad_timetable` and is dropped (`WaveRules.timetable_problems()`
lists them, and a test walks every def the game can open). The lull only limits what may be
scheduled: a warning still waiting when it begins starts as soon as it can.

**The wind (story 2.5, for an agent).** Its row in the sound table is `wind` (`ambience/wind`, on
the `Ambience` bus; its cue is the fog's drift). `AmbienceAudio` (`watch/sound/ambience_audio.gd`),
which the night makes after `SfxAudio`, starts it on `NIGHT_STARTED`: one plain
`AudioStreamPlayer`, at the clip's measured gain, never started over, freed with the night. The
loop is the clip's import setting (`edit/loop_mode=2` in `placeholder_wind_1.wav.import`), not
code. **A sound with no place is played, and measured, on a plain player:** the same clip is
3.0 dB louder there than on a placed player straight ahead, so `SoundSetup.configure_unplaced_player()`
sets up both the game's and the tool's. The seven setups of `ShowSetups.NO_BED` get
`keep_silent()` from `DebugTools.prepare_night()`; DW-75 says what to change when that list is
emptied (CI's leave step among it). With `--trace` the `GAME_LEFT` line counts the wind:
`sounding=2` when a night leaves with the wind and one cry sounding.

**The ally (story 2.6, for an agent).** The rule is `AllyRules` (`watch/sim/ally_rules.gd`),
step 12 of the tick. Two marks on each warning's own countdown ask for its call: 120 ticks in, if
the cue mode is Everywhere or the warning started in waves 1 to 3 (`WaveRules.wave_of()`, asked
with the tick the warning **started** on); 240 ticks in, if no call was asked for it yet and
`LookRules.faces()` is false for the flat place of its cry. `NightDef.ally_calls` switches the
marks on (false on a bare def; `NightDefs.one_night()` sets it, so every night the game can open
has the ally; the lesson and the round of stories 2.9 and 2.10 will leave it false). A call that
is asked joins `sim.ally.queue` with 240 ticks to start in; the first queued line starts when the
ally is free, which is its caption's length (the line's ticks, at least 120) plus 18 ticks after
the line before began; a line still queued when its ticks run out is dropped. `AllyRules.say()` is
the one place a line starts. Events: `ALLY_CALLED` (the line as `id` and `sound`, and the
warning's facts, which the queued call carries itself since the dead may be gone) and
`ALLY_CALL_DROPPED`. A trace prints them as `ALLY_CALLED ally_below grappler#1 s2 L`, or the line
alone when it has no warning. A `StartState` can have the ally say any line on a tick
(`StartState.lines`, `AllyLineStart.at()`): a test's and a show-me setup's tool, as `caption`
uses it. The cue mode is `sim.cue_mode`, set by `NightCommand.set_option(NightTypes.Option.CUE_MODE, ...)`.
The lines are content: `watch/content/ally_lines.gd` (id, caption, ticks). The sim reads no file,
so a line's ticks are written there, and `test_ally_lines.gd` fails if one differs from its clip's
length by more than a tick. The voice is `SfxAudio`'s: on `ALLY_CALLED` it plays the line's first
clip on the `Ally` bus at `SpanGeometry.ally_place()`, with no distance loss
(`SoundConstants.NO_DISTANCE_LOSS_BUSES`), no rear shadow and no dead looked up. The caption is
`NightCaption` (`watch/night/caption.gd`), a consumer that shows what `AllyRules.caption()` gives
for the sim's state each tick and nothing from events; its style is `WatchTheme.CAPTION_STYLE`.
**A Label's `outline_size` of 8 draws the 3 px edge of `DESIGN.md`** (measured on 1080p frames
at the caption's size: sizes 2, 4, 6, 8, 10 and 12 drew edges of 0.6, 1.4, 2.2, 3.0, 3.9 and 5.7
screen px on each side of a stroke). That is a quarter of the size at 8 and near it, and not a
straight line: 12 drew a quarter more than a quarter gives. So another width, or another text
size, is measured on a frame, never worked out from the constant. The forearm's place is
`HandsView.PLACE` (y -0.10 since this story); `test_hands_view.gd` projects it and holds it 6 px
above the band of the largest caption size. The bot path is `NightBot.calls`, and
`tests/watch/ally_check.gd` (`AllyCheck`) checks the ally on every tick of every bot night with
its own arithmetic.

**Hearing them (the cry gallery).** In the editor, open *Debug > Customize Run Instances*, put
this in *Main Run Args*, and press **F5**:

```
-- --show=cry_gallery
```

A dark page opens showing `13 CRY CLIPS`. After 1.5 s of quiet it plays every cry clip in turn
from straight ahead, each at its measured loudness: the 5 shrieks (above), then the 4 sobs
(inside), then the 4 whispers (below), with 1.5 s of quiet before each, and then it starts over.
After a whisper the quiet is 4 s, because the cave's echo rings on: 1.5 s after a below clip it
is still 13 to 18 dB under the clip, and after 4 s 27 to 37 dB under it (measured, not heard).
One line names what is playing, for example `ABOVE 2 OF 5 · 320740_ADERUMORO_1 · GAIN −2.5 DB`.
A clip the loudness table has no number for reads `NO GAIN` there and plays unmeasured.
Each clip is heard through its own level's room sound: above thin and open, inside muffled and
boxed in, below a cave with a long echo. No key does anything; close the window to leave, and
empty *Main Run Args* again afterwards, or every F5 opens the gallery.

The compare page (`--show=cry_compare`, which played each clip as it was before story 2.1's
re-cut and then as it is now) was taken out on 2026-12-10, once Sonlm's two listens of story 2.1
were answered (DW-65). Since then nothing in the game's code reads the ear test's folder.

**Where things live.**

- `game/audio/watch/cries/<level>/<freesound id>_<author>_<n>.wav`: the 13 clips, 4.3 s each.
  `above/` holds shrieks, `inside/` sobs, `below/` whispers: one kind of cry per level, never
  mixed. `CREDITS.md` in `game/audio/watch/cries/` names every clip; a test fails if one is missing.
  **They are imported uncompressed** (16-bit; `compress/mode=0` in each clip's `.wav.import`),
  so the game plays the cut itself. Godot's own default for a `.wav` is Quite OK Audio, a lossy
  format, and a new clip's `.import` comes out with it (`compress/mode=2`): set it to 0 and
  import again, or a test fails. This is for the cry clips only; other sounds of the game
  choose when they arrive (DW-64).
- `game/audio/watch/cries/loudness.json`: one gain per clip.
- `game/audio/watch/tune/`, `bridge/`, `town/`, `ambience/` (story 2.4): the game's sounds that
  are not cries, each folder with its own `CREDITS.md`. A sound's clips are named
  `<what>_<n>.wav`, where `<folder>/<what>` is the sound's row in the sound-and-cue table
  (`tune/phrase`, `bridge/strain`); a stand-in is `placeholder_<what>_<n>.wav`. Today all four
  are stand-ins, written by `game/tools/make_watch_stand_ins.py`: `tune/placeholder_phrase_1.wav`
  (4.3 s), `bridge/placeholder_strain_1.wav` (1.7 s), `town/placeholder_bell_1.wav` (4.0 s) and
  `ambience/placeholder_wind_1.wav` (20 s). The wind is played since story 2.5 and the bell since
  story 2.8, which put it an octave up (349.2 Hz; Sonlm's choice, 2026-12-22). All four are imported
  uncompressed, as the cries are (Sonlm, 2026-12-03). A stand-in never sits beside a real clip in one
  folder. Each of the four folders holds a `loudness.json` of its own: one gain per clip, measured
  against the cries' loudness.
- `game/audio/watch/ally/` (story 2.6): the ally's six lines, one clip each, named by the line's
  whole id: `placeholder_ally_below_1.wav`, `placeholder_ally_above_1.wav`,
  `placeholder_ally_inside_1.wav`, `placeholder_lesson_open_1.wav`, `placeholder_lesson_yes_1.wav`
  and `placeholder_lesson_again_1.wav` (0.6, 0.6, 1.0, 3.0, 0.5 and 1.0 s). Today they are stand-in
  tones written by `make_watch_stand_ins.py`: one soft tone (440 Hz with its octave), the same for
  all six but for its length. They are imported uncompressed, as every other sound of the game is.
  The folder has its own `CREDITS.md` and `loudness.json`, and `RECORDING.md`, the sheet for
  Sonlm's recordings (not a resource: it is not imported or exported).
- `game/watch/sound/watch_bus_layout.tres`: the game's audio buses. `Above`, `Inside` and `Below`
  carry the room sound; `CrySlot1` to `CrySlot4` are the four cries that can sound at once (each
  with its own rear-shadow shelf, which a cry moves as the warden turns, and wound low-pass, at
  rest until epic 4); `FallSlot1` to `FallSlot3` and `Hum` are for later stories. `Master` holds
  one stereo effect (story 2.2): it will give the Mono sound and left/right swap settings of
  story 2.9, and changes nothing until then.
- `game/watch/content/sound_cues.gd`: the sound-and-cue table. Every sound the game can play is
  a row there, with its visual cue; a sound that is not a row is not played. **Values edited in the editor's Audio panel are
  overwritten at start**: every bus value is a constant in `game/watch/sound/sound_constants.gd`.
- `game/audio/cries/` and `default_bus_layout.tres` are the ear test's, and frozen. A test holds
  a checksum of every file in `game/audio/cries/`; the layout is kept by the ear test's own test,
  which compares it with the ear test's constants.
- `source_audio/cries/<level>/`: the uncut recordings (outside the Godot project).
- `source_audio/ally/`: where Sonlm's six recordings of the ally's lines go, as `<line id>.wav`
  (`README.md` there says so). Empty until they are recorded.

**A setup problem** (a level or a sound with no clip, a cry clip that is not imported, a clip
with no loudness entry, an entry with no clip, a stand-in beside a real clip in `tune/` or
`bridge/`, a bus that is missing or out of order) is listed on the start page with a code starting
`sound.`; the game still starts. A folder that holds only stand-ins is no problem. The start page
sees less of the other sounds' folders than of the cries' (code review of story 2.4; DW-69): only
the folders a row of the sound table names (all of them since story 2.8, which gave the bell its row),
and only imported files. What holds the four stand-ins' folders is a test that reads them from the
disk with each `.wav` written out (`test_project_setup.gd`), and the stand-in script's refusal to
write beside a real clip.

**The tools (for an agent; Sonlm never needs them).** After a clip, a slot or level effect, or a
sound setting changes, the table is measured again, and CI checks it:

```
uv run game/tools/cut_cries.py                 # cut source_audio/cries/ into the game's clips
uv run game/tools/cut_cries.py --self-test     # check its WAV reader; touches no clip
uv run game/tools/make_watch_stand_ins.py      # write the ten stand-in sounds and their CREDITS.md
uv run game/tools/make_watch_stand_ins.py --check   # are the files on disk what it makes? writes nothing
uv run game/tools/trim_ally_lines.py --check   # trim and level the ally's six recordings in memory; writes nothing
godot --headless --path game --import
godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write
godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --verify
godot --headless --path game -s res://tools/measure_watch_stereo.gd                # swap and mono
```

The game's offline tool in `game/tools/`, `cut_cries.py`, is Python and runs through `uv`, which
brings numpy from the script's header; numpy is not a system package on the build machine, and
nothing else needs installing. (A later Python tool gets the same header. The ear test's
`make_placeholder_cries.py` needs only Python itself.) The loudness tool's switches go after
`--`; typed before it, the tool stops and says so. `measure_watch_loudness.gd` plays each clip straight ahead through a cry slot and its
own level's bus, records the output and measures it (ITU-R BS.1770, LUFS). `--write` saves the gain
that brings each clip to the mean of all; `--verify` plays each at its gain and fails when the
loudest and the quietest are more than 1 LU apart. It takes about 8 s per clip, because each is
really played. Loudness is never balanced with a bus volume.

Since story 2.4 the same tool measures the sounds that are not cries, played as the game plays
them: the tune through a cry slot into `Below`, the rope straight through `Bridge`. The rope is
measured first and the tune last, because a clip measured straight after a below clip has the
cave's echo in its window. `--write` also saves `tune/loudness.json` and `bridge/loudness.json`:
the gain that brings each clip to the cries' target plus its sound's
`SoundConstants.SOUND_LEVEL_LU` (0 for both: as loud as a cry). The cries' own table is not moved
by them: on 2026-12-07 a fresh `--write` gave `cries/loudness.json` byte for byte as it was.
`--verify` prints one more line, the spread of the cries together with the other sounds, and
fails when that is over 1 LU too. Measured on 2026-12-07: the rope reads -18.52 LUFS and the tune
-7.58 LUFS at 0 dB, alone and in the full run alike (gains -0.8 and -11.8 dB); at their gains
the 13 cries are 0.11 LU apart, and 0.12 LU with the two.

Since story 2.5 it measures the wind too, and differently, because the wind has no place and
never ends: on a second, plain player (as the game plays it), for one 20 s loop and 3 s more.
Its loudness is read over the first loop exactly; its loudest 3 s by sliding a 3 s window over
it a second at a time, across the loop's seam. `--write` also saves `ambience/loudness.json`: the
gain that puts the wind 26 LU under the cries' target (`SOUND_LEVEL_LU`). `--verify` prints the
wind's loudest 3 s under its line, and one more line at the end, and fails when the wind's
loudest 3 s are less than 23 LU under the quietest cry:

```
Ambience: the loudest 3 s of placeholder_wind_1.wav are 24.12 LU under the quietest cry (at least 23.0): OK
```

Measured on 2026-12-10: the wind reads -16.14 LUFS at 0 dB over its loop, alone and in the full
run alike, and its loudest 3 s are 1.78 LU over that; its gain is -29.2 dB. The three older
tables came out byte for byte. At their gains the cries and the three other sounds are 0.12 LU
apart. A run takes about 2 min 45 s for the 16 clips.

Since the code review of story 2.5 (2026-12-11): "the quietest cry" in that line counts the tune
too, the voice of the one who keeps coming back, which holds a cry's place (with the stand-ins
the line still reads 24.12: the tune is not the quietest). The tool stops when a looped clip's
loop is not a forward one over the whole clip, because it reads the first 20 s of its recording
as one loop. And `ambience/loudness.json` now says how the wind was measured: with no place, on
a plain player, not "straight ahead". Still as built: the 3 s window moves a second at a time.
Moved a tenth of a second at a time it finds the wind's loudest 3 s 0.08 LU louder (24.04 LU
under the quietest cry), and the run takes 58 s longer; that waits for the real wind (DW-69).

`make_watch_stand_ins.py` (story 2.4) synthesises the four stand-ins from one fixed seed (two
runs write the same bytes; its header pins the numpy version, and each clip has a number of its
own in the script's list, so taking one clip out changes no other), with a `CREDITS.md` for each folder. It refuses to write when one of
its folders holds a `.wav` that is not a stand-in, and never touches the cry folders. A clip
written again keeps its `.import`. After it: import, check each new clip's `.import` says
`compress/mode=0` (a new one is written with Godot's lossy default: set it and import again),
then `--write` and `--verify`.

Since story 2.6 the loudness tool also measures the ally's six lines, with no new code: a sound
on the `Ally` bus is measured on the placed player straight ahead through its own bus, as the rope
is, before any cry. `--write` also saves `ally/loudness.json`: the gain that brings each line to
the cries' target (`SOUND_LEVEL_LU` 0: as loud as a near cry). Measured on 2026-12-16: the tones
read -19.2 ("Below!"), -19.2 ("Above!"), -18.9 ("In the walls!"), -18.7 (the lesson's opening
line), -19.5 ("Yes.") and -18.9 LUFS ("Listen again.") at 0 dB, so their gains are -0.1, -0.1,
-0.5, -0.7, +0.1 and -0.5 dB. (All six tones have the same level in their samples; a short clip
reads quieter than a long one, because the meter counts in blocks of 400 ms.) The four older
tables came out byte for byte. At their gains the cries and the nine other sounds are 0.12 LU
apart. A run now takes about 3 min 15 s for the 22 clips.

Since story 2.8 it measures the town bell too: one stroke, straight through `Town` on the placed
player, as the game plays it. `--write` also saves `town/loudness.json`: the gain that puts one stroke
28.5 LU under the cries' target (`SOUND_LEVEL_LU`, the level Sonlm heard). But the floor of 23 LU is
judged on a **toll**: a stroke rings for 4 s and the next comes 1.5 s later, so a toll is louder than
one stroke. The tool lays the stroke's own recording over itself, as many times as the one night has
tolled waves, 1.5 s apart (`toll_frames()`), and finds the loudest 3 s of that as it does the wind's.
It prints them under the bell's line, and `--verify` prints one more line at the end and fails when
they are less than 23 LU under the quietest cry:

```
  town/placeholder_bell_1.wav                  town_bell  -47.85 LUFS  (gain -27.5 dB)
                                               a toll of 6 strokes, its loudest 3 s:  -43.08 LUFS (+4.77 LU against one stroke)
The toll: the loudest 3 s of 6 strokes of placeholder_bell_1.wav are 23.64 LU under the quietest cry (at least 23.0): OK
```

Measured on 2026-12-22: one stroke reads -20.35 LUFS at 0 dB and a toll's loudest 3 s -15.58, 4.77 LU
over it, so the bell's gain is -27.5 dB. The five older tables came out byte for byte. At their gains
the cries are 0.11 LU apart, and 0.12 LU with the ten other sounds; the wind's line reads 24.12 as
before. A run takes about 3 min 30 s for the 23 clips.

**Each line judges one sound by itself.** Every night that tolls has the wind under the bell, and the two
together, each at its loudest, are 20.9 LU under the quietest cry (worked out from 24.12 and 23.64), not 23.
That is 3.9 dB under the quietest a cry can be, where the rule asks 6 of each sound. Open: DW-85, story 5.2.

**A sound that is meant to lie far under the cries, and that ends, is read with its gain taken off
again** (`is_far_down()`, `lufs_at_gain()`; today the bell alone). The meter leaves out every block under
-70 LUFS, a gate made for silence. The bell is played 27.5 dB down, and there the end of a stroke's own
ring falls under that gate: read as it was played, a stroke came out 2.3 LU louder than the reading at
0 dB that its gain was made from, and `--verify` failed a bell that was right.

`make_watch_stand_ins.py` also writes the six tones of the ally's lines since story 2.6 (ten
stand-ins in all), each as long as its line's ticks in `watch/content/ally_lines.gd`. They differ
only in length: a tone that was higher for "Above!" would be a cue for level that no document has.
Their rows in `ally/CREDITS.md` say they are stand-ins until Sonlm's recordings replace them.

**When the ally's recordings arrive (for an agent, in a later session).** Sonlm puts six WAV files
into `source_audio/ally/` in the laptop's clone, named `<line id>.wav`, and pushes them. All six
at once: a folder that holds a tone beside a real clip is a setup problem, and CI fails on it. Then:

0. `uv run game/tools/trim_ally_lines.py --self-test`: every line must say `ok` (the tool tried on
   made-up recordings, in a temporary folder; code review of story 2.6).
1. `uv run game/tools/trim_ally_lines.py --check`, and read what it prints: each line's length
   before and after, and its level. A line that comes out far shorter or longer than it was said
   was trimmed wrongly (a noisy room): look at that recording before going on. Under a line's row
   the tool may print a `NOTICE`. It still writes the clip, and what to do is this:
   - **"the recording is clipped"**: ask Sonlm for a re-take of that line, a step further from the
     microphone (the other five stay; all six go through the tool again together).
   - **"almost nothing was trimmed"**: the room's noise is close to the voice, or no quiet was left
     around the line. If the clip is more than about 0.3 s longer than the line takes to say, ask
     for a re-take in a quieter room; otherwise go on.
   - **"its peaks are held under -1 dBFS"**: a pop or a hard consonant. Go on: the loudness table of
     step 6 evens the six out. Say it to Sonlm with the listen of step 8.
2. `uv run game/tools/trim_ally_lines.py`. It writes `game/audio/watch/ally/<line id>_1.wav` (mono,
   16-bit, 44.1 kHz, the quiet trimmed to 20 ms each side, each at -18 dBFS RMS over its sounding
   part), removes the six `placeholder_*` tones and their `.import` files, and rewrites
   `ally/CREDITS.md` ("recorded by Sonlm", a stand-in voice until epic 6, DW-9).
3. Take the six ally rows out of `STAND_INS` in `make_watch_stand_ins.py` (and its `tone_of()`, the
   tone's constants and the `ally` entry of `REPLACED_BY`, which nothing then uses); run it with
   `--check`: the four older clips must still be the same bytes.
4. `godot --headless --path game --import`; set the six new `.import` files to `compress/mode=0`;
   import again.
5. Write the ticks the tool printed into `watch/content/ally_lines.gd` (and into the tests that
   write them out: `test_ally_lines.gd`'s table, the caption and spacing ticks in `test_ally.gd`,
   `test_show_setups.gd`'s caption setup, `AllyCheck.BUSY_TICKS`, the bot path's ticks in
   `test_bot_nights.gd`). A line longer than 2 s changes how long its caption stays, and so when
   the next line can start.
6. `measure_watch_loudness.gd -- --write`, then `-- --verify`.
7. Change the tests that write the stand-ins out: `test_project_setup.gd` (the six `placeholder_`
   names; the ally folder's rows are no longer stand-ins), `test_watch_sound_library.gd` (the real
   folder's names and the gains, which will no longer be within 1 dB of 0), `fake_sounds.gd` may
   stay as it is (its names are fakes). Run every test.
8. Ask Sonlm to hear the six lines once in `--show=caption`: are the words the caption's, and are
   the six about equally loud? That is a listen, never a measurement.

`trim_ally_lines.py` has been tried on made-up recordings only, which its `--self-test` builds
again each time (tones with quiet around them, one stereo at 48 kHz, a click louder than the voice
in the leading quiet, a pop inside the line, a clipped one, a noisy room, the refusals, a write
that fails half way); no real voice has been through it. It takes a line to run from the first to
the last stretch of 30 ms or more that is within 35 dB of the loudest level the recording holds
for 30 ms on end: a soft last consonant in a noisy room is where that could go wrong. It is not a
CI step: CI runs no Python tool.

`measure_watch_stereo.gd` (story 2.2) measures the stereo effect on `Master`: it plays a sound
that is hard left, and one that is hard right, in each of the three modes (normal, swapped,
mono) and reads the two output channels. Normal and swapped must have 20 dB or more between
the channels, the right way round for each; mono at most 0.5 dB. It takes no switch, runs for
about 33 s, prints one line per case and ends with `stereo: ok`. It measures; what mono and the
swap sound like is for Sonlm's ear when the settings arrive (story 2.9).

## Running the ear test

The ear test is no longer the main scene:

```
godot --path game res://scenes/ear_test.tscn
```

Or open `scenes/ear_test.tscn` in the editor and press **F6**. Its two export presets (`Linux`,
`Windows`, feature `eartest`) still build the ear test, which opens the ear test and writes to
its old folder (`app_userdata/Ear Test`).

## Tests

```
godot --headless --path game -s res://tests/run_tests.gd
```

The runner finds every `tests/**/test_*.gd` and every `_test_*` function in it by itself; each
file extends `TestCase` (`tests/test_case.gd`). It prints one line per file and a total line,
and fails on any failed check or any error or warning a test did not ask for. A test must run
to its end in one go: one that uses `await`, or stops on a script error inside an expect
window, fails. A file with `_test_` functions that is not named `test_*.gd` fails the run too.
Since story 2.5 the runner waits 0.3 s before it quits: a test that opens a night really starts
the wind, and the engine logs a leak when a run quits straight after a sound was stopped. What
the engine logs during that wait fails the run, and `tools/ci.sh` fails its test step on an
error or warning line printed after the totals line (code review of story 2.5).
The ear test's tests are in `tests/ear_test/test_ear_test.gd` (120 passed, 23 expected).

## CI

- `tools/ci.sh`: import, the purity check on `watch/sim/` (banned names, and any base type but
  `RefCounted` or a class of that folder; with a self-check of the greps), the check for any
  kind of `print` on `watch/` outside `watch/debug/`, the tests, the loudness check of the game's
  cries and, since story 2.4, of the tune and the rope, and since story 2.5 of the wind and its
  floor, since story 2.6 of the ally's six lines, and since story 2.8 of the town bell and its toll's
  floor (`measure_watch_loudness.gd -- --verify`: about 210 s for 23 clips, it prints the cries' spread in LU), the
  stereo check (`measure_watch_stereo.gd`: about 33 s, swap and mono), and 120-frame smoke runs
  of the game, the ear test, the game with each `--start` value (with `--seed=1`), the game with
  each show-me setup that `--show=list` prints (28 of them: the cry gallery, the three cry nights,
  the four warning nights, `four_warnings`, `ambience`, `ally_calls`, `caption`, the three cue nights
  `toll` and `loop` among them), and one traced night (`--trace`), whose first line must name the seed. Last, one night
  that leaves while a cry sounds (the engine's `--fixed-fps 60`, so that a frame is a tick, then
  `-- --frames=90 --show=cry_turn --trace --seed=1`): its output must hold the `CRY_STARTED` line
  and a `GAME_LEFT` line with at least one player sounding (`cry_turn` plays no wind, so that
  player is the cry's; when it gets the wind, the step must ask for two: DW-75; the ally's first
  call in `cry_turn` comes on tick 150, after the step's 90 frames). The two sound checks run under a
  timeout, as the smoke runs do. A smoke run and the two sound checks fail on any ERROR or WARNING line;
  the import and the exports fail on any ERROR line.
- A smoke run of the game ends with the launch switch `--frames=120`: the game leaves by itself
  (it stops every sound, waits 0.3 s, quits), under a 120 s timeout, so a way out that is broken
  fails the step by hanging. The engine's own `--quit-after` gives the game no say and logs a
  leak when a sound is playing, so it is kept only for the ear test and the show list. **A run of
  the game that may play sound ends with `-- --frames=<n>`, never with `--quit-after`.**
- `tools/ci.sh --export`: the same, then the ear test's Windows and Linux builds into `builds/`,
  and one headless start of the Linux build to confirm it opens the ear test and writes to
  `app_userdata/Ear Test`, not to the game's folder. That start uses a scratch data folder, so
  your real user folders are not touched. Only the Linux build is started; the Windows build
  is built and not run.
- The whole run took 18 min 44 s on the tree story 2.5 was built on (12 min 1 s before it; the bot's
  crowded nights, the crowded timetables of `test_waves.gd` and the wind's 35 s in the loudness
  check were the difference). Since that story's code review the bot's crowded night runs on one
  seed for each span, not twenty (no seed changes it); the time measured since, and what story 2.6
  added to it, is in `_bmad-output/project-context.md`, under CI. An agent runs it, and any commit that touches
  `game/`, in the background.
- Any other argument stops `tools/ci.sh` at once with an error.
- The pre-commit hook runs `tools/ci.sh` for commits that touch `game/` or `tools/ci.sh`. Enable it once per clone:
  `git config core.hooksPath .githooks`. Never commit with `--no-verify`.

## Launch switches

Switches go after `--`, for example `godot --path game -- --seed=3`. A switch that is unknown,
given twice, has a bad value, or is typed before `--` is a setup problem: it is reported once
as a warning and listed on the start page, and the game starts anyway. Of a switch given more
than once, the first good value stands.

| Switch | What it does |
|---|---|
| `--seed=N` | The seed for the night's randomness, a whole number. Without it a night gets a fresh random seed, which `NIGHT_STARTED` carries and `--trace` prints, so the night can be run again with `--seed=N` |
| `--start=<value>` | Start on that screen instead of the title. Today the values are `night` and `planning` (the overhead read-out; `--seed` is accepted with it and not used); `lesson` and `round` (epic 2) follow |
| `--trace` | Debug. Print every night event as one line: time, kind, who, where (`  0.000 NIGHT_STARTED     one_night seed=7`, `  4.000 RAIL_STRIPPED     warden s5 L`); a refusal ends with its reason. No value |
| `--frames=N` | Leave after N drawn frames, a whole number of 1 or more: the game stops every sound, waits 0.3 s and quits. For smoke runs and renders; it works in every build. Without it the game runs until the window is closed |
| `--show=<name>` | Debug. Open a show-me setup: the exact situation of a manual check. Each setup opens one of three kinds of screen: the night (the cry nights among them: `cry_turn` and `cry_rooms` of story 2.2, `cry_distance` of story 2.3, the four `warning_*` of story 2.4, `four_warnings` and `ambience` of story 2.5, `ally_calls` and `caption` of story 2.6, `lantern_cues`, `gate_cues` and `cues_everywhere` of story 2.7, `toll` of story 2.8), planning (`readout`), or the cry gallery (`cry_gallery`; a debug page that is not a night; `--seed` is accepted with it and not used). `--show=list` lists them and quits (with exit code 1 when the launch had a setup problem). Wins over `--start` (a setup problem says so); an unknown name is a setup problem and the title opens |

The debug switches (`--trace`, `--show`) work when run from source and in playtest builds only;
anywhere else they are a setup problem (`launch.no_debug`).

## Where the game writes

The game's user folder is pinned to `mourning_watch` (it does not follow the working title):

- Linux: `~/.local/share/mourning_watch/`
- Windows: `%APPDATA%\mourning_watch\`

Run from source, the ear test uses this folder too. Its exported builds keep
`~/.local/share/godot/app_userdata/Ear Test/` (Windows `%APPDATA%\Godot\app_userdata\Ear Test\`).

The playtest log and night recordings arrive in epic 2; nothing writes them yet.
