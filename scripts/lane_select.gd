class_name LaneSelect
extends Control
## The screen between picking a hero and the match: the real map from above with your team standing in its lanes.
## Click a lane on the map or in the list, or press 1 to 4. Who goes where is `Game.posts`.

const MAP := 720.0
const SIDE := 500.0
const NAMES := ["Upper outer", "Upper middle", "Lower middle", "Lower outer"]
const ABOUT := ["The long road, along the left and top edges.", "A shorter road, next to the other middle lane.", "A shorter road, next to the other middle lane.", "The long road, along the bottom and right edges."]
const OURS := 0.39            ## how far up a lane your side is drawn, as a share of it
const THEIRS := 0.63
const FACE_R := 27.0
const LOW := { leshy = 0.47, osman = 0.42 }   ## how far down the portrait a hero's face is, for those with something tall on their head
const ALLY := Color("6db8ff")
const FOE := Color("ff5a45")
const DARK := Color("0a120d")

var main: Main
var portraits := {}
var ground: Texture2D          ## the map from above
var team: Array = []           ## your side's heroes, you first
var spots: Array[Vector2] = [] ## where each of them is drawn now: they walk over when you change lanes
var hover := -1
var clock := 0.0
var map := Control.new()
var rows: Array[Dictionary] = []
var paths: Array[PackedVector2Array] = []

func setup(m: Main, pics: Dictionary, from_above: Texture2D) -> void:
	main = m
	portraits = pics
	ground = from_above
	team = m.sides()[0]
	for l in GameMap.LANES:
		var p := PackedVector2Array()
		for i in range(0, GameMap.lanes[l].size(), 2):
			p.append(_on_map(GameMap.lanes[l][i]))
		paths.append(p)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.1, 0.07, 0.7)
	shade.set_anchors_preset(PRESET_FULL_RECT)
	add_child(shade)
	var mid := CenterContainer.new()
	mid.set_anchors_preset(PRESET_FULL_RECT)
	add_child(mid)
	var both := HBoxContainer.new()
	both.add_theme_constant_override("separation", 28)
	mid.add_child(both)
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 8, Look.LINE, 2, 6))
	frame.get_theme_stylebox("panel").set_content_margin_all(6)
	both.add_child(frame)
	map.custom_minimum_size = Vector2.ONE * MAP
	map.clip_contents = true
	map.texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	map.draw.connect(_draw_map)
	map.gui_input.connect(_map_input)
	map.mouse_exited.connect(func(): _point_at(-1))
	frame.add_child(map)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	both.add_child(v)
	v.add_child(Look.shadowed(Look.label("Choose your lane", 52, Look.INK, Look.title)))
	v.add_child(Look.shadowed(Look.wrap(Look.label(_intro(), 18), SIDE)))
	for l in GameMap.LANES:
		v.add_child(_row(l))
	var gap := Control.new()
	gap.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(gap)
	var ends := HBoxContainer.new()
	ends.add_theme_constant_override("separation", 12)
	ends.add_child(Look.button("Back", func(): main.to_heroes()))
	var go := Look.button("Start match", func(): main.begin(), true)
	go.size_flags_horizontal = SIZE_EXPAND_FILL
	go.custom_minimum_size.y = 54
	ends.add_child(go)
	v.add_child(ends)
	choose(main.lane)
	for i in team.size():
		spots[i] = _spot(i)

func _intro() -> String:
	var you: String = Data.HEROES[main.pick].name
	if team.size() == 1:
		return "You play %s, alone. Your opponent starts in the same lane." % you
	if team.size() == 2:
		return "You play %s. %s starts in the same lane." % [you, Data.HEROES[team[1]].name]
	return "You play %s. Each middle lane has two of you. In an outer lane you go alone." % you if team.size() > 4 else "You play %s. In an outer lane you go alone." % you

func _row(l: int) -> Control:
	var p := PanelContainer.new()
	p.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	p.custom_minimum_size = Vector2(SIDE, 0)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 16)
	line.mouse_filter = MOUSE_FILTER_IGNORE
	p.add_child(line)
	var n := Look.label(str(l + 1), 44, Look.GOLD, Look.title)
	n.custom_minimum_size.x = 28
	line.add_child(n)
	var v := VBoxContainer.new()
	v.mouse_filter = MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 0)
	line.add_child(v)
	var head := Look.label(NAMES[l], 24, Look.INK, Look.bold)
	v.add_child(head)
	v.add_child(Look.label(ABOUT[l], 16, Look.DIM))
	var who := Look.label("", 17, ALLY, Look.bold)
	v.add_child(who)
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			choose(l))
	p.mouse_entered.connect(func(): _point_at(l))
	p.mouse_exited.connect(func(): _point_at(-1))
	rows.append({ p = p, head = head, who = who })
	return p

func choose(l: int) -> void:
	main.lane = l
	spots.resize(team.size())
	_paint()

func _point_at(l: int) -> void:
	if hover != l:
		hover = l
		_paint()

func _paint() -> void:
	var ours := Game.posts(0, main.size, main.lane)
	var theirs := Game.posts(1, main.size, main.lane)
	for l in GameMap.LANES:
		var on := l == main.lane
		var r: Dictionary = rows[l]
		r.p.add_theme_stylebox_override("panel", Look.flat(Color("2a4033") if on else Look.PANEL, 12, Look.GOLD if on else Look.INK if l == hover else Look.LINE, 3, 16))
		r.head.add_theme_color_override("font_color", Look.GOLD if on else Look.INK)
		var names := []
		for i in team.size():
			if ours[i] == l:
				names.append("You" if i == 0 else Data.HEROES[team[i]].name)
		var foes := theirs.count(l)
		r.who.text = "%s against %s" % [" and ".join(names) if names else "Nobody", "nobody" if foes == 0 else "1 enemy" if foes == 1 else "%d enemies" % foes]
		r.who.add_theme_color_override("font_color", ALLY if names else Look.DIM)
	map.queue_redraw()

func _process(dt: float) -> void:
	clock += dt
	for i in spots.size():
		spots[i] = spots[i].lerp(_spot(i), 1 - pow(0.0008, dt))
	map.queue_redraw()

# ---------------------------------------------------------------- the map

func _on_map(p: Vector2) -> Vector2:
	return p / GameMap.SIZE * MAP

## A place for the nth of `of` heroes standing in a lane, one behind the other.
func _stand(l: int, share: float, n: int, of: int) -> Vector2:
	var gap := (FACE_R * 2 + 6) / MAP * GameMap.SIZE
	return _on_map(GameMap.at(l, GameMap.lengths[l] * share + ((of - 1) / 2.0 - n) * gap))

func _spot(i: int) -> Vector2:
	var p := Game.posts(0, main.size, main.lane)
	return _stand(p[i], OURS, p.slice(0, i).count(p[i]), p.count(p[i]))

func _lane_under(p: Vector2) -> int:
	var at := p / MAP * GameMap.SIZE
	var l := GameMap.nearest_lane(at)
	return l if GameMap.at(l, GameMap.along(l, at)).distance_to(at) < 800 else -1

func _map_input(e: InputEvent) -> void:
	if e is InputEventMouse:
		var l := _lane_under(e.position)
		map.mouse_default_cursor_shape = CURSOR_POINTING_HAND if l >= 0 else CURSOR_ARROW
		_point_at(l)
		if l >= 0 and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			choose(l)

func _draw_map() -> void:
	if ground:
		map.draw_texture_rect(ground, Rect2(0, 0, MAP, MAP), false)
	map.draw_rect(Rect2(0, 0, MAP, MAP), Color(0.03, 0.07, 0.05, 0.18))
	for l in GameMap.LANES:
		if l != main.lane:
			map.draw_polyline(paths[l], Color(DARK, 0.5), 15, true)
			map.draw_polyline(paths[l], Color(Look.INK, 0.85 if l == hover else 0.4), 9, true)
	var mine := paths[main.lane]
	map.draw_polyline(mine, Color(DARK, 0.7), 22, true)
	map.draw_polyline(mine, Look.GOLD, 15, true)
	var long := GameMap.lengths[main.lane]
	var s := fposmod(clock * 420, 520.0)
	while s < long:  # arrows marching out from your base
		var p := _on_map(GameMap.at(main.lane, s))
		var d := GameMap.dir(main.lane, s)
		var w := d.orthogonal()
		map.draw_polyline([p - d * 4 + w * 4.5, p + d * 2, p - d * 4 - w * 4.5], Color("4a3608"), 2.5, true)
		s += 520
	var theirs := Game.posts(1, main.size, main.lane)
	for l in GameMap.LANES:
		_badge(_on_map(GameMap.at(l, GameMap.lengths[l] * 0.215)), 17, str(l + 1), Look.GOLD if l == main.lane else Look.INK, Color("241a06"))
		for n in theirs.count(l):
			_badge(_stand(l, THEIRS, n, theirs.count(l)), 17, "?", FOE, Color("2a0805"))
	for i in range(team.size() - 1, -1, -1):  # you last, on top
		_face(spots[i], team[i], FACE_R + (5 if i == 0 else 0), Look.GOLD if i == 0 else ALLY)
	_base(GameMap.THRONE[0], "Your base", ALLY)
	_base(GameMap.THRONE[1], "Enemy base", FOE)

func _base(p: Vector2, s: String, c: Color) -> void:
	var wide := Look.bold.get_string_size(s, 0, -1, 20).x
	var at := _on_map(p)
	at.x = clampf(at.x - wide / 2, 8, MAP - wide - 8)
	map.draw_string_outline(Look.bold, at, s, 0, -1, 20, 7, DARK)
	map.draw_string(Look.bold, at, s, 0, -1, 20, c)

func _badge(p: Vector2, r: float, s: String, c: Color, ink: Color) -> void:
	map.draw_circle(p, r + 2.5, DARK, true, -1, true)
	map.draw_circle(p, r, c, true, -1, true)
	map.draw_string(Look.bold, p + Vector2(-Look.bold.get_string_size(s, 0, -1, 23).x / 2, 7.5), s, 0, -1, 23, ink)

## A hero's portrait, cut round.
func _face(p: Vector2, id: String, r: float, c: Color) -> void:
	map.draw_circle(p, r + 5, DARK, true, -1, true)
	map.draw_circle(p, r + 3, c, true, -1, true)
	var pic: Texture2D = portraits.get(id)
	if pic == null:
		return
	var tall := 0.44  # how much of the picture's height is shown
	var wide := tall * pic.get_height() / pic.get_width()
	var ring := PackedVector2Array()
	var uv := PackedVector2Array()
	for i in 40:
		var d := Vector2.from_angle(i * TAU / 40)
		ring.append(p + d * r)
		uv.append(Vector2(0.5 + d.x * wide / 2, LOW.get(id, 0.3) + d.y * tall / 2))
	map.draw_colored_polygon(ring, Color.WHITE, uv, pic)
