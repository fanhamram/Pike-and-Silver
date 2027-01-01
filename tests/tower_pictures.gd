extends SceneTree
## Pictures of the six sculpted towers and guardians, each from the front, the back and the side, at rest and attacking.
## With "game" as the last word, each of them shooting at Jacques in a match, at the game's camera and closer, instead.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/tower_pictures.gd -- out_folder [tower1_0 ...] [game]

const ALL := ["tower1_0", "tower2_0", "guardian_0", "tower1_1", "tower2_1", "guardian_1"]

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	if args[-1] == "game":
		_game(out, args.slice(1, -1))
		return
	var w := Node3D.new()
	root.add_child.call_deferred(w)
	await process_frame
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("55645a")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("b9cdf0")
	e.ambient_light_energy = 0.95
	e.adjustment_enabled = true
	e.adjustment_saturation = 0.88
	var we := WorldEnvironment.new()
	we.environment = e
	w.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -30, 0)
	sun.light_color = Color("ffe6bd")
	sun.shadow_enabled = true
	w.add_child(sun)
	var c := Camera3D.new()
	c.far = 5000
	c.near = 10
	w.add_child(c)
	Figures.setup(null)
	for who in (args.slice(1) if args.size() > 1 else Array(ALL)):
		var made := []
		var attack := "beam" if who.begins_with("tower2") else "attack"
		for v in [["idle", 0.3, 0.45, -1], ["aim", 0.24, -0.5, -1], [attack, 0.1, 1.2, 1], ["idle", 1.3, PI + 0.5, 1]]:  # clip, when, which way it faces, heat
			var u := Unit.new()
			u.sub = who.get_slice("_", 0)
			u.team = int(who.get_slice("_", 1))
			u.kind = "struct"
			u.dmg = 1
			var f := Figures.make(u)
			w.add_child(f)
			f.position = Vector3((made.size() - 1.5) * 300, 0, 0)
			f.rotation.y = v[2] - PI / 2
			if f.player:
				f.player.play(f._find(v[0]))
				f.player.seek(v[1], true)
				f.player.pause()
			for m in f.mats:
				m.set_shader_parameter("heat", maxf(v[3], 0.0))
			made.append(f)
		c.fov = 24
		c.position = Vector3(0, 560, 1750 if made[0].height < 400 else 1900)
		c.look_at(Vector3(0, made[0].height * 0.46, 0))
		if OS.get_environment("CLOSE"):  # the first two, filling the picture
			c.position = Vector3(-300, made[0].height * 0.95, 900)
			c.look_at(Vector3(-300, made[0].height * float(OS.get_environment("CLOSE")), 0))
			c.fov = 18
		for i in 4:
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [out, who])
		for f in made:
			f.queue_free()
	quit()

## Nobody else is about, and he cannot die.
func _game(out: String, who: Array) -> void:
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 8:
		await process_frame
	m.pick = "jacques"
	m.size = 1
	for side in 2:
		if side == 0:
			m.begin()
		else:  # the same, from the other side
			m._reset()
			m.g = Game.new([{ id = "jacques", team = 1, bot = "", post = Game.posts(1, 1)[0] }, { id = "augustine", team = 0, bot = "", post = Game.posts(0, 1)[0] }], 5)
			m.me = m.g.heroes[0]
			m.world.set_game(m.g, m.me)
		m.locked = false
		m.hud.visible = OS.get_environment("HUD") != ""
		for key in (who if who else Array(ALL)):
			var sub: String = key.get_slice("_", 0)
			if int(key.get_slice("_", 1)) == side:
				continue
			var tw: Unit = m.g.structs[1 - side][1][sub]
			var me: Unit = m.me
			for h in m.g.heroes:
				h.pos = tw.pos + Vector2(0, 2600) if h != me else tw.pos + Vector2.from_angle((tw.home - tw.pos).angle() + 0.5) * 430
				h.prev = h.pos
				h.max_hp = 90000
				h.hp = 90000
				h.bot = ""
			RenderingServer.render_loop_enabled = false
			for shot in [[26, 1.6], [34, 1.6], [90, 1.0], [60, 1.6]]:
				for i in shot[0]:
					m.world.look_at_point = tw.pos.lerp(me.pos, 0.35)
					m.world.zoom = shot[1]
					await process_frame
				RenderingServer.render_loop_enabled = true
				for i in 2:
					m.world.look_at_point = tw.pos.lerp(me.pos, 0.35)
					await process_frame
				root.get_texture().get_image().save_png("%s/game_%s_%d.png" % [out, key, [26, 34, 90, 60].find(shot[0])])
				RenderingServer.render_loop_enabled = false
			if not OS.get_environment("FALL"):  # and what is left of it
				continue
			m.g.kill(tw, me)
			for i in 200:
				m.world.look_at_point = tw.pos
				RenderingServer.render_loop_enabled = i > 196
				await process_frame
			root.get_texture().get_image().save_png("%s/game_%s_fallen.png" % [out, key])
	quit()
