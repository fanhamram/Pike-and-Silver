shader_type spatial;
render_mode unshaded, depth_draw_never, depth_test_disabled, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
// The flash where a blow lands. INSTANCE_CUSTOM: kind (0 star, 1 cut, 2 wave), how far through its life, seed. It is at its largest a fifth of the way through, then thins out.
varying flat vec4 k;
void vertex() { k = INSTANCE_CUSTOM; }

float rnd(float n) { return fract(sin(n * 127.1 + k.z * 311.7) * 43758.5453); }

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float grow = smoothstep(0.0, 0.2, k.y);
	float left = 1.0 - smoothstep(0.2, 1.0, k.y);
	float d; // below nought inside the shape, and -1 in the middle of it
	if (k.x < 0.5) { // points of uneven length, longest the way the blow went
		float n = 9.0;
		float t = (atan(p.y, p.x) / 6.28318530718 + 0.5) * n;
		float i = mod(floor(t), n);
		float ahead = 0.5 + 0.5 * cos((i + 0.5) / n * 6.28318530718 - 3.14159265);
		float far = mix(0.35, 1.0, rnd(i)) * mix(0.45, 1.0, ahead) * grow;
		float r = length(p);
		float half_w = 0.5 * left * pow(max(0.0, 1.0 - r / max(far, 0.01)), 0.8);
		float core = r / (0.30 * grow * left + 0.001) - 1.0;
		d = min(core, r < far ? abs(fract(t) - 0.5) / max(half_w, 0.001) - 1.0 : 1.0);
	} else if (k.x < 1.5) { // a thin curved cut
		float bend = p.y - 0.22 * (1.0 - p.x * p.x) + 0.1;
		float reach = clamp((k.y * 6.0 - 0.5) * 2.0, -1.0, 1.0);
		d = p.x > reach ? 1.0 : abs(bend) / (0.16 * left * (1.0 - p.x * p.x) + 0.001) - 1.0;
	} else {
		float r = length(p), at = mix(0.3, 0.92, sqrt(k.y));
		d = abs(r - at) / (0.10 * left + 0.001) - 1.0;
	}
	float e = fwidth(d) + 0.02;
	float a = 1.0 - smoothstep(-e, 0.0, d);
	ALBEDO = mix(COLOR.rgb, vec3(1.0, 0.98, 0.92), smoothstep(-0.25, -0.75, d));
	ALPHA = a * COLOR.a * smoothstep(0.0, 0.25, left);
}
