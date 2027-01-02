shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Butterflies over the flowers, by day and while it is dry. Each stays near the flower it was put at and finds its own way around it.
uniform sampler2D sight : hint_default_white, filter_linear;
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;
varying flat vec3 tint;
varying vec2 wing;

vec3 path(vec4 k, float t) {
	float a = k.x * 40.0;
	float b = k.y * 40.0;
	return vec3(95.0 * sin(t * 0.31 + a) + 42.0 * sin(t * 0.83 + b) + 9.0 * sin(t * 3.1 + a), 46.0 + 20.0 * sin(t * 0.67 + b) + 10.0 * sin(t * 2.3 + a), 80.0 * sin(t * 0.27 + b) + 40.0 * sin(t * 0.71 + a) + 9.0 * sin(t * 2.7 + b));
}

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float out_ = smoothstep(0.55, 0.15, max(lamps, max(overcast, rain)) + 0.25 * k.z);   // they hide one after the other
	vec3 at = path(k, TIME);
	vec3 ahead = path(k, TIME + 0.12) - at;
	vec2 f = normalize(ahead.xz + vec2(0.001));
	float beat = abs(sin(TIME * (9.0 + 4.0 * k.z) + k.x * 50.0));
	float a = mix(0.15, 1.35, beat * smoothstep(-0.9, 0.2, sin(TIME * 0.9 + k.y * 30.0)));   // now and then it only glides
	float span = abs(VERTEX.x) * 9.5;
	vec3 v = vec3(sign(VERTEX.x) * span * cos(a), span * sin(a), VERTEX.y * 8.0) * out_;
	wing = VERTEX.xy;
	VERTEX = at + vec3(-f.y * v.x + f.x * v.z, v.y, f.x * v.x + f.y * v.z);
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	tint = k.w < 0.3 ? vec3(1.0, 0.95, 0.80) : k.w < 0.55 ? vec3(1.0, 0.72, 0.18) : k.w < 0.8 ? vec3(0.42, 0.62, 1.0) : vec3(1.0, 0.45, 0.24);
}

void fragment() {
	// Two rounded wings on each side, with a dark hem.
	vec2 p = vec2(abs(wing.x), wing.y);
	float fore = length((p - vec2(0.52, 0.34)) / vec2(0.50, 0.46));
	float hind = length((p - vec2(0.38, -0.42)) / vec2(0.36, 0.42));
	float d = min(fore, hind);
	if (d > 1.0 && p.x > 0.07) {
		discard;
	}
	vec4 s = texture(sight, where.xz / MAP);
	vec3 c = mix(tint, vec3(0.10, 0.07, 0.06), max(smoothstep(0.66, 0.80, d), step(p.x, 0.07))) * hour(s) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), s.r);
	ALBEDO = c * 0.4;
	EMISSION = c * 0.5;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
