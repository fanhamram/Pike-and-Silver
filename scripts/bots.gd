class_name Bots
extends RefCounted
## The computer players. They only know what their team can see.

const MIND := Data.MIND

var g: Game
var wits: Wits

func _init(game: Game) -> void:
	g = game
	wits = Wits.new(game)

## What it buys next: the usual list, with something that keeps it alive moved up behind the first great item.
func next(h: Unit) -> String:
	var list: Array = Data.BUILD[h.sub]
	var first := list.find_custom(func(k): return Data.ITEMS[k].cost == 3000 and not Data.is_boots(k))
	if Data.ITEMS[list[first]].cat != "health":
		for id in ["cheat", "weaken", "save"]:
			if id in list:
				list = list.duplicate()
				list.erase(id)
				list.insert(first + 1, id)
				break
	return g.next_buy(h, list)

func shop(h: Unit) -> String:
	var id := next(h)
	if id and not g.why_not(h, id):
		g.buy(h, id)
	return id

## Progress along a lane, measured from this team's own circle.
func _prog(team: int, l: int, p: Vector2) -> float:
	var s := GameMap.along(l, p)
	return GameMap.lengths[l] - s if team else s

func _at(team: int, l: int, s: float) -> Vector2:
	return GameMap.at(l, GameMap.lengths[l] - s if team else s)

func _go(h: Unit, p: Vector2) -> void:
	p = GameMap.off_terrace(h.team, p)
	if h.order == "move" and h.goal.distance_to(p) < 60:
		return
	if h.pos.distance_to(p) < 45:
		if h.order == "move":
			g.stop(h)
		return
	g.move(h, p)

func _hit(h: Unit, tg: Unit) -> void:
	if h.target != tg or h.order != "attack":
		g.attack(h, tg)

func _tanks(h: Unit, s: Unit) -> int:  # own troops soaking up a tower's fire
	var n := 0
	for u in g.near(s.pos, s.attack_range):
		if u.kind == "troop" and u.team == h.team:
			n += 1
	return n

## Its circle is gone, so no more troops come down this lane, and heroes have to take the towers there together.
func _dry(team: int, l: int) -> bool:
	return g.structs[team][l].circle.dead

## Which lane to look after: its own post at first, and then wherever its side needs it.
func _plan(h: Unit) -> void:
	h.plan_t = 5.0
	var mates := 0
	for o in g.heroes:
		if o.team == h.team:
			mates += 1
	if mates == 1:  # alone, so follow the enemy it last saw
		if h.seen_foe and g.t - h.seen_foe.t < 25:
			h.post = GameMap.nearest_lane(h.seen_foe.pos)
	elif g.t < Data.RULES.lane_time:
		h.lane = h.post
		return
	wits.share_out(h.team)
	h.lane = wits.lane_of[h.team].get(h.id, h.post)

func _supports(h: Unit) -> bool:
	return Data.HEROES[h.sub].has("support")

## The ally a support walks with: whoever is in a fight or hurt, with a liking for the player and for whoever it follows already.
## To begin with it is whoever it shares a lane with, and it holds that lane by itself while they are not there.
func _ward(h: Unit) -> Unit:
	if g.t < Data.RULES.lane_time:
		for o in g.heroes:
			if o != h and o.team == h.team and o.post == h.post and not _supports(o):
				h.ward_id = o.id
				return null if o.dead or GameMap.in_base(o.pos) == h.team or GameMap.nearest_lane(o.pos) != h.post else o
	var b: Unit = null
	var best := -1e9
	for o in g.heroes:
		if o == h or o.team != h.team or o.dead or o.doomed or _supports(o) or o.recall > 0 or GameMap.in_base(o.pos) == h.team:
			continue
		var v := -0.12 * h.pos.distance_to(o.pos) + 500 * (1 - o.hp / o.max_hp)
		if o.combat > 0:
			v += 250
		if o.bot == "":
			v += 250
		if o.id == h.ward_id:
			v += 350
		if v > best:
			best = v
			b = o
	h.ward_id = b.id if b else 0
	return b

## Just behind the ward, on the far side from danger, and out of reach of a tower that nobody is soaking.
func _behind(h: Unit, ward: Unit, foe: Unit, tower: Unit, soak: int) -> Vector2:
	var away: Vector2 = GameMap.HOME[h.team] - ward.pos
	if foe and foe.pos.distance_to(ward.pos) < 1300:
		away = away.normalized() + (ward.pos - foe.pos).normalized()
	# one who fights hand to hand stands beside them, or between them and the enemy
	var back := 190.0 if h.attack_range > 300 else -70.0 if foe and foe.pos.distance_to(ward.pos) < 900 else 110.0
	var p := ward.pos + away.normalized() * back + Vector2.from_angle(g.t * 0.5 + h.id) * 50
	if tower and soak < 2 and p.distance_to(tower.pos) < tower.attack_range + 110:
		p = tower.pos + (p - tower.pos).normalized() * (tower.attack_range + 110)
	return p

## Brings the golden urn to where it has to go. Hurt and with an enemy on them they leave it behind, and while too many wait on the way they hold it back, for as long as it does not lose its worth.
func _courier(h: Unit, foe: Unit, fd: float, hpf: float, home: Vector2) -> bool:
	var z := Urn.the(g)
	var to: Vector2 = GameMap.altars[z.to]
	var far := h.pos.distance_to(to)
	h.recall = 0
	if Data.BOT[h.bot].team and far > 700:
		if hpf < MIND.flee and foe and fd < 800:
			g.put_down(h)
			return false
		var ahead := h.pos + (to - h.pos).limit_length(1100)
		if wits.odds(h.team, ahead, h) < 0.6 and z.left > Data.URN.fades + 20:
			_go(h, h.pos + (home - h.pos).limit_length(500))
			return true
	if foe and far > 400 and fd < h.attack_range and hpf > 0.5 and wits.odds(h.team, h.pos) > 1.5:   # they win this one, so they may as well
		_hit(h, foe)
		return true
	_go(h, to + (h.pos - to).normalized() * (Data.URN.solid + h.r + 14))
	return true

func think(h: Unit, dt: float) -> void:
	var point := g.next_learn(h) if h.points() > 0 else ""
	if point:
		g.learn(h, point)
	h.think -= dt
	h.plan_t -= dt
	if h.think > 0:
		return
	wits.look(h.team)
	var skill: Dictionary = Data.BOT[h.bot]
	h.think = skill.react * g.rng.randf_range(0.7, 1.3)
	var foe: Unit = null
	var fd := 9999.0
	for u in g.heroes:
		if u.team != h.team and not u.dead and not u.doomed and g.makes_out(h, u):  # Osman past his killing blow cannot be hurt any more
			if u.whirl:  # get clear of the storm, nothing can be done to him now
				if h.whirl.is_empty() and h.pos.distance_to(u.pos) < Data.HEROES.kratt.abilities.R.w + 80 and g.rng.randf() < 0.3 + skill.dodge:
					g.move(h, h.pos + (h.pos - u.pos + Vector2(1, 0)).normalized() * 350)
					return
				continue
			h.seen_foe = { pos = u.pos, t = g.t, hpf = u.hp / u.max_hp }
			if g.walled(h.team, h.pos, u.pos):
				continue  # nothing gets through the wagons
			if g.sheltered(h, u):
				continue  # their spring would strike whoever follows them in
			var d := h.pos.distance_to(u.pos) + (400.0 if g.guards(u, h.pos) else 0.0)  # anyone else before the one behind a shield
			if d < fd and d < 3200:
				fd = d
				foe = u
	if h.trespass > 0 and h.doomed.is_empty():   # carried, thrown or blown onto the enemy's terrace
		_go(h, GameMap.THRONE[1 - h.team])
		return
	if h.order == "attack" and h.target and h.target.kind == "hero" and g.sheltered(h, h.target):
		g.stop(h)
	if h.plan_t <= 0:
		_plan(h)
	var ward := _ward(h) if _supports(h) else null
	if ward:
		h.lane = GameMap.nearest_lane(ward.pos)
	var call := Calls.heard(g, h)
	if call and call.on and call.on.kind == "struct" and call.on.lane >= 0:
		h.lane = call.on.lane
	var l := h.lane
	var home: Vector2 = GameMap.HOME[h.team]
	var hpf := h.hp / h.max_hp if h.doomed.is_empty() else 1.0  # nothing left to lose
	var next := shop(h) if g.at_shop(h) else next(h)

	# sidestep what is coming
	for p in g.projs:
		if not p.has("vel") or p.team == h.team or p.pos.distance_to(h.pos) > 900:
			continue
		var v: Vector2 = p.vel.normalized()
		var rel: Vector2 = h.pos - p.pos
		var side := rel.cross(v)
		if rel.dot(v) > 0 and absf(side) < h.r + p.r + 25:
			if not p.has("seen"):
				p.seen = {}
			if not p.seen.has(h.id):
				p.seen[h.id] = g.rng.randf() < skill.dodge
			if p.seen[h.id]:
				g.move(h, h.pos + Vector2(v.y, -v.x) * (1 if side >= 0 else -1) * 150)
				return
	for z in g.zones:
		if z.look in ["smite", "bolt"] and z.team != h.team and z.pos.distance_to(h.pos) < z.r + 30 and g.rng.randf() < 0.3 + skill.dodge:
			g.move(h, z.pos + (h.pos - z.pos + Vector2(1, 0)).normalized() * 240)
			return

		if z.look == "wildfire" and z.strip == h.brush and z.dur - z.t < 5 and g.rng.randf() < 0.3 + skill.dodge:  # the brush is going up in flames around it
			g.move(h, h.pos + (home - h.pos).normalized() * 320)
			return

	for z in g.zones:  # the serpent is about to throw itself down
		if z.look == "surge" and not z.done and h.pos.distance_to(z.pos) < z.r + h.r + 20 and h.cast.is_empty() and g.rng.randf() < 0.3 + skill.dodge:
			g.move(h, z.pos + (h.pos - z.pos + (home - h.pos).normalized() * 40).normalized() * (z.r + 120))
			return

	for z in g.zones:  # step out of poison, unless the cloud is on this very hero
		if z.look == "spores" and z.team != h.team and z.host != h and z.pos.distance_to(h.pos) < z.r + 20 and h.cast.is_empty() and g.rng.randf() < skill.dodge * 0.5:
			g.move(h, z.pos + (h.pos - z.pos + (home - h.pos).normalized() * 60).normalized() * (z.r + 130))
			return

	for z in g.zones:  # out of the fire, and away from where one is about to start
		if z.look in ["cinders", "pyre", "omen", "brand", "wall", "rain", "brambles", "pot", "smoke", "keg"] and z.team != h.team and h.cast.is_empty() and h.hid < 1:
			var from: Vector2 = z.pos
			var clear: float = z.r + h.r
			if z.look == "wall":
				from = Geometry2D.get_closest_point_to_segment(h.pos, z.ends[0], z.ends[1])
				clear = Data.CONDAMNE.wall_half + h.r
			if h.pos.distance_to(from) < clear + 10 and g.rng.randf() < skill.dodge * (1.2 if z.look == "omen" else 0.8 if z.look == "rain" else 0.6):
				g.move(h, from + (h.pos - from + (home - h.pos).normalized() * 30).normalized() * (clear + 90))
				return

	for z in g.zones:  # out from under the ban, unless there is nothing to say anyway
		if z.look == "interdict" and z.team != h.team and z.t > 0.8 and h.pos.distance_to(z.pos) < z.r + h.r and g.rng.randf() < skill.dodge * 0.5 and ["Q", "W", "E", "R"].any(func(k): return g.ready(h, k)):
			g.move(h, z.pos + (h.pos - z.pos + (home - h.pos).normalized() * 60).normalized() * (z.r + 110))
			return

	if h.urn and h.cast.is_empty() and h.whirl.is_empty() and not h.grip and _courier(h, foe, fd, hpf, home):
		return

	# home, hurt or shopping
	if h.pos.distance_to(home) < 340 and hpf < 0.92:
		g.stop(h)
		return
	if h.sub == "ruthven" and hpf < 0.45 and h.cast.is_empty() and g.ready(h, "R") and _claw_back(h, hpf):
		return
	if hpf < 0.75 and h.cast.is_empty() and _forage(h, foe):
		return
	if hpf < MIND.flee:
		h.flee = true
	elif hpf > MIND.mended:
		h.flee = false
	var around := g.near(h.pos, 760)
	if g.forts:
		around = around.filter(func(u): return not g.walled(h.team, h.pos, u.pos))
	var threat := 0
	var friends := 0
	for u in around:
		if u.kind == "troop" and u.team == h.team:
			friends += 1
		elif u.team == 1 - h.team and u.dmg > 0 and u.kind != "hero":
			threat += 1
	if h.grip:
		_with_catch(h, home)
		return
	if h.flee:
		if foe and fd < 450 and h.sub in ["jacques", "leshy", "osman", "jacinto"] and g.rng.randf() < skill.abil:
			g.use(h, "E", foe.pos)
		if h.sub == "leshy" and foe and fd < 900 and h.cast.is_empty():
			g.use(h, "W", h.pos)
		if h.sub == "condamne" and foe and fd < 600 and h.cast.is_empty() and g.rng.randf() < skill.abil:
			g.use(h, "E", h.pos.lerp(foe.pos, 0.6))
		if h.sub == "kratt" and foe and fd > 250 and fd < 1000 and h.combat <= 3.5 and h.veil <= 0 and g.rng.randf() < skill.abil:
			g.use(h, "W", h.pos)
		if h.sub == "jacinto" and foe and h.cast.is_empty() and g.rng.randf() < skill.abil:  # whoever is after him has nothing left to stop him with
			if fd < 500 and g.use(h, "E", foe.pos) or fd < 850 and g.use(h, "Q", foe.pos):
				return
		if h.sub == "corvino" and foe and h.cast.is_empty() and g.rng.randf() < skill.abil:
			if fd < 440 and g.use(h, "E", foe.pos) or fd < 700 and g.use(h, "W", foe.pos):
				return
		if h.sub == "kalthoff" and foe and h.cast.is_empty() and g.rng.randf() < skill.abil:  # blown back, and something else to fight
			if fd < 560 and g.use(h, "E", _keg_at(h, foe, skill, false)) or fd < 750 and g.use(h, "W", h.pos.lerp(foe.pos, 0.3)):
				return
			if h.mark != foe and fd < h.attack_range:  # his gun stays on them while he runs
				g.attack(h, foe)
		if h.sub == "swan" and foe and fd < 520 and h.cast.is_empty() and g.rng.randf() < skill.abil:
			if _shut_out(h, h, foe) or fd < 240 and g.use(h, "Q", foe.pos):
				return
		if h.sub == "greenman" and foe and fd < 600 and h.cast.is_empty() and g.rng.randf() < skill.abil:  # stun them if they are on him, else leave thorns in their way
			if fd < Data.HEROES.greenman.abilities.E.w and g.use(h, "E", h.pos) or g.use(h, "Q", h.pos.lerp(foe.pos, 0.6)):
				return
		if h.sub == "wolfe" and foe and fd < 700 and h.cast.is_empty() and g.rng.randf() < skill.abil and _break_away(h, foe, fd, home):
			return
		if h.sub == "ruthven" and foe and fd < 700 and h.cast.is_empty() and g.rng.randf() < skill.abil:
			if _trade(h) or _parry(h, foe, fd, skill) or g.use(h, "Q", h.pos + (home - h.pos).normalized() * Data.of(h).abilities.Q.range):
				return
		if h.sub == "golem" and foe and fd < 700 and h.cast.is_empty() and g.rng.randf() < skill.abil:  # away in one leap, or else a stone in their way
			if g.use(h, "Q", h.pos + (home - h.pos).normalized() * Data.of(h).abilities.Q.range) or fd > 250 and g.use(h, "E", foe.pos):
				return
		if fd > 1150 and threat == 0:
			_slip_home(h)
		else:
			h.recall = 0
			_go(h, home)
		return
	if hpf < MIND.rest and h.recall <= 0 and fd > 1500 and threat == 0 and friends == 0 and h.combat <= 0 and h.cast.is_empty() and not h.form and not _due(h, 6):
		_slip_home(h)
		return
	if h.recall > 0:
		if fd < 900:
			h.recall = 0
		else:
			return
	if call and h.cast.is_empty() and h.whirl.is_empty():   # somebody asked for them, and that comes before anything of their own
		var to: Variant = Calls.answer(g, h, call, fd)
		if to is Unit:
			_hit(h, to)
			return
		if to != null:
			_go(h, to)
			return
	elif _errand_to_shop(h, next, foe, fd, threat, friends, hpf):
		return

	if foe == null and _flush(h, hpf, skill):
		return

	if h.whirl:  # stay on top of whoever is caught in it
		_go(h, foe.pos if foe and fd < 700 else h.pos)
		return

	var errand: Variant = Errands.of(g, h, foe, fd)
	if errand is Unit:   # a creature to fight with everything they have
		if h.cast.is_empty() and h.mana > h.max_mana * 0.4 and h.pos.distance_to(errand.pos) < h.attack_range + errand.r + 150 and g.rng.randf() < skill.abil and g.use(h, "Q", errand.pos):
			return
		_hit(h, errand)
		return
	if errand != null:
		_go(h, errand)
		return

	# the lane's fight
	var goal := g.next_target(h.team, l)
	var tower: Unit = goal if goal and goal.dmg > 0 else null
	for u in around:  # any enemy tower close by counts, not only this lane's
		if u.kind == "struct" and u.team != h.team and u.dmg > 0 and (tower == null or h.pos.distance_to(u.pos) < h.pos.distance_to(tower.pos)):
			tower = u
	var soak := _tanks(h, tower) if tower else 9
	var killable := false
	var brave := false
	var covered := false
	var losing := false
	var close := foe  # the nearest enemy; `foe` from here on is the one worth going for
	var closest := fd
	if foe:
		var odds: float = wits.odds(h.team, h.pos.lerp(foe.pos, 0.5)) * skill.aggr if h.doomed.is_empty() else 9.0
		if not skill.team:  # a beginner is often wrong about it
			odds *= 1 + 0.5 * sin(g.t * 0.3 + h.id * 2)
		brave = odds > MIND.dare
		losing = odds < MIND.cede
		foe = wits.prey(h, foe) if skill.team else foe
		fd = h.pos.distance_to(foe.pos)
		killable = foe.hp < foe.max_hp * 0.35
		var bait := tower != null and h.pos.distance_to(tower.pos) < tower.attack_range + h.r + 20  # troops are no shield for whoever hits a hero there
		covered = tower != null and foe.pos.distance_to(tower.pos) < tower.attack_range + 40 and (soak < 2 or bait) and not (foe.hp < h.dmg * 1.6 and hpf > 0.7 and fd < h.attack_range + 60) and h.doomed.is_empty()
		if h.cast.is_empty() and not (covered and bait) and g.rng.randf() < skill.abil and _cast(h, foe, fd, brave, covered, skill):
			return
	if h.sub == "leshy" and h.cast.is_empty() and g.rng.randf() < skill.abil and _mend(h):
		return
	if h.sub == "swan" and h.cast.is_empty() and g.rng.randf() < skill.abil and _rescue(h):
		return
	if h.cast:
		return
	if tower and h.combat > 4.6 and tower.target == h and not killable and h.pos.distance_to(tower.pos) < tower.attack_range + 60:
		var away := tower.pos + (h.pos - tower.pos).normalized() * (tower.attack_range + 260)
		_go(h, away.lerp(_at(h.team, l, _prog(h.team, l, tower.pos) - tower.attack_range - 260), 0.5))
		return
	if losing and not killable and closest < close.attack_range + 420 and h.hid < 1:  # with a tower of their own close by they stand behind that
		var own := g.next_target(1 - h.team, l)
		if own and own.dmg > 0 and h.pos.distance_to(own.pos) < 1300 and hpf > 0.4:
			var post := own.pos + (home - own.pos).normalized() * 200
			if h.pos.distance_to(post) > 120 and close.pos.distance_to(post) > closest * 0.6:
				_go(h, post)
				return
			losing = false
	if losing and not killable and closest < close.attack_range + 420 and h.hid < 1:  # too many of them, so give ground and wait for friends
		_go(h, _back(h, l, close))
		return
	if h.sub == "kalthoff" and foe and not covered and h.burst.is_empty() and _walk_and_shoot(h, foe, fd, killable, home):
		return
	if h.attack_range > 300 and close and closest < 400 and h.atk_cd > 0.3 and h.doomed.is_empty():  # keep the halberd at arm's length
		g.move(h, h.pos + ((h.pos - close.pos).normalized() + (home - h.pos).normalized()) * 130)
		return
	if h.sub in ["augustine", "kratt"] and h.veil <= 0 and g.ready(h, "Q") and h.mana > (h.max_mana * 0.55 if h.sub == "augustine" else 230.0):  # Kratt keeps enough for an ambush
		var n := 0
		var mid := Vector2.ZERO
		for u in around:
			if u.kind == "troop" and u.team != h.team and u.pos.distance_to(h.pos) < (260 if h.sub == "augustine" else 320):
				n += 1
				mid += u.pos
		if n >= 3 and g.use(h, "Q", mid / n):
			return
	if h.sub == "osman" and weak_wave(h, around) and g.ready(h, "E") and h.mana > h.max_mana * 0.65 and g.rng.randf() < skill.abil:
		if g.use(h, "E", around.filter(func(u): return u.kind == "troop" and u.team != h.team)[0].pos):
			return
	if h.sub == "kalthoff" and g.ready(h, "W") and h.mana > h.max_mana * 0.5 and g.rng.randf() < skill.abil and _post(h, around, goal, soak):
		return
	if h.sub in ["condamne", "osman", "greenman"] and g.ready(h, "Q") and h.mana > h.max_mana * 0.55 and g.rng.randf() < skill.abil and _burn_wave(h):
		return
	if h.sub == "golem" and g.ready(h, "E") and h.mana > h.max_mana * 0.6 and g.rng.randf() < skill.abil and _bowl(h, around, "E"):
		return
	if h.sub == "ruthven" and (not foe or fd > 800) and not tower and g.ready(h, "Q") and h.mana > h.max_mana * 0.55 and hpf > 0.5 and g.rng.randf() < skill.abil and _bowl(h, around, "Q"):
		return
	if h.sub == "wolfe" and not h.form and g.ready(h, "W") and h.mana > h.max_mana * 0.6 and g.rng.randf() < skill.abil and _blow_wave(h, around):
		return
	if h.veil > 0 and h.hid < 1 and foe and fd < 1400:  # out of reach until he has faded
		g.move(h, h.pos + ((h.pos - foe.pos).normalized() + (home - h.pos).normalized()) * 130) if fd < 750 else g.stop(h)
		return
	if h.hid >= 1 and foe and brave and not covered:  # unseen, so walk right up
		_go(h, foe.pos)
		return

	if ward and h.pos.distance_to(ward.pos) > 620:
		_go(h, _behind(h, ward, foe, tower, soak))
		return

	if skill.team and not ward and hpf > 0.45 and (foe == null or fd > 1000):
		var friend := wits.in_need(h)
		if friend:
			_go(h, friend.pos)
			return

	# targets, best first
	if foe and not covered and Game.lined_up(h, foe) and fd - foe.r < Game.reach_to(h, foe):  # a headshot is there for the taking
		_hit(h, foe)
		return
	var reach := h.attack_range + (120.0 if h.attack_range > 300 else 260.0)
	if foe and not covered and (fd < reach + 250 if killable else (fd < reach + 60 and brave)):
		_hit(h, foe)
		return
	for u in around:  # a banner that goes on raising the dead, or a turret that goes on shooting, comes before the troops
		if u.sub in ["banner", "turret"] and u.team != h.team and h.pos.distance_to(u.pos) < h.attack_range + 250 and not (tower and soak < 2 and u.pos.distance_to(tower.pos) < tower.attack_range - h.attack_range + 40):
			_hit(h, u)
			return
	var white: Unit = null
	var weak: Unit = null
	for u in around:
		if u.kind != "troop" or h.pos.distance_to(u.pos) - u.r > reach:
			continue
		if tower and soak < 2 and u.pos.distance_to(tower.pos) < tower.attack_range - h.attack_range + 40:
			continue
		if g.one_hit(h, u) and (white == null or u.team == h.team and white.team != h.team or u.team == white.team and u.hp < white.hp):
			white = u
		if u.team != h.team and (weak == null or u.hp < weak.hp):
			weak = u
	if goal and soak >= 2 and goal.attack_range > 0 and (close == null or closest > 900) and h.pos.distance_to(goal.pos) < 1150:
		_hit(h, goal)
		return
	if white and g.rng.randf() < skill.last:
		_hit(h, white)
		return
	var storm := goal and hpf > 0.55 and _dry(h.team, l) and g.heroes.filter(func(o): return o.team == h.team and not o.dead and o.pos.distance_to(goal.pos) < 1300).size() >= mini(2, g.heroes.size() / 2)
	if goal and h.pos.distance_to(goal.pos) < 1150 and (storm or goal.attack_range <= 0 or soak >= 2 or (soak and goal.target != h and goal.hp < goal.max_hp * 0.2)):
		_hit(h, goal)
		return
	if weak and hpf > 0.4:
		_hit(h, weak)
		return
	if ward:
		_go(h, _behind(h, ward, foe, tower, soak))
		return
	_hold(h, l, goal, tower, soak, skill)

## Where to fall back to: down the lane toward home, but away from who is after it when they stand in between.
func _back(h: Unit, l: int, foe: Unit) -> Vector2:
	var s := _prog(h.team, l, h.pos)
	var p := _at(h.team, l, maxf(s - 700, 0))
	if p.distance_to(h.pos) > 1200 or (p - h.pos).normalized().dot((foe.pos - h.pos).normalized()) > 0.3:
		return h.pos + ((h.pos - foe.pos).normalized() + (GameMap.HOME[h.team] - h.pos).normalized()) * 300
	return p

## Whether the enemy's troops will be at the front of h's lane within that many seconds.
func _due(h: Unit, time: float) -> bool:
	var at := wits.front(h.team, h.lane)
	for u in g.units:
		if u.kind == "troop" and u.team != h.team and u.lane == h.lane and not u.dead and u.pos.distance_to(at) < 400 + u.ms * time:
			return true
	return false

## Off to spend what it has earned. The more there is to spend, and the more it is hurt, the sooner it leaves its troops for that.
func _errand_to_shop(h: Unit, next: String, foe: Unit, fd: float, threat: int, friends: int, hpf: float) -> bool:
	if next == "":
		return false
	var cost := maxf(g.quote(h, next).price, MIND.trip)  # a single part is not worth the walk
	var urge := h.offerings / cost + (0.5 - hpf if hpf < 0.5 else 0.0)
	if h.offerings < cost or urge < MIND.urge and friends > 0 or foe and foe.hp < foe.max_hp * 0.35 and fd < 700:
		return false
	var goal := g.next_target(h.team, h.lane)
	if goal and friends > 1 and h.pos.distance_to(goal.pos) < 1000 and goal.hp < goal.max_hp * 0.5 and hpf > 0.4 and urge < 4:
		return false  # it is about to fall
	if fd < 1000 and urge < 1.6:
		return false
	for s in GameMap.SHOPS:
		if h.pos.distance_to(s) < 1900:
			_go(h, s + (GameMap.HOME[h.team] - s).normalized() * 150)
			return true
	if threat == 0 and fd > 1200:
		_slip_home(h)
	elif urge > 1.9 and h.combat <= 0 or h.order == "move" and urge > 1.5:  # back to where the gods can be called
		_go(h, GameMap.HOME[h.team])
	else:
		return false
	return true

## A healing mushroom close by, nearer to h than to the enemy and out of reach of their towers.
func _forage(h: Unit, foe: Unit) -> bool:
	for z in g.zones:
		if z.look != "mushroom" or z.team != h.team or z.pos.distance_to(h.pos) > 450 or foe and z.pos.distance_to(foe.pos) < z.pos.distance_to(h.pos) + 100:
			continue
		if g.near(z.pos, 760).any(func(u): return u.kind == "struct" and u.team != h.team and u.dmg > 0):
			continue
		_go(h, z.pos)
		return true
	return false

## Call the gods from inside the nearest brush, when there is some close by.
func _slip_home(h: Unit) -> void:
	if h.recall > 0:
		return
	var n := g.brush_near(h.pos, 550)
	if h.brush < 0 and n >= 0:
		_go(h, GameMap.brush_middle(n))
	else:
		g.start_recall(h)

## A wounded enemy has just slipped into brush: go in after it, unless a tower guards the spot.
func _flush(h: Unit, hpf: float, skill: Dictionary) -> bool:
	if h.seen_foe.is_empty() or g.t - h.seen_foe.t > 3.0 or h.cast:
		return false
	var n := g.brush_near(h.seen_foe.pos, 130)
	if n < 0 or n == h.brush or hpf * skill.aggr < maxf(h.seen_foe.hpf, 0.35) or h.pos.distance_to(h.seen_foe.pos) > 900:
		return false
	var spot := GameMap.brush_middle(n)
	for u in g.near(spot, 750):
		if u.kind == "struct" and u.team != h.team and u.dmg > 0:
			return false
	_go(h, spot)
	return true

## A cloud for whoever needs it most, or for the one in the thick of it; the bloom when several are hurt in a fight.
func _mend(h: Unit) -> bool:
	var hurt := 0
	var poisoned := 0
	for o in g.heroes:
		if o.dead or o.pos.distance_to(h.pos) > Data.HEROES.leshy.abilities.R.w:
			continue
		if o.team == h.team and o.hp < o.max_hp * 0.6 and o.combat > 0:
			hurt += 2 if o.hp < o.max_hp * 0.35 else 1
		elif o.team != h.team and o.poisons and g.sees(h.team, o):
			poisoned += 1
	if hurt + poisoned >= 2 and hurt > 0 and g.ready(h, "R") and g.use(h, "R", h.pos):
		return true
	if not g.ready(h, "W"):
		return false
	var o := g.most_wounded(h, Data.HEROES.leshy.abilities.W.range)
	if o == null or o.hp > o.max_hp * (0.8 if o.combat > 0 else 0.55 if h.mana > h.max_mana * 0.5 else 0.0):
		return false
	return g.use(h, "W", o.pos)

## Puts a friend inside the wagon fort with the enemy who is after them outside it. False when there is no such spot.
func _shut_out(h: Unit, friend: Unit, foe: Unit) -> bool:
	if not g.ready(h, "R"):
		return false
	var R: Dictionary = Data.HEROES.swan.abilities.R
	var clear: float = R.w + foe.r + Data.SWAN.wagon + 30
	var at := foe.pos + (friend.pos - foe.pos).normalized() * clear
	if at.distance_to(friend.pos) > R.w - friend.r - 60 or at.distance_to(h.pos) > R.range:
		return false
	return g.use(h, "R", at)

## Swan: an ally about to fall gets the wagon fort.
func _rescue(h: Unit) -> bool:
	for o in g.heroes:
		if o == h or o.team != h.team or o.dead or o.doomed or o.hp > o.max_hp * 0.35 or o.combat <= 3 or o.pos.distance_to(h.pos) > 800:
			continue
		var foes := g.near(o.pos, 750).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u))
		foes.sort_custom(func(a, b): return a.pos.distance_squared_to(o.pos) < b.pos.distance_squared_to(o.pos))
		if foes and _shut_out(h, o, foes[0]):
			return true
	return false

## Whether Swan may take his shield up again: nobody he can see is in front of it any more.
func take_up(h: Unit) -> bool:
	if h.brace.dur - h.brace.t < 1.0:
		return false
	return not g.near(h.pos, 1000).any(func(u): return u.team == 1 - h.team and u.dmg > 0 and (u.kind == "hero" or u.target == h) and g.sees(h.team, u) and g.guards(h, u.pos))

## Nothing to fight: stand somewhere sensible in the lane.
func _hold(h: Unit, l: int, goal: Unit, tower: Unit, soak: int, skill: Dictionary) -> void:
	if goal and goal.sub == "throne":
		_go(h, goal.pos + (GameMap.HOME[h.team] - goal.pos).normalized() * 500)
		return
	var lead := 0.0
	for u in g.units:
		if u.kind == "troop" and u.team == h.team and u.lane == l and not u.dead:
			lead = maxf(lead, u.step_at * GameMap.SAMPLE if h.team == 0 else GameMap.lengths[l] - u.step_at * GameMap.SAMPLE)
	var own := g.next_target(1 - h.team, l)
	var p := maxf(lead - (330 if h.attack_range > 300 else 120), _prog(h.team, l, own.pos) - 140 if own and own.lane >= 0 else 300.0)
	if tower and tower.lane == l and soak < 2:
		var edge := _prog(h.team, l, tower.pos) - tower.attack_range - 130
		p = edge if _dry(h.team, l) else minf(p, edge)
	elif goal and goal.sub == "circle" and _dry(h.team, l):   # nothing guards it any more, and no troops of theirs will ever lead the way
		p = _prog(h.team, l, goal.pos) - 500
	var spot := _at(h.team, l, p)
	var n := g.brush_near(spot, 300)
	if n >= 0 and (int(g.t / 20) + h.id) % 2 == 0 and (tower == null or GameMap.brush_middle(n).distance_to(tower.pos) > tower.attack_range + 60):
		_go(h, GameMap.brush_middle(n))   # wait out of sight, some of the time
		return
	_go(h, spot + GameMap.dir(l, GameMap.along(l, spot)).orthogonal() * sin(g.t * 0.7 + h.id) * 90 * skill.aggr)

## Condamne's firebrand, Osman's arrows or the Green Man's brambles for the thickest knot of enemy troops, when there are three or more in reach.
func _burn_wave(h: Unit) -> bool:
	var a: Dictionary = Data.HEROES[h.sub].abilities.Q
	var most := 2
	var at := Vector2.ZERO
	for u in g.near(h.pos, a.range):
		if u.kind != "troop" or u.team == h.team or u.pos.distance_to(h.pos) > a.range or not g.sees(h.team, u):
			continue
		var n := g.near(u.pos, Game.wide(h, "Q")).filter(func(o): return o.kind == "troop" and o.team != h.team).size()
		if n > most:
			most = n
			at = u.pos + u.vel * (a.cast + ({ osman = Data.OSMAN.rain, condamne = Data.CONDAMNE.flight }.get(h.sub, 0.5)))
	return most > 2 and g.use(h, "Q", at)

## Where Kalthoff throws his keg so that `foe` is blown away from him, or back to him when he is after them.
func _keg_at(h: Unit, foe: Unit, skill: Dictionary, back: bool) -> Vector2:
	var wait: float = Data.HEROES.kalthoff.abilities.E.cast + Data.KALTHOFF.flight + g.turn_left(h, foe.pos)
	var at: Vector2 = foe.pos + foe.vel * wait * skill.aim * 0.8 + Vector2(g.rng.randf_range(-1, 1), g.rng.randf_range(-1, 1)) * skill.noise
	return at + (at - h.pos).normalized() * (70 if back else -70)

## Kalthoff need not stand still to shoot. He backs away from whoever has to come close to hurt him, and stays on the heels of whoever is nearly dead.
func _walk_and_shoot(h: Unit, foe: Unit, fd: float, killable: bool, home: Vector2) -> bool:
	var flees := killable and foe.vel.length() > 60 and foe.vel.dot(foe.pos - h.pos) > 0
	var presses := foe.attack_range < h.attack_range - 120 and fd < foe.attack_range + 190
	if fd - foe.r > h.attack_range or not flees and not presses:
		return false
	if h.mark != foe:
		g.attack(h, foe)
	g.move(h, foe.pos + foe.vel * 0.4 if flees else h.pos + ((h.pos - foe.pos).normalized() * 1.4 + (home - h.pos).normalized()) * 110)
	return true

## Whether another of Kalthoff's turrets would be of use here, and there is a place for it out of reach of their towers.
func _turret(h: Unit, toward: Vector2) -> bool:
	var close := g.turrets(h).filter(func(u): return u.pos.distance_to(h.pos) < 480 and u.life > 6)
	if close.size() >= g.num(h, "W", "guns"):
		return false
	var d := (toward - h.pos).normalized()
	var at := h.pos + d * 130 + d.orthogonal() * (95 if (close.size() + h.id) % 2 else -95)
	if g.near(at, 900).any(func(u): return u.kind == "struct" and u.team != h.team and u.dmg > 0 and u.pos.distance_to(at) < u.attack_range + 40):
		return false
	return g.use(h, "W", at)

## A turret for the lane: where several enemy troops come on, or where a tower is being taken.
func _post(h: Unit, around: Array[Unit], goal: Unit, soak: int) -> bool:
	var foes := around.filter(func(u): return u.kind == "troop" and u.team == 1 - h.team and u.pos.distance_to(h.pos) < 640)
	if foes.size() >= 3:
		return _turret(h, foes[0].pos)
	return goal != null and soak >= 2 and h.pos.distance_to(goal.pos) < goal.attack_range + 200 and _turret(h, goal.pos)

## The Golem's boulder, or Ruthven himself, along a line that takes three or more enemy troops with it.
func _bowl(h: Unit, around: Array[Unit], key: String) -> bool:
	var a: Dictionary = Data.of(h).abilities[key]
	var them := around.filter(func(u): return u.kind == "troop" and u.team != h.team and u.pos.distance_to(h.pos) < a.range and g.sees(h.team, u))
	for u in them:
		var end: Vector2 = h.pos + (u.pos - h.pos).normalized() * a.range
		if them.filter(func(o): return Geometry2D.get_closest_point_to_segment(o.pos, h.pos, end).distance_to(o.pos) < o.r + a.w / 2).size() > 2:
			return g.use(h, key, u.pos)
	return false

## The Golem has somebody in his hand. He throws them at their friends if there are any close enough, else he takes them along toward his own side and throws them
## farther that way, and whoever he is running from he throws as far from his way home as he can.
func _with_catch(h: Unit, home: Vector2) -> void:
	if h.cast or h.stun > 0:
		return
	var far: float = Data.of(h).abilities.W.range
	var u: Unit = h.grip.on
	if h.flee or u.kind != "hero":
		g.use(h, "W", h.pos + (h.pos - home).normalized() * far)
		return
	for o in g.heroes:
		if o != u and o.team != h.team and not o.dead and g.sees(h.team, o) and o.pos.distance_to(h.pos) < far:
			g.use(h, "W", o.pos)
			return
	var to := home
	for o in g.solid_structs:  # the nearest tower of his own on the way
		if o.team == h.team and o.dmg > 0 and o.pos.distance_to(h.pos) < minf(1800, to.distance_to(h.pos)):
			to = o.pos
	if h.grip.t < Data.GOLEM.hold - 2.2 or h.pos.distance_to(to) < far:
		g.use(h, "W", h.pos + (to - h.pos).limit_length(far))
	else:
		_go(h, to)

## Wolfe's blast into three or more enemy troops at once.
func _blow_wave(h: Unit, around: Array[Unit]) -> bool:
	for u in around:
		if u.kind == "troop" and u.team != h.team and u.pos.distance_to(h.pos) < Game.wide(h, "W"):
			if g._before(h, (u.pos - h.pos).angle(), Game.wide(h, "W"), Data.HEROES.wolfe.abilities.W.arc).filter(func(o): return o.kind == "troop").size() > 2:
				return g.use(h, "W", u.pos)
	return false

## Wolfe on his way out: the blast carries him off, the net and the claws hold them up, and the wolf leaps for home.
func _break_away(h: Unit, foe: Unit, fd: float, home: Vector2) -> bool:
	if h.form:
		return fd < 320 and g.ready(h, "E") and g.use(h, "E", h.pos) or g.ready(h, "Q") and g.use(h, "Q", h.pos + (home - h.pos).normalized() * Data.of(h).abilities.Q.range)
	if fd < Game.wide(h, "E") and g.ready(h, "E") and g.use(h, "E", foe.pos):
		return true
	return fd < 480 and g.ready(h, "W") and g.use(h, "W", foe.pos) or foe.slow_t < 0.3 and g.ready(h, "Q") and g.use(h, "Q", h.pos.lerp(foe.pos, 0.75))

## Ruthven trades health with whoever it pays most to trade with: when he is nearly done for, or when as much as can change hands does.
func _trade(h: Unit) -> bool:
	if not g.ready(h, "R"):
		return false
	var a: Dictionary = Data.of(h).abilities.R
	var most := g.num(h, "R", "trade")
	var b: Unit = null
	var best := 0.0
	for u in g.heroes:
		if u.team == h.team or u.dead or u.whirl or not g.makes_out(h, u) or not Game.better_off(u, h) or u.pos.distance_to(h.pos) > a.range - 10 or g.guards(u, h.pos) or g.walled(h.team, h.pos, u.pos):
			continue
		var n := minf(u.hp / u.max_hp - h.hp / h.max_hp, most) + (0.15 if u.hp / u.max_hp - most < 0.2 else 0.0)   # and it all but kills them
		if n > best:
			best = n
			b = u
	return b != null and best > (0.15 if h.hp < h.max_hp * 0.25 else most * 0.7) and g.use(h, "R", b.pos)

## Badly hurt, Ruthven does not run as long as somebody healthy is within his reach: he goes and takes their health instead, with a lunge if it is too far to walk.
func _claw_back(h: Unit, hpf: float) -> bool:
	if _trade(h):
		return true
	var A: Dictionary = Data.of(h).abilities
	var leaps: bool = g.ready(h, "Q") and h.mana >= A.Q.mana + A.R.mana
	var b: Unit = null
	var best := 0.3
	for u in g.heroes:
		if u.team == h.team or u.dead or u.whirl or not g.makes_out(h, u) or u.pos.distance_to(h.pos) > A.R.range + (A.Q.range if leaps else 120.0) or g.guards(u, h.pos) or g.walled(h.team, h.pos, u.pos):
			continue
		if g.near(u.pos, 900).any(func(s): return s.kind == "struct" and s.team != h.team and s.dmg > 0 and not s.dead and s.pos.distance_to(u.pos) < s.attack_range + 60):
			continue
		if u.hp / u.max_hp - hpf > best:
			best = u.hp / u.max_hp - hpf
			b = u
	if b == null:
		return false
	if not (leaps and b.pos.distance_to(h.pos) > A.R.range * 0.7 and g.use(h, "Q", b.pos)):
		_go(h, b.pos)
	return true

## Ruthven on guard, when somebody close is about to strike him, or something that would stop him is on its way.
func _parry(h: Unit, foe: Unit, fd: float, skill: Dictionary) -> bool:
	if not g.ready(h, "W") or g.rng.randf() > 0.35 + skill.dodge:
		return false
	for u in g.heroes:
		if u.team == h.team or u.dead or not g.makes_out(h, u):
			continue
		var d := u.pos.distance_to(h.pos)
		var strikes: bool = u.target == h and u.attack_range < 300 and d < 230 and (u.wind > 0 or u.atk_cd < 0.15)
		if strikes or u.cast and d < 700 and u.cast.t < 0.4 and (u.cast.lock == h or absf(angle_difference(u.cast.dir, (h.pos - u.pos).angle())) < 0.3):
			return g.use(h, "W", u.pos)
	return false

## Whether anyone else would catch what is thrown at `foe`.
func _in_the_way(h: Unit, foe: Unit, wide: float) -> bool:
	return g.near(h.pos.lerp(foe.pos, 0.5), h.pos.distance_to(foe.pos) / 2).any(func(u): return u != foe and u.team != h.team and u.kind != "struct" and Geometry2D.get_closest_point_to_segment(u.pos, h.pos, foe.pos).distance_to(u.pos) < u.r + wide)

## Whether enough enemy troops are close for a raised swordsman to be worth it.
func weak_wave(h: Unit, around: Array[Unit]) -> bool:
	return around.filter(func(u): return u.kind == "troop" and u.team == 1 - h.team and u.pos.distance_to(h.pos) < 680).size() >= 4

func _cast(h: Unit, foe: Unit, fd: float, brave: bool, covered: bool, skill: Dictionary) -> bool:
	var lead := func(sp: float, delay: float) -> Vector2:
		return foe.pos + foe.vel * (delay + g.turn_left(h, foe.pos) + fd / sp) * skill.aim + Vector2(g.rng.randf_range(-1, 1), g.rng.randf_range(-1, 1)) * skill.noise
	if h.sub == "jacques":
		if fd < 900 and (brave or fd < 350) and g.ready(h, "E") and g.use(h, "E", lead.call(1900.0, 0.2)):
			return true
		if fd < 1150 and g.ready(h, "Q") and g.use(h, "Q", lead.call(2100.0, 0.5)):
			return true
		if fd < 700 and g.ready(h, "W") and g.use(h, "W", foe.pos if foe.root > 0 or foe.stun > 0 else h.pos.lerp(foe.pos, 0.6)):
			return true
		return fd < 2900 and foe.hp < g.worth(h, "R") * 0.9 and g.ready(h, "R") and g.use(h, "R", foe.pos)
	if h.sub == "leshy":
		var friend := g.near(foe.pos, 420).any(func(u): return u.kind == "hero" and u.team == h.team and u != h)
		if fd < 800 and (friend or fd < 420 or foe.hp < foe.max_hp * 0.35) and g.ready(h, "E") and g.use(h, "E", lead.call(1450.0, 0.34)):
			return true
		return fd < 880 and h.mana > h.max_mana * 0.3 and g.ready(h, "Q") and g.use(h, "Q", lead.call(1350.0, 0.3))
	if h.sub == "condamne":
		var Q: Dictionary = Data.HEROES.condamne.abilities.Q
		var R: Dictionary = Data.HEROES.condamne.abilities.R
		var held := foe.root > 0.5 or foe.stun > 0.5 or foe.slow_t > 0.5
		var packed := g.near(foe.pos, R.w * 0.8).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		if fd < R.range + 150 and (packed > 1 or held or foe.hp < foe.max_hp * 0.45) and g.ready(h, "R") and g.use(h, "R", lead.call(1e6, (R.cast + Data.CONDAMNE.pyre_wait) * 0.7)):
			return true
		if fd < Q.range + 120 and h.mana > h.max_mana * 0.2 and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, Q.cast + Data.CONDAMNE.flight)):
			return true
		if fd < 470 and (brave or fd < 330) and (foe.fire or not g.ready(h, "Q")) and g.ready(h, "W") and g.use(h, "W", lead.call(Data.CONDAMNE.melt_speed, 0.3)):
			return true
		if fd < 420 and foe.attack_range < 300 and g.ready(h, "E") and g.use(h, "E", h.pos.lerp(foe.pos, 0.65)):  # keep the halberd off her
			return true
		return brave and fd > 350 and fd < 650 and foe.hp < foe.max_hp * 0.4 and g.ready(h, "E") and g.use(h, "E", foe.pos + (foe.pos - h.pos).normalized() * 90)
	if h.sub == "osman":
		if fd < 640 and not covered and (brave or h.fervor > 0.5) and foe.hp > foe.max_hp * 0.25 and g.ready(h, "R") and g.use(h, "R", h.pos.lerp(foe.pos, 0.6)):
			return true
		if fd < 680 and h.mana > h.max_mana * 0.2 and g.ready(h, "E") and g.use(h, "E", lead.call(1e6, 0.3)):
			return true
		return fd < 880 + Game.wide(h, "Q") * 0.5 and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, (0.4 + Data.OSMAN.rain) * 0.7))
	if h.sub == "corvino":
		var A: Dictionary = Data.HEROES.corvino.abilities
		var mates := g.near(foe.pos, Data.CORVINO.leap).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()  # foe is one of them
		if fd < 1200 and (mates > 1 and foe.hp < foe.max_hp * 0.8 or foe.hp < g.worth(h, "R") * 1.1) and g.ready(h, "R") and g.use(h, "R", lead.call(2100.0, A.R.cast * 0.8)):
			return true
		if fd < 410 and (brave or fd < 300) and g.ready(h, "E") and g.use(h, "E", lead.call(1e6, A.E.cast)):
			return true
		if fd < 860 and h.mana > h.max_mana * 0.2 and g.ready(h, "Q") and g.use(h, "Q", lead.call(2000.0, A.Q.cast)):
			return true
		if fd < 1250 and h.mana > h.max_mana * 0.5 and g.ready(h, "Q"):  # too far off, but a troop in front of them will do to bounce it
			for u in g.near(h.pos, 820):
				if u.kind == "troop" and u.team != h.team and u.pos.distance_to(foe.pos) < Data.CORVINO.behind and absf(angle_difference((u.pos - h.pos).angle(), (foe.pos - u.pos).angle())) < Data.CORVINO.spread * 0.8 and g.use(h, "Q", u.pos):
					return true
		# smoke on whoever shoots from afar, and on someone who would get away
		return fd < 720 and h.mana > h.max_mana * 0.35 and (h.combat > 3 and foe.attack_range > 300 or brave and foe.hp < foe.max_hp * 0.5) and g.ready(h, "W") and g.use(h, "W", lead.call(1e6, (A.W.cast + Data.CORVINO.flight) * 0.7))
	if h.sub == "kalthoff":
		var A: Dictionary = Data.HEROES.kalthoff.abilities
		var guns := g.turrets(h).filter(func(u): return u.pos.distance_to(foe.pos) < Data.TURRET.range and u.rise <= 0).size()
		if not covered and fd < h.attack_range + 40 and (brave or h.hp < h.max_hp * 0.55) and foe.hp > foe.max_hp * 0.2 and (guns > 0 or h.ranks.W == 0 or not g.ready(h, "W")) and g.ready(h, "R") and g.use(h, "R", h.pos):
			return true
		if fd < 330 and foe.attack_range < 300 and g.ready(h, "E") and g.use(h, "E", _keg_at(h, foe, skill, false)):  # off him
			return true
		if fd < 820 and (brave or fd < h.attack_range) and h.mana > h.max_mana * 0.25 and g.ready(h, "W") and _turret(h, foe.pos):
			return true
		if not covered and fd - foe.r < A.Q.range and g.ready(h, "Q") and g.use(h, "Q", foe.pos):
			return true
		var packed := g.near(foe.pos, A.E.w * 0.9).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		var flees: bool = brave and foe.vel.length() > 60 and foe.vel.dot(foe.pos - h.pos) > 0
		return fd < A.E.range + 60 and (packed > 1 or flees or foe.hp < g.worth(h, "E") * 1.1 or h.mana > h.max_mana * 0.5) and g.ready(h, "E") and g.use(h, "E", _keg_at(h, foe, skill, flees))
	if h.sub == "swan":
		var A: Dictionary = Data.HEROES.swan.abilities
		if not covered and fd < A.Q.range + foe.r and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, A.Q.cast)):
			return true
		var friends := g.near(h.pos, 700).filter(func(u): return u.kind == "hero" and u.team == h.team and u != h)
		if not covered and brave and friends and fd < 560 and foe.hp < foe.max_hp * 0.5 and foe.hp > foe.max_hp * 0.15 and g.ready(h, "R") and g.use(h, "R", foe.pos):  # nowhere left to run
			return true
		var pressed: bool = h.combat > 4 and h.hp < h.max_hp * 0.7 or friends.any(func(u): return u.combat > 4 and u.hp < u.max_hp * 0.6 and absf(angle_difference((foe.pos - h.pos).angle(), (h.pos - u.pos).angle())) < 1.0)
		return fd > 200 and fd < 900 and foe.hp > foe.max_hp * 0.25 and pressed and g.ready(h, "W") and g.use(h, "W", foe.pos)
	if h.sub == "greenman":
		var A: Dictionary = Data.HEROES.greenman.abilities
		if fd < A.E.w - 20 and foe.stun < 0.3 and g.ready(h, "E") and g.use(h, "E", h.pos):
			return true
		if not covered and fd < A.W.range and (fd > 260 and (brave or foe.hp < foe.max_hp * 0.35) or h.hp < h.max_hp * 0.6 and (brave or fd < 260)) and g.ready(h, "W") and not _in_the_way(h, foe, A.W.w / 2) and g.use(h, "W", lead.call(Data.GREENMAN.vine_speed, A.W.cast)):
			return true
		return fd < A.Q.range + 80 and h.mana > h.max_mana * 0.2 and foe.slow_t < 0.5 and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, A.Q.cast + 0.15))
	if h.sub == "golem":
		var A: Dictionary = Data.of(h).abilities
		var many := g.near(h.pos, A.R.w).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		if not covered and fd < A.R.w - 60 and brave and (many > 1 or foe.hp < foe.max_hp * 0.7 and foe.hp > foe.max_hp * 0.12) and g.ready(h, "R") and g.use(h, "R", h.pos):
			return true
		if not covered and fd < A.W.range + foe.r - 20 and foe.stun < 0.3 and g.ready(h, "W") and g.use(h, "W", lead.call(1e6, A.W.cast)):
			return true
		if fd < A.E.range and h.mana > h.max_mana * 0.2 and foe.stun < 0.6 and g.ready(h, "E") and g.use(h, "E", lead.call(Data.GOLEM.roll, A.E.cast)):
			return true
		return not covered and fd > 230 and fd < A.Q.range + 80 and (brave or foe.hp < foe.max_hp * 0.35) and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, (A.Q.cast + Data.GOLEM.leap_time) * 0.8))
	if h.sub == "wolfe":
		var A: Dictionary = Data.of(h).abilities
		var many := g.near(h.pos, 500).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		if h.form:
			if fd < A.W.range + foe.r and g.ready(h, "W") and g.use(h, "W", foe.pos):
				return true
			if not covered and fd > 220 and fd < A.Q.range + 60 and (brave or foe.hp < foe.max_hp * 0.35) and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, A.Q.cast + Data.WOLFE.leap_time)):
				return true
			return fd < Game.wide(h, "E") - 40 and (many > 1 or foe.cast or fd > h.attack_range + 90) and g.ready(h, "E") and g.use(h, "E", h.pos)
		if not covered and brave and fd < 620 and foe.hp > foe.max_hp * 0.15 and (foe.hp < foe.max_hp * 0.8 or many > 1) and g.ready(h, "R") and g.use(h, "R", h.pos):
			return true
		if fd < A.E.range and g.ready(h, "E") and g.use(h, "E", foe.pos):  # off him
			return true
		if fd < A.Q.range + 60 and h.mana > h.max_mana * 0.25 and foe.slow_t < 0.5 and g.ready(h, "Q") and g.use(h, "Q", lead.call(1e6, A.Q.cast + Data.WOLFE.flight)):
			return true
		return fd < A.W.range - 30 and g.ready(h, "W") and g.use(h, "W", lead.call(1e6, A.W.cast))
	if h.sub == "jacinto":
		var A: Dictionary = Data.HEROES.jacinto.abilities
		var order := lead.call(Data.JACINTO.voice, A.E.cast) as Vector2
		var near_by := g.near(foe.pos, A.R.w * 0.85).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		if foe.cast and foe.mute <= 0 and fd < A.E.range - 30 and g.ready(h, "E") and g.use(h, "E", order):  # before they have finished
			return true
		if not covered and brave and fd < A.R.range and foe.mute <= 0.3 and (near_by > 1 or foe.hp > foe.max_hp * 0.3 and foe.hp < foe.max_hp * 0.75) and g.ready(h, "R") and g.use(h, "R", lead.call(1e6, A.R.cast * 0.6)):
			return true
		if fd < 900 and g.ready(h, "Q") and g.use(h, "Q", lead.call(2000.0, A.Q.cast)):
			return true
		if fd < 860 and foe.mana > foe.max_mana * 0.15 and h.mana > h.max_mana * 0.25 and g.ready(h, "W") and g.use(h, "W", lead.call(1800.0, A.W.cast)):
			return true
		return fd < A.E.range - 40 and foe.mute <= 0 and (brave or fd < 320) and h.mana > h.max_mana * 0.2 and g.ready(h, "E") and g.use(h, "E", order)
	if h.sub == "ruthven":
		var A: Dictionary = Data.of(h).abilities
		if _trade(h) or _parry(h, foe, fd, skill):
			return true
		if covered:
			return false
		var ends: bool = foe.hp < foe.max_hp * 0.35
		var side := func(team: int) -> int: return g.near(foe.pos, 750).filter(func(u): return u.kind == "hero" and u.team == team and (u.team == h.team or g.sees(h.team, u))).size()
		var fresh: bool = h.hp > h.max_hp * 0.55 and h.mana > h.max_mana * 0.4 and side.call(1 - h.team) <= maxi(1, side.call(h.team))   # a quarrel costs him little when nobody else joins in, he drinks most of it back
		if fd < A.E.range - 40 and (brave or ends or fresh) and h.duel.is_empty() and g.ready(h, "E") and g.use(h, "E", lead.call(Data.RUTHVEN.flight, A.E.cast)):
			return true
		return fd < A.Q.range + foe.r and (brave or ends or fresh and (h.duel or fd < 300)) and g.ready(h, "Q") and g.use(h, "Q", lead.call(Data.RUTHVEN.lunge, A.Q.cast))
	if covered:
		return false
	if h.sub == "kratt":
		if h.veil > 0 and fd > 480:
			return false  # not yet: the closer he is, the surer the wind
		var many := g.near(h.pos, 420).filter(func(u): return u.kind == "hero" and u.team != h.team and g.sees(h.team, u)).size()
		if fd < 330 and brave and (many > 1 or foe.hp < foe.max_hp * 0.75 or h.hp < h.max_hp * 0.5) and g.ready(h, "R") and g.use(h, "R", h.pos):
			return true
		if fd < 325 and g.ready(h, "Q") and g.use(h, "Q", lead.call(4000.0, 0.34)):
			return true
		if fd < 760 and fd > 230 and (brave or h.hp > h.max_hp * 0.5) and g.ready(h, "E") and g.use(h, "E", lead.call(1500.0, 0.38)):
			return true
		return fd < 2200 and fd > 650 and h.combat <= 3 and brave and h.veil <= 0 and g.ready(h, "E") and h.mana > 140 and g.ready(h, "W") and g.use(h, "W", h.pos)
	if fd < 270 and g.ready(h, "Q") and g.use(h, "Q", foe.pos):
		return true
	if fd < 600 and fd > 170 and brave and g.ready(h, "E") and g.use(h, "E", lead.call(1000.0, 0.18)):
		return true
	return fd < 600 and brave and g.ready(h, "R") and g.use(h, "R", h.pos)
