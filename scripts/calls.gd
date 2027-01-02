class_name Calls
## A player calls for help with one key: to an enemy, to a tower that has to fall or to hold, to the serpent, to the golden urn, or simply to a spot.
## Computer players of that side who are near and fit enough come. The rules and what they then do are here; `Main` and `Minimap` draw the call.

const EVERY := 3.0       ## seconds between two calls of the same hero
const LASTS := 18.0      ## how long they listen to one
const FAR := 4500.0      ## nobody comes from farther away
const MANY := 3          ## and no more than so many, so that the other lanes are not left alone
const WELL := 0.45       ## nor anyone with less than this share of their health
const SAYS := { foe = "Attack!", take = "Take this!", save = "Hold this!", serpent = "The serpent!", urn = "The urn!", here = "Here!" }

## What a call to that place is about: the enemy hero, the serpent, the golden urn or the building there, or just the place.
static func about(g: Game, h: Unit, at: Vector2) -> Dictionary:
	var best := { what = "here", on = null, pos = at }
	var bd := 1e9
	for u in g.units:
		if u.dead or u.doomed or not g.sees(h.team, u):
			continue
		var what := ""
		var near := 600.0
		if u.kind == "hero" and u.team != h.team:
			what = "foe"
			near = 350.0
		elif u.sub == "serpent":
			what = "serpent"
		elif u.kind == "struct" and u.sub in Data.STRUCT:
			if u.team == h.team:
				what = "save"
			elif g.vulnerable(u):
				what = "take"
			else:
				continue
		else:
			continue
		var d := u.pos.distance_to(at) + (0.0 if what == "foe" else 350.0)   # a hero beside a tower is the one who is meant
		if d - (0.0 if what == "foe" else 350.0) < near and d < bd:
			bd = d
			best = { what = what, on = u, pos = u.pos }
	var z := Urn.the(g)
	if best.what != "foe" and z and Urn.loose(z) and z.pos.distance_to(at) < 600:
		return { what = "urn", on = null, pos = z.pos }
	return best

static func make(g: Game, h: Unit, at: Vector2) -> bool:
	if g.t - g.called_at.get(h.id, -99.0) < EVERY or g.winner >= 0:
		return false
	g.called_at[h.id] = g.t
	var c := about(g, h, at)
	var able: Array[Unit] = g.heroes.filter(func(o): return o != h and o.team == h.team and o.bot != "" and not o.dead and not o.flee and o.recall <= 0 and o.hp > o.max_hp * WELL and o.pos.distance_to(c.pos) < FAR)
	able.sort_custom(func(a, b): return a.pos.distance_squared_to(c.pos) < b.pos.distance_squared_to(c.pos))
	c.who = able.slice(0, MANY).map(func(o): return o.id)
	c.t = g.t
	g.calls[h.team] = c
	g.emit("call", { what = c.what, pos = c.pos, team = h.team, by = h.id, who = c.who, r = c.on.r if c.on else 0.0 })
	return true

## The call h is answering, or {}.
static func heard(g: Game, h: Unit) -> Dictionary:
	var c: Dictionary = g.calls[h.team]
	if c.is_empty() or g.t - c.t > LASTS or not h.id in c.who or c.on and (c.on.dead or c.on.doomed):
		return {}
	if c.what == "urn" and (Urn.the(g).is_empty() or not Urn.loose(Urn.the(g))):
		return {}
	return c

## Where h goes for it, or the Unit to attack, or null once it is there and can see for itself what to do.
static func answer(g: Game, h: Unit, c: Dictionary, fd: float) -> Variant:
	if c.on and c.what == "foe" and g.sees(h.team, c.on):
		c.pos = c.on.pos
	var far := h.pos.distance_to(c.pos)
	match c.what:
		"foe":
			return c.pos if far > 750 and fd > 600 else null
		"serpent":
			if far > 900:
				return c.pos if fd > 600 else null
			if fd > 600 and g.heroes.filter(func(o): return o.team == h.team and not o.dead and o.pos.distance_to(c.pos) < 1100).size() > 1:
				return c.on
			return null
		"urn":
			return c.pos + Vector2.from_angle(h.id * 2.4) * (Data.URN.solid + h.r + 14) if fd > 500 else null
		"take", "save":
			var post: Vector2 = c.pos + (GameMap.HOME[h.team] - c.pos).normalized() * (950.0 if c.what == "take" else 250.0)
			return post if h.pos.distance_to(post) > 600 and fd > 600 else null
	return c.pos + Vector2.from_angle(h.id * 2.4) * 130 if fd > 900 else null
