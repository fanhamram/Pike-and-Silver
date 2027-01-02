shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, shadows_disabled, fog_disabled;
// Light standing up from a shrine as troops step out of it: bright at the foot, rising in streaks, gone at the top.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 glow : source_color = vec3(1.0, 0.6, 0.2);
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.8);
uniform float strength = 1.0;
uniform float age = 0.0;
varying float up;

void vertex() {
	up = VERTEX.y / 430.0 + 0.5;
	VERTEX.y += 215.0;
	VERTEX.xz *= 1.0 - 0.35 * (1.0 - strength) * up;
}

void fragment() {
	float n = texture(noise, vec2(UV.x * 2.0, up * 0.22 - age * 0.9)).r * 0.6 + texture(noise, vec2(UV.x * 5.0, up * 0.10 - age * 1.5)).r * 0.4;
	float rim = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float k = pow(1.0 - up, 1.7) * smoothstep(0.34, 0.72, n + 0.25 * (1.0 - up)) * (0.5 + 0.35 * rim);
	k += pow(1.0 - up, 9.0) * 0.4;
	ALBEDO = mix(glow, core, smoothstep(0.35, 0.9, k)) * k * strength * 1.1;
}
