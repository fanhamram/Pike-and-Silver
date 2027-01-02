class_name Bases
extends Node3D
## What lives in the two bases besides heroes: the shrines that summon troops, and the light and fire on them. Reads the match and never changes it.

const GLOW := [Color("ffb02e"), Color("3fb0ff")]   ## the light of each side's gods
const CORE := [Color("fff3c4"), Color("e6fbff")]
const GATHER := 3.0                                 ## a shrine brightens for this many seconds before troops come
const SURGE := 1.5                                  ## and lets go of the light over this many
## Where the six tripods of a Pantheon shrine stand, as sculpt/shrines.py puts them: degrees from the side the troops leave by.
const TRIPODS := [52.0, 106.0, 158.0, 202.0, 254.0, 308.0]

var w: World
var wave := 0
var surged := -9.0     ## when the last troops came
var shafts := {}       ## shrine id -> the light standing on it

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for id in shafts:
		shafts[id].queue_free()
	shafts.clear()
	surged = -9.0
	wave = w.g.wave if w.g else 0

func frame(_dt: float) -> void:
	if w.g.wave != wave:
		wave = w.g.wave
		surged = w.clock

## How brightly the shrines burn: rising while troops are on their way, highest as they step out.
func _charge() -> float:
	var near := clampf(1 - (w.g.next_wave - w.g.t) / GATHER, 0, 1)
	return maxf(near * near * 0.55, 1 - (w.clock - surged) / SURGE)

func shrine(u: Unit, f: Figure, dt: float) -> void:
	var k := clampf(_charge(), 0, 1)
	f.player.active = f.visible
	if not f.visible:
		return
	if f.fires.is_empty() and u.team == 0:
		for a in TRIPODS:
			var at := Vector2.from_angle(deg_to_rad(a)) * 106.5   # the figure faces +X
			f.fires.append({ card = _fire(f, Vector3(at.x, 73, -at.y), Vector2(21, 34), a) })
	f._play("idle")
	f.player.speed_scale = 1 + 9 * k
	f._fx("heat", maxf(k * 0.8, 0.3 * Hours.dark(w.g.t)), dt, 14.0)  # a little by night too
	f._fx("hit", clampf(u.hurt / 0.12, 0, 1), dt, 60.0 if u.hurt > 0 else 14.0)
	for c in f.fires:
		c.card.material_override.set_shader_parameter("heat", k * 1.6)
	var age := w.clock - surged
	if age < SURGE and not shafts.has(u.id):
		shafts[u.id] = _shaft(u.team)
		shafts[u.id].position = Vector3(u.pos.x, 0, u.pos.y)
	if shafts.has(u.id):
		var s: MeshInstance3D = shafts[u.id]
		s.visible = age < SURGE
		s.material_override.set_shader_parameter("strength", clampf(age / 0.08, 0, 1) * pow(clampf(1 - age / SURGE, 0, 1), 1.6))
		s.material_override.set_shader_parameter("age", age)

## One is broken: its light goes up in a flash and only the cracked floor is left.
func broke(u: Unit) -> void:
	if shafts.has(u.id):
		shafts[u.id].queue_free()
		shafts.erase(u.id)
	w.puff(u.pos, 20, null, 26, CORE[u.team], 420, 7, 0.9)
	w.puff(u.pos, 60, null, 18, GLOW[u.team], 300, 10, 0.7)

func _shaft(team: int) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = 112
	c.bottom_radius = 90
	c.height = 430
	c.radial_segments = 32
	c.rings = 1
	c.cap_top = false
	c.cap_bottom = false
	var m := MeshInstance3D.new()
	m.mesh = c
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/shaft.gdshader")
	mat.set_shader_parameter("noise", w.noise_tex)
	mat.set_shader_parameter("glow", GLOW[team])
	mat.set_shader_parameter("core", CORE[team])
	mat.render_priority = 5
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	return m

func _fire(parent: Node3D, at: Vector3, size: Vector2, seed: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = QuadMesh.new()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/brazier.gdshader")
	mat.render_priority = 3
	var what := { noise = w.noise_tex, sight = w.sight.get_texture(), seed = seed * 0.37, core = Color("fff2a8"), size = size }
	for k in what:
		mat.set_shader_parameter(k, what[k])
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3.ONE * -60, Vector3.ONE * 120)
	m.position = at
	parent.add_child(m)
	return m
