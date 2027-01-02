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
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved; needs --fixed-fps 60
	for a in OS.get_cmdline_user_args().slice(1):
		var hero := a.get_slice("_", 0)
		m.pick = hero
		Skins.wear(hero, a.get_slice("_", 1))
		RenderingServer.render_loop_enabled = true  # its pictures are being taken
		m.hud.wardrobe()
		await frames(4 * Skins.of(hero).size() + 8)
		await shot(out.path_join("wardrobe_%s.png" % a), 30)
		m.hud.first_screen()
		await shot(out.path_join("first_%s.png" % a), 10)
		m.size = 1
		m.begin()
		await shot(out.path_join("match_%s.png" % a), 30)
		m.to_start()
	quit()

func frames(n: int) -> void:
	for i in n:
		await process_frame

func shot(path: String, wait: int) -> void:
	RenderingServer.render_loop_enabled = false
	await frames(wait)
	RenderingServer.render_loop_enabled = true
	await frames(4)
	root.get_texture().get_image().save_png(path)
