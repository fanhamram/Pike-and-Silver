shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
// The light that closes a gate to the enemy while its guardian stands: strands that climb from the sill and weave into each other, with the side's own sign running through them.
uniform vec3 glow : source_color = vec3(1.0, 0.7, 0.3);
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.8);
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float long = 380.0;
uniform float tall = 190.0;
uniform float team = 0.0;
uniform float fade = 1.0;
uniform float lying = 0.0;  // 1: its light on the ground, on both sides of the sill
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

float line(float d, float w) { float s = fwidth(d) + 0.4; return smoothstep(w + s, w - s, abs(d)); }

// a Greek key for one side and the signs for water for the other, in a cell 44 wide and 30 high
float border(vec2 q) {
	float s = 1.2;
	if (team > 0.5) {
		float z = abs(fract(q.x / 22.0) - 0.5) * 22.0;
		return max(line(q.y - 7.0 - z * 0.7, 1.6), line(q.y - 17.0 - z * 0.7, 1.6));
	}
	vec2 c = vec2(fract(q.x / 44.0) * 44.0, q.y);
	float d = 9.0;
	d = min(d, max(abs(c.y - 3.0), abs(c.x - 20.0) - 20.0));
	d = min(d, max(abs(c.x - 38.0), abs(c.y - 14.0) - 12.0));
	d = min(d, max(abs(c.y - 26.0), abs(c.x - 23.0) - 16.0));
	d = min(d, max(abs(c.x - 8.0), abs(c.y - 19.0) - 8.0));
	d = min(d, max(abs(c.y - 11.0), abs(c.x - 17.0) - 10.0));
	d = min(d, max(abs(c.x - 26.0), abs(c.y - 14.0) - 4.0));
	d = min(d, max(abs(c.y - 3.0), abs(c.x - 44.0) - 6.0));
	return smoothstep(2.2 + s, 2.2 - s * 0.4, d);
}

void fragment() {
	float x = UV.x * long;
	float y = (1.0 - UV.y) * tall;
	float up = y / tall;
	vec4 s = textureLod(sight, where.xz / map_size, 0.0);
	if (lying > 0.5) {
		float aside = abs(UV.y - 0.5) * 2.0 * tall;
		float w = texture(noise, vec2(x / 300.0 + TIME * 0.03, aside / 500.0 - TIME * 0.06)).r;
		float pool = exp(-aside * 0.030) * (0.55 + 0.7 * w);
		float run = border(vec2(x + TIME * 9.0 * (team > 0.5 ? 1.0 : -1.0), aside - 20.0)) * step(20.0, aside) * smoothstep(50.0, 47.0, aside);
		float round_ = smoothstep(0.0, 30.0, x) * smoothstep(long, long - 30.0, x);
		ALBEDO = mix(glow, core, clamp(0.7 * exp(-aside * 0.12) + 0.5 * run, 0.0, 0.9));
		ALPHA = clamp(pool + 0.55 * run, 0.0, 0.85) * round_ * smoothstep(1.0, 0.7, aside / tall) * (0.45 + 0.55 * s.r) * fade * 0.8;
	} else {
	float n = texture(noise, vec2(x / 420.0 + TIME * 0.02, y / 700.0 - TIME * 0.09)).r;
	float veil = smoothstep(0.30, 0.75, n) * (1.0 - up);
	float a = 0.0;
	for (int i = 0; i < 2; i++) {   // strands leaning both ways
		float way = i == 0 ? 1.0 : -1.0;
		float q = x + way * (y * 0.55 + 6.0 * sin(y * 0.05 + TIME * 1.3 + float(i)));
		float id = floor(q / 27.0);
		float k = fract(sin(id * 91.7 + float(i) * 13.0) * 437.5);
		float d = (fract(q / 27.0) - 0.5) * 27.0;
		float reach = 0.55 + 0.40 * k + 0.08 * sin(TIME * (0.8 + k) + k * 30.0);
		a += exp(-abs(d) * 0.42) * smoothstep(reach, reach - 0.45, up) * (0.45 + 0.55 * smoothstep(0.0, 0.2, fract(up * 0.8 - TIME * (0.16 + 0.12 * k) + k)));
	}
	float key = border(vec2(x + TIME * 9.0 * (team > 0.5 ? 1.0 : -1.0), y - 12.0)) * step(12.0, y) * smoothstep(44.0, 41.0, y);
	float sill = exp(-y * 0.09);
	float ends = smoothstep(0.0, 14.0, x) * smoothstep(long, long - 14.0, x);
	float all = 0.30 * veil + 0.42 * a + 0.85 * key + 0.9 * sill;
	ALBEDO = mix(glow, core, clamp(0.25 * a + 0.55 * key + 0.5 * sill, 0.0, 0.9)) * (1.0 + 0.25 * lamps);
	ALPHA = clamp(all, 0.0, 0.92) * ends * smoothstep(1.0, 0.75, up) * (0.45 + 0.55 * s.r) * fade * 0.95;
	}
}
