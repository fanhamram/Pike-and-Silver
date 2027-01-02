shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
// Where abilities land and how far things reach. Every shape is measured in map units and its bright rim lies just inside the area,
// so the outside of the rim is exactly where the ability stops. A dark hem outside it keeps it readable on pale sand.
// INSTANCE_CUSTOM.x: kind * 10 + how much of the cast is done (0 to 1).
//   1 lane:  y which way the arrows run (1 away, -1 back, 0 none)
//   2 area:  y turn of the inner dial
//   3 reach: y how many dashes (0 unbroken), z turn, w width of the line
//   4 sweep: y inner band / radius, z start / TAU, w angle / TAU, arrows run from its end to its start (below zero: no arrows)
//   5 sight: y turn
const float HEM = 9.0;   // the same as Marks.HEM
varying flat vec4 k;
varying flat vec2 size;
varying vec2 at;
void vertex() {
	k = INSTANCE_CUSTOM;
	size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz)) * 0.5;
	at = (UV * 2.0 - 1.0) * size;
}

// 1 where the shape is, soft over one pixel. d: how deep inside, in map units.
float cut(float d, float px) { return clamp(d / px + 0.5, 0.0, 1.0); }

// A chevron every `gap` units pointing along +x, bright at its point and trailing off behind. half_w: how far it reaches to each side.
float arrows(vec2 p, float half_w, float gap, float thick, float px) {
	float y = abs(p.y);
	float back = gap - mod(p.x + y * 0.8 - TIME * gap * 0.75, gap);   // how far behind the nearest leading edge
	float body = cut(back, px) * cut(thick - back, px);
	float tail = 0.42 * cut(back - thick, px) * (1.0 - smoothstep(thick, gap * 0.8, back));
	return max(body, tail) * cut(half_w - y, px);
}

void fragment() {
	float kind = floor(k.x / 10.0 + 0.001);
	float done = k.x - kind * 10.0;
	vec3 c = COLOR.rgb;
	vec3 bright = mix(c, vec3(1.0), 0.62);
	float px = max(length(fwidth(at)) * 0.75, 0.001);
	float d;             // how deep inside the area
	float rim = 4.0;     // width of the bright line
	float fill = 0.0;    // soft body
	float lit = 0.0;     // bright detail inside
	float show = 1.0;
	float glow = 16.0;
	if (kind < 1.5) {
		vec2 h = size - HEM;
		vec2 q = abs(at) - h + h.y;
		d = h.y - length(max(q, 0.0)) - min(max(q.x, q.y), 0.0);
		float s = (at.x + h.x) / (2.0 * h.x);
		float gap = clamp(h.y * 2.6, 80.0, 150.0);
		fill = 0.20 + 0.16 * s;
		fill += 0.26 * done * cut(done * h.x * 2.0 - at.x - h.x, px * 2.0);
		if (abs(k.y) > 0.5) {
			float ends = smoothstep(h.y * 0.6, h.y * 0.6 + gap * 0.8, at.x + h.x) * smoothstep(h.y * 0.25, h.y * 0.25 + 30.0, h.x - at.x - abs(at.y) * 0.3);
			lit = 0.95 * ends * arrows(vec2(at.x * k.y, at.y), h.y * 0.70, gap, clamp(h.y * 0.3, 9.0, 15.0), px);
		}
		show = mix(0.25, 1.0, smoothstep(0.0, 130.0, at.x + h.x));
		glow = min(16.0, h.y * 0.45);
	} else if (kind < 3.5) {
		float r = size.x - HEM;
		float l = length(at);
		float turn = atan(at.y, at.x) / 6.28318530718 + 0.5;
		d = r - l;
		if (kind < 2.5) {
			fill = 0.13 + 0.15 * smoothstep(0.35, 1.0, l / r);
			fill += 0.26 * done * cut(done * r - l, px * 2.0);
			glow = clamp(r * 0.10, 10.0, 34.0);
			// An inner ring broken into four, like the dial of an astrolabe, with a tick at each break.
			float in_ = clamp(r * 0.07, 9.0, 24.0);
			float q = abs(fract((turn + k.y) * 4.0) - 0.5) * 2.0;            // 1 at a break
			float band = cut(1.6 - abs(d - in_), px);
			float arc = (1.0 - q) * 0.25 * 3.14159 * l;                       // along the circle from the middle of a break
			lit = 0.75 * band * smoothstep(in_ * 1.1, in_ * 1.1 + 2.0, arc);
			float tooth = in_ * 1.1 - abs(d - in_ * 0.9);                       // a small lozenge in the break
			lit = max(lit, 0.95 * cut(tooth * 0.55 - arc, px));
		} else {
			rim = k.w;
			bright = mix(c, vec3(1.0), 0.22);   // these tell friend from foe, so they keep their colour
			glow = min(26.0, r * 0.12);
			fill = 0.0;
			if (k.y > 0.5) {
				float q = abs(fract((turn + k.z) * k.y) - 0.5) * 6.28318 * l / k.y;
				show = cut(0.31 * 6.28318 * l / k.y - q, px);
			}
		}
	} else if (kind < 4.5) {
		float r = size.x - HEM;
		float l = length(at);
		float span = abs(k.w) * 6.28318530718;
		float mid = k.z * 6.28318530718 + span * 0.5;
		float a = mod(atan(at.y, at.x) - mid + 9.42477796, 6.28318530718) - 3.14159265;
		float off = span * 0.5 - abs(a);
		d = min(r - l, off < 1.5708 ? l * sin(off) : l);
		float inner = k.y * r;
		float band = cut(l - inner, px);
		fill = mix(0.14, 0.32, band);
		fill += 0.24 * done * cut((done * span - (span * 0.5 - a)) * l, px * 2.0);
		lit = 0.55 * cut(1.4 - abs(l - inner), px);
		float wide = (r - inner) * 0.5;
		float gap = (inner + wide) * span / 5.0;
		float ends = smoothstep(0.0, 0.25, off);
		lit = max(lit, 0.95 * ends * step(0.0, k.w) * arrows(vec2(-a * (inner + wide), l - inner - wide), wide * 0.56, gap, 13.0, px));
		show = mix(0.2, 1.0, smoothstep(30.0, 130.0, l));
	} else {
		// A sight on one person: a ring with four points that close on them.
		float r = size.x - HEM;
		float l = length(at);
		float a = atan(at.y, at.x) + k.y;
		float q = abs(mod(a, 1.5707963) - 0.7853982) * l;
		float ring = min(r * 0.80 - l, l - r * 0.80 + 5.0);
		float point = min((l - r * 0.60) * 0.42 - q, r - l);
		float s = max(min(ring, q - r * 0.20), point);
		float hem = clamp(1.0 + s / 7.0, 0.0, 1.0);
		float on = cut(s, px);
		ALBEDO = mix(vec3(0.03, 0.05, 0.08), mix(c, bright, 0.5), on);
		ALPHA = COLOR.a * max(on, hem * hem * 0.5);
		d = -1000.0;
		kind = 9.0;
	}
	if (kind < 8.0) {
		rim = max(rim, px * 1.5);
		float in_ = cut(d, px);
		float line = in_ * cut(rim - d, px);
		float halo = 0.34 * exp(-max(d, 0.0) / glow);
		float hem = clamp(1.0 + d / HEM, 0.0, 1.0);
		float body = in_ * (fill + halo * (1.0 - fill));
		vec3 col = mix(c, bright, clamp(max(line, lit * lit), 0.0, 1.0));
		float alpha = max(body, in_ * max(line * 0.95, lit));
		float dark = hem * hem * 0.60 * (1.0 - in_);
		// A thin shadow inside the bright line too, so that it stands out from its own glow on sand.
		float edge = in_ * (1.0 - line) * 0.55 * exp(-max(d - rim, 0.0) / 3.5) * (1.0 - lit);
		col = mix(mix(col, vec3(0.03, 0.06, 0.10), edge), vec3(0.03, 0.06, 0.10), 1.0 - in_);
		ALBEDO = col;
		ALPHA = COLOR.a * show * (alpha + edge * 0.7 + dark);
	}
}
