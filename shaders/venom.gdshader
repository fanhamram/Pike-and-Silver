shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// The pool the great serpent's venom leaves: it seethes, its edge creeps, and it dries up from the outside in. The river boils the same way before the serpent comes up.
uniform sampler2D noise : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float age = 0.0;      // seconds since it landed
uniform float left = 1.0;     // and until it is gone
uniform vec3 eitr : source_color = vec3(0.65, 0.91, 0.29);
uniform float thick = 1.0;    // less for water that only boils
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// One layer of bubbles: each cell swells one, and it bursts. x: its film, y: its glint
vec2 bubbles(vec2 p, float pace) {
	vec2 cell = floor(p);
	float own = fract(sin(dot(cell, vec2(12.99, 78.23))) * 43758.5);
	float t = fract(age * pace * (0.6 + 0.7 * own) + own * 7.0);
	vec2 q = fract(p) - 0.5 - (vec2(own, fract(own * 17.0)) - 0.5) * 0.45;
	float r = 0.06 + 0.24 * t;
	float d = length(q);
	float film = smoothstep(0.035, 0.0, abs(d - r)) * smoothstep(1.0, 0.86, t);
	return vec2(film, smoothstep(0.07, 0.0, length(q + r * vec2(0.3, 0.42))) * smoothstep(1.0, 0.9, t) * step(0.3, t));
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float n = texture(noise, where.xz / 420.0 + vec2(age * 0.012, 0.0)).r;
	float fine = texture(noise, where.xz / 130.0 - vec2(0.0, age * 0.05)).r;
	float open = smoothstep(0.0, 0.16, age) * (0.45 + 0.55 * smoothstep(0.0, 1.3, left));
	float edge = (0.74 + 0.42 * (n - 0.5) + 0.10 * (fine - 0.5)) * open - r;
	float in_ = smoothstep(0.0, 0.035, edge);
	float rim = smoothstep(0.13, 0.0, edge) * in_;
	vec2 b = bubbles(where.xz / 46.0, 0.9) + bubbles(where.xz / 27.0 + 3.7, 1.3) * 0.7;
	float swirl = smoothstep(0.42, 0.62, texture(noise, where.xz / 210.0 + (fine - 0.5) * 0.18 + vec2(0.0, age * 0.03)).r);
	vec3 c = mix(vec3(0.02, 0.12, 0.07), eitr * 0.42, swirl);
	c = mix(c, eitr, clamp(rim * 0.85 + b.x * 0.8, 0.0, 1.0)) + vec3(0.95, 1.0, 0.8) * b.y * 0.8;
	float seen = texture(sight, where.xz / map_size).r;
	ALBEDO = c * mix(0.5, 1.15, seen) * mix(vec3(1.0), daylight, 1.5 - 1.5 * max(thick, 0.34));
	ALPHA = thick * in_ * mix(0.80, 0.96, rim) * smoothstep(0.0, 0.5, left);
}
