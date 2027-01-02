class_name Friends
extends Control
## The screen for playing with others: first host or join, then everybody picks a side, a hero and a lane. What it shows comes from `Net`.

const WIDE := 620.0

var main: Main
var portraits := {}
var mid := CenterContainer.new()
var player := ""
var address := ""

func setup(m: Main, pics: Dictionary) -> void:
	main = m
	portraits = pics
	player = m.net.me.name if Accounts.guest() else Accounts.title_name()  # several people may share this computer
	address = m.net.me.address
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.1, 0.07, 0.7)
	shade.set_anchors_preset(PRESET_FULL_RECT)
	add_child(shade)
	mid.set_anchors_preset(PRESET_FULL_RECT)
	add_child(mid)
	m.net.changed.connect(paint)
	paint()

func paint() -> void:
	var net := main.net
	for c in mid.get_children():
		mid.remove_child(c)
		c.queue_free()
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 16)
	mid.add_child(v)
	if net.stage == "lobby":
		_lobby(v)
	else:
		_door(v)

func _title(v: Control, s: String) -> void:
	var l := Look.shadowed(Look.label(s, 52, Look.INK, Look.title))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)

func _box(v: Control) -> VBoxContainer:
	var p := PanelContainer.new()
	v.add_child(p)
	var b := VBoxContainer.new()
	b.add_theme_constant_override("separation", 10)
	p.add_child(b)
	return b

func _field(text: String, hint: String, most: int, said: Callable) -> LineEdit:
	var e := LineEdit.new()
	e.text = text
	e.placeholder_text = hint
	e.max_length = most
	e.custom_minimum_size = Vector2(300, 44)
	e.add_theme_font_size_override("font_size", 20)
	e.add_theme_stylebox_override("normal", Look.flat(Look.DEEP, 8, Look.LINE, 1, 12))
	e.add_theme_stylebox_override("focus", Look.flat(Color.TRANSPARENT, 8, Look.GOLD, 2, 12))
	e.text_changed.connect(said)
	return e

# ---------------------------------------------------------------- host or join

func _door(v: Control) -> void:
	var net := main.net
	_title(v, "Play with friends")
	if net.stage == "joining":
		var b := _box(v)
		b.add_child(Look.wrap(Look.label("Looking for the host at %s ..." % address, 20), WIDE))
		b.add_child(Look.button("Cancel", func(): net.leave()))
		return
	var who := _box(v)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	who.add_child(row)
	row.add_child(Look.label("Your name", 20, Look.INK, Look.bold))
	row.add_child(_field(player, "What others see", Net.NAME, func(s): player = s))
	var host := _box(v)
	host.add_child(Look.label("Host a match", 30, Look.GOLD, Look.title))
	host.add_child(Look.wrap(Look.label("The match runs on your computer. You get an address to give to your friends.", 18, Look.DIM), WIDE))
	host.add_child(Look.button("Host", _host, true))
	var join := _box(v)
	join.add_child(Look.label("Join a friend", 30, Look.GOLD, Look.title))
	join.add_child(Look.wrap(Look.label("Type the address the host gives you. Both of you need the same version of the game.", 18, Look.DIM), WIDE))
	row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	join.add_child(row)
	var e := _field(address, "such as 192.168.1.20", 60, func(s): address = s)
	e.size_flags_horizontal = SIZE_EXPAND_FILL
	e.text_submitted.connect(func(_s): _join())
	row.add_child(e)
	row.add_child(Look.button("Join", _join, true))
	if net.note:
		v.add_child(Look.shadowed(Look.wrap(Look.label(net.note, 20, Look.BAD, Look.bold), WIDE)))
	v.add_child(Look.button("Back", func(): main.to_heroes()))

func _host() -> void:
	main.net.me.name = player
	main.net.remember()
	main.net.host(player)

func _join() -> void:
	main.net.me.address = address
	main.net.join(address, player)

# ---------------------------------------------------------------- the lobby

func _lobby(v: Control) -> void:
	var net := main.net
	var me := net.mine()
	if me.is_empty():
		return
	_title(v, "Your match" if net.hosting() else "%s's match" % net.seat_of(1).get("name", "The host"))
	if net.hosting():
		_address(v)
	var both := HBoxContainer.new()
	both.add_theme_constant_override("separation", 20)
	both.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(both)
	for team in 2:
		_team(both, team, me)
	var rows := GridContainer.new()
	rows.columns = Hud.across()
	rows.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	rows.add_theme_constant_override("h_separation", 8)
	rows.add_theme_constant_override("v_separation", 8)
	v.add_child(rows)
	for id in Data.HEROES:
		rows.add_child(_hero(id, me.hero == id))
	var opts := HBoxContainer.new()
	opts.alignment = BoxContainer.ALIGNMENT_CENTER
	opts.add_theme_constant_override("separation", 8)
	v.add_child(opts)
	opts.add_child(Look.shadowed(Look.label("Your lane", 18, Look.INK, Look.bold)))
	for l in GameMap.LANES:
		opts.add_child(_pick("%d %s" % [l + 1, LaneSelect.NAMES[l].to_lower()], l == me.lane, func(): net.choose("lane", l)))
	opts.add_child(Look.button("Wardrobe", main.hud.wardrobe))
	var ends := HBoxContainer.new()
	ends.alignment = BoxContainer.ALIGNMENT_CENTER
	ends.add_theme_constant_override("separation", 8)
	v.add_child(ends)
	if net.hosting():
		ends.add_child(Look.shadowed(Look.label("Heroes per side", 18, Look.INK, Look.bold)))
		for n in [1, 2, 4, 6]:
			ends.add_child(_pick(str(n), n == net.size, func(): net.choose("size", n)))
		ends.add_child(Look.shadowed(Look.label("   Computer players", 18, Look.INK, Look.bold)))
		for k in ["easy", "normal", "hard"]:
			ends.add_child(_pick(k.capitalize(), k == net.skill, func(): net.choose("skill", k)))
		ends.add_child(Look.label("   "))
		ends.add_child(Look.button("Close", func(): net.leave()))
		ends.add_child(Look.button("Start match", func(): net.start(), true))
	else:
		ends.add_child(Look.shadowed(Look.label("%d a side, computer players: %s. Waiting for the host to start.   " % [net.size, net.skill], 18)))
		ends.add_child(Look.button("Leave", func(): net.leave()))

## What to tell friends, for those in the house and those outside it.
func _address(v: Control) -> void:
	var net := main.net
	var b := _box(v)
	var here := Net.inside()
	_line(b, "Friends on your own network join at", here[0] if here else "127.0.0.1")
	match net.router:
		"open": _line(b, "Friends anywhere else join at", net.outside)
		"asking": b.add_child(Look.label("Asking your router to let in friends from outside...", 18, Look.DIM))
		_: b.add_child(Look.wrap(Look.label("Your router did not open by itself for friends from outside. They can join at your public address once you forward UDP port %d to this computer in the router's settings." % Net.PORT, 17, Look.DIM), 900))

func _line(b: Control, text: String, at: String) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	b.add_child(row)
	row.add_child(Look.label(text, 18))
	row.add_child(Look.label(at, 24, Look.GOLD, Look.bold))
	var copy := Look.button("Copy", func(): DisplayServer.clipboard_set(at))
	row.add_child(copy)

func _team(both: Control, team: int, me: Dictionary) -> void:
	var net := main.net
	var b := _box(both)
	b.custom_minimum_size = Vector2(WIDE, 0)
	b.add_theme_constant_override("separation", 4)
	var head := HBoxContainer.new()
	b.add_child(head)
	var l := Look.label(Data.TEAMS[team].name, 30, Look.GOLD if me.team == team else Look.INK, Look.title)
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	head.add_child(l)
	var here := net.on_side(team)
	if me.team != team and here.size() < net.size:
		head.add_child(Look.button("Join this side", func(): net.choose("team", team)))
	for s in here:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		b.add_child(row)
		var pic := _pic(s.hero, Vector2(54, 40))
		row.add_child(pic)
		_dress(pic, s)
		var n := Look.label(s.name + (" (you)" if s.peer == me.peer else ""), 20, Look.GOOD if s.peer == me.peer else Look.INK, Look.bold)
		n.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(n)
		row.add_child(Look.label("%s, lane %d" % [Data.HEROES[s.hero].name + (" (%s)" % Skins.named(s.hero, s.skin) if s.skin else ""), s.lane + 1], 18, Look.DIM))
	var left := net.size - here.size()
	if left > 0:
		b.add_child(Look.label("%d computer player%s" % [left, "" if left == 1 else "s"], 18, Look.DIM))

## In what that player chose, as soon as there is a picture of it.
func _dress(pic: TextureRect, s: Dictionary) -> void:
	var two: Array = await main.hud.picture(s.hero, s.skin)
	if is_instance_valid(pic):
		pic.texture = two[0]

func _pic(id: String, size_: Vector2) -> TextureRect:
	var pic := TextureRect.new()
	pic.texture = portraits.get(id)
	pic.custom_minimum_size = size_
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pic.mouse_filter = MOUSE_FILTER_IGNORE
	return pic

func _hero(id: String, on: bool) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.PANEL, 10, Look.GOLD if on else Look.LINE, 4 if on else 2, 8))
	p.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	var h := HBoxContainer.new()
	h.mouse_filter = MOUSE_FILTER_IGNORE
	h.add_theme_constant_override("separation", 8)
	p.add_child(h)
	h.add_child(_pic(id, Vector2(56, 52)))
	var l := Look.wrap(Look.label(Data.HEROES[id].name, 19, Look.GOLD if on else Look.INK, Look.title), (Hud.ROW - 16) / Hud.across() - 8 - 16 - 56 - 8)
	l.add_theme_constant_override("line_spacing", -4)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	h.add_child(l)
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			main.net.choose("hero", id))
	return p

func _pick(text: String, on: bool, f: Callable) -> Button:
	var b := Look.button(text, f)
	if on:
		for st in ["normal", "hover"]:
			b.add_theme_stylebox_override(st, Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
		for c in ["font_color", "font_hover_color"]:
			b.add_theme_color_override(c, Color("14231b"))
	return b
