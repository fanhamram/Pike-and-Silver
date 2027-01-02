extends SceneTree
## The wardrobe, with a hero in each of the outfits named, and what they look like in a match.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/wardrobe_pictures.gd -- out_folder hero_outfit...

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	for i in 4:
		await process_frame
	for a in OS.get_cmdline_user_args().slice(1):
		var hero := a.get_slice("_", 0)
		m.pick = hero
		Skins.wear(hero, a.get_slice("_", 1))
		m.hud.wardrobe()
		for i in 60:
			await process_frame
		root.get_texture().get_image().save_png(out.path_join("wardrobe_%s.png" % a))
		m.hud.first_screen()
		for i in 40:
			await process_frame
		root.get_texture().get_image().save_png(out.path_join("first_%s.png" % a))
		m.size = 1
		m.begin()
		for i in 30:
			await process_frame
		root.get_texture().get_image().save_png(out.path_join("match_%s.png" % a))
		m.to_start()
	quit()
