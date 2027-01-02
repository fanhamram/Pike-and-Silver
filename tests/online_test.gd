extends SceneTree
## Two copies of the whole game in one, playing with each other over a real connection on this computer: godot --headless -s tests/online_test.gd
## The first hosts and the second joins, drops out, comes back, and plays to the end.
## With an address after -- the second joins there instead, for instance through something that loses packets (tests/bad_line.py).

var a: Main
var b: Main
var failed := 0

func ok(what: String, pass_: bool, detail: Variant = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func game(n: String) -> Main:
	var top := Node.new()
	top.name = n
	root.add_child(top)
	set_multiplayer(SceneMultiplayer.new(), top.get_path())  # each has a connection of its own
	var m: Main = load("res://scenes/main.tscn").instantiate()
	m.name = "Main"
	top.add_child(m)
	return m

## Lets both play until something is so, for so many seconds at most.
func until(what: Callable, most := 6.0) -> bool:
	var end := Time.get_ticks_msec() + most * 1000
	while Time.get_ticks_msec() < end:
		await process_frame
		if what.call():
			return true
	return false

func twin(u: Unit) -> Unit:
	return b.net.mirror.units.get(u.id)

func _init() -> void:
	Engine.max_fps = 60
	var args := OS.get_cmdline_user_args()
	var at: String = args[0] if args else "127.0.0.1"
	await process_frame
	a = game("A")
	b = game("B")
	await process_frame
	a.net.me.name = "Ann"
	b.net.me = { name = "Ben", token = "ben", address = "" }

	a.size = 2
	a.net.host("Ann")
	b.to_friends()
	b.net.join(at, "Ben")
	ok("joining leads to the lobby", await until(func(): return b.net.stage == "lobby"), b.net.note)
	ok("the one who joins is put on the other side", b.net.mine().get("team") == 1 and a.net.seats.size() == 2)
	a.net.choose("hero", "jacques")
	b.net.choose("hero", "augustine")
	b.net.choose("lane", 2)
	b.net.choose("size", 6)
	b.net.choose("hero", "nobody")
	b.net.choose("lane", -4)
	a.net.choose("skin", "royal")
	b.net.choose("skin", "royal")
	ok("both see what each picked", await until(func(): return a.net.seats[1].hero == "augustine" and a.net.seats[1].lane == 2 and b.net.seats[0].hero == "jacques" and b.net.seats[1].lane == 2))
	await until(func(): return false, 0.2)
	ok("only the host decides how many play, and nonsense is ignored", a.net.size == 2 and a.net.seats[1].hero == "augustine" and a.net.seats[1].lane == 2)

	ok("both see what each wears, and only what their hero has", b.net.seats[0].skin == "royal" and a.net.seats[0].skin == "royal" and a.net.seats[1].skin == "" and b.net.seats[1].skin == "")

	a.net.start()
	ok("the match begins for both", await until(func(): return b.playing and b.net.mirror != null and b.net.mirror.begun), b.net.note)
	var h: Unit = a.g.heroes[b.net.mine().index]
	ok("each plays their own hero", a.me.sub == "jacques" and a.me.team == 0 and b.me.sub == "augustine" and b.me.team == 1 and b.me.id == h.id and h.player == "Ben" and h.bot == "")
	ok("everybody is dressed alike on both computers", a.me.skin == "royal" and range(4).all(func(i): return a.g.heroes[i].skin == b.g.heroes[i].skin))
	ok("the computer fills the other places", a.g.heroes.size() == 4 and a.g.heroes.filter(func(o): return o.bot != "").size() == 2)
	ok("the side is right for whoever looks", b.world.shown(b.me) and not b.world.shown(b.g.heroes[0]))

	var from := h.pos
	b.give("move", [GameMap.at(2, GameMap.lengths[2] * 0.8)])
	ok("a click walks the hero at the host", await until(func(): return h.pos.distance_to(from) > 150))
	ok("and whoever clicked sees it", await until(func(): return b.me.pos.distance_to(h.pos) < 60 and b.me.pos.distance_to(from) > 150), b.me.pos.distance_to(h.pos))
	ok("they stay close behind the host", b.net.mirror.latest - b.g.tick <= 8, "%d ticks" % (a.g.tick - b.g.tick))
	b.learn("Q")
	ok("learning an ability", await until(func(): return h.ranks.Q == 1 and b.me.ranks.Q == 1))
	b.mouse = b.me.pos + Vector2(200, 0)
	b._fire("Q")
	ok("using it", await until(func(): return h.cd.Q > 0 and b.me.cd.Q > 0))
	ok("its cooldown runs on both", await until(func(): return false, 0.5) or absf(h.cd.Q - b.me.cd.Q) < 0.35, [h.cd.Q, b.me.cd.Q])
	a.g._teleport(h, h.home)
	h.offerings = 600
	await until(func(): return b.me.offerings > 550 and b.g.at_shop(b.me))
	var part := b.g.next_buy(b.me)
	b.buy(part)
	ok("buying", await until(func(): return a.g.owns(h, part) and b.g.owns(b.me, part)), part)

	var before := h.offerings
	for bad in [["move", [Vector2(NAN, 1)]], ["move", []], ["move", ["x"]], ["attack", [a.me.id]], ["attack", [99999]], ["learn", ["Z"]], ["buy", ["crown"]], ["use", ["Q"]], ["use", ["Q", 3]], ["kill", [1]], ["pay", [9000]]]:
		b.net.ask(bad[0], bad[1])
		await process_frame
	await until(func(): return false, 0.3)
	ok("nonsense from another computer does nothing", h.pos.is_finite() and h.target == null and h.offerings < before + 50 and not a.me.dead)
	b.cheat("gold")
	ok("no testing tools in a match with others", b.me.offerings < before + 50)
	b.pause(true)
	var t := a.g.tick
	a.pause(true)
	await until(func(): return false, 0.4)
	ok("the match goes on behind the menu", a.g.tick > t + 5 and b.g.tick > t)
	a.pause(false)
	b.pause(false)

	a.g.damage(a.me, h, 120, "phys", {})
	ok("a blow is heard of", await until(func(): return absf(b.me.hp - h.hp) < 5 and b.me.hp < b.me.max_hp))

	h.immune = 9
	a.g._teleport(h, GameMap.HOME[0] + Vector2(300, 0))
	var ray := "spring%d" % h.id
	ok("both see the spring burn someone on its terrace", await until(func(): return a.world.beams.beams.has(ray) and b.world.beams.beams.has(ray) and b.me.trespass > 0.5), [a.world.beams.beams.has(ray), b.world.beams.beams.has(ray), b.me.trespass])
	a.g._teleport(h, h.home)
	h.immune = 0
	ok("and stop when they leave", await until(func(): return not a.world.beams.beams.has(ray) and not b.world.beams.beams.has(ray) and b.me.trespass == 0), b.me.trespass)

	b.net.leave()
	b.to_start()
	ok("the computer takes over from whoever leaves", await until(func(): return h.bot != "" and a.net.seats.size() == 1))
	await until(func(): return false, 1.0)
	b.net.join(at, "Ben")
	ok("coming back gives them the same hero", await until(func(): return b.playing and b.net.mirror != null and b.net.mirror.begun and b.me.ranks.Q == 1) and b.me.id == h.id and h.bot == "" and b.g.owns(b.me, part), b.net.note)
	await until(func(): return false, 0.5)
	var wrong := []
	for u in a.g.units:
		if a.g.sees(1, u) and (twin(u) == null or not b.g.sees(1, twin(u)) or twin(u).pos.distance_to(u.pos) > 120):
			wrong.append(u.sub)
	ok("and the whole match as it stands", wrong.is_empty(), wrong)

	for l in a.g.structs[0]:
		for k in Data.STRUCT_ORDER:
			a.g.kill(l[k], h)
	ok("what falls for one falls for all", await until(func(): return b.g.structs[0].all(func(l): return l.circle.dead)))
	var played := Accounts.total(Accounts.now(), "played")
	a.g.kill(a.g.thrones[0], h)
	ok("both see how it ended", await until(func(): return a.ended and b.ended) and b.g.winner == 1)
	var kept := ["level", "kills", "deaths", "assists", "denies", "healed", "landed", "thrown", "earned"].filter(func(k): return absf(h.get(k) - b.me.get(k)) > 0.01)
	ok("with the same final score", kept.is_empty(), kept)
	a.net.to_lobby()
	var noted: Array = Accounts.now().matches
	ok("and each has it on their account once", Accounts.total(Accounts.now(), "played") == played + 2 and noted.size() >= 2 and noted.all(func(m): return m.friends and m.size == 2), noted.map(func(m): return [m.hero, m.won, m.friends, m.size]))
	ok("and meet in the lobby again", await until(func(): return b.hud.friends != null and b.net.stage == "lobby" and not b.playing and a.hud.friends != null))
	a.net.start()
	ok("another match", await until(func(): return b.playing and b.net.mirror != null and b.g.tick > 5), b.net.note)
	a.quit_match()
	ok("when the host leaves, the others are told", await until(func(): return not b.net.online() and not b.playing and b.net.note != ""), b.net.note)
	b.net.join("127.0.0.1:16299", "Ben")
	b.net.wait = 1.0
	ok("nobody there: it says so", await until(func(): return not b.net.online() and b.net.note.begins_with("Nobody")), b.net.note)
	print("\n%d failed" % failed)
	quit(failed)
