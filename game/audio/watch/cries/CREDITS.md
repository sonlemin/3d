# Cry credits (The Mourning Watch)

Every clip under `audio/watch/cries/<level>/` is named here. A test fails if one is not
(`tests/watch/test_project_setup.gd`). These are the game's own clips: the ear test's, under
`audio/cries/`, are separate and frozen.

No AI-generated audio, no synthesis and no text-to-speech: every clip is a human recording.
All are CC0 1.0, from Freesound. CC0 allows commercial use and needs no attribution; the authors
are credited anyway. The license was checked on each sound's Freesound page on 2026-11-28.

One kind of cry per level: shrieks above, sobs inside, whispers below.

**Until the re-cut (story 2.1, DW-11), these 13 clips are copies of the ear test's clips, which
were cut from Freesound's lossy previews (hq Ogg Vorbis), not from the original recordings.**

| Clip | Sound | Author | Source | License |
|---|---|---|---|---|
| `above/319258_the-sound-side_1.wav` | woman screaming of fear | The_Sound_Side | [freesound.org/s/319258](https://freesound.org/people/The_Sound_Side/sounds/319258/) | CC0 1.0 |
| `above/320740_aderumoro_1.wav` | Horror shrieks woman | AderuMoro | [freesound.org/s/320740](https://freesound.org/people/AderuMoro/sounds/320740/) | CC0 1.0 |
| `above/384213_vidrik_1.wav` | Woman scream | Vidrik | [freesound.org/s/384213](https://freesound.org/people/Vidrik/sounds/384213/) | CC0 1.0 |
| `above/384213_vidrik_2.wav` | Woman scream | Vidrik | [freesound.org/s/384213](https://freesound.org/people/Vidrik/sounds/384213/) | CC0 1.0 |
| `above/520285_hisoul_1.wav` | Zisa, Cry, Scream, Sad, Weep, Hysteric_7 | hisoul | [freesound.org/s/520285](https://freesound.org/people/hisoul/sounds/520285/) | CC0 1.0 |
| `inside/172738_alucardsbride_1.wav` | crying woman | AlucardsBride | [freesound.org/s/172738](https://freesound.org/people/AlucardsBride/sounds/172738/) | CC0 1.0 |
| `inside/172738_alucardsbride_2.wav` | crying woman | AlucardsBride | [freesound.org/s/172738](https://freesound.org/people/AlucardsBride/sounds/172738/) | CC0 1.0 |
| `inside/218184_mvvoiceacting_1.wav` | Girl Crying | mvVoiceActing | [freesound.org/s/218184](https://freesound.org/people/mvVoiceActing/sounds/218184/) | CC0 1.0 |
| `inside/849642_iamthecomet_1.wav` | sobbing | iamthecomet | [freesound.org/s/849642](https://freesound.org/people/iamthecomet/sounds/849642/) | CC0 1.0 |
| `below/193812_geoneo0_1.wav` | Four_Voices_Whispering_6 | geoneo0 | [freesound.org/s/193812](https://freesound.org/people/geoneo0/sounds/193812/) | CC0 1.0 |
| `below/271633_carmsie_1.wav` | Do you want to know a secret | carmsie | [freesound.org/s/271633](https://freesound.org/people/carmsie/sounds/271633/) | CC0 1.0 |
| `below/790475_greasyplastic_1.wav` | Female Whisper: You better run | GreasyPlastic | [freesound.org/s/790475](https://freesound.org/people/GreasyPlastic/sounds/790475/) | CC0 1.0 |
| `below/832739_evamusik_1.wav` | LongWhisper | EvaMusik | [freesound.org/s/832739](https://freesound.org/people/EvaMusik/sounds/832739/) | CC0 1.0 |

## How a clip is cut

`game/tools/cut_cries.py` (run through `uv`; see `game/WATCH.md`, "Sound: the cries") reads each
recording in `source_audio/cries/<level>/` and, for each:

1. mixes it to mono and resamples it to 44.1 kHz;
2. removes rumble below 80 Hz;
3. cuts out the densest 4.3 s of voice (two such stretches from `384213` and `172738`, one from
   each other recording; the counts are pinned in `source_audio/cries/cuts.json`);
4. removes any DC offset and normalizes to -18 dBFS RMS over the voiced part, with peaks kept
   under -1 dBFS;
5. fades in over 10 ms and out over 60 ms;
6. saves a 16-bit, 44.1 kHz, mono WAV named `<freesound id>_<author>_<n>.wav`.

`790475` ("You better run"): only the first, unprocessed take is used (0 to 14 s); the repeat has
a phone EQ and room reverb. Set in `source_audio/cries/cuts.json`.

Every clip is 4.3 s (258 ticks), which the warnings' timing assumes; a test reads each length.

## Loudness

`loudness.json` beside this file holds one gain per clip, measured through the game's own buses by
`game/tools/measure_watch_loudness.gd`, so that every cry is equally loud at equal distance. After
any clip changes, measure again (`-- --write`, then `-- --verify`).
