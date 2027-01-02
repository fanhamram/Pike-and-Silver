shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, blend_mix;
// Petals and seeds on the wind over the Pantheon's grass, and low streaks of dust over The Balance's sand.
// Every speck keeps its own place in the world and comes round again once it has left the screen, so moving the view does not drag them along.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform vec2 centre = vec2(5200.0);
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying flat vec4 tint;

void vertex() {
	vec4 k = INSTANCE_CUSTOM;            // four numbers from 0 to 1 of its own
	bool dust = k.w > 0.5;
	const vec2 area = vec2(2800.0, 2000.0);
	float t = TIME * (0.8 + 0.4 * k.z);
	vec2 at = k.xy * area + (dust ? vec2(300.0, 190.0) : vec2(75.0, 95.0)) * t;
	at = mod(at - centre, area) - area * 0.5 + centre;
	float h = dust ? 10.0 + 50.0 * k.z : 60.0 + 110.0 * k.z + 30.0 * sin(t * 1.1 + k.x * 30.0);
	float spin = t * (2.0 + 3.0 * k.x) + k.y * 6.0;
	vec3 right = dust ? normalize(vec3(300.0, 0.0, 190.0)) * 62.0 : vec3(cos(spin), 0.35 * sin(spin * 1.3), sin(spin)) * 5.5;
	vec3 along = dust ? vec3(-3.4, 6.0, 5.4) : vec3(-sin(spin) * 0.6, 0.7, cos(spin) * 0.6) * 4.0;
	vec3 w = vec3(at.x + (dust ? 0.0 : 24.0 * sin(t * 0.9 + k.y * 20.0)), h, at.y) + right * VERTEX.x + along * VERTEX.y;
	VERTEX = w;
	float bank = river(at).x;
	float on = dust ? smoothstep(150.0, 420.0, bank) * gust(noise, at, TIME) * 0.20 : smoothstep(-150.0, -350.0, bank) * 0.85;
	vec2 edge = abs(at - centre) / (area * 0.5);
	on *= smoothstep(1.0, 0.85, max(edge.x, edge.y)) * textureLod(sight, at / MAP, 0.0).r;
	vec3 petal = k.z < 0.45 ? vec3(1.0, 0.93, 0.86) : k.z < 0.75 ? vec3(1.0, 0.66, 0.68) : vec3(0.95, 0.86, 0.45);
	// At night the petals are fireflies, each with its own slow blink, and the dust is only a breath of grey.
	float blink = smoothstep(0.35, 0.95, sin(t * 1.7 + k.x * 40.0)) * (0.3 + 0.7 * step(0.35, k.y));
	tint = dust ? vec4(vec3(1.0, 0.89, 0.68) * daylight, on * (1.0 - 0.6 * lamps)) : vec4(mix(petal * 0.92, vec3(0.86, 1.0, 0.42), lamps), on * mix(1.0, blink, lamps));
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	ALBEDO = tint.rgb;
	ALPHA = tint.a * smoothstep(1.0, 0.2, length(p));
}
