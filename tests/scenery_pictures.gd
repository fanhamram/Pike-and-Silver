extends SceneTree
## A sheet of every piece of scenery: xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility -s tests/scenery_pictures.gd -- out.png [turn] [names]
func _init() -> void:
	var names := OS.get_cmdline_user_args().slice(1)
	var turn := 0.5
	if not names.is_empty() and names[0].is_valid_float():   # a number before the names turns them round
		turn = names[0].to_float()
		names = names.slice(1)
	if names.is_empty():
		for f in DirAccess.get_files_at("res://scenery"):
			if f.ends_with(".glb"):
				names.append(f.get_basename())
	var w := Node3D.new()
	root.add_child(w)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("7d8a70")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("b9cdf0")
	e.ambient_light_energy = 0.95
	e.adjustment_enabled = true   # as in the game
	e.adjustment_saturation = 0.88
	var we := WorldEnvironment.new()
	we.environment = e
	w.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-54, -48, 0)
	sun.light_color = Color("ffe6bd")
	w.add_child(sun)
	var c := Camera3D.new()
	w.add_child(c)
	var across := ceili(sqrt(names.size() * 1.7))
	var rows := ceili(names.size() / float(across))
	for i in names.size():
		var n: Node3D = load("res://scenery/%s.glb" % names[i]).instantiate()
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			if m.name == "Shadow":
				m.hide()
				continue
			var s := ShaderMaterial.new()
			s.shader = preload("res://shaders/scenery.gdshader")
			s.set_shader_parameter("albedo_tex", m.get_active_material(0).albedo_texture)
			s.set_shader_parameter("wind", 0.0)
			s.set_shader_parameter("tall", m.get_aabb().end.y)
			m.material_override = s
		w.add_child(n)
		n.position = Vector3((i % across - (across - 1) / 2.0) * 2.7, 0, (i / across - (rows - 1) / 2.0) * 3.4)
		n.rotation.y = turn
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = maxf(rows * 2.75, across * 2.7 * 9 / 16.0)
	c.position = Vector3(0, 21.3, 25)
	c.rotation_degrees = Vector3(-40, 0, 0)
	c.far = 90
	for i in 5:
		await process_frame
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	quit()
