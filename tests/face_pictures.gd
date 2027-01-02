extends SceneTree
## Every hero's face as it is framed at the bottom of the screen, side by side, and then there in a match.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/face_pictures.gd -- out_folder [hero names...]

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var names := OS.get_cmdline_user_args().slice(1)
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	var all := Image.create_empty(384 * Data.HEROES.size(), 416, false, Image.FORMAT_RGBA8)
	for i in Data.HEROES.size():
		var im: Image = m.hud.faces[Data.HEROES.keys()[i]].get_image()
		im.clear_mipmaps()
		im.convert(Image.FORMAT_RGBA8)
		all.blit_rect(im, Rect2i(0, 0, 384, 416), Vector2i(384 * i, 0))
	all.save_png(out.path_join("faces.png"))
	for s in names:
		m.pick = s
		m.size = 1
		m.begin()
		for i in 6:
			await process_frame
		root.get_texture().get_image().save_png(out.path_join("face_%s.png" % s))
		m.to_start()
	quit()
