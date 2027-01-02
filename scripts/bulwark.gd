class_name Bulwark
extends Node3D
## What keeps Swan's side safe: the ring of war wagons, the ground his planted shield covers, and the links along which his armor is shared.
## Reads the match and never changes it.

const STEEL := Color("bcd8f4")   ## how light it is: Sides turns it blue or red
const DUST := Color("a8906a")
const REACH := 135.0             ## how far out the cover of the planted shield is drawn
const TALL := 240.0              ## from the ground to the top of a wagon's flagpole
const ROLL := 0.32               ## how long the wagons take to close up, and to drive off again

var w: World
var rings := {}                  ## zone id -> its wagons
var bashes: Array[Dictionary] = []
var rang := -1.0                 ## when something last rang on iron or wood

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for id in rings:
		for n in rings[id]:
			n.queue_free()
	rings.clear()
	bashes.clear()
	rang = -1.0

func bash(p: Vector2, a: float, team: int) -> void:
	bashes.append({ p = p, a = a, t = 0.0, team = team })
	w.puff(p + Vector2.from_angle(a) * 150, 60, a, 10, Sides.of(team, STEEL), 260, 7, 0.3)

## Something was stopped here. True when it should be heard: a hail of shots does not ring for each one.
func clank(p: Vector2, wood: bool) -> bool:
	w.puff(p, 75, null, 5, Color("c89a62") if wood else Color("ffe9b0"), 190, 5, 0.28)
	if absf(w.clock - rang) < 0.09:
		return false
	rang = w.clock
	return true

func frame(dt: float) -> void:
	var on := {}
	for z in w.g.forts:
		if w.growths._lit(z.pos):
			on[z.id] = true
			_ring(z)
	for id in rings.keys():
		if not on.has(id):
			for n in rings[id]:
				n.queue_free()
			rings.erase(id)
	for h in w.g.heroes:
		if h.sub != "swan" or h.dead or not w.shown(h):
			continue
		if h.brace:
			_cover(h)
		if h.ranks.E > 0 and not Sides.foe(h.team):
			for o in w.g.linked(h):
				_link(w.at(h), w.at(o), h.r, o.r, Sides.of(h.team, STEEL))
	for b in bashes:
		b.t += dt / 0.28
		var d := Vector2.from_angle(b.a)
		var k := 1 - (1 - minf(b.t, 1)) * (1 - minf(b.t, 1))
		w.ink.arc(b.p + d * (40 + 130 * k), 62, 74, b.a - 1.1, 2.2, Sides.of(b.team, STEEL), 0.9 * (1 - b.t), 60)
	bashes = bashes.filter(func(b): return b.t < 1)

## The wagons roll in from outside, one behind the other, and close the ring. At the end they drive off.
func _ring(z: Dictionary) -> void:
	var t: float = z.t - w.blend * Game.STEP
	var age: float = z.dur - t
	var c := Sides.mark(z.team)
	var k := clampf(age / ROLL, 0, 1)
	var out := 1 - k * k * (3 - 2 * k) + pow(1 - clampf(t / ROLL, 0, 1), 2)  # 0 when they stand in the ring
	w.marks.reach(z.pos, z.r, c, 0.9 * clampf(t * 4, 0, 1), 0, 0, 7)
	w.ink.wedge(z.pos, z.r - 62, z.r - 54, -PI / 2, TAU * clampf(t / z.dur, 0, 1), c, 0.55, 4)  # how long it still holds
	var n: int = Data.SWAN.wagons
	if not rings.has(z.id):
		rings[z.id] = []
		for i in n:
			var f := Node3D.new()
			f.add_child(Figures._sculpted("res://models/swan_wagon.glb", TALL, null, Color.WHITE, true))
			add_child(f)
			Figures.dye(f, z.team)
			rings[z.id].append(f)
	for i in n:
		var a: float = z.a + (i + 0.5) * TAU / n - out * 0.55
		var p: Vector2 = z.pos + Vector2.from_angle(a) * (z.r + out * 210)
		var f: Node3D = rings[z.id][i]
		f.visible = w.in_view(p, 260)
		f.position = Vector3(p.x, 3 * sin(age * 50 + i) * minf(out, 1), p.y)
		f.rotation.y = -a + out * 0.35
		f.scale = Vector3.ONE * clampf(1.15 - 0.7 * out, 0.05, 1)
		if out > 0.05 and fmod(w.clock + i * 0.013, 0.05) < 0.02:
			w.puff(p, 10, null, 2, DUST, 90, 20, 0.7, true)

## The ground in front of the shield, and how long it will stand.
func _cover(h: Unit) -> void:
	var p := w.at(h)
	var c := Sides.mark(h.team)
	var wide: float = Data.SWAN.arc
	cover(p, h.brace.dir, c)
	w.ink.wedge(p, REACH + 6, REACH + 13, h.brace.dir - wide / 2, wide * clampf(h.brace.t / h.brace.dur, 0, 1), Sides.of(h.team, STEEL), 0.95, 5)

## What a shield planted at p covers.
func cover(p: Vector2, dir: float, c: Color, o := 1.0) -> void:
	var a0: float = dir - Data.SWAN.arc / 2
	w.ink.wedge(p, 44, REACH, a0, Data.SWAN.arc, c, 0.42 * o, 4)
	w.ink.wedge(p, REACH - 5, REACH, a0, Data.SWAN.arc, c, o, 5)
	for side in [0.0, 1.0]:
		var d := Vector2.from_angle(a0 + side * Data.SWAN.arc)
		w.ink.line(p + d * 44, p + d * REACH, 5, c, o, 5)

## Plates of light that run from him to whoever shares his armor.
func _link(from: Vector2, to: Vector2, r0: float, r1: float, c: Color) -> void:
	var d := (to - from).normalized()
	var a := from + d * (r0 + 14)
	var b := to - d * (r1 + 14)
	if (b - a).dot(d) < 20:
		return
	w.ink.line(a, b, 3, c, 0.28, 8)
	var n := maxi(2, int(a.distance_to(b) / 130))
	for i in n:
		var k := fposmod(w.clock * 0.35 + i / float(n), 1.0)
		w.ink.disc(a.lerp(b, k), 6, c, 0.75 * sin(k * PI), 9)
	w.ink.ring(to, r1 * 1.5 + 12, 4, c, 0.5, 5)
