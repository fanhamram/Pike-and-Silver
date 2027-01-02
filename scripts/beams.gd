class_name Beams
extends Node3D
## The light the towers throw: the second tower's beam, the flash where a shot leaves, the fire in the Pantheon's bowls,
## and the sign that a tower has picked you out. Reads the match and never changes it.

const CORE := [Color("fff6d6"), Color("eafcff")]
const GLOW := [Color("ff8a1e"), Color("2f9dff")]
const HEM := [Color("c01c08"), Color("1230c0")]

var w: World
var beams := {}        ## tower id -> what is drawn for it. Those of the springs are here too, under the names Springs gives them
var flashes := {}      ## tower id -> the light where its shots leave
var flames := {}       ## tower id -> the fire in its bowl. The bull has two, the second under its id below zero
var breaths := {}      ## guardian id -> when it last breathed out, and the shot that was for
var loud := 0.0        ## how near the hottest beam in view is, 0 to 1, for the sound
var heat := 0.0        ## and how hot it is

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for d in [beams, flashes, flames]:
		for k in d:
			(d[k].root if d == beams else d[k]).queue_free()
		d.clear()
	breaths.clear()
	loud = 0.0

func _card(shader: Shader, team: int, mesh: Mesh) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.render_priority = 6
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3.ONE * -900, Vector3.ONE * 1800)
	mat.set_shader_parameter("core", CORE[team])
	mat.set_shader_parameter("glow", GLOW[team])
	return m

func _flare(team: int) -> MeshInstance3D:
	return _card(preload("res://shaders/flare.gdshader"), team, QuadMesh.new())

func _light(team: int) -> Dictionary:
	var strip := PlaneMesh.new()
	strip.size = Vector2.ONE
	strip.subdivide_width = 7
	var d := { root = Node3D.new(), line = _card(preload("res://shaders/beam.gdshader"), team, strip), near = _flare(team), far = _flare(team), sparks = _sparks(team), on = 0.0, heat = 0.0, age = 0.0, a = Vector3.ZERO, b = Vector3.ZERO }
	d.line.material_override.set_shader_parameter("hem", HEM[team])
	for k in ["line", "near", "far", "sparks"]:
		d.root.add_child(d[k])
	add_child(d.root)
	return d

func _sparks(team: int) -> CPUParticles3D:
	var e := CPUParticles3D.new()
	e.amount = 26
	e.lifetime = 0.45
	e.local_coords = false
	e.direction = Vector3.UP
	e.spread = 75
	e.initial_velocity_min = 90
	e.initial_velocity_max = 330
	e.gravity = Vector3(0, -700, 0)
	e.scale_amount_min = 1.6
	e.scale_amount_max = 4.2
	var thin := Curve.new()
	thin.add_point(Vector2(0, 1))
	thin.add_point(Vector2(1, 0))
	e.scale_amount_curve = thin
	e.mesh = Figures.ball(1, 5, 3)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = GLOW[team].lerp(CORE[team], 0.35)
	e.mesh.material = m
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	e.emitting = false
	return e

func frame(dt: float) -> void:
	loud = 0.0
	for u in w.g.units:
		if u.kind != "struct" or u.dmg <= 0:
			continue
		var f = w.figures.get(u.id)
		if u.dead or not f is Figure or not f.visible or f.turret == null:
			_out(u.id)
			continue
		var from: Vector3 = f.turret.muzzle
		if u.beam:
			ray(u.id, u.team, from, u.target, u.heat, u.burning, dt)
		_flash(u, from)
		if u.sub == "tower1" and u.team == 0:
			_flame(u.id, f, from + Vector3.DOWN * 32, Vector2(84, 118))
		elif u.sub == "guardian":
			if u.team == 0:  # the fire comes up through the grate on both sides of the bull
				var out := Vector2.from_angle((u.home - u.pos).angle() - f.turret.yaw + PI / 2) * 54
				for s in [-1, 1]:
					_flame(u.id * s, f, f.turret.seat + Vector3(out.x * s, -12, out.y * s), Vector2(62, 84))
			_breathe(u, f, from)
		if u.target == w.me and w.me != null and not w.me.dead and (u.wind > 0 or u.burning or u.atk_cd > 0):
			w.marks.sight(w.at(w.me), w.me.r + 20 - 8 * clampf(u.wind / 0.2, 0, 1), Marks.THEIRS, 1.0, w.clock * 0.12)

## Nothing is left burning on a tower that fell or went out of view.
func _out(id: int) -> void:
	for d in [beams, flashes, flames]:
		for k in [id, -id]:
			if d.has(k):
				(d[k].root if d == beams else d[k]).queue_free()
				d.erase(k)

## A ray of that side's light from there to `tg`, for as long as it burns, and a moment after while it goes out. key: whose it is. Returns whether there is anything to see of it.
func ray(key: Variant, team: int, from: Vector3, tg: Unit, hot: float, burns: bool, dt: float) -> bool:
	if not beams.has(key):
		if not burns:
			return false
		beams[key] = _light(team)
	var d: Dictionary = beams[key]
	d.age += dt
	d.on = move_toward(d.on, 1.0 if burns else 0.0, dt / (0.07 if burns else 0.14))
	d.root.visible = d.on > 0
	d.sparks.emitting = burns
	if d.on <= 0:
		return false
	d.a = from
	if burns and tg:
		var p := w.at(tg)
		d.b = Vector3(p.x, minf(w.height_of(tg) * 0.45, 90.0), p.y)
		d.heat = lerpf(d.heat, hot, 1 - exp(-dt * 12)) if d.on >= 1 else hot
	var h: float = d.heat
	var wide := lerpf(13.0, 34.0, h)
	d.line.global_position = (d.a + d.b) / 2  # the shader works out the rest; this is so that it counts as in view
	_tell(d.line, { a = d.a, b = d.b, wide = wide * (0.5 + 0.5 * d.on), heat = h, age = d.age, strength = d.on })
	d.near.global_position = d.a
	_tell(d.near, { size = lerpf(34.0, 70.0, h), age = d.age, strength = d.on })
	d.far.global_position = d.a + (d.b - d.a) * (1 - 14.0 / maxf(d.a.distance_to(d.b), 15.0))
	_tell(d.far, { size = lerpf(36.0, 84.0, h), age = d.age + 2.0, strength = d.on })
	d.sparks.global_position = d.b
	_tell(d.far, { near = 45.0 })
	d.sparks.speed_scale = lerpf(0.8, 1.5, h)
	var q := Vector2(d.b.x, d.b.z)
	w.ink.disc(q, lerpf(26, 64, h), HEM[team], 0.30 * d.on)
	w.ink.ring(q, lerpf(24, 60, h) * (1 + 0.08 * sin(d.age * 24)), lerpf(4, 9, h), GLOW[team], 0.75 * d.on)
	var near := 1 - clampf(w.look_at_point.distance_to(q) / 1300.0, 0, 1)
	if burns and near > loud:
		loud = near
		heat = h
	return true

func douse(key: Variant) -> void:
	if beams.has(key):
		beams[key].root.queue_free()
		beams.erase(key)

## A spark that grows where the shot gathers, and bursts as it leaves.
func _flash(u: Unit, from: Vector3) -> void:
	var since: float = w.clock - w.last_hit.get(u.id, -9.0)
	var k := clampf(u.wind / 0.2, 0, 1) * 0.55
	if not u.beam:
		k = maxf(k, 1 - since / 0.16)
	elif u.burning:
		k = 0.0
	if k <= 0:
		if flashes.has(u.id):
			flashes[u.id].visible = false
		return
	if not flashes.has(u.id):
		flashes[u.id] = _flare(u.team)
		add_child(flashes[u.id])
	var m: MeshInstance3D = flashes[u.id]
	m.visible = true
	m.global_position = from
	_tell(m, { size = (110.0 if u.sub == "guardian" else 76.0) * (0.35 + 0.65 * k), age = w.clock, strength = minf(1, k * 1.4) })

## The bull breathes smoke, and fire when it bellows; gold dust flies when the scarab lets go of the sun.
func _breathe(u: Unit, f: Figure, from: Vector3) -> void:
	var b: Array = breaths.get_or_add(u.id, [w.clock + fmod(u.id * 0.77, 3.0), -9.0])
	var shot: float = w.last_hit.get(u.id, -9.0)
	var way := (u.home - u.pos).angle() - f.turret.yaw
	var p := Vector2(from.x, from.z)
	if shot > b[1] and w.clock - shot > 0.06:
		b[1] = shot
		b[0] = w.clock + 1.6
		if u.team == 0:
			w.puff(p, from.y, way, 9, Color("3a2c2a"), 210, 15, 0.9, true)
			w.puff(p, from.y, way, 14, GLOW[0], 420, 8, 0.4)
			w.puff(Vector2(f.turret.seat.x, f.turret.seat.z), f.turret.seat.y, null, 14, Color("ffb52e"), 260, 4.5, 0.7)  # its hooves come down on the grate
		else:
			w.puff(p, from.y, null, 12, Color("ffd257"), 230, 4.5, 0.6)
			w.puff(p, from.y, way, 8, GLOW[1], 300, 7, 0.4)
	elif u.team == 0 and w.clock > b[0]:
		b[0] = w.clock + 3.0
		w.puff(p, from.y, way, 5, Color("b9b2ac"), 70, 8, 1.2, true)

func _flame(id: int, f: Figure, from: Vector3, size: Vector2) -> void:
	if not flames.has(id):
		var q := QuadMesh.new()
		flames[id] = _card(preload("res://shaders/brazier.gdshader"), 0, q)
		flames[id].material_override.render_priority = 3
		_tell(flames[id], { noise = w.noise_tex, sight = w.sight.get_texture(), seed = id * 0.37, core = Color("fff2a8"), size = size })
		add_child(flames[id])
	flames[id].global_position = from
	_tell(flames[id], { heat = f.shown.get("heat", 0.0) })

func _tell(m: MeshInstance3D, what: Dictionary) -> void:
	for k in what:
		m.material_override.set_shader_parameter(k, what[k])
