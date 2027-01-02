class_name Critters
extends Node3D
## Small life on the map: doves and ibises that fly up when somebody comes near, fish in the river and butterflies over the flowers.
## It is only a look. Each player's computer makes its own, and birds only notice those whom the player sees too, so they give nobody away.

const WARY := 270.0                 ## how near a hero may come
const USED := 190.0                 ## and a troop, which they are more used to
const DRAWN := 900.0                ## how far outside the screen they are still looked after
const KINDS := {
	dove = { flock = [5, 8], room = 125.0, size = 1.15, pace = 430.0, beats = 19.0 },
	ibis = { flock = [3, 5], room = 120.0, size = 1.15, pace = 330.0, beats = 9.0 },
}

var w: World
var flocks: Array[Dictionary] = []  ## { kind, at, birds, state (ground, up, gone, back), t }
var packs := {}                     ## kind -> MultiMesh
var shoal_mats: Array[ShaderMaterial] = []
var rng := RandomNumberGenerator.new()

func _init(world: World) -> void:
	w = world

func build(plan: Dictionary) -> void:
	rng.seed = 77
	_settle()
	for kind in KINDS:
		var n := 0
		for f in flocks:
			if f.kind == kind:
				for b in f.birds:
					b.i = n
					n += 1
		packs[kind] = _pack(_dove() if kind == "dove" else _ibis(), n, _mat("fowl"), true)
		for i in n:
			packs[kind].set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
	_fish()
	_butterflies(plan.get("bloom", []) + plan.get("lavender", []) + plan.get("broom", []))

func _mat(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % shader)
	m.set_shader_parameter("sight", w.sight.get_texture())
	return m

func _pack(mesh: Mesh, n: int, mat: ShaderMaterial, shadow := false) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true   # without them the mesh's own colours come out black
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = n
	for i in n:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-3000, -10, -3000), Vector3(17000, 1500, 17000))
	add_child(m)
	return mm

# ---------------------------------------------------------------- where they live

## Doves in the clearings of the Pantheon's woods, ibises along the other bank of the river.
func _settle() -> void:
	for i in 6000:
		if flocks.size() >= 20:
			break
		var kind := "dove" if i % 2 else "ibis"
		var p := Vector2(rng.randf(), rng.randf()) * GameMap.SIZE
		if kind == "ibis":
			var a := rng.randf_range(-6600, 6600)
			var q := Scenery.river_at(a)
			p = q + Scenery.current(q).orthogonal() * -(Scenery.RIVER_HALF + 35)
			if Scenery.river(p) < 0:
				p = q * 2 - p
		if p.x < 300 or p.y < 300 or p.x > GameMap.SIZE - 300 or p.y > GameMap.SIZE - 300 or _busy(p, kind):
			continue
		if flocks.any(func(f): return f.at.distance_to(p) < 1150) or flocks.filter(func(f): return f.kind == kind).size() >= 10:
			continue
		var birds: Array[Dictionary] = []
		for b in rng.randi_range(KINDS[kind].flock[0], KINDS[kind].flock[1]):
			var spot: Vector2 = Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * KINDS[kind].room
			birds.append({ i = 0, spot = spot, pos = p + spot, h = 0.0, face = rng.randf() * TAU, vel = Vector2.ZERO, rise = 0.0, fly = 0.0, beat = rng.randf() * TAU, peck = 0.0, pecks = 0.0, next = rng.randf() * 3, walk = p + spot, late = 0.0, size = KINDS[kind].size * rng.randf_range(0.88, 1.1) })
		flocks.append({ kind = kind, at = p, birds = birds, state = "ground", t = 0.0 })

func _busy(p: Vector2, kind: String) -> bool:
	if GameMap.road(p) < 430 or GameMap.in_base(p) >= 0 or GameMap.brush_near(p, 130) >= 0 or kind == "dove" and (Scenery.river(p) > -420 or GameMap.trail(p) < 60):
		return true
	for i in GameMap.trees_near(p):
		if p.distance_to(Vector2(GameMap.trees[i].x, GameMap.trees[i].y)) < GameMap.trees[i].z + 75:
			return true
	return GameMap.camps.any(func(c): return p.distance_to(c) < 380) or GameMap.SHOPS.any(func(s): return p.distance_to(s) < 420) or GameMap.rings.any(func(s): return p.distance_to(s) < 380)

# ---------------------------------------------------------------- what the birds do

func frame(dt: float) -> void:
	for m in shoal_mats:
		m.set_shader_parameter("middle", (w.look_at_point.x + w.look_at_point.y - GameMap.SIZE) / sqrt(2.0))
	var bad := Weather.dull(w.g) > 0.7 or w.g.gloom > 0.6
	for f in flocks:
		f.t += dt
		if not w.in_view(f.at, DRAWN):
			if f.state != "ground" or bad:   # nobody watches, so they may as well be where they belong
				_sit(f, bad)
			continue
		match f.state:
			"ground":
				var from := _scare(f)
				if from != Vector2.INF or bad:
					_rise(f, from if from != Vector2.INF else f.at + Vector2.from_angle(rng.randf() * TAU) * 200)
			"up":
				if f.t > 5:
					f.state = "gone"
					f.t = 0.0
					f.wait = rng.randf_range(18, 34)
			"gone":
				if f.t > f.wait and not bad:
					if _scare(f, 2.2) == Vector2.INF:
						_land(f)
					else:
						f.t = f.wait - 4
			"back":
				if f.birds.all(func(b): return b.fly == 0):
					f.state = "ground"
				elif _scare(f) != Vector2.INF:
					_rise(f, _scare(f))
		for b in f.birds:
			_bird(f, b, dt)

func _sit(f: Dictionary, away: bool) -> void:
	f.state = "gone" if away else "ground"
	f.t = 0.0
	f.wait = rng.randf_range(4, 14)
	for b in f.birds:
		b.pos = f.at + b.spot
		b.walk = b.pos
		b.h = 0.0
		b.fly = 0.0
		b.gone = away
		_show(f, b)

## Who comes too near, if the player sees them.
func _scare(f: Dictionary, k := 1.0) -> Vector2:
	for u in w.g.units:
		if u.dead or u.kind == "struct" or u.kind == "neutral":
			continue
		var far: float = (WARY if u.kind == "hero" else USED) * k
		if u.pos.distance_squared_to(f.at) < far * far and w.shown(u):
			return u.pos
	return Vector2.INF

func _rise(f: Dictionary, from: Vector2) -> void:
	f.state = "up"
	f.t = 0.0
	var away: Vector2 = (f.at - from).normalized()
	if w.in_view(f.at, 100):
		w.flutter = { pos = f.at, kind = f.kind }
	for b in f.birds:
		var d: Vector2 = (away + (b.pos - from).normalized() * 0.7 + Vector2.from_angle(rng.randf() * TAU) * 0.55).normalized()
		b.vel = d * KINDS[f.kind].pace * rng.randf_range(0.85, 1.15)
		b.rise = rng.randf_range(150, 230)
		b.late = clampf(b.pos.distance_to(from) / 900 + rng.randf() * 0.18, 0, 0.6)   # the nearest goes first
		b.turn = rng.randf_range(-0.5, 0.5)

func _land(f: Dictionary) -> void:
	f.state = "back"
	f.t = 0.0
	var d := Vector2.from_angle(rng.randf() * TAU)
	for b in f.birds:
		b.gone = false
		b.walk = f.at + b.spot
		b.from = b.walk + d * rng.randf_range(1300, 1500) + Vector2.from_angle(rng.randf() * TAU) * 120
		b.late = rng.randf() * 1.2
		b.fly = 1.0

func _bird(f: Dictionary, b: Dictionary, dt: float) -> void:
	var K: Dictionary = KINDS[f.kind]
	match f.state:
		"up":
			b.late -= dt
			if b.late > 0:
				return
			b.fly = minf(1, b.fly + dt * 5)
			b.vel = b.vel.rotated(b.turn * dt)
			b.pos += b.vel * dt * minf(1, b.fly)
			b.h += b.rise * dt
			b.face = lerp_angle(b.face, b.vel.angle(), 1 - exp(-dt * 9))
			b.beat += dt * K.beats * (1.25 if b.h < 150 else 1.0)
			b.peck = 0.0
			b.gone = f.t > 4.9
		"back":
			b.late -= dt
			var k := clampf(-b.late / 4.6, 0, 1)
			var e := 1 - pow(1 - k, 2.0)
			var to: Vector2 = b.from.lerp(b.walk, e)
			b.pos = to
			b.h = 620 * pow(1 - e, 1.15)
			b.face = (b.walk - b.from).angle()
			b.beat += dt * K.beats * (0.55 if k < 0.75 else 1.4)
			if k >= 1:
				b.fly = maxf(0, b.fly - dt * 5)
				b.h = 0.0
		"ground":
			b.next -= dt
			if b.next <= 0:
				b.next = rng.randf_range(0.7, 3.2)
				if rng.randf() < 0.35:
					b.walk = f.at + Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * K.room
				else:
					b.pecks = float(rng.randi_range(1, 3)) * TAU
			var d: Vector2 = b.walk - b.pos
			if d.length() > 3:
				b.face = lerp_angle(b.face, d.angle(), 1 - exp(-dt * 7))
				b.pos += d.normalized() * minf(d.length(), 42 * dt)
				b.h = 1.6 * absf(sin(b.beat))
				b.beat += dt * 11
			else:
				b.h = 0.0
				b.pecks = maxf(0, b.pecks - dt * 9)
			b.peck = 0.5 - 0.5 * cos(b.pecks)
	_show(f, b)

func _show(f: Dictionary, b: Dictionary) -> void:
	var mm: MultiMesh = packs[f.kind]
	var s: float = 0.0 if b.get("gone", false) else b.size
	if f.state == "up":
		s *= smoothstep(4.9, 3.9, f.t)
	elif f.state == "back":
		s *= smoothstep(0.0, 0.8, -b.late)
	mm.set_instance_transform(b.i, Transform3D(Basis(Vector3.UP, PI / 2 - b.face) * Basis.from_scale(Vector3.ONE * s), Vector3(b.pos.x, b.h, b.pos.y)))
	mm.set_instance_custom_data(b.i, Color(b.fly, b.beat, b.peck, 1.0 if f.kind == "dove" else 1.5))

# ---------------------------------------------------------------- their bodies

## A body lofted over rings: [how far forward, how high, half its width, half its height, colour]. part: 0, or 3 for what turns about `hinge` when it pecks.
static func _loft(st: SurfaceTool, rings: Array, part := 0.0, hinge := Vector2.ZERO, sides := 8) -> void:
	for r in rings.size() - 1:
		for s in sides:
			for c in [[r, s], [r + 1, s], [r + 1, s + 1], [r, s], [r + 1, s + 1], [r, s + 1]]:
				var g: Array = rings[c[0]]
				var a: float = TAU * (c[1] % sides) / sides
				st.set_color(Color(g[4], (hinge.y + 16) / 64))
				st.set_uv2(Vector2(hinge.x, part))
				st.add_vertex(Vector3(cos(a) * g[2], g[1] + sin(a) * g[3], g[0]))

## Both wings: [how far out, how far forward its front edge is, and its back edge, colour] from the shoulder to the tip.
static func _wings(st: SurfaceTool, y: float, list: Array) -> void:
	var long: float = list.back()[0]
	for side: float in [-1.0, 1.0]:
		for i in list.size() - 1:
			for c in [[i, 1], [i + 1, 1], [i + 1, 2], [i, 1], [i + 1, 2], [i, 2]]:
				var g: Array = list[c[0]]
				st.set_color(Color(g[3], 1))
				st.set_uv2(Vector2(g[0] / long, 1))
				st.add_vertex(Vector3(side * maxf(g[0], 0.1), y, g[c[1]]))

static func _legs(st: SurfaceTool, top: float, wide: float, thick: float, z: float, c: Color) -> void:
	for side: float in [-1.0, 1.0]:
		for v in [[-thick, top, 0], [thick, top, 0], [thick, 0, 0], [-thick, top, 0], [thick, 0, 0], [-thick, 0, 0], [-thick, 0.4, -1], [thick, 0.4, -1], [0, 0.4, 5]]:
			st.set_color(Color(c, 1))
			st.set_uv2(Vector2(top, 2))
			st.add_vertex(Vector3(side * wide + v[0], v[1], z + v[2]))

static func _dove() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var pale := Color("f2f0ee")
	var grey := Color("c3c6d2")
	_loft(st, [[-22, 7.5, 0, 0, grey], [-21, 7.6, 5.0, 0.7, grey], [-13, 8.4, 3.4, 1.6, pale], [-7, 9.0, 5.0, 4.2, pale], [0, 9.4, 6.0, 5.6, pale], [6, 10.6, 5.2, 5.4, Color("eddad4")], [10, 12.6, 3.2, 3.8, Color("e0c3bf")], [12, 13.6, 0, 0, pale]])
	_loft(st, [[7, 11.5, 0, 0, Color("dfc4c4")], [7.6, 13.5, 3.2, 3.4, Color("c9d2cf")], [9.6, 17.0, 2.9, 3.0, Color("d8dce4")], [11.6, 18.6, 3.3, 3.1, pale], [14.0, 18.5, 2.3, 2.2, pale], [15.2, 18.1, 0.9, 0.9, Color("d98a5b")], [18.0, 17.2, 0, 0, Color("b9683f")]], 3.0, Vector2(11.5, 7))
	_wings(st, 12.0, [[0, 6, -5, grey], [9, 8, -5.5, pale], [18, 6, -6.5, grey], [25, 0, -8, Color("8f95a8")], [30, -7, -10, Color("6b7084")]])
	_legs(st, 5.5, 2.2, 0.5, 1, Color("d8705f"))
	st.generate_normals()
	return st.commit()

static func _ibis() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var white := Color("f6f2e8")
	var black := Color("2a2833")
	_loft(st, [[-25, 15, 0, 0, black], [-23, 16.5, 4.2, 2.2, black], [-16, 20, 5.0, 3.6, Color("3a3744")], [-12, 22, 5.6, 5.0, white], [-3, 24, 7.2, 7.0, white], [6, 26, 6.0, 6.0, white], [12, 28.5, 3.0, 3.4, white], [14, 29.5, 0, 0, white]])
	_loft(st, [[9, 27, 0, 0, white], [11, 29, 2.6, 2.8, white], [14.5, 34, 1.9, 2.0, black], [14, 40, 1.6, 1.8, black], [14.5, 45, 1.8, 1.9, black], [17, 48.5, 2.9, 2.7, black], [20, 48.2, 2.2, 2.0, black], [23.5, 46.5, 1.2, 1.1, black], [29, 42.5, 0.9, 0.8, black], [32.5, 37, 0, 0, black]], 3.0, Vector2(28, 11))
	_wings(st, 28, [[0, 10, -7, white], [14, 12, -7, white], [28, 9, -8, white], [39, 2, -10, Color("d9d4cc")], [47, -7, -12, black]])
	_legs(st, 20, 2.8, 0.7, 1, Color("4a4148"))
	st.generate_normals()
	return st.commit()

static func _trout() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var back := Color("7f9a86")
	var flank := Color("d8dccb")
	_loft(st, [[-20, 0, 0, 0, back], [-19, 0, 0.5, 6.0, back], [-13, 0, 0.9, 1.6, back], [-7, 0, 2.2, 3.4, flank], [2, 0, 3.4, 5.0, flank], [9, 0, 3.0, 4.4, flank], [15, 0, 1.6, 2.4, Color("c9a077")], [18, 0, 0, 0, back]], 0.0, Vector2.ZERO, 6)
	st.generate_normals()
	return st.commit()

func _fish() -> void:
	shoal_mats.append(_mat("shoal"))
	shoal_mats.append(_mat("shoal"))
	shoal_mats[1].set_shader_parameter("rings", 1.0)
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var swims := _pack(_trout(), 72, shoal_mats[0])
	var ripples := _pack(quad, 72, shoal_mats[1])
	for i in 72:
		ripples.set_instance_custom_data(i, swims.get_instance_custom_data(i))

func _butterflies(flowers: Array) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	quad.subdivide_width = 1   # so that it folds in the middle
	var n := mini(flowers.size(), 260)
	var mm := _pack(quad, n, _mat("butterfly"))
	for i in n:
		var o: Dictionary = flowers[i * flowers.size() / n]
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(o.p.x, 0, o.p.y)))
