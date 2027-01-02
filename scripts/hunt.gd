class_name Hunt
extends Node3D
## What Wolfe does, as a man and as a werewolf: his shot, the net, the claws, the change, the jaws and the howl, and where the weak ones are that he smells.
## Reads the match and never changes it.

const AMBER := Color("ffb050")
const BONE := Color("fff0d2")
const BLOOD := Color("ff6a3a")
const FUR := Color("4a4038")
const SMOKE := Color("cfc7b8")
const DUST := Color("a8906a")
const UNIT := 165.0 / 2.233      ## how long one unit of his models is on the map
const WIDE := 1.15               ## half as wide as the open net is, in those
const DRAPED := 2.27             ## how high it hangs over somebody, in those
const HAND := 118.0              ## how high his hand is as it lets go
const MUZZLE := 132.0            ## how high the barrel of his gun is

var w: World
var nets := {}                   ## zone id, or minus a hero's id -> the net that flies there or lies over them
var keep := {}
var laid: Array[Dictionary] = []     ## nets that came down on nobody
var rakes: Array[Dictionary] = []    ## the marks of his claws in the air
var streaks: Array[Dictionary] = []  ## shot on its way
var bites: Array[Dictionary] = []
var howls: Array[Dictionary] = []

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for k in nets:
		nets[k].queue_free()
	for l in laid:
		l.node.queue_free()
	nets.clear()
	for l in [laid, rakes, streaks, bites, howls]:
		l.clear()

static func _net(team: int) -> Node3D:
	var n := Node3D.new()
	var model := Figures._sculpted("res://models/wolfe_net.glb", 1.0)  # lying flat it has no height to go by
	var inner: Node3D = model.get_child(0)
	inner.scale = Vector3.ONE * UNIT
	inner.position = Vector3.ZERO
	n.add_child(model)
	Figures.dye(n, team, 0.6)
	return n

static func _clip(n: Node3D, what: String) -> void:
	var p: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	for a in p.get_animation_list():
		if a.get_slice("/", a.get_slice_count("/") - 1) == what:
			p.play(a)

## The net has come down. On whom, `tangled` tells.
func land(e: Dictionary) -> void:
	w.puff(e.pos, 12, null, 10, DUST, 170, 14, 0.6, true)
	if not e.empty:
		return
	var n := _net(e.team)
	add_child(n)
	n.position = Vector3(e.pos.x, 2, e.pos.y)
	n.rotation.y = -e.a
	n.scale = Vector3.ONE * e.r / (WIDE * UNIT)
	_clip(n, "land")
	laid.append({ node = n, t = 0.0 })

## His gun goes off at p, toward a. big: both charges at once.
func fire(p: Vector2, a: float, team: int, big: bool, reach: float, arc: float) -> void:
	var d := Vector2.from_angle(a)
	var q := p + d * 100
	w.puff(q, MUZZLE, a, 20 if big else 7, SMOKE, 330 if big else 170, 24 if big else 14, 1.3 if big else 0.9, true)
	w.puff(q, MUZZLE, a, 14 if big else 5, Sides.of(team, Color("ffb648")), 420 if big else 260, 9 if big else 6, 0.28 if big else 0.18)
	for i in 15 if big else 7:
		streaks.append({ p = q, a = a + randf_range(-0.5, 0.5) * arc, far = reach - 100 - randf() * reach * 0.12, t = -randf() * 0.25, team = team, big = big, h = MUZZLE })

## What is left of his shot goes on past the one it was meant for.
func scatter(e: Dictionary) -> void:
	for i in 5:
		streaks.append({ p = e.pos, a = e.a + randf_range(-1, 1) * Data.WOLFE.spread * 1.6, far = Data.WOLFE.spread_far * randf_range(0.7, 1.1), t = 0.0, team = e.team, big = false, h = 80.0 })

func rake(p: Vector2, a: float, team: int) -> void:
	rakes.append({ p = p, a = a, t = 0.0, team = team, by = null })
	w.puff(p + Vector2.from_angle(a) * 120, 50, a, 9, Sides.of(team, BONE), 300, 6, 0.3)

func bite(e: Dictionary) -> void:
	bites.append({ p = e.pos, a = e.a, t = 0.0, team = e.team })
	w.puff(e.pos, 70, null, 9, Sides.of(e.team, BLOOD), 230, 6, 0.35)

func howl(p: Vector2, r: float, team: int) -> void:
	howls.append({ p = p, r = r, t = 0.0, team = team })

## Man to wolf or back. What covers the moment between the two is fur and breath.
func turn(e: Dictionary) -> void:
	w.puff(e.pos, 70, null, 26, FUR, 210, 26, 0.9, true)
	w.puff(e.pos, 80, null, 16 if e.form else 8, Sides.of(e.team, AMBER), 330, 6, 0.5)

func pounce(e: Dictionary) -> void:
	w.puff(e.pos, 10, null, 18, DUST, 260, 20, 0.7, true)
	w.puff(e.pos, 30, null, 8, Sides.of(e.team, BONE), 260, 6, 0.3)
	for side in [-1, 1]:
		rakes.append({ p = e.pos, a = side * 1.2 + randf(), t = 0.25, team = e.team, by = null })

func frame(dt: float) -> void:
	keep.clear()
	for z in w.g.zones:
		if z.look == "net":
			_fly(z)
	for h in w.g.heroes:
		if h.dead or not w.shown(h):
			continue
		if h.tangled > 0:
			_over(h)
		if h.shove and fmod(w.clock, 0.05) < dt:
			w.puff(w.at(h), 10, null, 2, DUST, 70, 16, 0.5, true)
		if h.form:
			_time(h)
		if not Sides.foe(h.team):
			_scent(h)
	for l in laid:
		l.t += dt
		l.node.position.y = 2 - 40 * maxf(0, l.t - 1.3)
	_drop(laid, func(l): return l.t < 1.7)
	for r in rakes:
		r.t += dt / 0.3
		_claws(r)
	rakes = rakes.filter(func(r): return r.t < 1)
	for s in streaks:
		s.t += dt / (0.16 if s.big else 0.12)
		if s.t > 0:
			var d := Vector2.from_angle(s.a)
			var k := minf(s.t, 1)
			w.ink.line(s.p + d * s.far * maxf(0, k * 1.3 - 0.55), s.p + d * s.far * k, 1, Sides.of(s.team, Color("ffe0a0")), 0.9 * (1 - k * k), lerpf(s.h, 50, k), 7 if s.big else 5)
	streaks = streaks.filter(func(s): return s.t < 1)
	for b in bites:
		b.t += dt / 0.34
		_jaws(b)
	bites = bites.filter(func(b): return b.t < 1)
	for h in howls:
		h.t += dt / 0.6
		for i in 3:
			var k: float = h.t * 1.25 - i * 0.14
			if k > 0 and k < 1:
				var far: float = h.r * (1 - (1 - k) * (1 - k))
				w.ink.ring(h.p, far, 20 * (1 - k) + 3, Sides.of(h.team, BONE if i % 2 else AMBER), 0.75 * (1 - k), 8 + 40 * (1 - k))
	howls = howls.filter(func(h): return h.t < 1)
	for k in nets.keys():
		if not keep.has(k):
			nets[k].queue_free()
			nets.erase(k)

func _drop(l: Array[Dictionary], stays: Callable) -> void:
	for i in range(l.size() - 1, -1, -1):
		if not stays.call(l[i]):
			l[i].node.queue_free()
			l.remove_at(i)

## Out of his hand as a bundle, and open by the time it is there.
func _fly(z: Dictionary) -> void:
	keep[z.id] = true
	var n: Node3D = nets.get(z.id)
	if n == null:
		n = _net(z.team)
		nets[z.id] = n
		add_child(n)
		n.rotation.y = -z.a
		_clip(n, "fly")
	var t: float = z.t - w.blend * Game.STEP
	var k := clampf(1 - t / Data.WOLFE.flight, 0, 1)
	var full: float = z.r / (WIDE * UNIT)
	var from: Vector2 = z.from + Vector2.from_angle(z.a) * 85
	var p: Vector2 = from.lerp(z.pos, k)
	n.position = Vector3(p.x, lerpf(HAND, 20, k * k) + 110 * sin(PI * k) * (1 - 0.3 * k), p.y)
	n.scale = Vector3.ONE * lerpf(1.18, full, k)
	n.visible = w.in_view(p, 200)
	w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 0.9, k, w.clock * 0.02)

## It hangs over them for as long as it slows them.
func _over(h: Unit) -> void:
	var n: Node3D = nets.get(-h.id)
	if n == null:
		n = _net(1 - h.team)
		nets[-h.id] = n
		n.set_meta("since", w.clock)
		add_child(n)
		_clip(n, "caught")
	keep[-h.id] = true
	if not n.has_meta("fights") and w.clock - n.get_meta("since") > 0.58:
		n.set_meta("fights", true)
		_clip(n, "struggle")
	var p := w.at(h)
	n.visible = w.in_view(p, 200)
	n.position = Vector3(p.x, 0 - 60 * maxf(0, 0.25 - h.tangled), p.y)
	n.rotation.y = -h.face
	n.scale = Vector3.ONE * w.height_of(h) * 1.04 / (DRAPED * UNIT)

## How long he stays a beast.
func _time(h: Unit) -> void:
	var p := w.at(h)
	var c := Sides.of(h.team, AMBER)
	w.ink.ring(p, h.r * 1.5 + 14, 7, Color("14100c"), 0.4, 4)
	w.ink.wedge(p, h.r * 1.5 + 11, h.r * 1.5 + 17, -PI / 2, TAU * clampf(h.form_t / h.form_dur, 0.001, 0.999), c, 0.95, 5)

## Toward everyone he smells, stronger the closer they are.
func _scent(h: Unit) -> void:
	var p := w.at(h)
	for o in w.g.smelled(h):
		var q := w.at(o)
		var near := 1 - clampf(p.distance_to(q) / Game.gift(h, "scent"), 0, 1)
		var beat := 0.75 + 0.25 * sin(w.clock * (5 + 6 * near))
		var a := (q - p).angle()
		w.ink.arc(p, h.r * 1.5 + 22, h.r * 1.5 + 32, a - 0.24, 0.24, BLOOD, (0.5 + 0.5 * near) * beat, 6)
		w.ink.arc(p, h.r * 1.5 + 22, h.r * 1.5 + 32, a + 0.24, -0.24, BLOOD, (0.5 + 0.5 * near) * beat, 6)

## Four claws go round from his left to his right, one behind the other. When they hit they are straight ahead already.
func _claws(r: Dictionary) -> void:
	var k: float = clampf(r.t, 0, 1)
	var wide: float = Data.HEROES.wolfe.abilities.E.arc
	var head := wide * (1 - 0.5 * (1 - k) * (1 - k))
	var tail := minf(head, 1.5 * (1 - k) + 0.15)
	for i in 4:
		var far := 110 + i * 34.0
		w.ink.arc(r.p, far, far + 11 - i, r.a - wide / 2 + head - tail + 0.05 * i, tail, Sides.of(r.team, BONE if i % 2 else AMBER), 0.95 * (1 - k * k), 72 - i * 9)

## Two rows of teeth that meet.
func _jaws(b: Dictionary) -> void:
	var k := clampf(b.t * 2.4, 0, 1)
	var gone := clampf((b.t - 0.45) / 0.55, 0, 1)
	var c := Sides.of(b.team, BONE)
	var d := Vector2.from_angle(b.a)
	for side in [-1, 1]:
		var n: Vector2 = d.orthogonal() * side
		for i in 5:
			var x := (i - 2) * 24.0
			var root: Vector2 = b.p + d * x + n * (lerpf(95, 30, k * k) - absf(i - 2) * 9)
			w.ink.line(root, root - n * (44 - absf(i - 2) * 7), 17, c, 0.95 * (1 - gone), 110, 0)
