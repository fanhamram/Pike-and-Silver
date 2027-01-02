class_name Wits
extends RefCounted
## What the computer players make of the match: who would win a fight, whom to go for, who needs help, and what to do with a quiet moment.
## They know only what their side can see, and for a short while remember where they last saw somebody. What they do about it is in bots.gd.

const NEAR := 700.0      ## who is this close to a fight is in it
const FAR := 1500.0      ## and who is further away than this will not get there in time

var g: Game
var memory := [{}, {}]   ## for each side: an enemy hero's id -> where, when and with how much health they were last seen
var looked := [-1.0, -1.0]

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
	var all: Dictionary = Data.HEROES[u.sub].abilities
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
		if d < NEAR or d > 2600 or GameMap.in_base(o.pos) == 1 - h.team:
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
		if hurt * time * 0.6 * 100 / (100 + h.armor) > h.hp * (0.5 if i == now else 0.35) or time > 22:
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
