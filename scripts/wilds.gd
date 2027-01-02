class_name Wilds
## What the map does by itself during a match: the ship of Isis on the river, the standing stones that carry heroes at night, and brush that burns and grows back. Only the host's computer runs this.
## All there is to know about it is in its zone, so that every player's computer draws the same. Numbers are in `SHIP`, `GIFTS`, `RING` and `WILDFIRE` in scripts/data.gd.

const S := Data.SHIP
const F := Data.WILDFIRE
const LOOKS := ["ship", "crossing", "bolt", "wildfire"]   ## zones that are looked after here

static func step(g: Game, dt: float) -> void:
	g.next_ship -= dt
	if g.next_ship <= 0:
		g.next_ship = INF
		launch(g)
	if Hours.is_night(g.t):
		_gather(g)
	g.next_bolt -= dt
	if g.next_bolt <= 0:
		g.next_bolt = F.every + g.rng.randf() * F.more
		storm(g)
	if g.tick % 6 == 0:
		for h in g.heroes:   # whoever is on fire sets it alight
			if h.fire and h.brush >= 0 and not h.dead:
				kindle(g, h.brush, h.pos)

static func tick(g: Game, z: Dictionary, dt: float) -> void:
	match z.look:
		"ship": _ship(g, z, dt)
		"crossing": _crossing(g, z)
		"bolt": _bolt(g, z)
		"wildfire": _wildfire(g, z)

# ---------------------------------------------------------------- the ship of Isis

## Sends one out. It comes down the river from the north-west and up it from the south-east by turns, and the first one comes from either.
static func launch(g: Game, gift := "") -> Dictionary:
	if g.ships == 0:
		g.ships = g.rng.randi() % 2
	g.ships += 1
	var from := -1 if g.ships % 2 else 1
	var spot := 0.0
	for i in 20:
		spot = from * g.rng.randf_range(S.near, S.far)
		if GameMap.brush_near(Scenery.river_at(spot), 130) < 0:   # not in among the plants that grow in the river
			break
	g.uid += 1
	var sail: float = (S.out - absf(spot)) / S.pace + S.slows / 2
	var z := {
		id = g.uid, look = "ship", pos = Scenery.river_at(spot), r = S.r, t = sail + S.waits, dur = sail + S.waits, team = -1,
		gift = gift if gift else String(Data.GIFTS.keys()[g.rng.randi() % Data.GIFTS.size()]),
		from = from, spot = spot,   # which end of the river it comes from, and where it lands
		sail = sail,                # seconds until it does
		side = -1, held = 0.0,      # who is claiming it, and for how long
		won = -1,                   # who it gave its gift to
	}
	g.zones.append(z)
	g.emit("ship", { pos = z.pos, what = "comes", gift = z.gift, team = -1 })
	return z

## How far along the river it is `left` seconds before it lands. It slows down at the end.
static func _along(z: Dictionary, left: float) -> float:
	return z.spot + z.from * S.pace * (left - S.slows / 2 if left > S.slows else left * left / S.slows / 2)

static func ship_at(z: Dictionary, left: float) -> Vector2:
	return Scenery.river_at(_along(z, left))

## Which way its bow points.
static func ship_way(z: Dictionary, left: float) -> float:
	var a := _along(z, left)
	return (Scenery.river_at(a - z.from * 90) - Scenery.river_at(a + z.from * 90)).angle()

static func _ship(g: Game, z: Dictionary, dt: float) -> void:
	if z.won >= 0 or z.t <= S.leaves:
		if z.t <= 0:
			g.next_ship = S.every
		return
	var at := ship_at(z, maxf(z.sail, 0))
	var along := Vector2.from_angle(ship_way(z, maxf(z.sail, 0))) * S.long
	for u in g.near(at, S.long + 90):   # nobody stands in the hull
		if u.kind != "struct" and not u.dash:
			g._push(u, Geometry2D.get_closest_point_to_segment(u.pos, at - along, at + along), S.wide + u.r)
	if z.sail > 0:
		z.sail = maxf(0, z.sail - dt)
		if z.sail == 0:
			g.emit("ship", { pos = z.pos, what = "lands", gift = z.gift, team = -1 })
		return
	var by := [0, 0]
	for h in g.heroes:
		if not h.dead and not h.doomed and h.pos.distance_to(z.pos) < z.r:
			by[h.team] += 1
	if by[0] + by[1] == 0:
		z.held = maxf(0, z.held - dt)
		return
	z.t += dt   # it waits for as long as somebody is there
	if by[0] and by[1]:
		return
	var side := 0 if by[0] else 1
	if z.side != side:   # first what the other side has done comes undone
		z.held = maxf(0, z.held - dt)
		if z.held == 0:
			z.side = side
		return
	z.held += dt
	if z.held >= S.take:
		z.won = side
		z.t = S.leaves
		give(g, side, z.gift)
		g.emit("ship", { pos = z.pos, what = "taken", gift = z.gift, team = side })

## The goddess thanks a whole side, wherever they are.
static func give(g: Game, team: int, gift: String) -> void:
	var d: Dictionary = Data.GIFTS[gift]
	for h in g.heroes:
		if h.team != team:
			if gift == "sight":
				h.revealed = maxf(h.revealed, d.time)
			continue
		if h.dead:
			continue
		h.boon = gift
		h.boon_t = d.time
		if gift == "wealth":
			var n := riches(g.t)
			g.pay(h, n)
			g.emit("coin", { pos = h.pos, n = n, id = h.id, own = true })

static func riches(t: float) -> int:
	return roundi((Data.GIFTS.wealth.n + Data.GIFTS.wealth.more * t / 60) / 10) * 10

## What a gift adds while it lasts, and 0 for anyone without it.
static func boon(u: Unit, gift: String) -> float:
	return Data.GIFTS[gift].n if u.boon_t > 0 and u.boon == gift else 0.0

static func tick_boon(g: Game, h: Unit, dt: float) -> void:
	h.boon_t -= dt
	if h.boon == "health":
		var k: float = Data.GIFTS.health.n / Data.GIFTS.health.time * dt
		g.heal(h, h.max_hp * k)
		h.mana = minf(h.max_mana, h.mana + h.max_mana * k)

# ---------------------------------------------------------------- the rings of standing stones

## Whether the stones would carry this hero now if they went on standing there. Nobody goes while the Golem holds them, and he not with his hand full.
static func _waits(g: Game, h: Unit) -> bool:
	return Hours.is_night(g.t) and g.can_act(h) and not h.held and not h.grip and h.order == "" and h.cast.is_empty() and h.vel.length() < 12 and GameMap.ring_at(h.pos, Data.RING.r) >= 0

## By night a hero who stands still in one ring for a moment is carried to the other. Whoever is on the way is a zone of their own, so both rings can show it to everyone.
static func _gather(g: Game) -> void:
	for h in g.heroes:
		if h.crossed <= 0 and _waits(g, h) and not crossing(g, h):
			g.uid += 1
			g.zones.append({ id = g.uid, look = "crossing", pos = h.pos, to = GameMap.mir(h.pos), r = Data.RING.r, t = Data.RING.takes, dur = Data.RING.takes, team = h.team, who = h.id, calm = h.combat })

## Their crossing, or nothing.
static func crossing(g: Game, h: Unit) -> Dictionary:
	for z in g.zones:
		if z.look == "crossing" and z.who == h.id:
			return z
	return {}

static func _crossing(g: Game, z: Dictionary) -> void:
	for h in g.heroes:
		if h.id != z.who:
			continue
		if not _waits(g, h) or h.combat > z.calm:   # they moved, or were hit
			z.t = 0
		elif z.t <= 0:
			h.crossed = Data.RING.rests
			g.emit("cross", { pos = h.pos, team = h.team, id = h.id })
			g._teleport(h, GameMap.mir(h.pos))
			g.emit("cross", { pos = h.pos, team = h.team, id = h.id })
			g.emit("spawn", { pos = h.pos, id = h.id })
		z.calm = h.combat

# ---------------------------------------------------------------- lightning, and brush on fire

## Lightning gathers over a strip of brush and, to be fair, over the one at the mirrored spot. It leaves the rings round the shops alone.
static func storm(g: Game) -> void:
	var can := []
	for n in GameMap.brush.size():
		if not GameMap.brush[n].has("r") and not burning(g, n):
			can.append(n)
	if can.is_empty():
		return
	var n: int = can[g.rng.randi() % can.size()]
	var b: Dictionary = GameMap.brush[n]
	var p: Vector2 = b.a.lerp(b.b, g.rng.randf())
	var twin := GameMap.brush_at(GameMap.mir(GameMap.brush_middle(n)))
	for i in 1 if twin == n else 2:
		g.uid += 1
		g.zones.append({ id = g.uid, look = "bolt", strip = twin if i else n, pos = GameMap.mir(p) if i else p, r = F.r, t = F.warns, dur = F.warns, team = -1 })

static func _bolt(g: Game, z: Dictionary) -> void:
	if z.t > 0:
		return
	g.emit("bolt", { pos = z.pos, r = z.r })
	for u in g.near(z.pos, z.r):
		if u.kind != "struct" and not u.dead:
			g.damage(null, u, F.hits, "magic")
	kindle(g, z.strip, z.pos)

static func burning(g: Game, n: int) -> bool:
	return g.zones.any(func(z): return z.look == "wildfire" and z.strip == n)

## Whatever brush a fire at `p` touches catches fire.
static func catch_fire(g: Game, p: Vector2, r: float) -> void:
	var n := GameMap.brush_near(p, r)
	if n >= 0:
		kindle(g, n, p)

static func kindle(g: Game, n: int, from: Vector2) -> void:
	if burning(g, n):
		return
	g.uid += 1
	var time: float = F.burns + F.bare + F.grows
	g.zones.append({ id = g.uid, look = "wildfire", strip = n, pos = GameMap.brush_middle(n), r = 260.0, from = from, t = time, dur = time, team = -1 })
	g.emit("kindled", { pos = from })

static func _wildfire(g: Game, z: Dictionary) -> void:
	if g.ash.is_empty():
		g.ash.resize(GameMap.brush.size())
	var age: float = z.dur - z.t
	g.ash[z.strip] = int(age > F.gone and z.t > 1)
	if g.tick % 15 == 0:
		for u in g.near(z.pos, 420):
			if u.kind == "struct" or u.dead or GameMap.brush_at(u.pos) != z.strip:
				continue
			var since: float = age - u.pos.distance_to(z.from) / F.pace
			if since > 0 and since < F.burns:
				g.damage(null, u, F.hurts / 2, "magic", { dot = true })
