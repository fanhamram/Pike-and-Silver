class_name Showers
extends MultiMeshInstance3D
## What a storm looks and sounds like: the darker light, the rain and where it lands, and flashes behind the clouds. The ground, the river and everything that bends in the wind
## are told through four shader globals and do the rest themselves, see shaders/land.gdshaderinc. When it storms is in scripts/weather.gd.

const DROPS := 1500
const GREY := Color(0.84, 0.89, 0.95)   ## the light under the clouds, by day
const RUN := 46.0                       ## how fast the river looks on a dry day, in game units a second

var rain_mat := ShaderMaterial.new()
var ran := 0.0        ## how far the river has run
var wet := 0.0

func _init() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 11
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = quad
	multimesh.instance_count = DROPS
	for i in DROPS:
		multimesh.set_instance_transform(i, Transform3D.IDENTITY)
		multimesh.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	rain_mat.shader = preload("res://shaders/showers.gdshader")
	material_override = rain_mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-3000, -10, -3000), Vector3(17000, 1500, 17000))
	visible = false

## The colour the clouds leave of the daylight `c`.
static func light(g: Game, c: Color) -> Color:
	var k := Weather.dull(g)
	var grey := GREY.lerp(Color(0.86, 0.88, 0.92), g.gloom)   # by night there is little left to take away
	var f := Weather.flash(g) * lerpf(0.16, 0.5, g.gloom)
	return c * Color.WHITE.lerp(grey, k) + Color(0.8, 0.9, 1.0) * f

func frame(g: Game, at: Vector2, dt: float) -> void:
	wet = Weather.wet(g)
	visible = wet > 0
	rain_mat.set_shader_parameter("centre", at)
	ran += RUN * (1 + 1.5 * wet) * dt
	RenderingServer.global_shader_parameter_set("overcast", Weather.dull(g))
	RenderingServer.global_shader_parameter_set("rain", wet)
	RenderingServer.global_shader_parameter_set("damp", Weather.damp(g))
	RenderingServer.global_shader_parameter_set("stream", ran)
