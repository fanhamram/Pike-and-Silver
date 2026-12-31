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
	var tall := ["olive", "cypress", "rock_lime_a", "rock_lime_b", "column", "palm", "palm_twin", "rock_sand_a", "rock_sand_b", "obelisk", "temple", "hypostyle", "sphinx"]
	var loose := []
	for n in all:
		ok("the model %s is there" % n, ResourceLoader.exists("res://scenery/%s.glb" % n), str(all[n].size()))
		if n in tall:
			for o in all[n]:
				var k := Vector2i(roundi(o.p.x), roundi(o.p.y))
				if spots.has(k):
					spots[k] = n
				elif not GameMap.is_outside(o.p):
					loose.append([n, o.p])
	ok("nothing tall stands where you can walk", loose.is_empty(), str(loose.slice(0, 5)))
	ok("everything that blocks the way can be seen", not "" in spots.values())
	var odd := 0
	for t in GameMap.trees:
		var a: String = spots[Vector2i(roundi(t.x), roundi(t.y))]
		var q := GameMap.mir(Vector2(t.x, t.y))
		var b: String = spots[Vector2i(roundi(q.x), roundi(q.y))]
		odd += int(Scenery.TWIN.get(a, "") != b and Scenery.TWIN.get(b, "") != a)
	ok("both sides give the same cover", odd == 0, "%d of %d differ" % [odd, GameMap.trees.size()])
	print(failed, " failed")
	quit(failed)
