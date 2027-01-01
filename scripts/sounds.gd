class_name Sounds
extends Node
## Short made-up bangs, clashes and chimes, built when the game starts. Replace any of them with a recorded sound later.

const RATE := 22050
var clips := {}
var players: Array[AudioStreamPlayer] = []
var next := 0
var mute := false

func _ready() -> void:
	clips.bang = _noise(0.35, 0.12, 0.35)
	clips.boom = _noise(0.7, 0.03, 0.8)
	clips.clash = _noise(0.12, 0.9, 0.18)
	clips.thud = _noise(0.18, 0.05, 0.5)
	clips.bow = _notes([330, 247], 0.07)
	clips.spit = _noise(0.3, 0.3, 0.3)
	clips.spores = _noise(0.45, 0.35, 0.16)
	clips.roots = _noise(0.5, 0.06, 0.7)
	clips.bloom = _notes([262, 330, 392, 523], 0.5)
	clips.scythe = _noise(0.34, 0.5, 0.2)
	clips.wind = _noise(0.9, 0.12, 0.34)
	clips.storm = _noise(2.3, 0.09, 0.5)
	clips.flare = _fire(0.4, 0.22, 0.24, 40)
	clips.burst = _fire(0.75, 0.07, 0.6, 60)
	clips.sheet = _fire(0.95, 0.16, 0.36, 90)
	clips.kindle = _fire(1.25, 0.05, 0.5, 130, true)
	clips.pyre = _fire(2.4, 0.035, 0.95, 260)
	clips.coin = _notes([1150, 1550], 0.22)
	clips.land = _notes([660, 990], 0.22)
	clips.level = _notes([440, 550, 660, 880], 0.22)
	clips.horn = _notes([196, 294], 0.9, true)
	clips.bad = _notes([220, 165], 0.22)
	for i in 12:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)

func play(what: String, vol := 1.0) -> void:
	if mute:
		return
	var p := players[next]
	next = (next + 1) % players.size()
	p.stream = clips[what]
	p.volume_db = linear_to_db(clampf(vol, 0.02, 1.6)) - 6
	p.play()

func _wav(s: PackedFloat32Array) -> AudioStreamWAV:
	var b := PackedByteArray()
	b.resize(s.size() * 2)
	for i in s.size():
		b.encode_s16(i * 2, int(clampf(s[i], -1, 1) * 32000))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.data = b
	return w

func _noise(time: float, open: float, gain: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	var low := 0.0
	for i in s.size():
		var k := float(i) / s.size()
		low += (randf_range(-1, 1) - low) * open * (1 - k * 0.8)
		s[i] = low * gain * pow(1 - k, 2.5) / sqrt(open) * 1.4
	return _wav(s)

## A rush of flame with crackles in it. swell: it grows instead of dying away.
func _fire(time: float, open: float, gain: float, cracks: int, swell := false) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	var low := 0.0
	for i in s.size():
		var k := float(i) / s.size()
		low += (randf_range(-1, 1) - low) * open * (1 - k * 0.5)
		var loud := pow(k, 1.6) * minf(1, (1 - k) * 8) if swell else minf(1, k * 14) * pow(1 - k, 1.7)
		s[i] = low * gain * loud * (0.8 + 0.2 * sin(i * 0.0061)) / sqrt(open) * 1.4
	for c in cracks:
		var at := randi() % s.size()
		var k := float(at) / s.size()
		var hit := randf_range(0.03, 0.16) * (k if swell else 1 - k)
		for j in mini(70, s.size() - at):
			s[at + j] += randf_range(-hit, hit) * exp(-j / 14.0)
	return _wav(s)

func _notes(notes: Array, time: float, horn := false) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int((time + 0.08 * notes.size()) * RATE))
	for n in notes.size():
		var from := int(n * 0.08 * RATE)
		for i in int(time * RATE):
			var x := fposmod(i * float(notes[n]) / RATE, 1.0)
			var v := (x * 2 - 1) * 0.6 if horn else absf(x * 4 - 2) - 1
			s[from + i] += v * 0.12 * exp(-i / (time * RATE) * 5.0)
	return _wav(s)
