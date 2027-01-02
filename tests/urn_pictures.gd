extends SceneTree
## Pictures of the golden urn, from its coming down to its delivery, as the player sees them:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --resolution 1600x900 -s tests/urn_pictures.gd -- out_folder [names]

var m: Main
var out := ""
var only := PackedStringArray()

func put(h: Unit, p: Vector2, face := 0.0) -> void:
	h.pos = p
	h.prev = p
	h.face = face

func run(s: float, f := Callable()) -> void:
	for i in maxi(1, roundi(s * 30)):
		if f.is_valid():
			f.call()
		m._process(Game.STEP + 0.0001)

func snap(n: String, at: Vector2, f := Callable()) -> void:
	if not only.is_empty() and not n in only:
		return
	m.peek = at
	run(0.7, f)
	RenderingServer.render_loop_enabled = true
	for i in 2:
		run(0, f)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(n + ".png"))
	RenderingServer.render_loop_enabled = false
	m.peek = Vector2.INF
	print(n)

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	only = a.slice(1)
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	RenderingServer.render_loop_enabled = false
	for i in 6:
		await process_frame
	m.pick = "jacques"
	m.size = 2
	m.begin()
	m.set_process(false)
	m.told = m.TIPS.duplicate()
	var g := m.g
	var me := m.me
	var mate: Unit = g.heroes.filter(func(h): return h.team == me.team and h != me)[0]
	var foe: Unit = g.heroes.filter(func(h): return h.team != me.team)[0]
	for h in g.heroes:
		h.think = 1e9
		h.level = 6
		g.recalc(h)
		h.hp = h.max_hp
	g.t = 420
	g.urns = 1
	g.next_urn = 0
	run(0.1)
	var z := Urn.the(g)
	var from: Vector2 = z.pos
	var to: Vector2 = GameMap.altars[z.to]
	put(me, from + Vector2(-190, 70))
	put(mate, from + Vector2(-260, -60))
	z.falls = 3.0
	await snap("1_comes", from)
	z.falls = 0.02
	run(1.0)
	await snap("2_down", from, func(): put(me, from + Vector2(-190, 70)))
	put(me, from + Vector2(-90, 50))
	z.held = 0.0
	await snap("3_taking", from, func(): z.held = minf(z.held, 0.6))
	z.held = 0.99
	run(0.2)
	await snap("4_carried", me.pos + Vector2(0, 50), func(): g.move(me, me.pos + (to - me.pos).normalized() * 400))
	put(foe, me.pos + Vector2(210, 40), PI)
	g.stop(me)
	g.damage(foe, me, 20, "phys", { atk = true })
	await snap("5_dropped", me.pos, func(): z.rests = 0.5)
	Urn.give(g, z, foe)
	put(foe, to + Vector2(-330, 120))
	put(me, to + Vector2(-420, 330))
	await snap("6_enemy", to, func(): g.move(foe, to + Vector2(0, 1000)))
	Urn.drop(g, foe)
	put(foe, foe.home)
	Urn.give(g, z, me)
	g.stop(me)
	put(me, to + Vector2(70, 60), -2.4)
	run(0.4)
	await snap("7_giving", to, func(): z.gives = minf(z.gives, 0.8))
	run(1.0)
	await snap("8_home", to)
	quit()
