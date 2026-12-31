class_name Scenery
## Where every tree, rock and ruin stands. Only the look: what blocks the way comes from GameMap, and is the same for both teams.
##
## The game calls each spot in GameMap.trees a tree, but any piece as wide as a tree can stand there, so some are rocks or ruins.
## A spot and its mirror image always hold matching pieces (an olive here, a palm there), so both sides give the same cover.

const SIZE := GameMap.SIZE

## name -> [size for a tree spot of radius 50, whether it sinks when it would hide your hero, wind]
const PIECES := {
	olive = [92.0, 1.0, 5.0], cypress = [112.0, 1.0, 4.0], rock_lime_a = [80.0, 1.0, 0.0], rock_lime_b = [84.0, 1.0, 0.0], column = [94.0, 1.0, 0.0],
	palm = [122.0, 1.0, 9.0], palm_twin = [118.0, 1.0, 9.0], rock_sand_a = [80.0, 1.0, 0.0], rock_sand_b = [84.0, 1.0, 0.0], obelisk = [112.0, 1.0, 0.0],
	temple = [165.0, 0.0, 0.0], hypostyle = [165.0, 0.0, 0.0], sphinx = [150.0, 0.0, 0.0],
	lavender = [44.0, 0.0, 4.0], broom = [44.0, 0.0, 4.0], thyme = [40.0, 0.0, 3.0], aloe = [62.0, 0.0, 2.0], jars = [52.0, 0.0, 0.0],
	stone_lime = [26.0, 0.0, 0.0], stone_sand = [26.0, 0.0, 0.0], tuft = [30.0, 0.0, 5.0], bloom = [30.0, 0.0, 5.0],
	wall_greek = [96.0, 0.0, 0.0], gate_greek = [118.0, 0.0, 0.0], wall_desert = [96.0, 0.0, 0.0], gate_desert = [125.0, 0.0, 0.0], stall = [100.0, 0.0, 0.0] }
## Each Greek piece and what stands in its place across the map.
const TWIN := { olive = "palm", cypress = "palm_twin", rock_lime_a = "rock_sand_a", rock_lime_b = "rock_sand_b", column = "obelisk", temple = "hypostyle", lavender = "aloe", broom = "aloe", thyme = "tuft", stone_lime = "stone_sand", tuft = "tuft", bloom = "tuft" }

## Above zero on The Balance's half. Bent a little so that the border is not a ruled line, and the same bend from both sides.
static func side(p: Vector2) -> float:
	return p.x - p.y + 260 * sin((p.x + p.y - SIZE) / 700.0)

## Everything to draw: piece name -> list of { p, a (turn), s (size), t (stretch upward), c (tint), far (too far out for its shadow to matter) }
static func plan() -> Dictionary:
	var out := {}
	var r := RandomNumberGenerator.new()
	r.seed = 1622
	var white := Color.WHITE
	var put := func(n: String, p: Vector2, s := 1.0, c := white, a := INF, t := 1.0, far := false) -> void:
		if not out.has(n):
			out[n] = []
		out[n].append({ p = p, a = r.randf() * TAU if a == INF else a, s = PIECES[n][0] * s, t = t, c = c, far = far })
	var shade := func(lo: float) -> Color:
		var k := r.randf_range(lo, 1.0)
		return Color(k, k, k * r.randf_range(0.94, 1.0))
	# On the walkable ground. Spots come in pairs: one, then its mirror image.
	var land := FastNoiseLite.new()
	land.seed = 3
	land.frequency = 0.0016
	for i in range(0, GameMap.trees.size(), 2):
		var tr := GameMap.trees[i]
		var p := Vector2(tr.x, tr.y)
		var k := r.randf()
		var stony := land.get_noise_2d(p.x, p.y) > 0.12
		var n := ("rock_lime_a" if k < 0.34 else "rock_lime_b" if k < 0.62 else "column" if k < 0.72 else "olive" if k < 0.9 else "cypress") if stony else ("olive" if k < 0.62 else "cypress" if k < 0.93 else "rock_lime_b")
		var a := r.randf() * TAU
		var t := r.randf_range(0.92, 1.14)
		for q: Vector2 in [p, GameMap.mir(p)]:
			put.call(n if side(q) < 0 else TWIN[n], q, tr.z / 50, shade.call(0.88), a, t)
	# Past the edge, where nobody walks.
	var marks: Array[Vector2] = []
	for l in [0, 3]:
		for f in [0.16, 0.3, 0.44, 0.58, 0.72, 0.86]:
			var at: float = f * GameMap.lengths[l]
			var p := GameMap.beside(l, at, -640.0 if l == 0 else 640.0)
			if not GameMap.is_outside(p):
				continue
			var a := -GameMap.dir(l, at).angle()
			var greek := side(p) < 0
			marks.append(p)
			put.call("temple" if greek else ("hypostyle" if int(f * 100) % 4 == 0 else "sphinx"), p, 1.0, white, a if l == 0 else a + PI)
	for tr in GameMap.forest:
		var p := Vector2(tr.x, tr.y)
		var near := false
		for q in marks:
			near = near or q.distance_to(p) < 300
		if near:
			continue
		var greek := side(p) < 0
		var far := GameMap.road(p) > 850 or p.x < 0 or p.y < 0 or p.x > SIZE or p.y > SIZE
		var k := r.randf()
		var s := tr.z / 62 * r.randf_range(0.95, 1.2)
		if greek:
			put.call("cypress" if k < 0.42 else "olive" if k < 0.74 else "rock_lime_a" if k < 0.87 else "rock_lime_b", p, s, shade.call(0.78), INF, 1.0, far)
		elif k < 0.78:   # a desert is emptier than a wood, so one spot in five stays sand
			put.call("palm" if k < 0.26 else "palm_twin" if k < 0.38 else "rock_sand_a" if k < 0.58 else "rock_sand_b", p, s, shade.call(0.82), INF, 1.0, far)
	# Low things you walk over.
	var straw := [Color("e6c778"), Color("d3ab5c"), Color("c8b46a")]
	var green := [Color("9db25a"), Color("86a24c"), Color("b6b866")]
	var petals := [Color("f0503c"), Color("f0503c"), Color("fff4e0"), Color("f2cf52"), Color("b8a0f0")]
	for i in 5200:
		var p := Vector2(r.randf_range(100, SIZE - 100), r.randf_range(100, SIZE - 100))
		var d := GameMap.road(p)
		if d < 195 or GameMap.in_base(p) >= 0 or absf(p.distance_to(GameMap.CORNER[0 if side(p) < 0 else 1]) - GameMap.BASE_R) < 90 or (d > 520 and GameMap.is_outside(p)) or _taken(p, 70):
			continue
		var greek := side(p) < 0
		var k := r.randf()
		if greek:
			if k < 0.05: put.call("lavender", p, r.randf_range(0.7, 1.0), shade.call(0.9))
			elif k < 0.085: put.call("broom", p, r.randf_range(0.6, 0.95), shade.call(0.9))
			elif k < 0.13: put.call("thyme", p, r.randf_range(0.6, 0.95), shade.call(0.85))
			elif k < 0.21: put.call("stone_lime", p, r.randf_range(0.5, 1.3), shade.call(0.9))
			elif k < 0.33:
				var c: Color = petals[r.randi() % 5]
				for j in 3:
					put.call("bloom", p + Vector2(r.randf_range(-32, 32), r.randf_range(-32, 32)), r.randf_range(0.7, 1.05), c)
			else: put.call("tuft", p, r.randf_range(0.7, 1.15), green[r.randi() % 3])
		elif k < 0.045: put.call("aloe", p, r.randf_range(0.6, 1.0), shade.call(0.9))
		elif k < 0.13: put.call("stone_sand", p, r.randf_range(0.5, 1.4), shade.call(0.88))
		elif k < 0.32: put.call("tuft", p, r.randf_range(0.7, 1.2), straw[r.randi() % 3])
	# Kerb stones, so the roads read at a glance.
	for l in GameMap.LANES:
		var s := 0.0
		while s < GameMap.lengths[l]:
			s += r.randf_range(34, 120)
			var p := GameMap.beside(l, s, (1 if r.randf() < 0.5 else -1) * r.randf_range(176, 206))
			if GameMap.road(p) > 168 and GameMap.in_base(p) < 0:
				put.call("stone_lime" if side(p) < 0 else "stone_sand", p, r.randf_range(0.45, 0.95), shade.call(0.9))
	# A ring of stones round each camp, and jars left at the shops.
	for c in GameMap.camps:
		for i in 11:
			put.call("stone_lime" if side(c) < 0 else "stone_sand", c + Vector2.from_angle(i * TAU / 11 + r.randf() * 0.25) * r.randf_range(182, 206), r.randf_range(0.8, 1.5))
	for c in GameMap.SHOPS:
		put.call("stall", c, 1.0, white, 0.0)
		for x in [-1, 1]:
			put.call("jars", c + Vector2(x * 175, 20), 1.0)
	_walls(put)
	return out

static func _taken(p: Vector2, gap: float) -> bool:
	for i in GameMap.trees_near(p):
		if p.distance_to(Vector2(GameMap.trees[i].x, GameMap.trees[i].y)) < GameMap.trees[i].z + gap - 50:
			return true
	for c in GameMap.camps:
		if p.distance_to(c) < 215:
			return true
	return p.distance_to(GameMap.SHOPS[0]) < 260 or p.distance_to(GameMap.SHOPS[1]) < 260

static func _walls(put: Callable) -> void:
	for team in 2:
		var c: Vector2 = GameMap.CORNER[team]
		var kind := "greek" if team == 0 else "desert"
		var ends: Array[float] = []   # the angles of the gate posts, and of both ends of the wall
		var first := -PI / 2 if team == 0 else PI / 2
		var post := (GameMap.GATE_HALF + 45) / GameMap.BASE_R
		var g: Array = Array(GameMap.gates[team]).map(func(a): return first + angle_difference(first, a))
		g.sort()
		ends.append(first)
		for a: float in g:
			for s in [-1, 1]:
				ends.append(a + s * post)
				var q := c + Vector2.from_angle(a + s * post) * GameMap.BASE_R
				put.call("gate_" + kind, q, 1.0, Color.WHITE, -(a + s * post) + PI / 2)
		ends.append(first + PI / 2)
		for i in range(0, ends.size(), 2):
			var span := (ends[i + 1] - ends[i]) * GameMap.BASE_R
			var n := maxi(1, roundi(span / 196))
			for j in n:
				var a := lerpf(ends[i], ends[i + 1], (j + 0.5) / n)
				put.call("wall_" + kind, c + Vector2.from_angle(a) * (GameMap.BASE_R - 1), 1.0, Color.WHITE, -a + PI / 2)
