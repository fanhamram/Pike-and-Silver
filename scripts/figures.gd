class_name Figures
## Everything you see standing on the map.
##
## Each figure looks for a sculpted model first: res://models/<name>.glb (see models/README.md for the names).
## When there is none it builds a plain stand-in from a few blocks, so the game always runs.

const HEIGHT := { jacques = 150.0, augustine = 160.0, leshy = 190.0, kratt = 252.0, condamne = 160.0, osman = 190.0, corvino = 172.0, swan = 168.0, greenman = 184.0, golem = 186.0, jacinto = 152.0, kalthoff = 180.0, piper = 183.0, turret = 96.0, wolfe = 165.0, werewolf = 190.0, risen = 100.0, banner = 250.0, pike = 100.0, shot = 104.0, cannon = 60.0, sprite = 60.0, stump = 120.0, serpent = 490.0,
	tower1 = 300.0, tower2 = 390.0, guardian = 430.0, circle = 80.0, throne = 390.0 }

## Models that are not called what the rules call them.
const MODEL := { turret = "kalthoff_turret" }

## How tall each sculpted troop is from foot to crown, where that differs from the height its health bar needs (putti and ba-birds hover, the scarab rears up).
const SIZE := { pike_0 = 100.0, pike_1 = 105.0, shot_0 = 72.0, shot_1 = 64.9, guardian_1 = 335.0, circle_0 = 80.5, circle_1 = 82.5, throne_0 = 392.0, throne_1 = 372.5, serpent_2 = 526.0 }

## The creatures of the neutral camps, one myth to a lane: Norse, Celtic, Slavic, Basque. A camp has one of the big and two of the small.
const CAMPS := { stump = ["draugr", "boar", "idol", "basajaun"], sprite = ["dwarf", "reborn", "domovoi", "lamia"] }
const CREATURE := { draugr = 150.0, boar = 155.0, idol = 160.0, basajaun = 158.0, dwarf = 78.0, reborn = 84.0, domovoi = 72.0, lamia = 84.0 }  ## how tall each is

## The colour of each hero's power.
const MAGIC := { jacques = Color("a8bcf0"), augustine = Color("ffb938"), leshy = Color("7df0b0"), kratt = Color("ff8434"), condamne = Color("ff5a24"), osman = Color("3fe0e6"), corvino = Color("cdb8ff"), swan = Color("8fd0ff"), greenman = Color("ffc23c"), golem = Color("ffb04e"), jacinto = Color("b48cff"), kalthoff = Color("ffe27a"), piper = Color("c4f24a"), wolfe = Color("ffb050"), werewolf = Color("ffb050") }

## Models that belong to what a hero does, read together with theirs.
const COMPANY := { piper = ["res://models/piper_hand.glb", "res://models/piper_fairy_0.glb", "res://models/piper_fairy_1.glb"] }

static var sight_mats: Array[ShaderMaterial] = []
static var cache := {}
static var scenes := {}  # the sculpted models, kept so that a new wave never waits for a file
static var coming := {}  # those being read in the background
static var wearers := {}
static var plain: ShaderMaterial
static var steel: ShaderMaterial
static var bright: ShaderMaterial

static func setup(sight: Texture2D) -> void:
	plain = _mat(0.1, 0.0)
	steel = _mat(0.55, 0.0)
	bright = _mat(0.0, 1.0)
	for m in sight_mats:
		m.set_shader_parameter("sight", sight)
	for k in ["pike", "shot", "risen", "archer", "banner", "kalthoff_turret", "serpent"] + CAMPS.stump + CAMPS.sprite:
		for t in 2:
			var f := file_for(k, t)
			if f and not scenes.has(f):
				scenes[f] = load(f)

static func _mat(shine: float, glow: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/model.gdshader")
	m.set_shader_parameter("shine", shine)
	m.set_shader_parameter("glow", glow)
	m.set_shader_parameter("theirs", Marks.THEIRS)
	sight_mats.append(m)
	return m

# ---------------------------------------------------------------- sculpted models

static func file_for(key: String, team: int) -> String:
	for f in ["res://models/%s_%d.glb" % [key, team], "res://models/%s.glb" % key]:
		if ResourceLoader.exists(f):
			return f
	return ""

## Starts reading a hero's model in the background, with the outfit they wear and what they can turn into,
## so that the game does not stop for a moment when they first come into view.
static func fetch(hero: String, skin := "") -> void:
	for shape in [hero] + Data.FORMS.keys().filter(func(f): return Data.FORMS[f].who == hero):
		for f in [file_for(shape, 0), Skins.file(shape, skin), Skins.gear(shape, skin)]:
			if f and not scenes.has(f) and not coming.has(f) and ResourceLoader.load_threaded_request(f) == OK:
				coming[f] = true
	for f in COMPANY.get(hero, []):
		if not scenes.has(f) and not coming.has(f) and ResourceLoader.load_threaded_request(f) == OK:
			coming[f] = true

static func _open(path: String) -> Node3D:
	if not scenes.has(path):
		scenes[path] = ResourceLoader.load_threaded_get(path) if coming.erase(path) else load(path)
	return scenes[path].instantiate()

## What an outfit takes from the hero who wears it: how tall they are, where they stand, and how they move.
static func _wearer(path: String) -> Dictionary:
	if not wearers.has(path):
		var n := _open(path)
		var w := { box = _bounds(n), moves = {} }
		for p: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false):
			for l in p.get_animation_library_list():
				w.moves[l] = p.get_animation_library(l)
		n.free()
		wearers[path] = w
	return wearers[path]

static func _bounds(inner: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for m: MeshInstance3D in inner.find_children("*", "MeshInstance3D", true, false):
		if not m.name.begins_with("Weapon"):  # a long weapon should not shrink its owner
			var t := Transform3D.IDENTITY
			var n: Node = m
			while n != inner:
				t = n.transform * t
				n = n.get_parent()
			box = t * m.get_aabb() if first else box.merge(t * m.get_aabb())
			first = false
	return box

## Loads a model, stands it on the ground, scales it to the right height and turns it to face the way the game expects.
## mats: given for a hero or a tower, which get materials of their own to show what is happening to them. They are added to it.
## wearer: the hero's own model, when this one is an outfit.
static func _sculpted(path: String, height: float, mats = null, magic := Color.WHITE, tower := false, wearer := "") -> Node3D:
	var inner := _open(path)
	var box := _bounds(inner)
	if wearer:
		var w := _wearer(wearer)
		box = w.box
		if inner.find_children("*", "AnimationPlayer", true, false).is_empty():
			var p := AnimationPlayer.new()
			for l in w.moves:
				p.add_animation_library(l, w.moves[l])
			inner.add_child(p)
	for m: MeshInstance3D in inner.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var from := m.get_active_material(i)
			m.set_surface_override_material(i, _sighted(from) if mats == null or not from is BaseMaterial3D else _towering(from, mats, magic) if tower else _heroic(from, mats, magic))
	var k := height / maxf(box.size.y, 0.001)
	inner.scale = Vector3.ONE * k
	inner.set_meta("tall", box.size.y)
	inner.position = Vector3(0, -box.position.y, 0) * k if tower else Vector3(-box.get_center().x, -box.position.y, -box.get_center().z) * k  # a tower turns about its own middle
	var turn := Node3D.new()
	turn.rotation.y = PI / 2  # glTF models face +Z, the game's figures face +X
	turn.add_child(inner)
	return turn

## A hero's material: the body, and a line of ink around it.
static func _heroic(from: BaseMaterial3D, mats: Array, magic: Color) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/hero.gdshader")
	var line := ShaderMaterial.new()
	line.shader = preload("res://shaders/hero_ink.gdshader")
	m.next_pass = line
	for x in [m, line]:
		x.set_shader_parameter("albedo_tex", from.albedo_texture)
	m.set_shader_parameter("feel_tex", from.roughness_texture)
	m.set_shader_parameter("tint", from.albedo_color)
	m.set_shader_parameter("magic", magic)
	m.set_shader_parameter("force", magic)
	m.set_shader_parameter("sight", sight_mats[0].get_shader_parameter("sight"))
	mats.append(m)
	return m

## For what an ability makes: an enemy's glows red. rest: how much of everything else turns red too. Your own side's keeps its colours.
static func dye(n: Node3D, team: int, rest := 0.0) -> void:
	for m: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false) + ([n] if n is GeometryInstance3D else []):
		m.set_instance_shader_parameter("foe", 1.0 if Sides.foe(team) else 0.0)
		m.set_instance_shader_parameter("dyed", rest)

static func _towering(from: BaseMaterial3D, mats: Array, magic: Color) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/tower.gdshader")
	m.set_shader_parameter("albedo_tex", from.albedo_texture)
	m.set_shader_parameter("feel_tex", from.roughness_texture)
	m.set_shader_parameter("tint", from.albedo_color)
	m.set_shader_parameter("magic", magic)
	m.set_shader_parameter("sight", sight_mats[0].get_shader_parameter("sight"))
	mats.append(m)
	return m

static func _sighted(from: Material) -> Material:
	if cache.has(from):
		return cache[from]
	var m := _mat(0.2, 0.0)
	if sight_mats.size() > 1:
		m.set_shader_parameter("sight", sight_mats[0].get_shader_parameter("sight"))
	if from is BaseMaterial3D:
		m.set_shader_parameter("tint", from.albedo_color * Color(0.8, 0.8, 0.8) if from.resource_name == "painted" else from.albedo_color)
		if from.albedo_texture:
			m.set_shader_parameter("albedo_tex", from.albedo_texture)
		if from.roughness_texture:
			m.set_shader_parameter("feel_tex", from.roughness_texture)
			m.set_shader_parameter("feel", 1.0)
		m.set_shader_parameter("shine", 1.0 - from.roughness)
		m.set_shader_parameter("painted", 0.6 if from.resource_name == "painted_light" else 0.0)
	cache[from] = m
	return m

# ---------------------------------------------------------------- blocks for the stand-ins

## One block: [mesh, colour, place, turn, stretch]
static func P(m: PrimitiveMesh, c: String, at := Vector3.ZERO, rot := Vector3.ZERO, size := Vector3.ONE) -> Array:
	return [m, Color(c), Transform3D(Basis.from_euler(rot) * Basis.from_scale(size), at)]

static func box(x: float, y: float, z: float) -> BoxMesh:
	var m := BoxMesh.new()
	m.size = Vector3(x, y, z)
	return m

static func cyl(top: float, bottom: float, h: float, n := 8) -> CylinderMesh:
	var m := CylinderMesh.new()
	m.top_radius = top
	m.bottom_radius = bottom
	m.height = h
	m.radial_segments = n
	m.rings = 0
	return m

static func ball(r: float, n := 8, rings := 4) -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 2
	m.radial_segments = n
	m.rings = rings
	return m

static func ring(r: float, w: float, n := 16) -> TorusMesh:
	var m := TorusMesh.new()
	m.inner_radius = r - w
	m.outer_radius = r + w
	m.rings = n
	m.ring_segments = 5
	return m

## A block between two points.
static func L(a: Vector3, b: Vector3, r0: float, r1: float, c: String) -> Array:
	var y := (b - a).normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	return [cyl(r1, r0, a.distance_to(b), 6), Color(c), Transform3D(Basis(x, y, x.cross(y)), (a + b) / 2)]

## Joins blocks into one flat-shaded mesh, darker toward the ground as Dota's figures are.
static func join(parts: Array, shade := 0.25) -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var lo := 1e9
	var hi := -1e9
	for p in parts:
		var a: Array = p[0].get_mesh_arrays()
		var pos: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in range(0, idx.size(), 3):
			var q := [p[2] * pos[idx[i]], p[2] * pos[idx[i + 1]], p[2] * pos[idx[i + 2]]]
			var nn: Vector3 = (q[2] - q[0]).cross(q[1] - q[0])
			if nn.length_squared() < 0.0001:
				continue
			nn = nn.normalized()
			for w: Vector3 in q:
				v.append(w)
				n.append(nn)
				c.append(p[1])
				lo = minf(lo, w.y)
				hi = maxf(hi, w.y)
	for i in v.size():
		var k := 1 - shade * (1 - (v[i].y - lo) / maxf(hi - lo, 0.01))
		c[i] = Color(c[i].r * k, c[i].g * k, c[i].b * k)
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = v
	out[Mesh.ARRAY_NORMAL] = n
	out[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	return m

static func part(parent: Node3D, key: String, make: Callable, mat: Material = null, at := Vector3.ZERO, node_name := "") -> MeshInstance3D:
	if not cache.has(key):
		cache[key] = join(make.call())
	var m := MeshInstance3D.new()
	m.mesh = cache[key]
	m.material_override = mat if mat else plain
	m.position = at
	if mat == bright:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if node_name:
		m.name = node_name
	parent.add_child(m)
	return m

# ---------------------------------------------------------------- figures

## A Figure node for a unit: `body` bobs, `arm` swings, `legs` walk. A sculpted model plays its own animations instead.
## Which creature a neutral trooper is. Empty for everyone else, and where there is no model of it.
static func creature(u: Unit) -> String:
	var beast: String = CAMPS[u.sub][GameMap.camp_lane(u.camp)] if u.camp >= 0 and CAMPS.has(u.sub) else ""
	return beast if beast and file_for(beast, u.team) else ""

static func height_of(u: Unit) -> float:
	var beast := creature(u)
	return CREATURE[beast] if beast else HEIGHT[u.shape()] * (Data.size(u.sub, u.level) if u.kind == "hero" else 1.0)

static func make(u: Unit) -> Figure:
	var f := Figure.new()
	f.height = HEIGHT[u.shape()]
	f.sub = u.shape()
	var beast := creature(u)
	if beast:
		f.height = CREATURE[beast]
		f.stride = Figure.CREATURE_STRIDE[beast]
		f.sculpt(_sculpted(file_for(beast, u.team), f.height))
		return f
	var file := file_for(MODEL.get(u.shape(), u.shape()), u.team)
	if file:
		if u.kind == "hero":
			f.who = u.shape()
			var outfit := Skins.file(u.shape(), u.skin)
			f.sculpt(_sculpted(outfit if outfit else file, f.height, f.mats, MAGIC.get(u.shape(), Color("ffd76a")), false, file if outfit else ""))
		elif u.kind == "struct" and u.dmg > 0:
			f.sculpt(_sculpted(file, SIZE.get("%s_%d" % [u.sub, u.team], f.height), f.mats, Beams.GLOW[u.team], true))
			f.stand()
		elif u.sub == "serpent":
			f.sculpt(_sculpted(file, SIZE.serpent_2, null, Color.WHITE, true))
			f.coils()
		elif u.sub in ["circle", "throne"]:
			f.sculpt(_sculpted(file, SIZE.get("%s_%d" % [u.sub, u.team], f.height), f.mats, Bases.GLOW[u.team], true))
		elif u.sub == "turret":
			f.sculpt(_turret(file, u.maker.skin if u.maker else "", f.height))
			f.stand()
		else:
			f.sculpt(_sculpted(file, SIZE.get("%s_%d" % [u.sub, u.team], f.height), null, Color.WHITE, u.sub == "banner"))  # a banner stands on its pole, not on the middle of its flag
		return f
	f.body = Node3D.new()
	f.add_child(f.body)
	match u.sub:
		"jacques": _jacques(f)
		"augustine": _augustine(f)
		"pike", "shot": _soldier(f, u)
		"cannon": _cannon(f, u)
		"sprite": _sprite(f)
		"stump": _stump(f)
		"tower1", "tower2": _tower(f, u)
		"guardian": _guardian(f, u)
		"circle": _circle(f, u)
		"throne": _throne(f, u)
	return f

## One of the two who shoot beside Osman.
static func archer() -> Figure:
	var f := Figure.new()
	f.sub = "archer"
	f.height = HEIGHT.risen
	f.sculpt(_sculpted(file_for("archer", 0), HEIGHT.risen * 1.1))
	return f

## Kalthoff's turret, painted to go with what he wears.
static func _turret(file: String, skin: String, height: float) -> Node3D:
	var own := Skins.gear("kalthoff", skin)
	return _sculpted(own if own else file, height, null, Color.WHITE, true, file if own else "")

## A turret with its legs folded together, as Kalthoff carries it.
static func folded(team: int, skin := "") -> Figure:
	var f := Figure.new()
	f.sub = "turret"
	f.sculpt(_turret(file_for(MODEL.turret, team), skin, HEIGHT.turret * 1.1))
	f.player.play(f._find("plant"))
	f.player.speed_scale = 0.0
	dye(f, team)
	return f

static func _legs(f: Figure, key: String, col: String, top: float, w: float) -> void:
	for s in [-1, 1]:
		f.legs.append(part(f, key, func(): return [P(box(11, top, 11), col, Vector3(0, -top / 2, 0)), P(box(20, 7, 12), "2a1c12", Vector3(4, -top + 3, 0))], null, Vector3(0, top, w * s)))

static func _jacques(f: Figure) -> void:
	_legs(f, "j_leg", "6b4a2c", 44, 10)
	part(f.body, "j_body", func(): return [P(cyl(13, 21, 50), "2f8f6a", Vector3(0, 68, 0)), P(cyl(17.5, 17.5, 6), "4b2a14", Vector3(0, 56, 0)), P(ball(11), "ecbf98", Vector3(0, 103, 0)), P(cyl(27, 29, 3, 10), "3b2a22", Vector3(0, 111, 0)), P(cyl(10, 14, 15), "4a362b", Vector3(0, 119, 0)), P(ball(6, 6, 3), "fbf6e8", Vector3(-14, 121, 12), Vector3(0, 0.4, 0.3), Vector3(3, 0.8, 1))])
	f.arm = part(f.body, "j_arm", func(): return [L(Vector3(-26, -5, 7), Vector3(10, 0, 7), 5, 3.5, "6b3d1c"), L(Vector3(6, 2, 7), Vector3(98, 3, 7), 3.2, 2.4, "aeb8be"), L(Vector3(0, 6, 18), Vector3(22, 0, 9), 6, 5, "2f8f6a"), L(Vector3(0, 6, -18), Vector3(46, 0, 5), 6, 5, "2f8f6a")], null, Vector3(0, 80, 0))

static func _augustine(f: Figure) -> void:
	for s in [-1, 1]:  # one leg striped red and white, the other blue and yellow
		var cols := ["d9303a", "fff3da"] if s < 0 else ["2f62d0", "f6c22e"]
		f.legs.append(part(f, "a_leg%d" % s, func(): return [P(ball(15, 8, 4), cols[0], Vector3(0, -10, 0)), P(cyl(15.5, 15.5, 6), cols[1], Vector3(0, -10, 0)), P(cyl(7, 6, 26), cols[1] if s < 0 else cols[0], Vector3(0, -32, 0)), P(box(24, 7, 16), "3a2415", Vector3(5, -45, 0))], null, Vector3(0, 48, 12 * s)))
	part(f.body, "a_body", func(): return [P(cyl(20, 16, 34), "f6c22e", Vector3(0, 72, 0)), P(box(4, 30, 7), "d9303a", Vector3(17, 73, -8)), P(box(4, 30, 7), "d9303a", Vector3(17, 73, 8)), P(cyl(18, 19, 7), "5b3519", Vector3(0, 56, 0)), P(ball(11), "e0ad86", Vector3(0, 103, 0)), P(cyl(7, 3, 12, 6), "b5622a", Vector3(5, 93, 0)), P(cyl(27, 24, 5, 10), "d9303a", Vector3(-2, 113, 0), Vector3(0.12, 0, 0.1)), P(ball(9, 6, 3), "ffffff", Vector3(-20, 122, 8), Vector3(0, 0.3, 0.5), Vector3(2.4, 0.9, 1)), P(ball(9, 6, 3), "2f9bd8", Vector3(-22, 120, -8), Vector3(0, -0.3, 0.4), Vector3(2.4, 0.9, 1))])
	f.arm = part(f.body, "a_arm", func(): return [P(ball(13, 8, 4), "d9303a", Vector3(0, 8, -23)), P(cyl(13.5, 13.5, 5), "fff3da", Vector3(0, 8, -23)), P(ball(13, 8, 4), "2f62d0", Vector3(0, 8, 23)), P(cyl(13.5, 13.5, 5), "f6c22e", Vector3(0, 8, 23)), L(Vector3(2, 4, 24), Vector3(20, -2, 14), 7, 5, "2f62d0"), L(Vector3(2, 4, -24), Vector3(46, -2, 13), 7, 5, "d9303a"), L(Vector3(-42, -2, 14), Vector3(112, -2, 14), 2.8, 2.6, "7a4d26")], null, Vector3(0, 80, 0))
	part(f.arm, "a_blade", func(): return [P(box(30, 4, 34), "e9eff2", Vector3(96, -2, 34), Vector3(0, 0.15, 0)), P(box(12, 4, 20), "cfd8dc", Vector3(96, -2, -2)), P(cyl(0, 5, 34, 4), "ffffff", Vector3(128, -2, 14), Vector3(0, 0, -PI / 2))], steel)

static func _soldier(f: Figure, u: Unit) -> void:
	var t := u.team
	var main: String = Data.TEAMS[t].main.to_html(false)
	var skin := "f1ebe0" if t == 0 else "9a683c"
	var cloth := main if t == 0 else "f4ecd6"
	_legs(f, "s_leg%d" % t, skin, 26, 6)
	part(f.body, "s_body%d%s" % [t, u.sub], func(): return [P(cyl(10, 15, 32, 6), cloth, Vector3(0, 41, 0)), P(cyl(13, 15.5, 5, 6), main if t else "e5b445", Vector3(0, 38, 0)), P(ball(8.5, 6, 3), skin, Vector3(0, 66, 0)), P(cyl(5, 11, 11, 6) if t == 0 else box(17, 16, 19), main, Vector3(-2, 72 if t == 0 else 66, 0))] + ([P(cyl(17, 18, 2.5, 8), main, Vector3(0, 70, 0))] if u.sub == "shot" else []))
	f.arm = part(f.body, "s_arm" + u.sub + str(t), func(): return [L(Vector3(0, 4, 12), Vector3(16, -2, 8), 4, 3.4, skin), L(Vector3(0, 4, -12), Vector3(26, -1, 8), 4, 3.4, skin)] + ([L(Vector3(-32, -6, 9), Vector3(78, 6, 9), 1.9, 1.6, "7d5228"), P(cyl(0, 4, 18, 4), "eef3f5", Vector3(86, 7, 9), Vector3(0, 0, -PI / 2 + 0.1))] if u.sub == "pike" else [L(Vector3(-14, -3, 6), Vector3(16, 0, 6), 4, 3, "6b3d1c"), L(Vector3(14, 1, 6), Vector3(60, 2, 6), 2.4, 2, "aeb8be")]), null, Vector3(0, 48, 0))

static func _cannon(f: Figure, u: Unit) -> void:
	var main: String = Data.TEAMS[u.team].main.to_html(false)
	part(f.body, "c_body%d" % u.team, func(): return [P(box(56, 8, 18), "7d5228", Vector3(-14, 20, 0), Vector3(0, 0, 0.28)), P(box(20, 10, 28), main, Vector3(2, 24, 0)), P(cyl(21, 21, 6, 10), "5b391c", Vector3(2, 21, -22), Vector3(PI / 2, 0, 0)), P(cyl(21, 21, 6, 10), "5b391c", Vector3(2, 21, 22), Vector3(PI / 2, 0, 0))])
	f.arm = part(f.body, "c_gun", func(): return [P(cyl(8, 11, 62), "d6a43e", Vector3(12, 3, 0), Vector3(0, 0, -PI / 2 + 0.09)), P(cyl(10.5, 10.5, 6), "f0c668", Vector3(42, 5.6, 0), Vector3(0, 0, -PI / 2 + 0.09))], steel, Vector3(0, 31, 0))

static func _sprite(f: Figure) -> void:
	f.float_by = 34
	part(f.body, "n_sprite", func():
		var q := []
		for i in 7:
			var a := i / 7.0 * TAU
			q.append(P(ball(9, 5, 2), "4f9a3c" if i % 2 else "8ccf56", Vector3(cos(a) * 14, 5 if i % 2 else -4, sin(a) * 14), Vector3(0, -a, 0.5), Vector3(1.6, 0.4, 0.8)))
		return q)
	part(f.body, "n_core", func(): return [P(ball(9, 7, 4), "eaffc8")], bright)

static func _stump(f: Figure) -> void:
	part(f.body, "n_stump", func(): return [P(cyl(25, 35, 60, 7), "6b4522", Vector3(0, 40, 0)), P(cyl(22, 25, 5, 7), "d8ac6c", Vector3(0, 72, 0)), L(Vector3(-6, 70, -8), Vector3(-14, 108, -16), 6, 3, "8a5d30"), P(ball(16, 6, 3), "74b047", Vector3(-15, 112, -17)), P(ball(13, 6, 3), "5f9a3a", Vector3(-12, 73, 14), Vector3.ZERO, Vector3(1.2, 0.6, 1))])
	part(f.body, "n_eyes", func(): return [P(ball(5, 5, 3), "ffe06a", Vector3(29, 55, -10)), P(ball(5, 5, 3), "ffe06a", Vector3(29, 55, 10))], bright)
	f.arm = part(f.body, "n_arm", func(): return [L(Vector3(0, 0, 28), Vector3(40, -14, 36), 9, 12, "7a5128"), L(Vector3(0, 0, -28), Vector3(40, -14, -36), 9, 12, "7a5128")], null, Vector3(0, 50, 0))

static func _tower(f: Figure, u: Unit) -> void:
	var big := u.sub == "tower2"
	var h := 250.0 if big else 180.0
	var r := 44.0 if big else 36.0
	var t := u.team
	var main: String = Data.TEAMS[t].main.to_html(false)
	if t == 0:
		part(f.body, "t0" + u.sub, func(): return [P(box(r * 3, 16, r * 3), "b9b1a3", Vector3(0, 8, 0)), P(box(r * 2.5, 14, r * 2.5), "d5cdbf", Vector3(0, 23, 0)), P(cyl(r * 0.85, r, h - 50, 10), "f1ece2", Vector3(0, 5 + h / 2, 0)), P(cyl(r * 1.3, r * 0.9, 20, 10), "f1ece2", Vector3(0, h - 14, 0)), P(box(r * 2.8, 14, r * 2.8), "e2dace", Vector3(0, h + 2, 0)), P(box(4, 76, r * 1.3), main, Vector3(r * 1.02, h * 0.55, 0)), P(cyl(12, 25, 50, 8), "f1ece2", Vector3(0, h + 34, 0)), P(ball(12, 7, 4), "f1ece2", Vector3(0, h + 70, 0)), P(ring(15, 3, 8), "e5b445", Vector3(0, h + 76, 0))] + ([P(ring(r, 5, 12), "e5b445", Vector3(0, 62, 0)), P(ring(r, 5, 12), "e5b445", Vector3(0, h - 42, 0))] if big else []))
	else:
		part(f.body, "t1" + u.sub, func():
			var turn := Vector3(0, PI / 4, 0)
			return [P(cyl(r * 1.7, r * 1.9, 24, 4), "c4954d", Vector3(0, 12, 0), turn), P(cyl(r * 0.72, r * 1.15, h - 12, 4), "e2b974", Vector3(0, 18 + h / 2, 0), turn), P(cyl(r * 1.05, r * 1.05, 12, 4), main, Vector3(0, 70, 0), turn), P(cyl(r * 0.84, r * 0.84, 12, 4), main, Vector3(0, h - 18, 0), turn), P(cyl(0, r * 0.75, 44, 4), "ffd45e", Vector3(0, h + 34, 0), turn)] + ([P(box(50, 24, 22), "e2b974", Vector3(r * 1.4, 14, r * 0.9)), P(box(50, 24, 22), "e2b974", Vector3(r * 1.4, 14, -r * 0.9))] if big else []))
	f.orb = part(f.body, "orb%d" % t, func(): return [P(ball(15, 6, 3), "ff9d76" if t == 0 else "9cd6ff")], bright, Vector3(0, h + (104 if t == 0 else 84), 0))

static func _guardian(f: Figure, u: Unit) -> void:
	var t := u.team
	var main: String = Data.TEAMS[t].main.to_html(false)
	var a := "f3eee5" if t == 0 else "3a3646"
	var au := "e5b445"
	part(f, "g_base%d" % t, func(): return [P(cyl(86, 98, 28, 8 if t == 0 else 4), "bdb5a7" if t == 0 else "c4954d", Vector3(0, 14, 0), Vector3(0, PI / 4, 0), Vector3.ONE if t == 0 else Vector3(1.25, 1, 1.25)), P(cyl(74, 82, 18, 8), main, Vector3(0, 36, 0))])
	part(f.body, "g_body%d" % t, func(): return [L(Vector3(0, 130, -20), Vector3(6, 44, -26), 21, 15, a), L(Vector3(0, 130, 20), Vector3(6, 44, 26), 21, 15, a), P(cyl(30, 46, 50, 8), main if t == 0 else "f4ecd6", Vector3(0, 126, 0)), P(cyl(42, 28, 70, 8), a, Vector3(0, 180, 0), Vector3.ZERO, Vector3(0.75, 1, 1.15)), P(ring(30, 6, 8), au, Vector3(0, 150, 0)), P(ball(24, 7, 4), a, Vector3(0, 208, -48)), P(ball(24, 7, 4), a, Vector3(0, 208, 48)), P(ball(24, 7, 4), a, Vector3(0, 248, 0)), L(Vector3(0, 208, -48), Vector3(42, 152, -56), 15, 11, a)] + ([P(cyl(46, 46, 8, 10), au, Vector3(54, 156, -58), Vector3(0, 0, PI / 2)), P(cyl(36, 36, 11, 10), main, Vector3(54, 156, -58), Vector3(0, 0, PI / 2)), P(ring(23, 4, 10), au, Vector3(0, 262, 0))] if t == 0 else [P(cyl(6, 14, 44, 6), a, Vector3(34, 243, 0), Vector3(0, 0, -1.68)), P(cyl(0, 11, 52, 4), a, Vector3(-6, 288, -14)), P(cyl(0, 11, 52, 4), a, Vector3(-6, 288, 14)), P(cyl(24, 46, 18, 8), au, Vector3(0, 218, 0))]))
	f.arm = part(f.body, "g_arm%d" % t, func(): return [L(Vector3.ZERO, Vector3(54, -32, 8), 15, 11, a), L(Vector3(58, -160, 8), Vector3(58, 108, 8), 5, 5, "8a6030" if t == 0 else au), P(cyl(0, 14, 58, 4), "ffffff" if t == 0 else au, Vector3(58, 134, 8))], steel, Vector3(0, 208, 48))
	f.orb = part(f.body, "g_eyes%d" % t, func(): return [P(ball(5, 5, 3), "ffd95e", Vector3(23, 252, -9)), P(ball(5, 5, 3), "ffd95e", Vector3(23, 252, 9))], bright)

static func _circle(f: Figure, u: Unit) -> void:
	var t := u.team
	var team: Dictionary = Data.TEAMS[t]
	part(f.body, "circle%d" % t, func():
		var q := [P(cyl(108, 118, 12, 16), team.stone2.to_html(false), Vector3(0, 6, 0)), P(cyl(98, 98, 3, 16), team.stone.to_html(false), Vector3(0, 13, 0))]
		for i in 6:
			var a := i / 6.0 * TAU + 0.5
			q.append(P(cyl(6, 11, 60, 4 if t else 6), team.stone.to_html(false), Vector3(cos(a) * 110, 34, sin(a) * 110)))
			q.append(P(cyl(0, 12, 14, 4), team.gold.to_html(false), Vector3(cos(a) * 110, 70, sin(a) * 110)))
		return q)
	f.disk = part(f.body, "rune%d" % t, func():
		var q := [P(ring(88, 3.5, 20), team.main.to_html(false)), P(ring(56, 3, 16), team.main.to_html(false))]
		for i in 3 + 2 * (1 - t):
			q.append(P(box(150, 3, 6), team.glow.to_html(false), Vector3.ZERO, Vector3(0, i * TAU / (6 if t else 5), 0)))
		return q, bright, Vector3(0, 15, 0))

static func _throne(f: Figure, u: Unit) -> void:
	var t := u.team
	var team: Dictionary = Data.TEAMS[t]
	var s0: String = team.stone.to_html(false)
	var s1: String = team.stone2.to_html(false)
	var main: String = team.main.to_html(false)
	var au: String = team.gold.to_html(false)
	var skin := "fbf8f2" if t == 0 else "4f9f88"
	part(f.body, "throne%d" % t, func(): return [P(box(290, 18, 290), s1, Vector3(0, 9, 0)), P(box(240, 18, 240), s0, Vector3(0, 27, 0)), P(box(196, 18, 196), s1, Vector3(0, 45, 0)), P(box(200, 4, 60), main, Vector3(2, 55, 0)), P(box(30, 250, 150), s0, Vector3(-62, 178, 0)), P(box(8, 200, 112), main, Vector3(-45, 184, 0)), P(box(36, 18, 166), au, Vector3(-62, 306, 0)), P(box(108, 54, 22), s0, Vector3(0, 96, -62)), P(box(108, 54, 22), s0, Vector3(0, 96, 62)), P(box(94, 34, 100), s1, Vector3(0, 88, 0)), P(cyl(34, 46, 88, 8), "f6efdc", Vector3(-10, 152, 0)), L(Vector3(-6, 116, -26), Vector3(54, 112, -26), 23, 18, "e6dfd2"), L(Vector3(-6, 116, 26), Vector3(54, 112, 26), 23, 18, "e6dfd2"), L(Vector3(54, 112, -26), Vector3(56, 58, -26), 17, 14, "e6dfd2"), L(Vector3(54, 112, 26), Vector3(56, 58, 26), 17, 14, "e6dfd2"), L(Vector3(-10, 190, -42), Vector3(44, 138, -60), 16, 11, skin), L(Vector3(-10, 190, 42), Vector3(44, 138, 60), 16, 11, skin), P(ball(25, 8, 5), skin, Vector3(-8, 232, 0)), P(ring(24, 4, 10) if t == 0 else cyl(14, 25, 70, 8), au if t == 0 else "fbf6e8", Vector3(-8, 248 if t == 0 else 280, 0))])
	f.orb = part(f.body, "flames%d" % t, func(): return [P(ball(18, 6, 3), team.glow.to_html(false), Vector3(120, 96, -118), Vector3.ZERO, Vector3(1, 1.6, 1)), P(ball(18, 6, 3), team.glow.to_html(false), Vector3(120, 96, 118), Vector3.ZERO, Vector3(1, 1.6, 1))], bright)
	part(f, "braziers%d" % t, func(): return [P(cyl(24, 16, 80, 6), s0, Vector3(120, 40, -118)), P(cyl(24, 16, 80, 6), s0, Vector3(120, 40, 118))])

static func rubble(u: Unit) -> Node3D:
	var n := Node3D.new()
	var own := file_for(u.sub + "_ruin", u.team)
	if own:  # a shrine leaves its own broken floor
		var left := _sculpted(own, 1.0, null, Color.WHITE, true)
		left.scale = Vector3.ONE * 100 * left.get_child(0).get_meta("tall", 1.0)
		n.add_child(left)
		return n
	var file := file_for("rubble", u.team) if u.dmg > 0 else ""
	if file:
		var heap := _sculpted(file, 1.0)
		heap.scale = Vector3.ONE * u.r * 2.1 * heap.get_child(0).get_meta("tall", 1.0)
		n.add_child(heap)
		return n
	part(n, "rubble%d%s" % [u.team, u.sub], func():
		var r := RandomNumberGenerator.new()
		r.seed = 9
		var q := []
		for i in 18:
			var a := r.randf() * TAU
			var d := u.r * r.randf_range(0.1, 1.2)
			var s := r.randf_range(12, 34)
			q.append(P(box(s * 1.5, s, s * 1.2), Data.TEAMS[u.team]["stone" if i % 2 else "stone2"].to_html(false), Vector3(cos(a) * d, s * 0.3, sin(a) * d), Vector3(r.randf(), r.randf() * 6, r.randf())))
		return q)
	return n

static func trap() -> Node3D:
	var n := Node3D.new()
	part(n, "trap", func():
		var q := [P(ring(42, 4, 14), "8b959b", Vector3(0, 4, 0)), P(cyl(14, 15, 5, 8), "4a5054", Vector3(0, 3, 0))]
		for i in 12:
			var a := i / 12.0 * TAU
			q.append(P(cyl(0, 5, 17, 4), "e6ecef", Vector3(cos(a) * 39, 11, sin(a) * 39)))
		return q, steel)
	return n

static func shot(p: Dictionary) -> Node3D:
	var n := Node3D.new()
	var look: String = p.look
	if look == "bolt":  # what a tower throws: a ball of fire, white or blue, the bull's breath or the scarab's sun
		if p.src.sub == "guardian" and p.team == 0:
			part(n, "shot_breath", func(): return [P(ball(18, 10, 6), "fff3b0", Vector3(20, 0, 0)), P(ball(23, 10, 6), "ffb52e", Vector3(3, 0, 0)), P(ball(21, 9, 5), "ff7a1f", Vector3(-17, 5, 3), Vector3.ZERO, Vector3(1.2, 1, 1)), P(ball(13, 8, 4), "ff5a14", Vector3(-38, 12, 7)), P(ball(12, 8, 4), "ff5a14", Vector3(-34, -11, -10)), P(ball(8, 7, 4), "e23c10", Vector3(-54, 2, 4))], bright)
		elif p.src.sub == "guardian":
			part(n, "shot_sun", func(): return [P(ball(27, 12, 8), "49b4ff"), P(ball(20, 10, 6), "eafcff", Vector3(10, 7, 0)), P(ring(33, 4.5, 18), "ffd257", Vector3.ZERO, Vector3(PI / 2, 0, 0)), P(ring(33, 4.5, 18), "ffd257", Vector3.ZERO, Vector3(0, 0, PI / 2))], bright)
		else:
			part(n, "shot_bolt%d" % p.team, func(): return [P(ball(9.5, 8, 5), Beams.CORE[p.team].to_html(false), Vector3.ZERO, Vector3.ZERO, Vector3(1.3, 1, 1))], bright)
		return n
	if look in ["reed", "deadshot"]:  # a Turkish flight arrow: short, light, fletched red and white. The dead men's are white, and red from an enemy's
		part(n, "shot_" + look, func(): return [L(Vector3(-26, 0, 0), Vector3(20, 0, 0), 1.4, 1.2, "a87b45"), L(Vector3(18, 0, 0), Vector3(36, 0, 0), 4.4, 0.1, "dfe8ee" if look == "reed" else "ffffff"), P(box(13, 7.5, 0.8), "d23a36" if look == "reed" else "ffffff", Vector3(-20, 0, 0)), P(box(13, 0.8, 7.5), "fff6e6", Vector3(-20, 0, 0))], plain if look == "reed" else bright)
		return n
	if look == "arrow":
		part(n, "shot_arrow", func(): return [L(Vector3(-24, 0, 0), Vector3(20, 0, 0), 1.3, 1.3, "8a5a30"), L(Vector3(18, 0, 0), Vector3(34, 0, 0), 4.6, 0.1, "ffd257"), P(box(15, 7.5, 0.8), "e23b3b", Vector3(-20, 0, 0)), P(box(15, 0.8, 7.5), "fff6e6", Vector3(-20, 0, 0))])
		return n
	if look == "scatter":  # a handful of lead
		part(n, "shot_scatter", func(): return range(8).map(func(i): return P(ball(3.4, 5, 3), "3a3430", Vector3(-9 * (i % 3), 15 * sin(i * 2.4) * sqrt(i / 8.0), 17 * cos(i * 2.4) * sqrt(i / 8.0)))))
		return n
	if look in ["roots", "gust", "ember", "vine", "boulder", "skirl"]:  # drawn by Growths, Winds, Flames, Thickets, Tremors and Pibroch
		return n
	if look == "hand":
		n = Pibroch.sword()
		dye(n, p.team)
		return n
	var foe := Sides.foe(p.get("team", 0))
	var dye := func(c: String) -> String: return Sides.of(p.team, Color(c)).to_html(false)
	if look == "rot":
		part(n, "shot_rot%s" % foe, func(): return [P(ball(12, 7, 4), dye.call("7a3a8c")), P(ball(7, 6, 3), dye.call("c45ae0"), Vector3(7, 6, 5)), P(ball(6, 6, 3), dye.call("7df0b0"), Vector3(3, 3, -9)), P(ball(6, 6, 3), dye.call("d98bf0"), Vector3(-6, 8, -2)), P(ball(5, 6, 3), dye.call("a4f5c8"), Vector3(-4, -3, 10))], bright)
		return n
	if look in ["lead", "stray", "pair", "blessed"]:  # Corvino's: plain lead, and light round it once it has glanced off somebody. Powder draws the trails
		var c: String = dye.call("fff3d6")
		if look == "pair":
			part(n, "shot_pair" + c, func(): return [P(ball(8, 7, 4), c, Vector3(0, 0, 13)), P(ball(8, 7, 4), c, Vector3(0, 0, -13))], bright)
		else:
			part(n, "shot_%s%s" % [look, c], func(): return [P(ball({ lead = 5.0, stray = 6.0, blessed = 15.0 }[look], 8, 5), c)], bright)
		return n
	if look == "flame":
		part(n, "shot_flame", func(): return [P(ball(8, 7, 4), "ff7a1f", Vector3(-3, 0, 0), Vector3.ZERO, Vector3(1.7, 1, 1)), P(ball(6.2, 7, 4), "ffc53a", Vector3(3, 1.5, 0), Vector3.ZERO, Vector3(1.3, 1, 1.15)), P(ball(4.2, 6, 3), "fff3b0", Vector3(8, 2.5, 0))], bright)
		return n
	if look in ["slug", "pellet"]:  # Kalthoff's and his turrets': small, hot from the barrel, one right behind the other
		var c: String = dye.call("ffe9b0")
		part(n, "shot_%s%s" % [look, c], func(): return [P(ball(5.6 if look == "slug" else 4.4, 8, 5), c, Vector3.ZERO, Vector3.ZERO, Vector3(1.5, 1, 1))], bright)
		return n
	var col: String = { ball = "4a3c2c", head = "fff6d8", cannonball = "2b2a2a", pierce = "fff2bd", wound = "ffb0a0", pact = "f6f8ff", spore = "b6ffd6", silver = "e8eefc", penance = "ece2ff", tithe = "e2efff" }[look]
	if look in ["head", "pierce", "wound", "pact", "spore", "penance", "tithe"]:
		col = dye.call(col)
	var size: float = { ball = 5.0, head = 8.5, cannonball = 11.0, pierce = 9.0, wound = 9.0, pact = 18.0, spore = 8.0, silver = 5.0, penance = 9.5, tithe = 8.0 }[look]
	part(n, "shot_%s%s" % [look, col], func(): return [P(ball(size, 6, 3), col)], plain if look == "cannonball" else bright)
	return n
