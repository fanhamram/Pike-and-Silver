class_name KillFeed
extends VBoxContainer
## Who has just killed whom, in the top right corner: faces and names instead of sentences. What a side takes from the map is listed here too.
## Names are blue for you, white for your side and red for the enemy. A gold frame means that you had a part in it, a red one that it was you who fell.

const STAYS := 8.0         ## seconds until a line begins to fade
const MOST := 5            ## lines at once
const FACE := Vector2(34, 36)
const SMALL := Vector2(24, 26)   ## those who helped
const LONG := 16           ## letters of a name

## The small picture between the two sides of a line.
class Mark:
	extends Control
	var what := ""
	var c := Look.INK

	func _init(w: String, tint: Color) -> void:
		what = w
		c = tint
		custom_minimum_size = Vector2(28, 28)
		size_flags_vertical = SIZE_SHRINK_CENTER
		mouse_filter = MOUSE_FILTER_IGNORE

	func _shape(points: Array) -> void:
		var p := PackedVector2Array()
		for q in points:
			p.append(size / 2 + q)
		draw_colored_polygon(p, c)
		p.append(p[0])
		draw_polyline(p, c, 1.0, true)

	func _draw() -> void:
		var m := size / 2
		match what:
			"kill":      # two crossed swords
				for s in [-1.0, 1.0]:
					var d := Vector2(s * 0.707, -0.707)
					var o := Vector2(d.y, -d.x)
					draw_line(m - d * 5, m + d * 11, c, 3.0, true)
					draw_line(m - d * 5 - o * 4.5, m - d * 5 + o * 4.5, c, 2.4, true)
					draw_line(m - d * 5, m - d * 10.5, c, 2.4, true)
			"lost":      # a skull: nobody is to be thanked for it
				draw_circle(m + Vector2(0, -2), 8.5, c, true, -1, true)
				draw_rect(Rect2(m + Vector2(-4.5, 4), Vector2(9, 6)), c)
				for s in [-1, 1]:
					draw_circle(m + Vector2(3.4 * s, -1.5), 2.3, Look.DEEP, true, -1, true)
					draw_line(m + Vector2(1.6 * s, 6.5), m + Vector2(1.6 * s, 10), Look.DEEP, 1.2)
			"back":      # up again
				_shape([Vector2(0, -10), Vector2(8, -1), Vector2(3, -1), Vector2(3, 9), Vector2(-3, 9), Vector2(-3, -1), Vector2(-8, -1)])
			"urn":
				_shape([Vector2(-3, -10), Vector2(3, -10), Vector2(2.2, -6.5), Vector2(7, -1.5), Vector2(6, 4), Vector2(2.4, 8), Vector2(3.6, 10), Vector2(-3.6, 10), Vector2(-2.4, 8), Vector2(-6, 4), Vector2(-7, -1.5), Vector2(-2.2, -6.5)])
			"ship":
				_shape([Vector2(-11, 3), Vector2(11, 3), Vector2(6, 9), Vector2(-6, 9)])
				_shape([Vector2(0, -11), Vector2(9, 0), Vector2(0, 0)])

var hud: Hud

func _init(h: Hud) -> void:
	hud = h
	alignment = BoxContainer.ALIGNMENT_BEGIN
	add_theme_constant_override("separation", 5)
	mouse_filter = MOUSE_FILTER_IGNORE

func clear() -> void:
	for l in get_children():
		l.free()

## A hero fell. by: who gets the kill, -1 if nobody does. helpers: the others who had a part in it.
func slain(e: Dictionary) -> void:
	var me := hud.main.me
	var edge := Look.BAD if e.id == me.id else Look.GOLD if e.by == me.id or me.id in e.helpers else Look.LINE
	_line(_who(e.by, e.helpers), Mark.new("kill" if e.by >= 0 else "lost", Look.INK), _who(e.id), edge)

func raised(e: Dictionary) -> void:
	var own: bool = e.by == e.id   # he brought himself back
	_line(_who(-1 if own else e.by), Mark.new("back", Growths.MINT), _who(e.id), Look.GOLD if hud.main.me.id in [e.by, e.id] else Look.LINE)

## A side took something. by: the hero who did it, -1 if it was no hero. tint: the colour of what was taken, if it has its own.
func taken(team: int, by: int, mark: String, what: String, tint := Color.TRANSPARENT) -> void:
	var foe := Sides.foe(team)
	var left := _who(by)
	if by < 0:
		left.append(_word("The enemy" if foe else "Your side", Marks.THEIRS if foe else Marks.OURS))
	var c := tint if tint.a > 0 else Marks.OURS if foe else Marks.THEIRS   # it belonged to the others
	_line(left, Mark.new(mark, Look.INK if mark == "kill" else c), [_word(what, c)], Look.GOLD if by == hud.main.me.id else Look.LINE)

func _colour(h: Unit) -> Color:
	return Sides.area(h.team, h.id)

func _word(s: String, c: Color) -> Label:
	var l := Look.shadowed(Look.label(s if s.length() <= LONG + 12 else s.left(LONG + 11) + "…", 17, c, Look.bold))
	l.add_theme_constant_override("outline_size", 4)
	l.size_flags_vertical = SIZE_SHRINK_CENTER
	return l

## A hero's face and name, and the faces of those who helped.
func _who(id: int, helpers := []) -> Array[Control]:
	var out: Array[Control] = []
	for h in hud.main.g.heroes:
		if h.id == id:
			var n := h.player if h.player else h.name
			out = [_face(h, FACE), _word(n if n.length() <= LONG else n.left(LONG - 1) + "…", _colour(h))]
	for h in hud.main.g.heroes:
		if h.id in helpers:
			out.append(_face(h, SMALL))
	return out

func _face(h: Unit, s: Vector2) -> Control:
	var p := PanelContainer.new()
	var b := Look.flat(Look.DEEP, 4, _colour(h), 2)
	b.set_content_margin_all(2)
	p.add_theme_stylebox_override("panel", b)
	p.size_flags_vertical = SIZE_SHRINK_CENTER
	p.mouse_filter = MOUSE_FILTER_IGNORE
	var t := TextureRect.new()
	t.texture = hud.faces.get(h.sub)
	t.custom_minimum_size = s
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = MOUSE_FILTER_IGNORE
	p.add_child(t)
	return p

func _line(left: Array[Control], mark: Control, right: Array[Control], edge: Color) -> void:
	var p := PanelContainer.new()
	var box := Look.flat(Color(Look.PANEL, 0.88), 7, edge, 1 if edge == Look.LINE else 2, 7)
	box.content_margin_top = 3
	box.content_margin_bottom = 3
	p.add_theme_stylebox_override("panel", box)
	p.size_flags_horizontal = SIZE_SHRINK_END
	p.mouse_filter = MOUSE_FILTER_IGNORE
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = MOUSE_FILTER_IGNORE
	for c in left + [mark] + right:
		row.add_child(c)
	p.add_child(row)
	add_child(p)
	if get_child_count() > MOST:
		get_child(0).free()
	var fade := p.create_tween()
	fade.tween_interval(STAYS)
	fade.tween_property(p, "modulate:a", 0.0, 0.6)
	fade.tween_callback(p.queue_free)
