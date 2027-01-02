extends SceneTree
## Checks that the scenery only changes the look: godot --headless -s tests/scenery_test.gd
var failed := 0

func ok(what: String, yes: bool, more := "") -> void:
	print("ok    " if yes else "FAIL  ", what, " ", more)
	failed += int(not yes)

func _init() -> void:
	GameMap.build()
	var all := Scenery.plan()
	var spots := {}
	for t in GameMap.trees:
		spots[Vector2i(roundi(t.x), roundi(t.y))] = ""
	var tall := ["olive", "cypress", "rock_lime_a", "rock_lime_b", "column", "palm", "palm_twin", "rock_sand_a", "rock_sand_b", "obelisk", "menhir_0", "menhir_1", "menhir_2", "temple", "hypostyle", "sphinx"]
	var loose := []
	for n in all:
		ok("the model %s is there" % n, ResourceLoader.exists("res://scenery/%s.glb" % n), str(all[n].size()))
		if n in tall:
			for o in all[n]:
				var k := Vector2i(roundi(o.p.x), roundi(o.p.y))
				if spots.has(k):
					spots[k] = n
				elif not GameMap.is_outside(o.p) and o.p not in GameMap.GROVE:   # those two stand in the blocks of the terraces
					loose.append([n, o.p])
	for p in GameMap.beacons:   # the signal fires, which scripts/pyres.gd draws
		spots[Vector2i(roundi(p.x), roundi(p.y))] = "beacon"
	ok("nothing tall stands where you can walk", loose.is_empty(), str(loose.slice(0, 5)))
	ok("everything that blocks the way can be seen", not "" in spots.values())
	var odd := 0
	for t in GameMap.trees:
		var a: String = spots[Vector2i(roundi(t.x), roundi(t.y))]
		var q := GameMap.mir(Vector2(t.x, t.y))
		var b: String = spots[Vector2i(roundi(q.x), roundi(q.y))]
		odd += int(Scenery.TWIN.get(a, "") != b and Scenery.TWIN.get(b, "") != a and not (a == "beacon" and b == a))
	ok("both sides give the same cover", odd == 0, "%d of %d differ" % [odd, GameMap.trees.size()])
	var bent := 0.0
	var close := 1e9
	for i in 400:
		var p := Vector2(randf(), randf()) * GameMap.SIZE
		bent = maxf(bent, absf(Scenery.river(p) + Scenery.river(GameMap.mir(p))))
	for c in GameMap.camps + Array(GameMap.SHOPS):
		close = minf(close, absf(Scenery.river(c)))
	ok("the river is the same seen from both sides", bent < 0.1)
	ok("the river keeps clear of the camps and shops", close > Scenery.RIVER_HALF + 260, str(roundi(close)))
	var said := FileAccess.get_file_as_string("res://shaders/land.gdshaderinc")
	var same := said.contains("RIVER_HALF = %.1f;" % Scenery.RIVER_HALF)
	for b in Scenery.BENDS:
		same = same and said.contains("%.1f" % b[0]) and said.contains("%.1f" % b[1])
	ok("the shaders draw the river where the scripts put it", same)
	var lopsided := 0
	for i in 4000:
		var p := Vector2(randf(), randf()) * GameMap.SIZE
		lopsided += int((GameMap.brush_at(p) < 0) != (GameMap.brush_at(GameMap.mir(p)) < 0))
	ok("brush grows at mirrored spots", lopsided < 8, "%d of 4000 differ" % lopsided)
	var bare := 0
	var stray := 0
	var grown := {}
	for n in ["brush_greek", "brush_desert"]:
		for o in all[n]:
			var b := GameMap.brush_near(o.p, 60.0)
			stray += int(b < 0)
			grown[b] = grown.get(b, 0) + 1
	for n in GameMap.brush.size():
		bare += int(grown.get(n, 0) < 10)
	ok("every strip of brush has plants, and none grow outside one", bare == 0 and stray == 0, "%d bare, %d astray, %s" % [bare, stray, str(grown.values())])
	print(failed, " failed")
	quit(failed)
