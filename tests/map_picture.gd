extends SceneTree
## Draws the walkable map to a picture: godot --headless -s tests/map_picture.gd -- out.png
func _init() -> void:
	var g := Game.new([], 1)
	var n := GameMap.CELLS
	var im := Image.create(n, n, false, Image.FORMAT_RGB8)
	for j in n:
		for i in n:
			var p := Vector2((i + 0.5) * 50, (j + 0.5) * 50)
			var c := Color("5a8a45")
			if GameMap.road(p) < GameMap.LANE_HALF: c = Color("d8b878")
			elif GameMap.trail(p) < GameMap.TRAIL_HALF: c = Color("b09a58")
			if g.nav[0].is_point_solid(Vector2i(i, j)): c = Color("20401f")
			elif g.nav[1].is_point_solid(Vector2i(i, j)): c = Color("4060ff")
			im.set_pixel(i, j, c)
	for c in GameMap.camps: im.fill_rect(Rect2i(Vector2i(c / 50) - Vector2i.ONE * 2, Vector2i(4, 4)), Color.LIME)
	for c in GameMap.SHOPS: im.fill_rect(Rect2i(Vector2i(c / 50) - Vector2i.ONE * 2, Vector2i(4, 4)), Color.YELLOW)
	for u in g.units: im.fill_rect(Rect2i(Vector2i(u.pos / 50) - Vector2i.ONE, Vector2i(3, 3)), Color.RED if u.team == 0 else Color.CYAN)
	im.resize(832, 832, Image.INTERPOLATE_NEAREST)
	im.save_png(OS.get_cmdline_user_args()[0])
	quit()
