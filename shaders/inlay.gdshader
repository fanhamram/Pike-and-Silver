shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
// A channel let into the paving from a shrine to its god's throne. Light runs down it for as long as the shrine stands; after that it is a dark groove.
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float long = 400.0;     // from the shrine to the throne
uniform float wide = 15.0;      // half its width, edges and all
uniform float live = 1.0;       // 1 while light runs in it
uniform float surge = 0.0;      // more of it, as troops are called
uniform vec3 edge : source_color = vec3(0.8, 0.6, 0.25);
uniform vec3 glow : source_color = vec3(1.0, 0.6, 0.2);
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.8);
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec4 s = textureLod(sight, where.xz / map_size, 0.0);
	vec3 day = hour(s) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), s.r);
	float y = abs(UV.y - 0.5) * 2.0 * wide;
	float x = UV.x * long;
	float soft = fwidth(y) * 0.8 + 0.3;
	float rim = smoothstep(wide * 0.52 - soft, wide * 0.52 + soft, y) * smoothstep(wide * 0.92 + soft, wide * 0.92 - soft, y);
	float deep = smoothstep(wide * 0.52 + soft, wide * 0.52 - soft, y);
	float n = textureLod(noise, vec2(x / 900.0 - TIME * 0.11, UV.y * 0.03 + 0.3), 1.5).r;
	float pulse = pow(0.5 + 0.5 * sin(x * 0.022 - TIME * 3.4), 6.0);
	float flow = live * (0.34 + 0.5 * smoothstep(0.35, 0.75, n) + 0.55 * pulse + 1.1 * surge) * (0.35 + 0.65 * s.r);
	vec3 c = edge * (0.94 + 0.06 * sin(x * 0.21)) * day * mix(0.62, 1.0, smoothstep(wide * 0.9, wide * 0.68, y)) * mix(0.7, 1.0, smoothstep(wide * 0.52, wide * 0.62, y));
	vec3 groove = mix(vec3(0.30, 0.26, 0.25), vec3(0.16, 0.14, 0.15), smoothstep(wide * 0.1, wide * 0.5, abs(y - wide * 0.1))) * day;
	c = mix(c, mix(groove, mix(glow, core, smoothstep(0.55, 1.5, flow)) * min(flow * 1.25, 1.25), live * clamp(flow * 1.6, 0.0, 1.0)), deep);
	float halo = live * flow * exp(-max(y - wide * 0.9, 0.0) * 0.16) * smoothstep(wide * 2.6, wide * 1.4, y);
	float solid = max(rim, deep);
	ALBEDO = mix(glow * 1.1, c, solid);
	ALPHA = max(solid * smoothstep(wide * 0.95 + soft, wide * 0.95 - soft, y), halo * 0.36) * smoothstep(0.0, 0.01, UV.x) * smoothstep(1.0, 0.99, UV.x);
}
