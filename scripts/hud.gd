class_name Hud
extends CanvasLayer
## Panels: the hero's bar at the bottom, the shop, the pause menu, the first screen and the last.

const KEYS := [["Click", "Move, or attack what you click. Right-click works too"], ["Q W E R", "Show where an ability will land, then left-click to cast or right-click to cancel. Abilities centred on you fire at once"], ["Ctrl or Shift + Q W E R", "Spend a point on that ability. So does the + above it. You get a point with each level"], ["A", "Move toward the cursor and attack on the way. So does a left click right after it"], ["G", "Call your side to the cursor, or to that spot on the minimap: to attack a hero, to take or hold a tower, or just to come. Up to three computer players come"], ["S", "Stop"], ["D", "Put the golden urn down"], ["Minimap", "Hold to look somewhere else, right-click to move there"], ["Y", "Lock the camera to your hero, or free it"], ["Space", "Hold to centre on your hero"], ["Edges, arrows", "Move the free camera"], ["Wheel", "Zoom in and out"], ["B", "Recall to base, 10 seconds"], ["P", "Shop"], ["M", "Sound on or off"], ["Esc", "Pause"]]
const GOALS := { tower1 = "destroy the first tower", tower2 = "destroy the second tower", guardian = "destroy the guardian", circle = "destroy the circle", throne = "destroy the throne" }

var main: Main
var root := Control.new()
var overlay := Overlay.new()
var minimap := Minimap.new()
var play := Control.new()          ## everything shown during a match
var skills := {}
var innate := {}            ## the box of the hero's innate passive
var bars := {}
var face := Portrait.new()  ## the player's hero, alive
var backdrop := ColorRect.new()
var halo := Halo.new()      ## and what burns round them while they are on a killstreak
var level := Look.label("", 20, Look.GOLD, Look.bold)
var slots := GridContainer.new()
var boot_slot := CenterContainer.new()
var gold := Look.label("", 22, Look.INK, Look.bold)
var shop_button := Button.new()
var clock := Look.shadowed(Look.label("", 26, Look.INK, Look.bold))
var dial := Dial.new()
var goal := Look.shadowed(Look.label("", 16, Look.INK))   ## what to destroy next, over the minimap
var feed_box := VBoxContainer.new()   ## the few words of news under the clock
var kills := KillFeed.new(self)
var herald := Herald.new(self)
var tip := PanelContainer.new()
var tip_text := Look.label("", 19, Color("14231b"), Look.bold)
var info := PanelContainer.new()
var info_name := Look.label("", 19, Color("14231b"), Look.bold)
var info_text := Look.label("", 17, Color("24382c"))
var info_ranks := GridContainer.new()  ## the numbers that grow, rank by rank
var info_note := Look.label("", 16, Color("24382c"), Look.bold)
var telling := ""           ## the ability the cursor is on
var gift := PanelContainer.new()       ## what the ship of Isis gave you, while it lasts
var gift_name := Look.label("", 19, Look.INK, Look.bold)
var gift_text := Look.label("", 15, Look.DIM)
var channel := VBoxContainer.new()
var channel_name := Look.shadowed(Look.label("", 20, Look.INK, Look.bold))
var channel_bar := ProgressBar.new()
var sheet := PanelContainer.new()  ## shop, pause and result all use this one
var sheet_is := ""
var start := Control.new()
var portraits := {}
var faces := {}             ## close-ups of their faces, for the bottom of the screen
var pictures := {}          ## both of those for everything a hero has been seen in
var wearing := {}           ## what each of them wears in theirs
var front := false          ## the first screen is showing
var closet: Wardrobe       ## while the wardrobe is open, otherwise null
var lanes: LaneSelect             ## while you choose your lane, otherwise null
var friends: Friends              ## while you meet others to play with, otherwise null
var from_above: ImageTexture      ## the whole map, for choosing a lane on
var slot_key := ""
var shop_pick := ""               ## the item the shop's right side is about
var shop_hover := ""              ## the one under the cursor, shown instead while it is there
var shop_tiles := {}
var shop_pane := VBoxContainer.new()
var shop_gold: Label
var shop_key := ""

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
	var corner := VBoxContainer.new()
	corner.add_theme_constant_override("separation", 2)
	corner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	goal.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	corner.add_child(goal)
	corner.add_child(frame)
	_pin(corner, Control.PRESET_BOTTOM_RIGHT, Vector2(-12, -12))
	play.add_child(corner)
	_pin(kills, Control.PRESET_TOP_RIGHT, Vector2(-12, 12))
	play.add_child(kills)
	play.add_child(herald)
	sheet.visible = false
	_pin(sheet, Control.PRESET_CENTER)
	root.add_child(sheet)
	start.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(start)
	for id in Data.ITEMS:  # now, rather than when the shop first opens
		ItemIcon.of(id)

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
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.88), 10, Look.LINE, 1, 22))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pin(p, Control.PRESET_CENTER_TOP, Vector2(0, 6))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(dial)
	row.add_child(clock)
	p.add_child(row)
	play.add_child(p)
	_pin(feed_box, Control.PRESET_CENTER_TOP, Vector2(0, 70))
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
	var shield := ColorRect.new()
	shield.color = Look.SHIELD
	for n in [fill, late, shield]:
		n.anchor_bottom = 1
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(n)
	box.add_child(l)
	return { box = box, fill = fill, late = late, shield = shield, text = l }

func _deck() -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.95), 12, Look.LINE, 2, 12))
	_pin(p, Control.PRESET_CENTER_BOTTOM, Vector2(0, -10))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	p.add_child(row)
	var pic := Control.new()
	pic.custom_minimum_size = Vector2(96, 104)
	backdrop.material = ShaderMaterial.new()
	backdrop.material.shader = preload("res://shaders/blaze.gdshader")
	face.wide = 0.78
	for c: Control in [halo, backdrop, face, halo.front]:
		c.set_anchors_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pic.add_child(c)
	Look.shadowed(level).position = Vector2(4, 78)
	pic.add_child(level)
	row.add_child(pic)
	var mid := VBoxContainer.new()
	mid.add_theme_constant_override("separation", 4)
	row.add_child(mid)
	bars.hp = _bar(Color("4cae4f"), 22)
	bars.mana = _bar(Color("3f6fe0"), 17)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 7)
	mid.add_child(line)
	line.add_child(_innate_box())
	for k in ["Q", "W", "E", "R", "B"]:
		line.add_child(_skill(k))
	mid.add_child(bars.hp.box)
	mid.add_child(bars.mana.box)
	var bag := HBoxContainer.new()
	bag.add_theme_constant_override("separation", 10)
	bag.alignment = BoxContainer.ALIGNMENT_CENTER
	slots.columns = Data.RULES.slots
	slots.add_theme_constant_override("h_separation", 4)
	slots.add_theme_constant_override("v_separation", 4)
	slots.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bag.add_child(slots)
	bag.add_child(boot_slot)  # halfway between the two rows
	row.add_child(bag)
	var side := VBoxContainer.new()
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	shop_button = Look.button("", func(): main.toggle_shop())
	shop_button.custom_minimum_size = Vector2(120, 58)
	side.add_child(shop_button)
	side.add_child(Look.button("Menu", func(): main.pause(true)))
	row.add_child(side)
	play.add_child(p)
	for k in ["Q", "W", "E", "R"]:
		_plus(k)

func _skill(k: String) -> Control:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	var small := k == "B" and AbilityIcon.PAINTED  # a square beside the others
	b.custom_minimum_size = Vector2(62, 72) if k != "B" else Vector2(48, 48 if small else 72)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for st in ["normal", "hover", "pressed", "disabled"]:
		var s: StyleBoxFlat = Look.flat(Color("2f5040"), 8, Look.GOLD if st == "hover" else Look.LINE, 1, 9)
		s.content_margin_top = 4
		s.content_margin_bottom = 23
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
	n.offset_bottom = -10 if AbilityIcon.PAINTED else 0  # in the middle of the picture, not of the dots too
	b.add_child(n)
	var key := Look.shadowed(Look.label(k, 15, Look.GOLD, Look.bold))
	key.position = Vector2(5, 27 if small else 42)
	b.add_child(key)
	var armed := Panel.new()
	armed.set_anchors_preset(Control.PRESET_FULL_RECT)
	armed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	armed.add_theme_stylebox_override("panel", Look.flat(Color.TRANSPARENT, 8, Look.GOLD, 3))
	b.add_child(armed)
	b.pressed.connect(func(): main.press(k))
	b.mouse_entered.connect(func(): _tell(k))
	b.mouse_exited.connect(_hush)
	var pips := HBoxContainer.new()  # one for each rank, lit as they are learned
	pips.add_theme_constant_override("separation", 3)
	pips.alignment = BoxContainer.ALIGNMENT_CENTER
	pips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pips.position = Vector2(0, 62)
	pips.size = Vector2(62, 5)
	b.add_child(pips)
	for i in Data.most_rank(k) if k != "B" else 0:
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(8, 5)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pips.add_child(pip)
	skills[k] = { b = b, shade = shade, n = n, key = key, armed = armed, pips = pips }
	return b

## The innate passive: smaller than what has a key, and nothing to press.
func _innate_box() -> Control:
	var p := PanelContainer.new()
	p.custom_minimum_size = Vector2(48, 48)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_theme_stylebox_override("panel", Look.flat(Color("2f5040"), 24, Look.LINE, 2, 7))
	p.get_theme_stylebox("panel").set_content_margin_all(7)
	var pic := TextureRect.new()
	p.add_child(pic)
	var n := Look.shadowed(Look.label("", 22, Look.INK, Look.bold))
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	p.add_child(n)
	p.mouse_entered.connect(func(): _tell("innate"))
	p.mouse_exited.connect(_hush)
	innate = { box = p, pic = pic, n = n }
	return p

## The picture and the four abilities of the shape your hero is in.
var in_shape := ""
func show_shape() -> void:
	var me := main.me
	in_shape = me.shape()
	face.of(me)
	halo.of(me)
	for k in ["Q", "W", "E", "R"]:
		AbilityIcon.put(skills[k].b, in_shape, k)
		skills[k].key.text = "Passive" if Data.of(me).abilities[k].has("passive") else k
	if telling:
		_tell(telling)

## Puts the picked hero's innate passive in its box. One who has none yet shows no box.
func show_innate(id: String) -> void:
	innate.box.visible = Data.HEROES[id].has("innate")
	if innate.box.visible:
		AbilityIcon.show(innate.pic, id, "innate", AbilityIcon.ROUND)
		innate.box.get_theme_stylebox("panel").set_content_margin_all(2 if AbilityIcon.painting(id, "innate") else 7)

func _refresh_innate(me: Unit) -> void:
	var every := int(Game.gift(me, "every"))
	var full := every > 0 and me.tally >= every
	var held := me.loot if me.loot > 0 else me.crowd * Game.gift(me, "tough")
	# attacks left until the next headshot, what Kratt has stolen, the armor Augustine has for now, or the seconds that Osman has left or the Green Man stays quick
	innate.n.text = str(every - me.tally) if every > 0 and not full else "%.1f" % me.doomed.t if me.doomed else "%.1f" % me.quick if me.quick > 0 else "+%d" % roundi(held) if held > 0 else ""
	full = full or me.quick > 0  # its frame is gold while it lasts
	innate.pic.modulate = AbilityIcon.lit(innate.pic.texture, full, innate.n.text != "")
	if Game.gift(me, "caught") > 0:  # Jacinto: someone in sight has just used an ability
		full = main.g.heroes.any(func(o): return not o.dead and main.g.caught_out(me, o) and main.g.makes_out(me, o) and o.pos.distance_to(me.pos) < 1100)
	innate.box.get_theme_stylebox("panel").border_color = Look.GOLD if full else Look.LINE
	innate.box.modulate = Color(0.55, 0.55, 0.55) if me.dead else Color.WHITE

## The + that floats above an ability while there is a point to spend on it.
func _plus(k: String) -> void:
	var b := Look.button("+", func(): main.learn(k), true)
	for st in ["normal", "hover", "pressed"]:
		var s: StyleBoxFlat = b.get_theme_stylebox(st).duplicate()
		s.set_content_margin_all(0)
		b.add_theme_stylebox_override(st, s)
	b.custom_minimum_size = Vector2(44, 34)
	b.add_theme_font_size_override("font_size", 28)
	b.visible = false
	b.mouse_entered.connect(func(): _tell(k))
	b.mouse_exited.connect(_hush)
	play.add_child(b)
	skills[k].plus = b

func _hush() -> void:
	telling = ""
	info.visible = false

func _tell(k: String) -> void:
	var me := main.me
	telling = k
	info_ranks.visible = not k in ["B", "innate"]
	info_note.visible = k != "B"
	if k == "B":
		info_name.text = "Recall"
		info_text.text = "Stand still for %d seconds to return to base. Any hit breaks it and stuns you for 1 second." % (Data.RULES.recall_time - me.s.recall)
	elif k == "innate":
		var a: Dictionary = Data.HEROES[me.sub].innate
		info_name.text = a.name + ", innate passive"
		info_text.text = Data.ability_text(a, Data.innate_step(me.level))
		info_note.text = "Always on, and never needs a point." + (" Grows at levels %s." % " and ".join(Data.RULES.innate_levels.slice(1).map(func(l): return str(l))) if Data.growing(a) else "")
	else:
		var a: Dictionary = Data.of(me).abilities[k]
		var wait: float = Data.at_rank(a, "cd", me.ranks[k]) * (1 - me.s.cdr)
		var costs := "%s s, %d mana" % [String.num(wait, 1).trim_suffix(".0"), Data.at_rank(a, "mana", me.ranks[k])]
		info_name.text = a.name + ((", passive" + (": %s s" % String.num(wait, 1).trim_suffix(".0") if wait > 0 else "")) if a.has("passive") else "" if me.form and k == "R" else ": " + costs)
		info_text.text = Data.ability_text(a, me.ranks[k])
		_tell_ranks(a, k)
	info.visible = true
	info.reset_size()

## Every rank's numbers side by side, with the one you have standing out, and what it takes to get the next.
func _tell_ranks(a: Dictionary, k: String) -> void:
	var me := main.me
	for c in info_ranks.get_children():
		info_ranks.remove_child(c)
		c.queue_free()
	info_ranks.columns = Data.most_rank(k) + 1
	for what in Data.growing(a):
		var pct: bool = Data.RANKED[what].has("pct")
		var name_ := Look.label(Data.RANKED[what].label, 15, Color("24382c"))
		name_.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info_ranks.add_child(name_)
		for i in a[what].size():
			var on: bool = i + 1 == me.ranks[k]
			var l := Look.label(Data.plain(what, a[what][i]) + ("%" if pct else ""), 17 if on else 15, Color("8a4b00") if on else Color("5f7266"), Look.bold if on else null)
			l.custom_minimum_size.x = 40
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			info_ranks.add_child(l)
	var notes: Array[String] = []
	if a.has("share"):
		notes.append("Damage also grows by %d%% of your attack damage." % roundi(a.share * 100))
	var at := main.g.next_rank_at(me, k)
	if at == 0:
		notes.append("Fully upgraded.")
	elif main.g.can_learn(me, k):
		notes.append("Click the + to %s it." % ("upgrade" if me.ranks[k] else "learn"))
	elif me.level < at:
		notes.append("%s at level %d." % ["Next rank" if me.ranks[k] else "Can be learned", at])
	else:
		notes.append("%s with your next point." % ("Can be upgraded" if me.ranks[k] else "Can be learned"))
	info_note.text = " ".join(notes)

func _middle() -> void:
	for p in [[tip, Vector2(0, -210)], [info, Vector2(0, -216)]]:
		p[0].add_theme_stylebox_override("panel", Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
		p[0].mouse_filter = Control.MOUSE_FILTER_IGNORE
		p[0].visible = false
		_pin(p[0], Control.PRESET_CENTER_BOTTOM, p[1])
	tip.add_child(tip_text)
	var v := VBoxContainer.new()
	v.add_child(info_name)
	v.add_child(Look.wrap(info_text, 440))
	info_ranks.add_theme_constant_override("v_separation", 0)
	info_ranks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(info_ranks)
	v.add_child(Look.wrap(info_note, 440))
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
	gift.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.92), 8, Look.LINE, 2, 12))
	gift.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var both := VBoxContainer.new()
	both.add_theme_constant_override("separation", 0)
	both.add_child(gift_name)
	both.add_child(gift_text)
	gift.add_child(both)
	gift.visible = false
	_pin(gift, Control.PRESET_CENTER_BOTTOM, Vector2(-385, -152))
	for c in [tip, channel, info, gift]:
		play.add_child(c)

## What a gift of the ship of Isis does.
static func gift_says(id: String) -> String:
	var d: Dictionary = Data.GIFTS[id]
	return d.text % roundi(d.n * 100) if "%d" in d.text else d.text

## A few words under the clock. Only for what you would want to act on and cannot see elsewhere: kills and whatever a side takes go to `kills`.
func feed(s: String) -> void:
	var l := Look.shadowed(Look.label(s, 20, Look.INK, Look.bold))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	feed_box.add_child(l)
	if feed_box.get_child_count() > 2:
		feed_box.get_child(0).free()
	get_tree().create_timer(4.0).timeout.connect(l.queue_free)

func _fill(b: Dictionary, v: float, most: float) -> void:
	b.fill.anchor_right = clampf(v / most, 0, 1)
	b.text.text = "%d / %d" % [ceili(v), most]

func refresh() -> void:
	var g := main.g
	var me := main.me
	var full := maxf(me.max_hp, me.hp + me.shield)
	_fill(bars.hp, me.hp, me.max_hp)
	bars.hp.fill.anchor_right = me.hp / full
	bars.hp.shield.anchor_left = me.hp / full
	bars.hp.shield.anchor_right = (me.hp + me.shield) / full
	if me.shield >= 1:
		bars.hp.text.text += "  +%d" % me.shield
	_fill(bars.mana, me.mana, me.max_mana)
	bars.hp.late.anchor_right = me.hp / full
	bars.hp.late.anchor_left = maxf(0, me.hp - me.owed) / full
	level.text = "Lv %d" % me.level
	if in_shape != me.shape():
		show_shape()
	_burn(me)
	var suggested := g.next_learn(me) if me.points() > 0 else ""
	for k in skills:
		var s: Dictionary = skills[k]
		var wait := 0.0
		var text := ""
		if k == "B":
			s.b.modulate = Color(0.55, 0.55, 0.55) if me.dead else Color.WHITE
		else:
			var locked: bool = me.ranks[k] == 0
			if locked and me.level < g.next_rank_at(me, k):
				text = "Lv %d" % g.next_rank_at(me, k)
			elif k == "W" and me.brace:  # how long the shield can still stand
				text = "%.1f" % me.brace.t
			elif k == "W" and me.grip:  # how long he can still hold them
				wait = 1 - me.grip.t / me.grip.dur
				text = "%.1f" % me.grip.t
			elif k == "R" and me.form:  # how long they stay what they have become
				wait = 1 - me.form_t / me.form_dur
				text = str(ceili(me.form_t)) if me.form_t > 9.5 else "%.1f" % maxf(me.form_t, 0)
			elif me.cd[k] > 0:
				wait = me.cd[k] / me.cd_max[k]
				text = str(ceili(me.cd[k])) if me.cd[k] > 9.5 else "%.1f" % me.cd[k]
			elif k == "W" and me.sub == "osman" and me.fervor > 0:
				text = "%d%%" % roundi(me.fervor * 100)
			if me.grip and k != "W" and text == "":  # no hand free
				locked = true
			var silent: bool = me.mute > 0 and not Data.of(me).abilities[k].has("passive") and not (k == "W" and me.brace)
			s.b.modulate = Color(0.55, 0.55, 0.55) if locked or me.dead else Color(0.5, 0.38, 0.72) if silent else Color(0.6, 0.72, 1.2) if me.mana < g.num(me, k, "mana") else Color.WHITE
			for i in s.pips.get_child_count():
				s.pips.get_child(i).color = Look.GOLD if i < me.ranks[k] else Color(0.03, 0.06, 0.04, 0.9)
			s.plus.visible = g.can_learn(me, k)
			s.plus.modulate = Color.WHITE if k == suggested else Color(0.78, 0.78, 0.78)
			s.plus.size = s.plus.custom_minimum_size
			s.plus.global_position = Vector2(s.b.global_position.x + (s.b.size.x - s.plus.size.x) / 2, s.b.global_position.y - 54)
		s.shade.material.set_shader_parameter("left", wait)
		s.n.text = text
		s.armed.visible = main.armed == k
	if innate.box.visible:
		_refresh_innate(me)
	shop_button.text = "%d\nShop (P)" % me.offerings
	shop_button.pivot_offset = shop_button.size / 2
	shop_button.modulate = Color(1.35, 1.2, 0.8) if g.at_shop(me) else Color.WHITE
	var fading := me.veil > 0 and me.hid < 1
	var over := Wilds.crossing(g, me)
	channel.visible = me.recall > 0 or over or not me.cast.is_empty() or fading or me.mute > 0
	if me.recall > 0:
		channel_name.text = "Recall %.1f" % me.recall
		channel_bar.value = 1 - me.recall / me.recall_max
	elif over:
		channel_name.text = "Crossing %.1f" % maxf(0, over.t)
		channel_bar.value = 1 - over.t / over.dur
	elif me.cast:
		channel_name.text = Data.of(me).abilities[me.cast.key].name
		channel_bar.value = 1 - me.cast.t / me.cast.dur
	elif me.mute > 0:
		channel_name.text = "Silenced %.1f" % me.mute
		channel_bar.value = me.mute / me.mute_most
	elif fading:
		channel_name.text = "Fading from sight"
		channel_bar.value = me.hid
	var k := [0, 0]
	for h in g.heroes:
		k[0 if h.team == me.team else 1] += h.kills
	gift.visible = (me.boon_t > 0 or me.urn) and not me.dead
	if me.urn:
		var z := Urn.the(g)
		gift_name.text = "The golden urn"
		gift_name.modulate = Data.URN.c
		if z:
			var fresh: float = z.left - Data.URN.fades
			gift_text.text = "Worth %d offerings%s\nCarry it to the other altar. D puts it down" % [Urn.pays(g, z, me.team), " for %d more seconds" % ceili(fresh) if fresh > 0 else ", and fading. Empty in %d" % ceili(z.left)]
	elif gift.visible:
		gift_name.text = "%s  %d" % [Data.GIFTS[me.boon].name, ceili(me.boon_t)]
		gift_name.modulate = Wonders.colour(me.boon)
		gift_text.text = gift_says(me.boon)
	clock.text = "%d    %d:%02d    %d" % [k[0], int(g.t / 60), int(g.t) % 60, k[1]]
	dial.sky = Weather.dull(g)
	dial.wet = Weather.wet(g)
	dial.t = g.t
	var l := main.going if main.bound else GameMap.nearest_lane(me.pos)
	var nt := g.next_target(me.team, l)
	var left := 0
	for o in g.structs[1 - me.team]:
		left += 0 if o.circle.dead else 1
	goal.text = ("Lane %d: %s" % [l + 1, GOALS[nt.sub]] if nt else "%d summoning circle%s left" % [left, "" if left == 1 else "s"])
	minimap.marks.queue_redraw()
	var key := "%s|%s|%d" % [me.items, me.boots, me.bonus_slots]
	if key != slot_key:
		slot_key = key
		_slots(me)
		if sheet_is == "shop" and main.net.guest():  # the host has sold it to us by now
			shop()
	if sheet_is == "shop":
		_shop_refresh()

## The player's own portrait: they strike their pose with every kill of a streak and now and then while it lasts, and it burns until they fall.
const POSES_FOR := 6.0
const POSES_EVERY := 24.0
var streak := 0             ## what the portrait shows
var posed := 0.0            ## how long ago they last struck the pose

func _burn(me: Unit) -> void:
	posed += get_process_delta_time()
	var on := Halo.height(me.streak)
	if me.streak != streak:
		if me.streak > streak and on > 0:
			halo.flare()
			posed = POSES_EVERY
		streak = me.streak
	if on > 0 and posed >= POSES_EVERY:
		posed = 0.0
		face.strike(POSES_FOR)
	elif on == 0:
		face.hold = 0
	halo.want = on
	face.power = halo.power * 0.3
	face.body.stun = me.stun
	face.modulate = Color(0.42, 0.44, 0.5) if me.dead else Color.WHITE
	backdrop.modulate = Color(0.5, 0.5, 0.5) if me.dead else Color.WHITE
	var lit: ShaderMaterial = backdrop.material
	lit.set_shader_parameter("plain", BACKS.get(in_shape, BACK))
	lit.set_shader_parameter("tint", halo.tint)
	lit.set_shader_parameter("power", halo.power)
	lit.set_shader_parameter("flash", halo.flash)

func _slots(me: Unit) -> void:
	for c in slots.get_children() + boot_slot.get_children():
		c.queue_free()
	var most: int = Data.RULES.slots + Data.RULES.bonus_slots_max
	for n in most + 1:  # the boot slot comes last
		var boot := n == most
		var id := me.boots if boot else me.items[n] if n < me.items.size() else ""
		var shut := not boot and n >= main.g.slots_of(me)
		var p := ItemIcon.framed(id, 42) if id else Panel.new()
		p.mouse_filter = Control.MOUSE_FILTER_STOP
		p.tooltip_text = ItemIcon.tip(id) if id else "Boot slot" if boot else "Unlocks each time you destroy a second tower" if shut else "Empty item slot"
		if not id:
			p.custom_minimum_size = Vector2(42, 42)
			p.add_theme_stylebox_override("panel", Look.flat(Color("26352c") if shut else Look.DEEP, 5 if not boot else 12, Color("35503f"), 1))
			var t := Look.label("x" if shut else "", 15, Look.LINE, Look.bold)
			t.set_anchors_preset(Control.PRESET_FULL_RECT)
			t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			p.add_child(t)
		(boot_slot if boot else slots).add_child(p)

# ---------------------------------------------------------------- sheets

func _open(kind: String, title: String, extra: Control = null) -> VBoxContainer:
	for c in sheet.get_children():
		sheet.remove_child(c)
		c.queue_free()
	sheet_is = kind
	sheet.visible = true
	info.visible = false
	tip.visible = false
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
	shop_pick = ""  # the next visit opens on what to buy next
	shop_hover = "" # before it is hidden: the item under the mouse is told that the mouse has left, and would draw the shop again
	sheet.visible = false
	sheet_is = ""

const TILE := Vector2(112, 86)
const PANE := 380.0
const TIERS := ["Parts", "Upgrades", "Strongest"]

## The shop: every item by category and step on the left, and on the right the one you point at,
## with what it is made from and what it builds into.
func shop() -> void:
	var me := main.me
	var g := main.g
	shop_hover = ""
	if not shop_pick in Data.ITEMS:
		shop_pick = g.next_buy(me) if g.next_buy(me) else Data.ITEMS.keys()[0]
	shop_gold = Look.label("", 26, Look.GOLD, Look.bold)
	var right := HBoxContainer.new()
	right.add_theme_constant_override("separation", 16)
	right.add_child(shop_gold)
	right.add_child(Look.button("Close", func(): main.toggle_shop()))
	var v := _open("shop", "Shop", right)
	v.add_child(Look.label("Click an item to look at it, double-click to buy it. Parts you own come off the price and free their slots." if g.at_shop(me) else "You can look now, but you buy at home, on the terrace where you start, at a jungle shop (the purses on the minimap), or while waiting to respawn.", 17, Look.DIM))
	var both := HBoxContainer.new()
	both.add_theme_constant_override("separation", 18)
	v.add_child(both)
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 18)
	both.add_child(cols)
	shop_tiles = {}
	for cat in Data.SCALE:
		cols.add_child(_shelf(cat))
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 10, Look.LINE, 1, 16))
	shop_pane = VBoxContainer.new()
	shop_pane.custom_minimum_size = Vector2(PANE, 0)
	shop_pane.add_theme_constant_override("separation", 5)
	frame.add_child(shop_pane)
	both.add_child(frame)
	shop_key = ""
	_shop_refresh()
	sheet.reset_size()

## One category: how far spending has scaled you in it, then its items by step.
func _shelf(cat: String) -> Control:
	var me := main.me
	var col := VBoxContainer.new()
	var wide := TILE.x * 3 + 8
	col.add_theme_constant_override("separation", 4)
	var tint: Color = Data.CAT_COLOR[cat]
	var sc: Dictionary = Data.SCALE[cat]
	col.add_child(Look.label(sc.label, 28, tint, Look.title))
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
	var now := roundi(main.g.scale_of(me, cat) * 100)
	var scale := Look.wrap(Look.label("%d spent: +%d%% %s%s.%s" % [me.spent[cat], now, sc.stat, ", +%d%% mana and its regeneration" % (now * sc.mana) if sc.mana > 0 else "", next], 14, Look.DIM), wide)
	scale.custom_minimum_size.y = 54
	col.add_child(scale)
	for n in TIERS.size():
		var ids := Data.ITEMS.keys().filter(func(id): return Data.ITEMS[id].cat == cat and Data.tier(id) == n + 1)
		col.add_child(Look.label(TIERS[n], 15, Look.DIM, Look.bold))
		var grid := GridContainer.new()
		grid.columns = 3
		grid.custom_minimum_size = Vector2(wide, TILE.y * 2 + 4)
		for k in ["h_separation", "v_separation"]:
			grid.add_theme_constant_override(k, 4)
		for id in ids:
			grid.add_child(_tile(id))
		col.add_child(grid)
	return col

func _tile(id: String) -> Control:
	var p := Panel.new()
	p.custom_minimum_size = TILE
	p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var n := Look.label(Data.ITEMS[id].name, 14, Look.INK, Look.bold)
	n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	n.add_theme_constant_override("line_spacing", -4)
	n.position = Vector2(6, 54)
	n.size = Vector2(TILE.x - 10, 32)
	p.add_child(n)
	var pic := ItemIcon.framed(id, 46)
	pic.position = Vector2(6, 6)
	p.add_child(pic)
	var c := Look.label("", 14, Look.GOLD, Look.bold)
	c.position = Vector2(58, 8)
	p.add_child(c)
	var tag: Label = null
	if Data.is_boots(id):
		tag = Look.label("Boots", 13, Look.DIM)
		tag.position = Vector2(58, 30)
		p.add_child(tag)
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if e.double_click and not main.g.owns(main.me, id):
				main.buy.call_deferred(id)
			else:
				_look_at(id))
	p.mouse_entered.connect(func():
		shop_hover = id
		_shop_paint())
	p.mouse_exited.connect(func():
		if shop_hover == id:
			shop_hover = ""
			_shop_paint())
	shop_tiles[id] = { p = p, name = n, cost = c, tag = tag }
	return p

func _look_at(id: String) -> void:
	shop_pick = id
	shop_hover = ""
	_shop_paint()

## Offerings keep coming in while the shop is open, so what you can afford is kept up to date.
func _shop_refresh() -> void:
	var me := main.me
	shop_gold.text = "%d offerings" % me.offerings
	var key := "%s|%s|%d|%s" % [me.items, me.boots, main.g.slots_of(me), main.g.at_shop(me)]
	for id in shop_tiles:
		key += "1" if main.g.why_not(me, id) == "" else "0"
	if key != shop_key:
		shop_key = key
		_shop_paint()

func _shop_paint() -> void:
	var g := main.g
	var me := main.me
	var id := shop_hover if shop_hover else shop_pick
	var below := Data.all_parts(id)
	var above := Data.made_into(id)
	var inside := []
	for o in g.bag(me):
		inside.append_array(Data.all_parts(o))
	for k in shop_tiles:
		var t: Dictionary = shop_tiles[k]
		var tint: Color = Data.CAT_COLOR[Data.ITEMS[k].cat]
		var own := g.owns(me, k)
		var q := g.quote(me, k)
		var near: bool = k == id or k in below or k in above
		var back := tint if own else Color("2a463a").lerp(tint, 0.22) if k in inside else Color("2a463a")
		t.p.add_theme_stylebox_override("panel", Look.flat(back, 7, Look.INK if k == id else Look.GOLD if k in below else tint if k in above else Look.LINE, 3 if near else 1, 6))
		t.p.modulate.a = 1.0 if own or near or not g.why_not(me, k) else 0.6
		t.name.add_theme_color_override("font_color", Color("10170f") if own else Look.INK)
		t.cost.text = "Yours" if own else str(q.price) + " left" if q.used else str(q.price)
		if t.tag:
			t.tag.add_theme_color_override("font_color", Color("10170f") if own else Look.DIM)
		t.cost.add_theme_color_override("font_color", Color("10170f") if own else Look.GOOD if q.used else Look.GOLD)
	_shop_about(id)

## Everything about one item.
func _shop_about(id: String) -> void:
	var g := main.g
	var me := main.me
	for c in shop_pane.get_children():
		shop_pane.remove_child(c)
		c.queue_free()
	var i: Dictionary = Data.ITEMS[id]
	var tint: Color = Data.CAT_COLOR[i.cat]
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	head.add_child(ItemIcon.framed(id, 92, 7))
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", 0)
	words.add_child(Look.wrap(Look.label(i.name, 30, tint, Look.title), PANE - 106))
	words.add_child(Look.wrap(Look.label("%s%s, %d in all" % [i.cat.capitalize(), " boots, in their own slot" if Data.is_boots(id) else "", i.cost], 15, Look.DIM), PANE - 106))
	head.add_child(words)
	shop_pane.add_child(head)
	var had := {}
	for p in Data.parts(id):
		had.merge(Data.ITEMS[p].s)
	for k in i.s:  # what its parts did not do yet stands out
		shop_pane.add_child(Look.wrap(Look.label(Data.stat_text(k, i.s[k]), 17, Look.INK if k in had or not had else Look.GOLD, null if k in had or not had else Look.bold), PANE))
	if Data.parts(id):
		_chips("Made from", Data.parts(id))
	if Data.made_into(id):
		_chips("Builds into", Data.made_into(id))
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shop_pane.add_child(gap)
	var next := g.next_buy(me)
	if next and next != id:
		var hint := Look.button("Suggested for %s: %s" % [me.name, Data.ITEMS[next].name], func(): _look_at.call_deferred(next))
		hint.add_theme_font_size_override("font_size", 16)
		shop_pane.add_child(hint)
	elif next:
		shop_pane.add_child(Look.label("Suggested for %s" % me.name, 16, Look.GOOD, Look.bold))
	var why := g.why_not(me, id)
	var q := g.quote(me, id)
	var row := HBoxContainer.new()
	var b := Look.button("You own this" if why == "Owned" else "Buy for %d" % q.price, func(): main.buy.call_deferred(id), why == "")
	b.disabled = why != ""
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size.y = 46
	row.add_child(b)
	if why == "Owned":
		var s := Look.button("Sell for %d" % roundi(i.cost * Data.RULES.sell_back), func(): main.sell.call_deferred(id))
		s.disabled = not g.at_shop(me)
		row.add_child(s)
	shop_pane.add_child(row)
	var note := "" if why == "Owned" else why if why else ""
	if q.used and why != "Owned":
		note = "Uses up your %s" % " and ".join(q.used.map(func(p): return Data.ITEMS[p].name)) + (". " + why if why else "")
	var l := Look.wrap(Look.label(note, 15, Look.DIM), PANE)
	l.custom_minimum_size.y = 38
	shop_pane.add_child(l)

func _chips(title: String, ids: Array) -> void:
	shop_pane.add_child(Look.label(title, 16, Look.DIM, Look.bold))
	var grid := GridContainer.new()
	grid.columns = 2
	for k in ["h_separation", "v_separation"]:
		grid.add_theme_constant_override(k, 4)
	for id in ids:
		var own := main.g.owns(main.me, id)
		var tint: Color = Data.CAT_COLOR[Data.ITEMS[id].cat]
		var b := Look.button(Data.ITEMS[id].name, func(): _look_at.call_deferred(id))
		b.custom_minimum_size.x = (PANE - 4) / 2
		b.icon = ItemIcon.of(id)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_constant_override("icon_max_width", 26)
		b.add_theme_font_size_override("font_size", 14)
		b.add_theme_stylebox_override("normal", Look.flat(tint if own else Color("2a463a"), 7, tint, 1, 6))
		if own:
			b.add_theme_color_override("font_color", Color("10170f"))
		grid.add_child(b)
	shop_pane.add_child(grid)

func pause() -> void:
	var with_others := main.net.online()
	var v := _open("menu", "The match goes on" if with_others else "Paused", Look.button("Back to it" if with_others else "Resume", func(): main.pause(false)))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 18)
	for k in KEYS:
		grid.add_child(Look.label(k[0], 17, Look.GOLD, Look.bold))
		grid.add_child(Look.wrap(Look.label(k[1], 17), 600))
	v.add_child(grid)
	var row := HBoxContainer.new()
	if with_others:
		v.add_child(Look.label("You are the host: if you leave, the match ends for everyone." if main.net.hosting() else "If you leave, the computer plays your hero until you come back. To the host and back takes %d ms." % main.net.ping(), 16, Look.DIM))
	else:
		v.add_child(Look.label("Testing tools", 27, Look.INK, Look.title))
		v.add_child(Look.label("Shortcuts for trying the later parts of a match.", 16, Look.DIM))
		row.add_child(Look.button("Give me 2000 offerings", func(): main.cheat("gold")))
		row.add_child(Look.button("Destroy the next structure in this lane", func(): main.cheat("fall")))
		row.add_child(Look.button("Reset my cooldowns", func(): main.cheat("cd")))
		v.add_child(row)
		row = HBoxContainer.new()
	row.add_child(Look.button("Turn sound on" if main.sounds.mute else "Turn sound off", func():
		main.sounds.mute = not main.sounds.mute
		pause()))
	row.add_child(Look.button("Leave the match" if with_others else "Quit to hero select", func(): main.quit_match()))
	v.add_child(row)
	sheet.reset_size()

## `got` is what the match brought the player, see `Accounts.record`.
func finish(got := {}) -> void:
	var g := main.g
	var me := main.me
	var won := g.winner == me.team
	tip.visible = false
	var v := _open("end", "Victory. Your dying god grants you a wish" if won else "Defeat. Your god is dead")
	var grid := GridContainer.new()
	grid.columns = 10
	grid.add_theme_constant_override("h_separation", 26)
	for t in ["", "Level", "Kills", "Deaths", "Assists", "Denied", "Healed", "Skillshots", "Offerings", "Items"]:
		grid.add_child(Look.label(t, 16, Look.DIM))
	for team in [me.team, 1 - me.team]:
		for h in g.heroes:
			if h.team == team:
				var c := Look.GOOD if h == me else Color("8fd0ff") if team == me.team else Look.BAD
				for t in [h.name + (" (you)" if h == me else " (%s)" % h.player if h.player else ""), h.level, h.kills, h.deaths, h.assists, h.denies, int(h.healed), "%d of %d" % [h.landed, h.thrown], int(h.earned)]:
					grid.add_child(Look.label(str(t), 19, c, Look.bold))
				grid.add_child(ItemIcon.row(g.bag(h), 28))
	v.add_child(grid)
	v.add_child(Profile.gains(self, got))
	var row := HBoxContainer.new()
	if main.net.online():
		if main.net.hosting():
			row.add_child(Look.button("Play another", func(): main.net.to_lobby(), true))
		else:
			row.add_child(Look.label("The host can start another.   ", 18, Look.DIM))
		row.add_child(Look.button("Leave", func(): main.quit_match()))
	else:
		row.add_child(Look.button("Play again", func(): main.begin(), true))
		row.add_child(Look.button("Change lane", func(): main.to_lanes()))
		row.add_child(Look.button("Change hero", func(): main.to_start()))
	v.add_child(row)
	sheet.reset_size()

# ---------------------------------------------------------------- the first screen

func lane_screen() -> void:
	clear_start()
	lanes = LaneSelect.new()
	start.add_child(lanes)
	lanes.setup(main, portraits, from_above)

func friends_screen() -> void:
	clear_start()
	friends = Friends.new()
	start.add_child(friends)
	friends.setup(main, portraits)

## The player's heroes, feats and matches, and the accounts on this computer.
func profile_screen(tab := "orders") -> void:
	clear_start()
	var p := Profile.new()
	start.add_child(p)
	p.setup(self, tab)

func clear_start() -> void:
	lanes = null
	friends = null
	closet = null
	front = false
	for c in start.get_children():
		start.remove_child(c)
		c.queue_free()

func wardrobe() -> void:
	clear_start()
	closet = Wardrobe.new()
	start.add_child(closet)
	closet.setup(self)

func first_screen() -> void:
	clear_start()
	front = true
	_redress()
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
	_choice(opts, "Heroes per side", { 1: "1", 2: "2", 4: "4", 6: "6" }, "size")
	_choice(opts, "   Computer players", { easy = "Easy", normal = "Normal", hard = "Hard" }, "skill")
	opts.add_child(Look.label("    "))
	opts.add_child(Look.button("Wardrobe", wardrobe))
	opts.add_child(Look.button("Choose lane", func(): main.to_lanes(), true))
	if Net.possible():
		opts.add_child(Look.label("  "))
		opts.add_child(Look.button("Play with friends", func(): main.to_friends(), true))
	var help := Look.shadowed(Look.label("Click to move and attack. Press Q, W, E or R to see where an ability lands, then left-click to cast it. A attack-moves, B recalls, P opens the shop.", 17))
	help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(help)
	v.add_child(Profile.orders_line())
	var plate := Profile.plate(self)
	start.add_child(plate)
	_pin(plate, Control.PRESET_TOP_RIGHT, Vector2(-16, 16))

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

static func _long(words: String) -> float:
	return Look.title.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x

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
	Profile.mark(pic, id)
	v.add_child(pic)
	var lines: Array = [d.name]  # a name too long for one line of readable letters goes on two
	if _long(d.name) > wide * 1.8 and " " in d.name:
		var words: PackedStringArray = d.name.split(" ")
		var splits := range(1, words.size()).map(func(i): return [" ".join(words.slice(0, i)), " ".join(words.slice(i))])
		lines = splits.reduce(func(a, b): return a if maxf(_long(a[0]), _long(a[1])) <= maxf(_long(b[0]), _long(b[1])) else b)
	var named := Look.label("\n".join(lines), mini(30 if lines.size() == 1 else 17, floori(30 * wide / lines.map(_long).max())), Look.GOLD if on else Look.INK, Look.title)  # a long name gets smaller letters, so that every card is as wide as the next
	named.add_theme_constant_override("line_spacing", -4)
	named.custom_minimum_size.y = Look.title.get_height(30)
	named.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	v.add_child(named)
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
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 10)
	p.add_child(all)
	all.add_child(_innate(id))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	all.add_child(row)
	var wide := (ROW - 16 - 36 - 26 * 3) / 4
	for k in Data.HEROES[id].abilities:
		var a: Dictionary = Data.HEROES[id].abilities[k]
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 6)
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 10)
		head.add_child(AbilityIcon.square(id, k, 48))
		head.add_child(Look.label(k, 24, Look.GOLD, Look.title))
		head.add_child(Look.label(a.name + (" (passive)" if a.has("passive") else ""), 18, Look.INK, Look.bold))
		v.add_child(head)
		var text := Look.wrap(Look.label(Data.ability_text(a), 15, Look.DIM), wide)
		text.custom_minimum_size.y = 126  # the longest text, so that nothing below it jumps from one hero to the next
		v.add_child(text)
		row.add_child(v)
	return p

## Their innate passive, on a line of its own above the four. The line keeps its height for a hero who has none yet.
func _innate(id: String) -> Control:
	var row := HBoxContainer.new()
	row.custom_minimum_size.y = 44
	row.add_theme_constant_override("separation", 10)
	if not Data.HEROES[id].has("innate"):
		return row
	var a: Dictionary = Data.HEROES[id].innate
	row.add_child(AbilityIcon.square(id, "innate", 48))
	row.add_child(Look.label(a.name + " (innate)", 18, Look.INK, Look.bold))
	var text := Look.wrap(Look.label(Data.ability_text(a), 15, Look.DIM), 100)
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(text)
	return row

## How each hero's face is framed at the bottom of the screen, close enough that it fills the picture, as in Dota.
## `up` and `side` go from the model's `Head` bone to the middle of the picture, `tall` is how much of the hero fits in it from top to bottom,
## and `turn` is how far they look away from you, in degrees. A hero who is not listed gets FACE.
const FACE := { up = 7.5, side = 3.5, tall = 39.0, turn = 22.0 }
const FACES := {
	leshy = { up = 9.0, side = 8.0, tall = 56.0 },  # a stag's skull is long
	kratt = { up = 5.0, side = 3.0, tall = 78.0 },  # he has no face, only the blade of a spade
	golem = { up = 8.0, side = 2.0, tall = 88.0 },  # the word on his brow belongs to it
	werewolf = { up = 3.5, side = 10.0, tall = 72.0, turn = 35.0 },  # a muzzle needs room too
}

## What is behind each of them.
const BACK := Color("44566a")
const BACKS := { jacques = Color("35604a"), leshy = Color("4a4060"), kratt = Color("5e4a34"), condamne = Color("3a3148"), osman = Color("4b3a36"), corvino = Color("6e4247"), swan = Color("3d4a66"), greenman = Color("33483a"), wolfe = Color("3f4a38"), golem = Color("2f5058"), werewolf = Color("4a3a34"), jacinto = Color("453a5e"), kalthoff = Color("5a4c3a") }

## Pictures of every hero in what they wear now, and of the map.
func take_portraits() -> void:
	for id in Data.HEROES:
		Figures.fetch(id, Skins.worn(id))
	for id in Data.HEROES.keys() + Data.FORMS.keys():
		await dress(id)
	await _take_map()

func dress(id: String) -> void:
	var skin := Skins.worn(id)
	var two: Array = await picture(id, skin)
	portraits[id] = two[0]
	faces[id] = two[1]
	wearing[id] = skin

## Somebody else sat down, whose heroes are dressed in another way.
func _redress() -> void:
	for id in wearing.keys():
		if wearing[id] != Skins.worn(id):
			await dress(id)
			if start.visible and front:
				first_screen()
				return

## Two pictures of a hero, whichever model they are using: one from the waist up and one of the face.
func picture(id: String, skin: String) -> Array:
	var key := id + " " + skin
	if not pictures.has(key):
		var vp := SubViewport.new()
		vp.size = Vector2i(880, 420)
		vp.own_world_3d = true
		vp.msaa_3d = Viewport.MSAA_4X
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var env := Environment.new()
		env.background_mode = Environment.BG_COLOR
		env.background_color = BACKS.get(id, BACK)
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
		u.sub = Data.FORMS[id].who if Data.FORMS.has(id) else id
		u.form = id if Data.FORMS.has(id) else ""
		u.skin = skin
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
		var half := _shot(vp)
		var look: Dictionary = FACE.merged(FACES.get(id, {}), true)
		vp.size = Vector2i(384, 416)
		f.rotation.y = deg_to_rad(look.turn - 90)
		c.fov = 20
		c.near = 5
		var at := f.head() + Vector3(look.side, look.up, 0)
		c.position = at + Vector3(0, 0, look.tall / 2 / tan(deg_to_rad(c.fov / 2)))
		c.look_at(at)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		pictures[key] = [half, _shot(vp)]
		vp.queue_free()
	return pictures[key]

func _shot(vp: SubViewport) -> ImageTexture:
	var im := vp.get_texture().get_image()
	im.generate_mipmaps()  # so that it stays smooth when it is drawn small
	return ImageTexture.create_from_image(im)

## Takes a picture of the whole battlefield from straight above, once.
func _take_map() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(1440, 1440)
	vp.world_3d = main.world.get_world_3d()
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = GameMap.SIZE
	c.near = 10
	c.far = 3000
	c.position = Vector3(GameMap.SIZE / 2, 2000, GameMap.SIZE / 2)
	c.rotation_degrees.x = -90
	vp.add_child(c)
	add_child(vp)
	await RenderingServer.frame_post_draw
	from_above = _shot(vp)
	vp.queue_free()

## The offerings jump when you earn some with a kill.
func earn() -> void:
	shop_button.scale = Vector2.ONE * 1.16
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(shop_button, "scale", Vector2.ONE, 0.25)
