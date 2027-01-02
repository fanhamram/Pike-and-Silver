extends SceneTree
## Whether the computer players judge a fight, pick a target and share out the lanes sensibly: godot --headless -s tests/wits_test.gd

var failed := 0
var g: Game
const MID := Vector2(5200, 5200)

func ok(what: String, pass_: bool, detail = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

## The first hero of each side at the centre of the map, 300 apart, and everyone else at home.
func meet(ours: Array, theirs: Array, bot := "normal") -> void:
	var list := []
	for id in ours:
		list.append({ id = id, team = 0, bot = bot, post = 1 })
	for id in theirs:
		list.append({ id = id, team = 1, bot = bot, post = 1 })
	g = Game.new(list, 1)
	put(g.heroes[0], GameMap.at(1, GameMap.lengths[1] / 2))
	put(g.heroes[ours.size()], g.heroes[0].pos + Vector2(300, 0))
	look()

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func look() -> void:
	g.rehash()
	g._look()
	for team in 2:
		g.bots.wits.looked[team] = -1.0
		g.bots.wits.look(team)

## Has h make up its mind at once.
func decide(h: Unit) -> void:
	h.think = 0.0
	g.bots.think(h, 0.01)

func _init() -> void:
	var w: Wits
	meet(["jacques", "augustine"], ["jacques", "augustine"])
	w = g.bots.wits
	var at := g.heroes[0].pos
	var even := w.odds(0, at)
	ok("one against the same one is an even fight", absf(even - 1) < 0.15, even)
	put(g.heroes[1], at + Vector2(-100, 100))
	look()
	var two := w.odds(0, at)
	ok("two against one is a much better one", two > 1.7, two)
	ok("and a much worse one for the other side", w.odds(1, at) < 0.6, w.odds(1, at))
	g.heroes[2].hp *= 0.3
	ok("a wounded enemy makes it better still", w.odds(0, at) > two)

	meet(["jacques"], ["augustine", "jacques"])
	w = g.bots.wits
	at = g.heroes[0].pos
	put(g.heroes[2], at + Vector2(200, 300))
	look()
	ok("of two in reach it goes for the one who falls sooner", w.prey(g.heroes[0], g.heroes[1]) == g.heroes[2])
	g.heroes[1].hp = 60
	ok("but anyone almost dead comes first", w.prey(g.heroes[0], g.heroes[2]) == g.heroes[1])

	meet(["jacques", "augustine"], ["jacques"])
	w = g.bots.wits
	at = g.heroes[0].pos
	var seen := w.odds(0, at)
	put(g.heroes[2], at + Vector2(4000, -4000))
	look()
	ok("it remembers who has just slipped out of sight", absf(w.odds(0, at) - seen) < 0.5 and g.heroes[2].hidden[0], [seen, w.odds(0, at)])
	g.t += 6
	look()
	ok("but not for long, and it does not know where they went", w.odds(0, at) > 5)

	meet(["jacques", "augustine"], ["jacques"])
	w = g.bots.wits
	put(g.heroes[1], g.heroes[0].pos + Vector2(-1400, 0))
	g.heroes[0].combat = 5
	look()
	ok("it comes to the help of a friend whose fight it can turn", w.in_need(g.heroes[1]) == g.heroes[0])
	g.heroes[0].combat = 0
	ok("but not when there is no fight", w.in_need(g.heroes[1]) == null)

	var six := Game.line_up("jacques", 6)
	meet(six[0], six[1])
	w = g.bots.wits
	for h in g.heroes:
		put(h, h.home)
	g.t = 200
	look()
	w.share_out(0)
	var lanes := {}
	for id in w.lane_of[0]:
		lanes[w.lane_of[0][id]] = true
	ok("with five or six to go round, no lane stands empty", lanes.size() == GameMap.LANES, w.lane_of[0])
	w.drawn[0] = -99.0
	for l in [0, 1]:
		for k in Data.STRUCT_ORDER:
			g.structs[1][l][k].dead = true
	w.share_out(0)
	ok("nobody goes where there is nothing left to do", not w.lane_of[0].values().any(func(l): return l in [0, 1]), w.lane_of[0])
	meet(["jacques"], ["jacques"])
	g.t = 400
	put(g.heroes[1], g.heroes[1].home)
	var tower := g.next_target(0, 1)
	var h := g.heroes[0]
	g._spawn_wave(0, 1)
	g._spawn_wave(1, 1)
	var toward := (GameMap.HOME[0] - tower.pos).normalized()
	for u in g.units:
		if u.kind == "troop":
			put(u, tower.pos + toward * (480 if u.team == 0 else 560) + Vector2(u.off, 0))
	put(h, tower.pos + toward * 780)
	h.lane = 1
	h.plan_t = 99.0
	look()
	decide(h)
	ok("with its troops under a tower it shoots the tower before the troops", h.target == tower, h.target.sub if h.target else h.order)
	for u in g.units:
		if u.kind == "troop" and u.team == 0:
			u.dead = true
	look()
	decide(h)
	ok("without them it leaves the tower alone", h.target != tower, h.target.sub if h.target else h.order)

	meet(["jacques"], ["jacques"])
	put(g.heroes[1], g.heroes[1].home)
	h = g.heroes[0]
	look()
	Serpent._zone(g, "surge", h.pos + Vector2(60, 0), 300.0, 2.0, 1.0)
	for i in 12:
		decide(h)
	ok("it runs when the serpent is about to come down on it", h.order == "move" and h.goal.distance_to(h.pos + Vector2(60, 0)) > 300, h.goal)
	meet(["jacques", "augustine"], ["jacques", "augustine", "osman"])
	h = g.heroes[0]
	h.lane = 1
	h.plan_t = 99.0
	var own := g.next_target(1, 1)
	var back := (GameMap.HOME[0] - own.pos).normalized()
	put(g.heroes[1], g.heroes[1].home)
	put(h, own.pos - back * 800)
	for i in [2, 3, 4]:
		put(g.heroes[i], h.pos - back * 350 + Vector2(80 * i - 240, 0))
	h.cd = { Q = 9.0, W = 9.0, E = 9.0, R = 9.0 }
	look()
	decide(h)
	ok("outnumbered, it gets behind its own tower", h.order == "move" and h.goal.distance_to(own.pos + back * 200) < 1, h.goal)

	meet(["jacques"], ["jacques"])
	put(g.heroes[1], g.heroes[1].home)
	h = g.heroes[0]
	h.lane = 1
	h.plan_t = 99.0
	h.hp = h.max_hp * 0.45
	look()
	decide(h)
	ok("hurt and with nothing going on, it goes home to heal", h.recall > 0 or h.order == "move" and h.goal == GameMap.brush_middle(g.brush_near(h.pos, 550)), [h.recall, h.order])

	put(h, h.home)
	var all := []
	h.offerings = 1e6
	for i in 40:
		g.bots.shop(h)
		all = Data.ITEMS.keys().filter(func(k): return Data.ITEMS[k].cost == 3000 and not Data.is_boots(k) and g.owns(h, k))
		if all.size() == 2:
			break
	ok("its second great item keeps it alive", "crit" in all and "cheat" in all, all)
	meet(six[0], six[1])
	g.t = 200
	for o in g.heroes:
		put(o, o.home)
	var you := g.heroes[0]
	you.bot = ""
	tower = g.next_target(0, 1)
	var way := (GameMap.HOME[0] - tower.pos).normalized()
	for i in 6:
		put(g.heroes[i], tower.pos + way * (1500 + 500 * i))
	g.heroes[2].hp *= 0.3
	look()
	ok("a call to an enemy tower is about taking it", g.call_out(you, tower.pos + way * 200) and g.calls[0].what == "take" and g.calls[0].on == tower, g.calls[0].what)
	ok("the three nearest who are well come, and nobody else", g.calls[0].who == [g.heroes[1].id, g.heroes[3].id, g.heroes[4].id] and Calls.heard(g, g.heroes[5]).is_empty() and Calls.heard(g, g.heroes[2]).is_empty(), g.calls[0].who)
	h = g.heroes[4]
	h.plan_t = 99.0
	h.lane = 3
	decide(h)
	ok("they go there, whatever lane they were in", h.order == "move" and h.goal.distance_to(tower.pos) < 1100 and h.lane == 1, [h.order, h.goal, h.lane])
	ok("another call right away is not heard", not g.call_out(you, you.pos))
	var feed := Feed.new(g)
	var said: Dictionary = g.events.filter(func(e): return e.k == "call")[0]
	ok("the other side does not hear of it", feed._secret(said, 1) and not feed._secret(said, 0))
	g.t += Calls.LASTS + 1
	ok("after a while they go back to their own work", Calls.heard(g, h).is_empty())
	var them := g.heroes[6]
	put(them, you.pos + Vector2(500, 0))
	look()
	g.call_out(you, them.pos + Vector2(60, 0))
	ok("a call to an enemy hero is about attacking them", g.calls[0].what == "foe" and g.calls[0].on == them, g.calls[0].what)
	put(them, them.home)
	look()
	g.t += Calls.EVERY
	Net.order(g, Press.new(g, you), "call_out", [Vector2(-9e9, 5200)])
	ok("a call from another computer stays on the map", g.calls[0].what == "here" and g.calls[0].pos.x == 0, g.calls[0].pos)
	print("%d failed" % failed)
	quit(failed)
