class_name Beacons
## Signal fires: four old watchtowers in the jungle, two in each half of the map. Heroes light one by standing under it, and as long as it burns their side sees everything around it.
## The other side can take it over, and rain puts it out. Only the host's computer runs this. A tower that burns or is being lit has a zone, which is all there is to know about it, and a cold one has none. Numbers are in `BEACON` in scripts/data.gd, and where the towers stand is in scripts/map.gd.

const B := Data.BEACON

## The zone of that tower, or nothing while it is cold.
static func at(g: Game, n: int) -> Dictionary:
	for z in g.zones:
		if z.look == "beacon" and z.n == n:
			return z
	return {}

static func too_wet(g: Game) -> bool:
	return Weather.wet(g) > B.wet

static func step(g: Game, dt: float) -> void:
	var wet := too_wet(g)
	g.fires.clear()
	for n in GameMap.beacons.size():
		var p := GameMap.beacons[n]
		var z := at(g, n)
		if wet:
			if z:
				z.t = 0
			continue
		var by := [0, 0]
		for h in g.heroes:
			if not h.dead and not h.doomed and h.pos.distance_to(p) < B.r:
				by[h.team] += 1
		var side := 0 if by[0] and not by[1] else 1 if by[1] and not by[0] else -1
		if not z:
			if side < 0:
				continue
			g.uid += 1
			z = {
				id = g.uid, look = "beacon", n = n, pos = p, r = B.r, t = 1.0, dur = B.burns,
				team = -1,               # whose fire burns on it
				side = side, held = 0.0, # who is lighting it, and for how long
			}
			g.zones.append(z)
		_light(g, z, side, by[0] + by[1] > 0, dt)
		if z.team >= 0 and z.t > 0:
			g.fires.append(z)

static func _light(g: Game, z: Dictionary, side: int, busy: bool, dt: float) -> void:
	if side >= 0 and side != z.team and (z.side == side or z.held == 0):
		z.side = side
		z.held += dt
		if z.held >= B.takes:
			var was: int = z.team
			z.team = side
			z.held = 0.0
			z.side = -1
			z.t = B.burns
			g.emit("beacon", { what = "lit", pos = z.pos, team = side, was = was })
	elif side >= 0 or not busy:   # nobody goes on with it, or somebody is undoing it
		z.held = maxf(0, z.held - dt)
	if z.team < 0:
		z.t = 1.0 if z.held > 0 or busy else 0.0
	elif side == z.team:
		z.t = B.burns   # it is fed for as long as they stay

static func tick(g: Game, z: Dictionary) -> void:
	if z.t <= 0 and z.team >= 0:
		g.emit("beacon", { what = "drowned" if too_wet(g) else "out", pos = z.pos, team = z.team, was = z.team })

## Whether a signal fire of that side shows it `u`. Brush and Kratt's wind hide from it as they do from heroes.
static func shows(g: Game, team: int, u: Unit) -> bool:
	if u.hid >= 1 or u.brush >= 0 and u.stirred <= 0:
		return false
	return g.fires.any(func(z): return z.team == team and u.pos.distance_to(z.pos) < B.sees)
