extends SceneTree
## Pictures of the two bases in a match, the player standing by. Each name is a place, the side (0 or 1) and what is going on there:
## circle0_rest, circle0_wave (troops stepping out), circle0_broken, and the same for throne, home, gate, and wide for the whole base. Add _night for the dark.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/base_pictures.gd -- out_folder [names]
const ALL := ["circle0_rest", "circle0_wave", "circle0_broken", "circle1_rest", "circle1_wave", "circle1_broken", "throne0_rest", "throne1_rest", "home0_rest", "home1_rest", "gate0_rest", "gate1_rest", "wide0_rest", "wide1_rest"]

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 8:
		await process_frame
	for who in (args.slice(1) if args.size() > 1 else Array(ALL)):
		var place: String = who.get_slice("_", 0)
		var b := int(place.right(1))
		place = place.left(-1)
		var what: String = who.get_slice("_", 1)
		m.pick = "jacques"
		m.size = 1
		if m.playing:
			m._reset()
		m.begin()
		m.locked = false
		m.hud.visible = false
		var g: Game = m.g
		var lane: int = [2, 1][b]
		var s: Unit = g.structs[b][lane].circle
		var c: Vector2 = GameMap.CORNER[b]
		var gate := c + Vector2.from_angle(GameMap.gates[b][lane]) * GameMap.BASE_R
		var to: Vector2 = { circle = s.pos, throne = GameMap.THRONE[b], home = GameMap.HOME[b], gate = gate, wide = c.lerp(GameMap.THRONE[b], 1.35) }[place]
		var zoom: float = { circle = 1.6, throne = 1.25, home = 1.25, gate = 1.0, wide = 0.42 }[place]
		for h in g.heroes:
			h.bot = ""
			h.pos = Vector2(5200, 5200) if h != m.me else to + Vector2(150, 130) * (1.0 if place == "circle" else 1.5)
			h.prev = h.pos
		m.world.me = null   # everything is seen
		g.next_wave = 1e9
		if "_night" in who:
			g.t = 300.0
		if what == "awake":
			for l in 4:
				g.kill(g.structs[b][l].circle, null)
		RenderingServer.render_loop_enabled = false   # only for a while, and it needs --fixed-fps
		for i in 40 if what == "rest" else 150:
			m.world.look_at_point = to
			m.world.zoom = zoom
			if i == 20 and what == "wave":
				g.next_wave = g.t + 1.9
			if i == 30 and what == "broken":
				g.kill(s if place == "circle" else g.thrones[b], m.me)
			await process_frame
		RenderingServer.render_loop_enabled = true
		for i in 4:
			m.world.look_at_point = to
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [args[0], who])
	quit()
