class_name GameMap
## The battlefield: four lanes joining two corner bases, traced from Adam's sketch.
## The sketch was evened out so that turning the map half way round gives the same map, which keeps it fair.
## Only two lanes are written down. The other two are those same lanes turned around.

const SIZE := 10400.0
const CELL := 50.0
const CELLS := 208
const LANES := 4
## Each was traced from deep inside one base to deep inside the other. CUT points are taken off both ends, and there the circles stand.
const CUT := 8
## Lane 1, the outer lane along the left and top edges, from The Pantheon's side to The Balance's.
const OUTER: PackedVector2Array = [Vector2(358, 8964), Vector2(520, 8314), Vector2(640, 7500), Vector2(610, 6700), Vector2(660, 5500), Vector2(900, 4190), Vector2(1420, 2950), Vector2(2250, 2010), Vector2(3300, 1400), Vector2(4550, 1070), Vector2(5890, 850), Vector2(7230, 660), Vector2(8314, 520), Vector2(8964, 358)]
## Lane 2, the upper of the two middle lanes.
const MIDDLE: PackedVector2Array = [Vector2(828, 9173), Vector2(1202, 8618), Vector2(1700, 7750), Vector2(2280, 6780), Vector2(2940, 5870), Vector2(3650, 5000), Vector2(4390, 4200), Vector2(5130, 3410), Vector2(5930, 2690), Vector2(6840, 2080), Vector2(7750, 1590), Vector2(8618, 1202), Vector2(9173, 828)]

## Trails: narrow footpaths where no tree stands, so that there is more than one way from lane to lane. Each is drawn through its points, and grows again at the mirrored spot.
## The first is a long way round outside lane 1, and the second the river up to it. The third runs the length of the jungle between lanes 1 and 2.
## The rest lead across: from lane 1 to the shop and on to lane 2, twice more between those lanes, and through the thick of the forest between the two middle lanes.
const TRAILS: Array[PackedVector2Array] = [
	[Vector2(780, 4600), Vector2(390, 4280), Vector2(165, 3600), Vector2(340, 2820), Vector2(800, 2200), Vector2(1333, 1713), Vector2(1950, 1000), Vector2(2720, 420), Vector2(3560, 165), Vector2(4280, 370), Vector2(4570, 1000)],
	[Vector2(2155, 2023), Vector2(1720, 1895), Vector2(1333, 1713)],
	[Vector2(1130, 7590), Vector2(1400, 7150), Vector2(1560, 6300), Vector2(2250, 5150), Vector2(2450, 4100), Vector2(2780, 3380), Vector2(3380, 2780), Vector2(4100, 2450), Vector2(5150, 2250), Vector2(6300, 1560), Vector2(7150, 1400), Vector2(7590, 1130)],
	[Vector2(950, 4050), Vector2(1600, 3350), Vector2(2700, 3150)],
	[Vector2(3400, 3350), Vector2(3850, 3850), Vector2(4250, 4350)],
	[Vector2(620, 6000), Vector2(1400, 5700), Vector2(2400, 5250), Vector2(2950, 5850)],
	[Vector2(2350, 6650), Vector2(3350, 6300), Vector2(4250, 6250), Vector2(5300, 7000)],
	[Vector2(1750, 7650), Vector2(2650, 7350), Vector2(3300, 7300), Vector2(4000, 8050)],
	[Vector2(4700, 6000), Vector2(5000, 5500), Vector2(5200, 5200)],
]
## Glades: round clearings with no trees. [middle, radius], and one more at the mirrored spot. The first is in the forest outside the map, where a trail meets the river. The second is the middle of the map, where the great serpent is fought.
const GLADES := [[Vector2(1333, 1713), 430.0], [Vector2(5200, 5200), 460.0]]
const TRAIL_HALF := 72.0      ## half the width of a trail
const TRAIL_CLEAR := 135.0    ## how far from its middle no tree stands
const TRAIL_OPEN := 215.0     ## and how far you can walk from its middle where it leads through the forest outside the map

## The two rings of standing stones, in the river where it crosses a glade. [angle from the way the river runs, in degrees, and which of the three stones stands there].
## They leave four ways in: along the river, wide enough for a ship, and where the trails come from.
const RING_AT := -5200.0      ## along the river from the map's middle. The other is at the mirrored spot
const RING_R := 240.0
const RING_STONES := [[28.0, 0], [80.0, 2], [133.0, 1], [154.0, 0], [206.0, 1], [257.0, 2], [310.0, 0], [332.0, 1]]
const STONE_R := 36.0         ## how much room a stone takes

## The towers of the signal fires: each of these, and one more at the mirrored spot. All stand in the jungle beside a trail, one between an outer and a middle lane on either side of a base.
const BEACONS := [Vector2(2190, 4720), Vector2(5350, 8300)]
const BEACON_R := 66.0        ## how much room a tower takes
const BEACON_CLEAR := 250.0   ## how far from it no tree stands

## The two altars the golden urn is carried between: this one on The Pantheon's bank of the river, between the outer lane and the shop, and one more at the mirrored spot.
const ALTAR := Vector2(2317, 2482)
const ALTAR_CLEAR := 250.0    ## how far from it no tree stands

const FAIRWAY := 130.0        ## how far from the river's middle no boulder lies, so that a ship gets through

const LANE_HALF := 165.0      ## half the width of the road
const SAMPLE := 75.0          ## spacing of the points a lane is stored as
const BASE_R := 2740.0        ## the wall is a quarter circle around the corner
const WALL_HALF := 38.0
const GATE_HALF := 190.0
const CORNER: Array[Vector2] = [Vector2(0, SIZE), Vector2(SIZE, 0)]
## The corner of a base is a terrace of its own, with a low wall round it and one wide way in. There its heroes arrive, heal and shop. See scripts/terraces.gd.
const TERRACE := 1040.0       ## how far from the corner that wall runs
const TERRACE_DOOR := 15.0    ## half the way in, in degrees either side of the line to the throne
const TERRACE_WALL := 27.0    ## half as wide as the wall is thick
const HOME: Array[Vector2] = [Vector2(400, SIZE - 400), Vector2(SIZE - 400, 400)]
const THRONE: Array[Vector2] = [Vector2(1185, SIZE - 1185), Vector2(SIZE - 1185, 1185)]
## What stands in the way there besides the wall: [how far from both straight walls], and the radius.
const WINGS := [Vector2(850, 225), Vector2(225, 850)]
const WING_R := 112.0
const NICHES := [Vector2(100, 440), Vector2(700, 440)]
const NICHE_R := 48.0
const MARKET: Array[Vector2] = [Vector2(850, SIZE - 225), Vector2(SIZE - 850, 225)]   ## the shop
const GROVE: Array[Vector2] = [Vector2(225, SIZE - 850), Vector2(SIZE - 225, 850)]    ## an old tree
const HEALER: Array[Vector2] = [Vector2(100, SIZE - 440), Vector2(SIZE - 100, 440)]   ## who watches over the spring
const BRAZIER: Array[Vector2] = [Vector2(700, SIZE - 440), Vector2(SIZE - 700, 440)]  ## a fire across the water from them
const SHOPS: Array[Vector2] = [Vector2(3050, 3050), Vector2(SIZE - 3050, SIZE - 3050)]
## Neutral camps for one half of the map: [lane, share of the lane, distance to the side]. Mirrored for the other half.
const CAMP_SPOTS := [[0, 0.3145, 640.0], [1, 0.289, -640.0], [2, 0.4112, -720.0], [3, 0.3145, -640.0]]

## Brush: strips of tall plants that hide whoever stands in them. Written down for The Pantheon's half and mirrored for the other,
## so both teams get the same cover. Beside the lanes: [lane, share of the lane, distance to the side].
const BRUSH_LANE := [[0, 0.4236, 250.0], [0, 0.2818, 250.0], [1, 0.4278, 250.0], [1, 0.2779, 250.0], [2, 0.4278, -250.0], [2, 0.2779, -250.0], [3, 0.4236, -250.0], [3, 0.2818, -250.0]]
## Off the lanes: [middle, which way it runs in degrees, length]. The last stands in the river, in sight of the place where the great serpent comes up.
const BRUSH_WILD := [[Vector2(2300, 4200), 135.0, 330.0], [Vector2(5100, 8800), 135.0, 330.0], [Vector2(4400, 5800), 135.0, 340.0], [Vector2(3655, 3060), 77.0, 330.0], [Vector2(4747, 4663), 42.0, 340.0]]
const BRUSH_LENGTH := 400.0   ## of a strip beside a lane
const BRUSH_R := 78.0         ## half the width of a strip
const SHOP_RING := 340.0      ## from a shop to the middle of the ring of brush around it
const RING_PARTS := 4         ## the ring looks whole, but each part is brush of its own, so walking in through one does not show who waits in the others
const BRUSH_CELLS := 416      ## a finer grid than the ground's, so that its edge is where it looks

static var brush: Array[Dictionary] = []    ## { a, b } the two ends of each strip's middle line, or { c, r, turn } a ring's centre and radius and the angle where this part of it begins
static var brush_grid := PackedByteArray()  ## 0 outside, or the strip's number plus one
static var lanes: Array[PackedVector2Array] = []
static var lengths: Array[float] = []
static var gates: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array()]  ## angle of each lane's gate, seen from the base's corner
static var camps: Array[Vector2] = []
static var trees: PackedVector3Array = []   ## x, y, radius
static var rings: Array[Vector2] = []       ## the middles of the two rings of standing stones
static var stones: Array[Dictionary] = []   ## theirs: { kind, turn }, for the last of `trees`
static var beacons: Array[Vector2] = []     ## the towers of the signal fires, which come right before the stones in `trees`
static var blocks: PackedVector3Array = []  ## x, y, radius: what stands in the way on the two terraces, their walls included
static var altars: Array[Vector2] = []      ## the altars of the golden urn
static var forest: PackedVector3Array = []  ## scenery outside the playable edge
static var lane_dist := PackedFloat32Array()
static var trails: Array[PackedVector2Array] = []   ## the line down the middle of each
static var trail_dist := PackedFloat32Array()
static var glades: PackedVector3Array = []          ## x, y, radius
static var border := PackedVector2Array()
static var solid := PackedByteArray()       ## the ground alone: 1 where nobody can walk
static var tree_cells: Dictionary = {}

static func mir(p: Vector2) -> Vector2:
	return Vector2(SIZE - p.x, SIZE - p.y)

## The same lane, as the other team numbers it.
static func mir_lane(l: int) -> int:
	return LANES - 1 - l

## The lane a neutral camp stands beside. The mirrored half numbers its lanes the other way round.
static func camp_lane(camp: int) -> int:
	var n := CAMP_SPOTS.size()
	return CAMP_SPOTS[camp][0] if camp < n else mir_lane(CAMP_SPOTS[camp - n][0])

static func build() -> void:
	if not lanes.is_empty():
		return
	var a := _smooth(OUTER).slice(CUT, -CUT)
	var b := _smooth(MIDDLE).slice(CUT, -CUT)
	lanes = [a, b, _turned(b), _turned(a)]
	for l in lanes:
		lengths.append((l.size() - 1) * SAMPLE)
	for team in 2:
		for l in LANES:
			var g := _crossing(l, team)
			gates[team].append((g - CORNER[team]).angle())
	for p in BEACONS:
		beacons.append_array([p, mir(p)])
	altars = [ALTAR, mir(ALTAR)]
	for c in CAMP_SPOTS:
		camps.append(beside(c[0], c[1] * lengths[c[0]], c[2]))
	for i in CAMP_SPOTS.size():
		camps.append(mir(camps[i]))
	_measure()
	_fence()
	_plant()
	_sow()

static func _smooth(pts: PackedVector2Array) -> PackedVector2Array:
	var c := Curve2D.new()
	for i in pts.size():
		var t := (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]) / 6.0
		c.add_point(pts[i], -t, t)
	c.bake_interval = 20.0
	var n := roundi(c.get_baked_length() / SAMPLE)
	var out := PackedVector2Array()
	for i in n + 1:
		out.append(c.sample_baked(c.get_baked_length() * i / n))
	return out

static func _turned(p: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in range(p.size() - 1, -1, -1):
		out.append(mir(p[i]))
	return out

static func _crossing(l: int, team: int) -> Vector2:
	var best := Vector2.ZERO
	var bd := 1e9
	for p in lanes[l]:
		var d := absf(p.distance_to(CORNER[team]) - BASE_R)
		if d < bd:
			bd = d
			best = p
	return best

## A point `s` along a lane, measured from The Pantheon's end.
static func at(l: int, s: float) -> Vector2:
	var p := lanes[l]
	var f := clampf(s / SAMPLE, 0.0, p.size() - 1.001)
	var i := int(f)
	return p[i].lerp(p[i + 1], f - i)

static func dir(l: int, s: float) -> Vector2:
	return (at(l, s + 60) - at(l, s - 60)).normalized()

static func beside(l: int, s: float, off: float) -> Vector2:
	return at(l, s) + dir(l, s).orthogonal() * -off

## How far along a lane the nearest point to `p` is.
static func along(l: int, p: Vector2) -> float:
	var q := lanes[l]
	var b := 0
	var bd := 1e18
	for i in range(0, q.size(), 3):
		var d := q[i].distance_squared_to(p)
		if d < bd:
			bd = d
			b = i
	for i in range(maxi(0, b - 2), mini(q.size(), b + 3)):
		var d := q[i].distance_squared_to(p)
		if d < bd:
			bd = d
			b = i
	return b * SAMPLE

static func nearest_lane(p: Vector2) -> int:
	var b := 0
	var bd := 1e18
	for l in LANES:
		var d := at(l, along(l, p)).distance_squared_to(p)
		if d < bd:
			bd = d
			b = l
	return b

static func road(p: Vector2) -> float:
	var i := clampi(int(p.x / CELL), 0, CELLS - 1)
	var j := clampi(int(p.y / CELL), 0, CELLS - 1)
	return lane_dist[j * CELLS + i]

## How far `p` is from the middle of the nearest trail, up to 500.
static func trail(p: Vector2) -> float:
	var i := clampi(int(p.x / CELL), 0, CELLS - 1)
	var j := clampi(int(p.y / CELL), 0, CELLS - 1)
	return trail_dist[j * CELLS + i]

## How far `p` is from the edge of the nearest glade: below zero inside it.
static func glade(p: Vector2) -> float:
	var d := 1e9
	for g in glades:
		d = minf(d, p.distance_to(Vector2(g.x, g.y)) - g.z)
	return d

static func in_base(p: Vector2) -> int:
	for t in 2:
		if p.distance_to(CORNER[t]) < BASE_R:
			return t
	return -1

## Whether `p` is on the terrace where that side's heroes arrive, heal and shop.
static func at_home(team: int, p: Vector2) -> bool:
	return p.distance_to(CORNER[team]) < TERRACE

## Where to go instead of `p` for someone of that side who keeps off the enemy's terrace.
static func off_terrace(team: int, p: Vector2, gap := 130.0) -> Vector2:
	var c := CORNER[1 - team]
	if p.distance_to(c) >= TERRACE + gap:
		return p
	return c + (p - c if p.distance_to(c) > 1 else THRONE[1 - team] - c).normalized() * (TERRACE + gap)

## The wall round a terrace, as angles seen from its corner: [where each of its two halves begins, and where it ends].
static func fences(team: int) -> Array[Vector2]:
	var mid := -PI / 4 if team == 0 else PI * 0.75
	var door := deg_to_rad(TERRACE_DOOR)
	return [Vector2(mid - PI / 4, mid - door), Vector2(mid + door, mid + PI / 4)]

static func _fence() -> void:
	for team in 2:
		for f in fences(team):
			var n := ceili((f.y - f.x) * TERRACE / (TERRACE_WALL * 2))
			for i in n + 1:
				var p := CORNER[team] + Vector2.from_angle(lerpf(f.x, f.y, float(i) / n)) * TERRACE
				blocks.append(Vector3(p.x, p.y, TERRACE_WALL))
		for b in [[WINGS, WING_R], [NICHES, NICHE_R]]:
			for q: Vector2 in b[0]:
				var p: Vector2 = CORNER[team] + Vector2(q.x, -q.y) * (1 if team == 0 else -1)
				blocks.append(Vector3(p.x, p.y, b[1]))

## Distance along the wall from the middle of the nearest gate, and which lane that gate is on.
static func gate_at(team: int, p: Vector2) -> Vector2:
	var a := (p - CORNER[team]).angle()
	var b := Vector2(1e9, -1)
	for l in LANES:
		var d := absf(angle_difference(a, gates[team][l])) * BASE_R
		if d < b.x:
			b = Vector2(d, l)
	return b

## The distance from the middle of every square to the nearest of those lines, no further than `most`.
static func _spread(lines: Array[PackedVector2Array], most: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(CELLS * CELLS)
	out.fill(most)
	var reach := int(most / CELL) - 1
	for l in lines:
		for k in range(0, l.size()):
			var p := l[k]
			var ci := int(p.x / CELL)
			var cj := int(p.y / CELL)
			for j in range(maxi(0, cj - reach), mini(CELLS, cj + reach + 1)):
				var dy := (j + 0.5) * CELL - p.y
				var row := j * CELLS
				for i in range(maxi(0, ci - reach), mini(CELLS, ci + reach + 1)):
					var dx := (i + 0.5) * CELL - p.x
					var d := sqrt(dx * dx + dy * dy)
					if d < out[row + i]:
						out[row + i] = d
	return out

static func _measure() -> void:
	lane_dist = _spread(lanes, 1200.0)
	for c in TRAILS:
		var line := _smooth(c)
		trails.append(line)
		trails.append(_turned(line))
	trail_dist = _spread(trails, 500.0)
	for c in GLADES:
		for p: Vector2 in [c[0], mir(c[0])] if c[0] != mir(c[0]) else [c[0]]:
			glades.append(Vector3(p.x, p.y, c[1]))
	border = PackedVector2Array()
	for i in range(0, lanes[0].size(), 3):
		border.append(lanes[0][i])
	border.append(CORNER[1])
	for i in range(lanes[3].size() - 1, -1, -3):
		border.append(lanes[3][i])
	border.append(CORNER[0])
	solid.resize(CELLS * CELLS)
	solid.fill(0)
	for j in CELLS:
		for i in CELLS:
			var p := Vector2((i + 0.5) * CELL, (j + 0.5) * CELL)
			if is_outside(p):
				solid[j * CELLS + i] = 1

## Past the edge of the playable ground: the deep forest beyond the outer lanes.
static func is_outside(p: Vector2) -> bool:
	if p.x < 60 or p.y < 60 or p.x > SIZE - 60 or p.y > SIZE - 60:
		return true
	return road(p) > 470 and trail(p) > TRAIL_OPEN and glade(p) > 0 and in_base(p) < 0 and not Geometry2D.is_point_in_polygon(p, border)

static func _plant() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 1622
	var n := FastNoiseLite.new()
	n.seed = 7
	n.frequency = 0.0011
	n.fractal_octaves = 2
	var gap := 150.0
	var k := int(SIZE / gap)
	for j in k:
		for i in k:
			var p := Vector2((i + 0.5 + r.randf_range(-0.3, 0.3)) * gap, (j + 0.5 + r.randf_range(-0.3, 0.3)) * gap)
			var size := r.randf_range(46, 64)
			if p.y < p.x + 90:
				continue  # plant one half, then turn it around
			var d := road(p)
			if d < 400 or trail(p) < TRAIL_CLEAR + size or glade(p) < size or in_base(p) >= 0 or p.distance_to(CORNER[0]) < BASE_R + 260 or is_outside(p):
				continue
			if n.get_noise_2d(p.x, p.y) < (-0.12 if d < 520 else 0.02) or absf(Scenery.river(p)) < FAIRWAY:
				continue
			var ok := true
			for c in camps:
				if p.distance_to(c) < 330:
					ok = false
			for s in SHOPS:
				if p.distance_to(s) < 420:
					ok = false
			for b in beacons:
				if p.distance_to(b) < BEACON_CLEAR:
					ok = false
			for b in altars:
				if p.distance_to(b) < ALTAR_CLEAR:
					ok = false
			if ok:
				trees.append(Vector3(p.x, p.y, size))
				var q := mir(p)
				trees.append(Vector3(q.x, q.y, size))
	for b in beacons:
		trees.append(Vector3(b.x, b.y, BEACON_R))
	_raise()
	for i in trees.size():
		var t := trees[i]
		for y in range(int((t.y - 130) / 200), int((t.y + 130) / 200) + 1):
			for x in range(int((t.x - 130) / 200), int((t.x + 130) / 200) + 1):
				var c := Vector2i(x, y)
				if not tree_cells.has(c):
					tree_cells[c] = PackedInt32Array()
				tree_cells[c].append(i)
	gap = 190.0
	for j in range(-7, int(SIZE / gap) + 7):
		for i in range(-7, int(SIZE / gap) + 7):
			var p := Vector2((i + 0.5 + r.randf_range(-0.35, 0.35)) * gap, (j + 0.5 + r.randf_range(-0.35, 0.35)) * gap)
			var inside := p.x > -150 and p.y > -150 and p.x < SIZE + 150 and p.y < SIZE + 150
			if inside and (p.x < 0 or p.y < 0 or p.x > SIZE or p.y > SIZE or not is_outside(p) or road(p) < 540 or trail(p) < TRAIL_OPEN + 70 or glade(p) < 90 or in_base(p) >= 0):
				continue
			forest.append(Vector3(p.x, p.y, r.randf_range(62, 90)))

## The standing stones. Each faces the middle of its ring with one carved side and the world with the other.
static func _raise() -> void:
	rings = [Scenery.river_at(RING_AT), Scenery.river_at(-RING_AT)]
	var flow := (Scenery.river_at(RING_AT + 60) - Scenery.river_at(RING_AT - 60)).angle()
	for s in RING_STONES:
		var a: float = flow + deg_to_rad(s[0])
		for i in 2:
			var p := rings[i] + Vector2.from_angle(a + PI * i) * RING_R
			trees.append(Vector3(p.x, p.y, STONE_R))
			stones.append({ kind = s[1], turn = PI / 2 - a - PI * i })

## The ring `p` is in, as far as `r` from its middle, or -1.
static func ring_at(p: Vector2, r: float) -> int:
	for i in rings.size():
		if p.distance_to(rings[i]) < r:
			return i
	return -1

static func _sow() -> void:
	var strips := []
	for c in BRUSH_LANE:
		var s: float = c[1] * lengths[c[0]]
		strips.append([beside(c[0], s, c[2]), dir(c[0], s), BRUSH_LENGTH])
	for c in BRUSH_WILD:
		strips.append([c[0], Vector2.from_angle(deg_to_rad(c[1])), c[2]])
	for c in strips:
		var half: Vector2 = c[1] * (c[2] / 2 - BRUSH_R)
		brush.append({ a = c[0] - half, b = c[0] + half })
		if c[0] != mir(c[0]):
			brush.append({ a = mir(c[0] - half), b = mir(c[0] + half) })
	for s in SHOPS:
		for i in RING_PARTS:
			brush.append({ c = s, r = SHOP_RING, turn = TAU * i / RING_PARTS })
	brush_grid.resize(BRUSH_CELLS * BRUSH_CELLS)
	brush_grid.fill(0)
	var k := SIZE / BRUSH_CELLS
	for n in brush.size():
		var box := Rect2(brush[n].c, Vector2.ZERO).grow(brush[n].r + BRUSH_R) if brush[n].has("r") else Rect2(brush[n].a, Vector2.ZERO).expand(brush[n].b).grow(BRUSH_R)
		for j in range(int(box.position.y / k), int(box.end.y / k) + 1):
			for i in range(int(box.position.x / k), int(box.end.x / k) + 1):
				if brush_gap(n, Vector2(i + 0.5, j + 0.5) * k) < 0:
					brush_grid[j * BRUSH_CELLS + i] = n + 1

## How far `p` is from the edge of a strip of brush: below zero inside it.
static func brush_gap(n: int, p: Vector2) -> float:
	if brush[n].has("r"):
		var q: Vector2 = (p - brush[n].c).rotated(-brush[n].turn)
		var over := fposmod(q.angle(), TAU)
		if over < TAU / RING_PARTS:
			return absf(q.length() - brush[n].r) - BRUSH_R
		var end := Vector2.from_angle(TAU / RING_PARTS if over < PI + PI / RING_PARTS else 0.0)   # the nearer of its two ends
		return q.distance_to(Geometry2D.get_closest_point_to_segment(q, end * (brush[n].r - BRUSH_R), end * (brush[n].r + BRUSH_R)))
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, brush[n].a, brush[n].b)) - BRUSH_R

## Which strip of brush `p` is in, or -1.
static func brush_at(p: Vector2) -> int:
	var k := SIZE / BRUSH_CELLS
	return brush_grid[clampi(int(p.y / k), 0, BRUSH_CELLS - 1) * BRUSH_CELLS + clampi(int(p.x / k), 0, BRUSH_CELLS - 1)] - 1

static func brush_middle(n: int) -> Vector2:
	if brush[n].has("r"):
		return brush[n].c + Vector2.from_angle(brush[n].turn + PI / RING_PARTS) * brush[n].r
	return (brush[n].a + brush[n].b) / 2

## The strip nearest to `p` whose edge is within `reach`, or -1.
static func brush_near(p: Vector2, reach: float) -> int:
	var b := -1
	for n in brush.size():
		var d := brush_gap(n, p)
		if d < reach:
			reach = d
			b = n
	return b

static func trees_near(p: Vector2) -> PackedInt32Array:
	return tree_cells.get(Vector2i(int(p.x / 200), int(p.y / 200)), PackedInt32Array())
