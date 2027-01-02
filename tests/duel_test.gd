extends SceneTree
## One way of playing against another, to see whether a change to the computer players makes them any better.
## godot --headless -s tests/duel_test.gd -- <other bots.gd, without its class_name line> [heroes per side] [matches] [minutes] [first seed] [skill]
## The bots of the game play one side and the other file's play the other, and they swap sides after every match. Each match prints one line of JSON.

class Both extends Bots:
	var other: Object
	var ours := 0
	func _init(game: Game, o: Object, side: int) -> void:
		super(game)
		other = o
		ours = side
	func think(h: Unit, dt: float) -> void:
		if h.team == ours:
			super(h, dt)
		else:
			other.think(h, dt)
	func shop(h: Unit) -> String:
		return super(h) if h.team == ours else other.shop(h)
	func take_up(h: Unit) -> bool:
		return super(h) if h.team == ours else other.take_up(h)

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var size := int(a[1]) if a.size() > 1 else 6
	var skill: String = a[5] if a.size() > 5 else "normal"
	for m in int(a[2]) if a.size() > 2 else 1:
		m += int(a[4]) if a.size() > 4 else 0
		var n := m / 2  # the same match twice, once from each side
		var sides := Game.line_up(Data.HEROES.keys()[n % Data.HEROES.size()], size, n / Data.HEROES.size())
		var list := []
		for team in 2:
			for i in size:
				list.append({ id = sides[team][i], team = team, bot = skill, post = Game.posts(team, size)[i] })
		var g := Game.new(list, n + 1)
		var ours := m % 2
		g.bots = Both.new(g, load(a[0]).new(g), ours)
		_play(g, ours, 60 * (float(a[3]) if a.size() > 3 else 30.0), m)
	quit()

func _play(g: Game, ours: int, limit: float, m: int) -> void:
	var at := {}          # what each side had earned after so many minutes
	var fell := [0, 0]
	var by_tower := [0, 0]
	var camps := [0, 0]
	var still := [0.0, 0.0]
	var home := [0.0, 0.0]
	while g.winner < 0 and g.t < limit:
		g.step()
		if g.tick % roundi(0.5 / Game.STEP) == 0:
			for h in g.heroes:
				if h.dead:
					continue
				if GameMap.in_base(h.pos) == h.team:
					home[h.team] += 0.5
				elif h.vel.length() < 20 and h.combat <= 0 and h.target == null:
					still[h.team] += 0.5
		for e in g.events:
			match e.k:
				"fall":
					fell[e.team] += 1
				"die":
					if e.kind == "neutral":
						for h in g.heroes:
							if h.id == e.by:
								camps[h.team] += 1
					elif e.kind == "hero":
						for u in g.units:
							if u.id == e.by and u.kind == "struct":
								by_tower[e.team] += 1
		g.events.clear()
		var min := int(g.t / 60)
		if min % 5 == 0 and not at.has(min):
			at[min] = [_sum(g, 0), _sum(g, 1)]
	var out := { m = m, ours = ours, won = g.winner == ours, lost = g.winner == 1 - ours, min = snappedf(g.t / 60, 0.1) }
	for k in { fell = fell, by_tower = by_tower, creatures = camps, still = still, home = home }:
		var v: Array = { fell = fell, by_tower = by_tower, creatures = camps, still = still, home = home }[k]
		out[k] = [v[ours], v[1 - ours]]
	out.at = {}
	for k in at:
		out.at[k] = [at[k][ours], at[k][1 - ours]]
	out.kills = [0, 0]
	out.heroes = []
	for h in g.heroes:
		out.kills[0 if h.team == ours else 1] += h.kills
		out.heroes.append([h.sub, int(h.team == ours), h.level, h.kills, h.deaths, h.assists, int(h.earned), h.denies, h.landed, h.thrown])
	print("DUEL ", JSON.stringify(out))

func _sum(g: Game, team: int) -> int:
	var n := 0.0
	for h in g.heroes:
		if h.team == team:
			n += h.earned
	return int(n)
