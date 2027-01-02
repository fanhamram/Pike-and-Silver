class_name Growths
extends Node3D
## Everything Leshy makes grow: the spore cloud, the mushrooms, the roots, the poison on its victims and the health flowing back.
## Reads the match and never changes it.

const MINT := Color("7df0b0")    ## health, and the numbers that tell of it
const ROT := Color("c45ae0")     ## poison

const DYED := { shrooms = 0.9, roots = 0.7 }   ## how far an enemy's turn red

static var soft: StandardMaterial3D

var w: World
var meshes := {}
var pieces := {}                 ## key -> a root or a mushroom that is standing
var clouds := {}                 ## zone id -> its spores
var bursts: Array[Dictionary] = []   ## roots that broke the ground and sink again
var threads: Array[Dictionary] = []  ## health on its way from a victim to an ally
var keep := {}

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for d in [pieces, clouds]:
		for k in d:
			d[k].queue_free()
		d.clear()
	bursts.clear()
	threads.clear()

func _mesh(what: String) -> Mesh:
	if not meshes.has(what):
		var inner: Node = load("res://models/leshy_%s.glb" % what).instantiate()
		var m: MeshInstance3D = inner.find_children("*", "MeshInstance3D", true, false)[0]
		var mat: ShaderMaterial = Figures._sighted(m.get_active_material(0))
		if what == "shrooms":
			mat.set_shader_parameter("tint", Color(0.8, 0.66, 0.8))  # so that the sun does not bleach the caps
		meshes[what] = [m.mesh, mat]
		inner.free()
	return meshes[what][0]

## Stands one piece at p. up: 0 still under the ground, 1 fully grown.
func _stand(key: String, what: String, p: Vector2, turn: float, size: float, up: float, team: int) -> void:
	keep[key] = true
	var m: MeshInstance3D = pieces.get(key)
	if m == null:
		m = MeshInstance3D.new()
		m.mesh = _mesh(what)
		m.material_override = meshes[what][1]
		Figures.dye(m, team, DYED[what])
		pieces[key] = m
		add_child(m)
	m.visible = up > 0.02 and w.in_view(p, 120)
	m.position = Vector3(p.x, (up - 1) * size * 0.35, p.y)
	m.rotation.y = turn
	m.scale = Vector3(size * (0.45 + 0.55 * up), size * maxf(up, 0.02), size * (0.45 + 0.55 * up))

## Springs up past its height and settles: t seconds after it started to grow.
static func _spring(t: float) -> float:
	if t <= 0:
		return 0.0
	return 1 - exp(-t * 9) * cos(t * 15)

func frame(dt: float) -> void:
	keep.clear()
	var g := w.g
	var on := {}
	for z in g.zones:
		if z.look == "spores":
			if z.get("host") and not w.shown(z.host) or not z.get("host") and not _lit(z.pos):
				continue
			on[z.id] = true
			_cloud(z)
		elif z.look == "bloom" and _lit(z.pos):
			_bloom(z)
		elif z.look == "mushroom" and _lit(z.pos):
			_sprig(z)
	for id in clouds.keys():
		if not on.has(id):  # the last spores drift away
			var c: CPUParticles3D = clouds[id]
			c.emitting = false
			get_tree().create_timer(2.0).timeout.connect(c.queue_free)
			clouds.erase(id)
	for h in g.heroes:
		if not h.dead and h.root > 0 and h.root_look == "roots" and w.shown(h):
			_stand("held%d" % h.id, "roots", w.at(h), h.id * 1.3, 92, minf(1.1, _spring(h.root_most - h.root + 0.05)) * clampf(h.root * 5, 0, 1), 1 - h.team)
	for p in g.projs:
		if p.look == "roots":
			_furrow(p)
	for b in bursts:
		b.t += dt
		_stand(b.key, "roots", b.p, b.turn, b.size, _spring(b.t * 1.6) * clampf((0.8 - b.t) * 4, 0, 1), b.team)
	bursts = bursts.filter(func(b): return b.t < 0.8)
	for u in g.units:
		if u.poisons and not u.dead and w.shown(u) and w.in_view(u.pos, 60):
			_sick(u)
	for t in threads:
		t.t += dt / 0.42
		var k: float = t.t
		for i in 4:
			var q := clampf(k * 1.25 - i * 0.08, 0, 1)
			var p: Vector2 = t.from.lerp(w.at(t.to), q * q * (3 - 2 * q)) + t.side * sin(q * PI)
			w.ink.disc(p, 13 - i * 2.4, Sides.of(t.to.team, t.c), (1 - k * k) * (0.95 - i * 0.17), 70 + sin(q * PI) * 60)
	threads = threads.filter(func(t): return t.t < 1)
	for k in pieces.keys():
		if not keep.has(k):
			pieces[k].queue_free()
			pieces.erase(k)

## Whether your side can see that spot.
func _lit(p: Vector2) -> bool:
	if w.me == null:
		return true
	if Game.dimmed(w.me, p, 200):
		return false
	return w.g.near(p, 1500).any(func(u):
		var v := Game.view(u)
		return u.team == w.me.team and not u.dead and v[0].distance_to(p) < v[1] + 250)

func _cloud(z: Dictionary) -> void:
	var p: Vector2 = w.at(z.host) if z.get("host") else z.pos
	var c: CPUParticles3D = clouds.get(z.id)
	if c == null:
		c = _spores(54, z.r * 0.8, 1.5, 62, z.team)
		c.preprocess = 0.35
		clouds[z.id] = c
	c.position = Vector3(p.x, 26, p.y)
	var edge := Sides.mark(z.team, MINT)
	var a := clampf(z.t * 2, 0, 1)
	w.marks.area(p, z.r, edge, 0.85 * a, 0, w.clock * 0.02)
	var k := fmod(w.clock * 0.9, 1.0)
	w.ink.ring(p, z.r * (0.25 + 0.75 * k), 5, edge, 0.4 * (1 - k) * a, 4)

## Soft round puffs that rise and thin out. They stay where they were let go, so a cloud trails behind whoever carries it.
func _spores(n: int, r: float, life: float, size: float, team: int) -> CPUParticles3D:
	if soft == null:
		var fade := Gradient.new()
		fade.set_color(0, Color.WHITE)
		fade.add_point(0.45, Color(1, 1, 1, 0.62))
		fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
		var tex := GradientTexture2D.new()
		tex.gradient = fade
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1, 0.5)
		soft = StandardMaterial3D.new()
		soft.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		soft.vertex_color_use_as_albedo = true
		soft.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		soft.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		soft.billboard_keep_scale = true
		soft.albedo_texture = tex
	var e := CPUParticles3D.new()
	e.amount = n
	e.lifetime = life
	e.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	e.emission_ring_axis = Vector3.UP
	e.emission_ring_radius = r
	e.emission_ring_inner_radius = 0
	e.emission_ring_height = 50
	e.direction = Vector3.UP
	e.spread = 60
	e.gravity = Vector3(0, 22, 0)
	e.initial_velocity_min = 6
	e.initial_velocity_max = 26
	e.scale_amount_min = size * 0.55
	e.scale_amount_max = size * 1.5
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(0.4, 1))
	grow.add_point(Vector2(1, 0.8))
	e.scale_amount_curve = grow
	var mix := Gradient.new()
	var rot := Sides.of(team, ROT)
	var mint := Sides.of(team, MINT)
	mix.set_color(0, Color(rot, 0))
	mix.add_point(0.25, Color(rot, 0.42))
	mix.add_point(0.6, Color(mint, 0.38))
	mix.set_color(mix.get_point_count() - 1, Color(mint, 0))
	e.color_ramp = mix
	var q := QuadMesh.new()
	q.size = Vector2.ONE * 2
	q.material = soft
	e.mesh = q
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(e)
	return e

func _bloom(z: Dictionary) -> void:
	var age: float = Data.LESHY.bloom_time - z.t
	var a := clampf(z.t * 2, 0, 1)
	var edge := Sides.mark(z.team, MINT)
	var wide: float = z.r * minf(1, age * 4)
	w.marks.area(z.pos, wide, edge, 0.9 * a, 0, w.clock * 0.01)
	var k := fmod(age / Data.LESHY.beat * 0.5, 1.0)
	w.ink.ring(z.pos, wide * k, 8, edge, 0.35 * (1 - k) * a, 4)
	for i in 34:  # a sunflower's spacing, so they never stand in rows
		var d: float = z.r * 0.95 * sqrt((i + 1.6) / 35.0)
		var p: Vector2 = z.pos + Vector2.from_angle(i * 2.39996 + z.id) * d
		var size := 62 + 34 * fmod(i * 0.618, 1.0)
		var up := minf(1.25, _spring(age - d / z.r * 0.3)) * clampf((z.t - 0.1 * fmod(i * 0.37, 1.0)) * 4, 0, 1)
		_stand("z%d_%d" % [z.id, i], "shrooms", p, i * 1.9, size * (1 + 0.04 * sin(w.clock * 3 + i)), up, z.team)
	if age < 0.1 and not z.has("puffed"):
		z.puffed = true
		for i in 9:
			w.puff(z.pos + Vector2.from_angle(i * TAU / 9) * z.r * 0.55, 30, null, 7, Sides.of(z.team, MINT if i % 2 else ROT), 210, 8, 0.9)

## The one mushroom that Leshy's poison leaves behind. It sinks away at the end of its time.
func _sprig(z: Dictionary) -> void:
	var age: float = z.dur - z.t
	var size := 120.0 if z.big else 84.0
	var edge := Sides.mark(z.team, MINT)
	var a := clampf(z.t, 0, 1)
	_stand("m%d" % z.id, "shrooms", z.pos, z.id * 1.9, size * (1 + 0.05 * sin(w.clock * 4)), minf(1.25, _spring(age)) * clampf(z.t * 3, 0, 1), z.team)
	w.marks.reach(z.pos, z.r, edge, 0.8 * a, 0, 0, 5)
	var k := fmod(w.clock * 0.8 + z.id * 0.3, 1.0)
	w.ink.ring(z.pos, z.r * k, 5, edge, 0.7 * (1 - k) * a, 4)

## Roots break the ground one after another as the line runs out.
func _furrow(p: Dictionary) -> void:
	var gone: float = p.get("furrow", 0.0)
	var far: float = p.pos.distance_to(p.get("start", p.pos))
	if not p.has("start"):
		p.start = p.pos
	if not _lit(p.pos):
		return
	while gone <= far:
		var q: Vector2 = p.start + Vector2.from_angle(p.a) * gone
		var i := int(gone / 62)
		bursts.append({ key = "b%d_%d" % [hash(p.start), i], p = q + Vector2.from_angle(p.a + PI / 2) * (16 if i % 2 else -16), turn = i * 2.1, size = 62.0 + 14 * (i % 3), t = 0.0, team = p.team })
		w.puff(q, 12, null, 3, Color("8a6a48"), 120, 7, 0.45)
		gone += 62
	p.furrow = gone

## Specks rising off the poisoned.
func _sick(u: Unit) -> void:
	var c := Sides.of(u.poisons[0].src.team, ROT)
	var p := w.at(u)
	var n := 4 if u.kind == "hero" else 2
	for i in n:
		var k := fmod(w.clock * 0.9 + i / float(n) + u.id * 0.31, 1.0)
		w.ink.disc(p + Vector2.from_angle(i * 2.4 + u.id + k * 1.5) * u.r * 0.8, (9 if u.kind == "hero" else 6) * (1 - k * 0.6), c, 0.95 * (1 - k), 20 + k * w.height_of(u))
	if u.kind == "hero":
		w.ink.ring(p, u.r * 1.15, 5, c, 0.7, 4)

func flow(from: Vector2, to: Unit, c := MINT) -> void:
	threads.append({ c = c, from = from, to = to, t = 0.0, side = (to.pos - from).orthogonal().normalized() * randf_range(-60, 60) })
