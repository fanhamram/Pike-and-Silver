class_name Flames
extends Node3D
## Everything Condamne sets alight: the basket on her staff, the fire in her hand, the bundle she throws, burning ground, the sheet, the wall, the pyre,
## and whoever is caught in them. Reads the match and never changes it.

const FIRE := Color("ff8a3a")      ## numbers and words about fire, and how light its glow is
const GOLD := Color("ffd05a")
const OURS := Color("ffe0a0")      ## the edge of a fire that cannot hurt you
const MOLTEN := Color("ffb02e")

var w: World
var whose := 0          ## whose fire is being drawn: an enemy's burns red, and white stands for its natural colours
var cards: Ink          ## the flames
var burnt: Ink          ## the ground under them
var bursts: Array[Dictionary] = []   ## flames that flare once and go: { k, pos, a, r, t, for }
var seen := {}          ## hero id -> where her basket last was, and how the flame leans

func _init(world: World) -> void:
	w = world

func _ready() -> void:
	cards = Ink.new(preload("res://shaders/flame.gdshader"), 9)
	burnt = Ink.new(preload("res://shaders/scorch.gdshader"), 3)
	for i in [cards, burnt]:
		add_child(i)

func clear() -> void:
	bursts.clear()
	seen.clear()

## One flame, standing at p, h above the ground. heat: 1 in full blaze, 0 going out. lean: how far its tip is blown, in heights.
func flame(p: Vector2, h: float, wide: float, high: float, own: float, heat := 1.0, lean := Vector2.ZERO) -> void:
	cards._put(Transform3D(Basis.from_scale(Vector3(wide, 1, high)), Vector3(p.x, h, p.y)), Sides.mark(whose, Color.WHITE), 1, Color(fposmod(own, 0.999), clampf(heat, 0, 1), lean.x, lean.y))

## A flame that lies along d, the way a blast or a flight blows it. tilt: how much its tip is raised.
func tongue(p: Vector2, h: float, d: Vector2, wide: float, long: float, own: float, heat := 1.0, tilt := 0.0) -> void:
	var z := -Vector3(d.x, tilt, d.y).normalized() * long
	var side := Vector3(-d.y, 0, d.x) * wide
	cards._put(Transform3D(Basis(side, Vector3.UP, z), Vector3(p.x, h, p.y) - z * 0.42), Sides.mark(whose, Color.WHITE), 1, Color(3 + fposmod(own, 0.999), clampf(heat, 0, 1), 0, 0))

func shine(p: Vector2, h: float, r: float, c: Color, a: float) -> void:
	cards._put(Transform3D(Basis.from_scale(Vector3(r * 2, 1, r * 2)), Vector3(p.x, h, p.y)), Sides.of(whose, c), a, Color(1, 1, 0, 0))

func spark(p: Vector2, h: float, r: float, c: Color, a: float) -> void:
	cards._put(Transform3D(Basis.from_scale(Vector3(r * 2, 1, r * 2)), Vector3(p.x, h, p.y)), Sides.of(whose, c), 1, Color(2, a, 0, 0))

## Sparks that climb from a place, each on its own round.
func _sparks(p: Vector2, r: float, n: int, high: float, a: float, seed_ := 0.0) -> void:
	for i in n:
		var k := fmod(w.clock * (0.55 + 0.35 * _own(i)) + _own(i * 3 + 1) + seed_, 1.0)
		var q := p + Vector2.from_angle(i * 2.39996 + seed_) * r * sqrt(_own(i * 7 + 2)) + Vector2(sin(w.clock * 3 + i) * 14 * k, 0)
		spark(q, 10 + high * k, 5.5 * (1 - k * 0.7), GOLD if i % 3 else FIRE, a * (1 - k))

static func _own(i: float) -> float:
	return fposmod(i * 0.61803 + 0.13, 1.0)

func frame(dt: float) -> void:
	for i: Ink in [cards, burnt]:
		i.begin()
		i.material_override.set_shader_parameter("noise", w.noise_tex)
	for z in w.g.zones:
		if not z.look in Game.FIRES or not w.in_view(z.pos, z.r + 200) or not w.growths._lit(z.pos):
			continue
		whose = z.team
		match z.look:
			"brand": _brand(z)
			"cinders": _ground(z, 13, 78.0, Data.CONDAMNE.cinders_time)
			"pyre": _ground(z, 44, 128.0, Data.CONDAMNE.pyre_time)
			"omen": _omen(z)
			"wall": _wall(z)
			"sheet":
				if not z.has("shown"):
					z.shown = true
					bursts.append({ k = "sheet", team = z.team, pos = z.pos, a = z.a, r = z.r, t = 0.0, time = 0.62 })
	for b in bursts:
		b.t += dt
		whose = b.team
		if b.k == "sheet":
			_sheet(b)
		else:
			_burst(b)
	bursts = bursts.filter(func(b): return b.t < b.time)
	for u in w.g.units:
		if u.dead or u.fire.is_empty() and u.melt_t <= 0 or not w.shown(u) or not w.in_view(u.pos, 60):
			continue
		if u.fire:
			whose = u.fire.src.team
			_alight(u)
		if u.melt_t > 0 and u.kind == "hero":
			whose = 1 - u.team
			_dripping(u)
	for h in w.g.heroes:
		if h.sub == "condamne":
			whose = h.team
			_hers(h, dt)
	for i: Ink in [cards, burnt]:
		i.end()

## The ember her staff flings.
func brand(p: Vector2, h: float, back: Vector2, team: int) -> void:
	whose = team
	tongue(p, h, back, 52, 120, 0.2, 0.9)
	tongue(p, h, back, 40, 74, 0.7, 1.1)
	shine(p, h, 62, FIRE, 0.5)

## Something has gone up in flames. big: the pyre.
func blast(p: Vector2, r: float, big: bool, team: int) -> void:
	bursts.append({ k = "blast", team = team, pos = p, r = r, big = big, t = 0.0, time = 0.75 if big else 0.42, a = 0.0 })

func _edge(z: Dictionary, a: float) -> void:
	w.marks.reach(z.pos, z.r, Sides.mark(z.team, OURS), a, 0, 0, 5)

func _brand(z: Dictionary) -> void:
	var k := clampf(1 - (z.t - w.blend * Game.STEP) / z.dur, 0, 1)
	var far: float = z.from.distance_to(z.pos)
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 0.9, k, w.clock * 0.02)
	var p: Vector2 = z.from.lerp(z.pos, k)
	var h := lerpf(150, 20, k) + sin(k * PI) * (60 + far * 0.12)
	var back: Vector2 = (z.from - z.pos) / maxf(far, 1)
	var climb := (130 - cos(k * PI) * PI * (60 + far * 0.12)) / maxf(far, 1)  # how steeply it came down to here
	for i in 3:
		tongue(p + back * i * 20, h + climb * i * 20, back, 108 - i * 20, 250 - i * 70, i * 0.37 + z.id * 0.1, 0.80 + i * 0.12, climb)
	shine(p, h, 130, FIRE, 0.6)
	for i in 6:
		var q := maxf(k - 0.06 - i * 0.05, 0)
		spark(z.from.lerp(z.pos, q) + back.orthogonal() * (_own(i) - 0.5) * 60, lerpf(150, 20, q) + sin(q * PI) * (60 + far * 0.12) - i * 6, 6, GOLD, 1 - i / 7.0)

func _ground(z: Dictionary, n: int, high: float, whole: float) -> void:
	var age: float = whole - z.t
	var a := clampf(z.t * 1.8, 0, 1)
	var big := n > 30
	burnt._put(burnt._round(z.pos, z.r, 3.2), Sides.mark(whose, Color.WHITE), clampf(z.t * 1.2, 0, 1), Color(0, 0, 0.35 + 0.65 * a, minf(1, 0.6 + age * 3)))
	_edge(z, 0.9 * a)
	for i in n:
		var d: float = z.r * 0.93 * sqrt((i + 0.6) / n)
		var p: Vector2 = z.pos + Vector2.from_angle(i * 2.39996 + z.id) * d
		var own := _own(i + z.id)
		var up := clampf((age - d / z.r * 0.10) * 9, 0, 1) * (0.72 + 0.28 * sin(w.clock * (2.0 + own * 2) + i * 1.7))
		var s: float = high * (0.65 + 0.6 * own) * up * (1.35 - 0.55 * d / z.r if big else 1.0)
		flame(p, 2, s * 0.78, s, own, a * (0.80 + 0.2 * own))
	_sparks(z.pos, z.r * 0.9, 18 if big else 6, 300 if big else 170, a, z.id * 0.3)
	if big:
		shine(z.pos, 60, z.r * 1.15, FIRE, 0.30 * a)

## The ground glows where the pyre is about to stand, and sparks run in to its middle.
func _omen(z: Dictionary) -> void:
	var k := clampf(1 - (z.t - w.blend * Game.STEP) / z.dur, 0, 1)
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 1, k, w.clock * 0.02)
	burnt._put(burnt._round(z.pos, z.r, 3.2), Sides.mark(whose, Color.WHITE), 0.3 + 0.7 * k, Color(0, 0, k * 1.2, 0.35 + 0.65 * k))
	shine(z.pos, 20, z.r * (0.5 + 0.5 * k), FIRE, 0.45 * k)
	for i in 30:
		var q := fmod(w.clock * 1.6 + _own(i), 1.0)
		spark(z.pos + Vector2.from_angle(i * 2.39996 + q) * z.r * (1 - q) * (0.6 + 0.4 * _own(i * 3)), 8 + 46 * q * k, 7, GOLD, sin(q * PI))
	for i in 10:
		var p: Vector2 = z.pos + Vector2.from_angle(i * 2.39996) * z.r * 0.8 * sqrt(i / 10.0)
		flame(p, 2, 40 * k, 50 * k, _own(i), 0.8)

func _wall(z: Dictionary) -> void:
	var age: float = z.dur - z.t
	var a := clampf(z.t * 1.8, 0, 1)
	var half: float = Data.CONDAMNE.wall_half
	var d: Vector2 = (z.ends[1] - z.ends[0]).normalized()
	var x: Vector2 = d * (z.ends[0].distance_to(z.ends[1]) + half * 2)
	var s := d.orthogonal() * half * 2
	burnt._put(Transform3D(Basis(Vector3(x.x, 0, x.y), Vector3.UP, Vector3(s.x, 0, s.y)), Vector3(z.pos.x, 3.2, z.pos.y)), Sides.mark(whose, Color.WHITE), clampf(z.t * 1.2, 0, 1), Color(4, 0, 0.35 + 0.65 * a, 1))
	w.marks.lane(z.ends[0], z.ends[1], half, Sides.mark(z.team, OURS), 0.55 * a, 0)
	var n := 26
	for i in n:
		var k := (i + 0.5) / n
		var own := _own(i * 5 + z.id)
		var up := clampf((age - absf(k - 0.5) * 0.34) * 7, 0, 1)
		up *= 1 + 0.5 * exp(-maxf(age - absf(k - 0.5) * 0.34, 0) * 7)
		var high := (126 + 62 * own) * up * (0.88 + 0.12 * sin(w.clock * 3.4 + i * 2.1))
		flame(z.ends[0].lerp(z.ends[1], k) + d.orthogonal() * half * (0.45 if i % 2 else -0.45), 2, high * 0.62, high, own, a * (0.85 + 0.15 * own))
	_sparks(z.pos, z.r, 12, 260, a)
	shine(z.pos, 60, z.r * 0.95, FIRE, 0.22 * a)

## Fire blown along the ground: a front that runs out, and tongues that lie down the way it blows.
func _sheet(b: Dictionary) -> void:
	var half: float = Data.CONDAMNE.melt_arc / 2
	var d := Vector2.from_angle(b.a)
	var front: float = b.t * Data.CONDAMNE.melt_speed / b.r
	var z: Vector3 = -Vector3(d.x, 0, d.y) * b.r * 2
	var side: Vector3 = Vector3(-d.y, 0, d.x) * b.r * 2
	cards._put(Transform3D(Basis(side, Vector3.UP, z), Vector3(b.pos.x, 34, b.pos.y)), Sides.mark(whose, Color.WHITE), 1, Color(4 + _own(int(b.pos.x)) * 0.99, 1, front, half))
	for i in 15:  # flames that stand up out of it as it passes
		var own := _own(i * 7 + int(b.pos.y))
		var at := 0.30 + 0.68 * _own(i * 3 + 2)
		var since: float = (front - at) * b.r / Data.CONDAMNE.melt_speed
		if since > 0 and since < 0.42:
			var s := (62 + 74 * own) * sin(PI * pow(since / 0.42, 0.6))
			flame(b.pos + Vector2.from_angle(b.a + half * 0.92 * ((i + 0.5) / 7.5 - 1)) * at * b.r, 20, s * 0.8, s * 1.25, own, 1.1 - since * 1.6, d * 0.8)
	var k := clampf(b.t / 0.28, 0, 1)
	for i in 14:
		var a: float = b.a + half * (2 * _own(i * 3) - 1)
		spark(b.pos + Vector2.from_angle(a) * b.r * minf(1, k * (0.6 + 0.5 * _own(i))), 30 + 60 * _own(i * 5) * b.t, 7, MOLTEN, clampf(1.4 - b.t * 2.6, 0, 1))

func _burst(b: Dictionary) -> void:
	var k: float = b.t / b.time
	var n := 26 if b.big else 12
	shine(b.pos, 50, b.r * (0.9 + 0.5 * k), GOLD, 1.0 - k)
	for i in n:
		var own := _own(i * 3)
		var d := Vector2.from_angle(i * TAU / n + own)
		var out: float = b.r * (0.30 + 0.62 * (1 - pow(1 - k, 3))) * (0.75 + 0.3 * own)
		var s: float = (250.0 if b.big else 118.0) * (0.7 + 0.5 * own) * sin(PI * pow(k, 0.5))
		flame(b.pos + d * out * (0.5 if i % 2 else 1.0), 4, s * 0.72, s * 1.15, own, 1.1 - k, d * 0.35)
	if b.big:  # the column in the middle
		for i in 6:
			var s: float = 430 * (1 - 0.1 * i) * sin(PI * pow(k, 0.45))
			flame(b.pos + Vector2((i - 2.5) * 42, (i % 3) * 30 - 30), 0, s * 0.42, s, _own(i * 5), 1.15 - k)

func _alight(u: Unit) -> void:
	var p := w.at(u)
	var hero := u.kind == "hero"
	var a := clampf(u.fire.t * 3, 0, 1)
	var tall := w.height_of(u)
	var back: Vector2 = -u.vel / 900.0
	for i in 5 if hero else 2:
		var own := _own(i * 3 + u.id)
		var s := (68.0 if hero else 44.0) * (0.7 + 0.5 * own) * a * (0.85 + 0.15 * sin(w.clock * 9 + i * 2))
		flame(p + Vector2.from_angle(i * 2.39996 + u.id) * u.r * 0.62, tall * (0.06 + 0.17 * i if hero else 0.1 + 0.3 * i), s * 0.8, s, own, a * 0.92, back)
	if hero:
		_sparks(p, u.r, 5, tall * 1.1, a, u.id * 0.17)
		w.ink.ring(p, u.r * 1.15, 5, Sides.mark(whose, FIRE), 0.75 * a, 4)

## Armor running off them in bright drops. Overlay draws the broken shield beside their name.
func _dripping(u: Unit) -> void:
	var p := w.at(u)
	var tall := w.height_of(u)
	var hot := u.melt_hot
	for i in 9 if hot else 6:
		var k := fmod(w.clock * 1.25 + _own(i * 3 + u.id), 1.0)
		var q := p + Vector2.from_angle(i * 2.39996 + u.id) * u.r * 0.75
		spark(q, maxf(3, tall * (0.62 - 0.25 * _own(i)) * (1 - k * k * 1.6)), (8.5 if hot else 7.0) * (1 - 0.3 * k), MOLTEN if i % 2 else FIRE, minf(1, (1 - k) * 2.5) * clampf(u.melt_t * 2, 0, 1))

# ---------------------------------------------------------------- what she carries

## Puts fire in the basket and, unlit, in the open hand of her figure. They are part of it, so they show wherever it is drawn.
static func kindle(f: Figure) -> void:
	for s: Skeleton3D in f.find_children("*", "Skeleton3D", true, false):
		for spec in [["Basket", [[0.0, -0.33, 0.0, 0.42, 0.68, 0.1], [0.05, -0.32, 0.03, 0.30, 0.48, 0.43], [-0.05, -0.32, -0.03, 0.28, 0.54, 0.77], [0.0, -0.24, 0.0, 0.85, 0.85, 1.0]]],
				["Hand_L", [[0.0, 0.0, 0.0, 0.30, 0.42, 0.3], [0.02, 0.0, 0.0, 0.20, 0.30, 0.6], [0.0, 0.03, 0.0, 0.6, 0.6, 1.0]]]]:
			var b := BoneAttachment3D.new()
			b.bone_name = spec[0]
			s.add_child(b)
			for q in spec[1]:
				var m := MeshInstance3D.new()
				m.name = "Weapon_flame"   # left out when the figure is measured and when its shadow goes
				m.mesh = QuadMesh.new()
				m.mesh.orientation = PlaneMesh.FACE_Y
				m.mesh.size = Vector2.ONE
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				m.extra_cull_margin = 2.0
				m.position = Vector3(q[0], q[1], q[2])
				m.scale = Vector3(q[3], 1, q[4])
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://shaders/flame.gdshader")
				mat.render_priority = 8 if q[5] < 1 else 7
				mat.set_shader_parameter("alone", Vector4(q[5], 0.9, 0, 0))
				mat.set_shader_parameter("alone_colour", Color(FIRE, 0.4) if q[5] == 1 else Color.WHITE)
				mat.set_shader_parameter("noise", World.noise_for_all())
				m.material_override = mat
				b.add_child(m)
				f.fires.append({ node = m, hand = spec[0] == "Hand_L", size = m.scale, own = q[5] })
	stoke(f, 1.0, 0.0, Vector2.ZERO)

## Turns the fire she carries red when she is an enemy.
static func colour(f: Figure, team: int) -> void:
	for x in f.fires:
		x.node.material_override.set_shader_parameter("alone_colour", Color(Sides.of(team, FIRE), 0.4) if x.own == 1 else Sides.mark(team, Color.WHITE))

## basket and hand: how high each fire burns, 1 as usual. lean: how far the flames are blown.
static func stoke(f: Figure, basket: float, hand: float, lean: Vector2) -> void:
	for x in f.fires:
		var k := hand if x.hand else basket
		x.node.visible = k > 0.03
		x.node.scale = x.size * maxf(k, 0.03)
		x.node.material_override.set_shader_parameter("alone", Vector4(x.own, minf(0.72 + 0.2 * k, 1.0), lean.x, lean.y))

func _hers(h: Unit, dt: float) -> void:
	var f: Figure = w.figures.get(h.id) as Figure
	if h.dead or f == null or not f.visible or f.fires.is_empty():
		seen.erase(h.id)
		return
	var at: Vector3 = f.fires[0].node.global_position
	var s: Dictionary = seen.get_or_add(h.id, { at = at, lean = Vector2.ZERO, basket = 1.0, hand = 0.0 })
	var v: Vector3 = (at - s.at) / maxf(dt, 0.001)
	s.at = at
	var quick := 1 - exp(-dt * 12)
	s.lean = s.lean.lerp((Vector2(-v.x, -v.z) / 420.0).limit_length(1.3), quick)

	s.hand = lerpf(s.hand, 1.25 if h.cast else 0.0, quick if h.cast else quick * 1.4)
	s.basket = lerpf(s.basket, 1.55 if h.cast and h.cast.key == "R" else 1.35 if h.wind > 0 else 1.0, quick)
	stoke(f, s.basket, s.hand, s.lean)
	for i in 4:
		var k := fmod(w.clock * 0.8 + _own(i), 1.0)
		spark(Vector2(at.x, at.z) + Vector2(sin(w.clock * 4 + i * 2) * 9, 0) + s.lean * 60 * k, at.y + 30 + 80 * k, 4.0 * (1 - k * 0.6), GOLD, 1 - k)
