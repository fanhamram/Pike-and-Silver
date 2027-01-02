class_name Brine
extends Flames
## What the great serpent does to the river: bubbles before it comes up, foam round its coils, the venom it spits and the wave it makes. The serpent itself is a Figure, see `coil` there.
## Reads the match and never changes it. Nothing here belongs to a side, so both see the same.

const D := Data.SERPENT
const FOAM := Color("e8fbf6")
const DEEP := Color("04211f")
const SCALE := 205.0         ## how many steps of the map one unit of the sculpted serpent is
## Where its body goes into the water, as it was sculpted: [along the river against its flow, across it, how thick].
const FEET := [[0.0, 0.0, 0.27], [0.44, -0.44, 0.23], [1.22, 0.24, 0.21], [-0.52, -0.50, 0.19], [-1.24, 0.0, 0.17], [-1.26, 0.48, 0.15]]

var acts := {}               ## unit id -> [the clip it is in, when it began]
var pools := {}              ## zone id -> the mesh of the venom there
var walls := {}              ## zone id -> the mesh of the wave
var drops := 0.0

func clear() -> void:
	for d: Dictionary in [pools, walls]:
		for id in d:
			d[id].queue_free()
		d.clear()
	acts.clear()

## Which way the river runs where the serpent lives.
static func flow() -> Vector2:
	return (Scenery.river_at(60) - Scenery.river_at(-60)).normalized()

static func foot(i: int) -> Vector2:
	var d := flow()
	return Serpent.place() + (d.orthogonal() * FEET[i][1] - d * FEET[i][0]) * SCALE

func frame(dt: float) -> void:
	for i: Ink in [cards, burnt]:
		i.begin()
		i.material_override.set_shader_parameter("noise", w.noise_tex)
	whose = Sides.mine
	drops += dt
	var drop := drops > 0.13
	if drop:
		drops = 0
	var on := {}
	for z in w.g.zones:
		if not z.look in Serpent.LOOKS:
			continue
		on[z.id] = true
		var left: float = z.t - w.blend * Game.STEP
		if not w.in_view(z.pos, z.r + 150):
			for d: Dictionary in [pools, walls]:
				if d.has(z.id):
					d[z.id].visible = false
			continue
		match z.look:
			"stir": _stir(z, left, drop)
			"venom": _venom(z, left, drop)
			"surge": _surge(z, left)
	for d: Dictionary in [pools, walls]:
		for id in d.keys():
			if not on.has(id):
				d[id].queue_free()
				d.erase(id)
	for u in w.g.units:
		if u.sub == "serpent" and not u.dead and w.shown(u) and w.in_view(u.pos, 420):
			_wash(u, drop)
	for i: Ink in [cards, burnt]:
		i.end()

## Something huge goes round and round under the water, and it boils more and more.
func _stir(z: Dictionary, left: float, drop: bool) -> void:
	var k := 1 - clampf(left / z.dur, 0, 1)
	var t := w.clock
	for i in 3:
		var a := t * (0.7 + 0.9 * k) + i * TAU / 3
		for j in 5:
			w.ink.arc(z.pos, 62 + i * 34 - j * 3, 92 + i * 34 + j * 3, a, 2.1, DEEP, 0.13 + 0.10 * k, 12.2)
	if not pools.has(z.id):
		pools[z.id] = _pool("res://shaders/venom.gdshader")
		pools[z.id].material_override.set_shader_parameter("eitr", FOAM)
		pools[z.id].material_override.set_shader_parameter("left", 9.0)
	var m: MeshInstance3D = pools[z.id]
	m.visible = true
	m.position = Vector3(z.pos.x, 12.4, z.pos.y)
	m.scale = Vector3.ONE * (90 + 130 * k)
	m.material_override.set_shader_parameter("age", t)
	m.material_override.set_shader_parameter("thick", 0.25 + 0.5 * k)
	for i in 3:
		var s := fmod(t * (0.35 + 0.4 * k) + i * 0.33, 1.0)
		w.ink.ring(z.pos, 40 + (150 + 90 * k) * s, 7 - 5 * s, FOAM, (0.25 + 0.4 * k) * (1 - s), 12.6)
	w.ink.wedge(z.pos, z.r + 34, z.r + 40, -PI / 2, TAU * (1 - k), D.c, 0.7, 12.8)
	for i in 1 + int(k * 5):
		if drop:
			var p: Vector2 = z.pos + Vector2.from_angle(randf() * TAU) * 150 * sqrt(randf())
			w.puff(p, 14, null, 2 + int(3 * k), FOAM, 70 + 130 * k, 6, 0.6)

## Foam where the water closes round each coil, and a great splash as each comes up.
func _wash(u: Unit, drop: bool) -> void:
	var t := w.clock
	var up: float = D.rises - maxf(0, u.rise)
	var starts := [0.75, 0.1, 0.1, 0.35, 0.35, 0.8]   # when each breaks the surface, see `rise` in sculpt/serpent_moves.py
	for i in FEET.size():
		if up < starts[i]:
			continue
		var p := foot(i)
		if absf(Scenery.river(p)) > Scenery.RIVER_HALF - 10:
			continue
		var r: float = FEET[i][2] * SCALE
		for j in 2:
			var k := fmod(t * 0.45 + j * 0.5 + i * 0.37, 1.0)
			w.ink.ring(p, r * (1.05 + 0.75 * k), 9 - 6 * k, FOAM, 0.45 * (1 - k), 12.6)
		w.ink.ring(p, r * 1.02 + 2 * sin(t * 2.3 + i), 9, FOAM, 0.45, 12.7)
		if drop and up < starts[i] + 0.6:
			w.puff(p, 20, null, 9, FOAM, 420 if i == 0 else 260, 9, 0.9)

## In the air, a mark on the ground and clots of it flying there. Then the pool.
func _venom(z: Dictionary, left: float, drop: bool) -> void:
	var age: float = z.dur - left
	if age < z.lands:
		w.marks.area(z.pos, z.r, Marks.THEIRS, 1.0, age / z.lands, w.clock * 0.05)
		var s: float = (age - 0.55) / (z.lands - 0.55)
		var f := _figure()
		if s <= 0 or f == null:
			return
		var from: Vector3 = f.turret.muzzle
		for i in 9:
			var late: float = s - 0.035 * i
			if late <= 0:
				continue
			var own := _own(i * 5.0)
			var to: Vector3 = Vector3(z.pos.x, 14, z.pos.y) + Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * z.r * 0.5 * own
			var p: Vector3 = from.lerp(to, late) + Vector3(0, 90 * sin(PI * late), 0)
			shine(Vector2(p.x, p.z), p.y, 46 - 2.5 * i, D.eitr, 0.55)
			spark(Vector2(p.x, p.z), p.y, 20 - 1.3 * i, D.eitr.lightened(0.35), 1.0)
		return
	if not pools.has(z.id):
		pools[z.id] = _pool("res://shaders/venom.gdshader")
	var m: MeshInstance3D = pools[z.id]
	m.visible = true
	m.position = Vector3(z.pos.x, 13.4, z.pos.y)
	m.scale = Vector3(z.r * 1.34, 1, z.r * 1.34)
	m.material_override.set_shader_parameter("age", age - z.lands)
	m.material_override.set_shader_parameter("left", left)
	w.marks.reach(z.pos, z.r, Marks.THEIRS, 0.7 * minf(1, left), 0, 0, 4)
	if drop and randf() < 0.6:
		w.puff(z.pos + Vector2.from_angle(randf() * TAU) * z.r * 0.8 * sqrt(randf()), 16, null, 2, D.eitr, 90, 5, 0.6)

func _surge(z: Dictionary, left: float) -> void:
	var age: float = z.dur - left
	if age < z.lands:
		w.marks.area(z.pos, z.r, Marks.THEIRS, 1.0, age / z.lands, w.clock * 0.03)
		return
	if not walls.has(z.id):
		walls[z.id] = _ring_of_water()
	var k := clampf((age - z.lands) / (z.dur - z.lands), 0, 1)
	var out := 1 - pow(1 - k, 1.7)
	var m: MeshInstance3D = walls[z.id]
	m.visible = true
	m.position = Vector3(z.pos.x, 0, z.pos.y)
	m.material_override.set_shader_parameter("far", lerpf(95, z.r, out))
	m.material_override.set_shader_parameter("high", 120 * (1 - 0.72 * k))
	m.material_override.set_shader_parameter("thin", 1 - smoothstep(0.62, 1.0, k))
	for i in 3:
		w.ink.ring(z.pos, lerpf(80, z.r, out) * (0.86 - 0.2 * i), 16 - 4 * i, FOAM, 0.5 * (1 - k), 12.6)

func _pool(shader: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	m.mesh = q
	_dress(m, shader)
	return m

## A strip that lies in a ring. The shader gives it its shape.
func _ring_of_water() -> MeshInstance3D:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	var round_ := 96
	var over := 9
	for i in round_ + 1:
		for j in over + 1:
			v.append(Vector3.ZERO)
			uv.append(Vector2(float(i) / round_, float(j) / over))
			if i < round_ and j < over:
				var a := i * (over + 1) + j
				ix.append_array([a, a + 1, a + over + 1, a + 1, a + over + 2, a + over + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.custom_aabb = AABB(Vector3(-800, 0, -800), Vector3(1600, 300, 1600))
	_dress(m, "res://shaders/surge.gdshader")
	return m

func _dress(m: MeshInstance3D, shader: String) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load(shader)
	mat.set_shader_parameter("noise", w.noise_tex)
	mat.set_shader_parameter("sight", w.sight.get_texture())
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

func _figure() -> Figure:
	for f in w.figures.values():
		if f is Figure and f.sub == "serpent":   # a fallen tower's figure is only its rubble
			return f
	return null

## It threw its venom, came down on the water or died.
func splash(p: Vector2, big: bool) -> void:
	if big:
		for i in 7:
			w.puff(p + Vector2.from_angle(i * TAU / 7) * 120, 20, null, 12, FOAM, 520, 11, 1.1)
		w.puff(p, 30, null, 20, FOAM, 340, 30, 1.0, true)
	else:
		w.puff(p, 20, null, 22, D.eitr, 380, 8, 0.8)

## Its runes and eyes light the water at night: [place, how far it reaches, how bright]
func lamps() -> Array:
	var out := []
	for u in w.g.units:
		if u.sub == "serpent" and not u.dead and w.shown(u):
			out.append([u.pos, 560.0, 0.8])
	for z in w.g.zones:
		if z.look == "venom" and z.dur - z.t > z.lands:
			out.append([z.pos, 300.0, 0.5 * minf(1, z.t)])
	return out
