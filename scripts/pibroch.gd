class_name Pibroch
extends Node3D
## What MacCrimmon's piping looks like: the Skirl, the tunes that run out over the ground on a stave, the sword in its fairy hand, and the fairies who come and dance round whoever the Fairy Tune has bewildered.
## Reads the match and never changes it.

const LIME := Color("c4f24a")
const PALE := Color("f4ffd2")
const DEEP := Color("4f8f1e")
const GOLD := Color("ffc94d")
const BLOOM := Color("ee96f4")
const HAND := 127.0               ## how tall the sword with its hand is, next to his own model
const BACK := 0.26                ## how long it takes the sword to come back to him
const TALL := 92.0                ## a fairy
const COME := 0.42                ## how long they take to fly in, and to fly away
const DANCERS := { hero = 5 }     ## how many dance round somebody. Anyone not named here gets two
const LAP := 1.55                 ## how fast they go round, in radians a second

var w: World
var cards: Ink                    ## the light of the fairies
var rings := {}                   ## unit id -> { nodes, t, out, team, at, r }
var heard: Array[Dictionary] = [] ## tunes still ringing out: pos, r, t, team, key
var known := {}                   ## ids of the Fairy Tunes that have been drawn from their start
var flying := {}                  ## node of a sword in the air -> { id, pos, h, team, back }
var homing: Array[Dictionary] = []   ## swords on their way back: node, id, from, t, team
var bare := {}                    ## ids of the pipers whose sword is out
var teams := {}                   ## unit id -> whose tune took their bearings

func _init(world: World) -> void:
	w = world

func _ready() -> void:
	cards = Ink.new(preload("res://shaders/flame.gdshader"), 9)
	add_child(cards)

func clear() -> void:
	for id in rings:
		for n in rings[id].nodes:
			n.queue_free()
	for b in homing:
		b.node.queue_free()
	rings.clear()
	homing.clear()
	heard.clear()
	known.clear()
	flying.clear()
	bare.clear()
	teams.clear()

func frame(dt: float) -> void:
	cards.begin()
	cards.material_override.set_shader_parameter("noise", w.noise_tex)
	var on := {}
	for z in w.g.zones:
		if z.look == "tune":
			on[z.id] = true
			if not known.has(z.id) and w.growths._lit(z.pos):
				known[z.id] = true
				heard.append({ pos = z.pos, r = z.r, t = z.dur - z.t, team = z.team, key = "R", by = z.src.id })
	for id in known.keys():
		if not on.has(id):
			known.erase(id)
	for e in heard:
		e.t += dt
		match e.key:
			"W": _march(e)
			"E": _reel(e)
			"R": _tune(e)
	heard = heard.filter(func(e): return e.t < 1.1)
	for h in w.g.heroes:
		if h.dead or not w.shown(h) or not w.in_view(h.pos, 200):
			continue
		if h.march > 0:
			_marching(h)
		if h.reel > 0:
			_reeling(h)
	_swords(dt)
	_fairies(dt)
	cards.end()

func _own(i: float) -> float:
	return fposmod(i * 0.61803 + 0.13, 1.0)

# ---------------------------------------------------------------- the music

## A note as they were written then: a lozenge with its stem. It lies on the air, facing you. lean: how far it is tipped, in radians.
func note(p: Vector2, s: float, c: Color, a: float, h: float, lean := 0.0) -> void:
	var x := Vector2.from_angle(lean)
	var y := Vector2(x.y, -x.x)
	w.ink.line(p - x * s * 0.62, p, 0, c, a, h, s * 1.15)
	w.ink.line(p, p + x * s * 0.62, s * 1.15, c, a, h, 0)
	w.ink.line(p + y * s * 0.3, p + y * s * 2.4, maxf(2.6, s * 0.17), c, a, h)

## Five lines round a place, with the tune written on them. r: the outermost. turn: how far it has gone round.
func stave(p: Vector2, r: float, c: Color, ink: Color, a: float, turn: float, notes: int, gap := 13.0, size := 15.0) -> void:
	if r < gap * 5:
		return
	for i in 5:
		w.ink.ring(p, r - i * gap, 2.6, c, a * 0.75, 5)
	for i in notes:
		var at := TAU * (i + 0.35 * _own(i * 3)) / notes + turn
		var hop := 10 + 16 * absf(sin(w.clock * 9 + i * 1.7))
		note(p + Vector2.from_angle(at) * (r - gap * (0.5 + floorf(_own(i * 7) * 7) / 2)), size, ink, a, hop, 0.25 * sin(i * 2.1))

## He plays a tune for his own side. It runs out as far as it can be heard.
func play(e: Dictionary) -> void:
	heard.append({ pos = e.pos, r = e.r, t = 0.0, team = e.team, key = e.key, by = e.id })

## Battle March: two beats of a drum one after the other, in gold, and spear points that look outward.
func _march(e: Dictionary) -> void:
	var c := Sides.of(e.team, GOLD)
	var pale := Sides.of(e.team, Color("fff1c4"))
	for beat in 2:
		var k := clampf((e.t - beat * 0.17) / 0.42, 0, 1)
		if k <= 0:
			continue
		var r: float = e.r * (1 - pow(1 - k, 2.4))
		var a := clampf((1.0 - beat * 0.17 - e.t) / 0.5, 0, 1) * (1.0 - 0.35 * beat)
		w.ink.ring(e.pos, r, 15 - 9 * k, c, 0.9 * a, 5)
		if beat == 0:
			w.ink.disc(e.pos, r, c, 0.10 * a, 3)
			stave(e.pos, r - 20, c, pale, a, 0.25 * e.t, 14, 12, 15)
		for i in 16:
			var d := Vector2.from_angle(TAU * (i + 0.5 * beat) / 16)
			w.ink.line(e.pos + d * (r - 34), e.pos + d * (r + 20), 17, pale if beat == 0 else c, 0.85 * a, 7, 0)

## Quick Reel: lime ribbons that whirl out, and notes flung off them.
func _reel(e: Dictionary) -> void:
	var k := clampf(e.t / 0.5, 0, 1)
	var far := 1 - pow(1 - k, 2.2)
	var a := clampf((0.85 - e.t) / 0.45, 0, 1)
	var c := Sides.of(e.team, LIME)
	var pale := Sides.of(e.team, PALE)
	w.ink.disc(e.pos, e.r * far, c, 0.08 * a, 3)
	w.ink.ring(e.pos, e.r * far, 5, c, 0.85 * a, 5)
	for i in 9:
		var r: float = e.r * far * (0.32 + 0.66 * _own(i * 5))
		var turn := w.clock * (5.5 - 2.0 * _own(i)) + i * 2.4
		w.ink.arc(e.pos, maxf(2, r - 11 + 6 * k), r, turn, 1.5, pale if i % 3 == 0 else c, 0.85 * a, 6 + i * 5)
		note(e.pos + Vector2.from_angle(turn + 1.6) * r, 14, pale, a, 24 + i * 5, sin(turn))

## The Fairy Tune: the stave itself spreads out, in the two colours of the fairies, and the ground inside it is no longer quite of this world.
func _tune(e: Dictionary) -> void:
	var speed: float = Data.PIPER.tune
	var long: float = e.r / speed
	var r := minf(e.r, e.t * speed)
	var a := clampf(1 - (e.t - long) / 0.4, 0, 1)
	if a <= 0:
		return
	var c := Sides.of(e.team, LIME)
	var pink := Sides.of(e.team, BLOOM)
	var edge := Sides.area(e.team, e.by)
	if e.t < long:
		w.marks.reach(e.pos, e.r, edge, 0.8 * a, 0, 0, 5)
	w.ink.disc(e.pos, r, Sides.of(e.team, DEEP), 0.30 * a, 2.5)
	stave(e.pos, r, c, Sides.of(e.team, PALE), a, 0.9 * e.t, 18, 15, 19)
	w.ink.ring(e.pos, r + 9, 11, c, 0.95 * a, 6)
	w.ink.ring(e.pos, maxf(2, r - 92), 7, pink, 0.8 * a, 5)
	for i in 12:   # what was in the music: sparks that wind inward behind the front
		var own := _own(i * 3)
		var turn := i * 2.39996 - w.clock * (1.5 + own)
		var at := r * (0.25 + 0.62 * own)
		w.ink.arc(e.pos, maxf(1, at - 8), at, turn, -0.9, pink if i % 2 else c, 0.7 * a, 7 + 3 * i)
		_light(e.pos + Vector2.from_angle(turn) * at, 20 + 50 * own, 34, pink if i % 2 else c, 0.85 * a, e.team)

## A point of light. size: how far its glow goes.
func _light(p: Vector2, h: float, size: float, c: Color, a: float, _team := 0) -> void:
	cards._put(Transform3D(Basis.from_scale(Vector3(size, 1, size)), Vector3(p.x, h, p.y)), c, 1, Color(1, a, 0, 0))
	cards._put(Transform3D(Basis.from_scale(Vector3(size, 1, size) * 0.24), Vector3(p.x, h, p.y)), c.lightened(0.55), 1, Color(2, a, 0, 0))

## The Skirl in the air: a shriek that can be seen, one curved wave behind the other, and a few notes torn off.
func skirl(p: Dictionary, q: Vector2, back: Vector2, h: float) -> void:
	var c := Sides.of(p.team, LIME)
	var pale := Sides.of(p.team, PALE)
	var wide: float = p.r + 12
	var grow := clampf((w.clock - p.born) / 0.12, 0.25, 1)
	w._tail(q, back, 300 * grow, wide * 1.5, Sides.of(p.team, DEEP), 0.34, 4)
	for i in 7:
		var far := 1.5 + 0.25 * i                         # how flat this wave is
		var r := wide * far
		var half := asin(minf(0.98, (0.98 - 0.075 * i) / far))
		var mid := q + back * (i * 34.0 * grow + r - 22)
		var shake := 5 * sin(w.clock * 55 + i * 2.0)
		w.ink.wedge(mid, r - (15 - i * 1.6), r + shake * 0.4, (-back).angle() - half, half * 2, pale if i == 0 else c, (1.0 - 0.125 * i), h - i * 7)
	for i in 5:
		var k := fmod(w.clock * 2.6 + _own(i * 3), 1.0)
		note(q + back * (40 + 250 * k) + back.orthogonal() * (_own(i * 7) - 0.5) * wide * 2.1 * (0.5 + k), 16 * (1 - 0.4 * k), pale, (1 - k) * 0.95, h + 20 + 40 * k, 0.6 * sin(w.clock * 12 + i))

# ---------------------------------------------------------------- what it does to his friends

## A Battle March in somebody's legs: a gold ring that keeps time, and the notes that go round with them.
func _marching(u: Unit) -> void:
	var p := w.at(u)
	var c := Sides.of(u.team, GOLD)
	var a := clampf(u.march * 2.5, 0, 1)
	var beat := 1 - fmod(w.clock * 2.2, 1.0)
	w.ink.ring(p, u.r * 1.5 + 15 + 9 * (1 - beat), 5 * beat + 1.5, c, 0.85 * a * beat + 0.1, 5)
	for i in 4:
		var turn := floorf(w.clock * 2.2) * 0.35 + 0.35 * smoothstep(0.0, 0.35, 1 - beat) + i * TAU / 4
		note(p + Vector2.from_angle(turn) * (u.r * 1.5 + 22), 11, Sides.of(u.team, Color("ffe9a8")), 0.95 * a, 12 + 20 * beat * (1 - beat) * 4)

## A Quick Reel: ribbons at their heels, fewer as it fades.
func _reeling(u: Unit) -> void:
	var p := w.at(u)
	var k := clampf(u.reel / Data.PIPER.reel_time, 0, 1)
	var c := Sides.of(u.team, LIME)
	var back := -u.vel.normalized() if u.vel.length() > 40 else Vector2.ZERO
	for i in 3:
		w.ink.arc(p, u.r * 1.5 + 9 + i * 7, u.r * 1.5 + 14 + i * 7, w.clock * (7 - i) + i * 2.1, 1.7, c if i else Sides.of(u.team, PALE), 0.9 * k, 7 + 13 * i)
	if back == Vector2.ZERO:
		return
	for i in 4:
		var off := back.orthogonal() * (i - 1.5) * 15
		var sway := back.orthogonal() * 9 * sin(w.clock * 17 + i * 1.9)
		w.ink.line(p + off + back * (90 + 110 * k) + sway, p + off + back * 16, 0, c if i % 2 else Sides.of(u.team, PALE), 0.75 * k, 22 + 26 * (i % 3), 9)
	var n := fmod(w.clock * 2.2 + u.id * 0.3, 1.0)
	note(p + back * (40 + 120 * n) + back.orthogonal() * 24 * sin(n * 6), 13, Sides.of(u.team, PALE), (1 - n) * k, 40 + 30 * n, 0.5 * sin(w.clock * 9))

# ---------------------------------------------------------------- the third hand

## The sword in its fairy hand, for one shot of it.
static func sword() -> Node3D:
	var n := Node3D.new()
	var inner := Figures._sculpted("res://models/piper_hand.glb", HAND, null, Color.WHITE, true)
	inner.basis = Basis(Vector3.BACK, -PI / 2) * inner.basis   # it was sculpted with the blade upward
	inner.position = Vector3(-36, 0, 0)
	var turn := Node3D.new()
	turn.add_child(inner)
	n.add_child(turn)
	return n

## It flies at somebody point first, and strikes as it gets there.
func hand(p: Dictionary, q: Vector2, back: Vector2, h: float) -> void:
	var far: float = clampf(q.distance_to(p.homing.pos) / p.d0, 0, 1) if p.has("homing") else 1.0
	p.node.rotation = Vector3(0, -p.a, 0)
	p.node.get_child(0).rotation = Vector3(0.5 * sin(far * 5), 0, 0.75 * smoothstep(0.0, 0.4, far) - 0.35)
	w._tail(q, back, 150, 34, Sides.of(p.team, DEEP), 0.45, h - 6)
	for i in 3:
		w.ink.line(q + back * (120 + 30 * i) + back.orthogonal() * 16 * sin(w.clock * 19 + i * 2.1), q + back * 30, 0, Sides.of(p.team, LIME if i else PALE), 0.75, h + 6 * i, 11)
	_light(q + back * 34, h, 70, Sides.of(p.team, LIME), 0.55)

## The sword is with him, in the air, or on its way back. He has only one.
func _swords(dt: float) -> void:
	var now := {}
	var out := {}
	for p in w.g.projs:
		if p.look == "hand" and p.has("node"):
			now[p.node] = true
			out[p.src.id] = true
			flying[p.node] = { id = p.src.id, pos = Vector2(p.node.position.x, p.node.position.z), h = p.node.position.y, team = p.team, a = p.a, seen = p.node.visible }
	for n in flying.keys():
		if not now.has(n):
			var f: Dictionary = flying[n]
			flying.erase(n)
			if f.seen and not out.has(f.id):
				var back := sword()
				add_child(back)
				Figures.dye(back, f.team)
				homing.append({ node = back, id = f.id, from = Vector3(f.pos.x, f.h, f.pos.y), t = 0.0, team = f.team, a = f.a })
	for b in homing:
		b.t += dt
		var f = w.figures.get(b.id)
		var k := clampf(b.t / BACK, 0, 1)
		b.node.visible = f is Figure and f.visible and not out.has(b.id)
		if f is Figure and not out.has(b.id):
			out[b.id] = true
			var to: Vector3 = f.palm()
			var at: Vector3 = b.from.lerp(to, k * k * (3 - 2 * k)) + Vector3(0, 46 * sin(k * PI), 0)
			b.node.position = at
			b.node.rotation = Vector3(0, -b.a, 0)
			b.node.get_child(0).rotation = Vector3(0, 0, lerpf(-0.3, PI / 2, k))
			w.ink.line(Vector2(b.from.x, b.from.z), Vector2(at.x, at.z), 0, Sides.of(b.team, LIME), 0.5 * (1 - k), at.y, 12)
			_light(Vector2(at.x, at.z), at.y, 60, Sides.of(b.team, LIME), 0.5)
		if k >= 1:
			b.node.queue_free()
	homing = homing.filter(func(b): return b.t < BACK)
	for h in w.g.heroes:
		if h.sub == "piper":
			var f = w.figures.get(h.id)
			if f is Figure and (out.has(h.id) or bare.has(h.id)):
				f.disarm(out.has(h.id))
				if out.has(h.id):
					bare[h.id] = true
				else:
					bare.erase(h.id)

# ---------------------------------------------------------------- the fairies

## Somebody has lost their bearings to a tune of that side.
func astray(e: Dictionary) -> void:
	teams[e.id] = e.team
	w.puff(e.pos, 90, null, 10, Sides.of(e.team, LIME), 240, 6, 0.6)
	w.puff(e.pos, 120, null, 8, Sides.of(e.team, BLOOM), 200, 6, 0.7)

func _fairies(dt: float) -> void:
	for u in w.g.units:
		if u.lost > 0 and not u.dead and u.kind != "struct" and w.shown(u) and w.in_view(u.pos, 260):
			if not rings.has(u.id):
				var team: int = teams.get(u.id, 1 - u.team if u.team < 2 else maxi(Sides.mine, 0))
				rings[u.id] = { nodes = _dancers(DANCERS.get(u.kind, 2), u.id, team), t = 0.0, out = 0.0, team = team, at = w.at(u), r = u.r, high = w.height_of(u) }
			var mine: Dictionary = rings[u.id]
			mine.out = 0.0
			mine.at = w.at(u)
			mine.left = u.lost
		elif rings.has(u.id) and rings[u.id].out <= 0:
			rings[u.id].out = 0.0001
	for id in rings.keys():
		var c: Dictionary = rings[id]
		c.t += dt
		if c.out > 0 or not w.g.units.any(func(u): return u.id == id):
			c.out += dt
		if c.out >= COME:
			for n in c.nodes:
				n.queue_free()
			rings.erase(id)
			teams.erase(id)
			continue
		_dance(c, id)

func _dancers(n: int, id: int, team: int) -> Array:
	var out := []
	for i in n:
		var f := Node3D.new()
		f.add_child(Figures._sculpted("res://models/piper_fairy_%d.glb" % ((i + id) % 2), TALL, null, Color.WHITE, true))
		add_child(f)
		Figures.dye(f, team, 0.7)
		for p: AnimationPlayer in f.find_children("*", "AnimationPlayer", true, false):
			for a in p.get_animation_list():
				p.get_animation(a).loop_mode = Animation.LOOP_LINEAR
				p.play(a)
				p.seek(_own(i * 3 + id) * 1.1)
				p.speed_scale = 1.0 + 0.25 * _own(i * 5)
		out.append(f)
	return out

## Round and round, in toward the middle and out again, as in a ring dance. They come from every side, and when it is over they fly up and away.
func _dance(c: Dictionary, id: int) -> void:
	var n: int = c.nodes.size()
	var come := 1 - pow(1 - clampf(c.t / COME, 0, 1), 3)
	var go := clampf(c.out / COME, 0, 1)
	var a := come * (1 - go)
	var lime := Sides.of(c.team, LIME)
	var pink := Sides.of(c.team, BLOOM)
	var step := sin(w.clock * 2.8 + id)
	var wide: float = c.r + 56 + 11 * step + 190 * (1 - come) + 120 * go
	var turn: float = w.clock * LAP + id + 1.6 * (1 - come)
	w.ink.disc(c.at, c.r + 62, Sides.of(c.team, DEEP), 0.34 * a, 3)          # the ring they have trodden in the grass
	w.ink.ring(c.at, c.r + 62, 5, lime, 0.75 * a, 4)
	w.ink.dashes(c.at, c.r + 76, 6, pink, 0.8 * a, -w.clock * 0.13, 14)
	for i in n:
		var f: Node3D = c.nodes[i]
		var at := turn + TAU * i / n
		var p: Vector2 = c.at + Vector2.from_angle(at) * wide
		var hop := absf(sin(w.clock * 5.6 + i * 1.3))
		var h: float = 10 + 20 * hop + 110 * (1 - come) * (1 - 0.5 * _own(i)) + 190 * go * go
		f.position = Vector3(p.x, h, p.y)
		f.rotation = Vector3(0, -(at + PI / 2 + 0.55 + 0.5 * sin(w.clock * 2.8 + i)), 0.10)   # along the ring, and half toward the middle
		f.scale = Vector3.ONE * maxf(0.02, (0.35 + 0.65 * come) * (1 - go))
		var hue := pink if i % 2 else lime
		cards._put(Transform3D(Basis.from_scale(Vector3(120, 1, 120)), Vector3(p.x, h + 36, p.y)), hue, 1, Color(1, 0.16 * a, 0, 0))
		for j in 5:   # fairy dust behind them
			var k := (j + fmod(w.clock * 6, 1.0)) / 5.0
			var q: Vector2 = c.at + Vector2.from_angle(at - 0.16 - 0.62 * k) * (wide + 9 * sin(w.clock * 7 + j * 2 + i))
			cards._put(Transform3D(Basis.from_scale(Vector3(17, 1, 17) * (1.1 - k)), Vector3(q.x, h + 50 - 34 * k + 10 * sin(j * 2.4 + i), q.y)), (lime if (i + j) % 2 else pink).lightened(0.3), 1, Color(2, a * (1 - k), 0, 0))
