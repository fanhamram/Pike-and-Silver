class_name Mirror
extends RefCounted
## The match as somebody who joined sees it: a Game that never plays by itself, and does what the host's `Feed` tells it. Everything that draws reads it like any other.
## It stays a moment behind what has arrived, so that a late packet does not show.

const BEHIND := 2        ## ticks it stays behind at best
const MOST_BEHIND := 8   ## and at worst, on a bad connection

var g: Game
var units := {}                 ## id -> Unit
var said: Array[Dictionary] = []   ## what has arrived and is still to come: { tick, b }
var moves := {}                 ## tick -> bytes
var latest := 0                 ## the newest tick anything has arrived for
var behind := float(BEHIND)
var runs := {}                  ## id -> { field -> way }, the numbers that run by themselves
var runs_in := {}               ## id -> { field -> { key -> way } }
var runs_on := {}               ## zone id -> { key -> way }
var zones := {}
var shots := {}
var last_moved: Array[int] = []
var find := func(id: int) -> Unit: return units.get(id)
var begun := false              ## the first news is in
var starved := 0                ## ticks in a row with nothing new to show

func _init(game: Game) -> void:
	g = game
	Feed.setup()
	for u in g.units:
		units[u.id] = u
		if u.kind == "hero":
			u.hidden[1 - u.team] = true  # until we hear otherwise

func hear(bytes: PackedByteArray) -> void:
	var b := StreamPeerBuffer.new()
	b.data_array = bytes
	var tick := b.get_u32()
	said.append({ tick = tick, b = b })
	if not begun:
		begun = true
		g.tick = tick - 1
		latest = tick
	latest = maxi(latest, tick)

func move(bytes: PackedByteArray) -> void:
	if bytes.size() < 4:
		return
	var tick := bytes.decode_u32(0)
	if tick > g.tick and tick < g.tick + 300:
		moves[tick] = bytes
		latest = maxi(latest, tick)

## Plays on by one tick, or more when it has fallen behind, or none when nothing new has come.
func step() -> void:
	if not begun:
		return
	var left := latest - g.tick
	if left <= 0:
		starved += 1
		if starved == 1:
			behind = minf(MOST_BEHIND, behind + 1)
		for u in g.units:
			u.prev = u.pos
		return
	starved = 0
	behind = maxf(BEHIND, behind - 0.002)
	var n := 1
	if left > 45:  # back from loading, or from a long gap: straight to the present
		n = left - int(behind)
	elif left > behind + 4:
		n = 2
	for i in n:
		_tick()
		if n > 2 and i < n - 1:
			g.events.clear()
	g.rehash()

## How much faster or slower than real time to play, to keep that distance.
func pace() -> float:
	return clampf(1 + (latest - g.tick - behind) * 0.02, 0.94, 1.06) if begun else 1.0

func _tick() -> void:
	g.tick += 1
	g.t = g.tick * Game.STEP
	for u in g.units:
		u.prev = u.pos
	_run()
	while said and said[0].tick <= g.tick:
		_read(said.pop_front().b)
	_move()
	for z in g.zones:
		if z.get("host"):  # a cloud goes along with whoever carries it
			z.pos = z.host.pos
	_fly()
	for u in g.units:
		if u.kind == "struct":
			if u.target and not u.dead:
				u.face = (u.target.pos - u.pos).angle()
			continue
		if u.pos.distance_to(u.prev) > 200:
			u.prev = u.pos
			u.vel = Vector2.ZERO
		else:
			u.vel = u.vel.lerp((u.pos - u.prev) / Game.STEP, 0.58)

## What counts down or up with the clock.
func _run() -> void:
	for id in runs:
		var u: Unit = units[id]
		for f in runs[id]:
			u.set(f, u.get(f) + runs[id][f] * Game.STEP)
	for id in runs_in:
		for f in runs_in[id]:
			var d: Dictionary = units[id].get(f)
			for k in runs_in[id][f]:
				if d.has(k):
					d[k] += runs_in[id][f][k] * Game.STEP
	for id in runs_on:
		for k in runs_on[id]:
			zones[id][k] += runs_on[id][k] * Game.STEP

func _read(b: StreamPeerBuffer) -> void:
	if b.get_u8() == 1:
		_start_over()
	for i in b.get_u16():
		_meet(b)
	for i in b.get_u16():
		_lose(b.get_u16())
	var w: Variant = Wire.take(b, find)
	if w:
		for k in Feed.SHARED:
			g.set(k, w[k])
		for i in g.camps.size():
			g.camps[i].at = w.camps[i][0]
			g.camps[i].alive = w.camps[i][1]
	while true:
		var id := b.get_u16()
		if id == 0:
			break
		_unit(units[id], b)
	_read_zones(b)
	_read_shots(b)
	for i in b.get_u16():
		g.events.append(Wire.take(b, find))
	for i in b.get_u16():
		g.events.append(Wire.take(b, find))

## The host tells everything from the beginning, so what we had no longer counts. Heroes and buildings stay, for they are the same on every computer.
func _start_over() -> void:
	for u in g.units.duplicate():
		if u.kind != "hero" and (u.kind != "struct" or u.sub == "banner"):
			_lose(u.id)
	runs.clear()
	runs_in.clear()
	runs_on.clear()
	zones.clear()
	shots.clear()
	g.zones.clear()
	g.forts.clear()
	g.projs.clear()

func _meet(b: StreamPeerBuffer) -> void:
	var id := b.get_u16()
	var kind: String = Wire.take(b, find)
	var sub: String = Wire.take(b, find)
	var team: int = Wire.take(b, find)
	var pos: Vector2 = Wire.take(b, find)
	if units.has(id):
		return
	var u := Unit.new()
	u.id = id
	u.kind = kind
	u.sub = sub
	u.team = team
	u.pos = pos
	u.prev = pos
	u.face = g.angle_out(team)
	u.hidden = [true, true]  # until we hear otherwise
	units[id] = u
	g.units.append(u)

func _lose(id: int) -> void:
	var u: Unit = units.get(id)
	if u == null:
		return
	u.dead = true
	units.erase(id)
	runs.erase(id)
	runs_in.erase(id)
	g.units.erase(u)
	for o in g.units:
		if o.target == u:
			o.target = null
	u.forget()

func _unit(u: Unit, b: StreamPeerBuffer) -> void:
	while true:
		var i := b.get_u8()
		if i == 255:
			return
		var f := Feed.fields[i]
		var tag := b.get_u8()
		if tag == Wire.PATCH:
			if not runs_in.has(u.id):
				runs_in[u.id] = {}
			if not runs_in[u.id].has(f):
				runs_in[u.id][f] = {}
			_patch(u.get(f), runs_in[u.id][f], b)
			continue
		var v: Variant = Wire.body(b, tag, find)
		if v is Array:
			u.get(f).assign(v)  # it knows what it may hold
			continue
		u.set(f, v)
		if v is Dictionary:
			if runs_in.has(u.id):
				runs_in[u.id].erase(f)
		elif tag == Wire.DOWN or tag == Wire.UP:
			if not runs.has(u.id):
				runs[u.id] = {}
			runs[u.id][f] = -1 if tag == Wire.DOWN else 1
		elif runs.has(u.id):
			runs[u.id].erase(f)

func _patch(d: Dictionary, run: Dictionary, b: StreamPeerBuffer) -> void:
	while true:
		var k: Variant = Wire.take(b, find)
		if k == null:
			return
		var tag := b.get_u8()
		d[k] = Wire.body(b, tag, find)
		if tag == Wire.DOWN or tag == Wire.UP:
			run[k] = -1 if tag == Wire.DOWN else 1
		else:
			run.erase(k)

func _read_zones(b: StreamPeerBuffer) -> void:
	while true:
		var id := b.get_u16()
		if id == 0:
			break
		if not runs_on.has(id):
			runs_on[id] = {}
		_patch(zones[id], runs_on[id], b)
	for z in Wire.take(b, find):
		zones[z.id] = z
		g.zones.append(z)
		if z.look == "fort":
			g.forts.append(z)
	for i in b.get_u16():
		var id := b.get_u16()
		var z: Dictionary = zones[id]
		for list in [g.zones, g.forts]:
			_drop(list, z)
		zones.erase(id)
		runs_on.erase(id)

func _read_shots(b: StreamPeerBuffer) -> void:
	for p in Wire.take(b, find):
		shots[p.nr] = p
		p.fresh = true
		g.projs.append(p)
	for i in b.get_u16():
		var nr := b.get_u16()
		_drop(g.projs, shots[nr])
		shots.erase(nr)

## Takes out that very dictionary, not one that only looks the same.
static func _drop(list: Array[Dictionary], d: Dictionary) -> void:
	for i in list.size():
		if is_same(list[i], d):
			list.remove_at(i)
			return

func _move() -> void:
	var b: PackedByteArray = moves.get(g.tick, PackedByteArray())
	for t in moves.keys():
		if t <= g.tick:
			moves.erase(t)
	if b.is_empty():  # lost on the way: everyone keeps going as they were
		for id in last_moved:
			var u: Unit = units.get(id)
			if u and u.vel.length() > 20 and u.vel.length() < 900:
				u.pos += u.vel * Game.STEP
		return
	last_moved.clear()
	for at in range(4, b.size() - 7, 8):
		var u: Unit = units.get(b.decode_u16(at))
		if u == null:
			continue
		u.pos = Vector2(b.decode_u16(at + 2), b.decode_u16(at + 4)) / 6.0
		u.face = b.decode_u16(at + 6) / 65535.0 * TAU
		last_moved.append(u.id)

## Shots are told of once and fly by themselves. Where one ends is the host's to say.
func _fly() -> void:
	for p in g.projs:
		if p.erase("fresh"):  # it is where the host has it now
			continue
		var tg: Unit = p.get("homing", p.get("lock", p.get("hop")))
		if tg:
			p.a = (tg.pos - p.pos).angle()
			p.pos = p.pos.move_toward(tg.pos, p.sp * Game.STEP)
		elif p.has("vel"):
			p.pos += p.vel * Game.STEP
