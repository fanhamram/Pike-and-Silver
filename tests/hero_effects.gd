extends SceneTree
## Pictures of each hero in every state their shader can show: at rest, pointed at, winding up, letting go, blessed, hit, dazed, half gone.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/hero_effects.gd -- out_folder [heroes]

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 8: await process_frame
	m.pick = "jacques"
	m.size = 1
	m.begin()
	for i in 60: m.g.step()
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
	sun.rotation_degrees = Vector3(-54, -48, 0)
	sun.light_color = Color("ffe6bd")
	sun.shadow_enabled = true
	w.add_child(sun)
	var c := Camera3D.new()
	c.far = 3000
	c.near = 10
	w.add_child(c)
	for mat in Figures.sight_mats: mat.set_shader_parameter("sight", null)
	for s in OS.get_cmdline_user_args().slice(1) if OS.get_cmdline_user_args().size() > 1 else Data.HEROES.keys():
		var fs := []
		var states := [{}, {rim=1}, {charge=0.6}, {power=1.0}, {blessed=1.0}, {hit=1.0}, {dazed=1.0}, {gone=0.45}]
		for i in states.size():
			var u := Unit.new()
			u.sub = s
			u.kind = "hero"
			var f := Figures.make(u)
			f.position = Vector3((i % 4) * 230, 0, 0) + (Vector3(0, 0, 330) if i > 3 else Vector3.ZERO)
			f.rotation.y = -0.9
			w.add_child(f)
			f.player.play(f._find("ability_e" if i == 2 or i == 3 else "idle"))
			f.player.seek(0.1, true)
			f.player.pause()
			for k in states[i]:
				if k == "rim":
					for mm in f.mats:
						mm.set_shader_parameter("rim", Figure.SIDES.foe)
						mm.next_pass.set_shader_parameter("line_colour", Color("ff3b28"))
						mm.next_pass.set_shader_parameter("width", 3.0)
				else:
					f._fx(k, states[i][k], 1.0, 1000.0)
			fs.append(f)
		c.fov = 28
		c.position = Vector3(345, 620, 1250)
		c.look_at(Vector3(345, 60, 150))
		for i in 4: await process_frame
		root.get_texture().get_image().save_png("%s/fx_%s.png" % [out, s])
		for f in fs: f.queue_free()
		await process_frame
	quit()
