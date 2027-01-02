class_name Minimap
extends Control
## Hold to look somewhere, right-click to walk there.

signal looked(p: Vector2)
signal let_go
signal sent(p: Vector2)

var world: World
var way := -1  ## the lane to point out, or -1
var pic := TextureRect.new()
var marks := Control.new()

func _init() -> void:
	custom_minimum_size = Vector2(250, 250)
	clip_contents = true
	for c in [pic, marks]:
		c.set_anchors_preset(PRESET_FULL_RECT)
		c.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(c)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	marks.draw.connect(_marks)

func setup(w: World) -> void:
	world = w
	pic.texture = w.map_tex
	pic.material = ShaderMaterial.new()
	pic.material.shader = preload("res://shaders/minimap.gdshader")
	pic.material.set_shader_parameter("sight", w.sight.get_texture())

func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouse):
		return
	accept_event()
	var p: Vector2 = (e.position / size).clamp(Vector2.ZERO, Vector2.ONE) * GameMap.SIZE
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			sent.emit(p)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				looked.emit(p)
			else:
				let_go.emit()
	elif e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		looked.emit(p)

func _marks() -> void:
	if world == null or world.me == null:
		return
	var g := world.g
	var me := world.me
	var k := size.x / GameMap.SIZE
	var own := Color("6db8ff")
	var foe := Color("ff5a45")
	var dark := Color("0a120d")
	var dot := func(p: Vector2, r: float, c: Color) -> void:
		marks.draw_circle(p * k, r + 1.2, dark)
		marks.draw_circle(p * k, r, c)
	var square := func(p: Vector2, r: float, c: Color) -> void:
		marks.draw_rect(Rect2(p * k - Vector2.ONE * (r + 1.2), Vector2.ONE * 2 * (r + 1.2)), dark)
		marks.draw_rect(Rect2(p * k - Vector2.ONE * r, Vector2.ONE * 2 * r), c)
	if way >= 0:
		var road := PackedVector2Array()
		for i in range(0, GameMap.lanes[way].size(), 4):
			road.append(GameMap.lanes[way][i] * k)
		marks.draw_polyline(road, dark, 6, true)
		marks.draw_polyline(road, Look.GOLD, 3.5, true)
	for s in GameMap.SHOPS:
		square.call(s, 3.5, Look.GOLD)
	for c in g.camps:
		var left: float = c.at - g.t
		if c.alive:
			dot.call(c.pos, 2.6, Look.GOOD)
		elif left <= Data.RULES.camp_timer_shown:
			var s := str(ceili(left))
			var at: Vector2 = c.pos * k + Vector2(-Look.bold.get_string_size(s, 0, -1, 13).x / 2, 5)
			marks.draw_string_outline(Look.bold, at, s, 0, -1, 13, 4, dark)
			marks.draw_string(Look.bold, at, s, 0, -1, 13)
	for u in g.units:
		if u.dead or not world.shown(u):
			continue
		var c := own if u.team == me.team else foe
		if u.kind == "troop":
			marks.draw_circle(u.pos * k, 1.5, c)
		elif u.sub == "circle":
			dot.call(u.pos, 3.4, c)
		elif u.kind == "struct":
			square.call(u.pos, { tower1 = 2.6, tower2 = 3.2, banner = 2.6, guardian = 4.0, throne = 5.0 }[u.sub], c)
	for h in g.heroes:
		if not h.dead and world.shown(h):
			dot.call(h.pos, 5.0, Look.GOOD if h == me else own if h.team == me.team else foe)
			marks.draw_arc(h.pos * k, 5.6, 0, TAU, 14, Color.WHITE, 1.5)
	var v := get_viewport_rect().size
	var q := PackedVector2Array()
	for p in [Vector2.ZERO, Vector2(v.x, 0), v, Vector2(0, v.y), Vector2.ZERO]:
		q.append(world.ground_at(p) * k)
	marks.draw_polyline(q, Color(1, 1, 1, 0.85), 1)
