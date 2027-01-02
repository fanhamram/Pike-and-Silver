class_name Wildfire
extends Flames
## Brush on fire, and the lightning that starts most of it. The plants themselves char and grow back in shaders/scenery.gdshaderinc.
## Reads the match and never changes it. Its flames are nobody's, so they look the same to both sides.

const B := Data.WILDFIRE
const SKY := Color("cfe0ff")

var spots := {}                      ## strip -> where its flames stand
var bolts: Array[Dictionary] = []    ## lightning just fallen: { node, mat, at, t }
var fires := PackedVector4Array()    ## for the shader, strip by strip, counted from 1: where the fire began, how long ago, and how long until all has grown back
var smokes := 0.0

func clear() -> void:
	for b in bolts:
		b.node.queue_free()
	bolts.clear()

func frame(dt: float) -> void:
	for i: Ink in [cards, burnt]:
		i.begin()
		i.material_override.set_shader_parameter("noise", w.noise_tex)
	whose = Sides.mine
	fires.resize(40)
	fires.fill(Vector4(0, 0, -1, 0))
	smokes += dt
	var smoke := smokes > 0.22
	if smoke:
		smokes = 0
	for z in w.g.zones:
		if z.look == "wildfire":
			var left: float = z.t - w.blend * Game.STEP
			var age: float = z.dur - left
			fires[z.strip + 1] = Vector4(z.from.x, z.from.y, age, left)
			if w.in_view(z.pos, 420):
				_burning(z, age, left, smoke)
		elif z.look == "bolt" and w.in_view(z.pos, z.r + 60):
			_brewing(z)
	for m in w.brushes:
		m.set_shader_parameter("fire", fires)
	for b in bolts:
		b.t += dt
		b.mat.albedo_color.a = maxf(0, 1 - b.t / 0.42) * (1.0 if fmod(b.t, 0.15) < 0.10 else 0.4)
		shine(b.at, 150, 150, SKY, 0.8 * b.mat.albedo_color.a)
		for r in [330.0, 210.0, 110.0]:
			w.ink.disc(b.at, r, SKY, 0.16 * b.mat.albedo_color.a, 5)
		if b.t > 0.42:
			b.node.queue_free()
	bolts = bolts.filter(func(b): return b.t <= 0.42)
	for i: Ink in [cards, burnt]:
		i.end()

func _spots(n: int) -> PackedVector2Array:
	if not spots.has(n):
		var b: Dictionary = GameMap.brush[n]
		var out := PackedVector2Array()
		var long: float = TAU / GameMap.RING_PARTS * b.r if b.has("r") else b.a.distance_to(b.b) + GameMap.BRUSH_R * 1.4
		var many := int(long / 17)
		for i in many:
			var k := (i + 0.5) / many
			var off := (_own(i * 5 + n) - 0.5) * GameMap.BRUSH_R * 1.6
			if b.has("r"):
				out.append(b.c + Vector2.from_angle(b.turn + k * TAU / GameMap.RING_PARTS) * (b.r + off))
			else:
				var d: Vector2 = (b.b - b.a).normalized()
				out.append((b.a + b.b) / 2 + d * (k - 0.5) * long + d.orthogonal() * off)
		spots[n] = out
	return spots[n]

func _burning(z: Dictionary, age: float, left: float, smoke: bool) -> void:
	var at := _spots(z.strip)
	var cold := clampf(left / B.grows, 0, 1)
	var hot := clampf(1 - (age - 2) / 14.0, 0, 1)
	var b: Dictionary = GameMap.brush[z.strip]
	var wide := GameMap.BRUSH_R * 1.06
	var spread := clampf(age / 1.8, 0, 1)
	if b.has("r"):
		for i in 7:
			var p: Vector2 = b.c + Vector2.from_angle(b.turn + (i + 0.5) / 7 * TAU / GameMap.RING_PARTS) * b.r
			burnt._put(burnt._round(p, wide, 3.2), Color.WHITE, 0.6 * cold * spread, Color(0, 0, hot * 0.8, spread))
	else:
		var d: Vector2 = (b.b - b.a).normalized()
		var x: Vector2 = d * (b.a.distance_to(b.b) + wide * 2)
		var s := d.orthogonal() * wide * 2
		burnt._put(Transform3D(Basis(Vector3(x.x, 0, x.y), Vector3.UP, Vector3(s.x, 0, s.y)), Vector3(z.pos.x, 3.2, z.pos.y)), Color.WHITE, 0.8 * cold * spread, Color(4, 0, hot, 1))
	if age > B.burns + 12:
		return
	for i in at.size():
		var since: float = age - at[i].distance_to(z.from) / B.pace
		if since <= 0:
			continue
		var own := _own(i * 3 + z.strip)
		var up := clampf(since * 4, 0, 1) * clampf((B.burns - 0.6 + own - since) / 1.5, 0, 1)
		if up > 0:
			var s := (118.0 + 92.0 * own) * up * (0.86 + 0.14 * sin(w.clock * 3.3 + i * 2.1))
			flame(at[i], 16, s * 0.72, s, own, up * (0.85 + 0.15 * own), Vector2(0.12 * sin(w.clock * 1.7 + i), 0))
			if i % 4 == 0:
				_sparks(at[i], 30, 2, 230, up, own)
		if smoke and (i + int(w.clock * 5)) % 9 == 0 and since > 0.4:
			w.puff(at[i], 70 if up > 0 else 12, null, 1, Color("4a4440") if up > 0 else Color("8d8680"), 70 if up > 0 else 30, 26 if up > 0 else 13, 1.7, true)
	if age < B.burns + 1:
		shine(z.pos, 50, 260, FIRE, 0.34 * clampf(age, 0, 1) * clampf(B.burns + 1 - age, 0, 1))

## The air over the place crackles before the lightning strikes.
func _brewing(z: Dictionary) -> void:
	var k := clampf(1 - (z.t - w.blend * Game.STEP) / z.dur, 0, 1)
	w.marks.area(z.pos, z.r, Color("ffc857"), 0.5 + 0.5 * k, k, w.clock * 0.03)
	for i in 3 + int(6 * k):
		var t := floorf(w.clock * 11 + i * 0.37)
		var a := _own(t * 3 + i * 7) * TAU
		var p: Vector2 = z.pos + Vector2.from_angle(a) * z.r * sqrt(_own(t * 5 + i))
		for j in 3:
			var q := p + Vector2(_own(t + j * 11 + i) - 0.5, _own(t * 2 + j * 13 + i) - 0.5) * 60
			w.ink.line(p, q, 2.5, SKY, 0.5 + 0.5 * k, 60 + 40 * _own(t + i), 1)
			p = q

## It strikes.
func strike(p: Vector2) -> void:
	if not w.in_view(p, 200):
		return
	var v := PackedVector3Array()
	_branch(v, Vector3.ZERO, 1500, 15, 46, 3)
	var shades := PackedColorArray()
	shades.resize(v.size())
	for i in v.size():
		shades[i] = Color(0.45, 0.6, 1.0, 0.15) if i / 6 % 3 == 0 else Color(0.7, 0.82, 1, 0.55) if i / 6 % 3 == 1 else Color.WHITE
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_COLOR] = shades
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.no_depth_test = true
	mat.vertex_color_use_as_albedo = true
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = Vector3(p.x, 0, p.y)
	add_child(node)
	bolts.append({ node = node, mat = mat, at = p, t = 0.0 })
	w.puff(p, 30, null, 26, Color("ffe9b0"), 420, 7, 0.6)
	w.puff(p, 20, null, 12, Color("5a524c"), 200, 30, 1.3, true)

## One jagged line up from `from`, as a flat ribbon that faces the camera, with a few thinner ones splitting off.
func _branch(v: PackedVector3Array, from: Vector3, high: float, wide: float, jag: float, forks: int) -> void:
	var n := maxi(3, int(high / 85))
	var a := from
	for i in n:
		var b := from + Vector3(randf_range(-jag, jag) + high * 0.10 * (i + 1) / n, high * (i + 1) / n, 0)
		for s: float in [1.9, 1.0, 0.45]:   # a glow, a pale edge and a white heart
			var x := Vector3(wide * s, 0, 0)
			v.append_array([a - x, a + x, b + x, a - x, b + x, b - x])
		if forks > 0 and i > 2 and randf() < 0.35:
			_branch(v, b, randf_range(-420, -200), wide * 0.45, jag * 0.7, 0)
			forks -= 1
		a = b
