shader_type spatial;
// The ground, painted from the lane map. The Pantheon's half is grass over limestone, The Balance's half is sand over cracked sandstone.
// Each tile's alpha says how high its surface stands, so edges follow stones and tufts instead of a straight line.
uniform sampler2D lane_map : filter_linear, repeat_disable;   // r: distance to the road / 1200, g: clearings, b: trees overhead
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
// All eight tiles in one array, because browsers allow only 16 textures at once and the engine needs most of them.
uniform sampler2DArray tiles : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float map_size = 10400.0;
uniform float base_r = 2150.0;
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

// g: how fast `at` changes from pixel to pixel. Handing it over lets each half of the map skip the other half's tiles.
vec4 tile(float which, vec2 at, vec4 g) { return textureGrad(tiles, vec3(at, which), g.xy, g.zw); }

// Two surfaces meeting: k says which should win, and whichever stands higher shows through first.
vec4 meet(vec4 a, vec4 b, float k) {
	float t = smoothstep(-0.12, 0.12, (k - 0.5) * 1.6 + (b.a - a.a) * 0.6 * (1.0 - abs(k * 2.0 - 1.0)));
	return mix(a, b, t);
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
	float walk = (1.0 - smoothstep(120.0, 160.0, road)) * 0.6;
	if (r0 < base_r) c = meet(tile(PAVING_GREEK, q * 1.6, g * 1.6), west, max(max(walk, 1.0 - inside), smoothstep(0.62, 0.72, n2 + 0.25 * smoothstep(base_r - 350.0, base_r, r0))));
	if (r1 < base_r) c = meet(tile(PAVING_DESERT, q * 1.6, g * 1.6), east, max(max(walk, 1.0 - inside), smoothstep(0.58, 0.72, n2 + 0.25 * smoothstep(base_r - 350.0, base_r, r1))));
	// shade at the foot of the walls
	c.rgb *= 1.0 - 0.32 * smoothstep(95.0, 30.0, min(abs(r0 - base_r), abs(r1 - base_r))) * step(150.0, road) * inside;

	c.rgb *= shade(noise, p, TIME, rv.x);

	vec4 s = texture(sight, uv);
	// The painting already has its own contrast, so only a little is added; heroes keep more and stand out against it.
	ALBEDO = pow(c.rgb, vec3(1.3)) * 0.60 * hour(s) * mix(vec3(0.42, 0.47, 0.54), vec3(1.0), s.r);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
