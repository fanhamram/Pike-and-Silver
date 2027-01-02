shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled, fog_disabled, skip_vertex_transform;
// Black powder and blessed light: what Corvino's musket, his smoke pot and his prayers look like, and Kalthoff's powder and clockwork. Smoke is painted in three flat greys, light is added to what is behind it.
// INSTANCE_CUSTOM:
//   x: kind (0 smoke, 1 glow, 2 speck, 3 flash, 4 a fan of light along the ground, 5 a cross of light, 6 a streak laid the way it flew, 7 a halo, 8 a cogwheel lying on the ground) + a number of its own from 0 to 1
//   y: how bright or thick, 0 to 1,  z: how far through its life, or for smoke how far it has turned,  w: for a fan half its width in radians
// Smoke, glow, speck, flash, cross and halo turn to the camera and hang round their middle.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
varying flat vec4 k;
varying flat vec4 tint;

void vertex() {
	k = INSTANCE_CUSTOM;
	tint = COLOR;
	vec3 at = MODEL_MATRIX[3].xyz;
	float kind = floor(k.x);
	if (kind == 4.0 || kind == 6.0 || kind == 8.0) {
		at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	} else {
		vec2 size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
		at += INV_VIEW_MATRIX[0].xyz * (UV.x - 0.5) * size.x + INV_VIEW_MATRIX[1].xyz * (0.5 - UV.y) * size.y;
	}
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

float rnd(float n, float own) { return fract(sin(n * 127.1 + own * 311.7) * 43758.5453); }

void fragment() {
	float kind = floor(k.x);
	float own = fract(k.x);
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	float r = length(p);
	vec3 hem = tint.rgb;
	vec3 heart = mix(hem, vec3(1.0, 0.985, 0.94), 0.86);
	if (kind < 0.5) {
		float c = cos(k.z), s = sin(k.z);
		vec2 q = mat2(vec2(c, s), vec2(-s, c)) * p;
		float big = texture(noise, q * 0.13 + vec2(own * 3.1, own * 5.7 + TIME * 0.012)).r - 0.5;
		float fine = texture(noise, q * 0.34 + vec2(own * 7.3 - TIME * 0.02, own * 1.9)).r - 0.5;
		float deep = 1.0 - r + big * 1.15 + fine * 0.40;                          // 0 at the ragged edge
		float a = smoothstep(0.16, 0.34, deep) * smoothstep(1.0, 0.86, r);
		float lit = dot(p, vec2(-0.45, 0.80)) + big * 1.5 + fine * 0.9;             // the sun is up on the left
		vec3 col = mix(tint.rgb * 0.62, tint.rgb, smoothstep(-0.34, -0.22, lit));
		col = mix(col, mix(tint.rgb, vec3(1.0), 0.45), smoothstep(0.26, 0.38, lit));
		a *= tint.a * k.y;
		ALBEDO = col * a;
		ALPHA = a;
	} else if (kind < 1.5) {
		ALBEDO = hem * pow(max(1.0 - r, 0.0), 1.8) * k.y * tint.a;
		ALPHA = 0.0;
	} else if (kind < 2.5) {
		float a = smoothstep(1.0, 0.6, r) * k.y;
		ALBEDO = mix(hem, heart, smoothstep(0.7, 0.1, r)) * a;
		ALPHA = a * 0.8;
	} else if (kind < 3.5) {                                                       // points of uneven length, there at once and gone as quickly
		float grow = smoothstep(0.0, 0.18, k.z), left = 1.0 - smoothstep(0.18, 1.0, k.z);
		float n = 11.0;
		float t = (atan(p.y, p.x) / TAU + 0.5) * n;
		float i = mod(floor(t), n);
		float far = mix(0.42, 1.0, rnd(i, own)) * grow;
		float wide = 0.55 * left * pow(max(0.0, 1.0 - r / max(far, 0.01)), 0.8);
		float ray = r < far ? 1.0 - abs(fract(t) - 0.5) / max(wide, 0.001) : 0.0;
		float core = 1.0 - r / (0.36 * grow * left + 0.001);
		float d = max(ray, core);
		float e = fwidth(d) + 0.02;
		float a = smoothstep(0.0, e, d) * k.y;
		ALBEDO = mix(hem, heart, smoothstep(0.22, 0.40, d)) * a;
		ALPHA = a * 0.75;
	} else if (kind < 4.5) {                                                       // a sheet of light that shoots out over the ground and breaks into rays
		float turn = atan(p.x, p.y);
		float grow = 1.0 - pow(1.0 - clamp(k.z / 0.22, 0.0, 1.0), 2.0), left = 1.0 - smoothstep(0.18, 1.0, k.z);
		float ray = texture(noise, vec2(turn * 0.9 + own * 3.0, own)).r - 0.5, thin = texture(noise, vec2(turn * 2.7 + own * 7.0, own + 0.4)).r - 0.5;
		float front = (0.90 + ray * 0.55 * (1.0 - left * 0.6)) * grow;
		float tail = (1.0 - left) * 0.55;                                            // it goes out from the hand outward
		float side = (k.w * (1.0 + thin * 0.10) - abs(turn)) * r;
		float deep = min(min((front - r) * 3.0, side * 5.0), (r - tail) * 3.5);
		deep = min(deep, 0.75) + (thin * 1.5 + ray) * (0.25 + 1.3 * (1.0 - left)) - (1.0 - left) * 0.45;
		float e = fwidth(deep) + 0.02;
		float a = smoothstep(0.10 - e, 0.10 + e, deep) * smoothstep(0.0, 0.05, min(front - r, side)) * k.y;
		vec3 col = mix(hem * 0.85, hem, smoothstep(0.24 - e, 0.24 + e, deep));
		col = mix(col, heart, smoothstep(0.52 - e, 0.52 + e, deep) * smoothstep(0.95, 0.45, r + 0.35 * (1.0 - left)));   // white only near his hand
		a *= mix(0.45, 0.86, smoothstep(0.1, 0.6, deep)) * (0.15 + 0.85 * left) * smoothstep(1.08, 0.55, r);
		ALBEDO = col * a;
		ALPHA = a * 0.72;
	} else if (kind < 5.5) {                                                       // a Latin cross: the lower arm is the longest
		float grow = smoothstep(0.0, 0.15, k.z), left = 1.0 - smoothstep(0.25, 1.0, k.z);
		vec2 q = vec2(abs(p.x), p.y - 0.28);
		float up = q.y > 0.0 ? 0.66 : 1.24;
		float w = 0.105 * left + 0.008;
		float post = min(1.0 - q.x / (w * (1.0 + 0.55 * smoothstep(0.55, 1.0, abs(q.y) / up))), (1.0 - abs(q.y) / (up * grow)) * 5.0);
		float beam = min(1.0 - abs(q.y) / (w * (1.0 + 0.55 * smoothstep(0.45, 1.0, q.x / 0.62))), (1.0 - q.x / (0.62 * grow)) * 5.0);
		float d = max(post, beam);
		float e = fwidth(d) + 0.02;
		float a = smoothstep(0.0, e, d) * k.y * smoothstep(0.0, 0.25, left);
		float halo = pow(max(1.0 - length(vec2(q.x, q.y)) / 0.95, 0.0), 2.0) * 0.55 * left * k.y;
		ALBEDO = mix(hem, heart, smoothstep(0.18, 0.45, d)) * a + hem * halo * (1.0 - a);
		ALPHA = a * 0.75;
	} else if (kind < 6.5) {                                                       // the head is at the top of it
		float along = 1.0 - UV.y;
		float ripple = texture(noise, vec2(along * 0.55 - TIME * 1.6 + own * 5.0, own + p.x * 0.05)).r - 0.5;
		float wide = pow(along, 0.8) * (0.72 + ripple * 0.5);
		float d = 1.0 - abs(p.x) / max(wide, 0.001);
		d = min(d, (1.0 - along) * 12.0);
		float e = fwidth(d) + 0.03;
		float a = smoothstep(0.0, e, d) * k.y * smoothstep(0.0, 0.5, along);
		ALBEDO = mix(hem, heart, smoothstep(0.42, 0.68, d)) * a;
		ALPHA = a * 0.55;
	} else if (kind < 7.5) {                                                       // a ring with fine rays standing out of it
		float t = atan(p.y, p.x) / TAU * 24.0;
		float i = floor(t);
		float far = 0.74 + 0.22 * mod(i, 2.0);
		float ray = (r > 0.62 && r < far) ? 1.0 - abs(fract(t) - 0.5) / (0.26 * (1.0 - (r - 0.62) / (far - 0.62)) + 0.001) : 0.0;
		float band = 1.0 - abs(r - 0.55) / 0.060;
		float d = max(ray, band);
		float e = fwidth(d) + 0.03;
		float a = smoothstep(0.0, e, d) * k.y;
		float glow = smoothstep(1.0, 0.2, r) * 0.22 * k.y;
		ALBEDO = mix(hem, heart, smoothstep(0.1, 0.5, d)) * a + hem * glow * (1.0 - a);
		ALPHA = a * 0.7;
	} else {                                                                         // k.z is how far it has turned
		float t = atan(p.y, p.x) + k.z;
		float tooth = smoothstep(-0.22, 0.22, cos(t * 12.0));                        // twelve of them
		float rim = min((0.80 + 0.17 * tooth - r) * 6.0, (r - 0.64) * 6.0);
		float spoke = min(min((0.066 - abs(sin(t * 2.5)) * r * 0.4) * 9.0, (0.70 - r) * 6.0), (r - 0.20) * 6.0);   // and five spokes
		float hub = min((0.27 - r) * 6.0, (r - 0.11) * 6.0);
		float d = max(max(rim, spoke), hub);
		float e = fwidth(d) + 0.03;
		float a = smoothstep(0.0, e, d) * k.y;
		float glow = smoothstep(1.0, 0.1, r) * 0.20 * k.y;
		ALBEDO = mix(hem * 0.92, heart, smoothstep(0.25, 0.60, d) * 0.38) * a + hem * glow * (1.0 - a);
		ALPHA = a * 0.72;
	}
}
