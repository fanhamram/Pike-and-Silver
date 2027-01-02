class_name Edicts
extends Node3D
## What Jacinto's orders look like: his bullets, the voice that silences, the ground he puts under a ban with a ring of candles round it, and whoever he has caught in the act.
## The sign of silence itself belongs to everyone who can silence someone. Reads the match and never changes it.

const VIOLET := Color("b48cff")
const PALE := Color("ece2ff")
const DEEP := Color("5b34b4")
const MANA := Color("7fb2ff")
const CANDLES := 12              ## they go out one by one, and with the last the ban is over
const TALL := 78.0               ## a candle with its foot
const WICK := 76.0               ## where its flame sits
const SETTLE := 0.28             ## how long the candles take to come up, one after the other

var w: World
var cards: Ink                   ## the candles' flames
var rings := {}                  ## zone id -> { nodes, lit }
var heard := {}                  ## ids of the orders that have been drawn from their start
var cries: Array[Dictionary] = []   ## orders still ringing out: pos, a, r, t, team

func _init(world: World) -> void:
	w = world

func _ready() -> void:
	cards = Ink.new(preload("res://shaders/flame.gdshader"), 9)
	add_child(cards)

func clear() -> void:
	for id in rings:
		_away(id)
	cries.clear()
	heard.clear()

func _away(id: int) -> void:
	for n in rings[id].nodes:
		n.queue_free()
	rings.erase(id)

func frame(dt: float) -> void:
	cards.begin()
	cards.material_override.set_shader_parameter("noise", w.noise_tex)
	var on := {}
	for z in w.g.zones:
		if z.look == "hush":
			on[z.id] = true
			if heard.has(z.id):
				continue
			heard[z.id] = true
			cries.append({ pos = z.pos, a = z.a, r = z.r, t = 0.0, team = z.team })
		elif z.look == "interdict" and w.growths._lit(z.pos):
			on[z.id] = true
			_ban(z)
	for id in rings.keys():
		if not on.has(id):
			_away(id)
	for id in heard.keys():
		if not on.has(id):
			heard.erase(id)
	for c in cries:
		c.t += dt
		_cry(c)
	cries = cries.filter(func(c): return c.t < 0.62)
	for h in w.g.heroes:
		if h.dead or not w.shown(h):
			continue
		if h.mute > 0:
			_silent(h)
		if h.weak_t > 0:
			_weak(h)
		_caught(h)
	cards.end()

func _own(i: float) -> float:
	return fposmod(i * 0.61803 + 0.13, 1.0)

# ---------------------------------------------------------------- his bullets

## One of them in the air. An ordinary one is silver, Penance burns violet and drags the strength out of whoever it hits, and Tithe leaves blue sparks of mana.
func bullet(p: Dictionary, q: Vector2, back: Vector2, h: float) -> void:
	match p.look:
		"silver":
			w._tail(q, back, 62, 7, Color("dfe8ff"), 0.75, h)
		"penance":
			w._tail(q, back, 200, 40, Sides.of(p.team, DEEP), 0.5, h)
			w._tail(q, back, 130, 17, Sides.of(p.team, VIOLET), 0.9, h)
			w._tail(q, back, 60, 8, Sides.of(p.team, PALE), 1.0, h)
			for i in 3:  # rings that fall behind, like links of a chain
				var k := fmod(w.clock * 5 + i / 3.0, 1.0)
				w.ink.ring(q + back * (30 + 130 * k), 9 + 7 * k, 3.5, Sides.of(p.team, VIOLET), 0.9 * (1 - k), h)
		"tithe":
			w._tail(q, back, 150, 26, Sides.of(p.team, MANA), 0.55, h)
			w._tail(q, back, 90, 10, Sides.of(p.team, Color("f2f8ff")), 1.0, h)
			for i in 4:
				var k := fmod(w.clock * 4 + _own(i), 1.0)
				w.ink.disc(q + back * 140 * k + back.orthogonal() * (_own(i * 3) - 0.5) * 50 * k, 5 * (1 - k * 0.6), Sides.of(p.team, MANA), 1 - k, h)

## Mana goes up in blue smoke. n: how much of it.
func burnt(p: Vector2, n: float, team: int) -> void:
	w.puff(p, 90, null, clampi(roundi(n / 9.0), 5, 18), Sides.of(team, MANA), 230, 7, 0.6)
	w.puff(p, 70, null, 5, Sides.of(team, Color("3f63c8")), 90, 18, 0.9, true)

# ---------------------------------------------------------------- Vow of Silence

## His voice: curved waves that run out in front of him, one behind the other, and fall still where they end.
func _cry(c: Dictionary) -> void:
	var wide: float = Data.HEROES.jacinto.abilities.E.arc
	var front: float = c.t * Data.JACINTO.voice
	var fade := clampf((0.62 - c.t) / 0.3, 0, 1)
	var edge := Sides.mark(c.team, VIOLET)
	var deep := Sides.of(c.team, DEEP)
	var pale := Sides.of(c.team, PALE)
	w.ink.wedge(c.pos, 30, maxf(40, minf(front, c.r)), c.a - wide / 2, wide, deep, 0.34 * fade, 4)
	for i in 7:
		var r := front - i * 62
		if r < 46:
			continue
		var gone := clampf((r - c.r) / 90.0, 0, 1)   # past the end they stop and fade where they are
		r = minf(r, c.r - i * 7)
		var thick := 15.0 - i * 1.5
		var half := wide / 2 * (0.97 - 0.05 * (i % 2))
		w.ink.wedge(c.pos, r - thick, r, c.a - half, half * 2, pale if i == 0 else edge, (1.0 - 0.1 * i) * fade * (1 - gone * 0.6), 40 - i * 4)
	for i in 9:   # words that break up
		var k := clampf(c.t / 0.5, 0, 1)
		var a: float = c.a + wide * (_own(i * 3 + 1) - 0.5) * 0.9
		var q: Vector2 = c.pos + Vector2.from_angle(a) * c.r * minf(1, k * 1.5) * (0.35 + 0.6 * _own(i * 7))
		w.ink.line(q, q + Vector2.from_angle(a + PI / 2) * (26 - 16 * k), 5, pale, fade * 0.9, 56 + 26 * _own(i * 5))

# ---------------------------------------------------------------- Interdict

## The ground under the ban: a great cross, and a ring of candles that burn down the time it has left.
func _ban(z: Dictionary) -> void:
	var left: float = z.t - w.blend * Game.STEP
	var age: float = z.dur - left
	var up := clampf(age / 0.22, 0, 1)
	up = up * up * (3 - 2 * up)
	var a := up * clampf(left * 3, 0, 1)
	var edge := Sides.area(z.team, z.src.id)
	var c := Sides.of(z.team, VIOLET)
	var deep := Sides.of(z.team, DEEP)
	var ink := w.ink
	ink.disc(z.pos, z.r, deep, 0.30 * a, 2.5)
	w.marks.reach(z.pos, z.r, edge, 0.95 * a, 0, 0, 7)
	ink.ring(z.pos, z.r * 0.80, 5, c, 0.65 * a, 3.2)
	ink.dashes(z.pos, z.r * 0.745, 15, c, 0.55 * a, w.clock * 0.05, 40)
	var beat := 0.5 + 0.5 * sin(w.clock * 3.2)
	var hub: Vector2 = z.pos + Vector2(0, -z.r * 0.14)   # a Latin cross, with arms that flare
	var big := lerpf(1.35, 1.0, up)
	for arm in [[Vector2(0, -1), 0.44], [Vector2(0, 1), 0.72], [Vector2(-1, 0), 0.46], [Vector2(1, 0), 0.46]]:
		var tip: Vector2 = hub + arm[0] * arm[1] * z.r * big
		ink.line(hub, tip, 24, c, (0.50 + 0.12 * beat) * a, 3.6, 58)
		ink.line(hub, tip - arm[0] * 9, 8, Sides.of(z.team, PALE), (0.62 + 0.2 * beat) * a, 4.0, 34)
	for i in 3:   # whatever is said in there sinks into the ground
		var k := fmod(w.clock * 0.55 + i / 3.0, 1.0)
		ink.ring(z.pos, z.r * (1 - 0.86 * k), 4, c, 0.5 * sin(k * PI) * a, 5)
	if not rings.has(z.id):
		var nodes := []
		for i in CANDLES:
			var f := Node3D.new()
			f.add_child(Figures._sculpted("res://models/jacinto_candle.glb", TALL, null, Color.WHITE, true))
			f.rotation.y = i * 1.7
			add_child(f)
			Figures.dye(f, z.team)
			nodes.append(f)
		rings[z.id] = { nodes = nodes, lit = CANDLES }
	var ring: Dictionary = rings[z.id]
	var burning := ceili(clampf(left / z.dur, 0, 1) * CANDLES)
	for i in CANDLES:
		var p: Vector2 = z.pos + Vector2.from_angle(-PI / 2 + TAU * i / CANDLES) * (z.r - 16)
		var f: Node3D = ring.nodes[i]
		f.visible = w.in_view(p, 120)
		var k := clampf((age - i * 0.012) / SETTLE, 0, 1)
		var pop := 1 + 0.35 * sin(k * PI) * (1 - k)
		f.scale = Vector3.ONE * maxf(k * pop, 0.02) * clampf(left * 5, 0.02, 1)
		f.position = Vector3(p.x, 0, p.y)
		if not f.visible:
			continue
		if i < burning:
			var own := _own(i * 5 + z.id)
			var high := (40 + 7 * sin(w.clock * 9 + i * 2.1)) * k
			cards._put(Transform3D(Basis.from_scale(Vector3(high * 0.66, 1, high)), Vector3(p.x, WICK, p.y)), Sides.mark(z.team, Color.WHITE), 1, Color(own * 0.99, 0.95, 0.06 * sin(w.clock * 2 + i), 0))
			cards._put(Transform3D(Basis.from_scale(Vector3(96, 1, 96) * k), Vector3(p.x, WICK + 12, p.y)), Sides.of(z.team, Color("ffb35a")), 0.34, Color(1, 1, 0, 0))
		elif i < ring.lit:   # it has just gone out
			w.puff(Vector2(p.x, p.y), WICK + 6, null, 4, Color("8d8a96"), 60, 9, 0.9, true)
	ring.lit = burning

# ---------------------------------------------------------------- on whoever it happens to

## Silenced: a band that closes round the head, at the height of the mouth. Overlay draws the sign beside their name. It can come from anyone who silences.
func _silent(h: Unit) -> void:
	var p := w.at(h)
	var team := 1 - h.team
	var c := Sides.mark(team, VIOLET)
	var a := clampf(h.mute * 5, 0, 1)
	var high := w.height_of(h) * 0.9
	for i in 3:
		w.ink.arc(p, 35, 43, w.clock * 2.6 + i * TAU / 3, 1.5, c, 0.95 * a, high)
	w.ink.ring(p, 39, 2.5, Sides.of(team, PALE), 0.7 * a, high + 1)
	w.ink.ring(p, h.r * 1.5 + 12, 4, c, 0.6 * a, 5)

## Weakened: the strength drips off them.
func _weak(h: Unit) -> void:
	var p := w.at(h)
	var c := Sides.mark(1 - h.team, VIOLET)
	var high := w.height_of(h)
	for i in 6:
		var k := fmod(w.clock * 0.9 + _own(i * 3 + h.id), 1.0)
		var q := p + Vector2.from_angle(i * 2.39996 + h.id) * h.r * 0.9
		w.ink.line(q + Vector2(-9, -6), q + Vector2(0, 3), 4.5, c, 0.85 * sin(k * PI) * clampf(h.weak_t * 3, 0, 1), high * 0.8 * (1 - k) + 6)
		w.ink.line(q + Vector2(9, -6), q + Vector2(0, 3), 4.5, c, 0.85 * sin(k * PI) * clampf(h.weak_t * 3, 0, 1), high * 0.8 * (1 - k) + 6)

## Someone who has just used an ability, for the Jacinto who can make them pay for it, and how long he still can. Whoever plays his victim sees it too, when he is near.
func _caught(u: Unit) -> void:
	for h in w.g.heroes:
		if h.sub != "jacinto" or h.dead or h != w.me and (u != w.me or not w.shown(h) or h.pos.distance_to(u.pos) > 1100) or not w.g.caught_out(h, u):
			continue
		var p := w.at(u)
		var c := Sides.mark(h.team, VIOLET)
		var left: float = clampf(1 - (w.g.t - u.acted) / Game.gift(h, "window"), 0.001, 0.999)
		w.ink.wedge(p, u.r * 1.5 + 17, u.r * 1.5 + 25, -PI / 2, TAU * left, c, 0.95, 6)
		for i in 4:
			var d := Vector2.from_angle(PI / 4 + i * PI / 2)
			w.ink.line(p + d * (u.r * 1.5 + 44), p + d * (u.r * 1.5 + 30), 4, c, 0.95, 6, 13)
		return
