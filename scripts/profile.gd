class_name Profile
extends Control
## The screen about whoever is playing: their heroes, feats and matches, and the accounts on this computer.
## Also the small pieces of it elsewhere: the plate in the corner of the first screen, the mark on a hero's card, and what a match brought.
## The numbers come from `Accounts` and `Feats`.

const WIDE := 1240.0
const TALL := 470.0
const TABS := { orders = "Orders", heroes = "Heroes", feats = "Feats", matches = "Matches", accounts = "Accounts" }
const FEW := 3             ## feats named after a match. A first one can bring many, and the screen is only so tall
const DARK := Color("14231b")

var hud: Hud
var tab := "orders"
var page := VBoxContainer.new()
var body := Control.new()
var crest := ""            ## the picture picked for an account that is being made
var typed := ""            ## and its name so far
var sure := ""             ## the account that the next click on Delete removes

func setup(h: Hud, first := "orders") -> void:
	hud = h
	tab = first
	crest = hud.main.pick
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.1, 0.07, 0.7)
	shade.set_anchors_preset(PRESET_FULL_RECT)
	add_child(shade)
	var mid := CenterContainer.new()
	mid.set_anchors_preset(PRESET_FULL_RECT)
	add_child(mid)
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", Look.flat(Color(Look.PANEL, 0.97), 14, Look.LINE, 2, 26))
	mid.add_child(frame)
	page.custom_minimum_size.x = WIDE
	page.add_theme_constant_override("separation", 14)
	frame.add_child(page)
	Accounts.trouble = ""
	paint()

func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		hud.first_screen()

func show_tab(t: String) -> void:
	tab = t
	sure = ""
	Accounts.trouble = ""
	paint()

func paint() -> void:
	for c in page.get_children():
		page.remove_child(c)
		c.queue_free()
	page.add_child(_head())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	for t in TABS:
		row.add_child(chosen(Look.button(TABS[t], func(): show_tab(t)), t == tab))
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(gap)
	row.add_child(Look.button("Back", func(): hud.first_screen()))
	page.add_child(row)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(WIDE, TALL)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	page.add_child(scroll)
	body = call("_" + tab)
	body.size_flags_horizontal = SIZE_EXPAND_FILL
	scroll.add_child(body)

# ---------------------------------------------------------------- pieces

## Marks the button of a choice that is made.
static func chosen(b: Button, on: bool) -> Button:
	if on:
		for st in ["normal", "hover"]:
			b.add_theme_stylebox_override(st, Look.flat(Look.INK, 8, Color.TRANSPARENT, 0, 14))
		for c in ["font_color", "font_hover_color"]:
			b.add_theme_color_override(c, DARK)
	return b

static func bar(share: float, c: Color, tall := 10.0) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = 1
	b.step = 0.0001
	b.value = share
	b.custom_minimum_size.y = tall
	b.mouse_filter = MOUSE_FILTER_IGNORE
	b.add_theme_stylebox_override("background", Look.flat(Look.DEEP, 4, Look.LINE, 1, 0))
	b.add_theme_stylebox_override("fill", Look.flat(c, 4, Color.TRANSPARENT, 0, 0))
	return b

## A hero's face, cropped to fill `size`.
static func face(h: Hud, id: String, size: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = h.faces.get(id)
	t.custom_minimum_size = size
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.clip_contents = true
	t.size_flags_vertical = SIZE_SHRINK_CENTER
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t

static func framed(c: Control, edge: Color, wide := 2) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 6, edge, wide, 0))
	p.get_theme_stylebox("panel").set_content_margin_all(wide)
	p.size_flags_vertical = SIZE_SHRINK_CENTER
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.add_child(c)
	return p

## 12345 as 12,345.
static func num(n: float) -> String:
	var s := str(roundi(n))
	for i in range(s.length() - 3, 0, -3):
		s = s.insert(i, ",")
	return s

static func long(seconds: float) -> String:
	var m := int(seconds / 60)
	return "%d h %d min" % [m / 60, m % 60] if m >= 60 else "%d min" % m

static func date(unix: float, hours := true) -> String:
	var d := Time.get_datetime_dict_from_unix_time(int(unix) + Time.get_time_zone_from_system().bias * 60)
	return "%d %s %d" % [d.day, ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.month], d.year] + (", %d:%02d" % [d.hour, d.minute] if hours else "")

static func called(hero: String) -> String:
	return Data.HEROES[hero].name if Data.HEROES.has(hero) else hero.capitalize()

## Rank, level and the title they wear.
static func standing(a: Dictionary) -> String:
	var l: int = Accounts.level(a.xp).level
	var s := "%s, level %d" % [Accounts.rank(l), l]
	return s + ". " + Feats.LIST[a.title].title if Feats.LIST.has(a.title) else s

static func line(a: Array, apart := 12) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", apart)
	h.mouse_filter = MOUSE_FILTER_IGNORE
	for c in a:
		h.add_child(c)
	return h

static func stack(a: Array, apart := 2) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", apart)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.mouse_filter = MOUSE_FILTER_IGNORE
	for c in a:
		v.add_child(c)
	return v

# ---------------------------------------------------------------- outside this screen

## Who is playing, for the corner of the first screen. A click opens this screen.
static func plate(h: Hud) -> Control:
	if Accounts.guest():
		var b := Look.button("Make an account", func(): h.profile_screen("accounts"), true)
		var why := Look.shadowed(Look.label("It keeps your progress on this computer", 16))
		why.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		return stack([b, why], 4)
	var a := Accounts.now()
	var l := Accounts.level(a.xp)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.PANEL, 12, Look.LINE, 2, 12))
	p.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	var words := stack([Look.label(a.name, 26, Look.GOLD, Look.title), Look.label(standing(a), 15, Look.DIM), bar(l.share, Look.GOLD)], 3)
	words.custom_minimum_size.x = 190
	p.add_child(line([framed(face(h, a.crest, Vector2(64, 70)), Look.GOLD), words]))
	p.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			h.profile_screen.call_deferred())
	return p

## The orders on one line, for under the heroes on the first screen.
static func orders_line() -> Control:
	var row := line([Look.shadowed(Look.label("Your orders", 18, Look.GOLD, Look.bold))], 22)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for o in Accounts.orders():
		row.add_child(Look.shadowed(Look.label(Orders.text(o) + (": %s of %s" % [num(o.have), num(o.n)] if o.n > 1 else ""), 17)))
	return row

## How well a hero is known, along the bottom of their picture, where it hides no face. Nothing for one never played.
static func mark(pic: Control, hero: String) -> void:
	if Accounts.hero_xp(hero) <= 0:
		return
	var back := ColorRect.new()
	back.color = Color(Look.DEEP, 0.78)
	back.mouse_filter = MOUSE_FILTER_IGNORE
	back.set_anchors_preset(PRESET_BOTTOM_WIDE)
	back.offset_top = -19
	var l := Look.label("Mastery %d" % Accounts.mastery(Accounts.hero_xp(hero)).level, 13, Look.GOLD, Look.bold)
	l.set_anchors_preset(PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	back.add_child(l)
	pic.add_child(back)

## What a match brought, under its result. `got` is what `Accounts.record` returned, or empty if the match did not count.
static func gains(h: Hud, got: Dictionary) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.DEEP, 10, Look.LINE, 1, 16))
	if got.is_empty():
		p.add_child(Look.label("Testing tools were used, so this match does not count toward your progress.", 17, Look.DIM))
		return p
	var v := stack([], 8)
	p.add_child(v)
	var all: float = got.now - got.before
	var was := Accounts.level(got.before)
	var is_ := Accounts.level(got.now)
	var head := Look.label("", 20, Look.GOLD, Look.bold)
	var b := bar(was.share, Look.GOLD, 14)
	var left := stack([head, b], 5)
	left.size_flags_horizontal = SIZE_EXPAND_FILL
	var m0 := Accounts.mastery(got.hero_before)
	var m1 := Accounts.mastery(got.hero_now)
	var up: String = "Mastery %d with %s" % [m1.level, called(got.hero)] + (", up from %d" % m0.level if m1.level > m0.level else "")
	var right := stack([Look.label(up, 20, Look.INK, Look.bold), bar(m1.share, Color("8fd0ff"), 14)], 5)
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(line([left, right], 30))
	var parts: Array = got.parts.map(func(x): return "%s %d" % [x[0], x[1]])
	if got.feats:
		parts.append("Feats %d" % got.feats.reduce(func(n, f): return n + Feats.LIST[f].xp, 0))
	if got.orders:
		parts.append("Orders %d" % (got.orders.size() * Orders.XP))
	v.add_child(Look.wrap(Look.label(".  ".join(parts), 15, Look.DIM), 640))
	if got.orders:
		v.add_child(line([Look.label("Order%s done" % ("" if got.orders.size() == 1 else "s"), 21, Look.GOOD, Look.title), Look.label(". ".join(got.orders.map(func(o): return Orders.text(o))), 15)], 10))
	for f in got.feats.slice(0, FEW):
		v.add_child(line([Look.label(Feats.LIST[f].name, 21, Look.GOOD, Look.title), Look.label("%s. New title: %s" % [Feats.LIST[f].about, Feats.LIST[f].title], 15)], 10))
	if got.feats.size() > FEW:
		v.add_child(Look.label("and %d more feats. They are all in your profile." % (got.feats.size() - FEW), 15, Look.DIM))
	if Accounts.trouble:
		v.add_child(Look.label(Accounts.trouble, 17, Look.BAD, Look.bold))
	if Accounts.guest():
		v.add_child(line([Look.label("You are playing as a guest. Make an account to keep this.", 17), Look.button("Make an account", func():
			h.main.to_start()
			h.profile_screen("accounts"))]))
	# the bar runs from where it was to where it is now, through every level on the way
	var show := func(x: float):
		var l := Accounts.level(x)
		b.value = l.share
		head.text = "+%s experience. %s, level %d" % [num(x - got.before), Accounts.rank(l.level), l.level]
	show.call(got.before)
	p.ready.connect(func():
		var t := p.create_tween()
		t.tween_interval(0.5)
		t.tween_method(show, got.before, got.now, clampf(all / 400, 0.6, 2.2)).set_trans(Tween.TRANS_SINE)
		if is_.level > was.level:
			t.tween_callback(func(): h.main.sounds.play("level")))
	return p

# ---------------------------------------------------------------- the screen

func _head() -> Control:
	var a := Accounts.now()
	if Accounts.guest():
		return stack([Look.label("Playing as a guest", 44, Look.INK, Look.title), Look.label("What you do is forgotten when the game closes. Make an account below and it is kept, this visit's matches included.", 18, Look.DIM)])
	var l := Accounts.level(a.xp)
	var words := stack([Look.label(a.name, 44, Look.GOLD, Look.title), Look.label(standing(a), 20), bar(l.share, Look.GOLD, 14), Look.label("%s of %s experience to level %d" % [num(l.have), num(l.need), l.level + 1], 15, Look.DIM)], 4)
	words.size_flags_horizontal = SIZE_EXPAND_FILL
	var all := [framed(face(hud, a.crest, Vector2(118, 128)), Look.GOLD, 3), words]
	var played := Accounts.total(a, "played")
	var won := Accounts.total(a, "won")
	for x in [["Matches", num(played)], ["Won", "%d%%" % roundi(100 * won / maxf(1, played))], ["Kills", num(Accounts.total(a, "kills"))], ["Feats", "%d of %d" % [_earned(a), Feats.LIST.size()]], ["Time", long(Accounts.total(a, "time"))]]:
		var n := Look.label(x[1], 28, Look.INK, Look.bold)
		var t := Look.label(x[0], 15, Look.DIM)
		for q in [n, t]:
			q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var s := stack([n, t])
		s.custom_minimum_size.x = 84
		all.append(s)
	return line(all, 22)

func _earned(a: Dictionary) -> int:
	return a.feats.keys().filter(func(f): return Feats.LIST.has(f)).size()

## A table: what stands at the top, how wide each column is, and the rows.
func _table(tops: Array, wide: Array, rows: Array) -> Control:
	var v := stack([], 5)
	v.alignment = BoxContainer.ALIGNMENT_BEGIN
	var cell := func(c: Control, i: int) -> Control:
		c.custom_minimum_size.x = wide[i]
		c.size_flags_vertical = SIZE_SHRINK_CENTER
		return c
	var head := []
	for i in tops.size():
		head.append(cell.call(Look.label(tops[i], 15, Look.DIM), i))
	var top := line(head, 14)
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", 12)
	m.add_child(top)
	v.add_child(m)
	for r in rows:
		var cells := []
		for i in r.size():
			cells.append(cell.call(r[i], i))
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", Look.flat(Color("20362b"), 8, Color.TRANSPARENT, 0, 12))
		p.add_child(line(cells, 14))
		v.add_child(p)
	return v

func _orders() -> Control:
	var v := stack([Look.label("Three at a time. Each gives %d experience when it is done, and another takes its place. They wait for as long as you like." % Orders.XP, 18, Look.DIM)], 12)
	v.alignment = BoxContainer.ALIGNMENT_BEGIN
	var all := Accounts.orders()
	for i in all.size():
		var o: Dictionary = all[i]
		var words := stack([Look.label(Orders.text(o), 27, Look.INK, Look.title), line([_wide(bar(o.have / o.n, Look.GOLD, 12)), Look.label("%s of %s" % [num(o.have), num(o.n)], 16, Look.DIM)])], 8)
		words.size_flags_horizontal = SIZE_EXPAND_FILL
		var b := Look.button("Another one", func():
			Accounts.swap_order(i)
			paint.call_deferred())
		b.size_flags_vertical = SIZE_SHRINK_CENTER
		b.tooltip_text = "Gives you a different order. What you have done for this one is lost."
		var p := PanelContainer.new()
		p.custom_minimum_size.y = 104
		p.add_theme_stylebox_override("panel", Look.flat(Color("20362b"), 10, Look.LINE, 1, 18))
		p.add_child(line(([framed(face(hud, o.hero, Vector2(62, 68)), Look.LINE)] if o.hero else []) + [words, b], 20))
		v.add_child(p)
	return v

func _heroes() -> Control:
	var a := Accounts.now()
	var ids := Data.HEROES.keys()
	ids.sort_custom(func(x, y): return Accounts.hero_xp(x) > Accounts.hero_xp(y) or Accounts.hero_xp(x) == Accounts.hero_xp(y) and Data.HEROES.keys().find(x) < Data.HEROES.keys().find(y))
	var rows := []
	for id in ids:
		var h: Dictionary = a.heroes.get(id, Accounts.HERO)
		var some: bool = h.played > 0
		var m := Accounts.mastery(h.xp)
		var each := maxf(1, h.played)
		var row := [framed(face(hud, id, Vector2(44, 44)), Look.LINE), Look.label(called(id), 26, Look.INK if some else Look.DIM, Look.title),
			stack([Look.label("Mastery %d" % m.level if some else "Not played yet", 16, Look.GOLD if some else Look.DIM, Look.bold), bar(m.share if some else 0.0, Look.GOLD)], 3)]
		for t in [num(h.played), "%d%%" % roundi(100 * h.won / each), "%.1f / %.1f / %.1f" % [h.kills / each, h.deaths / each, h.assists / each], num(h.most_kills), "%d%%" % roundi(100 * h.landed / h.thrown) if h.thrown > 0 else "-", num(h.healed), long(h.time)]:
			row.append(Look.label(t if some else "-", 18, Look.INK if some else Look.DIM))
		rows.append(row)
	return _table(["", "", "", "Matches", "Won", "Kills, deaths, assists", "Most kills", "Skillshots", "Healed", "Time"], [54, 150, 200, 70, 60, 170, 80, 80, 80, 110], rows)

func _feats() -> Control:
	var a := Accounts.now()
	var g := GridContainer.new()
	g.columns = 3
	for k in ["h_separation", "v_separation"]:
		g.add_theme_constant_override(k, 10)
	var ids := Feats.LIST.keys()
	var wide := (WIDE - 20 - 16) / 3
	for id in ids.filter(func(x): return a.feats.has(x)) + ids.filter(func(x): return not a.feats.has(x)):
		var f: Dictionary = Feats.LIST[id]
		var got: bool = a.feats.has(id)
		var p := PanelContainer.new()
		p.custom_minimum_size = Vector2(wide, 132)
		p.add_theme_stylebox_override("panel", Look.flat(Color("2a4033") if got else Look.DEEP, 10, Look.GOLD if got else Look.LINE, 2 if got else 1, 14))
		var v := stack([Look.label(f.name, 24, Look.GOLD if got else Look.INK, Look.title), Look.wrap(Look.label(f.about, 16, Look.INK if got else Look.DIM), wide - 30)], 3)
		v.alignment = BoxContainer.ALIGNMENT_BEGIN
		p.add_child(v)
		var gap := Control.new()
		gap.size_flags_vertical = SIZE_EXPAND_FILL
		v.add_child(gap)
		if got:
			var on: bool = a.title == id
			var b := chosen(Look.button("Called %s" % f.title if on else "Be called %s" % f.title, func():
				Accounts.set_title("" if on else id)
				paint.call_deferred()), on)
			b.add_theme_font_size_override("font_size", 16)
			v.add_child(b)
		else:
			if f.has("total"):
				var have := Accounts.total(a, f.total)
				v.add_child(line([_wide(bar(have / Feats.need(id), Look.DIM)), Look.label("%s of %s" % [num(have), num(Feats.need(id))], 15, Look.DIM)]))
			v.add_child(Look.label("%s experience and the title %s" % [num(f.xp), f.title], 15, Look.DIM))
		g.add_child(p)
	return g

func _wide(c: Control) -> Control:
	c.size_flags_horizontal = SIZE_EXPAND_FILL
	c.size_flags_vertical = SIZE_SHRINK_CENTER
	return c

func _matches() -> Control:
	var a := Accounts.now()
	if a.matches.is_empty():
		return Look.label("No matches yet. One counts once a throne has fallen.", 20, Look.DIM)
	var rows := []
	for m in a.matches:
		rows.append([framed(face(hud, m.hero, Vector2(44, 44)), Look.LINE), Look.label(called(m.hero), 24, Look.INK, Look.title), Look.label("Victory" if m.won else "Defeat", 19, Look.GOOD if m.won else Look.BAD, Look.bold)]
			+ [str(int(m.level)), "%d / %d / %d" % [m.kills, m.deaths, m.assists], "%d a side" % m.size, "With friends" if m.friends else str(m.skill).capitalize(), "%d:%02d" % [int(m.time / 60), int(m.time) % 60], "+" + num(m.xp), date(m.at)].map(func(t): return Look.label(t, 18)))
	return _table(["", "", "", "Level", "Kills, deaths, assists", "", "Against", "Lasted", "Experience", "When"], [48, 150, 90, 50, 170, 90, 110, 70, 90, 180], rows)

func _accounts() -> Control:
	var v := stack([], 12)
	v.alignment = BoxContainer.ALIGNMENT_BEGIN
	var a := Accounts.now()
	if Accounts.trouble:
		v.add_child(Look.label(Accounts.trouble, 18, Look.BAD, Look.bold))
	var others := Accounts.all()
	if others:
		v.add_child(Look.label("On this computer", 27, Look.INK, Look.title))
	for o in others:
		var words := stack([Look.label(o.name, 24, Look.GOLD if o.id == a.id else Look.INK, Look.title), Look.label("%s. %s matches, made %s" % [standing(o), num(Accounts.total(o, "played")), date(o.made, false)], 15, Look.DIM)])
		words.size_flags_horizontal = SIZE_EXPAND_FILL
		var row := [framed(face(hud, o.crest, Vector2(48, 52)), Look.LINE), words]
		if o.id == a.id:
			row.append(Look.label("Playing now", 17, Look.GOLD, Look.bold))
			row.append(Look.button("Play as a guest", func():
				Accounts.leave()
				show_tab.call_deferred("accounts")))
		else:
			row.append(Look.button("Play as %s" % o.name, func():
				if Accounts.choose(o.id):
					hud.main.take_likes()
				paint.call_deferred()))
		row.append(Look.button("Delete for good?" if sure == o.id else "Delete", func():
			if sure == o.id:
				Accounts.remove(o.id)
				sure = ""
			else:
				sure = o.id
			paint.call_deferred()))
		if sure == o.id:
			row[-1].add_theme_color_override("font_color", Look.BAD)
		for b in row.slice(2):
			b.size_flags_vertical = SIZE_SHRINK_CENTER
		v.add_child(line(row))
	if not Accounts.guest():
		v.add_child(Look.label("Your name and picture", 27, Look.INK, Look.title))
		v.add_child(_name_row(a.name, "Rename", func(s):
			Accounts.rename(s)
			paint.call_deferred()))
		v.add_child(_crests(a.crest, func(id):
			Accounts.set_crest(id)
			paint.call_deferred()))
	v.add_child(Look.label("Make an account" if Accounts.guest() else "Make another account", 27, Look.INK, Look.title))
	v.add_child(_name_row(typed, "Make it", func(s):
		typed = s
		if Accounts.create(s, crest):
			typed = ""
			hud.main.take_likes()
			tab = "orders"
		paint.call_deferred(), true))
	v.add_child(_crests(crest, func(id):
		crest = id
		paint.call_deferred()))
	var note := "Accounts are files on this computer. They have no password, and nothing is sent anywhere."
	if OS.has_feature("web"):
		note = "Accounts are kept by this browser. Clearing its data deletes them. They have no password, and nothing is sent anywhere."
	v.add_child(Look.label(note, 16, Look.DIM))
	if others and Accounts.saving and not OS.has_feature("web"):
		var b := Look.button("Show the files", func(): OS.shell_show_in_file_manager(ProjectSettings.globalize_path(Accounts.folder)))
		b.size_flags_horizontal = SIZE_SHRINK_BEGIN
		b.tooltip_text = "To take an account to another computer, copy its .json file into the same folder there."
		v.add_child(b)
	return v

## A box to type a name in, with a button beside it. Enter does the same as the button.
func _name_row(text: String, what: String, f: Callable, first := false) -> Control:
	var e := LineEdit.new()
	e.text = text
	e.max_length = Accounts.NAME
	e.placeholder_text = "Name"
	e.custom_minimum_size = Vector2(300, 42)
	e.add_theme_stylebox_override("normal", Look.flat(Look.DEEP, 8, Look.LINE, 1, 12))
	e.add_theme_stylebox_override("focus", Look.flat(Color.TRANSPARENT, 8, Look.GOLD, 2, 12))
	e.add_theme_color_override("font_color", Look.INK)
	e.add_theme_font_size_override("font_size", 20)
	e.text_submitted.connect(f)
	if first:
		e.text_changed.connect(func(s): typed = s)  # picking a picture paints the screen again
		if Accounts.guest():
			e.ready.connect(func():
				e.grab_focus()
				e.caret_column = e.text.length())
	return line([e, Look.button(what, func(): f.call(e.text), first and Accounts.guest())])

func _crests(on: String, f: Callable) -> Control:
	var row := HFlowContainer.new()
	row.add_theme_constant_override("h_separation", 8)
	row.add_theme_constant_override("v_separation", 8)
	for id in Data.HEROES:
		var p := framed(face(hud, id, Vector2(62, 68)), Look.GOLD if id == on else Look.LINE, 3)
		p.mouse_filter = MOUSE_FILTER_STOP
		p.mouse_default_cursor_shape = CURSOR_POINTING_HAND
		p.tooltip_text = called(id)
		p.gui_input.connect(func(e):
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				f.call(id))
		row.add_child(p)
	return row
