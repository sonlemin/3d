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
godot --path game -- --show=list                  # list the show-me setups, then quit
godot --path game -- --start=night --trace        # print every event of the night
```

`--start=night` opens the one-night span as gray boxes, and you stand on the landing at the
town end, facing the far pier: six sections of 5 m, each with its eight planks, two side beams,
posts and two rail ropes, the far pier beyond and the town pier under you.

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
about the check changes while you stand still.)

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
under the other two.)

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

With `--trace`, a warning prints lines like these:

```
  0.000 NIGHT_STARTED     cry_rooms seed=1
  0.500 WARNING_STARTED   grappler#1 s1 L
  0.500 CRY_STARTED       grappler#1 slot1
  6.500 WARNING_ENDED     grappler#1 s1 L
  9.000 WARNING_STARTED   diver#2 s1
  9.000 CRY_STARTED       diver#2 slot1
 16.000 WARNING_STARTED   nest#3 far pier
 16.000 CRY_STARTED       nest#3 slot2
        GAME_LEFT         sounding=2
```

(What `godot --headless --path game --fixed-fps 60 -- --frames=970 --show=cry_rooms --trace --seed=1`
printed: the first 16 s of `cry_rooms`. The last line is printed when the game leaves, by
`--frames` or a closed window: how many sound players were sounding at that moment. Two here,
because that run draws its frames faster than the clock and the shriek's clip had not ended;
played at the clock's pace only the sob would be sounding then.)

In these three nights nothing arrives when a warning ends, and each warning has only its first
cry (the rope, the second shriek and the later sobs are story 2.4's). You can walk and use the
hands as in any night, and a cry gets louder as you walk toward it along the span and quieter as
you walk away (story 2.3), in these three nights as in any other.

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
off. The warning's other sounds will use the same function (the rope, story 2.4). The engine only
pans, and it pans by the flat direction alone, which turns right round within a step at the point
straight over or under a cry: so within 2 m (flat) of that point `CryMix` fades the side (the
player's `panning_strength`) and the shadow together, in a straight line, to none at the point
itself (`SoundConstants.CRY_NEAR_FADE`; Sonlm, code review of story 2.2); the distance loss is not
part of that fade. Measured walking past
0.1 m beside the point under a shriek: 80 dB between the channels without the fade, 0.5 dB at
most with it. On `WARNING_ENDED` the slot's players stop.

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

**Hearing each clip before and after the re-cut (the compare page).** The same steps with this
in *Main Run Args*:

```
-- --show=cry_compare
```

The page shows `13 CRY CLIPS BEFORE · 13 AFTER`, then plays every clip twice: first as it was
before story 2.1's re-cut, then as it is now, in the same order and with the same quiets as
the gallery. The line starts with which one is playing, for example
`BEFORE · ABOVE 2 OF 5 · 320740_ADERUMORO_1 · GAIN −2.5 DB` and then
`AFTER · ABOVE 2 OF 5 · 320740_ADERUMORO_1 · GAIN −2.5 DB`. "Before" is what the game played at
commit `39d5ff8`: the cut made from Freesound's preview files, held in Godot's lossy default
format, at the gain measured for it then. "After" is the cut from the original recordings,
held uncompressed, at its own measured gain. One round is about 3 minutes.

The "before" clips are the ear test's own 13 (`game/audio/cries/`), which are the same files
byte for byte; their gains are in `game/watch/debug/show/cries_before_loudness.json`. This page
is the one place the game's code reads the ear test's folder. It is there for Sonlm's two
listens of story 2.1 and is taken out once they are answered (DW-65).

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

**A setup problem** (a level with no clip, a clip that is not imported or has no loudness entry,
an entry with no clip, a bus that is missing or out of order) is listed on the start page with a
code starting `sound.`; the game still starts.

**The tools (for an agent; Sonlm never needs them).** After a clip, a slot or level effect, or a
sound setting changes, the table is measured again, and CI checks it:

```
uv run game/tools/cut_cries.py                 # cut source_audio/cries/ into the game's clips
uv run game/tools/cut_cries.py --self-test     # check its WAV reader; touches no clip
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
The ear test's tests are in `tests/ear_test/test_ear_test.gd` (120 passed, 23 expected).

## CI

- `tools/ci.sh`: import, the purity check on `watch/sim/` (banned names, and any base type but
  `RefCounted` or a class of that folder; with a self-check of the greps), the check for any
  kind of `print` on `watch/` outside `watch/debug/`, the tests, the loudness check of the game's
  cries (`measure_watch_loudness.gd -- --verify`: about 100 s, it prints the spread in LU), the
  stereo check (`measure_watch_stereo.gd`: about 33 s, swap and mono), and 120-frame smoke runs
  of the game, the ear test, the game with each `--start` value (with `--seed=1`), the game with
  each show-me setup that `--show=list` prints (the cry gallery and the three cry nights among
  them), and one traced night (`--trace`), whose first line must name the seed. Last, one night
  that leaves while a cry sounds (the engine's `--fixed-fps 60`, so that a frame is a tick, then
  `-- --frames=90 --show=cry_turn --trace --seed=1`): its output must hold the `CRY_STARTED` line
  and a `GAME_LEFT` line with at least one player sounding. The two sound checks run under a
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
| `--show=<name>` | Debug. Open a show-me setup: the exact situation of a manual check. Each setup opens one of three kinds of screen: the night (the cry nights among them: `cry_turn` and `cry_rooms` of story 2.2, `cry_distance` of story 2.3), planning (`readout`), or the cry gallery (`cry_gallery`, and `cry_compare` with each clip from before the re-cut ahead of it; a debug page that is not a night; `--seed` is accepted with it and not used). `--show=list` lists them and quits (with exit code 1 when the launch had a setup problem). Wins over `--start` (a setup problem says so); an unknown name is a setup problem and the title opens |

The debug switches (`--trace`, `--show`) work when run from source and in playtest builds only;
anywhere else they are a setup problem (`launch.no_debug`).

## Where the game writes

The game's user folder is pinned to `mourning_watch` (it does not follow the working title):

- Linux: `~/.local/share/mourning_watch/`
- Windows: `%APPDATA%\mourning_watch\`

Run from source, the ear test uses this folder too. Its exported builds keep
`~/.local/share/godot/app_userdata/Ear Test/` (Windows `%APPDATA%\Godot\app_userdata\Ear Test\`).

The playtest log and night recordings arrive in epic 2; nothing writes them yet.
