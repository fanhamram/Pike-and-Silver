extends SceneTree
## Plays the real game with made-up clicks and keys and saves pictures:
## xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/drive.gd -- out_folder [scene names...]

var m: Main
var n := 0
var out := ""

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	var want := a.slice(1)
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	while m.hud.from_above == null:  # the pictures of the heroes are being taken, and until then nothing can be clicked
		await process_frame
	await frames(4)
	RenderingServer.render_loop_enabled = false  # only draw the frames that are saved; needs --fixed-fps 60
	for s in ["start", "lanes", "lane", "fight", "jacques", "leshy", "kratt", "condamne", "osman", "corvino", "swan", "greenman", "kalthoff", "griet", "jacinto", "silenced", "wolfe", "golem", "innates", "innates_more", "learn", "base", "enemy", "stall", "shop", "end", "account"]:
		if want.is_empty() or s in want:
			var t := Time.get_ticks_msec()
			await call(s)
			print(s, " ok ", Time.get_ticks_msec() - t, " ms")
	quit()

func frames(n: int) -> void:
	for i in n:
		await process_frame

func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(n + ".png"))
	RenderingServer.render_loop_enabled = false

func key(k: Key, shift := false) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = down
		e.shift_pressed = shift
		root.push_input(e)

func click(p: Vector2, b := MOUSE_BUTTON_LEFT, twice := false) -> void:
	aim(p)
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = b
		e.position = p
		e.global_position = p
		e.pressed = down
		e.double_click = twice and down
		root.push_input(e)

func aim(p: Vector2) -> void:
	root.warp_mouse(p)
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	root.push_input(e)

func ff(s: float) -> void:
	for i in int(s * 30):
		m.g.step()
	m.g.events.clear()

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func new_match(hero: String, n: int) -> void:
	m.pick = hero
	m.size = n
	m.begin()
	await frames(2)

func start() -> void:
	m.to_start()
	await frames(4)
	await snap("start")

## Chooses lanes on the map, in the list and with the keys, then starts from there.
func lanes() -> void:
	m.pick = "augustine"
	m.size = 6
	m.to_start()
	m.to_lanes()
	await frames(4)
	await snap("lanes")
	var s := m.hud.lanes
	click(s.map.global_position + s._on_map(GameMap.at(0, GameMap.lengths[0] * 0.5)))
	await frames(8)
	print("  clicked lane 1 on the map: ", m.lane == 0)
	click(s.rows[2].p.get_global_rect().get_center())
	await frames(2)
	print("  clicked lane 3 in the list: ", m.lane == 2)
	key(KEY_4)
	await frames(60)
	print("  pressed 4: ", m.lane == 3)
	await snap("lanes_4")
	var team := s.team
	key(KEY_ESCAPE)
	await frames(2)
	print("  Escape goes back: ", m.hud.lanes == null and not m.playing)
	m.to_lanes()
	await frames(2)
	print("  the team is still the same: ", m.hud.lanes.team == team)
	for b in [["Back", func(): return m.hud.lanes == null], ["Choose lane", func(): return m.hud.lanes != null]]:
		click(m.hud.start.find_children("*", "Button", true, false).filter(func(x): return x.text == b[0])[0].get_global_rect().get_center())
		await frames(3)
		print("  the button ", b[0], " works: ", b[1].call())
	click(m.hud.lanes.find_children("*", "Button", true, false).filter(func(x): return x.text == "Start match")[0].get_global_rect().get_center())
	await frames(30)
	print("  the match has that team, and you go to lane 4: ", m.playing and range(6).all(func(i): return m.g.heroes[i].sub == team[i]) and m.me.post == 3, " ", m.hud.goal.text)
	await snap("lanes_match")
	ff(40)
	await frames(2)
	print("  after 40 s, lanes of your team: ", m.g.heroes.slice(1, 6).map(func(h): return "%s %d" % [h.name, GameMap.nearest_lane(h.pos) + 1]))
	put(m.me, GameMap.at(3, 5000))
	await frames(3)
	print("  the gold road goes once you are out: ", m.hud.minimap.way == -1)
	m.g.winner = 0
	await frames(3)
	m.to_lanes()
	await frames(3)
	print("  Change lane after a match: ", m.hud.lanes != null and not m.playing and m.lane == 3)
	key(KEY_ENTER)
	await frames(3)
	print("  Enter starts the match: ", m.playing and m.hud.lanes == null)
	m.lane = 1

func lane() -> void:
	await new_match("augustine", 4)
	click(Vector2(1000, 300))
	await frames(5)
	print("  click to move: order=", m.me.order, " path=", m.me.path.size())
	await snap("home")
	put(m.me, GameMap.at(1, 4600))
	ff(26)
	put(m.me, GameMap.at(1, 5000))
	await frames(25)
	await snap("lane")

func fight() -> void:
	await new_match("augustine", 1)
	ff(24)
	var foe := m.g.heroes[1]
	foe.bot = ""
	put(m.me, GameMap.at(1, 5600))
	put(foe, GameMap.at(1, 5950))
	m.me.level = 6
	m.me.know(3)
	m.g.recalc(m.me)
	m.me.mana = m.me.max_mana
	m.me.hp = m.me.max_hp
	await frames(40)
	key(KEY_E)
	aim(m.world.on_screen(foe.pos))
	await frames(3)
	print("  E waits for a click: armed=", m.armed, " cast=", m.me.cast.size())
	await snap("aim")
	click(m.world.on_screen(foe.pos))
	await frames(2)
	print("  clicked: cast=", m.me.cast.get("key", "none"))
	for i in 60:
		await process_frame
		if foe.carried:
			break
	await snap("charge")
	print("  carried=", foe.carried != null)
	while m.me.dash:
		await process_frame
	m.me.cd.Q = 0
	key(KEY_Q)
	await frames(1)
	print("  Q fired straight away: cast=", m.me.cast.get("key", "none"), " armed=", m.armed)
	while not m.me.spin or m.me.spin.t > 0.2:
		await process_frame
	await snap("spin")
	while m.me.spin:
		await process_frame
	key(KEY_R)
	await frames(30)
	print("  rally=", m.me.rally)
	await snap("rally")

func jacques() -> void:
	await new_match("jacques", 2)
	ff(24)
	var foe := m.g.heroes[2]
	foe.bot = ""
	put(m.me, GameMap.at(2, 5500))
	put(foe, GameMap.at(2, 6100))
	m.me.level = 6
	m.me.know(3)
	m.g.recalc(m.me)
	m.me.mana = m.me.max_mana
	m.me.hp = m.me.max_hp
	await frames(40)
	key(KEY_Q)
	click(m.world.on_screen(foe.pos))
	await frames(2)
	await snap("windup")
	while m.me.cast:
		await process_frame
	await frames(3)
	await snap("shot")
	m.me.cd.R = 0
	key(KEY_R)
	click(m.world.on_screen(foe.pos))
	await frames(14)
	await snap("pact")
	key(KEY_W)
	key(KEY_ESCAPE)
	print("  escape cancels the aim: armed='", m.armed, "' paused=", m.paused)

func leshy() -> void:
	await new_match("leshy", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var us := m.g.heroes.slice(0, 4)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 8
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp * 0.55
	var along := (GameMap.at(1, 5700) - at).normalized()
	put(m.me, at)
	put(us[1], at + along * 300 + along.orthogonal() * 60)
	put(us[2], at + along * 120 + along.orthogonal() * 230)
	put(us[3], GameMap.HOME[0])
	put(foes[0], at + along * 560)
	put(foes[1], at + along * 640 + along.orthogonal() * 190)
	put(foes[2], at + along * 430 - along.orthogonal() * 200)
	put(foes[3], GameMap.HOME[1])
	m.me.face = along.angle()
	await frames(40)
	key(KEY_Q)
	click(m.world.on_screen(foes[0].pos))
	while m.me.cast:
		await process_frame
	await frames(8)
	await snap("leshy_rot")
	await frames(45)
	print("  poisoned=", foes[0].poisons.size(), " healed=", m.me.healed)
	key(KEY_W)
	aim(m.world.on_screen(us[1].pos))
	await frames(3)
	await snap("leshy_cloud_aim")
	click(m.world.on_screen(us[1].pos))
	await frames(100)
	await snap("leshy_cloud")
	key(KEY_E)
	click(m.world.on_screen(foes[0].pos))
	while m.me.cast:
		await process_frame
	await frames(17)
	await snap("leshy_roots")
	await frames(25)
	await snap("leshy_held")
	print("  held=", foes[0].root, " by ", foes[0].root_look)
	key(KEY_R)
	while m.me.cast:
		await process_frame
	await frames(8)
	await snap("leshy_bloom_start")
	await frames(70)
	await snap("leshy_bloom")
	print("  healed=", m.me.healed)

func kratt() -> void:
	await new_match("kratt", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 8
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	put(m.me, at)
	put(foes[0], at + along * 690)
	put(foes[1], at + along * 560 + side * 30)
	put(foes[2], at + along * 300 - side * 330)
	m.me.face = along.angle()
	await frames(40)
	key(KEY_W)
	m.g.move(m.me, at - along * 400)
	await frames(85)
	await snap("kratt_fading")
	m.world.me = foes[1]
	await frames(30)
	await snap("kratt_fading_foe")
	m.world.me = m.me
	print("  fading: ", m.me.hid, " enemy sees him=", m.g.sees(1, m.me))
	m.g.damage(foes[1], m.me, 40, "phys")
	await frames(12)
	await snap("kratt_cancelled")
	print("  cancelled: ", m.me.hid, " ", m.me.veil)
	m.me.cd.W = 0
	key(KEY_W)
	await frames(175)
	await snap("kratt_unseen")
	print("  unseen: enemy sees him=", m.g.sees(1, m.me), " left=", m.me.veil)
	m.me.veil = 99
	for near in [370, 210]:  # what he, his side and the enemy each see as he walks up to one of them
		put(foes[1], m.me.pos - along * near + side * 40)
		m.g._look()
		for who in [m.me, m.g.heroes[1], foes[1]]:
			m.world.me = who
			await frames(45)
			await snap("kratt_unseen_%d_%s" % [near, "self" if who == m.me else "ally" if who.team == 0 else "foe"])
	m.world.me = m.me
	put(foes[1], at + along * 560 + side * 30)
	m.me.veil = 5
	put(m.me, at)
	m.g.stop(m.me)
	m.me.face = along.angle()
	key(KEY_E)
	aim(m.world.on_screen(foes[0].pos))
	await frames(3)
	await snap("kratt_wind_aim")
	click(m.world.on_screen(foes[0].pos))
	while m.me.cast:
		await process_frame
	await frames(24)
	await snap("kratt_wind")
	print("  dragged=", foes[0].drag.size() > 0, " veil=", m.me.veil, " attacks faster for ", m.me.haste)
	await frames(26)
	key(KEY_Q)
	aim(m.world.on_screen(foes[1].pos))
	await frames(3)
	await snap("kratt_sweep_aim")
	click(m.world.on_screen(foes[1].pos))
	while m.me.cast:
		await process_frame
	await frames(8)
	await snap("kratt_sweep")
	await frames(40)
	for u in m.g.units:
		if u.kind == "troop":
			u.pos += along * 2600
			u.prev = u.pos
	for h in [m.me] + foes.slice(0, 3):  # clear of the brush
		put(h, h.pos - along * 520)
	m.me.face = PI * 0.6
	await frames(20)
	key(KEY_R)
	while m.me.cast:
		await process_frame
	await frames(12)
	await snap("kratt_storm_start")
	await frames(18)
	await snap("kratt_storm")
	print("  storm: distances=", foes.slice(0, 3).map(func(f): return roundi(f.pos.distance_to(m.me.pos))))
	await frames(45)
	await snap("kratt_storm_late")
	await frames(48)
	await snap("kratt_storm_end")
	await frames(20)
	await snap("kratt_storm_after")

func condamne() -> void:
	await new_match("condamne", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 8
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	var where := [at + along * 620, at + along * 480 + side * 170, at + along * 430 - side * 190]
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	var back := func():
		for i in 3:
			put(foes[i], where[i])
			m.g.stop(foes[i])
			foes[i].hp = foes[i].max_hp
			foes[i].face = along.angle() + PI
	back.call()
	await frames(40)
	for k in ["Q", "W", "E", "R"]:
		back.call()
		key(OS.find_keycode_from_string(k))
		aim(m.world.on_screen(where[0] if k != "E" else at + along * 400))
		await frames(3)
		await snap("condamne_%s_aim" % k)
		click(m.world.on_screen(where[0] if k != "E" else at + along * 400))
		await frames(2)
		while m.me.cast:
			await process_frame
		for i in [8, 10, 14, 30]:
			await frames(i)
			await snap("condamne_%s_%d" % [k, i])
		print("  ", k, ": alight=", foes.slice(0, 3).map(func(f): return not f.fire.is_empty()), " melted=", foes.slice(0, 3).map(func(f): return f.melt if f.melt_t > 0 else 0.0))
		await frames(20)

func osman() -> void:
	await new_match("osman", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	var where := [at + along * 400, at + along * 340 + side * 190, at + along * 330 - side * 210]
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	for i in 3:
		put(foes[i], where[i])
		m.g.stop(foes[i])
		foes[i].max_hp = 20000
		foes[i].hp = 20000
		foes[i].face = along.angle() + PI
	await frames(40)
	await snap("osman_stand")
	for k in ["Q", "E", "R"]:
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(where[0] if k == "Q" else at + along * 190 - side * 60)
		aim(to)
		await frames(3)
		await snap("osman_%s_aim" % k)
		click(to)
		for i in [12, 16, 20, 7, 7, 36]:
			await frames(i)
			await snap("osman_%s_%d" % [k, n])
			n += 1
		await frames(30)
	m.me.fervor = 1.0
	m.me.fray = 3.0
	m.g.attack(m.me, foes[0])
	await frames(70)
	await snap("osman_full")
	for u in m.g.units:
		if u.sub == "banner":
			print("  banner of ", u.max_hp, " health, dead standing: ", m.g.units.filter(func(o): return o.sub == "risen").size())
			m.g.kill(u, foes[0])
	await frames(16)
	await snap("osman_fallen")

## His abilities against three who stand one behind the other, then what you see yourself in an enemy Corvino's smoke and flash.
func corvino() -> void:
	await new_match("corvino", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	var theirs := Unit.new()
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
		if h in foes and h.sub == "corvino":
			theirs = h
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	for i in 3:
		put(foes[i], at + along * (330 + 210 * i) + side * 110 * (i % 2))
		m.g.stop(foes[i])
		foes[i].face = along.angle() + PI
	await frames(40)
	await snap("corvino_stand")
	for k in ["Q", "W", "E", "R"]:
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(foes[0].pos)
		aim(to)
		await frames(3)
		await snap("corvino_%s_aim" % k)
		click(to)
		for i in { Q = [20, 6, 6, 14], W = [22, 14, 40, 60], E = [12, 4, 6, 20], R = [30, 20, 6, 8, 8, 8, 20] }[k]:
			await frames(i)
			await snap("corvino_%s_%d" % [k, n])
			n += 1
		await frames(60)
		m.g.zones.assign(m.g.zones.filter(func(z): return z.look != "smoke"))
	if not theirs.sub:
		theirs = foes[0]
		theirs.sub = "corvino"
	put(theirs, at + along * 330)
	for k in ["W", "E"]:
		m.g._release(theirs, { key = k, lock = null, dir = along.angle() + PI, to = at })
		for i in [8, 24, 30, 40]:
			await frames(i)
			await snap("corvino_at_you_%s_%d" % [k, n])
			n += 1

## Her grapeshot, hook, bomb and bombardment against three enemies, a hook that catches nobody, and last each of them from an enemy.
func griet() -> void:
	await new_match("griet", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	var line_up := func(far: float):
		for i in 3:
			put(foes[i], at + along * (far + 50 * i) + side * 120 * (i - 1))
			m.g.stop(foes[i])
			foes[i].face = along.angle() + PI
	line_up.call(330)
	await frames(40)
	await snap("griet_stand")
	m.g.attack(m.me, foes[1])
	for i in [16, 4, 6, 8]:
		await frames(i)
		await snap("griet_attack_%d" % n)
		n += 1
	m.g.stop(m.me)
	for k in ["Q", "W", "E", "R"]:
		line_up.call({ Q = 250, W = 660, E = 560, R = 560 }[k])
		await frames(50)
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(foes[1].pos)
		aim(to)
		await frames(3)
		await snap("griet_%s_aim" % k)
		click(to)
		for i in { Q = [13, 4, 3, 4, 8, 20], W = [18, 6, 6, 6, 4, 6, 8, 10, 8, 6, 30], E = [22, 5, 14, 14, 14, 12, 4, 8, 20], R = [46, 6, 14, 20, 20, 20, 20, 20, 20, 60] }[k]:
			await frames(i)
			await snap("griet_%s_%02d" % [k, n])
			n += 1
	await frames(200)
	line_up.call(1500)
	m.me.cd.W = 0.0
	key(KEY_W)
	click(m.world.on_screen(at + along * 600))
	for i in [44, 12, 6, 6, 8]:
		await frames(i)
		await snap("griet_miss_%02d" % n)
		n += 1
	line_up.call(1500)
	var theirs: Unit = m.g.add_hero("griet", 1, "", 5)
	theirs.level = 9
	theirs.know(3)
	m.g.recalc(theirs)
	put(theirs, at + along * 420)
	theirs.face = along.angle() + PI
	await frames(30)
	for k in ["Q", "W", "E", "R"]:
		put(m.me, at - along * (200 if k == "W" else 0))
		await frames(40)
		m.g._release(theirs, { key = k, lock = null, dir = along.angle() + PI, to = at })
		for i in { Q = [3, 5], W = [14, 8, 14], E = [20, 30, 8], R = [60, 40, 40] }[k]:
			await frames(i)
			await snap("griet_at_you_%s_%02d" % [k, n])
			n += 1

## His turrets, burst and keg against three enemies, then everything wound too tight, then walking past and away from them while he shoots, and last the same from an enemy.
func kalthoff() -> void:
	await new_match("kalthoff", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	for i in 3:
		put(foes[i], at + along * (380 + 50 * i) + side * 120 * (i - 1))
		m.g.stop(foes[i])
		foes[i].face = along.angle() + PI
	await frames(40)
	await snap("kalthoff_stand")
	for j in 3:
		key(KEY_W)
		var to := m.world.on_screen(at + along * (150 - 60 * (j % 2)) + side * 210 * (j - 1))
		aim(to)
		await frames(3)
		if j == 0:
			await snap("kalthoff_W_aim")
		click(to)
		for i in [10, 11, 8, 10, 22] if j == 0 else [90]:
			await frames(i)
			if j == 0:
				await snap("kalthoff_W_%d" % n)
				n += 1
		m.me.cd.W = 0.0
	await frames(30)
	for k in ["Q", "E", "R"]:
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(foes[1].pos)
		if k != "R":
			aim(to)
			await frames(3)
			await snap("kalthoff_%s_aim" % k)
			click(to)
		for i in { Q = [14, 6, 6, 9], E = [9, 14, 12, 12, 4, 6, 10, 24], R = [12, 12, 8, 16] }[k]:
			await frames(i)
			await snap("kalthoff_%s_%d" % [k, n])
			n += 1
		if k == "E":
			for i in 3:
				put(foes[i], at + along * (380 + 50 * i) + side * 120 * (i - 1))
			await frames(40)
	m.g.attack(m.me, foes[1])
	await frames(30)
	await snap("kalthoff_attack")
	for to in [at + side * 400, at - side * 300, at - along * 500]:  # across, back again, and away
		if to == at - along * 500:
			put(m.me, at + along * 130)
			m.g.attack(m.me, foes[1])
			await frames(20)
		m.g.move(m.me, to)
		for i in [24, 7, 7]:
			await frames(i)
			await snap("kalthoff_walk_%d" % n)
			n += 1
	var theirs: Unit = foes[0]
	theirs.sub = "kalthoff"
	m.g.recalc(theirs)
	m.world.figures[theirs.id].queue_free()
	m.world.figures.erase(theirs.id)
	for u in m.g.turrets(m.me):
		m.g.crumble(u)
	await frames(6)
	await snap("kalthoff_fall")
	put(m.me, at)
	m.g.stop(m.me)
	m.g._set_up(theirs, at + along * 240 + side * 120, along.angle() + PI)
	m.g._release(theirs, { key = "R", lock = null, dir = along.angle() + PI, to = at })
	await frames(70)
	m.g._release(theirs, { key = "E", lock = null, dir = along.angle() + PI, to = at })
	for i in [16, 15, 6, 12]:
		await frames(i)
		await snap("kalthoff_at_you_%d" % n)
		n += 1

func swan() -> void:
	await new_match("swan", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	put(m.g.heroes[2], at - along * 190 + side * 60)
	put(m.g.heroes[3], at - along * 120 - side * 230)
	for i in 2:
		put(foes[i], at + along * (170 + 190 * i) + side * 120 * i)
		foes[i].face = along.angle() + PI
		m.g.stop(foes[i])
	await frames(40)
	await snap("swan_stand")
	for k in ["Q", "W", "R"]:
		if k == "R":
			key(KEY_W)  # takes the shield up
			await frames(8)
			await snap("swan_W_lift")
			await frames(30)
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(at + along * (150 if k != "R" else 20))
		aim(to)
		await frames(3)
		await snap("swan_%s_aim" % k)
		click(to)
		for i in [14, 6, 16, 40] if k != "R" else [26, 8, 8, 60]:
			if k == "W" and i == 40:
				m.g._release(foes[1], { key = "Q", lock = null, dir = (at - foes[1].pos).angle(), to = at })
				m.g.attack(foes[0], m.me)
			await frames(i)
			await snap("swan_%s_%d" % [k, n])
			n += 1
		if k == "Q":
			await frames(60)
	while m.g.forts and m.g.forts[0].t > 0.2:
		await process_frame
	await snap("swan_R_leave")

## The Green Man: his three abilities as you aim and use them, leaving the brush, and getting up again, himself and a friend.
func greenman() -> void:
	await new_match("greenman", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	m.me.hp = 9000
	for k in ["Q", "W", "E"]:
		for h in m.g.heroes:
			m.g.stop(h)
		put(m.me, at)
		m.me.face = along.angle()
		var far := 210 if k == "E" else 520
		for i in 2:
			put(foes[i], at + along * (far + 60 * i) + side * (-90 + 190 * i) * (0.0 if k == "W" and i == 0 else 1.0))
			foes[i].face = along.angle() + PI
		await frames(30)
		var to := m.world.on_screen(foes[0].pos)
		key(OS.find_keycode_from_string(k))
		aim(to)
		await frames(3)
		await snap("greenman_%s_aim" % k)
		click(to)
		for i in [22, 8, 14, 60] if k != "E" else [26, 5, 10, 24]:
			await frames(i)
			await snap("greenman_%s_%d" % [k, n])
			n += 1
		await frames(200 if k == "Q" else 130)
	var bush := Array(range(GameMap.brush.size())).map(GameMap.brush_middle).reduce(func(a, b): return a if at.distance_to(a) < at.distance_to(b) else b) as Vector2  # out of the brush, with the time left on his passive
	put(m.me, bush)
	for i in 4:
		put(foes[i], GameMap.HOME[1])
	await frames(30)
	m.g.move(m.me, bush.move_toward(at, 900))
	while m.me.quick <= 0:
		await process_frame
	await frames(24)
	await snap("greenman_quick")
	put(m.g.heroes[2], at + along * 260)
	put(m.me, at)
	m.g.stop(m.me)
	for h in [m.g.heroes[2], m.me]:
		m.me.cd.R = 0.0
		put(foes[0], h.pos + side * 300)
		await frames(20)
		m.g.damage(foes[0], h, 1e6, "true")
		for i in [20, 50, 50, 45, 14, 14]:
			await frames(i)
			await snap("greenman_R_%d" % n)
			n += 1

## Everything Wolfe does as a man, the change, everything he does as a werewolf, and an enemy he can smell.
func wolfe() -> void:
	await new_match("wolfe", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	for form in ["wolfe", "werewolf"]:
		for k in ["Q", "W", "E", "R"]:
			for h in m.g.heroes:
				m.g.stop(h)
			m.me.mana = m.me.max_mana
			put(m.me, at)
			m.me.face = along.angle()
			var far: float = { wolfeQ = 560, wolfeW = 300, werewolfQ = 480, werewolfE = 300 }.get(form + k, 180)
			for i in 2:
				foes[i].hp = foes[i].max_hp
				put(foes[i], at + along * (far + 50 * i) + side * (110 * i - 20))
				foes[i].face = along.angle() + PI
			await frames(36)
			var to := m.world.on_screen(foes[0].pos)
			key(OS.find_keycode_from_string(k))
			aim(to)
			if Data.of(m.me).abilities[k].range > 0:
				await frames(3)
				await snap("%s_%s_aim" % [form, k])
				click(to)
			for i in [15, 6, 12, 40] if k != "R" else [28, 12, 20, 60]:
				await frames(i)
				await snap("%s_%s_%d" % [form, k, n])
				n += 1
			await frames(60)
		assert(m.me.shape() == ("werewolf" if form == "wolfe" else "wolfe"))
	foes[0].hp = foes[0].max_hp * 0.2
	put(foes[0], at + along * 640 - side * 200)
	m.g.attack(m.me, foes[1])
	for i in [20, 8, 30]:
		await frames(i)
		await snap("wolfe_attack_%d" % n)
		n += 1

## The Golem of Prague: his leap, a hero in his fist and thrown, the boulder, the pounding, and how he grows from level 1 to 18.
func golem() -> void:
	m.pick = "golem"
	m.to_start()
	RenderingServer.render_loop_enabled = true  # the cards are photographed one after the other
	await frames(40)
	await snap("golem_choose")
	await new_match("golem", 4)
	ff(24)
	var at := GameMap.at(1, 5300)
	var foes := m.g.heroes.slice(4)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(5 if h == m.me else 3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
	var along := (GameMap.at(1, 5700) - at).normalized()
	var side := along.orthogonal()
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	for k in ["Q", "W", "E", "R"]:
		for h in m.g.heroes:
			m.g.stop(h)
		m.me.mana = m.me.max_mana
		put(m.me, at)
		m.me.face = along.angle()
		var far: float = { Q = 560, W = 170, E = 640, R = 210 }[k]
		for i in 2:
			foes[i].hp = foes[i].max_hp
			foes[i].stun = 0.0
			put(foes[i], at + along * (far + 50 * i) + side * (130 * i - 20))
			foes[i].face = along.angle() + PI
		await frames(36)
		var to := m.world.on_screen(foes[0].pos)
		key(OS.find_keycode_from_string(k))
		aim(to)
		if k != "R":
			await frames(3)
			await snap("golem_%s_aim" % k)
			click(to)
		for i in { Q = [16, 10, 10, 8, 30], W = [10, 8, 30], E = [16, 12, 6, 12, 12, 10, 40], R = [14, 10, 36, 36, 60] }[k]:
			await frames(i)
			await snap("golem_%s_%d" % [k, n])
			n += 1
		if k == "W":
			m.g.move(m.me, at - along * 300 + side * 200)
			await frames(50)
			await snap("golem_carry")
			key(KEY_W)
			to = m.world.on_screen(m.me.pos + along * 560)
			aim(to)
			await frames(3)
			await snap("golem_throw_aim")
			click(to)
			for i in [10, 10, 12, 10, 20]:
				await frames(i)
				await snap("golem_throw_%d" % n)
				n += 1
		await frames(90)
	put(foes[0], at + along * 150)
	foes[0].max_hp = 20000.0
	foes[0].hp = 20000.0
	for l in [1, 10, 18]:
		m.me.level = l
		m.g.recalc(m.me)
		m.g.stop(m.me)
		put(m.me, at)
		m.g.attack(m.me, foes[0])
		await frames(70)
		await snap("golem_level_%d" % l)

## Jacinto: what he aims and fires, his ring round someone who has just used an ability, and what it looks like to be silenced by another one.
func jacinto() -> void:
	m.pick = "jacinto"
	m.to_start()
	RenderingServer.render_loop_enabled = true  # the cards are photographed one after the other
	await frames(40)
	await snap("jacinto_choose")
	await new_match("jacinto", 2)
	ff(24)
	var at := GameMap.at(1, 5300)
	var along := (GameMap.at(1, 5700) - at).normalized()
	var foes := m.g.heroes.slice(2)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		h.max_hp = 20000
		h.hp = h.max_hp
		h.regen = 0
		put(h, GameMap.HOME[h.team])
		m.g.stop(h)
	for u in m.g.units:
		if u.kind == "troop":
			put(u, u.pos + along * 2600)
	put(m.me, at)
	m.me.face = along.angle()
	for i in 2:
		put(foes[i], at + along * (330 + 90 * i) + along.orthogonal() * (200 * i - 60))
		foes[i].face = along.angle() + PI
	await frames(40)
	m.g.attack(m.me, foes[0])
	for i in 4:
		await frames(12 if i % 2 == 0 else 74)
		await snap("jacinto_A_%d" % i)
	m.g.stop(m.me)
	foes[0].acted = m.g.t
	for k in ["Q", "W", "E", "R"]:
		await frames(50)
		key(OS.find_keycode_from_string(k))
		var to := m.world.on_screen(foes[0].pos)
		aim(to)
		await frames(3)
		await snap("jacinto_%s_aim" % k)
		click(to)
		for i in [10, 8, 4, 12, 40]:
			await frames(i)
			await snap("jacinto_%s_%d" % [k, n])
			n += 1

## What you see when someone has silenced you.
func silenced() -> void:
	await new_match("jacinto", 2)
	ff(24)
	for h in m.g.heroes:
		h.bot = ""
		h.level = 9
		h.know(3)
		m.g.recalc(h)
		h.mana = h.max_mana
		m.g.stop(h)
	var at := GameMap.at(1, 5300)
	put(m.me, at)
	put(m.g.heroes[2], at + Vector2(330, -160))
	m.me.acted = m.g.t
	await frames(20)
	key(KEY_Q)
	await frames(3)
	m.g.silence(m.g.heroes[2], m.me, 1.6)
	for i in [6, 20]:
		await frames(i)
		await snap("silenced_%d" % i)
	key(KEY_W)
	await frames(4)
	await snap("silenced_refused")

## The innate passives: how they are told to you, Jacques's count and headshots, and armor going soft under Condamne.
func innates() -> void:
	m.pick = "jacques"
	m.to_start()
	await frames(4)
	await snap("innate_choose_jacques")
	m.pick = "condamne"
	m.hud.first_screen()
	await frames(4)
	await snap("innate_choose_condamne")
	for hero in ["jacques", "condamne", "kratt"]:
		await new_match(hero, 1)
		var me := m.me
		var foe: Unit = m.g.heroes[1]
		for h in m.g.heroes:
			h.bot = ""
			m.g.stop(h)
			h.level = 7
			h.know(3)
			m.g.recalc(h)
			h.hp = h.max_hp
			h.mana = h.max_mana
		var at := GameMap.at(1, 5300)
		var along := (GameMap.at(1, 5700) - at).normalized()
		put(me, at)
		put(foe, at + along * (420 if hero != "kratt" else 220))
		me.face = along.angle()
		foe.face = me.face + PI
		await frames(10)
		aim(m.hud.innate.box.get_global_rect().get_center())
		await frames(4)
		await snap("innate_%s_tooltip" % hero)
		aim(Vector2(200, 200))
		m.g.attack(me, foe)
		if hero == "jacques":
			while me.tally < 3:
				await process_frame
			await snap("innate_count")
			while me.tally < 5:
				await process_frame
			await frames(12)
			await snap("innate_ready")
			while not m.g.projs.any(func(p): return p.look == "head"):
				await process_frame
			await frames(5)
			await snap("innate_headshot")
			await frames(12)
			await snap("innate_headshot_lands")
			m.g.stop(me)
			foe.hp = foe.max_hp
			put(foe, at + along * 980)
			m.g._release(me, { key = "E", lock = null, dir = along.angle(), to = foe.pos })
			while not Game.lined_up(me, foe):
				await process_frame
			await frames(6)
			await snap("innate_exposed")
			m.g.attack(me, foe)
			var from := me.pos
			while foe.exposed_t > 0:
				await process_frame
			print("  shot from ", roundi(me.pos.distance_to(foe.pos)), " away without a step: ", me.pos.distance_to(from) < 2, ", count ", me.tally)
		elif hero == "kratt":
			while foe.robbed < 0.085:
				await process_frame
			await frames(10)
			print("  stole ", me.loot)
			await snap("innate_stolen")
		else:
			m.g._release(me, { key = "Q", lock = null, dir = along.angle(), to = foe.pos })
			await frames(110)
			print("  softened by ", foe.shred)
			await snap("innate_softened")
			m.g._release(me, { key = "W", lock = null, dir = along.angle(), to = foe.pos })
			await frames(45)
			await snap("innate_softened_and_melted")

## Three more of them: Augustine surrounded, the mushroom Leshy's poison leaves, and Osman after a killing blow.
func innates_more() -> void:
	for hero in ["augustine", "leshy", "osman"]:
		await new_match(hero, 4)
		var me := m.me
		var at := GameMap.at(1, 5300)
		var along := (GameMap.at(1, 5700) - at).normalized()
		for h in m.g.heroes:
			h.bot = ""
			m.g.stop(h)
			h.level = 7
			h.know(3)
			m.g.recalc(h)
			h.hp = h.max_hp
			put(h, h.home)
		var foes := m.g.heroes.filter(func(h): return h.team != me.team)
		put(me, at)
		for i in 3:
			put(foes[i], at + along.rotated((i - 1) * 0.9) * 330)
			foes[i].face = along.angle() + PI
		me.face = along.angle()
		await frames(12)
		aim(m.hud.innate.box.get_global_rect().get_center())
		await frames(4)
		await snap("innate_%s_tooltip" % hero)
		aim(Vector2(200, 200))
		if hero == "augustine":
			await frames(6)
			print("  counts ", me.crowd)
			await snap("innate_surrounded")
		elif hero == "leshy":
			me.hp = me.max_hp * 0.5
			m.g._spawn_wave(1 - me.team, 1)
			var troop: Unit = m.g.units.filter(func(u): return u.kind == "troop" and u.team != me.team)[0]
			put(troop, at - along.rotated(1.2) * 300)
			for u in [troop, foes[1]]:
				m.g.poison(me, u, 1, 4, { key = "Q", paid = true })
				m.g.kill(u, me)
			await frames(40)
			await snap("innate_mushrooms")
			m.g.move(me, foes[1].pos)
			var was := me.healed
			while me.healed == was:
				await process_frame
			await frames(8)
			print("  the big one healed ", me.healed - was)
			await snap("innate_mushroom_eaten")
		else:
			me.hp = 90
			m.g.damage(foes[1], me, 160, "phys")
			m.g.attack(me, foes[1])
			await frames(50)
			print("  fights on: ", not me.dead, ", ", me.doomed.t, " left")
			await snap("innate_fights_on")
			while not me.dead:
				await process_frame
			await frames(10)
			await snap("innate_then_falls")
	# and the same three on the enemy's side, in red
	await new_match("jacques", 1)
	var g := m.g
	var at := GameMap.at(1, 5300)
	var side := (GameMap.at(1, 5700) - at).normalized().orthogonal()
	put(m.me, at)
	g.stop(g.heroes[1])
	put(g.heroes[1], GameMap.HOME[1])
	for i in 3:
		var h := g.add_hero(["augustine", "leshy", "osman"][i], 1, "", 0)
		put(h, at + side.orthogonal() * -260 + side * (i - 1) * 230)
	g.heroes[1].bot = ""
	g._spawn_wave(0, 1)
	var troop: Unit = g.units.filter(func(u): return u.kind == "troop" and u.team == 0)[0]
	put(troop, at + side * 260)
	g.poison(g.heroes[3], troop, 1, 4, { key = "Q", paid = true })
	g.kill(troop, g.heroes[3])
	g.damage(m.me, g.heroes[4], 1e4, "pure")
	await frames(30)
	await snap("innate_enemies")

## Learning abilities: the + above each, the tooltip, the keys, and the ultimate at level 6.
func learn() -> void:
	await new_match("jacques", 1)
	await frames(6)
	await snap("learn_first")
	key(KEY_Q)
	print("  not learned: armed='", m.armed, "'")
	var plus: Button = m.hud.skills.Q.plus
	click(plus.global_position + plus.size / 2)
	await frames(3)
	print("  clicked +: ranks=", m.me.ranks, " points=", m.me.points())
	key(KEY_Q)
	print("  learned: armed='", m.armed, "'")
	key(KEY_ESCAPE)
	m.g.pay(m.me, Data.RULES.levels[5])
	for k in [KEY_E, KEY_W, KEY_Q]:
		key(k, true)
	await frames(6)
	print("  Shift + E, W, Q: ranks=", m.me.ranks, " points=", m.me.points())
	aim(m.hud.skills.Q.b.global_position + Vector2(30, 20))
	await frames(4)
	await snap("learn_tooltip")
	aim(m.hud.skills.R.plus.global_position + Vector2(20, 15))
	await frames(4)
	await snap("learn_ultimate")
	key(KEY_R, true)
	await frames(3)
	print("  Shift + R: ranks=", m.me.ranks)
	await new_match("augustine", 1)
	m.me.level = 5
	m.g.learn(m.me, "W")
	m.g.learn(m.me, "W")
	await frames(3)
	aim(m.hud.skills.W.b.global_position + Vector2(30, 20))
	await frames(4)
	await snap("learn_passive")

func base() -> void:
	await new_match("augustine", 4)
	m.world.zoom = 1
	m.locked = false
	m.world.look_at_point = Vector2(1500, 9000)
	ff(9)
	m.me.pos = Vector2(5000, 5000)
	await frames(6)
	m.world.look_at_point = Vector2(1300, 9100)
	await frames(2)
	await snap("base")

func enemy() -> void:
	await new_match("jacques", 1)
	ff(9)
	m.locked = false
	for l in 4:
		for k in Data.STRUCT_ORDER:
			if l == 1 or k == "tower1":
				m.g.kill(m.g.structs[1][l][k], null)
	put(m.me, GameMap.at(1, GameMap.lengths[1] - 500))
	for i in 6:
		await process_frame
		m.world.look_at_point = GameMap.CORNER[1] + Vector2(-1250, 1100)
	await snap("enemy")
	print("  open gate 2: ", not m.g.ward_up(1, 1), ", shut gate 3: ", m.g.ward_up(1, 2))

## A click on a shop: at home it opens at once, and in the jungle when they get there.
func stall() -> void:
	await new_match("jacques", 1)
	ff(2)
	await frames(30)
	var at := func(p: Vector2): return m.world.on_screen(p, 80)
	click(at.call(GameMap.MARKET[0]))
	await frames(3)
	print("  a click on the shop at home opens it: ", m.hud.sheet_is == "shop" and m.me.pos.distance_to(GameMap.HOME[0]) < 100)
	key(KEY_ESCAPE)
	put(m.me, GameMap.MARKET[0] + Vector2(520, 40))
	await frames(90)
	click(at.call(GameMap.MARKET[0]))
	await frames(3)
	var early: bool = m.hud.sheet_is == "shop"
	var took := 0
	while m.hud.sheet_is == "" and took < 1200:
		took += 1
		await process_frame
	print("  and from outside the wall they walk in first: ", not early and m.hud.sheet_is == "shop" and GameMap.at_home(0, m.me.pos), " after ", took, " frames")
	key(KEY_ESCAPE)
	put(m.me, GameMap.SHOPS[0] + Vector2(480, 180))
	key(KEY_S)
	await frames(90)
	await snap("stall")
	click(at.call(GameMap.SHOPS[0]))
	took = 0
	while m.hud.sheet_is == "" and took < 400:
		took += 1
		await process_frame
	print("  in the jungle too: ", m.hud.sheet_is == "shop" and m.g.at_shop(m.me), " after ", took, " frames")
	key(KEY_ESCAPE)
	put(m.me, GameMap.SHOPS[0] + Vector2(480, 180))
	key(KEY_S)
	await frames(90)
	click(at.call(GameMap.SHOPS[0]))
	await frames(5)
	click(at.call(GameMap.SHOPS[0] + Vector2(760, 60)))
	await frames(150)
	print("  and another order calls it off: ", m.hud.sheet_is == "" and not m.errand)

func shop() -> void:
	await new_match("augustine", 1)
	m.me.offerings = 4000
	key(KEY_P)
	await frames(3)
	var tile := func(id): return m.hud.shop_tiles[id].p.get_global_rect().get_center()
	click(tile.call("hp1"))
	await frames(2)
	print("  one click only looks: ", m.me.items.is_empty() and m.hud.shop_pick == "hp1")
	click(tile.call("hp1"), MOUSE_BUTTON_LEFT, true)
	await frames(3)
	click(tile.call("boot1"))
	await frames(2)
	var buy: Control = m.hud.shop_pane.find_children("*", "Button", true, false).filter(func(b): return b.text.begins_with("Buy"))[0]
	click(buy.get_global_rect().get_center())
	await frames(3)
	print("  a double click and the button buy: ", m.me.items == ["hp1"] and m.me.boots == "boot1")
	m.buy("arm1")
	m.hud.shop_pick = "weaken"
	m.hud.shop()
	await frames(3)
	await snap("shop")
	m.me.offerings = 9000
	m.buy("weaken")
	m.buy("arm")
	m.hud.shop_pick = "boot9"
	m.hud.shop()
	await frames(3)
	await snap("shop_later")
	print("  bought ", m.me.items, " ", m.me.boots)
	key(KEY_ESCAPE)
	key(KEY_ESCAPE)
	await frames(3)
	await snap("pause")
	m.pause(false)

func end() -> void:
	await new_match("augustine", 4)
	for i in 17:
		m.cheat("fall")
	await frames(4)
	await snap("end")
	print("  winner=", m.g.winner, " ended=", m.ended)
	m.begin()
	await frames(3)
	print("  play again: t=", m.g.t, " ended=", m.ended)

## Presses the first button on the screen that begins with `what`.
func press(what: String) -> void:
	for b in m.hud.root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and b.text.begins_with(what):
			click(b.get_global_rect().get_center())
			await frames(4)
			return
	print("  FAIL  there is no button ", what)

## A guest plays, makes an account that keeps the match, plays again and looks at every page. Nothing of it is written to the disk.
func account() -> void:
	Accounts.leave()
	await new_match("swan", 6)
	_win()
	await frames(200)
	await snap("account_guest_end")
	await press("Make an account")
	for c in "Zizka":
		var e := InputEventKey.new()
		e.unicode = c.unicode_at(0)
		e.keycode = OS.find_keycode_from_string(c.to_upper())
		e.pressed = true
		root.push_input(e)
	await frames(2)
	await snap("account_make")
	m.to_start(true)  # the match behind the menus ended and began again
	await frames(2)
	await press("Make it")
	print("  the account is made, with the match in it: ", Accounts.title_name() == "Zizka" and Accounts.total(Accounts.now(), "played") == 1)
	var likely := [["swan", true], ["leshy", false], ["jacques", true], ["swan", true], ["kratt", false]]
	for i in 17:
		var l: Array = likely[i % 5]
		Accounts.record({ hero = l[0], won = l[1], time = 900.0 + i * 47, level = 12.0 + i % 8, kills = float(i * 7 % 13), deaths = float(i * 3 % 7), assists = float(i * 5 % 11), denies = 12.0 + i, healed = 14000.0 if l[0] == "leshy" else 0.0, landed = 40.0 + i, thrown = 90.0, earned = 12000.0, size = 6, skill = ["easy", "normal", "hard"][i % 3], lane = i % 4 })
	Accounts.create("Mathilde of Kent", "condamne")
	m.hud.profile_screen("feats")
	await frames(2)
	await snap("account_new")
	Accounts.choose(Accounts.all().filter(func(a): return a.name == "Zizka")[0].id)
	Accounts.set_title("won1")
	for t in ["Accounts", "Orders", "Heroes", "Feats", "Matches"]:
		await press(t)
		await snap("account_" + t.to_lower())
	var given := Accounts.orders().duplicate(true)
	key(KEY_ESCAPE)
	await frames(3)
	print("  Escape goes back: ", m.hud.start.find_children("*", "Profile", true, false).is_empty())
	await snap("account_start")
	print("  the orders stay as they were: ", Accounts.orders() == given)
	Accounts._change(func(a): a.orders[0] = { kind = "kill", n = 8.0, have = 3.0, hero = "", lane = -1.0 })
	await new_match("jacques", 6)
	_win()
	await frames(200)
	await snap("account_end")
	var n := Accounts.total(Accounts.now(), "played")
	await new_match("jacques", 1)
	m.cheat("gold")
	_win()
	await frames(4)
	print("  a match with testing tools does not count: ", Accounts.total(Accounts.now(), "played") == n)
	await snap("account_tested")
	Accounts.leave()
	m.to_start()

func _win() -> void:
	for h in m.g.heroes:
		h.kills = h.id % 9
		h.deaths = h.id % 4
	m.me.kills = 11
	m.me.assists = 6
	m.me.landed = 45
	m.me.thrown = 60
	m.g.t = 1100
	m.g.winner = m.me.team
