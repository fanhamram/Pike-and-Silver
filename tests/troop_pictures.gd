extends SceneTree
## Pictures of the four sculpted troops: up close, and fighting in a lane at the game's camera.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/troop_pictures.gd -- out_folder

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 8:
		await process_frame
	m.pick = "jacques"
	m.size = 1
	m.begin()
	for i in 30 * int(OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "36"):  # long enough for the waves to meet
		m.g.step()
	m.g.events.clear()
	var p: Vector2 = GameMap.at(1, GameMap.lengths[1] * 0.5)
	m.me.pos = p + Vector2(-150, 260)
	m.me.prev = m.me.pos
	m.world.look_at_point = p
	m.locked = false
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved; needs --fixed-fps 60
	for k in 3:
		for i in 50:
			m.world.look_at_point = p
			await process_frame
		RenderingServer.render_loop_enabled = true
		for i in 3:
			await process_frame
		root.get_texture().get_image().save_png("%s/lane%d.png" % [out, k])
		RenderingServer.render_loop_enabled = false
	RenderingServer.render_loop_enabled = true
	m.to_start()
	m.queue_free()
	await process_frame
	var w := Node3D.new()
	root.add_child(w)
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
	c.far = 3000
	c.near = 10
	w.add_child(c)
	for mat in Figures.sight_mats:
		mat.set_shader_parameter("sight", null)
	var row := 0
	var last := []
	for who in [["pike", 0], ["shot", 0], ["pike", 1], ["shot", 1]]:
		for f in last:
			f.queue_free()
		last = []
		var clips := [["idle", 0.1, 0.5], ["idle", 0.1, 3.5], ["walk", 0.1, 0.9], ["aim", 0.18, 0.9], ["attack", 0.1, 0.9]]
		for i in clips.size():
			var u := Unit.new()
			u.sub = who[0]
			u.team = who[1]
			var f := Figures.make(u)
			f.position = Vector3(i * 120, 0, row * 1000)
			f.rotation.y = -clips[i][2] - 0.9
			w.add_child(f)
			last.append(f)
			f.player.play(f._find(clips[i][0]))
			f.player.seek(clips[i][1], true)
			f.player.pause()
		c.fov = 22
		c.position = Vector3(240, 190, row * 1000 + 800)
		c.look_at(Vector3(240, 52, row * 1000))
		for i in 3:
			await process_frame
		root.get_texture().get_image().save_png("%s/row%d.png" % [out, row])
		row += 1
	for f in last:
		f.queue_free()
	var i := 0
	for who in [["pike", 0, "idle", 0.1], ["shot", 0, "aim", 0.18], ["pike", 1, "aim", 0.18], ["shot", 1, "idle", 0.1]]:
		var u := Unit.new()
		u.sub = who[0]
		u.team = who[1]
		var f := Figures.make(u)
		f.position = Vector3(i * 118, 0, 0)
		f.rotation.y = -1.15 if who[2] == "idle" else -0.65
		w.add_child(f)
		f.player.play(f._find(who[2]))
		f.player.seek(who[3], true)
		f.player.pause()
		i += 1
	c.fov = 20
	c.position = Vector3(177, 130, 760)
	c.look_at(Vector3(177, 56, 0))
	for k in 3:
		await process_frame
	root.get_texture().get_image().save_png("%s/lineup.png" % out)
	quit()
