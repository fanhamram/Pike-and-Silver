extends SceneTree
## Two copies of the game play each other, and each saves what its player sees. Start both at once:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility -s tests/online_pictures.gd -- out_folder host
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility -s tests/online_pictures.gd -- out_folder guest

var m: Main
var out := ""
var who := ""

func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join("%s_%s.png" % [n, who]))
	RenderingServer.render_loop_enabled = false

func until(what: Callable, most := 60.0) -> void:
	var end := Time.get_ticks_msec() + most * 1000
	while Time.get_ticks_msec() < end:
		await process_frame
		if what.call():
			return
	print(who, ": waited too long")

func wait(s: float) -> void:
	await until(func(): return false, s) if s > 999 else create_timer(s).timeout

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	who = a[1]
	Engine.max_fps = 30
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	await until(func(): return m.is_inside_tree() and m.hud.from_above != null)
	for i in 4:
		await process_frame
	m.to_friends()
	await snap("door")
	await call(who)
	quit()

func host() -> void:
	m.net.host("Jason")
	await until(func(): return m.net.seats.size() == 2 and m.net.seats[1].hero == "kratt")
	m.net.choose("hero", "condamne")
	await wait(0.5)
	await snap("lobby")
	m.net.start()
	await wait(1.0)
	var at := GameMap.at(1, GameMap.lengths[1] * 0.5)
	for i in m.g.heroes.size():
		var h: Unit = m.g.heroes[i]
		h.level = 9
		h.know(3)
		m.g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
		if h.bot == "" or i % 3 == 0:
			h.pos = at + Vector2(-300 if h.team == 0 else 300, 0).rotated(-PI / 4) + Vector2.from_angle(i) * 120
			h.prev = h.pos
	m.g._spawn_wave(0, 1)
	m.g._spawn_wave(1, 1)
	for u in m.g.units:
		if u.kind == "troop":
			u.pos = at + Vector2(-200 if u.team == 0 else 200, u.off * 2).rotated(-PI / 4)
			u.prev = u.pos
	await wait(1.5)
	m.mouse = m.g.heroes[m.net.seats[1].index].pos
	m._fire("Q")
	await wait(0.7)
	await snap("fight")
	m.mouse = at
	m._fire("E")
	await wait(1.2)
	await snap("fight2")
	await until(func(): return m.net.seats.size() == 1, 20)

func guest() -> void:
	await wait(1.0)
	m.net.join("127.0.0.1", "Sam")
	await until(func(): return m.net.stage == "lobby")
	m.net.choose("hero", "kratt")
	await wait(1.0)
	await snap("lobby")
	await until(func(): return m.playing and m.g.t > 2.3)
	m.mouse = m.me.pos + Vector2(-200, 100)
	m._fire("Q")
	await wait(0.9)
	await snap("fight")
	m.mouse = m.me.pos
	m._fire("R")
	await wait(1.2)
	await snap("fight2")
	m.pause(true)
	await wait(0.3)
	await snap("menu")
	m.quit_match()
	await wait(0.5)
