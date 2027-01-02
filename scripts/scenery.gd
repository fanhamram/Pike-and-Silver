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
	menhir_0 = [115.0, 1.0, 0.0], menhir_1 = [115.0, 1.0, 0.0], menhir_2 = [115.0, 1.0, 0.0],   # the two rings
	temple = [165.0, 0.0, 0.0], hypostyle = [165.0, 0.0, 0.0], sphinx = [150.0, 0.0, 0.0],
	lavender = [44.0, 0.0, 4.0], broom = [44.0, 0.0, 4.0], thyme = [40.0, 0.0, 3.0], aloe = [62.0, 0.0, 2.0], jars = [52.0, 0.0, 0.0],
	stone_lime = [26.0, 0.0, 0.0], stone_sand = [26.0, 0.0, 0.0], tuft = [30.0, 0.0, 5.0], bloom = [30.0, 0.0, 5.0],
	wall_greek = [96.0, 0.0, 0.0], gate_greek = [118.0, 0.0, 0.0], wall_desert = [96.0, 0.0, 0.0], gate_desert = [125.0, 0.0, 0.0], stall = [100.0, 0.0, 0.0],
	reed = [44.0, 0.0, 7.0], papyrus = [46.0, 0.0, 7.0], lily = [40.0, 0.0, 0.0],
	brush_greek = [56.0, 0.0, 6.0], brush_desert = [60.0, 0.0, 6.0] }
## Pieces whose painted colour is shifted a little in the game.
const GRADE := { palm = Color(0.95, 0.94, 0.80), palm_twin = Color(0.95, 0.94, 0.80), olive = Color(0.90, 0.95, 0.90), reed = Color(1.35, 1.3, 1.1), papyrus = Color(1.35, 1.25, 1.0), lily = Color(1.2, 1.2, 1.1) }
## Each Greek piece and what stands in its place across the map.
const TWIN := { olive = "palm", cypress = "palm_twin", rock_lime_a = "rock_sand_a", rock_lime_b = "rock_sand_b", column = "obelisk", temple = "hypostyle", lavender = "aloe", broom = "aloe", thyme = "tuft", stone_lime = "stone_sand", tuft = "tuft", bloom = "tuft", reed = "papyrus", lily = "lily", brush_greek = "brush_desert", menhir_0 = "menhir_0", menhir_1 = "menhir_1", menhir_2 = "menhir_2" }

## The river between the two halves. Everyone wades through it at full speed, except in the rain: then it carries them, see scripts/weather.gd.
## Its course bends round both shops and past the thick of the trees, and is the same seen from either side.
## It is written twice, here and in shaders/land.gdshaderinc. Change both together.
const RIVER_HALF := 190.0
const BENDS := [[-373.0, 8916.0], [311.0, 4947.0], [-125.0, 2574.0]]   ## [how far, over what length]

## How far `p` is from the middle of the river: below zero on The Pantheon's bank, above on The Balance's.
static func river(p: Vector2) -> float:
	var a := (p.x + p.y - SIZE) / sqrt(2.0)
	var mid := 0.0
	var slope := 0.0
	for b in BENDS:
		mid += b[0] * sin(TAU / b[1] * a)
		slope += b[0] * TAU / b[1] * cos(TAU / b[1] * a)
	return ((p.x - p.y) / sqrt(2.0) - mid) / sqrt(1 + slope * slope)

## A point in the river's middle, `a` along the line between the other two corners. The map's centre is zero.
static func river_at(a: float) -> Vector2:
	var mid := 0.0
	for b in BENDS:
		mid += b[0] * sin(TAU / b[1] * a)
	return Vector2(SIZE + (a + mid) * sqrt(2.0), SIZE + (a - mid) * sqrt(2.0)) / 2

## Which way it flows at `p`: toward the south-east, along its bends.
static func current(p: Vector2) -> Vector2:
	var a := (p.x + p.y - SIZE) / sqrt(2.0)
	var slope := 0.0
	for b in BENDS:
		slope += b[0] * TAU / b[1] * cos(TAU / b[1] * a)
	return Vector2(1 + slope, 1 - slope).normalized()

## Above zero on The Balance's half.
static func side(p: Vector2) -> float:
	return river(p)

const ALTAR := 135.0      ## how far from the middle of an altar no scenery stands

## Everything to draw: piece name -> list of { p, a (turn), s (size), t (stretch upward), c (tint), far (too far out for its shadow to matter) }
static func plan() -> Dictionary:
	var out := {}
	var r := RandomNumberGenerator.new()
	r.seed = 1622
	var white := Color.WHITE
	var put := func(n: String, p: Vector2, s := 1.0, c := white, a := INF, t := 1.0, far := false) -> void:
		var turn := r.randf() * TAU if a == INF else a
		if GameMap.altars.any(func(at): return at.distance_to(p) < ALTAR):   # the slabs of the altars lie bare
			return
		if not out.has(n):
			out[n] = []
		out[n].append({ p = p, a = turn, s = PIECES[n][0] * s, t = t, c = c, far = far })
	var shade := func(lo: float) -> Color:
		var k := r.randf_range(lo, 1.0)
		return Color(k, k, k * r.randf_range(0.94, 1.0))
	# On the walkable ground. Spots come in pairs: one, then its mirror image.
	var land := FastNoiseLite.new()
	land.seed = 3
	land.frequency = 0.0016
	var wild := GameMap.trees.size() - GameMap.stones.size() - GameMap.beacons.size()
	for i in GameMap.stones.size():
		var tr := GameMap.trees[GameMap.trees.size() - GameMap.stones.size() + i]
		put.call("menhir_%d" % GameMap.stones[i].kind, Vector2(tr.x, tr.y), tr.z / 50, white, GameMap.stones[i].turn)
	for i in range(0, wild, 2):
		var tr := GameMap.trees[i]
		var p := Vector2(tr.x, tr.y)
		var k := r.randf()
		var stony := land.get_noise_2d(p.x, p.y) > 0.12
		var n := ("rock_lime_a" if k < 0.34 else "rock_lime_b" if k < 0.62 else "column" if k < 0.72 else "olive" if k < 0.9 else "cypress") if stony else ("olive" if k < 0.62 else "cypress" if k < 0.93 else "rock_lime_b")
		if absf(river(p)) < RIVER_HALF + 20 and not n.begins_with("rock"):   # nothing grows in the current, so what stands there is a boulder
			n = "rock_lime_a" if k < 0.5 else "rock_lime_b"
		var a := r.randf() * TAU
		var t := r.randf_range(0.92, 1.14)
		for q: Vector2 in [p, GameMap.mir(p)]:
			put.call(n if side(q) < 0 else TWIN[n], q, tr.z / 50, shade.call(0.88), a, t)
	# Past the edge, where nobody walks.
	var marks: Array[Vector2] = []
	for l in [0, 3]:
		for n in 6:
			var at: float = [0.129, 0.282, 0.4345, 0.587, 0.74, 0.893][n] * GameMap.lengths[l]
			var p := Vector2.ZERO
			for off in [640.0, 560.0, 1180.0, 1400.0]:   # between the lane and the trail outside it where there is room, and beyond both where there is not
				p = GameMap.beside(l, at, -off if l == 0 else off)
				if GameMap.trail(p) > 330 and GameMap.glade(p) > 170:
					break
			if not GameMap.is_outside(p) or absf(river(p)) < 420 or GameMap.trail(p) <= 330 or GameMap.glade(p) <= 170:
				continue
			var a := -GameMap.dir(l, at).angle()
			var greek := side(p) < 0
			marks.append(p)
			put.call("temple" if greek else ("hypostyle" if n % 2 == 0 else "sphinx"), p, 1.0, white, a if l == 0 else a + PI)
	_sanctuaries(put)
	for tr in GameMap.forest:
		var p := Vector2(tr.x, tr.y)
		var near := behind(p)
		for q in marks:
			near = near or q.distance_to(p) < 300
		if near or absf(river(p)) < RIVER_HALF + 70:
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
		if d < 195 or GameMap.trail(p) < GameMap.TRAIL_HALF + 20 or GameMap.in_base(p) >= 0 or absf(p.distance_to(GameMap.CORNER[0 if side(p) < 0 else 1]) - GameMap.BASE_R) < 90 or (d > 520 and GameMap.is_outside(p) and GameMap.trail(p) > GameMap.TRAIL_OPEN + 40) or _taken(p, 70) or absf(river(p)) < RIVER_HALF + 45:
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
			if GameMap.road(p) > 168 and GameMap.in_base(p) < 0 and GameMap.brush_near(p, 14) < 0:
				put.call("stone_lime" if side(p) < 0 else "stone_sand", p, r.randf_range(0.45, 0.95), shade.call(0.9))
	# And here and there beside the trails, one to a spot and its mirror image.
	for i in range(0, GameMap.trails.size(), 2):
		var line := GameMap.trails[i]
		for k in range(1, line.size() - 1):
			if r.randf() < 0.45:
				continue
			var p := line[k] + (line[k + 1] - line[k]).normalized().orthogonal() * (1 if r.randf() < 0.5 else -1) * r.randf_range(82, 112)
			if GameMap.road(p) < 190 or GameMap.trail(p) < 74 or _taken(p, 60) or absf(river(p)) < RIVER_HALF + 20:
				continue
			var s := r.randf_range(0.4, 0.85)
			for q: Vector2 in [p, GameMap.mir(p)]:
				put.call("stone_lime" if side(q) < 0 else "stone_sand", q, s, shade.call(0.9))
	# Reeds in clumps along the water, clear of the fords, and lilies where the current is slack. Each has its mirror image.
	var along := -7000.0
	while along < 0:
		along += r.randf_range(60, 260)
		for bank: float in [-1.0, 1.0]:
			var c := river_at(along)
			var out_ := (river_at(along + 20) - river_at(along - 20)).normalized().orthogonal() * bank
			var p := c + out_ * (RIVER_HALF - r.randf_range(-8, 26))
			if GameMap.road(p) < 300 or GameMap.trail(p) < 150 or GameMap.ring_at(p, GameMap.RING_R + 60) >= 0 or _taken(p, 80) or r.randf() < 0.35:
				continue
			for j in r.randi_range(1, 4):
				var q := p + Vector2(r.randf_range(-60, 60), r.randf_range(-60, 60))
				var s := r.randf_range(0.65, 1.05)
				var c_: Color = shade.call(0.85)
				for m: Vector2 in [q, GameMap.mir(q)]:
					put.call("reed" if side(m) < 0 else "papyrus", m, s, c_)
			if r.randf() < 0.45:
				var q := c + out_ * r.randf_range(95, 130) + Vector2(r.randf_range(-40, 40), 0)
				if not _taken(q, 60):
					for m: Vector2 in [q, GameMap.mir(q)]:
						put.call("lily", m, r.randf_range(0.75, 1.0), shade.call(0.9))
	_brush(put, r)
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
	if GameMap.brush_near(p, 30) >= 0:
		return true
	for i in GameMap.trees_near(p):
		if p.distance_to(Vector2(GameMap.trees[i].x, GameMap.trees[i].y)) < GameMap.trees[i].z + gap - 50:
			return true
	for c in GameMap.camps:
		if p.distance_to(c) < 215:
			return true
	return p.distance_to(GameMap.SHOPS[0]) < 260 or p.distance_to(GameMap.SHOPS[1]) < 260

## Fills each strip of brush, edge to edge, so that what hides you is what you see. The tint's alpha says which strip it is.
static func _brush(put: Callable, r: RandomNumberGenerator) -> void:
	for n in GameMap.brush.size():
		var b: Dictionary = GameMap.brush[n]
		var twin := GameMap.brush_at(GameMap.mir(GameMap.brush_middle(n)))
		if twin < n:
			continue   # planted along with its mirror image
		var grow := func(p: Vector2) -> void:
			if GameMap.brush_gap(n, p) > -20:
				return
			var k := r.randf_range(0.9, 1.0)
			var size := r.randf_range(0.88, 1.08)
			for q: Vector2 in [p, GameMap.mir(p)]:
				var at := n if q == p else twin
				put.call("brush_greek" if side(q) < 0 and absf(river(q)) > RIVER_HALF + 20 else "brush_desert", q, size, Color(k, k, k, (at + 1) / 64.0))
		if b.has("r"):
			for w in [-50.0, 0.0, 50.0]:
				var wide := TAU / GameMap.RING_PARTS
				var many := roundi(wide * (b.r + w) / 46)
				for i in many:
					var turn: float = b.turn + wide * (i + (0.75 if w == 0 else 0.25)) / many + r.randf_range(-8, 8) / b.r
					grow.call(b.c + Vector2.from_angle(turn) * (b.r + w + r.randf_range(-7, 7)))
			continue
		var d: Vector2 = (b.b - b.a).normalized()
		var l: float = b.a.distance_to(b.b)
		var s := -GameMap.BRUSH_R
		while s < (l + GameMap.BRUSH_R if twin != n else l / 2 - 20):
			for w in [-50.0, 0.0, 50.0]:
				grow.call(b.a + d * (s + (24.0 if w == 0 else 0.0) + r.randf_range(-8, 8)) + d.orthogonal() * (w + r.randf_range(-7, 7)))
			s += 46

## The curved wall of a base, as angles seen from its corner: where it begins, both posts of each gate in turn, and where it ends.
static func posts(team: int) -> Array[float]:
	var first := -PI / 2 if team == 0 else PI / 2
	var post := (GameMap.GATE_HALF + 45) / GameMap.BASE_R
	var g: Array = Array(GameMap.gates[team]).map(func(a): return first + angle_difference(first, a))
	g.sort()
	var ends: Array[float] = [first]
	for a: float in g:
		ends.append_array([a - post, a + post])
	ends.append(first + PI / 2)
	return ends

## Whether a spot belongs to the sanctuary behind a base, where no wild trees grow.
static func behind(p: Vector2) -> bool:
	for team in 2:
		var q: Vector2 = (p - GameMap.CORNER[team]) * (1 if team == 0 else -1)   # the base lies at +x and -y of this
		var long := GameMap.BASE_R + 80
		if q.distance_to(TEMPLE) < 660 or (q.x < 0 and q.x > -330 and q.y > -long and q.y <= 0) or (q.y > 0 and q.y < 330 and q.x < long and q.x >= 0):
			return true
	return false

## What stands outside the walls behind each base, where nobody walks: along both straight walls an avenue that leads to the temple in the corner (scripts/ramparts.gd).
static func _sanctuaries(put: Callable) -> void:
	for team in 2:
		var c: Vector2 = GameMap.CORNER[team]
		var turn := 1.0 if team == 0 else -1.0
		var greek := team == 0
		for i in AVENUE:
			for s in 2:   # the west and the south side of one base, the east and the north side of the other
				var p := c + (Vector2(-150, -avenue(i)) if s == 0 else Vector2(avenue(i), 150)) * turn
				if greek and i % 2 == 1:
					for j in [-1, 1]:
						put.call("cypress", p + Vector2(0, j * 62 if s == 0 else 0) + Vector2(j * 62 if s == 1 else 0, 0), 0.9, Color.WHITE, i + j)
				elif not greek:
					put.call("palm" if i % 2 else "sphinx", p, 0.85, Color.WHITE, float(i) if i % 2 else (PI / 2 if s == 0 else 0.0))

## Where the temple stands, from the corner of a base: away from its floor in both directions.
const TEMPLE := Vector2(-430, 430)

const STRAIGHT := 14          ## how many pieces of wall make one straight side of a base
const AVENUE := 10            ## how many things stand along each avenue

## How far along a wall the `i`th thing in an avenue stands.
static func avenue(i: int) -> float:
	return 110.0 + i * 280

static func _walls(put: Callable) -> void:
	for team in 2:   # the old tree on the terrace, with a bench round it (scripts/terraces.gd)
		put.call("olive" if team == 0 else "palm", GameMap.GROVE[team], 1.5 if team == 0 else 1.45, Color.WHITE, 0.6)
	for team in 2:
		var c: Vector2 = GameMap.CORNER[team]
		var kind := "greek" if team == 0 else "desert"
		var ends := posts(team)
		for a: float in ends.slice(1, -1):
			put.call("gate_" + kind, c + Vector2.from_angle(a) * GameMap.BASE_R, 1.0, Color.WHITE, -a + PI / 2)
		for i in range(0, ends.size(), 2):
			var span := (ends[i + 1] - ends[i]) * GameMap.BASE_R
			var n := maxi(1, roundi(span / 196))
			for j in n:
				var a := lerpf(ends[i], ends[i + 1], (j + 0.5) / n)
				put.call("wall_" + kind, c + Vector2.from_angle(a) * (GameMap.BASE_R - 1), 1.0, Color.WHITE, -a + PI / 2)
		# The two straight sides, past where anyone can walk, so that the paving does not just stop.
		var turn := 1.0 if team == 0 else -1.0
		for i in STRAIGHT:
			var d := (i + 0.5) * 196.0
			put.call("wall_" + kind, c + Vector2(-34, -d) * turn, 1.0, Color.WHITE, -PI / 2 if team == 0 else PI / 2)
			put.call("wall_" + kind, c + Vector2(d, 34) * turn, 1.0, Color.WHITE, 0.0 if team == 0 else PI)
		put.call("gate_" + kind, c + Vector2(-34, 34) * turn, 1.0, Color.WHITE, 0.0)
