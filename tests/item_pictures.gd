extends SceneTree
## The items in the shop, in the item bar and on the result screen, as a player sees them.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/item_pictures.gd -- out_folder

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	m.pick = "jacques"
	m.size = 6
	m.begin()
	m.me.offerings = 9000
	for id in ["dmg1", "ls1", "boot1", "crit"]:
		m.g.buy(m.me, id)
	await _shot(out, "bar")
	m.toggle_shop()
	await _shot(out, "shop")
	m.hud._look_at("over")
	await _shot(out, "shop_made_from")
	m.hud._look_at("boot1")
	await _shot(out, "shop_builds_into")
	m.hud.close()
	for h in m.g.heroes:  # everyone rich
		h.offerings = 30000 - 2000 * m.g.heroes.find(h)
		h.bonus_slots = Data.RULES.bonus_slots_max
		for id in Data.BUILD[h.sub]:
			m.g.buy(h, id)
	m.g.winner = m.me.team
	m.hud.finish()
	await _shot(out, "result")
	quit()

func _shot(out: String, what: String) -> void:
	for i in 5:
		await process_frame
	root.get_texture().get_image().save_png(out.path_join(what + ".png"))
