class_name Idols
extends Node3D
## The two gods on their thrones: statues until the last of their shrines is broken, then alive. They look at whoever comes near, strike them with a blow you can see
## coming, and fall to pieces when they die. Also the light that runs to them from every shrine that still stands. Reads the match and never changes it.
## How they move is in sculpt/gods_moves.py.

const NAMES := ["Zeus", "Osiris"]
## Which way each faces. Only the statue turns with it: a little toward the camera, so that it shows more than a god's back.
const FACING := [0.42, 2.2]
const WAKES := 1.7          ## how long the clip lasts in which one comes to life
const LANDS := 1.05         ## a blow lands this long after it begins, as in Game._tick_thrones
const SWING := 1.9          ## and the whole clip lasts this long
const FALLS := 3.6          ## how long one takes to come down
const ASLEEP := 0.35        ## how much of its light a statue has
const SPAN := 1150.0        ## how near someone has to be for a god to look at them

var w: World
var woke := {}          ## throne id -> when it came to life
var fell := {}          ## throne id -> when it began to fall
var blows := {}         ## throne id -> { at: when its last blow began, pos, done }
var lines := {}         ## shrine id -> the channel from there to the throne
var flares := {}        ## throne id -> the light in its hand
var strokes: Array[Dictionary] = []   ## lightning in the air: { node, t, dur }
var started := false

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for d in [lines, flares]:
		for id in d:
			d[id].queue_free()
		d.clear()
	for s in strokes:
		s.node.queue_free()
	strokes.clear()
	for d in [woke, fell, blows]:
		d.clear()
	started = false

func frame(dt: float) -> void:
	for u in w.g.thrones:
		if not woke.has(u.id) and w.g.vulnerable(u):
			woke[u.id] = w.clock if started else -99.0
			if started and w.in_view(u.pos, 300):
				w.shake = maxf(w.shake, 9)
				w.puff(u.pos, 150, null, 30, Color("b9aa94"), 190, 26, 1.5, true)
	started = true
	for u in w.g.thrones:
		if fell.has(u.id):
			lie(u, w.figures[u.id], dt)
	for z in w.g.zones:
		if z.look != "smite":
			continue
		var id: int = w.g.thrones[z.team].id
		var b: Dictionary = blows.get(id, {})
		if b.get("zone", -1) != z.id:
			blows[id] = { zone = z.id, at = w.clock - (z.dur - z.t), pos = z.pos, done = false }
	_channels(dt)
	for s in strokes.duplicate():
		s.t += dt
		if s.t >= s.dur:
			s.node.queue_free()
			strokes.erase(s)
			continue
		var m: ShaderMaterial = s.node.material_override
		m.set_shader_parameter("age", s.t)
		m.set_shader_parameter("strength", pow(1 - s.t / s.dur, s.get("fade", 0.7)))

## Whether a god is coming down just now. The match is over by then, but everyone wants to see it.
func crumbling() -> bool:
	return fell.values().any(func(t): return w.clock - t < FALLS + 0.5)

func ruin() -> Unit:
	for u in w.g.thrones:
		if fell.has(u.id):
			return u
	return null

func throne(u: Unit, f: Figure, dt: float) -> void:
	f.player.active = f.visible
	if not f.visible:
		if flares.has(u.id):
			flares[u.id].visible = false
		return
	f.rotation.y = -FACING[u.team]
	if f.gaze == null:
		f.face_up()
	var up: float = w.clock - woke[u.id] if woke.has(u.id) else -1.0
	var b: Dictionary = blows.get(u.id, {})
	var since: float = w.clock - b.at if b else 99.0
	if up >= 0 and since < SWING:
		f._play("attack")
		f.player.seek(since, false)
	else:
		f._play("idle" if up < 0 else "wake" if up < WAKES else "ready")
	f.player.speed_scale = 1.0
	var at := _nearest(u) if up > 0.6 else Vector2.INF
	if since < SWING and up >= 0:
		at = b.pos
	f.gaze.look(angle_difference(FACING[u.team], (at - u.pos).angle()) if at != Vector2.INF else 0.0, dt, 9.0 if since < LANDS else 3.0)
	f.gaze.held = 1.0 if since < LANDS or u.team == 1 else clampf((since - 1.45) / 0.4, 0, 1)   # the next thunderbolt grows in his hand
	_life(f, 1.0 if up >= 0 else ASLEEP, dt / 1.2)
	var gather := clampf(since / LANDS, 0, 1) if since < LANDS else maxf(0, 1 - (since - LANDS) / 0.5)
	f._fx("heat", maxf(gather * gather, 0.0 if up < 0 else 0.32 + 0.6 * clampf(1 - absf(up - 0.7) / 0.6, 0, 1)) if up >= 0 else 0.0, dt, 16.0)
	f._fx("hit", clampf(u.hurt / 0.12, 0, 1), dt, 60.0 if u.hurt > 0 else 14.0)
	_flare(u, f, gather if since < LANDS else 0.0)
	if b and not b.done and since >= LANDS:
		b.done = true
		if since < LANDS + 0.3:
			_strike(u, f.gaze.muzzle, b.pos)

func _life(f: Figure, to: float, by: float) -> void:
	var was: float = f.shown.get("life", -1.0)
	if was == to:
		return
	f.shown.life = to if was < 0 else move_toward(was, to, by)
	for m in f.mats:
		m.set_shader_parameter("life", f.shown.life)

## Whom it looks at: the enemy hero who is nearest, if anyone can be seen there.
func _nearest(u: Unit) -> Vector2:
	var best := SPAN
	var out := Vector2.INF
	for h in w.g.heroes:
		if h.team != u.team and not h.dead and w.shown(h):
			var d := h.pos.distance_to(u.pos)
			if d < best:
				best = d
				out = w.at(h)
	return out

## The light that gathers in its hand before a blow.
func _flare(u: Unit, f: Figure, k: float) -> void:
	if not flares.has(u.id):
		if k <= 0:
			return
		flares[u.id] = w.beams._flare(u.team)
		add_child(flares[u.id])
	var m: MeshInstance3D = flares[u.id]
	m.visible = k > 0.02
	m.position = f.gaze.muzzle
	m.material_override.set_shader_parameter("size", 40 + 120 * k * k)
	m.material_override.set_shader_parameter("age", w.clock)
	m.material_override.set_shader_parameter("strength", k)
	m.material_override.set_shader_parameter("near", 60.0)

func _strike(u: Unit, from: Vector3, to: Vector2) -> void:
	if not w.in_view(to, 500) and not w.in_view(u.pos, 500):
		return
	var ground := Vector3(to.x, 6, to.y)
	for i in 2 if u.team == 0 else 1:
		_stroke(u.team, from if i == 0 else ground + Vector3(130, 900, -220), ground, 18.0 if i == 0 else 17.0, 0.42 + 0.1 * i, i * 5.0)
	var s := w.bases._shaft(u.team)
	s.position = ground
	s.scale = Vector3(1.45, 1.25, 1.45)
	s.material_override.set_shader_parameter("age", 0.0)
	strokes.append({ node = s, t = 0.0, dur = 0.6, fade = 2.0 })
	var flash := w.beams._flare(u.team)
	add_child(flash)
	flash.position = ground + Vector3(0, 30, 0)
	flash.material_override.set_shader_parameter("size", 260.0)
	flash.material_override.set_shader_parameter("near", 80.0)
	strokes.append({ node = flash, t = 0.0, dur = 0.3 })
	w.puff(to, 20, null, 26, Bases.CORE[u.team], 460, 8, 0.6)
	w.puff(to, 20, null, 16, Bases.GLOW[u.team], 330, 11, 0.8)

func _stroke(team: int, a: Vector3, b: Vector3, wide: float, dur: float, seed_: float) -> void:
	var strip := PlaneMesh.new()
	strip.size = Vector2.ONE
	var m := w.beams._card(preload("res://shaders/lightning.gdshader"), team, strip)
	m.custom_aabb = AABB(Vector3.ONE * -12000, Vector3.ONE * 24000)   # its ends are places in the world
	var set_to := { a = a, b = b, wide = wide, seed = seed_ + w.clock, jagged = 1.0 if team == 0 else 0.25 }
	for k in set_to:
		m.material_override.set_shader_parameter(k, set_to[k])
	add_child(m)
	strokes.append({ node = m, t = 0.0, dur = dur })

## The god dies. Its figure stays: first it shakes, then it comes apart, and what is left lies there.
func down(u: Unit, f: Figure) -> void:
	if fell.has(u.id):
		return
	fell[u.id] = w.clock
	if flares.has(u.id):
		flares[u.id].visible = false
	f.rotation.y = -FACING[u.team]
	if f.gaze == null:
		f.face_up()
	f._play("die")
	f.player.speed_scale = 1.0
	for m in f.mats:
		var inner := ShaderMaterial.new()
		inner.shader = preload("res://shaders/hollow.gdshader")
		inner.set_shader_parameter("magic", Bases.GLOW[u.team])
		m.next_pass = inner

## Called every frame for a fallen one.
func lie(u: Unit, f: Figure, dt: float) -> void:
	var t: float = w.clock - fell.get(u.id, -99.0)
	f.player.active = t < FALLS + 1.0
	if t > FALLS + 1.0:
		return
	f.gaze.look(0, dt, 3.0)
	f._fx("heat", clampf(t / 0.4, 0, 1) * clampf(1.5 - t, 0, 1), dt, 30.0)
	f._fx("hit", 0.0, dt, 14.0)
	_life(f, 1.0 if t < 1.4 else 0.0, dt)
	for m in f.mats:
		if m.next_pass:
			m.next_pass.set_shader_parameter("ember", clampf((2.2 - t) / 1.6, 0, 1))
	for beat in [[0.05, 7.0], [0.95, 6.0], [1.35, 10.0], [1.75, 14.0], [2.15, 8.0]]:   # as its pieces reach the ground
		if t >= beat[0] and t - dt < beat[0] and w.in_view(u.pos, 400):
			w.shake = maxf(w.shake, beat[1])
			for i in 3:
				w.puff(u.pos + Vector2.from_angle(i * 2.1 + t * 3) * 95, 20, null, 14, Color("a99c8a") if u.team == 0 else Color("cda873"), 150 + 12 * beat[1], 30, 1.8, true)
			if beat[0] < 0.1:
				w.puff(u.pos, 260, null, 40, Bases.CORE[u.team], 520, 9, 0.9)

# ---------------------------------------------------------------- the light from the shrines

func _channels(dt: float) -> void:
	for team in 2:
		var th: Unit = w.g.thrones[team]
		for lane in w.g.structs[team].size():
			var c: Unit = w.g.structs[team][lane].circle
			if not lines.has(c.id):
				lines[c.id] = _channel(team, c.pos, th.pos)
			var m: MeshInstance3D = lines[c.id]
			var mat: ShaderMaterial = m.material_override
			var on := 0.0 if c.dead and w.shown(c) or th.dead else 1.0
			m.set_meta("live", move_toward(m.get_meta("live"), on, dt / 0.8))
			mat.set_shader_parameter("live", m.get_meta("live"))
			mat.set_shader_parameter("surge", w.bases._charge())

func _channel(team: int, from: Vector2, to: Vector2) -> MeshInstance3D:
	var d := (to - from).normalized()
	var a := from + d * 92
	var b := to - d * 138
	var long := a.distance_to(b)
	var plane := PlaneMesh.new()
	plane.size = Vector2(long, 30)
	var m := MeshInstance3D.new()
	m.mesh = plane
	m.position = Vector3((a.x + b.x) / 2, 1.5, (a.y + b.y) / 2)
	m.rotation.y = -d.angle()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/inlay.gdshader")
	mat.render_priority = -1
	var set_to := { long = long, sight = w.sight.get_texture(), noise = w.noise_tex, glow = Bases.GLOW[team], core = Bases.CORE[team], edge = [Color("c9a050"), Color("d8bd84")][team] }
	for k in set_to:
		mat.set_shader_parameter(k, set_to[k])
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_meta("live", 1.0)
	add_child(m)
	return m
