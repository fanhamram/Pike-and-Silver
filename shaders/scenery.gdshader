shader_type spatial;
render_mode cull_disabled;
// Trees, rocks and ruins: a painted texture that already holds most of its light, a little wind, and dark where your team cannot see.
// Anything tall sinks out of the way when it would hide your hero.
uniform sampler2D albedo_tex : filter_linear_mipmap;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform vec3 hero = vec3(-9999.0);
uniform float sinks = 1.0;
uniform float wind = 5.0;
uniform float painted = 0.55; // how much of the light is already in the texture
varying vec3 where;

void vertex() {
	vec2 at = MODEL_MATRIX[3].xz;
	vec2 d = at - hero.xz;
	float hide = sinks * smoothstep(170.0, 90.0, abs(d.x)) * smoothstep(-100.0, -20.0, d.y) * smoothstep(280.0, 180.0, d.y);
	VERTEX.y *= 1.0 - 0.78 * hide;
	VERTEX.xz *= 1.0 - 0.35 * hide;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	float t = TIME * 1.3 + at.x * 0.004 + at.y * 0.003;
	w.x += (sin(t) + 0.4 * sin(t * 2.7 + w.y * 0.05)) * wind * UV2.x;
	w.y += sin(t * 1.9 + w.x * 0.06) * wind * 0.35 * UV2.x;
	where = w.xyz;
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
	vec3 c = pow(texture(albedo_tex, UV).rgb * COLOR.rgb, vec3(1.3));
	c *= mix(vec3(0.34, 0.4, 0.46), vec3(1.0), texture(sight, where.xz / map_size).r);
	ALBEDO = c * (1.0 - painted) * 0.75;
	EMISSION = c * painted * 0.92;
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
