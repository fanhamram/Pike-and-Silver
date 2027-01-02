class_name Feats
## Things worth being proud of. Each is earned once, gives experience and a title to wear under your name.
## `total` counts over every match of an account, see `Accounts.total`. `one` has to come true within a single match: what is recorded about it -> the least and the most it may be.
## The ids are kept in saved accounts, so never rename one. To add a feat, add a line.

const MANY := 1e9
const LIST := {
	won1 = { name = "A God Falls", about = "Win a match", title = "Victor", xp = 100, total = "won", n = 1 },
	won10 = { name = "Ten Fields", about = "Win 10 matches", title = "Veteran", xp = 300, total = "won", n = 10 },
	won50 = { name = "Fifty Fields", about = "Win 50 matches", title = "Old Campaigner", xp = 1000, total = "won", n = 50 },
	played25 = { name = "On the Muster Roll", about = "Play 25 matches, won or lost", title = "Regular", xp = 300, total = "played", n = 25 },
	kills100 = { name = "A Hundred Graves", about = "Kill 100 heroes", title = "Gravedigger", xp = 300, total = "kills", n = 100 },
	kills500 = { name = "Harvest", about = "Kill 500 heroes", title = "Reaper", xp = 1000, total = "kills", n = 500 },
	assists100 = { name = "Shoulder to Shoulder", about = "Assist in 100 kills", title = "Comrade", xp = 300, total = "assists", n = 100 },
	denies300 = { name = "No Spoils", about = "Deny the enemy 300 of your own troops", title = "Miser", xp = 300, total = "denies", n = 300 },
	landed1000 = { name = "Practised Hand", about = "Land 1,000 skillshots", title = "Marksman", xp = 300, total = "landed", n = 1000 },
	healed200k = { name = "Field Surgeon", about = "Heal 200,000 health with abilities", title = "Surgeon", xp = 300, total = "healed", n = 200000 },
	hands = { name = "Many Hands", about = "Win with 3 different heroes", title = "Turncoat", xp = 200, total = "heroes", n = 3 },
	roster = { name = "The Whole Company", about = "Win with every hero", title = "Master of All", xp = 1000, total = "heroes", n = 0 },  # 0: as many as there are heroes
	roads = { name = "Every Road", about = "Win from each of the four lanes", title = "Wayfarer", xp = 300, total = "lanes", n = 4 },
	hard = { name = "The Hard Way", about = "Win against hard computer players", title = "Hardened", xp = 300, one = { won = [1, 1], hard = [1, 1] } },
	company = { name = "Good Company", about = "Win a match with friends in it", title = "Sworn Companion", xp = 200, one = { won = [1, 1], friends = [1, 1] } },
	duel = { name = "Single Combat", about = "Win a match with one hero a side", title = "Duellist", xp = 150, one = { won = [1, 1], size = [1, 1] } },
	kills10 = { name = "Ten in a Day", about = "Kill 10 heroes in one match", title = "Cutthroat", xp = 150, one = { kills = [10, MANY] } },
	kills20 = { name = "Bloodier than Fleurus", about = "Kill 20 heroes in one match", title = "Scourge", xp = 400, one = { kills = [20, MANY] } },
	deathless = { name = "Not a Scratch That Counts", about = "Win without dying", title = "Untouched", xp = 400, one = { won = [1, 1], deaths = [0, 0] } },
	assists15 = { name = "At Your Side", about = "Assist 15 times in one match", title = "Right Hand", xp = 200, one = { assists = [15, MANY] } },
	aim = { name = "Dead Eye", about = "Land 70% of 20 or more skillshots in one match", title = "Dead Eye", xp = 200, one = { aim = [70, 100], thrown = [20, MANY] } },
	level20 = { name = "Nothing Left to Learn", about = "Reach level 20 in a match", title = "Master-at-Arms", xp = 150, one = { level = [20, MANY] } },
}

static func need(id: String) -> float:
	return LIST[id].n if LIST[id].n > 0 else Data.HEROES.size()

## Whether an account has done it, `m` being the match that has just been added to it.
static func done(id: String, account: Dictionary, m: Dictionary) -> bool:
	var f: Dictionary = LIST[id]
	if f.has("total"):
		return Accounts.total(account, f.total) >= need(id)
	for k in f.one:
		var v := _of(m, k)
		if v < f.one[k][0] or v > f.one[k][1]:
			return false
	return true

static func _of(m: Dictionary, k: String) -> float:
	match k:
		"hard": return float(m.skill == "hard")
		"aim": return 100.0 * m.landed / maxf(1, m.thrown)
	return float(m[k])
