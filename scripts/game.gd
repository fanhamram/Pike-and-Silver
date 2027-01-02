class_name Game
extends RefCounted
## The rules of the match. No drawing and no input in here, so it can also run without a window (see tests/).

const STEP := 1.0 / 30.0
const MUZZLE := 30.0   ## how far in front of a hero their shots start
const FX := Data.EFFECT
const R := Data.RULES
const HASH := 400.0
const HASH_N := 27

var t := 0.0
var tick := 0
var gloom: float:            ## how dark it is, from 0 by day to 1 by night
	get:
		if t != gloom_at:
			gloom_at = t
			gloom = Hours.dark(t)
		return gloom
var gloom_at := -1.0
var wave := 0
var next_wave: float = R.first_wave
var units: Array[Unit] = []
var heroes: Array[Unit] = []
var projs: Array[Dictionary] = []
var zones: Array[Dictionary] = []
var forts: Array[Dictionary] = []  ## those of the zones that are Swan's wagon forts
var events: Array[Dictionary] = []
var camps: Array[Dictionary] = []
var structs := [[], []]           ## [team][lane] -> { tower1, tower2, guardian, circle }
var thrones: Array[Unit] = []
var calls: Array[Dictionary] = [{}, {}]   ## the last call for help on each side. See scripts/calls.gd
var called_at := {}                       ## hero id -> when they last called
var solid_structs: Array[Unit] = []
var solid_near := {}       ## those of them close to each square of 200 by 200
var next_ship: float = Data.SHIP.first   ## seconds until the ship of Isis comes again
var next_storm: float = Data.STORM.first   ## seconds until clouds gather again
var storm := Weather.NEVER        ## when those of the last storm began to
var next_bolt := INF              ## seconds until lightning strikes brush
var ash := PackedByteArray()      ## 1 for each strip of brush that has burnt down and hides nobody
var ships := 0                    ## how many have come
var next_serpent: float = Data.SERPENT.first   ## seconds until the river stirs again
var serpent_up := false           ## the great serpent is there to be fought
var coil := {}                    ## what it is doing, see Serpent
var fires: Array[Dictionary] = [] ## those of the zones that are signal fires somebody lit
var brood := [0.0, 0.0]           ## for how long the serpent's strength still goes into the troops each side summons
var next_urn: float = Data.URN.first   ## seconds until the golden urn comes down again
var urns := 0                     ## how many have
var urn_song := {}                ## where an enemy's hero last heard it: pos, t, and team, the side that did
var winner := -1
var rng := RandomNumberGenerator.new()
var nav: Array[AStarGrid2D] = []
var bots: Bots
var cells: Array = []
var uid := 1

func _init(hero_list: Array, seed_value := 0) -> void:
	GameMap.build()
	if seed_value:
		rng.seed = seed_value
	bots = Bots.new(self)
	cells.resize(HASH_N * HASH_N)
	for i in cells.size():
		cells[i] = []
	for c in GameMap.camps:
		camps.append({ pos = c, at = R.camp_first, alive = 0 })
	for team in 2:
		for l in GameMap.LANES:
			structs[team].append({})
	for l in GameMap.LANES:
		var mine: int = GameMap.mir_lane(l)
		for k in Data.STRUCT_ORDER:
			var p := struct_pos(k, l)
			structs[0][l][k] = _add_struct(k, 0, l, p)
			structs[1][mine][k] = _add_struct(k, 1, mine, GameMap.mir(p))
	for team in 2:
		thrones.append(_add_struct("throne", team, -1, GameMap.THRONE[team]))
	for team in 2:
		nav.append(AStarGrid2D.new())
	regrid()
	for h in hero_list:
		add_hero(h.id, h.team, h.get("bot", ""), h.get("post", 0), h.get("skin", ""))
	rehash()

## Who plays when you pick a hero: [your side, the other side]. Each side has one support as soon as there is an ally to help, a different one on each side,
## and nobody twice while there are heroes enough. After that the same fighters come on both sides, so that neither gains by it,
## starting with those who are neither your pick nor the one you meet. `roll` decides who of the rest you meet.
static func line_up(pick: String, size: int, roll := 0) -> Array:
	var fighters := Data.HEROES.keys().filter(func(k): return not Data.HEROES[k].has("support"))
	var supports := Data.HEROES.keys().filter(func(k): return Data.HEROES[k].has("support"))
	var support: String = pick if pick in supports else supports[posmod(roll, supports.size())]
	supports = supports.filter(func(k): return k != support)
	var theirs: String = supports[posmod(roll, supports.size())] if supports else support
	var others := fighters.filter(func(k): return k != pick)
	for i in posmod(roll, others.size()):
		others.append(others.pop_front())
	var foe: String = others.pop_front()
	var us := [pick, support] + others + [foe] if pick != support else [support] + others + [foe]
	if size == 1:
		return [[pick], [foe]]
	var ours := size - (1 if pick == support else 2)
	var them := [foe, theirs] + others.slice(ours) + ([pick] if pick != support and others.size() < ours else []) + others.slice(0, ours)  # first whoever is not on your side
	var again := others.duplicate()
	again.reverse()  # the last of them starts in an outer lane, and who comes again in a middle one, so the two are not side by side
	again += [foe] if pick == support else [foe, pick]
	for i in maxi(0, size - us.size()):
		us.append(again[i % again.size()])
		them.append(again[i % again.size()])
	return [us.slice(0, size), them.slice(0, size)]

## The lanes those heroes look after at first. Both sides meet in the two middle lanes. With four, each has one more in an outer lane,
## and with six there are two in each middle lane and one in each outer one.
## `lane` is the one you chose. In the other middle lane you keep the same partner, and those who were there take the one you left.
## In an outer lane you go alone and whoever had it takes your place, so that with six there are always two in each middle lane.
## The other side always has somebody in your lane, so you never stand there alone.
static func posts(team: int, size: int, lane := 1) -> Array:
	if size <= 2:
		return [lane, lane].slice(0, size)
	var out := [1, 1, 2, 0, 3, 2].slice(0, size) if size > 4 else [1, 1, 2, 0 if team == 0 else 3]
	if team == 1:
		if size <= 4 and lane == 0:
			out[3] = 0
	elif lane != 1:
		if lane == 2:
			return out.map(func(l): return 3 - l if l in [1, 2] else l)
		out[out.find(lane) if lane in out else 3] = 1
		out[0] = lane
	return out

static func struct_pos(k: String, l: int) -> Vector2:
	if k == "circle":
		return GameMap.at(l, 0)
	var at: float = Data.STRUCT[k].at * GameMap.lengths[l]
	if k == "guardian":
		at = GameMap.along(l, GameMap.CORNER[0] + Vector2.from_angle(GameMap.gates[0][l]) * GameMap.BASE_R) + 230
	return GameMap.beside(l, at, -175.0 if l < 2 else 175.0)

func add(u: Unit) -> Unit:
	u.id = uid
	uid += 1
	u.prev = u.pos
	u.face = angle_out(u.team)
	units.append(u)
	return u

func angle_out(team: int) -> float:
	return -PI / 4 if team != 1 else PI * 0.75

func _add_struct(k: String, team: int, l: int, p: Vector2) -> Unit:
	var d: Dictionary = Data.STRUCT[k]
	var u := Unit.new()
	u.kind = "struct"
	u.sub = k
	u.team = team
	u.lane = l
	u.pos = p
	u.r = d.r
	u.hp = d.hp
	u.max_hp = d.hp
	u.dmg = d.dmg
	u.attack_range = d.range
	u.rate = d.rate
	u.armor = d.armor
	u.mres = d.armor
	u.name = d.name
	u.splash = d.splash
	u.beam = d.get("beam", false)
	add(u)
	if l >= 0:
		u.face = (-GameMap.dir(l, GameMap.along(l, p)) if team else GameMap.dir(l, GameMap.along(l, p))).angle()
	u.home = p + Vector2.from_angle(u.face) * 300  # what it looks at when there is no one to shoot
	return u

func add_hero(id: String, team: int, bot: String, post: int, skin := "") -> Unit:
	var d: Dictionary = Data.HEROES[id]
	var h := Unit.new()
	h.kind = "hero"
	h.sub = id
	h.team = team
	h.name = d.name
	h.r = d.r
	h.bot = bot
	h.post = post
	h.skin = Skins.ok(id, skin)
	var n := heroes.filter(func(o): return o.team == team).size()
	h.home = GameMap.HOME[team] + Vector2.from_angle(n * 1.9) * (40 + 24 * n)  # a spiral, the same for both sides
	h.pos = h.home
	h.offerings = R.start_offerings
	add(h)
	recalc(h)
	h.hp = h.max_hp
	h.mana = h.max_mana
	heroes.append(h)
	return h

func scale_of(h: Unit, cat: String) -> float:
	var b := 0.0
	for st in Data.SCALE[cat].steps:
		if h.spent[cat] >= st[0]:
			b = st[1]
	return b

func recalc(h: Unit) -> void:
	var d := Data.of(h)
	var l := h.level - 1
	var s := {}
	for k in Data.STATS:
		s[k] = 0.0
	h.spent = { steel = 0, health = 0, magic = 0 }
	for id in bag(h):
		var on := Data.spent_on(id)
		for cat in on:
			h.spent[cat] += on[cat]
	for id in bag(h):
		for k in Data.ITEMS[id].s:
			var v: float = Data.ITEMS[id].s[k]
			s[k] = maxf(s[k], v) if Data.STATS[k].has("once") else s[k] + v
	for k in h.blest:   # what the golden urn left on them
		var b: Array = Data.URN.blessings[k]
		s[b[0]] += b[1] * h.blest[k]
	s.cdr = minf(s.cdr, FX.cdr_most)
	if s.grow > 0:
		s.hp += h.grown
	h.s = s
	var fresh := h.max_hp <= 1.0
	var old := h.max_hp
	h.r = d.r
	h.max_hp = roundf((d.hp + d.hp_l * l + s.hp + _beast(h, "beast_hp")) * (1 + scale_of(h, "health")))
	if not h.dead and not fresh:
		h.hp = clampf(h.hp + h.max_hp - old, 1, h.max_hp)
	h.dmg = (d.dmg + d.dmg_l * l + s.dmg + _beast(h, "beast_dmg")) * (1 + scale_of(h, "steel"))
	h.rate = minf(2.2, d.rate * (1 + d.rate_l * l + s.aspd))
	h.attack_range = d.range + gift(h, "reach")
	h.proj = d.proj
	h.ms = d.ms + s.ms
	h.armor = d.armor + d.armor_l * l + s.armor
	h.mres = d.mres
	h.regen = d.regen + l * 0.3 + s.regen
	var m: float = 1 + scale_of(h, "magic") * Data.SCALE.magic.mana  # mana and its regeneration grow with magic
	old = h.max_mana
	h.max_mana = roundf((d.mana + d.mana_l * l + s.mana) * m)
	h.mana_regen = (d.mana_regen + l * 0.25 + s.mana_regen) * m
	if not fresh:
		h.mana = clampf(h.mana + h.max_mana - old, 0, h.max_mana)
	h.power = 1 + s.ap + scale_of(h, "magic")

func emit(k: String, o := {}) -> void:
	o.k = k
	events.append(o)

# ---------------------------------------------------------------- map queries

func regrid() -> void:
	solid_structs.clear()
	solid_near.clear()
	for u in units:
		if u.kind == "struct" and not u.dead and u.sub != "circle":
			solid_structs.append(u)
			for y in range(int((u.pos.y - 260) / 200), int((u.pos.y + 260) / 200) + 1):
				for x in range(int((u.pos.x - 260) / 200), int((u.pos.x + 260) / 200) + 1):
					if solid_near.has(Vector2i(x, y)):
						solid_near[Vector2i(x, y)].append(u)
					else:
						solid_near[Vector2i(x, y)] = [u]
	var n := GameMap.CELLS
	var ground := GameMap.solid.duplicate()
	var circles: Array[Vector3] = []
	for tr in GameMap.trees + GameMap.blocks:
		circles.append(tr)
	for u in solid_structs:
		circles.append(Vector3(u.pos.x, u.pos.y, u.r))
	for c in circles:
		var rad := c.z + 32
		for j in range(maxi(0, int((c.y - rad) / GameMap.CELL)), mini(n, int((c.y + rad) / GameMap.CELL) + 1)):
			for i in range(maxi(0, int((c.x - rad) / GameMap.CELL)), mini(n, int((c.x + rad) / GameMap.CELL) + 1)):
				if Vector2((i + 0.5) * GameMap.CELL - c.x, (j + 0.5) * GameMap.CELL - c.y).length() < rad:
					ground[j * n + i] = 1
	for team in 2:
		var a := nav[team]
		a.region = Rect2i(0, 0, n, n)
		a.cell_size = Vector2.ONE * GameMap.CELL
		a.offset = Vector2.ONE * GameMap.CELL * 0.5
		a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		a.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		a.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		a.update()
		a.fill_solid_region(a.region, false)
		for j in n:
			for i in n:
				if ground[j * n + i]:
					a.set_point_solid(Vector2i(i, j))
		for side in 2:
			for q in _wall_cells(side, team):
				a.set_point_solid(q)

func _wall_cells(side: int, team: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var n := GameMap.CELLS
	var reach := int((GameMap.BASE_R + 100) / GameMap.CELL)
	var i0 := 0 if side == 0 else n - reach
	var j0 := n - reach if side == 0 else 0
	for j in range(j0, j0 + reach):
		for i in range(i0, i0 + reach):
			var p := Vector2((i + 0.5) * GameMap.CELL, (j + 0.5) * GameMap.CELL)
			if absf(p.distance_to(GameMap.CORNER[side]) - GameMap.BASE_R) < GameMap.WALL_HALF + 34:
				var g := GameMap.gate_at(side, p)
				if g.x > GameMap.GATE_HALF - 34 or (team != side and ward_up(side, int(g.y))):
					out.append(Vector2i(i, j))
	return out

## A gate stays shut to the enemy while that lane's guardian stands.
func ward_up(team: int, l: int) -> bool:
	var g: Unit = structs[team][l].get("guardian")
	return g == null or not g.dead

func cell_of(p: Vector2) -> Vector2i:
	return Vector2i(clampi(int(p.x / GameMap.CELL), 0, GameMap.CELLS - 1), clampi(int(p.y / GameMap.CELL), 0, GameMap.CELLS - 1))

func blocked(p: Vector2, team: int) -> bool:
	return p.x < 0 or p.y < 0 or p.x >= GameMap.SIZE or p.y >= GameMap.SIZE or nav[team].is_point_solid(cell_of(p))

func clear(a: Vector2, b: Vector2, team: int) -> bool:
	var n := ceili(a.distance_to(b) / 25.0)
	for i in range(1, n + 1):
		if blocked(a.lerp(b, float(i) / n), team):
			return false
	return true

func free_near(p: Vector2, team: int) -> Vector2:
	p = p.clamp(Vector2.ONE * 65, Vector2.ONE * (GameMap.SIZE - 65))
	if not blocked(p, team):
		return p
	for k in range(1, 40):
		for a in 16:
			var q := p + Vector2.from_angle(a * PI / 8) * k * 40
			if not blocked(q, team):
				return q
	return p

func find_path(u: Unit, to: Vector2) -> PackedVector2Array:
	var out := _way(u, to)
	if serpent_up:
		_skirt(u, out, Serpent.place(), Data.SERPENT.r)
	for p in GameMap.altars:
		_skirt(u, out, p, Data.URN.solid)
	return out

## Leads a path round something that stands in the open, which the grid of ways does not know about.
func _skirt(u: Unit, path: PackedVector2Array, c: Vector2, r: float) -> void:
	var wide := r + u.r + 12
	var from := u.pos
	for i in path.size():
		var to := path[i]
		var q := Geometry2D.get_closest_point_to_segment(c, from, to)
		if q != from and q.distance_to(c) < wide and to.distance_to(c) > wide:
			var side := (q - c).normalized() if q.distance_to(c) > 2 else (to - from).normalized().orthogonal()
			path.insert(i, c + side * (wide + 30))
			return
		from = to

func _way(u: Unit, to: Vector2) -> PackedVector2Array:
	var g := free_near(to, u.team)
	if u.pos.distance_to(g) < 2500 and clear(u.pos, g, u.team):
		return PackedVector2Array([g])
	var from := free_near(u.pos, u.team)
	var raw := nav[u.team].get_point_path(cell_of(from), cell_of(g), true)
	if raw.is_empty():
		return raw
	if raw[raw.size() - 1].distance_to(g) < GameMap.CELL * 1.5:
		raw[raw.size() - 1] = g
	var out := PackedVector2Array()  # pull the string tight
	var cur := u.pos
	var i := 0
	while i < raw.size():
		var j := mini(raw.size() - 1, i + 40)
		while j > i and not clear(cur, raw[j], u.team):
			j -= 4 if j - i > 8 else 1
		out.append(raw[j])
		cur = raw[j]
		i = j + 1
	return out

func rehash() -> void:
	for c in cells:
		c.clear()
	for u in units:
		if not u.dead:
			cells[_hx(u.pos.y) * HASH_N + _hx(u.pos.x)].append(u)

func _hx(v: float) -> int:
	return clampi(int(v / HASH), 0, HASH_N - 1)

## Everything alive whose edge is within `rad` of a point.
func near(p: Vector2, rad: float) -> Array[Unit]:
	var out: Array[Unit] = []
	var w := rad + 120
	var x0 := _hx(p.x - w)
	var x1 := _hx(p.x + w) + 1
	for y in range(_hx(p.y - w), _hx(p.y + w) + 1):
		for i in range(y * HASH_N + x0, y * HASH_N + x1):
			if cells[i]:
				for u: Unit in cells[i]:
					if not u.dead and u.pos.distance_to(p) < rad + u.r:
						out.append(u)
	return out

## Nearest foe of `u` it could hit: kind "" means any but neutrals.
func closest(u: Unit, rad: float, kind := "") -> Unit:
	var b: Unit = null
	var bd := rad
	for o in near(u.pos, rad):
		if o.team != 1 - u.team or o.sub == "banner" or (kind and o.kind != kind) or not vulnerable(o) or o.whirl or not makes_out(u, o) or walled(u.team, u.pos, o.pos):
			continue
		var d := u.pos.distance_to(o.pos) - o.r
		if d < bd:
			bd = d
			b = o
	return b

func collide(u: Unit) -> void:
	for i in GameMap.trees_near(u.pos):
		var tr := GameMap.trees[i]
		_push(u, Vector2(tr.x, tr.y), tr.z + u.r * 0.7)
	for s: Unit in solid_near.get(Vector2i(int(u.pos.x / 200), int(u.pos.y / 200)), []):
		if absf(s.pos.x - u.pos.x) < 190 and absf(s.pos.y - u.pos.y) < 190:
			_push(u, s.pos, s.r + u.r * 0.7)
	for side in 2:
		var c: Vector2 = GameMap.CORNER[side]
		var d := u.pos.distance_to(c)
		if d < GameMap.TERRACE + 100:
			for b in GameMap.blocks:
				_push(u, Vector2(b.x, b.y), b.z + u.r * 0.7)
		var p := GameMap.WALL_HALF + u.r * 0.8
		if absf(d - GameMap.BASE_R) >= p:
			continue
		var g := GameMap.gate_at(side, u.pos)
		var shut := u.team != side and ward_up(side, int(g.y))
		if g.x < GameMap.GATE_HALF - u.r * 0.5 and not shut:
			continue
		u.pos = c + (u.pos - c) / d * (GameMap.BASE_R + (p if d > GameMap.BASE_R else -p))
	for z in forts:
		if z.team != u.team:
			_wall_out(u, z)
	if GameMap.is_outside(u.pos):
		var back := GameMap.at(GameMap.nearest_lane(u.pos), GameMap.along(GameMap.nearest_lane(u.pos), u.pos))
		u.pos = u.prev if not GameMap.is_outside(u.prev) else u.pos.move_toward(back, 30)

func _push(u: Unit, c: Vector2, rad: float) -> void:
	var d := u.pos - c
	var l := maxf(d.length(), 0.5)
	if l < rad:  # slide around it rather than stopping dead
		var side := 1.0 if u.id % 2 else -1.0
		var n := d / l
		u.pos = c + n * rad + Vector2(-n.y, n.x) * side * 1.4

func vulnerable(u: Unit) -> bool:
	if u.doomed:
		return false
	if u.kind != "struct" or u.sub == "banner":
		return true
	if u.sub == "throne":
		for l in structs[u.team]:
			if not l.circle.dead:
				return false
		return true
	for k in Data.STRUCT_ORDER:
		if k == u.sub:
			return true
		if not structs[u.team][u.lane][k].dead:
			return false
	return true

## What `team` must destroy next in a lane, or null when that lane is finished.
func next_target(team: int, l: int) -> Unit:
	for k in Data.STRUCT_ORDER:
		if not structs[1 - team][l][k].dead:
			return structs[1 - team][l][k]
	return thrones[1 - team] if vulnerable(thrones[1 - team]) else null

# ---------------------------------------------------------------- combat

func mitigate(src: Unit, tg: Unit, amt: float, type: String) -> float:
	if type == "pure":
		return amt
	var a := ((tg.mres if type == "magic" else tg.armor + (tg.lent if tg.lent_t > 0 else 0.0)) + tg.crowd * gift(tg, "tough")) * (1 - tg.melt if tg.melt_t > 0 else 1.0) * (1 - tg.shred if tg.shred_t > 0 else 1.0)
	var hero := src != null and src.kind == "hero"
	if hero and type == "phys":
		a *= 1 - src.s.pen
	amt *= 100.0 / (100.0 + a)
	if hero and tg.kind != "struct" and tg.hp < tg.max_hp * gift(src, "below"):  # Wolfe goes for the weak
		amt *= 1 + gift(src, "hunt")
	if tg.kind == "struct":
		if hero:
			amt *= 1 + src.s.siege
		if tg.lane >= 0 and not structs[tg.team][tg.lane].circle.dead:  # hitting a tower with no troops beside you
			var backed := false
			for u in near(tg.pos, 850):
				if u.kind == "troop" and u.team != tg.team and u.maker == null:
					backed = true
					break
			if not backed:
				amt *= 1 - R.backdoor_cut
	return amt

## Drives the white health bars.
func one_hit(h: Unit, tg: Unit) -> bool:
	return (tg.maker == null or tg.team != h.team) and mitigate(h, tg, might(h) * (_boost(h) + headshot(h, tg)) * (2 * Data.CORVINO.part if h.sub == "corvino" else 1.0), "phys") * (1 + Wilds.boon(h, "might")) >= tg.hp

## A hero's attack damage at this moment, with what Osman has gained by fighting and what Kratt has stolen.
static func might(h: Unit) -> float:
	return h.dmg * (1 - h.robbed if h.robbed_t > 0 else 1.0) * (1 + h.fervor * _drums(h)) + h.loot

## What War Drums adds at its height, by its rank.
static func _drums(h: Unit) -> float:
	return Data.at_rank(Data.HEROES.osman.abilities.W, "war", h.ranks.W) if h.sub == "osman" and h.ranks.W > 0 else 0.0

## What Spell-Primed Blade and Cavalry Spurs add to the next attack.
func _boost(h: Unit) -> float:
	if h.kind != "hero":
		return 1.0
	return (1 + h.s.follow if h.follow_t > 0 else 1.0) * (1 + h.s.gallop if h.walk_t >= FX.gallop_after else 1.0)

## What an attack of Jacques's on that target would gain as a headshot, as a share of his attack damage, and 0 when it is not one.
func headshot(h: Unit, tg: Unit) -> float:
	var every := gift(h, "every")
	if every <= 0 or h.tally < every and not lined_up(h, tg):
		return 0.0
	return gift(h, "more" if tg.kind == "hero" else "more_other")

## Whether `tg` has just been trapped or wounded by h, so that he can shoot them in the head without waiting for his count.
static func lined_up(h: Unit, tg: Unit) -> bool:
	return tg.exposed_t > 0 and tg.exposed_to == h

## How far off h can attack that target.
static func reach_to(h: Unit, tg: Unit) -> float:
	return maxf(h.attack_range, gift(h, "far")) if lined_up(h, tg) else h.attack_range

func _expose(src: Unit, tg: Unit) -> void:
	if gift(src, "window") > 0 and tg.kind == "hero" and not tg.dead:
		tg.exposed_to = src
		tg.exposed_t = gift(src, "window")

## Kratt's innate passive: a little more of their attack damage is his, and the time starts over.
func _rob(h: Unit, tg: Unit) -> void:
	var part := gift(h, "steal")
	tg.robbed = minf((tg.robbed if tg.robbed_t > 0 and tg.robbed_by == h else 0.0) + part, part * gift(h, "times"))
	tg.robbed_t = gift(h, "time")
	tg.robbed_by = h
	_count_loot(h)
	emit("steal", { id = h.id, pos = h.pos, at = tg.pos })

func _count_loot(h: Unit) -> void:
	h.loot = 0
	for o in heroes:
		if o.robbed_t > 0 and o.robbed_by == h:
			h.loot += o.dmg * o.robbed

## Augustine's innate passive: who of the other side stands near him, where his own side can see them.
func _count_crowd(h: Unit) -> void:
	h.crowd = heroes.filter(func(o): return o.team != h.team and not o.dead and o.pos.distance_to(h.pos) < gift(h, "near") and sees(h.team, o)).size()

## Wolfe's innate passive: he smells every enemy hero who is nearly done for, and his side sees them for as long as he does.
func _smell(h: Unit) -> void:
	for o in smelled(h):
		o.revealed = maxf(o.revealed, 0.2)

func smelled(h: Unit) -> Array[Unit]:
	var far := gift(h, "scent")
	return heroes.filter(func(o): return o.team != h.team and not o.dead and o.hp < o.max_hp * gift(h, "below") and o.pos.distance_to(h.pos) < far) if far > 0 and not h.dead else [] as Array[Unit]

## Leshy's innate passive: a mushroom where someone he had poisoned fell, for the first hurt hero of his side who gets there.
func _sprout(tg: Unit) -> void:
	for p in tg.poisons:
		if gift(p.src, "mushroom") <= 0 or tg.maker:
			continue
		var old := zones.filter(func(z): return z.look == "mushroom" and z.src == p.src and z.t > 0)
		if old.size() >= gift(p.src, "most"):
			old[0].t = 0
		uid += 1
		var hero := tg.kind == "hero"
		zones.append({ id = uid, look = "mushroom", pos = tg.pos, r = 60.0, t = gift(p.src, "time"), dur = gift(p.src, "time"), src = p.src, team = p.src.team, big = hero,
			heal = gift(p.src, "mushroom") * p.src.power * (gift(p.src, "big") if hero else 1.0) })
		return

func _tick_mushroom(z: Dictionary) -> void:
	var b: Unit = null
	for h in heroes:
		if h.team == z.team and not h.dead and not h.doomed and h.hp < h.max_hp - 1 and h.pos.distance_to(z.pos) < z.r + h.r and (b == null or h.hp / h.max_hp < b.hp / b.max_hp):
			b = h
	if b:
		z.t = 0
		mend(z.src, b, z.heal)
		emit("pluck", { pos = z.pos, team = z.team, id = b.id, big = z.big })

## Osman's innate passive: the blow that would have killed him only starts the clock. Nothing touches his health until it runs out.
func _fights_on(tg: Unit, n: float, by: Unit) -> bool:
	var time := gift(tg, "last")
	if time <= 0 or tg.hp > n:
		return false
	_sprout(tg)
	tg.hp = 1
	tg.immune = time + 1  # kill ends it
	tg.doomed = { t = time, dur = time, by = by }
	tg.poisons.clear()
	tg.fire = {}
	tg.burn = {}
	tg.recall = 0
	if tg.carried == null:
		tg.stun = 0
		tg.root = 0
		tg.slow_t = 0
		tg.mute = 0
	tg.last_hero_t += time  # so that whoever took part now still has when he falls
	for id in tg.fought_by:
		tg.fought_by[id] += time
	emit("doom", { id = tg.id, team = tg.team, pos = tg.pos })
	return true

## Condamne's innate passive: each time she hurts someone, a little more of their armor goes, and the time starts over.
func _soften(src: Unit, tg: Unit) -> void:
	tg.shred = minf((tg.shred if tg.shred_t > 0 else 0.0) + gift(src, "shred"), gift(src, "most"))
	tg.shred_t = gift(src, "time")

## opt: atk (an auto attack), again (the second shot of the same attack), stray (a ball that bounced there by chance), dead (dealt by someone the hero raised), cast (which ability), crit, dot (a beat of something lasting), burn, echo (an item's own damage, which sets off nothing more), from (where the blow came from, if not from src), over (it came down from above or up from the ground, so no shield or wagon stops it)
func damage(src: Unit, tg: Unit, amt: float, type: String, opt := {}) -> float:
	if tg.dead or winner >= 0 or tg.immune > 0 or tg.whirl or not vulnerable(tg):
		return 0.0
	if tg.sub == "banner" and not (src and src.kind == "hero" and opt.has("atk")):
		return 0.0  # only a hero's own attacks bring it down
	var passes := _past_shields(src, tg, opt)
	if passes <= 0:
		return 0.0
	if not opt.has("dot"):
		_unveil(tg)
	elif tg.hid < 1:  # burning or poisoned he cannot fade, but once he has it does not give him away
		tg.hid = 0
	var raw := amt
	amt = mitigate(src, tg, amt, type) * passes
	var by_hero := src != null and src.kind == "hero"
	var on_hero := tg.kind == "hero"
	if by_hero and passes >= 1 and gift(src, "shred") > 0:  # what a planted shield takes does not reach their armor
		_soften(src, tg)
	var by_ability: bool = by_hero and (opt.has("cast") or opt.has("burn"))
	if src and src.weak_t > 0:
		amt *= 1 - src.weak
	if (opt.has("atk") or opt.has("cast")) and caught_out(src, tg):
		amt *= 1 + gift(src, "caught")
	if by_hero:
		amt *= 1 + Wilds.boon(src, "might")
	if src and src.duel and src.duel.on == tg:
		amt *= 1 + src.duel.scorn
	if tg.duel and _meddles(src, tg):
		amt *= 1 - tg.duel.ward
	if on_hero:
		if by_ability and tg.s.ward > 0:
			amt *= 100.0 / (100.0 + tg.s.ward)
		if by_hero and src.s.finish > 0 and tg.hp < tg.max_hp * FX.finish_below:
			amt *= 1 + src.s.finish
		var later := num(tg, "W", "delay")
		if later > 0:
			tg.owed += amt * later
			tg.owed_rate = tg.owed / num(tg, "W", "delay_time")
			tg.owed_to = src
			amt *= 1 - later
		tg.combat = 5
		if by_hero:
			src.combat = 5
			if not opt.has("dead") and not opt.has("dot"):
				src.fray = Data.OSMAN.hold
			tg.fray = Data.OSMAN.hold
			fought(src, tg, not opt.has("dot") and not opt.has("stray"))
			if tg.lent_t > 0:
				helped(tg.lent_by, tg)
			tg.last_hero = src
			tg.last_hero_t = t
		if tg.recall > 0:
			tg.recall = 0
			tg.stun = maxf(tg.stun, R.recall_hit_stun)
			emit("text", { id = tg.id, pos = tg.pos, s = "Recall broken", c = "bad" })
		if by_hero and opt.has("atk"):  # attack a hero and their troops turn on you
			for u in near(src.pos, 750):
				if u.team == tg.team and u.dmg > 0 and u.kind == "troop" and u.pos.distance_to(src.pos) - src.r <= 450.0:
					u.target = src
					u.aggro = 2.2
	if tg.sub == "serpent" and src and src.team < 2:
		coil.by = src.team
	if tg.kind == "neutral" and src:
		for u in near(tg.pos, 500):
			if u.kind == "neutral" and u.camp == tg.camp:
				u.target = src
	if tg.urn and by_hero and src.team != tg.team and opt.has("atk") and passes >= 1:
		Urn.struck(self, tg, src)
	var through := _soak(tg, amt)
	if _cheats(tg, through):
		return amt
	if _fights_on(tg, through, src):
		through = 0
	tg.hp -= through
	_saves(tg)
	tg.hurt = 0.04 if opt.has("dot") or opt.has("beam") else 0.12
	if by_hero:
		var cast: Dictionary = opt.get("cast", {})
		var thirst := gift(src, "thirst") if tg.kind != "struct" else 0.0
		if opt.has("atk") and src.s.ls + thirst > 0 and tg.kind != "struct":
			_lifesteal(src, amt * (src.s.ls + thirst))
		elif thirst > 0 and opt.has("cast"):
			_ability_lifesteal(src, amt * thirst)
		if thirst > 0 and on_hero and (opt.has("atk") or opt.has("cast")):
			emit("drink", { id = src.id, on = tg.id, pos = tg.pos, n = amt * thirst })
		if opt.has("atk"):
			_attack_landed(src, tg, raw, opt.has("again"))
			if on_hero and passes >= 1 and gift(src, "steal") > 0:
				_rob(src, tg)
		if on_hero and cast:
			if src.s.als > 0:
				_ability_lifesteal(src, amt * src.s.als)
			if src.s.burn > 0 and not opt.has("dot"):
				tg.burn = { src = src, n = tg.max_hp * src.s.burn * FX.burn_beat / FX.burn_time, t = FX.burn_time, beat = FX.burn_beat }
			if src.s.aslow > 0 and not opt.has("dot"):
				slow(tg, src.s.aslow, 1.2)
			if not cast.paid:
				_landed(src, cast)
		if on_hero or src.bot == "":
			emit("dmg", { hero = on_hero, pos = tg.pos, r = tg.r, n = roundi(amt), crit = opt.get("crit", false), dot = opt.has("dot"), fire = opt.has("fire"), src = src.id, id = tg.id })
	emit("hit", { id = tg.id, team = src.team if src else 2, pos = tg.pos, kind = tg.kind, sub = tg.sub, dot = opt.has("dot"), burn = opt.has("burn"), fire = opt.has("fire"), beam = opt.has("beam"),
		by = src.id if src else -1, with = src.shape() if src else "", from = src.pos if src else tg.pos, n = amt, share = amt / tg.max_hp,
		crit = opt.get("crit", false), cast = opt.has("cast"), echo = opt.has("echo") })
	if tg.hp <= 0:
		kill(tg, src)
	elif on_hero and opt.has("cast") and by_hero and not opt.has("dot") and tg.s.soak > 0 and tg.soak_cd <= 0:
		tg.soak_cd = FX.soak_every
		give_shield(tg, tg.max_hp * tg.s.soak, FX.soak_time)
	if on_hero and opt.has("atk") and tg.s.thorns > 0 and src and src.kind != "struct":
		damage(tg, src, amt * tg.s.thorns, "magic", { dot = true, echo = true })
	return amt

# ---------------------------------------------------------------- what items do

## Shields do not add up: the bigger one stays.
func give_shield(u: Unit, n: float, time: float) -> void:
	if u.dead or u.doomed or n < u.shield:
		return
	u.shield = n
	u.shield_t = time

## Takes what it can from the shield, and returns what is left for health.
func _soak(u: Unit, n: float) -> float:
	var took := minf(u.shield, n)
	u.shield -= took
	return n - took

func _saves(u: Unit) -> void:
	if u.kind == "hero" and u.hp > 0 and not u.doomed and u.s.save > 0 and u.save_cd <= 0 and u.hp < u.max_hp * FX.save_below:
		u.save_cd = FX.save_every
		give_shield(u, u.max_hp * u.s.save, FX.save_time)
		emit("text", { id = u.id, pos = u.pos, s = "Shielded", c = "gold" })

func _lifesteal(h: Unit, n: float) -> void:
	var extra := n - (h.max_hp - h.hp)
	heal(h, n)
	_lend_health(h, n)
	if h.s.over > 0 and extra > 0:
		give_shield(h, minf(h.shield + extra, h.max_hp * h.s.over), FX.over_time)

func _ability_lifesteal(h: Unit, n: float) -> void:
	heal(h, n)
	_lend_health(h, n)
	if h.s.share > 0:
		for o in heroes:
			if o != h and o.team == h.team and o.pos.distance_to(h.pos) < FX.share_range:
				mend(h, o, n * h.s.share)

func _attack_landed(h: Unit, tg: Unit, raw: float, again := false) -> void:
	if h.sub == "swan" and tg.kind != "struct":
		slow(tg, gift(h, "slow_run" if runs_from(tg, h) else "slow"), Data.SWAN.flail_time)
	if tg.kind == "hero":
		if h.s.hitslow > 0:
			slow(tg, h.s.hitslow, FX.hitslow_time)
		_run(h, h.s.hitrun)
		if h.s.ramp > 0 and not again:
			h.ramp = mini(FX.ramp_most, h.ramp + 1)
			h.ramp_t = FX.ramp_time
	if h.s.splash > 0 and tg.kind != "struct":
		for u in near(tg.pos, FX.splash_range):
			if u != tg and u.team == tg.team and u.kind != "struct":
				damage(h, u, raw * h.s.splash, "phys", { echo = true })

func _run(h: Unit, n: float) -> void:
	if n > 0 and (n >= h.run or h.run_t <= 0):
		h.run = n
		h.run_t = FX.run_time

func _trample(h: Unit) -> void:
	for u in near(h.pos, h.r + 14):
		if u.team != h.team and u.kind != "struct" and t >= h.trampled.get(u.id, 0.0):
			h.trampled[u.id] = t + FX.trample_every
			damage(h, u, h.max_hp * h.s.trample, "phys", { echo = true })

## The timers of a hero's items, and what they do all the time.
func _tick_items(h: Unit, dt: float) -> void:
	h.soak_cd -= dt
	h.save_cd -= dt
	h.follow_t -= dt
	h.ramp_t -= dt
	h.run_t -= dt
	if h.vel.length() > 50:
		h.walk_t += dt
		if h.s.trample > 0 and h.veil <= 0:
			_trample(h)
	if h.ramp_t <= 0:
		h.ramp = 0
	if h.shield_t > 0:
		h.shield_t -= dt
	if h.shield_t <= 0:
		h.shield = 0
	if h.s.rest > 0 and h.combat <= 0:
		heal(h, h.max_hp * h.s.rest * dt)
	if h.s.weaken > 0:
		for u in heroes:
			if u.team != h.team and not u.dead and u.pos.distance_to(h.pos) < FX.weaken_range:
				weaken(u, h.s.weaken, 0.3)

func _tick_burn(u: Unit, dt: float) -> void:
	var b := u.burn
	b.t -= dt
	b.beat -= dt
	if b.beat <= 0.001:
		b.beat += FX.burn_beat
		damage(b.src, u, b.n, "magic", { dot = true, burn = true })
	if b.t <= 0.001 or u.dead:
		u.burn = {}

func _grow(h: Unit, times: float) -> void:
	if h.s.grow > 0 and h.grown < FX.grow_most:
		h.grown = minf(FX.grow_most, h.grown + h.s.grow * times)
		recalc(h)

func _cheats(tg: Unit, amt: float) -> bool:
	if tg.kind != "hero" or tg.hp > amt or tg.s.cheat <= 0 or tg.cheat_cd > 0:
		return false
	tg.hp = 1
	tg.owed = 0
	tg.immune = 1.5
	tg.cheat_cd = 120
	emit("text", { id = tg.id, pos = tg.pos, s = "Survived death", c = "gold" })
	return true

## The reward for hitting a skillshot.
func _landed(h: Unit, c: Dictionary) -> void:
	c.paid = true
	h.landed += 1
	var same: bool = c.get("form", "") == h.form  # they may have changed shape while it was on its way
	var cds := h.cd if same else h.spare
	cds[c.key] = maxf(0, cds[c.key] - (h.cd_max if same else h.spare_max)[c.key] * (R.skillshot_refund + h.s.ref))
	h.mana = minf(h.max_mana, h.mana + Data.at_rank(Data.shaped(h.sub, c.get("form", "")).abilities[c.key], "mana", h.ranks[c.key]) * R.skillshot_mana)
	pay(h, R.skillshot_offerings)
	emit("landed", { pos = h.pos, id = h.id })

func heal(u: Unit, n: float) -> void:
	if not u.dead and not u.doomed:
		u.hp = minf(u.max_hp, u.hp + n)

## Notes for the bounty: who fought a hero, and who healed or boosted one.
## again: false for poison and the like that only goes on working, which towers do not hold against anyone a second time, and for a ball that bounced there by chance.
func fought(src: Unit, tg: Unit, again := true) -> void:
	if src and src.kind == "hero" and tg.kind == "hero" and src.team != tg.team:
		tg.fought_by[src.id] = t
		if again:
			_defend(src, tg)

## A hero who attacks another inside the reach of a tower on the victim's side becomes that tower's target, by any attack or ability.
## It holds on until they die, leave its reach or slip out of sight, whoever else joins in.
func _defend(src: Unit, tg: Unit) -> void:
	if src.dead or src.whirl or not sees(tg.team, src):
		return
	for u in near(src.pos, 800):
		if u.kind == "struct" and u.team == tg.team and u.dmg > 0 and _in_reach(u, src) and _in_reach(u, tg):
			if u.grudge == null or u.grudge != u.target:
				u.grudge = src
				_aim(u, src)

static func _in_reach(u: Unit, tg: Unit) -> bool:
	return u.pos.distance_to(tg.pos) - tg.r <= u.attack_range

## A tower turns to another target, and has to grow hot on it all over again.
func _aim(u: Unit, tg: Unit) -> void:
	if u.target != tg:
		u.target = tg
		u.heat = 0
		u.wind = 0
		u.burning = false
	if u.grudge != tg:
		u.grudge = null

func helped(src: Unit, u: Unit) -> void:
	if src != u and u.kind == "hero":
		u.helped_by[src.id] = t

## Everyone who took part in bringing h down: those who fought it lately, and those who lately helped one of them.
func took_part(h: Unit) -> Array[Unit]:
	var who: Array[Unit] = []
	for o in heroes:
		if o.team != h.team and (_lately(h.fought_by, o) or heroes.any(func(f): return _lately(h.fought_by, f) and _lately(f.helped_by, o))):
			who.append(o)
	return who

func _lately(notes: Dictionary, o: Unit) -> bool:
	return t - notes.get(o.id, -99.0) <= R.took_part

## Calls the computer players of h's side to a place.
func call_out(h: Unit, at: Vector2) -> bool:
	return Calls.make(self, h, at)

## Health given by an ability. It counts toward what the healer has done, and shows.
func mend(src: Unit, u: Unit, n: float, from: Unit = null) -> void:
	n = minf(n, u.max_hp - u.hp)
	if u.dead or u.doomed or n <= 0:
		return
	u.hp += n
	src.healed += n
	helped(src, u)
	emit("mend", { pos = u.pos, n = n, id = u.id, kind = u.kind, from = from.id if from else -1, at = from.pos if from else u.pos })

## Each source keeps one poison on a victim; casting again starts its time over.
func poison(src: Unit, u: Unit, dps: float, time: float, cast: Dictionary, drains := false) -> void:
	if u.dead or u.kind == "struct" or u.whirl:
		return
	fought(src, u)
	for p in u.poisons:
		if p.src == src and p.key == cast.key:
			p.t = maxf(p.t, time)
			p.dps = dps
			return
	u.poisons.append({ src = src, key = cast.key, dps = dps, t = time, drains = drains, cast = cast })

func _tick_poison(u: Unit, dt: float) -> void:
	u.poison_beat += dt
	if u.poison_beat >= Data.LESHY.beat - 0.001:
		u.poison_beat = 0
		for p in u.poisons.duplicate():
			var had := u.hp
			var n := minf(had, damage(p.src, u, p.dps * Data.LESHY.beat, "magic", { cast = p.cast, dot = true }))
			if p.drains and n > 0:
				var to := most_wounded(p.src, Data.LESHY.drain_range)
				if to:
					mend(p.src, to, n, u)
			if u.dead:
				return
	for p in u.poisons:
		p.t -= dt
	u.poisons = u.poisons.filter(func(p): return p.t > 0)

## The hero on h's side with the smallest share of health left, or null when nobody near is hurt. others: not h themselves.
func most_wounded(h: Unit, rad: float, others := false) -> Unit:
	var b: Unit = null
	var low := 0.999
	for o in heroes:
		if o.team == h.team and not o.dead and not o.doomed and not (others and o == h) and o.pos.distance_to(h.pos) < rad and o.hp / o.max_hp < low:
			low = o.hp / o.max_hp
			b = o
	return b

## Sets someone alight. They carry one flame at a time: a stronger one takes over, a weaker one only keeps it going.
func ignite(src: Unit, u: Unit, dps: float, time: float, cast: Dictionary) -> void:
	if u.dead or u.kind == "struct" or u.whirl or u.immune > 0:
		return
	fought(src, u)
	if u.fire.is_empty():
		u.fire = { src = src, dps = dps, t = time, beat = Data.CONDAMNE.beat, cast = cast }
		return
	u.fire.t = maxf(u.fire.t, time)
	if dps >= u.fire.dps:
		u.fire.merge({ src = src, dps = dps, cast = cast }, true)

func _tick_fire(u: Unit, dt: float) -> void:
	var f := u.fire
	f.t -= dt
	f.beat -= dt
	if f.beat <= 0.001:
		f.beat += Data.CONDAMNE.beat
		damage(f.src, u, f.dps * Data.CONDAMNE.beat, "magic", { cast = f.cast, dot = true, fire = true })
	if f.t <= 0:
		u.fire = {}

## Melts a share of someone's armor away. A smaller share never undoes a larger one.
func melt(src: Unit, u: Unit, a: float, time: float, hot := false) -> void:
	fought(src, u)
	if u.melt_t <= 0 or a >= u.melt:
		u.melt = a
		u.melt_hot = hot
		u.melt_t = time

func slow(u: Unit, a: float, time: float) -> void:
	if u.kind == "hero":
		a *= 1 - u.s.sure
	if a >= u.slow or u.slow_t <= 0:
		u.slow_t = maxf(time, u.slow_t if u.slow == a else 0.0)
		u.slow = a

## For that long everything it does hurts less, by that share. Only the strongest counts.
func weaken(u: Unit, a: float, time: float) -> void:
	if a >= u.weak or u.weak_t <= 0:
		u.weak_t = maxf(time, u.weak_t if u.weak == a else 0.0)
		u.weak = a

## Silences a hero: an ability being wound up is broken off and its cost is lost, and no other can be used until it is over.
## Passives go on, and so do attacks, recalling and whatever was already under way, such as a charge or a planted shield.
## `from` is where it comes from, so that a planted shield facing that way stops it. Leave it out for what comes from above or below.
func silence(src: Unit, u: Unit, time: float, from := Vector2.INF) -> bool:
	if u.kind != "hero" or u.dead or u.whirl or u.immune > 0 or from.is_finite() and guards(u, from):
		return false
	fought(src, u, u.mute <= 0)
	if u.mute <= 0:
		u.mute_most = time
		emit("mute", { id = u.id, pos = u.pos, team = src.team, cut = not u.cast.is_empty() })
	if time > u.mute:
		u.mute = time
		u.mute_most = maxf(u.mute_most, time)
	u.cast = {}
	return true

func pay(h: Unit, n: float) -> void:
	h.offerings += n
	h.earned += n
	while h.level < R.levels.size() and h.earned >= R.levels[h.level]:
		h.level += 1
		recalc(h)
		emit("level", { pos = h.pos, id = h.id, level = h.level })

func kill(tg: Unit, src: Unit) -> void:
	_sprout(tg)
	tg.dead = true
	tg.hp = 0
	var hero: Unit = src if src and src.kind == "hero" else null
	match tg.kind:
		"troop":
			if src and src.team == tg.team:
				if hero:
					hero.denies += 1
					emit("text", { pos = tg.pos, s = "Denied", c = "deny" })
			else:
				var share: Array[Unit] = []
				for h in heroes:
					if not h.dead and h.team != tg.team and h.pos.distance_to(tg.pos) < R.share_range:
						share.append(h)
				for h in share:
					if tg.maker == null:
						_grow(h, 1)
					var n := roundi(float(tg.payout) / share.size())
					pay(h, n)
					emit("coin", { pos = tg.pos, n = n, id = h.id, own = h == hero })
		"neutral" when tg.sub == "serpent":
			Serpent.fell(self, src)
		"neutral":
			if hero:
				pay(hero, tg.payout)
				emit("coin", { pos = tg.pos, n = tg.payout, id = hero.id, own = true })
			var c := camps[tg.camp]
			c.alive -= 1
			if c.alive == 0:
				c.at = t + R.camp_respawn
		"hero":
			_hero_down(tg, hero)
			_second_spring(tg)
		"struct" when tg.sub == "banner":
			_lower(tg)
			if hero:
				emit("text", { pos = tg.pos, s = "Banner broken", c = "gold" })
		"struct":
			var foe := 1 - tg.team
			for h in heroes:
				if h.team != foe:
					continue
				if Data.STRUCT[tg.sub].pay:
					pay(h, Data.STRUCT[tg.sub].pay)
				if tg.sub == "tower2" and h.bonus_slots < R.bonus_slots_max:
					h.bonus_slots += 1
			regrid()
			emit("fall", { pos = tg.pos, sub = tg.sub, team = tg.team, lane = tg.lane })
			if tg.sub == "throne":
				winner = foe
	emit("die", { pos = tg.pos, kind = tg.kind, sub = tg.sub, team = tg.team, id = tg.id, by = src.id if src else -1, from = src.pos if src else tg.pos })

func _hero_down(h: Unit, by: Unit) -> void:
	h.deaths += 1
	h.respawn = minf(40, 6 + h.level * 2)
	h.order = ""
	h.cast = {}
	h.dash = {}
	h.spin = {}
	h.sweep = {}
	h.whirl = {}
	h.drag = {}
	h.shove = {}
	h.tangled = 0
	h.brace = {}
	h.duel = {}
	if h.form:
		change(h, "")
	h.vine = {}
	let_go(h)
	h.held = null
	h.pound = {}
	h.quick = 0
	h.lent_t = 0
	h.veil = 0
	h.hid = 0
	h.haste = 0
	h.boon_t = 0
	h.carried = null
	h.recall = 0
	h.stun = 0
	h.root = 0
	h.slow_t = 0
	h.mute = 0
	h.owed = 0
	h.wind = 0
	h.rally = 0
	h.poisons.clear()
	h.fire = {}
	h.melt_t = 0
	h.shred_t = 0
	h.exposed_t = 0
	h.blind_t = 0
	h.smoke_t = 0
	h.second = {}
	h.shove = {}
	h.mark = null
	h.aims = false
	h.burst = {}
	h.wound = 0
	h.loot = 0
	h.crowd = 0
	h.doomed = {}
	h.immune = 0
	for o in heroes:  # what Kratt stole goes back
		if o.robbed_by == h:
			o.robbed_t = 0
	h.burn = {}
	h.shield = 0
	h.fervor = 0
	h.fray = 0
	h.follow_t = 0
	h.ramp_t = 0
	h.run_t = 0
	h.walk_t = 0
	h.trampled.clear()
	h.weak_t = 0
	h.target = null
	for u in units:
		if u.carried == h:
			u.carried = null
			u.stun = 0
	var k := by if by else (h.last_hero if t - h.last_hero_t <= R.took_part else null)
	var helpers: Array[String] = []
	if k:
		k.kills += 1
		var bounty: float = R.bounty + h.level * R.bounty_per_level
		var who := took_part(h)
		if not k in who:
			who.append(k)
		for o in who:
			var n: float = bounty * (1 - R.final_blow) / who.size() + (bounty * R.final_blow if o == k else 0.0)
			pay(o, n)
			_grow(o, FX.grow_hero)
			if o.s.reset > 0:
				for key in o.cd:
					o.cd[key] = maxf(0, o.cd[key] - o.cd_max[key] * o.s.reset) if key == "R" else 0.0
			emit("coin", { pos = h.pos, n = roundi(n), id = o.id, assist = o != k, own = o == k, bounty = true })
			if o != k:
				o.assists += 1
				helpers.append(called(o))
	h.fought_by.clear()
	emit("say", { s = "%s has slain %s%s" % [called(k), called(h), ", helped by " + ", ".join(helpers) if helpers else ""] if k else "%s has fallen" % called(h), team = 1 - h.team })

## How news speaks of a hero: with the name of whoever plays it, in a match with others.
static func called(h: Unit) -> String:
	return "%s (%s)" % [h.player, h.name] if h.player else h.name

## An auto attack leaves the weapon. part: how much of the damage it does. way: where it goes, when that is not where they face.
func _strike(u: Unit, tg: Unit, part := 1.0, way := INF) -> void:
	if way == INF:
		way = u.face
	if gift(u, "walking") > 0:
		u.mark = tg
	var dmg := (might(u) if u.kind == "hero" else u.dmg) * part
	var crit := false
	if u.kind == "hero" and u.s.crit > 0 and rng.randf() < u.s.crit:
		dmg *= 2
		crit = true
	if u.kind == "hero":
		if _boost(u) > 1:
			dmg *= _boost(u)
			crit = true  # shown as a big hit
		u.follow_t = 0
		u.walk_t = 0
		u.left = not u.left
	var head := headshot(u, tg)
	if head > 0:
		dmg += might(u) * head  # added after any critical hit, so it is never doubled
		crit = true
	if gift(u, "every") > 0:
		if head > 0 and not lined_up(u, tg):
			u.tally = 0
		else:  # one that a trap or a wound allowed costs nothing of the count
			u.tally = mini(int(gift(u, "every")), u.tally + (2 if u.brush >= 0 else 1))
		if lined_up(u, tg):
			tg.exposed_t = 0
	if u.kind == "struct" and not u.beam:
		if tg.kind == "hero":  # each shot in a row at a hero hurts more
			dmg *= 1 + u.heat * 0.25
			u.heat = minf(4, u.heat + 1)
		else:
			u.heat = 0
			dmg *= 1.35
	if u.sub == "corvino":
		dmg *= Data.CORVINO.part
		u.second = { at = tg, t = Data.CORVINO.gap, dmg = dmg, crit = crit }
	_stir(u)
	emit("atk", { pos = u.pos, a = way, kind = u.kind, sub = u.shape(), id = u.id, team = u.team, head = head > 0 })
	if u.sub == "turret":
		projs.append({ homing = tg, pos = u.pos + Vector2.from_angle(way) * 50, sp = u.proj, dmg = dmg, src = u.maker, team = u.team, r = 6.0, look = "pellet", a = way, done = false, splash = 0.0, opt = { dead = true, echo = true } })
		return
	var sp := 950.0 if u.kind == "struct" else u.proj
	if sp > 0:
		var look: String = "bolt" if u.kind == "struct" else "cannonball" if u.sub == "cannon" else ["arrow", "flame"][u.team] if u.sub == "shot" else Data.of(u).get("shot", "ball")
		if head > 0:
			look = "head"
		projs.append({ homing = tg, pos = u.pos + Vector2.from_angle(way) * u.r, sp = sp, dmg = dmg, crit = crit, src = u, team = u.team, r = 6.0, look = look, a = way, done = false,
			splash = u.splash if u.kind == "struct" else 70.0 if u.sub == "cannon" else 0.0, from = u.pos })
	elif u.maker:
		damage(u.maker, tg, dmg, "phys", { dead = true, echo = true, from = u.pos })
	else:
		damage(u, tg, dmg, "phys", { atk = true, crit = crit })

# ---------------------------------------------------------------- commands

func can_act(h: Unit) -> bool:
	return not h.dead and h.carried == null and h.stun <= 0 and h.dash.is_empty() and h.whirl.is_empty() and h.brace.is_empty() and h.pound.is_empty() and winner < 0

func move(h: Unit, to: Vector2) -> void:
	if h.dead:
		return
	h.recall = 0
	h.path = find_path(h, to)
	h.path_i = 0
	h.order = "move"
	h.goal = to
	h.target = null
	if h.cast.is_empty():
		h.wind = 0

func attack(h: Unit, tg: Unit) -> void:
	if h.dead or (tg.team == h.team and not (tg.kind == "troop" and tg.maker == null and one_hit(h, tg))):
		return
	h.recall = 0
	if h.target != tg:
		h.wind = 0
	h.target = tg
	if gift(h, "walking") > 0:
		h.mark = tg
		h.mark_t = Data.KALTHOFF.forget
	h.order = "attack"
	h.chase = PackedVector2Array()
	h.chase_t = 0

func attack_move(h: Unit, to: Vector2) -> void:
	if h.dead:
		return
	h.recall = 0
	h.target = null
	h.order = "amove"
	h.goal = to
	h.path = find_path(h, to)
	h.path_i = 0

func stop(h: Unit) -> void:
	h.order = ""
	h.target = null
	h.mark = null
	h.wind = 0
	h.recall = 0

func start_recall(h: Unit) -> void:
	if not can_act(h) or h.recall > 0 or h.cast or h.held or h.grip:
		return
	if h.urn:
		emit("text", { id = h.id, pos = h.pos, s = "Not with the urn", c = "bad" })
		return
	stop(h)
	h.recall = R.recall_time - h.s.recall
	h.recall_max = h.recall

## Puts the golden urn down, for somebody else to take or to fight without it.
func put_down(h: Unit) -> void:
	if h.urn:
		Urn.drop(self, h, null, true)

# ---------------------------------------------------------------- learning abilities

## The level `h` must reach to raise an ability once more, or 0 when it is as good as it gets.
func next_rank_at(h: Unit, k: String) -> int:
	return Data.rank_level(k, h.ranks[k] + 1) if h.ranks[k] < Data.most_rank(k) else 0

func can_learn(h: Unit, k: String) -> bool:
	var at := next_rank_at(h, k)
	return h.points() > 0 and at > 0 and h.level >= at and winner < 0

## Spends a point on an ability, dead or alive.
func learn(h: Unit, k: String) -> bool:
	if not can_learn(h, k):
		return false
	h.ranks[k] += 1
	emit("learn", { id = h.id, pos = h.pos, key = k, rank = h.ranks[k] })
	return true

## What to spend the next point on: the ultimate, then whatever is not learned at all, then the basics in the hero's own order. "" when nothing can be raised.
func next_learn(h: Unit) -> String:
	var order: Array = Data.LEARN.get(h.sub, ["Q", "W", "E"])
	if can_learn(h, "R"):
		return "R"
	for fresh in [true, false]:
		for k in order:
			if can_learn(h, k) and (h.ranks[k] == 0 or not fresh):
				return k
	return ""

## A number of an ability at the rank `h` has it, and 0 before it is learned.
func num(h: Unit, k: String, what: String) -> float:
	return Data.at_rank(Data.of(h).abilities[k], what, h.ranks[k]) if h.ranks[k] > 0 else 0.0

## A number of a hero's innate passive at their level, and 0 when they have no such thing.
static func gift(h: Unit, what: String) -> float:
	return Data.at_rank(Data.HEROES[h.sub].get("innate", {}), what, Data.innate_step(h.level)) if h.kind == "hero" else 0.0

## What `num` gives for damage and healing, which grow with the hero's attack damage and ability power too.
func worth(h: Unit, k: String, what := "dmg") -> float:
	return (num(h, k, what) + (num(h, k, "share") * might(h) if what == "dmg" else 0.0)) * h.power

## How wide an ability is for this hero. Before it is learned, how wide it would be at first.
static func wide(h: Unit, k: String) -> float:
	return Data.at_rank(Data.of(h).abilities[k], "w", maxi(1, h.ranks[k]))

func ready(h: Unit, k: String) -> bool:
	var a: Dictionary = Data.of(h).abilities[k]
	return not h.dead and not a.has("passive") and h.cd[k] <= 0 and h.ranks[k] > 0 and h.mana >= num(h, k, "mana") and (k == "W" or h.grip.is_empty())  # with someone in his hand the Golem can only throw them

func use(h: Unit, key: String, at: Vector2) -> bool:
	var a: Dictionary = Data.of(h).abilities[key]
	if h.brace and key == "W" and h.stun <= 0 and not h.brace.has("parry") and h.brace.dur - h.brace.t > 0.25:  # the same key takes the shield up again
		lift(h)
		return true
	if not can_act(h) or h.mute > 0 or h.cast or not ready(h, key):
		return false
	if h.shape() + key in ["augustineE", "greenmanW", "werewolfQ", "golemQ", "ruthvenQ"]:   # these take them somewhere
		if h.root > 0:  # held fast, they can't go anywhere
			return false
		var ends: Vector2 = h.pos + ((at - h.pos).normalized() * a.range if h.shape() + key in ["augustineE", "ruthvenQ"] else (at - h.pos).limit_length(a.range))
		if h.bot and GameMap.at_home(1 - h.team, ends):  # computer players don't throw themselves into the enemy's spring
			return false
	if h.form and key == "R":  # the same key turns them back
		change(h, "")
		return true
	var lock: Unit = null
	if a.has("lock"):
		lock = lock_target(h, at)
		if lock == null:
			return false
		at = lock.pos
	elif a.has("prey"):
		lock = single_out(h, at, a.range)
		if lock == null:
			return false
		at = lock.pos
	elif a.has("pick"):
		lock = pick_target(h, at, a.range)
		at = lock.pos
	h.recall = 0
	h.wind = 0
	var d := h.pos.distance_to(at)
	var dir := h.face if d < 1 else (at - h.pos).angle()
	d = minf(d, a.range)
	if a.range > 0:
		if lock == null and key != "R" and a.get("aim") != "guard":  # no reward for landing an ultimate, so it does not count as a try either
			h.thrown += 1
	h.cd_max[key] = maxf(0.1, num(h, key, "cd") * (1 - h.s.cdr))
	h.cd[key] = h.cd_max[key]
	h.mana -= num(h, key, "mana")
	if h.s.follow > 0:
		h.follow_t = FX.follow_time
	_run(h, h.s.castrun)
	if h.s.shake > 0:
		h.slow_t = 0
	if h.s.guard > 0:
		give_shield(h, h.s.guard + FX.guard_level * (h.level - 1), FX.guard_time)
	h.cast = { key = key, lock = lock, t = a.cast, dur = a.cast, turn = a.range > 0 and lock != h, dir = dir, to = h.pos + Vector2.from_angle(dir) * d }
	h.acted = t
	_stir(h)
	emit("cast", { id = h.id, key = key, pos = h.pos })
	return true

## The visible enemy hero in range nearest the cursor.
func lock_target(h: Unit, at: Vector2) -> Unit:
	var b: Unit = null
	var bd := 1e9
	var R_: Dictionary = Data.of(h).abilities.R
	for u in heroes:
		if u.team != h.team and not u.dead and not u.whirl and makes_out(h, u) and u.pos.distance_to(h.pos) < R_.range and (not R_.has("richer") or better_off(u, h)):
			var d := u.pos.distance_to(at)
			if d < bd:
				bd = d
				b = u
	return b

## Whether an enemy has a larger share of their health left than h, and it can be taken from them.
static func better_off(u: Unit, h: Unit) -> bool:
	return u.hp / u.max_hp > h.hp / h.max_hp and u.doomed.is_empty() and h.doomed.is_empty() and u.immune <= 0

## The enemy a shot at that place is meant for: the visible hero in reach nearest the cursor, or a troop or creature that the cursor is right beside.
func single_out(h: Unit, at: Vector2, reach: float) -> Unit:
	var b: Unit = null
	var bd := 1e9
	for u in near(h.pos, reach):
		if u.team == h.team or u.kind == "struct" or u.whirl or not vulnerable(u) or not makes_out(h, u) or walled(h.team, h.pos, u.pos):
			continue
		var d := u.pos.distance_to(at) + (0.0 if u.kind == "hero" else 180.0)
		if d < bd and (u.kind == "hero" or d < 290):
			bd = d
			b = u
	return b

## The one a spore cloud would go to: a hero near the cursor, else a troop there, else the nearest hero in reach. Leshy counts.
func pick_target(h: Unit, at: Vector2, reach: float) -> Unit:
	var b: Unit = h
	var bd := h.pos.distance_to(at)
	for u in heroes:
		if not u.dead and (u.team == h.team or not u.whirl) and makes_out(h, u) and u.pos.distance_to(h.pos) < reach + u.r and u.pos.distance_to(at) < bd:
			bd = u.pos.distance_to(at)
			b = u
	if bd < 110:
		return b
	bd = 70
	for u in near(at, 70):
		if u.kind == "troop" and makes_out(h, u) and u.pos.distance_to(h.pos) < reach + u.r and u.pos.distance_to(at) < bd:
			bd = u.pos.distance_to(at)
			b = u
	return b

func _release(h: Unit, c: Dictionary) -> void:
	var lock: Unit = c.lock
	if lock:
		if lock.dead:
			h.cd[c.key] = 3
			return
		if lock != h:
			c.dir = (lock.pos - h.pos).angle()
		else:
			c.dir = h.face
	var a: Dictionary = Data.of(h).abilities[c.key]
	var dmg := worth(h, c.key)
	var d := Vector2.from_angle(c.dir)
	var cast := { key = c.key, form = h.form, paid = false }
	var shot := { pos = h.pos + d * MUZZLE, left = a.range, r = wide(h, c.key) / 2, src = h, team = h.team, hit = [], cast = cast, a = c.dir, done = false, pierce = false, fall = 1.0 }
	emit("use", { id = h.id, team = h.team, sub = h.shape(), key = c.key, pos = h.pos, a = c.dir, to = c.to })
	match h.shape() + c.key:
		"jacquesQ":
			shot.merge({ look = "pierce", vel = d * 2100, pierce = true, fall = 0.65, dmg = dmg }, true)
			projs.append(shot)
		"jacquesW":
			var mine := zones.filter(func(z): return z.look == "snare" and z.src == h)
			if mine.size() >= 3:
				mine[0].t = 0
			uid += 1
			zones.append({ id = uid, look = "snare", pos = free_near(c.to, h.team), r = a.w, t = 70.0, arm = 0.7, hold = num(h, c.key, "hold"), src = h, team = h.team, cast = cast, dmg = dmg })
		"jacquesE":
			shot.merge({ look = "wound", exposes = true, vel = d * 1900, slow = [num(h, c.key, "slow"), 1.5], reveal = 5.0, dmg = dmg }, true)
			projs.append(shot)
		"jacquesR":
			cast.paid = true
			shot.merge({ look = "pact", lock = lock, sp = 2300.0, dmg = dmg }, true)
			projs.append(shot)
		"augustineQ":
			cast.paid = true
			h.spin = { t = Data.SPIN_TIME, hit = [], dir = h.face, cast = cast, dmg = dmg }
		"augustineE":
			h.dash = { dir = c.dir, t = a.range / Data.CHARGE_SPEED, hit = [], cast = cast, dmg = dmg }
		"augustineR":
			emit("cry", { pos = h.pos, r = a.w, team = h.team })
			for u in heroes:
				if u.team == h.team and not u.dead and u.pos.distance_to(h.pos) < a.w:
					u.rally_by = maxf(num(h, c.key, "boost"), u.rally_by if u.rally > 0 else 0.0)
					u.rally = Data.RALLY_TIME
					helped(h, u)
		"leshyQ":
			shot.merge({ look = "rot", vel = d * 1350, poison = [worth(h, c.key, "dps"), Data.LESHY.rot_time], dmg = dmg }, true)
			projs.append(shot)
		"leshyW":
			cast.paid = true
			uid += 1
			zones.append({ id = uid, look = "spores", host = lock, pos = lock.pos, r = a.w, t = Data.LESHY.cloud_time, beat = Data.LESHY.beat, src = h, team = h.team, cast = cast, heal = worth(h, c.key, "heal"), dps = worth(h, c.key, "dps") })
		"leshyE":
			shot.merge({ look = "roots", vel = d * 1450, pierce = true, hold = num(h, c.key, "hold"), dmg = dmg }, true)
			projs.append(shot)
		"leshyR":
			cast.paid = true
			uid += 1
			zones.append({ id = uid, look = "bloom", pos = h.pos, r = a.w, t = Data.LESHY.bloom_time, beat = Data.LESHY.beat, src = h, team = h.team, cast = cast, heal = worth(h, c.key, "heal"), dps = worth(h, c.key, "dps") })
		"krattQ":
			h.sweep = { t = Data.KRATT.sweep_time, hit = [], dir = c.dir, cast = cast, dmg = dmg }
		"krattW":
			h.veil = Data.KRATT.fade_time + Data.KRATT.stalk_time
			h.hid = 0
		"krattE":
			shot.merge({ look = "gust", vel = d * 1500, pierce = true, drag = true, dmg = dmg }, true)
			projs.append(shot)
		"krattR":
			cast.paid = true
			h.whirl = { t = Data.KRATT.whirl_time, beat = Data.KRATT.first, cast = cast, dmg = dmg }
		"condamneQ":
			_kindle(h, "brand", { pos = c.to, from = h.pos, a = c.dir, r = a.w, t = Data.CONDAMNE.flight, cast = cast, dmg = dmg, dps = worth(h, c.key, "dps") })
		"condamneW":
			_kindle(h, "sheet", { melt = [num(h, c.key, "melt"), num(h, c.key, "melt_hot")], pos = h.pos, a = c.dir, r = a.range, t = a.range / Data.CONDAMNE.melt_speed, hit = [], cast = cast, dmg = dmg })
		"condamneE":
			var across: Vector2 = d.orthogonal() * a.w / 2
			_kindle(h, "wall", { slow = num(h, c.key, "slow"), pos = c.to, a = c.dir, ends = [c.to - across, c.to + across], r = a.w / 2, t = Data.CONDAMNE.wall_time, hit = [], cast = cast, dmg = dmg, dps = worth(h, c.key, "dps") })
		"condamneR":
			cast.paid = true
			_kindle(h, "omen", { pos = c.to, a = c.dir, r = a.w, t = Data.CONDAMNE.pyre_wait, cast = cast, dmg = dmg, dps = worth(h, c.key, "dps") })
		"osmanQ":
			_kindle(h, "rain", { pos = c.to, a = c.dir, r = wide(h, "Q"), t = Data.OSMAN.rain, cast = cast, dmg = dmg, archers = int(num(h, "Q", "archers")) })
		"osmanE":
			var q := free_near(c.to, h.team)
			emit("grave", { pos = q, r = a.w, team = h.team })
			for u in _caught(q, a.w, h.team):
				slow(u, num(h, c.key, "slow"), Data.OSMAN.grave_time)
				fought(h, u)
				damage(h, u, dmg, "magic", { cast = cast, over = true })
			var men := int(num(h, "E", "men"))
			for i in men:  # one comes up in the middle, several in a ring round it
				var p := q if men == 1 else free_near(q + Vector2.from_angle(c.dir + i * TAU / men) * Data.OSMAN.graves, h.team)
				raise(h, p, c.dir, Data.OSMAN.dead_time).payout = ceilf(float(Data.DEAD.pay) / men)
		"osmanR":
			cast.paid = true
			_plant(h, free_near(c.to, h.team), a.w)
		"wolfeQ":
			_kindle(h, "net", { pos = c.to, from = h.pos, a = c.dir, r = a.w, t = Data.WOLFE.flight, cast = cast, dmg = dmg, slow = num(h, "Q", "slow"), tangle = num(h, "Q", "tangle") })
		"wolfeW":
			for u in _before(h, c.dir, a.range, a.arc):
				damage(h, u, dmg, "phys", { cast = cast })
			if h.root <= 0 and not h.dead:
				h.dash = { v = -d * Data.WOLFE.recoil / Data.WOLFE.recoil_time, t = Data.WOLFE.recoil_time }
		"wolfeE":
			for u in _before(h, c.dir, a.range, a.arc):
				shove(h, u, h.pos, Data.WOLFE.throw, Data.WOLFE.throw_time)
				damage(h, u, dmg, "phys", { cast = cast })
		"wolfeR":
			change(h, a.turns)
		"werewolfQ":
			h.dash = { v = (c.to - h.pos) / Data.WOLFE.leap_time, t = Data.WOLFE.leap_time, lands = a.w, cast = cast, dmg = dmg }
		"werewolfW":
			_maul(h, d, a, dmg, cast)
		"werewolfE":
			cast.paid = true
			for u in _caught(h.pos, wide(h, "E"), h.team):
				if u.immune <= 0:
					fought(h, u)
					interrupt(u)
					u.stun = maxf(u.stun, a.stun)
		"corvinoQ":
			shot.merge({ look = "pair", vel = d * 2000, rebound = num(h, "Q", "rebound"), dmg = dmg }, true)
			projs.append(shot)
		"corvinoW":
			_kindle(h, "pot", { pos = c.to, from = h.pos, a = c.dir, r = a.w, t = Data.CORVINO.flight, lasts = num(h, "W", "lasts"), slow = num(h, "W", "slow"), cast = cast })
		"corvinoE":
			_flash(h, a, c.dir, dmg, cast)
		"corvinoR":
			cast.paid = true
			shot.merge({ look = "blessed", vel = d * 2100, left_to_hit = Data.CORVINO.balls, leaps = 0, dmg = dmg }, true)
			projs.append(shot)
		"kalthoffQ":
			cast.paid = true  # it cannot miss, so there is nothing to reward
			h.burst = { at = lock, left = int(num(h, "Q", "shots")), t = 0.0, dmg = dmg, cast = cast }
			_tick_burst(h, 0)
		"kalthoffW":
			_set_up(h, free_near(c.to, h.team), c.dir)
		"kalthoffE":
			_kindle(h, "keg", { pos = c.to, from = h.pos, a = c.dir, r = a.w, t = Data.KALTHOFF.flight, cast = cast, dmg = dmg })
		"kalthoffR":
			cast.paid = true
			h.wound = num(h, "R", "lasts")
			for u in turrets(h):
				u.life = Data.KALTHOFF.turret_time
		"ruthvenQ":
			h.dash = { v = d * Data.RUTHVEN.lunge, t = a.range / Data.RUTHVEN.lunge, lunge = a.w, ran = [], cast = cast, dmg = dmg }
		"ruthvenW":
			cast.paid = true   # it is no shot, so there is nothing to reward
			h.brace = { t = num(h, "W", "guard"), dur = num(h, "W", "guard"), dir = c.dir, block = 1.0, parry = true, arc = Data.RUTHVEN.arc, stun = num(h, "W", "stun"), cast = cast, dmg = dmg }
		"ruthvenE":
			shot.merge({ look = "glove", heroes = true, vel = d * Data.RUTHVEN.flight, dares = true, dmg = dmg }, true)
			projs.append(shot)
		"ruthvenR":
			_exchange(h, lock)
		"swanQ":
			_bash(h, d, a, dmg, cast)
		"swanW":
			h.brace = { t = num(h, "W", "lasts"), dur = num(h, "W", "lasts"), dir = c.dir, block = num(h, "W", "block") }
		"swanR":
			uid += 1
			var z := { id = uid, look = "fort", pos = c.to, a = c.dir, r = a.w, t = num(h, "R", "lasts"), dur = num(h, "R", "lasts"), src = h, team = h.team }
			zones.append(z)
			forts.append(z)
			emit("fort", { pos = c.to, r = a.w, team = h.team })
			for o in heroes:
				if o.team == h.team and not o.dead and o.pos.distance_to(c.to) < a.w:
					helped(h, o)
		"greenmanQ":
			_kindle(h, "brambles", { pos = c.to, a = c.dir, r = wide(h, "Q"), t = Data.GREENMAN.bramble_time, beat = STEP, hit = [], cast = cast, dps = worth(h, "Q", "dps"), slow = num(h, "Q", "slow") })
		"greenmanW":
			shot.merge({ look = "vine", latch = true, vel = d * Data.GREENMAN.vine_speed, dmg = worth(h, "W", "dps") * Data.GREENMAN.vine_beat }, true)
			projs.append(shot)
		"greenmanE":
			cast.paid = true
			emit("quake", { pos = h.pos, r = a.w, a = c.dir, team = h.team })
			for u in _caught(h.pos, a.w, h.team):
				if u.immune <= 0:
					interrupt(u)
					u.stun = maxf(u.stun, num(h, "E", "stun"))
				fought(h, u)
				damage(h, u, dmg, "phys", { cast = cast, over = true })
		"golemQ":
			h.dash = { v = (c.to - h.pos) / Data.GOLEM.leap_time, t = Data.GOLEM.leap_time, lands = a.w, slow = num(h, "Q", "slow"), cast = cast, dmg = dmg }
		"golemW":
			if h.grip:
				_hurl(h, c.to, a.w, dmg, cast)
			else:
				_seize(h, d, a)
		"golemE":
			shot.merge({ look = "boulder", bowls = true, vel = d * Data.GOLEM.roll, stun = num(h, "E", "stun"), dmg = dmg }, true)
			projs.append(shot)
		"golemR":
			cast.paid = true
			h.pound = { t = 0.0, left = int(num(h, "R", "slams")), r = a.w, cast = cast, dmg = dmg }
			_tick_pound(h, 0.0)
		"jacintoQ":
			shot.merge({ look = "penance", vel = d * 2000, weaken = [num(h, "Q", "weaken"), Data.JACINTO.weak_time], dmg = dmg }, true)
			projs.append(shot)
		"jacintoW":
			shot.merge({ look = "tithe", vel = d * 1800, tithe = num(h, "W", "tithe"), dmg = dmg }, true)
			projs.append(shot)
		"jacintoE":
			_kindle(h, "hush", { pos = h.pos, a = c.dir, r = a.range, t = a.range / Data.JACINTO.voice, mute = num(h, "E", "mute"), hit = [], cast = cast, dmg = dmg })
		"jacintoR":
			cast.paid = true
			_kindle(h, "interdict", { pos = c.to, a = c.dir, r = a.w, t = num(h, "R", "lasts") })
			emit("interdict", { pos = c.to, r = a.w, team = h.team })

## A dead swordsman climbs out of the ground and fights for h. under: the banner that called him, if one did.
func raise(h: Unit, p: Vector2, a: float, time: float, under: Unit = null) -> Unit:
	var d := Data.DEAD
	var k := "R" if under else "E"
	var u := Unit.new()
	u.kind = "troop"
	u.sub = "risen"
	u.team = h.team
	u.maker = h
	u.under = under
	u.pos = p
	u.max_hp = roundf(worth(h, k, "dead_hp"))
	u.hp = u.max_hp
	u.dmg = worth(h, k, "dead_dmg") + num(h, k, "dead_share") * h.dmg * h.power
	u.attack_range = d.range
	u.rate = d.rate
	u.r = d.r
	u.ms = d.ms
	u.armor = d.armor
	u.payout = d.pay
	u.life = time
	u.rise = Data.OSMAN.rise
	add(u)
	u.face = a
	emit("rise", { pos = p, team = h.team, id = u.id })
	return u

func _plant(h: Unit, p: Vector2, reach: float) -> void:
	for o in units:  # one banner at a time
		if o.sub == "banner" and o.maker == h and not o.dead:
			kill(o, null)
	var d := Data.BANNER
	var b := Unit.new()
	b.kind = "struct"
	b.sub = "banner"
	b.name = "Banner"
	b.team = h.team
	b.maker = h
	b.pos = p
	b.r = d.r
	b.max_hp = roundf(worth(h, "R", "banner_hp"))
	b.hp = b.max_hp
	b.armor = d.armor
	b.mres = d.armor
	b.splash = reach
	b.life = Data.OSMAN.banner_time
	b.beat = Data.OSMAN.every
	add(b)
	emit("plant", { pos = p, r = reach, team = h.team, id = b.id })
	for i in Data.OSMAN.first:
		_call_up(b)

## The banner raises one more, unless enough of its dead are up already. They come up in turn all the way round it.
func _call_up(b: Unit) -> void:
	if units.filter(func(u): return u.under == b and not u.dead).size() >= Data.OSMAN.most:
		return
	var a := b.face + b.step_at * 2.39996
	b.step_at += 1
	raise(b.maker, free_near(b.pos + Vector2.from_angle(a) * 120, b.team), a, b.life, b)

func _tick_banner(b: Unit, dt: float) -> void:
	b.life -= dt
	if b.life <= 0:
		kill(b, null)
		return
	for u in _caught(b.pos, b.splash, b.team):
		if u.team == 1 - b.team or u.target:
			slow(u, num(b.maker, "R", "slow"), 0.3)
			if u.kind == "hero":
				fought(b.maker, u, false)
	b.beat -= dt
	if b.beat <= 0.001:
		b.beat += Data.OSMAN.every
		_call_up(b)

## The banner is gone, and its dead go with it.
func _lower(b: Unit) -> void:
	for u in units.duplicate():
		if u.under == b and not u.dead:
			crumble(u)

## Falls apart because its time is up. Nobody earns anything.
func crumble(u: Unit) -> void:
	u.dead = true
	u.hp = 0
	emit("die", { pos = u.pos, kind = u.kind, sub = u.sub, team = u.team })

## What the dead do: whoever their maker is attacking, else the nearest enemy, else back to his side or the banner's.
func _tick_dead(u: Unit, dt: float) -> void:
	u.life -= dt
	if u.life <= 0:
		crumble(u)
		return
	if u.carried and (u.carried.dead or u.carried.dash.is_empty()):
		u.carried = null
	u.rise -= dt
	if u.rise > 0 or u.stun > 0 or u.carried:
		return
	var K := Data.OSMAN
	var post: Unit = u.under if u.under else u.maker
	if post.dead:
		post = u
	var fits := func(o: Unit) -> bool:
		return o != null and not o.dead and not o.whirl and o.team != u.team and o.sub != "banner" and vulnerable(o) and sees(u.team, o) and o.pos.distance_to(post.pos) - o.r < K.leash
	if u.under == null and fits.call(u.maker.target) and u.maker.order != "move":
		u.target = u.maker.target
	elif not fits.call(u.target) or (tick + u.id) % 10 == 0:
		u.target = null
		for kind in ["hero", "troop", "struct"]:
			var o := closest(u, K.heed, kind)
			if fits.call(o) and (u.target == null or o.pos.distance_to(u.pos) < u.target.pos.distance_to(u.pos) * 0.6):  # heroes first, unless someone else is much nearer
				u.target = o
	if u.target == null:
		u.wind = 0
		var side := Vector2.from_angle(u.id * 2.39996) * 110
		if u.pos.distance_to(post.pos + side) > 60 and post != u:
			_toward(u, post.pos + side, dt)
	elif u.pos.distance_to(u.target.pos) - u.target.r <= u.attack_range:
		_swing(u, u.target, dt)
	else:
		u.wind = 0
		_toward(u, u.target.pos, dt)

## Starts something that stays on the ground: one of Condamne's fires, Osman's arrows or the brambles.
func _kindle(h: Unit, look: String, more: Dictionary) -> void:
	uid += 1
	var z := { id = uid, look = look, src = h, team = h.team, dur = more.t }
	z.merge(more)
	zones.append(z)

func sees(team: int, u: Unit) -> bool:
	return u.team == team or (u.kind == "struct" and u.sub != "banner") or u.revealed > 0 or not u.hidden[team]

## Whether that one unit knows of `u`: what its side sees, less what blindness or an enemy's smoke keeps from it.
func makes_out(o: Unit, u: Unit) -> bool:
	return u == o or sees(o.team, u) and not dimmed(o, u.pos, u.r)

## Whether blindness or an enemy's smoke keeps `o` from seeing something of that size at a place. Inside the smoke they still see one another.
static func dimmed(o: Unit, p: Vector2, r := 0.0) -> bool:
	if o.blind_t > 0 and o.pos.distance_to(p) >= Data.CORVINO.blind_sight + r:
		return true
	return o.smoke_t > 0 and o.smoke and o.smoke.pos.distance_to(p) >= o.smoke.r + r

## What one unit sees for its side: the middle of it, and how far from there. Small while it is blinded or stands in an enemy's smoke.
func view(u: Unit) -> Array:
	if u.blind_t > 0:
		return [u.pos, Data.CORVINO.blind_sight]
	if u.smoke_t > 0 and u.smoke:
		return [u.smoke.pos, u.smoke.r]
	return [u.pos, sight(u)]

## How far `u` sees at this hour.
func sight(u: Unit) -> float:
	match u.kind:
		"hero": return lerpf(R.sight_hero, R.night_hero, gloom)
		"troop": return lerpf(R.sight_troop, R.night_troop, gloom)
		"struct": return R.sight_struct
	return 0.0

## Whether `o` can make out `u`. Brush hides whoever stands in it from everyone outside, towers included, until they strike from it.
## Kratt on the wind, once he has faded, is seen only by heroes and towers close to him.
func _spots(o: Unit, u: Unit) -> bool:
	if u.hid >= 1 and (not o.kind in ["hero", "struct"] or o.pos.distance_to(u.pos) >= Data.KRATT.seen_from):
		return false
	if o.pos.distance_to(u.pos) >= sight(o) or dimmed(o, u.pos, u.r):
		return false
	return u.brush < 0 or u.brush == o.brush or u.stirred > 0

## Which strip of brush hides whoever is at `p`, or -1. Unlike the map's own `brush_at` it leaves out what has burnt down.
func brush_at(p: Vector2) -> int:
	var n := GameMap.brush_at(p)
	return -1 if n >= 0 and n < ash.size() and ash[n] else n

## The strip nearest to `p` that hides anyone now and whose edge is within `reach`, or -1.
func brush_near(p: Vector2, reach: float) -> int:
	var b := -1
	for n in GameMap.brush.size():
		if n < ash.size() and ash[n]:
			continue
		var d := GameMap.brush_gap(n, p)
		if d < reach:
			reach = d
			b = n
	return b

func _look() -> void:
	for u in units:
		u.brush = -1 if u.kind == "struct" else brush_at(u.pos)  # a banner stands out above the brush
	var eyes := [{}, {}]  # everyone who sees anything, by team and by the square of the map they stand in, none of which is smaller than the longest sight
	for o in units:
		if not o.dead and o.team < 2 and sight(o) > 0:
			var at := Vector2i(o.pos / R.sight_hero)
			if eyes[o.team].has(at):
				eyes[o.team][at].append(o)
			else:
				eyes[o.team][at] = [o]
	for u in units:
		if not u.dead and (u.kind != "struct" or u.sub == "banner"):
			for team in 2:
				u.hidden[team] = team != u.team and u.trespass <= 0 and not _spotted(u, eyes[team]) and not Beacons.shows(self, team, u)

## Whether any of them makes out `u`.
func _spotted(u: Unit, eyes: Dictionary) -> bool:
	var at := Vector2i(u.pos / R.sight_hero)
	for y in range(at.y - 1, at.y + 2):
		for x in range(at.x - 1, at.x + 2):
			if eyes.has(Vector2i(x, y)):
				for o: Unit in eyes[Vector2i(x, y)]:
					if o.pos.distance_to(u.pos) < R.sight_hero and _spots(o, u):
						return true
	return false

## Works out which teams can see `u` now.
func _watch(u: Unit) -> void:
	var seen := [false, false]
	if u.team < 2:
		seen[u.team] = true
	for o in near(u.pos, R.sight_hero):
		if o.team < 2 and not seen[o.team] and _spots(o, u):
			seen[o.team] = true
			if seen[0] and seen[1]:
				break
	for team in 2:
		u.hidden[team] = not seen[team] and u.trespass <= 0 and not Beacons.shows(self, team, u)

## An attack or ability gives away whoever makes it from the brush, at once and for a moment after.
func _stir(u: Unit) -> void:
	u.stirred = R.brush_stir
	_unveil(u)
	if u.brush >= 0:
		_watch(u)

## Ends Kratt's time on the wind. He attacks faster afterwards only if he had faded.
func _unveil(u: Unit) -> void:
	if u.veil > 0:
		if u.hid >= 1:
			u.haste = Data.KRATT.haste_time
			u.haste_by = num(u, "W", "haste")
			u.atk_cd /= 1 + u.haste_by  # the blow that ended it is followed up just as quickly
		u.veil = 0
		u.hid = 0
		_watch(u)
		emit("unveil", { pos = u.pos, id = u.id, team = u.team })

# ---------------------------------------------------------------- shop

func at_shop(h: Unit) -> bool:
	if h.dead or GameMap.at_home(h.team, h.pos):
		return true
	for s in GameMap.SHOPS:
		if h.pos.distance_to(s) < 290:
			return true
	return false

func slots_of(h: Unit) -> int:
	return R.slots + h.bonus_slots

## Everything a hero carries, boots included.
func bag(h: Unit) -> Array[String]:
	var out := h.items.duplicate()
	if h.boots:
		out.append(h.boots)
	return out

func owns(h: Unit, id: String) -> bool:
	return h.boots == id or id in h.items

## What an item costs this hero now, and which of their items would go into it.
func quote(h: Unit, id: String) -> Dictionary:
	var left := bag(h)
	var used: Array[String] = []
	return { price = _rest_of(id, left, used), used = used }

func _rest_of(id: String, left: Array[String], used: Array[String]) -> int:
	var n: int = Data.ITEMS[id].cost
	for p in Data.parts(id):
		n -= Data.ITEMS[p].cost
		if p in left:
			left.erase(p)
			used.append(p)
		else:
			n += _rest_of(p, left, used)
	return n

## Empty when the item can be bought, otherwise the reason it cannot.
func why_not(h: Unit, id: String) -> String:
	if owns(h, id):
		return "Owned"
	var q := quote(h, id)
	if Data.is_boots(id):
		if h.boots and not h.boots in q.used:
			return "Sell your boots first"
	elif h.items.size() - q.used.size() >= slots_of(h):
		return "No free slot"
	if h.offerings < q.price:
		return "Not enough offerings"
	return "" if at_shop(h) else "Go to a shop"

## Buys an item, and whatever parts of it are missing with it.
func buy(h: Unit, id: String) -> bool:
	if why_not(h, id):
		return false
	var q := quote(h, id)
	h.offerings -= q.price
	for p in q.used:
		if h.boots == p:
			h.boots = ""
		else:
			h.items.erase(p)
	if Data.is_boots(id):
		h.boots = id
	else:
		h.items.append(id)
	recalc(h)
	return true

func sell(h: Unit, id: String) -> bool:
	if not at_shop(h) or not owns(h, id):
		return false
	if h.boots == id:
		h.boots = ""
	else:
		h.items.erase(id)
	h.offerings += roundi(Data.ITEMS[id].cost * R.sell_back)
	recalc(h)
	return true

## The next thing to buy on the way to this hero's build: a missing part, or the upgrade itself once its parts are there.
func next_buy(h: Unit, list: Array = Data.BUILD[h.sub]) -> String:
	var have := bag(h)
	for id in bag(h):
		have.append_array(Data.all_parts(id))
	for want in list:
		if not want in have:
			var id := _next_part(h, want)
			if id:
				return id
	return ""

func _next_part(h: Unit, id: String) -> String:
	var fits := why_not(h, id) != "No free slot"
	for p in Data.parts(id):
		if not owns(h, p):
			var n := _next_part(h, p)
			if n:
				return n
	return id if fits else ""

# ---------------------------------------------------------------- the tick

func step() -> void:
	var dt := STEP
	t += dt
	tick += 1
	for u in units:
		u.prev = u.pos
	if winner >= 0:
		return
	rehash()
	if t >= next_wave:
		next_wave += R.wave_every
		wave += 1
		for team in 2:
			for l in GameMap.LANES:
				_spawn_wave(team, l)
	if tick % 3 == 1:
		_look()
	for i in camps.size():
		if camps[i].alive == 0 and t >= camps[i].at:
			_spawn_camp(i)
	for u in units.duplicate():
		if u.kind == "struct" and u.dead:
			continue
		u.stun -= dt
		u.root -= dt
		u.slow_t -= dt
		u.hurt -= dt
		u.revealed -= dt
		u.blind_t -= dt
		u.smoke_t -= dt
		if u.smoke and u.smoke_t <= 0:
			u.smoke = {}
		u.stirred -= dt
		u.atk_cd -= dt
		u.immune -= dt
		u.rally -= dt
		if u.aggro > 0:
			u.aggro -= dt
		u.melt_t -= dt
		u.shred_t -= dt
		u.exposed_t -= dt
		u.robbed_t -= dt
		u.weak_t -= dt
		u.mute -= dt
		u.lent_t -= dt
		u.tangled -= dt
		if u.poisons:
			_tick_poison(u, dt)
		if u.burn:
			_tick_burn(u, dt)
		if u.fire and not u.dead:
			_tick_fire(u, dt)
		if u.drag:
			_tick_drag(u, dt)
		if u.shove:
			_tick_shove(u, dt)
		if u.kind == "hero":
			u.cheat_cd -= dt
			u.combat -= dt
			_tick_hero(u, dt)
		elif u.sub == "banner":
			_tick_banner(u, dt)
		elif u.sub == "turret" and not u.dead:
			_tick_turret(u, dt)
		elif u.maker and not u.dead:
			_tick_dead(u, dt)
		elif u.sub == "serpent":
			if not u.dead:
				Serpent.tick(self, u, dt)
		elif not u.dead:
			_tick_minor(u, dt)
		if not u.dead and u.kind != "struct" and (u.pos != u.prev or u.kind == "hero") and not u.held and not u.shove.has("lands"):
			collide(u)
		u.vel = u.vel.lerp((u.pos - u.prev) / dt, 0.58) if u.pos.distance_to(u.prev) < 200 else Vector2.ZERO
		if winner >= 0:
			return
	_separate()
	_tick_projs(dt)
	_tick_zones(dt)
	Weather.step(self, dt)
	Wilds.step(self, dt)
	Beacons.step(self, dt)
	Serpent.step(self, dt)
	Urn.step(self, dt)
	_tick_thrones(dt)
	_tick_guard(dt)
	var keep: Array[Unit] = []
	for u in units:
		if not u.dead or u.kind == "hero" or u.kind == "struct" and u.sub != "banner":
			keep.append(u)
			if u.target and u.target.dead:
				u.target = null
		else:
			u.forget()
	units = keep

func _spawn_wave(team: int, l: int) -> void:
	var c: Unit = structs[team][l].circle
	if c.dead:
		return  # no circle, no troops
	var kinds := ["pike", "pike", "pike", "shot", "shot"]
	if wave % R.cannon_every == 0:
		kinds.append("cannon")
	var m := t / 60
	var path := GameMap.lanes[l]
	var first := 1 if team == 0 else path.size() - 2
	var fwd := (path[first] - c.pos).normalized()
	var side := fwd.orthogonal()
	emit("summon", { pos = c.pos, team = team })
	for i in kinds.size():
		var d: Dictionary = Data.TROOP[kinds[i]]
		var u := Unit.new()
		u.kind = "troop"
		u.sub = kinds[i]
		u.team = team
		u.lane = l
		u.step_at = first
		u.off = (i % 3 - 1) * 48.0
		u.pos = c.pos + fwd * (70 if kinds[i] == "pike" else 0 if kinds[i] == "shot" else -60) + side * u.off
		u.max_hp = d.hp * (1 + m * R.troop_hp_per_min)
		u.hp = u.max_hp
		u.dmg = d.dmg * (1 + m * R.troop_dmg_per_min)
		u.attack_range = d.range
		u.rate = d.rate
		u.r = d.r
		u.ms = d.ms
		u.armor = d.armor
		u.payout = d.pay
		u.proj = d.proj
		Serpent.bless(self, u)
		add(u)

func _spawn_camp(i: int) -> void:
	var c := camps[i]
	var g := 1 + t / 60 * 0.05
	c.alive = 3
	for q in [["stump", Vector2.ZERO], ["sprite", Vector2(-70, 45)], ["sprite", Vector2(65, 50)]]:
		var d: Dictionary = Data.NEUTRAL[q[0]]
		var u := Unit.new()
		u.kind = "neutral"
		u.sub = q[0]
		u.team = 2
		u.camp = i
		u.pos = c.pos + q[1]
		u.home = u.pos
		u.max_hp = d.hp * g
		u.hp = u.max_hp
		u.dmg = d.dmg * g
		u.attack_range = d.range
		u.rate = d.rate
		u.r = d.r
		u.ms = d.ms
		u.armor = d.armor
		u.payout = d.pay
		add(u)
		u.face = PI / 2

func speed(u: Unit) -> float:
	var boots := 1.0
	if u.kind == "hero":
		boots += (u.run if u.run_t > 0 else 0.0) + (u.s.swift if u.combat <= 0 else 0.0) + Wilds.boon(u, "swift") + (Data.URN.quick if u.urn else 0.0)
	return u.ms * boots * (1 + u.rally_by if u.rally > 0 else 1.0) * (1 + gift(u, "quick") if u.quick > 0 else 1.0) * (1 - u.slow if u.slow_t > 0 else 1.0) * (Data.GOLEM.laden if u.grip else 1.0) * (1 + Data.KRATT.stalk_speed * u.hid if u.veil > 0 else Data.KRATT.whirl_speed if u.whirl else 1.0)

## Turns a hero toward an angle, at the pace set by `turn` in Data. True once they face it closely enough to walk, strike or cast, as in Dota 2.
## Everyone else turns at once.
func _turn(u: Unit, to: float, dt: float) -> bool:
	if u.kind != "hero":
		u.face = to
		return true
	u.face = rotate_toward(u.face, to, PI / turn_of(u) * dt)
	return absf(angle_difference(u.face, to)) <= R.facing

## How long a hero takes to turn right round.
static func turn_of(h: Unit) -> float:
	return Data.of(h).get("turn", R.turn)

## How long until they could cast at a point.
func turn_left(h: Unit, at: Vector2) -> float:
	return maxf(0, absf(angle_difference(h.face, (at - h.pos).angle())) - R.facing) / PI * turn_of(h)

func _toward(u: Unit, p: Vector2, dt: float) -> bool:
	if u.root > 0:
		return false
	var d := u.pos.distance_to(p)
	var s := speed(u) * dt
	if d <= s:
		u.pos = p
		return true
	if not _turn(u, (p - u.pos).angle(), dt):
		u.turning = true
		return false
	u.pos += (p - u.pos) / d * s
	if u.kind == "hero":
		Weather.carry(self, u, dt)
	return false

## In range: wind up, then strike.
func _swing(u: Unit, tg: Unit, dt: float) -> void:
	var faces := _turn(u, (tg.pos - u.pos).angle(), dt)
	if tg.whirl:
		u.wind = 0
		return
	if not faces or u.atk_cd > 0 or u.spin or u.sweep or u.whirl or u.burst or u.grip:
		return
	_load(u, tg, dt)

## How much faster than usual someone attacks now.
func _pace(u: Unit) -> float:
	var k := (1 + u.rally_by if u.rally > 0 else 1.0) * (1 + u.haste_by if u.haste > 0 else 1.0) * (1 + gift(u, "quick") if u.quick > 0 else 1.0)
	k *= 1 + u.fervor * _drums(u)
	if u.ramp:
		k *= 1 + u.ramp * u.s.ramp
	if overwound(u):
		k *= Data.KALTHOFF.twice
	return k

## Winds up, and strikes once that is done. part and way: see _strike.
func _load(u: Unit, tg: Unit, dt: float, part := 1.0, way := INF) -> void:
	var k := _pace(u)
	u.wind += dt * k
	if u.wind >= (Data.of(u).wind if u.kind == "hero" else Data.TURRET.wind if u.sub == "turret" else 0.2):
		u.wind = 0
		u.atk_cd = 1 / (u.rate * k)
		_strike(u, tg, part, way)

func _tick_hero(h: Unit, dt: float) -> void:
	h.turning = false
	if t > R.first_wave:
		pay(h, R.passive_per_sec * dt)
	if h.dead and h.waking:
		h.waking.t -= dt
		if h.waking.t <= 0:
			_wake(h)
		return
	if h.dead:
		h.respawn -= dt
		if h.respawn <= 0:
			h.dead = false
			_teleport(h, h.home)
			h.hp = h.max_hp
			h.mana = h.max_mana
			emit("spawn", { pos = h.pos, id = h.id })
		elif h.bot:
			bots.shop(h)
		return
	if h.doomed:
		h.doomed.t -= dt
		if h.doomed.t <= 0:
			kill(h, h.doomed.by)
			return
	for k in h.cd:
		if h.cd[k] > 0:
			h.cd[k] -= dt
	h.haste -= dt
	h.wound -= dt
	h.aims = false
	h.crossed -= dt
	if h.boon_t > 0:
		Wilds.tick_boon(self, h, dt)
	if h.loot > 0:
		_count_loot(h)
	if gift(h, "tough") > 0:
		_count_crowd(h)
	if gift(h, "scent") > 0:
		_smell(h)
	for k in h.spare:
		h.spare[k] -= dt
	if h.form:
		h.form_t -= dt
		if h.form_t <= 0 and h.cast.is_empty() and h.dash.is_empty():  # what he has begun he finishes
			change(h, "")
	if h.sub == "osman":  # the drums: louder while he fights, fading once he stops
		h.fray -= dt
		h.fervor = clampf(h.fervor + (dt / Data.OSMAN.full if h.fray > 0 else -dt / Data.OSMAN.fade), 0, 1)
	if gift(h, "quick") > 0:
		_out_of_brush(h, dt)
	if h.vine:
		_tick_vine(h, dt)
	if h.grip:
		_tick_grip(h, dt)
	if h.duel:
		_tick_duel(h, dt)
	_tick_items(h, dt)
	_lend(h)
	if h.veil > 0:
		if h.hid < 1:
			h.hid = minf(1, h.hid + dt / Data.KRATT.fade_time)
			if h.hid >= 1:
				_watch(h)
				emit("veil", { pos = h.pos, id = h.id, team = h.team })
		if h.veil <= dt:
			_unveil(h)
		h.veil -= dt
	heal(h, h.regen * dt * (1.0 if h.combat > 0 else 1.8))
	h.mana = minf(h.max_mana, h.mana + h.mana_regen * dt)
	if GameMap.at_home(h.team, h.pos):
		heal(h, h.max_hp * 0.16 * dt)
		h.mana = minf(h.max_mana, h.mana + h.max_mana * 0.16 * dt)
	if h.owed > 0:  # the damage Augustine shrugged off catches up
		var n := minf(h.owed, h.owed_rate * dt)
		h.owed -= n
		n = _soak(h, n) if h.immune <= 0 else 0.0
		if n > 0 and not _cheats(h, n):
			h.hp -= n
			_saves(h)
			if h.hp <= 0:
				kill(h, h.owed_to)
				return
	if h.carried:
		h.wind = 0
		h.second = {}
		h.burst = {}
		h.cast = {}
		h.brace = {}
		h.pound = {}
		h.dash = {}
		if h.carried.dead or h.carried.dash.is_empty():
			h.carried = null
		else:
			return
	if h.dash.has("to"):
		_tick_haul(h, dt)
		return
	if h.dash:
		_tick_dash(h, dt)
		return
	if h.stun > 0:
		h.wind = 0
		h.cast = {}
		h.brace = {}
		h.pound = {}
		h.second = {}
		h.burst = {}
		return
	if h.burst:
		_tick_burst(h, dt)
	if h.second and _second(h, dt):
		return
	if h.brace:
		if h.brace.has("foe"):
			_riposte(h)
		h.face = h.brace.dir
		h.brace.t -= dt
		if h.brace.t <= 0 or h.bot and not h.brace.has("parry") and bots.take_up(h):
			lift(h)
		return
	if h.pound:
		_tick_pound(h, dt)
		return
	if h.spin:
		_tick_spin(h, dt)
	if h.sweep:
		_tick_sweep(h, dt)
	if h.whirl:
		_tick_whirl(h, dt)
	if h.cast:
		if h.cast.lock:
			if h.cast.lock != h:
				h.cast.dir = (h.cast.lock.pos - h.pos).angle()
			else:
				h.cast.dir = h.face
		if Data.of(h).abilities[h.cast.key].range > 0:  # first they turn to where it goes, and only then wind up
			if _turn(h, h.cast.dir, dt):
				h.cast.turn = false
		if h.cast.get("turn", false):
			return
		h.cast.t -= dt
		if h.cast.t <= 0:
			var c := h.cast
			h.cast = {}
			_release(h, c)
		return
	if h.recall > 0:
		h.recall -= dt
		if h.recall <= 0:
			h.recall = 0
			emit("spawn", { pos = h.pos, id = -1 })
			_teleport(h, h.home)
			emit("spawn", { pos = h.pos, id = h.id })
		if not h.bot:
			return
	if h.bot:
		bots.think(h, dt)
	if h.order == "" or h.recall > 0:
		return
	if h.order == "move":
		_follow(h, dt)
		if h.mark:
			_shoot_walking(h, dt)
		return
	if h.order == "amove":
		if h.target == null or h.target.dead or h.pos.distance_to(h.target.pos) > reach_to(h, h.target) + 350:
			h.target = closest(h, h.attack_range + 200)
			if h.target and not makes_out(h, h.target):
				h.target = null
		if h.target == null:
			_follow(h, dt)
			return
	var tg := h.target
	if tg and not tg.dead and not makes_out(h, tg):  # lost sight: go where they were
		if h.blind_t > 0 and h.order == "attack":  # it will be over in a moment, so stand and wait for it
			h.wind = 0
			return
		if h.order == "attack":
			move(h, tg.pos)
		else:
			h.target = null
		return
	if tg == null or tg.dead or not vulnerable(tg):
		h.target = null
		if h.order == "attack":
			h.order = ""
		else:
			h.path = find_path(h, h.goal)
			h.path_i = 0
		return
	if h.pos.distance_to(tg.pos) - tg.r <= reach_to(h, tg):
		_swing(h, tg, dt)
		return
	h.wind = 0
	h.chase_t -= dt
	if h.chase_t <= 0 or h.chase_i >= h.chase.size():
		h.chase_t = 0.35
		h.chase = find_path(h, tg.pos)
		h.chase_i = 0
	if h.chase_i < h.chase.size() and _toward(h, h.chase[h.chase_i], dt):
		h.chase_i += 1

func _teleport(h: Unit, p: Vector2) -> void:
	if h.urn:   # it stays behind
		Urn.drop(self, h)
	h.brush = -1
	h.lurked = false
	h.pos = p
	h.prev = p
	h.vel = Vector2.ZERO
	h.order = ""

func _follow(h: Unit, dt: float) -> void:
	if h.path_i >= h.path.size():
		h.order = ""
		return
	var p := h.path[h.path_i]
	if _toward(h, p, dt) or p.distance_to(h.pos) < 12:
		h.path_i += 1
	elif h.root <= 0 and p.distance_to(h.pos) < 70:
		for s in solid_structs:
			if s.pos.distance_to(p) < s.r + h.r:
				h.path_i += 1
				break

func _tick_dash(h: Unit, dt: float) -> void:
	var d := h.dash
	if d.has("v"):
		_tick_glide(h, dt)
		return
	var from := h.pos
	var v := Vector2.from_angle(d.dir)
	dt = minf(dt, d.t)  # the last step stops where the charge ends
	h.pos += v * Data.CHARGE_SPEED * dt
	h.face = d.dir
	d.t -= dt
	collide(h)
	if h.pos.distance_to(from) < Data.CHARGE_SPEED * dt * 0.35:
		d.t = 0  # ran into something solid
	for u in near(h.pos, Data.CHARGE_WIDE):
		if u.team == h.team or u.kind == "struct" or u.whirl or u in d.hit or walled(h.team, h.pos, u.pos):
			continue
		d.hit.append(u)
		var met := guards(u, h.pos)
		damage(h, u, d.dmg, "phys", { cast = d.cast })
		if met:  # the planted shield stops the charge dead
			d.t = 0
			break
		if u.dead or u.sub == "turret":  # its legs are driven into the ground
			continue
		u.carried = h
		u.stun = maxf(u.stun, d.t)
		u.wind = 0
		u.cast = {}
		u.dash = {}
		u.recall = 0
		u.carry_slot = d.hit.size() - 1
		if u.kind == "hero":
			attack(h, u)
	for u: Unit in d.hit:
		if not u.dead and u.carried == h:
			var side := (u.carry_slot % 5 - 2) * 0.32 if u.carry_slot else 0.0
			u.pos = h.pos + Vector2.from_angle(d.dir + side) * (62 + u.carry_slot / 5 * 30)
	if d.t <= 0:
		h.dash = {}
		for u: Unit in d.hit:
			if u.carried == h:
				u.carried = null
				u.stun = 0
				collide(u)
		emit("slam", { pos = h.pos, r = 90.0, god = false, team = h.team })

## The blade travels once around him and hits each enemy as it passes.
func _tick_spin(h: Unit, dt: float) -> void:
	var s := h.spin
	s.t -= dt
	var done: float = (1 - maxf(0, s.t) / Data.SPIN_TIME) * TAU
	for u in near(h.pos, Data.HEROES.augustine.abilities.Q.w):
		if u.team == h.team or u.kind == "struct" or u in s.hit:
			continue
		if fposmod((u.pos - h.pos).angle() - s.dir, TAU) <= done:
			s.hit.append(u)
			damage(h, u, s.dmg, "phys", { cast = s.cast })
	if s.t <= 0:
		h.spin = {}

## The scythe goes round from his right to his left, and hits each enemy as it passes.
func _tick_sweep(h: Unit, dt: float) -> void:
	var s := h.sweep
	s.t -= dt
	var done: float = (1 - maxf(0, s.t) / Data.KRATT.sweep_time) * Data.KRATT.sweep_arc
	for u in near(h.pos, Data.HEROES.kratt.abilities.Q.range):
		if u.team == h.team or u.kind == "struct" or u in s.hit:
			continue
		var wide := atan2(u.r, h.pos.distance_to(u.pos))  # the edge of a body counts
		if angle_difference((u.pos - h.pos).angle(), s.dir + Data.KRATT.sweep_arc / 2) <= done + wide and absf(angle_difference(s.dir, (u.pos - h.pos).angle())) < Data.KRATT.sweep_arc / 2 + wide:
			s.hit.append(u)
			var tip: bool = h.pos.distance_to(u.pos) >= Data.KRATT.tip
			damage(h, u, s.dmg * (1.0 if tip else Data.KRATT.near), "phys", { cast = s.cast, crit = tip and u.kind == "hero" })
	if s.t <= 0:
		h.sweep = {}

## The storm draws everyone in, and once a beat its blades cut and break off whatever they were doing.
func _tick_whirl(h: Unit, dt: float) -> void:
	var w := h.whirl
	w.t -= dt
	w.beat -= dt
	var cut: bool = w.beat <= 0.001
	if cut:
		w.beat += Data.KRATT.beat
	for u in near(h.pos, Data.HEROES.kratt.abilities.R.w):
		if u.team == h.team or u.kind == "struct" or u.whirl or u.immune > 0:
			continue
		var d := u.pos.distance_to(h.pos)
		if walled(h.team, h.pos, u.pos):
			continue
		if d > 105 and u.carried == null and not u.brace and u.sub != "turret":
			u.pos = u.pos.move_toward(h.pos, minf(Data.KRATT.pull * dt, d - 105))
			collide(u)
		fought(h, u)
		if cut:
			if not guards(u, h.pos):
				interrupt(u)
			if d - u.r < Data.KRATT.blades:
				damage(h, u, w.dmg, "phys", { cast = w.cast })
	if w.t <= 0:
		h.whirl = {}

## Breaks off what someone is casting or doing. What it cost is lost.
func interrupt(u: Unit) -> void:
	if u.kind == "hero" and (u.cast or u.dash or u.spin or u.sweep or u.pound or u.grip or u.burst):
		emit("text", { id = u.id, pos = u.pos, s = "Interrupted", c = "gold" })
	u.cast = {}
	u.dash = {}
	u.spin = {}
	u.sweep = {}
	u.brace = {}
	u.pound = {}
	let_go(u)
	u.second = {}
	u.burst = {}
	u.wind = 0
	u.recall = 0

## Dragged by the wind toward whoever called it, and helpless on the way.
func _tick_drag(u: Unit, dt: float) -> void:
	var by: Unit = u.drag.by
	var from := u.pos
	var step_ := minf(Data.KRATT.drag_speed * dt, minf(u.drag.left, u.pos.distance_to(by.pos) - Data.KRATT.drag_stop))
	if step_ <= 0 or u.dead or u.carried or by.dead:
		u.drag = {}
		return
	u.pos = u.pos.move_toward(by.pos, step_)
	collide(u)
	u.drag.left -= step_
	u.stun = maxf(u.stun, dt * 1.5)
	if u.pos.distance_to(from) < step_ * 0.35:
		u.drag = {}  # caught on something solid

func _tick_minor(u: Unit, dt: float) -> void:
	if u.carried and (u.carried.dead or u.carried.dash.is_empty()):
		u.carried = null
	if u.dmg <= 0 or u.stun > 0:
		return
	u.burning = false
	if u.kind == "neutral":
		if u.target and (u.target.dead or u.pos.distance_to(u.home) > 520 or u.target.pos.distance_to(u.home) > 800):
			u.target = null
			u.going_home = true
		if u.going_home:
			heal(u, u.max_hp * 0.3 * dt)
			if _toward(u, u.home, dt):
				u.going_home = false
			return
		if u.target == null:
			return
	else:
		var tower := u.kind == "struct"
		var ok := u.target != null and not u.target.dead and not u.target.whirl and vulnerable(u.target) and makes_out(u, u.target) and not walled(u.team, u.pos, u.target.pos) and u.pos.distance_to(u.target.pos) - u.target.r <= (u.attack_range if tower else 560.0)
		if (not ok and (u.target or (tick + u.id) % 5 == 0)) or (u.aggro <= 0 and u.aggro > -5):
			u.aggro = -9
			_pick_target(u, tower)
		if u.target == null:
			if not tower:
				_march(u, dt)
			return
	if u.beam:
		_burn(u, u.target, dt)
	elif u.pos.distance_to(u.target.pos) - u.target.r <= u.attack_range:
		_swing(u, u.target, dt)
	else:
		u.wind = 0
		_toward(u, u.target.pos, dt)

## The beam takes a moment to catch, then burns hotter the longer it stays on the same target.
func _burn(u: Unit, tg: Unit, dt: float) -> void:
	u.face = (tg.pos - u.pos).angle()
	if u.wind < 0.2:
		u.wind += dt
		u.beat = 0
		if u.wind >= 0.2:
			emit("burn", { pos = u.pos, id = u.id, team = u.team, at = tg.pos })
		return
	u.burning = true
	u.heat = minf(1, u.heat + dt / Data.BEAM.climb)
	u.beat -= dt
	if u.beat <= 0.001:
		u.beat += Data.BEAM.beat
		damage(u, tg, u.dmg * lerpf(1, Data.BEAM.most, u.heat) * Data.BEAM.beat, "phys", { beam = true })

func _pick_target(u: Unit, tower: bool) -> void:
	if tower:
		var tg := closest(u, u.attack_range, "troop")
		_aim(u, tg if tg else closest(u, u.attack_range))
		return
	u.target = closest(u, 470, "troop")
	if u.target == null:
		u.target = closest(u, maxf(470, u.attack_range), "struct")
	if u.target == null:
		u.target = closest(u, 380)

## Follow the lane, then go for the throne once the lane runs out.
func _march(u: Unit, dt: float) -> void:
	var p := GameMap.lanes[u.lane]
	var way := 1 if u.team == 0 else -1
	while u.step_at > 0 and u.step_at < p.size() - 1 and (p[u.step_at].distance_to(u.pos) < 110 or p[u.step_at + way].distance_to(u.pos) < p[u.step_at].distance_to(u.pos)):
		u.step_at += way
	if u.step_at <= 0 or u.step_at >= p.size() - 1:
		var th := thrones[1 - u.team].pos
		if u.pos.distance_to(th) > 200:
			_toward(u, th, dt)
		return
	_toward(u, p[u.step_at] + GameMap.dir(u.lane, u.step_at * GameMap.SAMPLE).orthogonal() * u.off, dt)

func _separate() -> void:
	for u in units:
		if u.dead or (u.kind != "troop" and u.kind != "neutral") or u.sub == "serpent":
			continue
		var x0 := _hx(u.pos.x - 60)
		var x1 := _hx(u.pos.x + 60) + 1
		for y in range(_hx(u.pos.y - 60), _hx(u.pos.y + 60) + 1):
			for i in range(y * HASH_N + x0, y * HASH_N + x1):
				for o: Unit in cells[i]:
					if o.id <= u.id or o.dead or o.kind == "hero" or o.kind == "struct" or o.sub == "serpent":
						continue
					var d := o.pos - u.pos
					var rad := u.r + o.r + 4
					if absf(d.x) > rad or absf(d.y) > rad:
						continue
					var l := maxf(d.length(), 0.1)
					if l < rad:
						if absf(d.y) < 0.01:
							d.y = 0.5 if u.id % 2 else -0.5
						var k := d * (rad - l) / l * 0.22
						if u.sub != "turret":  # a turret stays where it was put, and the others go round it
							u.pos -= k
						if o.sub != "turret":
							o.pos += k

func _tick_projs(dt: float) -> void:
	for p in projs:
		if p.has("homing"):
			_tick_homing(p, dt)
		elif p.has("hop"):
			_tick_hop(p, dt)
		elif p.has("lock"):
			_tick_pact(p, dt)
		else:
			_tick_shot(p, dt)
			if p.done and p.has("bowls"):  # on a hero, on a shield, or because it has rolled as far as it goes
				emit("shatter", { pos = p.pos, a = p.a, team = p.team, skin = p.src.skin })
	projs = projs.filter(func(p): return not p.done)

func _tick_homing(p: Dictionary, dt: float) -> void:
	var tg: Unit = p.homing
	if tg.dead or tg.whirl:
		p.done = true
		return
	var s: float = p.sp * dt
	p.a = (tg.pos - p.pos).angle()
	var hits: bool = p.pos.distance_to(tg.pos) <= s + tg.r * 0.5
	var to: Vector2 = tg.pos if hits else p.pos + Vector2.from_angle(p.a) * s
	if _stopped(p, p.pos, to):
		return
	if not hits:
		p.pos = to
		return
	p.done = true
	damage(p.src, tg, p.dmg, "phys", p.opt.merged({ from = p.pos }) if p.has("opt") else { atk = true, crit = p.crit, from = p.pos }.merged({ again = true } if p.has("again") else {}))
	if gift(p.src, "chance") > 0 and rng.randf() < gift(p.src, "chance"):
		_ricochet(p, tg)
	if p.look == "head" and tg.kind == "hero" and not guards(tg, p.pos):
		emit("text", { id = tg.id, pos = tg.pos + Vector2(0, 110), s = "Headshot", c = "gold" })
	if p.look == "scatter":
		_scatter(p, tg)
	if p.splash > 0:
		emit("boom", { pos = tg.pos, r = p.splash })
		for u in near(tg.pos, p.splash):
			if u != tg and u.team == tg.team and u.kind != "struct":
				damage(p.src, u, p.dmg * 0.5, "phys", { from = p.pos })

## The pact bullet follows its victim, and hits the first enemy hero it meets.
func _tick_pact(p: Dictionary, dt: float) -> void:
	var tg: Unit = p.lock
	if tg.dead or (tg.whirl and p.pos.distance_to(tg.pos) < p.sp * dt):  # it cannot find him in the storm
		p.done = true
		return
	var from: Vector2 = p.pos
	p.a = (tg.pos - from).angle()
	p.pos = from.move_toward(tg.pos, p.sp * dt)
	if _stopped(p, from, p.pos):
		return
	for u in heroes:
		if u.team != p.team and not u.dead and not u.whirl and Geometry2D.get_closest_point_to_segment(u.pos, from, p.pos).distance_to(u.pos) < u.r + p.r:
			p.done = true
			damage(p.src, u, p.dmg, "phys", { cast = p.cast, crit = true, from = from })
			emit("boom", { pos = u.pos, r = 90.0 })
			return

func _tick_shot(p: Dictionary, dt: float) -> void:
	var from: Vector2 = p.pos
	dt = minf(dt, p.left / p.vel.length())  # the last step stops where its range ends
	p.pos += p.vel * dt
	p.left -= p.vel.length() * dt
	if p.left <= 0.01:
		p.done = true
	if _stopped(p, from, p.pos):
		return
	var hits := near((from + p.pos) / 2, from.distance_to(p.pos) / 2 + p.r)
	hits.sort_custom(func(a, b): return a.pos.distance_squared_to(from) < b.pos.distance_squared_to(from))
	for u in hits:
		if u.dead or u.team == p.team or u.kind == "struct" or u.whirl or u in p.hit or p.has("heroes") and u.kind != "hero":
			continue
		if Geometry2D.get_closest_point_to_segment(u.pos, from, p.pos).distance_to(u.pos) > u.r + p.r:
			continue
		var k: float = p.fall if p.hit else 1.0
		p.hit.append(u)
		if guards(u, u.pos - p.vel):  # too close for the shield to have caught it on its way, but it does no more than it would have then
			_into_shield(p, u, from)
			return
		if p.has("latch"):
			p.done = true
			_latch(p.src, u, p)
			return
		if p.has("slow") or p.has("hold") or p.has("drag"):
			fought(p.src, u)
		if p.has("drag"):
			interrupt(u)
			if u.sub != "turret":
				u.drag = { by = p.src, left = Data.KRATT.drag_far }
		if p.has("slow"):
			slow(u, p.slow[0], p.slow[1])
		if p.has("hold"):
			u.root = maxf(u.root, p.hold)
			u.root_most = u.root
			u.root_look = "roots"
			u.dash = {}
		if p.has("stun") and u.immune <= 0:
			fought(p.src, u)
			interrupt(u)
			u.stun = maxf(u.stun, p.stun * (1.0 if u.kind == "hero" else Data.GOLEM.bowled))
		if p.has("poison"):
			poison(p.src, u, p.poison[0], p.poison[1], p.cast, true)
		if p.has("exposes"):
			_expose(p.src, u)
		if p.has("weaken"):
			weaken(u, p.weaken[0], p.weaken[1])
		if p.has("dares"):
			_challenge(p.src, u)
		if p.has("reveal"):
			u.revealed = p.reveal
			if u.kind == "hero":
				emit("text", { pos = u.pos, s = "Tracked", c = "gold" })
		var more: float = _tithe(p.src, u, p.tithe) if p.has("tithe") else 0.0
		damage(p.src, u, p.dmg * k + more, "phys", { cast = p.cast, from = from })
		if p.has("rebound"):
			_rebound(p, u)
		if p.has("leaps"):
			emit("bless", { pos = u.pos, team = p.team, n = 0 })
			_leap(p, u.pos)
			return
		if not p.pierce and not (p.has("bowls") and u.kind != "hero"):
			p.done = true
			return

func _tick_zones(dt: float) -> void:
	for z in zones:
		z.t -= dt
		if z.get("arm", 0.0) > 0:
			z.arm -= dt
			continue
		if z.look == "snare":
			for h in heroes:
				if h.team != z.team and not h.dead and not h.whirl and h.pos.distance_to(z.pos) < z.r:
					z.t = 0
					h.root = z.hold
					h.root_look = "snare"
					h.dash = {}
					emit("snap", { pos = z.pos, team = z.team })
					_expose(z.src, h)
					damage(z.src, h, z.dmg, "magic", { cast = z.cast, over = true })
					break
		elif z.look == "mushroom":
			_tick_mushroom(z)
		elif z.look in ["spores", "bloom"]:
			_tick_growth(z, dt)
		elif z.look in FIRES:
			_tick_blaze(z)
		elif z.look == "rain":
			if z.t <= 0:
				emit("rain", { pos = z.pos, r = z.r, team = z.team })
				for u in _caught(z.pos, z.r, z.team):
					damage(z.src, u, z.dmg, "phys", { cast = z.cast, over = true })
		elif z.look == "net":
			if z.t <= 0:
				_ensnare(z)
		elif z.look in ["pot", "smoke"]:
			_tick_smoke(z)
		elif z.look == "keg":
			if z.t <= 0:
				_blow_up(z)
		elif z.look == "fort":
			pass  # it only stands there
		elif z.look in Wilds.LOOKS:
			Wilds.tick(self, z, dt)
		elif z.look in Serpent.LOOKS:
			Serpent.tick_zone(self, z)
		elif z.look == "beacon":
			Beacons.tick(self, z)
		elif z.look == "urn":
			Urn.tick(self, z, dt)
		elif z.look == "brambles":
			_tick_brambles(z, dt)
		elif z.look == "hush":
			_tick_hush(z)
		elif z.look == "interdict":
			for u in _caught(z.pos, z.r, z.team):
				silence(z.src, u, Data.JACINTO.linger)
		elif z.t <= 0:
			emit("slam", { pos = z.pos, r = z.r, god = true, team = z.team })
			for u in near(z.pos, z.r - 15):
				if u.team == 1 - z.team and u.kind != "struct":
					damage(null, u, 210, "magic")
	zones = zones.filter(func(z): return z.t > 0)
	if forts:
		forts = forts.filter(func(z): return z.t > 0)

## Spore Cloud and Fungal Bloom: everyone inside is healed or hurt once a beat.
func _tick_growth(z: Dictionary, dt: float) -> void:
	if z.get("host"):
		if z.host.dead:
			z.host = null  # it stays where its carrier fell
		else:
			z.pos = z.host.pos
	z.beat -= dt
	if z.beat > 0.001:
		return
	z.beat += Data.LESHY.beat
	for u in near(z.pos, z.r):
		if u.team == z.team and u.kind != "struct":
			mend(z.src, u, z.heal * Data.LESHY.beat * (1.0 if u.kind == "hero" else Data.LESHY.troop_share))
		elif u.team != z.team and z.look == "spores":
			poison(z.src, u, z.dps, Data.LESHY.cloud_linger, z.cast)
		elif u.team != z.team and u.poisons:
			damage(z.src, u, z.dps * Data.LESHY.beat, "magic", { cast = z.cast, dot = true })

## Condamne's fires. brand: a bundle in the air. cinders and pyre: burning ground. sheet: flame spreading from her hands. omen: the glow before the pyre.
const FIRES := ["brand", "cinders", "sheet", "wall", "omen", "pyre"]

func _tick_blaze(z: Dictionary) -> void:
	var K := Data.CONDAMNE
	match z.look:
		"brand", "omen":
			if z.t > 0:
				return
			emit("blast", { pos = z.pos, r = z.r, big = z.look == "omen", team = z.team })
			for u in _caught(z.pos, z.r, z.team):
				ignite(z.src, u, z.dps, K.linger, z.cast)
				damage(z.src, u, z.dmg, "magic", { cast = z.cast, crit = z.look == "omen", over = true })
			z.look = "cinders" if z.look == "brand" else "pyre"  # the ground goes on burning
			z.t = K.cinders_time if z.look == "cinders" else K.pyre_time
			z.dur = z.t
		"cinders", "pyre":
			if tick % 6 == 0:
				Wilds.catch_fire(self, z.pos, z.r)
			for u in _caught(z.pos, z.r, z.team):
				ignite(z.src, u, z.dps, K.linger, z.cast)
		"sheet":
			var far: float = z.r * (1 - maxf(0, z.t) / z.dur)
			for u in _caught(z.pos, far, z.team):
				var wide := atan2(u.r, z.pos.distance_to(u.pos))  # the edge of a body counts
				if u in z.hit or absf(angle_difference(z.a, (u.pos - z.pos).angle())) > K.melt_arc / 2 + wide:
					continue
				z.hit.append(u)
				if walled(z.team, z.pos, u.pos) or guards(u, z.pos):
					damage(z.src, u, z.dmg, "magic", { cast = z.cast, from = z.pos })
					continue
				var hot := not u.fire.is_empty()
				melt(z.src, u, z.melt[1] if hot else z.melt[0], K.melt_time, hot)
				if u.kind == "hero":
					emit("text", { id = u.id, pos = u.pos + Vector2(0, 110), s = "Armor melted", c = "fire" if hot else "gold" })
				damage(z.src, u, z.dmg, "magic", { cast = z.cast, from = z.pos })
		"wall":
			if tick % 6 == 0:
				for i in 7:
					Wilds.catch_fire(self, z.ends[0].lerp(z.ends[1], i / 6.0), K.wall_half)
			for u in _caught(z.pos, z.r + K.wall_half, z.team):
				if Geometry2D.get_closest_point_to_segment(u.pos, z.ends[0], z.ends[1]).distance_to(u.pos) > K.wall_half + u.r:
					continue
				ignite(z.src, u, z.dps, K.linger, z.cast)
				slow(u, z.slow, 0.6)
				if not u in z.hit:
					z.hit.append(u)
					damage(z.src, u, z.dmg, "magic", { cast = z.cast, over = true })

## Everyone on the other side whom a fire there would touch.
func _caught(p: Vector2, rad: float, team: int) -> Array[Unit]:
	return near(p, rad).filter(func(u): return u.team != team and u.kind != "struct" and not u.dead and not u.whirl)

# ---------------------------------------------------------------- Corvino

## His other barrel goes off a moment after the first. He stands still for that moment. True while he does.
func _second(h: Unit, dt: float) -> bool:
	var s := h.second
	var tg: Unit = s.at
	if tg.dead or tg.whirl or not makes_out(h, tg):
		h.second = {}
		return false
	if h.cast.is_empty():
		_turn(h, (tg.pos - h.pos).angle(), dt)
	s.t -= dt
	if s.t > 0.001:
		return h.cast.is_empty()
	h.second = {}
	_stir(h)
	emit("atk", { pos = h.pos, a = h.face, kind = h.kind, sub = h.sub, id = h.id, team = h.team, head = false, again = true })
	projs.append({ homing = tg, pos = h.pos + Vector2.from_angle(h.face) * h.r, sp = h.proj, dmg = s.dmg, crit = s.crit, src = h, team = h.team, r = 6.0, look = "lead", a = h.face, done = false, splash = 0.0, again = true })
	return false

## Whoever a ball would jump to from that place: the nearest enemy his side can see who has not been hit by it. heroes: whether a hero comes before anyone nearer.
## along: the line it came in on, when it can only go on within `spread` of it.
func bounce_to(team: int, from: Vector2, far: float, hit: Array, heroes_first := false, along := INF) -> Unit:
	var b: Unit = null
	var best := 1e9
	for u in near(from, far):
		if u.team == team or u.kind == "struct" or u.whirl or u.doomed or u in hit or not sees(team, u) or walled(team, from, u.pos):
			continue
		if along != INF and absf(angle_difference(along, (u.pos - from).angle())) > Data.CORVINO.spread:
			continue
		var d := u.pos.distance_to(from) + (1e5 if heroes_first and u.kind != "hero" else 0.0)
		if d < best:
			best = d
			b = u
	return b

## A ball on its way from one victim to the next. It cannot miss, but wagons and a planted shield stop it.
func _send(p: Dictionary, from: Vector2, to: Unit, more: Dictionary) -> void:
	emit("bounce", { pos = from, a = (to.pos - from).angle(), to = to.pos, team = p.team, look = more.look, n = more.get("leaps", 0) })
	projs.append({ hop = to, pos = from, sp = Data.CORVINO.stray, src = p.src, team = p.team, r = 6.0, a = (to.pos - from).angle(), done = false }.merged(more))

## His innate passive.
func _ricochet(p: Dictionary, tg: Unit) -> void:
	var to := null if guards(tg, p.pos) else bounce_to(p.team, tg.pos, gift(p.src, "leap"), [tg])
	if to:
		_send(p, tg.pos, to, { look = "stray", dmg = p.dmg * gift(p.src, "keeps"), opt = { stray = true, echo = true, crit = p.crit } })

func _rebound(p: Dictionary, tg: Unit) -> void:
	var to := bounce_to(p.team, tg.pos, Data.CORVINO.behind, [tg], true, p.a)
	if to:
		_send(p, tg.pos, to, { look = "pair", dmg = p.dmg * p.rebound, opt = { cast = p.cast } })

## The blessed ball goes on to the next enemy, harder each time, until it has hit as many as it can.
func _leap(p: Dictionary, from: Vector2) -> void:
	p.done = true
	var to: Unit = bounce_to(p.team, from, Data.CORVINO.leap, p.hit, true) if p.hit.size() < p.left_to_hit else null
	if to:
		_send(p, from, to, { look = "blessed", dmg = p.dmg, hit = p.hit, left_to_hit = p.left_to_hit, leaps = p.leaps + 1, cast = p.cast, opt = { cast = p.cast, crit = true } })

func _tick_hop(p: Dictionary, dt: float) -> void:
	var tg: Unit = p.hop
	if tg.dead or tg.whirl:
		p.done = true
		if p.has("leaps"):  # someone else got them first
			p.leaps -= 1
			_leap(p, p.pos)
		return
	var s: float = p.sp * dt
	p.a = (tg.pos - p.pos).angle()
	var hits: bool = p.pos.distance_to(tg.pos) <= s + tg.r * 0.5
	var to: Vector2 = tg.pos if hits else p.pos + Vector2.from_angle(p.a) * s
	if _stopped(p, p.pos, to):
		return
	if not hits:
		p.pos = to
		return
	p.done = true
	var met := guards(tg, p.pos)
	damage(p.src, tg, p.dmg * (1 + Data.CORVINO.climb * p.get("leaps", 0)), "phys", p.opt.merged({ from = p.pos }))
	if p.has("leaps") and not met:
		emit("bless", { pos = tg.pos, team = p.team, n = p.leaps })
		p.hit.append(tg)
		_leap(p, tg.pos)

## The pot bursts where it lands, and the smoke stands there. Whoever it was thrown at is caught in it as it bursts, or it has missed.
func _tick_smoke(z: Dictionary) -> void:
	var burst: bool = z.look == "pot"
	if burst:
		if z.t > 0:
			return
		z.look = "smoke"
		z.t = z.lasts
		z.dur = z.lasts
		emit("smoke", { pos = z.pos, r = z.r, team = z.team })
	for u in near(z.pos, z.r):
		if u.team == z.team or u.kind == "struct" or u.whirl or u.pos.distance_to(z.pos) >= z.r:
			continue
		u.smoke = { pos = z.pos, r = z.r }
		u.smoke_t = 0.1
		slow(u, z.slow, 0.25)
		if u.kind == "hero":
			fought(z.src, u, burst)
			if burst and not z.cast.paid:
				_landed(z.src, z.cast)

## Everyone in front of him who is not behind a shield or wagons is blinded.
func _flash(h: Unit, a: Dictionary, dir: float, dmg: float, cast: Dictionary) -> void:
	for u in _before(h, dir, a.range, a.arc):
		if not walled(h.team, h.pos, u.pos) and not guards(u, h.pos) and u.immune <= 0:
			u.blind_t = maxf(u.blind_t, a.blind)
			if u.kind == "hero":
				emit("blind", { id = u.id, pos = u.pos, team = h.team })
		damage(h, u, dmg, "magic", { cast = cast })

# ---------------------------------------------------------------- Kalthoff

## While he walks his gun stays on whoever he attacked last. Once they have been out of reach for a while he lets them go.
func _shoot_walking(h: Unit, dt: float) -> void:
	var tg := h.mark
	if tg.dead or tg.whirl or not vulnerable(tg) or not makes_out(h, tg) or h.pos.distance_to(tg.pos) - tg.r > h.attack_range or walled(h.team, h.pos, tg.pos):
		h.wind = 0
		h.mark_t -= dt
		if tg.dead or h.mark_t <= 0:
			h.mark = null
		return
	h.mark_t = Data.KALTHOFF.forget
	h.aims = true
	if h.atk_cd <= 0 and h.burst.is_empty():
		_load(h, tg, dt, gift(h, "walking"), (tg.pos - h.pos).angle())

func _tick_burst(h: Unit, dt: float) -> void:
	var b := h.burst
	var tg: Unit = b.at
	if tg.dead or tg.whirl or not makes_out(h, tg) or h.pos.distance_to(tg.pos) - tg.r > Data.HEROES.kalthoff.abilities.Q.range + Data.KALTHOFF.leash:
		h.burst = {}
		return
	var way := (tg.pos - h.pos).angle()
	if h.order == "" and h.cast.is_empty():
		_turn(h, way, dt)
	b.t -= dt * (Data.KALTHOFF.twice if overwound(h) else 1.0)
	while b.t <= 0.001 and b.left > 0:
		b.t += Data.KALTHOFF.gap
		b.left -= 1
		_stir(h)
		emit("rapid", { id = h.id, pos = h.pos, a = way, team = h.team, left = b.left })
		projs.append({ homing = tg, pos = h.pos + Vector2.from_angle(way) * h.r, sp = h.proj, dmg = b.dmg, src = h, team = h.team, r = 6.0, look = "slug", a = way, done = false, splash = 0.0, opt = { cast = b.cast } })
	if b.left <= 0:
		h.burst = {}

## Whether its springs are wound too tight now: Kalthoff's own, and those of all his turrets.
static func overwound(u: Unit) -> bool:
	return u.wound > 0 or u.sub == "turret" and u.maker.wound > 0

## Those of his turrets that stand, the oldest first.
func turrets(h: Unit) -> Array:
	return units.filter(func(u): return u.sub == "turret" and u.maker == h and not u.dead)

func _set_up(h: Unit, p: Vector2, a: float) -> Unit:
	var old := turrets(h)
	for i in old.size() - int(num(h, "W", "guns")) + 1:
		crumble(old[i])
	var d := Data.TURRET
	var u := Unit.new()
	u.kind = "troop"
	u.sub = "turret"
	u.name = "Turret"
	u.team = h.team
	u.maker = h
	u.pos = p
	u.max_hp = roundf(worth(h, "W", "gun_hp"))
	u.hp = u.max_hp
	u.dmg = worth(h, "W", "gun_dmg") + num(h, "W", "gun_share") * h.dmg * h.power
	u.attack_range = d.range
	u.rate = d.rate
	u.r = d.r
	u.armor = d.armor
	u.payout = d.pay
	u.proj = d.proj
	u.life = Data.KALTHOFF.turret_time
	u.rise = Data.KALTHOFF.setup
	add(u)
	u.face = a
	emit("setup", { pos = p, team = h.team, id = u.id })
	return u

## A turret shoots at whoever its maker is shooting at, else goes on with whoever it has, else takes the nearest.
func _tick_turret(u: Unit, dt: float) -> void:
	u.life -= dt
	if u.life <= 0:
		crumble(u)
		return
	u.rise -= dt
	if u.rise > 0 or u.stun > 0:
		u.wind = 0
		return
	var h := u.maker
	var his: Unit = h.burst.at if h.burst else h.mark
	if not h.dead and _can_shoot(u, his):
		u.target = his
	elif not _can_shoot(u, u.target) or (tick + u.id) % 15 == 0:
		u.target = closest(u, u.attack_range)
	if u.target:
		_swing(u, u.target, dt)
	else:
		u.wind = 0

func _can_shoot(u: Unit, tg: Unit) -> bool:
	return tg != null and not tg.dead and not tg.whirl and tg.team != u.team and tg.sub != "banner" and vulnerable(tg) and makes_out(u, tg) and _in_reach(u, tg) and not walled(u.team, u.pos, tg.pos)

## The keg goes off. Everyone around it is thrown outward, unless a shield or wagons stand between.
func _blow_up(z: Dictionary) -> void:
	emit("keg", { pos = z.pos, r = z.r, team = z.team })
	for u in _caught(z.pos, z.r, z.team):
		shove(z.src, u, z.pos if z.pos.distance_to(u.pos) > 8 else z.from, Data.KALTHOFF.knock, Data.KALTHOFF.fly)
		damage(z.src, u, z.dmg, "phys", { cast = z.cast, from = z.pos })

# ---------------------------------------------------------------- Swan

## Everyone right in front of him is hit and stunned at once.
func _bash(h: Unit, d: Vector2, a: Dictionary, dmg: float, cast: Dictionary) -> void:
	var end: Vector2 = h.pos + d * a.range
	for u in _caught((h.pos + end) / 2, (a.range + a.w) / 2, h.team):
		if Geometry2D.get_closest_point_to_segment(u.pos, h.pos, end).distance_to(u.pos) > a.w / 2 + u.r or walled(h.team, h.pos, u.pos):
			continue
		if not guards(u, h.pos) and u.immune <= 0:
			interrupt(u)
			u.stun = maxf(u.stun, num(h, "Q", "stun"))
			fought(h, u)
		damage(h, u, dmg, "phys", { cast = cast })

## Takes the planted shield up again.
func lift(h: Unit) -> void:
	h.brace = {}
	emit("lift", { id = h.id, pos = h.pos })

## Whether `u` has a planted shield, or Ruthven's blade, between them and that place.
func guards(u: Unit, from: Vector2) -> bool:
	return not u.brace.is_empty() and absf(angle_difference(u.brace.dir, (from - u.pos).angle())) <= u.brace.get("arc", Data.SWAN.arc) / 2

## Whether someone else's wagon fort stands between two places, for whoever is on `team`.
func walled(team: int, a: Vector2, b: Vector2) -> bool:
	for z in forts:
		if z.team == team:
			continue
		var within: bool = a.distance_to(z.pos) < z.r
		if within != (b.distance_to(z.pos) < z.r) or not within and Geometry2D.get_closest_point_to_segment(z.pos, a, b).distance_to(z.pos) < z.r:
			return true
	return false

## Nobody on the other side gets through the wagons: they stay on the side they were on.
func _wall_out(u: Unit, z: Dictionary) -> void:
	var out: bool = u.prev.distance_to(z.pos) >= z.r
	var d: float = u.pos.distance_to(z.pos)
	var thick: float = Data.SWAN.wagon + u.r * 0.7
	if d < z.r + thick if out else d > z.r - thick:
		u.pos = z.pos + ((u.pos - z.pos) / d if d > 1 else Vector2.RIGHT) * (z.r + (thick if out else -thick))

## The share of a blow that gets past wagons and a planted shield.
func _past_shields(src: Unit, tg: Unit, opt: Dictionary) -> float:
	if src == null or src == tg or opt.has("dot") or opt.has("over"):
		return 1.0
	var from: Vector2 = opt.get("from", src.pos)
	if walled(src.team, from, tg.pos):
		if not opt.has("beam"):
			emit("clank", { pos = from.move_toward(tg.pos, from.distance_to(tg.pos) / 2), wood = true })
		return 0.0
	if guards(tg, from):
		if tg.brace.has("parry"):
			if opt.has("beam"):   # no blade turns a ray of the sun aside
				return 1.0
			_turn_aside(src, tg, from)
		elif not opt.has("beam"):
			emit("clank", { pos = tg.pos + Vector2.from_angle(tg.brace.dir) * Data.SWAN.plate_at, id = tg.id })
		return 1 - tg.brace.block
	return 1.0

## Whether a shot on its way from one place to the next runs into enemy wagons or a planted shield. If so it goes no further.
func _stopped(p: Dictionary, from: Vector2, to: Vector2) -> bool:
	if walled(p.team, from, to):
		p.done = true
		emit("clank", { pos = from, wood = true })
		return true
	for h in heroes:
		if h.brace.is_empty() or h.brace.has("parry") or h.team == p.team or h.dead or p.get("homing") == h or p.get("hop") == h or h in p.get("hit", []):
			continue
		var d := Vector2.from_angle(h.brace.dir)
		var mid: Vector2 = h.pos + d * Data.SWAN.plate_at
		var across: Vector2 = d.orthogonal() * (Data.SWAN.plate + p.r)
		if d.dot(to - from) < 0 and Geometry2D.segment_intersects_segment(from, to, mid - across, mid + across) != null:
			_into_shield(p, h, from)
			return true
	return false

## The shield takes the shot, whoever it was meant for, and nothing else the shot would have done happens.
func _into_shield(p: Dictionary, h: Unit, from: Vector2) -> void:
	p.done = true
	damage(p.src, h, p.dmg, "phys", { from = h.pos + Vector2.from_angle(h.brace.dir) * 200 })

## His armor is shared with those nearest to him.
func _lend(h: Unit) -> void:
	if h.sub != "swan" or h.ranks.E <= 0:
		return
	for o in linked(h):
		var n := h.armor * num(h, "E", "lend")
		if o.lent_t <= 0 or n >= o.lent:
			o.lent = n
			o.lent_by = h
			o.lent_t = 0.1

## The allied heroes his armor is linked to now, the nearest first.
func linked(h: Unit) -> Array:
	var out := heroes.filter(func(o): return o != h and o.team == h.team and not o.dead and o.pos.distance_to(h.pos) < Data.HEROES.swan.abilities.E.w)
	out.sort_custom(func(a, b): return a.pos.distance_squared_to(h.pos) < b.pos.distance_squared_to(h.pos))
	return out.slice(0, int(num(h, "E", "friends")))

## Whether `u` is on the move away from `h`.
static func runs_from(u: Unit, h: Unit) -> bool:
	return u.vel.length() > 60 and u.vel.normalized().dot((u.pos - h.pos).normalized()) > 0.4

# ---------------------------------------------------------------- Wolfe, and what he turns into

## Takes another shape, one of Data.FORMS, or with "" goes back to the hero's own. Health stays the same share of the whole.
func change(h: Unit, form: String) -> void:
	var part := h.hp / h.max_hp
	h.form = form
	h.wind = 0
	for k in h.spare:  # each shape's abilities recharge for themselves
		var was := [h.cd[k], h.cd_max[k]]
		h.cd[k] = maxf(0, h.spare[k])
		h.cd_max[k] = h.spare_max[k]
		h.spare[k] = was[0]
		h.spare_max[k] = was[1]
	var ult: Dictionary = Data.HEROES[h.sub].abilities.R
	h.form_dur = Data.at_rank(ult, "lasts", h.ranks.R) if form else 1.0
	h.form_t = h.form_dur if form else 0.0
	h.cd_max.R = 1.0 if form else maxf(0.1, Data.at_rank(ult, "cd", h.ranks.R) * (1 - h.s.cdr))  # a moment in which pressing twice does not turn him straight back
	h.cd.R = h.cd_max.R
	recalc(h)
	if h.dead:
		return
	h.hp = maxf(1, h.max_hp * part)
	emit("turn", { id = h.id, pos = h.pos, team = h.team, form = form })

## What the shape a hero is in adds, by the rank of the ultimate that gave it to them.
static func _beast(h: Unit, what: String) -> float:
	return Data.at_rank(Data.HEROES[h.sub].abilities.R, what, h.ranks.R) if h.form else 0.0

## Everyone on the other side within reach in front of h, over `arc` radians. The edge of a body counts.
func _before(h: Unit, dir: float, reach: float, arc: float) -> Array[Unit]:
	return _fan(h.pos, dir, reach, arc, h.team)

func _fan(from: Vector2, dir: float, reach: float, arc: float, team: int) -> Array[Unit]:
	return _caught(from, reach, team).filter(func(u): return absf(angle_difference(dir, (u.pos - from).angle())) <= arc / 2 + atan2(u.r, from.distance_to(u.pos)))

## The rest of his shot goes past the one he aimed at, and into whoever stands beside or behind them.
func _scatter(p: Dictionary, tg: Unit) -> void:
	var K := Data.WOLFE
	emit("scatter", { id = p.src.id, pos = tg.pos, a = (tg.pos - p.from).angle(), team = p.team })
	for u in _fan(p.from, (tg.pos - p.from).angle(), p.from.distance_to(tg.pos) + K.spread_far, K.spread * 2, p.team):
		if u != tg:
			damage(p.src, u, p.dmg * K.spread_part, "phys", { from = p.from })

## The net comes down. It falls from above, so no shield stops it.
func _ensnare(z: Dictionary) -> void:
	var on := _caught(z.pos, z.r, z.team)
	emit("net", { id = z.src.id, pos = z.pos, r = z.r, a = z.a, team = z.team, empty = not on.any(func(u): return u.kind == "hero" and u.immune <= 0) })
	for u in on:
		if u.immune <= 0:
			slow(u, z.slow, z.tangle)
			u.tangled = maxf(u.tangled, z.tangle)
			fought(z.src, u)
		damage(z.src, u, z.dmg, "phys", { cast = z.cast, over = true })

## Knocks someone `far` away from `from`, helpless for the `time` it takes. Something solid stops them sooner. False if it can't move them.
## over: it comes from above or from the ground, so no shield or wagon is in the way.
func shove(src: Unit, u: Unit, from: Vector2, far: float, time := 0.3, over := false) -> bool:
	if u.dead or u.kind == "struct" or u.sub in ["turret", "serpent"] or u.immune > 0 or u.whirl or u.carried or not over and (guards(u, from) or walled(src.team, from, u.pos)):
		return false
	fought(src, u)
	interrupt(u)
	u.drag = {}
	u.shove = { v = (u.pos - from).normalized() * far / time if u.pos.distance_to(from) > 1 else Vector2.from_angle(src.face) * far / time, t = time, dur = time }
	u.stun = maxf(u.stun, time)
	return true

## Fast at first, and slower as they come down.
func _tick_shove(u: Unit, dt: float) -> void:
	var s := u.shove
	if s.has("lands"):
		_tick_thrown(u, dt)
		return
	var from := u.pos
	var go: Vector2 = s.v * dt * 2 * s.t / s.dur
	s.t -= dt
	if u.dead or u.carried or s.t <= 0.001:
		u.shove = {}
		return
	u.pos += go
	collide(u)
	if u.pos.distance_to(from) < go.length() * 0.35:
		u.shove = {}  # into something solid

## Through the air by his own doing: thrown back by his gun, or leaping.
func _tick_glide(h: Unit, dt: float) -> void:
	var d := h.dash
	var from := h.pos
	var go: Vector2 = d.v * minf(dt, d.t)
	d.t -= dt
	if d.has("lunge") and _run_through(h, d, go):
		return
	h.pos += go
	collide(h)
	if d.t > 0.001 and h.pos.distance_to(from) >= go.length() * 0.35:
		return
	h.dash = {}
	if d.has("lands"):
		_pounce(h, d)

## He comes down on them, and goes on at the first hero under his claws.
func _pounce(h: Unit, d: Dictionary) -> void:
	emit("crash" if d.has("slow") else "pounce", { id = h.id, pos = h.pos, r = d.lands, team = h.team })
	for u in _caught(h.pos, d.lands, h.team):
		if d.has("slow"):
			fought(h, u)
			slow(u, d.slow, Data.GOLEM.slow_time)
		damage(h, u, d.dmg, "phys", { cast = d.cast })
		if u.kind == "hero" and not u.dead and (h.target == null or h.target.kind != "hero"):
			attack(h, u)

## His jaws close on one enemy: a hero if there is one in front of him, else whoever is nearest.
func _maul(h: Unit, d: Vector2, a: Dictionary, dmg: float, cast: Dictionary) -> void:
	var b := _foremost(h, d, a)
	if b == null:
		return
	emit("maul", { id = h.id, pos = b.pos, a = d.angle(), team = h.team })
	silence(h, b, num(h, "W", "silence"), h.pos)
	damage(h, b, dmg, "phys", { cast = cast })

## Whoever is right in front of a hero, as far and as wide as the ability goes: a hero if there is one, else the nearest.
func _foremost(h: Unit, d: Vector2, a: Dictionary) -> Unit:
	var end: Vector2 = h.pos + d * a.range
	var b: Unit = null
	for u in _caught((h.pos + end) / 2, (a.range + a.w) / 2, h.team):
		if Geometry2D.get_closest_point_to_segment(u.pos, h.pos, end).distance_to(u.pos) > a.w / 2 + u.r or walled(h.team, h.pos, u.pos):
			continue
		if b == null or (u.kind == "hero") == (b.kind == "hero") and u.pos.distance_to(h.pos) < b.pos.distance_to(h.pos) or u.kind == "hero" and b.kind != "hero":
			b = u
	return b

# ---------------------------------------------------------------- Ruthven

## One step of his lunge. He goes through foot soldiers, and stops at the first hero or beast his point meets to go on at them.
func _run_through(h: Unit, d: Dictionary, go: Vector2) -> bool:
	var way := go.normalized()
	var b: Unit = null
	var far := 1e9
	var through: Array[Unit] = []
	for u in near(h.pos + go / 2, go.length() / 2 + h.r + d.lunge / 2 + 20):
		if u.team == h.team or u.kind == "struct" or u.whirl or u.id in d.ran or walled(h.team, h.pos, u.pos):
			continue
		var on := (u.pos - h.pos).dot(way)
		if on <= 0 or on - u.r - h.r - 14 > go.length() or absf((u.pos - h.pos).cross(way)) > d.lunge / 2 + u.r:
			continue
		if u.kind == "troop":
			through.append(u)
		elif on < far:
			far = on
			b = u
	var from := h.pos
	for u in through:
		if (u.pos - from).dot(way) < far:
			d.ran.append(u.id)
			_stab(h, u, d, from)
	if b == null:
		return false
	h.dash = {}
	h.pos += way * clampf(far - b.r - h.r - 14, 0, go.length())
	h.face = (b.pos - h.pos).angle()
	collide(h)
	_stab(h, b, d, from)
	if b.kind == "hero" and d.cast.paid:
		h.cd.Q = maxf(0, h.cd.Q - h.cd_max.Q * Data.RUTHVEN.back)
	if not b.dead and (b.kind == "hero" or h.target == null):
		attack(h, b)
	return true

func _stab(h: Unit, u: Unit, d: Dictionary, from: Vector2) -> void:
	emit("stab", { id = h.id, on = u.id, pos = u.pos, a = d.v.angle(), team = h.team })
	damage(h, u, d.dmg, "phys", { cast = d.cast, from = from })

## His blade has turned a blow aside. A hero who struck it from close by is answered for it, on his next step.
func _turn_aside(src: Unit, h: Unit, from: Vector2) -> void:
	emit("turned", { id = h.id, pos = h.pos + (from - h.pos).limit_length(46), team = h.team })
	if src.kind == "hero" and not h.brace.has("foe") and not h.brace.has("done") and src.pos.distance_to(h.pos) - src.r <= Data.HEROES.ruthven.abilities.W.range:
		h.brace.foe = src

func _riposte(h: Unit) -> void:
	var b := h.brace
	var u: Unit = b.foe
	b.erase("foe")
	if u.dead or u.whirl or walled(h.team, h.pos, u.pos):
		return
	b.done = true
	b.t = minf(b.t, Data.RUTHVEN.stands)
	b.dir = (u.pos - h.pos).angle()
	emit("riposte", { id = h.id, on = u.id, pos = u.pos, a = b.dir, team = h.team })
	if u.immune <= 0 and not guards(u, h.pos):
		interrupt(u)
		u.stun = maxf(u.stun, b.stun)
		fought(h, u)
	damage(h, u, b.dmg, "phys", { cast = b.cast })

## The glove has hit them. Until it is settled he hurts them more, and everyone else hurts him less.
func _challenge(h: Unit, u: Unit) -> void:
	if h.dead:
		return
	h.duel = { on = u, t = num(h, "E", "lasts"), dur = num(h, "E", "lasts"), scorn = num(h, "E", "scorn"), ward = num(h, "E", "ward") }
	emit("duel", { id = h.id, on = u.id, pos = u.pos, team = h.team })

## Whether a blow against h comes from someone who has no part in his duel. Towers ask nobody's leave.
func _meddles(src: Unit, h: Unit) -> bool:
	if src == null or src == h.duel.on or src.maker == h.duel.on:
		return false
	return src.kind != "struct" or src.maker != null

func _tick_duel(h: Unit, dt: float) -> void:
	h.duel.t -= dt
	if h.duel.on.dead:
		h.cd.E = 0
		emit("satisfied", { id = h.id, on = h.duel.on.id, pos = h.pos, team = h.team })
		h.duel = {}
	elif h.duel.t <= 0 or h.pos.distance_to(h.duel.on.pos) > Data.RUTHVEN.apart:
		h.duel = {}

## His hand is at their throat, and the shares of health they have left change places, as far as `trade` goes. It never kills.
func _exchange(h: Unit, u: Unit) -> void:
	if u.whirl or not better_off(u, h) or h.pos.distance_to(u.pos) > Data.HEROES.ruthven.abilities.R.range + Data.RUTHVEN.slips or guards(u, h.pos) or walled(h.team, h.pos, u.pos):
		h.cd.R = minf(h.cd.R, Data.RUTHVEN.again)
		if guards(u, h.pos):
			emit("clank", { pos = (h.pos + u.pos) / 2, id = u.id })
		else:
			emit("text", { id = h.id, pos = h.pos, s = "Out of his reach" if better_off(u, h) else "Nothing to gain", c = "bad" })
		return
	var n := minf(u.hp / u.max_hp - h.hp / h.max_hp, num(h, "R", "trade"))
	_unveil(u)
	fought(h, u)
	u.combat = 5
	h.combat = 5
	u.last_hero = h
	u.last_hero_t = t
	if u.recall > 0:
		u.recall = 0
		u.stun = maxf(u.stun, R.recall_hit_stun)
	var lost := minf(u.hp - 1, n * u.max_hp)
	u.hp -= lost
	h.hp = minf(h.max_hp, h.hp + n * h.max_hp)
	emit("trade", { id = h.id, on = u.id, pos = u.pos, at = h.pos, team = h.team, n = roundi(lost), got = roundi(n * h.max_hp), share = n })
	_saves(u)

# ---------------------------------------------------------------- the Golem

## He takes hold of somebody. While he has them they cannot walk, but once they have their breath back they can fight.
func _seize(h: Unit, d: Vector2, a: Dictionary) -> void:
	var u := _foremost(h, d, a)
	if u == null:
		return
	if u.immune > 0 or u.sub in ["banner", "turret", "serpent"] or u.held or guards(u, h.pos):
		if u.brace.has("parry"):
			_turn_aside(h, u, h.pos)
		else:
			emit("clank", { pos = (h.pos + u.pos) / 2, id = u.id })
		return
	fought(h, u)
	interrupt(u)
	u.drag = {}
	u.shove = {}
	u.held = h
	u.stun = maxf(u.stun, num(h, "W", "stun"))
	h.grip = { on = u, t = Data.GOLEM.hold, dur = Data.GOLEM.hold }
	h.cd.W = 0  # it recharges from when his hand is empty again
	stop(h)
	emit("grab", { id = h.id, on = u.id, pos = u.pos, team = h.team })
	_tick_grip(h, 0.0)

func _tick_grip(h: Unit, dt: float) -> void:
	var u: Unit = h.grip.on
	if h.cast.is_empty():
		h.grip.t -= dt
	if u.dead or u.whirl or u.immune > 0 or u.carried or u.held != h or h.carried or h.stun > 0 or h.grip.t <= 0:
		let_go(h)
		return
	u.root = maxf(u.root, STEP * 2)  # whatever holds for somebody who is caught fast holds for them too
	u.root_look = "hand"
	u.pos = h.pos + Vector2.from_angle(h.face + 0.55) * h.r * 1.25

## His hand opens, for whatever reason, and whoever was in it stands on their feet again.
func let_go(h: Unit) -> void:
	if h.grip.is_empty():
		return
	var u: Unit = h.grip.on
	h.grip = {}
	h.cd_max.W = maxf(0.1, num(h, "W", "cd") * (1 - h.s.cdr))
	h.cd.W = h.cd_max.W
	if u.held == h:
		u.held = null
		u.root = 0
		if not u.dead:
			u.pos = h.pos + Vector2.from_angle(h.face) * (h.r + u.r)
			collide(u)

## They fly over everything in between.
func _hurl(h: Unit, to: Vector2, wide_: float, dmg: float, cast: Dictionary) -> void:
	var u: Unit = h.grip.on
	let_go(h)
	to = free_near(to, u.team if u.team < 2 else h.team)   # creatures have no side, and no gates of their own
	var time: float = Data.GOLEM.flight
	u.shove = { v = (to - u.pos) / time, t = time, dur = time, to = to, lands = wide_, by = h, dmg = dmg, cast = cast }
	u.stun = maxf(u.stun, time)
	u.wind = 0
	u.recall = 0
	emit("hurl", { id = h.id, on = u.id, pos = h.pos, team = h.team })

func _tick_thrown(u: Unit, dt: float) -> void:
	var s := u.shove
	s.t -= dt
	if u.dead or u.carried or u.held:
		u.shove = {}
		return
	u.pos = s.to - s.v * maxf(s.t, 0)
	if s.t > 0.001:
		u.stun = maxf(u.stun, dt * 1.5)
		return
	u.shove = {}
	collide(u)
	emit("crash", { id = -1, pos = u.pos, r = s.lands, team = s.by.team })
	for o in _caught(u.pos, s.lands, s.by.team):
		damage(s.by, o, s.dmg, "phys", { cast = s.cast, over = true })

## One blow after another, for as long as nobody stops him.
func _tick_pound(h: Unit, dt: float) -> void:
	var p := h.pound
	p.t -= dt
	if p.t > 0.001:
		return
	if p.left <= 0:  # he has to get up from the last one
		h.pound = {}
		return
	p.left -= 1
	p.t += Data.GOLEM.beat if p.left else 0.3
	emit("tremor", { id = h.id, pos = h.pos, r = p.r, a = h.face, team = h.team, left = p.left })
	for u in _caught(h.pos, p.r, h.team):
		if u.immune <= 0:
			interrupt(u)
			u.stun = maxf(u.stun, Data.GOLEM.dazed)
		fought(h, u)
		damage(h, u, p.dmg, "phys", { cast = p.cast, over = true })

# ---------------------------------------------------------------- the Green Man

## Quick for a moment once he has come out of tall brush.
func _out_of_brush(h: Unit, dt: float) -> void:
	h.quick -= dt
	if h.brush < 0 and h.lurked:
		h.quick = Data.GREENMAN.quick_time
		emit("quick", { id = h.id, pos = h.pos, team = h.team })
	h.lurked = h.brush >= 0

## The brambles slow everyone on the other side who is among them, and once a beat their thorns hurt.
func _tick_brambles(z: Dictionary, dt: float) -> void:
	z.beat -= dt
	var bites: bool = z.beat <= 0.001 and z.t > 0.001
	if bites:
		z.beat += Data.GREENMAN.bramble_beat
	for u in _caught(z.pos, z.r, z.team):
		slow(u, z.slow, Data.GREENMAN.bramble_linger)
		var first: bool = not u in z.hit
		if first:
			z.hit.append(u)
			fought(z.src, u)
		if bites:
			var opt := { cast = z.cast, over = true }
			if not first:
				opt.dot = true
			damage(z.src, u, z.dps * Data.GREENMAN.bramble_beat, "magic", opt)

## The vines have caught someone. They pull him there, unless something holds him, and start to drain.
func _latch(h: Unit, u: Unit, p: Dictionary) -> void:
	if h.dead:
		return
	fought(h, u)
	h.vine = { on = u, t = Data.GREENMAN.vine_time, beat = STEP, bite = p.dmg, cast = p.cast, far = h.pos.distance_to(u.pos) + 60 }
	if h.root <= 0 and h.stun <= 0 and h.carried == null and h.drag.is_empty() and h.dash.is_empty():
		h.recall = 0
		h.wind = 0
		h.dash = { to = u, t = 1.0 }
		attack(h, u)
	emit("latch", { id = h.id, pos = u.pos, team = h.team })

func _tick_vine(h: Unit, dt: float) -> void:
	var v := h.vine
	var u: Unit = v.on
	var far := h.pos.distance_to(u.pos) - u.r
	if h.dash.is_empty():
		v.far = Data.GREENMAN.leash
	if u.dead or u.whirl or v.t <= 0.001 or far > v.far or walled(h.team, h.pos, u.pos):
		if not u.dead and v.t > 0.001:
			emit("torn", { id = h.id, pos = h.pos.lerp(u.pos, 0.6), team = h.team })
		h.vine = {}
		return
	v.t -= dt
	v.beat -= dt
	if v.beat > 0.001:
		return
	v.beat += Data.GREENMAN.vine_beat
	var opt := { cast = v.cast, over = true }
	if v.has("bit"):
		opt.dot = true
	v.bit = true
	var had := u.hp
	var n := minf(had, damage(h, u, v.bite, "magic", opt))
	if n > 0:
		mend(h, h, n, u)
		_lend_health(h, n)

## Part of what heals the Green Man goes to the hero beside him who needs it most. He loses nothing by it, and it does not matter whether he had any use for the rest.
func _lend_health(h: Unit, n: float) -> void:
	var part := gift(h, "gives")
	var o := most_wounded(h, gift(h, "near"), true) if part > 0 else null
	if o:
		mend(h, o, n * part, h)

## Pulled along his own vines until he stands before whoever they hold.
func _tick_haul(h: Unit, dt: float) -> void:
	var u: Unit = h.dash.to
	var from := h.pos
	var left := h.pos.distance_to(u.pos) - h.r - u.r - 24
	var go := minf(Data.GREENMAN.haul * dt, left)
	h.dash.t -= dt
	if go > 0 and h.vine:
		h.face = (u.pos - h.pos).angle()
		h.pos = h.pos.move_toward(u.pos, go)
		collide(h)
	if go <= 0 or h.vine.is_empty() or h.dash.t <= 0 or h.pos.distance_to(from) < go * 0.35:  # he is there, they tore, or something solid is in the way
		h.dash = {}

## Someone has fallen. A Green Man on their side whose ultimate is ready brings them back: one close enough to them, or himself.
func _second_spring(tg: Unit) -> void:
	var by: Unit = null
	for h in heroes:
		if h.sub != "greenman" or h.team != tg.team or not ready_by_itself(h, "R"):
			continue
		if h == tg or not h.dead and h.pos.distance_to(tg.pos) < wide(h, "R") and (by == null or h.pos.distance_to(tg.pos) < by.pos.distance_to(tg.pos)):
			by = h
	if by == null or winner >= 0:
		return
	by.cd_max.R = maxf(0.1, num(by, "R", "cd") * (1 - by.s.cdr))
	by.cd.R = by.cd_max.R
	tg.waking = { by = by, t = Data.GREENMAN.wake_time }
	emit("rouse", { id = tg.id, by = by.id, pos = tg.pos, team = tg.team })

## Whether a passive that has to recharge is there to be used.
func ready_by_itself(h: Unit, k: String) -> bool:
	return h.ranks[k] > 0 and h.cd[k] <= 0

func _wake(h: Unit) -> void:
	var by: Unit = h.waking.by
	h.waking = {}
	h.dead = false
	h.respawn = 0
	h.prev = h.pos
	h.vel = Vector2.ZERO
	h.hp = h.max_hp * Data.GREENMAN.wake_health
	by.healed += h.hp
	helped(by, h)
	emit("wake", { id = h.id, pos = h.pos, team = h.team })
	emit("say", { s = "%s rises again" % called(h) if by == h else "%s brings %s back to life" % [called(by), called(h)], team = h.team })

# ---------------------------------------------------------------- Jacinto

## Whether `tg` used an ability so lately that `h`, a Jacinto, hurts it more for it.
func caught_out(h: Unit, tg: Unit) -> bool:
	return h != null and h.kind == "hero" and h.team != tg.team and gift(h, "caught") > 0 and t - tg.acted <= gift(h, "window")

## Burns as much of a hero's mana as they have, up to `n`, and returns how much more the shot hurts for it.
func _tithe(h: Unit, u: Unit, n: float) -> float:
	n = minf(n, u.mana) if u.kind == "hero" else 0.0
	if n < 1 or u.immune > 0:
		return 0.0
	u.mana -= n
	emit("tithe", { id = u.id, pos = u.pos, team = h.team, n = roundi(n) })
	return n * Data.JACINTO.tithe_hurts

## His voice spreads out from him in a wedge, and whoever it reaches falls silent.
func _tick_hush(z: Dictionary) -> void:
	for u in _caught(z.pos, z.r * (1 - maxf(0, z.t) / z.dur), z.team):
		var wide := atan2(u.r, z.pos.distance_to(u.pos))  # the edge of a body counts
		if u in z.hit or absf(angle_difference(z.a, (u.pos - z.pos).angle())) > Data.HEROES.jacinto.abilities.E.arc / 2 + wide:
			continue
		z.hit.append(u)
		if not walled(z.team, z.pos, u.pos):
			silence(z.src, u, z.mute, z.pos)
		damage(z.src, u, z.dmg, "magic", { cast = z.cast, from = z.pos })

## The spring of each base strikes enemies on its terrace, again and again until they leave or fall. Nobody gets the blow: a kill goes to the hero who fought them last.
func _tick_guard(dt: float) -> void:
	for u in units:
		if u.dead or u.team > 1 or u.kind == "struct" and u.maker == null or not GameMap.at_home(1 - u.team, u.pos):
			u.trespass = 0
			continue
		var beats := _guard_beats(u.trespass)
		u.trespass += dt
		if _guard_beats(u.trespass) > beats:
			damage(null, u, u.max_hp * Data.GUARD.share, "pure", { beam = true, over = true })

static func _guard_beats(time: float) -> int:
	return maxi(0, floori((time - Data.GUARD.wait) / Data.GUARD.beat + 1.001))

## Whether `u` is on its own terrace, where only those go after it who want to be struck down, and h cannot reach it from here.
func sheltered(h: Unit, u: Unit) -> bool:
	return GameMap.at_home(u.team, u.pos) and h.pos.distance_to(u.pos) - u.r > h.attack_range

## A god defends itself with blows you can see coming.
func _tick_thrones(dt: float) -> void:
	for s in thrones:
		if s.dead or not vulnerable(s):
			continue
		s.smite -= dt
		if s.smite > 0:
			continue
		var tg := closest(s, 850, "hero")
		if tg == null:
			tg = closest(s, 650, "troop")
		if tg:
			s.smite = 3.2
			uid += 1
			zones.append({ id = uid, look = "smite", pos = tg.pos, r = 165.0, t = 1.05, dur = 1.05, team = s.team })
