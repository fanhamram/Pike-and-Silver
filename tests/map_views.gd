extends SceneTree
## Pictures of the map from the game camera, with nobody's sight in the way:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility -s tests/map_views.gd -- out_folder [names]

func _init() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var only := OS.get_cmdline_user_args().slice(1)
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	RenderingServer.render_loop_enabled = false   # nothing is saved until the views begin
	for i in 6:
		await process_frame
	m.pick = "jacques"
	m.size = 1
	m.begin()
	m.g.events.clear()
	m.set_process(false)
	for c in m.find_children("*", "CanvasLayer", true, false) + m.find_children("*", "Control", true, false):
		c.visible = false
	var w := m.world
	w.me = null
	var S := GameMap.SIZE
	var L := GameMap.lengths
	var spots := {
		greek_lane = GameMap.at(1, L[1] * 0.33), desert_lane = GameMap.at(1, L[1] * 0.67), middle = GameMap.at(1, L[1] * 0.5), greek_jungle = GameMap.camps[1], desert_jungle = GameMap.mir(GameMap.camps[1]),
		glade = GameMap.GLADES[0][0], glade_desert = GameMap.mir(GameMap.GLADES[0][0]), trail_greek = Vector2(2900, 6300), trail_desert = GameMap.mir(Vector2(2900, 6300)), trail_outside = Vector2(560, 2900), trail_outside_desert = GameMap.mir(Vector2(560, 2900)),
		greek_gate = GameMap.CORNER[0] + Vector2.from_angle(GameMap.gates[0][1]) * GameMap.BASE_R, desert_gate = GameMap.CORNER[1] + Vector2.from_angle(GameMap.gates[1][1]) * GameMap.BASE_R, greek_edge = GameMap.at(0, L[0] * 0.3), desert_edge = GameMap.at(3, L[3] * 0.7), shop = GameMap.SHOPS[0], shop_desert = GameMap.SHOPS[1], ford = Scenery.river_at(-1275), river = Scenery.river_at(-2300), brush_greek = GameMap.brush_middle(4), brush_desert = GameMap.brush_middle(5), brush_river = GameMap.brush_middle(24), river_edge = Scenery.river_at(4353),  greek_base = GameMap.THRONE[0], desert_base = GameMap.THRONE[1] }
	RenderingServer.render_loop_enabled = true
	for n in spots:
		if not only.is_empty() and not n in only:
			continue
		w.look_at_point = spots[n].clamp(Vector2(200, 200), Vector2(S - 200, S - 50))
		for i in 3:
			w.frame(0.016)
			w.ink.end()
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [out, n])
	if only.is_empty() or "whole" in only:
		w.cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		w.cam.size = S + 900
		w.cam.far = 20000
		w.cam.position = Vector3(S / 2, 9000, S / 2)
		w.cam.rotation_degrees = Vector3(-90, 0, 0)
		w.sun.directional_shadow_max_distance = 16000
		for i in 3:
			await process_frame
		root.get_texture().get_image().save_png("%s/whole.png" % out)
	quit()
