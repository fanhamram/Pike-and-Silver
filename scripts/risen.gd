class_name Risen
extends Node3D
## What Osman's dead leave on the ground, and the two archers who shoot beside him. The swordsmen and the banner themselves are figures like any other unit.
## Reads the match and never changes it.

const SOUL := Color("3fe0e6")    ## the light in the dead
const EARTH := Color("7a5a3c")
const CLOD := Color("4e3826")
const SINK := 0.7                ## how long bones lie before the ground takes them back

var w: World
var archers := {}                ## hero id -> the two who shoot with him
var bones: Array[Dictionary] = []    ## the dead who fell, lying where they fell
var holes: Array[Dictionary] = []    ## broken ground

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for k in archers:
		for a in archers[k].two:
			a.queue_free()
	archers.clear()
	for b in bones:
		b.f.queue_free()
	bones.clear()
	holes.clear()

## The ground breaks open at p.
func dig(p: Vector2, r: float, big := false) -> void:
	holes.append({ p = p, r = r, t = 0.0, big = big })
	w.puff(p, 10, null, 12 if big else 7, CLOD, 230 if big else 160, 8, 0.6)
	w.puff(p, 14, null, 6 if big else 3, EARTH, 110, 18, 0.8, true)
	w.puff(p, 20, null, 8 if big else 4, SOUL, 190, 4, 0.6)

## A figure whose unit is dead falls down here, and is gone a moment later.
func drop(f: Figure) -> void:
	f.down()
	bones.append({ f = f, t = 0.0, long = f.player.current_animation_length, y = f.position.y })

func frame(dt: float) -> void:
	for h in w.g.heroes:
		if h.sub == "osman" and not h.dead and w.shown(h):
			_drums(h)
			if h.cast and h.cast.key == "Q" and not archers.has(h.id) and h.cast.dur - h.cast.t < 0.2:
				_call(h)
	for k in archers.keys():
		if _shoot(archers[k], dt):
			archers.erase(k)
	for o in holes:
		o.t += dt
		var a: float = clampf(o.t * 12, 0, 1) * clampf((2.2 - o.t) * 1.2, 0, 1)
		w.ink.disc(o.p, o.r, Color("241710"), 0.6 * a, 3)
		w.ink.ring(o.p, o.r, 9, EARTH, 0.8 * a, 3.5)
		w.ink.disc(o.p, o.r * 0.7, SOUL, 0.55 * clampf(1 - o.t * 1.5, 0, 1), 4)
	holes = holes.filter(func(o): return o.t < 2.2)
	for b in bones:
		b.t += dt
		b.f.position.y = b.y - 60 * maxf(0, b.t - b.long) / SINK
	bones = bones.filter(func(b):
		if b.t < b.long + SINK:
			return true
		b.f.queue_free()
		return false)
	for u in w.g.units:
		if u.sub == "banner" and not u.dead and w.shown(u):
			_ground(u)

## The reach of a banner: who is inside is slowed.
func _ground(u: Unit) -> void:
	var age: float = Data.OSMAN.banner_time - u.life
	var a := clampf(u.life * 3, 0, 1)
	var c := Marks.THEIRS if w.me and u.team != w.me.team else SOUL
	var wide: float = u.splash * clampf(age * 5, 0.05, 1)
	w.marks.area(u.pos, wide, c, 0.8 * a, 0, w.clock * 0.008)
	var k := clampf(1 - u.beat / Data.OSMAN.every, 0, 1)  # a wave runs out from the pole each time it is about to raise another
	w.ink.ring(u.pos, wide * k, 7, c, 0.45 * (1 - k) * a, 4)

## His growing strength: his soul burns brighter (see Figure.glow), sparks rise off him, and he himself sees how far along it is.
func _drums(h: Unit) -> void:
	if h.fervor <= 0 or w.g._drums(h) <= 0:
		return
	var p := w.at(h)
	if h == w.me:
		w.ink.arc(p, h.r * 1.5 + 11, h.r * 1.5 + 18, -PI / 2, TAU * h.fervor, SOUL, 0.95, 5)
	if h.veil > 0:
		return
	for i in int(h.fervor * 5.99):
		var k := fmod(w.clock * 0.8 + i * 0.37, 1.0)
		w.ink.disc(p + Vector2.from_angle(i * 2.4 + k * 2) * h.r * (1.1 - 0.4 * k), 7 * (1 - k * 0.5), SOUL, 0.9 * (1 - k), 20 + k * 190)

func _call(h: Unit) -> void:
	var two := []
	var side: Vector2 = Vector2.from_angle(h.cast.dir).orthogonal() * Data.OSMAN.gap
	for i in [-1, 1]:
		var f := Figures.archer()
		var p: Vector2 = w.at(h) + side * i
		f.position = Vector3(p.x, 0, p.y)
		f.rotation.y = -h.cast.dir
		add_child(f)
		f.player.play(f._find("volley"))
		two.append(f)
		dig(p, 26)
	archers[h.id] = { two = two, h = h, t = h.cast.dur - h.cast.t, loose = false }

## Keeps the two in step with him. They shoot when he does; if he is stopped they fall apart. True once they are gone.
func _shoot(a: Dictionary, dt: float) -> bool:
	a.t += dt
	var on: bool = a.h.cast and a.h.cast.key == "Q"
	if on:
		a.t = minf(a.h.cast.dur - a.h.cast.t, a.h.cast.dur)
	elif not a.loose and (a.h.dead or a.h.stun > 0):
		for f: Figure in a.two:
			dig(Vector2(f.position.x, f.position.z), 20)
			f.queue_free()
		return true
	else:
		a.loose = true
	var long: float = a.two[0].player.current_animation_length
	for f: Figure in a.two:
		f.visible = w.in_view(Vector2(f.position.x, f.position.z), 150)
		f.player.seek(minf(a.t, long - 0.01), true)
		if a.t >= long:
			f.queue_free()
	return a.t >= long
