extends SceneTree
## Checks that accounts keep what was done, on a disk of their own: godot --headless -s tests/accounts_test.gd

const WHERE := "user://accounts_test"
var failed := 0

func ok(what: String, pass_: bool, detail = "") -> void:
	if not pass_:
		failed += 1
	print("%s  %s %s" % ["ok  " if pass_ else "FAIL", what, detail])

func wipe() -> void:
	if DirAccess.dir_exists_absolute(WHERE):
		for f in DirAccess.get_files_at(WHERE):
			DirAccess.remove_absolute(WHERE.path_join(f))

func a_match(more := {}) -> Dictionary:
	return { hero = "swan", won = true, time = 1200.0, level = 14.0, kills = 5.0, deaths = 2.0, assists = 7.0, denies = 10.0, healed = 900.0, landed = 30.0, thrown = 50.0, earned = 9000.0, size = 6, skill = "normal", lane = 1 }.merged(more, true)

func _init() -> void:
	Accounts.now()
	ok("a test leaves real accounts alone", not Accounts.saving)
	Accounts.folder = WHERE
	Accounts.saving = true
	wipe()
	again()

	ok("nobody has an account at first", Accounts.guest() and Accounts.all().is_empty())
	var got := Accounts.record(a_match())
	ok("a guest's match counts for now", Accounts.now().matches.size() == 1 and got.xp > 0, got.xp)
	ok("and nothing of it is on the disk", Accounts._list().is_empty())
	ok("a name is needed", not Accounts.create("   ", "swan") and Accounts.trouble != "")
	ok("an account is made", Accounts.create("  Jan \n  Zizka ", "swan") and Accounts.title_name() == "Jan Zizka", Accounts.title_name())
	ok("with the guest's match in it", Accounts.total(Accounts.now(), "played") == 1)
	var jan: String = Accounts.now().id
	ok("the same name is not taken twice", not Accounts.create("jan zizka", "leshy") and Accounts.now().id == jan)

	Accounts.wear("swan", "gilded")
	Accounts.set_likes({ hero = "kratt", size = 4, mute = true })
	Accounts.record(a_match({ hero = "kratt", won = false, kills = 21.0 }))
	again()
	ok("everything is there after the game was closed", Accounts.title_name() == "Jan Zizka" and Accounts.total(Accounts.now(), "played") == 2 and Accounts.total(Accounts.now(), "won") == 1)
	ok("the skin too", Accounts.skin("swan") == "gilded" and Accounts.skin("kratt") == "")
	ok("and the settings, as whole numbers", Accounts.like("hero", "") == "kratt" and Accounts.like("size", 6) is int and Accounts.like("size", 6) == 4 and Accounts.like("mute", false) == true)
	ok("a setting of the wrong kind is not used", Accounts.like("hero", 3) == 3)
	ok("the newest match comes first", Accounts.now().matches[0].hero == "kratt" and Accounts.now().matches[0].id != Accounts.now().matches[1].id)
	ok("each hero has numbers of its own", Accounts.now().heroes.swan.kills == 5 and Accounts.now().heroes.kratt.most_kills == 21)

	var f: Dictionary = Accounts.now().feats
	ok("feats were earned", f.has("won1") and f.has("kills20") and not f.has("won10") and not f.has("deathless"), f.keys())
	var all := 0.0
	for m in Accounts.now().matches:
		all += m.xp
	for k in f:
		all += Feats.LIST[k].xp
	ok("the experience is what the matches, feats and orders add up to", is_zero_approx(fmod(Accounts.now().xp - all, Orders.XP)) and Accounts.now().xp >= all, [all, Accounts.now().xp])
	ok("a feat is earned only once", not "won1" in Accounts.record(a_match()).feats)
	Accounts.set_title("won1")
	ok("its title can be worn", Accounts.now().title == "won1")
	Accounts.set_title("won50")
	ok("one not earned cannot", Accounts.now().title == "")
	ok("a flawless win, single combat and a good aim", ["deathless", "duel", "aim", "hard"].all(func(x): return Feats.done(x, Accounts.now(), a_match({ deaths = 0.0, size = 1, landed = 35.0, skill = "hard" }))))
	ok("but not when it was lost", not Feats.done("deathless", Accounts.now(), a_match({ deaths = 0.0, won = false })))
	for k in Feats.LIST:
		Feats.done(k, Accounts.now(), Accounts.MATCH)  # every one of them can be worked out

	# orders
	var mine := func(l: Array):
		Accounts._change(func(a): a.orders = l.duplicate(true))
	var few := { kind = "kill_as", n = 9.0, have = 0.0, hero = "swan", lane = -1.0 }
	var road := { kind = "win_lane", n = 1.0, have = 0.0, hero = "", lane = 3.0 }
	var far := { kind = "earn", n = 30000.0, have = 0.0, hero = "", lane = -1.0 }
	mine.call([few, road, far])
	var g1 := Accounts.record(a_match({ kills = 5.0, earned = 9000.0 }))
	ok("orders count a match that fits them", g1.orders.is_empty() and Accounts.orders()[0].have == 5 and Accounts.orders()[1].have == 0 and Accounts.orders()[2].have == 9000)
	Accounts.record(a_match({ hero = "leshy", kills = 5.0 }))
	ok("but not with another hero", Accounts.orders()[0].have == 5)
	var xp: float = Accounts.now().xp
	g1 = Accounts.record(a_match({ kills = 5.0, lane = 3 }))
	ok("one that is done pays and is replaced", g1.orders.size() == 2 and Accounts.now().xp == xp + g1.xp + 2 * Orders.XP and Accounts.orders().size() == 3, Accounts.orders())
	ok("the third goes on", Accounts.orders()[2].kind == "earn" and Accounts.orders()[2].have == 27000)
	Accounts.swap_order(2)
	ok("and can be swapped", Accounts.orders()[2].kind != "earn" or Accounts.orders()[2].have == 0)
	mine.call([few, { kind = "gone" }, { kind = "win_as", n = 1.0, have = 0.0, hero = "nobody", lane = -1.0 }, 4])
	ok("orders that no longer make sense are replaced", Accounts.orders().size() == 3 and Accounts.orders()[0].kind == "kill_as" and Accounts.orders().all(Orders.good))
	var odd := 0
	for i in 400:
		var l := []
		for n in Orders.MANY:
			l.append(Orders.draw(l))
		if not l.all(Orders.good) or l[0].kind == l[1].kind or l[1].kind == l[2].kind or l[0].kind == l[2].kind or l.filter(func(o): return o.hero != "").size() > 1 or l.any(func(o): return "%" in Orders.text(o)):
			odd += 1
	ok("every order drawn is sound, no two are alike, and one at most asks for a hero", odd == 0, odd)

	ok("levels begin at 1", Accounts.level(0).level == 1 and Accounts.level(499).level == 1 and Accounts.level(500).level == 2 and Accounts.level(1099).level == 2 and Accounts.level(1100).level == 3)
	ok("ranks and mastery", Accounts.rank(1) == "Recruit" and Accounts.rank(4) == "Pikeman" and Accounts.rank(99) == "General" and Accounts.mastery(0).level == 1 and Accounts.mastery(1e6) == { level = 10, share = 1.0 })
	ok("hard is worth more than easy", Accounts.record(a_match({ skill = "hard" })).xp > Accounts.record(a_match({ skill = "easy" })).xp)
	for i in 50:
		Accounts.record(a_match())
	ok("only the last matches are kept one by one", Accounts.now().matches.size() == Accounts.KEPT and Accounts.total(Accounts.now(), "played") == 58, Accounts.total(Accounts.now(), "played"))

	# a second window of the game, with the same account
	var here := Accounts._now.duplicate(true)
	Accounts.record(a_match())
	Accounts._now = here
	Accounts.record(a_match())
	ok("two windows do not undo each other's matches", Accounts.total(Accounts.now(), "played") == 60)

	# damage
	var file := Accounts._path(jan)
	FileAccess.open(file, FileAccess.WRITE).store_string("{ \"name\": \"Ja")
	again()
	ok("a damaged file is replaced by the copy before it", Accounts.title_name() == "Jan Zizka" and Accounts.total(Accounts.now(), "played") == 59)
	Accounts.record(a_match())
	again()
	ok("and is whole again after the next match", Accounts.total(Accounts.now(), "played") == 60 and JSON.parse_string(FileAccess.get_file_as_string(file)) is Dictionary)
	FileAccess.open(file, FileAccess.WRITE).store_string(JSON.stringify({ name = "Jan Zizka", xp = "lots", heroes = { swan = 3, kratt = { won = 2 } }, matches = [7, { hero = "swan" }], later = "kept" }))
	again()
	ok("odd contents are put right", Accounts.now().xp == 0.0 and Accounts.now().heroes.keys() == ["kratt"] and Accounts.now().heroes.kratt.kills == 0 and Accounts.now().matches.size() == 1)
	Accounts.record(a_match())
	ok("and what a newer version put there stays", Accounts.now().later == "kept")

	ok("a second account starts from nothing", Accounts.create("Ana", "leshy") and Accounts.now().xp == 0 and Accounts.all().size() == 2 and Accounts.skin("swan") == "")
	ok("they can be renamed, but not to each other", Accounts.rename("Anna") and not Accounts.rename("JAN ZIZKA") and Accounts.title_name() == "Anna")
	ok("and swapped", Accounts.choose(jan) and Accounts.title_name() == "Jan Zizka")
	again()
	ok("the last one used comes back", Accounts.title_name() == "Jan Zizka")
	Accounts.leave()
	again()
	ok("or nobody, if a guest played last", Accounts.guest() and Accounts.all().size() == 2)
	Accounts.remove(jan)
	ok("one can be deleted, and the other stays", Accounts.all().map(func(a): return a.name) == ["Anna"])
	Accounts.remove("../../project")
	ok("an id from elsewhere deletes nothing", Accounts.all().size() == 1)
	wipe()
	DirAccess.remove_absolute(WHERE)
	FileAccess.open(WHERE, FileAccess.WRITE).store_string("in the way")
	Accounts.leave()
	ok("a disk that cannot be written says so", not Accounts.create("Nobody", "swan") and Accounts.trouble.begins_with("Your progress could not be saved") and Accounts.guest(), Accounts.trouble)
	DirAccess.remove_absolute(WHERE)
	print("%d failed" % failed if failed else "all passed")
	quit(1 if failed else 0)

## As if the game were closed and opened again.
func again() -> void:
	Accounts._now = {}
	Accounts.now()
