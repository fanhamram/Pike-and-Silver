extends SceneTree
## Checks what changes on the map during a match: godot --headless -s tests/map_test.gd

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
	_night()
	print("%d failed" % failed)
	quit(1 if failed else 0)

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
