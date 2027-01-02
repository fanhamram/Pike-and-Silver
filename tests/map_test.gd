extends SceneTree
## Checks what changes on the map during a match: godot --headless -s tests/map_test.gd      or only a part of it: -- urn storms

var failed := 0
var g: Game

func ok(what: String, pass_: bool, detail = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func fresh(list := [{ id = "jacques", team = 0 }, { id = "augustine", team = 1 }]) -> void:
	g = Game.new(list, 1)
	for h in g.heroes:
		h.level = 6
		h.know(3)
		g.recalc(h)
		h.hp = h.max_hp
		h.mana = h.max_mana

func put(u: Unit, p: Vector2) -> void:
	u.pos = p
	u.prev = p

func run(s: float, f := Callable()) -> void:
	for i in roundi(s * 30):
		g.step()
		if f.is_valid():
			f.call()

func _init() -> void:
	var only := OS.get_cmdline_user_args()
	for part in ["night", "paths", "terraces", "guard", "ship", "rings", "fires", "storms", "serpent", "signals", "urn", "way_round"]:
		if only.is_empty() or part in only:
			call("_" + part)
	print("%d failed" % failed)
	quit(1 if failed else 0)

## The great serpent: when it comes, how it fights, and what its death is worth.
func _serpent() -> void:
	var D := Data.SERPENT
	fresh([{ id = "jacques", team = 0 }, { id = "leshy", team = 0 }, { id = "augustine", team = 1 }, { id = "swan", team = 1 }])
	var at := Serpent.place()
	var j := g.heroes[0]
	var a := g.heroes[2]
	ok("the serpent's place is fair: it is its own mirror image", at.distance_to(GameMap.mir(at)) < 0.01)
	var roots := 0
	for tr in GameMap.trees:
		roots += int(Vector2(tr.x, tr.y).distance_to(at) < 430)
	ok("nothing grows where it is fought", roots == 0 and GameMap.brush_near(at, 420) < 0, roots)
	g.next_serpent = 0.5
	run(1)
	ok("the river stirs first", g.zones.any(func(z): return z.look == "stir") and not g.serpent_up)
	run(D.warns)
	var s: Unit = g.units.filter(func(u): return u.sub == "serpent")[0]
	ok("then it comes up", g.serpent_up and s.rise > 0 and s.pos == at)
	g.damage(j, s, 500, "phys")
	ok("nobody can hurt it before it is out of the water", s.hp == s.max_hp)
	run(D.rises + 0.2)
	put(j, at + Vector2(-260, 0))
	run(6, func(): j.hp = j.max_hp)
	ok("it lets everyone be who lets it be", g.coil.act == "" and s.target == null and j.hp == j.max_hp)
	put(a, at + Vector2(20, 0))
	run(1)
	ok("nobody stands inside it", a.pos.distance_to(at) > D.r, a.pos.distance_to(at))
	for h in g.heroes:   # only the checks hurt it
		h.dmg = 0
		put(h, h.home)
	s.hp = s.max_hp
	g.events.clear()
	j.max_hp = 1e5
	j.hp = 1e5
	var hold := func(p: Vector2) -> Callable: return func(): put(j, p)
	put(j, at + Vector2(-300, 0))
	g.damage(j, s, 10, "phys")
	run(1, hold.call(at + Vector2(-300, 0)))
	ok("everyone hears who woke it", g.events.any(func(e): return e.k == "serpent" and e.what == "wakes" and e.team == 0))
	run(1.5, func():
		put(j, at + Vector2(-300, 0))
		s.hurt = 0.1)
	ok("it bites whoever stands still", j.hp < 1e5 and j.hp > 1e5 - 3 * s.dmg, 1e5 - j.hp)
	g.stun(s, 3) if g.has_method("stun") else s.set("stun", 3.0)
	g.shove(j, s, j.pos, 300)
	run(0.5)
	ok("nothing stuns or moves it", s.stun <= 0 and s.pos == at)
	g._seize(j, j.pos.direction_to(at), { range = 2000.0, w = 200.0 })
	ok("nor can the Golem pick it up", j.grip.is_empty() and s.held == null)
	var pool := []
	run(9, func():
		put(j, at + Vector2(-600, 0))
		s.hurt = 0.1
		for z in g.zones:
			if z.look == "venom" and not z in pool:
				pool.append(z))
	ok("it spits at those out of its reach, and marks where that lands", pool.size() >= 1 and pool[0].pos.distance_to(j.pos) < 40 and pool[0].lands > 0.9, pool.size())
	run(4)
	g.zones = g.zones.filter(func(z): return z.look != "venom")
	Serpent._zone(g, "venom", j.pos, D.spit.r, D.spit.lands + D.spit.stays, D.spit.lands)
	g.coil.spit = 99.0
	j.hp = 1e5
	run(D.spit.lands - 0.1, hold.call(j.pos))
	var before := j.hp
	run(2.2, hold.call(j.pos))
	ok("the venom hurts where it lands and goes on hurting there", before == 1e5 and 1e5 - j.hp > D.spit.hits * 0.7 and j.slow_t > 0, 1e5 - j.hp)
	s.hp = s.max_hp * 0.6
	g.coil.act = ""
	g.coil.waves = 0
	put(j, at + Vector2(-280, 0))
	s.hurt = 0.1
	run(0.2, hold.call(at + Vector2(-280, 0)))
	ok("at two thirds of its health it makes a wave", g.coil.act == "wave" and g.zones.any(func(z): return z.look == "surge"))
	run(1.6)
	ok("which throws everyone back", j.pos.distance_to(at) > 480, j.pos.distance_to(at))
	run(3)
	ok("once for each mark on its health bar", g.coil.waves == 1)
	put(j, j.home)
	run(D.calms + 15)
	ok("left alone it heals", s.hp == s.max_hp and g.coil.waves == 0 and not g.coil.awake, s.hp / s.max_hp)
	var had := [j.earned, g.heroes[1].earned, a.earned]
	s.hp = 1
	g.damage(j, s, 50, "phys")
	var pay: float = j.earned - had[0]
	ok("its death pays the whole side that did it", s.dead and pay > 100 and absf(g.heroes[1].earned - had[1] - pay) < 0.1 and a.earned == had[2], pay)
	ok("and it is back in five minutes", absf(g.next_serpent + D.warns - D.every) < 0.1 and not g.serpent_up and g.brood[0] > 100 and g.brood[1] == 0)
	g._spawn_wave(0, 1)
	g._spawn_wave(1, 1)
	var fit := func(team: int) -> Unit: return g.units.filter(func(u): return u.kind == "troop" and u.team == team and u.sub == "pike").back()
	ok("its strength goes into that side's new troops", fit.call(0).scaled and not fit.call(1).scaled and absf(fit.call(0).max_hp / fit.call(1).max_hp - 1 - D.strong) < 0.01, fit.call(0).max_hp / fit.call(1).max_hp)
	g.brood[0] = 0.0
	g._spawn_wave(0, 1)
	ok("until it has worn off", not fit.call(0).scaled)

## The ship of Isis: where it sails, who may claim it and what it gives.
## The signal fires: who lights them, what their side sees, and what puts them out.
func _signals() -> void:
	fresh()
	var far := GameMap.beacons.all(func(p): return GameMap.road(p) > 900 and GameMap.trail(p) < 260 and GameMap.brush_near(p, 300) < 0 and GameMap.camps.all(func(c): return c.distance_to(p) > 600))
	ok("four signal fires stand beside the trails, each with its mirror image", GameMap.beacons.size() == 4 and GameMap.mir(GameMap.beacons[0]).distance_to(GameMap.beacons[1]) < 1 and far)
	g.next_storm = INF
	var at := GameMap.beacons[0]
	var j := g.heroes[0]
	var a := g.heroes[1]
	var beside := at + Vector2(0, 130)
	var away := GameMap.HOME[1]
	var look := func() -> Dictionary: return Beacons.at(g, 0)
	put(j, beside)
	put(a, away)
	run(Data.BEACON.takes - 0.3)
	var early: bool = look.call().team == -1
	run(0.6)
	ok("a hero lights one by standing under it", early and look.call().team == 0 and g.events.any(func(e): return e.k == "beacon" and e.what == "lit" and e.team == 0))
	put(j, GameMap.HOME[0])
	var spot := at + Vector2(0, 80 - Data.BEACON.sees)
	g.t = 320.0   # at night
	put(a, g.free_near(spot, 1))
	run(0.1)
	var seen := g.sees(0, a)
	put(a, at - Vector2(0, Data.BEACON.sees + 150))
	run(0.1)
	ok("its side sees whoever comes near it, and nobody farther off", seen and not g.sees(0, a))
	var strip := -1
	for n in GameMap.brush.size():
		if GameMap.brush_middle(n).distance_to(at) < Data.BEACON.sees - 100:
			strip = n
	put(a, GameMap.brush_middle(strip))
	run(0.1)
	ok("but not who hides in brush", strip >= 0 and a.brush == strip and not g.sees(0, a))
	put(j, beside)
	put(a, at + Vector2(0, -130))
	run(4.0, func(): put(j, beside); put(a, at + Vector2(0, -130)); a.hp = a.max_hp; j.hp = j.max_hp)
	var held: bool = look.call().team == 0
	put(j, GameMap.HOME[0])
	g.events.clear()
	run(Data.BEACON.takes + 0.3, func(): put(a, at + Vector2(0, -130)))
	ok("nobody takes it over while both are there, and then the other side does", held and look.call().team == 1 and g.events.any(func(e): return e.k == "beacon" and e.was == 0 and e.team == 1))
	put(a, away)
	run(Data.BEACON.burns - 1.0, func(): put(a, away); put(j, GameMap.HOME[0]))
	var on: bool = look.call() and look.call().team == 1
	g.events.clear()
	run(1.5, func(): put(a, away); put(j, GameMap.HOME[0]))
	ok("it goes out some time after they have left", on and look.call().is_empty() and g.events.any(func(e): return e.k == "beacon" and e.what == "out"))
	run(3.2, func(): put(j, beside))
	on = look.call().team == 0
	g.storm = g.t - Data.STORM.gathers - 5
	g.events.clear()
	run(0.2, func(): put(j, beside))
	var gone: bool = look.call().is_empty() and g.events.any(func(e): return e.k == "beacon" and e.what == "drowned")
	run(4.0, func(): put(j, beside))
	ok("rain puts it out, and it does not burn again until the rain is over", on and gone and look.call().is_empty())
	fresh([{ id = "jacques", team = 0, bot = "hard", post = 0 }, { id = "augustine", team = 1 }])
	g.next_storm = INF
	g.next_ship = INF
	g.t = 130.0
	put(g.heroes[1], away)
	put(g.heroes[0], g.free_near(at + Vector2(-700, 300), 0))
	var took := [-1.0]
	run(14.0, func(): put(g.heroes[1], away); if took[0] < 0 and look.call() and look.call().team == 0: took[0] = g.t - 130)
	ok("a computer player with nobody near walks there and lights it", took[0] > 0, "after %.1f s" % took[0])

func _ship() -> void:
	fresh()
	var j := g.heroes[0]
	var a := g.heroes[1]
	var ends := [0, 0]
	var wet := true
	var boulders := 0
	for i in 40:
		var z := Wilds.launch(g)
		ends[0 if z.from < 0 else 1] += 1
		for k in 60:
			var p := Wilds.ship_at(z, z.sail * k / 59.0)
			wet = wet and absf(Scenery.river(p)) < 5
			for n in GameMap.trees_near(p):
				boulders += int(p.distance_to(Vector2(GameMap.trees[n].x, GameMap.trees[n].y)) < GameMap.trees[n].z + Data.SHIP.wide)
	ok("ships come from both ends of the river by turns", ends == [20, 20], ends)
	ok("and keep to the middle of it", wet and boulders == 0, boulders)
	fresh()
	j = g.heroes[0]
	a = g.heroes[1]
	g.next_ship = 0.5
	run(1)
	var z: Dictionary = g.zones.filter(func(o): return o.look == "ship")[0]
	ok("one sets out when it is time", z.sail > 10 and g.next_ship == INF, z.sail)
	put(j, z.pos + Vector2(120, 0))
	run(4)
	ok("nobody claims it before it lands", z.held == 0 and z.won < 0)
	for h in [j, a]:
		h.dmg = 0   # they are not here to fight
	run(z.sail + 0.1, func(): put(j, z.pos + Vector2(120, 0)))
	put(a, z.pos + Vector2(-120, 0))
	var held: float = z.held
	run(3, func():
		put(j, z.pos + Vector2(120, 0))
		put(a, z.pos + Vector2(-120, 0)))
	ok("with heroes of both sides there nobody gets it", absf(z.held - held) < 0.05 and z.won < 0, z.held)
	put(a, a.home)
	z.gift = "swift"
	var slow := g.speed(j)
	run(2.6, func(): put(j, z.pos + Vector2(120, 0)))
	ok("a side alone by it gets its gift", z.won == 0 and j.boon == "swift" and j.boon_t > 35 and a.boon_t <= 0, [z.won, j.boon_t])
	ok("fair winds make faster", absf(g.speed(j) / slow - 1.2) < 0.01, g.speed(j) / slow)
	run(3)
	ok("then it is gone, and the next one waits its turn", not z in g.zones and g.next_ship > 100 and g.next_ship < 126, g.next_ship)
	z = Wilds.launch(g, "swift")
	put(j, j.home)
	run(z.dur + 0.2)
	ok("an offering nobody wants sinks", not z in g.zones and g.next_ship < INF, g.next_ship)
	var hits := []
	for gift in ["", "might"]:
		a.hp = a.max_hp
		j.boon = ""
		if gift:
			Wilds.give(g, 0, gift)
		hits.append(g.damage(j, a, 100, "magic", { dot = true }))
	ok("strength hits harder", absf(hits[1] / hits[0] - 1.15) < 0.01, hits)
	put(j, GameMap.trails[1][0])   # away from the base, which heals as well
	j.hp = 10
	Wilds.give(g, 0, "health")
	run(Data.GIFTS.health.time)
	ok("healing gives back its share", j.hp > j.max_hp * 0.45 and j.hp < j.max_hp * 0.7, j.hp / j.max_hp)
	ok("far from everyone a hero is unseen", not g.sees(0, a))
	Wilds.give(g, 0, "sight")
	ok("clear sight shows every enemy, and only to those who have it", g.sees(0, a) and not (g.sees(1, j) and j.pos.distance_to(a.pos) > 1500))
	var had := j.earned
	g.t = 600
	Wilds.give(g, 0, "wealth")
	ok("riches grow with the match", absf(j.earned - had - 200) < 0.5, j.earned - had)

## Brush on fire: what starts it, that nobody hides in the ashes, and that it grows back.
func _fires() -> void:
	var F := Data.WILDFIRE
	fresh([{ id = "jacques", team = 0 }, { id = "condamne", team = 1 }])
	var j := g.heroes[0]
	var c := g.heroes[1]
	var even := true
	var rings := 0
	for i in 60:
		g.zones.clear()
		Wilds.strike(g)
		var z: Dictionary = g.zones[0]
		rings += int(GameMap.brush[z.strip].has("r"))
		even = even and GameMap.brush_gap(z.strip, z.pos) < 0 and (g.zones.size() == 2 and GameMap.mir(z.pos).distance_to(g.zones[1].pos) < 1 and GameMap.brush_gap(g.zones[1].strip, g.zones[1].pos) < 0 or g.zones.size() == 1 and GameMap.mir(GameMap.brush_middle(z.strip)).distance_to(GameMap.brush_middle(z.strip)) < 1)
	ok("lightning strikes mirrored strips, and no ring round a shop", even and rings == 0, rings)
	g.zones.clear()
	g.next_bolt = 0.01
	run(0.1)
	ok("it comes when it is time, and is announced", g.zones.any(func(z): return z.look == "bolt") and g.next_bolt > Data.STORM.bolts - 1, g.next_bolt)
	var n := GameMap.BRUSH_LANE.size() * 2   # the first away from the lanes, where no troops come by
	var p := GameMap.brush_middle(n)
	g.zones[0].strip = n
	g.zones[0].pos = p
	put(j, p)
	put(c, p + Vector2(0, 400))
	c.dmg = 0
	j.dmg = 0
	run(1)
	ok("brush hides whoever waits in it", not g.sees(1, j) and j.hp > j.max_hp - 1)
	run(F.warns - 1)
	ok("the bolt hurts them and sets it alight", j.hp < j.max_hp - 50 and Wilds.burning(g, n), j.max_hp - j.hp)
	j.hp = j.max_hp
	run(F.gone + 0.2)
	ok("soon they hide no more, and burn", g.sees(1, j) and g.brush_at(p) == -1 and GameMap.brush_at(p) == n and j.hp < j.max_hp - 20, j.max_hp - j.hp)
	ok("and a computer player looks for other brush", g.brush_near(p, 300) != n)
	run(F.burns + 2)
	j.hp = j.max_hp
	run(3)
	ok("ashes hurt nobody", j.hp >= j.max_hp - 1)
	run(F.bare + F.grows - 6)
	ok("once it has grown back it hides them again", not g.sees(1, j) and g.brush_at(p) == n and not Wilds.burning(g, n))
	g.next_bolt = INF
	g.zones.clear()
	g.uid += 1
	g.zones.append({ id = g.uid, look = "cinders", pos = p + Vector2(0, 60), r = 120.0, t = 1.0, dur = 1.0, src = c, team = 1, dps = 1.0, cast = {} })
	run(0.4)
	ok("fire on the ground spreads to it", Wilds.burning(g, n))
	g.zones.clear()
	run(0.1)
	g.ash.fill(0)
	run(0.1)
	g.ignite(c, j, 1, 3, {})
	run(0.5)
	ok("and so does whoever is on fire", Wilds.burning(g, n))

## Storms: when they come, how lightning goes with them, and what the rain does to the river and to burnt brush.
func _storms() -> void:
	var S := Data.STORM
	fresh([{ id = "jacques", team = 0 }, { id = "condamne", team = 1 }])
	var j := g.heroes[0]
	ok("a match begins dry", Weather.wet(g) == 0 and Weather.dull(g) == 0 and Weather.damp(g) == 0)
	var upstream := Scenery.river_at(-2600)
	var wade := func(from: Vector2, to: Vector2) -> float:
		put(j, from)
		j.face = from.angle_to_point(to)
		g.move(j, to)
		run(1)
		g.stop(j)
		return j.pos.distance_to(from)
	var dry: float = wade.call(upstream, Scenery.river_at(-1600))
	g.next_storm = 0.01
	var bolts := 0
	var early := 0
	var wet := 0.0
	var began := g.t
	var said := 0
	g.events.clear()
	for i in int((Weather.LONG + 2) / Game.STEP):
		var had := g.next_bolt
		g.step()
		if g.next_bolt > had:
			bolts += 1
			early += int(Weather.wet(g) == 0)
		wet = maxf(wet, Weather.wet(g))
		said += int(g.events.any(func(e): return e.k == "storm"))
		g.events.clear()
	ok("then clouds gather, once, and it is announced", said == 1 and g.storm > began and g.next_storm > S.every - 3, g.next_storm)
	ok("lightning strikes before the rain and during it, and not afterwards", bolts >= 2 and bolts <= 5 and early >= 1 and g.next_bolt == INF, [bolts, early])
	ok("it rains hard, and stops", wet == 1 and Weather.wet(g) == 0 and Weather.damp(g) > 0.5)
	g.zones.clear()
	g.storm = g.t - S.gathers - 10
	var down: float = wade.call(upstream, Scenery.river_at(-1600))
	var up: float = wade.call(upstream, Scenery.river_at(-3600))
	ok("in the rain the river carries whoever wades with it, and holds back whoever wades against it", down > dry + S.flow * 0.8 and up < dry - S.flow * 0.8, [up, dry, down])
	put(j, upstream)
	g.stop(j)
	run(1)
	ok("but nobody who stands still", j.pos == upstream)
	var land := GameMap.at(1, GameMap.lengths[1] * 0.3)
	var goal := GameMap.at(1, GameMap.lengths[1] * 0.3 + 600)
	var walked: float = wade.call(land, goal)
	g.storm = Weather.NEVER
	ok("nor anyone on land", absf(walked - wade.call(land, goal)) < 1)
	g.storm = g.t - S.gathers - 8
	var F := Data.WILDFIRE
	var n := GameMap.BRUSH_LANE.size() * 2
	Wilds.kindle(g, n, GameMap.brush_middle(n))
	run((F.burns + F.bare + F.grows) / F.rained + 0.5)
	ok("burnt brush grows back sooner", not Wilds.burning(g, n) and Weather.wet(g) == 1)

## The rings of standing stones: when they carry a hero, what breaks it, and that both sides can walk in.
func _rings() -> void:
	fresh()
	var j := g.heroes[0]
	var a := g.heroes[1]
	var w: Vector2 = GameMap.rings[0]
	var e: Vector2 = GameMap.rings[1]
	ok("the rings are each other's mirror image", GameMap.mir(w).distance_to(e) < 0.5 and GameMap.stones.size() == GameMap.RING_STONES.size() * 2)
	var shut := 0
	for team in 2:
		for p in GameMap.rings:
			for l in GameMap.LANES:
				put(g.heroes[team], GameMap.at(l, GameMap.lengths[l] / 2))
				var path := g.find_path(g.heroes[team], p)
				shut += int(path.is_empty() or path[path.size() - 1].distance_to(p) > 40)
	ok("both sides can walk into them from every lane", shut == 0, shut)
	var crossings := func() -> int: return g.zones.filter(func(z): return z.look == "crossing").size()
	put(j, w + Vector2(60, 20))
	put(a, a.home)
	run(4)
	ok("by day the stones carry nobody", j.pos.distance_to(w) < 100 and crossings.call() == 0)
	g.t = Data.RULES.day + 1
	run(1.5)
	ok("by night they begin once somebody stands still", crossings.call() == 1)
	j.held = a
	ok("not while somebody is holding them", not Wilds._waits(g, j))
	j.held = null
	ok("and again once they are let go", Wilds._waits(g, j))
	g.move(j, w + Vector2(-60, 0))
	run(0.2)
	ok("moving breaks it", crossings.call() == 0)
	run(2)
	var had: float = Wilds.crossing(g, j).t
	g.damage(a, j, 20, "magic", { dot = true })
	run(0.04)
	ok("and so does a hit, after which it starts again", had < 1.5 and Wilds.crossing(g, j).t > 2.9, had)
	run(2.6)
	ok("it takes its full time again", j.pos.distance_to(w) < 100)
	var from := j.pos
	g.events.clear()
	run(0.6)
	ok("then it carries them to the same spot in the other ring", j.pos.distance_to(GameMap.mir(from)) < 30, j.pos)
	ok("and both ends are told", g.events.filter(func(o): return o.k == "cross").size() == 2)
	run(15)
	ok("not back again at once", j.pos.distance_to(e) < 100 and crossings.call() == 0, j.crossed)
	run(Data.RING.rests - 15 + 3.5)
	ok("but after a rest", j.pos.distance_to(w) < 100)
	put(a, e + Vector2(0, 30))
	g.stop(a)
	run(1)
	g.t = Hours.ROUND - 1
	run(3)
	ok("at dawn they let go of whoever still waits", a.pos.distance_to(e) < 100 and crossings.call() == 0)
	g.t = Data.RULES.day + 5
	j.crossed = 0
	put(j, w + Vector2(-500, -300))
	var far := Scenery.river_at(3000)
	var door := Errands._door(g, j, far)
	ok("a computer player finds the quicker way through them", door and door.at == w and Errands._door(g, j, Scenery.river_at(-3000)).is_empty())

## Every trail can be walked from end to end by both teams, and is the same at the mirrored spot.
func _paths() -> void:
	fresh()
	var shut := 0
	var odd := 0
	for line in GameMap.trails:
		for p in line:
			for team in 2:
				shut += int(g.blocked(p, team))
	ok("nothing stands in the way on any trail", shut == 0, shut)
	for i in 3000:
		var p := Vector2(randf(), randf()) * GameMap.SIZE
		if absf(GameMap.trail(p) - GameMap.trail(GameMap.mir(p))) > 72 or absf(GameMap.glade(p) - GameMap.glade(GameMap.mir(p))) > 0.5:
			odd += 1
	ok("trails and glades have their mirror images", odd == 0, odd)
	var walk := func(from: Vector2, to: Vector2) -> float:
		put(g.heroes[0], from)
		var d := 0.0
		var at := from
		for p in g.find_path(g.heroes[0], to):
			d += at.distance_to(p)
			at = p
		return d if at.distance_to(to) < 90 else INF
	var line := GameMap.trails[0]
	ok("the long way round leads out of lane 1 and back into it", GameMap.road(line[0]) < GameMap.LANE_HALF and GameMap.road(line[line.size() - 1]) < GameMap.LANE_HALF and walk.call(line[line.size() / 2], line[0]) < 6000)
	var reach := []
	for s in [0.3624, 0.2084]:   # how near it comes to the towers on the way
		for from in [s * GameMap.lengths[0], (1 - s) * GameMap.lengths[0]]:
			var b := 1e9
			for p in line:
				b = minf(b, p.distance_to(GameMap.beside(0, from, -175.0)))
			reach.append(roundi(b))
	ok("and stays out of reach of the towers beside it", reach.min() > Data.STRUCT.tower1.range + 50, reach)

## The corner of each base, where its heroes arrive, heal and shop.
func _terraces() -> void:
	fresh()
	var odd := 0
	for b in GameMap.blocks:
		var m := GameMap.mir(Vector2(b.x, b.y))
		odd += int(not Array(GameMap.blocks).any(func(o): return Vector2(o.x, o.y).distance_to(m) < 0.5 and is_equal_approx(o.z, b.z)))
	ok("whatever stands on one terrace stands on the other too", odd == 0 and GameMap.blocks.size() > 40, [GameMap.blocks.size(), odd])
	for h: Unit in g.heroes:
		var c: Vector2 = GameMap.CORNER[h.team]
		var out_: Vector2 = (GameMap.THRONE[h.team] - c).normalized()
		var healed := []
		for p: Vector2 in [GameMap.HOME[h.team], GameMap.MARKET[h.team] + out_.orthogonal() * 170 * (1 if h.team == 0 else -1) * -1, c + out_ * (GameMap.TERRACE - 60), c + out_ * (GameMap.TERRACE + 60)]:
			h.hp = h.max_hp * 0.3
			put(h, p)
			g.step()
			healed.append([h.hp > h.max_hp * 0.304, g.at_shop(h)])
		ok("%s heals and shops all over the terrace, and not a step outside" % h.sub, healed.slice(0, 3).all(func(x): return x[0] and x[1]) and not healed[3][0] and not healed[3][1], healed)
		h.hp = h.max_hp * 0.3
		put(h, GameMap.HOME[1 - h.team])
		g.step()
		ok("but not on the other side's", h.hp < h.max_hp * 0.304 and not g.at_shop(h))
		# out through the door, and not through the wall
		put(h, GameMap.HOME[h.team])
		g.move(h, GameMap.THRONE[h.team] + out_ * 300)
		var nearest := 1e9
		for i in 300:
			g.step()
			for b in GameMap.blocks:
				nearest = minf(nearest, h.pos.distance_to(Vector2(b.x, b.y)) - b.z)
		ok("the door leads out", h.pos.distance_to(c) > GameMap.TERRACE + 300 and nearest > 0, [roundi(h.pos.distance_to(c)), roundi(nearest)])
		var side := Vector2.from_angle(GameMap.fences(h.team)[0].x + 0.2)
		put(h, c + side * (GameMap.TERRACE + 200))
		g.move(h, h.pos)
		h.path = PackedVector2Array([c + side * (GameMap.TERRACE - 200)])
		h.path_i = 0
		var least := 1e9
		for i in 60:
			g.step()
			least = minf(least, h.pos.distance_to(c))
		ok("and nobody walks through the wall", least > GameMap.TERRACE, roundi(least))

## Each spring strikes enemies on its terrace, and computer players know better than to go there.
func _guard() -> void:
	var G := Data.GUARD
	for team in 2:
		fresh([{ id = "jacques", team = 0 }, { id = "jacques", team = 1 }])   # Augustine puts off part of every blow
		var c: Vector2 = GameMap.CORNER[1 - team]
		var out_: Vector2 = (GameMap.THRONE[1 - team] - c).normalized()
		var h: Unit = g.heroes[team]
		var o: Unit = g.heroes[1 - team]
		h.regen = 0
		h.armor = 900
		h.mres = 900
		put(o, GameMap.HOME[1 - team])
		put(h, c + out_ * (GameMap.TERRACE + 2))
		run(2, func(): put(h, h.pos))
		ok("side %d: nothing happens in front of the enemy's terrace" % team, h.hp == h.max_hp and h.trespass == 0)
		var on := c + out_ * (GameMap.TERRACE - 40)
		put(h, on)
		run(G.wait - 0.1)
		ok("nor at once on it", h.hp == h.max_hp and h.trespass > 0, h.trespass)
		put(h, c + out_ * (GameMap.TERRACE + 20))
		run(0.1)
		put(h, on)
		run(G.wait - 0.1)
		ok("and whoever leaves starts over", h.hp == h.max_hp)
		run(0.15)
		ok("then it takes its share, whatever armor they have", absf(h.hp - h.max_hp * (1 - G.share)) < 2, h.hp / h.max_hp)
		run(G.beat)
		ok("and again at every beat", absf(h.hp - h.max_hp * (1 - 2 * G.share)) < 3, h.hp / h.max_hp)
		var time: float = G.wait + 0.05 + G.beat
		while not h.dead and time < 9:
			g.step()
			time += 1 / 30.0
		ok("until they fall, in about two seconds", h.dead and absf(time - 2.0) < 0.15, time)
		ok("which is nobody's kill", o.kills == 0 and h.deaths == 1 and o.hp == o.max_hp)
		h.respawn = 0
		run(0.1)
		g.damage(o, h, 5, "phys")
		put(h, on)
		run(2.2, func(): if h.dead: g.stop(o))
		ok("unless somebody fought them just before", h.dead and o.kills == 1, o.kills)
		h.respawn = 0
		run(0.1)
		put(o, GameMap.HOME[1 - team])
		put(h, on)
		h.immune = 3
		run(2)
		ok("whoever cannot be hurt is not", h.hp == h.max_hp)

	fresh()
	var j := g.heroes[0]
	put(j, GameMap.HOME[1])
	put(g.heroes[1], Vector2(5200, 5200))
	run(0.3)
	ok("its side sees whoever it is about to strike, with nobody at home", not j.hidden[1])

	# troops
	var c: Vector2 = GameMap.CORNER[1]
	g.next_wave = 0
	run(0.2)
	var t: Unit = g.units.filter(func(u): return u.kind == "troop" and u.team == 0)[0]
	var theirs: Unit = g.units.filter(func(u): return u.kind == "troop" and u.team == 1)[0]
	for i in 75:
		put(t, GameMap.HOME[1] + Vector2(150, 60))
		put(theirs, GameMap.HOME[1] - Vector2(150, 60))
		g.step()
	ok("troops fall to it too, but not its own", t.dead and not theirs.dead and theirs.trespass == 0)

	# computer players: an enemy nearly dead, safe at home, and two who would love to have them
	for team in 2:
		for who in ["augustine", "jacques", "golem"]:
			g = Game.new([{ id = who, team = team, bot = "hard" }, { id = who, team = team, bot = "hard" }, { id = "swan", team = 1 - team }], 3)
			var prey := g.heroes[2]
			var corner: Vector2 = GameMap.CORNER[1 - team]
			var way: Vector2 = (GameMap.THRONE[1 - team] - corner).normalized()
			g.next_wave = 1e9
			var deepest := [1e9]   # a list, or the function below would change only its own copy
			for i in 2:
				g.heroes[i].level = 9
				g.heroes[i].know(3)
				g.recalc(g.heroes[i])
				put(g.heroes[i], corner + way * (GameMap.TERRACE + 300 + i * 90))
			put(prey, corner + way * (GameMap.TERRACE + 60))
			g.move(prey, GameMap.HOME[1 - team])
			run(12, func():
				prey.hp = maxf(prey.hp, prey.max_hp * 0.2) if prey.trespass == 0 and not prey.dead else prey.hp
				for i in 2:
					g.heroes[i].hp = g.heroes[i].max_hp if g.heroes[i].trespass <= 0 else g.heroes[i].hp
					deepest[0] = minf(deepest[0], g.heroes[i].pos.distance_to(corner)))
			ok("%s does not follow anyone onto their terrace" % who, deepest[0] > GameMap.TERRACE, roundi(deepest[0]))
			var b := g.heroes[0]
			put(b, corner + way * (GameMap.TERRACE - 330))
			b.hp = b.max_hp
			g.stop(b)
			var gone := 9.0
			for i in 75:
				g.step()
				if b.trespass == 0 and not b.dead:
					gone = minf(gone, i / 30.0)
			ok("and one who was carried there gets out alive", gone < 2, gone)

func _night() -> void:
	var R := Data.RULES
	var smooth := true
	var was := Hours.dark(0)
	for i in range(1, int(Hours.ROUND * 3 * 10)):
		var now := Hours.dark(i / 10.0)
		smooth = smooth and absf(now - was) < 0.02
		was = now
	ok("the light comes and goes without a jump, over three days", smooth)
	ok("day at the start, night after it, then day again", Hours.dark(0) == 0 and Hours.dark(R.day / 2) == 0 and Hours.dark(R.day + R.night / 2) == 1 and Hours.dark(Hours.ROUND + R.day / 2) == 0)
	ok("half light as it changes", absf(Hours.dark(R.day) - 0.5) < 0.01 and absf(Hours.dark(Hours.ROUND) - 0.5) < 0.01)
	ok("the clock knows how long is left", is_equal_approx(Hours.left(R.day - 10), 10) and is_equal_approx(Hours.left(R.day + 10), R.night - 10) and Hours.nights(10) == 0 and Hours.nights(R.day + 1) == 1 and Hours.nights(Hours.ROUND + 5) == 1)
	fresh()
	var j := g.heroes[0]
	var a := g.heroes[1]
	var p := GameMap.at(1, GameMap.lengths[1] / 2)
	put(j, p)
	put(a, p + GameMap.dir(1, GameMap.lengths[1] / 2) * 950)
	g.rehash()
	g._look()
	ok("by day a hero sees another 950 away", g.sees(0, a) and g.sees(1, j))
	g.t = R.day + 60
	g._look()
	ok("and not by night", not g.sees(0, a) and not g.sees(1, j))
	put(a, p + GameMap.dir(1, GameMap.lengths[1] / 2) * 700)
	g.rehash()
	g._look()
	ok("unless they come closer", g.sees(0, a) and g.sees(1, j))
	var tower: Unit = g.structs[0][1].tower1
	ok("towers see as far as by day", g.sight(tower) == R.sight_struct)

## Straight over an altar, and with the urn from one to the other while the great serpent is up in between.
func _way_round() -> void:
	fresh()
	var j := g.heroes[0]
	var at := GameMap.altars[0]
	put(j, at - Vector2(300, 0))
	g.move(j, at + Vector2(300, 0))
	run(4)
	ok("an altar in the way holds nobody up", j.pos.x > at.x + 200, j.pos - at)
	g.next_serpent = 0.1
	run(Data.SERPENT.warns + Data.SERPENT.rises + 1)
	put(j, at + Vector2(80, 0))
	g.move(j, GameMap.altars[1])
	var near := [1e9]
	run(27, func():
		near[0] = minf(near[0], j.pos.distance_to(Serpent.place()))
		j.hp = j.max_hp)
	ok("nor does the serpent", g.serpent_up and j.pos.distance_to(GameMap.altars[1]) < 100 and near[0] > Data.SERPENT.r, [near[0], j.pos.distance_to(GameMap.altars[1])])

func _say(what: String) -> Array:
	return g.events.filter(func(e): return e.k == "urn" and e.what == what)

## The golden urn: where it comes down, who gets it, how it is knocked loose, and what it pays.
func _urn() -> void:
	var U := Data.URN
	var four := [{ id = "jacques", team = 0 }, { id = "leshy", team = 0 }, { id = "augustine", team = 1 }, { id = "swan", team = 1 }]
	fresh(four)
	var from := GameMap.altars[0]
	ok("the altars are each other's mirror image, one on each bank", GameMap.altars[1].distance_to(GameMap.mir(from)) < 0.01 and Scenery.side(from) * Scenery.side(GameMap.altars[1]) < 0)
	var homes := [from.distance_to(g.heroes[0].home), from.distance_to(g.heroes[2].home)]
	ok("each is about as far from one side's home as from the other's", absf(homes[0] - homes[1]) < 400, homes)
	for p in GameMap.altars:
		ok("it is on dry land where nothing grows", absf(Scenery.river(p)) > 300 and GameMap.brush_near(p, 200) < 0 and Array(GameMap.trees).all(func(t): return Vector2(t.x, t.y).distance_to(p) > 200))
	ok("it is not there from the start", Urn.the(g).is_empty() and g.next_urn == U.first)
	var j := g.heroes[0]
	var l := g.heroes[1]
	var a := g.heroes[2]
	g.next_urn = 0.1
	run(0.2)
	var z := Urn.the(g)
	ok("then it starts to come down", not z.is_empty() and z.falls > 0 and _say("comes").size() == 1)
	var far: Vector2 = GameMap.altars[z.to]
	put(j, z.pos + Vector2(70, 0))
	run(3)
	ok("nobody can take it out of the air", z.host == null and z.held == 0)
	run(U.falls - 3)
	ok("it lands", z.falls == 0 and _say("lands").size() == 1)
	z.held = 0.0
	put(a, z.pos - Vector2(70, 0))
	j.dmg = 0
	a.dmg = 0
	run(2)
	ok("nobody gets it while both sides stand there", z.host == null and z.held < 0.2, z.held)
	put(a, a.home)
	run(U.take + 0.3)
	ok("one who stands there alone does", z.host == j and j.urn and _say("taken").size() == 1)
	ok("they walk faster with it", is_equal_approx(g.speed(j) / j.ms, 1 + U.quick), g.speed(j) / j.ms)
	g.start_recall(j)
	ok("but cannot go home by magic", j.recall <= 0)
	put(j, j.pos + Vector2(0, 300))
	run(0.1)
	ok("it goes along with them", z.pos.distance_to(j.pos) < 30)
	# knocked loose
	put(a, j.pos + Vector2(600, 0))
	g.damage(a, j, 10, "phys", { atk = true })
	ok("an attack from afar does not knock it loose", j.urn)
	put(a, j.pos + Vector2(120, 0))
	g.damage(a, j, 10, "magic")
	ok("nor does an ability that only hurts", j.urn)
	g.damage(l, j, 10, "phys", { atk = true })
	ok("nor their own side", j.urn)
	g.damage(a, j, 10, "phys", { atk = true })
	ok("an enemy's attack from close by does", not j.urn and z.host == null and _say("falls").size() == 1)
	put(a, a.home)
	put(j, z.pos)
	run(U.rests - 0.1)
	ok("for a moment it lies there", z.host == null and z.held < 0.05, z.held)
	run(U.take + 0.3)
	ok("and then anybody can take it again", z.host == j)
	j.stun = 0.5
	run(0.1)
	ok("a stun makes them drop it", not j.urn and z.host == null)
	run(3)
	Urn.give(g, z, j)
	g.put_down(j)
	ok("they can put it down", not j.urn and _say("put").size() == 1)
	run(U.shy - 0.3)
	ok("without picking it up again at once", z.host == null)
	Urn.give(g, z, j)
	j.hp = 1
	g.damage(a, j, 9999, "pure")
	run(0.1)
	ok("the dead let go of it", j.dead and not j.urn and z.host == null)
	# brought home
	z.left = U.fresh + U.fades - 1.0
	for h in g.heroes:
		h.earned = 1000
	var was := [l.offerings, j.offerings, a.offerings]
	var before := l.s.duplicate()
	var pays := Urn.pays(g, z, 0)
	Urn.give(g, z, l)
	put(l, far + Vector2(60, 0))
	run(U.gives + 0.2)
	var home := _say("home")
	ok("it is poured out at the other altar", home.size() == 1 and z.done and not l.urn)
	ok("which pays the whole side", absf(l.offerings - was[0] - pays * U.courier) < 30 and j.offerings - was[1] >= pays * (1 - U.courier) - 1, [pays, l.offerings - was[0], j.offerings - was[1]])
	ok("and not the other", a.offerings - was[2] < 30, a.offerings - was[2])
	ok("and blesses whoever brought it", l.blest.values().reduce(func(x, y): return x + y) == U.draws and l.s != before, l.blest)
	run(2)
	ok("then it is gone", Urn.the(g).is_empty())
	g.next_urn = 0.1
	run(0.3)
	ok("the next one comes down on the other altar", Urn.the(g).pos.distance_to(far) < 1)
	# what it is worth
	z = Urn.the(g)
	z.falls = 0.0
	var full := Urn.pays(g, z, 0)
	g.heroes[2].earned = 9000
	ok("a side that is far behind gets more", Urn.pays(g, z, 0) > full * 1.4 and Urn.pays(g, z, 1) == full, [full, Urn.pays(g, z, 0)])
	z.left = U.fades / 2.0
	ok("it is worth less the longer it takes", absf(Urn.pays(g, z, 1) - full / 2.0) <= 10, Urn.pays(g, z, 1))
	Urn.give(g, z, a)
	run(U.fades / 2.0 + 0.2)
	ok("and in the end nothing is left of it", z.done and not a.urn and _say("gone").size() == 1)
	run(2)
	g.next_urn = 0.1
	run(U.falls + U.waits + 1, func(): for h in g.heroes: put(h, h.home))
	ok("nobody has to take it", _say("gone").size() == 2 and (Urn.the(g).is_empty() or Urn.the(g).done))
