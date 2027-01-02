class_name Tremors
extends Node3D
## What the Golem does to the ground and to whoever he gets hold of: the boulder he tears out and how it rolls and breaks, the earth that splits where he lands and where his
## fists come down, and the one who hangs from his hand or flies out of it.
## Reads the match and never changes it.

const EMBER := Color("ffb04e")
const HEART := Color("fff0b8")
const CLAY := Color("8b8d8e")
const EARTH := Color("7a5f45")
const DUST := Color("b9a684")
const BITS := { vertumnus = [Color("e07a1c"), Color("f4cf7a")], stove = [Color("1f7a50"), Color("e0a036")] }   ## outfit -> what his boulder breaks into: pumpkin and its seeds, glazed tiles
const PITCH := Color("1a100c")
const ROCK := 0.475              ## the boulder's radius in its own model
const LASTS := 1.3               ## how long the ground stays split

var w: World
var rocks := {}                  ## outfit -> the mesh and material of the boulder that goes with it, once it has been needed
var split: ArrayMesh             ## cracks, one unit across to every side
var chip: ArrayMesh
var loads := {}                  ## hero id -> the boulder he is lifting
var splits: Array[Dictionary] = []
var keep := {}

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for id in loads:
		loads[id].queue_free()
	loads.clear()
	for s in splits:
		s.node.queue_free()
	splits.clear()

func _stone(h: Unit) -> MeshInstance3D:
	if not rocks.has(h.skin):
		var own := Skins.gear("golem", h.skin)
		var inner: Node = load(own if own else "res://models/golem_boulder.glb").instantiate()
		var from: MeshInstance3D = inner.find_children("*", "MeshInstance3D", true, false)[0]
		rocks[h.skin] = [from.mesh, Figures._sighted(from.get_active_material(0))]
		inner.free()
	var m := MeshInstance3D.new()
	m.mesh = rocks[h.skin][0]
	m.material_override = rocks[h.skin][1]
	Figures.dye(m, h.team, 0.55)
	return m

func frame(dt: float) -> void:
	keep.clear()
	for h in w.g.heroes:
		if h.sub != "golem" or h.dead or not w.shown(h):
			continue
		if h.cast and h.cast.key == "E" and not h.cast.get("turn", false):
			_lift(h)
		if h.grip:
			_grip(h)
	for id in loads.keys():
		if not keep.has(id):
			loads[id].queue_free()
			loads.erase(id)
	for u in w.g.units:
		if u.shove and u.shove.has("lands") and not u.dead:
			_flying(u)
	for s in splits:
		s.t += dt
		_opened(s)
	for i in range(splits.size() - 1, -1, -1):
		if splits[i].t >= LASTS:
			splits[i].node.queue_free()
			splits.remove_at(i)

# ---------------------------------------------------------------- the boulder

## Between his two hands.
func _hands(h: Unit) -> Vector3:
	return (w.thickets._hand(h, 0) + w.thickets._hand(h, 1)) / 2

## It comes up out of the ground with his hands, and the earth it lay in falls off it.
func _lift(h: Unit) -> void:
	var t: float = h.cast.dur - h.cast.t + w.blend * Game.STEP   # the clip reaches the ground at .16 and has it out at .31
	if t < 0.15:
		return
	keep[h.id] = true
	var m: MeshInstance3D = loads.get(h.id)
	var p := w.at(h) + Vector2.from_angle(h.face) * 70 * Data.size(h.sub, h.level)
	if m == null:
		m = _stone(h)
		loads[h.id] = m
		add_child(m)
		w.puff(p, 10, null, 9, EARTH, 210, 11, 0.6)
		w.puff(p, 10, null, 6, DUST, 120, 20, 0.7, true)
		ground(p, 74 * Data.size(h.sub, h.level), h.face, h.team, false)
	var r := Game.wide(h, "E") / 2
	var q := _hands(h)
	var up := smoothstep(0.15, 0.31, t)
	m.visible = w.in_view(p, 200)
	m.position = Vector3(p.x, -r * 0.6, p.y).lerp(q + Vector3.UP * r * lerpf(0.1, 0.55, smoothstep(0.3, 0.42, t)), up)
	m.basis = Basis(Vector3(1, 0.4, 0).normalized(), t * 3 + h.id).scaled(Vector3.ONE * r / ROCK * 0.94)
	if t < 0.45 and int(w.clock * 60) % 3 == 0:
		w.puff(Vector2(m.position.x, m.position.z), m.position.y, null, 1, EARTH, 70, 7, 0.5)

## Out of his hands in a low arc, and then it rolls and hops.
func roll(p: Dictionary, q: Vector2) -> void:
	var age: float = w.clock - p.born
	if p.node.get_child_count() == 0:
		p.node.add_child(_stone(p.src))
		var from := _hands(p.src) if not p.src.dead and w.shown(p.src) else Vector3(q.x, 150, q.y)
		p.from = from - Vector3(q.x, 0, q.y)
		p.gone = 0.0
		p.last = q
	p.gone += q.distance_to(p.last)
	p.last = q
	var r: float = p.r
	var k := clampf(age / 0.24, 0, 1)
	var hop: float = absf(sin((age - 0.24) * 11)) * 34 * exp(-(age - 0.24) * 3.2) if k >= 1 else 0.0
	p.node.position = Vector3(q.x + p.from.x * (1 - k), lerpf(p.from.y, r * 0.92, k * k) + hop, q.y + p.from.z * (1 - k))
	var d := Vector2.from_angle(p.a)
	p.node.basis = Basis(Vector3(d.y, 0, -d.x), p.gone / r * 0.9).scaled(Vector3.ONE * r / ROCK)
	if k >= 1:
		if not p.has("down"):
			p.down = true
			w.puff(q, 8, null, 7, DUST, 170, 18, 0.6, true)
		w.ink.line(q - d * 150, q - d * r * 0.4, 0, Sides.of(p.team, EMBER), 0.55, 4, r * 1.5)
		w.ink.line(q - d * 210, q, r * 0.5, PITCH, 0.35, 3.4, r * 1.1)
		if int(w.clock * 60) % 2 == 0:
			w.puff(q - d * r * 0.7, 6, p.a + PI, 1, DUST, 120, 17, 0.55, true)

func shatter(e: Dictionary) -> void:
	chips(e.pos, 46, 20, e.team, 430, 1.25, BITS.get(e.skin, [CLAY, EARTH]))
	w.puff(e.pos, 40, null, 12, DUST, 250, 24, 0.8, true)
	w.puff(e.pos, 46, null, 9, Sides.of(e.team, EMBER), 330, 7, 0.4)

# ---------------------------------------------------------------- the ground

## It splits round p. hot: there is fire in the cracks.
func ground(p: Vector2, r: float, a: float, team: int, hot := true) -> void:
	if not w.in_view(p, r + 100):
		return
	if split == null:
		split = _cracks()
	var n := Node3D.new()
	n.position = Vector3(p.x, 0, p.y)
	n.rotation.y = -a
	for i in 2 if hot else 1:
		var m := MeshInstance3D.new()
		m.mesh = split
		var s := StandardMaterial3D.new()
		s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		s.vertex_color_use_as_albedo = true
		s.cull_mode = BaseMaterial3D.CULL_DISABLED
		s.albedo_color = Sides.of(team, EMBER) if i else PITCH
		s.render_priority = 3 + i
		m.material_override = s
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position.y = 3.2 + i * 0.5
		n.add_child(m)
	add_child(n)
	splits.append({ node = n, p = p, r = r, t = 0.0, team = team, hot = hot })

func _opened(s: Dictionary) -> void:
	var out := 1 - pow(1 - clampf(s.t / 0.14, 0, 1), 2)
	var fade := clampf((LASTS - s.t) * 2, 0, 1)
	var heat := clampf(1 - s.t * 1.7, 0, 1)
	s.node.scale = Vector3(s.r * out + 1, 1, s.r * out + 1)
	s.node.get_child(0).material_override.albedo_color.a = 0.85 * fade
	if s.hot:
		var hot: MeshInstance3D = s.node.get_child(1)
		hot.material_override.albedo_color = Color(Sides.of(s.team, HEART if heat > 0.7 else EMBER), heat)
		w.ink.ring(s.p, s.r * out, 16 * clampf(1 - s.t * 3, 0, 1) + 1, Sides.of(s.team, EMBER), 0.9 * clampf(1 - s.t * 3, 0, 1), 6)
		w.ink.disc(s.p, s.r * 0.34 * out, Sides.of(s.team, EMBER), 0.4 * heat, 3.1)

## Cracks that run out from the middle, zigzag and fork, drawn once and used for all.
static func _cracks() -> ArrayMesh:
	var r := RandomNumberGenerator.new()
	r.seed = 1580
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var run := func(me: Callable, p: Vector2, a: float, long: float, wide: float, forks: int) -> void:
		var n := 5
		var side := Vector2.from_angle(a).orthogonal()
		for j in n:
			var to := p + Vector2.from_angle(a + r.randf_range(-0.62, 0.62)) * long / n
			var s2 := (to - p).normalized().orthogonal()
			var w0 := wide * (1 - float(j) / n)
			var w1 := wide * (1 - float(j + 1) / n)
			for q in [p + side * w0, p - side * w0, to + s2 * w1, to + s2 * w1, p - side * w0, to - s2 * w1]:
				v.append(Vector3(q.x, 0, q.y))
				c.append(Color(1, 1, 1, 1))
			p = to
			side = s2
			if forks > 0 and j in [1, 2]:
				me.call(me, p, a + (0.85 if j == 1 else -0.75) * (1 if r.randf() < 0.5 else -1), long * 0.42, w1 * 0.8, forks - 1)
	for i in 9:
		var a := i * TAU / 9 + r.randf_range(-0.16, 0.16)
		run.call(run, Vector2.from_angle(a) * 0.05, a, r.randf_range(0.66, 0.97), 0.034, 1)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

## He lands, or whoever he threw does.
func crash(e: Dictionary) -> void:
	var his: bool = e.id >= 0
	ground(e.pos, e.r, randf() * TAU, e.team)
	chips(e.pos, 12, 16 if his else 9, e.team, 380, 1.0)
	for i in 9 if his else 6:
		w.puff(e.pos + Vector2.from_angle(i * TAU / 9) * e.r * 0.45, 8, i * TAU / 9, 2, DUST, 210, 22, 0.75, true)
	w.puff(e.pos, 14, null, 8, EARTH, 260, 10, 0.55)

## One blow of his fists on the ground.
func tremor(e: Dictionary) -> void:
	ground(e.pos, e.r, e.a + e.left * 1.1, e.team)
	var front: Vector2 = e.pos + Vector2.from_angle(e.a) * 70
	chips(front, 12, 14, e.team, 400, 1.0)
	w.puff(front, 10, null, 8, EARTH, 280, 10, 0.5)
	for i in 10:
		w.puff(e.pos + Vector2.from_angle(i * TAU / 10 + e.left) * e.r * 0.62, 6, i * TAU / 10 + e.left, 1, DUST, 170, 24, 0.7, true)

## Bits of stone and clay, or what else it is of, that are thrown up and fall back.
func chips(p: Vector2, high: float, n: int, team: int, speed: float, size: float, of := [CLAY, EARTH]) -> void:
	if not w.in_view(p, 200):
		return
	if chip == null:
		chip = ArrayMesh.new()
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var at := [Vector3(0, 1, 0), Vector3(0.9, 0.1, 0.3), Vector3(-0.2, -0.1, 1), Vector3(-0.9, 0.2, -0.2), Vector3(0.2, 0, -0.9), Vector3(0.1, -0.8, 0)]
		for f in [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 1, 4], [5, 1, 2], [5, 2, 3], [5, 3, 4], [5, 4, 1]]:
			for i in f:
				s.add_vertex(at[i])
		s.generate_normals()
		s.commit(chip)
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.roughness = 1.0
		chip.surface_set_material(0, m)
	var e := CPUParticles3D.new()
	e.position = Vector3(p.x, high, p.y)
	e.one_shot = true
	e.explosiveness = 1.0
	e.amount = n
	e.lifetime = 0.85
	e.direction = Vector3.UP
	e.spread = 62
	e.initial_velocity_min = speed * 0.5
	e.initial_velocity_max = speed
	e.gravity = Vector3(0, -1150, 0)
	e.set_particle_flag(CPUParticles3D.PARTICLE_FLAG_ROTATE_Y, true)
	e.angle_min = -180
	e.angle_max = 180
	e.angular_velocity_min = -400
	e.angular_velocity_max = 400
	e.scale_amount_min = 5 * size
	e.scale_amount_max = 14 * size
	var thin := Curve.new()
	thin.add_point(Vector2(0, 1))
	thin.add_point(Vector2(0.7, 1))
	thin.add_point(Vector2(1, 0))
	e.scale_amount_curve = thin
	var hues := Gradient.new()
	hues.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	hues.offsets = PackedFloat32Array([0.0, 0.45, 0.85])
	hues.colors = PackedColorArray([of[0], of[1], Sides.of(team, EMBER)])
	e.color_initial_ramp = hues
	e.mesh = chip
	add_child(e)
	e.emitting = true
	e.finished.connect(e.queue_free)

# ---------------------------------------------------------------- whoever he has in his hand

## How far above the ground somebody is at the moment.
func raised(u: Unit) -> float:
	var f = w.figures.get(u.id)
	return f.position.y if (u.held or u.shove and u.shove.has("lands")) and f is Figure else 0.0

## They hang from his fist by the collar, and a ring shows how long he can keep them.
func _grip(h: Unit) -> void:
	var u: Unit = h.grip.on
	var f = w.figures.get(u.id)
	var up := clampf((h.grip.dur - h.grip.t) / 0.22, 0, 1)
	if f is Figure and f.visible:
		var q := w.thickets._hand(h, 1)
		var high := Figures.height_of(u) * (1.18 if u.kind == "hero" else 1.1)
		var sway := Vector3(sin(w.clock * 7) * 5, 0, cos(w.clock * 6) * 4)
		f.position = Vector3(f.position.x, 0, f.position.z).lerp(Vector3(q.x, maxf(q.y - high * 0.80, 0), q.z) + sway, up * up * (3 - 2 * up))
	var p := w.at(h)
	var c := Sides.of(h.team, EMBER)
	var left := clampf((h.grip.t - w.blend * Game.STEP * (0.0 if h.cast else 1.0)) / h.grip.dur, 0.001, 0.999)
	w.ink.ring(p, h.r * 1.5 + 14, 8, PITCH, 0.45, 4)
	w.ink.wedge(p, h.r * 1.5 + 11, h.r * 1.5 + 17, -PI / 2, TAU * left, c, 0.95, 5)

## Head over heels to where he threw them.
func _flying(u: Unit) -> void:
	var f = w.figures.get(u.id)
	if not (f is Figure) or not f.visible:
		return
	var s := u.shove
	var k := clampf(1 - (s.t + (1 - w.blend) * Game.STEP) / s.dur, 0, 1)
	var high := Figures.height_of(u) * 1.1
	var from := 130.0 * (1.0 if s.by == null else Data.size(s.by.sub, s.by.level))
	var d: Vector2 = s.v.normalized()
	var turn := Basis(Vector3(d.y, 0, -d.x), k * k * (3 - 2 * k) * TAU)
	var mid := Vector3(f.position.x, lerpf(from, 0, k) + 210 * sin(PI * k) * (1 - 0.3 * k) + high / 2, f.position.z)
	f.basis = turn * f.basis
	f.position = mid - turn * Vector3(0, high / 2, 0)
	w.ink.disc(w.at(u), u.r * 1.3, PITCH, 0.35, 3.2)
	w.marks.area(s.to, s.lands, Sides.area(s.by.team, s.by.id), 0.9, k, w.clock * 0.02)
