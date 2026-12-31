// What the ground, the water and the scenery agree on: where the river runs, how the wind blows and where the clouds are.
// The river's course is written twice, here and in scripts/scenery.gd. Change both together.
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
float gust(sampler2D winds, vec2 p, float t) { return smoothstep(0.42, 0.72, texture(winds, p / vec2(2600.0, 1500.0) - t * vec2(0.055, 0.075)).r); }

// Soft cloud shadows that drift over the ground.
float cloud(sampler2D winds, vec2 p, float t) { return smoothstep(0.50, 0.70, textureLod(winds, p / 7400.0 - t * vec2(0.0045, 0.0028), 2.0).r); }
// What a passing cloud leaves of the light: cool over the grass, warm over the sand.
vec3 shade(sampler2D winds, vec2 p, float t, float bank) { return mix(vec3(1.0), mix(vec3(0.80, 0.85, 0.94), vec3(0.88, 0.83, 0.84), smoothstep(-300.0, 300.0, bank)), cloud(winds, p, t)); }
