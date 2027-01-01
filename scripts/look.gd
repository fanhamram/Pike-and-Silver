class_name Look
## Colours, fonts and panel styles shared by every menu.

const PANEL := Color("182a21")
const DEEP := Color("0d1712")
const LINE := Color("4b6a56")
const INK := Color("f2eee2")
const DIM := Color("b3c2b2")
const GOLD := Color("f0c14b")
const GOOD := Color("9df07f")
const BAD := Color("ff7a66")
const SHIELD := Color("e6edf2")

static var body: FontFile = preload("res://fonts/AlegreyaSans-Medium.ttf")
static var bold: FontFile = preload("res://fonts/AlegreyaSans-ExtraBold.ttf")
static var title: FontFile = preload("res://fonts/IMFeENrm28P.ttf")

static func flat(c: Color, radius := 8, border := Color.TRANSPARENT, width := 0, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(radius)
	s.border_color = border
	s.set_border_width_all(width)
	s.content_margin_left = pad
	s.content_margin_right = pad
	s.content_margin_top = pad * 0.6
	s.content_margin_bottom = pad * 0.6
	return s

static func theme() -> Theme:
	var t := Theme.new()
	t.default_font = body
	t.default_font_size = 18
	t.set_color("font_color", "Label", INK)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(k, "Button", INK)
	t.set_color("font_disabled_color", "Button", Color(INK, 0.45))
	t.set_stylebox("normal", "Button", flat(Color("2f5040"), 8, LINE, 1, 14))
	t.set_stylebox("hover", "Button", flat(Color("3c6551"), 8, GOLD, 1, 14))
	t.set_stylebox("pressed", "Button", flat(Color("3c6551"), 8, GOLD, 3, 14))
	t.set_stylebox("disabled", "Button", flat(Color("22362b"), 8, Color("35503f"), 1, 14))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_stylebox("panel", "PanelContainer", flat(Color(PANEL, 0.96), 12, LINE, 2, 18))
	return t

static func label(text: String, size := 18, c := INK, f: Font = null) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	if f:
		l.add_theme_font_override("font", f)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func shadowed(l: Label) -> Label:
	l.add_theme_constant_override("outline_size", 7)
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.06, 0.04, 0.9))
	return l

static func wrap(l: Label, width: float) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = width
	return l

static func button(text: String, f: Callable, gold := false) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(f)
	if gold:
		b.add_theme_stylebox_override("normal", flat(GOLD, 8, Color.TRANSPARENT, 0, 26))
		b.add_theme_stylebox_override("hover", flat(Color("ffd873"), 8, Color.TRANSPARENT, 0, 26))
		b.add_theme_stylebox_override("pressed", flat(Color("d9a93e"), 8, Color.TRANSPARENT, 0, 26))
		for k in ["font_color", "font_hover_color", "font_pressed_color"]:
			b.add_theme_color_override(k, Color("241a06"))
		b.add_theme_font_override("font", bold)
		b.add_theme_font_size_override("font_size", 24)
	return b
