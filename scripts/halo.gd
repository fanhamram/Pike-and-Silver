class_name Halo
extends Control
## What burns round a portrait while its hero is on a killstreak: fire in the colour of their power behind the frame, and in front of it
## whatever flies about a hero like that, from swan feathers to cogwheels. Used in the bar at the bottom and in the announcement (scripts/herald.gd).
## Put it under the portrait, and its `front` over it, with the same size and place.

const HEM := 44.0           ## how far the fire may reach past the frame
const MANY := 26.0          ## how many pieces fly at full power
## What flies round each hero: two kinds, the first a little more often. The shapes are in `_light`, and in `_solid` for what does not glow.
const FLIES := {
	jacques = ["glint", "leaf"], augustine = ["glint", "spark"], leshy = ["spore", "cap"], kratt = ["spark", "straw"], condamne = ["spark", "ash"], osman = ["soul", "bone"],
	corvino = ["spark", "smoke"], swan = ["glint", "feather"], greenman = ["spore", "leaf"], jacinto = ["cross", "ash"], wolfe = ["spark", "hair"], werewolf = ["spark", "hair"],
	kalthoff = ["spark", "cog"], golem = ["spark", "clay"],
}
const LIGHTS := ["spark", "glint", "spore", "soul", "cross"]   ## what glows
## The colours of what does not.
const DYES := {
	leaf = [Color("c8571c"), Color("e09a2b"), Color("8d2f1c"), Color("b9b04a")], straw = [Color("e2c069"), Color("c79a45")], ash = [Color("2a2226"), Color("4a3d3c")], bone = [Color("e8dfc4"), Color("cabf9c")],
	smoke = [Color(0.86, 0.84, 0.90, 0.30), Color(0.66, 0.64, 0.74, 0.30)], feather = [Color("f7f9ff"), Color("dfe7f5")], hair = [Color("3b3836"), Color("5a5450")], cog = [Color("d9a441"), Color("a8722c")],
	clay = [Color("7c6a5c"), Color("a08a76"), Color("57493f")], cap = [Color("c9563c"), Color("d9b27a")],
}
const GREEN := [Color("5d8a3a"), Color("8fb14d"), Color("3f6a35")]   ## Jacques is no Green Man: his leaves are still on the tree
static var soft: GradientTexture2D

var fire := ColorRect.new()
var front := Control.new()
var glows := Control.new()
var solids := Control.new()
var power := 0.0            ## how high it burns now
var want := 0.0             ## and how high it should
var flash := 0.0            ## another kill, a moment ago
var kinds := ["spark", "ash"]
var tint := Color.WHITE
var who := ""
var bits: Array[Dictionary] = []
var due := 0.0
var clock := 0.0
var shower := 0             ## how many pieces burst out at once

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	fire.mouse_filter = MOUSE_FILTER_IGNORE
	fire.material = ShaderMaterial.new()
	fire.material.shader = preload("res://shaders/halo.gdshader")
	fire.material.set_shader_parameter("noise", World.noise_for_all())
	fire.material.set_shader_parameter("hem", HEM)
	add_child(fire)
	front.mouse_filter = MOUSE_FILTER_IGNORE
	for c in [solids, glows]:
		c.mouse_filter = MOUSE_FILTER_IGNORE
		front.add_child(c)
	glows.material = CanvasItemMaterial.new()
	glows.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	solids.draw.connect(_paint.bind(solids, false))
	glows.draw.connect(_paint.bind(glows, true))
	if soft == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.16, 0.45, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.75), Color(1, 1, 1, 0.18), Color(1, 1, 1, 0)])
		soft = GradientTexture2D.new()
		soft.gradient = g
		soft.fill = GradientTexture2D.FILL_RADIAL
		soft.fill_from = Vector2(0.5, 0.5)
		soft.fill_to = Vector2(0.5, 0.0)
		soft.width = 64
		soft.height = 64

func _ready() -> void:
	resized.connect(_fit)
	_fit()

func _fit() -> void:
	fire.position = -Vector2(HEM, HEM)
	fire.size = size + Vector2(HEM, HEM) * 2
	fire.material.set_shader_parameter("size", fire.size)

## Takes the colour and the signs of this hero. An enemy's fire is red, like everything of theirs.
func of(h: Unit) -> void:
	who = h.shape()
	kinds = FLIES.get(who, ["spark", "ash"])
	tint = Sides.of(h.team, Figures.MAGIC.get(who, Color("ffd76a")))
	var c := Color.from_ok_hsl(tint.ok_hsl_h, clampf(tint.ok_hsl_s, 0.55, 1.0), 0.62)
	fire.material.set_shader_parameter("body", c)
	fire.material.set_shader_parameter("deep", Color.from_ok_hsl(fposmod(c.ok_hsl_h - 0.03, 1.0), c.ok_hsl_s, 0.34))
	fire.material.set_shader_parameter("heart", Color.from_ok_hsl(fposmod(c.ok_hsl_h + 0.02, 1.0), c.ok_hsl_s, 0.90))

## How high it burns for a streak of so many. 0 for none.
static func height(streak: int) -> float:
	var over := streak - int(Data.STREAK.from)
	return 0.0 if over < 0 else minf(0.55 + 0.11 * over, 1.1)

## One more kill.
func flare() -> void:
	flash = 1.0
	shower = 18

func out() -> void:
	want = 0
	power = 0
	flash = 0
	bits.clear()

func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	clock += dt
	power = lerpf(power, want, 1 - exp(-dt * 4))
	if power < 0.004 and want == 0:
		power = 0.0
	flash = maxf(0, flash - dt * 1.6)
	fire.visible = power > 0
	front.visible = power > 0 or bits.size() > 0
	if not front.visible:
		return
	fire.material.set_shader_parameter("power", power)
	fire.material.set_shader_parameter("flash", flash * flash)
	fire.material.set_shader_parameter("time", clock)
	due += dt * MANY * power * 0.62 if want > 0 else 0.0
	while due >= 1:
		due -= 1
		_let_go(false)
	while shower > 0:
		shower -= 1
		_let_go(true)
	for b in bits:
		b.t += dt
		if b.glow:
			b.v.y -= 26 * dt
			b.v.x += sin(clock * 3.1 + b.own * 20) * 40 * dt
		else:  # it falls as something light does, from side to side
			b.v.y += (30 if b.kind in ["clay", "cog", "bone", "cap"] else -14 if b.kind in ["smoke", "ash"] else 9) * dt
			b.v.x += sin(b.t * 3.4 + b.own * 20) * 46 * dt
		b.v *= exp(-dt * (1.1 if b.burst else 0.5))
		b.p += b.v * dt
		b.a += b.w * dt
	bits = bits.filter(func(b): return b.t < b.life)
	solids.queue_redraw()
	glows.queue_redraw()

## One more piece, from somewhere on the frame. burst: thrown out of it by another kill.
func _let_go(burst: bool) -> void:
	var kind: String = kinds[0 if randf() < 0.58 else 1]
	var glow := not DYES.has(kind)
	var side := randf()
	var p := Vector2(randf() * size.x, size.y)   # most come from below and from the sides
	if side < 0.36:
		p = Vector2(0, size.y * (1 - randf() * 0.8))
	elif side < 0.72:
		p = Vector2(size.x, size.y * (1 - randf() * 0.8))
	elif side < 0.84:
		p = Vector2(randf() * size.x, 0)
	var away := (p - size / 2).normalized()
	var v := away * randf_range(8, 22) + Vector2(0, -randf_range(22, 58) if glow else -randf_range(14, 44))
	if burst:
		v = away.rotated(randf_range(-0.5, 0.5)) * randf_range(70, 170) + Vector2(0, -30)
	bits.append({ kind = kind, glow = glow, burst = burst, p = p, v = v, a = randf() * TAU, w = randf_range(-2.6, 2.6), t = 0.0, life = randf_range(1.0, 1.9), own = randf(), s = randf_range(0.75, 1.25) * clampf(size.x / 110, 1, 1.5) })

func _paint(on: Control, glow: bool) -> void:
	for b in bits:
		if b.glow != glow:
			continue
		var k: float = b.t / b.life
		var a := smoothstep(0, 0.12, k) * smoothstep(1, 0.6, k)
		if glow:
			_light(on, b, a)
		else:
			_solid(on, b, a)

func _dot(on: Control, p: Vector2, r: float, c: Color) -> void:
	on.draw_texture_rect(soft, Rect2(p - Vector2(r, r), Vector2(r, r) * 2), false, c)

func _light(on: Control, b: Dictionary, a: float) -> void:
	var c := Color(tint, a)
	var s: float = b.s
	var hot := Color(tint.lerp(Color.WHITE, 0.55), a)
	on.draw_set_transform(b.p)
	match b.kind:
		"spark":    # drawn out along the way it flies
			var d: Vector2 = b.v.normalized()
			_dot(on, Vector2.ZERO, 8 * s, Color(c, a * 0.5))
			on.draw_line(-d * 5 * s, d * 2.5 * s, hot, 1.7 * s, true)
		"glint":    # a star that twinkles
			var r := 6.5 * s * (0.45 + 0.55 * absf(sin(clock * 5 + b.own * 30)))
			_dot(on, Vector2.ZERO, r * 1.5, Color(c, a * 0.6))
			for q in [Vector2(r, 0), Vector2(0, r * 1.35)]:
				var n: Vector2 = q.orthogonal().normalized() * 1.0 * s
				on.draw_colored_polygon(PackedVector2Array([-q, n, q, -n]), hot)
		"spore":
			_dot(on, Vector2.ZERO, 7 * s * (0.8 + 0.2 * sin(clock * 4 + b.own * 30)), c)
			on.draw_circle(Vector2.ZERO, 1.5 * s, hot, true, -1, true)
		"soul":     # with a tail that winds behind it
			for i in 7:
				var back: Vector2 = -b.v.normalized() * i * 2.6 * s
				_dot(on, back + b.v.orthogonal().normalized() * sin(clock * 7 - i * 0.8 + b.own * 20) * i * 0.55 * s, (6.0 - i * 0.65) * s, Color(c, a * (1 - i / 8.0) * 0.75))
			on.draw_circle(Vector2.ZERO, 1.6 * s, hot, true, -1, true)
		"cross":    # of light, as on his cloak
			_dot(on, Vector2.ZERO, 9 * s, Color(c, a * 0.55))
			on.draw_rect(Rect2(-0.9 * s, -5.5 * s, 1.8 * s, 11 * s), hot)
			on.draw_rect(Rect2(-3.6 * s, -2.9 * s, 7.2 * s, 1.8 * s), hot)
	on.draw_set_transform(Vector2.ZERO)

func _solid(on: Control, b: Dictionary, a: float) -> void:
	var s: float = b.s
	var shades: Array = GREEN if who == "jacques" else DYES[b.kind]
	var c: Color = shades[int(b.own * 97) % shades.size()]
	c.a *= a
	var dark := Color(c.darkened(0.45), c.a)
	var flat := cos(b.t * 4.2 + b.own * 20)   # it tumbles, so we see it now from the side and now whole
	if absf(flat) < 0.18:
		flat = 0.18
	on.draw_set_transform(b.p, b.a, Vector2(1, 1))
	match b.kind:
		"leaf":
			on.draw_set_transform(b.p, b.a, Vector2(1, flat))
			_shape(on, [Vector2(-7, 0), Vector2(-3, -3.4), Vector2(1, -3.1), Vector2(3.4, -1.7), Vector2(7, 0), Vector2(3.4, 1.7), Vector2(1, 3.1), Vector2(-3, 3.4)], s, c, dark)
			on.draw_line(Vector2(-9, 0) * s, Vector2(5, 0) * s, dark, 0.9 * s, true)
		"straw":
			_shape(on, [Vector2(-9, -0.7), Vector2(9, -0.4), Vector2(9, 0.6), Vector2(-9, 0.8)], s, c, dark)
		"feather":
			on.draw_set_transform(b.p, b.a, Vector2(1, flat))
			_shape(on, [Vector2(-7, 0.6), Vector2(-5, -2.4), Vector2(0, -3.4), Vector2(6, -2.4), Vector2(10, 0.4), Vector2(5, 2.0), Vector2(1, 1.6), Vector2(-1, 2.6), Vector2(-5, 2.2)], s, c, Color(c.darkened(0.3), c.a))
			on.draw_line(Vector2(-11, 1.0) * s, Vector2(8, 0.2) * s, Color("9aa6bd", c.a), 0.8 * s, true)
		"ash":
			_shape(on, [Vector2(-3, -1.2), Vector2(0.5, -2.2), Vector2(3, 0), Vector2(0.8, 1.9), Vector2(-2.2, 1.6)], s * (1 - 0.5 * b.t / b.life), c, c)
		"bone":     # a splinter of one
			_shape(on, [Vector2(-5, -1.0), Vector2(-1, -1.5), Vector2(5, -0.3), Vector2(1, 1.2), Vector2(-4, 1.1)], s, c, dark)
		"smoke":
			on.draw_set_transform(b.p)
			_dot(on, Vector2.ZERO, (10 + 16 * b.t / b.life) * s, c)
		"hair":     # a tuft of it
			for i in 3:
				on.draw_polyline(PackedVector2Array([Vector2(-5, i * 1.3 - 1.3) * s, Vector2(0, i * 1.8 - 3.2) * s, Vector2(6, i * 2.3 - 1.8) * s]), c, 1.0 * s, true)
		"cog":
			on.draw_set_transform(b.p, b.a, Vector2(1, flat))
			var p := PackedVector2Array()
			for i in 32:
				p.append(Vector2.from_angle(i * TAU / 32) * (6.0 if i % 4 < 2 else 4.5) * s)
			on.draw_colored_polygon(p, c)
			p.append(p[0])
			on.draw_polyline(p, dark, 0.9, true)
			on.draw_circle(Vector2.ZERO, 1.7 * s, dark, true, -1, true)
		"clay":
			_shape(on, [Vector2(-4, -1.6), Vector2(-0.6, -3.6), Vector2(3.6, -1.9), Vector2(3.0, 2.2), Vector2(-1.8, 3.1)], s, c, dark)
		"cap":      # a small mushroom
			on.draw_rect(Rect2(-1.0 * s, -0.4 * s, 2 * s, 5 * s), Color("e9dcc2", c.a))
			_shape(on, [Vector2(-4.6, 0), Vector2(-3.6, -2.6), Vector2(0, -4.2), Vector2(3.6, -2.6), Vector2(4.6, 0)], s, c, dark)
	on.draw_set_transform(Vector2.ZERO)

func _shape(on: Control, points: Array, s: float, c: Color, edge: Color) -> void:
	var p := PackedVector2Array()
	for q in points:
		p.append(q * s)
	on.draw_colored_polygon(p, c)
	p.append(p[0])
	on.draw_polyline(p, edge, 0.8, true)
