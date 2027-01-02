class_name Errands
## What a computer player leaves its lane for. `Bots.think` asks here before it turns to the lane's fight: for now only about the ship of Isis.

const FAR := 4200.0        ## nobody walks farther than this for it
const WELL := 0.5          ## nor with less than this share of their health

## Where h should walk to now instead of fighting in its lane, or null. foe: the nearest enemy hero it knows of, fd: how far off they are.
static func of(g: Game, h: Unit, foe: Unit, fd: float) -> Variant:
	if h.hp < h.max_hp * WELL or foe and fd < 700:   # with someone this close there is a fight first
		return null
	for z in g.zones:
		if z.look == "ship" and z.won < 0:
			return _ship(g, h, z)
	return null

static func _ship(g: Game, h: Unit, z: Dictionary) -> Variant:
	var far := h.pos.distance_to(z.pos)
	var walk := far / maxf(g.speed(h), 1)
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
	return z.pos + (GameMap.HOME[h.team] - z.pos).normalized().rotated((h.id % 5 - 2) * 0.35) * (Data.SHIP.wide + 75)
