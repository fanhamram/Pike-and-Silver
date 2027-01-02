extends SceneTree
## The abilities' pictures in the bar during a match and on the hero screen, as a player sees them.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/ability_pictures.gd -- out_folder [heroes...]
## bars.png has a row for each hero: fresh at level 1, then in the middle of a fight (one key recharging, one without mana, a number on the passive), then all ready.

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var who: Array = OS.get_cmdline_user_args().slice(1)
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved; needs --fixed-fps 60
	if who.is_empty():
		who = Data.HEROES.keys()
	var rows := []
	for id in who:
		m.pick = id
		m.to_start()
		(await _shot()).save_png(out.path_join("screen_%s.png" % id))
		m.size = 2
		m.begin()
		var me := m.me
		for h in m.g.heroes:
			h.bot = ""
		var row := [await _bar(m)]
		me.level = 9
		me.know(4)
		m.g.recalc(me)
		me.mana = 1000
		me.cd.Q = 3.4
		me.cd_max.Q = 7.0
		me.loot = 12 if id == "kratt" else 0
		me.tally = 2
		row.append(await _bar(m))
		me.cd.Q = 0
		me.tally = 20
		me.loot = 0
		if id == "wolfe":
			m.g.use(me, "R", me.pos)
			for i in 45:
				m.g.step()
		row.append(await _bar(m))
		rows.append(row)
	var one: Vector2i = rows[0][0].get_size()
	var all := Image.create_empty(one.x * 3, one.y * rows.size(), false, rows[0][0].get_format())
	for y in rows.size():
		for x in 3:
			all.blit_rect(rows[y][x], Rect2i(Vector2i.ZERO, one), Vector2i(x * one.x, y * one.y))
	all.save_png(out.path_join("bars.png"))
	quit()

func _shot() -> Image:
	for i in 4:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	return root.get_texture().get_image()

func _bar(m: Main) -> Image:
	var pic := await _shot()
	var box: Control = m.hud.innate.box
	var at := box.get_global_rect().merge(m.hud.skills.B.b.get_global_rect()).grow(8)
	return pic.get_region(Rect2i(Vector2i(at.get_center()) - Vector2i(205, 48), Vector2i(410, 96)))
