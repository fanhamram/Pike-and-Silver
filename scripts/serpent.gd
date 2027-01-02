class_name Serpent
## Jormungandr, the great serpent: it comes up in the middle of the river, the same way from both sides, and whoever kills it makes their side's troops stronger for a while. Only the host's computer runs this.
## It is a unit like the creatures of the camps, but it never leaves its place. It lets everybody be until somebody hurts it. Its venom and its wave are zones, so that every player's computer draws the same. Numbers are in `SERPENT` in scripts/data.gd.

const D := Data.SERPENT
const LOOKS := ["stir", "venom", "surge"]   ## zones that are looked after here

static func place() -> Vector2:
	return Scenery.river_at(0)

static func step(g: Game, dt: float) -> void:
	for i in 2:
		g.brood[i] = maxf(0, g.brood[i] - dt)
	g.next_serpent -= dt
	if g.next_serpent <= 0:
		g.next_serpent = INF
		stir(g)

## It is on its way up: everybody hears of it, and has this long to get there.
static func stir(g: Game) -> void:
	g.uid += 1
	g.zones.append({ id = g.uid, look = "stir", pos = place(), r = D.r + 60, t = D.warns, dur = D.warns, team = -1 })
	g.emit("serpent", { what = "stirs", pos = place(), id = -1, team = -1 })

static func surface(g: Game) -> Unit:
	var m := g.t / 60
	var u := Unit.new()
	u.kind = "neutral"
	u.sub = "serpent"
	u.name = D.name
	u.team = 2
	u.pos = place()
	u.home = u.pos
	u.max_hp = (D.hp + D.hp_each * g.heroes.filter(func(h): return h.team == 0).size()) * (1 + D.grows * m)
	u.hp = u.max_hp
	u.dmg = D.bite + D.bite_more * m
	u.attack_range = D.reach
	u.rate = 1 / D.rests
	u.r = D.r
	u.armor = D.armor
	u.mres = D.mres
	u.rise = D.rises
	u.immune = D.rises
	g.add(u)
	u.face = PI / 2
	g.serpent_up = true
	g.coil = { act = "", t = 0.0, at = u.pos, spit = D.spit.every / 2, waves = 0, calm = D.calms, awake = false, by = -1 }
	g.emit("serpent", { what = "comes", pos = u.pos, id = u.id, team = -1 })
	return u

static func tick_zone(g: Game, z: Dictionary) -> void:
	match z.look:
		"stir":
			if z.t <= 0:
				surface(g)
		"venom": _venom(g, z)
		"surge": _surge(g, z)

static func tick(g: Game, u: Unit, dt: float) -> void:
	u.pos = u.home   # nothing moves it, holds it or stuns it
	u.stun = minf(u.stun, 0)
	u.root = minf(u.root, 0)
	u.shove = {}
	u.drag = {}
	u.carried = null
	for o in g.near(u.pos, u.r):
		if o != u and o.kind != "struct" and not o.dash and not o.held and not o.shove.has("lands"):
			g._push(o, u.pos, u.r + o.r * 0.7)
	if u.rise > 0:
		u.rise -= dt
		return
	var c := g.coil
	if u.hurt > 0:
		if not c.awake:
			c.awake = true
			g.emit("serpent", { what = "wakes", pos = u.pos, id = u.id, team = c.by })
		c.calm = 0.0
	c.calm += dt
	var foes := prey(g, u)
	if not c.awake or c.calm > D.calms and c.act == "":
		c.awake = false
		u.target = null
		g.heal(u, u.max_hp * D.mends * dt)
		if u.hp >= u.max_hp:
			c.waves = 0
		if foes:   # it only keeps an eye on them
			_look(u, foes[0].pos, dt * 0.4)
		return
	if u.target == null or not u.target in foes:
		u.target = foes[0] if foes else null
	if c.act:
		_act(g, u, c, dt)
		return
	if u.target == null:
		return
	c.spit -= dt
	if c.waves < D.wave.at.size() and u.hp < u.max_hp * D.wave.at[c.waves]:
		c.waves += 1
		_begin(g, u, "wave")
		_zone(g, "surge", u.pos, D.wave.r, D.wave.lands + D.wave.fades, D.wave.lands)
	elif c.spit <= 0:
		c.spit = D.spit.every
		c.at = (foes[g.rng.randi() % foes.size()] as Unit).pos
		_begin(g, u, "spit")
		_zone(g, "venom", c.at, D.spit.r, D.spit.lands + D.spit.stays, D.spit.lands)
	elif u.pos.distance_to(u.target.pos) - u.target.r <= u.attack_range:
		_look(u, u.target.pos, dt)
		if u.atk_cd <= 0 and absf(angle_difference(u.face, (u.target.pos - u.pos).angle())) < 0.35:
			c.at = u.target.pos
			_begin(g, u, "attack")
	else:
		_look(u, u.target.pos, dt)

## Every hero it could go for, the nearest first.
static func prey(g: Game, u: Unit) -> Array[Unit]:
	var out: Array[Unit] = g.heroes.filter(func(h): return not h.dead and not h.doomed and not h.whirl and _finds(u, h))
	out.sort_custom(func(a, b): return a.pos.distance_squared_to(u.pos) < b.pos.distance_squared_to(u.pos))
	return out

## Brush hides them from it as from anyone else.
static func _finds(u: Unit, h: Unit) -> bool:
	var d := h.pos.distance_to(u.pos)
	return d < D.far and h.hid < 1 and (h.brush < 0 or h.stirred > 0 or d < u.attack_range)

static func _look(u: Unit, p: Vector2, dt: float) -> void:
	u.face = rotate_toward(u.face, (p - u.pos).angle(), D.turns * dt)

static func _begin(g: Game, u: Unit, act: String) -> void:
	g.coil.act = act
	g.coil.t = 0.0
	g.emit("serpent", { what = act, pos = u.pos, id = u.id, team = -1 })

static func _act(g: Game, u: Unit, c: Dictionary, dt: float) -> void:
	var was: float = c.t
	c.t += dt
	if c.act != "wave" and c.t < D.bites:
		_look(u, c.at, dt * 2)
	if c.act == "attack" and was < D.bites and c.t >= D.bites:   # it bites where they stood when it drew back, so whoever keeps moving gets away
		for o in g.near(c.at, D.jaws):
			if o != u and o.kind != "struct":
				g.damage(u, o, u.dmg, "phys")
	if c.t >= D.takes[c.act]:
		c.act = ""
		u.atk_cd = D.rests

static func _zone(g: Game, look: String, p: Vector2, r: float, time: float, lands: float) -> void:
	g.uid += 1
	g.zones.append({ id = g.uid, look = look, pos = p, r = r, t = time, dur = time, lands = lands, done = false, team = -1 })

static func _serpent(g: Game) -> Unit:
	for u in g.units:
		if u.sub == "serpent" and not u.dead:
			return u
	return null

static func _caught(g: Game, z: Dictionary) -> Array[Unit]:
	return g.near(z.pos, z.r).filter(func(o): return o.kind != "struct" and o.sub != "serpent" and not o.whirl)

## It marks the ground while it is in the air, and then lies there.
static func _venom(g: Game, z: Dictionary) -> void:
	var age: float = z.dur - z.t
	if age < z.lands:
		return
	var m := g.t / 60
	var u := _serpent(g)
	if not z.done:
		z.done = true
		g.emit("serpent", { what = "splash", pos = z.pos, id = -1, team = -1 })
		for o in _caught(g, z):
			g.damage(u, o, D.spit.hits + D.spit.hits_more * m, "magic", { over = true })
	elif g.tick % 15 == 0:
		for o in _caught(g, z):
			g.slow(o, D.spit.slows, 0.7)
			g.damage(u, o, (D.spit.burns + D.spit.burns_more * m) / 2, "magic", { dot = true })

## It comes down flat on the river, and the water throws everyone back.
static func _surge(g: Game, z: Dictionary) -> void:
	if z.done or z.dur - z.t < z.lands:
		return
	z.done = true
	var u := _serpent(g)
	if u == null:
		z.t = 0   # killed in the middle of it
		return
	g.emit("serpent", { what = "crash", pos = z.pos, id = u.id, team = -1 })
	for o in _caught(g, z):
		g.damage(u, o, D.wave.hits + D.wave.hits_more * g.t / 60, "magic", { over = true })
		if not o.dead:
			g.shove(u, o, z.pos, D.wave.throws * (1.15 - 0.5 * o.pos.distance_to(z.pos) / z.r), 0.45, true)
			g.slow(o, D.wave.slows, 1.5)

## It is dead. The side that did it gets offerings at once, and for a while its circles summon stronger troops.
static func fell(g: Game, src: Unit) -> void:
	var team: int = src.team if src and src.team < 2 else g.coil.by
	g.coil = {}
	g.serpent_up = false
	g.next_serpent = D.every - D.warns
	if team < 0:
		return
	g.brood[team] = D.time
	var n := roundi((D.pay + D.pay_more * g.t / 60) / 10) * 10
	for h in g.heroes:
		if h.team == team:
			g.pay(h, n)
			g.emit("coin", { pos = h.pos, n = n, id = h.id, own = true })
	g.emit("serpent", { what = "falls", pos = place(), id = -1, team = team, by = src.id if src and src.kind == "hero" else -1 })

## A trooper summoned while its side has the serpent's strength.
static func bless(g: Game, u: Unit) -> void:
	if g.brood[u.team] <= 0:
		return
	u.scaled = true
	u.max_hp *= 1 + D.strong
	u.hp = u.max_hp
	u.dmg *= 1 + D.strong
