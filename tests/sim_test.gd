extends SceneTree
## Bot against bot without a window: godot --headless -s tests/sim_test.gd -- [heroes per side] [matches] [minutes] [first seed]

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var size := int(a[0]) if a.size() > 0 else 1
	for m in int(a[1]) if a.size() > 1 else 1:
		m += int(a[3]) - 1 if a.size() > 3 else 0
		var list := []
		var sides := Game.line_up(Data.HEROES.keys()[m % Data.HEROES.size()], size, m / Data.HEROES.size())  # the same sides the game itself puts together
		for team in 2:
			for i in size:
				list.append({ id = sides[(team + m) % 2][i], team = team, bot = "normal", post = Game.posts(team, size)[i] })
		var t0 := Time.get_ticks_msec()
		var g := Game.new(list, m + 1)
		var t1 := Time.get_ticks_msec()
		var log := []
		var peak := 0
		while g.winner < 0 and g.t < 60 * (float(a[2]) if a.size() > 2 else 45.0):
			g.step()
			peak = maxi(peak, g.units.size())
			for e in g.events:
				if e.k == "fall":
					log.append("%d:%s%d@%d" % [e.team, e.sub, e.lane, g.t / 60])
			g.events.clear()
		var wall := Time.get_ticks_msec() - t1
		print("match %d: winner %d at %.1f min, setup %d ms, %.2f ms per tick, peak units %d" % [m, g.winner, g.t / 60, t1 - t0, float(wall) / g.tick, peak])
		print("  ", " ".join(log))
		for h in g.heroes:
			print("  %s team %d lvl %d %s k%d d%d a%d denies %d landed %d/%d healed %d earned %d at %s" % [h.name, h.team, h.level, h.ranks.values(), h.kills, h.deaths, h.assists, h.denies, h.landed, h.thrown, h.healed, h.earned, h.pos.round()])
			print("    %d health, %d attack damage, %.2f attacks a second, +%d%% abilities. Bought %s" % [h.max_hp, h.dmg, h.rate, roundi(h.power * 100 - 100), ", ".join((h.items + [h.boots]).filter(func(i): return i != "").map(func(i): return Data.ITEMS[i].name))])
	quit()
