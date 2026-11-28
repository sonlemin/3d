# Source recordings for the cries

The uncut recordings behind the game's cry clips in `game/audio/watch/cries/<level>/`. They stay
outside `game/` so Godot doesn't import them. Each folder holds one kind of cry: `above/` shrieks,
`inside/` sobs, `below/` whispers. The game plays one kind per level and never mixes them.

All 11 are **CC0 1.0** human recordings from Freesound (license checked on each sound's page on
2026-11-19 and again on 2026-11-28; no AI, synthesis or text-to-speech). `sources.json` lists each
one's title, author, page and file.

**These are the original downloads**, each under the name Freesound gave it
(`<id>__<user>__<title>.wav`), uploaded on 2026-11-28. `sources.json` gives each one's format. The
game's 13 clips were cut from them on 2026-11-29 (story 2.1, DW-11). Freesound's lossy previews
(`.preview.ogg`), which the ear test's clips were cut from, were removed then: a folder with two
sources of one Freesound ID does not say which to cut, and `cut_cries.py` refuses it.

**The ear test's clips are frozen.** `game/audio/cries/` holds them as cut from the previews on
2026-11-19 (the previews are in the repository's history, before the re-cut's commit). Nothing
re-cuts or re-measures them, and a test holds a checksum of every file there.

## Re-cutting (the game's clips)

```
uv run game/tools/cut_cries.py --self-test     # checks the WAV reader; touches no clip
uv run game/tools/cut_cries.py --dry-run       # cuts and prints; writes nothing
uv run game/tools/cut_cries.py                 # rewrites game/audio/watch/cries/<level>/
godot --headless --path game --import          # a NEW clip's .import then says compress/mode=2:
                                               # set it to 0 and import again (see below)
godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write   # about 8 s per clip
godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --verify
```

The tool runs through `uv`, which brings numpy from the script's header; numpy is not a system
package on the build machine. It reads the WAVs as Freesound serves them (16, 24 or 32-bit
integers, 32-bit float, any rate, mono or stereo), removes rumble below 80 Hz, cuts the densest
4.3 s of voice, mixes to mono and normalizes. `cuts.json` holds one rule per recording, keyed by
the Freesound ID: how many clips it gives (`clips`: 2 for `384213` and `172738`, 1 for the other
nine, so the 13 clip names never change) and, for `790475`, the stretch to use (`range`: only the
first take). A run that would give another number of clips stops before it writes anything.
So does a run that finds a rule in `cuts.json` with no recording for it (a recording missing
from the folder would otherwise have its clips removed), a source not named as Freesound names
a download (`<id>__<user>__<title>`), a file that is cut short or that the reader refuses, or a
stretch shorter than 4.3 s.

The game's cry clips are imported uncompressed (`compress/mode=0` in each `.wav.import`; Godot's
default, 2, is a lossy format). A clip cut again keeps its `.import` and so its setting; a new
clip gets the default and must be changed by hand, and a test fails until it is.
Then update `game/audio/watch/cries/CREDITS.md`.
