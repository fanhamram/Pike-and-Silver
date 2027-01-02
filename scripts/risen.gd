class_name Risen
extends Node3D
## What Osman's dead leave on the ground, the archers who shoot with him, and the arrows they bring down. The swordsmen and the banner themselves are figures like any other unit.
## Reads the match and never changes it.

const SOUL := Color("3fe0e6")    ## the light in the dead. Sides turns an enemy's red
const EARTH := Color("7a5a3c")
const CLOD := Color("4e3826")
const MANY := 300                ## arrows drawn at a time
const EACH := 7                  ## arrows that come down for each archer
const FALL := 0.2                ## how long before they land they come into sight
const STAND := 1.1               ## how long they stand in the ground
const SINK := 0.7                ## how long bones lie before the ground takes them back

var w: World
var archers := {}                ## hero id -> those who shoot with him
var rains: Array[Dictionary] = []    ## volleys in the air, and the arrows left standing in the ground
var flock := MultiMeshInstance3D.new()    ## every arrow of them
var tails := MultiMeshInstance3D.new()    ## and the light each draws behind it
var bones: Array[Dictionary] = []    ## the dead who fell, lying where they fell
var holes: Array[Dictionary] = []    ## broken ground

func _init(world: World) -> void:
	w = world
	var shot := Figures.shot({ look = "deadshot" })
	var arrow: MeshInstance3D = shot.find_children("*", "MeshInstance3D", true, false)[0]
	var streak := BoxMesh.new()
	streak.size = Vector3(1, 3, 3)
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.vertex_color_use_as_albedo = true
	glow.vertex_color_is_srgb = true
	var lit := glow.duplicate()   # Figures has no materials yet when this is made
	lit.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	for q in [[flock, arrow.mesh, lit], [tails, streak, glow]]:
		q[0].multimesh = MultiMesh.new()
		q[0].multimesh.transform_format = MultiMesh.TRANSFORM_3D
		q[0].multimesh.use_colors = true
		q[0].multimesh.mesh = q[1]
		q[0].multimesh.instance_count = MANY
		q[0].multimesh.visible_instance_count = 0
		q[0].material_override = q[2]
		q[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q[0].custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
		add_child(q[0])
	shot.free()

func clear() -> void:
	for k in archers:
		for a in archers[k].men:
			a.queue_free()
	archers.clear()
	rains.clear()
	for b in bones:
		b.f.queue_free()
	bones.clear()
	holes.clear()

## The ground breaks open at p.
func dig(p: Vector2, r: float, team: int, big := false) -> void:
	holes.append({ p = p, r = r, t = 0.0, big = big, team = team })
	w.puff(p, 10, null, 12 if big else 7, CLOD, 230 if big else 160, 8, 0.6)
	w.puff(p, 14, null, 6 if big else 3, EARTH, 110, 18, 0.8, true)
	w.puff(p, 20, null, 8 if big else 4, Sides.of(team, SOUL), 190, 4, 0.6)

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
	_rain(dt)
	for o in holes:
		o.t += dt
		var a: float = clampf(o.t * 12, 0, 1) * clampf((2.2 - o.t) * 1.2, 0, 1)
		w.ink.disc(o.p, o.r, Color("241710"), 0.6 * a, 3)
		w.ink.ring(o.p, o.r, 9, EARTH, 0.8 * a, 3.5)
		w.ink.disc(o.p, o.r * 0.7, Sides.of(o.team, SOUL), 0.55 * clampf(1 - o.t * 1.5, 0, 1), 4)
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
	var c := Sides.area(u.team, u.maker.id, SOUL)
	var wide: float = u.splash * clampf(age * 5, 0.05, 1)
	w.marks.area(u.pos, wide, c, 0.8 * a, 0, w.clock * 0.008)
	var k := clampf(1 - u.beat / Data.OSMAN.every, 0, 1)  # a wave runs out from the pole each time it is about to raise another
	w.ink.ring(u.pos, wide * k, 7, c, 0.45 * (1 - k) * a, 4)

## His growing strength: his soul burns brighter (see Figure.glow), sparks rise off him, and he himself sees how far along it is.
func _drums(h: Unit) -> void:
	if h.fervor <= 0 or w.g._drums(h) <= 0:
		return
	var p := w.at(h)
	var c := Sides.of(h.team, SOUL)
	if h == w.me:
		w.ink.arc(p, h.r * 1.5 + 11, h.r * 1.5 + 18, -PI / 2, TAU * h.fervor, c, 0.95, 5)
	if h.veil > 0:
		return
	for i in int(h.fervor * 5.99):
		var k := fmod(w.clock * 0.8 + i * 0.37, 1.0)
		w.ink.disc(p + Vector2.from_angle(i * 2.4 + k * 2) * h.r * (1.1 - 0.4 * k), 7 * (1 - k * 0.5), c, 0.9 * (1 - k), 20 + k * 190)

## Where his archers stand, seen from him: x is ahead, y to the side. A rank on either side of him, then one behind.
static func places(n: int) -> Array[Vector2]:
	var out: Array[Vector2] = [Vector2(0, -78), Vector2(0, 78)]
	if n >= 6:
		out.append_array([Vector2(-26, -152), Vector2(-26, 152)])
	var back := n - out.size()
	for i in back:
		out.append(Vector2(-84, (i - (back - 1) / 2.0) * 84))
	return out

func _call(h: Unit) -> void:
	var men := []
	for o in places(int(w.g.num(h, "Q", "archers"))):
		var f := Figures.archer()
		Figures.dye(f, h.team)
		var p: Vector2 = w.at(h) + o.rotated(h.cast.dir)
		f.position = Vector3(p.x, 0, p.y)
		f.rotation.y = -h.cast.dir
		add_child(f)
		f.player.play(f._find("volley"))
		men.append(f)
		dig(p, 26, h.team)
	archers[h.id] = { men = men, h = h, t = h.cast.dur - h.cast.t, loose = false }

## Keeps them in step with him. They shoot when he does; if he is stopped they fall apart. True once they are gone.
func _shoot(a: Dictionary, dt: float) -> bool:
	a.t += dt
	var on: bool = a.h.cast and a.h.cast.key == "Q"
	if on:
		a.t = minf(a.h.cast.dur - a.h.cast.t, a.h.cast.dur)
	elif not a.loose and (a.h.dead or a.h.stun > 0):
		for f: Figure in a.men:
			dig(Vector2(f.position.x, f.position.z), 20, a.h.team)
			f.queue_free()
		return true
	else:
		a.loose = true
	var long: float = a.men[0].player.current_animation_length
	for f: Figure in a.men:
		f.visible = w.in_view(Vector2(f.position.x, f.position.z), 150)
		f.player.seek(minf(a.t, long - 0.01), true)
		if a.t >= long:
			f.queue_free()
	return a.t >= long

## The volley: up from every bow, out of sight, and down on the circle. The circle is there from the moment they shoot, for both sides to see.
func _rain(dt: float) -> void:
	for z in w.g.zones:
		if z.look != "rain" or not w.in_view(z.pos, z.r + 200) or not w.growths._lit(z.pos):
			continue
		var k := clampf(1 - (z.t - w.blend * Game.STEP) / z.dur, 0, 1)
		w.marks.area(z.pos, z.r, Sides.area(z.team, z.src.id), 1, k, w.clock * 0.02)
		w.ink.disc(z.pos, z.r * 0.96, Color("10181c"), 0.28 * k, 3)  # the shadow of what is coming
		if z.has("shown"):
			continue
		z.shown = true
		var from := [w.at(z.src)]
		for o in places(z.archers):
			from.append(from[0] + o.rotated(z.a))
		var arrows := []
		var n: int = from.size() * EACH
		for i in n:
			var to: Vector2 = z.pos + Vector2.from_angle(i * 2.39996 + z.id) * (z.r - 12) * sqrt((i + 0.5) / n)
			arrows.append({ from = from[i % from.size()], to = to, t = z.dur + fmod(i * 0.618, 1.0) * 0.16 - 0.06, lean = fmod(i * 0.37, 1.0) })
		rains.append({ t = 0.0, team = z.team, a = z.a, arrows = arrows, stop = z.dur + 0.2 + STAND })
	var n := 0
	var far := 0
	for r in rains:
		r.t += dt
		var d := Vector3(cos(r.a), 0, sin(r.a))
		var c := Sides.of(r.team, SOUL)
		for i in r.arrows.size():
			if n >= MANY:
				break
			var a: Dictionary = r.arrows[i]
			var down: Vector3 = (d * (0.34 + 0.22 * a.lean) + Vector3.DOWN).normalized()
			var at := Vector3(a.to.x, 12, a.to.y)
			var left: float = a.t - r.t
			var dir: Vector3 = down
			if left > FALL:
				var up: float = r.t - 0.04 * (i / (r.arrows.size() / EACH))  # each bow's arrows leave one after the other
				if up < 0 or up > 0.26:
					continue
				dir = (d * 0.62 + Vector3.UP).normalized()
				at = Vector3(a.from.x, 105, a.from.y) + d * 30 + dir * up * 2600
			elif left > 0:
				at -= down * left * 3300
			elif r.t > r.stop - 0.35:
				at.y -= 70 * (r.t - r.stop + 0.35) / 0.35
			var x: Vector3 = dir.normalized()
			var z_: Vector3 = x.cross(Vector3.UP if absf(x.y) < 0.99 else Vector3.RIGHT).normalized()
			flock.multimesh.set_instance_transform(n, Transform3D(Basis(x, z_.cross(x), z_).scaled_local(Vector3.ONE * 1.35), at - x * (36 if left <= 0 else 0)))
			flock.multimesh.set_instance_color(n, Sides.of(r.team, Color.WHITE))
			n += 1
			if left > 0:
				tails.multimesh.set_instance_transform(far, Transform3D(Basis(x * 170, z_.cross(x) * 1.5, z_ * 1.5), at - x * 115))
				tails.multimesh.set_instance_color(far, Color(c, 0.5))
				far += 1
	flock.multimesh.visible_instance_count = n
	tails.multimesh.visible_instance_count = far
	rains = rains.filter(func(r): return r.t < r.stop)

## They land.
func land(p: Vector2, r: float, team: int) -> void:
	for i in 9:
		var q := p + Vector2.from_angle(i * 2.39996) * r * 0.9 * sqrt((i + 0.5) / 9.0)
		w.puff(q, 8, null, 2, EARTH, 120, 12, 0.5, true)
		w.puff(q, 12, null, 2, Sides.of(team, SOUL), 170, 4, 0.35)
