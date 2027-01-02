class_name Accounts
## Who is playing and everything they have done, kept on this computer: one file for each account in `user://accounts`.
## There are no passwords, and nothing leaves the computer. Somebody without an account plays as a guest: all of this works for them too,
## but only until the game closes, and an account they make takes over what they did.
## Every account has an id of its own and every match in it too, so an online service could later tell them apart and put them together.
## Only `_read`, `_write`, `_list` and `remove` touch the disk, so that is what such a service would stand behind.

const VERSION := 1
const NAME := 16              ## letters in a name
const KEPT := 40              ## matches remembered one by one. The totals count all of them
## A new account, and what anything missing from a saved one becomes.
const NEW := { version = VERSION, id = "", name = "", crest = "", title = "", made = 0.0, xp = 0.0, heroes = {}, feats = {}, lanes = {}, matches = [], orders = [], likes = {}, skins = {} }
const HERO := { xp = 0.0, played = 0.0, won = 0.0, kills = 0.0, deaths = 0.0, assists = 0.0, denies = 0.0, healed = 0.0, landed = 0.0, thrown = 0.0, earned = 0.0, time = 0.0, most_kills = 0.0 }
const MATCH := { id = "", at = 0.0, hero = "", won = false, time = 0.0, level = 1.0, kills = 0.0, deaths = 0.0, assists = 0.0, denies = 0.0, healed = 0.0, landed = 0.0, thrown = 0.0, earned = 0.0, size = 6.0, skill = "normal", lane = 0.0, friends = false, xp = 0.0 }

## Experience from one match. The whole is multiplied by how good the computer players were.
const XP := { minute = 10.0, minutes_most = 45.0, won = 150.0, kill = 12.0, assist = 8.0, deny = 1.0, landed = 0.5 }
const SKILL := { easy = 0.75, normal = 1.0, hard = 1.25 }
## Ranks of foot soldiers, and the level each begins at.
const RANKS := { 1: "Recruit", 3: "Pikeman", 5: "Musketeer", 8: "Corporal", 11: "Sergeant", 15: "Ensign", 20: "Lieutenant", 25: "Captain", 30: "Sergeant-Major", 40: "Colonel", 50: "General" }
## What it takes with one hero to reach each step of mastery.
const MASTERY := [0, 500, 1200, 2200, 3500, 5000, 7000, 9500, 12500, 16000]

static var folder := "user://accounts"
## False while a test or a picture runs (started with -s), so that it leaves real accounts alone.
static var saving := not ("-s" in OS.get_cmdline_args() or "--script" in OS.get_cmdline_args())
static var trouble := ""      ## why something could not be kept, for the screen
static var _now := {}

## The account in use. Change it only through the functions below, which also save it.
static func now() -> Dictionary:
	if _now.is_empty():
		_now = NEW.duplicate(true)
		if saving:
			var last := FileAccess.get_file_as_string(folder.path_join("last"))
			if last.is_valid_hex_number():
				var a := _read(last)
				if a:
					_now = a
	return _now

static func guest() -> bool:
	return now().id == ""

## The name of whoever is playing, or "" for a guest.
static func title_name() -> String:
	return now().name

## What the hero wears: the id of a skin, or "" for the usual look.
static func skin(hero: String) -> String:
	var s = now().skins.get(hero, "")
	return s if s is String else ""

static func wear(hero: String, which: String) -> void:
	_change(func(a): a.skins[hero] = which)

## Settings that stay as they were left: the hero, the lane and so on.
static func like(what: String, otherwise):
	var v = now().likes.get(what, otherwise)
	if otherwise is int and v is float:  # every number comes back from a file with a decimal point
		return int(v)
	return v if typeof(v) == typeof(otherwise) else otherwise

static func set_likes(all: Dictionary) -> void:
	_change(func(a): a.likes.merge(all, true))

# ---------------------------------------------------------------- choosing and changing accounts

## Every account on this computer, the one played last first.
static func all() -> Array[Dictionary]:
	now()
	var out: Array[Dictionary] = []
	for id in _list():
		var a := _read(id)
		if a:
			out.append(a)
	out.sort_custom(func(a, b): return _last_seen(a) > _last_seen(b))
	return out

static func _last_seen(a: Dictionary) -> float:
	return a.matches[0].at if a.matches else a.made

static func choose(id: String) -> bool:
	var a := _read(id)
	if a.is_empty():
		trouble = "That account could not be read."
		return false
	_now = a
	_put("last", id)
	return true

## Nobody in particular: nothing is saved from here on.
static func leave() -> void:
	_now = NEW.duplicate(true)
	_put("last", "")

## Without the spaces and odd characters somebody might paste in.
static func tidy(s: String) -> String:
	var out := ""
	for c in s:
		if c.unicode_at(0) >= 32 and c.unicode_at(0) != 127:
			out += c
	while "  " in out:
		out = out.replace("  ", " ")
	return out.strip_edges().left(NAME).strip_edges()

## Why a name will not do, or "".
static func why_not(s: String, but := "") -> String:
	var n := tidy(s)
	if n == "":
		return "Type a name first."
	for a in all():
		if a.id != but and a.name.to_lower() == n.to_lower():
			return "There is already an account called %s." % a.name
	return ""

## Makes an account and plays on as it. What a guest did since the game opened goes along.
static func create(name: String, crest: String) -> bool:
	trouble = why_not(name)
	if trouble:
		return false
	var a := now().duplicate(true) if guest() else NEW.merged({ likes = now().likes }, true).duplicate(true)
	a.id = _new_id()
	a.name = tidy(name)
	a.crest = crest
	a.made = Time.get_unix_time_from_system()
	if not _write(a):
		return false
	_now = a
	_put("last", a.id)
	return true

static func rename(name: String) -> bool:
	trouble = why_not(name, now().id)
	if trouble:
		return false
	return _change(func(a): a.name = tidy(name))

static func set_crest(hero: String) -> bool:
	return _change(func(a): a.crest = hero)

## Wears the title of a feat already earned, or none.
static func set_title(feat: String) -> bool:
	return _change(func(a): a.title = feat if a.feats.has(feat) else "")

## Deletes an account for good.
static func remove(id: String) -> void:
	if not id.is_valid_hex_number():
		return
	if now().id == id:
		leave()
	_held.erase(id)
	if saving:
		for end in [".json", ".bak", ".tmp"]:
			if FileAccess.file_exists(_path(id, end)):
				DirAccess.remove_absolute(_path(id, end))

static func _new_id() -> String:
	return Crypto.new().generate_random_bytes(8).hex_encode()

# ---------------------------------------------------------------- what was done

## Adds a match that has been played to the end, and returns what it brought: the experience part by part, the feats, and how things stood before.
static func record(m: Dictionary) -> Dictionary:
	var it := MATCH.merged(m, true)
	it.id = _new_id()
	it.at = Time.get_unix_time_from_system()
	var parts := worth(it)
	for p in parts:
		it.xp += p[1]
	var out := { parts = parts, xp = it.xp, feats = [], orders = [], hero = it.hero }
	orders()  # so that there are some to count toward
	_change(func(a):
		out.before = a.xp
		if not a.heroes.has(it.hero):
			a.heroes[it.hero] = HERO.duplicate()
		var h: Dictionary = a.heroes[it.hero]
		out.hero_before = h.xp
		h.xp += it.xp
		h.played += 1
		h.won += float(it.won)
		for k in ["kills", "deaths", "assists", "denies", "healed", "landed", "thrown", "earned", "time"]:
			h[k] += it[k]
		h.most_kills = maxf(h.most_kills, it.kills)
		out.hero_now = h.xp
		if it.won:
			var l := str(int(it.lane))
			a.lanes[l] = a.lanes.get(l, 0.0) + 1
		a.matches.push_front(it)
		a.matches = a.matches.slice(0, KEPT)
		a.xp += it.xp
		for o in a.orders.duplicate():
			if Orders.count(o, it):
				out.orders.append(o)
				a.orders[a.orders.find(o)] = Orders.draw(a.orders)
				a.xp += Orders.XP
		for id in Feats.LIST:
			if not a.feats.has(id) and Feats.done(id, a, it):
				a.feats[id] = it.at
				a.xp += Feats.LIST[id].xp
				out.feats.append(id)
		out.now = a.xp)
	return out

## The orders they have now, filled up to three.
static func orders() -> Array:
	if now().orders.size() != Orders.MANY or not now().orders.all(Orders.good):
		_change(func(a):
			a.orders = a.orders.filter(Orders.good).slice(0, Orders.MANY)
			while a.orders.size() < Orders.MANY:
				a.orders.append(Orders.draw(a.orders)))
	return now().orders

## Gives another order in place of one they do not care for.
static func swap_order(i: int) -> void:
	_change(func(a):
		if i < a.orders.size():
			a.orders[i] = Orders.draw(a.orders))

## What a match is worth, part by part: [what for, how much].
static func worth(m: Dictionary) -> Array:
	var k: float = SKILL.get(m.skill, 1.0)
	var out := []
	for p in [["Time in the field", minf(m.time / 60, XP.minutes_most) * XP.minute], ["Victory", XP.won if m.won else 0.0], ["Kills", m.kills * XP.kill], ["Assists", m.assists * XP.assist], ["Denied troops", m.denies * XP.deny], ["Skillshots landed", m.landed * XP.landed]]:
		var n := roundi(p[1] * k)
		if n > 0:
			out.append([p[0], n])
	return out

## A count over everything an account has done: one of the numbers kept for each hero, or `heroes` and `lanes` won with.
static func total(a: Dictionary, what: String) -> float:
	match what:
		"heroes": return a.heroes.values().filter(func(h): return h.won > 0).size()
		"lanes": return a.lanes.size()
	var n := 0.0
	for h in a.heroes.values():
		n += h[what]
	return n

## Experience from the start of a level to the next.
static func need(level: int) -> float:
	return 400.0 + 100 * level

## The level that much experience gives, and how far into it that is, from 0 to 1.
static func level(xp: float) -> Dictionary:
	var l := 1
	while xp >= need(l):
		xp -= need(l)
		l += 1
	return { level = l, share = xp / need(l), have = xp, need = need(l) }

static func rank(level_: int) -> String:
	var out := ""
	for l in RANKS:
		if level_ >= l:
			out = RANKS[l]
	return out

## How well a hero is known: a step from 1 to 10 and how far it is to the next one.
static func mastery(xp: float) -> Dictionary:
	var l := 1
	while l < MASTERY.size() and xp >= MASTERY[l]:
		l += 1
	if l == MASTERY.size():
		return { level = l, share = 1.0 }
	return { level = l, share = (xp - MASTERY[l - 1]) / (MASTERY[l] - MASTERY[l - 1]) }

## The experience `who` has with a hero, 0 if they never played it.
static func hero_xp(hero: String) -> float:
	return now().heroes[hero].xp if now().heroes.has(hero) else 0.0

# ---------------------------------------------------------------- on the disk

static var _held := {}        ## stands in for the disk while `saving` is off

## Changes the account in use and saves it. It is read again first: a second window of the game may have added a match to it meanwhile.
static func _change(f: Callable) -> bool:
	if not guest():
		var fresh := _read(_now.id)
		if fresh:
			_now = fresh
	f.call(_now)
	return guest() or _write(_now)

static func _path(id: String, end := ".json") -> String:
	return folder.path_join(id + end)

static func _list() -> Array:
	if not saving:
		return _held.keys()
	var out := {}
	for f in DirAccess.get_files_at(folder) if DirAccess.dir_exists_absolute(folder) else PackedStringArray():
		if f.get_extension() in ["json", "bak"] and f.get_basename().is_valid_hex_number():
			out[f.get_basename()] = true
	return out.keys()

## An account from its file, or from the copy before it if that one is damaged. Empty if neither can be read.
static func _read(id: String) -> Dictionary:
	if not saving:
		return _held[id].duplicate(true) if _held.has(id) else {}
	for end in [".json", ".bak"]:
		var found := _parse(_path(id, end))
		if found:
			var a := _mend(found, NEW)
			a.id = id
			if tidy(a.name) == "":
				a.name = "Nameless"
			a.heroes = _mend_all(a.heroes, HERO)
			var played := []
			for m in a.matches:
				if m is Dictionary:
					played.append(_mend(m, MATCH))
			a.matches = played
			return a
	return {}

## What a file says, or nothing if it is missing or damaged.
static func _parse(file: String) -> Dictionary:
	var j := JSON.new()
	if FileAccess.file_exists(file) and j.parse(FileAccess.get_file_as_string(file)) == OK and j.data is Dictionary:
		return j.data
	return {}

## Fills in what is missing or of the wrong kind, and keeps anything else it does not know, which a newer version may have put there.
static func _mend(found: Dictionary, like_: Dictionary) -> Dictionary:
	var out := found.duplicate(true)
	for k in like_:
		if typeof(out.get(k)) != typeof(like_[k]) and not (k == "version" and out.get(k) is float):
			out[k] = like_[k].duplicate(true) if like_[k] is Dictionary or like_[k] is Array else like_[k]
	return out

static func _mend_all(found: Dictionary, like_: Dictionary) -> Dictionary:
	var out := {}
	for k in found:
		if found[k] is Dictionary:
			out[k] = _mend(found[k], like_)
	return out

## The new file is complete before it takes the old one's place, and the old one stays beside it, so a crash or a full disk never costs an account.
static func _write(a: Dictionary) -> bool:
	if not saving:
		_held[a.id] = a.duplicate(true)
		return true
	trouble = ""
	if not _put(a.id + ".tmp", JSON.stringify(a, "\t")):
		return false
	if _parse(_path(a.id)):  # a damaged file must not push out the good copy
		DirAccess.rename_absolute(_path(a.id), _path(a.id, ".bak"))
	if DirAccess.rename_absolute(_path(a.id, ".tmp"), _path(a.id)) != OK:
		trouble = "Your progress could not be saved."
		return false
	return true

static func _put(file: String, text: String) -> bool:
	if not saving:
		return true
	DirAccess.make_dir_recursive_absolute(folder)
	var f := FileAccess.open(folder.path_join(file), FileAccess.WRITE)
	if f == null or not f.store_string(text):
		trouble = "Your progress could not be saved: %s." % error_string(FileAccess.get_open_error() if f == null else f.get_error()).to_lower()
		return false
	f.close()
	return true
