extends SceneTree
## Films a hero in the real game, one picture a frame, so that the way they move can be judged. One act after another:
## xvfb-run -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/hero_film.gd -- out_folder kratt side idle walk attack Q W E R hurt stun die
## The third word is where it is seen from: side (close, from the front left), back (close, from behind), or game (the game's own camera, drawn nearer).
## Then, for example: ffmpeg -framerate 30 -i out_folder/%05d.jpg -pix_fmt yuv420p kratt.mp4

const EVERY := 2  # of the 60 frames a second, how many pass for each picture
var m: Main
var foe: Unit
var cam := Camera3D.new()
var from := "side"
var out := ""
var n := 0
var way := Vector2.RIGHT  # along the lane
var look := 0.0  # which way the camera takes to be their front
var f := 0
var spot := Vector2.ZERO
var caption := Label.new()

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	from = a[2]
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 12:
		await process_frame
	RenderingServer.render_loop_enabled = false
	m.pick = a[1]
	m.size = 1
	m.begin()
	while m.pick == "ruthven" and m.g.heroes[1].sub in ["golem", "greenman", "osman"]:  # too big. He fights so close that they would hide him
		m.begin()
	spot = GameMap.at(1, GameMap.lengths[1] * 0.44)
	m.hud.visible = false
	m.g.next_wave = 1e9
	foe = m.g.heroes[1]
	foe.bot = ""
	m.me.level = 8
	m.me.know(3)
	m.g.recalc(m.me)
	var l := CanvasLayer.new()
	l.add_child(caption)
	caption.position = Vector2(24, 16)
	caption.add_theme_font_size_override("font_size", 30)
	caption.add_theme_constant_override("outline_size", 8)
	root.add_child(l)
	cam.fov = 26
	cam.near = 20
	cam.far = 9000
	m.world.add_child(cam)
	cam.make_current()
	if from != "game":
		for x in m.world.find_children("*", "MultiMeshInstance3D", true, false):  # no tree in the way
			x.visible = x is Ink or x.get_parent() is Risen
	for act in a.slice(3):
		ready()
		for i in 20:
			await process_frame
		print(act, " from picture ", n + 1)
		caption.text = act if act.length() > 1 else Data.HEROES[m.me.sub].abilities[act].name
		await call("do_" + act if act.length() > 1 else "cast", act)
	quit()

func ready() -> void:
	var me := m.me
	me.dead = false
	for u in [me, foe]:
		u.hp = 1e5
		u.max_hp = 1e5
		u.stun = 0
		m.g.stop(u)
	for k in me.cd:
		me.cd[k] = 0
	me.mana = 1e4
	me.max_mana = 1e4
	me.veil = 0
	put(me, spot)
	put(foe, GameMap.HOME[1])
	way = (GameMap.at(1, GameMap.lengths[1] * 0.44 + 600) - spot).normalized()
	me.face = way.angle() + 0.5
	look = me.face
	m.world.look_at_point = spot

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p
	u.vel = Vector2.ZERO

func film(seconds: float) -> void:
	for i in int(seconds * 60):
		f += 1
		var p := m.world.at(m.me)
		var tall := maxf(1, Figures.HEIGHT[m.me.sub] / 152.0)  # all of them, from hat to boots
		var o := Vector3(560, 230, 430) if from == "side" else Vector3(-560, 420, 300)
		cam.position = Vector3(p.x, 130, p.y) + (o.rotated(Vector3.UP, -look) * 1.05 * tall if from != "game" else Vector3(0, sin(deg_to_rad(World.PITCH)), cos(deg_to_rad(World.PITCH))) * 950 * tall)
		cam.look_at(Vector3(p.x, 130, p.y))
		if f % EVERY == 0:
			RenderingServer.render_loop_enabled = true
			await RenderingServer.frame_post_draw
			n += 1
			root.get_texture().get_image().save_jpg("%s/%05d.jpg" % [out, n], 0.92)
			RenderingServer.render_loop_enabled = false
		await process_frame

func do_idle(_a) -> void:
	var p := (m.world.figures[m.me.id] as Figure).player
	await film(maxf(4.0, p.get_animation(p.current_animation).length))

func do_walk(_a) -> void:
	var along := way * 600
	look = along.angle()
	for p in [along, along + along.orthogonal() * 0.3, Vector2.ZERO]:
		m.g.move(m.me, spot + p)
		await film(1.5 if p else 1.7)
	m.g.stop(m.me)
	await film(0.4)

func do_attack(_a) -> void:
	put(foe, spot - way * (m.me.attack_range * 0.9))
	for i in 12:  # until they have been seen
		await process_frame
	m.g.attack(m.me, foe)
	await film(3.2)

## Nobody sees Ruthven's riposte unless somebody strikes him, nor his exchange unless he is hurt.
func ruthven(key: String) -> void:
	for u in [m.me, foe]:
		u.max_hp = 1000
		u.hp = 1000
	if key == "R":
		m.me.hp = 250
	look = (-way).angle() - 1.7   # from his side, so that neither his back nor the enemy's is all there is to see
	put(foe, spot - way * { Q = 380, W = 170, E = 320, R = 240 }[key])
	for i in 12:
		await process_frame
	if key == "W":
		foe.attack_range = 220
		m.g.attack(foe, m.me)
		await film(0.15)
	m.g.use(m.me, key, foe.pos)
	await film({ Q = 1.5, W = 2.0, E = 3.0, R = 2.4 }[key])

func cast(key: String) -> void:
	if m.me.sub == "ruthven":
		await ruthven(key)
		return
	var r: float = Data.HEROES[m.me.sub].abilities[key].range
	put(foe, spot - way * (minf(r, 460.0) * 0.75 if r else 240.0))
	for i in 12:
		await process_frame
	m.g.use(m.me, key, foe.pos)
	await film((3.4 if key == "R" else 1.7) if m.me.sub == "condamne" else 2.3 if m.me.sub == "osman" else 2.2 if m.me.sub == "swan" else 0.9 if key != "R" else 1.4)
	if key == "W" and m.me.veil > 0:
		m.g.move(m.me, spot + way * 500)
		await film(1.6)
	elif m.me.whirl:
		await film(1.9)
	elif m.me.grip:  # walks off with them, then throws them
		m.g.move(m.me, spot + way * 260)
		await film(1.3)
		m.g.use(m.me, key, m.me.pos - way * 480)
		await film(1.9)
	elif m.me.pound:
		await film(2.4)

func do_hurt(_a) -> void:
	for i in 3:
		m.g.damage(foe, m.me, 60, "phys")
		await film(0.6)

func do_stun(_a) -> void:
	m.me.stun = 1.6
	await film(2.0)

func do_die(_a) -> void:
	await film(0.3)
	m.me.hp = 1
	m.me.owed = 0
	m.g.damage(foe, m.me, 1e7, "true")
	m.me.respawn = 1e9
	await film(2.4)
