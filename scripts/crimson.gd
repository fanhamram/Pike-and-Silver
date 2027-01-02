class_name Crimson
extends Node3D
## What goes on around Ruthven: the blood that comes to him, the flash of his blade, the bats, the glove he throws and the duel that follows, and the exchange of lives.
## His light is moonlight, and for an enemy it is red like everyone's. The blood is a dark wine, so that nobody on your side takes it for an enemy's work.
## Reads the match and never changes it.

const MOON := Color("dfe4ff")
const NIGHT := Color("6f78c8")       ## the same light where it is deep
const WINE := Color("7c1846")
const MIST := Color("aeb4cc")
const SPAN := 30.0                   ## how long one wing of a bat is
const MOST := 46                     ## bats in the air at once, over the whole map
const DROPS := 40
const SWAP := 0.75                   ## how long the two lives are on their way
const GLOVE := 31.0                  ## how tall the glove is, flat on its palm
const RIBS := 12

var w: World
var bats: Array[Dictionary] = []     ## node, p, v, t, life, beat, size
var drops: Array[Dictionary] = []    ## blood on its way: from, to (a unit), t, side, up
var cuts: Array[Dictionary] = []     ## his blade, as long as the eye still sees it: p, a, far, t, team, big
var glints: Array[Dictionary] = []   ## where it turned something aside
var swaps: Array[Dictionary] = []
var gloves: Array[Dictionary] = []   ## those that have hit somebody and lie on the ground
var leaps := {}                      ## hero id -> where his lunge began

static var wings := {}               ## the two wings and the body, by the colour of their edge
static var skin: StandardMaterial3D

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for l in [bats, gloves]:
		for b in l:
			b.node.queue_free()
	for l in [bats, drops, cuts, glints, swaps, gloves]:
		l.clear()
	leaps.clear()

# ---------------------------------------------------------------- bats

static func _wing(edge: Color, side: float) -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dark := Color("14101f")
	var web := Color("2b2340")
	# the arm in front, then the edge behind it, hollowed between the fingers
	var arm := [Vector2(2, 0.5), Vector2(9, 9), Vector2(13, 17), Vector2(3, SPAN)]
	var hem := [Vector2(-9, 0.5), Vector2(-5, 7), Vector2(-12, 12), Vector2(-4, 17), Vector2(-9, 23), Vector2(3, SPAN)]
	var put := func(a: Vector2, c: Color, up := 0.0) -> void:
		s.set_color(c)
		s.add_vertex(Vector3(a.x, up, a.y * side))
	for i in hem.size() - 1:
		var j := mini(i / 2, arm.size() - 2)
		put.call(arm[j + (i % 2)], dark)
		put.call(hem[i], web)
		put.call(hem[i + 1], web)
		if i % 2 == 0:
			put.call(arm[j], dark)
			put.call(hem[i + 1], web)
			put.call(arm[j + 1], dark)
	for i in arm.size() - 1:   # light along the arm, or a black bat could not be seen on black ground
		var a: Vector2 = arm[i]
		var b: Vector2 = arm[i + 1]
		var out := (b - a).orthogonal().normalized() * 1.5
		if out.x < 0:
			out = -out
		for q in [[a, 0], [b, 0], [b, 1], [a, 0], [b, 1], [a, 1]]:
			put.call(q[0] + out * q[1], edge, 0.4)
	return s.commit()

static func _trunk() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	s.set_color(Color("14101f"))
	var ring := [Vector2(-11, 0), Vector2(-5, 3.2), Vector2(5, 3.4), Vector2(9, 3.6), Vector2(12.5, 4.4), Vector2(11, 1.2), Vector2(13, 0), Vector2(11, -1.2), Vector2(12.5, -4.4), Vector2(9, -3.6), Vector2(5, -3.4), Vector2(-5, -3.2)]
	for i in ring.size():
		for v in [Vector2.ZERO, ring[i], ring[(i + 1) % ring.size()]]:
			s.add_vertex(Vector3(v.x, 2.6 if v == Vector2.ZERO else 0.0, v.y))
	return s.commit()

static func _bat(team: int) -> Node3D:
	var edge := Sides.of(team, MOON)
	if not wings.has(edge):
		wings[edge] = [_wing(edge, 1), _wing(edge, -1), _trunk()]
	if skin == null:
		skin = StandardMaterial3D.new()
		skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		skin.vertex_color_use_as_albedo = true
		skin.vertex_color_is_srgb = true
		skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	var n := Node3D.new()
	for m in wings[edge]:
		var i := MeshInstance3D.new()
		i.mesh = m
		i.material_override = skin
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(i)
	return n

## n bats leave p. way: where most of them go, or null for all round.
func flock(p: Vector2, n: int, team: int, way: Variant = null, speed := 330.0, high := 80.0) -> void:
	if not w.in_view(p, 200):
		return
	for i in mini(n, MOST - bats.size()):
		var a: float = way + randf_range(-0.9, 0.9) if way != null else TAU * (i + randf() * 0.7) / n
		var b := _bat(team)
		add_child(b)
		bats.append({ node = b, p = Vector3(p.x, high + randf_range(-25, 25), p.y) + Vector3(cos(a), 0, sin(a)) * randf_range(8, 30), a = a, bend = randf_range(-3.2, 3.2), sp = speed * randf_range(0.7, 1.2), t = 0.0, life = randf_range(0.7, 1.15), beat = randf() * TAU, size = randf_range(0.75, 1.2) })

func _fly(dt: float) -> void:
	for b in bats:
		b.t += dt
		b.a += (b.bend + 4.0 * sin(b.t * 9 + b.beat)) * dt   # never straight
		var d := Vector3(cos(b.a), 0, sin(b.a))
		b.p += (d * b.sp + Vector3(0, 95 + 60 * sin(b.t * 13 + b.beat), 0)) * dt
		var n: Node3D = b.node
		n.position = b.p
		n.rotation = Vector3(0, -b.a, 0.15)
		var k: float = b.t / b.life
		n.scale = Vector3.ONE * b.size * minf(1, b.t * 9) * clampf((1 - k) * 4, 0.02, 1)
		var flap := sin(b.t * 34 + b.beat) * 0.85 + 0.15
		n.get_child(0).rotation.x = -flap
		n.get_child(1).rotation.x = flap
		if k >= 1:
			n.queue_free()
	bats = bats.filter(func(b): return b.t < b.life)

# ---------------------------------------------------------------- what the match says has happened

## Blood goes from whoever he hurt to him.
func drink(h: Unit, p: Vector2, n: float) -> void:
	if not w.in_view(p, 100):
		return
	for i in mini(clampi(roundi(n / 9.0), 1, 7), DROPS - drops.size()):
		drops.append({ from = p + Vector2.from_angle(randf() * TAU) * randf_range(4, 22), to = h, t = -0.045 * i, side = randf_range(-46, 46), up = randf_range(20, 70), team = h.team })

## The point goes in at p. far: how much blade is seen behind it.
func cut(p: Vector2, a: float, team: int, far := 190.0, big := false) -> void:
	cuts.append({ p = p, a = a, far = far, t = 0.0, team = team, big = big })
	w.puff(p, 85, a, 7 if big else 5, Sides.of(team, MOON), 330, 5, 0.26)
	w.puff(p, 85, a, 7 if big else 4, Sides.of(team, WINE), 210, 6, 0.42)

func turned(p: Vector2, a: float, team: int) -> void:
	glints.append({ p = p, a = a, t = 0.0, team = team })
	w.puff(p, 105, a, 7, Sides.of(team, MOON), 260, 4, 0.25)

## The glove has hit somebody. It drops at their feet.
func challenge(p: Vector2, team: int) -> void:
	w.puff(p, 110, null, 8, Color("f3e8cf"), 130, 7, 0.45, true)
	var n := glove()
	add_child(n)
	gloves.append({ node = n, p = p + Vector2(34, 26), a = randf() * TAU, t = 0.0 })

static func glove() -> Node3D:
	return Figures._sculpted("res://models/ruthven_glove.glb", GLOVE)

func trade(h: Unit, u: Unit, team: int, share: float) -> void:
	swaps.append({ h = h, u = u, t = 0.0, team = team, n = share })
	flock(u.pos, 5, team, (u.pos - h.pos).angle(), 360)
	flock(h.pos, 6, team, null, 300)
	w.puff(u.pos, 80, null, 12, Sides.of(team, WINE), 260, 7, 0.55)
	w.puff(h.pos, 60, null, 10, Sides.of(team, MIST), 150, 24, 0.9, true)

func frame(dt: float) -> void:
	_fly(dt)
	var on := {}
	for h in w.g.heroes:
		if h.sub != "ruthven" or h.dead:
			continue
		if h.duel and w.shown(h.duel.on) and w.growths._lit(h.duel.on.pos):
			_duel(h)
		if not w.shown(h):
			continue
		if h.brace:
			_guard(h)
		if h.dash and h.dash.has("lunge"):
			on[h.id] = true
			_leap(h, dt)
		if h.cast and h.cast.key == "R" and h.cast.lock:
			_reach(h, h.cast.lock, dt)
	for id in leaps.keys():
		if not on.has(id):
			leaps.erase(id)
	for d in drops:
		d.t += dt / 0.42
		if d.t > 0 and w.shown(d.to):
			var to := w.at(d.to)
			var q := _drop(d, to, d.t)
			var o := _drop(d, to, maxf(0, d.t - 0.13))
			w.ink.line(Vector2(o.x, o.z), Vector2(q.x, q.z), 2, Sides.of(d.team, WINE), 0.9, q.y, 8)
			w.ink.disc(Vector2(q.x, q.z), 5.5, Sides.of(d.team, WINE), 1.0, q.y + 1)
	drops = drops.filter(func(d): return d.t < 1)
	for c in cuts:
		c.t += dt / (0.26 if c.big else 0.18)
		var d := Vector2.from_angle(c.a)
		var k := 1 - clampf(c.t, 0, 1)
		var from: Vector2 = c.p - d * c.far * k
		var to: Vector2 = c.p + d * (70 if c.big else 52)
		w.ink.line(from, to, 2, Sides.of(c.team, NIGHT), 0.55 * k, 92, (26 if c.big else 17) * k)
		w.ink.line(from, to, 1, Sides.of(c.team, MOON), k, 94, (11 if c.big else 7) * k)
		var s := d.orthogonal() * (58 if c.big else 36) * (1.25 - k)
		w.ink.line(c.p - s, c.p + s, 3 * k, Sides.of(c.team, MOON), 0.9 * k, 95, 3 * k)
	cuts = cuts.filter(func(c): return c.t < 1)
	for c in glints:
		c.t += dt / 0.2
		var k := 1 - clampf(c.t, 0, 1)
		for i in 2:
			var s := Vector2.from_angle(c.a + PI / 4 + i * PI / 2) * (20 + 46 * (1 - k))
			w.ink.line(c.p - s, c.p + s, 7 * k, Sides.of(c.team, MOON), k, 108)
		w.ink.ring(c.p, 14 + 40 * (1 - k), 4, Sides.of(c.team, MOON), 0.8 * k, 106)
	glints = glints.filter(func(c): return c.t < 1)
	for s in swaps:
		s.t += dt / SWAP
		_swap(s)
	swaps = swaps.filter(func(s): return s.t < 1)
	for g in gloves:
		g.t += dt
		var k := clampf(g.t / 0.34, 0, 1)
		var n: Node3D = g.node
		n.position = Vector3(g.p.x, lerpf(105, 3, k * k) + 16 * absf(sin(minf(g.t - 0.34, 0.24) / 0.24 * PI)) * float(g.t > 0.34) - 40 * maxf(0, g.t - 2.0), g.p.y)
		n.rotation = Vector3((1 - k) * 7, g.a, (1 - k) * 4)
		if g.t >= 3:
			n.queue_free()
	gloves = gloves.filter(func(g): return g.t < 3)

static func _drop(d: Dictionary, to: Vector2, t: float) -> Vector3:
	var k := t * t * (3 - 2 * t)
	var way: Vector2 = to - d.from
	var q: Vector2 = d.from + way * k + way.normalized().orthogonal() * d.side * sin(k * PI)
	return Vector3(q.x, lerpf(70, 112, k) + d.up * sin(k * PI), q.y)

## His blade before him, and how long it will still be there.
func _guard(h: Unit) -> void:
	var p := w.at(h)
	var wide: float = Data.RUTHVEN.arc
	var a0: float = h.brace.dir - wide / 2
	var c := Sides.area(h.team, h.id)
	w.ink.wedge(p, 50, 104, a0, wide, c, 0.26, 4)
	w.ink.wedge(p, 99, 104, a0, wide, c, 0.95, 5)
	w.ink.wedge(p, 109, 115, a0, wide * clampf(h.brace.t / h.brace.dur, 0, 1), Sides.of(h.team, MOON), 0.95, 5)
	for i in 3:   # the light runs along the steel
		var k := fmod(w.clock * 1.7 + i / 3.0, 1.0)
		w.ink.arc(p, 74 + 9 * i, 80 + 9 * i, a0 + (wide - 0.5) * (k if i % 2 else 1 - k), 0.5, Sides.of(h.team, MOON), 0.7 * sin(k * PI), 70 + 22 * i)

func _leap(h: Unit, dt: float) -> void:
	var p := w.at(h)
	if not leaps.has(h.id):
		leaps[h.id] = p
		flock(p, 4, h.team, h.face + PI, 190, 90)
		w.puff(p, 14, null, 9, Sides.of(h.team, MIST), 130, 22, 0.7, true)
	var from: Vector2 = leaps[h.id]
	var d := Vector2.from_angle(h.face)
	from = p - (p - from).limit_length(330)
	w.ink.line(from, p + d * 130, 4, Sides.of(h.team, NIGHT), 0.5, 88, 46)
	w.ink.line(from, p + d * 150, 2, Sides.of(h.team, MOON), 0.95, 92, 12)
	if fmod(w.clock, 0.07) < dt:
		flock(p, 1, h.team, h.face + PI, 150, 85)

## His hand goes out. What he is about to take already stirs.
func _reach(h: Unit, u: Unit, dt: float) -> void:
	if not w.shown(u):
		return
	var k: float = 1 - h.cast.t / h.cast.dur
	var q := w.at(u)
	w.ink.ring(q, lerpf(120, 46, k), 5 + 5 * k, Sides.of(h.team, MOON), 0.25 + 0.6 * k, 60)
	if fmod(w.clock, 0.06) < dt:
		drops.append({ from = q + Vector2.from_angle(randf() * TAU) * 30, to = h, t = 0.0, side = randf_range(-70, 70), up = randf_range(30, 90), team = h.team })
		w.puff(q, 30, null, 2, Sides.of(h.team, MIST), 70, 18, 0.6, true)

## Who is in the duel with him: a ring that closes as the time runs out, and a thread between the two of them. The crossed blades over their head are drawn beside their health.
func _duel(h: Unit) -> void:
	var u: Unit = h.duel.on
	var q := w.at(u)
	var c := Sides.of(h.team, MOON)
	var k: float = clampf(h.duel.t / h.duel.dur, 0, 1)
	var r := u.r * 1.5 + 17
	w.ink.arc(q, r, r + 6, -PI / 2, TAU * k, c, 0.95, 6)
	if not w.shown(h):
		return
	var p := w.at(h)
	var way := (q - p).normalized()
	var a := p + way * (h.r + 16)
	var b := q - way * (u.r + 24)
	if (b - a).dot(way) > 20:
		w.ink.line(a, b, 3, c, 0.3, 7)
		for i in 3:
			var n := fmod(w.clock * 0.8 + i / 3.0, 1.0)
			w.ink.disc(b.lerp(a, n), 6, c, 0.8 * sin(n * PI), 8)

## Two lives pass each other on the way, wound round one another. The one that comes to him is the fuller.
func _swap(s: Dictionary) -> void:
	if not (w.shown(s.h) or w.shown(s.u)):
		return
	var p := w.at(s.h)
	var q := w.at(s.u)
	var far := p.distance_to(q)
	var d := (q - p) / maxf(far, 1)
	var side := d.orthogonal()
	var fade := clampf((1 - s.t) * 3.5, 0, 1)
	var thick: float = lerpf(13, 24, clampf(s.n / 0.5, 0, 1))
	for strand in 2:
		var mine := strand == 0   # from them to him
		var c := Sides.of(s.team, MOON if mine else NIGHT)
		var last := Vector3.ZERO
		for i in RIBS + 1:
			var x := i / float(RIBS)                       # from him to them
			var go := 1 - x if mine else x                 # along the way this one goes
			var seen := clampf((s.t * 2.1 - go) * 5, 0, 1) * clampf((go + 1.0 - (s.t * 2.1 - 0.9)) * 3, 0, 1)
			var turn: float = x * 7.5 - s.t * 11 + strand * PI
			var wide := 34.0 * sin(x * PI) + 6
			var v := p + d * far * x + side * cos(turn) * wide
			var here := Vector3(v.x, 96 + sin(turn) * wide, v.y)
			if i > 0 and seen > 0.02:
				var w1 := (thick if mine else thick * 0.5) * (0.55 + 0.45 * seen)
				w.ink.line(Vector2(last.x, last.z), Vector2(here.x, here.z), w1 * 1.9, Sides.of(s.team, WINE if mine else NIGHT), 0.55 * seen * fade, here.y - 2, w1 * 1.9)
				w.ink.line(Vector2(last.x, last.z), Vector2(here.x, here.z), w1, c, (0.95 if mine else 0.7) * seen * fade, here.y, w1)
			last = here
	var k: float = 1 - (1 - s.t) * (1 - s.t)
	w.ink.ring(p, 40 + 105 * k, 11 * (1 - k) + 2, Sides.of(s.team, MOON), 0.9 * (1 - k), 12)
	w.ink.ring(q, 130 - 86 * k, 9 * (1 - k) + 2, Sides.of(s.team, WINE), 0.9 * (1 - k), 12)
