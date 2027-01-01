// Shared by a hero's body and its ink line, so that both dissolve along the same edge.
uniform float veil : hint_range(0.0, 1.0) = 0.0; // how far they have faded into the wind
uniform float gone : hint_range(0.0, 1.0) = 0.0; // 0 whole, 1 vanished

float speck(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float cloud3(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(speck(i), speck(i + vec3(1, 0, 0)), f.x), mix(speck(i + vec3(0, 1, 0)), speck(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(speck(i + vec3(0, 0, 1)), speck(i + vec3(1, 0, 1)), f.x), mix(speck(i + vec3(0, 1, 1)), speck(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
// Below zero where the figure has gone. It vanishes from the feet up, in ragged flakes. from: the place relative to the figure's foot.
float left_of(vec3 from) {
	if (gone <= 0.0) {
		return 1.0;
	}
	return from.y / 230.0 * 0.7 + (cloud3(from * 0.10) * 0.65 + cloud3(from * 0.31) * 0.35) * 0.3 - gone * 1.02 + 0.01;
}
