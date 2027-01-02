class_name Errands
## What a computer player leaves its lane for. `Bots.think` asks here before it turns to the lane's fight: about the great serpent, the golden urn, the ship of Isis and the signal fires, and the standing stones when they are the quicker way to the ship.

const FAR := 4200.0        ## nobody walks farther than this for it
const WELL := 0.5          ## nor with less than this share of their health
const HUNT := 4000.0       ## and from how far they come to fight the serpent
const CAMP := 640.0        ## how far from it they wait for each other
const STROLL := 1700.0     ## how far they walk to light a signal fire in their own half
const CHASE := 2600.0      ## and from how far they come after an enemy who has the golden urn, or to walk with a friend who does
const ALONE := 1300.0      ## and how far off every enemy they know of has to be

## Where h should walk to now instead of fighting in its lane, or the Unit to attack, or null. foe: the nearest enemy hero it knows of, fd: how far off they are.
static func of(g: Game, h: Unit, foe: Unit, fd: float) -> Variant:
	for z in g.zones:
		if z.look == "venom" and h.pos.distance_to(z.pos) < z.r + h.r and g.rng.randf() < 0.3 + Data.BOT[h.bot].dodge:   # out of what the serpent spat
			return z.pos + (h.pos - z.pos + (h.pos - Serpent.place()).normalized() * 40).normalized() * (z.r + h.r + 60)
	if foe and fd < 700:   # with someone this close there is a fight first
		return null
	var hunt: Variant = _serpent(g, h) if g.serpent_up else null
	if hunt != null or h.hp < h.max_hp * WELL:
		return hunt
	var urn: Variant = _urn(g, h)
	if urn != null:
		return urn
	for z in g.zones:
		if z.look == "ship" and z.won < 0:
			var berth: Variant = _ship(g, h, z)
			if berth != null:
				return berth
	return _beacon(g, h) if foe == null or fd > ALONE else null

## A signal fire that does not burn for their side yet. The nearest of them goes, and only when nothing else is near. Those in their own half are worth a longer walk, and only there do they undo the enemy's.
static func _beacon(g: Game, h: Unit) -> Variant:
	if g.t < 45 or Weather.dull(g) > 0.1 or not Data.BOT[h.bot].team:   # it would go out again in a moment
		return null
	var best: Variant = null
	var bd := INF
	for n in GameMap.beacons.size():
		var p := GameMap.beacons[n]
		var d := h.pos.distance_to(p)
		var home := p.distance_to(GameMap.HOME[h.team]) < p.distance_to(GameMap.HOME[1 - h.team])
		if d > (STROLL if home else STROLL / 2) or d > bd:
			continue
		var z := Beacons.at(g, n)
		if z and (z.team == h.team and z.t > 8 or z.team == 1 - h.team and not home):
			continue
		if g.heroes.any(func(o): return o != h and not o.dead and (o.team == h.team and o.pos.distance_to(p) < d and o.hp > o.max_hp * WELL or o.team != h.team and g.sees(h.team, o) and o.pos.distance_to(p) < 900)):
			continue
		best = p + (h.pos - p).normalized() * (Data.BEACON.r - 60)
		bd = d
	return best

## The serpent takes several of them together. They go when those nearest to it would win, wait for each other close by, and turn back when the enemy has the better of them there.
static func _serpent(g: Game, h: Unit) -> Variant:
	var at := Serpent.place()
	var far := h.pos.distance_to(at)
	if far > HUNT or not Data.BOT[h.bot].team:
		return null
	var s: Unit = null
	for u in g.units:
		if u.sub == "serpent" and not u.dead:
			s = u
	if s == null or s.rise > 0:
		return null
	var wits := g.bots.wits
	var begun := s.hp < s.max_hp and g.sees(h.team, s)
	var left := (s.hp if g.sees(h.team, s) else s.max_hp) * (1 + s.armor / 100)
	var us: Array[Unit] = g.heroes.filter(func(o): return o.team == h.team and not o.dead and not o.flee and o.recall <= 0 and o.hp > o.max_hp * (0.35 if begun else 0.7) and o.pos.distance_to(at) < (HUNT if o.bot else 1300.0))
	if not h in us or wits.odds(h.team, at, h) < 0.8:
		return null
	us.sort_custom(func(a, b): return a.pos.distance_squared_to(at) < b.pos.distance_squared_to(at))
	var life := 0.0
	var hurt := 0.0
	var here := 0
	for i in us.size():   # as few as it takes, from the nearest on
		life += wits.toughness(us[i])
		hurt += wits.bite(us[i], true)
		here += int(us[i].pos.distance_to(at) < CAMP + 260)
		if i + 1 >= mini(2, g.heroes.size() / 2) and life > 1.5 * s.dmg * 0.9 * left / hurt and left / hurt < 45:
			if us.find(h) > i:
				return null
			if begun or here > i:
				return s
			return at + (GameMap.HOME[h.team] - at).normalized().rotated((h.id % 5 - 2) * 0.3) * CAMP
	return null

## The golden urn: the nearest of them fetches it, one walks with whoever carries it, and two go after an enemy who does, as long as they know where that is.
static func _urn(g: Game, h: Unit) -> Variant:
	var U := Data.URN
	var z := Urn.the(g)
	if z.is_empty() or z.done:
		return null
	var to: Vector2 = GameMap.altars[z.to]
	var at: Vector2 = z.pos
	var most := 1
	if z.host == null:
		var walk := h.pos.distance_to(at) / maxf(g.speed(h), 1)
		var run := at.distance_to(to) / maxf(g.speed(h) * (1 + U.quick), 1)
		if h.pos.distance_to(at) > FAR or walk < z.falls - 4 or z.left < walk + run + 8 or z.shy == h.id and z.shy_t > 0:   # no use being early, or late
			return null
		most += g.heroes.filter(func(o): return o.team != h.team and not o.dead and g.sees(h.team, o) and o.pos.distance_to(at) < 900).size()
		if most > 3:
			return null
	elif not Data.BOT[h.bot].team:
		return null
	elif z.host.team != h.team:
		most = 2
		if g.sees(h.team, z.host):
			at = z.host.pos
		elif g.urn_song and g.urn_song.team == h.team and g.t - g.urn_song.t < U.sings:
			at = g.urn_song.pos.lerp(to, 0.3)
		else:
			return null
	if z.host and h.pos.distance_to(at) > CHASE:
		return null
	var nearer := 0
	for o in g.heroes:
		if o != h and o != z.host and o.team == h.team and not o.dead and not o.flee and o.recall <= 0 and o.hp > o.max_hp * WELL and o.pos.distance_to(at) < h.pos.distance_to(at):
			nearer += 1
	if nearer >= most:
		return null
	if z.host == null:
		return at + (h.pos - at).normalized() * (U.solid + h.r + 14)
	if z.host.team == h.team:
		return at + (to - at).limit_length(160) + Vector2.from_angle(h.id * 2.4) * 60
	if g.bots.wits.odds(h.team, at, h) < 0.9:
		return null
	return z.host if g.sees(h.team, z.host) else at

static func _ship(g: Game, h: Unit, z: Dictionary) -> Variant:
	var far := h.pos.distance_to(z.pos)
	var walk := far / maxf(g.speed(h), 1)
	var door := _door(g, h, z.pos)
	if door:
		far = door.far
		walk = far / maxf(g.speed(h), 1) + Data.RING.takes
	if far > FAR or walk < z.sail - 5 or walk + Data.SHIP.take + 1 > z.t - Data.SHIP.leaves:   # no use being early, or late
		return null
	var theirs := 0
	var nearer := 0
	for o in g.heroes:
		if o == h or o.dead:
			continue
		var d := o.pos.distance_to(z.pos)
		if o.team != h.team:
			theirs += int(d < 900 and g.sees(h.team, o))
		elif d < far and o.hp > o.max_hp * WELL:
			nearer += 1
	if nearer > theirs or theirs > nearer + 1:   # enough of us are on their way, or too many of them are there
		return null
	if door:
		return h.pos if h.pos.distance_to(door.at) < Data.RING.r - 40 else door.at
	return z.pos + (GameMap.HOME[h.team] - z.pos).normalized().rotated((h.id % 5 - 2) * 0.35) * (Data.SHIP.wide + 75)

## The ring of stones that makes the way to `to` shorter, and how much there is to walk then. Nothing when going on foot is as quick, or the ring would not carry h.
static func _door(g: Game, h: Unit, to: Vector2) -> Dictionary:
	if not Hours.is_night(g.t) or h.crossed > 0:
		return {}
	var s := maxf(g.speed(h), 1)
	for i in 2:
		var there := h.pos.distance_to(GameMap.rings[i])
		var far := maxf(0, there - Data.RING.r) + GameMap.rings[1 - i].distance_to(to)
		if (far + 900) / s + Data.RING.takes < h.pos.distance_to(to) / s and Hours.left(g.t) > there / s + Data.RING.takes + 2:
			return { at = GameMap.rings[i], far = far }
	return {}
