class_name World
extends Node3D
## The 3D battlefield. Reads the match and never changes it.

## Camera modelled on Dota 2's defaults: 60 degrees down, about 2100 by 1190 units in view on a 16:9 screen.
const PITCH := 60.0
const FOV := 45.0
const VIEW_HEIGHT := 1190.0

var g: Game
var me: Unit
var cam := Camera3D.new()
var ink := Ink.new()
var marks := Marks.new()
var growths := Growths.new(self)  ## what Leshy's abilities look like
var winds := Winds.new(self)      ## and what Kratt's do
var flames := Flames.new(self)    ## and Condamne's fire
var risen := Risen.new(self)      ## and Osman's dead
var bulwark := Bulwark.new(self)  ## and Swan's shield and wagons
var hunt := Hunt.new(self)        ## and what Wolfe does in both his shapes
var tremors := Tremors.new(self)  ## and what the Golem does to the ground and to whoever he catches
var powder := Powder.new(self)    ## and Corvino's musket and smoke
var clockwork := Clockwork.new(self)  ## and Kalthoff's gun, turrets and keg
var thickets := Thickets.new(self)  ## and what the Green Man makes grow
var beams := Beams.new(self)      ## and the towers'
var wildfire := Wildfire.new(self)   ## brush on fire, and lightning
var brine := Brine.new(self)         ## the great serpent's water and venom
var wonders := Wonders.new(self)  ## what the map itself brings: the ship of Isis
var pyres := Pyres.new(self)      ## the signal fires
var altars := Altars.new(self)    ## the golden urn
var bases := Bases.new(self)      ## and the shrines'
var idols := Idols.new(self)      ## and the two gods on their thrones
var ramparts := Ramparts.new(self)  ## birds, fire bowls and flags on the walls
var terraces := Terraces.new(self)  ## where heroes arrive, heal and shop
var springs := Springs.new(self)  ## and the water where heroes come back
var impacts := Impacts.new(self)  ## what a blow does to whoever it hits
var edicts := Edicts.new(self)    ## and what Jacinto orders
var pibroch := Pibroch.new(self)  ## and MacCrimmon's music and the fairies
var sun := DirectionalLight3D.new()
var look_at_point := Vector2.ONE * GameMap.SIZE / 2
var zoom := 1.0
var shake := 0.0
var clock := 0.0
var arrived := {}  # when each hero last stepped out of the light at their throne
var pointed: Unit  # the unit under the cursor
var stall := Vector2.INF  # the shop under the cursor
var fading: Array[Figure] = []  # heroes who just died
var slipping: Array[Figure] = []  # enemies who have just gone unseen
var blend := 0.0                ## how far between the last two ticks we are
var sight: SubViewport
var sight_pen: Node2D
var figures := {}               ## unit id -> Figure
var last_hit := {}              ## unit id -> when it last attacked
var shots := {}
var traps := {}
var wards: Array[Dictionary] = []
var calls: Array[Dictionary] = []   ## calls for help on your side that are still to be seen
var falling: Array[Dictionary] = []
var sinking: Array[ShaderMaterial] = []   ## scenery that ducks when it would hide your hero
var menhirs: Array[ShaderMaterial] = []   ## the standing stones
var brushes: Array[ShaderMaterial] = []   ## the plants heroes hide in
var opened := PackedFloat32Array()        ## how far each strip of brush has opened up, counted from 1
var map_mat := ShaderMaterial.new()
var water_mat := ShaderMaterial.new()
var mote_mat := ShaderMaterial.new()
var showers := Showers.new()     ## storms
var critters := Critters.new(self)
var flutter := {}                ## where birds have just flown up, until the sound is made
var noise_tex: ImageTexture      ## what the wind and the clouds are read from
var lane_tex: ImageTexture
var map_tex: ImageTexture        ## the minimap's picture

func _init() -> void:
	GameMap.build()

func _ready() -> void:
	_make_sight()
	Figures.setup(sight.get_texture())
	_light()
	_ground()
	_river()
	_gates()
	_scenery()
	_motes()
	add_child(showers)
	cam.fov = FOV
	cam.near = 80
	cam.far = 7000
	add_child(cam)
	add_child(ink)
	add_child(marks)
	add_child(growths)
	add_child(wonders)
	add_child(pyres)
	add_child(altars)
	add_child(winds)
	add_child(flames)
	add_child(wildfire)
	add_child(brine)
	add_child(risen)
	add_child(bulwark)
	add_child(hunt)
	add_child(tremors)
	add_child(powder)
	add_child(clockwork)
	add_child(thickets)
	add_child(beams)
	add_child(bases)
	add_child(idols)
	add_child(springs)
	springs.build()
	add_child(ramparts)
	ramparts.build()
	add_child(terraces)
	terraces.build()
	pyres.build()
	altars.build()
	add_child(impacts)
	add_child(edicts)
	add_child(pibroch)

func _light() -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("1c3524")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("b9cdf0")
	e.ambient_light_energy = 0.95
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.adjustment_enabled = true
	e.adjustment_saturation = 0.88
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)
	sun.rotation_degrees = Vector3(-54, -48, 0)
	sun.light_color = Color("ffe6bd")
	sun.light_energy = 1.0
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_fade_start = 1.0
	sun.shadow_bias = 2.0
	sun.shadow_normal_bias = 2.0
	sun.shadow_opacity = 0.7
	add_child(sun)

# ---------------------------------------------------------------- what your team can see, as a small picture every material reads

func _make_sight() -> void:
	sight = SubViewport.new()
	sight.size = Vector2i(208, 208)
	sight.disable_3d = true
	sight.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.size = Vector2(208, 208)
	sight.add_child(back)
	sight_pen = Node2D.new()
	var add_mat := CanvasItemMaterial.new()
	add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	sight_pen.material = add_mat
	sight.add_child(sight_pen)
	add_child(sight)
	var grad := Gradient.new()
	grad.set_color(0, Color.WHITE)
	grad.add_point(0.84, Color.WHITE)
	grad.set_color(grad.get_point_count() - 1, Color(1, 1, 1, 0))
	var tex := GradientTexture2D.new()
	tex.gradient = grad
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1, 0.5)
	var glow := Gradient.new()   # lamplight has no edge
	glow.set_color(0, Color.WHITE)
	glow.add_point(0.45, Color(1, 1, 1, 0.45))
	glow.set_color(glow.get_point_count() - 1, Color(1, 1, 1, 0))
	var soft := tex.duplicate()
	soft.gradient = glow
	for p in GameMap.SHOPS:
		lanterns.append({ p = p, r = 560.0, k = 0.9 })
	for p in GameMap.HOME:
		lanterns.append({ p = p, r = 700.0, k = 0.7 })
	sight_pen.draw.connect(func():
		var k := 208 / GameMap.SIZE
		if me == null:
			sight_pen.draw_rect(Rect2(0, 0, 208, 208), Color.RED)
			_lanterns(soft, k)
			return
		for u in [me] if dim() else g.units:
			if u.dead or u.team != me.team and (u.revealed <= 0 or u.kind != "hero"):
				continue
			var v := g.view(u) if u.team == me.team else [u.pos, 260.0]
			sight_pen.draw_texture_rect(tex, Rect2((v[0] - Vector2.ONE * v[1]) * k, Vector2.ONE * 2 * v[1] * k), false, Color.RED)
		for z in [] if dim() else g.zones:
			if z.look == "beacon" and z.team == me.team:   # a signal fire sees for its whole side
				sight_pen.draw_texture_rect(tex, Rect2((z.pos - Vector2.ONE * Data.BEACON.sees) * k, Vector2.ONE * 2 * Data.BEACON.sees * k), false, Color.RED)
		_lanterns(soft, k))

## Firelight on the ground at night, in the green of the same picture: [how far it reaches, how bright] for whatever burns.
const FIRES := { tower1 = [520.0, 0.85], tower2 = [520.0, 0.85], guardian = [600.0, 0.9], circle = [420.0, 0.6], throne = [800.0, 0.9] }

## Places with a fire of their own: { p, r, k }. Add to it for a lamp that always stands.
var lanterns: Array[Dictionary] = []

func _lanterns(tex: Texture2D, k: float) -> void:
	if g == null or g.gloom <= 0:
		return
	var lamp := func(p: Vector2, r: float, a: float) -> void:
		sight_pen.draw_texture_rect(tex, Rect2((p - Vector2.ONE * r) * k, Vector2.ONE * 2 * r * k), false, Color(0, a, 0))
	for l in lanterns:
		lamp.call(l.p, l.r, l.k)
	for l in wonders.lamps() + brine.lamps() + pyres.lamps() + altars.lamps():
		lamp.callv(l)
	for u in g.units:
		if u.dead:
			continue
		if FIRES.has(u.sub):
			lamp.call(u.pos, FIRES[u.sub][0], FIRES[u.sub][1])
		elif u.kind == "hero" and shown(u) and u.hid < 1:
			lamp.call(u.pos, 330.0, 0.42)

# ---------------------------------------------------------------- scenery

func _ground() -> void:
	var n := GameMap.CELLS
	var im := Image.create(n, n, false, Image.FORMAT_RGBAH)   # fine steps, or the road edges turn into stairs
	var shade := PackedFloat32Array()
	shade.resize(n * n)
	for tr in GameMap.trees + GameMap.forest:
		for j in range(maxi(0, int(tr.y / 50) - 2), mini(n, int(tr.y / 50) + 3)):
			for i in range(maxi(0, int(tr.x / 50) - 2), mini(n, int(tr.x / 50) + 3)):
				shade[j * n + i] = maxf(shade[j * n + i], 1 - Vector2(i * 50 + 25 - tr.x, j * 50 + 25 - tr.y).length() / 130)
	for j in n:   # the earth is dark under brush too
		for i in n:
			var b := GameMap.brush_near(Vector2(i + 0.5, j + 0.5) * GameMap.CELL, 25) if GameMap.lane_dist[j * n + i] > 120 else -1
			if b >= 0:
				shade[j * n + i] = maxf(shade[j * n + i], 0.9)
	var open: Array = []
	for c in GameMap.camps:
		open.append(Vector3(c.x, c.y, 210))
	for c in GameMap.SHOPS:
		open.append(Vector3(c.x, c.y, 300))
	for c in GameMap.glades:
		open.append(Vector3(c.x, c.y, c.z * 0.62))
	var worn := PackedFloat32Array()
	worn.resize(n * n)
	for o in open:
		for j in range(int((o.y - 450) / 50), int((o.y + 450) / 50)):
			for i in range(int((o.x - 450) / 50), int((o.x + 450) / 50)):
				worn[j * n + i] = clampf(1.5 - Vector2(i * 50 + 25 - o.x, j * 50 + 25 - o.y).length() / o.z, 0, 1)
	var wet := PackedFloat32Array()   # how near a boulder in the river, for the foam round it
	wet.resize(n * n)
	wet.fill(1.0)
	for tr in GameMap.trees:
		if absf(Scenery.river(Vector2(tr.x, tr.y))) < Scenery.RIVER_HALF + 20:
			for j in range(maxi(0, int(tr.y / 50) - 6), mini(n, int(tr.y / 50) + 7)):
				for i in range(maxi(0, int(tr.x / 50) - 6), mini(n, int(tr.x / 50) + 7)):
					wet[j * n + i] = minf(wet[j * n + i], Vector2(i * 50 + 25 - tr.x, j * 50 + 25 - tr.y).length() / 300)
	for j in n:
		for i in n:
			im.set_pixel(i, j, Color(minf(1, minf(GameMap.lane_dist[j * n + i], GameMap.trail_dist[j * n + i] + GameMap.LANE_HALF - GameMap.TRAIL_HALF) / 1200),   # a trail is painted like a narrow road
				 worn[j * n + i], maxf(0, shade[j * n + i]), wet[j * n + i]))
	lane_tex = ImageTexture.create_from_image(im)
	im = Image.create(n, n, false, Image.FORMAT_RGB8)
	for j in n:
		for i in n:
			var p := Vector2(i + 0.5, j + 0.5) * GameMap.CELL
			var greek := Scenery.side(p) < 0
			var c := Color("6f8c44") if greek else Color("dcae68")
			var base := GameMap.in_base(p)
			if base >= 0:
				c = Color("c9bfae") if base == 0 else Color("cf9f55")
				if GameMap.at_home(base, p):   # the terrace stands out, with its low wall round it
					c = Color("e9dfc8") if base == 0 else Color("ecc98a")
				if absf(p.distance_to(GameMap.CORNER[base]) - GameMap.TERRACE) < 32 and absf(angle_difference((p - GameMap.CORNER[base]).angle(), (GameMap.THRONE[base] - GameMap.CORNER[base]).angle())) > deg_to_rad(GameMap.TERRACE_DOOR):
					c = Color("6f6250") if base == 0 else Color("7a5326")
				if p.distance_to(GameMap.HOME[base]) < Springs.WIDE:
					c = Color("4fb6b4")
			if GameMap.is_outside(p):
				c = Color("33482c") if greek else Color("a87a48")
			c = c.lerp(Color("34532c") if greek else Color("8a7a3e"), clampf(shade[j * n + i], 0, 1) * 0.75)
			if GameMap.lane_dist[j * n + i] < GameMap.LANE_HALF + 20:
				c = Color("e6d6b0") if greek else Color("a8703c")
			elif GameMap.trail_dist[j * n + i] < GameMap.TRAIL_HALF + 8 and base < 0:
				c = Color("bfb083") if greek else Color("b98450")
			if absf(Scenery.river(p)) < Scenery.RIVER_HALF:
				c = Color("63b5ae") if GameMap.lane_dist[j * n + i] < GameMap.LANE_HALF + 20 else Color("3a8a94")
			if base < 0 and absf(p.distance_to(GameMap.CORNER[0 if p.y > p.x else 1]) - GameMap.BASE_R) < 45 and GameMap.lane_dist[j * n + i] > GameMap.LANE_HALF:
				c = Color("f4efe4")
			if GameMap.brush_at(p) >= 0:
				c = Color("4f9a3a") if greek else Color("7fae45")
			im.set_pixel(i, j, c)
	map_tex = ImageTexture.create_from_image(im)
	map_mat.shader = preload("res://shaders/ground.gdshader")
	map_mat.set_shader_parameter("lane_map", lane_tex)
	noise_tex = noise_for_all()
	map_mat.set_shader_parameter("noise", noise_tex)
	map_mat.set_shader_parameter("sight", sight.get_texture())
	var tiles: Array[Image] = []   # in the order the shader numbers them
	for t in ["grass", "limestone", "path_greek", "paving_greek", "sand", "cracked", "path_desert", "paving_desert", "river_bed", "bands_greek", "bands_desert"]:
		tiles.append(load("res://scenery/ground_%s.webp" % t).get_image())
	var stack := Texture2DArray.new()
	stack.create_from_images(tiles)
	map_mat.set_shader_parameter("tiles", stack)
	for team in 2:
		var a := GameMap.gates[team]
		map_mat.set_shader_parameter("gates%d" % team, Vector4(a[0], a[1], a[2], a[3]))
	var p := PlaneMesh.new()
	p.size = Vector2.ONE * (GameMap.SIZE + 5000)
	var m := MeshInstance3D.new()
	m.mesh = p
	m.material_override = map_mat
	m.position = Vector3(GameMap.SIZE / 2, 0, GameMap.SIZE / 2)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

## The river's surface: a ribbon that follows its course from one edge of the ground to the other.
func _river() -> void:
	var v := PackedVector3Array()
	var from := -10200.0
	while from <= 10200.0:
		var c := Scenery.river_at(from)
		var across := (Scenery.river_at(from + 20) - Scenery.river_at(from - 20)).normalized().orthogonal() * (Scenery.RIVER_HALF + 90)
		v.append_array([Vector3(c.x - across.x, 0, c.y - across.y), Vector3(c.x + across.x, 0, c.y + across.y)])
		from += 120
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	var up := PackedVector3Array()
	up.resize(v.size())
	up.fill(Vector3.UP)
	arr[Mesh.ARRAY_NORMAL] = up
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arr)
	water_mat.shader = preload("res://shaders/water.gdshader")
	water_mat.set_shader_parameter("lane_map", lane_tex)
	water_mat.set_shader_parameter("noise", noise_tex)
	water_mat.set_shader_parameter("marks", load("res://scenery/ground_water.webp"))
	water_mat.set_shader_parameter("sight", sight.get_texture())
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = water_mat
	m.position.y = 11
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

## Many copies of one piece of scenery, split into squares so that only the ones on screen are drawn.
func _scatter(piece: String, list: Array) -> void:
	var inner: Node = load("res://scenery/%s.glb" % piece).instantiate()
	var from: MeshInstance3D
	var mesh: Mesh
	var plain: Mesh   # a simpler shape for the shadow, where the leaves would cost more than they show
	for m: MeshInstance3D in inner.find_children("*", "MeshInstance3D", true, false):
		if m.name == "Shadow":
			plain = m.mesh
		else:
			from = m
			mesh = m.mesh
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/scenery.gdshader")
	if piece.begins_with("brush"):
		mat.shader = preload("res://shaders/brush.gdshader")
		brushes.append(mat)
	elif piece.begins_with("menhir"):
		mat.shader = preload("res://shaders/menhir.gdshader")
		mat.set_shader_parameter("feel_tex", from.get_active_material(0).roughness_texture)
		menhirs.append(mat)
	mat.set_shader_parameter("albedo_tex", from.get_active_material(0).albedo_texture)
	mat.set_shader_parameter("sight", sight.get_texture())
	mat.set_shader_parameter("noise", noise_tex)
	mat.set_shader_parameter("tall", mesh.get_aabb().end.y * Scenery.PIECES[piece][0])
	var grade: Color = Scenery.GRADE.get(piece, Color.WHITE)
	mat.set_shader_parameter("grade", Vector3(grade.r, grade.g, grade.b))
	mat.set_shader_parameter("sinks", Scenery.PIECES[piece][1])
	mat.set_shader_parameter("wind", Scenery.PIECES[piece][2])
	if Scenery.PIECES[piece][1] > 0:
		sinking.append(mat)
	inner.free()
	var by := {}
	for o in list:
		var c := Vector3i(floori(o.p.x / 1300), floori(o.p.y / 1300), int(o.far))
		if not by.has(c):
			by[c] = []
		by[c].append(o)
	for c: Vector3i in by:
		var shadow: bool = c.z == 0 and not piece in ["tuft", "bloom", "lavender", "broom", "thyme", "reed", "papyrus", "lily", "brush_greek", "brush_desert"]
		if shadow and plain:
			_copies(plain, mat, by[c], GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
			shadow = false
		_copies(mesh, mat, by[c], GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)

func _copies(mesh: Mesh, mat: Material, list: Array, shadow: GeometryInstance3D.ShadowCastingSetting) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = list.size()
	for i in list.size():
		var o: Dictionary = list[i]
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, o.a) * Basis.from_scale(Vector3(o.s, o.s * o.t, o.s)), Vector3(o.p.x, 0, o.p.y)))
		mm.set_instance_color(i, o.c)
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.material_override = mat
	node.cast_shadow = shadow
	add_child(node)

func _scenery() -> void:
	var all := Scenery.plan()
	for piece in all:
		_scatter(piece, all[piece])
	critters.build(all)
	add_child(critters)

## Petals and dust on the wind. The shader moves them, so they cost one draw and no script.
func _motes() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = quad
	mm.instance_count = 110
	for i in 110:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), float(i % 2)))
	mote_mat.shader = preload("res://shaders/motes.gdshader")
	mote_mat.set_shader_parameter("noise", noise_tex)
	mote_mat.set_shader_parameter("sight", sight.get_texture())
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = mote_mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-3000, -10, -3000), Vector3(17000, 500, 17000))
	add_child(m)

## The light that bars each gate while its guardian stands: a curtain between the posts, and what it throws on the ground on both sides.
func _gates() -> void:
	for team in 2:
		for l in GameMap.LANES:
			var w := Node3D.new()
			w.position = Vector3(GameMap.CORNER[team].x, 0, GameMap.CORNER[team].y)
			add_child(w)
			var mats: Array[ShaderMaterial] = []
			for lying in 2:
				var v := PackedVector3Array()
				var uv := PackedVector2Array()
				for i in 13:
					var d := Vector2.from_angle(GameMap.gates[team][l] + (i / 6.0 - 1) * GameMap.GATE_HALF / GameMap.BASE_R)
					for side in 2:
						var p: Vector2 = d * (GameMap.BASE_R + (WARD_GLOW * (2 * side - 1) if lying else 0.0))
						v.append(Vector3(p.x, 2.5 if lying else WARD_TALL * side, p.y))
						uv.append(Vector2(i / 12.0, 1 - side))
				var arr := []
				arr.resize(Mesh.ARRAY_MAX)
				arr[Mesh.ARRAY_VERTEX] = v
				arr[Mesh.ARRAY_TEX_UV] = uv
				var m := MeshInstance3D.new()
				m.mesh = ArrayMesh.new()
				m.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arr)
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://shaders/ward.gdshader")
				var set_to := { glow = Bases.GLOW[team], core = Bases.CORE[team], noise = noise_tex, sight = sight.get_texture(), long = 2 * GameMap.GATE_HALF, tall = WARD_GLOW if lying else WARD_TALL, team = float(team), lying = float(lying) }
				for k in set_to:
					mat.set_shader_parameter(k, set_to[k])
				m.material_override = mat
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				w.add_child(m)
				mats.append(mat)
			wards.append({ node = w, mats = mats, team = team, lane = l, k = 1.0 })
const WARD_TALL := 190.0
const WARD_GLOW := 120.0

# ---------------------------------------------------------------- per match and per frame

## Soft noise that everything reads from: ground, water, wind and fire.
static func noise_for_all() -> ImageTexture:
	if clouds == null:
		var f := FastNoiseLite.new()
		f.frequency = 0.02
		f.fractal_octaves = 3
		var nt := f.get_seamless_image(256, 256)
		nt.generate_mipmaps()
		clouds = ImageTexture.create_from_image(nt)
	return clouds
static var clouds: ImageTexture

func set_game(game: Game, hero: Unit) -> void:
	g = game
	me = hero
	Sides.mine = hero.team if hero else -1
	Sides.who = hero.id if hero else -1
	for d in [figures, shots, traps]:
		for k in d:
			d[k].queue_free()
		d.clear()
	growths.clear()
	winds.clear()
	flames.clear()
	wildfire.clear()
	brine.clear()
	risen.clear()
	bulwark.clear()
	hunt.clear()
	tremors.clear()
	powder.clear()
	clockwork.clear()
	thickets.clear()
	beams.clear()
	springs.clear()
	bases.clear()
	idols.clear()
	impacts.clear()
	edicts.clear()
	pibroch.clear()
	wonders.clear()
	pyres.clear()
	altars.clear()
	for f in falling:
		f.node.queue_free()
	falling.clear()
	for f in fading:
		f.queue_free()
	for f in slipping:
		f.queue_free()
	fading.clear()
	slipping.clear()
	arrived.clear()
	last_hit.clear()
	for h in g.heroes:
		Figures.fetch(h.sub, h.skin)

func at(u: Unit) -> Vector2:
	return u.prev.lerp(u.pos, blend)

func shown(u: Unit) -> bool:
	return me == null or (g.sees(me.team, u) if u.kind == "struct" else g.makes_out(me, u))

## Whether the player sees only a small place round their hero: they are blinded, or in an enemy's smoke.
func dim() -> bool:
	return me != null and not me.dead and (me.blind_t > 0 or me.smoke_t > 0)

func ground_at(screen: Vector2) -> Vector2:
	var o := cam.project_ray_origin(screen)
	var d := cam.project_ray_normal(screen)
	var k := -o.y / d.y if d.y < -0.01 else 4000.0
	return Vector2(o.x + d.x * k, o.z + d.z * k)

func on_screen(p: Vector2, h := 0.0) -> Vector2:
	return cam.unproject_position(Vector3(p.x, h, p.y))

func in_view(p: Vector2, margin := 300.0) -> bool:
	var h := VIEW_HEIGHT / zoom
	var w := h * get_viewport().get_visible_rect().size.aspect() * 0.62
	return absf(p.x - look_at_point.x) < w + margin and p.y > look_at_point.y - h * 0.85 - margin and p.y < look_at_point.y + h * 0.6 + margin

func height_of(u: Unit) -> float:
	return Figures.height_of(u) * (1.2 if u.kind == "hero" else 1.12 if u.kind != "struct" else 1.0)

## The colour of this hour, for every shader that asks.
func _hour() -> void:
	var c := Showers.light(g, Hours.light(g.t))
	RenderingServer.global_shader_parameter_set("daylight", Vector3(c.r, c.g, c.b))
	RenderingServer.global_shader_parameter_set("lamps", g.gloom)
	sun.shadow_opacity = lerpf(lerpf(0.7, 0.45, g.gloom), 0.2, Weather.dull(g))   # the moon throws softer shadows, and clouds hardly any

func _place_camera() -> void:
	var dist := VIEW_HEIGHT / zoom / 2 / tan(deg_to_rad(FOV / 2))
	var j := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake
	j += impacts.push
	cam.position = Vector3(look_at_point.x + j.x, dist * sin(deg_to_rad(PITCH)), look_at_point.y + j.y + dist * cos(deg_to_rad(PITCH)))
	cam.rotation_degrees = Vector3(-PITCH, 0, 0)
	sun.directional_shadow_max_distance = dist + 1100

func frame(dt: float) -> void:
	clock += dt
	shake = maxf(0, shake - dt * 30)
	_hour()
	_place_camera()
	if g.tick % 2 == 0:
		sight_pen.queue_redraw()
	for m in sinking:
		m.set_shader_parameter("hero", Vector3(me.pos.x, 0, me.pos.y) if me and not me.dead else Vector3(-9999, 0, -9999))
	mote_mat.set_shader_parameter("centre", look_at_point)
	showers.frame(g, look_at_point, dt)
	critters.frame(dt)
	_brush(dt)
	ink.begin()
	marks.begin()
	var live := {}
	for u in g.units:
		if u.dead:
			if u.kind == "struct" and u.sub != "banner":
				_struct_down(u, live)
			elif u.waking and shown(u):
				_waking(u, live, dt)
			continue
		if not shown(u):
			if figures.has(u.id) and g.sees(me.team, u):  # only the player cannot see them, and not for long
				live[u.id] = true
				figures[u.id].visible = false
			continue
		live[u.id] = true
		var p := at(u)
		var f: Figure = figures.get(u.id)
		var turned: bool = f != null and u.kind == "hero" and f.sub != u.shape()
		if turned:  # into something else, where they stand
			f.queue_free()
		if f == null or turned:
			f = Figures.make(u)
			if u.maker:
				Figures.dye(f, u.team)
			f.rotation.y = -u.face
			add_child(f)
			figures[u.id] = f
			f.age = clock - arrived.get(u.id, -9.0)
			if turned:
				f.change()
		f.visible = in_view(p, 450 if u.kind == "struct" or u.sub == "serpent" else 200)
		if u.kind == "struct":
			_struct(u, f, dt)
			continue
		if f.player:  # nobody sees the others move
			f.player.active = f.visible
		if not f.visible:
			f.position = Vector3(p.x, 0, p.y)
			continue
		if u.sub == "serpent":
			f.coil(u, brine.acts.get(u.id, ["", 0.0]), clock, dt, g.gloom)
			continue
		impacts.sway(u.id, f)
		f.pose(u, p, clock, dt, clock - last_hit.get(u.id, -9.0))
		_ripples(u, p)
		if u.kind == "hero":
			f.glow(u, "me" if u == me else "foe" if me and u.team != me.team else "ally", u == pointed, dt, closest(u) if u.hid >= 1 else 0.0)
			_hero_marks(u, p)
	for id in figures.keys():
		if not live.has(id):
			if figures[id].mats and figures[id].visible and _fell(id):
				fading.append(figures[id])
			elif figures[id].mats and figures[id].visible and _slipped(id):
				slipping.append(figures[id])
			elif figures[id].sub == "serpent" and figures[id].visible and not g.units.any(func(u): return u.id == id):
				fading.append(figures[id])
			elif figures[id].sub in ["risen", "banner", "turret"] and figures[id].visible and not g.units.any(func(u): return u.id == id and not u.dead):
				risen.drop(figures[id])
			else:
				figures[id].queue_free()
			figures.erase(id)
	fading = fading.filter(func(f):
		if not f.fade(dt):
			return true
		f.queue_free()
		return false)
	slipping = slipping.filter(func(f):
		if not f.slip(dt):
			return true
		f.queue_free()
		return false)
	for f in falling:
		f.t += dt / 1.5
		f.node.position.y = -f.t * f.t * f.h
		f.node.rotation.z = f.t * 0.22
		if f.t >= 1:
			f.node.queue_free()
	falling = falling.filter(func(f): return f.t < 1)
	for w in wards:
		w.k = move_toward(w.k, 1.0 if g.ward_up(w.team, w.lane) else 0.0, dt / 0.9)
		w.node.visible = w.k > 0
		for m in w.mats:
			m.set_shader_parameter("fade", w.k)
	_zones()
	_shots()
	growths.frame(dt)
	winds.frame(dt)
	flames.frame(dt)
	wildfire.frame(dt)
	brine.frame(dt)
	risen.frame(dt)
	bulwark.frame(dt)
	hunt.frame(dt)
	tremors.frame(dt)
	powder.frame(dt)
	thickets.frame(dt)
	beams.frame(dt)
	bases.frame(dt)
	idols.frame(dt)
	springs.frame(dt)
	ramparts.frame(dt)
	terraces.frame(dt)
	impacts.frame(dt)
	edicts.frame(dt)
	pibroch.frame(dt)
	wonders.frame(dt)
	pyres.frame(dt)
	altars.frame(dt)

func arrive(id: int) -> void:
	arrived[id] = clock
	if figures.has(id):
		figures[id].age = 0.0

## Whether a figure is gone because its hero died, rather than slipped out of sight.
func _fell(id: int) -> bool:
	return g.units.any(func(u): return u.id == id and u.dead)

func _slipped(id: int) -> bool:
	return g.heroes.any(func(u): return u.id == id and u.hid >= 1)

## How near the closest enemy who could see through Kratt's veil is: 0 at the edge of the ring or beyond, 1 beside him.
func closest(u: Unit) -> float:
	var d: float = Data.KRATT.seen_from
	for o in g.near(u.pos, d):
		if o.team == 1 - u.team and not o.dead and o.kind in ["hero", "struct"] and (me == null or u.team != me.team or shown(o)):  # your own side learns nothing of someone lurking in the brush
			d = minf(d, o.pos.distance_to(u.pos))
	return clampf((Data.KRATT.seen_from - d) / (Data.KRATT.seen_from - 120.0), 0, 1)

## Someone who has fallen and is about to stand up again lies where they fell.
func _waking(u: Unit, live: Dictionary, dt: float) -> void:
	live[u.id] = true
	var f: Figure = figures.get(u.id)
	if f == null:
		f = Figures.make(u)
		f.rotation.y = -u.face
		f.pose(u, u.pos, clock, 0, 9.0)
		add_child(f)
		figures[u.id] = f
	f.visible = in_view(u.pos, 200)
	f.player.active = f.visible
	if f.visible:
		f.lie(u.waking.t - blend * Game.STEP)
		f.glow(u, "me" if u == me else "foe" if me and u.team != me.team else "ally", false, dt)

func _struct_down(u: Unit, live: Dictionary) -> void:
	live[u.id] = true
	var f: Node3D = figures.get(u.id)
	if u.sub == "throne" and f is Figure and f.player:  # a god comes apart where it sits
		idols.down(u, f)
		return
	if f is Figure:
		if u.sub == "circle":  # it lies flat already, so it breaks where it is
			bases.broke(u)
			f.queue_free()
		else:
			falling.append({ node = f, t = 0.0, h = f.height })
		f = null
	if f == null:
		f = Figures.rubble(u)
		f.position = Vector3(u.pos.x, 0, u.pos.y)
		f.rotation.y = -u.face if u.sub == "circle" else 0.0
		add_child(f)
		figures[u.id] = f

func _struct(u: Unit, f: Figure, dt: float) -> void:
	f.position = Vector3(u.pos.x, 0, u.pos.y)
	if u.sub == "banner":
		f.player.active = f.visible
		f.pose(u, u.pos, clock, dt, 9.0)
		f.scale = Vector3.ONE * (1.03 if u.hurt > 0 else 1.0)
		f.rotation.y = -PI / 2 - 0.2  # the flag flies across the view, whoever planted it
		return
	if u.sub == "circle" and f.player:
		bases.shrine(u, f, dt)
	elif u.sub == "throne" and f.player:
		idols.throne(u, f, dt)
	elif f.turret:
		f.player.active = f.visible
		if f.visible:
			f.guard(u, at(u.target) if u.target else u.pos, dt, clock - last_hit.get(u.id, -9.0))
	elif f.visible:
		if f.orb and u.sub != "guardian":
			f.orb.scale = Vector3.ONE * (1 + sin(clock * 5 + u.id) * 0.12 + u.wind * 2)
		if f.disk:
			f.disk.rotation.y = clock * 0.3
		if u.sub == "guardian":
			f.pose(u, u.pos, clock, dt, clock - last_hit.get(u.id, -9.0))
			f.scale = Vector3.ONE
	if me and u.attack_range > 0 and u.team != me.team and not me.dead:
		var d := me.pos.distance_to(u.pos)
		if d < u.attack_range + 420:
			marks.reach(u.pos, u.attack_range + me.r, Marks.THEIRS, 1.0 if d < u.attack_range + me.r else 0.5, 48, clock * 0.01)

## Rings on the water round the legs of whoever is wading, quicker while they walk.
func _ripples(u: Unit, p: Vector2) -> void:
	if absf(Scenery.river(p)) > Scenery.RIVER_HALF - 25 and not Springs.wet(p):
		return
	var walks := u.prev.distance_squared_to(u.pos) > 0.5
	var k := fmod(clock * (1.5 if walks else 0.6) + u.id * 0.37, 1.0)
	for i in 2 if walks else 1:
		ink.ring(p, u.r * (0.8 + 1.5 * k), 5 - 3 * k, Color("e8fbf6"), (0.6 if walks else 0.35) * (1 - k), 13)
		k = fmod(k + 0.5, 1.0)

## Brush opens up while someone you can see stands in it, and bends away from heroes pushing through. Nothing stirs for a hero you cannot see.
func _brush(dt: float) -> void:
	if opened.is_empty():
		opened.resize(40)
		opened.fill(0)
	var want := PackedFloat32Array()
	want.resize(40)
	want.fill(0)
	var who := PackedVector3Array()
	for h in g.heroes:
		if h.dead or not shown(h):
			continue
		var p := at(h)
		var n := GameMap.brush_at(p)
		if n >= 0:
			want[n + 1] = 1
		if who.size() < 8 and GameMap.brush_near(p, 90) >= 0:
			who.append(Vector3(p.x, p.y, 1))
	while who.size() < 8:
		who.append(Vector3.ZERO)
	for i in 40:
		opened[i] = move_toward(opened[i], want[i], dt * 5)
	for m in brushes:
		m.set_shader_parameter("open_up", opened)
		m.set_shader_parameter("walkers", who)

func _hero_marks(u: Unit, p: Vector2) -> void:
	var foe := me != null and u.team != me.team
	if u == me and (u.brush >= 0 or u.hid >= 1) and u.hidden[1 - u.team] and u.revealed <= 0:   # broken and pale: the enemy cannot see you
		marks.reach(p, u.r * 1.5 + 8, Color("d9fff0"), 1, 6, clock * 0.06, 6)
	elif foe and u.hid >= 1:
		marks.reach(p, u.r * 1.5 + 3, Marks.THEIRS, 0.5 * closest(u), 0, 0, 6)
	else:
		marks.reach(p, u.r * 1.5 + 3, Color("6fe04a") if u == me else Marks.THEIRS if foe else Marks.YOURS, 1, 0, 0, 6)
	if u.rally > 0:
		var k := fmod(clock * 2.3, 1.0)
		ink.ring(p, 58 + k * 26, 6, Sides.of(u.team, Color("ffd54a")), 0.9 - k * 0.8, 6)
		ink.disc(p, 54, Sides.mark(u.team, Color("ffd54a")), 0.2)
	if u.revealed > 0 and foe:
		marks.reach(p, 72, Color("ffc21a"), 1, 4, clock * 0.1, 7)
	if u.exposed_t > 0 and u.exposed_to == me and me:  # yours to shoot in the head
		marks.sight(p, 84, Color("ffd257"), clampf(u.exposed_t * 4, 0, 1), clock * 0.5)
	if u == me and Game.gift(u, "every") > 0:  # his count toward the next headshot, all gold when it is there
		var n := int(Game.gift(u, "every"))
		for i in u.tally:
			ink.arc(p, u.r * 1.5 + 11, u.r * 1.5 + 17, -PI / 2 + TAU * (i + 0.08) / n, TAU * 0.84 / n, Color("ffd257") if u.tally >= n else Color("fff0c8"), 0.95 if u.tally >= n else 0.6, 5)
	if u.crowd > 0:  # Augustine, set against each of those around him
		for o in g.heroes:
			if o.team != u.team and not o.dead and shown(o) and o.pos.distance_to(u.pos) < Game.gift(u, "near"):
				ink.arc(p, u.r * 1.5 + 14, u.r * 1.5 + 25, (at(o) - p).angle() - 0.3, 0.6, Sides.of(u.team, Winds.STEEL), 0.9, 6)
	if u.doomed:
		var k := fmod(clock * 1.6, 1.0)
		var soul := Sides.mark(u.team, Risen.SOUL)
		ink.disc(p, 66, soul, 0.35, 6)
		ink.ring(p, 40 + k * 50, 6, soul, 0.9 * (1 - k), 6)
		for i in 5:
			var q := fmod(clock * 0.8 + i / 5.0, 1.0)
			ink.disc(p + Vector2.from_angle(i * 2.4 + clock) * 34, 9 * (1 - q * 0.6), soul, 0.9 * (1 - q), 20 + q * height_of(u))
	elif u.immune > 0:
		ink.disc(p, 70, Color("fff6c8"), 0.45, 6)
	if u.stun > 0:
		for i in 4:
			ink.disc(p + Vector2.from_angle(clock * 5 + i * TAU / 4) * 26, 7, Color("ffe06a"), 1, 175)
	if u.recall > 0:
		for i in 3:
			var k := fmod(clock * 0.5 + i / 3.0, 1.0)
			ink.ring(p, 60, 6, Color("8fe0ff"), 1 - k, 4 + k * 150)
	if u.spin:
		var turn: float = (1 - u.spin.t / Data.SPIN_TIME) * TAU
		var tail := minf(turn, 2.4)
		ink.arc(p, 95, Data.HEROES.augustine.abilities.Q.w, u.spin.dir + turn - tail, maxf(tail, 0.05), Sides.of(u.team, Color("fff0b0")), 0.75, 76)
	if u.cast and u.cast.lock and Data.of(u).abilities[u.cast.key].has("pick"):
		if shown(u.cast.lock):  # spores gather round whoever gets the cloud
			var q: float = 1 - u.cast.t / u.cast.dur
			var r: float = Data.of(u).abilities[u.cast.key].w
			marks.area(at(u.cast.lock), r, Sides.area(u.team, u.id), 0.4 + q * 0.6, q, clock * 0.02)
	elif u.cast and u.cast.lock and shown(u.cast.lock):
		var tg := at(u.cast.lock)
		var q: float = 1 - u.cast.t / u.cast.dur
		var c := Sides.area(u.team, u.id)
		ink.line(p, tg, 6 + q * 10, c, 0.35 + q * 0.4, 60)
		marks.sight(tg, 150 - q * 70, c, 1, q * 2)

func _zones() -> void:
	var keep := {}
	for z in g.zones:
		if z.look == "snare":
			if me and z.team != me.team and z.arm <= 0:
				continue  # hidden from the enemy once it is set
			keep[z.id] = true
			_trap(z.id, z.pos, 1.0)
			if Sides.foe(z.team):
				marks.reach(z.pos, z.r, Marks.THEIRS, 0.8, 0, 0, 4)
		elif z.look == "smite" and not g.thrones[z.team].dead:
			marks.area(z.pos, z.r - 15, Sides.area(z.team, -1), 1, 1 - z.t / z.dur, clock * 0.02)
	for h in g.heroes:
		if not h.dead and h.root > 0 and h.root_look == "snare" and shown(h):
			keep[-h.id] = true
			_trap(-h.id, at(h), 0.8)
	for k in traps.keys():
		if not keep.has(k):
			traps[k].queue_free()
			traps.erase(k)

func _trap(key: int, p: Vector2, s: float) -> void:
	if not traps.has(key):
		traps[key] = Figures.trap()
		add_child(traps[key])
	traps[key].position = Vector3(p.x, 0 if s == 1 else 6, p.y)
	traps[key].scale = Vector3(s, 1 if s == 1 else 1.7, s)

func _shots() -> void:
	var keep := {}
	for p in g.projs:
		if not p.has("node"):
			p.node = Figures.shot(p)
			p.shown_at = p.pos
			p.h0 = (190.0 if p.look == "bolt" else Hunt.MUZZLE if p.look == "scatter" else 58.0) if p.has("homing") else 80.0
			p.off = Vector2.ZERO
			p.born = clock
			p.d0 = maxf(1, p.pos.distance_to(p.homing.pos)) if p.has("homing") else 1.0
			if p.look == "silver" and figures.get(p.src.id) is Figure:  # from the pistol that was fired
				var from: Vector3 = figures[p.src.id].muzzle(not p.src.left)
				p.h0 = from.y
				p.off = Vector2(from.x, from.z) - p.pos
			if p.look == "hand" and figures.get(p.src.id) is Figure:  # from where it hung in the air beside him
				var from: Vector3 = figures[p.src.id].palm()
				p.h0 = from.y
				p.off = Vector2(from.x, from.z) - p.pos
			add_child(p.node)
		keep[p.node] = true
		shots[p.node] = p.node
		if p.look == "bolt" and clock - p.born < 0.11:  # it leaves from the fire, the cobra's mouth or the hand, and goes along with the swing
			var by = figures.get(p.src.id)
			if by is Figure and by.turret and by.visible:
				p.h0 = by.turret.muzzle.y
				p.off = Vector2(by.turret.muzzle.x, by.turret.muzzle.z) - p.shown_at
		var q: Vector2 = p.pos  # shots are drawn ahead from where they were
		if p.has("vel"):
			q = p.pos - p.vel * Game.STEP * (1 - blend)
		elif p.has("sp"):
			q = p.pos - Vector2.from_angle(p.a) * p.sp * Game.STEP * (1 - blend)
		var h: float = p.h0
		if p.has("homing"):
			var f := clampf(q.distance_to(p.homing.pos) / p.d0, 0, 1)
			h = lerpf(90.0 if p.homing.kind == "struct" else 50.0, h, f)
			q += p.off * f
			if p.look == "cannonball":
				h += sin(f * PI) * 90
		p.node.position = Vector3(q.x, h, q.y)
		p.node.visible = me == null or not Game.dimmed(me, q, 30)
		if not p.node.visible:
			continue
		var back := -Vector2.from_angle(p.a)
		match p.look:
			"arrow":
				p.node.rotation = Vector3(0, -p.a, -0.05)
				_tail(q, back, 60, 4, Color("fff6dc"), 0.45, h)
			"reed":
				p.node.rotation = Vector3(0, -p.a, -0.03)
				_tail(q, back, 75, 4, Color("fff6dc"), 0.5, h)
			"flame":
				p.node.rotation = Vector3(clock * 9, -p.a, 0)
				_tail(q, back, 70, 22, Color("ff6a1a"), 0.5, h)
				_tail(q, back, 40, 11, Color("ffd34a"), 0.85, h)
			"ember":
				flames.brand(q, h, back, p.team)
			"spore":
				_tail(q, back, 70, 15, Sides.of(p.team, Color("7df0b0")), 0.5, h)
				_tail(q, back, 34, 7, Sides.of(p.team, Color("e2ffee")), 0.9, h)
			"rot":
				p.node.rotation = Vector3(clock * 7, -p.a, clock * 5)
				_tail(q, back, 170, 40, Sides.of(p.team, Color("9a3fc0")), 0.5, h)
				_tail(q, back, 95, 17, Sides.of(p.team, Color("7df0b0")), 0.75, h)
			"scatter":
				p.node.rotation = Vector3(clock * 9, -p.a, 0)
				for i in 3:
					_tail(q + back.orthogonal() * (i - 1) * 13, back, 62, 5, Sides.of(p.team, Color("ffe0a0")), 0.6, h + (i % 2) * 9)
			"lead", "stray", "pair", "blessed":
				p.node.rotation.y = -p.a
				powder.ball(p, q, h, back)
			"slug":
				p.node.rotation.y = -p.a
				_tail(q, back, 84, 9, Sides.of(p.team, Powder.FIRE), 0.55, h)
				_tail(q, back, 46, 5, Sides.of(p.team, Powder.CREAM), 0.9, h)
			"pellet":
				p.node.rotation.y = -p.a
				_tail(q, back, 62, 7, Sides.of(p.team, Powder.FIRE), 0.5, h)
				_tail(q, back, 34, 4, Sides.of(p.team, Powder.CREAM), 0.85, h)
			"ball": _tail(q, back, 40, 6, Color("fff0c8"), 0.7, h)
			"head":
				_tail(q, back, 150, 22, Sides.of(p.team, Color("ffb52e")), 0.5, h)
				_tail(q, back, 95, 10, Sides.of(p.team, Color("fff4cc")), 0.95, h)
			"bolt":
				var big := (1.6 if p.src.sub == "guardian" else 1.0) * clampf((clock - p.born) / 0.16, 0.1, 1)  # the tail grows as it flies
				p.node.rotation = Vector3(clock * 9, -p.a, 0) if p.src.sub != "guardian" or p.team == 0 else Vector3(0, -p.a, -clock * 11)  # the sun rolls
				_tail(q, back, 150 * big, 34 * big, Beams.HEM[p.team], 0.55, h)
				_tail(q, back, 105 * big, 21 * big, Beams.GLOW[p.team], 0.85, h)
				_tail(q, back, 48 * big, 10 * big, Beams.CORE[p.team], 0.95, h)
			"pierce":
				_tail(q, back, 190, 38, Sides.of(p.team, Color("ffd66e")), 0.45, h)
				_tail(q, back, 120, 15, Sides.of(p.team, Color("fff4cc")), 0.9, h)
			"wound":
				_tail(q, back, 150, 32, Sides.of(p.team, Color("e0282c")), 0.5, h)
				_tail(q, back, 90, 13, Sides.of(p.team, Color("ff9a86")), 0.9, h)
			"silver", "penance", "tithe":
				edicts.bullet(p, q, back, h)
			"boulder":
				tremors.roll(p, q)
			"hand":
				pibroch.hand(p, q, back, h)
			"skirl":
				pibroch.skirl(p, q, back, h)
			"pact":
				_tail(q, back, 340, 64, Sides.of(p.team, Color("9fb8e8")), 0.35, h)
				_tail(q, back, 210, 26, Sides.of(p.team, Color("f2f6ff")), 0.8, h)
	for n in shots.keys():
		if not keep.has(n):
			shots.erase(n)
			n.queue_free()

func _tail(q: Vector2, back: Vector2, l: float, w: float, c: Color, a: float, h: float) -> void:
	ink.line(q + back * l, q, 0, c, a, h, w)

## A burst of smoke, sparks or dust.
func puff(p: Vector2, h: float, dir: Variant, n: int, c: Color, speed: float, size: float, life: float, smoke := false) -> void:
	if not in_view(p, 200):
		return
	var e := CPUParticles3D.new()
	e.position = Vector3(p.x, h, p.y)
	e.one_shot = true
	e.explosiveness = 0.95
	e.amount = n
	e.lifetime = life
	e.direction = Vector3(cos(dir), 0.12, sin(dir)) if dir != null else Vector3.UP
	e.spread = 22.0 if dir != null else 85.0
	e.initial_velocity_min = speed * 0.3
	e.initial_velocity_max = speed * 1.2
	e.gravity = Vector3(0, 30, 0) if smoke else Vector3(0, -320, 0)
	e.damping_min = speed * 0.8 if smoke else 0.0
	e.damping_max = speed * 1.2 if smoke else 0.0
	e.scale_amount_min = size * 0.7
	e.scale_amount_max = size * 1.5
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.6 if smoke else 1.0))
	grow.add_point(Vector2(1, 1.0 if smoke else 0.0))
	e.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, Color(c, 0.75 if smoke else 1.0))
	fade.set_color(1, Color(c, 0.0))
	e.color_ramp = fade
	if not cache_ball:
		cache_ball = Figures.ball(1, 6, 3)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		cache_ball.material = m
	e.mesh = cache_ball
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(e)
	e.emitting = true
	e.finished.connect(e.queue_free)
var cache_ball: SphereMesh
