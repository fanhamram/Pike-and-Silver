class_name Gunnery
extends Node3D
## What Griet's hand mortar does: the fire at its mouth, a bagful of musket balls, the hook and the rope behind it, and every bomb on its way down
## and as it bursts. Most of it is painted with Powder's brushes. Reads the match and never changes it.

const MATCH := Color("ffd23a")             ## the glow of her slow match
const EARTH := Color("7d6a4e")
const MOUTH := Vector3(0.046, 0.56, 0.0)   ## the end of her gun, as her Weapon bone has it
const BEAD := 9.5                          ## how far apart the strands of the rope lie
const STRANDS := 150

var w: World
var ropes := {}                      ## Griet's id -> her hook and the rope that is out: claw, line
var bombs := {}                      ## zone id -> the bomb in the air
var bursts: Array[Dictionary] = []   ## what flares once and goes: { k, pos, t, time, team ... }

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for id in ropes:
		ropes[id].claw.queue_free()
		ropes[id].line.queue_free()
	for id in bombs:
		bombs[id].queue_free()
	ropes.clear()
	bombs.clear()
	bursts.clear()

# ---------------------------------------------------------------- what the match tells

## Where her gun ends now.
func muzzle(id: int, p: Vector2, a: float) -> Vector3:
	var f = w.figures.get(id)
	if f is Figure and f.visible:
		for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
			var b := Figure.weapon(s)
			if b >= 0:
				return s.global_transform * (s.get_bone_global_pose(b) * MOUTH)
	var q := p + Vector2.from_angle(a) * 70
	return Vector3(q.x, 90, q.y)

## A shot straight ahead. big: 1 for one iron ball.
func fire(e: Dictionary, big := 1.0) -> void:
	var m := muzzle(e.id, e.pos, e.a)
	w.powder.bursts.append({ k = "fire", team = e.team, pos = Vector2(m.x, m.z), h = m.y, a = e.a, big = big, blessed = false, own = randf(), t = 0.0, time = 0.8 + 0.5 * big })

func grape(e: Dictionary) -> void:
	fire(e, 1.7)
	bursts.append({ k = "grape", team = e.team, pos = e.pos, a = e.a, own = randf(), t = 0.0, time = 0.95 })

## A bomb leaves, up and not ahead. times: when, in seconds from now.
func lob(e: Dictionary, times := [0.0]) -> void:
	for t in times:
		bursts.append({ k = "lob", team = e.team, id = e.id, pos = e.pos, a = e.a, own = randf(), t = -t, time = 1.1, shake = t > 0 })

## The hook comes back with nobody on it.
func back(id: int, p: Vector2, team: int) -> void:
	bursts.append({ k = "back", team = team, id = id, pos = p, own = randf(), t = 0.0, time = 0.45 })

func caught(e: Dictionary) -> void:
	bursts.append({ k = "bite", team = e.team, pos = e.pos, own = randf(), t = 0.0, time = 0.4 })

func land(e: Dictionary) -> void:
	bursts.append({ k = "skid", team = e.team, pos = e.pos, own = randf(), t = 0.0, time = 0.6 })

func blow(e: Dictionary) -> void:
	bursts.append({ k = "blow", team = e.team, pos = e.pos, r = e.r, big = e.big, own = randf(), t = 0.0, time = 1.5 if e.big else 1.15 })

# ---------------------------------------------------------------- each frame. Powder calls this while its brushes are out

func frame(dt: float) -> void:
	var on := {}
	for z in w.g.zones:
		if not z.look in ["bomb", "shell", "barrage"] or not w.in_view(z.pos, z.r + 300):
			continue
		if w.me and z.team != w.me.team and not w.growths._lit(z.pos):
			continue
		w.powder.whose = z.team
		if z.look == "barrage":
			_barrage(z)
		else:
			on[z.id] = true
			_falls(z)
	for id in bombs.keys():
		if not on.has(id):
			bombs[id].queue_free()
			bombs.erase(id)
	on.clear()
	for p in w.g.projs:
		if p.look == "hook" and p.has("node") and p.node.visible:
			on[p.src.id] = true
			var tip: Vector3 = p.node.position
			_line(p.src, tip, Vector3(cos(p.a), 0, sin(p.a)), 10)
			w.powder.whose = p.team
			for i in 3:
				w.powder.smoke(Vector2(tip.x, tip.z) - Vector2.from_angle(p.a) * (26 + 34 * i), tip.y + 4, 24 + 9 * i, 0.34 - 0.09 * i, i * 0.3, i)
			w._tail(Vector2(tip.x, tip.z), -Vector2.from_angle(p.a), 120, 26, Sides.of(p.team, MATCH), 0.35, tip.y - 6)
	for u in w.g.units:
		if u.drag.has("rope") and not u.dead and w.shown(u):
			var by: Unit = u.drag.by
			on[by.id] = true
			var p := w.at(u)
			var away := (p - w.at(by)).normalized()
			_line(by, Vector3(p.x, 76 + 4 * sin(w.clock * 60), p.y) - Vector3(away.x, 0, away.y) * u.r * 0.95, Vector3(away.x, 0.12, away.y), 0)
			w.powder.whose = by.team
			for i in 5:  # heels plough the ground
				var own := Flames._own(i * 3 + int(w.clock * 20))
				w.powder.smoke(p + away * (18 + 30 * i) + away.orthogonal() * (own - 0.5) * 46, 9 + 7 * i * own, 30 + 11 * i, 0.5 - 0.09 * i, own, own * 5, EARTH)
	for b in bursts:
		b.t += dt
		if b.t >= 0:
			w.powder.whose = b.team
			if b.k == "back":
				on[b.id] = true
			call("_" + b.k, b, clampf(b.t / b.time, 0, 1))
	bursts = bursts.filter(func(b): return b.t < b.time)
	for id in ropes.keys():
		if not on.has(id):
			ropes[id].claw.queue_free()
			ropes[id].line.queue_free()
			ropes.erase(id)

# ---------------------------------------------------------------- the hook and its rope

## Four iron claws on a shank, with the ring the rope is tied to.
static func grapnel() -> Node3D:
	var n := Node3D.new()
	Figures.part(n, "grapnel", func():
		var q := [Figures.L(Vector3(-24, 0, 0), Vector3(20, 0, 0), 3.0, 4.2, "7b808a"), Figures.P(Figures.ball(6.5, 8, 5), "9aa0ab", Vector3(20, 0, 0)), Figures.P(Figures.ring(6.5, 1.9, 10), "9aa0ab", Vector3(-29, 0, 0), Vector3(PI / 2, 0, 0)), Figures.P(Figures.cyl(5.4, 5.4, 5, 8), "8b6a34", Vector3(-4, 0, 0), Vector3(0, 0, PI / 2))]
		for i in 4:
			var d := Vector3(0, cos(PI / 4 + i * PI / 2), sin(PI / 4 + i * PI / 2))
			q.append(Figures.L(Vector3(19, 0, 0), Vector3(25, 0, 0) + d * 12, 4.0, 3.7, "858b95"))
			q.append(Figures.L(Vector3(25, 0, 0) + d * 12, Vector3(17, 0, 0) + d * 23, 3.7, 3.2, "949aa5"))
			q.append(Figures.L(Vector3(17, 0, 0) + d * 23, Vector3(1, 0, 0) + d * 28, 5.2, 0.2, "dfe5ee"))
		return q)
	return n

static func cord() -> MultiMeshInstance3D:
	var n := MultiMeshInstance3D.new()
	n.multimesh = MultiMesh.new()
	n.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	if not Figures.cache.has("rope_strand"):
		Figures.cache.rope_strand = Figures.join([Figures.P(Figures.ball(6.2, 6, 4), "e6cb92", Vector3.ZERO, Vector3(0, 0, 0.55), Vector3(1.75, 0.62, 0.8))])
	n.multimesh.mesh = Figures.cache.rope_strand
	n.multimesh.instance_count = STRANDS
	n.material_override = Figures.plain
	n.custom_aabb = AABB(Vector3(-3000, -10, -3000), Vector3(17000, 1500, 17000))
	return n

## The rope from her gun to the hook. to: which way the claws point. slack: how far it hangs through in the middle.
func _line(by: Unit, tip: Vector3, to: Vector3, slack: float) -> void:
	if not ropes.has(by.id):
		ropes[by.id] = { claw = grapnel(), line = cord() }
		for k in ["claw", "line"]:
			add_child(ropes[by.id][k])
			Figures.dye(ropes[by.id][k], by.team, 0.35)
	var r: Dictionary = ropes[by.id]
	var x := to.normalized()
	var z := x.cross(Vector3.UP).normalized()
	r.claw.transform = Transform3D(Basis(x, z.cross(x), z), tip)
	var a := muzzle(by.id, w.at(by), by.face)
	var b := tip - x * 29
	var d := b - a
	var far := d.length()
	var n := clampi(ceili(far / BEAD), 1, STRANDS)
	var m: MultiMesh = r.line.multimesh
	m.visible_instance_count = n
	if far < 1:
		m.visible_instance_count = 0
		return
	x = d / far
	z = x.cross(Vector3.UP).normalized()
	var turn := Basis(x, z.cross(x), z)
	for i in n:
		var k := (i + 0.5) / n
		var hang := 4 * k * (1 - k)
		m.set_instance_transform(i, Transform3D(turn.rotated(x, i * 1.3).scaled_local(Vector3(maxf(far / n / BEAD, 0.6), 1, 1)), a + d * k + Vector3(0, -slack * hang, 0) + z * sin(k * 14 - w.clock * 30) * slack * 0.5 * hang))

func _back(b: Dictionary, k: float) -> void:
	var by = null
	for h in w.g.heroes:
		if h.id == b.id:
			by = h
	if by == null or by.dead or not w.shown(by):
		b.t = b.time
		return
	var m := muzzle(by.id, w.at(by), by.face)
	var s := k * k * (3 - 2 * k)
	var from := Vector3(b.pos.x, 60, b.pos.y)
	var q := from.lerp(m, s)
	q.y -= 48 * sin(s * PI)
	_line(by, q, from - m + Vector3(0.01, 0, 0), 34 * (1 - s))

## The claws close on somebody.
func _bite(b: Dictionary, k: float) -> void:
	w.powder.star(b.pos, 70, 62, MATCH, k, b.own)
	w.powder.shine(b.pos, 70, 90, MATCH, 0.7 * (1 - k))
	w.ink.ring(b.pos, 24 + 50 * sqrt(k), 8 * (1 - k), Sides.mark(b.team, MATCH), 0.9 * (1 - k), 5)
	for i in 9:
		var own := Flames._own(i * 3 + b.own * 11)
		w.powder.speck(b.pos + Vector2.from_angle(i * 2.39996) * (14 + 85 * sqrt(k) * own), 70 + 60 * k - 130 * k * k, 5 * (1 - 0.6 * k), Powder.CREAM if i % 2 else MATCH, 1 - k)

## They come to a stop at her feet.
func _skid(b: Dictionary, k: float) -> void:
	w.ink.ring(b.pos, 30 + 48 * sqrt(k), 7 * (1 - k), EARTH, 0.7 * (1 - k), 4)
	for i in 9:
		var own := Flames._own(i * 5 + b.own * 9)
		w.powder.smoke(b.pos + Vector2.from_angle(i * 2.39996) * (20 + 52 * sqrt(k)), 10 + 30 * k * own, (30 + 40 * sqrt(k)) * (0.7 + 0.5 * own), 0.6 * pow(1 - k, 1.4), own, own * 3, EARTH)

# ---------------------------------------------------------------- grapeshot

## Two dozen balls leave at once, each its own way, and throw up the ground where they come down.
func _grape(b: Dictionary, k: float) -> void:
	var a: Dictionary = Data.HEROES.griet.abilities.Q
	var r: float = a.range
	var fly := clampf(b.t / 0.24, 0, 1)
	var go := clampf(b.t / 0.34, 0, 1)
	var hot := clampf(b.t / 0.2, 0, 1)
	if hot < 1:  # the flash, thrown along the ground
		var fx := Vector2.from_angle(b.a + PI / 2) * r * 1.5
		var fz := -Vector2.from_angle(b.a) * r * 1.5
		w.powder.cards._put(Transform3D(Basis(Vector3(fx.x, 0, fx.y), Vector3.UP, Vector3(fz.x, 0, fz.y)), Vector3(b.pos.x, 30, b.pos.y)), Sides.of(b.team, Powder.FIRE), 1, Color(4 + b.own * 0.99, 1, hot, a.arc / 2))
	if go < 1:
		w.ink.wedge(b.pos, 40, r, b.a - a.arc / 2, a.arc, Sides.of(b.team, Powder.FIRE), 0.20 * (1 - go), 3)
		w.ink.wedge(b.pos, 40, a.close, b.a - a.arc / 2, a.arc, Sides.of(b.team, MATCH), 0.42 * (1 - go), 4)   # where it bites hardest
		w.ink.wedge(b.pos, r - 7, r, b.a - a.arc / 2, a.arc, Sides.mark(b.team, MATCH), 0.9 * (1 - go), 5)
	for i in 30:
		var own := Flames._own(i * 3 + b.own * 13)
		var d := Vector2.from_angle(b.a + ((i + 0.5) / 30.0 - 0.5) * a.arc * 0.96)
		var end := r * (0.55 + 0.45 * Flames._own(i * 7 + b.own * 5))
		var s := clampf(fly * r / end, 0, 1)
		if s < 1:
			var q: Vector2 = b.pos + d * lerpf(70, end, s)
			var h := lerpf(86, 12, s * s) + 20 * (own - 0.5)
			w.powder.streak(q, h, -d, 130, 17, 1.0, own, MATCH if i % 3 else Powder.FIRE)
			w.powder.speck(q, h, 8.5, Powder.CREAM, 1)
		elif i % 3:
			var t := clampf((b.t - 0.24 * end / r) / 0.6, 0, 1)
			w.powder.smoke(b.pos + d * (end + 16 * t), 8 + 46 * sqrt(t) * (0.5 + own), 28 + 44 * sqrt(t), 0.72 * pow(1 - t, 1.3), own, own * 4, EARTH)

# ---------------------------------------------------------------- bombs

static func bomb() -> Node3D:
	var n := Node3D.new()
	Figures.part(n, "griet_bomb", func(): return [Figures.P(Figures.ball(17, 12, 8), "7d838d"), Figures.P(Figures.ring(17.2, 1.5, 14), "a0a6b0"), Figures.P(Figures.cyl(5, 6.5, 6, 8), "8b6a34", Vector3(0, 17, 0)), Figures.L(Vector3(0, 19, 0), Vector3(4, 29, 1), 2.0, 1.5, "e0cda2")])
	return n

## Out of her gun, straight up in a cloud of its own.
func _lob(b: Dictionary, k: float) -> void:
	if not b.has("at"):
		var m := muzzle(b.id, b.pos, b.a)
		b.at = Vector2(m.x, m.z)
		b.h = m.y
		if b.shake and w.in_view(b.pos, 100):
			w.shake = maxf(w.shake, 4)
	var d := Vector2.from_angle(b.a)
	var hot := clampf(b.t / 0.14, 0, 1)
	if hot < 1:
		w.powder.shine(b.at, b.h + 20, 150, Powder.FIRE, 0.9 * (1 - hot))
		w.powder.star(b.at, b.h + 24, 84, MATCH, hot, b.own)
		w.ink.ring(b.pos, 40 + 70 * sqrt(hot), 9 * (1 - hot), EARTH, 0.7 * (1 - hot), 4)
	for i in 8:
		var own := Flames._own(i * 5 + b.own * 9)
		var up := (1 - pow(1 - k, 3)) * (20 + 24 * i * (0.7 + 0.5 * own))
		w.powder.smoke(b.at + d * up * 0.55 + d.orthogonal() * (own - 0.5) * 70 * k, b.h + up, (40 + 62 * sqrt(k)) * (0.7 + 0.5 * own), 0.62 * pow(1 - k, 1.3) * smoothstep(0, 0.05, k), own, (own - 0.5) * 2.4 * k, Color("c6c2ca"))

## Hers goes up from her gun and down again. Those of the bombardment come from so far away that only the fall is seen.
func _falls(z: Dictionary) -> void:
	if not bombs.has(z.id):
		bombs[z.id] = bomb()
		add_child(bombs[z.id])
		Figures.dye(bombs[z.id], z.team, 0.3)
	var mine: bool = z.look == "bomb"
	var t: float = z.t - w.blend * Game.STEP
	var k := clampf(1 - t / (Data.GRIET.flight if mine else Data.GRIET.falls), 0, 1)
	var way := func(q: float) -> Vector3:
		if mine:
			var p: Vector2 = (z.from + Vector2.from_angle(z.a) * 50).lerp(z.pos, q)
			return Vector3(p.x, lerpf(130, 14, q) + 1500 * q * (1 - q), p.y)
		var p: Vector2 = z.pos - Vector2.from_angle(z.a) * 420 * (1 - q)
		return Vector3(p.x, 14 + 900 * (1 - q * q), p.y)
	var at: Vector3 = way.call(k)
	var n: Node3D = bombs[z.id]
	n.transform = Transform3D(Basis(Vector3.UP, -z.a) * Basis(Vector3.BACK, -k * 8.5) * Basis.from_scale(Vector3.ONE * (1.25 if mine else 1.1)), at)
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 0.95 if mine else 0.8, k, w.clock * 0.02)
	w.ink.disc(z.pos, 10 + 18 * k, Color("14100c"), 0.5 * k, 4)   # its shadow
	var tip: Vector3 = n.transform * Vector3(4, 29, 1)
	var q := Vector2(tip.x, tip.z)
	w.powder.shine(q, tip.y, 46, MATCH, 0.8)
	w.powder.star(q, tip.y, 18, MATCH, 0.25 + 0.1 * sin(w.clock * 45), 0.3)
	for i in 6:  # sparks and a thread of smoke behind it
		var s := k - 0.035 * (i + 1)
		if s <= 0:
			break
		var o: Vector3 = way.call(s)
		w.powder.smoke(Vector2(o.x, o.z), o.y + 8, 22 + 7 * i, 0.52 - 0.08 * i, i * 0.23, i)
		w.powder.speck(Vector2(o.x, o.z) + Vector2(sin(w.clock * 40 + i * 2), cos(w.clock * 31 + i)) * 9, o.y + 10, 4.6 - 0.6 * i, Powder.CREAM if i % 2 else MATCH, 0.9 - 0.13 * i)

## All the ground that is under fire, and how much longer.
func _barrage(z: Dictionary) -> void:
	var c := Sides.area(z.team, z.src.id)
	var whole: float = z.bombs * Data.GRIET.gap + Data.GRIET.falls
	var t := clampf((z.t - w.blend * Game.STEP) / whole, 0, 1)
	w.marks.reach(z.pos, z.r, c, 0.9 * clampf(t * 8, 0, 1), 24, w.clock * 0.015, 6)
	w.ink.wedge(z.pos, z.r - 15, z.r - 8, -PI / 2, TAU * t, c, 0.5, 4)

## Iron shards and earth, and a black place that stays for a while.
func _blow(b: Dictionary, k: float) -> void:
	var P := w.powder
	var r: float = b.r
	w.ink.disc(b.pos, r * 0.55, Color("1c1410"), 0.55 * minf(1, b.t * 20) * pow(1 - k, 0.7), 3)
	var hot := clampf(b.t / 0.26, 0, 1)
	if hot < 1:
		P.shine(b.pos, 50, r * 1.7 * (0.7 + 0.3 * hot), Powder.FIRE, 1.0 - hot * hot)
		P.star(b.pos, 56, r * 0.9, MATCH, hot, b.own)
		P.star(b.pos, 50, r * 0.58, Color("ff7a2a"), hot * 0.8, b.own + 0.4)
		w.ink.ring(b.pos, r * (0.25 + 0.75 * sqrt(hot)), 22 * (1 - hot) + 2, Sides.mark(b.team, MATCH), 0.95 * (1 - hot), 5)   # no wider than it reaches
		w.ink.disc(b.pos, r * (0.3 + 0.68 * sqrt(hot)), Sides.of(b.team, Powder.FIRE), 0.45 * (1 - hot), 4)
	var fly := clampf(b.t / 0.5, 0, 1)
	if fly < 1:
		for i in 11 if b.big else 7:
			var own := Flames._own(i * 3 + b.own * 13)
			var d := Vector2.from_angle(i * 2.39996 + b.own * 6)
			var far := r * (0.35 + 0.7 * own) * (1 - pow(1 - fly, 2))
			var h := 30 + (220 + 160 * own) * fly * (1 - fly)
			if i % 2:
				P.streak(b.pos + d * far, h, -d, 64 * (1 - fly), 11, 0.95 * (1 - fly), own, MATCH)
			else:
				P.speck(b.pos + d * far, h, 7 * (1 - 0.6 * fly), Powder.CREAM if i % 4 else Powder.FIRE, 1 - fly)
	var out := 1 - pow(1 - k, 3)
	var many := 15 if b.big else 9
	for i in many:
		var own := Flames._own(i * 5 + b.own * 9)
		var d := Vector2.from_angle(i * 2.39996 + b.own * 6)
		var far := r * (0.10 + 0.74 * sqrt((i + 0.5) / many)) * (0.35 + 0.65 * out)
		P.smoke(b.pos + d * far, 20 + (40 + 110 * own) * out, (60 + 66 * out) * (0.75 + 0.5 * own) * (1.0 if b.big else 0.85), 0.72 * pow(1 - k, 1.5) * smoothstep(0, 0.05, k), own, (own - 0.5) * 3 * k + i, EARTH if i % 3 == 0 else Color("8f8681") if i % 3 == 1 else Color("b3aaa4"))
