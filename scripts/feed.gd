class_name Feed
extends RefCounted
## What the host tells the others about the match, one tick at a time. It compares the match with what each side was told before, and packs only what changed.
## It reads units, shots, things on the ground and events as they are, without knowing any hero, so a new ability needs nothing here.
## Each side is told only what it can see. `Mirror` is the other end.
##
## Most numbers that change are timers. Once one is seen to run, the other end lets it run by itself, and hears of it again only when it does something else.

## What only the rules use. Nothing on screen asks for it, so it stays at the host.
const PRIVATE := ["prev", "pos", "vel", "face", "home", "off", "step_at", "going_home", "aggro", "smite", "poison_beat", "carry_slot", "stirred", "bot", "order", "path", "path_i", "goal", "chase", "chase_i", "chase_t", "trampled",
	"last_hero", "last_hero_t", "fought_by", "helped_by", "think", "flee", "plan_t", "post", "seen_foe", "ward_id", "soak_cd", "save_cd", "cheat_cd", "fray", "owed_rate", "owed_to", "burn", "mana_regen", "regen"]
## What everybody knows of a hero, seen or not.
const PUBLIC := ["hidden", "dead", "respawn", "level", "kills", "deaths", "streak", "assists", "denies", "landed", "thrown", "healed", "earned", "items", "boots", "revealed", "player"]
## Notes inside an ability's own description that only the rules use.
const NOTES := ["hit", "cast", "trampled"]
## What else of `Game` everybody has to know. Add the name of a variable here when something new about the whole match or the map can change. Plain values only.
const SHARED := ["winner", "wave", "next_wave", "serpent_up", "storm"]
const CLOSE := 1750.0      ## how far from the middle of their screen a player hears of every move and blow
const AROUND := 1000.0     ## and how far from their hero
const LOUD := ["hit", "atk", "dmg", "clank", "boom"]   ## events that matter only to those who are looking

static var fields: Array[StringName] = []   ## those of every unit first, then those of heroes alone
static var plain := 0                       ## how many of them every unit has
static var open: Array[int] = []            ## which of them are PUBLIC
static var out_of_sight := 0                ## which one says who cannot see it

## What a side was told about one unit.
class Told:
	var sent := []          ## what the other end has now
	var last := []          ## how it really was a tick ago
	var run := {}           ## field -> -1 or 1: a number the other end counts down or up by itself
	var books := {}         ## field -> Notebook, for abilities and the like that are described by a dictionary
	var calm := PackedByteArray()   ## 1 for a field that the other end has exactly as it is, and that does not run
	var at := 0             ## when we last looked
	var hp := 0.0
	var seen := false

## The same for one dictionary, key by key.
class Notebook:
	var sent := {}
	var last := {}
	var run := {}

class Camp:
	var fresh := true       ## somebody has just come in: tell everything from the beginning
	var units := {}         ## id -> Told
	var zones := {}         ## id -> Notebook
	var shots := {}         ## the number a shot was given -> true
	var world := {}
	var intro: Array[Unit] = []
	var met := {}           ## ids it has heard of

var g: Game
var sides := [Camp.new(), Camp.new()]
var shot_ids := 0
var exact := false      ## the match was just decided: every last number has to be right, for they are kept

func _init(game: Game) -> void:
	g = game
	setup()

static func setup() -> void:
	Wire.setup()
	if fields:
		return
	var heroes_only := false
	for p in Unit.new().get_script().get_script_property_list():
		if not p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		if p.name == "bot":  # from here on `unit.gd` lists what only heroes have
			heroes_only = true
			plain = fields.size()
		if not p.name in PRIVATE and p.name != "id":
			fields.append(StringName(p.name))
	for i in fields.size():
		if String(fields[i]) in PUBLIC:
			open.append(i)
	out_of_sight = fields.find(&"hidden")

func start_over(team: int) -> void:
	sides[team] = Camp.new()

static func _bag() -> StreamPeerBuffer:
	return StreamPeerBuffer.new()

## Everything `team` has to hear about the tick that was just played, with the events from number `first` on.
## Returns { all: bytes for everyone on that side, loud: [{ pos, src, bytes }] for those who are looking }
func news(team: int, first: int) -> Dictionary:
	var side: Camp = sides[team]
	side.intro = []
	var know := func(u: Unit) -> void:
		if not side.met.has(u.id):
			side.met[u.id] = true
			side.intro.append(u)
	var b := _bag()
	_world(side, b, know)
	var here := {}
	for u in g.units:
		here[u.id] = true
		_unit(side, team, u, b, know)
	b.put_u16(0)
	var gone: Array[int] = []
	for id in side.met:
		if not here.has(id):
			gone.append(id)
	_zones(side, team, b, know)
	_shots(side, b, know)
	var loud: Array[Dictionary] = []
	var count := 0
	var said := _bag()
	for i in range(first, g.events.size()):
		var e: Dictionary = g.events[i]
		if _secret(e, team):
			continue
		if e.k in LOUD:
			var one := _bag()
			Wire.put(one, e, know)
			loud.append({ pos = e.pos, src = e.get("src", -1) if e.k == "dmg" and not e.hero else 0, bytes = one.data_array })
			continue
		count += 1
		Wire.put(said, e, know)
	b.put_u16(count)
	b.put_data(said.data_array)
	var head := _bag()
	head.put_u32(g.tick)
	head.put_u8(1 if side.fresh else 0)
	head.put_u16(side.intro.size())
	for u in side.intro:
		head.put_u16(u.id)
		for v in [u.kind, u.sub, u.team, u.pos]:
			Wire.put(head, v, know)
	var left := gone.filter(func(id): return not side.intro.any(func(u): return u.id == id))  # one mentioned for the first time after it fell goes next time
	head.put_u16(left.size())
	for id in left:
		head.put_u16(id)
		side.met.erase(id)
		side.units.erase(id)
	side.fresh = false
	return { all = head.data_array + b.data_array, loud = loud }

## An event that would tell a side about somebody it cannot see.
func _secret(e: Dictionary, team: int) -> bool:
	if e.k == "call":   # only for their own side
		return e.team != team
	if e.k == "urn" and e.what == "sings":   # only for those who do not have it
		return e.team == team
	if not e.has("id") or not e.k in ["hit", "dmg", "level", "learn", "text", "cast", "veil"]:
		return false
	for h in g.heroes:
		if h.id == e.id:
			return not g.sees(team, h)
	return false

func _world(side: Camp, b: StreamPeerBuffer, know: Callable) -> void:
	var now := { camps = g.camps.map(func(c): return [c.at, c.alive]) }
	for k in SHARED:
		now[k] = g.get(k)
	exact = now.winner != side.world.get("winner", -1)
	if now == side.world:
		Wire.put(b, null, know)
		return
	side.world = now.duplicate(true)
	Wire.put(b, now, know)

# ---------------------------------------------------------------- units

func _unit(side: Camp, team: int, u: Unit, b: StreamPeerBuffer, know: Callable) -> void:
	var seen := g.sees(team, u)
	var told: Told = side.units.get(u.id)
	if told == null:
		if not seen and u.kind != "hero":
			return
		told = Told.new()
		told.sent.resize(fields.size())
		told.last.resize(fields.size())
		told.calm.resize(fields.size())
		told.at = -1
		side.units[u.id] = told
		know.call(u)
	elif told.seen == seen and u.kind != "hero" and (g.tick + u.id) % (4 if u.kind == "struct" and u.target == null else 2) and u.hp == told.hp:
		return  # nobody can tell whether troops and buildings are told of a moment later
	told.hp = u.hp
	var steps := g.tick - told.at if told.at >= 0 else 0
	for i in told.run:
		told.sent[i] += told.run[i] * steps * Game.STEP
	for i in told.books:
		_run_on(told.books[i], steps)
	var first := told.at < 0
	told.at = g.tick
	var o := [false]
	if not seen and not told.seen and not first:  # out of sight, apart from what everybody knows
		for i in open if u.kind == "hero" else [out_of_sight]:
			_field(told, u, i, b, o, know, steps, false)
	else:
		var calm := told.calm
		var last := told.last
		for i in fields.size() if u.kind == "hero" else plain:  # most of them most of the time: this loop is what telling costs
			var v: Variant = u.get(fields[i])
			if calm[i] and v == last[i] and not exact:
				continue
			_field(told, u, i, b, o, know, steps, first)
	told.seen = seen
	if o[0]:
		b.put_u8(255)

static func _loose(v: float) -> float:
	return 0.02 + 0.002 * absf(v)

func _field(told: Told, u: Unit, i: int, b: StreamPeerBuffer, o: Array, know: Callable, steps: int, first: bool) -> void:
	var v: Variant = u.get(fields[i])
	var was: Variant = told.last[i]
	told.calm[i] = 0
	match typeof(v):
		TYPE_FLOAT:
			if first or exact:
				_open_field(b, o, u, i)
				_number(b, v, 0)
				told.run.erase(i)
				told.sent[i] = v
				told.last[i] = v
				return
			if v == was and not told.run.has(i) and v == told.sent[i]:
				told.calm[i] = 1
				return
			told.last[i] = v
			var off: float = absf(v - told.sent[i])
			if off <= _loose(v) and (told.run.has(i) or v != was):
				return
			var way := _way(v - was, steps)
			if off < 1e-6 and way == told.run.get(i, 0):
				return
			_open_field(b, o, u, i)
			_number(b, v, way)
			told.sent[i] = v
			if way:
				told.run[i] = way
			else:
				told.run.erase(i)
		TYPE_DICTIONARY:
			_book(told, u, i, v, b, o, know, steps, first)
		TYPE_ARRAY:
			var now: Array = _stripped(v)
			if first or now != was:
				told.last[i] = now.duplicate(true)
				_open_field(b, o, u, i)
				Wire.put(b, v.map(_clean), know)
			elif v.is_empty():
				told.calm[i] = 1
		_:
			if first or v != was:
				told.last[i] = v
				_open_field(b, o, u, i)
				Wire.put(b, v, know)
			told.calm[i] = 1

## The first field of a unit that changed brings its id along.
func _open_field(b: StreamPeerBuffer, o: Array, u: Unit, i: int) -> void:
	if not o[0]:
		o[0] = true
		b.put_u16(u.id)
	b.put_u8(i)

## Whether a number is counting down or up with the clock.
static func _way(change: float, steps: int) -> int:
	if steps < 1:
		return 0
	return -1 if absf(change + Game.STEP * steps) < 1e-5 else 1 if absf(change - Game.STEP * steps) < 1e-5 else 0

static func _number(b: StreamPeerBuffer, v: float, way: int) -> void:
	if way == 0:
		Wire.put(b, v, Callable())
		return
	b.put_u8(Wire.DOWN if way < 0 else Wire.UP)
	b.put_float(v)

## A list without the numbers that run inside it, to tell whether anything else about it changed.
static func _stripped(v: Array) -> Array:
	if v.is_empty() or not v[0] is Dictionary:
		return v
	return v.map(func(d): return d.keys().filter(func(k): return not d[k] is float and not k in NOTES).map(func(k): return d[k]))

static func _clean(v: Variant) -> Variant:
	if not v is Dictionary:
		return v
	var out := {}
	for k in v:
		if not k in NOTES and not (v[k] is Object and not v[k] is Unit):
			out[k] = v[k]
	return out

# ---------------------------------------------------------------- dictionaries

func _run_on(n: Notebook, steps: int) -> void:
	for k in n.run:
		n.sent[k] += n.run[k] * steps * Game.STEP

func _book(told: Told, u: Unit, i: int, v: Dictionary, b: StreamPeerBuffer, o: Array, know: Callable, steps: int, first: bool) -> void:
	var n: Notebook = told.books.get(i)
	if v.is_empty():
		if first or n != null:
			told.books.erase(i)
			_open_field(b, o, u, i)
			Wire.put(b, {}, know)
		told.last[i] = {}
		told.calm[i] = 1
		return
	if n == null or not _same_keys(n.sent, v):
		n = Notebook.new()
		told.books[i] = n
		var now: Dictionary = _clean(v)
		n.sent = now.duplicate()
		n.last = now.duplicate()
		_open_field(b, o, u, i)
		Wire.put(b, now, know)
		return
	var p := _patch(n, v, know, steps)
	if p:
		_open_field(b, o, u, i)
		b.put_u8(Wire.PATCH)
		b.put_data(p.data_array)
		Wire.put(b, null, know)
	elif n.run.is_empty() and n.sent == v:
		told.last[i] = v.duplicate()
		told.calm[i] = 1

static func _same_keys(a: Dictionary, v: Dictionary) -> bool:
	var n := 0
	for k in v:
		if a.has(k):
			n += 1
		elif not k in NOTES and not (v[k] is Object and not v[k] is Unit):
			return false
	return n == a.size()

## What changed in a dictionary whose keys stayed the same, or null.
func _patch(n: Notebook, v: Dictionary, know: Callable, steps: int) -> StreamPeerBuffer:
	var b: StreamPeerBuffer = null
	for k in n.sent:
		if not v.has(k):
			continue
		var x: Variant = v[k]
		var was: Variant = n.last[k]
		var way := 0
		if x is float and n.sent[k] is float:
			if x == was and x == n.sent[k] and not n.run.has(k):
				continue
			n.last[k] = x
			var off: float = absf(x - n.sent[k])
			if off <= _loose(x) and (n.run.has(k) or x != was):
				continue
			way = _way(x - was, steps)
			if off < 1e-6 and way == n.run.get(k, 0):
				continue
		elif x is Vector2 and was is Vector2:
			if x.distance_squared_to(n.sent[k]) < 1:
				continue
			n.last[k] = x
		elif typeof(x) == typeof(was) and x == was:
			continue
		else:
			n.last[k] = x.duplicate() if x is Array or x is Dictionary else x
		if b == null:
			b = _bag()
		Wire.put(b, k, know)
		if x is float:
			_number(b, x, way)
		else:
			Wire.put(b, x, know)
		n.sent[k] = n.last[k]
		if way:
			n.run[k] = way
		else:
			n.run.erase(k)
	return b

# ---------------------------------------------------------------- the ground and the air

## A trap of the other side's, once it is set, is theirs to know about.
static func trap_hidden(z: Dictionary, team: int) -> bool:
	return z.look == "snare" and z.team != team and z.get("arm", 0.0) <= 0

func _zones(side: Camp, team: int, b: StreamPeerBuffer, know: Callable) -> void:
	var here := {}
	var fresh: Array[Dictionary] = []
	for z in g.zones:
		if trap_hidden(z, team):
			continue
		here[z.id] = true
		var n: Notebook = side.zones.get(z.id)
		if n == null:
			n = Notebook.new()
			n.sent = _clean(z)  # whatever drawing adds to it later is not a part of it
			n.last = n.sent.duplicate()
			side.zones[z.id] = n
			fresh.append(n.sent.duplicate())
			continue
		_run_on(n, 1)
		var knew: Variant = n.sent.get("pos")
		var carried: bool = z.get("host") != null
		if carried:
			n.sent.pos = z.pos  # it goes along with whoever carries it
		var p := _patch(n, z, know, 1)
		if carried and not g.sees(team, z.host):
			n.sent.pos = knew  # out of sight: they hear where it is once it is left behind
		if p:
			b.put_u16(z.id)
			b.put_data(p.data_array)
			Wire.put(b, null, know)
	b.put_u16(0)
	Wire.put(b, fresh, know)
	_gone(side.zones, here, b)

func _shots(side: Camp, b: StreamPeerBuffer, know: Callable) -> void:
	var here := {}
	var fresh: Array[Dictionary] = []
	for p in g.projs:
		if not p.has("nr"):
			shot_ids = shot_ids % 65000 + 1
			p.nr = shot_ids
		here[p.nr] = true
		var at: Unit = p.get("homing", p.get("lock", p.get("hop")))
		if not side.shots.has(p.nr) and not (at and at.dead):  # nor of one fired at somebody who fell in that very moment: it goes nowhere
			side.shots[p.nr] = true
			fresh.append(_clean(p))
	Wire.put(b, fresh, know)
	_gone(side.shots, here, b)

func _gone(told: Dictionary, here: Dictionary, b: StreamPeerBuffer) -> void:
	var gone := told.keys().filter(func(id): return not here.has(id))
	b.put_u16(gone.size())
	for id in gone:
		told.erase(id)
		b.put_u16(id)

# ---------------------------------------------------------------- where everybody is

## Those close to what a player looks at move with every tick. The rest are only dots on the minimap, and a few words a second will do.
func moves(team: int, me: Unit, looks_at: Vector2) -> PackedByteArray:
	var b := _bag()
	b.put_u32(g.tick)
	for u in g.units:
		if u.dead or u.kind == "struct" or not (g.sees(team, u) or u.kind == "hero" and side_saw(team, u)):
			continue
		if u.kind == "hero" or _close(u.pos, me, looks_at) or (g.tick + u.id) % 6 == 0:
			b.put_u16(u.id)
			b.put_u16(clampi(roundi(u.pos.x * 6), 0, 65535))
			b.put_u16(clampi(roundi(u.pos.y * 6), 0, 65535))
			b.put_u16(int(fposmod(u.face, TAU) / TAU * 65535))
	return b.data_array

func side_saw(team: int, u: Unit) -> bool:
	var told: Told = sides[team].units.get(u.id)
	return told != null and told.seen

static func _close(p: Vector2, me: Unit, looks_at: Vector2) -> bool:
	return absf(p.x - looks_at.x) < CLOSE and absf(p.y - looks_at.y) < CLOSE or p.distance_squared_to(me.pos) < AROUND * AROUND

## The bytes one player gets: what their side hears, and the blows near them.
func for_one(all: Dictionary, me: Unit, looks_at: Vector2) -> PackedByteArray:
	var mine: Array = all.loud.filter(func(l): return (l.src == 0 or l.src == me.id) and _close(l.pos, me, looks_at))
	var b := _bag()
	b.put_u16(mine.size())
	var out: PackedByteArray = all.all + b.data_array
	for l in mine:
		out.append_array(l.bytes)
	return out
