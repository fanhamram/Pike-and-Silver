shader_type spatial;
render_mode depth_draw_never, shadows_disabled;
// The river: a thin sheet a little above its bed, so it hides the feet of whoever wades through it.
// It has no reflections and reads nothing behind it, which keeps it cheap in a browser.
uniform sampler2D lane_map : filter_linear, repeat_disable;      // r: distance to the road / 1200, a: distance to the nearest boulder / 300
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D marks : filter_linear_mipmap, repeat_enable;   // r: web of light, g: foam, b: ripples along the current
uniform sampler2D sight : hint_default_white, filter_linear;
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = where.xz;
	float n2 = texture(noise, p / 1700.0 + 0.37).r;
	float n3 = texture(noise, p / 430.0).r;
	vec2 rv = river(p);
	float edge = shore(p, rv.x, n2, n3);
	vec2 uv = p / MAP;
	vec4 m = texture(lane_map, uv);
	float inside = step(0.0, min(min(p.x, p.y), min(MAP - p.x, MAP - p.y)));
	float road = mix(1200.0, m.r * 1200.0, inside);
	float rock = mix(300.0, m.a * 300.0, inside);

	float ford = 1.0 - smoothstep(90.0, 260.0, road);
	float deep = smoothstep(RIVER_HALF + 10.0, 40.0, edge) * (1.0 - 0.72 * ford);
	vec2 flow = vec2(rv.y, rv.x);                      // along the current, then across it
	float run = stream;
	float rip = texture(marks, (flow - vec2(run * 1.5, 0.0)) / vec2(760.0, 520.0)).b;
	float rip2 = texture(marks, (flow - vec2(run * 0.9, 90.0)) / vec2(430.0, 310.0)).b;
	vec2 bend = (vec2(rip, rip2) - 0.5) * 34.0;
	// Two nets of light slide over each other, and shine only where they cross.
	float web = min(texture(marks, (flow + bend - vec2(run * 0.7, TIME * 7.0)) / 540.0).r, texture(marks, (flow.yx - bend + vec2(TIME * 9.0, -run * 0.5)) / 470.0).r);

	vec3 c = mix(vec3(0.42, 0.80, 0.72), vec3(0.07, 0.40, 0.49), deep);
	c = mix(c, vec3(0.13, 0.55, 0.60), 0.6 * smoothstep(0.45, 0.8, rip) * deep);
	float a = mix(0.22, 0.74, deep) * smoothstep(RIVER_HALF + 12.0, RIVER_HALF - 14.0, edge);
	c += vec3(0.50, 0.78, 0.66) * smoothstep(0.18, 0.75, web) * mix(0.55, 0.32, deep);
	float glint = smoothstep(0.78, 0.96, rip * 0.55 + rip2 * 0.55);
	c = mix(c, vec3(0.90, 1.0, 0.98), 0.42 * glint * (1.0 - 0.6 * ford));
	a = max(a, 0.4 * glint * (1.0 - 0.6 * ford) * step(edge, RIVER_HALF - 10.0));

	c = mix(c, vec3(0.30, 0.47, 0.47), 0.42 * rain * deep);   // the rain stirs up mud
	a = mix(a, max(a, 0.86 * smoothstep(RIVER_HALF + 12.0, RIVER_HALF - 14.0, edge) * (1.0 - 0.5 * ford)), 0.5 * rain);
	if (rain > 0.0) c += vec3(0.42, 0.50, 0.50) * rain * drops(p, TIME) * smoothstep(RIVER_HALF + 5.0, RIVER_HALF - 20.0, edge);

	// Foam where the water meets the bank and the boulders, breathing in and out.
	float lace = texture(marks, (flow + bend * 0.6 - vec2(run * 0.35, 0.0)) / 330.0).g;
	float lap = 7.0 * sin(TIME * 0.9 + n3 * 9.0 + p.x * 0.004);
	float rim = smoothstep(20.0, 3.0, abs(edge - (RIVER_HALF - 8.0 + lap)));
	float line = smoothstep(9.0, 2.0, abs(edge - (RIVER_HALF - 44.0 + lap * 1.6))) * 0.6;
	float ring = smoothstep(26.0, 4.0, abs(rock - 78.0 - lap)) + 0.7 * smoothstep(60.0, 8.0, abs(rock - 86.0)) * smoothstep(0.0, 0.5, rip);
	float foam = clamp((rim + line + ring) * smoothstep(0.10, 0.55, lace + rip2 * 0.35) + ford * 0.30 * smoothstep(0.55, 0.95, lace) , 0.0, 1.0);
	c = mix(c, vec3(0.93, 0.99, 0.96), foam);
	a = max(a, foam * 0.85 * smoothstep(RIVER_HALF + 20.0, RIVER_HALF, edge));

	c *= shade(noise, p, TIME, -300.0);
	vec4 s = texture(sight, uv);
	c *= hour(s) * (1.0 + 0.5 * lamps * glint) * mix(vec3(0.36, 0.42, 0.50), vec3(1.0), s.r);   // the moon catches on the ripples
	ALBEDO = c * 0.42;
	EMISSION = c * 0.42;
	ALPHA = a;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
