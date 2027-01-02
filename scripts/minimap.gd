class_name Minimap
extends Control
## Hold to look somewhere, right-click to walk there.

signal looked(p: Vector2)
signal let_go
signal sent(p: Vector2)

var world: World
var way := -1  ## the lane to point out, or -1
var pic := TextureRect.new()
var marks := Control.new()
var lid := 0.0  ## how far it is covered: a blinded player has no map

func _init() -> void:
	custom_minimum_size = Vector2(250, 250)
	clip_contents = true
	for c in [pic, marks]:
		c.set_anchors_preset(PRESET_FULL_RECT)
		c.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(c)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	marks.draw.connect(_marks)

func setup(w: World) -> void:
	world = w
	pic.texture = w.map_tex
	pic.material = ShaderMaterial.new()
	pic.material.shader = preload("res://shaders/minimap.gdshader")
	pic.material.set_shader_parameter("sight", w.sight.get_texture())

func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouse):
		return
	accept_event()
	if shut():
		return
	var p: Vector2 = (e.position / size).clamp(Vector2.ZERO, Vector2.ONE) * GameMap.SIZE
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			sent.emit(p)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				looked.emit(p)
			else:
				let_go.emit()
	elif e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		looked.emit(p)

## The place on the map under the cursor, or INF when the cursor is somewhere else.
func spot() -> Vector2:
	var p := get_local_mouse_position() / size
	return p * GameMap.SIZE if Rect2(0, 0, 1, 1).has_point(p) and is_visible_in_tree() and not shut() else Vector2.INF

func shut() -> bool:
	return world != null and world.me != null and not world.me.dead and world.me.blind_t > 0

func _process(dt: float) -> void:
	lid = move_toward(lid, 1.0 if shut() else 0.0, dt * (12.0 if shut() else 7.0))

## A closed eye where the map was.
func _lid() -> void:
	marks.draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.025, 0.05, 0.98 * lid))
	var c := Color(Sides.of(1 - world.me.team, Powder.LIGHT), lid)
	var mid := size / 2
	var brow := PackedVector2Array()
	for i in 21:
		var x := (i - 10) / 10.0
		brow.append(mid + Vector2(x * 58, 20 * (1 - x * x) - 6))
	marks.draw_polyline(brow, c, 6, true)
	for i in 5:
		var x := (i - 2) * 0.42
		var p := mid + Vector2(x * 58, 20 * (1 - x * x) - 6)
		marks.draw_line(p + Vector2(x * 4, 4), p + Vector2(x * 17, 23 - 5 * absf(x)), c, 6, true)

func _marks() -> void:
	if world == null or world.me == null:
		return
	if lid >= 1:
		_lid()
		return
	var g := world.g
	var me := world.me
	var k := size.x / GameMap.SIZE
	var own := Color("6db8ff")
	var foe := Color("ff5a45")
	var dark := Color("0a120d")
	var dot := func(p: Vector2, r: float, c: Color) -> void:
		marks.draw_circle(p * k, r + 1.2, dark)
		marks.draw_circle(p * k, r, c)
	var square := func(p: Vector2, r: float, c: Color) -> void:
		marks.draw_rect(Rect2(p * k - Vector2.ONE * (r + 1.2), Vector2.ONE * 2 * (r + 1.2)), dark)
		marks.draw_rect(Rect2(p * k - Vector2.ONE * r, Vector2.ONE * 2 * r), c)
	if way >= 0:
		var road := PackedVector2Array()
		for i in range(0, GameMap.lanes[way].size(), 4):
			road.append(GameMap.lanes[way][i] * k)
		marks.draw_polyline(road, dark, 6, true)
		marks.draw_polyline(road, Look.GOLD, 3.5, true)
	for s in [[GameMap.HOME[me.team], Overlay.CROSS, Look.GOOD], [GameMap.MARKET[me.team], Overlay.PURSE, Look.GOLD], [GameMap.SHOPS[0], Overlay.PURSE, Look.GOLD], [GameMap.SHOPS[1], Overlay.PURSE, Look.GOLD]]:   # where you heal and where you shop
		marks.draw_circle(s[0] * k, 8.5, s[2])
		marks.draw_circle(s[0] * k, 7.3, dark)
		marks.draw_texture_rect(s[1], Rect2(s[0] * k - Vector2.ONE * 5.5, Vector2.ONE * 11), false)
	for c in g.camps:
		var left: float = c.at - g.t
		if c.alive:
			dot.call(c.pos, 2.6, Look.GOOD)
		elif left <= Data.RULES.camp_timer_shown:
			var s := str(ceili(left))
			var at: Vector2 = c.pos * k + Vector2(-Look.bold.get_string_size(s, 0, -1, 13).x / 2, 5)
			marks.draw_string_outline(Look.bold, at, s, 0, -1, 13, 4, dark)
			marks.draw_string(Look.bold, at, s, 0, -1, 13)
	_current(k)
	_ashes(k)
	_rings(k, dark)
	_fires(k, dark)
	_coil(k, dark)
	_altars(k, dark)
	for z in g.zones:
		if z.look == "ship":
			_ship(z, k, dark)
	for u in g.units:
		if u.dead or not g.sees(me.team, u):  # what the others see is on it even while smoke hides it from you
			continue
		var c := own if u.team == me.team else foe
		if u.sub == "turret":
			square.call(u.pos, 2.0, c)
		elif u.kind == "troop":
			marks.draw_circle(u.pos * k, 1.5, c)
		elif u.sub == "circle":
			dot.call(u.pos, 3.4, c)
		elif u.kind == "struct":
			square.call(u.pos, { tower1 = 2.6, tower2 = 3.2, banner = 2.6, guardian = 4.0, throne = 5.0 }[u.sub], c)
	for h in g.heroes:
		if not h.dead and g.sees(me.team, h):
			dot.call(h.pos, 5.0, Look.GOOD if h == me else own if h.team == me.team else foe)
			marks.draw_arc(h.pos * k, 5.6, 0, TAU, 14, Color.WHITE, 1.5)
	_urn(k, dark)
	for c in world.calls:
		var s := fposmod(c.l, 1.0)
		marks.draw_arc(c.pos * k, 6 + 14 * s, 0, TAU, 24, Color(dark, minf(1, c.l)), 4.5, true)
		marks.draw_arc(c.pos * k, 6 + 14 * s, 0, TAU, 24, Color(Look.GOLD, minf(1, c.l)), 2.5, true)
	var v := get_viewport_rect().size
	var q := PackedVector2Array()
	for p in [Vector2.ZERO, Vector2(v.x, 0), v, Vector2(0, v.y), Vector2.ZERO]:
		q.append(world.ground_at(p) * k)
	marks.draw_polyline(q, Color(1, 1, 1, 0.85), 1)
	if lid > 0:
		_lid()

## Brush that has burnt down, and where lightning is about to strike.
func _ashes(k: float) -> void:
	for z in world.g.zones:
		if z.look == "bolt":
			marks.draw_circle(z.pos * k, 3.5 + 2.5 * absf(sin(world.clock * 8)), Color(1, 0.85, 0.4, 0.9))
		elif z.look == "wildfire":
			var hot: bool = z.dur - z.t < Data.WILDFIRE.burns
			var c := Color("ff8a3a") if hot else Color(Color("1c1512"), clampf(z.t / Data.WILDFIRE.grows, 0, 1))
			var b: Dictionary = GameMap.brush[z.strip]
			if b.has("r"):
				marks.draw_arc(b.c * k, b.r * k, b.turn, b.turn + TAU / GameMap.RING_PARTS, 9, c, 4.5)
			else:
				var d: Vector2 = (b.b - b.a).normalized() * GameMap.BRUSH_R
				marks.draw_line((b.a - d) * k, (b.b + d) * k, c, 4.5)

## The rings of standing stones: pale by day, alight while they are open, and beating while somebody is crossing.
func _rings(k: float, dark: Color) -> void:
	var open := Hours.is_night(world.g.t)
	var busy := world.g.zones.any(func(z): return z.look == "crossing")
	var r := 6.5 + (1.8 * absf(sin(world.clock * 7)) if busy else 0.0)
	var c: Color = Data.RING.c if open else Color("b9b2aa")
	for p in GameMap.rings:
		for i in 8:
			marks.draw_circle(p * k + Vector2.from_angle(TAU * (i + 0.5) / 8) * r, 2.6, dark)
		for i in 8:
			marks.draw_circle(p * k + Vector2.from_angle(TAU * (i + 0.5) / 8) * r, 1.6, c)
		if open:
			marks.draw_circle(p * k, 2.4, c)

## The towers of the signal fires, with a flame in the color of the side that lit it, and how far that side sees from there.
func _fires(k: float, dark: Color) -> void:
	for n in GameMap.beacons.size():
		var p := GameMap.beacons[n] * k
		var z := Beacons.at(world.g, n)
		var side: int = z.team if z else -1
		var c := Color("a59c8c") if side < 0 else Color("ff5a45") if Sides.foe(side) else Color("6db8ff")
		if side >= 0:
			marks.draw_arc(p, Data.BEACON.sees * k, 0, TAU, 40, Color(c, 0.28 * clampf(z.t / 8, 0, 1)), 1.2, true)
		var s := 1.0 + (0.3 * absf(sin(world.clock * 7)) if z and z.held > 0 else 0.0)
		var base := PackedVector2Array([Vector2(-3.4, 6), Vector2(-2.2, 0), Vector2(2.2, 0), Vector2(3.4, 6)])
		var fire := PackedVector2Array([Vector2(-3.6, -1), Vector2(-3.2, -4), Vector2(-1.4, -5.6), Vector2(0.4, -9), Vector2(2.6, -5.4), Vector2(3.6, -2.6), Vector2(3.2, -1)]) if side >= 0 else PackedVector2Array([Vector2(-3.2, -2), Vector2(3.2, -2), Vector2(2.2, 0), Vector2(-2.2, 0)])
		for shape in [base, fire]:
			for i in shape.size():
				shape[i] = p + shape[i] * s
			var edge: PackedVector2Array = shape.duplicate()
			edge.append(shape[0])
			marks.draw_polyline(edge, dark, 3.5, true)
		marks.draw_colored_polygon(base, Color("cfc6b4"))
		marks.draw_colored_polygon(fire, c)

## While it rains, marks that run down the river show which way it carries you.
func _current(k: float) -> void:
	var wet := Weather.wet(world.g)
	if wet <= 0:
		return
	var run := fposmod(world.showers.ran * 2.2, 900.0)
	for i in 15:
		var a := -6300.0 + i * 900.0 + run
		var p := Scenery.river_at(a)
		if p.x < 250 or p.y < 250 or p.x > GameMap.SIZE - 250 or p.y > GameMap.SIZE - 250:
			continue
		var d := Scenery.current(p) * 4.2
		marks.draw_polyline(PackedVector2Array([p * k - d + d.orthogonal() * 0.8, p * k, p * k - d - d.orthogonal() * 0.8]), Color(0.75, 0.95, 1.0, 0.9 * wet), 1.8, true)

## The great serpent: a faint sign where it lives, beating while it is on its way up, and bright while it is there.
func _coil(k: float, dark: Color) -> void:
	var g := world.g
	var due := g.zones.any(func(z): return z.look == "stir")
	var c: Color = Data.SERPENT.c if g.serpent_up or due else Color("8fa39a")
	var s := 1.0 + (0.28 * absf(sin(world.clock * 5)) if due else 0.18 if g.serpent_up else 0.0)
	var line := PackedVector2Array()
	for i in 21:
		var x := i / 20.0
		line.append(Serpent.place() * k + Vector2(lerpf(-8.5, 7.0, x), 3.4 * sin(x * 3.1 * PI) * lerpf(0.5, 1.0, x)) * s)
	line.append(line[20] + Vector2(3.4, -1.2) * s)
	marks.draw_polyline(line, dark, 5.5 * s, true)
	marks.draw_circle(line[20], 3.4 * s, dark)
	marks.draw_polyline(line, c, 2.8 * s, true)
	marks.draw_circle(line[20], 2.3 * s, c)

## The two altars of the golden urn: pale signs, and the one it has to go to beating in the color of the side that has it. Where the urn itself is comes last, in _urn.
func _altars(k: float, dark: Color) -> void:
	var z := Urn.the(world.g)
	for i in 2:
		var p := GameMap.altars[i] * k
		var due: bool = not z.is_empty() and not z.done and z.host != null and z.to == i
		var c := Altars.colour(z.host.team) if due else Color("b9a878")
		var r := 5.0 + (2.5 * absf(sin(world.clock * 4)) if due else 0.0)
		marks.draw_arc(p, r, 0, TAU, 20, dark, 4.0, true)
		marks.draw_arc(p, r, 0, TAU, 20, c, 2.0, true)
		marks.draw_circle(p, 1.6, c)

## The urn, for as long as the player knows where it is, and rings where an enemy who carries it was heard.
func _urn(k: float, dark: Color) -> void:
	for s in world.altars.songs:
		var old: float = 1 - s.l / Altars.HUM
		for i in 2:
			var r := fposmod(old * 2 + i * 0.5, 1.0)
			marks.draw_arc(s.pos * k, 4 + 15 * r, 0, TAU, 24, Color(dark, 1 - old), 4, true)
			marks.draw_arc(s.pos * k, 4 + 15 * r, 0, TAU, 24, Color(Data.URN.c, 1 - old), 2, true)
	var at := world.altars.seen()
	if at == Vector2.INF:
		return
	var z := Urn.the(world.g)
	var s := 1.1 + 0.2 * absf(sin(world.clock * 4))
	var p := at * k - Vector2(0, 9 if z.host else 0)
	var vase := PackedVector2Array([Vector2(-2, -7), Vector2(2, -7), Vector2(1.5, -4.5), Vector2(4.6, -1), Vector2(4, 2.6), Vector2(1.6, 5), Vector2(-1.6, 5), Vector2(-4, 2.6), Vector2(-4.6, -1), Vector2(-1.5, -4.5)])
	for i in vase.size():
		vase[i] = p + vase[i] * s
	var edge := vase.duplicate()
	edge.append(vase[0])
	marks.draw_polyline(edge, dark, 4, true)
	marks.draw_colored_polygon(vase, Data.URN.c if z.falls <= 0 else Data.URN.c.darkened(0.25))

## The ship of Isis in the color of what it brings, and the place it is bound for.
func _ship(z: Dictionary, k: float, dark: Color) -> void:
	var c := Wonders.colour(z.gift)
	var beat := 0.5 + 0.5 * sin(world.clock * 5)
	if z.won < 0:
		marks.draw_arc(z.pos * k, 8 + 2.5 * beat, 0, TAU, 20, dark, 3.5, true)
		marks.draw_arc(z.pos * k, 8 + 2.5 * beat, 0, TAU, 20, c, 2, true)
	var p := Wilds.ship_at(z, maxf(0, z.sail)) * k
	for grow in [1.0, 0.0]:
		var pts := [PackedVector2Array([Vector2(-7, 1), Vector2(7, 1), Vector2(4, 5), Vector2(-4, 5)]), PackedVector2Array([Vector2(0, -8), Vector2(6, -1), Vector2(0, -1)])]
		for shape: PackedVector2Array in pts:
			for i in shape.size():
				shape[i] += p
			if grow:
				shape.append(shape[0])
				marks.draw_polyline(shape, dark, 4, true)
			else:
				marks.draw_colored_polygon(shape, c)
