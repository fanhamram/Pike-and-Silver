extends SceneTree
## Pictures of a sculpted hero's finishes side by side, up close and from the game camera.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/styles.gd -- out_folder

const NAMES := ["dota", "league"]

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 12:
		await process_frame
	for s in NAMES:
		m.look = s
		for i in 6:
			await process_frame
		root.get_texture().get_image().save_png("%s/start_%s.png" % [out, s])
		m.pick = "augustine"
		m.size = 1
		m.begin()
		for i in 30 * 9:
			m.g.step()
		m.g.events.clear()
		var at: Vector2 = GameMap.at(1, GameMap.lengths[1] * 0.47)
		m.me.pos = at
		m.me.prev = at
		m.me.face = 0.75
		m.world.look_at_point = at
		for l in m.hud.feed_box.get_children():
			l.free()
		for i in 20:
			await process_frame
		root.get_texture().get_image().save_png("%s/cam_%s.png" % [out, s])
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
	c.fov = 26
	c.far = 3000
	c.near = 10
	w.add_child(c)
	for m2 in Figures.sight_mats:
		m2.set_shader_parameter("sight", null)
	for s in NAMES:
		Figures.style = s
		Figures.cache.clear()
		var fs := []
		var clips := [["idle", 0.0, 0.0], ["idle", 0.0, 3.4], ["walk", 0.1, 0.9], ["attack", 0.0, 0.5], ["attack", 0.16, 0.9], ["ability_e", 0.12, 0.8], ["ability_r", 0.6, 0.3]]
		for i in clips.size():
			var u := Unit.new()
			u.sub = "augustine"
			u.kind = "hero"
			var f := Figures.make(u)
			f.position = Vector3(i * 260, 0, 0)
			f.rotation.y = -clips[i][2] - 0.9
			w.add_child(f)
			f.player.play(f._find(clips[i][0]))
			f.player.seek(clips[i][1], true)
			f.player.pause()
			fs.append(f)
		for shot in [["close", Vector3(130, 95, 0), Vector3(130, 190, 640), 26.0], ["poses", Vector3(910, 95, 0), Vector3(910, 420, 1500), 30.0], ["face", Vector3(10, 142, 0), Vector3(120, 165, 330), 24.0]]:
			c.position = shot[2]
			c.fov = shot[3]
			c.look_at(shot[1])
			for i in 3:
				await process_frame
			root.get_texture().get_image().save_png("%s/%s_%s.png" % [out, shot[0], s])
		for f in fs:
			f.queue_free()
		await process_frame
	quit()
