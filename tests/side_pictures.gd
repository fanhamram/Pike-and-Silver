extends SceneTree
## Every ability cast by a teammate (or by you, with the word own), on the left, and by an enemy, on the right, at four moments: winding up, just let go, and twice after that. One sheet for each hero.
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/side_pictures.gd -- out_folder [own] [grass sand] [kratt condamneR ...]

const MOMENTS := [-0.06, 0.14, 0.5, 1.3]   ## seconds after the ability goes off

func _init() -> void:
	var words := OS.get_cmdline_user_args()
	var asked := Array(words.slice(1)).filter(func(w): return not w in ["own", "grass", "sand"])
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved
	for i in 8: await process_frame
	m.pick = "augustine"
	m.size = 2
	m.begin()
	var at := GameMap.at(1, GameMap.lengths[1] * (0.6 if "sand" in words else 0.36)) + Vector2(0, 120)
	for hero in Data.HEROES.keys() + Data.FORMS.keys():
		var form: String = hero if Data.FORMS.has(hero) else ""
		var id: String = Data.FORMS[hero].who if form else hero
		var keys := Array("QWER".split("")).filter(func(k): return not Data.shaped(id, form).abilities[k].has("passive") and (asked.is_empty() or hero in asked or hero + k in asked))
		if keys.is_empty():
			continue
		var sheet := Image.create(800 * MOMENTS.size(), 450 * keys.size(), false, Image.FORMAT_RGB8)
		for row in keys.size():
			var k: String = keys[row]
			_stage(m, id, at, "own" in words)
			var g := m.g
			if form:
				for i in [1, 2]:
					g.change(g.heroes[i], form)
				for i in 60: await process_frame   # they can't turn back at once
			for i in 30: await process_frame   # the newcomers' light has gone
			var a: Dictionary = Data.shaped(id, form).abilities[k]
			for i in [1, 2]:
				var h: Unit = g.heroes[i]
				var to: Vector2 = h.pos if a.has("pick") else g.heroes[5 - i].pos
				if a.has("trade"):   # only for somebody worse off than the other, and from close by
					h.hp = h.max_hp * 0.3
					h.pos = to + (h.pos - to).limit_length(a.range - 60)
					h.prev = h.pos
				if not g.use(h, k, to):
					printerr("%s could not use %s" % [hero, k])
			var t := 0.0
			for col in MOMENTS.size():
				while t < a.cast + MOMENTS[col]:
					await process_frame
					t += 1 / 60.0
				RenderingServer.render_loop_enabled = true
				await RenderingServer.frame_post_draw
				RenderingServer.render_loop_enabled = false
				t += 1 / 60.0
				var im := root.get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				im.resize(800, 450, Image.INTERPOLATE_LANCZOS)
				sheet.blit_rect(im, Rect2i(0, 0, 800, 450), Vector2i(800 * col, 450 * row))
		sheet.save_png("%s/%s.png" % [words[0], hero])
	quit()

## You stand at the back. In front of you one of yours faces an enemy, and beside them an enemy faces one of yours.
func _stage(m: Main, hero: String, at: Vector2, own: bool) -> void:
	var list := []
	for who in [["augustine", 0], [hero, 0], [hero, 1], ["jacques", 0], ["jacques", 1]]:
		list.append({ id = who[0], team = who[1], bot = "", post = 1 })
	m.g = Game.new(list, 7)
	m.me = m.g.heroes[1 if own else 0]
	m.world.set_game(m.g, m.me)
	m.hud.play.visible = false
	m.locked = false
	m.world.zoom = 1.0
	m.world.look_at_point = at
	m.set_process_input(false)
	var spots := [Vector2(0, 420), Vector2(-720, 0), Vector2(720, 0), Vector2(330, 0), Vector2(-330, 0)]
	for i in spots.size():
		var h: Unit = m.g.heroes[i]
		h.level = 12
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 9000
		h.hp = 9000
		h.pos = at + spots[i]
		h.prev = h.pos
		h.face = 0.0 if i in [1, 3] else PI
