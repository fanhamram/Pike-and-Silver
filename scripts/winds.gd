class_name Winds
extends Node3D
## Everything Kratt's wind does: the scythe's path, the gust that drags, the storm he turns into, and the ring he is seen from.
## Reads the match and never changes it.

# How light each part is. Sides turns them blue or red.
const AIR := Color("dff3ea")
const STRAW := Color("f0c95a")
const STEEL := Color("cfe0f5")

var w: World
var gusts: Array[Dictionary] = []   ## lines the wind is still blowing along
var storms := {}                    ## hero id -> how long it has been turning
var walls := {}                     ## hero id -> the funnel round him

func _init(world: World) -> void:
	w = world

func clear() -> void:
	gusts.clear()
	storms.clear()
	for k in walls:
		walls[k].queue_free()
	walls.clear()

func frame(dt: float) -> void:
	for p in w.g.projs:
		if p.look == "gust":
			if not p.has("gust"):
				p.gust = { from = p.pos, a = p.a, far = 0.0, t = 0.0, team = p.team, seed = p.src.id * 1.7 }
				gusts.append(p.gust)
			p.gust.far = p.gust.from.distance_to(p.pos)
			p.gust.t = 0.0
			if int(p.gust.far / 90) > p.gust.get("puffs", -1):
				p.gust.puffs = int(p.gust.far / 90)
				w.puff(p.pos, 40, p.a + PI, 5, Sides.of(p.team, STRAW), 330, 5, 0.5)
				w.puff(p.pos, 14, p.a + PI, 2, Color("cdb98f"), 160, 15, 0.7, true)
	for s in gusts:
		s.t += dt
		_gust(s)
	gusts = gusts.filter(func(s): return s.t < 0.45)
	for h in w.g.heroes:
		if h.sub != "kratt" or h.dead or not w.shown(h):
			storms.erase(h.id)
			continue
		var p := w.at(h)
		if h.whirl:
			storms[h.id] = storms.get(h.id, 0.0) + dt
			_storm(h, p, storms[h.id])
		else:
			storms.erase(h.id)
		if h.sweep:
			_sweep(h, p)
		if h.veil > 0:
			_veil(h, p)
		elif h.haste > 0:
			_haste(h, p)
	for k in walls.keys():
		if not storms.has(k):
			walls[k].queue_free()
			walls.erase(k)
	for u in w.g.units:
		if u.drag and not u.dead and w.shown(u):
			var p := w.at(u)
			var back: Vector2 = (p - u.drag.by.pos).normalized()
			for i in 5:
				var side := back.orthogonal() * (i - 2) * u.r * 0.55
				w.ink.line(p + side + back * (150 - absf(i - 2) * 26), p + side, 0, Sides.of(u.drag.by.team, AIR), 0.75, 30 + 22 * (i % 3), 7)

## Streaks of air and straw that run back down the line to him.
func _gust(s: Dictionary) -> void:
	var d := Vector2.from_angle(s.a)
	var side := d.orthogonal()
	var fade := clampf(1 - s.t / 0.45, 0, 1)
	var air := Sides.of(s.team, AIR)
	var chaff := Sides.of(s.team, STRAW)
	var wide: float = Data.HEROES.kratt.abilities.E.w
	w.ink.line(s.from, s.from + d * s.far, wide, Sides.mark(s.team), 0.22 * fade)
	for i in 20:
		var k := fmod(i * 0.618 + s.seed + w.clock * (1.5 + 0.5 * fmod(i * 0.37, 1.0)), 1.0)
		var at: float = s.far * (1 - k)
		var off := (fmod(i * 0.381 + 0.13, 1.0) - 0.5) * wide * (0.45 + 0.6 * at / 800.0)
		var q: Vector2 = s.from + d * at + side * (off + sin(at * 0.016 + i) * 13)
		var straw := i % 4 == 0
		var long := 34.0 if straw else 130.0
		var bend := side * cos(at * 0.016 + i) * 13 * (0.4 if straw else 1.6)
		w.ink.line(q + d * minf(long, s.far - at) + bend, q, 2.0 if straw else 0.0, chaff if straw else air, (1.0 if straw else 0.9) * fade * sin(k * PI), 22 + 20 * (i % 4), 7.0 if straw else 13.0)

func _sweep(h: Unit, p: Vector2) -> void:
	var K := Data.KRATT
	var far: float = Data.HEROES.kratt.abilities.Q.range
	var t: float = h.sweep.t - w.blend * Game.STEP
	var gone: float = clampf(1 - t / K.sweep_time, 0.03, 1) * K.sweep_arc
	var from: float = h.sweep.dir + K.sweep_arc / 2
	w.ink.arc(p, 90, K.tip, from, -gone, Sides.of(h.team, AIR), 0.5, 60)
	w.ink.arc(p, K.tip, far, from, -gone, Sides.mark(h.team), 0.7, 62)
	w.ink.arc(p, far - 16, far + 4, from, -gone, Color.WHITE, 1.0, 64)
	for i in 7:
		var a: float = from - gone + i * 0.13
		if a < from:
			var q: Vector2 = p + Vector2.from_angle(a) * (K.tip + 110 * fmod(i * 0.618, 1.0))
			w.ink.line(q, q + Vector2.from_angle(a + 1.2) * 26, 3, Sides.of(h.team, STRAW), 1 - i / 8.0, 70)

## The ring from which he can be seen, unbroken once an enemy is inside it, and the time he has left. An enemy gets neither.
## While he still fades, a pale circle closes round him instead, and the ring comes up with it.
func _veil(h: Unit, p: Vector2) -> void:
	if Sides.foe(h.team):
		return
	var air := Sides.of(h.team, AIR)
	if h == w.me:
		var near_ := h.hid >= 1 and w.closest(h) > 0
		w.marks.reach(p, Data.KRATT.seen_from, Sides.mark(h.team), 1.0 if near_ else 0.6 if h.hid >= 1 else 0.35 * h.hid, 0 if near_ else 24, w.clock * 0.012)
	if h.hid < 1:
		w.ink.wedge(p, 62, 70, -PI / 2, TAU * 0.999, air, 0.2)
		w.ink.wedge(p, 62, 70, -PI / 2, TAU * clampf(h.hid, 0.001, 0.999), air, 0.95)
	else:
		w.ink.wedge(p, 62, 70, -PI / 2, TAU * clampf(h.veil / Data.KRATT.stalk_time, 0.001, 0.999), Sides.of(h.team, STRAW), 0.95)

## Quick wisps while he attacks faster, and the time that has left.
func _haste(h: Unit, p: Vector2) -> void:
	var left := clampf(h.haste / Data.KRATT.haste_time, 0.001, 0.999)
	if h == w.me:
		w.ink.wedge(p, 62, 70, -PI / 2, TAU * left, Sides.mark(h.team), 0.95)
	for i in 4:
		var a := w.clock * (8.0 + i) + i * 1.6
		w.ink.arc(p, 40 + i * 9, 46 + i * 9, a, 1.5, Sides.mark(h.team) if i % 2 else Sides.of(h.team, STRAW), 0.85 * minf(1, left * 4), 40 + i * 32)

func _storm(h: Unit, p: Vector2, t: float) -> void:
	var K := Data.KRATT
	var far: float = Data.HEROES.kratt.abilities.R.w
	var a := clampf(t * 6, 0, 1) * clampf(h.whirl.t * 5, 0, 1)
	var edge := Sides.mark(h.team)
	var air := Sides.of(h.team, AIR)
	var steel := Sides.of(h.team, STEEL)
	var straws := [Sides.of(h.team, Color("b98a34")), Sides.of(h.team, STRAW)]
	var ink := w.ink
	w.marks.area(p, far, edge, 0.75 * a, 0, t * 0.05)
	w.marks.reach(p, K.blades, steel, 0.8 * a)
	for i in 3:  # the air runs inward
		var k := fmod(t * 1.5 + i / 3.0, 1.0)
		ink.ring(p, lerpf(far, 120, k), 5, edge, 0.4 * sin(k * PI) * a, 5)
	for i in 12:
		var k := fmod(t * 1.15 + i * 0.618, 1.0)
		var r := lerpf(far * 0.97, 130, k)
		ink.arc(p, r - 5, r + 3, i * 2.4 + t * 7 + k * 3, 0.75, air, 0.8 * sin(k * PI) * a, 10 + 14 * (i % 4))
	for i in 5:  # blades, at the height of his arms and lower
		var r: float = K.blades * (1 - 0.13 * (i % 3))
		ink.arc(p, r - 34, r, t * 15.7 + i * TAU / 5, 1.0, steel, 0.75 * a, 84 - i * 15)
		ink.arc(p, r - 9, r, t * 15.7 + i * TAU / 5, 1.0, Color.WHITE, a, 86 - i * 15)
	_wall(h, p, t, a)
	for i in 44:  # straw
		var spin := i * 2.39996 + t * (9 - 4 * fmod(i * 0.37, 1.0))
		var r := 90 + 240 * fmod(i * 0.618, 1.0)
		var q := p + Vector2.from_angle(spin) * r
		ink.line(q, q + Vector2.from_angle(spin + PI / 2 + 0.25) * 36, 6, straws[mini(i % 3, 1)], a, 20 + 190 * fmod(i * 0.381, 1.0), 2)
	if int(t * 9) != int((t - 1.0 / 60) * 9):
		w.puff(p + Vector2.from_angle(t * 23) * 190, 14, t * 23 + PI / 2, 3, Color("cdb98f"), 210, 20, 0.8, true)

## Two open funnels, one inside the other and turning a little apart.
func _wall(h: Unit, p: Vector2, t: float, a: float) -> void:
	var n: Node3D = walls.get(h.id)
	if n == null:
		n = Node3D.new()
		for i in 2:
			var c := CylinderMesh.new()
			c.top_radius = 250.0 - i * 90
			c.bottom_radius = 105.0 - i * 35
			c.height = 300.0 - i * 40
			c.cap_top = false
			c.cap_bottom = false
			c.radial_segments = 40
			c.rings = 1
			var m := ShaderMaterial.new()
			m.shader = preload("res://shaders/storm.gdshader")
			m.set_shader_parameter("noise", w.noise_tex)
			m.set_shader_parameter("air", Sides.of(h.team, AIR))
			m.set_shader_parameter("chaff", Sides.of(h.team, STRAW))
			m.set_shader_parameter("dust", Sides.of(h.team, Color("997a52")))
			m.render_priority = 6 + i
			var o := MeshInstance3D.new()
			o.mesh = c
			o.material_override = m
			o.position.y = c.height / 2 + 4
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(o)
		walls[h.id] = n
		add_child(n)
	n.position = Vector3(p.x, 0, p.y)
	n.scale = Vector3(1, 0.3 + 0.7 * a, 1) * (0.6 + 0.4 * a)
	for i in 2:
		var m: ShaderMaterial = n.get_child(i).material_override
		m.set_shader_parameter("age", t * (1.0 + i * 0.35))
		m.set_shader_parameter("strength", a)
