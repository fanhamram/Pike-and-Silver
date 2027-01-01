shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
// Flat shapes on the ground. INSTANCE_CUSTOM: kind (0 disc, 1 ring, 2 dashes, 3 arc, 4 strip, 5 wedge), inner edge or start width, turn, arc length or end width.
varying flat vec4 k;
void vertex() { k = INSTANCE_CUSTOM; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float a = 1.0;
	if (k.x > 3.5 && k.x < 4.5) {
		float w = mix(k.y, k.w, UV.x);
		a = 1.0 - smoothstep(w - fwidth(UV.y) * 2.0, w, abs(p.y));
	} else {
		float d = length(p);
		float e = fwidth(d) * 1.2;
		a = 1.0 - smoothstep(1.0 - e, 1.0, d);
		if (k.x > 0.5) a *= smoothstep(k.y - e, k.y, d);
		float t = atan(p.y, p.x) / 6.28318530718 + 1.0;
		if (k.x > 1.5 && k.x < 2.5) a *= step(fract((t + k.z) * k.w), 0.6);
		if (k.x > 2.5) { float q = fract((t - k.z) * sign(k.w)), w = abs(k.w); a *= step(q, w) * (k.x > 4.5 ? 1.0 : q / w); }
	}
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * a;
}
