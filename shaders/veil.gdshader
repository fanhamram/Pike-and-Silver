shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
// Ruthven's mist and the two lives he exchanges. Crimson lays the corners out facing the camera, all in one mesh.
// UV2.x below zero: a strand, UV.x across it from -1 to 1 and UV.y along it. From zero up: a puff of mist, UV from its middle, and UV2.x which of them it is.
// UV2.y: how bright the middle is.

float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() { COLOR.rgb = pow(COLOR.rgb, vec3(2.2)); }

void fragment() {
	float k;
	float lit = 0.0;
	if (UV2.x < 0.0) {
		float x = abs(UV.x + 0.25 * (noise(vec2(UV.y * 9.0, 3.0)) - 0.5));
		k = smoothstep(1.0, 0.35, x);
		lit = smoothstep(0.55, 0.0, x) * (0.55 + 0.45 * smoothstep(0.2, 0.9, sin(UV.y * 26.0)));
	} else {
		vec2 p = UV + UV2.x * 7.0;
		float r = length(UV);
		k = smoothstep(0.25, 0.75, noise(p * 2.1) * 0.6 + noise(p * 4.7) * 0.4 + 0.42 - r * 0.62) * smoothstep(1.0, 0.55, r);
		lit = smoothstep(0.1, -0.8, UV.y) * 0.35;
	}
	ALBEDO = COLOR.rgb + lit * UV2.y;
	ALPHA = clamp(k * COLOR.a, 0.0, 1.0);
}
