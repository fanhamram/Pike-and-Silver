class_name Altars
extends Node3D
## The golden urn and the two altars it is carried between (sculpt/urn.py), and what shows a player where it is and where it has to go.
## Reads the match and never changes it.

const DOWN := -5.0            ## how deep the slabs of an altar lie in the ground
const TOP := 38.0             ## how high the urn stands on one
const SKY := 1150.0           ## and from how high it comes down
const PACK := 0.88            ## its size on somebody's back
const HUM := 2.6              ## seconds its song is still to be seen

var w: World
var urn := Node3D.new()
var shaft: MeshInstance3D     ## the light it stands in
var mark: MeshInstance3D      ## and the one at the place it has to go
var songs: Array[Dictionary] = []    ## where an enemy's carrier was last heard: { pos, l }
var spun := 0.0
var sparks := 0.0

func _init(world: World) -> void:
	w = world

func build() -> void:
	for p in GameMap.altars:
		w.ramparts._stand("altar", 0 if Scenery.side(p) < 0 else 1, p, DOWN, Vector2.DOWN, 1.0)
	var made := Figures._sculpted("res://models/urn.glb", 1.0, [], Data.URN.water, true)
	made.scale = Vector3.ONE * 100 * made.get_child(0).get_meta("tall")
	urn.add_child(made)
	urn.visible = false
	add_child(urn)
	shaft = _light(Data.URN.c)
	mark = _light(Data.URN.water)

func _light(c: Color) -> MeshInstance3D:
	var m := w.bases._shaft(0)
	m.material_override.set_shader_parameter("glow", c)
	m.visible = false
	return m

func clear() -> void:
	songs.clear()
	for n in [urn, shaft, mark]:
		n.visible = false

## The player's own side blue and the other red, as everywhere else.
static func colour(team: int) -> Color:
	return Marks.THEIRS if Sides.foe(team) else Marks.YOURS

## Where the urn is as far as the player knows, or INF.
func seen() -> Vector2:
	var z := Urn.the(w.g)
	if z.is_empty() or z.done or z.host and not w.shown(z.host):
		return Vector2.INF
	return w.at(z.host) if z.host else z.pos

func _beam(m: MeshInstance3D, p: Vector2, strength: float, wide := 1.0) -> void:
	m.visible = strength > 0.01 and w.in_view(p, 260)
	m.position = Vector3(p.x, 0, p.y)
	m.scale = Vector3(wide, 1, wide)
	m.material_override.set_shader_parameter("age", w.clock * 0.5)
	m.material_override.set_shader_parameter("strength", strength)

func frame(dt: float) -> void:
	for s in songs:
		s.l -= dt
	songs = songs.filter(func(s): return s.l > 0)
	sparks += dt
	var spark := sparks > 0.1
	if spark:
		sparks = 0
	var z := Urn.the(w.g)
	var p := seen()
	urn.visible = p != Vector2.INF and w.in_view(p, 200)
	shaft.visible = false
	mark.visible = false
	if z.is_empty() or z.done:
		return
	if p != Vector2.INF:
		if z.host:
			_carried(z, p, spark)
		else:
			_lies(z, p, dt, spark)
	_goal(z, spark)

func _lies(z: Dictionary, p: Vector2, dt: float, spark: bool) -> void:
	var U := Data.URN
	var c: Color = U.c
	var falls: float = maxf(0, z.falls - w.blend * Game.STEP)
	var k: float = falls / U.falls
	var on := GameMap.altars.any(func(a): return a.distance_to(z.pos) < 10)
	spun += dt * (1.4 if falls > 0 else 0.35)
	var y := (TOP if on else 8 + 4 * sin(w.clock * 2)) + SKY * k * (0.35 + 0.65 * k)
	_beam(shaft, p, 0.20 + 0.30 * k, 0.8)
	urn.position = Vector3(p.x, y, p.y)
	urn.rotation = Vector3(0, spun, 0)
	urn.scale = Vector3.ONE
	if not w.in_view(p, 260):
		return
	if spark and randf() < 0.6:
		w.puff(p + Vector2.from_angle(randf() * TAU) * 24, y + 40, null, 1, c if randf() < 0.6 else U.water, 60, 5, 1.0, true)
	if falls > 0:
		w.ink.ring(p, 60 + 150 * k, 5, c, 0.3 + 0.5 * (1 - k))
		w.ink.wedge(p, U.r - 7, U.r, -PI / 2, TAU * (1 - k), c, 0.7)
		return
	w.marks.reach(p, U.r, c, 0.95, 0, 0, 6)
	var left: float = z.left / (U.fresh + U.fades) if z.left < U.fresh + U.fades else z.waits / U.waits
	w.ink.wedge(p, U.r + 7, U.r + 11, -PI / 2, TAU * left, c, 0.55)
	if z.held > 0 and z.side >= 0:
		w.ink.wedge(p, U.r - 24, U.r - 7, -PI / 2, TAU * clampf(z.held / U.take, 0, 1), colour(z.side), 0.9)

## On the back of whoever carries it, with the spout and the asp to the rear.
func _carried(z: Dictionary, p: Vector2, spark: bool) -> void:
	var U := Data.URN
	var h: Unit = z.host
	var d := Vector2.from_angle(h.face)
	var q := p - d * (h.r + 13)
	urn.position = Vector3(q.x, w.height_of(h) * 0.42 + 3 * sin(w.clock * 9) * minf(1, h.pos.distance_to(h.prev)), q.y)
	urn.rotation = Vector3(0, -h.face + PI, 0)
	urn.scale = Vector3.ONE * PACK
	if not w.in_view(p, 100):
		return
	w.ink.dashes(p, h.r + 24, 5, U.c, 0.8, w.clock * 0.35, 10)
	w.ink.wedge(p, h.r + 31, h.r + 35, -PI / 2, TAU * clampf(z.left / (U.fresh + U.fades), 0, 1), U.c, 0.7)
	if spark:
		w.puff(q, 70, null, 1, U.water if randf() < 0.5 else U.c, 34, 5, 1.0, true)

## The altar it has to be brought to, once somebody carries it, and the way there for whoever does.
func _goal(z: Dictionary, spark: bool) -> void:
	if z.host == null:
		return
	var U := Data.URN
	var to: Vector2 = GameMap.altars[z.to]
	var c := colour(z.host.team)
	_beam(mark, to, 0.34, 1.25)
	if w.in_view(to, 260):
		w.marks.reach(to, U.r, c, 0.95, 0, 0, 6)
		w.ink.dashes(to, U.r - 16, 4, U.c, 0.6, -w.clock * 0.3, 16)
		if z.gives > 0:
			w.ink.wedge(to, U.r - 24, U.r - 7, -PI / 2, TAU * clampf(z.gives / U.gives, 0, 1), c, 0.9)
			if spark:
				w.puff(to, 60, null, 4, U.water, 150, 6, 0.7)
	if z.host != w.me or w.me.dead:
		return
	var p := w.at(w.me)
	var d := (to - p).normalized()
	for i in 3:   # three arrowheads that run ahead of them
		var s := fposmod(w.clock * 0.9 + i / 3.0, 1.0)
		var tip := p + d * (w.me.r + 60 + 120 * s)
		if tip.distance_to(to) > U.r + 20 and p.distance_to(to) > U.r + 60:
			for side in [-1.0, 1.0]:
				w.ink.line(tip, tip - d.rotated(side * 0.75) * 30, 8, U.c, 0.95 * sin(s * PI))

func event(e: Dictionary, near: bool) -> void:
	var U := Data.URN
	if e.what == "sings":
		songs.append({ pos = e.pos, l = HUM })
	if not near:
		return
	match e.what:
		"lands":
			w.puff(e.pos, 60, null, 26, U.c, 300, 7, 0.9, true)
		"taken":
			w.puff(e.pos, 70, null, 14, U.c, 200, 6, 0.8, true)
		"falls", "put":
			w.puff(e.pos, 40, null, 16, U.water, 240, 7, 0.7)
		"gone":
			w.puff(e.pos, 50, null, 22, U.c, 120, 8, 1.6, true)
		"home":
			w.puff(e.pos, 70, null, 34, U.water, 380, 8, 1.1)
			w.puff(e.pos, 70, null, 30, U.c, 300, 7, 1.3, true)

## The light it gives at night: [place, how far it reaches, how bright]
func lamps() -> Array:
	var z := Urn.the(w.g)
	var out := []
	var p := seen()
	if p != Vector2.INF:
		out.append([p, 420.0, 0.85])
	if z and z.host:
		out.append([GameMap.altars[z.to], 420.0, 0.7])
	return out
