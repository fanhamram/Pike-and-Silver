shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// The fire round the portrait of a hero on a killstreak: tongues of the hero's own colour that lick out from behind the frame and lean upward,
// a soft glow under them, and the bright edge of the frame. It is drawn on a rectangle that reaches `hem` past the frame on every side.
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec2 size = vec2(176.0, 184.0); // of the whole rectangle
uniform float hem = 40.0;
uniform vec3 deep : source_color = vec3(0.5, 0.1, 0.0);
uniform vec3 body : source_color = vec3(1.0, 0.5, 0.1);
uniform vec3 heart : source_color = vec3(1.0, 0.9, 0.7);
uniform float power : hint_range(0.0, 1.5) = 0.0; // how high it burns
uniform float flash = 0.0;                        // another kill, just now
uniform float time = 0.0;

void fragment() {
	vec2 p = (UV - 0.5) * size;
	vec2 b = size * 0.5 - hem;
	vec2 q = abs(p) - b + 3.0;
	float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 3.0; // how far outside the frame
	float high = clamp((b.y - p.y) / (2.0 * b.y), 0.0, 1.3);       // 0 at its foot, 1 at its top
	vec2 at = p / 92.0;
	// Flames run along the edge and rise. Two noises, one slow and wide, one quick and fine.
	float big = texture(noise, vec2(at.x * 0.42 + at.y * 0.08, at.y * 0.30 + time * 0.42)).r - 0.5;
	float fine = texture(noise, vec2(at.x * 1.25 + big * 0.25, at.y * 0.52 + time * 0.95)).r - 0.5;
	float top = step(0.0, -p.y) * smoothstep(b.x + 10.0, b.x - 14.0, abs(p.x));
	float reach = hem * (0.28 + 0.34 * high + 0.55 * top) * (0.55 + 0.6 * power) * (1.0 + 0.5 * flash);
	float far = d / max(reach, 1.0);
	float k = 1.0 - far + big * 2.3 + fine * 1.1;
	k = min(k, (hem - 2.0 - d) * 0.10) * step(-3.0, d);
	k *= smoothstep(0.02, 0.22, power);
	float e = fwidth(k) + 0.03;
	vec3 c = mix(deep, body, smoothstep(0.34 - e, 0.34 + e, k));
	c = mix(c, heart, smoothstep(0.98 - e, 0.98 + e, k));
	float a = smoothstep(0.02, 0.02 + e * 1.5, k) * mix(0.55, 0.95, smoothstep(0.1, 0.6, k));
	// The glow is light and hides nothing.
	float out_ = max(d, 0.0);
	float glow = exp(-out_ / (hem * 0.26)) * smoothstep(hem, hem * 0.5, out_) * (0.38 + 0.10 * sin(time * 3.1)) * min(power, 1.0) + flash * 0.5 * exp(-out_ / (hem * 0.4)) * smoothstep(hem, hem * 0.4, out_);
	vec3 sum = c * a + body * glow * (1.0 - a);
	// The frame.
	float line = smoothstep(1.2, 0.2, abs(d + 0.4) - 1.1) * smoothstep(0.0, 0.15, power);
	sum = mix(sum, mix(body, heart, 0.45 + 0.35 * sin(time * 2.3 + p.x * 0.03 + p.y * 0.04)), line);
	a = max(a, line);
	COLOR = vec4(sum, a);
}
