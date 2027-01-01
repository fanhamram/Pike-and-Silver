extends SceneTree
## A short fight with its sound, to judge how hits and coins feel. Godot's movie maker records it:
## xvfb-run -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --resolution 1280x720 --write-movie out.avi --fixed-fps 30 -s tests/feel_film.gd -- augustine
## Names any number of heroes, one scene each.

var m: Main

func _init() -> void:
	seed(7)
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 6:
		await process_frame
	for who in OS.get_cmdline_user_args():
		await scene(who)
	quit()

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func wait(s: float) -> void:
	for i in int(s * 30):
		await process_frame

func aim(p: Vector2) -> void:
	var at := m.world.on_screen(p)
	root.warp_mouse(at)
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	root.push_input(e)

func cast(k: String, at: Vector2) -> void:
	m.me.cd[k] = 0
	aim(at)
	m.mouse = at
	m._fire(k)

func scene(who: String) -> void:
	m.pick = who
	m.size = 1
	m.begin()
	var g := m.g
	var me := m.me
	var foe := g.heroes[1]
	foe.bot = ""
	for h in [me, foe]:
		h.level = 5
		h.know(3)
		g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
	var spot := GameMap.at(1, GameMap.lengths[1] * 0.44)
	var way := (GameMap.at(1, GameMap.lengths[1] * 0.44 + 300) - spot).normalized()
	for i in 250:
		g.step()
	g.events.clear()
	g.next_wave = 1e9
	var n := 0
	var melee := me.attack_range < 300
	for u in g.units:
		if u.kind == "troop" and u.team == 1 and n < 5:
			put(u, spot + way * (150 if melee else 420) + way.orthogonal() * (n - 2) * 62)
			u.hp = me.dmg * (1.5 if n < 3 else 2.4)
			u.max_hp = 440.0
			n += 1
		elif u.kind == "troop":
			put(u, Vector2(200, 200) if u.team == 0 else Vector2(10200, 200))
	put(me, spot)
	put(foe, GameMap.HOME[1])
	me.face = way.angle()
	me.rate = 1.4
	m.world.look_at_point = spot
	await wait(0.5)
	for i in 3:
		var tg := g.closest(me, 900, "troop")
		if tg:
			g.attack(me, tg)
			for k in 75:
				await process_frame
				if tg.dead:
					break
	me.mana = me.max_mana
	cast("Q", spot + way * (100 if melee else 420))
	await wait(1.6)
	put(foe, me.pos + way * (190 if melee else 420))
	foe.face = way.angle() + PI
	foe.hp = foe.max_hp
	g.attack(foe, me)
	g.attack(me, foe)
	await wait(2.2)
	me.mana = me.max_mana
	cast("E" if who in ["augustine", "jacques"] else "Q", foe.pos)
	await wait(1.1)
	foe.hp = minf(foe.hp, me.dmg * 1.2)
	foe.owed = 0
	g.attack(me, foe)
	await wait(2.4)
