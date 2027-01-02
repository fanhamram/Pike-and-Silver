class_name Sounds
extends Node
## Short made-up bangs, clashes and chimes, built when the game starts. Replace any of them with a recorded sound later.

const RATE := 22050
var clips := {}
var players: Array[AudioStreamPlayer] = []
var next := 0
var hummer := AudioStreamPlayer.new()  ## the beam, which goes on for as long as it burns
var drizzle := AudioStreamPlayer.new() ## the rain
var mute := false
var made := {}        ## the recorded ones in sounds/, several takes of each: name -> [AudioStream]
var last := {}        ## name -> when it was last played, so that ten hits at once do not become a roar
const GAP := 45       ## how many milliseconds have to pass before the same hit is heard again
const TAKES := ["blade", "shot", "soft", "sear", "stone", "heavy", "taken", "slain", "triumph", "coins", "clink", "hoard"]   # made by sculpt/sounds.py

func _ready() -> void:
	if AudioServer.get_bus_effect_count(0) == 0:
		AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())  # a big fight gets louder without crackling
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
	clips.volley = _mix([_notes([330, 247], 0.09), _notes([294, 220], 0.09), _noise(0.4, 0.5, 0.22)], 0.018)
	clips.patter = _mix(range(14).map(func(i): return _noise(0.09, 0.05 + 0.2 * (i % 3), 0.34)), 0.019)
	clips.ratchet = _mix(range(9).map(func(i): return _noise(0.035, 0.85 if i % 2 else 0.6, 0.4)), 0.042)   # a pawl on a cogwheel
	clips.bones = _knocks(0.5, 13)
	clips.drum = _drum(0.9)
	clips.coin = _notes([1150, 1550], 0.22)
	clips.land = _notes([660, 990], 0.22)
	clips.level = _notes([440, 550, 660, 880], 0.22)
	clips.horn = _notes([196, 294], 0.9, true)
	clips.dusk = _notes([147, 110, 73], 2.4)
	clips.dawn = _notes([294, 370, 440, 587], 1.3)
	clips.sistrum = _mix([0.9, 0.5, 1.0, 0.45, 0.9, 0.5, 1.0].map(func(k): return _mix([_noise(0.16, 0.95, 0.10 * k), _bell([3120 + 90 * k, 4410, 5870, 7390], 0.34)], 0.004)), 0.115)   # the rattle of Isis's priests
	clips.urn = _mix([0, 3, 1, 4].map(func(i): return _bell([[587, 1174, 1763], [698, 1397, 2100], [880, 1760, 2640], [1046, 2093, 3140], [1174, 2349, 3520]][i], 1.0)), 0.16)   # the song of the golden urn
	clips.thunder = _mix([_noise(0.12, 0.8, 0.9), _noise(1.6, 0.02, 1.1), _noise(1.2, 0.03, 0.6)], 0.05)
	clips.deep = _mix([_noise(2.6, 0.012, 1.3), _throat(2.0, [[0.0, 34], [0.4, 46], [1.0, 30]], 0.2), _noise(1.6, 0.05, 0.3)], 0.25)   # something turns over at the bottom of the river
	clips.roar = _mix([_throat(2.1, [[0.0, 66], [0.1, 118], [0.3, 96], [0.7, 82], [1.0, 38]], 0.46), _throat(1.8, [[0.0, 99], [0.12, 171], [0.4, 139], [1.0, 60]], 0.30), _noise(1.9, 0.10, 0.34)], 0.03)
	clips.splash = _mix([_noise(0.9, 0.22, 0.6), _noise(1.3, 0.06, 0.7), _noise(0.7, 0.6, 0.16)], 0.05)
	clips.stones = _mix([_notes([98, 147, 196, 294], 1.5), _bell([588, 881, 1176, 1764], 1.6)], 0.18)   # a hero crosses from one ring of stones to the other
	clips.bad = _notes([220, 165], 0.22)
	clips.catch = _noise(0.4, 0.45, 0.3)
	clips.bellow = _throat(1.0, [[0.0, 62], [0.12, 104], [0.45, 92], [1.0, 48]], 0.30)
	clips.toll = _toll(2.6, 174.0)
	clips.hush = _mix([_throat(0.5, [[0.0, 128], [0.18, 150], [0.5, 112], [1.0, 82]], 0.5), _noise(0.7, 0.75, 0.22)], 0.05)
	clips.parry = _mix([_noise(0.05, 0.95, 0.30), _bell([2093, 3340, 5010, 6620], 0.5)], 0.004)   # Ruthven's blade turns another aside
	clips.slap = _mix([_noise(0.07, 0.55, 0.7), _noise(0.13, 0.08, 0.5)], 0.006)                  # his glove, in somebody's face
	clips.duel = _mix([_drum(0.5), _drum(0.35), _drum(0.35), _bell([784, 1568, 2350], 0.9)], 0.09)
	clips.bats = _mix(range(12).map(func(i): return _bell([5200 + 430 * (i % 3), 6900], 0.03) if i % 4 == 3 else _noise(0.05, 0.34, 0.20 + 0.06 * (i % 2))), 0.036)
	clips.exchange = _mix([_drum(0.5), _drum(0.9), _throat(1.5, [[0.0, 58], [0.35, 132], [0.6, 110], [1.0, 44]], 0.34), _bell([311, 466, 622, 932], 1.5), _noise(1.2, 0.10, 0.34)], 0.14)   # two hearts, and one of them gets louder
	clips.ping = _bell([2350, 3710, 5260], 0.28)
	clips.bell = _bell([392, 784, 941, 1176, 1568, 2090], 1.5)
	clips.ringing = _bell([2780, 2793], 1.3)
	clips.hiss = _noise(1.1, 0.55, 0.13)
	clips.buzz = _throat(0.55, [[0.0, 90], [0.15, 190], [0.6, 165], [1.0, 80]], 0.14)
	clips.howl = _throat(1.7, [[0.0, 210], [0.12, 330], [0.3, 452], [0.7, 430], [1.0, 262]], 0.05)
	clips.snarl = _throat(0.6, [[0.0, 118], [0.2, 88], [0.6, 104], [1.0, 58]], 0.42)
	clips.flutter = _mix(range(16).map(func(i): return _noise(0.07, 0.28, 0.30 * (1 - i / 18.0))), 0.042)   # birds fly up
	clips.rumble = _mix([_noise(2.6, 0.014, 1.0), _noise(2.0, 0.02, 0.8), _noise(1.6, 0.012, 0.9)], 0.35)   # thunder far away
	drizzle.stream = _rain()
	drizzle.volume_db = -80
	add_child(drizzle)
	hummer.stream = _hum()
	hummer.volume_db = -80
	add_child(hummer)
	for what in TAKES:
		made[what] = []
		while ResourceLoader.exists("res://sounds/%s_%d.wav" % [what, made[what].size()]):
			made[what].append(load("res://sounds/%s_%d.wav" % [what, made[what].size()]))
	for i in 24:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)

## pitch: 1 as it was made, 2 an octave up.
func play(what: String, vol := 1.0, pitch := 1.0) -> void:
	if mute:
		return
	for i in players.size():  # a player that is free, else the one that started longest ago
		if not players[next].playing:
			break
		next = (next + 1) % players.size()
	var p := players[next]
	next = (next + 1) % players.size()
	p.stream = made[what].pick_random() if made.get(what) else clips[what]
	p.pitch_scale = pitch
	p.volume_db = linear_to_db(clampf(vol, 0.02, 1.6)) - 6
	p.play()

## A blow, a little different every time.
func strike(what: String, vol := 1.0) -> void:
	var now := Time.get_ticks_msec()
	if now - last.get(what, -999) < GAP:
		return
	last[what] = now
	play(what, vol, randf_range(0.94, 1.06))

## level: 0 for no beam in earshot, 1 right beside one. The hotter it is the higher it sings.
func hum(level: float, heat: float, dt: float) -> void:
	var to := 0.0 if mute else level * lerpf(0.10, 0.42, heat)
	var now := lerpf(db_to_linear(hummer.volume_db), to, 1 - exp(-dt * 14))
	if now < 0.003 and to == 0:
		hummer.stop()
		hummer.volume_db = -80
		return
	if not hummer.playing:
		hummer.play()
	hummer.volume_db = linear_to_db(maxf(now, 0.0001))
	hummer.pitch_scale = lerpf(0.8, 1.75, heat)

## wet: how hard it rains, from 0 to 1.
func rain(wet: float) -> void:
	if wet <= 0.01 or mute:
		if drizzle.playing:
			drizzle.stop()
		return
	if not drizzle.playing:
		drizzle.play()
	drizzle.volume_db = linear_to_db(0.34 * wet)

## Three seconds that join up with themselves: a soft rush, and single drops in it.
func _rain() -> AudioStreamWAV:
	var n := 3 * RATE
	var s := PackedFloat32Array()
	s.resize(n)
	var low := 0.0
	var deep := 0.0
	var lap := RATE / 4
	for i in n + lap:
		var v := randf_range(-1, 1)
		low += (v - low) * 0.42
		deep += (v - deep) * 0.05
		var out := low * 0.20 + deep * 0.55
		if i < n:
			s[i] = out * minf(1, float(i) / lap)
		else:
			s[i - n] += out * (1 - float(i - n) / lap)   # the end fades into the beginning
	for d in 420:
		var at := randi() % n
		var loud := randf_range(0.02, 0.10)
		var hz := randf_range(900, 3200)
		for j in 160:
			s[(at + j) % n] += loud * exp(-j / 30.0) * sin(j * TAU * hz / RATE)
	var w := _wav(s)
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = n
	return w

## One second that joins up with itself: a low chord that beats, with a rasp on top.
func _hum() -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(RATE)
	for i in RATE:
		var t := float(i) / RATE
		var v := 0.0
		for n in [[110, 0.30], [111, 0.22], [220, 0.16], [331, 0.12], [440, 0.07], [663, 0.06]]:
			v += sin(t * TAU * n[0]) * n[1]
		s[i] = (v + 0.25 * absf(sin(t * TAU * 55)) * sin(t * TAU * 1320 + 3 * sin(t * TAU * 17))) * 0.7
	var w := _wav(s)
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = RATE
	return w

## A bellow, or a beat of wings: a rough voice whose pitch goes through `bends`, [share of its length, Hz], with breath in it.
func _throat(time: float, bends: Array, breath: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	var turn := 0.0
	var low := 0.0
	var air := 0.0
	for i in s.size():
		var k := float(i) / s.size()
		var hz := 0.0
		for n in bends.size() - 1:
			if k >= bends[n][0]:
				hz = lerpf(bends[n][1], bends[n + 1][1], smoothstep(bends[n][0], bends[n + 1][0], k))
		turn += hz * (1 + 0.05 * sin(i * 0.011)) / RATE
		var x := fposmod(turn, 1.0)
		air += (randf_range(-1, 1) - air) * 0.25
		low += ((x * 2 - 1) * (0.75 + 0.25 * sin(turn * PI)) + air * breath * 3 - low) * 0.14
		s[i] = tanh(low * 2.2) * 0.5 * smoothstep(0.0, 0.06, k) * pow(1 - k, 1.2)
	return _wav(s)

## A church bell: the partials of a real one, which are not in tune with each other, the high ones gone first.
func _toll(time: float, hz: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	for i in s.size():
		var t := float(i) / RATE
		var v := 0.0
		for n in [[0.5, 0.34, 0.9], [1.0, 0.30, 1.4], [1.19, 0.26, 1.7], [1.5, 0.14, 2.4], [2.0, 0.26, 2.2], [2.74, 0.10, 4.0], [3.0, 0.09, 4.5], [4.07, 0.08, 7.0], [5.43, 0.06, 11.0]]:
			v += sin(t * TAU * hz * n[0]) * n[1] * exp(-t * n[2])
		s[i] = tanh(v * 1.1) * 0.62 * minf(1, t * 900) * clampf((time - t) * 4, 0, 1)
	return _wav(s)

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

## Several sounds at once, each a moment after the last.
func _mix(parts: Array, apart: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	for n in parts.size():
		var b: PackedByteArray = parts[n].data
		var from := int(n * apart * RATE)
		s.resize(maxi(s.size(), from + b.size() / 2))
		for i in b.size() / 2:
			s[from + i] += b.decode_s16(i * 2) / 32000.0
	return _wav(s)

## Dry bones knocking together: short hollow clicks, close at first and then fewer.
func _knocks(time: float, count: int) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	for c in count:
		var at := int(pow(randf(), 1.5) * (s.size() - 900))
		var hz := randf_range(620, 1900)
		var loud := randf_range(0.10, 0.3) * (1 - float(at) / s.size() * 0.6)
		for i in 900:
			s[at + i] += loud * exp(-i / 130.0) * (sin(i * TAU * hz / RATE) + 0.5 * sin(i * TAU * hz * 2.7 / RATE))
	return _wav(s)

## A big kettledrum: the skin is tightest as it is struck, so the note falls.
func _drum(time: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	var turn := 0.0
	for i in s.size():
		var t := float(i) / RATE
		turn += (68 + 60 * exp(-t * 22)) / RATE
		s[i] = (sin(turn * TAU) + 0.35 * sin(turn * TAU * 1.51) * exp(-t * 9)) * 0.62 * exp(-t * 5.5) + randf_range(-0.3, 0.3) * exp(-t * 160)
	return _wav(s)

## Struck metal: pure tones that begin together, the higher the sooner gone.
func _bell(tones: Array, time: float) -> AudioStreamWAV:
	var s := PackedFloat32Array()
	s.resize(int(time * RATE))
	for n in tones.size():
		var fade := 4.5 * (1 + 0.55 * n) / time
		for i in s.size():
			s[i] += sin(TAU * float(tones[n]) * i / RATE) * 0.30 / (1 + 0.5 * n) * exp(-float(i) / RATE * fade) * minf(1, i / 40.0)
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
