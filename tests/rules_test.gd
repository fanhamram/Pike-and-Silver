extends SceneTree
## Checks each rule of the match: godot --headless -s tests/rules_test.gd

var failed := 0
var g: Game
var j: Unit
var a: Unit
const MID := Vector2(5200, 5200)

func ok(what: String, pass_: bool, detail = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func fresh(level := 1) -> void:
	g = Game.new([{ id = "jacques", team = 0 }, { id = "augustine", team = 1 }], 1)
	j = g.heroes[0]
	a = g.heroes[1]
	var c := GameMap.at(1, GameMap.lengths[1] / 2)
	put(j, c)
	put(a, c + Vector2(300, -10))
	for h in [j, a]:
		h.level = level
		h.know(3)
		g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
	g.step()

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func run(s: float, f := Callable()) -> void:
	for i in roundi(s * 30):
		g.step()
		if f.is_valid():
			f.call()

func _init() -> void:
	fresh()
	var c := [0, 0]
	var x := a.pos.x
	put(j, a.pos + Vector2(-250, 0))
	var from := j.pos
	g.use(a, "E", j.pos)
	run(0.9, func():
		if j.carried:
			c[0] += 1
			c[1] += 1 if j.stun > 0 else 0)
	ok("charge carries and stuns while carried", c[0] > 5 and c[0] == c[1], c)
	ok("charge moved the victim, then let go", j.pos.distance_to(from) > 200 and j.carried == null and j.stun <= 0)

	_reaches()
	_turning()
	fresh()
	var h0 := a.hp
	g.damage(j, a, 200, "pure")
	var h1 := a.hp
	a.regen = 0
	run(4.2)
	ok("40% of Augustine's damage is delayed over 4 s", absf((h1 - a.hp) / (h0 - a.hp) - 0.4) < 0.03, [h0 - h1, h1 - a.hp])

	fresh()
	g.use(j, "E", a.pos)
	run(0.6)
	ok("wounding shot slows", a.slow_t > 0 and a.slow == 0.45)
	put(a, GameMap.at(1, 9000))
	run(1)
	ok("and reveals out of sight", g.sees(0, a) and a.hidden[0])
	run(4)
	ok("for 5 seconds only", not g.sees(0, a))

	fresh()
	g.use(j, "W", a.pos)
	run(1.3)
	ok("trap holds a hero", a.root > 0 and g.zones.is_empty())

	fresh()
	g.start_recall(j)
	run(2)
	g.damage(a, j, 10, "phys")
	ok("a hit breaks recall and stuns", j.recall == 0 and j.stun == 1.0)
	fresh()
	put(a, GameMap.HOME[1])
	g.start_recall(j)
	run(10.1)
	ok("recall takes 10 s", j.pos.distance_to(GameMap.HOME[0]) < 100)

	fresh()
	var s: Array = g.structs[1]
	g.damage(j, s[1].tower2, 500, "phys")
	g.damage(j, g.thrones[1], 500, "phys")
	ok("structures fall in order", s[1].tower2.hp == s[1].tower2.max_hp and g.thrones[1].hp == g.thrones[1].max_hp)
	ok("four slots to start", g.slots_of(j) == 4)
	g.kill(s[1].tower1, j)
	g.kill(s[1].tower2, j)
	ok("second tower unlocks a slot", g.slots_of(j) == 5)
	var inside := GameMap.at(1, GameMap.lengths[1])
	ok("gate shut to enemies while the guardian stands", g.find_path(j, inside)[-1].distance_to(inside) > 300 and g.blocked(_gate(1, 1), 0) and not g.blocked(_gate(1, 1), 1))
	g.kill(s[1].guardian, j)
	ok("its fall opens that gate only", not g.blocked(_gate(1, 1), 0) and g.blocked(_gate(1, 2), 0) and g.find_path(j, inside)[-1].distance_to(inside) < 100, [g.blocked(_gate(1, 1), 0), g.blocked(_gate(1, 2), 0), g.find_path(j, inside)])
	g.kill(s[1].circle, j)
	run(9)
	var n := [0, 0, 0, 0]
	for u in g.units:
		if u.kind == "troop" and u.team == 1:
			n[u.lane] += 1
	ok("no troops from a dead circle, the other lanes still march", n == [5, 0, 5, 5], n)
	ok("throne waits for all four circles", not g.vulnerable(g.thrones[1]))
	for l in [0, 2, 3]:
		for k in Data.STRUCT_ORDER:
			g.kill(s[l][k], j)
	ok("then it can be hit", g.vulnerable(g.thrones[1]) and g.slots_of(j) == 8)
	g.kill(g.thrones[1], j)
	ok("and its fall wins the match", g.winner == 0)

	fresh()
	put(j, GameMap.HOME[0])
	j.offerings = 9000
	var m := j.max_mana
	for i in ["mana", "ap1", "cd1"]:
		g.buy(j, i)
	ok("mana grows with magic spending", j.max_mana == roundf((m + 200) * 1.36) or j.max_mana > m + 200, [m, j.max_mana, j.mana_regen])
	var o := j.offerings
	ok("sell back for 60%", g.why_not(j, "ap1") == "Owned" and g.sell(j, "ap1") and j.offerings == o + 300)

	fresh(6)
	var b := g.add_hero("augustine", 1, "", 0)
	put(b, j.pos + Vector2(150, 0))
	g.step()
	var bh := b.hp
	var ah := a.hp
	ok("pact shot locks on", g.use(j, "R", a.pos))
	run(1.6)
	ok("another hero in the path takes it", b.hp < bh and a.hp == ah)
	j.cd.R = 0
	j.mana = j.max_mana
	put(b, GameMap.HOME[1])
	run(0.2)
	g.use(j, "R", a.pos)
	run(0.8)
	put(a, a.pos + Vector2(0, 400))
	ah = a.hp
	run(1)
	ok("and it follows its target", a.hp < ah - 50)

	fresh(6)
	b = g.add_hero("jacques", 1, "", 0)
	put(b, a.pos + Vector2(600, 0))
	g.use(a, "R", a.pos)
	run(0.5)
	ok("rallying cry: 50% faster for allies in the area", g.speed(a) == a.ms * 1.5 and g.speed(b) == b.ms * 1.5 and g.speed(j) == j.ms)
	run(8.1)
	ok("for 8 seconds", g.speed(a) == a.ms)
	put(j, a.pos + Vector2(-200, 0))
	j.hp = j.max_hp
	a.mana = a.max_mana
	g.use(a, "Q", a.pos)
	run(0.7)
	ok("spin hits around him", j.hp < j.max_hp)

	_leshy()
	_bounty()

	var bad := []
	fresh()
	for team in 2:
		for p in GameMap.camps + Array(GameMap.SHOPS):
			var w := g.nav[team].get_id_path(g.cell_of(g.free_near(GameMap.HOME[team], team)), g.cell_of(p + Vector2(0, 120)))
			if w.is_empty():
				bad.append(p)
	ok("every camp and shop can be reached from both bases", bad.is_empty(), bad)
	var fair := true
	for p in GameMap.lanes[1]:
		if GameMap.at(2, GameMap.along(2, GameMap.mir(p))).distance_to(GameMap.mir(p)) > 80:
			fair = false
	ok("the map is the same from both sides", fair and GameMap.trees.size() % 2 == 0, "%d trees, lanes %s" % [GameMap.trees.size(), GameMap.lengths])
	_learning()
	_brush()
	_kratt()
	_condamne()
	_osman()
	_corvino()
	_kalthoff()
	_wolfe()
	_werewolf()
	_golem()
	_swan()
	_green_man()
	_jacinto()
	_ruthven()
	_innates()
	_items()
	print("%d failed" % failed)
	quit(1 if failed else 0)

## What the markers on the ground promise: a shot and a charge reach exactly their range, and no wider than they are drawn.
func _reaches() -> void:
	for far in [-4.0, 4.0]:
		fresh()
		var long: float = Game.MUZZLE + Data.HEROES.jacques.abilities.Q.range + Data.HEROES.jacques.abilities.Q.w / 2 + a.r + far
		put(a, j.pos + Vector2.from_angle(-PI / 4) * long)
		var hp := a.hp
		g._release(j, { key = "Q", lock = null, dir = -PI / 4, to = a.pos })
		run(1.2, func(): put(a, j.pos + Vector2.from_angle(-PI / 4) * long))
		ok("Long Shot %s someone %d %s the end of its marker" % (["hits", 4, "inside"] if far < 0 else ["misses", 4, "past"]), (a.hp < hp - 5) == (far < 0), hp - a.hp)
		fresh()
		var side: float = Data.CHARGE_WIDE + j.r + far
		put(j, a.pos + Vector2(-300, side))
		hp = j.hp
		g._release(a, { key = "E", lock = null, dir = PI, to = j.pos })
		run(0.5)
		ok("the charge %s someone %d %s the side of its marker" % (["hits", 4, "inside"] if far < 0 else ["misses", 4, "past"]), (j.hp < hp - 5) == (far < 0), hp - j.hp)

func _gate(team: int, l: int) -> Vector2:
	return GameMap.CORNER[team] + Vector2.from_angle(GameMap.gates[team][l]) * GameMap.BASE_R

## Points, ranks and what they change.
func _learning() -> void:
	g = Game.new([{ id = "jacques", team = 0 }, { id = "augustine", team = 1 }], 1)
	j = g.heroes[0]
	a = g.heroes[1]
	ok("a match starts with one point and nothing learned", j.points() == 1 and j.ranks.values().all(func(n): return n == 0))
	put(j, GameMap.at(1, GameMap.lengths[1] / 2))
	put(a, j.pos + Vector2(400, 0))
	g.step()
	ok("an ability cannot be used before it is learned", not g.ready(j, "Q") and not g.use(j, "Q", a.pos))
	var was := a.hp
	g.damage(j, a, 100, "pure")
	ok("nor does a passive work", a.owed == 0 and a.hp < was)
	ok("the ultimate waits for level 6", not g.learn(j, "R"))
	ok("a point teaches one ability", g.learn(j, "Q") and j.ranks.Q == 1 and j.points() == 0 and not g.learn(j, "W") and g.use(j, "Q", a.pos))
	ok("a passive is learned like the rest", g.learn(a, "W"))
	g.damage(j, a, 100, "pure")
	ok("and then it works", a.owed > 0)
	g.pay(j, Data.RULES.levels[1])
	ok("a level gives a point", j.level == 2 and j.points() == 1)
	ok("no ability passes half your level", not g.can_learn(j, "Q") and g.can_learn(j, "W"))
	g.pay(j, Data.RULES.levels[2] - Data.RULES.levels[1])
	ok("points can be saved up", j.level == 3 and j.points() == 2 and g.learn(j, "Q") and j.ranks.Q == 2)
	j.dead = true
	ok("and spent while dead", g.learn(j, "E"))
	j.dead = false
	var at := []
	for n in range(4, Data.RULES.levels.size() + 1):
		g.pay(j, Data.RULES.levels[n - 1] - j.earned)
		if g.learn(j, "R"):
			at.append(n)
	ok("the ultimate can be raised at 6, 9, 12, 15 and 18", at == [6, 9, 12, 15, 18], at)
	for k in ["Q", "W", "E"]:
		while g.learn(j, k):
			pass
	ok("at level 20 everything is as good as it gets", j.level == 20 and j.points() == 0 and j.ranks == { Q = 5, W = 5, E = 5, R = 5 }, j.ranks)
	g.pay(j, 9000)
	ok("and that is the last level", j.level == 20)

	for what in [["Q", "dmg"], ["E", "slow"], ["R", "dmg"]]:
		var got := []
		for n in range(1, Data.most_rank(what[0]) + 1):
			j.ranks[what[0]] = n
			got.append(g.num(j, what[0], what[1]))
		ok("each rank of %s is better than the last" % what[0], range(1, got.size()).all(func(i): return got[i] > got[i - 1]), got)
	j.ranks.Q = 1
	j.cd.Q = 0
	j.cast = {}
	j.mana = j.max_mana
	g.use(j, "Q", a.pos)
	var slow_cd: float = j.cd_max.Q
	j.ranks.Q = 5
	j.cd.Q = 0
	j.cast = {}
	g.use(j, "Q", a.pos)
	ok("and it comes back sooner", slow_cd == 9.0 and j.cd_max.Q == 7.0, [slow_cd, j.cd_max.Q])

	var odd := []
	for id in Data.HEROES.keys() + Data.FORMS.keys():
		var all: Dictionary = Data.FORMS.get(id, Data.HEROES.get(id)).abilities
		if Data.HEROES.has(id) and Data.LEARN.get(id, []).size() != 3:
			odd.append(id + " has no order to learn in")
		for k in all:
			var A: Dictionary = all[k]
			if not AbilityIcon.of(id, k):
				odd.append("%s %s icon" % [id, k])
			if id + k == "werewolfR":
				continue  # turning back is the same at every rank
			for what in A:
				if A[what] is Array and (A[what].size() != Data.most_rank(k) or what in ["range", "cast"] or what == "w" and not id + k in ["osmanQ", "greenmanQ", "greenmanR", "werewolfE"] or not what in Data.RANKED):
					odd.append("%s %s %s" % [id, k, what])
			if Data.growing(A).is_empty() or "{" in Data.ability_text(A) or "{" in Data.ability_text(A, 1):
				odd.append("%s %s text" % [id, k])
	ok("every ability of every hero grows, and can say how", odd.is_empty(), odd)

	odd = []
	for id in Data.HEROES:  # the computer never leaves a point lying about
		g = Game.new([{ id = id, team = 0, bot = "normal" }, { id = "jacques", team = 1 }], 1)
		var h := g.heroes[0]
		for n in range(1, Data.RULES.levels.size() + 1):
			g.pay(h, Data.RULES.levels[n - 1] - h.earned)
			for i in 3:
				g.step()
			if n == 3 and h.ranks.values().max() > 1 or h.points() > 0:
				odd.append([id, n, h.ranks])
	ok("the computer spends every point as it comes", odd.is_empty(), odd)

## Swan at level 9 with everything at its best, Augustine `far` to the right of him, and Jacques out of the way.
func _with_swan(far := 150.0) -> Unit:
	fresh(6)
	var s := g.add_hero("swan", 0, "", 0)
	s.level = 9
	s.know(5)
	g.recalc(s)
	s.hp = s.max_hp
	s.mana = s.max_mana
	put(s, GameMap.at(1, GameMap.lengths[1] / 2))
	s.face = 0
	put(j, GameMap.HOME[0])
	put(a, s.pos + Vector2(far, 0))
	a.face = PI
	g.stop(a)
	for h in [s, a, j]:
		h.regen = 0
	run(0.1)
	return s

func _swan() -> void:
	var A: Dictionary = Data.HEROES.swan.abilities
	var I: Dictionary = Data.HEROES.swan.innate
	# Long Flail
	var s := _with_swan()
	g.attack(s, a)
	run(0.5)
	ok("Swan's blows slow whoever stands and fights", a.hp < a.max_hp and a.slow == I.slow and a.slow_t > 0, a.slow)
	a.slow_t = 0
	a.vel = Vector2(300, 0)
	g._attack_landed(s, a, 50)
	ok("and slow someone running from him twice as much", a.slow == I.slow_run, a.slow)
	a.slow_t = 0
	a.vel = Vector2(-300, 0)
	g._attack_landed(s, a, 50)
	ok("but not someone running at him", a.slow == I.slow, a.slow)
	var far := []
	for l in [1, 7, 13]:
		s.level = l
		g.recalc(s)
		far.append(s.attack_range - Data.HEROES.swan.range)
	ok("his flail reaches further at levels 1, 7 and 13", far == I.reach.map(func(n): return float(n)), far)

	# Shield Bash
	s = _with_swan(200)
	g.use(a, "E", s.pos)
	g.use(s, "Q", a.pos)
	run(A.Q.cast + 0.05)
	ok("the bash stuns, and breaks off what its victim was doing", a.stun > 1.0 and a.cast.is_empty() and a.dash.is_empty() and a.hp < a.max_hp, a.stun)
	s = _with_swan()
	put(a, s.pos - Vector2(150, 0))
	g.use(s, "Q", s.pos + Vector2(200, 0))
	run(0.4)
	ok("nobody behind him is hit", a.stun <= 0 and a.hp == a.max_hp)
	for off in [-4.0, 4.0]:
		s = _with_swan()
		put(a, s.pos + Vector2(120, A.Q.w / 2 + a.r + off))
		g._release(s, { key = "Q", lock = null, dir = 0.0, to = a.pos })
		ok("it %s someone 4 %s the side of its marker" % (["hits", "inside"] if off < 0 else ["misses", "past"]), (a.stun > 0) == (off < 0))

	# Plant the Shield
	s = _with_swan(300)
	g.use(s, "W", a.pos)
	run(A.W.cast + 0.4)
	ok("he sets the shield down and stays behind it", not s.brace.is_empty() and s.face == 0.0)
	var was := s.pos
	g.move(s, s.pos + Vector2(0, 400))
	run(0.5)
	ok("he can neither move nor turn, nor use anything else", s.pos.distance_to(was) < 1 and s.face == 0.0 and not g.use(s, "Q", a.pos) and not g.use(s, "R", a.pos))
	s.armor = 0
	s.hp = s.max_hp
	g.damage(a, s, 100, "phys")
	var front := s.max_hp - s.hp
	put(a, s.pos - Vector2(200, 0))
	s.hp = s.max_hp
	g.damage(a, s, 100, "phys")
	var back := s.max_hp - s.hp
	ok("blows from the front are blocked, those from behind are not", absf(front - 100 * (1 - A.W.block[4])) < 0.5 and back > 95, [front, back])
	g.use(s, "W", s.pos)
	ok("the same key takes it up again", s.brace.is_empty())
	run(0.3)
	ok("and then he goes where he was told to", s.pos.y > was.y + 20)
	s = _with_swan(700)
	g.use(s, "W", a.pos)
	run(A.W.cast + 0.1)
	run(A.W.lasts[4] + 0.1)
	ok("by itself it lasts as long as it says", s.brace.is_empty())
	# shots
	for guarded in [false, true]:
		s = _with_swan(700)
		var foe := g.add_hero("jacques", 1, "", 0)
		foe.know(5)
		put(foe, s.pos + Vector2(700, 0))
		put(a, GameMap.HOME[1])
		put(j, s.pos - Vector2(130, 0))  # an ally right behind him
		if guarded:
			s.brace = { t = 9.0, dur = 9.0, dir = 0.0, block = 0.95 }
		g._release(foe, { key = "E", lock = null, dir = PI, to = s.pos })
		run(0.6)
		if guarded:
			ok("a shot does not slow him behind the shield", s.slow_t <= 0 and s.revealed <= 0)
			s.hp = s.max_hp
			g._release(foe, { key = "Q", lock = null, dir = PI, to = s.pos })  # this one goes through people
			g.attack(foe, j)
			run(1.5)
			ok("and what was meant for the ally behind him stops there", j.hp == j.max_hp and s.hp < s.max_hp and s.hp > s.max_hp - 60, [j.max_hp - j.hp, s.max_hp - s.hp])
		else:
			ok("without it, a shot slows him", s.slow_t > 0)
	s = _with_swan(400)
	s.brace = { t = 9.0, dur = 9.0, dir = 0.0, block = 0.95 }
	g._release(a, { key = "E", lock = null, dir = PI, to = s.pos })
	run(0.5)
	ok("a charge ends at the shield", s.carried == null and not s.brace.is_empty() and a.pos.x > s.pos.x, [a.pos - s.pos])
	s.stun = 0.5
	run(0.1)
	ok("being stunned ends it", s.brace.is_empty())

	# One Armor
	s = _with_swan(700)
	run(0.1)
	var alone := j.armor
	ok("his armor reaches nobody far away", j.lent_t <= 0)
	put(j, s.pos + Vector2(-300, 0))
	var mine := s.armor
	run(0.1)
	ok("an ally near him shares it, and he keeps his own", absf(j.lent - s.armor * A.E.lend[4]) < 0.01 and j.lent_t > 0 and s.armor == mine and j.armor == alone, j.lent)
	ok("it takes the edge off blows, not off magic", g.mitigate(a, j, 100, "phys") < 100 * 100 / (100 + alone) - 2)
	s.ranks.E = 1
	var near_by := g.add_hero("kratt", 0, "", 0)
	put(near_by, s.pos + Vector2(0, 120))
	ok("at first only the nearest is linked", g.linked(s) == [near_by], g.linked(s).size())
	g.damage(a, near_by, 50, "phys")
	s.ranks.E = 5
	ok("later everyone", g.linked(s).size() == 2)

	# Wagon Fort
	s = _with_swan(700)
	var c := s.pos
	g.use(s, "R", s.pos)
	run(A.R.cast + 0.2)
	ok("the wagons form up", g.forts.size() == 1 and g.forts[0].pos.distance_to(c) < 1)
	g.move(a, c)
	run(2.5)
	ok("no enemy gets in", a.pos.distance_to(c) > A.R.w, a.pos.distance_to(c))
	var hp := s.hp
	s.hp = s.max_hp
	g.damage(a, s, 100, "phys", { atk = true })
	ok("or hits anyone through the wagons", s.hp == s.max_hp)
	g.damage(s, a, 100, "phys", { atk = true })
	ok("while Swan's side can hit out", a.hp < a.max_hp)
	g.move(s, c - Vector2(700, 0))
	run(2.5)
	ok("and walk out", s.pos.distance_to(c) > A.R.w + 50, s.pos.distance_to(c))
	run(1.5)
	ok("then the wagons drive off", g.forts.is_empty() and g.zones.is_empty())
	s = _with_swan(100)
	c = s.pos
	g.use(s, "R", c)
	run(A.R.cast + 0.1)
	g.move(a, c + Vector2(900, 0))
	run(3)
	ok("an enemy caught inside cannot get out", a.pos.distance_to(c) < A.R.w, a.pos.distance_to(c))
	g._release(a, { key = "E", lock = null, dir = 0.0, to = c + Vector2(900, 0) })
	run(0.8)
	ok("not even with a charge", a.pos.distance_to(c) < A.R.w, a.pos.distance_to(c))
	s = _with_swan(700)
	var gun := g.add_hero("jacques", 1, "", 0)
	gun.know(5)
	put(gun, s.pos + Vector2(700, 0))
	put(a, GameMap.HOME[1])
	g._release(s, { key = "R", lock = null, dir = 0.0, to = s.pos })
	g._release(gun, { key = "Q", lock = null, dir = PI, to = s.pos })
	g.projs.append({ homing = s, pos = gun.pos, sp = 1400.0, dmg = 90.0, crit = false, src = gun, team = 1, r = 6.0, look = "ball", a = PI, done = false, splash = 0.0 })
	run(1.0)
	ok("no shot gets through them", s.hp == s.max_hp and g.projs.is_empty())
	s.brace = { t = 1.0, dur = 1.0, dir = 0.0, block = 0.9 }
	g.kill(s, gun)
	ok("nothing of it stays with him when he falls", s.brace.is_empty())

## The Green Man at level 9 with everything at its best, Augustine `far` to the right of him, and Jacques, who is on his side, out of the way.
func _with_green_man(far := 150.0) -> Unit:
	fresh(6)
	var s := g.add_hero("greenman", 0, "", 0)
	s.level = 9
	s.know(5)
	g.recalc(s)
	s.hp = s.max_hp
	s.mana = s.max_mana
	put(s, GameMap.at(1, GameMap.lengths[1] / 2))
	s.face = 0
	put(j, GameMap.HOME[0])
	put(a, s.pos + Vector2(far, 0))
	a.face = PI
	g.stop(a)
	for h in [s, a, j]:
		h.regen = 0
		h.ranks.W = 0 if h == a else h.ranks.W  # he shrugs nothing off
	run(0.1)
	return s

func _green_man() -> void:
	var A: Dictionary = Data.HEROES.greenman.abilities
	var I: Dictionary = Data.HEROES.greenman.innate
	var K := Data.GREENMAN

	# Out of the Greenwood
	var s := _with_green_man(700)
	var n := GameMap.brush_near(s.pos, 3000)
	var plain := g.speed(s)
	put(s, GameMap.brush_middle(n))
	run(0.3)
	ok("standing in brush does not make him quick", s.brush >= 0 and s.quick <= 0 and g.speed(s) == plain)
	put(s, GameMap.at(1, GameMap.lengths[1] / 2))
	run(0.2)
	ok("leaving it does", s.quick > 2.7 and absf(g.speed(s) / plain - 1 - I.quick[1]) < 0.001, g.speed(s) / plain)
	put(a, s.pos + Vector2(120, 0))
	a.hp = 1e5
	a.max_hp = 1e5
	var swings := [0, 0]
	for i in 2:
		s.quick = 9.0 if i == 0 else 0.0
		s.atk_cd = 0
		g.attack(s, a)
		for x in 300:
			g.events.clear()
			g.step()
			swings[i] += g.events.filter(func(e): return e.k == "atk" and e.id == s.id).size()
	ok("and he attacks faster too", swings[0] > swings[1], swings)
	s = _with_green_man(700)
	put(s, GameMap.brush_middle(n))
	run(0.3)
	put(s, GameMap.at(1, GameMap.lengths[1] / 2))
	run(3.2)
	ok("for 3 seconds", s.quick <= 0 and g.speed(s) == plain)
	s.level = 13
	s.quick = 1.0
	ok("and it grows at level 13", absf(g.speed(s) / plain - 1 - I.quick[2]) < 0.001)
	put(s, GameMap.brush_middle(n))
	run(0.3)
	s.quick = 0
	g._teleport(s, s.home)
	run(0.3)
	ok("going home is not leaving brush", s.quick <= 0)

	s = _with_green_man(200)
	put(j, s.pos - Vector2(I.near - 20, 0))
	s.hp = 300
	j.hp = 100
	s.vine = { on = a, t = K.vine_time, beat = 0.01, bite = 100.0, cast = { key = "W", paid = true }, far = 500.0 }
	g._tick_vine(s, 0.02)
	var part: float = I.gives[1]  # at level 9
	ok("a share of what he drains goes to a wounded ally", absf(j.hp - 100 - (s.hp - 300) * part) < 0.01 and s.hp > 350, [s.hp, j.hp])
	s.s.ls = 0.2
	s.hp = 300
	j.hp = 100
	g._lifesteal(s, 50)
	ok("and of what his attacks heal him, and he keeps all of his own", absf(j.hp - 100 - 50 * part) < 0.01 and absf(s.hp - 350) < 0.01, [s.hp, j.hp])
	s.hp = s.max_hp
	g._lifesteal(s, 50)
	ok("also when he is not hurt himself", absf(j.hp - 100 - 100 * part) < 0.01, j.hp)
	var w2 := g.add_hero("osman", 0, "", 0)
	put(w2, s.pos - Vector2(300, 0))
	w2.hp = w2.max_hp * 0.9
	g._lifesteal(s, 50)
	ok("only to the one who needs it most", absf(j.hp - 100 - 150 * part) < 0.01 and absf(w2.hp - w2.max_hp * 0.9) < 0.01)
	put(j, s.pos - Vector2(I.near + 20, 0))
	g._lifesteal(s, 50)
	ok("and only to someone near him", absf(j.hp - 100 - 150 * part) < 0.01 and w2.hp > w2.max_hp * 0.9)

	# Bramble Thicket
	s = _with_green_man(500)
	g.use(s, "Q", a.pos)
	run(A.Q.cast + 0.3)
	ok("brambles slow whoever is among them", a.slow == A.Q.slow[4] and a.slow_t > 0 and g.speed(a) < a.ms * 0.55, a.slow)
	run(K.bramble_time - 0.1)
	var hurt := a.max_hp - a.hp
	var firm := a.mres + Game.gift(a, "tough")  # Augustine holds out better with an enemy near him
	var whole: float = A.Q.dps[4] * K.bramble_time * s.power * 100 / (100 + firm)
	ok("and their thorns do what they say", absf(hurt - whole) < 2, [hurt, whole])
	ok("then they wither", g.zones.is_empty())
	run(0.5)
	ok("and the slow is over", a.slow_t <= 0)
	for off in [-4.0, 4.0]:
		s = _with_green_man(500)
		g._release(s, { key = "Q", lock = null, dir = 0.0, to = a.pos + Vector2(0, A.Q.w[4] + a.r + off) })
		run(0.1)
		ok("they %s someone 4 %s their marker" % (["catch", "inside"] if off < 0 else ["miss", "outside"]), (a.slow_t > 0) == (off < 0))

	# Hungry Vines
	s = _with_green_man(650)
	s.hp = 200
	var was := s.pos
	var there := a.pos
	g.use(s, "W", a.pos)
	run(1.3)
	ok("the vines pull him to whoever they catch, not them to him", s.pos.distance_to(a.pos) < 110 and a.pos.distance_to(there) < 5 and s.pos.distance_to(was) > 500, [s.pos - was, a.pos - there])
	ok("and he goes on to fight them", s.target == a and s.dash.is_empty())
	g.stop(s)
	a.hp = a.max_hp
	s.hp = 200
	s.vine = {}
	g._latch(s, a, { dmg = A.W.dps[4] * K.vine_beat, cast = { key = "W", paid = true } })
	g.stop(s)
	run(K.vine_time + 0.2)
	whole = A.W.dps[4] * K.vine_time * 100 / (100 + firm)
	ok("they drain as much as they say", absf(a.max_hp - a.hp - whole) < 2, [a.max_hp - a.hp, whole])
	ok("and all of it is his", absf(s.hp - 200 - whole) < 2 and s.vine.is_empty(), s.hp - 200)
	s = _with_green_man(650)
	var t := Unit.new()
	t.kind = "troop"
	t.sub = "pike"
	t.team = 1
	t.pos = s.pos + Vector2(300, 0)
	t.hp = 5000
	t.max_hp = 5000
	g.add(t)
	g.use(s, "W", a.pos)
	run(1.0)
	ok("they catch the first enemy in the way", s.vine.on == t and a.hp == a.max_hp)
	s = _with_green_man(300)
	g.use(s, "W", a.pos)
	run(0.9)
	put(a, s.pos + Vector2(K.leash + a.r + 60, 0))
	run(0.1)
	ok("someone who gets far enough away tears loose", s.vine.is_empty())
	s = _with_green_man(500)
	s.root = 2.0
	ok("rooted, he cannot use them", not g.use(s, "W", a.pos))
	s = _with_green_man(500)
	put(j, s.pos + Vector2(0, 300))
	var w := g.add_hero("swan", 1, "", 0)
	w.know(5)
	put(a, GameMap.HOME[1])
	put(w, s.pos + Vector2(500, 0))
	w.brace = { t = 9.0, dur = 9.0, dir = PI, block = 0.95 }
	g._release(s, { key = "W", lock = null, dir = 0.0, to = w.pos })
	run(0.6)
	ok("a planted shield stops them", s.vine.is_empty() and s.pos.distance_to(w.pos) > 480)
	s = _with_green_man(650)
	g._release(a, { key = "E", lock = null, dir = PI, to = s.pos })
	g._latch(s, a, { dmg = 1.0, cast = { key = "W", paid = true } })
	run(1.5)
	ok("he and a charging enemy come to rest", s.dash.is_empty() and a.dash.is_empty() and s.carried == null and not GameMap.is_outside(s.pos))

	# Ground Slam
	s = _with_green_man(200)
	var b := g.add_hero("kratt", 1, "", 0)
	put(b, s.pos - Vector2(180, 60))
	g.use(a, "R", a.pos)
	g.use(s, "E", s.pos)
	run(A.E.cast + 0.05)
	ok("the slam stuns everyone around him", a.stun > 1.0 and b.stun > 1.0 and a.hp < a.max_hp and b.hp < b.max_hp, [a.stun, b.stun])
	for off in [-4.0, 4.0]:
		s = _with_green_man(A.E.w + 32.0 + off)
		g._release(s, { key = "E", lock = null, dir = 0.0, to = s.pos })
		ok("it %s someone 4 %s its marker" % (["hits", "inside"] if off < 0 else ["misses", "outside"]), (a.stun > 0) == (off < 0))

	# Second Spring
	s = _with_green_man(900)
	put(j, GameMap.at(1, GameMap.along(1, s.pos) - A.R.w[4] + 40))
	g.kill(j, a)
	var at := j.pos
	ok("an ally who falls near him is about to rise", j.dead and not j.waking.is_empty() and s.cd.R == 80.0, s.cd.R)
	run(2.9)
	ok("not before 3 seconds", j.dead)
	run(0.2)
	ok("then with half their health, where they fell", not j.dead and absf(j.hp / j.max_hp - 0.5) < 0.01 and j.pos.distance_to(at) < 5, j.hp / j.max_hp)
	ok("the one who felled them keeps the kill", a.kills == 1 and j.deaths == 1)
	g.kill(j, a)
	ok("it is one at a time", j.waking.is_empty())
	g.kill(s, a)
	ok("for him too", s.waking.is_empty())
	s = _with_green_man(300)
	g.kill(s, a)
	g.kill(j, a)
	run(3.1)
	ok("he raises himself, and then nobody else", not s.dead and j.dead and absf(s.hp / s.max_hp - 0.5) < 0.01)
	s = _with_green_man(300)
	put(j, s.pos + Vector2(-A.R.w[4] - 20, 0))
	g.kill(j, a)
	ok("nobody further away than his reach", j.waking.is_empty() and s.cd.R <= 0)
	s = _with_green_man(300)
	g.kill(a, s)
	ok("and no enemy", a.waking.is_empty() and s.cd.R <= 0)
	s = _with_green_man(300)
	s.ranks.R = 0
	g.kill(s, a)
	ok("nor anyone before it is learned", s.waking.is_empty())
	s = _with_green_man(900)
	var o := g.add_hero("osman", 0, "", 0)
	put(o, s.pos - Vector2(200, 0))
	o.hp = 1
	g.damage(a, o, 500, "true")
	ok("Osman fights on before he falls", not o.dead and not o.doomed.is_empty() and o.waking.is_empty() and s.cd.R <= 0)
	run(Game.gift(o, "last") + 0.1)
	ok("and only then is brought back", o.dead and not o.waking.is_empty() and o.doomed.is_empty())
	run(3.1)
	ok("as good as anyone else", not o.dead and absf(o.hp / o.max_hp - 0.5) < 0.01 and g.vulnerable(o) and o.immune <= 0)
	ok("the recharge is 90 seconds, and 80 at its best", A.R.cd == [90.0, 90.0, 90.0, 90.0, 80.0])

## Ruthven facing Augustine, who stands `far` to the right of him, both with everything learned.
func _with_ruthven(far := 130.0) -> Unit:
	fresh(6)
	var h := g.add_hero("ruthven", 0, "", 0)
	h.level = 9
	h.know(5)
	g.recalc(h)
	h.hp = h.max_hp
	h.mana = h.max_mana
	put(h, GameMap.at(1, GameMap.lengths[1] / 2))
	h.face = 0
	put(j, GameMap.HOME[0])
	put(a, h.pos + Vector2(far, 0))
	a.face = PI
	a.ranks.W = 0   # so that none of the damage is delayed
	g.stop(a)
	for u in [h, a, j]:
		u.regen = 0
		u.mana_regen = 0
	run(0.1)
	return h

func _ruthven() -> void:
	var K := Data.RUTHVEN
	var A: Dictionary = Data.HEROES.ruthven.abilities
	var I: Dictionary = Data.HEROES.ruthven.innate

	# The Thirst
	var h := _with_ruthven()
	h.hp = 200.0
	var n := g.damage(h, a, 100, "phys", { atk = true })
	ok("what his attacks do comes back to him in part", absf(h.hp - 200 - n * I.thirst[1]) < 0.01, [h.hp, n])
	h.hp = 200.0
	n = g.damage(h, a, 100, "phys", { cast = { key = "Q", form = "", paid = true } })
	ok("and so does what his abilities do", absf(h.hp - 200 - n * I.thirst[1]) < 0.01, [h.hp, n])
	ok("it is seen", g.events.filter(func(e): return e.k == "drink" and e.id == h.id and e.on == a.id).size() == 2)
	h.hp = 200.0
	g.damage(h, a, 100, "phys", { echo = true })
	ok("but not what an item does by itself", h.hp == 200)
	g.damage(h, g.structs[1][1].tower1, 100, "phys", { atk = true })
	ok("and there is nothing to drink in a tower", h.hp == 200)
	h.level = 1
	n = g.damage(h, a, 100, "phys", { atk = true })
	ok("it is less at level 1", absf(h.hp - 200 - n * I.thirst[0]) < 0.01)
	h.hp = h.max_hp - 1
	g.damage(h, a, 100, "phys", { atk = true })
	ok("and never more than he can hold", h.hp == h.max_hp)

	# Lunge
	h = _with_ruthven(400)
	var hp := a.hp
	var from := h.pos
	g.use(h, "Q", a.pos)
	run(0.5)
	ok("he lunges up to them and no farther", h.dash.is_empty() and h.pos.x > from.x + 300 and h.pos.distance_to(a.pos) < h.attack_range + a.r and h.pos.x < a.pos.x - a.r, a.pos.x - h.pos.x)
	ok("and runs them through", absf(hp - a.hp - g.mitigate(h, a, g.worth(h, "Q"), "phys")) < 1 or a.hp < hp - 100, hp - a.hp)
	ok("a hit gives half of the recharge back", h.cd.Q < h.cd_max.Q * 0.5 and h.cd.Q > h.cd_max.Q * 0.5 - 0.6, [h.cd.Q, h.cd_max.Q])
	ok("and he goes on at them", h.target == a and h.order == "attack")
	h = _with_ruthven(700)
	from = h.pos
	g.use(h, "Q", a.pos)
	run(0.5)
	ok("with nobody in the way he goes the whole way", absf(h.pos.distance_to(from) - A.Q.range) < 15, h.pos.distance_to(from))
	ok("and gets nothing back", h.cd.Q / h.cd_max.Q > 0.9)
	h = _with_ruthven(400)
	var t_ := _troop(1, h.pos + Vector2(200, 0))
	hp = a.hp
	g.use(h, "Q", a.pos)
	run(0.5)
	ok("he runs a foot soldier through on the way, and the hero behind them", a.hp < hp and (t_.dead or t_.hp < t_.max_hp) and h.pos.x > t_.pos.x and h.target == a, [a.hp, hp])
	h = _with_ruthven(700)
	var foot := [_troop(1, h.pos + Vector2(120, 0)), _troop(1, h.pos + Vector2(180, 20)), _troop(1, h.pos + Vector2(330, -20))]
	g.use(h, "Q", a.pos)
	run(0.5)
	ok("all of them in his way", foot.all(func(u): return u.dead or u.hp < u.max_hp))
	ok("a troop gives nothing back", h.cd.Q / h.cd_max.Q > 0.9)
	h = _with_ruthven(400)
	h.root = 1.0
	ok("held fast he can't lunge", not g.use(h, "Q", a.pos))
	h = _with_ruthven(400)
	hp = a.hp
	a.brace = { t = 5.0, dur = 5.0, dir = PI, block = 1.0 }
	g.use(h, "Q", a.pos)
	run(0.4)
	ok("a planted shield stops his point, and there is no reward", a.hp == hp and h.cd.Q / h.cd_max.Q > 0.9)

	# Riposte
	h = _with_ruthven(130)
	hp = h.hp
	g.use(h, "W", a.pos)
	run(0.15)
	ok("he is on guard", h.brace.has("parry") and not g.can_act(h))
	var life := a.hp
	g.events.clear()
	g.damage(a, h, 300, "phys", { atk = true })
	ok("a blow from the front does nothing", h.hp == hp)
	run(0.07)
	ok("and is answered", a.hp < life and a.stun > 0.8 and g.events.any(func(e): return e.k == "riposte" and e.on == a.id), [life - a.hp, a.stun])
	life = a.hp
	g.damage(a, h, 300, "phys", { atk = true })
	run(0.1)
	ok("but only once", h.hp == hp and a.hp == life)
	run(0.3)
	ok("and then his guard is over", h.brace.is_empty())
	g.damage(a, h, 100, "phys", { atk = true })
	ok("and blows land again", h.hp < hp)
	h = _with_ruthven(130)
	g.use(h, "W", h.pos + Vector2(-100, 0))
	run(0.5)
	hp = h.hp
	g.damage(a, h, 100, "phys", { atk = true })
	run(0.07)
	ok("from behind they get him", h.hp < hp and a.stun <= 0 and h.brace.has("parry"))
	h = _with_ruthven(600)
	hp = h.hp
	g.use(h, "W", a.pos)
	run(0.15)
	g.damage(a, h, 100, "phys", { cast = { key = "Q", form = "", paid = true } })
	run(0.07)
	ok("from afar it is turned aside, and not answered", h.hp == hp and a.stun <= 0 and h.brace.has("parry"))
	g.silence(a, h, 2.0, a.pos)
	ok("no silence gets through", h.mute <= 0)
	ok("a tower's ray does", g.damage(a, h, 10, "phys", { beam = true }) > 0)
	ok("and the same key does not end it early", not g.use(h, "W", a.pos) and h.brace.has("parry"))
	run(float(A.W.guard[4]))
	ok("with nobody to answer it lasts as long as it says", h.brace.is_empty())
	h = _with_ruthven(260)
	g.use(h, "W", a.pos)
	run(0.2)
	hp = h.hp
	a.cd.E = 0
	g.use(a, "E", h.pos)
	run(0.7)
	ok("a charge ends at his blade", h.carried == null and h.hp == hp and a.stun > 0, [h.hp - hp, a.stun])

	# Satisfaction
	h = _with_ruthven(600)
	t_ = _troop(1, h.pos + Vector2(250, 0))
	hp = a.hp
	g.use(h, "E", a.pos)
	run(0.9)
	ok("the glove flies past troops to the first hero", a.hp < hp and t_.hp == t_.max_hp and h.duel and h.duel.on == a, [hp - a.hp, h.duel.is_empty()])
	var part := func(src: Unit, tg: Unit) -> float: return g.damage(src, tg, 100, "phys") / g.mitigate(src, tg, 100, "phys")
	ok("he hurts them more", absf(part.call(h, a) - 1 - A.E.scorn[4]) < 0.001, part.call(h, a))
	ok("they hurt him as ever", absf(part.call(a, h) - 1) < 0.001, part.call(a, h))
	ok("a troop hurts him less", absf(part.call(t_, h) - 1 + A.E.ward[4]) < 0.001, part.call(t_, h))
	ok("a tower does not ask", absf(part.call(g.structs[1][1].tower1, h) - 1) < 0.001, part.call(g.structs[1][1].tower1, h))
	h.cd.E = 9.0
	g.kill(a, h)
	run(0.1)
	ok("if they fall he can throw it again at once", h.duel.is_empty() and h.cd.E <= 0)
	h = _with_ruthven(600)
	g.use(h, "E", a.pos)
	run(0.9)
	run(float(A.E.lasts[4]))
	ok("it is over in time", h.duel.is_empty() and h.cd.E > 0)
	h = _with_ruthven(600)
	g.use(h, "E", a.pos)
	run(0.9)
	put(a, GameMap.HOME[1])
	run(0.1)
	ok("or when they have run far enough", h.duel.is_empty())

	# A Fair Exchange
	h = _with_ruthven(200)
	h.hp = h.max_hp * 0.2
	a.hp = a.max_hp * 0.6
	g.use(h, "R", a.pos)
	run(0.7)
	ok("the shares of health they had left change places", absf(h.hp / h.max_hp - 0.6) < 0.01 and absf(a.hp / a.max_hp - 0.2) < 0.01, [h.hp / h.max_hp, a.hp / a.max_hp])
	h = _with_ruthven(200)
	h.ranks.R = 1
	h.hp = h.max_hp * 0.1
	g.use(h, "R", a.pos)
	run(0.7)
	ok("but only so much of a bar", absf(h.hp / h.max_hp - 0.1 - A.R.trade[0]) < 0.01 and absf(a.hp / a.max_hp - 1 + A.R.trade[0]) < 0.01, [h.hp / h.max_hp, a.hp / a.max_hp])
	ok("whoever kills them later has him to thank", a.fought_by.has(h.id) and a.last_hero == h)
	h = _with_ruthven(200)
	h.hp = h.max_hp * 0.5
	a.hp = a.max_hp * 0.4
	ok("there is nothing to gain from someone worse off", not g.use(h, "R", a.pos) and h.cd.R <= 0)
	h = _with_ruthven(200)
	h.hp = 1.0
	a.hp = a.max_hp * 0.3
	g.use(h, "R", a.pos)
	run(0.7)
	ok("it never kills", not a.dead and a.hp >= 1 and a.hp < 20, a.hp)
	h = _with_ruthven(200)
	h.hp = h.max_hp * 0.2
	g.use(h, "R", a.pos)
	run(0.2)
	hp = a.hp
	put(a, h.pos + Vector2(900, 0))
	run(0.6)
	ok("out of his reach nothing happens, and he can soon try again", a.hp == hp and h.cd.R <= K.again and h.cd.R > 3, h.cd.R)
	h = _with_ruthven(200)
	h.hp = h.max_hp * 0.2
	a.brace = { t = 5.0, dur = 5.0, dir = PI, block = 0.9 }
	hp = a.hp
	g.use(h, "R", a.pos)
	run(0.7)
	ok("a planted shield keeps his hand away", a.hp == hp and h.cd.R <= K.again)
	h = _with_ruthven(200)
	h.hp = h.max_hp * 0.2
	g.use(h, "R", a.pos)
	run(0.2)
	g.interrupt(h)
	h.stun = 0.5
	run(0.6)
	ok("and a stun breaks it off", a.hp == a.max_hp and h.hp < h.max_hp * 0.3)
	g.kill(h, a)
	ok("nothing stays with him when he falls", h.duel.is_empty() and h.brace.is_empty() and h.dash.is_empty())
	h = _with_ruthven(560)
	h.hp = h.max_hp * 0.25
	ok("played by the computer he goes for the health of whoever has more", g.bots._claw_back(h, 0.25) and h.cast.get("key") == "Q")
	run(0.5)
	ok("and takes it", g.bots._claw_back(h, h.hp / h.max_hp) and h.cast.get("key") == "R", h.pos.distance_to(a.pos))

## The passives heroes have from the start, besides the four they learn.
## Jacinto facing Augustine, who stands `far` to the right of him, both with everything learned.
func _with_jacinto(far := 400.0) -> Unit:
	fresh(6)
	var h := g.add_hero("jacinto", 0, "", 0)
	h.level = 9
	h.know(5)
	g.recalc(h)
	h.hp = h.max_hp
	h.mana = h.max_mana
	put(h, GameMap.at(1, GameMap.lengths[1] / 2))
	h.face = 0
	put(j, GameMap.HOME[0])
	put(a, h.pos + Vector2(far, 0))
	a.face = PI
	a.ranks.W = 0   # so that none of the damage is delayed
	g.stop(a)
	for u in [h, a, j]:
		u.regen = 0
		u.mana_regen = 0
	run(0.1)
	return h

func _jacinto() -> void:
	var K := Data.JACINTO
	var A: Dictionary = Data.HEROES.jacinto.abilities
	var I: Dictionary = Data.HEROES.jacinto.innate

	# silence, as a rule of its own
	var h := _with_jacinto()
	var mana := a.mana
	g.use(a, "R", a.pos)
	run(0.2)
	ok("Augustine is winding up his cry", not a.cast.is_empty() and a.mana < mana)
	mana = a.mana
	g.events.clear()
	ok("a silence takes", g.silence(h, a, 1.5))
	ok("it breaks off what he was winding up, and the cost is lost", a.cast.is_empty() and a.mana == mana and a.cd.R > 60 and g.events.filter(func(e): return e.k == "mute")[0].cut)
	ok("he can use nothing, magic or not", not g.use(a, "Q", h.pos) and not g.use(a, "E", h.pos) and a.cd.Q <= 0 and a.mana == mana)
	var hp := h.hp
	put(h, a.pos - Vector2(130, 0))
	g.attack(a, h)
	run(1.0)
	ok("but he can still walk up and hit", h.hp < hp, hp - h.hp)
	ok("a shorter silence does not cut a longer one short", g.silence(h, a, 0.2) and a.mute > 0.4, a.mute)
	run(0.3)
	ok("still silent just before it ends", not g.use(a, "Q", h.pos))
	run(0.3)
	ok("and free after 1.5 seconds", g.use(a, "Q", h.pos))
	h = _with_jacinto(300)
	g.use(a, "E", h.pos)
	run(0.25)
	ok("he is charging", not a.dash.is_empty())
	g.silence(h, a, 1.0)
	run(0.1)
	ok("a silence does not stop what is under way", not a.dash.is_empty())
	h = _with_jacinto()
	a.ranks.W = 5
	g.silence(h, a, 2.0)
	g.damage(h, a, 200, "pure")
	ok("nor a passive", a.owed > 50, a.owed)
	h = _with_jacinto()
	g.silence(h, a, 2.0)
	g.kill(a, h)
	ok("death ends it", a.mute <= 0)
	ok("troops have nothing to silence", not g.silence(h, g.raise(h, h.pos, 0, 5), 1.0))
	h = _with_jacinto()
	a.immune = 1
	ok("nor does it touch someone nothing can hurt", not g.silence(h, a, 1.0) and a.mute <= 0)

	# Penance
	h = _with_jacinto()
	hp = h.hp
	g.damage(a, h, 100, "pure")
	var plain := hp - h.hp
	hp = a.hp
	g.use(h, "Q", a.pos)
	run(0.8)
	ok("Penance hurts", a.hp < hp - 50 and h.landed == 1, hp - a.hp)
	hp = h.hp
	g.damage(a, h, 100, "pure")
	ok("and takes 35% off the damage he deals", absf((hp - h.hp) / plain - 0.65) < 0.001, hp - h.hp)
	hp = h.hp
	g.damage(a, h, 100, "magic", { cast = { key = "Q", paid = false } })
	ok("with abilities too", absf((hp - h.hp) / (100.0 * 100 / (100 + h.mres)) - 0.65) < 0.001, hp - h.hp)
	g.weaken(a, 0.15, 0.3)
	ok("a weaker cut does not replace it", a.weak == 0.35 and a.weak_t > 1)
	g.stop(h)
	run(K.weak_time)
	hp = h.hp
	g.damage(a, h, 100, "pure")
	ok("for 3 seconds", hp - h.hp == plain)

	# Tithe
	h = _with_jacinto()
	mana = a.mana
	hp = a.hp
	g.use(h, "W", a.pos)
	run(0.8)
	ok("Tithe burns 150 mana", absf(mana - a.mana - 150) < 0.01, mana - a.mana)
	var full := hp - a.hp
	h = _with_jacinto()
	a.mana = 20
	hp = a.hp
	g.use(h, "W", a.pos)
	run(0.8)
	ok("never more than he has", a.mana == 0)
	ok("and it hurts less when there is less to burn", absf((full - (hp - a.hp)) / g.mitigate(h, a, 130 * K.tithe_hurts, "phys") - 1) < 0.01, [full, hp - a.hp])
	h = _with_jacinto(300)
	put(a, GameMap.HOME[1])
	g._spawn_wave(1, 1)
	var t: Unit = g.units[-1]
	put(t, h.pos + Vector2(300, 0))
	run(0.1)
	hp = t.hp
	g.use(h, "W", t.pos)
	run(0.5)
	ok("it goes off on troops too", t.hp < hp - 20, hp - t.hp)

	# Vow of Silence
	for rank in [1, 5]:
		h = _with_jacinto(300)
		h.ranks.E = rank
		hp = a.hp
		g.use(h, "E", a.pos)
		run(A.E.cast)
		g.stop(h)
		run(0.3)
		var left := a.mute
		ok("the vow at rank %d lasts %s seconds" % [rank, A.E.mute[rank - 1]], absf(left - A.E.mute[rank - 1]) < 0.25 and left > A.E.mute[rank - 1] - 0.3 and a.mute_most == A.E.mute[rank - 1], left)
		ok("and it stings", a.hp < hp and h.landed == 1)
	for side in [-0.06, 0.06]:
		h = _with_jacinto()
		var at: float = A.E.arc / 2 + atan2(a.r, 400) + side
		put(a, h.pos + Vector2.from_angle(at) * 400)
		g._release(h, { key = "E", lock = null, dir = 0.0, to = h.pos + Vector2(400, 0) })
		run(0.4)
		ok("someone just %s the edge of it %s" % (["inside", "is silenced"] if side < 0 else ["outside", "is not"]), (a.mute > 0) == (side < 0))
	h = _with_jacinto(A.E.range + a.r + 15)
	g.use(h, "E", a.pos)
	run(0.7)
	ok("it carries no further than its marker", a.mute <= 0)

	# Interdict
	h = _with_jacinto(500)
	g.use(h, "R", a.pos)
	run(A.R.cast + 0.1)
	ok("the circle is down", g.zones.size() == 1 and g.zones[0].look == "interdict" and a.mute > 0)
	g.stop(h)
	hp = a.hp
	run(3)
	ok("nobody in it can use anything, however long they stay", a.mute > 0 and not g.use(a, "Q", a.pos))
	ok("it does no harm besides", a.hp == hp)
	put(a, g.zones[0].pos + Vector2(A.R.w + a.r + 5, 0))
	run(K.linger + 0.05)
	ok("whoever steps out can again", a.mute <= 0 and g.use(a, "Q", a.pos))
	run(0.6)
	ok("his own side can use theirs inside it", h.mute <= 0)
	g.use(a, "R", a.pos)
	run(0.1)
	put(a, g.zones[0].pos + Vector2(100, 0))
	run(0.1)
	ok("stepping in breaks off what someone was winding up", a.cast.is_empty() and a.mute > 0)
	run(A.R.lasts[4] - 4.2 + 0.1 + K.linger)
	ok("it is gone after %s seconds" % A.R.lasts[4], g.zones.is_empty() and a.mute <= 0, g.zones)

	# Swan's shield and wagons
	h = _with_jacinto(300)
	var s := g.add_hero("swan", 1, "", 0)
	s.level = 9
	s.know(5)
	g.recalc(s)
	s.hp = s.max_hp
	s.mana = s.max_mana
	put(a, GameMap.HOME[1])
	put(s, h.pos + Vector2(300, 0))
	s.face = PI
	g.stop(s)
	g.use(s, "W", h.pos)
	run(0.3)
	mana = s.mana
	for k in ["Q", "W", "E"]:
		g.use(h, k, s.pos)
		run(0.7)
	ok("a planted shield stops the order, the bullets and what they carry", s.mute <= 0 and s.weak_t <= 0 and s.mana >= mana and not s.brace.is_empty(), [s.mute, s.weak_t, s.mana - mana])
	g.silence(h, s, 1.0)
	ok("one from above gets past it", s.mute > 0)
	g.use(s, "W", h.pos)
	ok("he can take the shield up again although he is silenced", s.brace.is_empty())

	# Caught in the Act
	h = _with_jacinto()
	hp = a.hp
	g.damage(h, a, 100, "pure", { atk = true })
	var calm := hp - a.hp
	g.use(a, "Q", a.pos)
	run(0.1)
	hp = a.hp
	g.damage(h, a, 100, "pure", { atk = true })
	ok("he hurts someone who has just used an ability more", absf((hp - a.hp) / calm - 1 - I.caught[1]) < 0.001, (hp - a.hp) / calm)
	hp = a.hp
	g.damage(h, a, 100, "pure", { echo = true })
	ok("what his items do is not counted", absf(hp - a.hp - calm) < 0.01, hp - a.hp)
	put(a, GameMap.HOME[1])
	run(I.window)
	put(a, h.pos + Vector2(400, 0))
	run(0.1)
	hp = a.hp
	g.damage(h, a, 100, "pure", { atk = true })
	ok("for 3 seconds", absf(hp - a.hp - calm) < 0.01, [hp - a.hp, calm])
	ok("nobody else gains by it", not g.caught_out(j, a) and not g.caught_out(a, h))

	# his pistols
	h = _with_jacinto()
	var hands := []
	g.attack(h, a)
	run(5, func():
		a.hp = a.max_hp
		if hands.is_empty() or hands[-1] != h.left:
			hands.append(h.left))
	ok("the pistols take turns", hands.size() >= 4, hands.size())

func _innates() -> void:
	ok("an innate passive moves on at levels 1, 7 and 13", [1, 6, 7, 12, 13, 20].map(Data.innate_step) == [1, 1, 2, 2, 3, 3])
	var odd := []
	for id in Data.HEROES:
		var I: Dictionary = Data.HEROES[id].get("innate", {})
		if I.is_empty():
			continue
		for what in I:
			if I[what] is Array and (I[what].size() != Data.RULES.innate_levels.size() or not what in Data.RANKED):
				odd.append("%s %s" % [id, what])
		if not I.get("name") or "{" in Data.ability_text(I) or "{" in Data.ability_text(I, 1):
			odd.append("%s text" % id)
		if not AbilityIcon.of(id, "innate"):
			odd.append("%s has no icon for it" % id)
	ok("every innate passive has a name, a text and an icon", odd.is_empty(), odd)
	_headshots()
	_softening()
	_stealing()
	_shielded()
	_outnumbered()
	_mushrooms()
	_last_stand()

func _headshots() -> void:
	var I: Dictionary = Data.HEROES.jacques.innate
	var shoot := func(tg: Unit) -> float:  # what one attack does to that target's health
		tg.hp = tg.max_hp
		j.atk_cd = 0
		g.projs.clear()
		g._strike(j, tg)
		while g.projs:
			g.step()
		return tg.max_hp - tg.hp
	fresh()
	a.ranks.W = 0  # so that nothing he takes is delayed
	a.regen = 0
	g.stop(a)
	var hits := []
	for i in 12:
		hits.append(shoot.call(a))
	var plain: float = hits[0]
	ok("every sixth attack is a headshot", range(12).all(func(i): return (hits[i] > plain * 1.5) == (i % 6 == 5)), hits.map(roundi))
	ok("for 60% more at level 1", absf(hits[5] / plain - 1.6) < 0.01, hits[5] / plain)
	for at in [[7, 1.7], [13, 1.8]]:
		j.level = at[0]
		g.recalc(j)
		j.tally = 0
		plain = shoot.call(a)
		j.tally = 5
		var more: float = shoot.call(a) / plain
		ok("and %d%% more at level %d" % [roundi(at[1] * 100 - 100), at[0]], absf(more - at[1]) < 0.01, more)
	j.tally = 0
	j.know(5)
	ok("points change nothing about it", absf(Game.gift(j, "more") - 0.8) < 0.001 and j.points() == j.level - 20)
	j.s.crit = 1.0
	plain = shoot.call(a) / 2
	j.tally = 5
	ok("a critical hit doubles the attack, not what the headshot adds", absf(shoot.call(a) / plain - 2.8) < 0.01)

	fresh()
	var tower: Unit = g.structs[1][1].tower1
	plain = g.mitigate(j, tower, j.dmg, "phys")
	j.tally = 5
	ok("110% more to anyone who is not a hero", absf(shoot.call(tower) / plain - 2.1) < 0.01)
	j.tally = 5
	g._spawn_wave(1, 1)
	var u: Unit = g.units.filter(func(o): return o.sub == "pike" and o.team == 1)[0]
	u.hp = g.mitigate(j, u, j.dmg * 2, "phys")
	ok("and its health bar turns white for one", g.one_hit(j, u))
	j.tally = 0
	ok("but not without it", not g.one_hit(j, u))
	j.brush = 1
	g._strike(j, a)
	ok("an attack from brush counts twice", j.tally == 2)

	fresh()
	g.stop(a)
	j.face = 0
	put(a, j.pos + Vector2(1100, 0))
	g.rehash()
	g.attack(j, a)
	j.tally = 3
	a.revealed = 9
	var from := j.pos
	g._expose(j, a)
	var fired := [0, 0]
	run(0.5, func():
		if g.projs and fired[0] == 0:
			fired[0] += 1
			fired[1] = j.pos.distance_to(from))
	ok("he shoots whoever he has just wounded in the head from far off", fired[0] > 0 and fired[1] < 1, fired)
	ok("once, and it counts toward the next like any attack", a.exposed_t <= 0 and j.tally == 4, j.tally)
	run(0.5)
	ok("then he has to walk up again", j.pos.distance_to(from) > 20)
	for k in ["W", "E"]:
		fresh(6)
		g.stop(a)
		g._release(j, { key = k, lock = null, dir = (a.pos - j.pos).angle(), to = a.pos })
		var got := [false]
		run(1.2, func(): got[0] = got[0] or Game.lined_up(j, a))
		ok("%s opens him to one" % Data.HEROES.jacques.abilities[k].name, got[0])
		run(I.window)
		ok("for a moment only", not Game.lined_up(j, a))

func _stealing() -> void:
	var I: Dictionary = Data.HEROES.kratt.innate
	var k := _with_kratt()
	a.ranks.W = 0
	var mine := Game.might(k)
	var his := Game.might(a)
	g._strike(k, a)
	ok("an attack of Kratt's steals 3% of a hero's attack damage", absf(Game.might(a) - his * 0.97) < 0.01 and absf(Game.might(k) - mine - his * 0.03) < 0.01, [Game.might(k) - mine, his - Game.might(a)])
	g.damage(k, a, 10, "phys", { cast = { key = "Q", paid = true } })
	ok("his abilities steal nothing", is_equal_approx(a.robbed, 0.03))
	for i in 7:
		g._strike(k, a)
	ok("up to 5 times", is_equal_approx(a.robbed, 0.15) and absf(Game.might(k) - mine - his * 0.15) < 0.01)
	put(k, GameMap.HOME[0])
	g.stop(a)
	run(I.time - 0.2)
	ok("he keeps it for 5 seconds", Game.might(k) > mine and Game.might(a) < his)
	run(0.4)
	ok("and then it goes back", is_equal_approx(Game.might(k), mine) and is_equal_approx(Game.might(a), his))
	k.level = 13
	g._strike(k, a)
	ok("5% from level 13", is_equal_approx(a.robbed, 0.05))
	g.kill(k, a)
	ok("it goes back if he falls", is_equal_approx(Game.might(a), his) and k.loot == 0)
	k = _with_kratt()
	g._spawn_wave(1, 1)
	g._strike(k, g.units.filter(func(o): return o.sub == "pike" and o.team == 1)[0])
	ok("troops have nothing to steal", k.loot == 0)

## Swan's planted shield and wagons keep the innate passives of others off whoever is behind them.
func _shielded() -> void:
	var I: Dictionary = Data.HEROES.condamne.innate
	var c := _with_condamne()
	var k := g.add_hero("kratt", 0, "", 0)
	var s := g.add_hero("swan", 1, "", 0)
	put(s, c.pos + Vector2(300, 0))
	put(k, s.pos - Vector2(150, 0))
	put(a, s.pos + Vector2(200, 0))
	g.stop(a)
	g.rehash()
	var shoot := func(tg: Unit) -> void:
		g._release(j, { key = "E", lock = null, dir = 0.0, to = tg.pos })
		run(0.4)
	var all := func() -> Array:
		s.shred_t = 0
		s.robbed_t = 0
		for u in [s, a]:
			u.exposed_t = 0
		g.damage(c, s, 10, "phys", { atk = true })
		g.damage(k, s, 10, "phys", { atk = true })
		put(j, c.pos)
		shoot.call(a)
		return [s.shred_t > 0, s.robbed_t > 0, s.exposed_t > 0 or a.exposed_t > 0]
	var open: Array = all.call()
	s.brace = { t = 9.0, dur = 9.0, dir = PI, block = 0.9 }
	var shut: Array = all.call()
	ok("a planted shield keeps off softening, stealing and headshots from afar", open == [true, true, true] and shut == [false, false, false], [open, shut])
	s.brace = { t = 9.0, dur = 9.0, dir = 0.0, block = 0.9 }
	ok("but not from behind", all.call() == [true, true, true])
	s.brace = {}
	g.ignite(c, s, 10.0, 1.0, { key = "Q", paid = true })
	s.brace = { t = 9.0, dur = 9.0, dir = PI, block = 0.9 }
	s.shred_t = 0
	run(0.6)
	ok("fire already on someone softens their armor whatever they hold up", is_equal_approx(s.shred, I.shred) and s.shred_t > 0)

## Augustine: tougher for each enemy hero around him.
func _outnumbered() -> void:
	var I: Dictionary = Data.HEROES.augustine.innate
	fresh()
	var k := g.add_hero("kratt", 0, "", 0)
	var mate := g.add_hero("jacques", 1, "", 0)
	for h in [j, k, mate]:
		put(h, a.pos + Vector2(300, h.id))
		g.stop(h)
	run(0.2)
	ok("Augustine counts the enemy heroes near him, and not his friends", a.crowd == 2, a.crowd)
	ok("each gives him 6 armor at level 1", absf(g.mitigate(j, a, 100, "phys") - 10000 / (100 + a.armor + 12)) < 0.01)
	ok("against abilities too", absf(g.mitigate(j, a, 100, "magic") - 10000 / (100 + a.mres + 12)) < 0.01)
	a.level = 13
	ok("12 from level 13", absf(g.mitigate(j, a, 100, "phys") - 10000 / (100 + a.armor + 24)) < 0.01)
	g.use(k, "W", k.pos)
	k.hid = 1.0
	k.veil = 5.0
	put(k, a.pos + Vector2(0, Data.KRATT.seen_from + 150))
	put(mate, GameMap.HOME[1])
	run(0.2)
	ok("someone his side cannot see gives him nothing, or he would know", k.hid >= 1 and a.crowd == 1, [k.hid, a.crowd])
	put(j, a.pos + Vector2(I.near + 60, 0))
	g.stop(j)
	run(0.1)
	ok("nor someone further off", a.crowd == 0, a.crowd)
	put(j, a.pos + Vector2(300, 0))
	run(0.1)
	g.kill(a, j)
	ok("nobody is left to count when he falls", a.crowd == 0)

## Leshy: whoever dies poisoned leaves a mushroom that heals.
func _mushrooms() -> void:
	var I: Dictionary = Data.HEROES.leshy.innate
	var cast := { key = "Q", paid = true }
	var grown := func() -> Array: return g.zones.filter(func(z): return z.look == "mushroom" and z.t > 0)
	var l := _with_leshy()
	put(l, a.pos + Vector2(-900, 0))
	put(j, a.pos + Vector2(-700, 300))
	g._spawn_wave(1, 1)
	var wave := g.units.filter(func(u): return u.kind == "troop" and u.team == 1)
	g.kill(wave[0], j)
	ok("an enemy who was not poisoned leaves no mushroom", grown.call().is_empty())
	g.poison(l, wave[1], 1, 4, cast)
	put(wave[1], a.pos + Vector2(-300, 0))
	g.kill(wave[1], j)
	var all: Array = grown.call()
	ok("one Leshy poisoned leaves one, whoever kills them", all.size() == 1 and all[0].pos == wave[1].pos and all[0].team == 0)
	var was := a.hp
	put(a, all[0].pos)
	run(0.2)
	ok("the enemy cannot take it", grown.call().size() == 1 and a.hp == was)
	put(a, GameMap.HOME[1])
	j.hp = j.max_hp
	put(j, all[0].pos)
	run(0.2)
	ok("someone unhurt leaves it for the others", grown.call().size() == 1)
	j.hp = 100
	var gave := l.healed
	g.step()
	ok("someone hurt gets 30 health from it", absf(j.hp - 130) < 0.5 and grown.call().is_empty(), j.hp)
	ok("and that counts as Leshy's healing", absf(l.healed - gave - 30 * l.power) < 0.01 and j.helped_by.has(l.id))
	put(j, GameMap.HOME[0])
	put(a, l.pos + Vector2(600, 0))
	g.poison(l, a, 1, 4, cast)
	g.kill(a, null)
	all = grown.call()
	ok("a hero leaves one worth three times as much", all.size() == 1 and absf(all[0].heal - 90 * l.power) < 0.01 and all[0].big)
	run(I.time + 0.1)
	ok("it is gone after 10 seconds", grown.call().is_empty())
	g._spawn_wave(1, 2)
	g._spawn_wave(1, 1)
	for u in g.units.filter(func(u): return u.kind == "troop" and u.team == 1 and not u.dead).slice(0, 9):
		g.poison(l, u, 1, 4, cast)
		g.kill(u, l)
	ok("6 at most stand at once, and the oldest go first", grown.call().size() == I.most, grown.call().size())
	var o := g.add_hero("osman", 1, "", 0)
	o.know(1)
	put(o, l.pos + Vector2(500, 0))
	g.zones.clear()
	g._release(o, { key = "E", lock = null, dir = 0.0, to = o.pos })
	run(1.0)
	var bones := g.units.filter(func(u): return u.maker == o and not u.dead)
	g.poison(l, bones[0], 1, 4, cast)
	g.kill(bones[0], l)
	ok("nothing grows from Osman's dead", bones.size() > 0 and grown.call().is_empty())

## Osman: he fights on for a little after the blow that kills him.
func _last_stand() -> void:
	var I: Dictionary = Data.HEROES.osman.innate
	var o := _with_osman(200)
	var k := g.add_hero("kratt", 1, "", 0)
	put(k, o.pos + Vector2(0, 250))
	g.stop(k)
	g.damage(k, o, 10, "phys")
	g.ignite(k, o, 30.0, 5.0, { key = "Q", paid = true })
	o.stun = 3
	g.damage(a, o, 1e6, "phys", { atk = true })
	ok("the blow that should kill Osman does not fell him", not o.dead and o.doomed and a.kills == 0)
	ok("he shakes off what held him and burned him", g.can_act(o) and o.fire.is_empty())
	g.damage(a, o, 1e6, "phys", { atk = true })
	g.heal(o, 500)
	g.mend(o, o, 500)
	ok("nothing hurts or heals him then", not o.dead and o.hp == 1)
	ok("and nobody takes aim at him", g.closest(a, 900, "hero") == null and g.closest(o, 900, "hero") != null)
	put(a, o.pos + Vector2(200, 0))
	var hp := a.hp
	g.attack(o, a)
	run(I.last[1] - 0.2)
	ok("he still fights, until his time runs out", not o.dead and a.hp + a.owed < hp, [a.hp, hp])
	var before := k.assists
	run(0.3)
	ok("then he falls, and whoever struck the blow has the kill", o.dead and a.kills == 1 and o.deaths == 1 and o.doomed.is_empty())
	ok("those who helped still share in it", k.assists == before + 1)
	run(o.respawn + 0.2)
	ok("he comes back as good as new", not o.dead and o.hp == o.max_hp and o.immune <= 0)
	put(o, GameMap.at(1, GameMap.lengths[1] / 2))
	o.s.cheat = 1
	g.damage(a, o, 1e6, "phys")
	ok("Phoenix Reliquary comes first and keeps him alive for good", o.doomed.is_empty() and o.hp == 1)
	run(1.6)
	g.damage(null, o, 1e6, "pure")
	ok("a tower's or a god's blow starts it too", not o.dead and not o.doomed.is_empty())

func _softening() -> void:
	var I: Dictionary = Data.HEROES.condamne.innate
	var c := _with_condamne()
	a.ranks.W = 0
	a.crowd = 0  # Augustine's own innate passive has a test of its own
	var bare := g.mitigate(j, a, 100, "phys")
	g.damage(c, a, 10, "phys", { atk = true })
	ok("any blow of Condamne's softens armor by 3%", absf(g.mitigate(j, a, 100, "phys") - 10000 / (100 + a.armor * 0.97)) < 0.01)
	ok("and the armor against magic", absf(g.mitigate(c, a, 100, "magic") - 10000 / (100 + a.mres * 0.97)) < 0.01)
	g.ignite(c, a, 10.0, 1.1, { key = "Q", paid = true })
	run(1.2)
	ok("each beat of her fire does it again", absf(a.shred - 0.09) < 0.001, a.shred)
	for i in 12:
		g.damage(c, a, 1, "magic", { burn = true, dot = true })
	ok("up to 24%", is_equal_approx(a.shred, I.most[0]), a.shred)
	g.melt(c, a, 0.5, 5)
	a.crowd = 0
	ok("on top of what Melt Armor takes", absf(g.mitigate(j, a, 100, "phys") - 10000 / (100 + a.armor * 0.5 * 0.76)) < 0.01)
	for at in [[7, 0.3], [13, 0.36]]:
		c.level = at[0]
		g.damage(c, a, 1, "magic", { burn = true, dot = true })
		ok("from level %d it goes on past that, still 3%% at a time" % at[0], is_equal_approx(a.shred, at[1] - 0.03), a.shred)
		for i in 4:
			g.damage(c, a, 1, "magic", { burn = true, dot = true })
		ok("up to %d%%" % roundi(at[1] * 100), is_equal_approx(a.shred, at[1]), a.shred)
	a.melt_t = 0
	g.damage(j, a, 10, "phys", { atk = true })
	run(I.time - 0.2)
	ok("it lasts 4 seconds from the last time she hurt him", a.shred_t > 0)
	run(0.3)
	a.crowd = 0
	ok("and then his armor is whole", is_equal_approx(g.mitigate(j, a, 100, "phys"), bare))
	g.damage(j, a, 10, "phys", { atk = true })
	ok("nobody else softens any", a.shred_t <= 0)

func _brush() -> void:
	fresh(6)
	var mid: Vector2 = GameMap.BRUSH_WILD.back()[0]
	var along := Vector2.from_angle(deg_to_rad(GameMap.BRUSH_WILD.back()[1]))
	var n := GameMap.brush_at(mid)
	ok("brush grows in the river, in sight of the middle of the map", n >= 0 and mid.distance_to(MID) < 900)
	var out := mid + along.orthogonal() * 330
	put(a, mid)
	put(j, out)
	g.stop(a)
	g.stop(j)
	run(0.2)
	ok("brush hides whoever is inside", a.brush == n and a.hidden[0] and not g.sees(0, a))
	ok("but they see out", g.sees(1, j))
	ok("a hidden hero cannot be locked on to", g.lock_target(j, a.pos) == null)
	a.revealed = 1.0
	ok("a reveal reaches into it", g.sees(0, a))
	a.revealed = 0
	g.use(a, "R", a.pos)
	ok("an ability gives you away at once", g.sees(0, a))
	run(Data.RULES.brush_stir + 0.2)
	ok("and only for a moment", not g.sees(0, a))
	put(j, mid + along * 110)
	run(0.2)
	ok("two in the same brush see each other", g.sees(0, a) and g.sees(1, j))
	var other := GameMap.brush_at(GameMap.brush_middle(n + 1 if n + 1 < GameMap.brush.size() else n - 1))
	ok("each strip is its own", other != n)
	_shop_ring()
	# towers and troops
	fresh(6)
	var tw: Unit = g.structs[0][1].tower1
	tw.dead = false
	a.pos = tw.pos + Vector2(300, 0)
	a.prev = a.pos
	put(j, GameMap.HOME[0])
	g.rehash()
	g._look()
	ok("a tower aims at a hero in the open", g.closest(tw, 700) == a)
	a.hidden[0] = true
	ok("and not at one it cannot see", g.closest(tw, 700) == null)
	_towers()
	var odd := 0
	for i in 3000:
		var p := Vector2(g.rng.randf(), g.rng.randf()) * (GameMap.SIZE - 60) + Vector2(30, 30)
		if (GameMap.brush_at(p) >= 0) != (GameMap.brush_at(GameMap.mir(p)) >= 0):
			odd += 1
	ok("both sides have the same brush", odd <= 3, str(odd))

## Each jungle shop stands in the open, inside an unbroken ring of brush, and nobody can be sure that it is safe.
func _shop_ring() -> void:
	for s in GameMap.SHOPS:
		var gaps := 0
		var parts := {}
		for i in 360:
			var n := GameMap.brush_at(s + Vector2.from_angle(deg_to_rad(i + 0.5)) * GameMap.SHOP_RING)
			gaps += int(n < 0)
			parts[n] = true
		ok("brush grows all the way round the shop", gaps == 0 and parts.size() == GameMap.RING_PARTS, "%d gaps" % gaps)
		ok("but not at the shop itself", GameMap.brush_at(s) < 0 and GameMap.brush_at(s + Vector2(0, 200)) < 0)
		var lurk: int = parts.keys()[0]
		var spot := GameMap.brush_middle(lurk)
		ok("the middle of each part is inside it", parts.keys().all(func(n): return GameMap.brush_at(GameMap.brush_middle(n)) == n))
		fresh(6)
		put(a, spot)
		for at: Vector2 in [s + (s - spot) * 1.8, s + (s - spot), s]:   # coming, walking in through the far side, and shopping
			put(j, at)
			g.stop(a)
			g.stop(j)
			run(0.2)
			ok("whoever waits in the ring goes unseen from %d away" % roundi(at.distance_to(spot)), not g.sees(0, a) and a.brush == lurk)
		ok("and sees the shopper", g.sees(1, j) and g.at_shop(j))

## Jacques beside his own side's tower of this kind, Augustine 300 away on its far side, and one of Augustine's troops nearer to it than he is.
func _at_tower(kind: String) -> Array:
	fresh(6)
	for h in [j, a]:
		h.max_hp = 9000
		h.hp = 9000
		h.regen = 0
	var tw: Unit = g.structs[0][1][kind]
	for u in g.near(tw.pos, 1500):
		if u.kind in ["troop", "neutral"]:
			u.dead = true
	put(j, tw.pos + Vector2(-200, 0))
	put(a, tw.pos + Vector2(420, 0))
	g._spawn_wave(1, 1)
	var t: Unit = null
	for u in g.units:
		if u.kind == "troop" and not u.dead:
			if t == null and u.team == 1:
				t = u
				put(t, tw.pos + Vector2(0, 260))
				t.max_hp = 9000
				t.hp = 9000
			else:
				u.dead = true
	g.rehash()
	g._look()
	run(0.4)
	return [tw, t]

func _towers() -> void:
	for kind in ["tower1", "tower2", "guardian"]:
		var s := _at_tower(kind)
		var tw: Unit = s[0]
		ok("%s starts on a troop" % kind, tw.target == s[1])
		g.damage(a, j, 10, "phys", { atk = true })
		ok("and turns on a hero who attacks an ally in its reach", tw.target == a)
		run(4)
		ok("and stays on them", tw.target == a)
		put(a, tw.pos + Vector2(900, 0))
		run(0.2)
		ok("until they leave its reach", tw.target == s[1])
	var s := _at_tower("tower2")
	g.damage(a, j, 10, "magic", { cast = { key = "Q", paid = true } })
	ok("an ability counts as well", s[0].target == a)
	s = _at_tower("tower2")
	g.damage(a, j, 10, "magic", { dot = true })
	ok("poison still working does not", s[0].target == s[1])
	g.damage(a, s[0], 10, "phys", { atk = true })
	ok("nor does hitting the tower", s[0].target == s[1])
	put(j, s[0].pos + Vector2(-900, 0))
	g.damage(a, j, 10, "phys", { atk = true })
	ok("nor an ally outside its reach", s[0].target == s[1])
	put(j, s[0].pos + Vector2(-200, 0))
	put(a, s[0].pos + Vector2(900, 0))
	g.damage(a, j, 10, "phys", { atk = true })
	ok("nor someone it cannot reach", s[0].target == s[1])

	# the beam
	s = _at_tower("tower2")
	var tw: Unit = s[0]
	s[1].dead = true
	a.armor = 0
	run(0.3)
	var took := []
	var last := [a.hp + a.owed]
	for i in 7:
		run(1)
		took.append(roundi(last[0] - a.hp - a.owed * 0))
		last[0] = a.hp
	ok("the second tower's beam grows while it stays on someone", took[1] > took[0] and took[2] > took[1] and took[3] > took[2], took)
	ok("and then holds", absf(took[6] - took[5]) < took[6] * 0.1, took)
	ok("and never shoots", g.projs.filter(func(p): return p.src == tw).is_empty())
	put(a, tw.pos + Vector2(900, 0))
	run(0.3)
	ok("it goes out when they leave", not tw.burning and tw.target == null)
	put(a, tw.pos + Vector2(420, 0))
	run(0.5)
	ok("and starts over when they come back", tw.burning and tw.heat < 0.15, tw.heat)

## Leshy and Jacques against Augustine, all level 6 and half hurt.
func _with_leshy() -> Unit:
	fresh(6)
	var l := g.add_hero("leshy", 0, "", 0)
	l.level = 6
	l.know(3)
	g.recalc(l)
	l.mana = l.max_mana
	put(l, a.pos + Vector2(-500, 0))
	put(j, l.pos + Vector2(0, 250))
	g.step()
	for h in [j, a, l]:
		h.regen = 0
		h.hp = h.max_hp * 0.5
	j.hp = j.max_hp * 0.3
	return l

func _leshy() -> void:
	var l := _with_leshy()
	var jh := j.hp
	var ah := a.hp
	g.use(l, "Q", a.pos)
	run(1)
	ok("rot poisons the first enemy it hits", a.poisons.size() == 1 and a.hp < ah, a.poisons.size())
	var mid := a.hp
	run(2)
	ok("the health drained goes to the most wounded ally", j.hp > jh and l.hp == l.max_hp * 0.5, [j.hp - jh, mid - a.hp])
	run(2)
	ok("and the poison ends after 4 s", a.poisons.is_empty())

	l = _with_leshy()
	put(a, l.pos + Vector2(700, 0))
	g.use(l, "W", j.pos + Vector2(40, 20))
	run(0.4)
	ok("a spore cloud goes to the one under the cursor", g.zones.size() == 1 and g.zones[0].host == j)
	put(j, a.pos + Vector2(-120, 0))
	jh = j.hp
	ah = a.hp
	run(1.2)
	ok("it follows them, heals allies and poisons enemies", g.zones[0].pos.distance_to(a.pos) < 130 and j.hp > jh and a.hp < ah and a.poisons.size() == 1)
	g.kill(j, null)
	run(0.1)
	ok("it stays where its carrier falls", g.zones.size() == 1 and g.zones[0].host == null)
	run(5)
	ok("and lasts 6 seconds", g.zones.is_empty())
	for who in ["himself", "an enemy", "a troop"]:
		l = _with_leshy()
		if who == "a troop":
			run(Data.RULES.first_wave + 2)
			put(l, GameMap.at(1, GameMap.lengths[1] / 2))
		var tg := l
		if who == "an enemy":
			tg = a
		elif who == "a troop":
			for u in g.units:
				if u.kind == "troop" and u.team == 0:
					tg = u
			put(tg, l.pos + Vector2(0, -300))
			g.rehash()
		g.use(l, "W", tg.pos)
		run(0.4)
		ok("it can go on " + who, tg != l and g.zones and g.zones[0].host == tg or who == "himself" and g.zones and g.zones[0].host == l)

	l = _with_leshy()
	var b := g.add_hero("jacques", 1, "", 0)
	put(b, a.pos + Vector2(150, 0))
	g.step()
	g.use(l, "E", a.pos)
	run(0.95)
	ok("roots pass through and hold everyone in the line", a.root > 0 and b.root > 0 and a.root_look == "roots", [a.root, b.root])
	var at := a.pos
	g.move(a, a.pos + Vector2(500, 0))
	run(0.3)
	ok("the held cannot walk", a.pos.distance_to(at) < 1)
	run(1.3)
	ok("for 1.25 seconds", a.root <= 0 and a.pos.distance_to(at) > 1)

	l = _with_leshy()
	b = g.add_hero("jacques", 1, "", 0)
	put(b, l.pos + Vector2(0, -300))
	g.step()
	b.regen = 0
	var bh := b.hp
	g.poison(l, a, 1.0, 20.0, { key = "Q", paid = true })
	jh = j.hp
	ah = a.hp
	g.use(l, "R", l.pos)
	run(3)
	ok("fungal bloom heals allies", j.hp > jh)
	ok("and hurts only the poisoned", a.hp < ah - 50 and b.hp == bh, [ah - a.hp, bh - b.hp])

	var sides := true
	var helpers := Data.HEROES.keys().filter(func(k): return Data.HEROES[k].has("support"))
	var met := {}
	for pick in Data.HEROES:
		for n in [1, 2, 4, 6]:
			for roll in 4:
				var both := Game.line_up(pick, n, roll)
				if both[0].size() != n or both[1].size() != n or both[0][0] != pick:
					sides = false
				if n > 1:
					var got: Array = both.map(func(s): return s.filter(func(k): return k in helpers))
					sides = sides and got[0].size() == 1 and got[1].size() == 1 and got[0] != got[1]
					if not pick in helpers:
						met[got[0][0]] = true
	ok("each side of two, four or six brings one support, and never the same one", sides)
	ok("and who stands by you changes from match to match", met.size() == helpers.size(), met)
	sides = true
	for pick in Data.HEROES:
		for roll in 5:
			for side in Game.line_up(pick, 4, roll):
				for k in Data.HEROES:
					sides = sides and side.count(k) <= 1
			sides = sides and Game.line_up(pick, 1, roll)[1][0] != pick
	ok("no side of four has the same hero twice, and you never meet yourself alone", sides)
	sides = true
	var apart := true
	var unlike := 0
	var fighters := Data.HEROES.size() - helpers.size()
	for pick in Data.HEROES:
		for roll in 5:
			var both := Game.line_up(pick, 6, roll)
			for k in Data.HEROES:
				var n: Array = both.map(func(s): return s.count(k))
				if k in helpers:
					sides = sides and n[0] + n[1] == 1
				elif fighters > 10:  # more than there is room for: nobody comes twice, and you are always there
					sides = sides and n[0] + n[1] <= 1 and (k != pick or n[0] == 1)
				else:
					sides = sides and n[0] + n[1] > 0 and maxi(n[0], n[1]) <= ceili(5.0 / fighters)
			unlike = maxi(unlike, both[0].filter(func(k): return not k in helpers and not k in both[1]).size())
			for team in 2:
				var post := Game.posts(team, 6)
				for i in 6:
					for n in i:
						apart = apart and (both[team][i] != both[team][n] or post[i] != post[n])
	ok("and the two of a kind start in different lanes", apart)
	ok("six a side means everyone plays if there is room, nobody twice before that, and the sides share as many fighters as they can", sides and unlike <= maxi(0, fighters - 5), unlike)
	for team in 2:
		var lanes := Game.posts(team, 6)
		ok("six watch every lane, two in each middle one", [0, 1, 2, 3].map(func(x): return lanes.count(x)) == [1, 2, 2, 1], lanes)
	var right := true
	apart = true
	for n in [1, 2, 4, 6]:
		for lane in GameMap.LANES:
			var us := Game.posts(0, n, lane)
			var them := Game.posts(1, n, lane)
			right = right and us.size() == n and them.size() == n and us[0] == lane and lane in them
			right = right and (n < 4 or 1 in us and 2 in us and 1 in them and 2 in them) and (n < 6 or [us, them].all(func(p): return [0, 1, 2, 3].map(func(x): return p.count(x)) == [1, 2, 2, 1]))
			for pick in Data.HEROES:
				for roll in 5:
					var both := Game.line_up(pick, n, roll)
					for i in n:
						for o in i:
							apart = apart and (both[0][i] != both[0][o] or us[i] != us[o]) and (both[1][i] != both[1][o] or them[i] != them[o])
	ok("you start in the lane you chose with someone against you, and with six there are two in each middle lane", right)
	ok("and the two of a kind still start apart", apart)
	for lane in GameMap.LANES:
		var list := []
		for team in 2:
			for i in 6:
				list.append({ id = Game.line_up("augustine", 6)[team][i], team = team, bot = "normal" if team or i else "", post = Game.posts(team, 6, lane)[i] })
		var match_ := Game.new(list, 3)
		for i in 35 * 30:
			match_.step()
		var off := match_.heroes.slice(1).filter(func(h): return h.lane != h.post)
		ok("everybody goes to the lane they were shown in", off.is_empty(), off.map(func(h): return h.name))
		ok("the healer is in a middle lane, yours if you chose one", GameMap.nearest_lane(match_.heroes[1].pos) == (lane if lane in [1, 2] else 1), GameMap.nearest_lane(match_.heroes[1].pos))
		match_.heroes[0].pos = GameMap.at(lane, GameMap.lengths[lane] * 0.3)
		for i in 15 * 30:
			match_.step()
		var near: bool = match_.heroes[1].pos.distance_to(match_.heroes[0].pos) < 900
		ok("and stays near you there, but does not follow you to an outer one", near == (lane in [1, 2]), match_.heroes[1].pos.distance_to(match_.heroes[0].pos))

## Half the bounty for the final blow, the other half shared evenly by all who took part.
func _bounty() -> void:
	var worth: float = Data.RULES.bounty + 6 * Data.RULES.bounty_per_level
	var l := _with_leshy()
	var had := [j.earned, l.earned]
	g.damage(j, a, 10, "pure")
	g.kill(a, j)
	ok("a kill alone pays the whole bounty", absf(j.earned - had[0] - worth) < 0.01 and l.earned == had[1] and l.assists == 0, [j.earned - had[0], worth])

	l = _with_leshy()
	had = [j.earned, l.earned]
	g.damage(l, a, 10, "pure")
	g.kill(a, j)
	ok("with one helper it splits 75 to 25", absf(j.earned - had[0] - worth * 0.75) < 0.01 and absf(l.earned - had[1] - worth * 0.25) < 0.01 and l.assists == 1 and j.kills == 1, [j.earned - had[0], l.earned - had[1]])

	l = _with_leshy()
	var b := g.add_hero("augustine", 0, "", 0)
	had = [j.earned, l.earned, b.earned]
	g.damage(j, a, 10, "pure")
	g.damage(b, a, 10, "pure")
	g.mend(l, j, 20)
	g.kill(a, j)
	var got := [j.earned - had[0], l.earned - had[1], b.earned - had[2]]
	ok("healing a fighter counts, and two helpers get a sixth each", absf(got[0] - worth * 2 / 3) < 0.01 and absf(got[1] - worth / 6) < 0.01 and absf(got[2] - worth / 6) < 0.01, got)

	l = _with_leshy()
	had = [j.earned, l.earned]
	put(l, GameMap.HOME[0])
	g.mend(l, l, 20)
	g.kill(a, j)
	ok("healing only himself does not", l.earned == had[1])

	l = _with_leshy()
	g.damage(l, a, 10, "pure")
	put(a, GameMap.HOME[1])
	run(10.2)
	g.kill(a, j)
	ok("nor does a fight more than 10 s ago", l.assists == 0 and j.kills == 1)

	l = _with_leshy()
	b = g.add_hero("augustine", 0, "", 0)
	b.level = 6
	b.know(3)
	g.recalc(b)
	b.mana = b.max_mana
	put(b, j.pos + Vector2(0, 100))
	g.step()
	g.damage(j, a, 10, "pure")
	g.use(b, "R", b.pos)
	run(0.6)
	g.kill(a, j)
	ok("rallying a fighter counts", b.assists == 1, b.assists)

## Kratt for the Pantheon against Augustine, both level 6.
func _with_kratt() -> Unit:
	fresh(6)
	var k := g.add_hero("kratt", 0, "", 0)
	k.level = 6
	k.know(3)
	g.recalc(k)
	k.hp = k.max_hp
	k.mana = k.max_mana
	put(k, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, k.pos + Vector2(310, 0))
	g.stop(a)
	a.regen = 0
	run(0.1)
	return k

func _kratt() -> void:
	var K := Data.KRATT
	var k := _with_kratt()
	var full := a.hp
	g.use(k, "Q", a.pos)
	run(0.7)
	var tip := full - a.hp
	k = _with_kratt()
	put(a, k.pos + Vector2(120, 0))
	g.use(k, "Q", a.pos)
	run(0.7)
	ok("the scythe's tip hurts most", tip > 0 and absf((full - a.hp) / tip - K.near) < 0.02, [tip, full - a.hp])
	k = _with_kratt()
	put(a, k.pos + Vector2(-200, 0))
	g.use(k, "Q", k.pos + Vector2(300, 0))
	run(0.7)
	ok("and misses behind him", a.hp == full)

	# on the wind
	var had := 0.0
	k = _with_kratt()
	put(a, k.pos + Vector2(700, 0))
	run(0.2)
	ok("in the open he is seen", g.sees(1, k))
	var ms := g.speed(k)
	g.use(k, "W", k.pos)
	run(K.fade_time * 0.5)
	ok("halfway through fading he is still seen", k.veil > 0 and g.sees(1, k))
	ok("and has half the speed", absf(g.speed(k) / ms - 1 - K.stalk_speed * 0.5) < 0.03, g.speed(k) / ms)
	run(K.fade_time * 0.5 + 0.2)
	ok("once faded he is not", k.veil > 0 and not g.sees(1, k))
	ok("and he is faster", absf(g.speed(k) / ms - 1 - K.stalk_speed) < 0.01)
	put(a, k.pos + Vector2(K.seen_from - 30, 0))
	run(0.2)
	ok("an enemy close by sees him", g.sees(1, k) and k.veil > 0)
	put(a, k.pos + Vector2(700, 0))
	run(0.2)
	ok("until they part again", not g.sees(1, k))
	k.revealed = 1
	ok("a reveal beats it", g.sees(1, k))
	run(K.stalk_time - 1.2)
	ok("it lasts nearly 8 seconds more", k.hid >= 1)
	run(1.0)
	ok("and then ends", k.veil <= 0 and g.sees(1, k) and g.speed(k) == ms)
	for what in ["hitting someone", "casting", "being hit"]:
		k = _with_kratt()
		g.use(k, "W", k.pos)
		run(K.fade_time * 0.8)
		var got := k.hid
		match what:
			"hitting someone":
				put(a, k.pos + Vector2(200, 0))
				g.attack(k, a)
				run(0.5)
			"casting": g.use(k, "E", a.pos)
			"being hit": g.damage(a, k, 10, "phys")
		ok(what + " before he has faded cancels it", got > 0.6 and k.hid == 0 and k.veil <= 0 and g.speed(k) == ms, [got, k.hid, k.veil])
		ok("with no faster attacks", k.haste <= 0)
	k = _with_kratt()
	g.use(k, "W", k.pos)
	run(K.fade_time * 0.8)
	g.damage(a, k, 10, "magic", { dot = true })
	ok("a burn only starts the fade over", k.hid == 0 and k.veil > 0)
	put(a, k.pos + Vector2(700, 0))
	run(K.fade_time + 0.2)
	ok("and then he gets there", k.hid >= 1 and not g.sees(1, k))
	k = _with_kratt()
	g.use(k, "W", k.pos)
	run(K.fade_time + 0.3)
	g.damage(a, k, 10, "magic", { dot = true })
	ok("a burn does not give him away once he has faded", k.hid >= 1)
	for what in ["hitting someone", "casting", "being hit"]:
		k = _with_kratt()
		g.use(k, "W", k.pos)
		run(K.fade_time + 0.3)
		var was := k.hid >= 1
		match what:
			"hitting someone":
				put(a, k.pos + Vector2(200, 0))
				g.attack(k, a)
				run(0.4)
			"casting": g.use(k, "E", a.pos)
			"being hit": g.damage(a, k, 10, "phys")
		ok(what + " ends it early, speed and all", was and k.veil <= 0 and g.speed(k) == ms and g.sees(1, k))
		ok("and he attacks faster from then on", k.haste > K.haste_time - 0.5)
	for quick in [false, true]:
		k = _with_kratt()
		put(a, k.pos + Vector2(200, 0))
		k.haste = 9.0 if quick else 0.0
		k.haste_by = g.num(k, "W", "haste")
		g.attack(k, a)
		var blows := 0
		for i in 240:
			g.events.clear()
			g.step()
			blows += g.events.filter(func(e): return e.k == "atk" and e.id == k.id).size()
		had = blows / had if quick else float(blows)
	ok("by about 40%", had > 1.25 and had < 1.55, had)

	# the wind that draws
	k = _with_kratt()
	put(a, k.pos + Vector2(620, 0))
	put(j, k.pos + Vector2(430, 30))
	var b := g.add_hero("jacques", 1, "", 0)
	put(b, k.pos + Vector2(480, 0))
	g.step()
	a.cast = { key = "Q", lock = null, t = 5.0, dur = 5.0, dir = 0.0, to = a.pos }
	g.use(k, "E", a.pos)
	var held := false
	for i in 40:
		g.step()
		held = held or (a.drag and not g.can_act(a))
	ok("the gust drags everyone in the line to him", a.pos.distance_to(k.pos) < 300 and b.pos.distance_to(k.pos) < 300 and a.pos.distance_to(k.pos) > 200, [a.pos.distance_to(k.pos), b.pos.distance_to(k.pos)])
	ok("but not his friends", j.pos.distance_to(k.pos) > 420)
	ok("breaks off what they were doing, and they cannot act on the way", a.cast.is_empty() and held)
	ok("then lets go", a.drag.is_empty() and g.can_act(a))

	# the storm
	k = _with_kratt()
	put(a, k.pos + Vector2(420, 0))
	full = a.hp
	had = k.hp
	g.use(k, "R", k.pos)
	run(0.3)
	ok("the storm starts a moment after the key", not k.whirl.is_empty())
	a.cast = { key = "Q", lock = null, t = 5.0, dur = 5.0, dir = 0.0, to = a.pos }
	g.damage(a, k, 500, "phys")
	g.poison(a, k, 50, 3, { key = "Q", paid = true })
	ok("nothing hurts him in it", k.hp >= had and k.poisons.is_empty())
	ok("and nobody can pick him", g.lock_target(a, k.pos) != k and g.closest(a, 900) != k)
	g.projs.append({ homing = k, pos = a.pos, sp = 900.0, dmg = 200.0, crit = false, src = a, team = 1, r = 6.0, look = "ball", a = 0.0, done = false, splash = 0.0 })
	run(1)
	ok("a shot on its way loses him", k.hp >= had and g.projs.is_empty())
	ok("it interrupts", a.cast.is_empty())
	ok("draws people in and cuts them", a.pos.distance_to(k.pos) < 330 and a.hp < full, [a.pos.distance_to(k.pos), full - a.hp])
	run(1.4)
	ok("and it blows out", k.whirl.is_empty() and g.can_act(k))
	g.damage(a, k, 50, "phys")
	ok("then he can be hurt again", k.hp < k.max_hp)

## Condamne for the Pantheon against Augustine, both level 6. Nothing heals, so that what burns can be counted.
func _with_condamne(far := 400.0) -> Unit:
	fresh(6)
	var c := g.add_hero("condamne", 0, "", 0)
	c.level = 6
	c.know(3)
	g.recalc(c)
	c.hp = c.max_hp
	c.mana = c.max_mana
	put(c, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, c.pos + Vector2(far, 0))
	g.stop(a)
	a.regen = 0
	run(0.1)
	return c

func _condamne() -> void:
	var K := Data.CONDAMNE
	var A: Dictionary = Data.HEROES.condamne.abilities
	var c := _with_condamne()
	var full := a.hp
	var at := a.pos
	g.use(c, "Q", at)
	run(A.Q.cast + K.flight - 0.1)
	ok("the firebrand is in the air first", a.hp == full and a.fire.is_empty())
	run(0.2)
	ok("then it bursts and sets him alight", a.hp < full and not a.fire.is_empty() and c.landed == 1)
	var burst := a.hp
	run(1.6)
	ok("the ground burns whoever stands on it", a.hp < burst - 20, burst - a.hp)
	put(a, at + Vector2(600, 0))
	run(K.linger + 0.1)
	ok("he burns on for a moment after stepping out", a.fire.is_empty())
	burst = a.hp - a.owed  # what he has put off still drains
	run(1)
	ok("and then it stops", a.hp - a.owed > burst - 1, [burst, a.hp - a.owed])
	c = _with_condamne()
	g.use(c, "Q", a.pos)
	run(0.3)
	put(a, a.pos + Vector2(0, A.Q.w + a.r + 5))
	run(0.6)
	ok("stepping out of the circle in time saves him", a.hp == full and c.landed == 0)
	put(a, at)
	run(K.cinders_time)
	ok("and the ground goes out after 3 seconds", g.zones.is_empty())

	c = _with_condamne()
	var cast := { key = "Q", paid = true }
	g.ignite(c, a, 40.0, 1.0, cast)
	g.ignite(c, a, 10.0, 3.0, cast)
	ok("two flames do not add up: the stronger one counts", a.fire.dps == 40.0 and a.fire.t == 3.0)
	a.stun = 1.0
	j.hp = j.max_hp
	g.ignite(c, j, 40.0, 1.0, cast)
	ok("only enemies are ever caught in her fires", g._caught(c.pos, 2000, 0).all(func(u): return u.team != 0))

	c = _with_condamne(350)
	a.crowd = 0
	var bare := g.mitigate(c, a, 100, "phys")
	g.use(c, "W", a.pos)
	run(0.7)
	ok("the sheet of flame melts 25% of his armor", a.melt_t > 4 and a.melt == A.W.melt[2])
	a.shred_t = 0  # their innate passives have tests of their own
	a.crowd = 0
	ok("so everyone's blows bite deeper", g.mitigate(j, a, 100, "phys") > bare and absf(g.mitigate(c, a, 100, "phys") - 10000 / (100 + a.armor * 0.75)) < 0.01)
	ok("and so does magic", absf(g.mitigate(c, a, 100, "magic") - 10000 / (100 + a.mres * 0.75)) < 0.01)
	run(5)
	a.crowd = 0
	ok("for 5 seconds", absf(g.mitigate(c, a, 100, "phys") - bare) < 0.01)
	c = _with_condamne(350)
	g.ignite(c, a, 10.0, 2.0, cast)
	g.use(c, "W", a.pos)
	run(0.7)
	ok("45% from someone already on fire", a.melt == A.W.melt_hot[2])
	g.melt(c, a, A.W.melt[2], 5)
	ok("which a weaker one cannot undo", a.melt == A.W.melt_hot[2])
	c = _with_condamne(-300)
	g.use(c, "W", c.pos + Vector2(300, 0))
	run(0.7)
	ok("it misses behind her", a.hp == full and a.melt_t <= 0)

	c = _with_condamne(500)
	g.use(c, "E", c.pos + Vector2(300, 0))
	run(0.5)
	var wall: Dictionary = g.zones.filter(func(z): return z.look == "wall")[0]
	ok("the wall stands across her aim, and hurts nobody beside it", absf(wall.ends[0].x - wall.ends[1].x) < 1 and absf(wall.ends[0].distance_to(wall.ends[1]) - A.E.w) < 1 and a.hp == full)
	g.move(a, c.pos)
	run(0.7)
	ok("crossing it burns and slows him", a.fire and a.slow_t > 0 and a.slow == A.E.slow[2] and a.hp < full, a.slow)

	c = _with_condamne(800)
	g.use(c, "R", a.pos)
	run(A.R.cast + K.pyre_wait - 0.1)
	ok("the pyre warns first", a.hp == full and g.zones[0].look == "omen")
	run(0.2)
	var struck := full - a.hp
	ok("then it erupts for heavy damage", struck > 100 and g.zones[0].look == "pyre", struck)
	run(K.pyre_time)
	ok("and burns out after 4 seconds", not g.zones.any(func(z): return z.look == "pyre"))

	c = _with_condamne()
	var k := g.add_hero("kratt", 1, "", 0)
	k.know(3)
	put(k, c.pos + Vector2(300, 0))
	g.step()
	k.whirl = { t = 1.0, beat = 9.0, cast = cast, dmg = 0.0 }
	var kh := k.hp
	g.use(c, "Q", k.pos)
	run(0.8)
	ok("fire cannot touch Kratt inside his storm", k.fire.is_empty() and k.hp == kh)


func _with_osman(far := 400.0) -> Unit:
	fresh(6)
	var o := g.add_hero("osman", 0, "", 0)
	o.level = 9
	o.know(5)
	g.recalc(o)
	o.hp = o.max_hp
	o.mana = o.max_mana
	put(o, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, o.pos + Vector2(far, 0))
	g.stop(a)
	a.regen = 0
	run(0.1)
	return o

func _dead(of: Unit) -> Array:
	return g.units.filter(func(u): return u.sub == "risen" and u.maker == of and not u.dead)

func _osman() -> void:
	var K := Data.OSMAN
	var A: Dictionary = Data.HEROES.osman.abilities
	# War Drums
	var o := _with_osman()
	var calm := Game.might(o)
	g.attack(o, a)
	run(6, func(): a.hp = a.max_hp)
	ok("fighting a hero makes Osman stronger", o.fervor > 0.4 and o.fervor < 0.55 and Game.might(o) > calm * 1.1, o.fervor)
	var hits := [0, 0]
	run(2, func(): a.hp = a.max_hp)
	run(7, func(): a.hp = a.max_hp)
	ok("to full strength after 12 seconds", o.fervor == 1.0 and absf(Game.might(o) / calm - 1 - A.W.war[4]) < 0.001, o.fervor)
	g.stop(o)
	run(K.hold + K.fade / 2)
	ok("it fades once he leaves the fight", o.fervor > 0.3 and o.fervor < 0.7, o.fervor)
	run(K.fade)
	ok("and is gone a few seconds later", o.fervor == 0.0 and Game.might(o) == calm)
	g.damage(a, o, 10, "phys", { atk = true })
	run(1)
	ok("being hit counts as fighting", o.fervor > 0)
	g.kill(o, a)
	ok("death ends it", o.dead and o.fervor == 0.0)

	# Dead Men's Volley
	o = _with_osman()
	var full := a.hp
	g.use(o, "Q", a.pos)
	run(A.Q.cast + 0.05)
	g.stop(o)
	run(K.rain * 0.7)
	ok("the arrows are in the air first, and the circle is there to see", a.hp == full and g.zones.size() == 1 and g.zones[0].look == "rain" and g.zones[0].r == A.Q.w[4])
	run(0.4)
	ok("then they come down on him, once", o.landed == 1 and a.hp < full - 50 and g.zones.is_empty(), full - a.hp)
	put(o, o.pos - Vector2(1500, 0))  # out of bowshot
	g.projs.clear()
	g.events.clear()
	run(1)
	ok("and that is all", g.events.filter(func(e): return e.k == "hit" and e.id == a.id).is_empty())
	o = _with_osman()
	put(a, o.pos + Vector2(400, A.Q.w[4] + a.r - 6))
	g.use(o, "Q", o.pos + Vector2(400, 0))
	run(1.2)
	ok("a body is hit once its edge is inside", a.hp < full)
	for rank in [1, 5]:
		o = _with_osman()
		o.ranks.Q = rank
		put(a, o.pos + Vector2(400, 200))
		g.use(o, "Q", o.pos + Vector2(400, 0))
		run(A.Q.cast + 0.1)
		ok("rank %d brings %d archers" % [rank, rank + 1], g.zones[0].archers == rank + 1 and Risen.places(g.zones[0].archers).size() == rank + 1)
		run(1)
		ok("and their circle %s this far" % ("does not reach" if rank == 1 else "reaches"), (a.hp < full) == (rank == 5), full - a.hp)
	o = _with_osman()
	g.use(o, "Q", a.pos)
	run(A.Q.cast + 0.05)
	g.move(a, a.pos + Vector2(600, 0))
	put(a, a.pos + Vector2(A.Q.w[4] + 60, 0))
	run(1)
	ok("whoever gets out of the circle is safe", a.hp == full and o.landed == 0)

	# Raise Swordsmen
	for rank in 5:
		o = _with_osman()
		o.ranks.E = rank + 1
		g.use(o, "E", o.pos + Vector2(200, 300))
		run(A.E.cast + 0.1)
		var men := _dead(o)
		ok("rank %d raises %d" % [rank + 1, A.E.men[rank]], men.size() == A.E.men[rank] and men[0].max_hp == A.E.dead_hp[rank], men.size())
		if rank:
			ok("each stronger together than the last rank's, weaker alone", A.E.dead_hp[rank] < A.E.dead_hp[rank - 1] and A.E.dead_hp[rank] * A.E.men[rank] > A.E.dead_hp[rank - 1] * A.E.men[rank - 1])
	o = _with_osman()
	o.ranks.E = 1
	g.use(o, "E", a.pos)
	run(A.E.cast + 0.1)
	var up := _dead(o)
	ok("a swordsman comes up under the enemy", up.size() == 1 and a.hp < full and a.slow_t > 0 and o.landed == 1)
	g.stop(o)
	put(o, o.pos - Vector2(400, 0))
	var after := a.hp
	run(0.4)
	ok("he does nothing until he is out of the ground", up[0].rise > 0 and a.hp > after - 12, after - a.hp)  # some of the blow from below reaches Augustine late
	run(3)
	ok("then he fights", a.hp < after - 20, after - a.hp)
	ok("but his blows do not keep Osman's drums going", o.fervor == 0, o.fervor)
	put(a, GameMap.HOME[1])
	g.stop(a)
	run(1)
	ok("left alone he goes back to Osman", up[0].pos.distance_to(o.pos) < 560)
	run(K.dead_time)
	ok("and falls apart after 10 seconds", _dead(o).is_empty())
	o = _with_osman()
	var s := g.raise(o, o.pos + Vector2(200, 0), 0, 10.0)
	var kin := g.raise(o, o.pos + Vector2(200, 60), 0, 10.0)
	put(a, o.pos + Vector2(200, 300))
	run(K.rise + 0.1)
	j.pos = o.pos + Vector2(-60, 0)
	var foe2 := g.add_hero("jacques", 1, "", 0)
	put(foe2, o.pos + Vector2(500, 0))
	g.attack(o, foe2)
	run(0.2)
	ok("he goes for whoever Osman attacks", s.target == foe2 and kin.target == foe2)
	s.hp = 1
	g.attack(j, s)
	ok("nobody can deny him", j.target != s and not g.one_hit(j, s))
	var gold := a.offerings
	g.kill(s, a)
	ok("the enemies near share a little gold for him", roundi(a.offerings - gold) == Data.DEAD.pay / 2, a.offerings - gold)

	# Banner of the Dead
	o = _with_osman(700)
	g.use(o, "R", o.pos + Vector2(500, 0))
	run(A.R.cast + 0.1)
	var b: Unit = g.units.filter(func(u): return u.sub == "banner")[0]
	ok("the banner raises two at once", _dead(o).size() == K.first and b.life > 11)
	run(0.3)
	ok("and slows enemies near it", a.slow == A.R.slow[o.ranks.R - 1] and a.slow_t > 0)
	var held := o.pos
	put(o, GameMap.HOME[0])
	a.immune = 99
	run(K.every * 3)
	ok("then one more every 2 seconds", _dead(o).size() == K.first + 3, _dead(o).size())
	ok("nobody had to die for it", o.pos != held and a.deaths == 0)
	var whole := b.hp
	g.damage(a, b, 100, "phys", { cast = { key = "Q", paid = true } })
	g.damage(null, b, 100, "phys")
	g.damage(g.structs[1][1].tower1, b, 100, "phys", { atk = true })
	ok("abilities, troops and towers cannot hurt it", b.hp == whole)
	put(a, b.pos + Vector2(120, 0))
	g.attack(a, b)
	run(1)
	ok("an enemy hero can", b.hp < whole)
	g.damage(a, b, 1e6, "phys", { atk = true })
	ok("its dead fall with it", b.dead and _dead(o).is_empty())
	run(0.1)
	ok("and nothing is left standing", not g.units.any(func(u): return u.sub == "banner"))
	o = _with_osman(900)
	g.use(o, "R", o.pos + Vector2(300, 0))
	run(A.R.cast + K.banner_time + 0.2)
	ok("it comes down by itself after 12 seconds", not g.units.any(func(u): return u.sub in ["banner", "risen"]))

## Corvino with every ability learned, in the middle of a lane, and Augustine that far in front of him.
func _with_corvino(far := 400.0, level := 9) -> Unit:
	fresh(6)
	var v := g.add_hero("corvino", 0, "", 0)
	v.level = level
	v.know(5)
	g.recalc(v)
	v.hp = v.max_hp
	v.mana = v.max_mana
	put(v, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, v.pos + Vector2(far, 0))
	g.stop(a)
	a.regen = 0
	run(0.1)
	g.events.clear()
	return v

## Another enemy there, out of the fight.
func _foe(id: String, p: Vector2) -> Unit:
	var h := g.add_hero(id, 1, "", 0)
	put(h, p)
	h.regen = 0
	return h

## A pikeman there who stays where he is put.
func _troop(team: int, p: Vector2) -> Unit:
	var u := Unit.new()
	u.kind = "troop"
	u.sub = "pike"
	u.team = team
	u.lane = 1
	u.pos = p
	u.hp = 440
	u.max_hp = 440
	u.armor = 8
	g.add(u)
	g.rehash()
	return u

func _shots() -> Array:
	return g.events.filter(func(e): return e.k == "atk" and e.sub == "corvino")

func _bounces() -> Array:
	return g.events.filter(func(e): return e.k == "bounce")

func _with_kalthoff(far := 400.0, level := 9) -> Unit:
	fresh(6)
	var k := g.add_hero("kalthoff", 0, "", 0)
	k.level = level
	k.know(5)
	g.recalc(k)
	k.hp = k.max_hp
	k.mana = k.max_mana
	put(k, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, k.pos + Vector2(far, 0))
	g.stop(a)
	a.regen = 0
	run(0.1)
	g.events.clear()
	return k

func _told(k: String) -> Array:
	return g.events.filter(func(e): return e.k == k)

func _kalthoff() -> void:
	var K := Data.KALTHOFF
	var A: Dictionary = Data.HEROES.kalthoff.abilities
	var his := func(e): return e.sub == "kalthoff"
	# Never Reloads
	var k := _with_kalthoff(200)
	g.attack(k, a)
	run(0.4)
	var shots: int = _told("atk").filter(his).size()
	g.events.clear()
	var at := k.pos
	g.move(k, k.pos + Vector2(0, 900))
	run(1.2)
	ok("Kalthoff shoots while he walks", shots == 1 and k.pos.distance_to(at) > 300 and _told("atk").filter(his).size() == 1 and k.aims, [shots, _told("atk").filter(his).size(), k.pos.distance_to(at)])
	var e: Dictionary = _told("atk").filter(his)[0]
	ok("toward them, not where he is going", absf(angle_difference(e.a, (a.pos - k.pos).angle())) < 0.3 and absf(angle_difference(k.face, PI / 2)) < 0.2, [e.a, k.face])
	var did := [0.0, 0.0]
	for walks in 2:
		for level in [1, 7, 13]:
			k = _with_kalthoff(300, level)
			a.ranks.W = 0
			var hp := a.hp
			g.attack(k, a)
			if walks:
				g.move(k, k.pos + Vector2(0, 900))
			run(0.5)
			did[walks] = (hp - a.hp) / g.mitigate(k, a, k.dmg, "phys")
			if walks:
				ok("those shots do less, and less so as he grows", absf(did[1] - { 1: 0.6, 7: 0.75, 13: 0.9 }[level]) < 0.02, [level, did])
			else:
				ok("standing still they do it all", absf(did[0] - 1) < 0.02, did)
	k = _with_kalthoff(300)
	g.move(k, k.pos + Vector2(0, 900))
	run(1.0)
	ok("he shoots at nobody he was not told to", _told("atk").filter(his).is_empty() and not k.aims)
	k = _with_kalthoff(300)
	g.attack(k, a)
	run(0.3)
	g.move(k, k.pos - Vector2(900, 0))
	run(2.4)
	ok("once they are out of range he stops", not k.aims and k.pos.distance_to(a.pos) > A.Q.range and k.mark == a, k.pos.distance_to(a.pos))
	run(K.forget)
	ok("and a while later he has forgotten them", k.mark == null)
	k = _with_kalthoff(300)
	g.attack(k, a)
	run(0.3)
	g.stop(k)
	g.move(k, k.pos + Vector2(0, 900))
	g.events.clear()
	run(1.2)
	ok("stopping makes him forget at once", _told("atk").filter(his).is_empty())

	# Rapid Fire
	for rank in 5:
		k = _with_kalthoff()
		k.ranks.Q = rank + 1
		ok("rapid fire is used on whoever is there", g.use(k, "Q", a.pos + Vector2(50, 50)))
		run(1.4)
		if _told("rapid").size() != A.Q.shots[rank]:
			ok("as many shots as its rank says", false, [rank, _told("rapid").size()])
	ok("four shots at first and eight at last", _told("rapid").size() == 8 and A.Q.shots[0] == 4)
	k = _with_kalthoff()
	a.ranks.W = 0
	var full := a.hp
	g.use(k, "Q", a.pos)
	run(1.6)
	ok("each of them hurts as it says", absf((full - a.hp) / (8 * g.mitigate(k, a, g.worth(k, "Q"), "phys")) - 1) < 0.03, full - a.hp)
	k = _with_kalthoff()
	g.use(k, "Q", a.pos)
	run(0.25)
	at = k.pos
	g.move(k, k.pos + Vector2(0, 600))
	run(0.7)
	ok("he can walk while he empties them", k.pos.distance_to(at) > 150 and _told("rapid").size() == 8, [k.pos.distance_to(at), _told("rapid").size()])
	k = _with_kalthoff()
	g.use(k, "Q", a.pos)
	run(0.35)
	k.stun = 0.5
	run(0.6)
	ok("a stun cuts it short", _told("rapid").size() < 5 and k.burst.is_empty(), _told("rapid").size())
	k = _with_kalthoff(1200)
	ok("with nobody in reach it stays ready", not g.use(k, "Q", a.pos) and k.cd.Q <= 0)
	var pike := _troop(1, k.pos + Vector2(200, 200))
	ok("a troop will do when the cursor is on it", g.single_out(k, pike.pos, A.Q.range) == pike)
	put(a, k.pos + Vector2(350, 200))
	g.rehash()
	run(0.1)
	ok("but a hero close by comes first", g.single_out(k, pike.pos + Vector2(60, 0), A.Q.range) == a)

	# Clockwork Turret
	k = _with_kalthoff(900)
	g.use(k, "W", k.pos + Vector2(300, 0))
	run(0.5)
	var t: Unit = g.turrets(k)[0]
	ok("a turret stands where he put it", t.pos.distance_to(k.pos + Vector2(300, 0)) < 5 and t.maker == k and t.team == 0)
	put(a, t.pos + Vector2(400, 0))
	g.events.clear()
	run(0.4)
	ok("it needs a moment before it can shoot", _told("atk").is_empty() and t.rise > 0)
	run(1.0)
	ok("then it shoots whoever is near", _told("atk").any(func(x): return x.sub == "turret") and t.target == a)
	var health := a.hp
	run(1.5)
	ok("and hurts them in his name", a.hp < health and a.last_hero == k)
	var hp2 := t.hp
	g.attack(a, t)
	put(a, t.pos + Vector2(90, 0))
	run(1.5)
	ok("an enemy hero can attack it", t.hp < hp2, [hp2, t.hp])
	at = t.pos
	g.use(a, "E", t.pos - Vector2(200, 0))
	run(0.8)
	ok("but not carry it off", t.dead or t.pos == at, t.pos)
	k = _with_kalthoff(900)
	g.use(k, "W", k.pos + Vector2(200, 0))
	run(1.6)
	t = g.turrets(k)[0]
	pike = _troop(1, t.pos + Vector2(100, 100))
	var far := _troop(1, t.pos + Vector2(200, -200))
	run(0.3)
	ok("the nearest comes first", t.target == pike)
	g.attack(k, far)
	run(0.3)
	ok("unless he is shooting at someone else", t.target == far)
	t.life = 0.05
	run(0.2)
	ok("after 30 seconds it falls apart, and nobody is paid for it", t.dead and g.turrets(k).is_empty() and K.turret_time == 30)
	for rank in 5:
		k = _with_kalthoff(900)
		k.ranks.W = rank + 1
		for i in 4:
			k.cd.W = 0
			k.mana = k.max_mana
			g.use(k, "W", k.pos + Vector2.from_angle(i * 1.5) * 250)
			run(0.5)
		var up: int = g.turrets(k).size()
		if up != A.W.guns[rank]:
			ok("as many turrets as its rank says", false, [rank, up])
		if rank == 4:
			ok("one turret at first and three at last, the oldest gives way", up == 3 and A.W.guns[0] == 1 and g.turrets(k).all(func(u): return u.pos.distance_to(k.pos + Vector2(250, 0)) > 20), up)
	k = _with_kalthoff(900)
	g.use(k, "W", k.pos + Vector2(200, 0))
	run(1.5)
	t = g.turrets(k)[0]
	at = t.pos
	_troop(0, t.pos + Vector2(4, 0))
	_troop(1, t.pos - Vector2(4, 3))
	run(1.0)
	ok("troops walk round it", t.pos == at)
	g.kill(t, a)
	ok("whoever breaks one is paid a little", _told("coin").any(func(x): return x.id == a.id and x.n == Data.TURRET.pay))

	# Powder Keg
	k = _with_kalthoff(500)
	var was := a.hp
	var from := a.pos
	g.use(k, "E", a.pos - Vector2(60, 0))
	run(0.25 + K.flight + 0.1)
	ok("the keg hurts them", a.hp < was, was - a.hp)
	ok("and they are helpless while they fly", a.stun > 0 and not a.shove.is_empty())
	run(K.fly + 0.1)
	ok("they land further off, and are free again", a.pos.distance_to(from) > K.knock * 0.8 and a.pos.distance_to(from) < K.knock * 1.1 and a.pos.x > from.x and a.stun <= 0 and a.shove.is_empty(), [a.pos - from, a.stun])
	k = _with_kalthoff(500)
	from = a.pos
	g.use(k, "E", a.pos + Vector2(60, 0))
	run(1.3)
	ok("it throws them the other way from behind", a.pos.x < from.x - 150, a.pos - from)
	k = _with_kalthoff(500)
	from = a.pos
	g.use(k, "E", a.pos + Vector2(0, A.E.w + a.r + 20))
	run(1.3)
	ok("and nobody outside its circle", a.pos.distance_to(from) < 1)
	k = _with_kalthoff(500)
	var s := _foe("swan", a.pos + Vector2(0, 400))
	s.brace = { t = 5.0, dur = 5.0, dir = PI, block = 0.95 }
	from = s.pos
	g.use(k, "E", s.pos - Vector2(100, 0))
	run(1.2)
	ok("a planted shield holds against it", s.pos.distance_to(from) < 1 and not s.brace.is_empty())
	k = _with_kalthoff(500)
	g.use(k, "W", k.pos + Vector2(200, 0))
	run(1.0)
	put(a, k.pos + Vector2(900, 0))
	g.use(a, "Q", a.pos)
	t = g.turrets(k)[0]
	at = t.pos
	ok("a turret cannot be thrown", not g.shove(a, t, t.pos + Vector2(50, 0), 200) and t.pos == at)

	# Overwound
	k = _with_kalthoff(300)
	g.use(k, "W", k.pos + Vector2(100, 100))
	run(1.3)
	t = g.turrets(k)[0]
	a.max_hp = 1e5
	a.hp = 1e5
	g.attack(k, a)
	var n := [[0, 0], [0, 0]]
	for fast in 2:
		if fast:
			t.life = 12
			g.use(k, "R", k.pos)
			run(0.5)
			ok("his turrets start their time over", t.life > K.turret_time - 1)
		g.events.clear()
		run(7)
		n[fast] = [_told("atk").filter(his).size(), _told("atk").filter(func(x): return x.sub == "turret").size()]
	ok("he and his turret shoot twice as fast", absf(float(n[1][0]) / n[0][0] - 2) < 0.35 and absf(float(n[1][1]) / n[0][1] - 2) < 0.35, n)
	run(A.R.lasts[4])
	ok("until it runs out", not Game.overwound(k) and not Game.overwound(t))
	k = _with_kalthoff(300)
	g.use(k, "R", k.pos)
	run(0.5)
	g.kill(k, a)
	ok("and it ends when he falls", not Game.overwound(k))

func _corvino() -> void:
	var K := Data.CORVINO
	var D: Dictionary = Data.HEROES.corvino
	var A: Dictionary = D.abilities
	# two shots, and then the wait
	var v := _with_corvino()
	var times := []
	g.attack(v, a)
	run(0.9, func():
		if _shots().size() > times.size():
			times.append(g.t))
	ok("an attack is two shots, a moment apart", times.size() == 2 and absf(times[1] - times[0] - K.gap) < 0.04, times)
	run(1.4)
	ok("then he waits for the next two", _shots().size() == 4 and 1 / v.rate > 1.2, [_shots().size(), 1 / v.rate])
	v = _with_corvino()
	var hp := a.hp + a.owed
	g.attack(v, a)
	run(0.8)
	ok("together they do a little more than his attack damage", absf((hp - a.hp) / 0.6 / g.mitigate(v, a, v.dmg * 2 * K.part, "phys") - 1) < 0.15 or a.owed > 0, [hp - a.hp, a.owed])
	v = _with_corvino()
	g.attack(v, a)
	run(0.3)
	var at := v.pos
	g.move(v, v.pos - Vector2(300, 0))
	g.step()
	ok("he stands still between the two", _shots().size() == 1 and v.pos == at)
	run(0.5)
	ok("walking away in between does not cost him the second", _shots().size() == 2 and v.pos.distance_to(at) > 60, v.pos.distance_to(at))
	v = _with_corvino()
	g.attack(v, a)
	run(0.3)
	v.stun = 0.5
	run(0.4)
	ok("a stun does", _shots().size() == 1 and v.second.is_empty())
	v = _with_corvino()
	var pike := _troop(1, v.pos + Vector2(300, 0))
	pike.hp = g.mitigate(v, pike, v.dmg, "phys")
	ok("a white bar counts both shots", g.one_hit(v, pike))
	pike.hp *= 1.2
	ok("and no more than both", not g.one_hit(v, pike))

	# Ricochet
	var seen := [0, 0, 0]
	for step in 3:
		v = _with_corvino(400, [1, 7, 13][step])
		var by := _foe("jacques", a.pos + Vector2(100, 150))
		for i in 400:
			g.projs.append({ homing = a, pos = a.pos - Vector2(20, 0), sp = 1900.0, dmg = 0.0, crit = false, src = v, team = 0, r = 6.0, look = "lead", a = 0.0, done = false, splash = 0.0 })
		g.step()
		seen[step] = _bounces().size() / 400.0
		if step == 0:
			ok("a bounced ball goes for the nearest other enemy", g.projs.size() > 20 and g.projs.all(func(p): return p.hop == by))
	ok("one shot in five bounces, more as he grows", absf(seen[0] - 0.2) < 0.06 and absf(seen[1] - 0.3) < 0.07 and absf(seen[2] - 0.4) < 0.07, seen)
	v = _with_corvino()
	for i in 200:
		g.projs.append({ homing = a, pos = a.pos - Vector2(20, 0), sp = 1900.0, dmg = 0.0, crit = false, src = v, team = 0, r = 6.0, look = "lead", a = 0.0, done = false, splash = 0.0 })
	g.step()
	ok("with nobody else near, nothing bounces", _bounces().is_empty())
	v = _with_corvino()
	var tower: Unit = g.structs[1][1].tower1
	put(a, tower.pos + Vector2(0, 300))
	put(v, tower.pos + Vector2(0, 600))
	tower.target = null
	g.damage(v, a, 10, "phys", { stray = true, echo = true })
	ok("a tower does not hold a stray ball against him", tower.grudge == null)
	g.damage(v, a, 10, "phys", { atk = true })
	ok("but it does a shot he aimed", tower.grudge == v)

	# Both Barrels
	v = _with_corvino()
	var behind := _foe("jacques", a.pos + Vector2(300, 60))
	var near_ := _foe("kratt", a.pos + Vector2(-60, 250))
	var full := [a.hp, behind.hp, near_.hp]
	g.use(v, "Q", a.pos)
	run(1.2)
	ok("both barrels bounce to the enemy behind", a.hp < full[0] and behind.hp < full[1] and near_.hp == full[2], [full[0] - a.hp, full[1] - behind.hp])
	ok("that counts as one shot landed", v.landed == 1 and v.thrown == 1)
	v = _with_corvino()
	pike = _troop(1, a.pos + Vector2(-200, 0))
	var other := _troop(1, a.pos + Vector2(-120, 40))
	full = [a.hp, other.hp]
	g.use(v, "Q", a.pos)
	run(1.0)
	ok("off a troop they go for a hero before a nearer troop", a.hp < full[0] and other.hp == full[1] and v.landed == 1)
	for rank in [1, 5]:
		v = _with_corvino()
		v.ranks.Q = rank
		behind = _foe("augustine", a.pos + Vector2(300, 0))
		behind.level = a.level
		for h in [a, behind]:
			h.ranks.W = 0
			g.recalc(h)
			h.max_hp = 5000
			h.hp = 5000
		g.use(v, "Q", a.pos)
		run(1.2)
		ok("at rank %d the second takes %d%%" % [rank, A.Q.rebound[rank - 1] * 100], absf((5000 - behind.hp) / (5000 - a.hp) - A.Q.rebound[rank - 1]) < 0.06, (5000 - behind.hp) / (5000 - a.hp))

	# Smoke Pot
	v = _with_corvino(500)
	behind = _foe("jacques", v.pos + Vector2(1000, 0))
	run(0.2)
	ok("before the smoke he sees them", g.makes_out(a, v))
	g.use(v, "W", a.pos)
	run(A.W.cast + 0.1)
	ok("the pot is in the air", g.zones.size() == 1 and g.zones[0].look == "pot" and a.smoke_t <= 0)
	run(K.flight + 0.1)
	ok("whoever stands in the smoke is slowed and cannot see out", a.smoke_t > 0 and a.slow == A.W.slow[4] and a.slow_t > 0 and not g.makes_out(a, v))
	ok("though their friends outside still see", g.sees(1, v) and g.makes_out(behind, v))
	ok("catching a hero counts as landed", v.landed == 1)
	put(v, a.pos + Vector2(60, 0))
	run(0.1)
	ok("inside it they can see each other, and it does nothing to him", g.makes_out(a, v) and v.smoke_t <= 0 and v.slow_t <= 0 and g.makes_out(v, behind))
	put(v, a.pos - Vector2(500, 0))
	g.attack(a, v)
	run(0.1)
	ok("they cannot strike at what they cannot see", a.target == null and a.order == "move")
	g.stop(a)
	put(a, a.pos + Vector2(0, 330))
	run(0.2)
	ok("out of the smoke they see again", a.smoke_t <= 0 and a.smoke.is_empty() and g.makes_out(a, v))
	run(A.W.lasts[4])
	ok("and then it is gone", g.zones.is_empty())

	# Flash in the Pan
	v = _with_corvino(300)
	behind = _foe("jacques", v.pos + Vector2(900, 0))
	near_ = _foe("kratt", v.pos + Vector2(-200, 0))
	var friend := _foe("leshy", a.pos + Vector2(0, 600))
	g.attack(a, v)
	g.use(v, "E", a.pos)
	run(A.E.cast + 0.07)
	ok("the flash blinds whoever is in front of him", a.blind_t > 0.9 and a.blind_t <= 1.0 and behind.blind_t <= 0 and near_.blind_t <= 0 and v.landed == 1, a.blind_t)
	ok("they know of nobody any more, friend or foe", not g.makes_out(a, v) and not g.makes_out(a, friend) and g.sees(1, v))
	put(v, a.pos - Vector2(K.blind_sight, 0))
	ok("but for those right beside them", g.makes_out(a, v))
	put(v, a.pos - Vector2(300, 0))
	at = a.pos
	run(0.3)
	ok("they wait for it to pass and keep their target", a.pos == at and a.target == v and a.order == "attack")
	run(0.8)
	ok("after a second it has", a.blind_t <= 0 and g.makes_out(a, v))
	v = _with_corvino(500)
	put(a, v.pos + Vector2(300, 0))
	a.blind_t = 1.0
	put(j, GameMap.HOME[0])
	run(0.2)
	ok("a side sees nothing through blinded eyes", not g.sees(1, v))

	# Blessed Ball
	v = _with_corvino(500)
	var line := [a]
	for i in 6:
		line.append(_foe("jacques", a.pos + Vector2(150 + 80 * i, 250 * (i % 2))))
	for h in line:
		h.ranks.W = 0
		h.armor = 0
		h.mres = 0
		h.max_hp = 9000
		h.hp = 9000
	g.use(v, "R", a.pos)
	run(A.R.cast + 2)
	var took := line.map(func(h): return 9000 - h.hp)
	var won := took.filter(func(n): return n > 1)
	ok("the blessed ball hits five enemies and no more", won.size() == K.balls and took[0] > 1, took)
	won.sort()  # Augustine first, and then whoever was nearest
	ok("harder each time", won[0] == took[0] and range(1, 5).all(func(i): return absf(won[i] / won[1] - (1 + K.climb * i) / (1 + K.climb)) < 0.01), won.map(func(n): return n / won[1]))
	v = _with_corvino(500)
	pike = _troop(1, a.pos + Vector2(-150, 0))
	other = _troop(1, a.pos + Vector2(-100, 60))
	pike.hp = 1
	full = [a.hp, other.hp]
	g.use(v, "R", a.pos)
	run(A.R.cast + 0.35)
	ok("it goes on to a hero before a nearer troop", pike.dead and a.hp < full[0])
	run(0.5)
	ok("and then to the troop", other.dead or other.hp < full[1])
	v = _with_corvino(500)
	g.use(v, "R", a.pos)
	run(A.R.cast + 0.5)
	ok("alone, they are hit once", g.projs.is_empty() and g.events.filter(func(e): return e.k == "hit" and e.id == a.id and not e.dot).size() == 1)
	v = _with_corvino(400)
	var wall := _foe("swan", a.pos + Vector2(300, 0))
	behind = _foe("jacques", a.pos + Vector2(600, 0))
	wall.brace = { t = 5.0, dur = 5.0, dir = PI, block = 0.9 }
	full = [behind.hp]
	g.use(v, "R", a.pos)
	run(A.R.cast + 1)
	ok("a planted shield ends its way", behind.hp == full[0] and wall.hp < wall.max_hp)

## Wolfe at level 9 with everything at its best, Augustine `far` to the right of him, and Jacques out of the way.
func _with_wolfe(far := 300.0, form := "") -> Unit:
	fresh(6)
	var w := g.add_hero("wolfe", 0, "", 0)
	w.level = 9
	w.know(5)
	g.recalc(w)
	w.hp = w.max_hp
	w.mana = w.max_mana
	put(w, GameMap.at(1, GameMap.lengths[1] / 2))
	put(j, GameMap.HOME[0])
	put(a, w.pos + Vector2(far, 0))
	g.stop(a)
	a.regen = 0
	if form:
		g.change(w, form)
	run(0.1)
	g.events.clear()
	return w

func _lost(u: Unit, f: Callable) -> float:
	var was := u.hp
	f.call()
	return was - u.hp

func _wolfe() -> void:
	var A: Dictionary = Data.HEROES.wolfe.abilities
	var I: Dictionary = Data.HEROES.wolfe.innate
	# the shotgun
	var w := _with_wolfe()
	var beside := _foe("kratt", a.pos + Vector2(40, 90))
	var behind := _foe("leshy", a.pos + Vector2(80, 0))
	var apart := _foe("osman", a.pos + Vector2(0, 260))
	var beyond := _foe("condamne", a.pos + Vector2(260, 0))
	var all: Array[Unit] = [a, beside, behind, apart, beyond]
	for u in all:
		u.armor = 0
	var hp := all.map(func(u): return u.hp)
	var bare := g.mitigate(w, a, Game.might(w), "phys")  # he grows armor with enemies around him, the others have none
	var most := Game.might(w)
	g._strike(w, a)
	run(0.5)
	var lost := range(5).map(func(i): return hp[i] - all[i].hp)
	ok("Wolfe's shot hurts the one he aimed at in full and whoever stands beside or behind them in part", absf(lost[0] + a.owed - bare) < 1 and absf(lost[1] - most * 0.4) < 1 and absf(lost[2] - most * 0.4) < 1, lost)
	ok("but nobody off to the side or far behind", lost[3] == 0 and lost[4] == 0, lost)
	w = _with_wolfe()
	var s := _foe("swan", a.pos + Vector2(70, 0))
	s.brace = { dir = PI, t = 3.0, dur = 3.0, block = 1.0 }
	g._strike(w, a)
	run(0.5)
	ok("a planted shield stops what scatters", s.hp == s.max_hp)

	# his nose
	w = _with_wolfe()
	a.armor = 0
	var full := _lost(a, func(): g.damage(w, a, 100, "phys"))
	a.hp = a.max_hp * 0.24
	var weak := _lost(a, func(): g.damage(w, a, 100, "phys"))
	ok("he deals more damage to anyone below 25% health", absf(weak / full - 1 - I.hunt[1]) < 0.01, [full, weak])
	var t: Unit = g.structs[1][1].tower1
	t.hp = t.max_hp * 0.2
	ok("but not to buildings", is_equal_approx(g.mitigate(w, t, 100, "phys"), g.mitigate(j, t, 100, "phys")))
	put(a, w.pos + Vector2(I.scent[1] - 60, 0))
	run(0.1)
	ok("he smells a weak hero from far off, and his side sees them", g.sees(0, a) and g.smelled(w) == ([a] as Array[Unit]))
	a.hp = a.max_hp * 0.3
	run(0.4)
	ok("not one who is well", not g.sees(0, a))
	a.hp = a.max_hp * 0.2
	put(a, w.pos + Vector2(I.scent[1] + 60, 0))
	run(0.1)
	ok("and not from any distance", not g.sees(0, a))

	# the net
	w = _with_wolfe(600)
	var near_ := _foe("kratt", a.pos + Vector2(0, 120))
	var off := _foe("leshy", a.pos + Vector2(0, 240))
	ok("the net can be thrown", g.use(w, "Q", a.pos))
	run(A.Q.cast + 0.2)
	ok("it is in the air for a moment", a.hp == a.max_hp and a.slow_t <= 0)
	run(Data.WOLFE.flight)
	ok("then it slows everyone under it", is_equal_approx(a.slow, A.Q.slow[4]) and a.slow_t > A.Q.tangle[4] - 0.5 and near_.slow_t > 0 and off.slow_t <= 0, [a.slow, a.slow_t, near_.slow_t, off.slow_t])
	ok("and hurts them", a.hp < a.max_hp and near_.hp < near_.max_hp and off.hp == off.max_hp)
	run(A.Q.tangle[4])
	ok("until they are out of it", a.slow_t <= 0 and a.tangled <= 0)
	w = _with_wolfe()
	g.use(w, "Q", a.pos)
	var cd: float = w.cd.Q
	run(1.0)
	ok("a net that catches someone comes back sooner", w.landed == 1 and w.cd.Q < cd - 1.0 - 0.5, [cd, w.cd.Q])

	# the blast
	w = _with_wolfe(250)
	near_ = _foe("kratt", a.pos + Vector2(60, 90))
	off = _foe("leshy", w.pos + Vector2(0, 250))
	var from := w.pos
	g.use(w, "W", a.pos)
	run(0.7)
	ok("the blast hits everyone in front of him", a.hp < a.max_hp and near_.hp < near_.max_hp and off.hp == off.max_hp)
	ok("and throws him backward", absf(from.x - w.pos.x - Data.WOLFE.recoil) < 12 and absf(w.pos.y - from.y) < 5 and w.dash.is_empty(), w.pos - from)
	w = _with_wolfe(250)
	from = w.pos
	w.root = 2
	g.use(w, "W", a.pos)
	run(0.7)
	ok("unless something holds him fast", w.pos.distance_to(from) < 5 and a.hp < a.max_hp)

	# the arm
	w = _with_wolfe(170)
	near_ = _foe("kratt", w.pos + Vector2(60, 160))
	off = _foe("leshy", w.pos + Vector2(-170, 0))
	from = a.pos
	g.attack(a, w)
	g.use(w, "E", a.pos)
	run(A.E.cast + 0.14)
	ok("the wolf's arm knocks back everyone close in front of him", a.stun > 0 and not a.shove.is_empty() and not near_.shove.is_empty() and off.shove.is_empty() and off.hp == off.max_hp)
	g.stop(a)
	run(0.3)
	ok("as far as it says, and then they are on their feet", absf(a.pos.x - from.x - Data.WOLFE.throw) < 30 and a.stun <= 0 and a.shove.is_empty(), a.pos - from)
	w = _with_wolfe(170)
	a.immune = 2
	from = a.pos
	ok("nothing throws someone who can't be harmed", not g.shove(w, a, w.pos, 260) and not g.shove(w, g.structs[1][1].tower1, w.pos, 260))
	w = _with_wolfe(900)
	s = _foe("swan", w.pos + Vector2(170, 0))
	s.brace = { dir = PI, t = 3.0, dur = 3.0, block = 1.0 }
	from = s.pos
	g.use(w, "E", s.pos)
	run(0.5)
	ok("nor Swan from behind his shield", s.pos.distance_to(from) < 5 and not s.brace.is_empty())

func _werewolf() -> void:
	var R: Dictionary = Data.HEROES.wolfe.abilities.R
	var B: Dictionary = Data.FORMS.werewolf
	var w := _with_wolfe(1500)
	w.hp = w.max_hp * 0.5
	var man := [w.max_hp, Game.might(w), w.ms]
	w.cd.Q = 5
	ok("Wolfe can turn into a werewolf", g.use(w, "R", w.pos))
	run(R.cast - 0.1)
	ok("which takes a moment", w.form == "")
	run(0.14)
	ok("for 12 seconds at first and 22 at best", w.form == "werewolf" and R.lasts[0] == 12 and absf(w.form_t - 22) < 0.1, w.form_t)
	ok("bigger, stronger and faster, with the same share of his health", w.max_hp > man[0] + 500 and Game.might(w) > man[1] and w.ms > man[2] and absf(w.hp / w.max_hp - 0.5) < 0.01, [man, w.max_hp, Game.might(w), w.ms, w.hp])
	ok("and with claws instead of the gun", w.attack_range == B.range and w.proj == 0)
	ok("his other abilities are fresh", w.cd.Q <= 0 and g.ready(w, "Q") and not g.ready(w, "R"))
	run(1.1)
	w.cd.W = 6
	ok("he can turn back whenever he likes", g.use(w, "R", w.pos) and w.form == "" and w.attack_range == Data.HEROES.wolfe.range and w.max_hp == man[0])
	ok("only then does it start to recharge", absf(w.cd.R - R.cd[4]) < 0.1, w.cd.R)
	ok("and each shape's abilities recharge for themselves", w.cd.Q > 3 and w.cd.Q < 4.5 and w.cd.W <= 0 and w.spare.W > 5, [w.cd, w.spare])
	w = _with_wolfe(1500, "werewolf")
	run(21.5)
	var still := w.form
	run(0.5)
	ok("he turns back by himself when the time is over", still == "werewolf" and w.form == "" and w.cd.R > 69, w.cd.R)
	w = _with_wolfe(1500, "werewolf")
	g.damage(a, w, 99999, "phys")
	ok("and when he falls", w.dead and w.form == "" and w.max_hp < 99999 and w.cd.R > 69)

	# the leap
	w = _with_wolfe(500, "werewolf")
	var near_ := _foe("kratt", a.pos + Vector2(0, 110))
	var from := w.pos
	g.use(w, "Q", a.pos)
	run(B.abilities.Q.cast + 0.14)
	ok("the werewolf leaps", w.pos.x > from.x + 50 and a.hp == a.max_hp and not g.can_act(w), w.pos - from)
	run(0.3)
	ok("and comes down on everyone there", a.hp < a.max_hp and near_.hp < near_.max_hp and w.pos.distance_to(a.pos) < 90)
	ok("then goes on at the first hero under his claws", w.target != null and w.target.kind == "hero")
	w = _with_wolfe(500, "werewolf")
	w.root = 2
	ok("but not while something holds him", not g.use(w, "Q", a.pos) and w.cd.Q <= 0)

	# the maul
	w = _with_wolfe(170, "werewolf")
	var t := _troop(1, w.pos + Vector2(100, 0))
	g.use(w, "W", a.pos)
	run(B.abilities.W.cast + 0.1)
	ok("the maul takes a hero before the troop in front of them", a.hp < a.max_hp and t.hp == t.max_hp)
	ok("and silences them", a.mute > B.abilities.W.silence[4] - 0.2 and not g.use(a, "Q", w.pos), a.mute)
	run(2.0)
	ok("for as long as it says", a.mute <= 0 and g.use(a, "Q", w.pos))

	# the howl
	w = _with_wolfe(500, "werewolf")
	near_ = _foe("leshy", w.pos + Vector2(0, -300))
	var far_ := _foe("osman", w.pos + Vector2(-B.abilities.E.w[4] - 80, 0))
	near_.know(3)
	near_.mana = 500
	g.use(near_, "E", w.pos)
	g.use(w, "E", w.pos)
	run(0.3)
	ok("the howl stuns everyone around him for 0.2 seconds and breaks off what they do", a.stun > 0.1 and a.stun <= 0.2 and near_.stun > 0.1 and near_.cast.is_empty() and far_.stun <= 0, [a.stun, near_.stun, near_.cast, far_.stun])
	run(0.24)
	ok("and no longer", a.stun <= 0 and a.hp == a.max_hp, [a.stun, a.hp, a.max_hp])

## The Golem with everything at its best, Augustine `far` to the right of him, and Jacques out of the way.
func _with_golem(far := 170.0, level := 9) -> Unit:
	fresh(6)
	var m := g.add_hero("golem", 0, "", 0)
	m.level = level
	m.know(5)
	g.recalc(m)
	m.hp = m.max_hp
	m.mana = m.max_mana
	put(m, GameMap.at(1, GameMap.lengths[1] / 2))
	m.face = 0
	put(j, GameMap.HOME[0])
	put(a, m.pos + Vector2(far, 0))
	g.stop(a)
	for h in [m, a]:
		h.regen = 0
	run(0.1)
	g.events.clear()
	return m

func _golem() -> void:
	var A: Dictionary = Data.HEROES.golem.abilities
	var I: Dictionary = Data.HEROES.golem.innate
	var G: Dictionary = Data.GOLEM

	# he keeps growing
	var m := _with_golem(900, 1)
	ok("the Golem begins as he is written", m.max_hp == Data.HEROES.golem.hp and m.ms == Data.HEROES.golem.ms and m.attack_range == Data.HEROES.golem.range and Data.of(m).abilities.R.w == A.R.w)
	var was := [m.max_hp, m.ms, m.attack_range, m.r]
	m.level = 11
	g.recalc(m)
	ok("with every level he has more health than others would", is_equal_approx(m.max_hp, roundf(was[0] + (Data.HEROES.golem.hp_l + I.stout) * 10)), m.max_hp)
	ok("walks slower", is_equal_approx(m.ms, was[1] - I.heavy * 10), m.ms)
	ok("and reaches farther, with his fists and with everything he does", m.attack_range == roundf(was[2] * 1.18) and m.r > was[3] and ["Q", "W", "E"].all(func(k): return Data.of(m).abilities[k].range == roundf(A[k].range * 1.18)) and Game.wide(m, "R") == roundf(A.R.w * 1.18), [m.attack_range, m.r, Data.of(m).abilities.Q.range])
	ok("nobody else grows", Data.of(a).abilities.E.range == Data.HEROES.augustine.abilities.E.range and Data.size("augustine", 20) == 1)
	m.level = Data.RULES.levels.size()
	g.recalc(m)
	ok("and even at his biggest he fits through the gates", m.r <= 42 and m.ms > 280, [m.r, m.ms])

	# the leap
	m = _with_golem(500)
	var near_ := _foe("kratt", a.pos + Vector2(0, 150))
	var off := _foe("leshy", a.pos + Vector2(0, 330))
	var from := m.pos
	ok("the Golem can leap", g.use(m, "Q", a.pos))
	run(A.Q.cast + 0.25)
	ok("and is in the air for a moment", m.pos.x > from.x + 100 and a.hp == a.max_hp and not g.can_act(m), m.pos - from)
	run(0.3)
	ok("then he comes down on everyone there and slows them", a.hp < a.max_hp and near_.hp < near_.max_hp and off.hp == off.max_hp and is_equal_approx(a.slow, A.Q.slow[4]) and a.slow_t > 1 and off.slow_t <= 0, [a.slow, a.slow_t])
	ok("where he was going", m.pos.distance_to(a.pos) < a.r + m.r + 30, m.pos.distance_to(a.pos))
	m = _with_golem(500)
	m.root = 2
	ok("but not while something holds him", not g.use(m, "Q", a.pos) and m.cd.Q <= 0)

	# he takes hold
	m = _with_golem()
	var t := _troop(1, m.pos + Vector2(100, 0))
	ok("the Golem can reach for someone", g.use(m, "W", a.pos))
	run(A.W.cast + 0.07)
	ok("he takes a hero before the troop in front of them", m.grip.get("on") == a and a.held == m and t.held == null)
	ok("and stuns them for a moment", a.stun > A.W.stun[4] - 0.15 and a.stun <= A.W.stun[4], a.stun)
	ok("without hurting them", a.hp == a.max_hp)
	run(1.0)
	g.move(a, a.pos + Vector2(600, 0))
	g.move(m, m.pos + Vector2(-700, 0))
	from = m.pos
	run(1.0)
	var gone := from.distance_to(m.pos)
	ok("he carries them along, and they can't get away", a.held == m and a.pos.distance_to(m.pos) < 80 and gone > 150, [a.pos.distance_to(m.pos), gone])
	ok("a little slower than he walks alone", absf(g.speed(m) - m.ms * G.laden) < 1, g.speed(m))
	a.mana = a.max_mana
	a.know(3)
	g.attack(a, m)
	var hp := m.hp
	run(1.2)
	ok("they can fight back", m.hp < hp and a.held == m, hp - m.hp)
	ok("but not charge out of his hand", not g.use(a, "E", a.pos + Vector2(400, 0)))
	g.attack(m, a)
	hp = a.hp
	run(0.6)
	ok("he has no hand free for anything else", a.hp == hp and not g.use(m, "Q", a.pos) and not g.use(m, "E", a.pos) and not g.use(m, "R", a.pos) and g.ready(m, "W"))
	run(G.hold)
	ok("after five seconds he has to let go", m.grip.is_empty() and a.held == null and a.root <= 0 and m.cd.W > 5, [m.grip, m.cd.W])
	from = a.pos
	g.move(a, a.pos + Vector2(300, 0))
	run(0.5)
	ok("and they can walk again", a.pos.distance_to(from) > 60, a.pos.distance_to(from))

	# he throws
	m = _with_golem()
	near_ = _foe("kratt", m.pos + Vector2(0, -620))
	g.use(m, "W", a.pos)
	run(A.W.cast + 0.5)
	ok("the same key throws them, and costs nothing more", g.use(m, "W", near_.pos + Vector2(60, 0)) and m.mana > m.max_mana - A.W.mana - 1, m.mana)
	run(A.W.then.cast + 0.35)
	ok("they fly", m.grip.is_empty() and a.shove.has("lands") and a.hp == a.max_hp and a.stun > 0 and not g.can_act(a))
	run(0.35)
	ok("and they and whoever they land on are hurt", a.hp + a.owed < a.max_hp and near_.hp < near_.max_hp and a.pos.distance_to(near_.pos) < 130, [a.hp, near_.hp, a.pos.distance_to(near_.pos)])
	run(0.1)
	ok("then they are on their feet again", a.shove.is_empty() and a.stun <= 0 and a.held == null)
	ok("it starts to recharge when he throws, and comes back sooner if they hit someone", m.landed == 1 and m.cd.W < A.W.cd[4] * (1 - Data.RULES.skillshot_refund) and m.cd.W > A.W.cd[4] * (1 - Data.RULES.skillshot_refund) - 1, m.cd.W)
	m = _with_golem()
	g.use(m, "W", a.pos)
	run(A.W.cast + 0.2)
	g.use(m, "W", m.pos + Vector2(-5000, 0))
	from = m.pos
	run(1.2)
	ok("no farther than he can throw", absf(from.distance_to(a.pos) - Data.of(m).abilities.W.range * A.W.then.range / A.W.range) < 60, from.distance_to(a.pos))

	m = _with_golem()
	g._spawn_camp(0)
	var beast: Unit = g.units.back()
	var wall: Vector2 = g.structs[0][1].tower1.pos
	put(m, wall + Vector2(400, 0))
	put(beast, m.pos + Vector2(100, 0))
	put(a, GameMap.HOME[1])
	run(0.1)
	g.use(m, "W", beast.pos)
	run(A.W.cast + 0.2)
	var caught: bool = m.grip.get("on") == beast
	g.use(m, "W", wall)
	run(A.W.then.cast + 0.2)
	ok("a creature of the jungle can be thrown like anyone else, and lands beside what stands in the way", caught and beast.shove.has("lands") and g.blocked(wall, 0) and not g.blocked(beast.shove.to, 0), [caught, beast.shove.get("to")])

	# what makes him let go
	m = _with_golem()
	near_ = _foe("kratt", m.pos + Vector2(300, 0))
	g.use(m, "W", a.pos)
	run(A.W.cast + 0.2)
	m.stun = 0.5
	run(0.1)
	ok("he drops them when he is stunned", m.grip.is_empty() and a.held == null and m.cd.W > 5)
	m = _with_golem()
	g.use(m, "W", a.pos)
	run(A.W.cast + 0.2)
	g.damage(a, m, 99999, "phys")
	run(0.1)
	ok("and when he falls", m.dead and a.held == null and a.root <= 0)
	m = _with_golem()
	g.use(m, "W", a.pos)
	run(A.W.cast + 0.2)
	g.damage(m, a, 99999, "phys")
	g.damage(m, a, 99999, "phys")
	run(0.1)
	ok("his hand is free when they die in it", m.grip.is_empty() and g.can_act(m) and a.held == null)
	m = _with_golem(900)
	var s := _foe("swan", m.pos + Vector2(170, 0))
	s.brace = { dir = PI, t = 3.0, dur = 3.0, block = 1.0 }
	g.use(m, "W", s.pos)
	run(A.W.cast + 0.1)
	ok("he can't take Swan from behind his shield", m.grip.is_empty() and s.held == null and not s.brace.is_empty())
	m = _with_golem(900)
	t = _troop(1, m.pos + Vector2(120, 0))
	g.use(m, "W", t.pos)
	run(A.W.cast + 0.1)
	ok("a troop will do as well", m.grip.get("on") == t)
	g.use(m, "W", a.pos)
	run(1.0)
	ok("and can be thrown at a hero", a.hp < a.max_hp, a.hp)

	# the boulder
	m = _with_golem(700)
	t = _troop(1, m.pos + Vector2(350, 0))
	var behind := _foe("kratt", a.pos + Vector2(150, 0))
	g.use(m, "E", a.pos)
	run(A.E.cast + 0.07)
	ok("the Golem throws a boulder", g.projs.size() == 1 and g.projs[0].look == "boulder")
	run(0.35)
	ok("it bowls over a troop on its way", t.dead or t.hp < t.max_hp and t.stun > 0, t.stun)
	run(0.3)
	ok("stuns the first hero it meets", a.stun > A.E.stun[4] - 0.3 and a.hp < a.max_hp, a.stun)
	run(0.3)
	ok("and breaks there", behind.hp == behind.max_hp and behind.stun <= 0 and g.projs.is_empty() and g.events.filter(func(e): return e.k == "shatter").size() == 1)

	# the ultimate
	m = _with_golem(300)
	near_ = _foe("kratt", m.pos + Vector2(-250, 0))
	off = _foe("leshy", m.pos + Vector2(0, 480))
	a.max_hp = 9000
	a.hp = 9000
	g.use(m, "R", m.pos)
	run(A.R.cast + 0.04)
	var first := a.max_hp - a.hp - a.owed
	ok("the first blow comes at once", first >= 0 and a.hp < a.max_hp and near_.hp < near_.max_hp and off.hp == off.max_hp, first)
	var free := [0]
	run(G.beat * (A.R.slams[4] - 1), func():
		if a.stun <= 0 or near_.stun <= 0 and not near_.dead:
			free[0] += 1)
	var blows: int = g.events.filter(func(e): return e.k == "tremor").size()
	ok("as many blows as it says, one after another", blows == A.R.slams[4], blows)
	ok("and nobody near him can do anything until they are over", free[0] == 0 and off.stun <= 0, free)
	run(0.5)
	ok("then he can walk again", g.can_act(m) and m.pound.is_empty())
	run(0.5)
	ok("and so can they", a.stun <= 0, a.stun)
	m = _with_golem(300)
	g.use(m, "R", m.pos)
	run(A.R.cast + 0.5)
	g.shove(a, m, a.pos, 100)
	run(1.5)
	ok("whoever stuns him puts an end to it", m.pound.is_empty() and g.events.filter(func(e): return e.k == "tremor").size() == 1)

## Jacques, carrying these, beside Augustine, out in the open with nobody else about.
func _with(items: Array[String], level := 6, his: Array[String] = []) -> void:
	fresh(level)
	j.items = items
	a.items = his
	for h in [j, a]:
		g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana
		h.regen = 0

func _items() -> void:
	# the lists themselves
	var bad := []
	for id in Data.ITEMS:
		var i: Dictionary = Data.ITEMS[id]
		var n := 0
		var sum := {}
		for p in Data.parts(id):
			n += Data.ITEMS[p].cost
			for k in Data.ITEMS[p].s:
				sum[k] = maxf(sum.get(k, 0.0), Data.ITEMS[p].s[k]) if Data.STATS[k].has("once") else sum.get(k, 0.0) + Data.ITEMS[p].s[k]
		if n >= i.cost:
			bad.append([id, "parts cost more"])
		for k in sum:
			if i.s.get(k, 0.0) < sum[k] - 0.001:
				bad.append([id, "loses", k])
		for k in i.s:
			if not Data.STATS.has(k):
				bad.append([id, "unknown", k])
		if Data.tier(id) < 3 and Data.made_into(id).is_empty():
			bad.append([id, "leads nowhere"])
		if not ItemIcon.of(id):
			bad.append([id, "has no picture"])
	for hero in Data.HEROES:
		for id in Data.BUILD[hero]:
			if not Data.ITEMS.has(id):
				bad.append([hero, id])
	ok("every item costs more than its parts, keeps what they gave and leads somewhere", bad.is_empty(), bad)

	# building
	fresh()
	put(j, GameMap.HOME[0])
	j.offerings = 500
	ok("a part can be bought", g.buy(j, "dmg1") and j.offerings == 0)
	j.offerings = 749
	ok("its upgrade costs the rest", g.quote(j, "pen").price == 750 and g.why_not(j, "pen") == "Not enough offerings")
	j.offerings = 750
	ok("and takes the part's place", g.buy(j, "pen") and j.items == ["pen"] and j.offerings == 0)
	ok("parts of parts come off the price too", g.quote(j, "crit").price == 1750)
	j.offerings = 1750
	ok("missing parts are bought along with an upgrade", g.buy(j, "crit") and j.items == ["crit"] and j.offerings == 0)
	ok("spending counts as before", j.spent.steel == 3000)
	j.offerings = 9000
	g.buy(j, "follow")
	ok("a part from another category scales you in that one", j.spent == { steel = 3750, health = 0, magic = 500 }, j.spent)
	g.buy(j, "hp1")
	g.buy(j, "mana")
	ok("a full bag takes no new item", g.why_not(j, "reg") == "No free slot")
	ok("but takes an upgrade", g.why_not(j, "hp2") == "" and g.buy(j, "hp2") and j.items.size() == 4)
	g.buy(j, "boot1")
	ok("boots upgrade in their own slot, missing parts and all", j.boots == "boot1" and g.buy(j, "boot2") and j.boots == "boot2" and j.items.size() == 4)
	ok("one pair at a time", g.why_not(j, "boot3") == "Sell your boots first")
	j.items.erase("hp2")
	j.items.append("hitslow")
	j.offerings = 500
	ok("boots take in ordinary items and free their slots", g.buy(j, "boot6") and j.boots == "boot6" and j.items.size() == 3 and j.offerings == 0, [j.items, j.boots])
	for hero in Data.HEROES:  # anyone following the suggestions ends up with full slots of finished items
		var h := g.add_hero(hero, 0, "", 0)
		h.know(3)
		h.offerings = 99999
		var n := 0
		while g.next_buy(h) and n < 60 and g.buy(h, g.next_buy(h)):
			n += 1
		ok("%s can buy the whole build in four slots" % hero, h.items.size() == 4 and h.items.all(func(i): return Data.tier(i) == 3) and Data.tier(h.boots) >= 2, [h.items, h.boots])

	# what they do
	_with(["follow"])
	var hit := j.dmg
	g.use(j, "W", j.pos)
	ok("an ability boosts the next attack", j.follow_t > 0)
	g._strike(j, a)
	ok("by half, once", absf(g.projs[-1].dmg / hit - 1.5) < 0.01 and j.follow_t <= 0)

	_with(["ramp"])
	for i in 9:
		g.damage(j, a, 1, "phys", { atk = true })
	ok("attacks slow, and speed up with each hit to a limit", j.ramp == 6 and a.slow_t > 0 and a.slow == 0.18)
	put(a, GameMap.HOME[1])
	run(3.1)
	ok("until you stop hitting", j.ramp == 0)

	_with(["finish"])
	var x := a.hp
	g.damage(j, a, 100, "phys")
	var d1 := x - a.hp
	a.hp = a.max_hp * 0.39
	x = a.hp
	g.damage(j, a, 100, "phys")
	ok("more damage to the wounded", absf((x - a.hp) / d1 - 1.2) < 0.01)

	_with(["splash"])
	var b := g.add_hero("augustine", 1, "", 0)
	b.know(3)
	put(b, a.pos + Vector2(120, 0))
	g.rehash()
	x = b.hp
	var y := a.hp
	a.crowd = 0
	g.damage(j, a, 100, "phys", { atk = true })
	ok("attacks splash onto whoever stands close", absf((x - b.hp) / (y - a.hp) - 0.45) < 0.08, [x - b.hp, y - a.hp])
	x = b.hp
	g.damage(j, a, 100, "phys", { cast = { key = "Q", paid = true } })
	ok("abilities do not", b.hp == x)

	_with(["over"])
	g.damage(j, a, 400, "phys", { atk = true })
	ok("lifesteal above full health becomes a shield", j.shield > 10 and j.shield <= j.max_hp * 0.2, j.shield)
	x = j.shield
	g.damage(null, j, 10, "magic")
	ok("which is used up before health", j.hp == j.max_hp and j.shield < x)
	run(8.1)
	ok("and fades", j.shield == 0)

	_with([], 6, ["weaken"])
	x = j.hp
	g.damage(j, a, 100, "phys", { atk = true })
	ok("attack damage is returned", j.hp < x)
	run(0.1)
	ok("enemies close by are weakened", j.weak_t > 0 and j.weak == 0.15)
	put(a, GameMap.HOME[1])
	run(0.5)
	ok("and recover once away", j.weak_t <= 0)

	_with([], 6, ["save"])
	g.damage(j, a, 50, "phys", { cast = { key = "Q", paid = true } })
	ok("an ability that hits sets off a shield", a.shield > 0)
	a.shield = 0
	g.damage(j, a, 50, "phys", { cast = { key = "Q", paid = true } })
	ok("but not again so soon", a.shield == 0)
	a.hp = a.max_hp * 0.36
	g.damage(j, a, 60, "phys")
	ok("low health sets off a bigger one", absf(a.shield - a.max_hp * 0.3) < 1, [a.shield, a.hp / a.max_hp])
	var q1 := { key = "Q", paid = true }
	_with([])
	x = a.hp
	g.damage(j, a, 100, "phys", { cast = q1 })
	d1 = x - a.hp
	_with([], 6, ["mr1"])
	x = a.hp
	g.damage(j, a, 100, "phys", { cast = q1 })
	ok("ability armor works against every ability", absf((x - a.hp) / d1 - 100.0 / 115.0) < 0.01)

	_with(["grow"])
	x = j.max_hp
	for i in 3:
		var u := Unit.new()
		u.kind = "troop"
		u.sub = "pike"
		u.team = 1
		u.pos = j.pos
		g.kill(g.add(u), null)
	ok("health grows with each enemy troop", j.grown == 15 and j.max_hp > x)
	g.kill(a, j)
	ok("and more with a hero", j.grown == 55)
	j.hp = j.max_hp * 0.5
	j.combat = 0
	x = j.hp
	run(1)
	ok("out of a fight health comes back fast", j.hp - x > j.max_hp * 0.029)

	_with(["huge"])
	g.use(j, "W", j.pos)
	ok("using an ability shields you", j.shield == 60 + 11 * 5)

	_with(["burn"])
	g.damage(j, a, 1, "phys", { cast = q1 })
	x = a.hp + a.owed
	put(a, GameMap.at(1, 9000))
	a.hp = a.max_hp * 0.7
	x = a.hp
	run(8)
	ok("abilities burn over time", a.burn.is_empty() and absf((x - a.hp) / a.max_hp - 0.06 / (1 + a.mres / 100)) < 0.006, (x - a.hp) / a.max_hp)

	_with(["share"])
	b = g.add_hero("leshy", 0, "", 0)
	b.know(3)
	put(b, j.pos + Vector2(50, 0))
	j.hp = 100
	b.hp = 100
	g.damage(j, a, 300, "phys", { cast = q1 })
	ok("ability lifesteal is shared with allies", j.hp > 110 and absf((b.hp - 100) / (j.hp - 100) - 0.6) < 0.01)

	_with(["reset"])
	for k in j.cd:
		j.cd[k] = 50.0
		j.cd_max[k] = 50.0
	g.kill(a, j)
	ok("a takedown readies your abilities", j.cd.Q == 0 and j.cd.E == 0 and j.cd.R == 35, j.cd)

	_with([], 6, ["cheat"])
	g.damage(j, a, 9999, "phys")
	ok("a killing blow is survived once", not a.dead and a.hp == 1)
	a.immune = 0
	g.damage(j, a, 9999, "phys")
	ok("not twice", a.dead)

	# boots
	_with([])
	for c in [["boot1", [0, 500, 0]], ["boot6", [3000, 0, 0]], ["boot4", [0, 0, 1250]], ["boot9", [0, 3000, 0]]]:
		j.boots = c[0]
		g.recalc(j)
		ok("%s counts toward its category" % c[0], [j.spent.steel, j.spent.health, j.spent.magic] == c[1], j.spent)
	_with(["boot6"])
	j.walk_t = 3.1
	g._strike(j, a)
	ok("walking charges the next attack", absf(g.projs[-1].dmg / j.dmg - 1.5) < 0.01 and g._boost(j) == 1.0)
	x = g.speed(j)
	g.damage(j, a, 1, "phys", { atk = true })
	ok("attacking a hero speeds you up", absf(g.speed(j) / x - 1.15) < 0.01)
	_with(["boot8"])
	g.slow(j, 0.5, 5)
	g.use(j, "W", j.pos)
	ok("using an ability shakes off slows and speeds you up", j.slow_t <= 0 and j.run == 0.25)
	_with(["boot7"])
	x = g.speed(j)
	j.combat = 5
	ok("faster out of a fight", absf(x / g.speed(j) - 1.15) < 0.01)
	_with(["boot9"])
	g.slow(j, 0.5, 5)
	ok("slows are weaker", j.slow == 0.25)
	j.slow_t = 0
	g.move(j, a.pos)
	x = a.hp
	run(1.5)
	ok("walking into an enemy hurts it once", absf(x - a.hp + a.owed - j.max_hp * 0.03 * 100 / (100 + a.armor)) < 20, [x - a.hp + a.owed, j.max_hp * 0.03, j.pos - a.pos, a.regen])

## Heroes have to turn toward what they walk to, strike or cast at.
func _turning() -> void:
	var ticks := func(until: Callable) -> int:
		for i in 60:
			if until.call():
				return i
			g.step()
		return 99
	for id in Data.HEROES:
		g = Game.new([{ id = id, team = 0 }, { id = "augustine", team = 1 }], 1)
		var h := g.heroes[0]
		put(h, GameMap.at(1, GameMap.lengths[1] / 2))
		g.step()
		h.face = 0
		var from := h.pos
		g.move(h, h.pos + Vector2(-400, 0))
		var n: int = ticks.call(func(): return h.pos.distance_to(from) > 1)
		ok("%s turns right round before walking back" % id, absf(n / 30.0 - Game.turn_of(h)) <= 0.04, "%.2f s" % (n / 30.0))
	fresh(6)
	j.face = (a.pos - j.pos).angle()
	g.attack(j, a)
	var facing: int = ticks.call(func(): return g.projs.size() > 0)
	fresh(6)
	j.face = (j.pos - a.pos).angle()
	g.attack(j, a)
	var away: int = ticks.call(func(): return g.projs.size() > 0)
	ok("a shot at someone behind comes later by a turn", away - facing >= 4 and away - facing <= 6, [facing, away])
	fresh(6)
	j.face = (j.pos - a.pos).angle()
	g.use(j, "Q", a.pos)
	run(0.1)
	ok("an aimed ability waits for the turn", j.cast.turn and j.cast.t == j.cast.dur)
	var at: float = j.cast.dir
	g.move(j, j.pos + Vector2(0, 400))
	var cast: int = 3 + ticks.call(func(): return g.projs.size() > 0)
	ok("then goes off where it was aimed, whatever else was ordered", absf(cast / 30.0 - Game.turn_of(j) - Data.HEROES.jacques.abilities.Q.cast) < 0.07 and is_equal_approx(g.projs[0].a, at), "%.2f s" % (cast / 30.0))
	fresh(6)
	a.face = 0
	g.use(a, "Q", a.pos + Vector2(-100, 0))
	g.step()
	ok("one centred on the hero needs no turn", not a.cast.turn and a.cast.t < a.cast.dur)
	fresh(6)
	put(j, GameMap.at(1, GameMap.lengths[1] / 2))
	j.face = 0
	g.move(j, j.pos + Vector2.from_angle(0.6) * 300)
	var was := j.pos
	run(0.07)
	ok("a small change of course costs nothing", j.pos.distance_to(was) > 15)
