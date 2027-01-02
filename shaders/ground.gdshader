shader_type spatial;
// The ground, painted from the lane map. The Pantheon's half is grass over limestone, The Balance's half is sand over cracked sandstone.
// Each tile's alpha says how high its surface stands, so edges follow stones and tufts instead of a straight line.
uniform sampler2D lane_map : filter_linear, repeat_disable;   // r: distance to the road / 1200, g: clearings, b: trees overhead
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
// All tiles in one array, because browsers allow only 16 textures at once and the engine needs most of them.
uniform sampler2DArray tiles : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float map_size = 10400.0;
uniform float base_r = 2740.0;
uniform vec4 gates0;   // the angles of each base's four gates, seen from its corner
uniform vec4 gates1;
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

const float GRASS = 0.0;
const float LIMESTONE = 1.0;
const float PATH_GREEK = 2.0;
const float PAVING_GREEK = 3.0;
const float SAND = 4.0;
const float CRACKED = 5.0;
const float PATH_DESERT = 6.0;
const float PAVING_DESERT = 7.0;
const float RIVER_BED = 8.0;
const float BANDS_GREEK = 9.0;
const float BANDS_DESERT = 10.0;
// Where things are in a base: how far from its corner, and for the last three from both straight walls. As in scripts/map.gd.
const float TERRACE = 1040.0;
const float AVENUE = 2080.0;
const float HOME = 400.0;
const float THRONE = 1185.0;
const vec2 WING = vec2(225.0, 850.0);

// g: how fast `at` changes from pixel to pixel. Handing it over lets each half of the map skip the other half's tiles.
vec4 tile(float which, vec2 at, vec4 g) { return textureGrad(tiles, vec3(at, which), g.xy, g.zw); }

// Two surfaces meeting: k says which should win, and whichever stands higher shows through first.
vec4 meet(vec4 a, vec4 b, float k) {
	float t = smoothstep(-0.12, 0.12, (k - 0.5) * 1.6 + (b.a - a.a) * 0.6 * (1.0 - abs(k * 2.0 - 1.0)));
	return mix(a, b, t);
}

// A strip of the band tiles: `row` of eight, `rows` high, laid `w` wide. across runs from 0 to 1, along is in game units. t and n: which ways those two run on the ground.
vec4 strip(float which, float row, float rows, float across, float along, float w, float round_, vec2 t, vec2 n, vec4 dp) {
	float long = w * 8.0 / rows;
	if (round_ > 0.0) long = round_ / max(1.0, floor(round_ / long + 0.5));   // so that it meets itself
	vec2 k = vec2(1.0 / long, rows / 8.0 / w);
	return textureGrad(tiles, vec3(along * k.x, (row + clamp(across, 0.01, 0.99) * rows) / 8.0, which), vec2(dot(dp.xy, t), dot(dp.xy, n)) * k, vec2(dot(dp.zw, t), dot(dp.zw, n)) * k);
}
float between(float x, float a, float b, float soft) { return smoothstep(a - soft, a + soft, x) * smoothstep(b + soft, b - soft, x); }

// A way laid in the ground from `a` along `f`, over `long`: a patterned middle between two edges. half_: half its width. edge_: the row its edges take.
vec4 way(float bands, float edge_, float half_, vec2 from, vec2 f, vec4 dp) {
	vec2 e = vec2(-f.y, f.x);
	float s = dot(from, e);
	float k = half_ / 94.0;
	return abs(s) < 60.0 * k ? strip(bands, 6.0, 2.0, s / (120.0 * k) + 0.5, dot(from, f), 120.0 * k, 0.0, f, e, dp) : strip(bands, edge_, 1.0, (half_ - abs(s)) / (34.0 * k), dot(from, f), 34.0 * k, 0.0, f, e, dp);
}

// The floor of a base. Everything is measured from its corner, and the numbers follow those in scripts/map.gd: an avenue links the four shrines, a way runs from each to its gate,
// rings lie round the throne and the spring, and the terrace in the corner has paving of its own, with ways from the spring to its door, to the shop and to the old tree.
// laid: how much of what we see is such work, which is kept better than plain paving.
vec4 base_floor(float plain, float bands, vec2 p, vec2 corner, vec2 sgn, vec4 gates, vec2 q, vec4 g, out float laid) {
	vec4 dp = g * 900.0;
	float soft = max(length(dp.xy), length(dp.zw)) * 0.5;
	vec2 d = p - corner;
	float r = length(d);
	vec2 n = d / r;
	vec2 t = vec2(-n.y, n.x);
	float a = atan(d.y, d.x);
	vec2 w = d * sgn;   // from the two straight walls
	bool west = plain == PAVING_GREEK;
	vec4 c = tile(plain, q * 1.6, g * 1.6);
	laid = 0.0;
	float m;
	m = smoothstep(TERRACE + soft, TERRACE - soft, r);
	if (m > 0.0) {   // laid slantwise and paler than the court outside
		const mat2 slant = mat2(vec2(0.7071), vec2(-0.7071, 0.7071));
		vec4 v = tile(plain, slant * q * 2.1, vec4(slant * g.xy, slant * g.zw) * 2.1);
		v.rgb = mix(v.rgb, west ? vec3(0.93, 0.90, 0.84) : vec3(0.95, 0.80, 0.56), 0.34);
		c = mix(c, v, m);
		laid = m;
	}

	// along the foot of the walls
	float foot = min(w.x, w.y);
	m = between(foot, 34.0, 66.0, soft);
	if (m > 0.0) {
		bool up = w.x < w.y;
		vec2 along = up ? vec2(0.0, 1.0) : vec2(1.0, 0.0);
		c = mix(c, strip(bands, 0.0, 1.0, (foot - 34.0) / 32.0, up ? p.y : p.x, 32.0, 0.0, along, along.yx, dp), m);
		laid = m;
	}
	m = between(r, base_r - 106.0, base_r - 70.0, soft) * step(66.0, foot);
	if (m > 0.0) { c = mix(c, strip(bands, 0.0, 1.0, (r - base_r + 106.0) / 36.0, a * (base_r - 88.0), 36.0, 0.0, t, n, dp), m); laid = max(laid, m); }

	// the avenue, its courses bent with it
	m = between(r, AVENUE - 94.0, AVENUE + 94.0, soft) * step(66.0, foot);
	if (m > 0.0) {
		vec2 k = vec2(2.9 / 900.0);
		vec4 v = textureGrad(tiles, vec3(a * AVENUE * k.x, r * k.y, plain), vec2(dot(dp.xy, t), dot(dp.xy, n)) * k, vec2(dot(dp.zw, t), dot(dp.zw, n)) * k);
		float in_ = 94.0 - abs(r - AVENUE);
		if (in_ < 36.0) v = strip(bands, west ? 3.0 : 2.0, 1.0, r < AVENUE ? 1.0 - in_ / 36.0 : in_ / 36.0, a * AVENUE, 36.0, 0.0, t, n, dp);
		c = mix(c, v, m);
		laid = max(laid, m);
	}

	// the ways to the gates
	vec4 off = abs(vec4(a) - gates);
	off = min(off, 6.2831853 - off);
	float near = min(min(off.x, off.y), min(off.z, off.w));
	float aside = near * r;
	m = smoothstep(94.0 + soft, 94.0 - soft, aside) * step(AVENUE + 94.0, r);
	if (m > 0.0) {
		float mine = off.x == near ? gates.x : off.y == near ? gates.y : off.z == near ? gates.z : gates.w;
		vec4 v = way(bands, west ? 2.0 : 3.0, 94.0, d, vec2(cos(mine), sin(mine)), dp);
		c = mix(c, v, m);
		laid = max(laid, m);
	}

	// on the terrace: along the foot of its wall, over its doorstep, and from the spring to the door and to both wings. Past the door the way goes on to the throne and the avenue
	vec2 h = d - sgn * HOME;
	float l = length(h);
	vec2 mid = sgn * 0.70711;
	float ahead = dot(d, mid);
	float beside = abs(dot(d, vec2(-mid.y, mid.x)));
	m = between(r, TERRACE - 75.0, TERRACE - 41.0, soft) * step(66.0, foot);
	if (m > 0.0) { c = mix(c, strip(bands, west ? 2.0 : 3.0, 1.0, (r - TERRACE + 75.0) / 34.0, a * (TERRACE - 58.0), 34.0, 0.0, t, n, dp), m); laid = max(laid, m); }
	if (r < TERRACE && l > 240.0) {
		vec2 f = normalize(w.x < w.y ? WING - vec2(HOME) : WING.yx - vec2(HOME)) * sgn;
		m = smoothstep(58.0 + soft, 58.0 - soft, abs(dot(h, vec2(-f.y, f.x)))) * step(0.0, dot(h, f)) * step(l, length(WING - vec2(HOME)));
		if (m > 0.0) { c = mix(c, way(bands, west ? 2.0 : 3.0, 58.0, h, f, dp), m); laid = max(laid, m); }
		vec2 o = d - (w.x < w.y ? WING : WING.yx) * sgn;
		float far = length(o);
		m = between(far, 104.0, 140.0, soft);
		if (m > 0.0) { o /= far; c = mix(c, strip(bands, west ? 1.0 : 0.0, 1.0, (140.0 - far) / 36.0, atan(o.y, o.x) * 122.0, 36.0, 766.55, vec2(-o.y, o.x), o, dp), m); laid = max(laid, m); }
	}
	m = smoothstep(94.0 + soft, 94.0 - soft, beside) * step(0.0, ahead) * step(r, AVENUE - 94.0);
	if (m > 0.0) { c = mix(c, way(bands, west ? 2.0 : 3.0, 94.0, d, mid, dp), m); laid = max(laid, m); }
	m = between(r, TERRACE - 27.0, TERRACE + 27.0, soft) * step(beside, TERRACE * 0.2588);
	if (m > 0.0) { c = mix(c, strip(bands, 4.0, 2.0, (TERRACE + 27.0 - r) / 54.0, a * TERRACE, 54.0, 0.0, t, n, dp), m); laid = max(laid, m); }

	// round the spring, and round the throne
	m = smoothstep(240.0 + soft, 240.0 - soft, l);
	if (m > 0.0) { c = mix(c, tile(plain, q * 1.6, g * 1.6), m); laid = max(laid, m); }
	m = between(l, 240.0, 276.0, soft);
	if (m > 0.0) { vec2 o = h / l; c = mix(c, strip(bands, west ? 1.0 : 0.0, 1.0, (276.0 - l) / 36.0, atan(h.y, h.x) * 258.0, 36.0, 1621.06, vec2(-o.y, o.x), o, dp), m); laid = max(laid, m); }
	h = d - sgn * THRONE;
	l = length(h);
	m = smoothstep(304.0 + soft, 304.0 - soft, l);
	if (m > 0.0) {
		vec2 o = h / l;
		vec2 b = vec2(-o.y, o.x);
		float turn = atan(h.y, h.x);
		vec4 v = l > 268.0 ? strip(bands, west ? 0.0 : 1.0, 1.0, (304.0 - l) / 36.0, turn * 286.0, 36.0, 1796.99, b, o, dp)
			: l > 180.0 ? strip(bands, 4.0, 2.0, (268.0 - l) / 88.0, turn * 224.0, 88.0, 1407.43, b, o, dp)
			: strip(bands, 3.0, 1.0, (180.0 - l) / 42.0, turn * 159.0, 42.0, 999.03, b, o, dp);
		c = mix(c, v, m);
		laid = max(laid, m);
	}
	return c;
}

void fragment() {
	vec2 p = where.xz;
	vec2 uv = p / map_size;
	float n1 = texture(noise, p / 5200.0).r;
	float n2 = texture(noise, p / 1700.0 + 0.37).r;
	float n3 = texture(noise, p / 430.0).r;
	vec4 m = texture(lane_map, uv);
	vec2 past = max(max(-p, p - map_size), vec2(0.0));   // beyond the map's square there is only wild ground
	float inside = 1.0 - smoothstep(26.0, 86.0, max(past.x, past.y) + (n3 - 0.5) * 50.0);
	m = mix(vec4(1.0, 0.0, 0.0, 1.0), m, inside);
	float road = m.r * 1200.0 + (n3 - 0.5) * 60.0;
	float open = clamp(m.g + (n3 - 0.5) * 0.35, 0.0, 1.0);
	vec2 q = p / 900.0;
	vec4 g = vec4(dFdx(q), dFdy(q));

	float blow = gust(noise, p, TIME);
	float streak = texture(noise, vec2(p.x * 0.8 + p.y * 0.6, (p.y * 0.8 - p.x * 0.6) * 4.5) / 2300.0 - vec2(TIME * 0.11, 0.0)).r;
	float by_road = smoothstep(420.0, 200.0, road);
	float on_road = 1.0 - smoothstep(135.0, 185.0, road);
	float clearing = smoothstep(0.35, 0.8, open) * 0.8;

	// The river lies where the two lands meet, so only a strip under the water needs both.
	vec2 rv = river(p);
	float edge = shore(p, rv.x, n2, n3);
	float side = smoothstep(-60.0, 60.0, rv.x + (n3 - 0.5) * 90.0);
	vec4 west = vec4(0.0);
	vec4 east = vec4(0.0);
	if (side < 1.0) {
		// The Pantheon: limestone breaks through the grass in broad patches, and more often beside the roads.
		float rock = smoothstep(0.57, 0.72, n2 + 0.09 * by_road - 0.25 * m.b);
		vec4 turf = tile(GRASS, q, g);
		turf.rgb = pow(turf.rgb, vec3(0.88)) * vec3(1.20, 1.14, 1.0) * (1.0 + 0.16 * blow);   // a gust runs over the grass as a pale sheen
		vec4 lime = tile(LIMESTONE, q * 0.92 + 0.3, g * 0.92);
		west = meet(meet(turf, lime, rock), lime, clearing);
		west.rgb *= mix(vec3(0.92, 0.95, 0.90), vec3(1.10, 1.05, 0.95), n1);
		if (on_road > 0.0) west = meet(west, tile(PATH_GREEK, q, g), on_road);
	}
	if (side > 0.0) {
		// The Balance: drifts of sand over bare rock.
		float bare = smoothstep(0.50, 0.68, n2 + 0.08 * by_road);
		vec4 stone = tile(CRACKED, q * 0.9 + 0.3, g * 0.9);
		east = meet(meet(tile(SAND, q * 0.95, g * 0.95), stone, bare), stone, clearing);
		east.rgb *= mix(vec3(0.95, 0.91, 0.89), vec3(1.05, 1.03, 1.0), n1);
		if (on_road > 0.0) {
			vec4 worn = tile(PATH_DESERT, q, g);
			worn.rgb *= vec3(0.97, 0.90, 0.85);
			east = meet(east, worn, on_road);
		}
		east.rgb = mix(east.rgb, vec3(1.0, 0.88, 0.66), 0.30 * blow * smoothstep(0.44, 0.78, streak));   // sand lifted off the dunes
	}
	vec4 c = meet(west, east, side);
	if (edge < RIVER_HALF + 80.0) {
		float deep = smoothstep(RIVER_HALF + 5.0, 60.0, edge);
		vec2 bend = deep * 0.006 * vec2(sin(TIME * 1.3 + p.y * 0.021), cos(TIME * 1.1 + p.x * 0.019));   // the bed wavers under moving water
		vec4 bed = tile(RIVER_BED, q * 1.25 + bend, g * 1.25);
		bed.rgb *= mix(vec3(0.94, 1.0, 1.0), vec3(1.10, 0.98, 0.84), side);
		float ford = 1.0 - smoothstep(110.0, 230.0, road);
		c = meet(c, bed, smoothstep(RIVER_HALF + 62.0, RIVER_HALF - 25.0, edge) * (1.0 - 0.5 * ford));
		c.rgb *= mix(1.0, 0.66, smoothstep(RIVER_HALF + 48.0, RIVER_HALF + 2.0, edge));   // wet at the water's edge
	}
	c.rgb *= 1.0 - 0.13 * smoothstep(26.0, 0.0, abs(road - 172.0)) * smoothstep(RIVER_HALF, RIVER_HALF + 80.0, edge);
	c.rgb *= mix(vec3(1.0), mix(vec3(0.62, 0.70, 0.72), vec3(0.80, 0.72, 0.74), side), m.b);

	vec2 c0 = vec2(0.0, map_size);
	vec2 c1 = vec2(map_size, 0.0);
	float r0 = length(p - c0);
	float r1 = length(p - c1);
	float laid;
	if (r0 < base_r) {
		vec4 f = base_floor(PAVING_GREEK, BANDS_GREEK, p, c0, vec2(1.0, -1.0), gates0, q, g, laid);
		c = meet(f, west, max(1.0 - inside, smoothstep(0.64, 0.74, n2 - 0.13 * laid + 0.16 * smoothstep(base_r - 350.0, base_r, r0))));
	}
	if (r1 < base_r) {
		vec4 f = base_floor(PAVING_DESERT, BANDS_DESERT, p, c1, vec2(-1.0, 1.0), gates1, q, g, laid);
		c = meet(f, east, max(1.0 - inside, smoothstep(0.60, 0.74, n2 - 0.13 * laid + 0.16 * smoothstep(base_r - 350.0, base_r, r1))));
	}
	// shade at the foot of the walls
	c.rgb *= 1.0 - 0.32 * smoothstep(95.0, 30.0, min(abs(r0 - base_r), abs(r1 - base_r))) * step(150.0, road) * inside;

	if (damp > 0.0) {
		// Wet ground is darker, and water gathers in the lowest places and shows the grey sky.
		float low = texture(noise, p / 980.0 + 0.61).r + 0.15 * (n3 - 0.5) + 0.10 * (c.a - 0.5) - 0.02 * on_road;
		float brim = mix(0.265, 0.322, damp);                       // they fill up slowly and shrink again
		float pool = smoothstep(brim, brim - 0.014, low) * step(RIVER_HALF + 40.0, edge) * damp;
		float sky = smoothstep(0.35, 0.65, texture(noise, (p + vec2(0.0, 30.0) * n3) / vec2(900.0, 420.0) + vec2(TIME * 0.014, TIME * 0.022)).r);
		float shore_ = smoothstep(brim - 0.030, brim - 0.012, low) * pool;   // the light catches on the brim
		c.rgb *= mix(1.0, 0.86, damp) * (1.0 - 0.22 * smoothstep(brim + 0.06, brim, low) * damp);
		c.rgb = mix(c.rgb, c.rgb * vec3(0.30, 0.42, 0.46) + mix(vec3(0.10, 0.20, 0.24), vec3(0.52, 0.64, 0.70), sky) + 0.16 * shore_, 0.82 * pool);
		if (rain > 0.0) c.rgb += vec3(0.26, 0.30, 0.33) * rain * drops(p, TIME) * (0.12 + 0.88 * pool);
	}
	c.rgb *= shade(noise, p, TIME, rv.x);

	vec4 s = texture(sight, uv);
	// The painting already has its own contrast, so only a little is added; heroes keep more and stand out against it.
	ALBEDO = pow(c.rgb, vec3(1.3)) * 0.60 * hour(s) * mix(vec3(0.42, 0.47, 0.54), vec3(1.0), s.r);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
