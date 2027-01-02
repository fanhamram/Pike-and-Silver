class_name Impacts
extends Node3D
## What a blow does to whoever it hits: the flash where it lands, the jolt, the moment the weapon sticks, how troops fall, and the coins that fly to you.
## Reads the match and never changes it: nobody really moves, and no one has to wait.
## The flash is at its brightest in the first fifth of its life and fades for the rest, as Riot's effects artists do it.

const EDGE := { blade = Color("ffb04a"), shot = Color("ff8a3c"), soft = Color("59d98f"), sear = Color("ff5a1e"), heavy = Color("ffc46a") }
const BLOOD := Color("c8262a")
const DUST := Color("e1cdaa")
const LINEN := Color("ffefbe")
const HEAVY := { leshy = 0.5, augustine = 0.8, stump = 0.5, cannon = 0.35 }  ## how easily each is knocked aside, 1 when not named

var w: World
var ink := Ink.new(preload("res://shaders/spark.gdshader"), 20)
var sparks: Array[Dictionary] = []
var knocks := {}                    ## unit id -> { way, far, tilt, t }
var fallen: Array[Dictionary] = []  ## troops on their way to the ground
var purse: Array[Dictionary] = []   ## coins in the air
var coins := MultiMeshInstance3D.new()
var push := Vector2.ZERO            ## how far the camera is knocked aside

func _init(world: World) -> void:
	w = world

func _ready() -> void:
	add_child(ink)
	var disc := CylinderMesh.new()
	disc.top_radius = 12
	disc.bottom_radius = 12
	disc.height = 3.2
	disc.radial_segments = 14
	disc.rings = 1
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("d99a1e")
	m.emission_enabled = true
	m.emission = Color("6e3f06")
	m.roughness = 0.3
	disc.material = m
	coins.multimesh = MultiMesh.new()
	coins.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	coins.multimesh.mesh = disc
	coins.multimesh.instance_count = 60
	coins.multimesh.visible_instance_count = 0
	coins.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	coins.custom_aabb = ink.custom_aabb
	add_child(coins)

func clear() -> void:
	sparks.clear()
	knocks.clear()
	purse.clear()
	push = Vector2.ZERO
	for f in fallen:
		f.node.queue_free()
	fallen.clear()

## e: the "hit" event. what: which kind of weapon. weight: from about 0.5 for a tap to 1.5. level: how much it concerns the player, from 0 to 1.
func hit(e: Dictionary, what: String, weight: float, level: float) -> void:
	var way: Vector2 = (e.pos - e.from).normalized()
	if way == Vector2.ZERO:
		way = Vector2.from_angle(randf() * TAU)
	var tall := 62.0 if e.kind != "hero" else 84.0
	var struct: bool = e.kind == "struct"
	var f = w.figures.get(e.id)
	var r: float = f.height * 0.16 if f is Figure else 20.0
	var p: Vector2 = e.pos - way * minf(r, 60)
	var c: Color = EDGE[what]
	var gleam := Color("ffd27a")
	if e.cast:  # an ability
		c = Sides.of(e.team, c)
		gleam = Sides.of(e.team, gleam)
	var s := (52 + 50 * weight) * (0.55 + 0.45 * level)
	_spark(0, p, tall, way.angle() + randf_range(-0.2, 0.2), Vector2(s, s), c, 0.17 + 0.05 * weight, 0.55 + 0.45 * level)
	if what == "blade" and level >= 0.5:
		var lean := randf_range(0.5, 1.1) * (1 if randf() < 0.5 else -1)
		_spark(1, e.pos, tall, way.angle() + PI / 2 + lean * 0.5, Vector2(s * 1.3, s * 0.6), gleam, 0.16, level)
	if weight > 0.95 and level >= 0.5:
		_spark(2, e.pos, tall * 0.6, 0, Vector2(s * 1.35, s * 1.35), c, 0.26, 0.6 * level)
	if level >= 0.5:
		w.puff(p, tall, way.angle(), int(3 + 4 * weight * level), DUST if struct else BLOOD if e.kind == "hero" else LINEN, 210 + 130 * weight, 3.4 + 1.6 * weight, 0.32)
	if f is Figure:
		f.stung = clampf(weight * level, 0.35, 1.0)
	if struct:
		if level >= 1:
			w.puff(p, tall, way.angle() + PI, 3, Color("b3a99b"), 70, 13, 0.6, true)
		_hold(e.by, 0.05 * level)
		return
	knocks[e.id] = { way = way, far = (10 if e.kind == "hero" else 15) * weight * (0.5 + 0.5 * level) * HEAVY.get(e.sub, 1.0), tilt = (0.09 if e.kind == "hero" else 0.24) * weight * HEAVY.get(e.sub, 1.0), t = 0.015 }
	if level >= 1:
		var stick := 0.035 + 0.045 * weight
		if what == "blade":
			_hold(e.by, stick)
		_hold(e.id, stick)
		if e.kind == "hero" and weight > 0.7:
			push = way * 7 * weight

func _hold(id: int, time: float) -> void:
	var f = w.figures.get(id)
	if f is Figure:
		f.held = maxf(f.held, time)

func _spark(kind: int, p: Vector2, h: float, turn: float, size: Vector2, c: Color, life: float, a: float) -> void:
	if w.in_view(p, 100) and sparks.size() < 120:
		sparks.append({ kind = kind, p = p, h = h, turn = turn, size = size, c = c, life = life, a = a, t = 0.0, seed = randf() })

## Called just before a figure is posed.
func sway(id: int, f: Figure) -> void:
	f.jolt = Vector2.ZERO
	f.tilt = 0.0
	var k = knocks.get(id)
	if k == null:
		return
	var much: float = k.t / 0.035 if k.t < 0.035 else pow(1 - minf(1, (k.t - 0.035) / 0.2), 2)  # out at once, back slowly
	f.jolt = k.way * maxf(k.far * much, 0.01)
	f.tilt = k.tilt * much

## A troop or creature is thrown down the way it was struck, instead of vanishing.
func topple(e: Dictionary, level: float) -> void:
	var f = w.figures.get(e.id)
	if not f is Figure or not f.visible or fallen.size() > 40:
		return
	w.figures.erase(e.id)
	knocks.erase(e.id)
	if f.player:
		f.player.speed_scale = 0.15
	var way: Vector2 = (e.pos - e.from).normalized()
	if way == Vector2.ZERO:
		way = Vector2.RIGHT
	f.rotation.x = 0
	f.rotation.z = 0
	var spin := 0.0 if e.sub == "cannon" else randf_range(-0.5, 0.5)
	fallen.append({ node = f, from = Vector2(f.position.x, f.position.z), way = way, far = (85 if level >= 1 else 48) * HEAVY.get(e.sub, 1.0), t = 0.0, stood = f.basis, spin = spin, lies = 0.25 if e.sub == "cannon" else 1.45 })

## Coins jump out of whoever fell, and then fly to the one who earned them.
func pay(p: Vector2, to: Unit, n: int) -> void:
	for i in n:
		if purse.size() < coins.multimesh.instance_count:
			purse.append({ p = Vector3(p.x, 45, p.y), v = Vector3(randf_range(-120, 120), randf_range(210, 360), randf_range(-120, 120)), to = to, t = -i * 0.018,
				stay = randf_range(0.34, 0.48), axis = Vector3(randf_range(-1, 1), randf_range(-0.4, 0.4), randf_range(-1, 1)).normalized(), turn = randf_range(11, 20), from = Vector3.ZERO })

func frame(dt: float) -> void:
	push = push.lerp(Vector2.ZERO, 1 - exp(-dt * 16))
	for id in knocks.keys():
		knocks[id].t += dt
		if knocks[id].t > 0.24:
			knocks.erase(id)
	ink.begin()
	for s in sparks:
		s.t += dt
		if s.t < s.life:
			ink._put(Transform3D(Basis(Vector3.UP, -s.turn) * Basis.from_scale(Vector3(s.size.x * 2, 1, s.size.y * 2)), Vector3(s.p.x, s.h, s.p.y)), s.c, s.a, Color(s.kind, s.t / s.life, s.seed, 0))
	sparks = sparks.filter(func(s): return s.t < s.life)
	ink.end()
	_fall(dt)
	_fly(dt)

const DOWN := 0.34   ## how long they take to hit the ground
const LIE := 0.75    ## when they begin to sink into it
func _fall(dt: float) -> void:
	for f in fallen:
		f.t += dt
		var k := minf(1, f.t / DOWN)
		var lean: float = f.lies * k * k
		if f.t > DOWN:  # one small bounce
			lean -= 0.14 * f.lies * absf(sin(minf(1, (f.t - DOWN) / 0.16) * PI))
		var at: Vector2 = f.from + f.way * f.far * (1 - pow(1 - minf(1, f.t / (DOWN + 0.12)), 2))
		var sink := maxf(0, f.t - LIE) / 0.45
		f.node.light(maxf(0, 1 - f.t / 0.1), dt)
		f.node.basis = Basis(Vector3(f.way.y, 0, -f.way.x), lean) * Basis(Vector3.UP, f.spin * k) * f.stood
		f.node.position = Vector3(at.x, 8 * sin(k * PI) + 10 * k - maxf(45, f.node.height * 0.45) * sink * sink, at.y)
		if sink >= 1:
			f.node.queue_free()
	fallen = fallen.filter(func(f): return f.t < LIE + 0.45)

func _fly(dt: float) -> void:
	var n := 0
	for c in purse:
		c.t += dt
		if c.t < 0:
			continue
		if c.t < c.stay:
			c.v.y -= 1250 * dt
			c.p += c.v * dt
			if c.p.y < 6 and c.v.y < 0:
				c.p.y = 6
				c.v *= Vector3(0.6, -0.45, 0.6)
			c.from = c.p
		else:
			var k: float = (c.t - c.stay) / 0.26
			var q := w.at(c.to)
			c.p = c.from.lerp(Vector3(q.x, 75, q.y), minf(1, k * k))
			c.p.y += sin(minf(1, k) * PI) * 40
			if k >= 1:
				c.done = true
				continue
		coins.multimesh.set_instance_transform(n, Transform3D(Basis(c.axis, c.t * c.turn), c.p))
		n += 1
	coins.multimesh.visible_instance_count = n
	purse = purse.filter(func(c): return not c.has("done"))
