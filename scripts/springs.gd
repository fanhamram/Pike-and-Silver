class_name Springs
extends Node3D
## The two springs heroes return to, which heal whoever stands in them: a kerb with lamps (sculpt/springs.py), water over a picture, and light that rises from it.
## Nothing stands in anyone's way here. How much they heal, and how near one has to be, is in Game._tick_hero.

const WIDE := 221.0          ## how far the water reaches from the middle
const LEVEL := 9.0           ## how high it stands. Feet are under it
const REACH := 340.0         ## as in the rules: this near, a hero is healed
const DEGREES := [90.0, 135.0, 180.0, 225.0, 270.0]   ## where the lamps stand, as sculpt/springs.py puts them
const LIGHT := [Color("bff5c8"), Color("9fe9ff")]

var w: World
var pools: Array[Dictionary] = []   ## { mat, fires, motes, heal, beat }

func _init(world: World) -> void:
	w = world

func build() -> void:
	for team in 2:
		var at: Vector2 = GameMap.HOME[team]
		var root := Node3D.new()
		root.position = Vector3(at.x, 0, at.y)
		root.rotation.y = -(GameMap.THRONE[team] - at).angle()   # its open side looks at the throne
		add_child(root)
		var fires := []
		var path := "res://models/spring_%d.glb" % team
		if ResourceLoader.exists(path):
			var mats := []
			var kerb := Figures._sculpted(path, 1.0, mats, Bases.GLOW[team], true)
			kerb.scale = Vector3.ONE * 100 * kerb.get_child(0).get_meta("tall")
			root.add_child(kerb)
			for m in mats:
				m.set_shader_parameter("heat", 0.25 if team == 1 else 0.0)
		if team == 0:
			for a in DEGREES:
				var p := Vector2.from_angle(deg_to_rad(a)) * 231.0
				fires.append(w.bases._fire(root, Vector3(p.x, 44, -p.y), Vector2(34, 56), a))
		var water := MeshInstance3D.new()
		var disc := PlaneMesh.new()
		disc.size = Vector2.ONE * 2 * (WIDE + 2)
		water.mesh = disc
		water.position.y = LEVEL
		water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://shaders/spring.gdshader")
		var set_to := { bottom = load("res://scenery/ground_pool_%s.webp" % ["greek", "desert"][team]), marks = load("res://scenery/ground_water.webp"), noise = w.noise_tex, sight = w.sight.get_texture(), wide = WIDE, glow = LIGHT[team] }
		for k in set_to:
			mat.set_shader_parameter(k, set_to[k])
		water.material_override = mat
		root.add_child(water)
		var motes := _motes(team)
		root.add_child(motes)
		pools.append({ mat = mat, fires = fires, motes = motes, heal = 0.0, beat = 0.0 })

func frame(dt: float) -> void:
	for team in pools.size():
		var p := pools[team]
		var at: Vector2 = GameMap.HOME[team]
		var seen := w.in_view(at, 420)
		p.motes.emitting = seen
		var busy := 0.0
		var last := 9.0
		p.beat -= dt
		for h in w.g.heroes:
			if h.team != team or h.dead or h.pos.distance_squared_to(at) > REACH * REACH:
				continue
			last = minf(last, w.clock - w.arrived.get(h.id, -9.0))
			if h.hp < h.max_hp - 1 and w.shown(h):
				busy = 1.0
				if p.beat <= 0 and seen:
					w.growths.flow(at + Vector2.from_angle(randf() * TAU) * randf_range(30, WIDE - 30), h, LIGHT[team])
		if p.beat <= 0:
			p.beat = 0.28
		p.heal = lerpf(p.heal, busy, 1 - exp(-dt * 4))
		p.mat.set_shader_parameter("heal", p.heal)
		p.mat.set_shader_parameter("ring", last)

## Whether somebody there stands in water.
static func wet(p: Vector2) -> bool:
	return GameMap.HOME.any(func(h: Vector2) -> bool: return h.distance_squared_to(p) < (WIDE - 25) * (WIDE - 25))

func _motes(team: int) -> CPUParticles3D:
	var e := CPUParticles3D.new()
	e.amount = 22
	e.lifetime = 3.4
	e.preprocess = 3.4
	e.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	e.emission_ring_axis = Vector3.UP
	e.emission_ring_radius = WIDE - 15
	e.emission_ring_inner_radius = 0
	e.emission_ring_height = 4
	e.position.y = LEVEL + 4
	e.direction = Vector3.UP
	e.spread = 12
	e.initial_velocity_min = 22
	e.initial_velocity_max = 62
	e.gravity = Vector3.ZERO
	e.scale_amount_min = 1.4
	e.scale_amount_max = 3.6
	var swell := Curve.new()
	swell.add_point(Vector2(0, 0))
	swell.add_point(Vector2(0.2, 1))
	swell.add_point(Vector2(1, 0))
	e.scale_amount_curve = swell
	e.mesh = Figures.ball(1, 5, 3)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = LIGHT[team].lerp(Color.WHITE, 0.4)
	e.mesh.material = m
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return e
