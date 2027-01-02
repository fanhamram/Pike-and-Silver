class_name ItemIcon
## The pictures of the items, ui/items/<id>.png, and the frame they sit in. sculpt/icons.gd makes the pictures.

static func of(id: String) -> Texture2D:
	var at := "res://ui/items/%s.png" % id
	return load(at) if ResourceLoader.exists(at) else null

## An item in a frame of its category's colour, with a dot for each step it has been built up. One with no picture yet shows its first letters.
static func framed(id: String, size: float, radius := 5) -> Panel:
	var tint: Color = Data.CAT_COLOR[Data.ITEMS[id].cat]
	var box := Panel.new()
	box.custom_minimum_size = Vector2(size, size)
	box.size = box.custom_minimum_size
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_theme_stylebox_override("panel", Look.flat(tint.darkened(0.55), radius, Color.TRANSPARENT, 0, 0))
	var pic := of(id)
	if pic:
		var t := TextureRect.new()
		t.texture = pic
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_fill(t, 1)
		box.add_child(t)
	else:
		var short := ""
		for w in Data.ITEMS[id].name.split(" ").slice(0, 2):
			short += w[0]
		var l := Look.label(short, int(size * 0.36), Look.INK, Look.bold)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_fill(l)
		box.add_child(l)
	var rim := Panel.new()
	var style := Look.flat(Color.TRANSPARENT, radius, tint, 2, 0)
	style.draw_center = false
	rim.add_theme_stylebox_override("panel", style)
	_fill(rim)
	box.add_child(rim)
	if size >= 36:
		for k in Data.tier(id):
			var dot := Panel.new()
			dot.add_theme_stylebox_override("panel", Look.flat(tint.lightened(0.45), 3, Color("10170f"), 1, 0))
			dot.size = Vector2(7, 7)
			dot.position = Vector2(4 + k * 7, size - 11)
			dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
			box.add_child(dot)
	return box

static func _fill(c: Control, inset := 0.0) -> void:
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.offset_left = inset
	c.offset_top = inset
	c.offset_right = -inset
	c.offset_bottom = -inset
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
