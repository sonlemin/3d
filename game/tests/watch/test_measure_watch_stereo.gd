## The game's stereo tool (story 2.2 AC 6; D6; AD-18): its pure parts, tested without playback.
## The judgement tools/ci.sh relies on is passes() and heard(), fed numbers here. Spec values are
## written out: at least 20 dB between the channels for normal and for swapped, at most 0.5 dB for
## mono, and nothing under -60 dB counts as played.
extends TestCase

const Tool := preload("res://tools/measure_watch_stereo.gd")
const NORMAL: SoundConstants.Stereo = SoundConstants.Stereo.NORMAL
const MONO: SoundConstants.Stereo = SoundConstants.Stereo.MONO
const SWAPPED: SoundConstants.Stereo = SoundConstants.Stereo.SWAPPED


func _test_normal() -> void:
	# Nothing changed: the near side carries at least 20 dB more than the far side.
	_check("stereo: normal passes at exactly 20.0 dB", Tool.passes(NORMAL, -20.0, -40.0))
	_check("stereo: normal fails at 19.9 dB", not Tool.passes(NORMAL, -20.0, -39.9))
	_check("stereo: normal passes with the far side silent", Tool.passes(NORMAL, -18.94, -120.0))
	_check("stereo: normal fails when the channels are swapped", not Tool.passes(NORMAL, -120.0, -18.94))
	_check("stereo: normal fails when they are equal", not Tool.passes(NORMAL, -24.96, -24.96))


func _test_swapped() -> void:
	# The swap: the far side carries at least 20 dB more than the near side.
	_check("stereo: swapped passes at exactly 20.0 dB the other way", Tool.passes(SWAPPED, -40.0, -20.0))
	_check("stereo: swapped fails at 19.9 dB", not Tool.passes(SWAPPED, -39.9, -20.0))
	_check("stereo: swapped passes with the near side silent", Tool.passes(SWAPPED, -120.0, -18.94))
	_check("stereo: swapped fails when nothing was swapped", not Tool.passes(SWAPPED, -18.94, -120.0))
	_check("stereo: swapped fails when they are equal", not Tool.passes(SWAPPED, -24.96, -24.96))


func _test_mono() -> void:
	# Mono: the two channels within 0.5 dB, either way.
	_check("stereo: mono passes at exactly 0.5 dB apart", Tool.passes(MONO, -24.5, -25.0) and Tool.passes(MONO, -25.0, -24.5))
	# 0.6 and 0.0, not -24.4 and -25.0: their difference is 0.6 exactly as a float, where
	# -24.4 - -25.0 is a hair over it and would also fail a mark of 0.6.
	_check("stereo: mono fails at 0.6 dB apart", not Tool.passes(MONO, 0.6, 0.0) and not Tool.passes(MONO, 0.0, 0.6)
			and not Tool.passes(MONO, -24.4, -25.0) and not Tool.passes(MONO, -25.0, -24.4))
	_check("stereo: mono passes when they are equal", Tool.passes(MONO, -24.96, -24.96))
	_check("stereo: mono fails for a one-sided sound", not Tool.passes(MONO, -18.94, -120.0))


func _test_heard() -> void:
	# Nothing played would pass mono: the side that should carry the sound must be at -60 dB or over.
	_check("stereo: -60.0 dB is heard", Tool.heard(-60.0))
	_check("stereo: -60.1 dB is not", not Tool.heard(-60.1))
	_check("stereo: silence (-120 dB) is not", not Tool.heard(-120.0))
	# Which side must be heard in each mode: the near one, both, the far one.
	_check("stereo: normal needs the near side heard", Tool.carried(NORMAL, -20.0, -120.0)
			and not Tool.carried(NORMAL, -61.0, -20.0))
	_check("stereo: swapped needs the far side heard", Tool.carried(SWAPPED, -120.0, -20.0)
			and not Tool.carried(SWAPPED, -20.0, -61.0))
	_check("stereo: mono needs both heard", Tool.carried(MONO, -25.0, -25.0) and not Tool.carried(MONO, -120.0, -120.0)
			and not Tool.carried(MONO, -25.0, -61.0) and not Tool.carried(MONO, -61.0, -25.0))


func _test_case_ok() -> void:
	# A case's whole verdict (D6): it was measured, the side that should carry the sound did, and
	# the channels are as AC 6 asks. Each alone is not enough.
	_check("stereo: normal, the near side at -15 dB and the far at the floor, is a pass",
			Tool.case_ok(SoundConstants.Stereo.NORMAL, -15.0, -120.0))
	_check("stereo: swapped, the far side at -15 dB and the near at the floor, is a pass",
			Tool.case_ok(SoundConstants.Stereo.SWAPPED, -120.0, -15.0))
	_check("stereo: mono, both at -21 dB, is a pass", Tool.case_ok(SoundConstants.Stereo.MONO, -21.0, -21.0))
	# Nothing played: the two channels are equal, which alone would pass as mono.
	_check("stereo: mono with both channels at the floor is no pass (nothing was played)",
			not Tool.case_ok(SoundConstants.Stereo.MONO, -120.0, -120.0))
	_check("stereo: normal, 50 dB apart but the near side at -70 dB, is no pass (too quiet to count)",
			not Tool.case_ok(SoundConstants.Stereo.NORMAL, -70.0, -120.0))
	_check("stereo: normal, heard but only 8.24 dB apart, is no pass",
			not Tool.case_ok(SoundConstants.Stereo.NORMAL, -21.08, -29.32))
	# A case that could not be measured fails whatever it read.
	_check("stereo: a case with trouble (the mode not set) is no pass, whatever its levels",
			not Tool.case_ok(SoundConstants.Stereo.NORMAL, -15.0, -120.0, "sound.effect_missing: ..."))


func _test_channel_db() -> void:
	# The level of each channel of a recording, in dB of its RMS: a full-scale square wave on the
	# left is 0 dB; half scale on the right is -6.02 dB; silence reads the floor, -120 dB.
	var frames: PackedVector2Array = PackedVector2Array()
	for i: int in 1000:
		var swing: float = 1.0 if i % 2 == 0 else -1.0
		frames.append(Vector2(swing, 0.5 * swing))
	var db: Vector2 = Tool.channel_db(frames)
	_check("stereo: a full-scale left channel reads 0 dB", absf(db.x) < 0.001, str(db.x))
	_check("stereo: a half-scale right channel reads -6.02 dB", absf(db.y + 6.0206) < 0.001, str(db.y))
	var one_sided: PackedVector2Array = PackedVector2Array()
	for i: int in 1000:
		one_sided.append(Vector2(0.0, 0.1))
	db = Tool.channel_db(one_sided)
	_check("stereo: a silent left channel reads the floor, -120 dB, and 0.1 on the right reads -20 dB", db.x == -120.0
			and absf(db.y + 20.0) < 0.001, str(db))
	db = Tool.channel_db(PackedVector2Array())
	_check("stereo: no frames read the floor on both", db == Vector2(-120.0, -120.0), str(db))


func _test_switches() -> void:
	# The tool takes no switch: any after `--` is a problem, and so is one typed before it.
	_check("stereo: no argument is no problem", Tool.switch_problems(PackedStringArray(), PackedStringArray(["--headless",
			"--path", "game", "-s", "res://tools/measure_watch_stereo.gd"])).is_empty())
	_check("stereo: a switch after -- is a problem", Tool.switch_problems(PackedStringArray(["--verify"]),
			PackedStringArray(["--headless"])).size() == 1)
	_check("stereo: --verify or --write typed before -- is a problem", Tool.switch_problems(PackedStringArray(),
			PackedStringArray(["--headless", "--verify"])).size() == 1
			and Tool.switch_problems(PackedStringArray(), PackedStringArray(["--write"])).size() == 1)


func _test_the_tone() -> void:
	# D6: a 1 kHz tone on one channel only, 16-bit stereo at 44100 Hz, made in code.
	var left: AudioStreamWAV = Tool.tone(true)
	var right: AudioStreamWAV = Tool.tone(false)
	_check("stereo: the tone is 16-bit stereo at 44100 Hz", left.format == AudioStreamWAV.FORMAT_16_BITS and left.stereo
			and left.mix_rate == 44100)
	_check("stereo: it is at least 1.5 s long", left.get_length() >= 1.5, str(left.get_length()))
	var left_energy: Vector2 = _energy(left.data)
	var right_energy: Vector2 = _energy(right.data)
	_check("stereo: the left tone has sound on the left and none on the right", left_energy.x > 0.0 and left_energy.y == 0.0,
			str(left_energy))
	_check("stereo: the right tone has sound on the right and none on the left", right_energy.y > 0.0 and right_energy.x == 0.0,
			str(right_energy))
	# 1 kHz: 1000 rising zero crossings a second.
	var crossings: int = 0
	var last: int = 0
	for i: int in 44100:
		var sample: int = left.data.decode_s16(i * 4)
		if last < 0 and sample >= 0:
			crossings += 1
		last = sample
	_check("stereo: the tone is 1 kHz", absi(crossings - 1000) <= 1, str(crossings))


## The summed squares of each channel of 16-bit stereo data.
func _energy(data: PackedByteArray) -> Vector2:
	var sum: Vector2 = Vector2.ZERO
	for i: int in data.size() / 4:
		var l: float = data.decode_s16(i * 4)
		var r: float = data.decode_s16(i * 4 + 2)
		sum += Vector2(l * l, r * r)
	return sum
