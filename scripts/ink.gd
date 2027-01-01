class_name Ink
extends MultiMeshInstance3D
## Flat coloured shapes drawn on the ground each frame: rings, slices, shot trails. Where abilities land is drawn by Marks.

const MOST := 400
var n := 0

func _init(look: Shader = preload("res://shaders/ink.gdshader"), priority := 5) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	quad.orientation = PlaneMesh.FACE_Y
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = quad
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	material_override = ShaderMaterial.new()
	material_override.shader = look
	material_override.render_priority = priority
	cast_shadow = SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-3000, -10, -3000), Vector3(17000, 500, 17000))

func begin() -> void:
	n = 0

func end() -> void:
	multimesh.visible_instance_count = n

func _put(t: Transform3D, c: Color, a: float, k: Color) -> void:
	if n >= MOST:
		return
	c.a = a
	multimesh.set_instance_transform(n, t)
	multimesh.set_instance_color(n, c)
	multimesh.set_instance_custom_data(n, k)
	n += 1

func _round(p: Vector2, r: float, h: float) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3(r * 2, 1, r * 2)), Vector3(p.x, h, p.y))

func disc(p: Vector2, r: float, c: Color, a := 1.0, h := 3.0) -> void:
	_put(_round(p, r, h), c, a, Color(0, 0, 0, 0))

func ring(p: Vector2, r: float, w: float, c: Color, a := 1.0, h := 3.0) -> void:
	_put(_round(p, r + w / 2, h), c, a, Color(1, (r - w / 2) / (r + w / 2), 0, 0))

func dashes(p: Vector2, r: float, w: float, c: Color, a: float, turn: float, count := 0) -> void:
	_put(_round(p, r + w / 2, 3), c, a, Color(2, (r - w / 2) / (r + w / 2), turn, count if count else roundf(r / 18)))

## A sweep that fades toward its start: from angle a0, going round by `turn` radians, the other way when that is negative.
func arc(p: Vector2, r0: float, r1: float, a0: float, turn: float, c: Color, a := 1.0, h := 3.0) -> void:
	_put(_round(p, r1, h), c, a, Color(3, r0 / r1, fposmod(a0 / TAU, 1.0), turn / TAU))

## An even slice of a ring.
func wedge(p: Vector2, r0: float, r1: float, a0: float, turn: float, c: Color, a := 1.0, h := 3.0) -> void:
	_put(_round(p, r1, h), c, a, Color(5, r0 / r1, fposmod(a0 / TAU, 1.0), turn / TAU))

func line(a: Vector2, b: Vector2, w: float, c: Color, o := 1.0, h := 3.0, w1 := -1.0) -> void:
	if w1 < 0:
		w1 = w
	var d := b - a
	var l := maxf(d.length(), 0.5)
	var wide := maxf(maxf(w, w1), 0.5)
	var x := Vector3(d.x, 0, d.y)
	var z := Vector3(-d.y, 0, d.x) / l * wide
	var m := (a + b) / 2
	_put(Transform3D(Basis(x, Vector3.UP, z), Vector3(m.x, h, m.y)), c, o, Color(4, w / wide, 0, w1 / wide))
