class_name Thickets
extends Node3D
## Everything the Green Man makes grow: his brambles, the vines he throws, what the ground does when he slams it, and the spring that brings back the fallen.
## Reads the match and never changes it.

const GOLD := Color("ffc23c")
const SPRING := Color("a8ec6c")
const BLOSSOM := Color("fff0f2")
const EARTH := Color("6e5238")
const AUTUMN := [Color("f2801a"), Color("f2b820"), Color("a3a82e"), Color("c87432")]
const FRESH := [Color("a8ec6c"), Color("fff0f2"), Color("f6c3d2"), Color("d9f79a")]
const DYED := { bramble = 0.75, vine = 0.7, spring = 0.6 }   ## how far an enemy's turn red
const LINK := 62.0               ## how long one piece of vine is
const THICK := 78.0              ## and how thick, as a share of a model one unit across
const CLUMPS := 13               ## how many clumps of brambles stand in a thicket

var w: World
var meshes := {}
var pieces := {}                 ## key -> a clump or a length of vine that is standing
var keep := {}
var held := {}                   ## hero id -> where their vines last reached
var lashes: Array[Dictionary] = []   ## vines on their way back to him
var quakes: Array[Dictionary] = []   ## ground that he broke open
var broke := 0                   ## how many times so far, so that each keeps its own brambles
var risen: Array[Dictionary] = []    ## flowers where someone has just stood up
var leaf: ArrayMesh
var drift := 0.0                 ## when the next leaves fall

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for k in pieces:
		pieces[k].queue_free()
	pieces.clear()
	held.clear()
	lashes.clear()
	quakes.clear()
	risen.clear()

func _piece(key: String, what: String, t: Transform3D, team: int) -> void:
	keep[key] = true
	var m: MeshInstance3D = pieces.get(key)
	if m == null:
		if not meshes.has(what):
			var inner: Node = load("res://models/greenman_%s.glb" % what).instantiate()
			var from: MeshInstance3D = inner.find_children("*", "MeshInstance3D", true, false)[0]
			meshes[what] = [from.mesh, Figures._sighted(from.get_active_material(0))]
			inner.free()
		m = MeshInstance3D.new()
		m.mesh = meshes[what][0]
		m.material_override = meshes[what][1]
		Figures.dye(m, team, DYED[what])
		pieces[key] = m
		add_child(m)
	m.visible = w.in_view(Vector2(t.origin.x, t.origin.z), 140)
	m.transform = t

## A clump at p. up: 0 still under the ground, 1 fully grown.
func _stand(key: String, what: String, p: Vector2, turn: float, size: float, up: float, team: int) -> void:
	if up > 0.02:
		var wide := size * (0.35 + 0.65 * minf(up, 1.15))
		_piece(key, what, Transform3D(Basis(Vector3.UP, turn) * Basis.from_scale(Vector3(wide, size * up, wide)), Vector3(p.x, (up - 1) * size * 0.3, p.y)), team)

func frame(dt: float) -> void:
	keep.clear()
	var g := w.g
	for z in g.zones:
		if z.look == "brambles" and w.growths._lit(z.pos):
			_thicket(z)
	for p in g.projs:
		if p.look == "vine":
			_thrown(p)
	for h in g.heroes:
		if h.waking and w.shown(h):
			_spring(h)
		if h.sub != "greenman" or h.dead or not w.shown(h):
			held.erase(h.id)
			continue
		if h.vine:
			_hold(h)
		elif held.has(h.id):
			if not g.projs.any(func(p): return p.look == "vine" and p.src == h):
				lashes.append({ h = h, at = held[h.id], t = 0.0 })
				held.erase(h.id)
		if h.quick > 0:
			_quick(h)
	for l in lashes:
		l.t += dt / 0.3
		var k := clampf(1 - l.t, 0, 1)
		if k > 0.05 and not l.h.dead and w.shown(l.h):
			var from := _hand(l.h, 0)
			for side in 2:
				var a := _hand(l.h, side)
				_rope("l%d_%d" % [l.h.id, side], a, a.lerp(l.at, k * k), 26.0 * (1 if side else -1), 9.0, l.h.team, 0.8)
	lashes = lashes.filter(func(l): return l.t < 1)
	for q in quakes:
		q.t += dt
		_broken(q)
	quakes = quakes.filter(func(q): return q.t < 1.1)
	for r in risen:
		r.t += dt
		_flowers(r.id, r.p, 1.0, clampf(1 - (r.t - 0.5) / 0.7, 0, 1), r.team)
	risen = risen.filter(func(r): return r.t < 1.2)
	if w.clock >= drift:
		drift = w.clock + 0.09
	for k in pieces.keys():
		if not keep.has(k):
			pieces[k].queue_free()
			pieces.erase(k)

## Brambles break out of the ground from the middle outwards, and sink back when their time is over.
func _thicket(z: Dictionary) -> void:
	var t: float = z.t - w.blend * Game.STEP
	var age: float = z.dur - t
	var a := clampf(t * 3, 0, 1)
	var c := Sides.area(z.team, z.src.id)
	w.marks.area(z.pos, z.r, c, 0.7 * a * clampf(age * 5, 0, 1), 0, w.clock * 0.004)
	w.ink.wedge(z.pos, z.r - 16, z.r - 9, -PI / 2, TAU * clampf(t / z.dur, 0.001, 0.999), c, 0.6 * a, 5)  # how long they still stand
	w.ink.disc(z.pos, z.r * clampf(age * 4, 0, 1), EARTH.darkened(0.45), 0.34 * a)
	for i in CLUMPS:  # a sunflower's spacing, so they never stand in rows
		var d: float = z.r * 0.84 * sqrt((i + 0.35) / CLUMPS)
		var p: Vector2 = z.pos + Vector2.from_angle(i * 2.39996 + z.id) * d
		var up := Growths._spring(age * 1.15 - d / z.r * 0.28) * clampf((t - 0.14 * fmod(i * 0.37, 1.0)) * 3.5, 0, 1)
		var sway := 1 + 0.035 * sin(w.clock * 2.6 + i * 1.7)
		_stand("b%d_%d" % [z.id, i], "bramble", p, i * 2.1 + z.id, z.r * (0.40 + 0.09 * fmod(i * 0.618, 1.0)) * sway, up * 1.05, z.team)
	if not z.has("burst"):
		z.burst = true
		for i in 7:
			w.puff(z.pos + Vector2.from_angle(i * TAU / 7) * z.r * 0.55, 14, null, 5, EARTH, 190, 11, 0.6)
			leaves(z.pos + Vector2.from_angle(i * TAU / 7 + 0.4) * z.r * 0.5, 40, 4, z.team, 210)
		w.puff(z.pos, 12, null, 8, Color("a08a68"), 210, 22, 0.8, true)

## One of his hands, or something near it while he has no figure. 0 is the left.
func _hand(h: Unit, side: int) -> Vector3:
	var f: Figure = w.figures.get(h.id)
	var p := w.at(h)
	var q := Vector3(p.x, 110, p.y) + Vector3(cos(h.face), 0, sin(h.face)) * 45
	if f and f.visible:
		for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
			var b := s.find_bone(["Hand_L", "Hand_R"][side])
			if b >= 0:
				return s.global_transform * s.get_bone_global_pose(b).origin
	return q

## A vine from a to b in lengths that join up. bow: how far it swings out to the side. wave: how much it writhes.
func _rope(key: String, a: Vector3, b: Vector3, bow: float, wave: float, team: int, thin := 1.0) -> void:
	var long := a.distance_to(b)
	if long < 12:
		return
	var n := clampi(roundi(long / LINK), 1, 16)
	var along := (b - a) / long
	var side := along.cross(Vector3.UP).normalized()
	var at := func(i: int) -> Vector3:
		var k := float(i) / n
		var s := sin(k * PI)
		return a.lerp(b, k) + side * (bow * s + wave * s * sin(k * 9 - w.clock * 13)) + Vector3.UP * (wave * 0.7 * s * cos(k * 8 - w.clock * 11) - minf(long * 0.03, 12) * s)
	var p: Vector3 = at.call(0)
	for i in n:
		var q: Vector3 = at.call(i + 1)
		var x := q - p
		var z := x.normalized().cross(Vector3.UP).normalized() if absf(x.normalized().y) < 0.95 else Vector3.BACK
		var y := z.cross(x.normalized())
		var turn := i * 1.1 + w.clock * 2
		var thick := THICK * thin * (1 - 0.35 * float(i) / n)
		_piece("%s_%d" % [key, i], "vine", Transform3D(Basis(x * 1.04, (y * cos(turn) + z * sin(turn)) * thick, (z * cos(turn) - y * sin(turn)) * thick), p), team)
		p = q

## On their way out.
func _thrown(p: Dictionary) -> void:
	var h: Unit = p.src
	if not w.shown(h) or h.dead:
		return
	var q: Vector2 = p.pos - p.vel * Game.STEP * (1 - w.blend)
	var tip := Vector3(q.x, 78, q.y)
	held[h.id] = tip
	for side in 2:
		_rope("t%d_%d" % [h.id, side], _hand(h, side), tip, 22.0 * (1 if side else -1), 15.0, p.team)
	if int(w.clock * 60) % 3 == 0:
		leaves(q, 70, 1, p.team, 90)

## Fast round someone, and drawing the life out of them.
func _hold(h: Unit) -> void:
	var u: Unit = h.vine.on
	if not w.shown(u):
		return
	var p := w.at(u)
	var high := minf(w.height_of(u) * 0.5, 120)
	var to := Vector3(p.x, high, p.y)
	held[h.id] = to
	var t: float = Data.GREENMAN.vine_time - h.vine.t
	var tight := 1 - exp(-t * 12)
	var far := w.at(h).distance_to(p)
	for side in 2:
		_rope("t%d_%d" % [h.id, side], _hand(h, side), to, lerpf(22, 9, tight) * (1 if side else -1) * clampf(far / 300, 0.4, 1), lerpf(15, 3, tight), h.team)
	var c := Sides.of(h.team, GOLD)
	for i in 4:  # what they lose runs along the vines to him
		var k := fmod(w.clock * 1.7 + i / 4.0, 1.0)
		var q := p.lerp(w.at(h), k)
		w.ink.line(q, q.move_toward(p, 46), 17 * sin(k * PI) + 3, c, 0.9 * sin(k * PI), high + 14, 0)
	var n := 6
	for loop in 2 if u.kind == "hero" else 1:  # wound about their body
		var r: float = (u.r * 1.02 + 4) * (1 if loop else 1.12)
		var y := high * (1.15 if loop else 0.62)
		for i in n:
			var a0 := i * TAU / n + w.clock * (0.7 if loop else -0.9)
			var a1 := a0 + TAU / n
			var x: Vector3 = Vector3(cos(a1) - cos(a0), 0, sin(a1) - sin(a0)) * r
			var out := Vector3(cos((a0 + a1) / 2), 0, sin((a0 + a1) / 2))
			_piece("h%d_%d_%d" % [h.id, loop, i], "vine", Transform3D(Basis(x * 1.1, Vector3.UP * 52 * tight, out * 52 * tight), Vector3(p.x + cos(a0) * r, y + 9 * sin(a0 * 2 + loop), p.y + sin(a0) * r)), h.team)
	w.ink.ring(p, u.r * 1.5 + 6, 5, c, 0.55 + 0.3 * sin(w.clock * 9), 5)

func quake(p: Vector2, r: float, a: float, team: int) -> void:
	broke += 1
	quakes.append({ p = p, r = r, a = a, t = 0.0, team = team, id = broke })
	for i in 10:
		var q := p + Vector2.from_angle(a + i * TAU / 10) * r * (0.45 + 0.35 * (i % 2))
		w.puff(q, 8, null, 3, Color("b39a74"), 130, 20, 0.75, true)
		w.puff(q, 12, null, 3, EARTH, 250, 9, 0.6)
	leaves(p, 90, 16, team, 330)

## Cracks that run out from under his fists, and brambles that jump out of them.
func _broken(q: Dictionary) -> void:
	var out := 1 - pow(1 - clampf(q.t / 0.16, 0, 1), 2)
	var fade := clampf((1.1 - q.t) * 2.2, 0, 1)
	var c := Sides.of(q.team, GOLD)
	var spent := clampf(1 - q.t * 2.4, 0, 1)
	w.ink.disc(q.p, q.r * 0.34 * out, Color("20130c"), 0.5 * fade, 2.6)
	w.ink.disc(q.p, q.r * 0.3 * out, c, 0.5 * spent, 2.8)
	for i in 8:  # they zigzag, fork, and are never of one length
		var a: float = q.a + i * TAU / 8 + 0.3 * sin(i * 5.3 + q.a)
		_crack(q.p + Vector2.from_angle(a) * q.r * 0.12, a, q.r * (0.62 + 0.24 * fmod(i * 0.618, 1.0)) * out, 21, i * 3.7 + q.a, c, fade, spent, 2)
	w.ink.ring(q.p, q.r * out, 14 * clampf(1 - q.t * 3, 0, 1) + 1, c, 0.9 * clampf(1 - q.t * 3, 0, 1), 6)
	for i in 9:
		var d: float = q.r * (0.5 if i % 3 == 0 else 0.82)
		var late: float = q.t - d / q.r * 0.13
		_stand("q%d_%d" % [q.id, i], "bramble", q.p + Vector2.from_angle(q.a + i * 2.39996) * d, i * 1.7, 58.0 + 14 * (i % 3), Growths._spring(late * 1.7) * clampf((0.62 - late) * 4.5, 0, 1), q.team)

func _crack(p: Vector2, a: float, long: float, wide: float, odd: float, c: Color, fade: float, spent: float, forks: int) -> void:
	var n := 5
	for j in n:
		var to := p + Vector2.from_angle(a + 0.75 * sin(odd + j * 2.6)) * long / n
		var thin := wide * (1 - float(j + 1) / n)
		w.ink.line(p, to, wide * (1 - float(j) / n), Color("1c100a"), 0.9 * fade, 3.4, thin)
		w.ink.line(p, to, wide * 0.42 * (1 - float(j) / n), c, 0.95 * spent, 3.8, thin * 0.42)  # light in them, going out
		p = to
		if forks > 0 and j in [1, 2]:
			_crack(p, a + (0.9 if j == 1 else -0.8) * signf(sin(odd)), long * 0.4, thin * 0.75, odd + j, c, fade, spent, forks - 2)

## The fallen, with three seconds to lie there while spring comes up round them.
func _spring(h: Unit) -> void:
	var p := w.at(h)
	var t: float = h.waking.t - w.blend * Game.STEP
	var k := clampf(1 - t / Data.GREENMAN.wake_time, 0, 1)
	var c := Sides.of(h.team, SPRING)
	w.ink.disc(p, 92, c, 0.16 + 0.14 * k)
	w.ink.wedge(p, 92, 101, -PI / 2, TAU * clampf(k, 0.001, 0.999), c, 0.95, 5)
	w.ink.ring(p, 96, 3, c, 0.35, 4)
	for i in 3:  # light that climbs off the ground
		var up := fmod(w.clock * 0.8 + i / 3.0, 1.0)
		w.ink.ring(p, 86 - 30 * up, 5, c, (0.25 + 0.5 * k) * sin(up * PI), 10 + up * 190)
	_flowers(h.id, p, k * 1.25, 1.0, h.team)
	if w.clock >= drift:
		leaves(p + Vector2.from_angle(randf() * TAU) * randf_range(10, 80), 12, 1, h.team, 150 + 90 * k, true)
		if k < 0.75 and randf() < 0.45 and h.waking.by != h and not h.waking.by.dead and w.shown(h.waking.by):
			w.growths.flow(w.at(h.waking.by), h, SPRING)

func _flowers(id: int, p: Vector2, grown: float, there: float, team: int) -> void:
	for i in 9:
		var late := i * 0.085
		var up := smoothstep(late, late + 0.3, grown) * there
		_stand("s%d_%d" % [id, i], "spring", p + Vector2.from_angle(i * 2.39996 + id) * (26 + 19 * sqrt(i)) * Vector2(1.1, 0.9), i * 1.3, (54 + 16 * (i % 3)) * (1 + 0.04 * sin(w.clock * 3 + i)), up, team)

## Someone stands up again.
func bloom(id: int, p: Vector2, team: int) -> void:
	risen.append({ id = id, p = p, t = 0.0, team = team })
	leaves(p, 60, 26, team, 360, true)
	w.puff(p, 50, null, 14, Sides.of(team, SPRING), 260, 7, 0.8)
	w.puff(p, 90, null, 10, Sides.of(team, BLOSSOM), 200, 6, 0.9)

## Leaves that fly off him while he is quick, and how long that will last.
func _quick(h: Unit) -> void:
	var p := w.at(h)
	if h == w.me:
		w.ink.wedge(p, 62, 68, -PI / 2, TAU * 0.999, GOLD, 0.2)
		w.ink.wedge(p, 62, 68, -PI / 2, TAU * clampf(h.quick / Data.GREENMAN.quick_time, 0.001, 0.999), GOLD, 0.95)
	if h.vel.length() < 30:
		return
	var back := -h.vel.normalized()
	for i in 4:
		var off := back.orthogonal() * (i - 1.5) * 17
		w.ink.line(p + off + back * (105 + 24 * sin(w.clock * 17 + i * 2)), p + off + back * 22, 0, Sides.of(h.team, GOLD), 0.55, 34 + 26 * (i % 3), 6)
	if w.clock >= drift:
		leaves(p + back * 20, 70, 2, h.team, 90)

## Leaves that are thrown up and flutter down. fresh: green ones and petals instead of autumn's.
func leaves(p: Vector2, high: float, n: int, team: int, speed: float, fresh := false) -> void:
	if not w.in_view(p, 200):
		return
	if leaf == null:
		leaf = ArrayMesh.new()
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-1, 0.25, 0), Vector3(-0.2, 0, -0.55), Vector3(0.35, 0, -0.42), Vector3(1.1, 0.2, 0), Vector3(0.35, 0, 0.42), Vector3(-0.2, 0, 0.55), Vector3(0, 0.3, 0)])
		arr[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 6, 1, 2, 6, 2, 3, 6, 3, 4, 6, 4, 5, 6, 5, 0, 6])
		leaf.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		leaf.surface_set_material(0, m)
	var e := CPUParticles3D.new()
	e.position = Vector3(p.x, high, p.y)
	e.one_shot = true
	e.explosiveness = 0.92
	e.amount = n
	e.lifetime = 1.25
	e.direction = Vector3.UP
	e.spread = 80
	e.initial_velocity_min = speed * 0.35
	e.initial_velocity_max = speed
	e.gravity = Vector3(0, -190, 0)
	e.damping_min = speed * 0.5
	e.damping_max = speed * 0.9
	e.set_particle_flag(CPUParticles3D.PARTICLE_FLAG_ROTATE_Y, true)
	e.angle_min = -180
	e.angle_max = 180
	e.angular_velocity_min = -360
	e.angular_velocity_max = 360
	e.scale_amount_min = 6
	e.scale_amount_max = 11
	var size := Curve.new()
	size.add_point(Vector2(0, 0.7))
	size.add_point(Vector2(0.15, 1))
	size.add_point(Vector2(0.75, 1))
	size.add_point(Vector2(1, 0))
	e.scale_amount_curve = size
	var hues := Gradient.new()
	hues.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	hues.offsets = PackedFloat32Array([0.0, 0.3, 0.6, 0.8])
	hues.colors = PackedColorArray((FRESH if fresh else AUTUMN).map(func(c): return Sides.of(team, c)))
	e.color_initial_ramp = hues
	e.mesh = leaf
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(e)
	e.emitting = true
	e.finished.connect(e.queue_free)
