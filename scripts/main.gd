class_name Main
extends Node
## Runs the match, listens to the player, and turns what happens in the rules into sights and sounds.

const TIPS := {
	learn = "You have a point to spend on an ability. Click a + at the bottom, or press Shift with Q, W or E.",
	buy = "You have 500 offerings. Press P to buy your first part. Parts build into stronger items.",
	go = "Click to walk. Your lane is the gold road on the minimap. Go there with your troops.",
	white = "White health bar: one attack kills it. Attack your own troops at white to deny the enemy.",
	skill = "Press Q to see where it will land, then left-click to cast.",
	tower = "Let your troops enter the red circle first, or the tower shoots you.",
	dive = "You hurt an enemy hero beside their tower. It shoots you until you leave its reach.",
	beam = "The second tower's beam burns hotter the longer it stays on you. Step out of its reach and it starts over.",
	guard = "This is the enemy's terrace. Their spring strikes everyone who steps onto it, and kills in two seconds.",
	brush = "You are in brush. Enemies outside it cannot see you until you attack or use an ability.",
	night = "It is night. Heroes and troops see less far until dawn, but towers keep their fires lit. The moon by the clock shows how long it lasts.",
	fire = "Brush burns when fire touches it or lightning strikes it. Burnt brush hides nobody until it has grown back.",
	storm = "While it rains the river runs fast, toward the south-east. Wade with it and it carries you, against it and it holds you back.",
	ring = "At night the two stone rings on the river are open. Stand still inside one and it carries you to the other, across the map.",
	beacon = "An old signal fire. Stand under the tower to light it, and your side sees everything around it while it burns. Rain puts it out.",
	ship = "The ship of Isis lands where the minimap shows. Stand by it, with no enemy hero near, and your whole side gets its gift.",
	urn = "The golden urn stands on one of two altars by the river. Stand by it to take it, then carry it to the other altar. Enemies close to you can knock it loose.",
	serpent = "Jörmungandr is up in the middle of the river. Fight it with others: the side that kills it gets offerings, and stronger troops for two minutes.",
	call = "Point at a place and press G to call your side there: to attack a hero, or to take or hold a tower. It works on the minimap too.",
	shop = "You can afford an item. Click a shop to go there: two stand in the jungle, or press B to recall to the one at home.",
}
const SMOKE := Color("e8e4d6")
const FIRE := Color("ffbe50")
const CALL := 6.0          ## seconds a call for help stays on the ground and on the minimap
const HUNT := 1.5          ## seconds after A in which a left click is an attack on the way too

var world := World.new()
var hud := Hud.new()
var sounds := Sounds.new()
var net := Net.new()        ## playing with others
var g: Game
var me: Unit
var pick := "augustine"
var skill := "normal"
var size := 6               ## heroes per side
var lane := 1               ## the lane you chose, counted from 0
var going := 1              ## the lane you start in, in the match that is on
var bound := false          ## still on your way to it, from the start of the match until you first leave the base
var roll := -1              ## who else plays: drawn once for each match, so the lane screen shows the team you get
var playing := false
var paused := false
var ended := false
var tested := false        ## the testing tools were used, so the match does not count toward anyone's progress
var armed := ""            ## the ability whose aim is showing
var hunting := 0.0         ## seconds since A in which a left click still means "and attack on the way"
var held := false
var errand := false         ## on the way to a shop they clicked, which opens when they get there
var hands: Press            ## the player's ability keys
var waiting: Dictionary:    ## an ability asked for a moment too early: key, at, t. It goes off as soon as it can
	get: return hands.waiting if hands else {}
var held_t := 0.0
var acc := 0.0
var locked := true
var centre := false
var peek := Vector2.INF
var pan := Vector2.ZERO
var marks: Array[Dictionary] = []
var rings: Array[Dictionary] = []
var told := {}
var tip_t := 0.0
var told_mend := {}        ## health each hero has been given since it was last shown
var mend_t := 0.0
var fallen := 0.0          ## how long ago a god died and the match was over
var was_night := false      ## so that we notice when it changes
var flashed := 0.0          ## how bright the last flash behind the clouds was, so that each is heard once
var mouse := Vector2.ZERO  ## the cursor, on the ground

func _ready() -> void:
	add_child(world)
	add_child(sounds)
	add_child(hud)
	net.name = "Net"  # calls between computers find it by this name
	net.main = self
	add_child(net)
	take_likes()
	hud.setup(self)
	hud.minimap.looked.connect(func(p): peek = p)
	hud.minimap.let_go.connect(func(): peek = Vector2.INF)
	hud.minimap.sent.connect(func(p):
		armed = ""
		if not paused and not ended:
			give("move", [p]))
	to_start()
	hud.start.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED  # until the cards are in their places, a click could land on the wrong hero
	await hud.take_portraits()
	hud.first_screen()
	await get_tree().process_frame
	await get_tree().process_frame
	hud.start.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_INHERITED

## Everything the way whoever is playing last had it.
func take_likes() -> void:
	var hero: String = Accounts.like("hero", pick)
	pick = hero if Data.HEROES.has(hero) else pick
	size = clampi(Accounts.like("size", size), 1, 6)
	skill = Accounts.like("skill", skill)
	lane = clampi(Accounts.like("lane", lane), 0, GameMap.LANES - 1)
	sounds.mute = Accounts.like("mute", sounds.mute)

func _reset() -> void:
	armed = ""
	hunting = 0
	tested = false
	held = false
	errand = false
	hands = null
	peek = Vector2.INF
	fallen = 0.0
	pan = Vector2.ZERO
	marks.clear()
	world.calls.clear()
	rings.clear()
	told_mend.clear()
	acc = 0
	ended = false
	paused = false
	tip_t = 0
	was_night = false
	hud.close()
	hud.tip.visible = false
	hud.slot_key = ""
	for l in hud.feed_box.get_children():
		l.free()

## `quietly` only changes the match behind the menus, and leaves the screen in front of it alone.
func to_start(quietly := false) -> void:
	_reset()
	playing = false
	me = null
	g = Game.new([{ id = "jacques", team = 0, bot = "normal", post = 1 }, { id = "augustine", team = 1, bot = "normal", post = 1 }], 5)
	for i in 900:
		g.step()
	g.events.clear()
	world.set_game(g, null)
	world.look_at_point = GameMap.at(1, GameMap.lengths[1] / 2)
	hud.play.visible = false
	hud.overlay.visible = false  # bars and numbers would only run through the words of the menus
	hud.start.visible = true
	if not quietly:
		hud.first_screen()

func sides() -> Array:
	if roll < 0:
		roll = randi() % 100
	return Game.line_up(pick, size, roll)

## Back from the lanes to the heroes, with the match behind them still going.
func to_heroes() -> void:
	hud.first_screen()

func to_lanes() -> void:
	if playing:
		to_start()
	hud.lane_screen()

## The screen for playing with others.
func to_friends() -> void:
	hud.friends_screen()

## A match against the computer.
func begin() -> void:
	Accounts.set_likes({ hero = pick, size = size, skill = skill, lane = lane, mute = sounds.mute })
	var both := sides()
	roll = -1
	var list := []
	for team in 2:
		for i in size:
			list.append({ id = both[team][i], team = team, bot = "" if team == 0 and i == 0 else skill, skin = Skins.worn(pick) if team == 0 and i == 0 else Skins.drawn(both[team][i]), post = Game.posts(team, size, lane)[i] })
	enter(list, 0, lane)

## Starts a match between those heroes, playing the one with that place in the list.
func enter(list: Array, index: int, way: int) -> void:
	_reset()
	g = Game.new(list, randi() | 1)
	for i in list.size():
		g.heroes[i].player = list[i].get("player", "")
	me = g.heroes[index]
	hands = Press.new(g, me)
	var who := me.sub
	world.set_game(g, me)
	world.zoom = 1
	world.look_at_point = me.pos
	locked = true
	playing = true
	bound = true
	going = way
	told = {}
	hud.show_shape()
	hud.show_innate(who)
	AbilityIcon.put(hud.skills.B.b, "", "recall")
	hud.clear_start()
	hud.start.visible = false
	hud.play.visible = true
	hud.overlay.visible = true
	hud.feed(("You fight for %s" % Data.TEAMS[me.team].name if net.online() else "The Pantheon against The Balance") + ". Troops march in %d seconds" % Data.RULES.first_wave)

## Has the player's hero do something. Every command goes through here: in somebody else's match it is the host who does it, and we see it once it is done.
func give(what: String, args := []) -> bool:
	errand = false
	if net.guest():
		net.ask(what, args)
		return true
	return g.callv(what, [me] + args) != false

## Nothing moves while the game is paused, except in a match with others, which goes on behind the menu.
func still() -> bool:
	return paused and not net.online()

## Leaves the match. When others are in it too, they stay, unless this is the host.
func quit_match() -> void:
	var with_others := net.online()
	net.leave()
	to_start()
	if with_others:
		to_friends()

func pause(on: bool) -> void:
	if ended:
		return
	paused = on
	armed = ""
	if on:
		hud.pause()
	else:
		hud.close()

func toggle_shop() -> void:
	if paused or ended:
		return
	armed = ""
	if hud.sheet_is == "shop":
		hud.close()
	else:
		hud.shop()

func buy(id: String) -> void:
	sounds.play("coin" if not g.why_not(me, id) and give("buy", [id]) else "bad")
	hud.shop()

func sell(id: String) -> void:
	sounds.play("coin" if g.at_shop(me) and g.owns(me, id) and give("sell", [id]) else "bad")
	hud.shop()

func cheat(what: String) -> void:
	if net.online():
		return
	tested = true
	match what:
		"gold": g.pay(me, 2000)
		"cd":
			for k in me.cd:
				me.cd[k] = 0.0
			me.mana = me.max_mana
		"fall":
			var s := g.next_target(me.team, GameMap.nearest_lane(me.pos))
			for l in GameMap.LANES:  # this lane is finished, so go on to another
				if s == null:
					s = g.next_target(me.team, l)
			if s:
				g.kill(s, null)
	pause(false)

# ---------------------------------------------------------------- input

func _unhandled_input(e: InputEvent) -> void:
	if not playing:
		if hud.lanes and e is InputEventKey and e.pressed and not e.echo:
			_lane_key(e)
		return
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and e.pressed:
			world.zoom = clampf(world.zoom * (1.1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1 / 1.1), 1.0, 1.9)
		elif e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_click(e)
	elif e is InputEventKey and not e.echo:
		_key(e)

func _lane_key(e: InputEventKey) -> void:
	match e.physical_keycode if e.physical_keycode else e.keycode:
		KEY_1, KEY_KP_1: hud.lanes.choose(0)
		KEY_2, KEY_KP_2: hud.lanes.choose(1)
		KEY_3, KEY_KP_3: hud.lanes.choose(2)
		KEY_4, KEY_KP_4: hud.lanes.choose(3)
		KEY_ENTER, KEY_KP_ENTER: begin()
		KEY_ESCAPE: to_heroes()

func _click(e: InputEventMouseButton) -> void:
	if not e.pressed:
		held = false
		return
	if paused or ended:
		return
	mouse = world.ground_at(e.position)
	if hud.sheet_is == "shop":
		hud.close()
		return
	if armed:
		var k := armed
		armed = ""
		if e.button_index == MOUSE_BUTTON_LEFT:
			_fire(k)
			return
	if hunting > 0:
		hunting = 0
		if e.button_index == MOUSE_BUTTON_LEFT:
			_hunt()
			return
	held = true  # a right click cancels the aim and moves
	held_t = 0.18
	_order(true)

func _key(e: InputEventKey) -> void:
	var k := e.physical_keycode if e.physical_keycode else e.keycode
	match k:
		KEY_LEFT, KEY_RIGHT: pan.x = 0.0 if not e.pressed else -1.0 if k == KEY_LEFT else 1.0
		KEY_UP, KEY_DOWN: pan.y = 0.0 if not e.pressed else -1.0 if k == KEY_UP else 1.0
		KEY_SPACE: centre = e.pressed
	if not e.pressed or ended:
		return
	if k == KEY_ESCAPE:
		if hud.sheet_is == "shop":
			hud.close()
		elif armed:
			armed = ""
		else:
			pause(not paused)
		return
	if paused:
		return
	match k:
		KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN:
			if locked:
				_lock(false)
		KEY_Q, KEY_W, KEY_E, KEY_R:
			var which := OS.get_keycode_string(k)
			if e.shift_pressed or e.ctrl_pressed:
				learn(which)
			else:
				press(which)
		KEY_B: press("B")
		KEY_P: toggle_shop()
		KEY_Y: _lock(not locked)
		KEY_S:
			hands.waiting = {}
			hunting = 0
			give("stop")
		KEY_A:  # at once toward the cursor, and again with a click for those used to "A, then click"
			armed = ""
			give("attack_move", [mouse])
			marks.append({ p = mouse, l = 0.5, c = Color("ff6a55") })
			hunting = HUNT
			held = false
		KEY_D: give("put_down")
		KEY_G:
			var spot := hud.minimap.spot()   # the cursor may be on the small map
			give("call_out", [mouse if spot == Vector2.INF else spot])
		KEY_M:
			sounds.mute = not sounds.mute
			hud.feed("Sound off" if sounds.mute else "Sound on")

func _lock(on: bool) -> void:
	locked = on
	hud.feed("Camera follows your hero" if on else "Free camera. Space returns to your hero")

## Show where an ability will land; a left click then casts it.
func press(k: String) -> void:
	if not playing or paused or ended or me.dead:
		return
	if k == "B":
		give("start_recall")
		return
	var a: Dictionary = Data.of(me).abilities[k]
	if a.has("passive"):
		return
	hunting = 0
	if k == "W" and me.brace:  # the shield comes up again, with nothing to aim
		give("use", [k, mouse])
		return
	if armed == k:
		armed = ""
		return
	if me.mute > Press.EARLY:
		_told_silent()
		return
	if not hands.soon(k):
		sounds.play("bad")
		if me.ranks[k] == 0:
			hud.overlay.word(me.pos, "Learn it first: Shift + %s" % k if g.can_learn(me, k) else "Not learned yet", Color("ffd54a"))
		elif me.cd[k] <= 0 and me.mana < g.num(me, k, "mana"):
			hud.overlay.word(me.pos, "Not enough mana", Color("9dbcff"))
		return
	if a.range <= 0:  # centred on the hero: nothing to aim, so it fires at once
		armed = ""
		_fire(k)
	else:
		armed = k

func _told_silent() -> void:
	sounds.play("bad")
	hud.overlay.word(me.pos, "Silenced", Sides.mark(1 - me.team, Edicts.VIOLET))

## Spends a point on an ability.
func learn(k: String) -> void:
	if not playing or paused or ended:
		return
	if not g.can_learn(me, k) or not give("learn", [k]):
		sounds.play("bad")
	elif hud.telling == k:
		hud._tell(k)

func _try_waiting(dt: float) -> void:
	if hands:
		hands.tick(dt)

func _fire(k: String) -> void:
	if me.mute > Press.EARLY:
		_told_silent()
		return
	if hands.would(k, mouse) and give("use", [k, mouse]) if net.guest() else hands.fire(k, mouse):
		return
	sounds.play("bad")
	if Data.of(me).abilities[k].has("richer"):
		hud.overlay.word(me.pos, "Nobody in reach has more", Look.BAD)
	elif Data.of(me).abilities[k].has("lock"):
		hud.overlay.word(me.pos, "No enemy hero in sight", Look.BAD)
	elif Data.of(me).abilities[k].has("prey"):
		hud.overlay.word(me.pos, "No enemy in reach", Look.BAD)

## The click after A: what is under the cursor, or else anything on the way there.
func _hunt() -> void:
	var u := _under()
	if u and g.vulnerable(u):
		give("attack", [u])
		return
	give("attack_move", [mouse])
	marks.append({ p = mouse, l = 0.5, c = Color("ff6a55") })

func _order(first: bool) -> void:
	var u := _under() if first else null
	if u and g.vulnerable(u):
		give("attack", [u])
		return
	var buys := first and me.combat <= 0 and _stall() != Vector2.INF
	if buys:
		held = false
	if not (buys and g.at_shop(me)):   # at home they can buy from where they stand
		give("move", [mouse])
	errand = buys
	if first and not buys:
		marks.append({ p = mouse, l = 0.5, c = Look.GOOD })

## The shop under the cursor, if they may buy there: the one in their own base, or one in the jungle.
func _stall() -> Vector2:
	var m := get_viewport().get_mouse_position()
	for p: Vector2 in [GameMap.MARKET[me.team]] + GameMap.SHOPS:
		if mouse.distance_to(p) < 420:
			var foot := world.on_screen(p + Vector2(0, 75))
			var wide := world.on_screen(p + Vector2(125, 0)).x - world.on_screen(p).x
			if absf(m.x - foot.x) < wide and m.y < foot.y and m.y > world.on_screen(p, 205).y:
				return p
	return Vector2.INF

## The unit under the cursor, judged by where its body is on screen.
func _under() -> Unit:
	var m := get_viewport().get_mouse_position()
	var best: Unit = null
	var bd := 1e9
	var k := get_viewport().get_visible_rect().size.y / World.VIEW_HEIGHT * world.zoom
	for u in g.near(mouse, 420):
		if u == me or u.whirl or not world.shown(u) or (u.team == me.team and not (u.kind == "troop" and g.one_hit(me, u))):
			continue
		var foot := world.on_screen(world.at(u))
		var head := world.on_screen(world.at(u), 5.0 if u.sub == "circle" else world.height_of(u) * 0.8)
		var d := Geometry2D.get_closest_point_to_segment(m, foot, head).distance_to(m) - u.r * k
		if d < (18 if u.kind == "hero" else 9) and d < bd:
			bd = d
			best = u
	return best

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and playing:
		held = false
		pan = Vector2.ZERO
		centre = false

# ---------------------------------------------------------------- the loop

func _process(delta: float) -> void:
	var dt := minf(delta, 0.1)
	if g == null:
		return
	mouse = world.ground_at(get_viewport().get_mouse_position())
	hunting = maxf(0, hunting - dt)
	if not still():
		acc += dt * (net.mirror.pace() if net.mirror else 1.0)
		var n := 0
		while acc >= Game.STEP and n < 4:
			n += 1
			acc -= Game.STEP
			if held and not ended:
				held_t -= Game.STEP
				if held_t <= 0:
					held_t = 0.12
					if me.target == null:
						_order(false)
			if net.mirror:
				net.mirror.step()
				if net.mirror.starved == 45:
					hud.feed("Nothing comes from the host. Waiting...")
				continue
			if not ended:
				_try_waiting(Game.STEP)
			net.before_step()
			var first := g.events.size()
			g.step()
			net.after_step(first)
		if n == 4:
			acc = 0
		_hours()
		_events()
		if g.winner >= 0:
			if playing and not ended:
				if not _last_look(dt):
					_finish()
			elif not playing:  # the match behind the menus is over, so start another
				to_start(true)
	world.blend = clampf(acc / Game.STEP, 0, 1)
	_camera(dt)
	world.pointed = _under() if me and not paused and not ended else null
	world.stall = _stall() if me and not paused and not ended and not world.pointed and hud.sheet_is == "" else Vector2.INF
	if errand and not ended and g.at_shop(me):   # they clicked a shop, and are there
		errand = false
		if hud.sheet_is == "":
			hud.shop()
	world.frame(0.0 if still() else dt)
	sounds.hum(world.beams.loud if me and not still() and not ended else 0.0, world.beams.heat, dt)
	_storm()
	_draw_ground(dt)
	world.ink.end()
	world.marks.end()
	hud.overlay.tick(dt)
	if playing:
		if bound and GameMap.in_base(me.pos) != me.team:
			bound = false
		hud.minimap.way = going if bound else -1
		hud.refresh()
		if not paused and not ended:
			_tips(dt)

func _camera(dt: float) -> void:
	var follow := me == null or locked or centre
	if me == null:
		var l := GameMap.lengths[1]
		world.look_at_point = GameMap.at(1, l / 2 + sin(world.clock * 0.05) * 1400)
		return
	if not follow and not paused and not ended and hud.sheet_is == "":
		var m := get_viewport().get_mouse_position()
		var v := get_viewport().get_visible_rect().size
		var d := pan
		if d == Vector2.ZERO and DisplayServer.window_is_focused():
			d = Vector2(float(m.x >= v.x - 14) - float(m.x <= 14), float(m.y >= v.y - 14) - float(m.y <= 14))
		world.look_at_point += d * 2600 * dt / world.zoom
	if peek != Vector2.INF or follow:
		var to := peek if peek != Vector2.INF else world.at(me)
		world.look_at_point = world.look_at_point.lerp(to + Vector2(0, 55), 1 - pow(0.00001 if fallen == 0 else 0.02, dt))
	world.look_at_point = world.look_at_point.clamp(Vector2(200, 200), Vector2(GameMap.SIZE - 200, GameMap.SIZE - 50))

## Nightfall and daybreak. They follow from the clock, so nothing in the rules has to announce them.
func _hours() -> void:
	var night := Hours.is_night(g.t)
	if night == was_night:
		return
	was_night = night
	if me:
		hud.feed("Night falls. Heroes see less far, and the stone rings open" if night else "Day breaks")
		sounds.play("dusk" if night else "dawn", 1.2)

## A storm follows from when it began, and so do the flashes behind its clouds.
func _storm() -> void:
	sounds.rain(Weather.wet(g) if playing and not still() and not ended else 0.0)
	var f := Weather.flash(g)
	if f > 0.5 and flashed <= 0.5 and playing:
		sounds.play("rumble", 0.4, randf_range(0.85, 1.15))
	flashed = f
	if world.flutter and playing:
		sounds.play("flutter", 0.5, 1.15 if world.flutter.kind == "dove" else 0.75)
	world.flutter = {}

func _ship(e: Dictionary, seen: bool) -> void:
	var gift: Dictionary = Data.GIFTS[e.gift]
	match e.what:
		"comes":
			sounds.play("sistrum", 1.1)
			if me:
				hud.feed("The ship of Isis is on its way with %s" % gift.name.to_lower())
		"lands":
			if seen:
				sounds.play("sistrum", 0.7)
				_ring(e.pos, Data.SHIP.r, 0.8, gift.c)
		"taken":
			sounds.play("sistrum", 1.0)
			if me:
				sounds.play("dawn" if e.team == me.team else "bad", 1.0)
				hud.feed("%s the ship of Isis: %s" % ["Your side claimed" if e.team == me.team else "The enemy claimed", gift.name.to_lower()])
			if seen:
				_ring(e.pos, 260, 0.9, gift.c)
				world.puff(e.pos, 60, null, 34, gift.c, 380, 8, 1.1)
				for h in g.heroes:
					if h.team == e.team and not h.dead and world.shown(h) and h.pos.distance_to(e.pos) < 1400:
						for i in 3:
							world.growths.flow(e.pos, h, gift.c)

## The minimap shows whose fire burns where, so only losing one is worth a line.
func _beacon(e: Dictionary, seen: bool) -> void:
	world.pyres.event(e)
	match e.what:
		"lit":
			sounds.play("pyre", 1.0 if seen else 0.35)
			if seen:
				_ring(e.pos, 320, 0.9, Pyres.colour(e.team))
			if me and e.was == me.team:
				sounds.play("bad", 0.7)
				hud.feed("The enemy took over one of your signal fires")
		"drowned":
			if seen:
				sounds.play("hiss", 0.9, 0.7)
		"out":
			if seen:
				sounds.play("hiss", 0.4, 0.9)

func _urn(e: Dictionary, seen: bool) -> void:
	world.altars.event(e, seen)
	var own: bool = me != null and e.team == me.team
	var who := "You" if me and e.who == me.id else _name_of(e.who)
	match e.what:
		"comes":
			sounds.play("urn", 1.0)
			if me:
				hud.feed("The golden urn is coming down by the river")
		"lands":
			if seen:
				sounds.play("bell", 0.8, 1.5)
				_ring(e.pos, 260, 0.9, Data.URN.c)
		"taken":
			sounds.play("urn", 0.9 if seen or own else 0.5, 1.12)
			if me:
				hud.feed("You have the golden urn. Carry it to the other altar" if e.who == me.id else "%s has the golden urn" % who if own else "The enemy has the golden urn")
		"falls", "put":
			if seen:
				sounds.play("clink", 1.0)
				_ring(e.pos, 200, 0.6, Data.URN.c)
			if me:
				hud.feed(("%s dropped the urn" if e.what == "falls" else "%s put the urn down") % who if own else "The enemy dropped the urn" if e.what == "falls" else "The enemy put the urn down")
		"sings":   # only the other side hears where
			if me and not own:
				var far := me.pos.distance_to(e.pos)
				if far < Data.URN.heard:
					sounds.play("urn", lerpf(0.9, 0.3, far / Data.URN.heard), 0.9)
		"gone":
			if seen:
				sounds.play("hush", 0.6)
			if me:
				hud.feed("The golden urn is gone")
		"home":
			if me:
				sounds.play("dawn" if own else "bad", 1.0)
				if e.who == me.id:
					hud.feed("You brought the urn home: %s, for good" % ", ".join(e.got.keys().map(func(k): return Urn.says(k, e.got[k]))))
				hud.feed(("Your side brought the golden urn home: %d offerings" if own else "The enemy brought the golden urn home: %d offerings") % e.n)
			if seen:
				sounds.play("splash", 0.6, 1.4)
				_ring(e.pos, 300, 0.9, Data.URN.c)
				for h in g.heroes:
					if h.team == e.team and not h.dead and world.shown(h) and h.pos.distance_to(e.pos) < 1400:
						for i in 3:
							world.growths.flow(e.pos, h, Data.URN.water)

## Somebody on your side calls for help.
func _called(e: Dictionary) -> void:
	world.calls = world.calls.filter(func(c): return c.by != e.by)
	world.calls.append({ pos = e.pos, r = maxf(e.r, 40.0), by = e.by, l = CALL })
	_ring(e.pos, 300, 0.8, Look.GOLD)
	sounds.play("ping", 1.3, 0.8)
	hud.overlay.word(e.pos + Vector2(0, -60), Calls.SAYS[e.what], Look.GOLD, 30)
	for h in g.heroes:
		if h.id in e.who:
			hud.overlay.word(h.pos + Vector2(0, -75), "On my way", Marks.OURS, 22)
	if e.by == me.id:
		hud.feed("Nobody is near and well enough to come" if e.who.is_empty() else "%s will come" % _all(e.who.map(_name_of)))
	else:
		for h in g.heroes:
			if h.id == e.by:
				hud.feed("%s calls for help: %s" % [Game.called(h), Calls.SAYS[e.what]])

func _name_of(id: int) -> String:
	for h in g.heroes:
		if h.id == id:
			return h.name
	return ""

static func _all(names: Array) -> String:
	return names[0] if names.size() < 2 else ", ".join(names.slice(0, -1)) + " and " + names[-1]

func _serpent(e: Dictionary, seen: bool) -> void:
	match e.what:
		"stirs":
			sounds.play("deep", 1.2)
			if me:
				hud.feed("The river stirs in the middle of the map")
		"comes":
			sounds.play("roar", 1.2 if seen else 0.7)
			if me:
				hud.feed("%s has come up. The side that kills it gets stronger troops" % Data.SERPENT.name)
		"wakes":
			sounds.play("roar", 1.1 if seen else 0.5, 1.12)
			if me and e.team == 1 - me.team:
				hud.feed("%s roars: the enemy is fighting it" % Data.SERPENT.name)
		"attack", "spit", "wave":
			world.brine.acts[e.id] = [e.what, world.clock]
			if seen:
				sounds.play({ attack = "snarl", spit = "hiss", wave = "roar" }[e.what], 1.1, { attack = 0.6, spit = 0.8, wave = 1.25 }[e.what])
		"splash":
			if seen:
				world.brine.splash(e.pos, false)
				sounds.play("splash", 0.8, 1.3)
		"crash":
			if seen:
				world.brine.splash(e.pos, true)
				world.shake = maxf(world.shake, 15)
				sounds.play("splash", 1.5, 0.75)
				sounds.play("boom", 1.0, 0.8)
		"falls":
			sounds.play("roar", 1.0 if seen else 0.5, 0.8)
			if me:
				sounds.play("horn" if e.team == me.team else "bad")
				hud.feed(("Your side killed %s. Your new troops are stronger for %d minutes" if e.team == me.team else "The enemy killed %s. Their new troops are stronger for %d minutes") % [Data.SERPENT.name, roundi(Data.SERPENT.time / 60)])

## The match is decided, but first everyone sees the god come down.
func _last_look(dt: float) -> bool:
	for s in g.thrones:
		if s.dead:
			fallen += dt
			peek = s.pos + Vector2(0, -60)
			armed = ""
			return fallen < Idols.FALLS + 0.3
	return false

func _finish() -> void:
	ended = true
	armed = ""
	sounds.play("horn", 1.4)
	hud.finish(_record())

## Adds the match to the progress of whoever is playing, unless the testing tools were used.
func _record() -> Dictionary:
	if tested:
		return {}
	var m := { hero = me.sub, won = g.winner == me.team, time = g.t, size = size, skill = skill, lane = lane }
	if net.online():
		m.merge({ friends = net.seats.size() > 1, size = net.size, skill = net.skill, lane = going }, true)
	for k in ["level", "kills", "deaths", "assists", "denies", "healed", "landed", "thrown", "earned"]:
		m[k] = float(me.get(k))
	return Accounts.record(m)

func _draw_ground(dt: float) -> void:
	var ink := world.ink
	for m in marks:
		m.l -= dt
		ink.ring(m.p, 12 + m.l * 60, 7, m.c, clampf(m.l * 3, 0, 1), 5)
	marks = marks.filter(func(m): return m.l > 0)
	for r in rings:
		r.l -= dt
		var k := clampf(r.l / r.m, 0, 1)
		ink.ring(r.p, r.r * (1.1 - k * 0.8), 18 * k + 2, r.c, k, 7)
	rings = rings.filter(func(r): return r.l > 0)
	for c in world.calls:
		c.l -= dt
		world.marks.sight(c.pos, c.r + 46 + 16 * absf(sin(c.l * 4)), Look.GOLD, clampf(c.l, 0, 1), world.clock * 0.1)
	world.calls = world.calls.filter(func(c): return c.l > 0)
	for h in g.heroes:
		if h.cast and h != me and world.shown(h) and not h.dead and not h.cast.lock and (Data.of(h).abilities[h.cast.key].range > 0 or h.cast.key == "Q" or h.sub == "leshy" or h.shape() + h.cast.key in ["krattR", "greenmanE", "werewolfE", "golemR"]):
			_aim(h, h.cast.key, h.cast.to, me != null and h.team != me.team)
	if me == null or me.dead:
		return
	if armed:
		_aim(me, armed, mouse, false)
	elif me.cast and not me.cast.lock:
		_aim(me, me.cast.key, me.cast.to, false)
	elif hud.telling and hud.telling in me.ranks:  # how far a passive reaches, while you read about it
		var a: Dictionary = Data.of(me).abilities[hud.telling]
		if a.has("passive") and Game.wide(me, hud.telling) > 0:
			world.marks.reach(world.at(me), Game.wide(me, hud.telling), Marks.YOURS, 0.8, 24, world.clock * 0.012)
	if me.target and not me.target.dead:
		world.marks.sight(world.at(me.target), me.target.r + 30, Color("d9a6ff") if me.target.team == me.team else Marks.THEIRS, 1, world.clock * 0.16)

## Where an ability will land. Every marker covers exactly what the rules in Game will hit: a body is hit once its edge is inside.
func _aim(h: Unit, key: String, to: Vector2, foe: bool) -> void:
	var on := world.marks
	var a: Dictionary = Data.of(h).abilities[key]
	var wide := Game.wide(h, key)
	var c := Sides.area(h.team, h.id)
	var p := world.at(h)
	var d := (to - p).normalized() if to.distance_to(p) > 1 else Vector2.from_angle(h.face)
	var done: float = 1 - h.cast.t / h.cast.dur if h.cast and h.cast.key == key else 0.0
	var turn := world.clock * 0.02
	if a.has("lock"):
		on.reach(p, a.range, c, 0.8)
		var t := g.lock_target(h, to)
		if t and a.has("richer"):
			on.sight(world.at(t), 84, c, 1, turn * 8)
		elif t:  # anyone in this line takes the bullet instead
			on.lane(p + (world.at(t) - p).normalized() * Game.MUZZLE, world.at(t), wide / 2, c, 0.8)
			on.sight(world.at(t), 84, c, 1, turn * 8)
	elif a.has("prey"):
		on.reach(p, a.range, c, 0.8)
		var t := g.single_out(h, to, a.range)
		if t:
			on.sight(world.at(t), t.r + 34, c, 1, turn * 8)
	elif a.has("pick"):
		on.reach(p, a.range, c, 0.7)
		var t := g.pick_target(h, to, a.range)
		on.area(world.at(t), wide, c, 1, done, turn)
		on.sight(world.at(t), t.r + 34, c, 1, turn * 8)
	elif a.range <= 0:
		on.area(p, wide, c, 1, done, turn)
	elif h.sub == "kratt" and key == "Q":
		on.sweep(p, Data.KRATT.tip, a.range, d.angle() - Data.KRATT.sweep_arc / 2, Data.KRATT.sweep_arc, c, 1, done)
	elif h.sub == "kalthoff" and key == "W":  # where the turret will stand, and how far it will shoot
		var q := p + d * minf(a.range, p.distance_to(to))
		if not foe:
			on.reach(p, a.range, c, 0.5)
			on.reach(q, Data.TURRET.range, c, 0.8, 40, turn * 0.3)
		on.area(q, Data.TURRET.r * 1.8, c, 1, done, turn)
	elif a.get("aim") in ["spot", "leap"]:
		if not foe:
			on.reach(p, a.range, c, 0.7)
		on.area(p + d * minf(a.range, p.distance_to(to)), wide, c, 1, done, turn)
	elif a.get("aim") == "cone":
		on.sweep(p, a.range * 0.3, a.range, d.angle() - a.get("arc", Data.CONDAMNE.melt_arc) / 2, a.get("arc", Data.CONDAMNE.melt_arc), c, 1, done)
		if key == "W" and h.shape() == "wolfe" and h == me and h.root <= 0:  # and where it throws him
			on.reach(p - d * Data.WOLFE.recoil, h.r, c, 0.8, 5, turn)
	elif a.get("aim") == "wall":
		if not foe:
			on.reach(p, a.range, c, 0.7)
		var q := p + d * minf(a.range, p.distance_to(to))
		on.lane(q - d.orthogonal() * wide / 2, q + d.orthogonal() * wide / 2, Data.CONDAMNE.wall_half, c, 1, 0, done)
	elif h.sub + key == "ruthvenW":
		on.sweep(p, 52, a.range, d.angle() - Data.RUTHVEN.arc / 2, Data.RUTHVEN.arc, c, 1, done)
	elif a.get("aim") == "guard":
		world.bulwark.cover(p, d.angle(), c, 0.6 + 0.4 * done)
	elif h.shape() + key in ["swanQ", "werewolfW"] or h.sub + key == "golemW":
		on.lane(p, p + d * a.range, wide / 2, c, 1, 1, done)
	elif h.sub == "augustine" and key == "E":
		on.lane(p, p + d * a.range, Data.CHARGE_WIDE, c, 1, 1, done)
	else:  # Kratt's wind pulls, so its arrows run back to him
		on.lane(p + d * Game.MUZZLE, p + d * (Game.MUZZLE + a.range), wide / 2, c, 1, -1 if h.sub + key == "krattE" else 1, done)

func _ring(p: Vector2, r: float, l: float, c: Color) -> void:
	rings.append({ p = p, r = r, l = l, m = l, c = c })

## Whether `e` happened to a hero the player cannot see. Showing it would give away where they hide.
func _unseen(e: Dictionary) -> bool:
	if e.k in ["hit", "dmg", "level", "learn", "text", "mute", "tithe"]:
		for h in g.heroes:
			if h.id == e.get("id", -1):
				return not world.shown(h)
	return false

func _events() -> void:
	for e in g.events:
		if _unseen(e):
			continue
		var seen: bool = e.has("pos") and world.in_view(e.pos, 100) and not (me and Game.dimmed(me, e.pos, 60))
		var mine: bool = me != null and e.get("id", -1) == me.id
		match e.k:
			"atk":
				world.last_hit[e.id] = world.clock
				if seen:
					_attack_seen(e)
			"burn":
				if seen:
					sounds.play("catch", 0.7)
			"hit":
				if seen and not e.get("beam"):  # the beam throws its own sparks
					if e.get("fire") and e.get("dot"):
						continue  # Flames shows them burning
					if e.get("dot"):
						world.puff(e.pos, 60, null, 2, FIRE if e.burn else Sides.of(e.team, Thickets.GOLD if e.with == "greenman" else Growths.ROT), 90, 5, 0.5)
						continue
					_hit_seen(e)
			"dmg":
				if me and (e.hero or e.src == me.id):
					var ours: bool = mine or e.src == me.id  # other people's fights are kept smaller
					hud.overlay.blow(e.pos, str(e.n), Look.BAD if mine else Color("ffd54a") if e.crit else Flames.FIRE if e.get("fire") else Color("dca0f2") if e.dot else Color.WHITE, 19 if e.dot or not ours else clampi(21 + e.n / 14, 22, 36) + (6 if e.crit else 0), not e.dot and ours)
			"mend":
				if not seen or e.kind != "hero" or not me:
					continue
				var to: Unit = g.heroes.filter(func(h): return h.id == e.id)[0]
				if not world.shown(to):
					continue
				if e.from >= 0 and not to.vine:  # what the Green Man drains is seen on his vines
					var lent := g.heroes.any(func(h): return h.id == e.from and h.sub == "greenman" and h.team == to.team)
					world.growths.flow(e.at, to, Thickets.SPRING if lent else Growths.MINT)
				told_mend[e.id] = told_mend.get(e.id, 0.0) + e.n
			"steal":
				var thief: Unit = g.heroes.filter(func(h): return h.id == e.id)[0]
				if seen and world.shown(thief):
					world.growths.flow(e.at, thief, Winds.STEEL)
			"pluck":
				if seen:
					world.puff(e.pos, 30, null, 12 if e.big else 7, Sides.of(e.team, Growths.MINT), 150, 7, 0.7)
					sounds.play("land", 0.9, 1.3)
			"doom":
				if seen:
					_ring(e.pos, 150, 0.5, Sides.mark(e.team, Risen.SOUL))
					world.risen.dig(e.pos, 46, e.team, true)
					sounds.play("drum", 1.5)
				if seen or mine:
					hud.overlay.word(e.pos + Vector2(0, -110), "Fights on", Sides.mark(e.team, Risen.SOUL), 26)
			"text": hud.overlay.word(e.pos, e.s, { bad = Look.BAD, deny = Color("d9a6ff"), gold = Color("ffd54a"), fire = Flames.FIRE }[e.c], 24)
			"coin":
				if mine:
					hud.overlay.word(e.pos + Vector2(0, -40), "+%d%s" % [e.n, " assist" if e.get("assist") else ""], Color("ffd54a"), 27 if e.own else 20)
					_paid(e)
			"landed":
				if mine:
					hud.overlay.word(e.pos + Vector2(0, -75), "Landed!", Color("9df0ff"), 24)
					sounds.play("land", 1.2)
			"level":
				world.puff(e.pos, 40, null, 18, Color("ffd65a"), 230, 6, 0.8)
				if mine:
					sounds.play("level")
					hud.feed("Level %d. You can %s %s" % [e.level, "upgrade" if me.ranks.R else "learn", Data.HEROES[me.sub].abilities.R.name] if e.level in Data.RULES.ult_levels and g.can_learn(me, "R") else "Level %d" % e.level)
			"learn":
				if mine:
					sounds.play("land", 1.0)
					world.puff(e.pos, 40, null, 10, Color("ffd65a"), 170, 5, 0.6)
			"use":
				world.last_hit[e.id] = world.clock
				if seen:
					_ability_seen(e)
			"cry":
				for i in 3:
					_ring(e.pos, e.r * (1 - i * 0.3), 0.9 - i * 0.2, Sides.mark(e.team, Color("ffd54a")))
				world.puff(e.pos, 40, null, 26, Sides.of(e.team, Color("ffd65a")), 420, 7, 0.8)
				if seen:
					sounds.play("horn", 1.5)
			"boom":
				if seen:
					world.puff(e.pos, 40, null, 10, SMOKE, 150, 22, 0.9, true)
					world.puff(e.pos, 40, null, 8, FIRE, 220, 7, 0.35)
					sounds.play("boom", 0.4)
			"blast":
				if seen:
					world.flames.blast(e.pos, e.r, e.big, e.team)
					world.puff(e.pos, 30, null, 16 if e.big else 8, Color("4a3a38"), 210 if e.big else 130, 24 if e.big else 15, 1.1, true)
					sounds.play("pyre" if e.big else "burst", 1.5 if e.big else 0.9)
					world.shake = maxf(world.shake, 10 if e.big else 3)
			"slam":
				if seen:
					_ring(e.pos, e.r, 0.45, Sides.mark(e.team, Color("ff785a") if e.god else Color("ffe082")))
					world.puff(e.pos, 20, null, 14, Color("d2b482"), 260, 14, 0.7, true)
					sounds.play("boom", 0.7)
					world.shake = 7
			"veil":
				if me == null or g.heroes.any(func(h): return h.id == e.id and h.team == me.team):
					if seen:
						world.puff(e.pos, 50, null, 8, Sides.of(e.team, Winds.AIR), 150, 9, 0.7, true)
						sounds.play("wind", 0.5)
			"unveil":
				if seen and (me == null or e.id == me.id or g.heroes.any(func(h): return h.id == e.id and world.shown(h))):
					world.puff(e.pos, 70, null, 12, Sides.of(e.team, Winds.STRAW), 190, 5, 0.6)
					world.puff(e.pos, 30, null, 5, Color("cdb98f"), 110, 16, 0.7, true)
					sounds.play("wind", 0.4)
			"snap":
				if seen:
					_ring(e.pos, 80, 0.4, Sides.mark(e.team, Color("dce4e8")))
					sounds.play("thud", 1.5)
			"spawn", "summon":
				if e.k == "spawn":
					world.arrive(e.id)
				if e.k == "spawn" and mine:
					world.look_at_point = me.pos
				if seen:
					_ring(e.pos, 110, 0.7, Color("aae1ff"))
			"bounce":
				if seen:
					world.powder.bounce(e)
					sounds.play("ping", 0.9 if e.look == "pair" else 0.55 if e.look == "stray" else 0.4, 1 + 0.12 * e.n + randf_range(-0.05, 0.05))
			"bless":
				if seen:
					world.powder.bless(e)
					sounds.play("bell", 1.1, 1 + 0.1225 * e.n)
					world.shake = maxf(world.shake, 3)
			"smoke":
				if seen:
					world.puff(e.pos, 20, null, 9, Color("6d5a50"), 240, 7, 0.5)
					sounds.play("clash", 0.7, 0.7)
					sounds.play("hiss", 1.2)
			"blind":
				if mine:
					hud.overlay.glare = 1.25
					peek = Vector2.INF
					sounds.play("ringing", 1.2)
				if (seen or mine) and g.heroes.any(func(h): return h.id == e.id and world.shown(h)):
					hud.overlay.word(e.pos + Vector2(0, -90), "Blinded", Sides.of(e.team, Powder.LIGHT), 26)
			"fort":
				if seen:
					_ring(e.pos, e.r, 0.5, Sides.mark(e.team, Bulwark.STEEL))
					sounds.play("horn", 1.3)
					sounds.play("roots", 1.2)
					world.shake = maxf(world.shake, 7)
			"net":
				if seen:
					_ring(e.pos, e.r, 0.35, Sides.mark(e.team, Hunt.BONE))
					world.hunt.land(e)
					sounds.play("thud", 1.0, 1.3)
			"scatter":
				if seen:
					world.hunt.scatter(e)
			"turn":
				if seen and (me == null or g.heroes.any(func(h): return h.id == e.id and world.shown(h))):
					world.hunt.turn(e)
					if e.form:
						_ring(e.pos, 190, 0.6, Sides.mark(e.team, Hunt.AMBER))
						world.shake = maxf(world.shake, 6)
					sounds.play("snarl" if e.form else "wind", 1.4 if e.form else 0.6)
			"pounce":
				if seen:
					_ring(e.pos, e.r, 0.35, Sides.mark(e.team, Hunt.BONE))
					world.hunt.pounce(e)
					world.shake = maxf(world.shake, 4)
					sounds.play("thud", 1.5, 0.8)
			"maul":
				if seen:
					world.hunt.bite(e)
					sounds.play("snarl", 0.9, 1.3)
			"crash":
				if seen:
					_ring(e.pos, e.r, 0.35, Sides.mark(e.team, Tremors.EMBER))
					world.tremors.crash(e)
					sounds.play("boom", 1.1 if e.id >= 0 else 0.8, 0.85 if e.id >= 0 else 1.1)
					sounds.play("thud", 1.3, 0.7)
					world.shake = maxf(world.shake, 9 if e.id >= 0 else 6)
			"tremor":
				if seen:
					world.tremors.tremor(e)
					sounds.play("boom", 1.0, 0.72 + 0.05 * (e.left % 2))
					sounds.play("drum", 0.9, 0.8)
					world.shake = maxf(world.shake, 9)
			"grab":
				if seen:
					world.puff(e.pos, 90, null, 7, Tremors.DUST, 120, 14, 0.5, true)
					sounds.play("thud", 1.3, 0.9)
					sounds.strike("heavy", 0.8)
			"hurl":
				if seen:
					sounds.play("scythe", 1.2, 0.6)
					sounds.play("wind", 0.7, 0.9)
			"shatter":
				if seen:
					world.tremors.shatter(e)
					sounds.play("boom", 0.8, 1.35)
					sounds.strike("stone", 1.0)
					world.shake = maxf(world.shake, 5)
			"quake":
				if seen:
					world.thickets.quake(e.pos, e.r, e.a, e.team)
					sounds.play("boom", 1.0)
					sounds.play("roots", 0.9)
					world.shake = maxf(world.shake, 8)
			"latch":
				if seen:
					world.thickets.leaves(e.pos, 80, 10, e.team, 240)
					sounds.play("thud", 1.3)
			"torn":
				if seen:
					world.thickets.leaves(e.pos, 80, 12, e.team, 260)
					sounds.play("roots", 0.5, 1.5)
			"quick":
				if seen and (me == null or g.heroes.any(func(h): return h.id == e.id and world.shown(h))):
					world.thickets.leaves(e.pos, 80, 12, e.team, 250)
					sounds.play("wind", 0.45, 1.3)
			"rouse":
				if seen:
					_ring(e.pos, 110, 0.6, Sides.mark(e.team, Thickets.SPRING))
					if e.by != e.id and e.by in world.figures:
						world.figures[e.by].gesture("R")
					sounds.play("roots", 0.8)
			"wake":
				if seen:
					_ring(e.pos, 190, 0.7, Sides.mark(e.team, Thickets.SPRING))
					world.thickets.bloom(e.id, e.pos, e.team)
					sounds.play("bloom", 1.4)
			"mute":
				if mine:
					armed = ""
				if seen:
					hud.overlay.word(e.pos + Vector2(0, 60), "Interrupted" if e.cut else "Silenced", Sides.mark(e.team, Edicts.VIOLET), 26)
					_ring(e.pos, 90, 0.35, Sides.mark(e.team, Edicts.VIOLET))
					sounds.play("hush", 0.7, 1.25)
			"tithe":
				if seen:
					hud.overlay.word(e.pos + Vector2(0, -55), "-%d mana" % e.n, Color("9dbcff"), 24)
					world.edicts.burnt(e.pos, e.n, e.team)
					sounds.play("flare", 0.6, 1.4)
			"interdict":
				if seen:
					_ring(e.pos, e.r, 0.5, Sides.mark(e.team, Edicts.VIOLET))
					world.puff(e.pos, 20, null, 16, Sides.of(e.team, Edicts.VIOLET), 360, 7, 0.7)
					sounds.play("toll", 1.5)
					world.shake = maxf(world.shake, 6)
			"clank":
				if seen and world.bulwark.clank(e.pos, e.has("wood")):
					sounds.strike("stone" if e.has("wood") else "blade", 0.5)
			"lift":
				if seen:
					world.puff(e.pos, 10, null, 4, Bulwark.DUST, 90, 12, 0.5, true)
			"drink":
				var who: Unit = g.heroes.filter(func(h): return h.id == e.id)[0]
				if seen and world.shown(who):
					world.crimson.drink(who, e.pos, e.n)
				if mine:
					told_mend[e.id] = told_mend.get(e.id, 0.0) + e.n
			"stab":
				if seen:
					world.crimson.cut(e.pos, e.a, e.team, 210, true)
					sounds.strike("heavy", 0.7)
			"turned":
				if seen:
					world.crimson.turned(e.pos, (e.pos - g.heroes.filter(func(h): return h.id == e.id)[0].pos).angle(), e.team)
					sounds.play("parry", 0.9, randf_range(0.94, 1.06))
			"riposte":
				if seen:
					if e.id in world.figures:
						world.figures[e.id].gesture("riposte")
					world.crimson.cut(e.pos, e.a, e.team, 260, true)
					sounds.play("scythe", 1.1, 1.8)
					sounds.strike("heavy", 0.9)
					world.shake = maxf(world.shake, 4)
			"duel":
				if seen:
					_ring(e.pos, 130, 0.45, Sides.mark(e.team, Crimson.MOON))
					world.crimson.challenge(e.pos, e.team)
					sounds.play("slap", 1.3)
					sounds.play("duel", 0.9)
			"satisfied":
				if seen:
					_ring(e.pos, 120, 0.5, Sides.mark(e.team, Crimson.MOON))
					sounds.play("parry", 0.8, 0.8)
			"trade":
				var both := g.heroes.filter(func(h): return h.id in [e.id, e.on])
				if both.size() == 2 and (seen or world.in_view(e.at)):
					var he: Unit = both[0] if both[0].id == e.id else both[1]
					if world.shown(he) or world.shown(both[0] if he == both[1] else both[1]):
						world.crimson.trade(he, both[0] if he == both[1] else both[1], e.team, e.share)
						hud.overlay.word(e.pos + Vector2(0, -60), "-%d" % e.n, Look.BAD if e.on == (me.id if me else -1) else Sides.of(e.team, Crimson.MOON), 30)
						hud.overlay.word(e.at + Vector2(0, -60), "+%d" % e.got, Growths.MINT, 30)
						sounds.play("exchange", 1.5)
						sounds.play("bats", 1.1, 0.9)
						world.shake = maxf(world.shake, 7)
			"rain":
				if seen:
					_ring(e.pos, e.r, 0.35, Sides.mark(e.team, Risen.SOUL))
					world.risen.land(e.pos, e.r, e.team)
					world.shake = maxf(world.shake, 3)
					sounds.play("patter", 1.2)
			"grave":
				if seen:
					_ring(e.pos, e.r, 0.4, Sides.mark(e.team, Risen.SOUL))
					world.risen.dig(e.pos, 46, e.team, true)
					sounds.play("roots", 1.0)
			"rise":
				if seen:
					world.risen.dig(e.pos, 32, e.team)
					sounds.play("bones", 0.5)
			"plant":
				if seen:
					_ring(e.pos, e.r, 0.6, Sides.mark(e.team, Risen.SOUL))
					world.risen.dig(e.pos, 52, e.team, true)
					sounds.play("drum", 1.5)
					world.shake = maxf(world.shake, 6)
			"rapid":
				world.last_hit[e.id] = world.clock
				if seen:
					world.clockwork.fire(e, 0.55)
					sounds.play("bang", 0.6 if mine else 0.4, randf_range(1.35, 1.5))
			"setup":
				if seen:
					world.clockwork.setup(e)
					sounds.play("ratchet", 1.1)
			"keg":
				if seen:
					_ring(e.pos, e.r, 0.3, Sides.mark(e.team, Powder.FIRE))
					world.clockwork.blow(e)
					world.puff(e.pos, 30, null, 12, Clockwork.WOOD, 420, 7, 0.7)
					sounds.play("burst", 1.5, 0.8)
					sounds.play("boom", 1.3)
					world.shake = maxf(world.shake, 9)
			"die" when e.sub == "turret":
				if seen:
					world.puff(e.pos, 50, null, 9, Sides.of(e.team, Clockwork.BRASS), 190, 4, 0.7)
					world.puff(e.pos, 30, null, 5, SMOKE, 80, 15, 0.8, true)
					sounds.play("ratchet", 0.9, 1.6)
					sounds.play("bones", 0.9, 0.8)
			"die" when e.sub in ["risen", "banner"]:
				if seen:
					world.puff(e.pos, 30, null, 5, Color("e8dcc0"), 110, 5, 0.6)
					world.puff(e.pos, 40, null, 4, Sides.of(e.team, Risen.SOUL), 90, 6, 0.8)
					sounds.play("bones", 0.5 if e.sub == "risen" else 1.2)
			"die":
				if seen and e.kind != "struct":
					world.puff(e.pos, 30, null, 7, SMOKE, 90, 16, 0.7, true)
					if e.kind != "hero" or me == null or g.heroes.any(func(h): return h.id == e.id and world.shown(h)):
						_death_seen(e)
			"fall":
				world.puff(e.pos, 90, null, 40, SMOKE, 330, 46, 2.0, true)
				if seen:
					world.shake = 16
					sounds.play("boom", 1.3)
				if me and e.sub != "throne":
					sounds.play("horn")
					hud.feed(_fall_text(e))
					if e.sub == "circle" and g.vulnerable(g.thrones[e.team]):
						hud.feed(("%s wakes. Now he can be killed, and he strikes at heroes who come near" if e.team != me.team else "%s wakes to defend his throne. Now he can be killed") % Idols.NAMES[e.team])
			"call":
				if me and e.team == me.team:
					_called(e)
			"say":
				if me:
					hud.feed(e.s)
			"storm":
				sounds.play("rumble", 0.8)
				if me:
					hud.feed("A storm gathers. Lightning strikes brush, and the rain will make the river run fast")
			"ship":
				_ship(e, seen)
			"serpent":
				_serpent(e, seen)
			"beacon":
				_beacon(e, seen)
			"urn":
				_urn(e, seen)
			"bolt":
				world.wildfire.strike(e.pos)
				if seen:
					_ring(e.pos, e.r, 0.4, Color("fff2c8"))
					world.shake = maxf(world.shake, 9)
				if me == null or me.pos.distance_to(e.pos) < 2600:
					sounds.play("thunder", 1.3 if seen else 0.5)
			"kindled":
				if seen:
					sounds.play("flare", 1.0, 0.8)
			"cross":
				if seen:
					world.wonders.cross(e.pos)
					_ring(e.pos, 190, 0.8, Data.RING.c)
				if seen or mine:
					sounds.play("stones", 0.9)
	g.events.clear()
	if world.clock >= mend_t and told_mend:  # several heals land together, so they show as one number
		mend_t = world.clock + Data.LESHY.beat
		for h in g.heroes:
			if told_mend.get(h.id, 0.0) >= 1:
				hud.overlay.word(h.pos + Vector2(0, -35), "+%d" % roundi(told_mend[h.id]), Growths.MINT, 22)
		told_mend.clear()

## What a blow sounds like where it lands, by who struck it. Anyone not named here sounds like a blade up close and like a shot from afar.
const LANDS := { swan = "heavy", greenman = "heavy", golem = "heavy", jacinto = "shot", augustine = "blade", kratt = "blade", pike = "blade", leshy = "soft", condamne = "sear", jacques = "shot", corvino = "shot", kalthoff = "shot", sprite = "blade", stump = "blade", risen = "blade", wolfe = "shot", werewolf = "blade", ruthven = "blade" }

func _lands(who: String) -> String:
	return LANDS.get(who, "blade" if Data.HEROES.has(who) and Data.HEROES[who].proj <= 0 else "shot")

## A blow lands. Yours and those on you are loud and large. Everyone else's stay in the background, and troops hitting troops barely show.
func _hit_seen(e: Dictionary) -> void:
	var ours: bool = me != null and e.by == me.id
	var on_me: bool = me != null and e.id == me.id
	var hero_did: bool = g.heroes.any(func(h): return h.id == e.by)
	var what := _lands(e.with)
	var weight := clampf(0.45 + e.share * 2.2 + (0.25 if e.cast else 0.0) + (0.3 if e.crit else 0.0), 0.45, 1.5)
	if e.kind == "troop":  # they have little health, so a share of it says too much
		weight = clampf(0.5 + e.n / 260.0 + (0.3 if e.crit else 0.0), 0.5, 1.2)
	elif e.kind == "struct":
		weight = 0.7
	if e.echo:
		weight *= 0.6
	var level := 1.0 if ours or on_me and hero_did else 0.3 if on_me and e.share < 0.05 else 0.5 if hero_did or e.kind == "hero" else 0.22
	world.impacts.hit(e, what, weight, level)
	if e.echo:
		return
	sounds.strike("stone" if e.kind == "struct" else what, (1.0 if ours else 0.6 if on_me else 0.28 if hero_did else 0.1) * lerpf(0.7, 1.15, clampf(weight, 0, 1)))
	if on_me:
		sounds.strike("taken", clampf(0.35 + e.share * 6, 0.35, 1.3))
		hud.overlay.sting = maxf(hud.overlay.sting, clampf(e.share * 7, 0.15, 1.0))
	elif ours and (e.cast or e.crit) and e.kind != "struct":
		sounds.strike("heavy", 0.9 if e.kind == "hero" else 0.5)

func _death_seen(e: Dictionary) -> void:
	var ours: bool = me != null and e.by == me.id
	if e.kind == "hero":
		if e.sub == "ruthven":
			world.crimson.flock(e.pos, 9, e.team, null, 300, 70)
			sounds.play("bats", 1.0)
		if ours:
			sounds.play("triumph", 1.3)
			world.shake = maxf(world.shake, 8)
		else:
			sounds.play("heavy", 0.8)
		return
	sounds.strike("slain", 0.85 if ours else 0.14)
	world.impacts.topple(e, 1.0 if ours else 0.6)

## Offerings coming in. A kill of your own rings out, and each that follows quickly rings a step higher. A share of someone else's is one small clink.
const STEPS := [1.0, 1.1225, 1.2599, 1.4983, 1.6818]
var run_of := 0
var run_till := 0.0

func _paid(e: Dictionary) -> void:
	if e.get("bounty"):
		sounds.play("hoard", 1.2 if e.own else 0.8)
	elif e.own:
		run_of = mini(run_of + 1, STEPS.size() - 1) if world.clock < run_till else 0
		run_till = world.clock + 2.5
		sounds.play("coins", 1.15, STEPS[run_of])
	else:
		sounds.play("clink", 0.45, randf_range(0.95, 1.05))
	if e.own:
		world.impacts.pay(e.pos, me, 12 if e.get("bounty") else clampi(roundi(e.n / 11.0), 2, 7))
		hud.earn()

func _attack_seen(e: Dictionary) -> void:
	if e.kind == "struct":
		sounds.play("thud" if e.sub != "guardian" else "buzz" if e.team else "bellow", 0.5 if e.sub != "guardian" else 0.9)
	elif e.sub == "augustine":
		sounds.play("clash", 0.5 if me and e.id == me.id else 0.3)
	elif e.sub == "kratt":
		sounds.play("scythe", 0.6 if me and e.id == me.id else 0.35)
	elif e.sub == "leshy":
		sounds.play("spores", 0.35)
	elif e.sub == "condamne":
		sounds.play("flare", 0.45)
	elif e.sub == "osman":
		sounds.play("bow", 0.8)
	elif e.sub == "swan":
		sounds.play("scythe", 0.35, 0.8)
	elif e.sub == "wolfe":
		world.hunt.fire(e.pos, e.a, e.team, false, Data.HEROES.wolfe.range, Data.WOLFE.spread * 1.5)
		sounds.play("bang", 0.85, 0.8)
	elif e.sub == "werewolf":
		sounds.play("scythe", 0.5 if me and e.id == me.id else 0.3, 1.15)
	elif e.sub == "corvino":
		world.powder.fire(e)
		sounds.play("bang", 0.75, 1.0 if e.get("again") else 1.1)
	elif e.sub == "kalthoff":
		world.clockwork.fire(e)
		sounds.play("bang", 0.65, randf_range(1.2, 1.3))
		sounds.play("clink", 0.25, 0.7)
	elif e.sub == "turret":
		world.clockwork.fire(e, 0.42)
		sounds.play("bang", 0.22, randf_range(1.7, 1.9))
	elif e.sub == "ruthven":
		sounds.play("scythe", 0.45 if me and e.id == me.id else 0.28, 1.7)
	elif e.sub == "greenman":
		sounds.play("roots", 0.3, 1.6)
	elif e.sub == "golem":
		sounds.play("wind", 0.35, 0.7)
	elif e.sub == "jacinto":
		_pistol(e, g.heroes.any(func(h): return h.id == e.id and not h.left), false)
	elif e.sub == "risen":
		sounds.play("clash", 0.2)
	elif e.sub == "shot" and e.team == 0:
		sounds.play("bow", 0.3)
	elif e.sub == "shot":  # a ba-bird spits fire
		world.puff(e.pos + Vector2.from_angle(e.a) * 34, 62, e.a, 6, FIRE, 190, 8, 0.28)
		sounds.play("spit", 0.25)
	elif e.sub in ["jacques", "cannon"]:
		var big: bool = e.sub == "cannon"
		var p: Vector2 = e.pos + Vector2.from_angle(e.a) * (150 if e.kind == "hero" else 66)
		world.puff(p, 34 if big else 110 if e.kind == "hero" else 52, e.a, 8 if big else 4, SMOKE, 130, 16 if big else 11, 1.0, true)
		world.puff(p, 34 if big else 110 if e.kind == "hero" else 52, e.a, 9 if e.head else 3, Sides.of(e.team, FIRE) if e.head else FIRE, 300 if e.head else 200, 8 if e.head else 6, 0.25 if e.head else 0.18)
		sounds.play("boom" if big else "bang", 1.3 if e.head else 0.8 if e.kind == "hero" else 0.22)

## One of Jacinto's pistols goes off: a small flash, and a lick of smoke that drifts back over the lock. loud: it was an ability.
func _pistol(e: Dictionary, left: bool, loud: bool) -> void:
	var at := Vector3(e.pos.x + cos(e.a) * 70, 110, e.pos.y + sin(e.a) * 70)
	if world.figures.get(e.id) is Figure:
		at = world.figures[e.id].muzzle(left)
	var p := Vector2(at.x, at.z)
	world.puff(p, at.y, e.a, 9 if loud else 4, SMOKE, 190 if loud else 120, 15 if loud else 9, 1.0, true)
	world.puff(p, at.y, e.a, 8 if loud else 4, Sides.of(e.team, Edicts.VIOLET if e.get("key") == "Q" else Edicts.MANA) if loud else FIRE, 300 if loud else 190, 8 if loud else 5, 0.24 if loud else 0.16)
	sounds.play("bang", 1.15 if loud else 0.62, 1.05 if loud else 1.3)

func _ability_seen(e: Dictionary) -> void:
	if e.sub == "jacinto":
		if e.key in ["Q", "W"]:
			_pistol(e, e.key == "W", true)
		elif e.key == "E":
			sounds.play("hush", 1.5)
			world.puff(e.pos + Vector2.from_angle(e.a) * 40, 115, e.a, 8, Sides.of(e.team, Edicts.PALE), 420, 6, 0.35)
		return
	if e.sub == "ruthven":  # whoever the point, the glove or the hand reaches has an event of their own
		if e.key == "Q":
			sounds.play("scythe", 1.2, 1.45)
			sounds.play("bats", 0.9)
		elif e.key == "W":
			sounds.play("parry", 0.45, 1.3)
		elif e.key == "E":
			sounds.play("wind", 0.4, 1.7)
		return
	if e.sub == "leshy":
		if e.key in ["Q", "W"]:
			world.puff(e.pos + Vector2.from_angle(e.a) * 60, 100, e.a, 8, Sides.of(e.team, Growths.ROT if e.key == "Q" else Growths.MINT), 200, 9, 0.5)
		sounds.play({ Q = "spit", W = "spores", E = "roots", R = "bloom" }[e.key], 1.2 if e.key in ["E", "R"] else 0.9)
		if e.key == "R":
			world.shake = 7
		return
	if e.sub == "kratt":
		sounds.play({ Q = "scythe", W = "wind", E = "wind", R = "storm" }[e.key], { Q = 1.4, W = 0.6, E = 1.2, R = 1.5 }[e.key])
		if e.key in ["W", "R"]:
			world.puff(e.pos, 60, null, 16 if e.key == "R" else 10, Sides.of(e.team, Winds.STRAW), 300, 5, 0.7)
			world.puff(e.pos, 16, null, 8, Color("cdb98f"), 200, 20, 0.8, true)
		if e.key == "R":
			world.shake = 6
		return
	if e.sub == "condamne":
		sounds.play({ Q = "flare", W = "sheet", E = "sheet", R = "kindle" }[e.key], { Q = 0.8, W = 1.2, E = 1.0, R = 1.3 }[e.key])
		return
	if e.sub == "osman":
		if e.key == "Q":
			sounds.play("volley", 1.2)
		return
	if e.sub == "corvino":
		if e.key == "Q":
			world.powder.fire(e, 1.5)
			world.powder.fire(e.merged({ again = true }), 1.5)
			sounds.play("bang", 1.3)
			sounds.play("boom", 0.5, 1.3)
			world.shake = maxf(world.shake, 4)
		elif e.key == "W":
			sounds.play("wind", 0.35, 1.5)
		elif e.key == "E":
			world.powder.flash(e)
			sounds.play("flare", 1.2, 1.3)
			sounds.play("bang", 0.7, 1.5)
		else:
			world.powder.fire(e, 1.6, true)
			sounds.play("bang", 1.4, 0.85)
			sounds.play("bell", 1.2, 0.75)
			world.shake = maxf(world.shake, 8)
		return
	if e.sub == "kalthoff":  # the shots and the keg have events of their own
		if e.key in ["W", "E"]:
			sounds.play("wind", 0.45, 1.5 if e.key == "W" else 1.1)
		elif e.key == "R":
			world.clockwork.wind(e)
			sounds.play("ratchet", 1.4, 0.8)
			sounds.play("ratchet", 1.2, 1.3)
			sounds.play("bell", 0.5, 1.5)
			world.shake = maxf(world.shake, 4)
		return
	if e.sub == "greenman":
		if e.key != "E":  # the slam has an event of its own
			sounds.play("roots", 1.2 if e.key == "Q" else 0.7, 1.0 if e.key == "Q" else 1.4)
			if e.key == "W":
				sounds.play("scythe", 0.9, 0.8)
		return
	if e.sub == "golem":  # what lands has an event of its own
		if e.key == "Q":
			world.puff(e.pos, 10, null, 14, Tremors.DUST, 220, 20, 0.7, true)
			world.tremors.chips(e.pos, 8, 8, e.team, 260, 0.8)
			sounds.play("thud", 1.2, 0.75)
			sounds.play("wind", 0.6, 0.7)
		elif e.key == "E":
			sounds.play("scythe", 1.0, 0.55)
		return
	if e.sub == "swan":
		if e.key == "Q":
			world.bulwark.bash(e.pos, e.a, e.team)
			sounds.play("thud", 1.5)
		elif e.key == "W":
			world.puff(e.pos + Vector2.from_angle(e.a) * 62, 8, null, 9, Bulwark.DUST, 130, 15, 0.6, true)
			sounds.play("thud", 1.1, 0.8)
		return
	if e.sub == "wolfe":
		if e.key == "Q":
			sounds.play("wind", 0.7, 1.6)
		elif e.key == "W":
			world.hunt.fire(e.pos, e.a, e.team, true, Data.HEROES.wolfe.abilities.W.range, Data.HEROES.wolfe.abilities.W.arc)
			world.shake = maxf(world.shake, 7)
			sounds.play("boom", 1.3, 1.25)
		elif e.key == "E":
			world.hunt.rake(e.pos, e.a, e.team)
			sounds.play("scythe", 1.3, 0.9)
		return
	if e.sub == "werewolf":
		if e.key == "Q":
			world.puff(e.pos, 10, null, 10, Hunt.DUST, 200, 16, 0.6, true)
			sounds.play("snarl", 0.6, 1.5)
		elif e.key == "E":
			for h in g.heroes:
				if h.id == e.id:
					world.hunt.howl(e.pos, Game.wide(h, "E"), e.team)
			world.shake = maxf(world.shake, 4)
			sounds.play("howl", 1.4)
		return
	if e.sub == "jacques" and e.key != "W":
		var p: Vector2 = e.pos + Vector2.from_angle(e.a) * 150
		world.puff(p, 110, e.a, 14, SMOKE, 260, 20, 1.2, true)
		world.puff(p, 110, e.a, 8, Sides.of(e.team, FIRE), 320, 9, 0.25)
		sounds.play("bang", 1.4)
		if e.key == "R":
			world.shake = 8
	elif e.sub == "augustine" and e.key == "Q":
		sounds.play("clash", 1.6)

func _fall_text(e: Dictionary) -> String:
	var us: bool = e.team != me.team
	var lane := "" if e.lane < 0 else " in lane %d" % (e.lane + 1)
	match e.sub:
		"tower2": return ("Second tower destroyed%s. You unlocked an item slot" if us else "Your second tower fell%s. The enemy unlocked an item slot") % lane
		"guardian": return ("Base guardian destroyed%s. That gate is open" if us else "Your base guardian fell%s. That gate is open") % lane
		"circle": return ("Summoning circle destroyed. No more enemy troops%s" if us else "Your summoning circle is gone. No more of your troops%s") % lane
	return ("First tower destroyed%s" if us else "Your first tower was destroyed%s") % lane

func _tip_due(k: String) -> bool:
	match k:
		"learn": return g.next_learn(me) != ""
		"buy": return g.t < 25 and me.items.is_empty() and not me.boots and g.at_shop(me)
		"go": return g.t < 60 and GameMap.in_base(me.pos) == me.team and not g.at_shop(me)
		"white":
			for u in g.near(me.pos, 750):
				if u.kind == "troop" and g.one_hit(me, u):
					return true
		"skill":
			for h in g.heroes:
				if me.thrown == 0 and h.team != me.team and not h.dead and g.sees(me.team, h) and h.pos.distance_to(me.pos) < 900:
					return true
		"tower":
			for u in g.near(me.pos, 1050):
				if u.kind == "struct" and u.team != me.team and u.attack_range > 0:
					return true
		"dive": return g.structs[1 - me.team].any(func(l): return l.values().any(func(u): return not u.dead and u.target == me and u.grudge == me))
		"beam": return g.structs[1 - me.team].any(func(l): return not l.tower2.dead and l.tower2.burning and l.tower2.target == me)
		"guard": return me.pos.distance_to(GameMap.CORNER[1 - me.team]) < GameMap.TERRACE + 350
		"brush": return me.brush >= 0
		"night": return Hours.is_night(g.t)
		"storm": return Weather.wet(g) > 0.5 and absf(Scenery.river(me.pos)) < 900
		"fire": return g.zones.any(func(z): return z.look in ["bolt", "wildfire"] and z.pos.distance_to(me.pos) < 1100)
		"ring": return Hours.is_night(g.t) and GameMap.ring_at(me.pos, 1500) >= 0
		"beacon": return not Beacons.too_wet(g) and GameMap.beacons.any(func(p): return p.distance_to(me.pos) < 700)
		"ship": return g.zones.any(func(z): return z.look == "ship" and z.won < 0)
		"serpent": return g.serpent_up
		"urn": return not world.altars.seen() == Vector2.INF and Urn.the(g).falls <= 0
		"call": return g.t > 90 and g.heroes.any(func(h): return h.team == me.team and h != me and h.bot != "")
		"shop":
			var id := g.next_buy(me)
			return id != "" and me.offerings >= g.quote(me, id).price and g.t > 60 and not g.at_shop(me)
	return false

## First-match hints, each shown once.
func _tips(dt: float) -> void:
	if tip_t > 0:
		tip_t -= dt
		if hud.tip_text.text == TIPS.learn and not _tip_due("learn"):
			tip_t = 0
		hud.tip.visible = not hud.info.visible  # they share a place
		if tip_t <= 0:
			hud.tip.visible = false
		return
	for k in TIPS:
		if not told.has(k) and _tip_due(k):
			told[k] = true
			hud.tip_text.text = TIPS[k]
			hud.tip.reset_size()
			hud.tip.visible = true
			tip_t = 7
			return
