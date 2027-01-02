class_name Orders
## Small goals, three at a time. One that is done gives experience and makes room for another, and they never run out of time.
## `of` is what is counted, from the record of each match. `n` are the amounts it may ask for. `hero` and `lane` tie it to one of those.
## Saved accounts hold the ids, so never rename one. To add an order, add a line.

const MANY := 3
const XP := 150
const LIST := {
	win = { text = "Win %d matches", one = "Win a match", of = "won", n = [1, 2, 3] },
	win_as = { text = "Win %d matches as %s", one = "Win as %s", of = "won", n = [1], hero = true },
	win_lane = { text = "Win %d matches from %s", one = "Win from %s", of = "won", n = [1], lane = true },
	play_as = { text = "Play %d matches as %s", of = "played", n = [2], hero = true },
	kill = { text = "Kill %d heroes", of = "kills", n = [8, 12, 16] },
	kill_as = { text = "Kill %d heroes as %s", of = "kills", n = [6, 9], hero = true },
	assist = { text = "Assist in %d kills", of = "assists", n = [10, 15] },
	deny = { text = "Deny %d of your own troops", of = "denies", n = [30, 50] },
	land = { text = "Land %d skillshots", of = "landed", n = [80, 120, 160] },
	earn = { text = "Earn %d offerings", of = "earned", n = [20000, 30000] },
}
const LANES := ["the upper outer lane", "the upper middle lane", "the lower middle lane", "the lower outer lane"]

## An order unlike those already given.
static func draw(others: Array) -> Dictionary:
	var tied := others.filter(func(o): return o.hero != "").size() > 0  # one at a time, so that the others can be done with any hero
	var kinds := LIST.keys().filter(func(k): return not others.any(func(o): return o.kind == k) and not (tied and LIST[k].has("hero")))
	var k: String = kinds.pick_random()
	var d: Dictionary = LIST[k]
	return { kind = k, n = float(d.n.pick_random()), have = 0.0, hero = str(Data.HEROES.keys().pick_random()) if d.has("hero") else "", lane = float(randi() % GameMap.LANES) if d.has("lane") else -1.0 }

## Whether a saved order still makes sense: everything in it is there, and its hero is in the game.
static func good(o) -> bool:
	if not o is Dictionary or not o.get("kind") is String or not LIST.has(o.kind) or not o.get("n") is float or not o.get("have") is float or not o.get("hero") is String or not o.get("lane") is float:
		return false
	return o.n > 0 and LIST[o.kind].has("hero") == Data.HEROES.has(o.hero) and LIST[o.kind].has("lane") == (o.lane >= 0 and o.lane < GameMap.LANES)

static func text(o: Dictionary) -> String:
	var d: Dictionary = LIST[o.kind]
	var s: String = d.one if o.n == 1 and d.has("one") else d.text
	var who: String = Data.HEROES[o.hero].name if o.hero else LANES[int(o.lane)] if o.lane >= 0 else ""
	s = s.replace("%d", Profile.num(o.n))
	return s.replace("%s", who.replace("The ", "the "))

## Counts a match toward it, and says whether that finished it.
static func count(o: Dictionary, m: Dictionary) -> bool:
	if o.hero and o.hero != m.hero or o.lane >= 0 and o.lane != m.lane:
		return false
	var of: String = LIST[o.kind].of
	o.have = minf(o.n, o.have + (1.0 if of == "played" else float(m[of])))
	return o.have >= o.n
