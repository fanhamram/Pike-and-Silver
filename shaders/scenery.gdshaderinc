// Trees, rocks and ruins: a painted texture that already holds most of its light, a little wind, and dark where your team cannot see.
// Anything tall sinks out of the way when it would hide your hero.
uniform sampler2D albedo_tex : filter_linear_mipmap;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform vec3 hero = vec3(-9999.0);
uniform float sinks = 1.0;
uniform float wind = 5.0;
uniform float painted = 0.55; // how much of the light is already in the texture
uniform sampler2D noise : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform vec3 grade = vec3(1.0);   // shifts one piece's colour
uniform float tall = 2.0;          // how high it stands
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
#ifdef BRUSH
// Brush remembers which strip it belongs to. A strip opens up, half see-through, while someone you can see stands in it.
uniform float open_up[40];
uniform vec3 walkers[8];           // whoever pushes through it: x, z and how hard
varying flat float opened;
uniform vec4 fire[40];             // where a strip caught fire, how many seconds ago (below zero: it did not), and how many until it has all grown back
varying flat vec2 burns;           // how hot this plant is, and how charred
#endif
#ifdef MENHIR
// The signs carved on the standing stones light up. The red of the second texture is dark where they are.
uniform sampler2D feel_tex : hint_default_white;
uniform vec2 lit = vec2(0.0);      // how bright, for the ring in the north-west and the one in the south-east
#endif
varying vec3 where;
varying float up;      // 0 at the foot, 1 at the top
varying float leaf;    // how freely this part moves, which is also how thin it is

void vertex() {
	vec2 at = MODEL_MATRIX[3].xz;
	vec2 d = at - hero.xz;
	float hide = sinks * smoothstep(170.0, 90.0, abs(d.x)) * smoothstep(-100.0, -20.0, d.y) * smoothstep(280.0, 180.0, d.y);
	VERTEX.y *= 1.0 - 0.78 * hide;
	VERTEX.xz *= 1.0 - 0.35 * hide;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	if (wind > 0.0) {
		float t = TIME * 1.3 + at.x * 0.004 + at.y * 0.003;
		float blow = smoothstep(0.42, 0.72, textureLod(noise, at / vec2(2600.0, 1500.0) - TIME * vec2(0.055, 0.075), 0.0).r);
		float k = wind * UV2.x;
		w.x += (sin(t) * (0.7 + blow) + 0.4 * sin(t * 2.7 + w.y * 0.05) + 1.5 * blow) * k;
		w.z += (0.5 * sin(t * 1.4 + 1.0) + 1.3 * blow) * k * 0.6;
		w.y += sin(t * (1.9 + blow) + w.x * 0.06) * k * 0.35;
	}
#ifdef BRUSH
	opened = open_up[int(COLOR.a * 64.0 + 0.5)];
	vec4 f = fire[int(COLOR.a * 64.0 + 0.5)];
	burns = vec2(0.0);
	if (f.z >= 0.0) {
		float own = fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
		float since = f.z - distance(at, f.xy) / 230.0;
		float back = smoothstep(6.5 - 2.5 * own, 0.6, f.w);
		float down = smoothstep(0.5, 3.2 + own, since) * (1.0 - back);
		w.y *= 1.0 - (0.74 + 0.14 * own) * down;
		w.xz = mix(w.xz, at, 0.30 * down);
		burns = vec2(smoothstep(0.0, 0.6, since) * smoothstep(4.6 + own, 2.2, since), smoothstep(0.3, 2.2, since) * (1.0 - back));
	}
	for (int i = 0; i < 8; i++) {
		vec2 from = w.xz - walkers[i].xy;
		float near = (1.0 - smoothstep(20.0, 85.0, length(from))) * walkers[i].z * clamp(w.y / tall, 0.0, 1.0);
		w.xz += from / max(length(from), 8.0) * 44.0 * near;
		w.y *= 1.0 - 0.30 * near;
	}
#endif
	where = w.xyz;
	up = clamp(w.y / tall + 0.45 * max(NORMAL.y, 0.0), 0.0, 1.0);   // what faces the sky is lit, however low it lies
	leaf = wind > 0.0 ? UV2.x : 0.0;
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
#ifdef BRUSH
	// A fine weave of holes rather than real transparency, which would have to be sorted.
	if (fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715)))) < opened * 0.5) {
		discard;
	}
#endif
	vec3 c = pow(texture(albedo_tex, UV).rgb * COLOR.rgb * grade, vec3(1.3));
	// Darker and cooler at the foot, warm where the sun reaches the top, and leaves let some of it through.
	c *= mix(vec3(0.72, 0.76, 0.86), vec3(1.10, 1.06, 0.98), smoothstep(0.0, 0.7, up));
	c += c * vec3(0.22, 0.17, 0.0) * leaf * up;
	c *= shade(noise, where.xz, TIME, river(where.xz).x);
	vec4 s = texture(sight, where.xz / map_size);
	c *= hour(s) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), s.r);
#ifdef BRUSH
	float pale = smoothstep(0.42, 0.62, texture(noise, where.xz / 210.0).r) * smoothstep(0.1, 0.6, up);   // ash lies on what is charred
	c = mix(c, mix(vec3(0.060, 0.050, 0.046), vec3(0.34, 0.32, 0.31), pale) * (0.6 + up) * mix(vec3(0.5, 0.6, 0.8), vec3(1.0), s.r), 0.95 * burns.y);
	c *= mix(0.88, 1.12, opened);   // a strip nobody of yours stands in keeps its secret, and looks it
#endif
	ALBEDO = c * (1.0 - painted) * 0.75;
	EMISSION = c * painted * 0.92;
#ifdef BRUSH
	float lick = texture(noise, where.xz / 90.0 + vec2(0.0, -TIME * 0.6) + where.y / 160.0).r;
	EMISSION += vec3(1.0, 0.34, 0.06) * burns.x * smoothstep(0.35, 0.75, lick + 0.25 * up) * 1.5;
#endif
#ifdef MENHIR
	float sign_ = smoothstep(0.25, 0.85, 1.0 - texture(feel_tex, UV).r);
	EMISSION += vec3(0.62, 0.50, 1.0) * sign_ * (where.x + where.z < map_size ? lit.x : lit.y);
#endif
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
