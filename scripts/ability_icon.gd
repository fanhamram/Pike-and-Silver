class_name AbilityIcon
## The pictures of the abilities. sculpt/icons.gd paints them: ui/abilities/<hero>_<key>.png, with `innate` for the passive they always have, and recall.png.
## The older white line drawings are still there as ui/<hero>_<key>.svg. They show when PAINTED is false, and for an ability nobody has painted yet.

const PAINTED := true      ## false brings all the line drawings back
const ROUND := 0.5         ## as `corner`: a circle

static var kept := {}      ## once loaded they stay, so that Wolfe turns into a wolf without a hitch

static func painting(hero: String, key: String) -> Texture2D:
	return _kept("res://ui/abilities/%s.png" % _name(hero, key)) if PAINTED else null

## The painting, or else the line drawing. null for an ability that has neither.
static func of(hero: String, key: String) -> Texture2D:
	var t := painting(hero, key)
	return t if t else _kept("res://ui/%s.svg" % _name(hero, key))

static func _name(hero: String, key: String) -> String:
	return (hero + "_" + key if hero else key).to_lower()

static func _kept(at: String) -> Texture2D:
	if not at in kept:
		kept[at] = load(at) if ResourceLoader.exists(at) else null
	return kept[at]

## Shows an ability in `t`. `corner` is how round a painting's corners are, as a share of its side; a line drawing has none.
static func show(t: TextureRect, hero: String, key: String, corner := 0.13) -> void:
	t.texture = of(hero, key)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.material = ItemIcon._rounded(corner) if painting(hero, key) else null

static func square(hero: String, key: String, size: float) -> TextureRect:
	var t := TextureRect.new()
	t.custom_minimum_size = Vector2(size, size)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	show(t, hero, key)
	return t

## On an ability's button a painting fills the whole width, under the button's letter and its numbers. A line drawing is the button's own icon.
static func put(b: Button, hero: String, key: String) -> void:
	var t: TextureRect = b.get_node_or_null("Painting")
	if not t:
		t = TextureRect.new()
		t.name = "Painting"
		t.position = Vector2(1, 1)
		b.add_child(t)
		b.move_child(t, 0)
	t.visible = painting(hero, key) != null
	b.icon = null if t.visible else of(hero, key)
	if t.visible:
		show(t, hero, key)
		t.size = Vector2.ONE * (b.custom_minimum_size.x - 2)

## How a passive's picture is tinted. `full` is when it is ready or at work, `covered` when a number stands on it.
static func lit(drawing: Texture2D, full: bool, covered: bool) -> Color:
	if drawing is CompressedTexture2D and drawing.resource_path.ends_with(".png"):
		return Color(0.42, 0.42, 0.42) if covered else Color.WHITE
	return Color(1, 1, 1, 0.45) if covered else Look.GOLD if full else Color.WHITE
