class_name Herald
extends Control
## Announces killstreaks to the whole match: the hero leans out of a burning frame at the left edge of the screen and strikes a pose,
## beside a pennant with what the streak is called. How many kills it takes, and the names, are `STREAK` in scripts/data.gd.
## It reads the "slain" events alone, so it works the same on a friend's computer.

const STAYS := 3.8          ## seconds that one stands there
const SLIDE := 0.34         ## and how long it takes to come in, and to go
const AT := Vector2(0, 168) ## where it stands, from the top left corner of the screen
const FRAME := Rect2(50, 60, 142, 152)
const BUST := Vector2(286, 226)   ## the picture of the hero, which is larger than the frame and stands on its lower edge
const WIDE := 1.02
const PENNANT := Rect2(176, 96, 0, 92)   ## as long as what is written on it needs
const MOST := 3             ## how many may wait for their turn

var hud: Hud
var card := Control.new()
var halo := Halo.new()
var back := ColorRect.new()
var hero := Portrait.new()
var title := Look.shadowed(Look.label("", 45, Look.INK, Look.title))
var who := Look.shadowed(Look.label("", 21, Look.INK, Look.bold))
var waiting: Array[Dictionary] = []   ## { id, n }
var now := {}
var t := 0.0
var edge := Look.GOLD
var long := 300.0           ## how long the pennant is

func _init(h: Hud) -> void:
	hud = h
	mouse_filter = MOUSE_FILTER_IGNORE
	position = AT
	visible = false
	card.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(card)
	card.draw.connect(_pennant)
	for c in [halo, back, halo.front]:
		c.position = FRAME.position
		c.size = FRAME.size
		c.mouse_filter = MOUSE_FILTER_IGNORE
	back.material = ShaderMaterial.new()
	back.material.shader = preload("res://shaders/blaze.gdshader")
	back.material.set_shader_parameter("power", 1.0)
	hero.size = BUST
	hero.position = Vector2(FRAME.get_center().x - BUST.x / 2, FRAME.end.y - BUST.y - 1)
	hero.wide = WIDE * BUST.y / 190.0
	hero.material = ShaderMaterial.new()
	hero.material.shader = preload("res://shaders/bust.gdshader")
	hero.material.set_shader_parameter("sides", Vector2(0.5 - (FRAME.size.x / 2 - 1.5) / BUST.x, 0.5 + (FRAME.size.x / 2 - 1.5) / BUST.x))
	hero.material.set_shader_parameter("above", 1 - FRAME.size.y * 0.62 / BUST.y)
	for c in [halo, back, hero, halo.front, title, who]:
		card.add_child(c)
	title.position = PENNANT.position + Vector2(36, 2)
	who.position = PENNANT.position + Vector2(38, 55)

## A cavalry pennant with two tails, darkest where the words are.
func _pennant() -> void:
	var r := PENNANT
	r.size.x = long
	var notch := Vector2(r.end.x - 34, r.get_center().y)
	var p := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), notch, r.end, Vector2(r.position.x, r.end.y)])
	var dark := Color(Look.PANEL, 0.94)
	card.draw_polygon(p, PackedColorArray([dark, Color(dark, 0.80), Color(dark, 0.86), Color(dark, 0.80), dark]))
	for l in [[p[0], p[1]], [p[1], p[2]], [p[2], p[3]], [p[3], p[4]]]:
		card.draw_line(l[0], l[1], edge, 2.0, true)
	for y in [r.position.y + 5, r.end.y - 5]:
		card.draw_line(Vector2(r.position.x, y), Vector2(r.end.x - 9, y), Color(edge, 0.35), 1.0, true)

func clear() -> void:
	waiting.clear()
	now = {}
	visible = false
	halo.out()
	hero.forget()

## What a streak of so many kills is called, or "" while it is none.
static func called(n: int) -> String:
	var names: Array = Data.STREAK.names
	return names[mini(n - int(Data.STREAK.from), names.size() - 1)] if n >= Data.STREAK.from else ""

## Somebody has killed another hero. n: how many that makes without dying.
func slain(by: int, n: int) -> void:
	var h := _of(by)
	if h == null:
		return
	if n == Data.STREAK.from - 1:
		hero.expect(h)
	if called(n) == "":
		return
	waiting = waiting.filter(func(w): return w.id != by)
	waiting.append({ id = by, n = n })
	if waiting.size() > MOST:  # a great battle: the player's own is never left out
		for i in waiting.size():
			if waiting[i].id != hud.main.me.id:
				waiting.remove_at(i)
				break

func _of(id: int) -> Unit:
	for h in hud.main.g.heroes:
		if h.id == id:
			return h
	return null

func _show(w: Dictionary) -> void:
	var same: bool = not now.is_empty() and now.id == w.id
	var h := _of(w.id)
	now = w
	t = SLIDE if same else 0.0
	visible = true
	halo.of(h)
	halo.power = 0.3
	halo.want = Halo.height(w.n)
	halo.flare()
	edge = halo.tint
	back.material.set_shader_parameter("tint", halo.tint)
	hero.of(h)
	hero.power = 0.15 + 0.2 * halo.want
	hero.strike(STAYS + 1)
	hero._cut()
	title.text = called(w.n)
	title.add_theme_color_override("font_color", halo.tint.lerp(Color.WHITE, 0.62))
	var n := h.player if h.player else h.name
	who.text = "%s, %d kills" % [n if n.length() <= KillFeed.LONG else n.left(KillFeed.LONG - 1) + "…", w.n]
	who.add_theme_color_override("font_color", Sides.area(h.team, h.id))
	long = maxf(title.get_minimum_size().x, who.get_minimum_size().x) + 36 + 62
	card.queue_redraw()
	var step: int = mini(w.n - int(Data.STREAK.from), Data.STREAK.names.size() - 1)
	hud.main.sounds.play("dread" if Sides.foe(h.team) else "streak", 1.0 if w.id == hud.main.me.id else 0.7, pow(2, step / 12.0))

func _process(dt: float) -> void:
	if hud.main.still() or hud.main.ended:
		return
	if waiting and (now.is_empty() or waiting[0].id == now.id):
		_show(waiting.pop_front())
	if now.is_empty():
		return
	t += dt
	var gone := t - SLIDE - (STAYS if waiting.is_empty() else STAYS * 0.6)
	if gone > SLIDE:
		now = {}
		visible = false
		halo.out()
		return
	var k := minf(t / SLIDE, 1) - 1
	card.position.x = -620 * (ease(gone / SLIDE, 2.2) if gone > 0 else -(k * k * (2.4 * k + 1.4)))   # it swings in a little too far, and back
