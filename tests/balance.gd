extends SceneTree
## How strong each hero is: many matches between computer players, with the heroes dealt at random, and a table of what came of it.
## godot --headless -s tests/balance.gd -- play out.jsonl [first match] [matches] [heroes per side] [easy, normal or hard] [minutes]
## godot --headless -s tests/balance.gd -- read out.jsonl [more files]
##
## A match takes about a minute, so run several at once, each with a file and a first match of its own.
## Every match has its own deal: each side gets one support while there are enough, nobody is twice on a side, and as few as possible are on both.

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 1 and a[0] == "play":
		play(a[1], int(_arg(a, 2, "1")), int(_arg(a, 3, "1")), int(_arg(a, 4, "6")), _arg(a, 5, "normal"), float(_arg(a, 6, "45")))
	elif a.size() > 1 and a[0] == "read":
		read(a.slice(1))
	else:
		print("play or read? See the top of tests/balance.gd")
	quit()

static func _arg(a: PackedStringArray, i: int, otherwise: String) -> String:
	return a[i] if a.size() > i else otherwise

## Who is on each side in that match. Two matches in a row have the same sides the other way round, so that neither half of the map counts for a hero.
static func deal(n: int, size: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("deal %d" % (n / 2))
	var supports := _mixed(Data.HEROES.keys().filter(func(k): return Data.HEROES[k].has("support")), rng)
	var others := _mixed(Data.HEROES.keys().filter(func(k): return not Data.HEROES[k].has("support")), rng)
	var sides := [[], []]
	for s in 2:
		if supports and size > 1:
			sides[s].append(supports.pop_front())
	var pool := _mixed(others + supports, rng)
	while sides[0].size() < size or sides[1].size() < size:
		for s in [0, 1] if sides[0].size() <= sides[1].size() else [1, 0]:
			if sides[s].size() < size:
				var fits := pool.filter(func(k): return not k in sides[s])
				if fits.is_empty():
					pool = _mixed(Data.HEROES.keys().filter(func(k): return not Data.HEROES[k].has("support")), rng)
					fits = pool.filter(func(k): return not k in sides[s])
				sides[s].append(fits[0])
				pool.erase(fits[0])
	sides = [_mixed(sides[0], rng), _mixed(sides[1], rng)]  # who goes to which lane is dealt too
	if n % 2:
		sides.reverse()
	return sides

static func _mixed(list: Array, rng: RandomNumberGenerator) -> Array:
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var was: Variant = out[i]
		out[i] = out[j]
		out[j] = was
	return out

func play(path: String, first: int, count: int, size: int, skill: String, minutes: float) -> void:
	for n in range(first, first + count):
		var sides := deal(n, size)
		var list := []
		for team in 2:
			for i in size:
				list.append({ id = sides[team][i], team = team, bot = skill, post = Game.posts(team, size)[i] })
		var g := Game.new(list, n + 1)
		var who := {}
		for h in g.heroes:
			who[h.id] = { id = h.sub, team = h.team, post = h.post, hurt = 0.0, took = 0.0, razed = 0.0, held = 0.0, dead = 0.0, at10 = 0 }
		while g.winner < 0 and g.t < minutes * 60:
			g.step()
			for e in g.events:
				if e.k != "hit":
					continue
				if e.kind == "hero" and who.has(e.by):
					who[e.by].hurt += e.n
				if e.kind == "hero":
					who[e.id].took += e.n
				if e.kind == "struct" and who.has(e.by):
					who[e.by].razed += e.n
			g.events.clear()
			for h in g.heroes:
				if h.dead:
					who[h.id].dead += Game.STEP
			if g.tick == 18000:
				for h in g.heroes:
					who[h.id].at10 = int(h.earned)
		for h in g.heroes:
			who[h.id].merge({ k = h.kills, d = h.deaths, a = h.assists, earned = int(h.earned), level = h.level, healed = int(h.healed), landed = h.landed, thrown = h.thrown, denies = h.denies })
		for w in who.values():
			for k in ["hurt", "took", "razed", "dead"]:
				w[k] = int(w[k])
			w.erase("held")
		var f := FileAccess.open(path, FileAccess.READ_WRITE if FileAccess.file_exists(path) else FileAccess.WRITE)
		f.seek_end()
		f.store_line(JSON.stringify({ n = n, size = size, skill = skill, winner = g.winner, t = snappedf(g.t / 60, 0.01), heroes = who.values() }))
		f.close()
		print("match %d: side %d wins after %.1f minutes" % [n, g.winner, g.t / 60])

## One line for each hero, the strongest first. Wins are counted only where the hero was on one side alone, and the number after them is how far chance alone could move it.
func read(paths: Array) -> void:
	var of := {}
	var matches := 0
	var time := 0.0
	var first := 0
	for path in paths:
		for line in FileAccess.get_file_as_string(path).split("\n", false):
			var m: Dictionary = JSON.parse_string(line)
			matches += 1
			time += m.t
			first += int(m.winner == 0)
			for h in m.heroes:
				if not of.has(h.id):
					of[h.id] = { n = 0, alone = 0, won = 0.0 }
				var o: Dictionary = of[h.id]
				o.n += 1
				if m.heroes.filter(func(q): return q.id == h.id).size() == 1:
					o.alone += 1
					o.won += 0.5 if m.winner < 0 else float(m.winner == h.team)
				for k in ["k", "d", "a", "level"]:
					o[k] = o.get(k, 0.0) + h[k]
				for k in ["hurt", "took", "razed", "healed", "earned"]:
					o[k] = o.get(k, 0.0) + h[k] / m.t
	print("%d matches, %.1f minutes each, the first side won %d" % [matches, time / maxi(1, matches), first])
	print("%-12s %7s %9s   %5s %5s %5s   %6s %6s %6s %6s %6s   for each minute of the match" % ["hero", "matches", "won", "kills", "falls", "helps", "hurts", "takes", "razes", "heals", "earns"])
	var order := of.keys()
	order.sort_custom(func(x, y): return of[x].won / maxi(1, of[x].alone) > of[y].won / maxi(1, of[y].alone))
	for id in order:
		var o: Dictionary = of[id]
		var p: float = o.won / maxi(1, o.alone)
		print("%-12s %7d %3d%% ±%2d%%   %5.1f %5.1f %5.1f   %6d %6d %6d %6d %6d" % [id, o.alone, roundi(p * 100), roundi(196 * sqrt(p * (1 - p) / maxi(1, o.alone))), o.k / o.n, o.d / o.n, o.a / o.n, o.hurt / o.n, o.took / o.n, o.razed / o.n, o.healed / o.n, o.earned / o.n])
