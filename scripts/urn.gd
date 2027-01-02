class_name Urn
## The golden urn. It comes down on one of two altars beside the river, and whoever brings it to the other gets offerings for their side and blessings for themselves.
## Only the host's computer runs this. All there is to know about the urn is in its zone, so that every player's computer draws the same. While somebody carries it, the zone goes along with them, and the other side is not told where that is unless it sees them.
## Numbers are in `URN` in scripts/data.gd, and where the altars stand is in scripts/map.gd.

const U := Data.URN

## The urn that is on the map now, or nothing.
static func the(g: Game) -> Dictionary:
	for z in g.zones:
		if z.look == "urn":
			return z
	return {}

## Whether anybody could walk up and take it, or will be able to in a moment.
static func loose(z: Dictionary) -> bool:
	return z.host == null and not z.done

static func step(g: Game, dt: float) -> void:
	g.next_urn -= dt
	if g.next_urn <= 0 and the(g).is_empty():
		g.next_urn = U.every
		send(g)
	for p in GameMap.altars:
		for u in g.near(p, U.solid + 90):
			if u.kind != "struct" and not u.dash and not u.held and not u.shove.has("lands"):
				g._push(u, p, U.solid + u.r * 0.6)

## It comes down on one altar and on the other by turns, and the first one on either.
static func send(g: Game) -> Dictionary:
	if g.urns == 0:
		g.urns = g.rng.randi() % 2
	g.urns += 1
	g.uid += 1
	var at := g.urns % 2
	var z := {
		id = g.uid, look = "urn", team = -1, pos = GameMap.altars[at], r = U.r, t = 1.0, dur = 1.0,
		from = at, to = 1 - at,     # the altar it comes down on, and the one it has to be brought to
		falls = U.falls,            # seconds until it is down
		waits = U.waits,            # and until it is gone when nobody takes it
		left = U.fresh + U.fades,   # the same once somebody has
		n = worth(g),               # what it pays a side that is not behind
		host = null,                # who carries it
		side = -1, held = 0.0,      # who is taking it, and for how long
		rests = 0.0,                # nobody can take it yet
		shy = -1, shy_t = 0.0,      # who has just put it down, and how long they leave it alone
		sings = U.sings,
		gives = 0.0,                # how much of it has been poured out at the other altar
		done = false,
	}
	g.zones.append(z)
	_say(g, z, "comes")
	return z

static func _say(g: Game, z: Dictionary, what: String, more := {}) -> void:
	var e := { what = what, pos = z.pos, team = -1, who = -1, n = 0 }
	e.merge(more, true)
	g.emit("urn", e)

static func worth(g: Game) -> int:
	return roundi((U.pay + U.more * g.t / 60) * g.heroes.size() / 2.0 / 10) * 10

## How much of its worth is left, from 1 to 0.
static func keeps(z: Dictionary) -> float:
	return clampf(z.left / U.fades, 0, 1)

## What a side that has earned less than the other gets on top, as a share.
static func lift(g: Game, team: int) -> float:
	var sum := [0.0, 0.0]
	for h in g.heroes:
		sum[h.team] += h.earned
	return clampf((1 - sum[team] / maxf(sum[1 - team], 1)) * U.behind, 0, U.behind_most)

## What it would pay that side now.
static func pays(g: Game, z: Dictionary, team: int) -> int:
	return roundi(z.n * keeps(z) * (1 + lift(g, team)) / 10) * 10

static func tick(g: Game, z: Dictionary, dt: float) -> void:
	if z.done:
		return   # it is on its way out
	z.t = 1.0
	if z.falls > 0:
		z.falls = maxf(0, z.falls - dt)
		if z.falls == 0:
			_say(g, z, "lands")
		return
	var taken: bool = z.left < U.fresh + U.fades
	if taken:
		z.left = maxf(0, z.left - dt)
	elif z.host == null and z.held == 0:
		z.waits = maxf(0, z.waits - dt)
	if z.left <= 0 or z.waits <= 0:
		_end(z)
		_say(g, z, "gone")
		return
	if z.host:
		_carried(g, z, dt)
	else:
		_lies(g, z, dt)

static func _end(z: Dictionary) -> void:
	if z.host:
		z.host.urn = false
	z.host = null
	z.done = true
	z.t = 1.6

## Somebody takes it by standing next to it, as long as nobody from the other side does too.
static func _lies(g: Game, z: Dictionary, dt: float) -> void:
	z.rests = maxf(0, z.rests - dt)
	z.shy_t = maxf(0, z.shy_t - dt)
	if z.rests > 0:
		return
	var by: Array = [[], []]
	for h in g.heroes:
		if _can(h) and not (z.shy == h.id and z.shy_t > 0) and h.pos.distance_to(z.pos) < z.r:
			by[h.team].append(h)
	if by[0] and by[1]:
		return
	var side := 0 if by[0] else 1 if by[1] else -1
	if side != z.side:
		z.held = maxf(0, z.held - dt * 2)
		if z.held == 0:
			z.side = side
		return
	if side < 0:
		return
	z.held += dt
	if z.held < U.take:
		return
	var who: Unit = by[side][0]
	for h: Unit in by[side]:   # a person before the computer, and then whoever is nearest
		if [h.bot != "", h.pos.distance_to(z.pos)] < [who.bot != "", who.pos.distance_to(z.pos)]:
			who = h
	give(g, z, who)

static func _can(h: Unit) -> bool:
	return not h.dead and not h.doomed and not h.held and h.carried == null and not h.whirl and h.stun <= 0 and h.lost <= 0 and h.recall <= 0

static func give(g: Game, z: Dictionary, h: Unit) -> void:
	z.host = h
	z.pos = h.pos
	z.held = 0.0
	z.side = -1
	z.gives = 0.0
	z.sings = U.sings
	if z.left == U.fresh + U.fades:   # from here on it loses time
		z.left -= Game.STEP
	h.urn = true
	h.recall = 0
	_say(g, z, "taken", { team = h.team, who = h.id })

static func _carried(g: Game, z: Dictionary, dt: float) -> void:
	var h: Unit = z.host
	z.pos = h.pos
	if h.dead or h.doomed or h.stun > 0 or h.lost > 0 or h.held or h.carried or h.shove or h.drag:
		drop(g, h)
		return
	z.sings -= dt
	if z.sings <= 0:
		z.sings = U.sings
		if g.heroes.any(func(o): return o.team != h.team and not o.dead and o.pos.distance_to(h.pos) < U.heard):
			g.urn_song = { pos = h.pos, t = g.t, team = 1 - h.team }
			_say(g, z, "sings", { team = h.team })
	if h.pos.distance_to(GameMap.altars[z.to]) >= U.r:
		z.gives = maxf(0, z.gives - dt)
		return
	z.gives += dt
	if z.gives >= U.gives:
		_home(g, z, h)

## It falls where its carrier is: knocked out of their hands, or put down because they wanted to.
static func drop(g: Game, h: Unit, by: Unit = null, meant := false) -> void:
	var z := the(g)
	if z.is_empty() or z.host != h:
		return
	h.urn = false
	z.host = null
	z.pos = g.free_near(h.pos, h.team)
	z.rests = U.rests
	z.gives = 0.0
	z.shy = h.id if meant else -1
	z.shy_t = U.shy if meant else 0.0
	_say(g, z, "put" if meant else "falls", { team = h.team, who = h.id })
	if by and by.team != h.team:
		g.fought(by, h)

## An enemy hero's own attack from close by knocks it loose.
static func struck(g: Game, h: Unit, by: Unit) -> void:
	if by.pos.distance_to(h.pos) - h.r < U.arm:
		drop(g, h, by)

static func _home(g: Game, z: Dictionary, h: Unit) -> void:
	var n := pays(g, z, h.team)
	var mates := g.heroes.filter(func(o): return o.team == h.team and o != h)
	var own := n if mates.is_empty() else roundi(n * U.courier)
	z.pos = GameMap.altars[z.to]
	_end(z)
	for o in mates + [h]:
		var part := own if o == h else roundi(float(n - own) / mates.size())
		g.pay(o, part)
		g.emit("coin", { pos = z.pos if o == h else o.pos, n = part, id = o.id, own = true })
	var got := {}
	for i in U.draws:
		var k: String = U.blessings.keys()[g.rng.randi() % U.blessings.size()]
		h.blest[k] += 1
		got[k] = got.get(k, 0) + 1
	g.recalc(h)
	_say(g, z, "home", { team = h.team, who = h.id, n = n, got = got })

## What one blessing or more of a kind say they give.
static func says(k: String, times: int) -> String:
	var b: Array = U.blessings[k]
	var d: Dictionary = Data.STATS[b[0]]
	return d.text % roundi(b[1] * times * (100 if d.has("pct") else 1))
