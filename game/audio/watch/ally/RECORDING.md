# Recording the ally's six lines

The ally is the one other living person in the game: a survivor who stands at the town end of the
bridge and shouts where a cry is coming from. Until these six lines are recorded, the game plays a
short soft tone in place of each one, and shows the words at the bottom of the view.

Your recordings are stand-ins too: they are good enough to test with, and a final voice is decided
after the playtests (epic 6).

## The six lines

Record each line into its own file. Name each file exactly as shown.

| File name | Say |
|---|---|
| `ally_below.wav` | Below! |
| `ally_above.wav` | Above! |
| `ally_inside.wav` | In the walls! |
| `lesson_open.wav` | Listen. When one calls, turn to it. |
| `lesson_yes.wav` | Yes. |
| `lesson_again.wav` | Listen again. |

## How to say them

- The first three are shouted across a bridge at night, to someone who is in danger. Call them out.
  Do not whisper them and do not act them.
- The last three are said to someone standing beside you: firm and calm.
- Say exactly the words in the table. The game shows those same words on screen while the line plays.

## How to record

1. Use any recorder that saves WAV files (the laptop's own microphone is fine).
2. Record all six in one sitting, in the same room, at the same distance from the microphone.
   Choose a quiet room: a fan or a street behind the voice cannot be taken out afterwards.
   For the three shouted lines, stand a step or two back from the microphone, so the loudest
   moment is not cut off.
3. Leave about half a second of quiet before you speak and after you finish.
4. Save one WAV file per line. Any sample rate is fine, mono or stereo.
5. If a line goes wrong, record it again and keep only the good one.

You do not need to cut the quiet off or make the six equally loud. That is done for you.

## How to hand them over

1. Put the six files into the folder `source_audio/ally/` in your copy of the project on the laptop.
2. Commit and push them as you usually do.
3. Tell Claude that the six recordings are in.

All six are needed together. The game cannot run with some lines recorded and some still tones.

**The repository is public.** Once you push the files, anyone can download your recordings.
You chose this on 2026-12-16. If you change your mind, do not push them, and say so.

## What happens next

Claude trims the quiet from each recording, makes the six equally loud, puts them into the game in
place of the tones, and measures them again. Then you are asked to listen to the six lines once in
the game and say whether the words match the text and whether the six sound about equally loud.
