extends SceneTree
## Plays a whole match in the real game, drawing code, sounds, screens and all, and looks for anything that breaks. The computer plays your hero, and now and then somebody hits keys and buttons at random.
## godot --headless --fixed-fps 30 -s tests/soak_test.gd -- [hero] [minutes] [seed] [heroes per side]
## A match of 20 minutes takes about three. Every script error is printed at the end with how often it came.

class Ear extends Logger:
	var heard := {}
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _notify: bool, type: int, traces: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_WARNING:
			return
		var where := "%s:%d in %s" % [file, line, function]
		for s in traces:
			if s.get_frame_count() > 0:
				where = "%s:%d in %s" % [s.get_frame_file(0), s.get_frame_line(0), s.get_frame_function(0)]
		var what := "%s  (%s)" % [rationale if rationale else code, where]
		heard[what] = heard.get(what, 0) + 1

var m: Main
var ear := Ear.new()
var rng := RandomNumberGenerator.new()
var odd := {}
var slowest := 0.0

func _init() -> void:
	OS.add_logger(ear)
	var a := OS.get_cmdline_user_args()
	var hero: String = a[0] if a.size() > 0 else "jacques"
	var minutes := float(a[1]) if a.size() > 1 else 45.0
	rng.seed = int(a[2]) if a.size() > 2 else 1
	seed(rng.seed)
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 60:  # without a window there are no portraits to wait for
		await process_frame
	m.pick = hero
	m.size = int(a[3]) if a.size() > 3 else 6
	m.lane = rng.randi() % 4
	m.begin()
	await process_frame
	var began := Time.get_ticks_msec()
	var next := 0.0
	while m.playing and not m.ended and m.g.t < minutes * 60:
		_play()
		if rng.randf() < 0.02:
			_monkey()
		if m.paused and rng.randf() < 0.2:
			m.pause(false)
		await process_frame
		if not m.playing or m.g == null:
			break
		_check()
		if m.g.t >= next:
			next += 120
			print("  %2d min: %4d units, %5d nodes, %6d objects, %3d MB, %d ms of work in a frame" % [m.g.t / 60, m.g.units.size(), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576, roundi(Performance.get_monitor(Performance.TIME_PROCESS) * 1000)])
	print("%s: %.1f minutes of play in %d s, side %d won, level %d, %d kills, %d falls" % [hero, m.g.t / 60, (Time.get_ticks_msec() - began) / 1000, m.g.winner, m.me.level if m.me else 0, m.me.kills if m.me else 0, m.me.deaths if m.me else 0])
	for i in 120:
		await process_frame
	m.to_start()
	for i in 200:
		await process_frame
	for k in odd:
		print("ODD   ", k, "  x", odd[k])
	for k in ear.heard:
		print("ERROR ", k, "  x", ear.heard[k])
	print("all fine" if odd.is_empty() and ear.heard.is_empty() else "%d kinds of trouble" % (odd.size() + ear.heard.size()))
	OS.remove_logger(ear)
	quit(0 if odd.is_empty() and ear.heard.is_empty() else 1)

## The computer thinks for your hero, as if its orders came from the mouse.
func _play() -> void:
	var me := m.me
	if me == null or m.still() or m.g.winner >= 0:
		return
	if me.dead or m.g.at_shop(me):
		me.bot = "normal"
		m.g.bots.shop(me)
		me.bot = ""
	if me.dead or me.carried or me.stun > 0 or me.dash or me.brace or me.cast or me.recall > 0 and me.combat <= 0:
		return
	me.bot = "normal"
	m.g.bots.think(me, 1.0 / 30)
	me.bot = ""

func _monkey() -> void:
	var at := Vector2(rng.randf() * 1600, rng.randf() * 900)
	match rng.randi() % 14:
		0, 1, 2: _key([KEY_Q, KEY_W, KEY_E, KEY_R].pick_random())
		3: _key([KEY_Q, KEY_W, KEY_E, KEY_R].pick_random(), true)
		4, 5: _click(at, MOUSE_BUTTON_LEFT)
		6: _click(at, MOUSE_BUTTON_RIGHT)
		7: _key(KEY_P)
		8: _key([KEY_Y, KEY_S, KEY_A, KEY_G, KEY_M, KEY_SPACE, KEY_LEFT, KEY_DOWN].pick_random())
		9: _key(KEY_ESCAPE)
		10: _click(at, [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN].pick_random())
		11: _move(at)
		12:  # a button that is on the screen, but none that leaves the match
			var b := m.hud.play.find_children("*", "Button", true, false).filter(func(x): return x.is_visible_in_tree() and not x.disabled and not "eave" in x.text and not "ew match" in x.text and not "hange" in x.text and x.text != "")
			if b:
				_click(b.pick_random().get_global_rect().get_center(), MOUSE_BUTTON_LEFT)
		13:
			if m.hud.sheet_is == "shop":
				m.buy(Data.ITEMS.keys().pick_random())

func _move(p: Vector2) -> void:
	root.warp_mouse(p)
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	root.push_input(e)

func _click(p: Vector2, b: MouseButton) -> void:
	_move(p)
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = b
		e.position = p
		e.global_position = p
		e.pressed = down
		root.push_input(e)

func _key(k: Key, shift := false) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = down
		e.shift_pressed = shift
		root.push_input(e)

func _say(s: String) -> void:
	odd[s] = odd.get(s, 0) + 1

## What can never be right, whatever happens in a match.
func _check() -> void:
	var g := m.g
	for u in g.units:
		if not u.pos.is_finite() or not is_finite(u.hp):
			_say("%s has no real place or health" % u.sub)
		elif not u.dead and (u.hp <= 0 or u.hp > u.max_hp + 1):
			_say("%s lives with %d of %d health" % [u.sub, u.hp, u.max_hp])
		elif not u.dead and u.kind != "struct" and GameMap.is_outside(u.pos) and u.pos != GameMap.HOME[u.team % 2]:
			_say("%s is outside the map" % u.sub)
	for h in g.heroes:
		if h.mana < 0 or h.mana > h.max_mana + 1:
			_say("%s has %d of %d mana" % [h.sub, h.mana, h.max_mana])
		if h.offerings < -0.01:
			_say("%s owes offerings" % h.sub)
		if h.points() < 0:
			_say("%s has learned more than they may" % h.sub)
		if h.items.size() > g.slots_of(h):
			_say("%s carries more than they have room for" % h.sub)
		if h.dead and (h.cast or h.whirl or h.brace or h.vine or h.form):
			_say("%s is dead and still busy" % h.sub)
