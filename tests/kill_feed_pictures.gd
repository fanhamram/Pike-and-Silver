extends SceneTree
## Pictures of the kill feed and of the top of the screen in a whole match of six a side:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --resolution 1600x900 -s tests/kill_feed_pictures.gd -- out_folder

var m: Main

func snap(path: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 3:
		m._process(Game.STEP + 0.0001)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	RenderingServer.render_loop_enabled = false
	print(path)

func _init() -> void:
	var out := OS.get_cmdline_user_args()[0]
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	root.disable_3d = true  # only the heroes' faces are needed for now
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	root.disable_3d = false
	RenderingServer.render_loop_enabled = false
	m.pick = "jacques"
	m.begin()
	m.set_process(false)
	m.told = m.TIPS.duplicate()
	var g := m.g
	for i in 30 * 100:
		g.step()
		g.events.clear()
	var me := m.me
	var mates := g.heroes.filter(func(h): return h.team == me.team and h != me)
	var foes := g.heroes.filter(func(h): return h.team != me.team)
	for h in g.heroes:
		h.dead = false
		h.hp = h.max_hp
	g.fought(mates[0], foes[0])
	g.fought(mates[1], foes[0])
	g.kill(foes[0], me)
	g.fought(foes[2], mates[2])
	g.kill(mates[2], foes[1])
	var tower: Unit = g.structs[1 - me.team][1].tower1
	g.kill(tower, mates[3])
	await snap(out.path_join("1_kills.png"))
	g.t += 1
	for l in m.hud.kills.get_children() if "kills" in m.hud else []:
		l.free()
	g.emit("serpent", { what = "falls", pos = Serpent.place(), id = -1, team = 1 - me.team, by = foes[3].id })
	g.emit("urn", { what = "home", pos = GameMap.altars[0], team = me.team, who = mates[1].id, n = 600, got = {} })
	g.emit("ship", { what = "taken", pos = GameMap.altars[0], team = me.team, gift = "might" })
	g.emit("storm", {})
	g.kill(mates[4], null)
	g.kill(me, foes[4])
	await snap(out.path_join("2_the_rest.png"))
	quit()
