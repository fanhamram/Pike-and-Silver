extends SceneTree
## Pictures of the two bases in a match, the player standing by. Each name is a place, the side (0 or 1) and what is going on there:
## circle0_rest, circle0_wave (troops stepping out), circle0_broken, and the same for throne, home, gate (gate0_broken: its guardian falls), back for the temple behind, wide for the whole base, terrace for its corner, and there shop, healer, door, behind (a hero behind the shop), and spawn as a player sees it on arriving. Add _night for the dark.
## home0_heal: a hurt hero in the spring. A god: throne0_awake, throne0_smite (as its blow lands). Add _1.5 to see that many seconds after the thing began, be it a wave, a blow or a fall.
## near0 and raid0: an enemy hero just outside the terrace, and on it with the spring burning them. With _play they are seen by that hero.
## Add _play to see it as a player of that side does, with everything that is drawn over it, and _point for the cursor on the shop.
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
		var plays: bool = "_play" in who
		if plays:
			m.enter([0, 1].map(func(t): return { id = "jacques", team = t, bot = "", skin = "", post = Game.posts(t, 1, 1)[0] }), 1 - b if place in ["near", "raid"] else b, 1)
		m.locked = plays
		m.hud.visible = plays
		var g: Game = m.g
		var lane: int = [2, 1][b]
		var s: Unit = g.structs[b][lane].circle
		var c: Vector2 = GameMap.CORNER[b]
		var gate := c + Vector2.from_angle(GameMap.gates[b][lane]) * GameMap.BASE_R
		var to: Vector2 = { circle = s.pos, throne = GameMap.THRONE[b], home = GameMap.HOME[b], gate = gate, back = c + (Vector2(-200, 330) if b == 0 else Vector2(200, -330)), wide = c.lerp(GameMap.THRONE[b], 1.15), terrace = c.lerp(GameMap.THRONE[b], 0.47) + Vector2(0, 40),
			shop = GameMap.MARKET[b], healer = GameMap.HEALER[b] + Vector2(0, 60), door = c.lerp(GameMap.THRONE[b], 0.62), spawn = GameMap.HOME[b] + Vector2(0, 55), behind = GameMap.MARKET[b] + Vector2(25, -150),
			near = c.lerp(GameMap.THRONE[b], 0.72), raid = c.lerp(GameMap.THRONE[b], 0.52) }[place]
		var zoom: float = { circle = 1.6, throne = 1.25, home = 1.25, gate = 1.0, back = 0.85, wide = 0.33, terrace = 0.85, shop = 1.7, healer = 1.7, door = 1.2, spawn = 1.0, behind = 1.4, near = 1.0, raid = 1.0 }[place]
		for h in g.heroes:
			h.bot = ""
			h.pos = Vector2(5200, 5200) if h != m.me else GameMap.HOME[b] + Vector2(40, 0) if place in ["terrace", "spawn", "shop", "healer", "door"] else to if place == "behind" else to + Vector2(150, 130) * (1.0 if place == "circle" else 1.5)
			h.prev = h.pos
		if place in ["near", "raid"]:
			for h in g.heroes:
				if h.team != b:
					h.pos = to
					h.prev = to
		if place == "throne" and b == 0:   # somebody for it to look at
			g.heroes.filter(func(h): return h.team == 1)[0].pos = to + Vector2(330, 60)
		if not plays:
			m.world.me = null   # everything is seen
		g.next_wave = 1e9
		if "_night" in who:
			g.t = 300.0
		var late := 0.0
		var struck := false
		for part in who.split("_").slice(2):
			if part.is_valid_float():
				late = float(part)
		if what == "heal":   # somebody stands in the spring, hurt
			for h in g.heroes:
				if h.team == b:
					h.pos = to + Vector2(-60, 20)
					h.prev = h.pos
					h.hp = h.max_hp * 0.2
		if what in ["awake", "smite", "broken"] and place == "throne":
			for l in 4:
				g.kill(g.structs[b][l].circle, null)
		RenderingServer.render_loop_enabled = false   # only for a while, and it needs --fixed-fps
		for i in (40 if what == "rest" else 150) if late == 0 else 160 + int(late * 60):
			if not plays:
				m.world.look_at_point = to
				m.world.zoom = zoom
			if what == "smite" or what == "awake":
				var due := what == "smite" and i >= (90 if late == 0 else 160) and not struck
				g.thrones[b].smite = 0.0 if due else 9.0
				struck = struck or g.zones.any(func(z): return z.look == "smite")
			if place == "raid":
				for h in g.heroes:
					h.hp = h.max_hp * 0.7
			if late > 0 and place == "throne":
				m.world.shake = 0.0
			if i == (20 if late == 0 else 160) and what == "wave":
				g.next_wave = g.t + (1.9 if late == 0 else 0.02)
			if i == (30 if late == 0 else 160) and what == "broken":
				g.kill(s if place == "circle" else g.structs[b][lane].guardian if place == "gate" else g.thrones[b], m.me)
			await process_frame
		if "_point" in who:
			Input.warp_mouse(m.world.on_screen(GameMap.MARKET[b], 90))
		RenderingServer.render_loop_enabled = true
		for i in 4:
			if not plays:
				m.world.look_at_point = to
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [args[0], who])
	quit()
