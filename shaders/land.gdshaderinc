// What the ground, the water and the scenery agree on: where the river runs, how the wind blows and where the clouds are.
// The river's course is written twice, here and in scripts/scenery.gd. Change both together.
global uniform float overcast;   // how thick the clouds of a storm are, from 0 to 1. scripts/showers.gd sets these four each frame
global uniform float rain;       // how hard it rains
global uniform float damp;       // how wet the ground is
global uniform float stream;     // how far the river has run, in game units
const float MAP = 10400.0;
const float RIVER_HALF = 190.0;

// x: how far from the middle of the river, below zero on the Pantheon's bank. y: how far along it.
vec2 river(vec2 p) {
	float a = (p.x + p.y - MAP) * 0.70710678;
	float b = (p.x - p.y) * 0.70710678;
	vec3 k = 6.2831853 / vec3(8916.0, 4947.0, 2574.0);
	const vec3 w = vec3(-373.0, 311.0, -125.0);
	return vec2((b - dot(w, sin(k * a))) / sqrt(1.0 + pow(dot(w * k, cos(k * a)), 2.0)), a);
}

// The same distance with a ragged edge, so the water does not end along a ruled line.
float shore(vec2 p, float mid, float broad, float fine) { return abs(mid) + (broad - 0.5) * 110.0 + (fine - 0.5) * 55.0; }

// Gusts cross the whole map from the north-west; everything that bends, bends as they pass.
float gust(sampler2D winds, vec2 p, float t) { return smoothstep(0.42 - 0.16 * overcast, 0.72 - 0.10 * overcast, texture(winds, p / vec2(2600.0, 1500.0) - t * vec2(0.055, 0.075)).r); }

// Soft cloud shadows that drift over the ground.
float cloud(sampler2D winds, vec2 p, float t) { return max(smoothstep(0.50, 0.70, textureLod(winds, p / 7400.0 - t * vec2(0.0045, 0.0028), 2.0).r), 0.75 * overcast); }
// What a passing cloud leaves of the light: cool over the grass, warm over the sand.
vec3 shade(sampler2D winds, vec2 p, float t, float bank) { return mix(vec3(1.0), mix(vec3(0.80, 0.85, 0.94), vec3(0.88, 0.83, 0.84), smoothstep(-300.0, 300.0, bank)), cloud(winds, p, t)); }

// Where drops fall into something wet: rings that spread and fade, each in a place of its own.
float drops(vec2 p, float t) {
	float o = 0.0;
	for (int i = 0; i < 2; i++) {
		vec2 q = p / (50.0 + 23.0 * float(i)) + float(i) * 7.3;
		vec2 cell = floor(q);
		float k = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
		float beat = t * 1.5 + k * 9.0;
		vec2 own = fract(sin((cell + floor(beat)) * mat2(vec2(269.5, 183.3), vec2(113.5, 271.9))) * 43758.5453);
		float age = fract(beat);
		float d = abs(length(q - cell - 0.28 - 0.44 * own) - 0.30 * age);
		o += smoothstep(0.065, 0.015, d) * (1.0 - age) * step(0.35, own.x);
	}
	return o;
}
