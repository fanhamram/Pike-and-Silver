extends SceneTree
## Plays a whole match as the game does, drawing, sounds and all, and fails if any script stumbles on the way. The computer plays your hero too.
## godot --headless -s tests/match_test.gd -- [players on a side] [minutes at most] [hero]

var stumbles := Stumbles.new()

class Stumbles extends Logger:
	var seen := {}   ## where it happened: how often

	func _log_error(_function: String, _file: String, _line: int, code: String, why: String, _editor: bool, type: int, traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_SCRIPT:
			return
		var at := why if why else code
		for t in traces:
			if t.get_frame_count():
				at += "  (%s:%d)" % [t.get_frame_file(0), t.get_frame_line(0)]
				break
		seen[at] = seen.get(at, 0) + 1

func _init() -> void:
	var words := OS.get_cmdline_user_args()
	OS.add_logger(stumbles)
	Accounts.folder = "user://match_test"
	var m: Main = load("res://scenes/main.tscn").instantiate()
	root.add_child.call_deferred(m)
	for i in 4:
		await process_frame
	m.set_process(false)
	m.size = int(words[0]) if words else 4
	m.skill = "hard"
	m.pick = words[2] if words.size() > 2 else Data.HEROES.keys().pick_random()
	m.begin()
	m.me.bot = "hard"
	var most := 60 * (float(words[1]) if words.size() > 1 else 45.0)
	var fallen := 0
	while m.g.winner < 0 and m.g.t < most:
		m._process(0.1)
		if m.g.tick % 900 == 0:
			await process_frame   # so that what was freed goes
	for i in 60:   # the throne falls, and the result shows
		m._process(0.1)
	fallen = m.g.units.filter(func(u): return u.kind == "struct" and u.dead).size()
	for at in stumbles.seen:
		print("FAIL  %d times: %s" % [stumbles.seen[at], at])
	print("%s  %s, %d against %d, %d:%02d, won by %d, %d towers and shrines down" % ["FAIL" if stumbles.seen else "ok  ", m.me.sub, m.size, m.size, int(m.g.t) / 60, int(m.g.t) % 60, m.g.winner, fallen])
	print(stumbles.seen.size(), " failed")
	quit(stumbles.seen.size())
