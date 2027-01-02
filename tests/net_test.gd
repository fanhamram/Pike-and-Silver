extends SceneTree
## Whether somebody who joined sees the same match as the host: godot --headless -s tests/net_test.gd -- [minutes] [the hero who leads the first side]
## The host's news goes through bytes, as it would on the way to another computer, but without a network.

var failed := 0
var strayed := {}   ## "side shot" of every shot that flew after somebody that side could not see, if only for a while. There it goes where they were last seen, and it may still be behind when they come back into sight

func _at(p: Dictionary) -> Unit:
	return p.get("homing", p.get("lock", p.get("hop")))

## Fired at somebody who fell in the same moment. The host takes it out next, so nobody else hears of it.
func _goes_nowhere(p: Dictionary) -> bool:
	return _at(p) != null and _at(p).dead

func ok(what: String, pass_: bool, detail: Variant = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func list_of(pick: String, size: int) -> Array:
	var both := Game.line_up(pick, size, 3)
	var out := []
	for team in 2:
		for i in size:
			out.append({ id = both[team][i], team = team, bot = "normal", post = Game.posts(team, size)[i] })
	return out

## What differs between what the host has and what the other side was told, for everything that side can see.
func differs(g: Game, m: Mirror, team: int) -> Array[String]:
	var out: Array[String] = []
	var c := m.g
	for u in g.units:
		var o: Unit = m.units.get(u.id)
		if not g.sees(team, u):
			if o and c.sees(team, o):
				out.append("%s %d shows but is out of sight" % [u.sub, u.id])
			continue
		if o == null:
			out.append("%s %d is missing" % [u.sub, u.id])
			continue
		if not c.sees(team, o):
			out.append("%s %d does not show" % [u.sub, u.id])
		if not u.dead and o.pos.distance_to(u.pos) > 0.3:
			out.append("%s %d is %.1f off" % [u.sub, u.id, o.pos.distance_to(u.pos)])
		for i in Feed.fields.size() if u.kind == "hero" else Feed.plain:
			var why := unlike(u.get(Feed.fields[i]), o.get(Feed.fields[i]))
			if why:
				out.append("%s %d %s: %s" % [u.sub, u.id, Feed.fields[i], why])
	for o in c.units:
		if not g.units.any(func(u): return u.id == o.id):
			out.append("%s %d is long gone" % [o.sub, o.id])
	var theirs := g.zones.filter(func(z): return not Feed.trap_hidden(z, team))
	if theirs.size() != c.zones.size():
		out.append("%d zones, not %d" % [c.zones.size(), theirs.size()])
	else:
		for z in theirs:
			var has: Dictionary = Feed._clean(z)
			if z.get("host") and not g.sees(team, z.host) and m.zones.has(z.id):  # carried by someone out of sight, where it does not show
				has.pos = m.zones[z.id].pos
			var why := unlike(has, m.zones.get(z.id))
			if why:
				out.append("zone %s: %s" % [z.look, why])
	var flying := g.projs.filter(func(p): return m.shots.has(p.nr) or not _goes_nowhere(p))
	if flying.size() != c.projs.size():
		out.append("%d shots, not %d" % [c.projs.size(), flying.size()])
	for p in g.projs:
		if not strayed.has("%d %d" % [team, p.nr]) and m.shots.has(p.nr) and m.shots[p.nr].pos.distance_to(p.pos) > 40:
			out.append("shot %s is %.1f off" % [p.look, m.shots[p.nr].pos.distance_to(p.pos)])
	for k in Feed.SHARED:
		if g.get(k) != c.get(k) and not (g.get(k) is float and absf(g.get(k) - c.get(k)) < 0.1):
			out.append(k)
	return out

func unlike(a: Variant, b: Variant) -> String:
	if a is Unit:
		return "" if b is Unit and b.id == a.id or a.dead else "%s not %s" % [b, a.id]
	if a is float and b is float:
		return "" if absf(a - b) <= 0.045 + 0.0045 * absf(a) else "%s not %s" % [b, a]
	if a is Vector2 and b is Vector2:
		return "" if a.distance_to(b) < 30 else "%s not %s" % [b, a]
	if a is Dictionary and b is Dictionary:
		for k in a:
			if k in Feed.NOTES:
				continue
			if not b.has(k):
				return "no " + str(k)
			var why := unlike(a[k], b[k])
			if why:
				return str(k) + " " + why
		return "" if Feed._clean(a).size() == b.size() else "%d keys, not %d" % [b.size(), a.size()]
	if a is Array and b is Array:
		return "" if a.size() == b.size() else "%d in the list, not %d" % [b.size(), a.size()]
	return "" if typeof(a) == typeof(b) and a == b else "%s not %s" % [b, a]

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var minutes := float(args[0]) if args else 4.0
	var list := list_of(args[1] if args.size() > 1 else "jacques", 6)
	var g := Game.new(list, 11)
	var feed := Feed.new(g)
	var mirrors := [Mirror.new(Game.new(list, 1)), Mirror.new(Game.new(list, 1))]
	var bytes := [0, 0]
	var most := 0
	var spent := [0, 0, 0]
	var wrong := {}
	var events := {}
	var astray := 0
	var late: Mirror = null
	var before := {}
	for h in g.heroes:  # far enough on for everyone's ultimate
		g.pay(h, 6000)
	g.next_serpent = 10.0   # early, so that it is fought within this short match
	g.next_urn = 5.0        # and the golden urn is carried
	g.next_storm = 20.0     # and it rains
	while g.t < minutes * 60 and g.winner < 0:
		var a := Time.get_ticks_usec()
		g.step()
		var b := Time.get_ticks_usec()
		spent[0] += b - a
		if g.tick == 2400:  # somebody new comes in on the second side
			feed.start_over(1)
			late = Mirror.new(Game.new(list, 1))
		for team in 2:
			var me: Unit = g.heroes[team * 6]
			a = Time.get_ticks_usec()
			var said := feed.for_one(feed.news(team, 0), me, me.pos)
			var moved := feed.moves(team, me, me.pos)
			b = Time.get_ticks_usec()
			spent[1] += b - a
			for p in g.projs:
				if _at(p) and not g.sees(team, _at(p)):
					strayed["%d %d" % [team, p.nr]] = true
			bytes[0] += said.size()
			bytes[1] += moved.size()
			if g.tick > 1:
				most = maxi(most, said.size())
			for m: Mirror in [mirrors[team], late if team == 1 else null]:
				if m:
					m.hear(said)
					m.move(feed.moves(team, me, me.pos))
					m.behind = 0
					a = Time.get_ticks_usec()
					m.step()
					spent[2] += Time.get_ticks_usec() - a
					astray += m.g.projs.filter(func(p): return _at(p) == null and (p.has("homing") or p.has("lock") or p.has("hop"))).size()
					if g.tick % 15 < 4 and g.tick > 30:
						# the far away ones are told of more seldom: here only what the packet was about is compared
						for u in g.units:
							var o: Unit = m.units.get(u.id)
							if o and not Feed._close(u.pos, me, me.pos) and o.pos.distance_to(u.pos) < 130:
								o.pos = u.pos
						for p in g.projs:
							if m.shots.has(p.nr) and not Feed._close(p.pos, me, me.pos):  # and the shots that follow them
								m.shots[p.nr].pos = p.pos
						var now := {}
						for d in differs(g, m, team):
							now[d.get_slice(":", 0) if ":" in d else " ".join(d.split(" ").slice(0, 2)) + (" off" if d.ends_with("off") else "")] = d
						if g.tick % 15 > 0:  # only what stays wrong for four ticks counts, for some things are told a moment later
							for k in now.keys():
								if not before[m].has(k):
									now.erase(k)
						before[m] = now
						if g.tick % 15 == 3:
							for k in now:
								if wrong.size() < 30:
									var key := "%s side %d%s" % [now[k], team, " late" if m == late else ""]
									wrong[key] = wrong.get(key, 0) + 1
					for e in m.g.events:
						events[e.k] = events.get(e.k, 0) + 1
					m.g.events.clear()
		g.events.clear()
	for k in wrong:
		print("      ", k, "  x", wrong[k])
	ok("whoever joined sees what the host sees", wrong.is_empty(), "%d ticks" % g.tick)
	ok("and hears what happens", events.has("hit") and events.has("atk") and events.has("coin") and events.has("use"), events)
	ok("no shot flies at somebody they have never heard of", astray == 0, astray)
	var per := float(g.tick) * 2
	print("      a player gets %.1f kB a second of news and %.1f of moves, at most %d bytes in one tick" % [bytes[0] / per * 30 / 1000, bytes[1] / per * 30 / 1000, most])
	print("      per tick: the match %.2f ms, telling one side %.2f ms, listening %.2f ms" % [spent[0] / 1000.0 / g.tick, spent[1] / 1000.0 / per, spent[2] / 1000.0 / per])
	print("\n%d failed" % failed)
	quit(failed)
