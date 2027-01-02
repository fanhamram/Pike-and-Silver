extends SceneTree
## Two copies of the game go through everything the map does by itself, and each saves what its player sees at the same moments. Start both at once:
## xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --resolution 1280x720 -s tests/online_events.gd -- out_folder host
## xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --resolution 1280x720 -s tests/online_events.gd -- out_folder guest
## With the word urn behind host and guest it is only the golden urn.

const ANN := Vector2(-776, -390)   ## where she stands while her signal fire is taken over, from the fire

var m: Main
var out := ""
var who := ""
var shots := 0

func snap(n: String) -> void:
	shots += 1
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join("%02d_%s_%s.png" % [shots, n, who]))
	RenderingServer.render_loop_enabled = false
	print("%02d %s %s at %.1f: %s, %s" % [shots, n, who, m.g.t, " ".join(m.g.zones.map(func(z): return z.look)), " / ".join(m.hud.feed_box.get_children().map(func(l): return l.text))])

func until(what: Callable, most := 25.0) -> void:
	var end := Time.get_ticks_msec() + most * 1000
	while Time.get_ticks_msec() < end:
		await process_frame
		if what.call():
			return
	print(who, ": waited too long")

func wait(s: float) -> void:
	await create_timer(s).timeout

func there(look: String) -> bool:
	return m.g.zones.any(func(z): return z.look == look)

func the(look: String) -> Dictionary:
	await until(func(): return there(look))
	return m.g.zones.filter(func(z): return z.look == look)[0]

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	who = a[1]
	Engine.max_fps = 30
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	await until(func(): return m.is_inside_tree() and m.hud.from_above != null, 90.0)   # every hero has their picture taken first, which is slow without a graphics card
	for i in 4:
		await process_frame
	m.to_friends()
	RenderingServer.render_loop_enabled = false
	await call(who)
	quit()

## The two players, each on their side of a place.
func meet(at: Vector2, mine: Vector2, theirs: Vector2) -> void:
	for pair in [[m.me, mine], [m.g.heroes[m.net.seats[1].index], theirs]]:
		var h: Unit = pair[0]
		h.pos = at + pair[1]
		h.prev = h.pos
		h.order = ""
		h.stun = 0
		h.hp = h.max_hp

func raining() -> bool:
	return Weather.wet(m.g) > 0.95

## Both must name the same place, for the river carries the guest's hero along.
func say_where() -> void:
	var ben: Unit = m.g.heroes.filter(func(h): return h.player == "Ben")[0]
	print("   %s at %.1f: rain %.2f, clouds %.2f, Ben at %d, %d" % [who, m.g.t, Weather.wet(m.g), Weather.dull(m.g), ben.pos.x, ben.pos.y])

## Whether the signal fire they meet at burns for the side of the host (0) or of the guest (1).
func burning(seat: int) -> bool:
	return m.g.zones.any(func(z): return z.look == "beacon" and z.team == seat)

## The guest takes the fire over. Ann stands farther from Ben than heroes see at night, so that only the fire can show her to his side.
func taken_over() -> void:
	var before := []
	await until(func():
		if burning(1):
			return true
		before.assign(seen())
		return false)
	await wait(1.0)
	await snap("taken")
	print("   %s at %.1f: saw %s, sees %s since the fire is Ben's" % [who, m.g.t, before, seen()])

## Which of the two players their side sees.
func seen() -> Array:
	return m.g.heroes.filter(func(h): return h.player != "" and m.g.sees(m.me.team, h)).map(func(h): return h.player)

## It only changes when the next thing is due, so that everything happens within a tick and is told to the other.
func host() -> void:
	m.net.host("Ann")
	await until(func(): return m.net.seats.size() == 2 and m.net.seats[1].hero == "kratt")
	m.net.choose("hero", "condamne")
	await wait(0.5)
	m.net.start()
	var g := m.g
	g.t = 236.0  # just before night
	g.tick = roundi(g.t / Game.STEP)
	for h in g.heroes:
		h.level = 9
		h.know(3)
		g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
		if h.bot:
			h.stun = 600   # the computer players stay at home and don't interfere
	await wait(2.0)
	if OS.get_cmdline_user_args().size() > 2:
		await host_urn()
		return

	g.next_ship = 0
	var ship: Dictionary = await the("ship")
	meet(Wilds.ship_at(ship, 0), Vector2(-60, 150), Vector2(420, 120))
	ship.sail = 0.5
	await wait(1.6)
	await snap("ship")
	await wait(2.5)
	await snap("claimed")

	g.zones.erase(ship)
	meet(GameMap.rings[0], Vector2(-60, 30), Vector2(260, 60))
	await wait(2.0)
	await snap("stones")
	meet(GameMap.rings[0], Vector2(-60, 30), GameMap.mir(GameMap.rings[0]) - GameMap.rings[0] + Vector2(260, 60))
	await wait(3.6)
	await snap("crossed")

	var fire := GameMap.beacons[0]
	meet(fire, Vector2(-90, 110), Vector2(700, 300))
	await until(func(): return burning(0))
	await wait(1.0)
	await snap("signal")
	meet(fire, ANN, Vector2(90, 110))
	await taken_over()

	g.next_storm = 0   # the first lightning strikes while the clouds gather
	var bolt: Dictionary = await the("bolt")
	meet(bolt.pos, Vector2(-330, 150), Vector2(330, 150))
	await wait(1.6)
	await snap("warned")
	await wait(2.4)
	await snap("fire")
	await until(func():
		for h in [m.me, g.heroes[m.net.seats[1].index]]:   # both live to see the rain
			h.hp = h.max_hp
		return raining())
	meet(GameMap.rings[0].lerp(GameMap.mir(GameMap.rings[0]), 0.3), Vector2(-90, 0), Vector2(90, 0))
	await wait(1.5)
	await snap("rain")
	say_where()

	g.next_serpent = 0
	var stir: Dictionary = await the("stir")
	var near := [Vector2(-260, 260), Vector2(260, 260)]
	meet(stir.pos, near[0], near[1])
	await wait(1.5)
	await snap("stirs")
	stir.t = 0.1
	await until(func(): return g.serpent_up)
	var s: Unit = g.units.filter(func(u): return u.sub == "serpent")[0]
	await wait(1.3)
	await snap("rises")
	await wait(1.6)
	meet(s.pos, near[0], near[1])
	g.ignite(m.me, s, s.max_hp * 0.5, 1.0, {})
	await the("surge")
	await wait(0.9)
	await snap("wave")
	await wait(1.5)
	meet(s.pos, near[0], near[1])
	g.coil.merge({ calm = 0.0, spit = 0.0 }, true)   # its next attack is the venom
	await the("venom")
	await wait(1.5)
	await snap("venom")
	meet(s.pos, near[0], near[1])
	g.ignite(m.me, s, s.max_hp * 9, 1.0, {})
	await until(func(): return not g.serpent_up)
	await wait(1.0)
	await snap("falls")
	await host_urn()

## Ann takes the golden urn, Ben hears it and knocks it out of her hands, and she brings it home after all.
func host_urn() -> void:
	var g := m.g
	var ben: Unit = g.heroes[m.net.seats[1].index]
	g.next_urn = 0
	var z: Dictionary = await the("urn")
	z.falls = 2.0
	meet(z.pos, Vector2(-300, 100), Vector2(320, 90))
	await wait(1.2)
	await snap("urn_comes")
	await until(func(): return z.falls <= 0)
	meet(z.pos, Vector2(-90, 40), Vector2(600, 90))
	await until(func(): return m.me.urn)
	meet(z.pos, Vector2(0, 260), Vector2(1100, 260))   # out of his sight, but not of his hearing
	z.sings = 0.2
	await wait(1.0)
	await snap("urn_sings")
	meet(m.me.pos, Vector2.ZERO, Vector2(160, 30))
	g.damage(ben, m.me, 10, "phys", { atk = true })
	z.rests = 3.0
	await wait(1.0)
	await snap("urn_falls")
	ben.stun = 30
	var to: Vector2 = GameMap.altars[z.to]
	Urn.give(g, z, m.me)
	meet(to, Vector2(-90, 40), Vector2(330, 120))
	await wait(1.0)
	await snap("urn_pours")
	await until(func(): return z.done)
	await wait(0.8)
	await snap("urn_home")
	await until(func(): return m.net.seats.size() == 1)

func guest() -> void:
	await wait(1.0)
	m.net.join("127.0.0.1", "Ben")
	await until(func(): return m.net.stage == "lobby")
	m.net.choose("hero", "kratt")
	await until(func(): return m.playing)
	if OS.get_cmdline_user_args().size() > 2:
		await guest_urn()
		return
	await the("ship")
	await wait(1.7)
	await snap("ship")
	await wait(2.5)
	await snap("claimed")
	await until(func(): return not there("ship"))
	await wait(2.0)
	await snap("stones")
	await wait(3.6)
	await snap("crossed")
	await until(func(): return burning(0))
	await wait(1.0)
	await snap("signal")
	await taken_over()
	await the("bolt")
	await wait(1.6)
	await snap("warned")
	await wait(2.4)
	await snap("fire")
	await until(raining)
	await wait(1.5)
	await snap("rain")
	say_where()
	await the("stir")
	await wait(1.5)
	await snap("stirs")
	await until(func(): return m.g.serpent_up)
	await wait(1.3)
	await snap("rises")
	await the("surge")
	await wait(0.9)
	await snap("wave")
	await the("venom")
	await wait(1.5)
	await snap("venom")
	await until(func(): return not m.g.serpent_up)
	await wait(1.0)
	await snap("falls")
	await guest_urn()

func guest_urn() -> void:
	var z: Dictionary = await the("urn")
	await wait(1.2)
	await snap("urn_comes")
	await until(func(): return not m.world.altars.songs.is_empty())
	await wait(0.6)
	await snap("urn_sings")
	await until(func(): return Urn.the(m.g).host == null)
	await wait(1.0)
	await snap("urn_falls")
	await until(func(): return Urn.the(m.g).host != null)
	await wait(1.0)
	await snap("urn_pours")
	await until(func(): return Urn.the(m.g).is_empty() or Urn.the(m.g).done)
	await wait(0.8)
	await snap("urn_home")
	await wait(0.5)
