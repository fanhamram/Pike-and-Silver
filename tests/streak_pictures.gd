extends SceneTree
## Killstreaks as they look in a match: the announcement at the left edge, and the burning portrait at the bottom.
## xvfb-run -a -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --resolution 1600x900 -s tests/streak_pictures.gd -- out_folder [hero to play] [hero on the other side] [kills] [seconds to look at, 1.6 2.4]
## With `film` behind it every picture of the first announcements is kept, 30 a second. `-- out_folder everyone` films the poses of all heroes side by side instead.

var m: Main

func frames(s: float, keep := "") -> void:
	for i in roundi(s * 30):
		RenderingServer.render_loop_enabled = keep != ""
		m._process(1.0 / 30)
		for c in [m.hud.herald, m.hud.herald.halo, m.hud.herald.hero, m.hud.halo, m.hud.face]:
			c._process(1.0 / 30)
		await process_frame
		if keep:
			await RenderingServer.frame_post_draw
			n += 1
			root.get_texture().get_image().save_jpg("%s_%04d.jpg" % [keep, n], 0.93)
	RenderingServer.render_loop_enabled = false
var n := 0

func snap(path: String) -> void:
	RenderingServer.render_loop_enabled = true
	m._process(1.0 / 30)
	for p in [m.hud.herald.hero, m.hud.face]:
		p.vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	RenderingServer.render_loop_enabled = false
	print(path)

## Every hero in a frame like the one of the announcement.
func everyone(out: String) -> void:
	Figures.setup(null)
	await process_frame
	var all: Array = Data.HEROES.keys() + Data.FORMS.keys()
	var wall := ColorRect.new()
	wall.color = Color("1b2a22")
	wall.size = Vector2(1600, 900)
	root.add_child(wall)
	var moving := []
	var across := ceili(all.size() / 3.0)
	var room := 1600.0 / across
	for i in all.size():
		var u := Unit.new()
		u.kind = "hero"
		u.sub = Data.FORMS[all[i]].who if Data.FORMS.has(all[i]) else all[i]
		u.form = all[i] if Data.FORMS.has(all[i]) else ""
		var h := Halo.new()
		var back := ColorRect.new()
		back.material = ShaderMaterial.new()
		back.material.shader = preload("res://shaders/blaze.gdshader")
		var p := Portrait.new()
		p.wide = 1.06
		for c: Control in [h, back, p, h.front]:
			c.size = Vector2(room - 92, 212)
			c.position = Vector2(room * (i % across) + 46, 62 + 292 * floorf(float(i) / across))
			wall.add_child(c)
		h.of(u)
		h.want = 0.7
		h.power = 0.7
		back.material.set_shader_parameter("tint", h.tint)
		back.material.set_shader_parameter("power", 1.0)
		p.of(u)
		p.strike(99)
		p._cut()
		for c in [h, p]:
			c.set_process(false)
			moving.append(c)
	for i in 210:
		for c in moving:
			c._process(1.0 / 30)
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out.path_join("e_%04d.jpg" % i), 0.93)
	quit()

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 1 and a[1] == "everyone":
		await everyone(a[0])
		return
	var film := "film" in a
	a = PackedStringArray(Array(a).filter(func(x): return x != "film"))
	var out := a[0]
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	root.disable_3d = true  # only the heroes' faces are needed for now
	while not m.hud.is_inside_tree() or m.hud.faces.size() < Data.HEROES.size() or m.hud.from_above == null:
		await process_frame
	root.disable_3d = false
	RenderingServer.render_loop_enabled = false
	seed(3)
	m.pick = a[1] if a.size() > 1 else "jacques"
	m.size = 2
	m.begin()
	m.set_process(false)
	for c in [m.hud.herald, m.hud.herald.halo, m.hud.herald.hero, m.hud.halo, m.hud.face]:
		c.set_process(false)
	m.told = m.TIPS.duplicate()
	var g := m.g
	var me := m.me
	var foe := g.heroes.filter(func(h): return h.team != me.team)[0] as Unit
	var mate := g.heroes.filter(func(h): return h.team == me.team and h != me)[0] as Unit
	for h in g.heroes:
		h.bot = ""
	var kills := int(a[3]) if a.size() > 3 else 3
	await frames(1.0)
	if film:
		await frames(1.0, out.path_join("f"))
	me.streak = kills - 1
	g.kill(foe, me)
	if film:
		await frames(5.0, out.path_join("f"))
		me.streak = kills
		g.kill(foe, me)
		await frames(5.0, out.path_join("f"))
		foe.dead = false
		foe.streak = kills
		g.kill(mate, foe)
		await frames(5.0, out.path_join("f"))
		quit()
		return
	var t := 0.0
	for s in a.slice(4) if a.size() > 4 else PackedStringArray(["0.7", "1.8"]):
		await frames(float(s) - t)
		t = float(s)
		await snap(out.path_join("yours_%s.png" % s))
	await frames(5.0)
	foe.dead = false
	foe.streak = kills
	g.kill(mate, foe)
	await frames(1.8)
	await snap(out.path_join("theirs.png"))
	quit()
