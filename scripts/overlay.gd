class_name Overlay
extends Control
## Health bars, floating numbers and the death screen, drawn over the 3D view.

var world: World
var texts: Array[Dictionary] = []
var mist := ColorRect.new()  # closes in round the view while nobody can see you
var hid := 0.0
var spotted := 0.0
var sting := 0.0                 # the red at the edges when you are hit, fading
var red := ColorRect.new()
var swirl := ColorRect.new()      # how the world swims for somebody the Fairy Tune has reached
var swim := 0.0
var murk := ColorRect.new()       # what blindness and enemy smoke hide
var blind := 0.0
var glare := 0.0                 # the white of the flash that blinded you, fading
var fog := 0.0
var fog_at := Vector2.ZERO
var fog_r := 1.0
var lag := {}                    # unit id -> { hp, wait }: the health a blow took stays pale for a moment, so you see how much it was

func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	mist.set_anchors_preset(PRESET_FULL_RECT)
	mist.mouse_filter = MOUSE_FILTER_IGNORE
	mist.show_behind_parent = true
	mist.material = ShaderMaterial.new()
	mist.material.shader = preload("res://shaders/mist.gdshader")
	add_child(mist)
	red.set_anchors_preset(PRESET_FULL_RECT)
	red.mouse_filter = MOUSE_FILTER_IGNORE
	red.show_behind_parent = true
	red.material = ShaderMaterial.new()
	red.material.shader = preload("res://shaders/sting.gdshader")
	add_child(red)
	swirl.set_anchors_preset(PRESET_FULL_RECT)
	swirl.mouse_filter = MOUSE_FILTER_IGNORE
	swirl.show_behind_parent = true
	swirl.visible = false
	swirl.material = ShaderMaterial.new()
	swirl.material.shader = preload("res://shaders/astray.gdshader")
	add_child(swirl)
	murk.set_anchors_preset(PRESET_FULL_RECT)
	murk.mouse_filter = MOUSE_FILTER_IGNORE
	murk.show_behind_parent = true
	murk.visible = false
	murk.material = ShaderMaterial.new()
	murk.material.shader = preload("res://shaders/blind.gdshader")
	add_child(murk)

## The number of a blow: it jumps out large and settles, then drifts up.
func blow(p: Vector2, s: String, c: Color, size: int, jumps: bool) -> void:
	word(p, s, c, size)
	if jumps and texts and world.in_view(p, 100):
		texts[-1].jump = true

func word(p: Vector2, s: String, c: Color, size := 22) -> void:
	if world.in_view(p, 100):
		texts.append({ p = p + Vector2(randf_range(-14, 14), 0), s = s, c = c, size = size, l = 1.1 })

func tick(dt: float) -> void:
	for t in texts:
		t.l -= dt
	texts = texts.filter(func(t): return t.l > 0)
	var me := world.me if world else null
	var on := me != null and not me.dead and me.veil > 0
	hid = move_toward(hid, me.hid * (0.5 if me.hid < 1 else 1.0) if on else 0.0, dt * (2.5 if on else 5.0))  # it closes in as they fade, and shuts once they are gone
	spotted = move_toward(spotted, 1.0 if on and me.hid >= 1 and world.closest(me) > 0 else 0.0, dt * 5)
	mist.visible = hid > 0
	if hid > 0:
		mist.material.set_shader_parameter("noise", world.noise_tex)
		mist.material.set_shader_parameter("strength", hid)
		mist.material.set_shader_parameter("spotted", spotted)
	_swim(me, dt)
	_murk(me, dt)
	sting = move_toward(sting, 0.0, dt * 2.2)
	var low := 0.0
	if me and not me.dead and me.hp < me.max_hp * 0.25:
		low = 0.22 + 0.08 * sin(world.clock * 5)
	red.visible = maxf(sting, low) > 0 and me != null
	if red.visible:
		red.material.set_shader_parameter("strength", maxf(sting, low))
	_lag(dt)
	queue_redraw()

func _swim(me: Unit, dt: float) -> void:
	var up := me != null and not me.dead and me.lost > 0
	swim = move_toward(swim, clampf(me.lost * 3, 0, 1) if up else 0.0, dt * (5.0 if up else 3.0))
	swirl.visible = swim > 0 and me != null
	if swirl.visible:
		var m: ShaderMaterial = swirl.material
		m.set_shader_parameter("eye", world.on_screen(world.at(me), 60) / size)
		m.set_shader_parameter("swim", swim)
		m.set_shader_parameter("one", Sides.of(1 - me.team, Pibroch.LIME))
		m.set_shader_parameter("two", Sides.of(1 - me.team, Pibroch.BLOOM))

func _murk(me: Unit, dt: float) -> void:
	var up := me != null and not me.dead
	blind = move_toward(blind, 1.0 if up and me.blind_t > 0.12 else 0.0, dt * (14.0 if up and me.blind_t > 0.12 else 7.0))
	glare = move_toward(glare, 0.0, dt * (1.6 + 6.0 * glare))
	fog = move_toward(fog, 1.0 if up and me.smoke_t > 0 else 0.0, dt * 6)
	murk.visible = up and maxf(maxf(blind, glare), fog) > 0
	if not murk.visible:
		return
	if me.smoke_t > 0:
		fog_at = me.smoke.pos
		fog_r = me.smoke.r
	var m: ShaderMaterial = murk.material
	m.set_shader_parameter("noise", world.noise_tex)
	for s in [["", world.at(me), Data.CORVINO.blind_sight + me.r, 50.0], ["2", fog_at, fog_r, 30.0]]:  # both are circles on the ground
		var mid := world.on_screen(s[1], s[3])
		m.set_shader_parameter("eye" + s[0], mid / size)
		m.set_shader_parameter("reach" + s[0], Vector2(world.on_screen(s[1] + Vector2(s[2], 0), s[3]).x - mid.x, mid.y - world.on_screen(s[1] - Vector2(0, s[2]), s[3]).y) / size)
	m.set_shader_parameter("dark", blind)
	m.set_shader_parameter("white", minf(glare, 1) * 0.8)
	m.set_shader_parameter("fog", fog)

func _lag(dt: float) -> void:
	var keep := {}
	if world and world.g:
		for u in world.g.units:
			if u.dead:
				continue
			var l: Dictionary = lag.get(u.id, { hp = u.hp, was = u.hp, wait = 0.0 })
			if u.hp < l.was - u.max_hp * 0.004:
				l.wait = 0.22
			l.was = u.hp
			l.wait -= dt
			if l.wait <= 0:
				l.hp = move_toward(l.hp, u.hp, maxf((l.hp - u.hp) * 9, u.max_hp * 0.15) * dt)
			l.hp = maxf(l.hp, u.hp)
			keep[u.id] = l
	lag = keep

func _say(at: Vector2, s: String, size: int, c: Color, a := 1.0) -> void:
	var w := Look.bold.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := at - Vector2(w / 2, 0)
	draw_string_outline(Look.bold, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 6, Color(0.03, 0.06, 0.04, 0.85 * a))
	draw_string(Look.bold, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(c, a))

func _draw() -> void:
	if world == null or world.g == null:
		return
	for u in world.g.units:
		if not u.dead and world.shown(u) and world.in_view(u.pos, 150) and not (world.me and Game.dimmed(world.me, u.pos, u.r)):
			_bar(u)
	for z in world.g.zones:
		if z.look == "ship" and z.won < 0 and world.in_view(z.pos, 200):
			_gift(z)
		elif z.look == "urn" and not z.done:
			_urn(z)
	_signs()
	_stones()
	_signal()
	for t in texts:
		var p := world.on_screen(t.p, 90 + (1.1 - t.l) * 70)
		if t.get("jump"):
			var old: float = 1.1 - t.l
			draw_set_transform(p, 0, Vector2.ONE * (lerpf(0.7, 1.45, old / 0.05) if old < 0.05 else 1 + 0.45 * pow(1 - minf(1, (old - 0.05) / 0.14), 2)))
			_say(Vector2.ZERO, t.s, t.size, t.c, clampf(t.l * 2, 0, 1))
			draw_set_transform(Vector2.ZERO)
			continue
		_say(p, t.s, t.size, t.c, clampf(t.l * 2, 0, 1))
	var me := world.me
	if me and me.dead and world.g.winner < 0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.08, 0.06, 0.2 if me.waking else 0.55))  # so that you can watch yourself get up
		_say(Vector2(size.x / 2, size.y * 0.4), "You have fallen", 44, Look.INK)
		_say(Vector2(size.x / 2, size.y * 0.4 + 38), "You rise again in %d" % ceili(me.waking.t) if me.waking else "Back in %d. You can shop while you wait" % ceili(me.respawn), 24, Look.GOLD)

const SILENCED := preload("res://ui/silenced.svg")
const ASTRAY := preload("res://ui/astray.svg")
func _silenced(at: Vector2, k: float, c: Color, a: float, left: float, sign_: Texture2D = SILENCED) -> void:
	draw_circle(at, 20 * k, Color(Color("0a120d"), 0.9 * a))
	draw_texture_rect(sign_, Rect2(at - Vector2(13, 12) * k, Vector2(26, 26) * k), false, Color(c.lightened(0.25), a))
	draw_arc(at, 20 * k, -PI / 2, -PI / 2 + TAU * left, 28, Color(c, a), 3.5 * k, true)

const PURSE := preload("res://ui/sign_shop.svg")
const CROSS := preload("res://ui/sign_heal.svg")

## Where you shop and where you heal, over the shop and the healer of your own base. The jungle shops carry the same sign.
func _signs() -> void:
	var me := world.me
	if me == null or world.g.winner >= 0:
		return
	_sign(GameMap.MARKET[me.team], 226, PURSE, Look.GOLD, "Shop")
	_sign(GameMap.HEALER[me.team], 232, CROSS, Look.GOOD, "Healing")
	for s in GameMap.SHOPS:
		_sign(s, 205, PURSE, Look.GOLD, "Shop")

func _sign(p: Vector2, high: float, icon: Texture2D, c: Color, what: String) -> void:
	if not world.in_view(p, 260):
		return
	var on := world.stall == p
	var k := maxf(size.y / World.VIEW_HEIGHT * world.zoom, 0.72) * (1.12 if on else 1.0)
	var at := world.on_screen(p, high) - Vector2(0, 52 * k)
	var near := world.on_screen(world.at(world.me), 60).distance_to(at + Vector2(0, 15 * k)) / k   # it must not cover the player's own hero
	var a := 1.0 if world.me.dead else lerpf(0.25, 1.0, smoothstep(75, 130, near))
	draw_circle(at, 31 * k, Color(Color("0a120d"), 0.9 * a))
	draw_arc(at, 28.5 * k, 0, TAU, 40, Color(c.lightened(0.35) if on else c, a), 3 * k, true)
	draw_texture_rect(icon, Rect2(at - Vector2.ONE * 19 * k, Vector2.ONE * 38 * k), false, Color(1, 1, 1, a))
	_say(at + Vector2(0, 52 * k), "Click to shop" if on else what, int(23 * k), Look.INK if on else c, a)

## What the ship brings, written over the place where it lands.
func _gift(z: Dictionary) -> void:
	var p := world.on_screen(z.pos, 330 if z.sail <= 0 else 20)
	var c := Wonders.colour(z.gift)
	_say(p, Data.GIFTS[z.gift].name, 24, c)
	_say(p + Vector2(0, 21), "Lands in %d" % ceili(z.sail) if z.sail > 0 else "Stand by it to claim it", 17, Look.INK, 0.9)

## What there is to do with the golden urn: written over it, and over the altar it has to go to.
func _urn(z: Dictionary) -> void:
	var me := world.me
	var c: Color = Data.URN.c
	if z.host == null:
		if not world.in_view(z.pos, 200):
			return
		var p := world.on_screen(z.pos, 250)
		_say(p, "The golden urn", 24, c)
		_say(p + Vector2(0, 21), "Comes down in %d" % ceili(z.falls) if z.falls > 0 else "Stand by it to take it", 17, Look.INK, 0.9)
		return
	var to: Vector2 = GameMap.altars[z.to]
	if me == null or not world.in_view(to, 200):
		return
	var own: bool = z.host.team == me.team
	var p := world.on_screen(to, 230)
	_say(p, "Bring the urn here" if own else "The enemy is bringing the urn here", 22, c if own else Marks.THEIRS.lightened(0.25))
	_say(p + Vector2(0, 21), "%d offerings" % Urn.pays(world.g, z, z.host.team), 17, Look.INK, 0.9)

## What the standing stones do, for whoever walks in among them.
func _stones() -> void:
	var me := world.me
	if me == null or me.dead:
		return
	var n := GameMap.ring_at(me.pos, GameMap.RING_R + 40)
	if n < 0 or Wilds.crossing(world.g, me):
		return
	var p := world.on_screen(GameMap.rings[n] - Vector2(0, GameMap.RING_R), 190)
	var c: Color = Data.RING.c
	if not Hours.is_night(world.g.t):
		_say(p, "The stones sleep until night", 19, Look.INK, 0.85)
	elif me.crossed > 0:
		_say(p, "They carry you again in %d" % ceili(me.crossed), 19, c, 0.9)
	else:
		_say(p, "Stand still inside to cross the map", 21, c)

## What a signal fire waits for, for whoever stands under it.
func _signal() -> void:
	var me := world.me
	if me == null or me.dead:
		return
	for n in GameMap.beacons.size():
		var at := GameMap.beacons[n]
		if me.pos.distance_to(at) > Data.BEACON.r + 60:
			continue
		var p := world.on_screen(at, 455)
		var z := Beacons.at(world.g, n)
		var side: int = z.team if z else -1
		if Beacons.too_wet(world.g):
			_say(p, "Too wet to burn", 19, Look.INK, 0.85)
		elif side == me.team:
			_say(p, "Your side sees from here", 19, Pyres.colour(side), 0.9)
		else:
			_say(p, "Stand here to light the signal fire" if side < 0 else "Stand here to take over the signal fire", 20, Look.GOLD)

func _cracked(p: Vector2, k: float, c: Color) -> void:
	var half := [Vector2(-9, -9), Vector2(-1, -10), Vector2(2, -4), Vector2(-3, 0), Vector2(1, 5), Vector2(-1, 11), Vector2(-7, 5), Vector2(-9, 0)]
	for side in [Transform2D(-0.12, Vector2(-1.5, 0)), Transform2D(Vector2(1, 0), Vector2(0, 1), Vector2(1.5, 1))]:
		var pts := PackedVector2Array()
		for q in half if side.get_rotation() != 0 else [Vector2(1, -10), Vector2(9, -9), Vector2(9, 0), Vector2(7, 5), Vector2(1, 11), Vector2(3, 5), Vector2(-1, 0), Vector2(4, -4)]:
			pts.append(p + side * q * k)
		draw_colored_polygon(pts, c)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.06, 0.05, 0.05, 0.9 * c.a), 1.6 * k, true)

func _bar(u: Unit) -> void:
	var me := world.me
	var a := 1.0
	if u.hid >= 1 and me and u.team != me.team:  # no clearer than the shade it hangs over
		a = smoothstep(0.3, 0.9, world.closest(u))
		if a <= 0:
			return
	var p := world.at(u)
	var q := world.on_screen(p, world.height_of(u) + world.tremors.raised(u) + (30 if u.kind == "hero" else 14))
	var great := u.sub == "serpent"
	if (u.kind == "struct" or great) and q.y < 100 and world.on_screen(p).y > 130:
		q.y = 100
	var hero := u.kind == "hero"
	var st := u.kind == "struct"
	var k := maxf(size.y / World.VIEW_HEIGHT * world.zoom, 0.72)
	var w := (290.0 if great else 118.0 if hero else 96.0 if u.sub == "banner" else 150.0 if st else 72.0 if u.sub == "turret" else 50.0) * k
	var h := (13.0 if hero or st or great else 7.0) * k
	var o := q - Vector2(w / 2, h)
	draw_rect(Rect2(o - Vector2(2, 2), Vector2(w + 4, h + 4 + (6 * k if hero else 0.0))), Color(Color("0a120d"), a))
	if st and not world.g.vulnerable(u):
		draw_rect(Rect2(o, Vector2(w, h)), Color("8d958f"))
		return
	var full := maxf(u.max_hp, u.hp + u.shield)  # a shield lengthens the bar past full health
	var f := clampf(u.hp / full, 0, 1)
	var white := me != null and not me.dead and u.kind in ["troop", "neutral"] and world.g.one_hit(me, u)  # one auto attack would kill it
	var mine := me == null and u.team == 0 or me != null and u.team == me.team
	var c := Color.WHITE if white else Color("58c25a") if u == me else Color("4b9be0") if mine else Color("e0a63c") if u.team == 2 else Color("e0412f")
	var was := clampf(lag.get(u.id, { hp = u.hp }).hp / full, f, 1)
	if was > f:
		draw_rect(Rect2(o + Vector2(w * f, 0), Vector2(w * (was - f), h)), Color(Color("ffe9c4") if c != Color.WHITE else Color("d8a070"), a))
	draw_rect(Rect2(o, Vector2(w * f, h)), Color(c, a))
	if white:
		draw_rect(Rect2(o - Vector2(3, 3), Vector2(w + 6, h + 6)), Color.WHITE, false, 2)
	if u.sub == "banner":  # how long it still stands
		draw_rect(Rect2(o + Vector2(-2, h), Vector2(w + 4, 6 * k)), Color("0a120d"))
		draw_rect(Rect2(o + Vector2(0, h + 1), Vector2(w * u.life / Data.OSMAN.banner_time, 4 * k)), Sides.mark(u.team, Risen.SOUL))
	if u.sub == "turret":  # how long it still runs
		draw_rect(Rect2(o + Vector2(-2, h), Vector2(w + 4, 5 * k)), Color("0a120d"))
		draw_rect(Rect2(o + Vector2(0, h + 1), Vector2(w * u.life / Data.KALTHOFF.turret_time, 3 * k)), Sides.mark(u.team, Clockwork.BRASS))
	if great:
		for part in Data.SERPENT.wave.at:   # where it will make its wave
			draw_rect(Rect2(o + Vector2(w * part - 1, 0), Vector2(2.5, h)), Color("0a120d"))
		_say(q + Vector2(0, -h - 8 * k), Data.SERPENT.name, int(21 * k), Data.SERPENT.c)
	if not hero:
		return
	if u.shield > 0:
		draw_rect(Rect2(o + Vector2(w * f, 0), Vector2(w * u.shield / full, h)), Color(Look.SHIELD, a))
	if u.owed > 1:  # the damage Augustine has put off
		var part := minf(f, u.owed / full)
		draw_rect(Rect2(o + Vector2(w * (f - part), 0), Vector2(w * part, h)), Color("ffb347"))
	if u.doomed:  # how long Osman still fights on
		draw_rect(Rect2(o, Vector2(w * clampf(u.doomed.t / u.doomed.dur, 0, 1), h)), Color(Risen.SOUL, a))
	draw_rect(Rect2(o + Vector2(0, h + 1), Vector2(w * u.mana / u.max_mana, 5 * k)), Color(Color("5b8cff"), a))
	for i in range(200, int(full), 200):
		draw_rect(Rect2(o + Vector2(w * i / full, 0), Vector2(1.5, h)), Color(0, 0, 0, 0.45 * a))
	if u.melt_t > 0:  # a cracked shield for as long as their armor is melted
		_cracked(o + Vector2(w + 15 * k, 7 * k), k, Color(Flames.FIRE if u.melt_hot else Flames.GOLD, a * clampf(u.melt_t * 3, 0, 1)))
	if u.shred_t > 0:  # how much of their armor Condamne has softened, beside the shield if it has melted too
		_say(o + Vector2(w + (50 if u.melt_t > 0 else 26) * k, 14 * k), "-%d%%" % roundi(u.shred * 100), int(19 * k), Flames.FIRE, a * clampf(u.shred_t * 3, 0, 1))
	var stolen := "-%d%% attack" % roundi(u.robbed * 100) if u.robbed_t > 0 else "+%d attack" % roundi(u.loot) if u.loot >= 1 else ""
	if stolen:  # what Kratt has taken from them, or holds himself
		_say(o + Vector2(w / 2, 34 * k), stolen, int(16 * k), Winds.STEEL, a * (clampf(u.robbed_t * 3, 0, 1) if u.robbed_t > 0 else 1.0))
	var row := 50 if stolen else 34
	if u.weak_t > 0:  # how much less they hurt anyone
		_say(o + Vector2(w / 2, row * k), "-%d%% damage" % roundi(u.weak * 100), int(17 * k), Sides.mark(1 - u.team, Edicts.VIOLET).lightened(0.4), a * clampf(u.weak_t * 3, 0, 1))
		row += 16
	if u.mute > 0:  # the sign of silence, and round it how long it still lasts
		_silenced(o + Vector2(-49, 7) * k, k, Sides.mark(1 - u.team, Edicts.VIOLET), a * clampf(u.mute * 6, 0, 1), clampf(u.mute / u.mute_most, 0, 1))
	if u.lost > 0:  # they have lost their bearings
		_silenced(o + Vector2(-49 - (44 if u.mute > 0 else 0), 7) * k, k, Sides.mark(1 - u.team, Pibroch.LIME), a * clampf(u.lost * 6, 0, 1), clampf(u.lost / u.lost_most, 0, 1), ASTRAY)
	if u.crowd > 0:  # what Augustine gains from being surrounded
		_say(o + Vector2(w / 2, row * k), "+%d armor" % roundi(u.crowd * Game.gift(u, "tough")), int(16 * k), Winds.STEEL, a)
	draw_circle(o + Vector2(-13, 8) * k, 14 * k, Color(Color("0a120d"), a))
	_say(o + Vector2(-13, 14) * k, str(u.level), int(17 * k), Look.GOLD, a)
	_say(q + Vector2(0, -h - 7 * k), u.player if u.player else u.name, int(18 * k), Look.INK, a)
