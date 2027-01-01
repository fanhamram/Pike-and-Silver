extends SceneTree
## Pictures of every ability's marker on the Pantheon's grass, the Balance's sand and the river, as their owner and as their enemy sees them:
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/marks_pictures.gd -- out_folder [grass sand river] [jacquesQ krattE ...]

func _init() -> void:
	var words := OS.get_cmdline_user_args()
	var out := words[0]
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved
	for i in 8: await process_frame
	var spots := { grass = GameMap.at(1, GameMap.lengths[1] * 0.36), sand = GameMap.at(1, GameMap.lengths[1] * 0.6), river = Scenery.river_at(-1275) }
	for hero in Data.HEROES:
		for place in spots:
			if not _wanted(words, spots.keys(), place):
				continue
			m.pick = hero
			m.size = 2
			m.begin()
			var g := m.g
			var me := m.me
			var foe: Unit = g.heroes[2]
			for h in g.heroes:
				h.bot = ""
				h.level = 8
				g.recalc(h)
				h.mana = h.max_mana
				_put(h, GameMap.HOME[h.team])
			var at: Vector2 = spots[place]
			_put(me, at)
			_put(foe, at + Vector2(520, -130))
			_put(g.heroes[1], at + Vector2(-330, 130))
			g.step()
			m.hud.visible = false
			for k in "QWER":
				var a: Dictionary = Data.HEROES[hero].abilities[k]
				if a.has("passive") or not _wanted(words, ["jacques", "augustine", "leshy", "kratt"], hero + k):
					continue
				var to := foe.pos if a.has("lock") or a.has("pick") else at + Vector2(0.97, -0.24) * minf(430, a.range)
				m.world.zoom = 0.62 if k == "R" else 1.0
				m.world.look_at_point = at + Vector2(0, 55)
				m.armed = ""
				me.cast = {}
				g.step()
				await _frame(m)
				for how in ["mine", "theirs"]:
					# Draw it by hand: the match stands still, so nothing else moves between the pictures.
					m.set_process(false)
					for i in 3:
						m.world.frame(0.016)
						if how == "theirs":
							me.cast = { key = k, lock = null, t = a.cast * 0.45, dur = a.cast, dir = (to - at).angle(), to = to }
						m._aim(me, k, to, how == "theirs")
						me.cast = {}
						m.world.ink.end()
						m.world.marks.end()
						await process_frame
					await _save("%s/%s%s_%s_%s.png" % [out, hero, k, place, how])
					m.set_process(true)
					if a.has("lock") or a.has("pick"):
						break
	quit()

func _wanted(words: PackedStringArray, group: Array, it: String) -> bool:
	var asked := Array(words.slice(1)).filter(func(w): return group.any(func(x): return w.begins_with(x)))
	return asked.is_empty() or it in asked

func _put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func _frame(_m: Main) -> void:
	for i in 3: await process_frame

func _save(path: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 2: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	RenderingServer.render_loop_enabled = false
