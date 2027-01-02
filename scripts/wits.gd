class_name Wits
extends RefCounted
## What the computer players make of the match: who would win a fight, whom to go for, who needs help, and what to do with a quiet moment.
## They know only what their side can see, and for a short while remember where they last saw somebody. What they do about it is in bots.gd.

const MIND := Data.MIND
const NEAR := 700.0      ## who is this close to a fight is in it
const FAR := 1500.0      ## and who is further away than this will not get there in time

var g: Game
var memory := [{}, {}]   ## for each side: an enemy hero's id -> where, when and with how much health they were last seen
var looked := [-1.0, -1.0]
var drawn := [-99.0, -99.0]     ## when each side last shared out its lanes
var lane_of := [{}, {}]         ## hero id -> the lane they were given
var focus := [-1, -1]           ## the lane each side gathers in

func _init(game: Game) -> void:
	g = game

func look(team: int) -> void:
	if g.t - looked[team] < 0.2:
		return
	looked[team] = g.t
	for u in g.heroes:
		if u.team == team:
			continue
		if u.dead:
			memory[team].erase(u.id)
		elif g.sees(team, u):
			memory[team][u.id] = { pos = u.pos, t = g.t, hp = u.hp }

## How much it takes to bring someone down: their health, and what armor makes of it.
func toughness(u: Unit) -> float:
	return (u.hp + u.shield) * (1 + (u.armor + u.mres) / 200.0) * (1 + (u.s.ls if u.s.has("ls") else 0.0))

## Roughly what a hero does each second to whoever they fight. A friend's abilities count when they are ready; an enemy's are anyone's guess.
func bite(u: Unit, known: bool) -> float:
	var n: float = Game.might(u) * u.rate * (1 + u.s.crit if u.s.has("crit") else 1.0)
	var all: Dictionary = Data.of(u).abilities
	for k in all:
		if u.ranks[k] == 0 or all[k].has("passive"):
			continue
		var does := g.worth(u, k) + g.worth(u, k, "dps") * 3
		n += does / 6.0 * ((1.0 if g.ready(u, k) else 0.25) if known else 0.6)
	return n * (1 - u.weak if u.weak_t > 0 else 1.0)

## How a fight at that place would go for `team`: 1 is even, 2 is twice as strong. Towers count, and so do the troops around. `with`: a hero who would come along.
func odds(team: int, at: Vector2, with: Unit = null) -> float:
	var life := [1.0, 1.0]
	var hurt := [1.0, 1.0]
	for u in g.heroes:
		if u.dead:
			continue
		var p := u.pos
		var w := 1.0
		if u.team != team and not g.sees(team, u):
			var m: Dictionary = memory[team].get(u.id, {})
			if m.is_empty() or g.t - m.t > 5:
				continue
			p = m.pos
			w = 0.7
		var d := p.distance_to(at)
		if u != with:
			w *= clampf(1 - (d - NEAR) / (FAR - NEAR), 0, 1)
			if u.team == team and (u.flee or u.recall > 0):
				w *= 0.3
		if w <= 0.05:
			continue
		life[u.team] += toughness(u) * w
		hurt[u.team] += bite(u, u.team == team) * w
	for u in g.near(at, 750):
		if u.dmg <= 0 or u.team > 1 or u.kind == "hero":
			continue
		if u.kind == "struct":
			if u.pos.distance_to(at) < u.attack_range + 40:
				hurt[u.team] += u.dmg * (2.4 if u.beam else 1.6)
				life[u.team] += 300
		elif g.sees(team, u) and u.pos.distance_to(at) < 550:
			hurt[u.team] += u.dmg * u.rate * 0.5
			life[u.team] += u.hp * 0.12
	return sqrt(life[team] * hurt[team] / (life[1 - team] * hurt[1 - team]))

## The best enemy hero to go for among those close enough, or `nearest` when none of them is: who falls soonest, who is easy to get at, and whom friends are fighting already.
func prey(h: Unit, nearest: Unit) -> Unit:
	if nearest == null:
		return null
	var b := nearest
	var best := 1e18
	var reach := h.attack_range + (140.0 if h.attack_range > 300 else 260.0)
	for u in g.heroes:
		if u.team == h.team or u.dead or u.doomed or u.whirl or u.immune > 0 or not g.makes_out(h, u):
			continue
		var d := h.pos.distance_to(u.pos) - u.r
		if d > reach or g.walled(h.team, h.pos, u.pos):
			continue
		var v := toughness(u) / (1 + bite(u, false) / 200.0) * (1 + maxf(0, d - h.attack_range) / 400.0)
		if g.guards(u, h.pos):
			v *= 2
		if u == h.target:
			v *= 0.8
		for o in g.heroes:
			if o != h and o.team == h.team and not o.dead and o.target == u:
				v *= 0.85
		if v < best:
			best = v
			b = u
	return b

## A friend in a fight that would go better with h in it, close enough to get there in time.
func in_need(h: Unit) -> Unit:
	var b: Unit = null
	var best := 0.0
	for o in g.heroes:
		if o == h or o.team != h.team or o.dead or o.combat < 3.5 or o.flee and o.hp < o.max_hp * 0.2:
			continue
		var d := h.pos.distance_to(o.pos)
		if d < NEAR or d > MIND.help or GameMap.in_base(o.pos) == 1 - h.team:
			continue
		var foes := g.heroes.any(func(u): return u.team != h.team and not u.dead and g.sees(h.team, u) and u.pos.distance_to(o.pos) < 800)
		if not foes:
			continue
		var without := odds(h.team, o.pos)
		var with := odds(h.team, o.pos, h)
		if with < 0.95 or without > 1.8:
			continue
		var v := (with - without + 0.3) * (1 - d / 3600)
		if v > best:
			best = v
			b = o
	return b

## A camp of creatures worth a quiet moment: alive as far as anyone knows, close, out of the enemy's way, and not too strong for h. -1 when there is none.
func camp_for(h: Unit, now := -1) -> int:
	var b := -1
	var best := 0.0
	for i in g.camps.size():
		var c := g.camps[i]
		var d := h.pos.distance_to(c.pos)
		if c.alive == 0 or d > (2400 if i == now else 1900):
			continue
		if g.heroes.any(func(o): return o != h and o.team == h.team and not o.dead and o.target and o.target.kind == "neutral" and o.target.camp == i):
			continue
		var life := 0.0
		var hurt := 0.0
		for u in g.near(c.pos, 400):
			if u.kind == "neutral" and u.camp == i:
				life += u.hp
				hurt += u.dmg * u.rate
			elif u.kind == "struct" and u.team != h.team:
				life = 1e9
		var time := life / maxf(1, bite(h, true))
		if hurt * time * 0.6 * 100 / (100 + h.armor) > h.hp * (0.5 if i == now else 0.35) or time + d / h.ms > MIND.camp:
			continue
		if g.near(c.pos, 760).any(func(u): return u.kind == "struct" and u.team != h.team and u.dmg > 0) or not safe(h.team, c.pos):
			continue
		var v := 1 / (time + d / h.ms + 4)
		if i == now:
			v *= 2
		if v > best:
			best = v
			b = i
	return b

## Whether no enemy hero was seen near that place in the last few seconds.
func safe(team: int, at: Vector2, rad := 1400.0) -> bool:
	for id in memory[team]:
		var m: Dictionary = memory[team][id]
		if g.t - m.t < 8 and at.distance_to(m.pos) < rad:
			return false
	return true

## Shares out the lanes for a whole side: every few seconds, each to where they do the most good, given where the others go.
## Before the first minutes are over everyone keeps to their post, and that is left to the caller.
func share_out(team: int) -> void:
	if g.t - drawn[team] < 3:
		return
	drawn[team] = g.t
	var old: Dictionary = lane_of[team]
	var free: Array[Unit] = []
	for h in g.heroes:
		if h.team == team and not Data.of(h).has("support"):
			free.append(h)
	var there := [0.0, 0.0, 0.0, 0.0]
	var given := {}
	for h in free.duplicate():
		if h.bot == "":  # nobody tells the player where to go
			there[GameMap.nearest_lane(h.pos)] += 1
			free.erase(h)
	var worth: Array[Array] = []
	for l in GameMap.LANES:
		worth.append(_lane_worth(team, l))
	var alone: bool = free.size() == 1 and there.max() == 0
	if MIND.party > 0 and g.t > MIND.party_from:
		focus[team] = _gather(team)
		if focus[team] >= 0:
			for i in [1, 2, 3]:
				worth[focus[team]][i] += MIND.party
	while free:  # the surest choice first
		var b: Unit = null
		var bl := 0
		var best := -1e18
		for h in free:
			if h.dead and h.respawn > 5 and free.any(func(o): return not o.dead):
				continue  # whoever is still up chooses first, so that no lane stands empty
			for l in GameMap.LANES:
				var n := int(there[l])
				var w: Array = worth[l]
				var v: float = w[mini(n, w.size() - 1)]
				v -= _walk(h, l) * 0.1
				if old.get(h.id, h.post) == l:
					v += 120
				if alone and l == h.post:  # where the only enemy is
					v += 600
				if v > best:
					best = v
					b = h
					bl = l
		given[b.id] = bl
		there[bl] += 1
		free.erase(b)
	lane_of[team] = given

## The lane where a side is closest to getting through: how far its troops have come, how much has fallen there and how little is left of what stands next.
func _gather(team: int) -> int:
	var b := -1
	var best := -1e9
	for l in GameMap.LANES:
		var goal := g.next_target(team, l)
		if goal == null or goal.sub == "throne" or g.structs[team][l].circle.dead:
			continue
		var s := GameMap.along(l, front(team, l)) / GameMap.lengths[l]
		var v := 600 * (1 - s if team else s) + 250 * (1 - goal.hp / goal.max_hp) + 120 * Data.STRUCT_ORDER.find(goal.sub)
		if l == focus[team]:
			v += 150
		if v > best:
			best = v
			b = l
	return b

## How far it is for a hero to where that lane's fight is.
func _walk(h: Unit, l: int) -> float:
	return h.pos.distance_to(front(h.team, l))

## Where the troops of both sides meet in a lane, or about to.
func front(team: int, l: int) -> Vector2:
	var lead := 0.0
	for u in g.units:
		if u.kind == "troop" and u.team == team and u.lane == l and not u.dead and u.maker == null:
			var s: float = u.step_at * GameMap.SAMPLE
			lead = maxf(lead, s if team == 0 else GameMap.lengths[l] - s)
	if lead == 0.0:
		var own := g.next_target(1 - team, l)
		lead = GameMap.along(l, own.pos) if own and own.lane >= 0 else 1500.0
		if team == 1 and own and own.lane >= 0:
			lead = GameMap.lengths[l] - lead
	return GameMap.at(l, lead if team == 0 else GameMap.lengths[l] - lead)

## What the first, second, third and further hero in a lane are good for there.
func _lane_worth(team: int, l: int) -> Array:
	var goal := g.next_target(team, l)
	var mine := g.next_target(1 - team, l)
	var foes := 0      # enemy heroes there, as far as we know
	for id in memory[team]:
		var m: Dictionary = memory[team][id]
		if g.t - m.t < 12 and GameMap.nearest_lane(m.pos) == l:
			foes += 1
	var out := [500.0, 60.0, -150.0, -400.0, -700.0]
	# troops to earn from and a tower to take
	if goal == null:
		out = [-900.0, -1200.0, -1500.0, -1500.0, -1500.0]
	elif goal.sub == "throne":
		out = [500.0, 400.0, 300.0, 200.0, 100.0]
	elif g.structs[team][l].circle.dead:  # no more troops of ours there, so it takes several to bring down a tower
		out = [-300.0, -300.0, -200.0, -200.0, -400.0]
	else:
		var left := goal.hp / goal.max_hp
		out[1] += 220 * (1 - left)
		out[2] += 220 * (1 - left)
		if goal.sub in ["guardian", "circle"]:
			for i in 3:
				out[i] += 150
	if mine and mine.lane >= 0:  # and something of ours to save
		var near := 0
		for u in g.near(mine.pos, 1000):
			if u.team == 1 - team and g.sees(team, u):
				near += 3 if u.kind == "hero" else 1 if u.kind == "troop" else 0
		if near >= 3:
			var alarm := 250.0 + (350.0 if mine.sub in ["guardian", "circle"] else 0.0)
			for i in mini(out.size(), foes + 1):
				out[i] += alarm
	elif mine and mine.sub == "throne":
		out[0] += 600
		out[1] += 400
	var down := g.heroes.filter(func(u): return u.team != team and u.dead and u.respawn > 6).size()
	if goal and down:
		for i in out.size():
			out[i] += MIND.rush * down * [0.3, 1.0, 1.0, 0.6, 0.3][i] * (1.0 if goal.sub != "tower1" else 0.6)
	# strength in numbers: one more than they have there is worth most
	for i in range(1, out.size()):
		if i <= foes:
			out[i] += 130
	return out
