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
var sun := DirectionalLight3D.new()
var look_at_point := Vector2.ONE * GameMap.SIZE / 2
var zoom := 1.0
var shake := 0.0
var clock := 0.0
var blend := 0.0                ## how far between the last two ticks we are
var sight: SubViewport
var sight_pen: Node2D
var figures := {}               ## unit id -> Figure
var last_hit := {}              ## unit id -> when it last attacked
var shots := {}
var traps := {}
var wards: Array[Dictionary] = []
var falling: Array[Dictionary] = []
var tree_mat := ShaderMaterial.new()
var map_mat := ShaderMaterial.new()
var lane_tex: ImageTexture
var map_tex: ImageTexture        ## the minimap's picture

func _init() -> void:
	GameMap.build()

func _ready() -> void:
	_make_sight()
	Figures.setup(sight.get_texture())
	_light()
	_ground()
	_walls()
	_plants()
	_shops()
	cam.fov = FOV
	cam.near = 80
	cam.far = 7000
	add_child(cam)
	add_child(ink)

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
	sight_pen.draw.connect(func():
		var k := 208 / GameMap.SIZE
		if me == null:
			sight_pen.draw_rect(Rect2(0, 0, 208, 208), Color.WHITE)
			return
		for u in g.units:
			var r := Game.sight(u) if u.team == me.team else 260.0 if u.revealed > 0 and u.kind == "hero" else 0.0
			if r > 0 and not u.dead:
				sight_pen.draw_texture_rect(tex, Rect2((u.pos - Vector2.ONE * r) * k, Vector2.ONE * 2 * r * k), false))

# ---------------------------------------------------------------- scenery

func _ground() -> void:
	var n := GameMap.CELLS
	var im := Image.create(n, n, false, Image.FORMAT_RGB8)
	var shade := PackedFloat32Array()
	shade.resize(n * n)
	for tr in GameMap.trees + GameMap.forest:
		for j in range(maxi(0, int(tr.y / 50) - 2), mini(n, int(tr.y / 50) + 3)):
			for i in range(maxi(0, int(tr.x / 50) - 2), mini(n, int(tr.x / 50) + 3)):
				shade[j * n + i] = maxf(shade[j * n + i], 1 - Vector2(i * 50 + 25 - tr.x, j * 50 + 25 - tr.y).length() / 130)
	var open: Array = []
	for c in GameMap.camps:
		open.append(Vector3(c.x, c.y, 210))
	for c in GameMap.SHOPS:
		open.append(Vector3(c.x, c.y, 300))
	var worn := PackedFloat32Array()
	worn.resize(n * n)
	for o in open:
		for j in range(int((o.y - 450) / 50), int((o.y + 450) / 50)):
			for i in range(int((o.x - 450) / 50), int((o.x + 450) / 50)):
				worn[j * n + i] = clampf(1.5 - Vector2(i * 50 + 25 - o.x, j * 50 + 25 - o.y).length() / o.z, 0, 1)
	for j in n:
		for i in n:
			im.set_pixel(i, j, Color(minf(1, GameMap.lane_dist[j * n + i] / 1200), worn[j * n + i], maxf(0, shade[j * n + i])))
	lane_tex = ImageTexture.create_from_image(im)
	for j in n:
		for i in n:
			var p := Vector2(i + 0.5, j + 0.5) * GameMap.CELL
			var c := Color("4c8a3c").lerp(Color("a08a38"), clampf(0.5 + (p.x - p.y) / 7000, 0, 1))
			var base := GameMap.in_base(p)
			if base >= 0:
				c = Color("c9bfae") if base == 0 else Color("cf9f55")
			if GameMap.is_outside(p):
				c = Color("1b3320")
			c = c.lerp(Color("23461f"), clampf(shade[j * n + i], 0, 1) * 0.75)
			if GameMap.lane_dist[j * n + i] < GameMap.LANE_HALF + 20:
				c = Color("e3c78c")
			if base < 0 and absf(p.distance_to(GameMap.CORNER[0 if p.y > p.x else 1]) - GameMap.BASE_R) < 45 and GameMap.lane_dist[j * n + i] > GameMap.LANE_HALF:
				c = Color("f4efe4")
			im.set_pixel(i, j, c)
	map_tex = ImageTexture.create_from_image(im)
	var f := FastNoiseLite.new()
	f.frequency = 0.02
	f.fractal_octaves = 3
	var nt := f.get_seamless_image(256, 256)
	nt.generate_mipmaps()
	map_mat.shader = preload("res://shaders/ground.gdshader")
	map_mat.set_shader_parameter("lane_map", lane_tex)
	map_mat.set_shader_parameter("noise", ImageTexture.create_from_image(nt))
	map_mat.set_shader_parameter("sight", sight.get_texture())
	var p := PlaneMesh.new()
	p.size = Vector2.ONE * (GameMap.SIZE + 5000)
	var m := MeshInstance3D.new()
	m.mesh = p
	m.material_override = map_mat
	m.position = Vector3(GameMap.SIZE / 2, 0, GameMap.SIZE / 2)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

## Many copies of one mesh, split into squares so that only the ones on screen are drawn.
func _scatter(mesh: Mesh, mat: Material, list: Array, shadow: bool) -> void:
	var by := {}
	for o in list:
		var c := Vector2i(floori(o.p.x / 1300), floori(o.p.y / 1300))
		if not by.has(c):
			by[c] = []
		by[c].append(o)
	for c in by:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = by[c].size()
		var i := 0
		for o in by[c]:
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, o.a) * Basis.from_scale(Vector3(o.s, o.s * o.get("t", 1.0), o.s)), Vector3(o.p.x, 0, o.p.y)))
			mm.set_instance_color(i, o.c)
			i += 1
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.material_override = mat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)

func _plants() -> void:
	tree_mat.shader = preload("res://shaders/tree.gdshader")
	tree_mat.set_shader_parameter("sight", sight.get_texture())
	var r := RandomNumberGenerator.new()
	r.seed = 99
	var green := [Color("4f9440"), Color("63a84a"), Color("3f7d3b"), Color("7cb34f")]
	var gold := [Color("d3a036"), Color("c97f3e"), Color("d8b552"), Color("9aa04a"), Color("b4683f")]
	var hue := func(p: Vector2) -> Color:
		var east := clampf(0.5 + (p.x - p.y) / 7000, 0.04, 0.9)
		return gold[r.randi() % 5] if r.randf() < east else green[r.randi() % 4]
	var F := Figures
	var tree := F.join([F.P(F.cyl(8, 14, 70, 5), "7a5433", Vector3(0, 35, 0)), F.P(F.ball(50, 6, 3), "ffffff", Vector3(0, 108, 0), Vector3(0.2, 0, 0.1), Vector3(1, 0.8, 1)), F.P(F.ball(36, 6, 3), "f2f7e6", Vector3(30, 88, 14), Vector3(0, 1, 0.2), Vector3(1, 0.8, 1)), F.P(F.ball(34, 6, 3), "e6eed8", Vector3(-28, 92, -16), Vector3(0.2, 2, 0), Vector3(1, 0.8, 1)), F.P(F.ball(30, 6, 3), "ffffff", Vector3(-2, 146, 4), Vector3(0, 0.5, 0.2), Vector3(1, 0.85, 1))], 0.32)
	var near := []
	for tr in GameMap.trees:
		var p := Vector2(tr.x, tr.y)
		near.append({ p = p, s = tr.z / 50, t = r.randf_range(0.95, 1.3), a = r.randf() * TAU, c = hue.call(p) })
	_scatter(tree, tree_mat, near, true)
	var far := []
	for tr in GameMap.forest:
		var p := Vector2(tr.x, tr.y)
		far.append({ p = p, s = tr.z / 46, t = r.randf_range(0.9, 1.35), a = r.randf() * TAU, c = hue.call(p) })
	_scatter(F.join([F.P(F.cyl(8, 14, 60, 4), "6b4a2c", Vector3(0, 30, 0)), F.P(F.ball(62, 6, 3), "ffffff", Vector3(0, 100, 0)), F.P(F.ball(36, 5, 3), "f2f7e6", Vector3(6, 146, 8))], 0.35), tree_mat, far, false)
	var blade := F.join([F.P(F.cyl(0, 3, 24, 3), "ffffff", Vector3(0, 11, 0)), F.P(F.cyl(0, 3, 18, 3), "ffffff", Vector3(6, 8, 3), Vector3(0, 0, -0.35)), F.P(F.cyl(0, 3, 18, 3), "ffffff", Vector3(-6, 8, 2), Vector3(0, 0, 0.35))], 0.5)
	var bloom := F.join([F.P(F.cyl(1, 1, 13, 3), "6f9a45", Vector3(0, 6, 0)), F.P(F.ball(5, 5, 2), "ffffff", Vector3(0, 14, 0), Vector3.ZERO, Vector3(1, 0.6, 1))], 0.1)
	var stone := F.join([F.P(F.ball(16, 5, 3), "ffffff", Vector3(0, 6, 0), Vector3(0.3, 0.2, 0), Vector3(1.2, 0.8, 1))], 0.4)
	var tufts := []
	var blooms := []
	var stones := []
	for i in 9000:
		var p := Vector2(r.randf_range(100, GameMap.SIZE - 100), r.randf_range(100, GameMap.SIZE - 100))
		var d := GameMap.road(p)
		if d < 190 or GameMap.in_base(p) >= 0 or (d > 480 and GameMap.is_outside(p)):
			continue
		var east := p.x - p.y > r.randf_range(-3000, 3000)
		if i % 9 == 0:
			blooms.append({ p = p, s = r.randf_range(0.9, 1.6), a = 0.0, c = [Color("fff2d0"), Color("f2c94c"), Color("e8786a"), Color("b9a4f0")][r.randi() % 4] })
		elif i % 31 == 0:
			stones.append({ p = p, s = r.randf_range(0.6, 1.8), a = r.randf() * TAU, c = Color("a9a79c") })
		else:
			tufts.append({ p = p, s = r.randf_range(0.9, 1.7), a = r.randf() * TAU, c = [Color("b89a48"), Color("a3893e")][i % 2] if east else [Color("6f9f48"), Color("8ab553")][i % 2] })
	for c in GameMap.camps:
		for i in 10:
			stones.append({ p = c + Vector2.from_angle(i * 0.628 + r.randf() * 0.3) * r.randf_range(180, 205), s = r.randf_range(0.9, 1.9), a = r.randf() * TAU, c = Color("a9a79c") })
	_scatter(blade, tree_mat, tufts, false)
	_scatter(bloom, tree_mat, blooms, false)
	_scatter(stone, tree_mat, stones, true)

func _walls() -> void:
	var F := Figures
	for team in 2:
		var T: Dictionary = Data.TEAMS[team]
		var c: Vector2 = GameMap.CORNER[team]
		var stone: String = T.stone.to_html(false)
		var dark: String = T.stone2.to_html(false)
		var top: String = "fbf8f2" if team == 0 else "f0c14b"
		var q := []
		var a0 := -PI / 2 if team == 0 else PI / 2
		var n := 44
		var seg := PI / 2 / n
		var long := GameMap.BASE_R * seg * 1.04
		for i in n:
			var a := a0 + (i + 0.5) * seg
			var p := Vector2.from_angle(a) * GameMap.BASE_R
			if GameMap.gate_at(team, c + p).x < GameMap.GATE_HALF:
				continue
			var turn := Vector3(0, -a, 0)
			q.append(F.P(F.box(70, 116, long), stone, Vector3(p.x, 58, p.y), turn))
			q.append(F.P(F.box(84, 18, long), dark, Vector3(p.x, 9, p.y), turn))
			q.append(F.P(F.box(82, 10, long), top, Vector3(p.x, 118, p.y), turn))
			if i % 2:
				q.append(F.P(F.box(80, 24, long * 0.5), stone, Vector3(p.x, 134, p.y), turn))
		for l in GameMap.LANES:
			for s in [-1, 1]:
				var p := Vector2.from_angle(GameMap.gates[team][l] + s * (GameMap.GATE_HALF + 45) / GameMap.BASE_R) * GameMap.BASE_R
				q.append(F.P(F.cyl(56, 66, 176, 8), stone, Vector3(p.x, 88, p.y)))
				q.append(F.P(F.cyl(74, 58, 22, 8), dark, Vector3(p.x, 184, p.y)))
				q.append(F.P(F.cyl(0, 74, 84, 8), T.main.to_html(false), Vector3(p.x, 236, p.y)) if team == 0 else F.P(F.cyl(6, 84, 58, 4), "f0c14b", Vector3(p.x, 222, p.y), Vector3(0, PI / 4, 0)))
			var arc := ArrayMesh.new()
			var v := PackedVector3Array()
			var uv := PackedVector2Array()
			for i in 13:
				var p := Vector2.from_angle(GameMap.gates[team][l] + (i / 6.0 - 1) * GameMap.GATE_HALF / GameMap.BASE_R) * GameMap.BASE_R
				v.append_array([Vector3(p.x, 0, p.y), Vector3(p.x, 150, p.y)])
				uv.append_array([Vector2(i / 12.0, 1), Vector2(i / 12.0, 0)])
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = v
			arr[Mesh.ARRAY_TEX_UV] = uv
			arc.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arr)
			var w := MeshInstance3D.new()
			w.mesh = arc
			w.material_override = ShaderMaterial.new()
			w.material_override.shader = preload("res://shaders/ward.gdshader")
			w.material_override.set_shader_parameter("tint", T.glow)
			w.position = Vector3(c.x, 0, c.y)
			add_child(w)
			wards.append({ node = w, team = team, lane = l })
		var h: Vector2 = GameMap.HOME[team] - c
		q.append(F.P(F.ring(230, 14, 28), stone, Vector3(h.x, 8, h.y)))
		q.append(F.P(F.ring(180, 5, 28), T.main.to_html(false), Vector3(h.x, 4, h.y)))
		var m := MeshInstance3D.new()
		m.mesh = F.join(q, 0.3)
		m.material_override = F.plain
		m.position = Vector3(c.x, 0, c.y)
		add_child(m)

func _shops() -> void:
	var F := Figures
	for i in 2:
		var q := [F.P(F.box(180, 46, 44), "8a5d30", Vector3(0, 23, 26)), F.P(F.box(190, 7, 52), "b98548", Vector3(0, 48, 26)), F.P(F.box(180, 120, 8), "6b4522", Vector3(0, 60, -50)), F.P(F.cyl(10, 14, 40, 6), "c98a4a", Vector3(0, 62, -14)), F.P(F.ball(11, 6, 4), "ecbf98", Vector3(0, 92, -14)), F.P(F.cyl(17, 18, 4, 8), "5b3a1e", Vector3(0, 101, -14)), F.P(F.box(30, 30, 30), "a8773e", Vector3(72, 15, 84), Vector3(0, 0.4, 0)), F.P(F.cyl(17, 15, 36, 8), "7d5228", Vector3(-78, 18, 82)), F.P(F.ball(10, 6, 3), "d5303c", Vector3(-56, 60, 24)), F.P(F.cyl(7, 9, 22, 6), "3f7be0", Vector3(-28, 62, 24)), F.P(F.box(56, 4, 9), "e6edf0", Vector3(34, 54, 28), Vector3(0, 0.4, 0))]
		for k in 7:
			q.append(F.P(F.box(28, 7, 128), "f6eeda" if k % 2 else "d99a2b", Vector3(-84 + k * 28, 140, 2), Vector3(0.24, 0, 0)))
		for s in [-1, 1]:
			q.append(F.P(F.box(9, 124, 9), "5b3a1e", Vector3(s * 88, 62, 48)))
		var m := MeshInstance3D.new()
		m.mesh = F.join(q, 0.3)
		m.material_override = F.plain
		m.position = Vector3(GameMap.SHOPS[i].x, 0, GameMap.SHOPS[i].y)
		m.scale = Vector3.ONE * 1.15
		add_child(m)

# ---------------------------------------------------------------- per match and per frame

func set_game(game: Game, hero: Unit) -> void:
	g = game
	me = hero
	for d in [figures, shots, traps]:
		for k in d:
			d[k].queue_free()
		d.clear()
	for f in falling:
		f.node.queue_free()
	falling.clear()
	last_hit.clear()

func at(u: Unit) -> Vector2:
	return u.prev.lerp(u.pos, blend)

func shown(u: Unit) -> bool:
	return me == null or g.sees(me.team, u)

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
	return Figures.HEIGHT[u.sub] * (1.2 if u.kind == "hero" else 1.12 if u.kind != "struct" else 1.0)

func _place_camera() -> void:
	var dist := VIEW_HEIGHT / zoom / 2 / tan(deg_to_rad(FOV / 2))
	var j := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake
	cam.position = Vector3(look_at_point.x + j.x, dist * sin(deg_to_rad(PITCH)) + j.y, look_at_point.y + dist * cos(deg_to_rad(PITCH)))
	cam.rotation_degrees = Vector3(-PITCH, 0, 0)
	sun.directional_shadow_max_distance = dist + 1100

func frame(dt: float) -> void:
	clock += dt
	shake = maxf(0, shake - dt * 30)
	_place_camera()
	if g.tick % 2 == 0:
		sight_pen.queue_redraw()
	tree_mat.set_shader_parameter("hero", Vector3(me.pos.x, 0, me.pos.y) if me and not me.dead else Vector3(-9999, 0, -9999))
	ink.begin()
	var live := {}
	for u in g.units:
		if u.dead:
			if u.kind == "struct":
				_struct_down(u, live)
			continue
		if not shown(u):
			continue
		live[u.id] = true
		var p := at(u)
		var f: Figure = figures.get(u.id)
		if f == null:
			f = Figures.make(u)
			f.rotation.y = -u.face
			add_child(f)
			figures[u.id] = f
		f.visible = in_view(p, 450 if u.kind == "struct" else 200)
		if u.kind == "struct":
			_struct(u, f, dt)
			continue
		if f.player:  # nobody sees the others move
			f.player.active = f.visible
		if not f.visible:
			f.position = Vector3(p.x, 0, p.y)
			continue
		f.pose(u, p, clock, dt, clock - last_hit.get(u.id, -9.0))
		if u.kind == "hero":
			_hero_marks(u, p)
	for id in figures.keys():
		if not live.has(id):
			figures[id].queue_free()
			figures.erase(id)
	for f in falling:
		f.t += dt / 1.5
		f.node.position.y = -f.t * f.t * f.h
		f.node.rotation.z = f.t * 0.22
		if f.t >= 1:
			f.node.queue_free()
	falling = falling.filter(func(f): return f.t < 1)
	for w in wards:
		w.node.visible = g.ward_up(w.team, w.lane)
	_zones()
	_shots()

func _struct_down(u: Unit, live: Dictionary) -> void:
	live[u.id] = true
	var f: Node3D = figures.get(u.id)
	if f is Figure:
		falling.append({ node = f, t = 0.0, h = f.height })
		f = null
	if f == null:
		f = Figures.rubble(u)
		f.position = Vector3(u.pos.x, 0, u.pos.y)
		add_child(f)
		figures[u.id] = f

func _struct(u: Unit, f: Figure, dt: float) -> void:
	f.position = Vector3(u.pos.x, 0, u.pos.y)
	if f.visible:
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
			ink.dashes(u.pos, u.attack_range + me.r, 8, Color("ff5a45"), 0.95 if d < u.attack_range + u.r else 0.45, clock * 0.01)

func _hero_marks(u: Unit, p: Vector2) -> void:
	var foe := me != null and u.team != me.team
	ink.ring(p, u.r * 1.5, 6, Color("9df07f") if u == me else Color("ff5a45") if foe else Color("8fd0ff"), 0.95)
	if u.rally > 0:
		var k := fmod(clock * 2.3, 1.0)
		ink.ring(p, 58 + k * 26, 6, Color("ffd54a"), 0.9 - k * 0.8, 6)
		ink.disc(p, 54, Color("ffd54a"), 0.2)
	if u.revealed > 0 and foe:
		ink.dashes(p, 68, 7, Color("ffd54a"), 1, clock * 0.1)
	if u.immune > 0:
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
		ink.arc(p, 95, Data.HEROES.augustine.abilities.Q.w, u.spin.dir + turn - tail, maxf(tail, 0.05), Color("fff0b0"), 0.75, 76)
	if u.cast and u.cast.lock and shown(u.cast.lock):
		var tg := at(u.cast.lock)
		var q: float = 1 - u.cast.t / u.cast.dur
		var c := Color("ff5a45") if foe else Color("9dffc0")
		ink.line(p, tg, 6 + q * 10, c, 0.35 + q * 0.4, 60)
		ink.ring(tg, 120 - q * 60, 7, c, 1, 5)
		for i in 4:
			var d := Vector2.from_angle(i * TAU / 4 + q * 2)
			ink.line(tg + d * (130 - q * 60), tg + d * (85 - q * 50), 7, Color.WHITE, 1, 6)

func _zones() -> void:
	var keep := {}
	for z in g.zones:
		if z.look == "snare":
			if me and z.team != me.team and z.arm <= 0:
				continue  # hidden from the enemy once it is set
			keep[z.id] = true
			_trap(z.id, z.pos, 1.0)
		else:
			var c := Color("ff3a20")
			ink.disc(z.pos, z.r, c, 0.25)
			ink.disc(z.pos, z.r * (1 - z.t / z.dur), Color("ff5a30"), 0.45, 4)
			ink.ring(z.pos, z.r, 8, Color("ff7a55"), 1, 5)
	for h in g.heroes:
		if not h.dead and h.root > 0 and shown(h):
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
			p.h0 = (190.0 if p.look == "bolt" else 58.0) if p.has("homing") else 80.0
			p.d0 = maxf(1, p.pos.distance_to(p.homing.pos)) if p.has("homing") else 1.0
			add_child(p.node)
		keep[p.node] = true
		shots[p.node] = p.node
		var q: Vector2 = p.pos  # shots are drawn ahead from where they were
		if p.has("vel"):
			q = p.pos - p.vel * Game.STEP * (1 - blend)
		elif p.has("sp"):
			q = p.pos - Vector2.from_angle(p.a) * p.sp * Game.STEP * (1 - blend)
		var h: float = p.h0
		if p.has("homing"):
			var f := clampf(q.distance_to(p.homing.pos) / p.d0, 0, 1)
			h = lerpf(90.0 if p.homing.kind == "struct" else 50.0, h, f)
			if p.look == "cannonball":
				h += sin(f * PI) * 90
		p.node.position = Vector3(q.x, h, q.y)
		var back := -Vector2.from_angle(p.a)
		match p.look:
			"arrow":
				p.node.rotation = Vector3(0, -p.a, -0.05)
				_tail(q, back, 60, 4, Color("fff6dc"), 0.45, h)
			"flame":
				p.node.rotation = Vector3(clock * 9, -p.a, 0)
				_tail(q, back, 70, 22, Color("ff6a1a"), 0.5, h)
				_tail(q, back, 40, 11, Color("ffd34a"), 0.85, h)
			"ball": _tail(q, back, 40, 6, Color("fff0c8"), 0.7, h)
			"bolt": _tail(q, back, 90, 26, Data.TEAMS[p.team].glow, 0.55, h)
			"pierce":
				_tail(q, back, 190, 38, Color("ffd66e"), 0.45, h)
				_tail(q, back, 120, 15, Color("fff4cc"), 0.9, h)
			"wound":
				_tail(q, back, 150, 32, Color("e0282c"), 0.5, h)
				_tail(q, back, 90, 13, Color("ff9a86"), 0.9, h)
			"pact":
				_tail(q, back, 340, 64, Color("4dff9a"), 0.35, h)
				_tail(q, back, 210, 26, Color("c8ffda"), 0.8, h)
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
