#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy==2.5.5"]
# ///
"""Make the game's stand-in sounds: the tune's phrase, the straining rope, the town bell, the wind, the ally's six lines, three knocks on the deck.

    uv run game/tools/make_watch_stand_ins.py            make the thirteen clips and their CREDITS.md
    uv run game/tools/make_watch_stand_ins.py --check    make them in memory; say whether the files
                                                         on disk are the same bytes (exit 1 if not)

Run it through uv: the header above brings numpy, which is not a system package here.

These are stand-ins until story 5.9 brings the real sounds (The Mourning Watch, story 2.4 D13).
Plain synthesis from one fixed seed: no AI, no recording, nothing downloaded. Two runs write the
same bytes. It writes, under game/audio/watch/:

    tune/placeholder_phrase_1.wav      4.3 s   one phrase of the tune: a low hummed melody
    bridge/placeholder_strain_1.wav    1.7 s   a rope under strain: stick-slip creaks
    town/placeholder_bell_1.wav        4.0 s   one stroke of a large bell, with its ring
    ambience/placeholder_wind_1.wav   20.0 s   a bed of wind whose end meets its start

and, since story 2.6 (D14), six stand-ins for the ally's lines, until Sonlm's recordings replace
them (game/audio/watch/ally/RECORDING.md; tools/trim_ally_lines.py):

    ally/placeholder_ally_below_1.wav     0.6 s   "Below!"
    ally/placeholder_ally_above_1.wav     0.6 s   "Above!"
    ally/placeholder_ally_inside_1.wav    1.0 s   "In the walls!"
    ally/placeholder_lesson_open_1.wav    3.0 s   "Listen. When one calls, turn to it."
    ally/placeholder_lesson_yes_1.wav     0.5 s   "Yes."
    ally/placeholder_lesson_again_1.wav   1.0 s   "Listen again."

Each of the six is the same soft tone, as long as its line takes to say (the line's ticks in
watch/content/ally_lines.gd, at 60 a second, to the sample; a test holds the two together). They
differ only in length: a tone that was higher for "Above!" and lower for "Below!" would be a cue
for level that no document has, and it would vanish with the recordings. The caption carries the
words.

and, since story 3.0 (the small playable version), under deck/: placeholder_hook_1.wav (0.8 s, a hook that lands),
placeholder_step_1.wav (0.4 s, a footfall) and placeholder_trapdoor_1.wav (1.6 s, the planks that drop);

and a CREDITS.md in each of those six folders, one table row per clip. Every clip is mono, 16-bit,
44.1 kHz, normalized as the cry clips are (tools/cut_cries.py): -18 dBFS RMS over its sounding
part, peaks kept under -1 dBFS. The tune, the rope and the bell have their edges faded (the bell's
start over 2 ms only: its stroke is there). The wind
has no fade: it is built to repeat exactly after its 20 s (its noise and its swells are both made
of whole cycles of that length), so its last sample runs on into its first, and a fade would put
a dip into the loop.

The tune's phrase is exactly a cry clip's length (189,630 samples, 258 ticks) and the rope is what
is left of a 6 s warning after it (74,970 samples, 102 ticks): the game's warnings assume both,
and a test reads each clip. The bell's and the wind's lengths are starting values: stories 2.8
(the toll) and 2.5 (the ambience) own them and may change them here.

What each is made of, so that it can be told from what it is not:
  the tune   five hummed notes of a minor mode between 110 and 165 Hz, each a harmonic series
             rolled off above 1 kHz, with soft starts, a slow vibrato and a little breath noise:
             pitched and sung, where a whisper is noise with no pitch;
  the rope   creaks, each a run of short slips (noise bursts) through four resonances between 300
             and 1200 Hz that are not multiples of one another; the creaks come faster and the
             resonances rise a little as the strain builds: no steady pitch and no formants;
             the slips' sharpest peaks are rounded off;
  the bell   partials that are not harmonic (hum, prime, tierce, quint, nominal and three above),
             each a close pair that beats, each dying away at its own rate, after a short strike;
  the wind   low-passed noise in two bands, each swelling and falling slowly on its own.

It refuses to write anything when one of its four folders holds a .wav that is not named
placeholder_*: a stand-in never sits beside a real sound. It never touches audio/watch/cries/.
A clip written again keeps its .import file (and so its Godot uid and its import settings); only
the .wav and CREDITS.md are written. It removes nothing.

Afterwards: run the Godot import; a new clip's .import must be set to compress/mode=0 and
imported again; then tools/measure_watch_loudness.gd (-- --write, then -- --verify). See
game/WATCH.md.
"""

import argparse
import io
import os
import sys
import wave

import numpy as np

RATE = 44100
SEED = 20261203  # the one seed: every clip draws from its own generator made from it and its row's number
TARGET_RMS_DBFS = -18.0
PEAK_LIMIT_DBFS = -1.0
ACTIVE_BELOW_PEAK_DB = 30.0  # a frame counts as sounding when within this much of the loudest
FRAME_S = 0.05
FADE_IN_S = 0.01
FADE_OUT_S = 0.06
PLACEHOLDER_PREFIX = "placeholder_"

# Lengths in samples. The first two are fixed by the warnings (4.3 s and 1.7 s at 44.1 kHz); the
# bell's and the wind's are starting values (stories 2.8 and 2.5).
PHRASE_SAMPLES = 189630
STRAIN_SAMPLES = 74970
BELL_SAMPLES = 176400
WIND_SAMPLES = 882000
# Story 3.0's three on the deck: starting values (stories 3.5 and 4.2 own them).
HOOK_SAMPLES = 35280
STEP_SAMPLES = 17640
TRAPDOOR_SAMPLES = 70560

WATCH_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "watch"))
# The game's cry clips: credited recordings, never a stand-in. Nothing here is written there.
CRIES_FOLDER = "cries"


def noise(rng, n):
    """`n` samples of white noise in -1 to 1. Only the generator's plain uniform draw is used."""
    return rng.random(n) * 2.0 - 1.0


def shaped(x, gain_of_hz):
    """`x` with its spectrum multiplied by `gain_of_hz(frequencies)`. What comes out repeats
    exactly after len(x) samples (the transform is circular)."""
    spectrum = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1.0 / RATE)
    return np.fft.irfft(spectrum * gain_of_hz(hz), len(x))


def band(low_hz, high_hz, steep=4):
    """A gain curve that passes low_hz to high_hz, falling away smoothly on both sides."""
    def gain(hz):
        f = np.maximum(hz, 1e-6)
        return 1.0 / np.sqrt((1.0 + (low_hz / f) ** (2 * steep)) * (1.0 + (f / high_hz) ** (2 * steep)))
    return gain


def frame_db(x):
    hop = int(FRAME_S * RATE)
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    return 10.0 * np.log10((frames ** 2).mean(axis=1) + 1e-12)


def finish(clip, fade_in_s=FADE_IN_S, fade_out_s=FADE_OUT_S):
    """Removes DC, normalizes as tools/cut_cries.py does (-18 dBFS RMS over the frames within 30 dB
    of the loudest, the gain lowered if a peak would pass -1 dBFS) and fades the edges over
    `fade_in_s` and `fade_out_s` (0 for no fade)."""
    clip = clip - clip.mean()
    db = frame_db(clip)
    sounding = db > db.max() - ACTIVE_BELOW_PEAK_DB
    hop = int(FRAME_S * RATE)
    frames = clip[: len(clip) // hop * hop].reshape(-1, hop)[sounding]
    rms = np.sqrt((frames ** 2).mean())
    gain = 10 ** (TARGET_RMS_DBFS / 20.0) / max(rms, 1e-9)
    peak = np.abs(clip).max() * gain
    if peak > 10 ** (PEAK_LIMIT_DBFS / 20.0):
        gain *= 10 ** (PEAK_LIMIT_DBFS / 20.0) / peak
    clip = clip * gain
    fade_in, fade_out = int(fade_in_s * RATE), int(fade_out_s * RATE)
    if fade_in > 0:
        clip[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    if fade_out > 0:
        clip[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    return clip


def smooth_step(x):
    """0 to 1 over x in 0 to 1, with no corner at either end."""
    x = np.clip(x, 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * x)


# ------------------------------------------------------------------------------------------ the tune

# A minor: A2, C3, E3, D3, B2. It ends on the second degree, unresolved (the resolving phrase is
# story 5.9's). Each note: [fundamental in Hz, length in seconds]; the lengths add up to 4.3.
PHRASE_NOTES = [[110.00, 0.85], [130.81, 0.70], [164.81, 1.00], [146.83, 0.75], [123.47, 1.00]]
PHRASE_GLIDE_S = 0.07  # the pitch slides from one note to the next over this long
PHRASE_ATTACK_S = 0.14  # a note's soft start
PHRASE_DIP = 0.45  # how far the level falls between two notes (0 would be no dip)
PHRASE_VIBRATO_HZ = 4.8
PHRASE_VIBRATO_DEPTH = 0.007  # of the pitch, reached late in each note
PHRASE_ROLL_OFF_HZ = 1000.0  # a hum, mouth closed: little above this
PHRASE_BREATH = 0.02  # the breath noise against the hum


def make_phrase(rng):
    n = PHRASE_SAMPLES
    t = np.arange(n) / RATE
    starts = np.cumsum([0.0] + [note[1] for note in PHRASE_NOTES])
    pitch = np.full(n, PHRASE_NOTES[0][0])
    level = np.zeros(n)
    vibrato_depth = np.zeros(n)
    for i, (hz, seconds) in enumerate(PHRASE_NOTES):
        into = t - starts[i]
        here = (into >= 0.0) & (into < seconds) if i < len(PHRASE_NOTES) - 1 else into >= 0.0
        if i > 0:
            # The slide from the note before, centred on the note's start.
            slide = smooth_step((t - starts[i]) / PHRASE_GLIDE_S + 0.5)
            pitch = pitch + (hz - PHRASE_NOTES[i - 1][0]) * slide
        swell = smooth_step(into / PHRASE_ATTACK_S)
        fall = smooth_step((seconds - into) / (PHRASE_ATTACK_S * 1.5))
        floor = PHRASE_DIP if 0 < i else 0.0
        end_floor = PHRASE_DIP if i < len(PHRASE_NOTES) - 1 else 0.0
        shape = (floor + (1.0 - floor) * swell) * (end_floor + (1.0 - end_floor) * fall)
        level[here] = shape[here]
        vibrato_depth[here] = (PHRASE_VIBRATO_DEPTH * smooth_step((into - 0.15) / 0.35))[here]
    pitch = pitch * (1.0 + vibrato_depth * np.sin(2.0 * np.pi * PHRASE_VIBRATO_HZ * t))
    phase = 2.0 * np.pi * np.cumsum(pitch) / RATE
    hum = np.zeros(n)
    harmonic = 1
    while harmonic * 110.0 < 4000.0:
        hz = harmonic * pitch
        # A harmonic series falling by its number, with a nasal bump near 250 Hz and the roll-off.
        gain = (1.0 / harmonic) * (1.0 + 0.8 * np.exp(-((hz - 250.0) / 120.0) ** 2)) \
            / np.sqrt(1.0 + (hz / PHRASE_ROLL_OFF_HZ) ** 8)
        hum += gain * np.sin(harmonic * phase + 0.7 * harmonic)
        harmonic += 1
    breath = shaped(noise(rng, n), band(300.0, 1400.0))
    breath *= PHRASE_BREATH * np.sqrt((hum ** 2).mean()) / np.sqrt((breath ** 2).mean())
    return finish((hum + breath) * level)


# ------------------------------------------------------------------------------------------ the rope

# The rope's four resonances at rest, in Hz: none is a multiple of another (no harmonic series, as
# a sung note has; whether it then reads as a thing and not a voice is a listen's to say, M1 of
# story 2.4). Each creak detunes them a little, and they rise by STRAIN_RISE over the clip.
STRAIN_RESONANCES_HZ = [320.0, 470.0, 730.0, 1030.0]
STRAIN_RESONANCE_Q = 9.0
STRAIN_RISE = 0.10
STRAIN_DETUNE = 0.05
# The creaks: the first gap between two starts and the last, in seconds (they come faster), and
# a creak's own length at the start and at the end.
STRAIN_FIRST_GAP_S = 0.30
STRAIN_LAST_GAP_S = 0.11
STRAIN_FIRST_CREAK_S = 0.20
STRAIN_LAST_CREAK_S = 0.10
# Inside a creak the rope slips this many times a second at its start and at its end, each slip
# a noise burst dying away in STRAIN_SLIP_S; the gaps between slips are uneven by STRAIN_JITTER.
STRAIN_SLIPS_HZ = [38.0, 85.0]
STRAIN_SLIP_S = 0.006
STRAIN_JITTER = 0.25
STRAIN_FIBRE = 0.05  # the bed of fibre noise under the creaks, against them
# The slips' sharpest peaks are rounded off above this many times the creaks' own RMS (a rope's
# fibres bind, they do not ring like a bar): without it the peaks stand 18 dB over the clip's RMS,
# and the -1 dBFS peak limit would leave the clip quieter than the others.
STRAIN_ROUND_OFF = 3.0


def make_strain(rng):
    n = STRAIN_SAMPLES
    seconds = n / RATE
    out = np.zeros(n)
    at = 0.03
    while at < seconds - 0.08:
        strain = at / seconds  # 0 at the start of the clip, 1 at its end
        creak_s = STRAIN_FIRST_CREAK_S + (STRAIN_LAST_CREAK_S - STRAIN_FIRST_CREAK_S) * strain
        creak_s = min(creak_s, seconds - 0.03 - at)
        length = int((creak_s + 0.08) * RATE)  # the creak and the ring after its last slip
        excite = np.zeros(length)
        slip_at = 0.0
        while slip_at < creak_s:
            along = slip_at / creak_s
            start = int(slip_at * RATE)
            burst = int(STRAIN_SLIP_S * 5 * RATE)
            decay = np.exp(-np.arange(burst) / (STRAIN_SLIP_S * RATE))
            piece = noise(rng, burst) * decay * (0.6 + 0.4 * rng.random())
            stop = min(start + burst, length)
            excite[start:stop] += piece[: stop - start]
            rate_hz = STRAIN_SLIPS_HZ[0] + (STRAIN_SLIPS_HZ[1] - STRAIN_SLIPS_HZ[0]) * along
            slip_at += (1.0 + STRAIN_JITTER * (2.0 * rng.random() - 1.0)) / rate_hz
        # This creak's own resonances: risen with the strain, each detuned by its own draw.
        centres = [hz * (1.0 + STRAIN_RISE * strain) * (1.0 + STRAIN_DETUNE * (2.0 * rng.random() - 1.0))
                   for hz in STRAIN_RESONANCES_HZ]
        weights = [0.7 + 0.6 * rng.random() for _hz in centres]

        def resonances(hz, centres=centres, weights=weights):
            f = np.maximum(hz, 1e-6)
            total = np.zeros(len(hz), dtype=complex)
            for centre, weight in zip(centres, weights):
                total += weight / (1.0 + 1j * STRAIN_RESONANCE_Q * (f / centre - centre / f))
            return total * band(200.0, 1800.0, 2)(hz)

        creak = shaped(np.concatenate([excite, np.zeros(length)]), resonances)[:length]
        creak *= smooth_step(np.arange(length) / (0.004 * RATE))
        creak *= smooth_step((length - np.arange(length)) / (0.03 * RATE))
        creak *= 0.7 + 0.3 * strain  # louder as the strain builds
        start = int(at * RATE)
        stop = min(start + length, n)
        out[start:stop] += creak[: stop - start]
        gap = STRAIN_FIRST_GAP_S + (STRAIN_LAST_GAP_S - STRAIN_FIRST_GAP_S) * strain
        at += gap * (1.0 + 0.15 * (2.0 * rng.random() - 1.0))
    knee = STRAIN_ROUND_OFF * np.sqrt((out[np.abs(out) > 1e-4 * np.abs(out).max()] ** 2).mean())
    out = knee * np.tanh(out / knee)
    fibre = shaped(noise(rng, n), band(280.0, 1300.0, 2))
    fibre *= (0.4 + 0.6 * np.arange(n) / n) * STRAIN_FIBRE * np.sqrt((out ** 2).mean()) / np.sqrt((fibre ** 2).mean())
    return finish(out + fibre)


# ------------------------------------------------------------------------------------------ the bell

BELL_PRIME_HZ = 349.2  # its prime near F4, its hum an octave under (Sonlm, 2026-12-22: the higher of two, for small speakers)
# Each partial: [its name, its pitch against the prime, its level, the seconds it takes to fall by
# 60 dB]. The ratios are a tower bell's and are not a harmonic series (a minor third, the tierce,
# sits where a harmonic series has none). The hum rings longest.
BELL_PARTIALS = [
    ["hum", 0.500, 0.55, 5.2],
    ["prime", 1.000, 1.00, 3.6],
    ["tierce", 1.183, 0.80, 3.0],
    ["quint", 1.506, 0.35, 2.2],
    ["nominal", 2.000, 0.90, 2.4],
    ["upper third", 2.514, 0.30, 1.4],
    ["upper fifth", 3.011, 0.35, 1.1],
    ["upper octave", 4.166, 0.25, 0.8],
]
BELL_BEAT_HZ = [0.4, 1.1]  # each partial is a close pair this far apart: the bell's slow beat
BELL_STRIKE = 0.5  # the clapper's knock against the ring
BELL_STRIKE_S = 0.004
BELL_RISE_S = 0.002  # the fade at the bell's start: the stroke is its first few milliseconds


def make_bell(rng):
    n = BELL_SAMPLES
    t = np.arange(n) / RATE
    ring = np.zeros(n)
    for _name, ratio, level, t60 in BELL_PARTIALS:
        hz = BELL_PRIME_HZ * ratio
        split = BELL_BEAT_HZ[0] + (BELL_BEAT_HZ[1] - BELL_BEAT_HZ[0]) * rng.random()
        decay = np.exp(-6.908 * t / t60)  # 60 dB down after t60 seconds
        for half, part in [[-0.5, 0.6], [0.5, 0.4]]:
            ring += level * part * decay * np.sin(2.0 * np.pi * (hz + half * split) * t + 2.0 * np.pi * rng.random())
    burst = int(BELL_STRIKE_S * 8 * RATE)
    knock = np.zeros(n)
    knock[:burst] = noise(rng, burst) * np.exp(-np.arange(burst) / (BELL_STRIKE_S * RATE))
    knock = shaped(np.concatenate([knock[: burst * 4], np.zeros(burst * 4)]), band(600.0, 3500.0, 2))[: burst * 4]
    ring[: burst * 4] += BELL_STRIKE * knock
    # Its own short rise, not the 10 ms fade of the others: that would take the stroke off it.
    return finish(ring, fade_in_s=BELL_RISE_S)


# ------------------------------------------------------------------------------------------ the deck (story 3.0)

def knocks(rng, samples, hits):
    """`samples` of knocks on wood or iron. Each hit: [when in s, level, its tones in Hz, the seconds its ring takes to
    fall by 60 dB, how much of it is a dull thud of noise]."""
    out = np.zeros(samples)
    for at_s, level, tones, t60, thud in hits:
        first = int(at_s * RATE)
        t = np.arange(samples - first) / RATE
        ring = np.zeros(len(t))
        for hz in tones:
            ring += np.sin(2.0 * np.pi * hz * (1.0 + 0.02 * (rng.random() - 0.5)) * t) / len(tones)
        body = shaped(noise(rng, len(t)), band(60.0, 420.0, 2))
        body /= max(np.abs(body).max(), 1e-9)
        decay = np.exp(-6.908 * t / t60)
        out[first:] += level * decay * ((1.0 - thud) * ring + thud * body)
    return out


def make_hook(rng):
    """An iron hook that bites: a hard clank, a second knock as it settles."""
    return finish(knocks(rng, HOOK_SAMPLES, [[0.0, 1.0, [870.0, 1310.0, 2130.0, 3370.0], 0.5, 0.25],
                                             [0.14, 0.6, [640.0, 1190.0, 1870.0], 0.4, 0.4]]), fade_in_s=0.002)


def make_step(rng):
    """A heavy bare foot on a plank."""
    return finish(knocks(rng, STEP_SAMPLES, [[0.0, 1.0, [95.0, 170.0, 260.0], 0.28, 0.7],
                                             [0.07, 0.4, [140.0, 310.0], 0.2, 0.6]]), fade_in_s=0.002)


def make_trapdoor(rng):
    """The peg goes, eight planks drop and knock against one another, and one falls away."""
    hits = [[0.0, 0.7, [520.0, 930.0], 0.2, 0.4]]
    for i in range(14):
        hits.append([0.08 + 0.35 * rng.random(), 0.5 + 0.5 * rng.random(),
                     [120.0 + 160.0 * rng.random(), 300.0 + 260.0 * rng.random()], 0.35 + 0.3 * rng.random(), 0.55])
    hits.append([0.9, 0.35, [180.0, 330.0], 0.5, 0.6])
    return finish(knocks(rng, TRAPDOOR_SAMPLES, hits), fade_in_s=0.002)


# ------------------------------------------------------------------------------------------ the wind

# Two bands of noise: the body of the wind, and a thinner band over it. Each swells on its own.
WIND_BODY_HZ = [80.0, 420.0]
WIND_OVER_HZ = [380.0, 900.0]
WIND_OVER = 0.35  # the upper band against the body
# The swells: whole cycles in the clip's 20 s, so the swell repeats with the clip. Each
# [cycles, depth]; the level is 1 plus their sum, and stays above 0.
WIND_BODY_SWELLS = [[1, 0.30], [2, 0.20], [3, 0.12]]
WIND_OVER_SWELLS = [[1, 0.25], [3, 0.25], [5, 0.15]]


def make_wind(rng):
    n = WIND_SAMPLES
    turn = 2.0 * np.pi * np.arange(n) / n  # one whole cycle over the clip

    def swell(cycles_and_depths):
        level = np.ones(n)
        for cycles, depth in cycles_and_depths:
            level += depth * np.sin(cycles * turn + 2.0 * np.pi * rng.random())
        return level

    def pink(hz):
        return 1.0 / np.sqrt(np.maximum(hz, 20.0))  # more at the bottom of each band than at its top

    body = shaped(noise(rng, n), lambda hz: band(WIND_BODY_HZ[0], WIND_BODY_HZ[1], 2)(hz) * pink(hz))
    over = shaped(noise(rng, n), lambda hz: band(WIND_OVER_HZ[0], WIND_OVER_HZ[1], 2)(hz) * pink(hz))
    over *= WIND_OVER * np.sqrt((body ** 2).mean()) / np.sqrt((over ** 2).mean())
    # No fade: both the noise (a circular transform) and the swells (whole cycles) repeat after n.
    return finish(body * swell(WIND_BODY_SWELLS) + over * swell(WIND_OVER_SWELLS), fade_in_s=0.0, fade_out_s=0.0)


# ------------------------------------------------------------------------------- the ally's lines

TONE_HZ = 440.0
TONE_OCTAVE = 0.3  # the octave above, against the tone
TONE_RISE_S = 0.05  # a raised cosine up
TONE_FALL_S = 0.15  # and one down: a soft tone, no click
# A line's length in samples: its ticks in watch/content/ally_lines.gd, 735 samples a tick.
ALLY_BELOW_SAMPLES = 26460
ALLY_ABOVE_SAMPLES = 26460
ALLY_INSIDE_SAMPLES = 44100
LESSON_OPEN_SAMPLES = 132300
LESSON_YES_SAMPLES = 22050
LESSON_AGAIN_SAMPLES = 44100


def tone_of(samples):
    """A maker of the soft tone, `samples` long: 440 Hz with its octave, a raised-cosine rise and
    fall, levelled as every stand-in is. It draws nothing from its generator (a tone has no
    randomness), but takes one, as every maker does."""
    def make_tone(_rng):
        t = np.arange(samples) / RATE
        tone = np.sin(2.0 * np.pi * TONE_HZ * t) + TONE_OCTAVE * np.sin(2.0 * np.pi * 2.0 * TONE_HZ * t)
        rise, fall = int(TONE_RISE_S * RATE), int(TONE_FALL_S * RATE)
        envelope = np.ones(samples)
        envelope[:rise] = smooth_step(np.arange(rise) / rise)
        envelope[-fall:] = smooth_step(np.arange(fall, 0, -1) / fall)
        return finish(tone * envelope, fade_in_s=0.0, fade_out_s=0.0)
    return make_tone


# ------------------------------------------------------------------------------------------ the files

# [folder under audio/watch/, file name, maker, samples, the folder's heading, what the clip is,
# the clip's own number for its generator]. The number is kept in the row and is never the row's
# place in this list (code review of story 2.4: it was), so taking a row out when its real sound
# arrives (story 5.9), or adding or moving one, changes the bytes of no other clip. A new row gets
# a number no row has had; a number is never used again.
STAND_INS = [
    ["tune", "placeholder_phrase_1.wav", make_phrase, PHRASE_SAMPLES, "Tune credits",
     "one phrase of the tune: a low hummed melody, five notes of A minor (4.3 s)", 0],
    ["bridge", "placeholder_strain_1.wav", make_strain, STRAIN_SAMPLES, "Bridge sound credits",
     "a rope under strain: stick-slip creaks that come faster (1.7 s)", 1],
    ["town", "placeholder_bell_1.wav", make_bell, BELL_SAMPLES, "Town sound credits",
     "one stroke of a large bell, with its ring (4.0 s)", 2],
    ["ambience", "placeholder_wind_1.wav", make_wind, WIND_SAMPLES, "Ambience credits",
     "a bed of wind that swells and falls, made to loop (20 s)", 3],
    ["ally", "placeholder_ally_below_1.wav", tone_of(ALLY_BELOW_SAMPLES), ALLY_BELOW_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"Below!\" (0.6 s)", 4],
    ["ally", "placeholder_ally_above_1.wav", tone_of(ALLY_ABOVE_SAMPLES), ALLY_ABOVE_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"Above!\" (0.6 s)", 5],
    ["ally", "placeholder_ally_inside_1.wav", tone_of(ALLY_INSIDE_SAMPLES), ALLY_INSIDE_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"In the walls!\" (1.0 s)", 6],
    ["ally", "placeholder_lesson_open_1.wav", tone_of(LESSON_OPEN_SAMPLES), LESSON_OPEN_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"Listen. When one calls, turn to it.\" (3.0 s)", 7],
    ["ally", "placeholder_lesson_yes_1.wav", tone_of(LESSON_YES_SAMPLES), LESSON_YES_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"Yes.\" (0.5 s)", 8],
    ["ally", "placeholder_lesson_again_1.wav", tone_of(LESSON_AGAIN_SAMPLES), LESSON_AGAIN_SAMPLES, "Ally line credits",
     "a soft tone as long as the line \"Listen again.\" (1.0 s)", 9],
    ["deck", "placeholder_hook_1.wav", make_hook, HOOK_SAMPLES, "Deck sound credits",
     "an iron hook that bites (0.8 s)", 10],
    ["deck", "placeholder_step_1.wav", make_step, STEP_SAMPLES, "Deck sound credits",
     "a heavy foot on a plank (0.4 s)", 11],
    ["deck", "placeholder_trapdoor_1.wav", make_trapdoor, TRAPDOOR_SAMPLES, "Deck sound credits",
     "a trapdoor's planks that drop (1.6 s)", 12],
]

# What replaces a folder's stand-ins, where it is not story 5.9's real sounds: [the two lines of the
# page's opening that say so, the Status column of each row]. The ally's lines are replaced by
# Sonlm's own recordings (story 2.6 D15), all six at once.
REPLACED_BY = {
    "ally": [["a fixed seed, so it writes the same bytes each time). Sonlm's recordings of the six lines replace",
              "these files and this page (`RECORDING.md` in this folder; `tools/trim_ally_lines.py`). A stand-in never sits beside a real sound."],
             "a stand-in until Sonlm's recording replaces it"],
}
STORY_5_9 = [["a fixed seed, so it writes the same bytes each time). The real sounds arrive with story 5.9,",
              "which replaces these files and this page. A stand-in never sits beside a real sound."],
             "a stand-in until story 5.9"]


def wav_bytes(x):
    """`x` as the bytes of a mono 16-bit 44.1 kHz WAV file."""
    held = io.BytesIO()
    with wave.open(held, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).round().astype("<i2").tobytes())
    return held.getvalue()


def make_all():
    """Every stand-in, made in memory: [[folder, file name, the WAV file's bytes], ...]. Each clip
    has a generator of its own, from the one seed and the number kept in the clip's row, so
    changing, adding or taking out one clip never changes another."""
    made = []
    numbers = [row[6] for row in STAND_INS]
    if len(set(numbers)) != len(numbers):
        sys.exit("nothing made: two rows of STAND_INS share a generator number: %s" % numbers)
    for folder, name, maker, samples, _heading, _what, number in STAND_INS:
        clip = maker(np.random.Generator(np.random.PCG64([SEED, number])))
        if len(clip) != samples:
            sys.exit("%s/%s came out %d samples long, wanted %d" % (folder, name, len(clip), samples))
        made.append([folder, name, wav_bytes(clip)])
    return made


def credits_text(folder):
    """The CREDITS.md of `folder`: one table row per stand-in in it, the file's name first."""
    heading = [row[4] for row in STAND_INS if row[0] == folder][0]
    opening, status = REPLACED_BY.get(folder, STORY_5_9)
    lines = [
        "# %s (The Mourning Watch)" % heading,
        "",
        "Every clip under `audio/watch/%s/` is named here. A test fails if one is not" % folder,
        "(`tests/watch/test_project_setup.gd`).",
        "",
        "Everything here is a stand-in, written by `tools/make_watch_stand_ins.py` (run through `uv`;",
        opening[0],
        opening[1],
        "",
        "| Clip | Sound | Made by | Source | Status |",
        "|---|---|---|---|---|",
    ]
    for row_folder, name, _maker, _samples, _heading, what, _number in STAND_INS:
        if row_folder == folder:
            lines.append("| `%s` | %s | synthesised by `tools/make_watch_stand_ins.py` | made for this project; "
                         "no AI, no recording | %s |" % (name, what, status))
    return "\n".join(lines) + "\n"


def real_sounds(watch_dir):
    """Every .wav in the stand-ins' folders that is not a stand-in: 'folder/name', sorted."""
    found = []
    for folder in sorted(set(row[0] for row in STAND_INS)):
        path = os.path.join(watch_dir, folder)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            if name.lower().endswith(".wav") and not name.lower().startswith(PLACEHOLDER_PREFIX):
                found.append("%s/%s" % (folder, name))
    return found


def check(made, watch_dir):
    """Prints, for each stand-in, whether the file on disk is the same bytes; returns the exit code."""
    different = 0
    for folder, name, data in made:
        path = os.path.join(watch_dir, folder, name)
        if not os.path.exists(path):
            print("missing    %s/%s" % (folder, name))
            different += 1
        elif open(path, "rb").read() != data:
            print("different  %s/%s" % (folder, name))
            different += 1
        else:
            print("same       %s/%s" % (folder, name))
    for folder in sorted(set(row[0] for row in STAND_INS)):
        path = os.path.join(watch_dir, folder, "CREDITS.md")
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != credits_text(folder):
            print("%s  %s/CREDITS.md" % ("different" if os.path.exists(path) else "missing  ", folder))
            different += 1
    print("check: %s" % ("the files on disk are what this script makes" if different == 0
                         else "%d file(s) differ or are missing; run it without --check" % different))
    return 0 if different == 0 else 1


def write_all(made, watch_dir):
    """Writes each clip and each folder's CREDITS.md. A clip's .import is not touched."""
    for folder, name, data in made:
        os.makedirs(os.path.join(watch_dir, folder), exist_ok=True)
        with open(os.path.join(watch_dir, folder, name), "wb") as f:
            f.write(data)
        print("wrote %s/%s  (%d samples, %.1f s)" % (folder, name, (len(data) - 44) // 2, (len(data) - 44) / 2 / RATE))
    for folder in sorted(set(row[0] for row in STAND_INS)):
        with open(os.path.join(watch_dir, folder, "CREDITS.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(credits_text(folder))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="make the clips in memory and compare them with the files on disk; write nothing")
    args = parser.parse_args()
    if any(row[0] == CRIES_FOLDER for row in STAND_INS):
        sys.exit("nothing written: a stand-in is listed for audio/watch/%s/, which holds only credited recordings"
                 % CRIES_FOLDER)
    made = make_all()
    if args.check:
        sys.exit(check(made, WATCH_DIR))
    real = real_sounds(WATCH_DIR)
    if real:
        sys.exit("nothing written: %s under %s is not a stand-in (placeholder_*.wav); a stand-in never sits "
                 "beside a real sound.\nThe real sounds replace the stand-ins (story 5.9; the ally's lines when "
                 "Sonlm's recordings arrive, tools/trim_ally_lines.py): take the stand-in out "
                 "of this script's list, and its file and credits row out of that folder."
                 % (", ".join(real), WATCH_DIR))
    write_all(made, WATCH_DIR)
    print("wrote %d stand-ins and %d CREDITS.md under %s" % (len(made), len(set(row[0] for row in STAND_INS)), WATCH_DIR))


if __name__ == "__main__":
    main()
