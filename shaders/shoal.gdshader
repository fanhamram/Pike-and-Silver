shader_type spatial;
render_mode cull_disabled, shadows_disabled, blend_mix;
// Fish. Each swims along the river at its own pace, and now and then one leaps. Like the petals in motes.gdshader they know by themselves where they are:
// scripts/critters.gd only says which stretch of the river is on the screen. What they all do again and again is worked out from the time.
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float middle = 0.0;     // of that stretch, along the river
uniform float rings = 0.0;      // 1: not the fish but the rings where they leave the water and fall back
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying float show;
varying vec3 where;
varying float under;

vec2 course(float a) {
	vec3 k = 6.2831853 / vec3(8916.0, 4947.0, 2574.0);
	float mid = dot(vec3(-373.0, 311.0, -125.0), sin(k * a));
	return (vec2(MAP) + vec2(a + mid, a - mid) * 1.41421356) * 0.5;
}

// where it is t seconds into the match: along the river, and across
vec2 swim(vec4 k, float t) {
	float shoal = floor(k.x * 14.0);
	float own = fract(sin(shoal * 12.9898) * 43758.5453);
	const float span = 3400.0;
	float way = own < 0.5 ? 1.0 : -0.7;
	float a = (shoal / 14.0) * span + (k.y - 0.5) * 210.0 + way * (34.0 + 22.0 * own) * t + 26.0 * sin(t * 0.7 + k.z * 9.0);
	a = mod(a - middle, span) - span * 0.5 + middle;
	float across = (own - 0.5) * 170.0 + (k.z - 0.5) * 90.0 + 24.0 * sin(t * 0.43 + own * 20.0) + 8.0 * sin(t * 1.3 + k.y * 20.0);
	return vec2(a, across);
}

vec2 place(vec4 k, float t) {
	vec2 s = swim(k, t);
	vec2 at = course(s.x);
	vec2 along = normalize(course(s.x + 10.0) - course(s.x - 10.0));
	return at + vec2(-along.y, along.x) * s.y;
}

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float round_ = 7.0 + 9.0 * k.w - 2.5 * rain;
	float since = mod(TIME + k.x * 90.0, round_);      // since its last leap began
	const float air = 0.85;
	vec2 at = place(k, TIME);
	vec2 ahead = place(k, TIME + 0.15) - at;
	float face = atan(ahead.y, ahead.x);
	vec2 edge = vec2(abs(swim(k, TIME).x - middle) / 1700.0, 0.0);
	show = smoothstep(1.0, 0.92, edge.x) * smoothstep(1.0, 0.985, max(at.x, at.y) / MAP);
	if (rings > 0.5) {
		float first = since;
		float second = since - air;
		float age = second > 0.0 ? second : first;
		vec2 spot = place(k, TIME - age);
		float grow = clamp(age / 1.3, 0.0, 1.0);
		show *= (1.0 - grow) * step(age, 1.3);
		VERTEX = vec3(spot.x + VERTEX.x * (10.0 + 52.0 * grow), 5.0, spot.y + VERTEX.y * (10.0 + 52.0 * grow));
		under = 0.0;
	} else {
		float j = clamp(since / air, 0.0, 1.0);
		float up = sin(j * 3.14159) * step(since, air);
		float size = 0.75 + 0.5 * k.z;
		vec3 v = VERTEX * size;
		v.x += sin(TIME * 9.0 + k.y * 30.0 + v.z * 0.16) * (1.0 - smoothstep(-16.0, 14.0, v.z)) * 3.4;   // the tail beats
		float pitch = cos(j * 3.14159) * 0.95 * step(since, air);
		v = vec3(v.x, v.y * cos(pitch) + v.z * sin(pitch), v.z * cos(pitch) - v.y * sin(pitch));
		vec2 f = vec2(cos(face), sin(face));
		VERTEX = vec3(at.x + f.x * v.z - f.y * v.x, 4.0 + v.y * 0.6 + 62.0 * up, at.y + f.y * v.z + f.x * v.x);
		under = 1.0 - smoothstep(0.02, 0.2, up);
	}
	where = VERTEX;
}

void fragment() {
	vec4 s = texture(sight, where.xz / MAP);
	vec3 light = hour(s) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), s.r);
	vec3 c;
	float a;
	if (rings > 0.5) {
		float r = length(UV * 2.0 - 1.0);
		c = vec3(0.85, 0.97, 0.95);
		a = (smoothstep(0.16, 0.05, abs(r - 0.82)) + 0.5 * smoothstep(0.14, 0.04, abs(r - 0.50))) * 0.75;
	} else {
		c = mix(pow(COLOR.rgb, vec3(1.4)), vec3(0.03, 0.15, 0.18), 0.72 * under);
		a = mix(1.0, 0.55, under);
	}
	ALBEDO = c * light * 0.5;
	EMISSION = c * light * 0.4;
	ALPHA = a * show * s.r;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
