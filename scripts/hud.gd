class_name Hud
extends CanvasLayer
## Panels: the hero's bar at the bottom, the shop, the pause menu, the first screen and the last.

const KEYS := [["Click", "Move, or attack what you click. Right-click works too"], ["Q W E R", "Show where an ability will land, then left-click to cast or right-click to cancel. Abilities centred on you fire at once"], ["A", "Move toward the cursor and attack on the way"], ["S", "Stop"], ["Minimap", "Hold to look somewhere else, right-click to move there"], ["Y", "Lock the camera to your hero, or free it"], ["Space", "Hold to centre on your hero"], ["Edges, arrows", "Move the free camera"], ["Wheel", "Zoom in and out"], ["B", "Recall to base, 10 seconds"], ["P", "Shop"], ["M", "Sound on or off"], ["Esc", "Pause"]]
const GOALS := { tower1 = "destroy the first tower", tower2 = "destroy the second tower to unlock an item slot", guardian = "destroy the base guardian to open the gate", circle = "flood the base and destroy the summoning circle", throne = "destroy the god's throne to win" }

var main: Main
var root := Control.new()
var overlay := Overlay.new()
var minimap := Minimap.new()
var play := Control.new()          ## everything shown during a match
var skills := {}
var bars := {}
var face := TextureRect.new()
var level := Look.label("", 20, Look.GOLD, Look.bold)
var slots := GridContainer.new()
var gold := Look.label("", 22, Look.INK, Look.bold)
var shop_button := Button.new()
var clock := Look.shadowed(Look.label("", 26, Look.INK, Look.bold))
var goal := Look.shadowed(Look.label("", 19, Look.INK))
var feed_box := VBoxContainer.new()
var tip := PanelContainer.new()
var tip_text := Look.label("", 19, Color("14231b"), Look.bold)
var info := PanelContainer.new()
var info_name := Look.label("", 19, Color("14231b"), Look.bold)
var info_text := Look.label("", 17, Color("24382c"))
var channel := VBoxContainer.new()
var channel_name := Look.shadowed(Look.label("", 20, Look.INK, Look.bold))
var channel_bar := ProgressBar.new()
var sheet := PanelContainer.new()  ## shop, pause and result all use this one
var sheet_is := ""
var start := Control.new()
var portraits := {}
var slot_key := ""

func setup(m: Main) -> void:
	main = m
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = Look.theme()
	add_child(root)
	overlay.world = m.world
	root.add_child(overlay)
	play.set_anchors_preset(Control.PRESET_FULL_RECT)
	play.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(play)
	_top()
	_deck()
	_middle()
	minimap.setup(m.world)
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 6, Look.LINE, 2, 4))
	frame.get_theme_stylebox("panel").set_content_margin_all(4)
	frame.add_child(minimap)
	_pin(frame, Control.PRESET_BOTTOM_RIGHT, Vector2(-12, -12))
	play.add_child(frame)
	sheet.visible = false
	_pin(sheet, Control.PRESET_CENTER)
	root.add_child(sheet)
	start.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(start)

func _pin(c: Control, where: Control.LayoutPreset, off := Vector2.ZERO) -> void:
	c.set_anchors_preset(where)
	c.offset_left = off.x
	c.offset_right = off.x
	c.offset_top = off.y
	c.offset_bottom = off.y
	c.grow_horizontal = Control.GROW_DIRECTION_BOTH if where in [Control.PRESET_CENTER, Control.PRESET_CENTER_BOTTOM, Control.PRESET_CENTER_TOP] else Control.GROW_DIRECTION_BEGIN if where in [Control.PRESET_BOTTOM_RIGHT, Control.PRESET_TOP_RIGHT] else Control.GROW_DIRECTION_END
	c.grow_vertical = Control.GROW_DIRECTION_BOTH if where == Control.PRESET_CENTER else Control.GROW_DIRECTION_BEGIN if where in [Control.PRESET_CENTER_BOTTOM, Control.PRESET_BOTTOM_LEFT, Control.PRESET_BOTTOM_RIGHT] else Control.GROW_DIRECTION_END

# ---------------------------------------------------------------- during the match

func _top() -> void:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	for l in [clock, goal]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.88), 10, Look.LINE, 1, 22))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pin(p, Control.PRESET_CENTER_TOP, Vector2(0, 6))
	p.add_child(v)
	play.add_child(p)
	_pin(feed_box, Control.PRESET_CENTER_TOP, Vector2(0, 92))
	feed_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	play.add_child(feed_box)

func _bar(c: Color, h: float) -> Dictionary:
	var box := Panel.new()
	box.custom_minimum_size = Vector2(0, h)
	box.clip_contents = true
	box.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 4))
	var fill := ColorRect.new()
	fill.color = c
	var late := ColorRect.new()
	late.color = Color("ffb347")
	var l := Look.label("", int(h * 0.75), Look.INK, Look.bold)
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Look.shadowed(l)
	for n in [fill, late]:
		n.anchor_bottom = 1
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(n)
	box.add_child(l)
	return { box = box, fill = fill, late = late, text = l }

func _deck() -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.95), 12, Look.LINE, 2, 12))
	_pin(p, Control.PRESET_CENTER_BOTTOM, Vector2(0, -10))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	p.add_child(row)
	var pic := Control.new()
	pic.custom_minimum_size = Vector2(96, 104)
	face.set_anchors_preset(Control.PRESET_FULL_RECT)
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	face.clip_contents = true
	pic.add_child(face)
	Look.shadowed(level).position = Vector2(4, 78)
	pic.add_child(level)
	row.add_child(pic)
	var mid := VBoxContainer.new()
	mid.add_theme_constant_override("separation", 4)
	row.add_child(mid)
	bars.hp = _bar(Color("4cae4f"), 22)
	bars.mana = _bar(Color("3f6fe0"), 17)
	mid.add_child(bars.hp.box)
	mid.add_child(bars.mana.box)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 7)
	mid.add_child(line)
	for k in ["Q", "W", "E", "R", "B"]:
		line.add_child(_skill(k))
	var bag := VBoxContainer.new()
	bag.alignment = BoxContainer.ALIGNMENT_CENTER
	slots.columns = 6
	slots.add_theme_constant_override("h_separation", 4)
	slots.add_theme_constant_override("v_separation", 4)
	bag.add_child(slots)
	row.add_child(bag)
	var side := VBoxContainer.new()
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	shop_button = Look.button("", func(): main.toggle_shop())
	shop_button.custom_minimum_size = Vector2(120, 58)
	side.add_child(shop_button)
	side.add_child(Look.button("Menu", func(): main.pause(true)))
	row.add_child(side)
	play.add_child(p)

func _skill(k: String) -> Control:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(62, 62) if k != "B" else Vector2(48, 62)
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for st in ["normal", "hover", "pressed", "disabled"]:
		var s: StyleBoxFlat = Look.flat(Color("2f5040"), 8, Look.GOLD if st == "hover" else Look.LINE, 1, 9)
		s.content_margin_top = 4
		s.content_margin_bottom = 13
		b.add_theme_stylebox_override(st, s)
	var shade := ColorRect.new()
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.material = ShaderMaterial.new()
	shade.material.shader = preload("res://shaders/cooldown.gdshader")
	b.add_child(shade)
	var n := Look.shadowed(Look.label("", 24, Look.INK, Look.bold))
	n.set_anchors_preset(Control.PRESET_FULL_RECT)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	b.add_child(n)
	var key := Look.shadowed(Look.label(k, 15, Look.GOLD, Look.bold))
	key.position = Vector2(5, 42)
	b.add_child(key)
	var armed := Panel.new()
	armed.set_anchors_preset(Control.PRESET_FULL_RECT)
	armed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	armed.add_theme_stylebox_override("panel", Look.flat(Color.TRANSPARENT, 8, Look.GOLD, 3))
	b.add_child(armed)
	b.pressed.connect(func(): main.press(k))
	b.mouse_entered.connect(func(): _tell(k))
	b.mouse_exited.connect(func(): info.visible = false)
	skills[k] = { b = b, shade = shade, n = n, key = key, armed = armed }
	return b

func _tell(k: String) -> void:
	var me := main.me
	if k == "B":
		info_name.text = "Recall"
		info_text.text = "Stand still for %d seconds to return to base. Any hit breaks it and stuns you for 1 second." % (Data.RULES.recall_time - me.s.recall)
	else:
		var a: Dictionary = Data.HEROES[me.sub].abilities[k]
		info_name.text = a.name + (", passive" if a.has("passive") else ": %s s, %d mana" % [String.num(a.cd * (1 - me.s.cdr), 1).trim_suffix(".0"), a.mana])
		info_text.text = a.text + (" Unlocks at level %d." % Data.RULES.ult_level if k == "R" and me.level < Data.RULES.ult_level else "")
	info.visible = true

func _middle() -> void:
	for p in [[tip, Vector2(0, -210)], [info, Vector2(0, -160)]]:
		p[0].add_theme_stylebox_override("panel", Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
		p[0].mouse_filter = Control.MOUSE_FILTER_IGNORE
		p[0].visible = false
		_pin(p[0], Control.PRESET_CENTER_BOTTOM, p[1])
	tip.add_child(tip_text)
	var v := VBoxContainer.new()
	v.add_child(info_name)
	v.add_child(Look.wrap(info_text, 380))
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	info.add_child(v)
	_pin(channel, Control.PRESET_CENTER_BOTTOM, Vector2(0, -262))
	channel_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	channel.add_child(channel_name)
	channel_bar.custom_minimum_size = Vector2(300, 16)
	channel_bar.show_percentage = false
	channel_bar.max_value = 1
	channel_bar.step = 0.001
	channel_bar.add_theme_stylebox_override("background", Look.flat(Look.DEEP, 5, Look.INK, 1))
	channel_bar.add_theme_stylebox_override("fill", Look.flat(Look.GOLD, 5))
	channel.add_child(channel_bar)
	channel.visible = false
	for c in [tip, channel, info]:
		play.add_child(c)

func feed(s: String) -> void:
	var l := Look.shadowed(Look.label(s, 23, Look.INK, Look.bold))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	feed_box.add_child(l)
	if feed_box.get_child_count() > 3:
		feed_box.get_child(0).free()
	get_tree().create_timer(4.5).timeout.connect(func():
		if is_instance_valid(l):
			l.queue_free())

func _fill(b: Dictionary, v: float, most: float) -> void:
	b.fill.anchor_right = clampf(v / most, 0, 1)
	b.text.text = "%d / %d" % [ceili(v), most]

func refresh() -> void:
	var g := main.g
	var me := main.me
	_fill(bars.hp, me.hp, me.max_hp)
	_fill(bars.mana, me.mana, me.max_mana)
	bars.hp.late.anchor_right = me.hp / me.max_hp
	bars.hp.late.anchor_left = maxf(0, me.hp - me.owed) / me.max_hp
	level.text = "Lv %d" % me.level
	for k in skills:
		var s: Dictionary = skills[k]
		var wait := 0.0
		var text := ""
		if k == "B":
			s.b.modulate = Color(0.55, 0.55, 0.55) if me.dead else Color.WHITE
		else:
			var a: Dictionary = Data.HEROES[me.sub].abilities[k]
			var locked: bool = k == "R" and me.level < Data.RULES.ult_level
			if locked:
				text = "Lv %d" % Data.RULES.ult_level
			elif me.cd[k] > 0:
				wait = me.cd[k] / me.cd_max[k]
				text = str(ceili(me.cd[k])) if me.cd[k] > 9.5 else "%.1f" % me.cd[k]
			s.b.modulate = Color(0.55, 0.55, 0.55) if locked or me.dead else Color(0.6, 0.72, 1.2) if me.mana < a.mana else Color.WHITE
		s.shade.material.set_shader_parameter("left", wait)
		s.n.text = text
		s.armed.visible = main.armed == k
	shop_button.text = "%d\nShop (P)" % me.offerings
	shop_button.modulate = Color(1.35, 1.2, 0.8) if g.at_shop(me) else Color.WHITE
	channel.visible = me.recall > 0 or not me.cast.is_empty()
	if me.recall > 0:
		channel_name.text = "Recall %.1f" % me.recall
		channel_bar.value = 1 - me.recall / me.recall_max
	elif me.cast:
		channel_name.text = Data.HEROES[me.sub].abilities[me.cast.key].name
		channel_bar.value = 1 - me.cast.t / me.cast.dur
	var k := [0, 0]
	for h in g.heroes:
		k[0 if h.team == me.team else 1] += h.kills
	clock.text = "%d    %d:%02d    %d" % [k[0], int(g.t / 60), int(g.t) % 60, k[1]]
	var l := GameMap.nearest_lane(me.pos)
	var nt := g.next_target(me.team, l)
	var left := 0
	for o in g.structs[1 - me.team]:
		left += 0 if o.circle.dead else 1
	goal.text = ("Lane %d: %s" % [l + 1, GOALS[nt.sub]] if nt else "This lane is won. %d summoning circle%s left before the throne can fall" % [left, "" if left == 1 else "s"])
	minimap.marks.queue_redraw()
	var key := "%s|%s|%d" % [me.items, me.boots, me.bonus_slots]
	if key != slot_key:
		slot_key = key
		_slots(me)

func _slots(me: Unit) -> void:
	for c in slots.get_children():
		c.queue_free()
	for i in Data.RULES.slots + Data.RULES.bonus_slots_max + 1:
		var id := me.boots if i == Data.RULES.slots + Data.RULES.bonus_slots_max else me.items[i] if i < me.items.size() else ""
		var boot: bool = i == Data.RULES.slots + Data.RULES.bonus_slots_max
		var shut := not boot and i >= main.g.slots_of(me)
		var p := Panel.new()
		p.custom_minimum_size = Vector2(32, 32)
		var c: Color = Data.CAT_COLOR[Data.ITEMS[id].cat] if id else Color("26352c") if shut else Look.DEEP
		p.add_theme_stylebox_override("panel", Look.flat(c, 5 if not boot else 12, Color("35503f"), 1))
		p.tooltip_text = Data.ITEMS[id].name + ": " + Data.ITEMS[id].text if id else "Boot slot" if boot else "Unlocks each time you destroy a second tower" if shut else "Empty item slot"
		var short := ""
		if id:
			for w in Data.ITEMS[id].name.split(" ").slice(0, 2):
				short += w[0]
		var t := Look.label("B" if boot and id else "x" if shut else short, 15, Look.LINE if shut else Color("10170f"), Look.bold)
		t.set_anchors_preset(Control.PRESET_FULL_RECT)
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		p.add_child(t)
		slots.add_child(p)

# ---------------------------------------------------------------- sheets

func _open(kind: String, title: String, extra: Control = null) -> VBoxContainer:
	for c in sheet.get_children():
		sheet.remove_child(c)
		c.queue_free()
	sheet_is = kind
	sheet.visible = true
	info.visible = false
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	var h := HBoxContainer.new()
	var l := Look.label(title, 38, Look.INK, Look.title)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	if extra:
		h.add_child(extra)
	v.add_child(h)
	sheet.add_child(v)
	sheet.reset_size()
	return v

func close() -> void:
	sheet.visible = false
	sheet_is = ""

func shop() -> void:
	var me := main.me
	var g := main.g
	var here := g.at_shop(me)
	var right := HBoxContainer.new()
	right.add_theme_constant_override("separation", 16)
	right.add_child(Look.label("%d offerings" % me.offerings, 26, Look.GOLD, Look.bold))
	right.add_child(Look.button("Close", func(): main.toggle_shop()))
	var v := _open("shop", "Shop", right)
	v.add_child(Look.label("You can buy here. Click an item you own to sell it for 60%." if here else "You can look now, but you buy at base, at a jungle shop (yellow squares on the minimap), or while waiting to respawn.", 17, Look.DIM))
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 14)
	v.add_child(cols)
	for cat in Data.CATEGORIES:
		var col := VBoxContainer.new()
		col.custom_minimum_size.x = 262
		col.add_theme_constant_override("separation", 5)
		cols.add_child(col)
		var tint: Color = Data.CAT_COLOR[cat]
		col.add_child(Look.label(cat.capitalize(), 28, tint, Look.title))
		if Data.SCALE.has(cat):
			var sc: Dictionary = Data.SCALE[cat]
			var meter := HBoxContainer.new()
			meter.add_theme_constant_override("separation", 3)
			var last := 0
			var next := ""
			for st in sc.steps:
				var b := ProgressBar.new()
				b.show_percentage = false
				b.custom_minimum_size = Vector2(0, 9)
				b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				b.min_value = last
				b.max_value = st[0]
				b.value = me.spent[cat]
				b.add_theme_stylebox_override("background", Look.flat(Look.DEEP, 2, Color.TRANSPARENT, 0, 0))
				b.add_theme_stylebox_override("fill", Look.flat(tint, 2, Color.TRANSPARENT, 0, 0))
				meter.add_child(b)
				last = st[0]
				if not next and st[0] > me.spent[cat]:
					next = " Next, +%d%% at %d." % [roundi(st[1] * 100), st[0]]
			col.add_child(meter)
			var now := roundi(g.scale_of(me, cat) * 100)
			col.add_child(Look.wrap(Look.label("%d spent: +%d%% %s%s.%s" % [me.spent[cat], now, sc.stat, ", +%d%% mana and its regeneration" % (now * sc.mana) if sc.mana > 0 else "", next], 15, Look.DIM), 262))
		else:
			col.add_child(Look.wrap(Look.label("Goes in your boot slot. One pair at a time.", 15, Look.DIM), 262))
		for id in Data.ITEMS:
			if Data.ITEMS[id].cat == cat:
				col.add_child(_item(id, tint))
	sheet.reset_size()

func _item(id: String, tint: Color) -> Control:
	var me := main.me
	var i: Dictionary = Data.ITEMS[id]
	var why := main.g.why_not(me, id)
	var own := why == "Owned"
	var ink := Color("10170f") if own else Look.INK
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(tint if own else Color("2a463a"), 7, Look.LINE, 1, 10))
	p.modulate.a = 1.0 if own or not why else 0.55
	p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var n := Look.label(i.name, 17, ink, Look.bold)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(n)
	h.add_child(Look.label("Sell %d" % roundi(i.cost * Data.RULES.sell_back) if own else str(i.cost), 17, ink if own else Look.GOLD, Look.bold))
	v.add_child(h)
	var note := ". " + why if why in ["No free slot", "Sell your boots first"] else ""
	v.add_child(Look.wrap(Look.label(i.text + note, 14, Color("24382c") if own else Look.DIM), 236))
	p.add_child(v)
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			main.trade(id))
	return p

func pause() -> void:
	var v := _open("menu", "Paused", Look.button("Resume", func(): main.pause(false)))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 18)
	for k in KEYS:
		grid.add_child(Look.label(k[0], 17, Look.GOLD, Look.bold))
		grid.add_child(Look.wrap(Look.label(k[1], 17), 600))
	v.add_child(grid)
	v.add_child(Look.label("Testing tools", 27, Look.INK, Look.title))
	v.add_child(Look.label("Shortcuts for trying the later parts of a match.", 16, Look.DIM))
	var row := HBoxContainer.new()
	row.add_child(Look.button("Give me 2000 offerings", func(): main.cheat("gold")))
	row.add_child(Look.button("Destroy the next structure in this lane", func(): main.cheat("fall")))
	row.add_child(Look.button("Reset my cooldowns", func(): main.cheat("cd")))
	v.add_child(row)
	row = HBoxContainer.new()
	row.add_child(Look.button("Turn sound on" if main.sounds.mute else "Turn sound off", func():
		main.sounds.mute = not main.sounds.mute
		pause()))
	row.add_child(Look.button("Quit to hero select", func(): main.to_start()))
	v.add_child(row)
	sheet.reset_size()

func finish() -> void:
	var g := main.g
	var me := main.me
	var won := g.winner == me.team
	tip.visible = false
	var v := _open("end", "Victory. Your dying god grants you a wish" if won else "Defeat. Your god is dead")
	var grid := GridContainer.new()
	grid.columns = 9
	grid.add_theme_constant_override("h_separation", 26)
	for t in ["", "Level", "Kills", "Deaths", "Assists", "Denied", "Healed", "Skillshots", "Offerings"]:
		grid.add_child(Look.label(t, 16, Look.DIM))
	for team in [me.team, 1 - me.team]:
		for h in g.heroes:
			if h.team == team:
				var c := Look.GOOD if h == me else Color("8fd0ff") if team == me.team else Look.BAD
				for t in [h.name + (" (you)" if h == me else ""), h.level, h.kills, h.deaths, h.assists, h.denies, int(h.healed), "%d of %d" % [h.landed, h.thrown], int(h.earned)]:
					grid.add_child(Look.label(str(t), 19, c, Look.bold))
	v.add_child(grid)
	var row := HBoxContainer.new()
	row.add_child(Look.button("Play again", func(): main.begin(), true))
	row.add_child(Look.button("Change hero", func(): main.to_start()))
	v.add_child(row)
	sheet.reset_size()

# ---------------------------------------------------------------- the first screen

func first_screen() -> void:
	for c in start.get_children():
		c.queue_free()
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.1, 0.07, 0.55)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	start.add_child(shade)
	var mid := CenterContainer.new()
	mid.set_anchors_preset(Control.PRESET_FULL_RECT)
	start.add_child(mid)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	mid.add_child(v)
	for l in [Look.label("Pike and Silver", 76, Look.INK, Look.title), Look.label("Four lanes. Break three towers and the summoning circle in each, then the god's throne.", 20)]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(Look.shadowed(l))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	v.add_child(row)
	for id in Data.HEROES:
		row.add_child(_card(id))
	v.add_child(_abilities(main.pick))
	var opts := HBoxContainer.new()
	opts.alignment = BoxContainer.ALIGNMENT_CENTER
	opts.add_theme_constant_override("separation", 8)
	v.add_child(opts)
	_choice(opts, "Heroes per side", { 1: "1", 2: "2", 4: "4" }, "size")
	_choice(opts, "   Computer players", { easy = "Easy", normal = "Normal", hard = "Hard" }, "skill")
	opts.add_child(Look.label("    "))
	opts.add_child(Look.button("Start match", func(): main.begin(), true))
	var help := Look.shadowed(Look.label("Click to move and attack. Press Q, W, E or R to see where an ability lands, then left-click to cast it. A attack-moves, B recalls, P opens the shop.", 17))
	help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(help)

func _choice(row: Control, title: String, picks: Dictionary, field: String) -> void:
	row.add_child(Look.shadowed(Look.label(title, 18, Look.INK, Look.bold)))
	for k in picks:
		var b := Look.button(picks[k], func():
			main.set(field, k)
			first_screen())
		if main.get(field) == k:
			b.add_theme_stylebox_override("normal", Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
			b.add_theme_stylebox_override("hover", Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
			for c in ["font_color", "font_hover_color"]:
				b.add_theme_color_override(c, Color("14231b"))
		row.add_child(b)

## How wide the row of heroes is. Their cards share it out, so there is room for more of them.
const ROW := 1400.0

func _card(id: String) -> Control:
	var d: Dictionary = Data.HEROES[id]
	var p := PanelContainer.new()
	var on := main.pick == id
	var wide := minf(ROW / Data.HEROES.size() - 16 - 24, 250)
	p.add_theme_stylebox_override("panel", Look.flat(Look.PANEL, 14, Look.GOLD if on else Look.LINE, 4 if on else 2, 12))
	p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 2)
	p.add_child(v)
	var pic := TextureRect.new()
	pic.texture = portraits.get(id)
	pic.custom_minimum_size = Vector2(wide, wide * 0.8)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(pic)
	v.add_child(Look.label(d.name, 30, Look.GOLD if on else Look.INK, Look.title))
	v.add_child(Look.wrap(Look.label(d.role, 15, Look.DIM), wide))
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed:
			main.pick = id
			first_screen())
	return p

## What the hero you picked can do.
func _abilities(id: String) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.PANEL, 14, Look.LINE, 2, 18))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	p.add_child(row)
	var wide := (ROW - 16 - 36 - 26 * 3) / 4
	for k in Data.HEROES[id].abilities:
		var a: Dictionary = Data.HEROES[id].abilities[k]
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 6)
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 10)
		var pic := TextureRect.new()
		pic.texture = load("res://ui/%s_%s.svg" % [id, k.to_lower()])
		pic.custom_minimum_size = Vector2(44, 44)
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		head.add_child(pic)
		head.add_child(Look.label(k, 24, Look.GOLD, Look.title))
		head.add_child(Look.label(a.name + (" (passive)" if a.has("passive") else ""), 18, Look.INK, Look.bold))
		v.add_child(head)
		var text := Look.wrap(Look.label(a.text, 15, Look.DIM), wide)
		text.custom_minimum_size.y = 126  # the longest text, so that nothing below it jumps from one hero to the next
		v.add_child(text)
		row.add_child(v)
	return p

## Takes a picture of each hero, whichever model they are using.
func take_portraits() -> void:
	for id in Data.HEROES:
		var vp := SubViewport.new()
		vp.size = Vector2i(880, 420)
		vp.own_world_3d = true
		vp.msaa_3d = Viewport.MSAA_4X
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var env := Environment.new()
		env.background_mode = Environment.BG_COLOR
		env.background_color = { jacques = Color("35604a"), leshy = Color("4a4060"), kratt = Color("5e4a34"), condamne = Color("3a3148") }.get(id, Color("44566a"))
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color("c8d6f0")
		env.ambient_light_energy = 0.95
		var we := WorldEnvironment.new()
		we.environment = env
		vp.add_child(we)
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = Vector3(-40, -35, 0)
		sun.light_color = Color("ffe6b8")
		sun.light_energy = 1.0
		vp.add_child(sun)
		var u := Unit.new()
		u.sub = id
		u.kind = "hero"
		u.face = deg_to_rad(52)
		var f := Figures.make(u)
		vp.add_child(f)
		var c := Camera3D.new()
		c.fov = 31
		c.far = 2000
		c.near = 10
		var tall := minf(f.height, 212) / 155.0 if f.height > 170 else 1.0  # step back for antlers
		c.position = Vector3(6, 135, 430) * tall
		vp.add_child(c)
		add_child(vp)
		c.look_at(Vector3(6, 100, 0) * tall)
		f.rotation.y = -u.face
		f.pose(u, Vector2.ZERO, 0, 0, 1 if id == "augustine" else 9)  # at ease he holds the halberd before his face, so he is shown ready for a fight
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		portraits[id] = ImageTexture.create_from_image(vp.get_texture().get_image())
		vp.queue_free()
