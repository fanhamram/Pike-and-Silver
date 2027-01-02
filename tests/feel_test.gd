extends SceneTree
## Checks what the player feels: presses a moment too early still count, and hits, kills and coins are seen and heard.
## godot --headless -s tests/feel_test.gd

var m: Main
var failed := 0

func ok(what: String, pass_: bool, detail = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func fresh(who: String) -> void:
	m.pick = who
	m.size = 1
	m.begin()
	m.g.next_wave = 1e9
	m.g.heroes[1].bot = ""
	for h in m.g.heroes:
		h.level = 6
		h.know(3)
		m.g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
	var at := GameMap.at(1, GameMap.lengths[1] / 2)
	put(m.me, at)
	put(m.g.heroes[1], at + Vector2(120, 0))
	m.world.look_at_point = at
	m.g.step()
	m.g.events.clear()

## Birds fly up from whoever the player sees, and give nobody else away.
func _flocks() -> void:
	fresh("jacques")
	var c := m.world.critters
	ok("flocks live off the roads, and not in brush or a base", c.flocks.size() >= 14 and c.flocks.all(func(f): return GameMap.road(f.at) > 400 and GameMap.brush_near(f.at, 100) < 0 and GameMap.in_base(f.at) < 0), c.flocks.size())
	var f: Dictionary = c.flocks.filter(func(q): return q.kind == "dove")[0]
	var foe: Unit = m.g.heroes[1]
	var go := func(mine: Vector2, his: Vector2) -> void:
		for pair in [[m.me, mine], [foe, his]]:
			pair[0].pos = pair[1]
			pair[0].prev = pair[1]
		m.world.look_at_point = f.at
		m.g.rehash()
		m.g._look()
		for i in 10:
			c.frame(0.03)
	var far: Vector2 = GameMap.HOME[0]
	go.call(far, GameMap.HOME[1])
	var calm: bool = f.state == "ground"
	go.call(far, f.at + Vector2(100, 0))
	ok("birds stay when somebody comes whom the player cannot see", calm and not m.world.shown(foe) and f.state == "ground")
	go.call(f.at + Vector2(-120, 0), GameMap.HOME[1])
	ok("and fly up when the player comes", f.state == "up" and f.birds.any(func(b): return b.h > 5))

## Closing the shop with the mouse on an item: the item hears that the mouse has left only then, and there is nothing to draw any more.
func _shop_shut() -> void:
	fresh("golem")
	m.toggle_shop()
	var tile: Panel = m.hud.shop_tiles.boot1.p
	tile.mouse_entered.emit()
	var over: bool = m.hud.shop_hover == "boot1"
	m.hud.close()
	ok("a closed shop forgets what the mouse was on", over and m.hud.shop_hover == "" and not m.hud.sheet.visible)
	tile.mouse_exited.emit()

## G calls the player's own side to the cursor.
func _calls() -> void:
	m.pick = "jacques"
	m.size = 2
	m.begin()
	var g := m.g
	g.events.clear()
	var mate: Unit = g.heroes.filter(func(h): return h != m.me and h.team == m.me.team)[0]
	m.mouse = m.me.pos + Vector2(600, 0)
	key(KEY_G)
	m._events()
	ok("G calls a friend to the cursor", g.calls[m.me.team].get("who") == [mate.id] and g.calls[m.me.team].pos.distance_to(m.mouse) < 700, g.calls[m.me.team])
	ok("and the call is seen on the map", m.world.calls.size() == 1)
	m.world.calls.clear()
	g.events.clear()
	g.call_out(g.heroes.filter(func(h): return h.team != m.me.team)[0], m.mouse)
	m._events()
	ok("a call of the other side is not", m.world.calls.is_empty())

func key(k: Key) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = true
	m._key(e)

func click(at: Vector2, button: MouseButton) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = at
		e.button_index = button
		e.pressed = down
		m._click(e)

## Kills and what a side takes show as lines in the corner, and no longer as sentences at the top.
func _kill_feed() -> void:
	fresh("jacques")
	var feed := m.hud.kills
	var foe := m.g.heroes[1]
	var names := func(i: int) -> Array: return feed.get_child(i).find_children("*", "Label", true, false).map(func(l): return l.text)
	for l in m.hud.feed_box.get_children():
		l.free()
	m.g.kill(foe, m.me)
	m._events()
	ok("a kill shows who did it and who fell", feed.get_child_count() == 1 and names.call(0) == [m.me.name, foe.name], str(names.call(0)))
	m.g.kill(m.g.structs[foe.team][1].tower1, m.me)
	m.g.kill(m.me, null)
	m._events()
	ok("so do a tower, and a death that is nobody's doing", feed.get_child_count() == 3 and names.call(1) == [m.me.name, "First tower, lane 2"] and names.call(2) == [m.me.name], str(names.call(1) + names.call(2)))
	m.g.emit("serpent", { what = "falls", pos = Serpent.place(), id = -1, team = foe.team, by = -1 })
	m.g.emit("ship", { what = "taken", pos = m.me.pos, team = m.me.team, gift = "might" })
	m.g.emit("raised", { id = m.me.id, team = m.me.team, by = m.me.id })
	m._events()
	ok("and what a side takes, but never more lines than fit", feed.get_child_count() == KillFeed.MOST and names.call(2)[0] == "The enemy" and names.call(3)[0] == "Your side", str(names.call(2) + names.call(3)))
	ok("none of it is written at the top of the screen", m.hud.feed_box.get_child_count() == 0)
	m.begin()
	ok("a new match starts with an empty list", feed.get_child_count() == 0)

## Killstreaks: everyone has a pose of their own, and the whole match hears of it.
func _killstreaks() -> void:
	var none := []
	var jumps := []
	for who: String in Data.HEROES.keys() + Data.FORMS.keys():
		var u := Unit.new()
		u.kind = "hero"
		u.sub = Data.FORMS[who].who if Data.FORMS.has(who) else who
		u.form = who if Data.FORMS.has(who) else ""
		var f := Figures.make(u)
		root.add_child(f)
		var n := f._find("streak")
		if n == "" or f.player.get_animation(n).length <= Portrait.ROUND or not Halo.FLIES.has(who):
			none.append(who)
		else:  # the end has to run into the place it goes on from
			var s: Skeleton3D = f.find_children("*", "Skeleton3D", true, false)[0]
			var at := []
			for t in [f.player.get_animation(n).length - Portrait.ROUND, f.player.get_animation(n).length]:
				f.player.play(n, 0.0)
				f.player.seek(t, true)
				at.append(range(s.get_bone_count()).map(func(b): return s.get_bone_global_pose(b).origin))
			for b in s.get_bone_count():
				if at[0][b].distance_to(at[1][b]) > 0.02:
					jumps.append("%s %s %.3f" % [who, s.get_bone_name(b), at[0][b].distance_to(at[1][b])])
		f.free()
	ok("every hero has a killstreak pose, and something that flies round them", none.is_empty(), str(none))
	var odd := []
	for who in Halo.FLIES:
		odd.append_array(Halo.FLIES[who].filter(func(k): return not Halo.DYES.has(k) and not k in Halo.LIGHTS))
	ok("and all of that can be drawn", odd.is_empty(), str(odd))
	ok("and can hold it for as long as they like without a jump", jumps.is_empty(), str(jumps.slice(0, 6)))
	fresh("jacques")
	var me := m.me
	var foe := m.g.heroes[1]
	var her := m.hud.herald
	for i in 2:
		foe.dead = false
		m.g.kill(foe, me)
	m._events()
	her._process(0.1)
	m.hud._burn(me)
	ok("two kills are no streak yet", not her.visible and m.hud.halo.want == 0 and m.hud.face.hold == 0)
	foe.dead = false
	m.g.kill(foe, me)
	m._events()
	her._process(0.1)
	m.hud._burn(me)
	ok("the third is announced, with its name and whose it is", her.visible and her.title.text == Data.STREAK.names[0] and her.who.text == me.name + ", 3 kills", her.title.text + " " + her.who.text)
	ok("they strike their pose there and in their own portrait, which burns", her.hero.hold > 0 and m.hud.face.hold > 0 and m.hud.halo.want > 0)
	foe.dead = false
	m.g.kill(foe, me)
	m._events()
	her._process(0.1)
	ok("another one changes what it says at once", her.title.text == Data.STREAK.names[1] and her.waiting.is_empty(), her.title.text)
	ok("a very long streak keeps the last name", Herald.called(40) == Data.STREAK.names[-1] and Herald.called(2) == "")
	her.slain(foe.id, 3)
	her._process(0.1)
	ok("somebody else's waits for its turn", her.now.id == me.id and her.waiting.size() == 1)
	for i in 60:
		her._process(0.1)
		if her.now.get("id", -1) == foe.id:
			break
	ok("and then it is theirs, in red", her.now.get("id", -1) == foe.id and her.halo.tint.r > her.halo.tint.b + 0.2)
	m.g.kill(me, foe)
	m._events()
	m.hud._burn(me)
	ok("the fire goes out when they fall", m.hud.halo.want == 0 and m.hud.face.hold == 0)
	m.begin()
	ok("and a new match begins without any of it", not her.visible and her.waiting.is_empty() and m.hud.halo.power == 0)

func tick(n: int) -> void:
	for i in n:
		m._try_waiting(Game.STEP)
		m.g.step()

func _init() -> void:
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 4:
		await process_frame
	m.set_process(false)
	var at := Vector2.ZERO

	fresh("jacques")
	at = m.me.pos + Vector2(500, 0)
	m.mouse = at
	m._fire("Q")
	tick(3)
	m.mouse = m.me.pos + Vector2(0, 300)
	m._fire("W")
	ok("an ability asked for during another waits", m.me.cast.key == "Q" and m.waiting.get("key") == "W")
	m.mouse = at
	tick(16)
	ok("and goes off right after it, where it was aimed", m.me.cast.get("key") == "W" and m.me.cast.to.distance_to(m.me.pos + Vector2(0, 300)) < 5 and m.waiting.is_empty(), m.me.cast)

	fresh("jacques")
	m.mouse = at
	m.me.cd.E = 0.2
	m._fire("E")
	tick(8)
	ok("pressed 0.2 s before it is ready, it still goes off", m.me.cast.get("key") == "E" or m.me.cd.E > 5)
	fresh("jacques")
	m.me.cd.E = 0.8
	m._fire("E")
	tick(40)
	ok("pressed 0.8 s too early, it does not", m.me.cd.E <= 0 and m.me.cast.is_empty())
	fresh("jacques")
	m._fire("Q")
	m._fire("E")
	m.me.stun = 2.0
	tick(70)
	ok("it is forgotten if a stun goes on too long", m.waiting.is_empty() and m.me.cd.E <= 0)
	fresh("jacques")
	m.me.mana = 46
	m._fire("Q")
	m._fire("E")
	ok("no mana, no waiting", m.waiting.is_empty())

	fresh("augustine")
	var foe := m.g.heroes[1]
	await process_frame
	m.world.frame(0.016)
	m.g.damage(m.me, foe, 300, "phys", { atk = true })
	m._events()
	ok("a hit sparks, jolts and holds both of them", m.world.impacts.sparks.size() >= 2 and m.world.impacts.knocks.has(foe.id) and m.world.figures[foe.id].held > 0 and m.world.figures[m.me.id].held > 0)
	var was := foe.pos
	m.world.frame(0.03)
	ok("the jolt is only to look at", foe.pos == was and m.world.figures[foe.id].jolt.length() > 2)
	m.hud.overlay.tick(0.05)
	ok("the health it took stays pale for a moment", m.hud.overlay.lag.has(foe.id))
	m.hud.overlay.tick(3.0)
	m.g.damage(foe, m.me, 200, "phys", { atk = true })
	m._events()
	ok("being hit shows at the edges", m.hud.overlay.sting > 0.1)

	var u := Unit.new()
	u.kind = "troop"
	u.sub = "pike"
	u.team = 1
	u.hp = 10
	u.max_hp = 440
	u.payout = 38
	u.r = 20
	m.g.add(u)
	put(u, m.me.pos + Vector2(60, 60))
	m.world.frame(0.016)
	m.g.damage(m.me, u, 50, "phys", { atk = true })
	var coin: Dictionary = m.g.events.filter(func(e): return e.k == "coin")[0]
	m._events()
	ok("your own kill pays out in coins, and the troop falls down", coin.own and m.world.impacts.purse.size() >= 2 and m.world.impacts.fallen.size() == 1)
	for i in 150:
		m.world.frame(0.016)
	var i := m.world.impacts
	ok("and all of it clears away", i.purse.is_empty() and i.fallen.is_empty() and i.sparks.is_empty() and i.knocks.is_empty())
	var seen := {}
	var same := true
	for c in m.g.camps.size():
		if m.g.camps[c].alive == 0:
			m.g._spawn_camp(c)
	for n in m.g.units.filter(func(n): return n.kind == "neutral"):
		var beast := Figures.creature(n)
		var key: String = n.sub + str(GameMap.camp_lane(n.camp))
		same = same and beast != "" and seen.get(key, beast) == beast
		seen[key] = beast
		var f := Figures.make(n)
		same = same and f.player != null and f.height == Figures.CREATURE[beast]
		f.free()
	ok("each lane's two camps hold the creatures of one myth", same and seen.size() == 8, str(seen.values()))
	fresh("jacques")
	var wrong := []
	for c in [Winds.AIR, Winds.STRAW, Growths.MINT, Growths.ROT, Risen.SOUL, Bulwark.STEEL, Flames.FIRE, Flames.GOLD, Flames.MOLTEN, Color.WHITE, Color.BLACK]:
		var theirs := Sides.of(1, c)
		if Sides.of(0, c) != c or Sides.mark(0, c) != c or theirs.r < theirs.b + 0.2:
			wrong.append(c)
	ok("every colour of an ability stays as it is for your side and turns red for the enemy", wrong.is_empty(), str(wrong))
	ok("where an ability lands is blue for your own, white for a teammate's and red for an enemy's", Sides.area(0, m.me.id) == Marks.YOURS and Sides.area(0, m.me.id + 1000) == Marks.OURS and Sides.area(1, m.g.heroes[1].id) == Marks.THEIRS)
	m.world.set_game(m.g, m.g.heroes[1])
	ok("and the other way round for whoever plays the other side", Sides.of(1, Winds.AIR) == Winds.AIR and Sides.area(1, m.g.heroes[1].id) == Marks.YOURS and Sides.area(0, m.me.id) == Marks.THEIRS)
	m.world.set_game(m.g, m.me)
	_flocks()
	_shop_shut()
	_calls()
	fresh("jacques")
	key(KEY_A)
	ok("A walks toward the cursor and attacks on the way", m.me.order == "amove")
	click(Vector2(1200, 300), MOUSE_BUTTON_LEFT)
	ok("and so does a left click right after it", m.me.order == "amove" and not m.held, m.me.order)
	click(Vector2(1200, 300), MOUSE_BUTTON_LEFT)
	ok("but the click after that only walks", m.me.order == "move", m.me.order)
	key(KEY_A)
	click(Vector2(1200, 300), MOUSE_BUTTON_RIGHT)
	ok("and a right click after A only walks", m.me.order == "move", m.me.order)
	key(KEY_A)
	m.hunting = 0
	click(Vector2(1200, 300), MOUSE_BUTTON_LEFT)
	ok("and so does a left click long after A", m.me.order == "move", m.me.order)
	var told := m.hud.feed_box.get_child_count()
	m.hud.feed("News")
	var news: Node = m.hud.feed_box.get_child(-1)
	ok("news shows", told < 3 and m.hud.feed_box.get_child_count() == told + 1)
	Engine.time_scale = 50
	for wait in 30:
		await process_frame
	Engine.time_scale = 1
	ok("and goes again by itself", not is_instance_valid(news))
	_kill_feed()
	_killstreaks()
	var midway := []
	for who in Figure.MIDWAY:  # seen for the first time in the middle of an ability
		fresh("wolfe" if who == "werewolf" else who)
		if who == "werewolf":
			m.me.know(3)
			m.g.change(m.me, who)
		if who == "augustine":
			m.me.spin = { t = 0.2, hit = [], dir = 0.0 }
		elif who == "kratt":
			m.me.sweep = { t = 0.2, hit = [], dir = 0.0 }
		else:
			m.me.dash = { v = Vector2(500, 0), t = 0.2 }
		var f := Figures.make(m.me)
		root.add_child(f)
		f.pose(m.me, m.me.pos, 0.0, 0.1, 9.0)
		f.pose(m.me, m.me.pos, 0.1, 0.1, 9.0)
		if f.clip != Figure.MIDWAY[who] or not f.player.is_playing():
			midway.append([who, f.clip])
		f.free()
	ok("whoever comes into view in the middle of an ability is shown doing it", midway.is_empty(), str(midway))
	m.size = 6
	m.begin()
	var late := []
	Figures.wearers.clear()  # from an earlier match of this test, and nobody would ask for that hero's own model again
	for h in m.g.heroes:
		h.skin = ""
		for it: Dictionary in Skins.of(h.sub):
			h.skin = it.id
		for f in [Figures.file_for(h.sub, 0), Skins.file(h.sub, h.skin), Figures.file_for("werewolf", 0) if h.sub == "wolfe" else ""]:
			Figures.scenes.erase(f)
	m.world.set_game(m.g, m.me)
	for h in m.g.heroes:
		for f in [Figures.file_for(h.sub, 0), Skins.file(h.sub, h.skin), Figures.file_for("werewolf", 0) if h.sub == "wolfe" else ""]:
			if f and not Figures.coming.has(f):
				late.append(f)
	ok("everyone's model is on its way before they come into view", late.is_empty(), str(late))
	var worn := Figures.make(m.me)
	ok("and is there when it is asked for", worn.player != null and not Figures.coming.has(Figures.file_for(m.me.sub, 0)))
	worn.free()
	for what in Sounds.TAKES:
		if m.sounds.made[what].is_empty():
			ok("there is a sound for " + what, false)
	print("\n%d failed" % failed)
	quit(failed)
