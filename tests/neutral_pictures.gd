extends SceneTree
## Pictures of the neutral camps beside every lane, with troops walking in on them and a fight going on.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/neutral_pictures.gd -- out_folder

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 8:
		await process_frame
	m.pick = "jacques"
	m.size = 1
	m.begin()
	m.locked = false
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved; needs --fixed-fps 60
	while m.g.camps[0].alive == 0 or m.g.t < 40:
		m.g.step()
	m.g.events.clear()
	m.me.max_hp = 9000
	for c in m.g.camps.size():
		var p: Vector2 = m.g.camps[c].pos
		m.me.hp = m.me.max_hp
		m.me.pos = p + Vector2(-240, 110)
		m.me.prev = m.me.pos
		for shot in [["stand", 6], ["fight", 75]]:
			for u in m.g.units:
				if shot[0] == "fight" and u.camp == c:
					m.g.damage(m.me, u, 20, "phys", { atk = true })  # so that they come after you
			for i in shot[1]:
				m.world.look_at_point = p + Vector2(-90, 50)
				await process_frame
			RenderingServer.render_loop_enabled = true
			for i in 3:
				await process_frame
			root.get_texture().get_image().save_png("%s/lane%d_%s_%s.png" % [out, GameMap.camp_lane(c), "near" if c < GameMap.CAMP_SPOTS.size() else "far", shot[0]])
			RenderingServer.render_loop_enabled = false
	quit()
