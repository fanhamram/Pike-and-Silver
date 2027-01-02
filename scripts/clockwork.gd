class_name Clockwork
extends Node3D
## What Kalthoff's gun, his turrets and his powder keg do: the fire at their muzzles, the keg in the air and as it goes up, and the cogwheels of light
## that turn under everything he has wound too tight. Most of it is painted with Powder's brushes. Reads the match and never changes it.

const BRASS := Color("ffcf5a")
const WOOD := Color("9a6a3a")
const DIRT := Color("8a7556")
const MOUTH := Vector3(0.048, 1.09, 0.0)   ## the end of his barrel, as his Weapon bone has it
const LANDS := 0.28                        ## seconds a turret is in the air before its legs bite, see Figure.THROWN

var w: World
var kegs := {}                       ## zone id -> the keg in the air
var hands := {}                      ## hero id -> what he holds in his left hand: key, node
var bursts: Array[Dictionary] = []   ## what flares once and goes: { k, pos, t, time, team ... }

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for d in [kegs, hands]:
		for id in d:
			(d[id] if d == kegs else d[id].node).queue_free()
		d.clear()
	bursts.clear()

# ---------------------------------------------------------------- what the match tells

## Where that gun ends now, his own or a turret's.
func muzzle(id: int, p: Vector2, a: float) -> Vector3:
	var f = w.figures.get(id)
	if f is Figure and f.visible:
		if f.turret:
			return f.turret.muzzle
		for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
			var b := Figure.weapon(s)
			if b >= 0:
				return s.global_transform * (s.get_bone_global_pose(b) * MOUTH)
	var q := p + Vector2.from_angle(a) * 90
	return Vector3(q.x, 90, q.y)

## A shot. big: 1 for a full charge.
func fire(e: Dictionary, big := 0.8) -> void:
	var m := muzzle(e.id, e.pos, e.a)
	w.powder.bursts.append({ k = "fire", team = e.team, pos = Vector2(m.x, m.z), h = m.y, a = e.a, big = big, blessed = false, own = randf(), t = 0.0, time = 0.6 + 0.8 * big })

func setup(e: Dictionary) -> void:
	bursts.append({ k = "bite", team = e.team, pos = e.pos, own = randf(), t = -LANDS, time = 0.55 })

func blow(e: Dictionary) -> void:
	bursts.append({ k = "blow", team = e.team, pos = e.pos, r = e.r, own = randf(), t = 0.0, time = 1.9 })

## He winds every spring too tight: a wheel bursts out from under him and from under each of his turrets.
func wind(e: Dictionary) -> void:
	bursts.append({ k = "wheel", team = e.team, pos = e.pos, r = 150.0, own = randf(), t = 0.0, time = 0.6 })
	for u in w.g.units:
		if u.sub == "turret" and not u.dead and u.maker.id == e.id and w.shown(u):
			bursts.append({ k = "wheel", team = e.team, pos = u.pos, r = 95.0, own = randf(), t = 0.0, time = 0.6 })

# ---------------------------------------------------------------- each frame. Powder calls this while its brushes are out

func frame(dt: float) -> void:
	var on := {}
	for z in w.g.zones:
		if z.look == "keg" and w.in_view(z.pos, z.r + 300) and w.growths._lit(z.pos):
			on[z.id] = true
			w.powder.whose = z.team
			_keg(z)
	for id in kegs.keys():
		if not on.has(id):
			kegs[id].queue_free()
			kegs.erase(id)
	for h in w.g.heroes:
		if h.sub != "kalthoff":
			continue
		var there: bool = not h.dead and w.shown(h) and w.in_view(h.pos, 150)
		var key: String = h.cast.key if there and h.cast and h.cast.key in ["W", "E"] and not h.cast.get("turn", false) else ""
		if hands.has(h.id) and hands[h.id].key != key:
			hands[h.id].node.queue_free()
			hands.erase(h.id)
		if key:
			_holds(h, key)
		if there and h == w.me and h.aims and h.mark and w.shown(h.mark):  # who his gun follows while he walks
			w.marks.sight(w.at(h.mark), h.mark.r * 1.6 + 14, Color(Marks.YOURS, 0.8), 0.7, w.clock * 0.25)
	for u in w.g.units:
		if u.dead or not u.sub in ["turret", "kalthoff"] or not w.shown(u) or not w.in_view(u.pos, 200):
			continue
		if Game.overwound(u):
			_wound(u)
		if u.sub == "turret" and w.me and u.team != w.me.team and not w.me.dead:  # how far an enemy's reaches, as with a tower
			var far := w.me.pos.distance_to(u.pos)
			if far < u.attack_range + 220:
				w.marks.reach(u.pos, u.attack_range + w.me.r, Marks.THEIRS, 0.7 if far < u.attack_range + w.me.r else 0.3, 40, -w.clock * 0.01, 4)
	for b in bursts:
		b.t += dt
		if b.t >= 0:
			w.powder.whose = b.team
			call("_" + b.k, b, clampf(b.t / b.time, 0, 1))
	bursts = bursts.filter(func(b): return b.t < b.time)

## A cogwheel of light lying on the ground.
func _cog(p: Vector2, r: float, turn: float, a: float, h := 5.0) -> void:
	w.powder._card(8, p, h, Vector2(r, r) * 2, Sides.of(w.powder.whose, BRASS), 1, 0, a, fposmod(turn, TAU))

## Everything he has wound too tight runs hot: a wheel turns under it, and sparks fly off its gears.
func _wound(u: Unit) -> void:
	w.powder.whose = u.team
	var h: Unit = u.maker if u.sub == "turret" else u
	var p := w.at(u)
	var big := u.sub == "kalthoff"
	var a := clampf(h.wound * 2.5, 0, 1)
	var tall := 120.0 if big else 78.0
	_cog(p, 88 if big else 58, w.clock * (3.4 if big else -5.0) + u.id, 0.72 * a)
	w.powder.shine(p, tall, 105 if big else 78, BRASS, (0.34 + 0.10 * sin(w.clock * 23 + u.id)) * a)
	for i in 6 if big else 4:
		var k := fposmod(w.clock * 2.6 + Flames._own(i * 3 + u.id), 1.0)
		var d := Vector2.from_angle(i * 2.39996 + floorf(w.clock * 2.6 + Flames._own(i * 3 + u.id)) * 1.7)
		w.powder.speck(p + d * (14 + 52 * k), tall + 46 * k - 95 * k * k, 4.2 * (1 - 0.6 * k), Powder.CREAM if i % 2 else BRASS, (1 - k) * a)

# ---------------------------------------------------------------- what he throws

static func barrel() -> Node3D:
	var n := Node3D.new()
	Figures.part(n, "powder_keg", func():
		var q := [Figures.P(Figures.cyl(17, 14, 20, 11), "b98250", Vector3(0, -10, 0)), Figures.P(Figures.cyl(14, 17, 20, 11), "c68d58", Vector3(0, 10, 0)), Figures.P(Figures.cyl(12.5, 12.5, 1.5, 11), "e0b27a", Vector3(0, 20, 0)), Figures.P(Figures.cyl(12.5, 12.5, 1.5, 11), "96683e", Vector3(0, -20, 0))]
		for y in [-16, -5, 5, 16]:
			q.append(Figures.P(Figures.cyl(17.6 - absf(y) * 0.15 + 0.2, 17.6 - absf(y) * 0.15 + 0.2, 3, 11), "6d6a68", Vector3(0, y, 0)))
		q.append(Figures.L(Vector3(0, 20, 0), Vector3(4, 33, 1), 2.0, 1.5, "e0cda2"))
		return q)
	return n

func _fuse(at: Transform3D, a: float) -> void:
	var tip: Vector3 = at * Vector3(4, 33, 1)
	var q := Vector2(tip.x, tip.z)
	w.powder.shine(q, tip.y, 42, Powder.FIRE, 0.75)
	w.powder.star(q, tip.y, 17, Powder.FIRE, 0.25 + 0.1 * sin(w.clock * 45), 0.3)
	for i in 6:
		w.powder.speck(q - Vector2.from_angle(a) * i * 8 + Vector2(sin(w.clock * 40 + i * 2), cos(w.clock * 31 + i)) * 5, tip.y + 4 - i * 2, 4.8 - i * 0.6, Powder.FIRE if i % 2 else Powder.CREAM, 1 - i * 0.15)

## End over end on its way, its fuse spitting, and the ground shows where it will go off.
func _keg(z: Dictionary) -> void:
	if not kegs.has(z.id):
		kegs[z.id] = barrel()
		add_child(kegs[z.id])
	var t: float = z.t - w.blend * Game.STEP
	var k := clampf(1 - t / Data.KALTHOFF.flight, 0, 1)
	var p: Vector2 = z.from.lerp(z.pos, k)
	var h := lerpf(165, 20, k) + 330 * k * (1 - k)
	var n: Node3D = kegs[z.id]
	n.position = Vector3(p.x, h, p.y)
	n.rotation = Vector3(0, -z.a, -k * 9.6)
	n.scale = Vector3.ONE * 1.15
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 0.95, k, w.clock * 0.02)
	_fuse(n.transform, z.a)
	for i in 4:  # a thread of smoke behind it
		var q := k - 0.05 * (i + 1)
		if q > 0:
			w.powder.smoke(z.from.lerp(z.pos, q), lerpf(165, 20, q) + 330 * q * (1 - q) + 10, 26 + 10 * i, 0.5 - 0.1 * i, i * 0.23, i)

## While he throws it is in his left hand: the keg with its fuse lit, or a turret with its legs folded.
func _holds(h: Unit, key: String) -> void:
	var f = w.figures.get(h.id)
	if not hands.has(h.id):
		var n := barrel() if key == "E" else Figures.folded(h.team, h.skin)
		add_child(n)
		hands[h.id] = { key = key, node = n, hand = {} }
		if f is Figure:
			for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
				hands[h.id].hand = { s = s, b = s.find_bone("Hand_L") }
	var o: Dictionary = hands[h.id]
	o.node.visible = f is Figure and f.visible and not o.hand.is_empty() and is_instance_valid(o.hand.s)
	if not o.node.visible:
		return
	var at: Transform3D = o.hand.s.global_transform * o.hand.s.get_bone_global_pose(o.hand.b)
	var along := at.basis.orthonormalized()
	var k := clampf((1 - h.cast.t / h.cast.dur) * 4, 0.3, 1)
	o.node.transform = Transform3D(Basis(Vector3.UP, -h.cast.dir) * Basis.from_scale(Vector3.ONE * (1.0 if key == "E" else 0.8) * k), at.origin + along * Vector3(0, -0.06, 0.02) + Vector3(0, 16 if key == "E" else -46, 0))
	if key == "E":
		w.powder.whose = h.team
		_fuse(o.node.transform, h.cast.dir)

# ---------------------------------------------------------------- what flares and goes

## The legs of a turret drive into the ground.
func _bite(b: Dictionary, k: float) -> void:
	w.ink.ring(b.pos, 26 + 34 * sqrt(k), 6 * (1 - k), DIRT, 0.7 * (1 - k), 4)
	for i in 7:
		var own := Flames._own(i * 5 + b.own * 9)
		var d := Vector2.from_angle(i * 2.39996)
		w.powder.smoke(b.pos + d * (16 + 40 * sqrt(k)), 10 + 26 * k * own, (26 + 34 * sqrt(k)) * (0.7 + 0.5 * own), 0.55 * pow(1 - k, 1.4), own, own * 3, DIRT)
		if i < 5:
			w.powder.speck(b.pos + d.rotated(0.5) * (10 + 48 * k), 16 + 60 * k - 95 * k * k, 3.5 * (1 - 0.5 * k), BRASS, 1 - k)

func _wheel(b: Dictionary, k: float) -> void:
	var out := 1 - pow(1 - k, 3)
	_cog(b.pos, b.r * (0.35 + 0.65 * out), b.own * 6 + 3.5 * out, 1.0 - k * k, 6)
	w.powder.shine(b.pos, 90, b.r, BRASS, 0.8 * (1 - k))
	for i in 10:
		var d := Vector2.from_angle(i * 2.39996 + b.own * 6)
		w.powder.speck(b.pos + d * b.r * 0.8 * out, 60 + 90 * out * Flames._own(i) - 60 * k * k, 5 * (1 - 0.6 * k), Powder.CREAM if i % 2 else BRASS, 1 - k)

## A keg full of powder goes up: fire first, then staves and hoops flung outward with everybody who stood there, then a heavy ring of smoke, and the ground stays black for a while.
func _blow(b: Dictionary, k: float) -> void:
	var P := w.powder
	var r: float = b.r
	w.ink.disc(b.pos, r * 0.62, Color("1c1410"), 0.55 * minf(1, b.t * 20) * pow(1 - k, 0.7), 3)
	var hot := clampf(b.t / 0.30, 0, 1)
	if hot < 1:
		P.shine(b.pos, 60, r * 1.9 * (0.7 + 0.3 * hot), Powder.FIRE, 1.0 - hot * hot)
		P.star(b.pos, 66, r * 0.95, Powder.FIRE, hot, b.own)
		P.star(b.pos, 58, r * 0.62, Color("ff7a2a"), hot * 0.8, b.own + 0.4)
		w.ink.ring(b.pos, r * (0.25 + 0.75 * sqrt(hot)), 26 * (1 - hot) + 2, Sides.mark(b.team, BRASS), 0.95 * (1 - hot), 5)   # no wider than it reaches
		w.ink.disc(b.pos, r * (0.3 + 0.68 * sqrt(hot)), Sides.of(b.team, Powder.FIRE), 0.5 * (1 - hot), 4)
	var fly := clampf(b.t / 0.55, 0, 1)
	if fly < 1:
		for i in 14:   # burning splinters
			var own := Flames._own(i * 3 + b.own * 13)
			var d := Vector2.from_angle(i * 2.39996 + b.own * 6)
			var far := r * (0.35 + 0.75 * own) * (1 - pow(1 - fly, 2))
			var h := 40 + (190 + 120 * own) * fly * (1 - fly)
			if i % 2:
				P.streak(b.pos + d * far, h, -d, 60 * (1 - fly), 11, 0.95 * (1 - fly), own, Powder.FIRE)
			else:
				P.speck(b.pos + d * far, h, 7.5 * (1 - 0.6 * fly), Powder.CREAM if i % 4 else Powder.FIRE, 1 - fly)
	var out := 1 - pow(1 - k, 3)
	for i in 18:
		var own := Flames._own(i * 5 + b.own * 9)
		var d := Vector2.from_angle(i * 2.39996 + b.own * 6)
		var far := r * (0.12 + 0.80 * sqrt((i + 0.5) / 18.0)) * (0.35 + 0.65 * out)
		P.smoke(b.pos + d * far, 24 + (40 + 90 * own) * out, (64 + 70 * out) * (0.75 + 0.5 * own), 0.72 * pow(1 - k, 1.5) * smoothstep(0, 0.05, k), own, (own - 0.5) * 3 * k + i, Color("8f8681") if i % 3 else Color("b3aaa4"))
