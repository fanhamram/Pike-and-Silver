shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, shadows_disabled, specular_disabled;
// A wall of water that runs outward from where the great serpent came down. The mesh is flat: UV.x goes round it, UV.y over it, from its back to its front.
uniform sampler2D noise : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float far = 300.0;    // how far out it has come
uniform float high = 90.0;    // how high it stands
uniform float thin = 1.0;     // 1 whole, 0 gone
#include "res://shaders/hours.gdshaderinc"
varying float up;
varying float way;

void vertex() {
	float a = UV.x * TAU;
	float n = texture(noise, vec2(UV.x * 3.0, far / 900.0)).r + 0.5 * texture(noise, vec2(UV.x * 9.0, far / 500.0 + 0.4)).r;
	float k = UV.y;
	float lift = sin(PI * pow(k, 0.72));                 // steep in front
	float curl = smoothstep(0.45, 0.8, k) * (1.0 - smoothstep(0.8, 1.0, k));   // and the crest leans over it
	float h = high * (0.55 + 0.6 * n);
	float r = far + (k - 0.75) * high * 1.5 + curl * h * 0.32 + (n - 0.75) * 26.0;
	VERTEX = vec3(cos(a) * r, 11.0 + lift * h, sin(a) * r);
	NORMAL = normalize(vec3(cos(a) * (k - 0.5), 0.8, sin(a) * (k - 0.5)));
	up = lift;
	way = UV.x;
}

void fragment() {
	float streak = texture(noise, vec2(way * 14.0, UV.y * 0.7 - far / 420.0)).r;
	float foam = smoothstep(0.86, 1.06, up * 0.62 + streak * 0.62);
	vec3 c = mix(vec3(0.03, 0.22, 0.26), vec3(0.10, 0.50, 0.50), up * 0.7 + streak * 0.3);
	c = mix(c, vec3(0.92, 1.0, 0.97), foam);
	ALBEDO = vec3(0.0);
	EMISSION = c * (daylight * 0.9 + 0.1);
	ALPHA = clamp(smoothstep(0.0, 0.25, up) * (0.62 + 0.38 * foam) * thin - (1.0 - thin) * smoothstep(0.3, 0.7, streak) * 0.5, 0.0, 1.0);
}
