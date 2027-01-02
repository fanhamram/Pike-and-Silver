class_name Powder
extends Node3D
## What Corvino's musket and his powder do: the flame and smoke at the muzzle, balls that glance off one enemy to the next, the smoke pot and its cloud,
## the flash that blinds, and the blessed ball. Reads the match and never changes it.

const LIGHT := Color("cdb8ff")     ## the hem of everything he blesses or sets off, violet round a heart of cream
const CREAM := Color("fff3d6")
const LEAD := Color("e9dcc4")
const SMOKE := Color("a9a6ad")
const FIRE := Color("ffb45a")
const MUZZLES := [Vector3(0.045, 1.25, 0.0), Vector3(-0.005, 1.25, 0.0)]   ## the mouths of the two barrels, as his Weapon bone has them: the upper one fires first

static var puffs: Array[Vector4] = []   ## where the puffs of a cloud lie: x and y from -1 to 1, how large, how high. The far ones first, so that the near ones are drawn over them

var w: World
var whose := 0
var cards: Ink
var pots := {}                       ## zone id -> the pot in the air
var bursts: Array[Dictionary] = []   ## what flares once and goes: { k, pos, h, t, time, team ... }

func _init(world: World) -> void:
	w = world
	if puffs.is_empty():
		for i in 30:
			var r := sqrt((i + 0.5) / 30.0)
			var d := Vector2.from_angle(i * 2.39996) * r
			puffs.append(Vector4(d.x, d.y, 0.82 + 0.34 * Flames._own(i * 3), Flames._own(i * 7 + 2)))
		puffs.sort_custom(func(a, b): return a.y < b.y)

func _ready() -> void:
	cards = Ink.new(preload("res://shaders/powder.gdshader"), 10)
	add_child(cards)

func clear() -> void:
	for id in pots:
		pots[id].queue_free()
	pots.clear()
	bursts.clear()

# ---------------------------------------------------------------- the brushes. The kinds are listed in shaders/powder.gdshader

func _card(kind: int, p: Vector2, h: float, size: Vector2, c: Color, a: float, own := 0.0, much := 1.0, k := 0.0) -> void:
	cards._put(Transform3D(Basis.from_scale(Vector3(size.x, 1, size.y)), Vector3(p.x, h, p.y)), c, a, Color(kind + fposmod(own, 0.999), clampf(much, 0, 1), k, 0))

func smoke(p: Vector2, h: float, size: float, a: float, own: float, turn := 0.0, c := SMOKE) -> void:
	_card(0, p, h, Vector2(size, size), c, a, own, 1, turn)

func shine(p: Vector2, h: float, r: float, c: Color, a: float) -> void:
	_card(1, p, h, Vector2(r, r) * 2, Sides.of(whose, c), a)

func speck(p: Vector2, h: float, r: float, c: Color, a: float) -> void:
	_card(2, p, h, Vector2(r, r) * 2, Sides.of(whose, c), 1, 0, a)

func star(p: Vector2, h: float, r: float, c: Color, k: float, own: float, a := 1.0) -> void:
	_card(3, p, h, Vector2(r, r) * 2, Sides.of(whose, c), 1, own, a, k)

func cross(p: Vector2, h: float, r: float, k: float, a := 1.0) -> void:
	_card(5, p, h, Vector2(r, r) * 2, Sides.of(whose, LIGHT), 1, 0, a, k)

func halo(p: Vector2, h: float, r: float, a: float) -> void:
	_card(7, p, h, Vector2(r, r) * 2, Sides.of(whose, LIGHT), 1, 0, a)

## A streak with its head at p, trailing back along `back`.
func streak(p: Vector2, h: float, back: Vector2, long: float, wide: float, a: float, own := 0.0, c := LIGHT) -> void:
	var z := Vector3(back.x, 0, back.y) * long
	cards._put(Transform3D(Basis(Vector3(-back.y, 0, back.x) * wide, Vector3.UP, z), Vector3(p.x, h, p.y) + z * 0.5), Sides.of(whose, c), 1, Color(6 + fposmod(own, 0.999), clampf(a, 0, 1), 0, 0))

# ---------------------------------------------------------------- what the match tells

## Where a barrel ends now.
func muzzle(id: int, p: Vector2, a: float, second := false) -> Vector3:
	var f = w.figures.get(id)
	if f is Figure and f.visible:
		for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
			var b := Figure.weapon(s)
			if b >= 0:
				return s.global_transform * (s.get_bone_global_pose(b) * (MUZZLES[1] if second else MUZZLES[0]))
	var q := p + Vector2.from_angle(a) * 130
	return Vector3(q.x, 110, q.y)

## One or both barrels go off. big: 1 for a single shot.
func fire(e: Dictionary, big := 1.0, blessed := false) -> void:
	var m := muzzle(e.id, e.pos, e.a, e.get("again", false))
	bursts.append({ k = "fire", team = e.team, pos = Vector2(m.x, m.z), h = m.y, a = e.a, big = big, blessed = blessed, own = randf(), t = 0.0, time = 1.15 + 0.35 * big })

## A ball glances off somebody toward `to`.
func bounce(e: Dictionary) -> void:
	bursts.append({ k = "glance", team = e.team, pos = e.pos, to = e.to, h = 80.0, a = e.a, look = e.look, n = e.n, own = randf(), t = 0.0, time = 0.45 if e.look == "blessed" else 0.24 })

func bless(e: Dictionary) -> void:
	bursts.append({ k = "bless", team = e.team, pos = e.pos, h = 120.0, n = e.n, own = randf(), t = 0.0, time = 0.6 })

func flash(e: Dictionary) -> void:
	bursts.append({ k = "flash", team = e.team, pos = e.pos, h = 70.0, a = e.a, own = randf(), t = 0.0, time = 1.3 })

func frame(dt: float) -> void:
	cards.begin()
	cards.material_override.set_shader_parameter("noise", w.noise_tex)
	var on := {}
	for z in w.g.zones:
		if not z.look in ["pot", "smoke"] or not w.in_view(z.pos, z.r + 200) or not w.growths._lit(z.pos):
			continue
		whose = z.team
		if z.look == "pot":
			on[z.id] = true
			_pot(z)
		else:
			_cloud(z)
	for id in pots.keys():
		if not on.has(id):
			pots[id].queue_free()
			pots.erase(id)
	for h in w.g.heroes:
		if h.dead or not w.shown(h) or not w.in_view(h.pos, 100):
			continue
		if h.blind_t > 0:
			whose = 1 - h.team
			_dazed(h)
		if h.sub == "corvino" and h.cast and h.cast.key == "R":
			whose = h.team
			_praying(h)
	for p in w.g.projs:
		if p.look == "blessed" and p.has("node") and p.node.visible:
			whose = p.team
			_holy(p)
	for b in bursts:
		b.t += dt
		whose = b.team
		call("_" + b.k, b, clampf(b.t / b.time, 0, 1))
	bursts = bursts.filter(func(b): return b.t < b.time)
	w.clockwork.frame(dt)  # Kalthoff's powder is painted with the same brushes
	w.gunnery.frame(dt)    # and Griet's
	cards.end()

# ---------------------------------------------------------------- what flares and goes

func _fire(b: Dictionary, k: float) -> void:
	var d := Vector2.from_angle(b.a)
	var hot := clampf(b.t / 0.13, 0, 1)
	var flare: Color = LIGHT if b.blessed else FIRE
	if hot < 1:
		shine(b.pos + d * 20, b.h, 120 * b.big, flare, 0.8 * (1 - hot))
		star(b.pos + d * 18 * b.big, b.h, 62 * b.big, flare, hot, b.own)
		streak(b.pos + d * (40 + 95 * hot) * b.big, b.h, -d, 120 * b.big, 42 * b.big * (1 - hot * 0.6), 1 - hot * hot, b.own, flare)
	for i in int(3 + 3 * b.big):  # the smoke rolls on a little way after the ball, and hangs
		var own := Flames._own(i * 5 + b.own * 9)
		var far: float = (1 - pow(1 - k, 3)) * (4 + 30 * i * (0.7 + 0.5 * own)) * b.big
		var q: Vector2 = b.pos + d * far + d.orthogonal() * (own - 0.5) * 70 * b.big * k
		smoke(q, b.h + 46 * k * own, (34 + 62 * sqrt(k)) * (0.7 + 0.5 * own) * (0.5 + 0.5 * b.big), 0.62 * pow(1 - k, 1.3) * smoothstep(0, 0.04, k), own, (own - 0.5) * 2.4 * k, Color("c6c2ca"))

func _glance(b: Dictionary, k: float) -> void:
	var d := Vector2.from_angle(b.a)
	if b.look == "blessed":  # the way it went stays lit for a moment
		var far: float = b.pos.distance_to(b.to)
		var gone := minf(1, b.t * Data.CORVINO.stray / maxf(far, 1))
		w.ink.line(b.pos, b.pos + d * far * gone, 15 * (1 - k), Sides.of(whose, LIGHT), 0.55 * (1 - k), b.h)
		w.ink.line(b.pos, b.pos + d * far * gone, 5 * (1 - k), Sides.of(whose, CREAM), 0.9 * (1 - k), b.h + 1)
		return
	star(b.pos, b.h, 34 if b.look == "stray" else 50, LIGHT, k, b.own)
	for i in 5:
		var q := Vector2.from_angle(b.a + (Flames._own(i + b.own * 7) - 0.5) * 1.5) * (20 + 75 * k) * (0.6 + 0.6 * Flames._own(i * 3))
		speck(b.pos + q, b.h + 14 * sin(k * PI), 5.5 * (1 - k * 0.6), CREAM if i % 2 else LIGHT, 1 - k)

## A cross of light stands over each one the blessed ball strikes, taller every time.
func _bless(b: Dictionary, k: float) -> void:
	var s: float = 78 + 17 * b.n
	shine(b.pos, 70, s * 1.5, LIGHT, 0.75 * (1 - k))
	w.ink.ring(b.pos, 30 + s * 0.9 * sqrt(k), 9 * (1 - k), Sides.mark(whose, LIGHT), 0.95 * (1 - k), 5)
	cross(b.pos, b.h + 26 * k, s, k)
	for i in 7:
		var own := Flames._own(i * 3 + b.own * 11)
		speck(b.pos + Vector2.from_angle(i * 2.39996) * s * (0.25 + 0.65 * k) * (0.5 + 0.7 * own), 40 + 130 * k * own, 6 * (1 - 0.6 * k), CREAM if i % 2 else LIGHT, 1 - k)

## The powder in his hand goes up all at once, and the light of it is thrown over everyone in front of him.
func _flash(b: Dictionary, _k: float) -> void:
	var a: Dictionary = Data.HEROES.corvino.abilities.E
	var d := Vector2.from_angle(b.a)
	var q: Vector2 = b.pos + d * 48
	var c := Sides.of(whose, LIGHT)
	var k := clampf(b.t / 0.42, 0, 1)
	if k < 1:
		var r: float = a.range
		var x := d.orthogonal() * r * 2
		var z := -d * r * 2
		cards._put(Transform3D(Basis(Vector3(x.x, 0, x.y), Vector3.UP, Vector3(z.x, 0, z.y)), Vector3(b.pos.x, 34, b.pos.y)), c, 1, Color(4 + b.own * 0.99, 1, k, a.arc / 2))
		w.ink.wedge(b.pos, r - 7, r, b.a - a.arc / 2, a.arc, Sides.mark(whose, LIGHT), 0.8 * (1 - k), 5)
		shine(q, 110, 210 * (1 - 0.4 * k), LIGHT, 1.0 - k)
		star(q, 112, 105, LIGHT, clampf(b.t / 0.26, 0, 1), b.own)
		for i in 16:
			var own := Flames._own(i * 3 + b.own * 13)
			speck(b.pos + Vector2.from_angle(b.a + (own - 0.5) * a.arc) * r * (0.2 + 0.75 * Flames._own(i * 7 + 3)) * (0.35 + 0.65 * sqrt(k)), 60 + 60 * Flames._own(i) * (1 - k), 6.5 * (1 - 0.7 * k), CREAM if i % 3 else LIGHT, 1 - k)
	var s := clampf(b.t / b.time, 0, 1)
	for i in 5:
		var own := Flames._own(i * 5 + b.own * 9)
		smoke(q + Vector2.from_angle(b.a + (own - 0.5) * 2) * (16 + 60 * s), 104 + 70 * s * (0.5 + own), (48 + 70 * sqrt(s)) * (0.7 + 0.5 * own), 0.7 * pow(1 - s, 1.3), own, (own - 0.5) * 2 * s, Color("c6c2ca"))

# ---------------------------------------------------------------- what lasts

## The pot turns over and over on its way, its fuse spitting, and the ground shows where it will burst.
func _pot(z: Dictionary) -> void:
	if not pots.has(z.id):
		var n := Node3D.new()
		Figures.part(n, "smoke_pot", func(): return [Figures.P(Figures.ball(15, 10, 7), "5a4a44", Vector3.ZERO, Vector3.ZERO, Vector3(1, 0.92, 1)), Figures.P(Figures.cyl(7.5, 9.5, 7, 9), "6d5a50", Vector3(0, 15, 0)), Figures.P(Figures.ring(8.5, 2.2, 10), "8a7462", Vector3(0, 18.5, 0)), Figures.P(Figures.ring(14.8, 1.7, 12), "c8b184", Vector3(0, 2, 0)), Figures.L(Vector3(0, 18, 0), Vector3(5, 28, 0), 1.8, 1.4, "d8c79a")])
		add_child(n)
		pots[z.id] = n
	var t: float = z.t - w.blend * Game.STEP
	var k := clampf(1 - t / Data.CORVINO.flight, 0, 1)
	var p: Vector2 = z.from.lerp(z.pos, k)
	var h := lerpf(150, 12, k) + 250 * k * (1 - k)
	var n: Node3D = pots[z.id]
	n.position = Vector3(p.x, h, p.y)
	n.rotation = Vector3(0, -z.a, -k * 11)
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 0.9, k, w.clock * 0.02)
	var tip: Vector3 = n.transform * Vector3(5, 28, 0)
	shine(Vector2(tip.x, tip.z), tip.y, 34, FIRE, 0.7)
	for i in 5:
		speck(Vector2(tip.x, tip.z) - Vector2.from_angle(z.a) * i * 9 + Vector2(sin(w.clock * 40 + i * 2), cos(w.clock * 31 + i)) * 4, tip.y + 5 - i * 2, 4.6 - i * 0.6, FIRE if i % 2 else CREAM, 1 - i * 0.17)
	for i in 4:  # a thread of smoke behind it
		var q := k - 0.055 * (i + 1)
		if q > 0:
			smoke(z.from.lerp(z.pos, q), lerpf(150, 12, q) + 250 * q * (1 - q) + 8, 22 + 9 * i, 0.5 - 0.1 * i, i * 0.23, i)

## It rolls out from the pot, hangs for as long as it holds, and thins away. You can see into it, but not out of it.
func _cloud(z: Dictionary) -> void:
	var t: float = z.t - w.blend * Game.STEP
	var age: float = z.dur - t
	var out := 1 - pow(1 - clampf(age / 0.5, 0, 1), 3)
	var left := clampf(t / 0.7, 0, 1)
	var c := Sides.area(z.team, z.src.id)
	w.marks.reach(z.pos, z.r, c, 0.95 * clampf(t * 4, 0, 1), 0, 0, 7)
	w.ink.wedge(z.pos, z.r - 13, z.r - 7, -PI / 2, TAU * clampf(t / z.dur, 0, 1), c, 0.55, 4)
	for i in puffs.size():
		var q := puffs[i]
		var own := fposmod(i * 0.137 + z.id * 0.31, 1.0)
		var sway := Vector2(sin(w.clock * 0.55 + i * 1.7), cos(w.clock * 0.43 + i * 2.3)) * 16
		var at: Vector2 = z.pos + Vector2(q.x, q.y) * (z.r - 52) * out + sway * out
		var size: float = 152 * q.z * (0.35 + 0.65 * out) * (0.62 + 0.38 * left)
		smoke(at, 26 + 92 * q.w * out + 18 * (1 - left), size, 0.50 * left * minf(1, age * 9), own, sin(w.clock * 0.3 + i) * 0.5 + i)
	if age < 0.16:
		whose = z.team
		star(z.pos, 40, 92, FIRE, age / 0.16, 0.3)

## Light dances before the eyes of whoever is blinded.
func _dazed(h: Unit) -> void:
	var f = w.figures.get(h.id)
	var p := w.at(h)
	var at: Vector3 = f.head() if f is Figure and f.visible else Vector3(p.x, 150, p.y)
	var a := clampf(h.blind_t * 5, 0, 1)
	var q := Vector2(at.x, at.z)
	shine(q, at.y + 6, 62, LIGHT, 0.55 * a)
	for i in 7:
		var turn := w.clock * (2.6 + 0.5 * (i % 3)) * (1 if i % 2 else -1) + i * TAU / 7
		var r := 30.0 + 9 * sin(w.clock * 7 + i * 2)
		star(q + Vector2.from_angle(turn) * r, at.y + 8 + 14 * sin(w.clock * 5 + i * 1.9), 15, LIGHT, 0.2 + 0.25 * fposmod(w.clock * 3 + i * 0.37, 1.0), i * 0.13, a)

## While he prays a halo opens behind his head, and light runs up the barrels to the ball.
func _praying(h: Unit) -> void:
	var k: float = 1 - clampf((h.cast.t - w.blend * Game.STEP) / h.cast.dur, 0, 1)
	var f = w.figures.get(h.id)
	if not (f is Figure and f.visible):
		return
	var at: Vector3 = f.head()
	var open := smoothstep(0.08, 0.4, k)
	halo(Vector2(at.x, at.z - 14), at.y + 16, 62 * (0.5 + 0.5 * open), open * (1 - smoothstep(0.9, 1.0, k)))
	var m := muzzle(h.id, h.pos, h.face)
	var q := Vector2(m.x, m.z)
	shine(q, m.y, 40 + 70 * k, LIGHT, k)
	star(q, m.y, 16 + 26 * k, LIGHT, 0.2 + 0.1 * sin(w.clock * 20), 0.4, k)
	for i in 8:  # motes that are drawn in to it
		var s := fposmod(w.clock * 1.5 + Flames._own(i), 1.0)
		var d := Vector2.from_angle(i * 2.39996 + w.clock) * 80 * (1 - s)
		speck(q + d, m.y + (1 - s) * (40 * Flames._own(i * 3) - 50), 4.5, CREAM if i % 2 else LIGHT, sin(s * PI) * open)

# ---------------------------------------------------------------- the balls in the air

## The blessed ball itself: too bright to look at, in a small cross of its own, and sparks that fall behind.
func _holy(p: Dictionary) -> void:
	var at: Vector3 = p.node.position
	var q := Vector2(at.x, at.z)
	var back := -Vector2.from_angle(p.a)
	shine(q, at.y, 150, LIGHT, 0.95)
	cross(q, at.y + 8, 52, 0.2 + 0.05 * sin(w.clock * 30), 0.95)
	halo(q, at.y, 44, 0.8)
	for i in 9:
		var k := fposmod(w.clock * 2.2 + Flames._own(i), 1.0)
		speck(q + back * (20 + 210 * k) + back.orthogonal() * (Flames._own(i * 3) - 0.5) * 70 * k, at.y - 26 * k, 6 * (1 - 0.6 * k), CREAM if i % 2 else LIGHT, 1 - k)

## Called by World for each of his shots, in place of a plain trail.
func ball(p: Dictionary, q: Vector2, h: float, back: Vector2) -> void:
	whose = p.team
	match p.look:
		"lead":
			w._tail(q, back, 62, 8, Sides.of(whose, LIGHT), 0.5, h)
			w._tail(q, back, 40, 5, Sides.of(whose, CREAM), 0.85, h)
		"stray":
			w._tail(q, back, 95, 11, Sides.of(whose, LIGHT), 0.7, h)
			w._tail(q, back, 52, 5, Sides.of(whose, CREAM), 0.95, h)
		"pair":
			for s in [-13, 13]:
				var o: Vector2 = q + back.orthogonal() * s
				w._tail(o, back, 170, 20, Sides.of(whose, LIGHT), 0.55, h)
				w._tail(o, back, 105, 9, Sides.of(whose, CREAM), 0.95, h)
		"blessed":
			w._tail(q, back, 300, 58, Sides.of(whose, LIGHT), 0.45, h)
			w._tail(q, back, 190, 26, Sides.of(whose, CREAM), 0.85, h)
			w.ink.disc(q, 74, Sides.of(whose, LIGHT), 0.25, 4)
