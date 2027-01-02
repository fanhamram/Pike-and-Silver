shader_type spatial;
render_mode cull_disabled;
// A flag on its pole. It streams eastward with the same gusts that move the trees, and slides down in folds when its gate has fallen.
uniform sampler2D cloth : source_color, filter_linear_mipmap;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform sampler2D noise : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform float map_size = 10400.0;
uniform vec2 size = vec2(138.0, 69.0);
uniform float seed = 0.0;
uniform float drop = 220.0;        // how far it is from the top of the pole to the wall
uniform float down = 0.0;          // 0: flying, 1: gone
uniform float thin = 0.0;          // 1: mostly holes, as your hero is behind it
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;
varying float fold;

void vertex() {
	float u = UV.x;
	float v = UV.y;
	vec2 at = NODE_POSITION_WORLD.xz;
	float blow = smoothstep(0.35, 0.75, textureLod(noise, at / vec2(2600.0, 1500.0) - TIME * vec2(0.055, 0.075), 0.0).r);
	float calm = (1.0 - 0.45 * blow) * (1.0 + 1.5 * down);
	float t = TIME * (4.2 + 1.5 * sin(seed * 7.0) * 0.2) + seed * 2.3;
	float k = u * (1.35 - 0.35 * u);
	float wave = sin(u * 8.5 - t + v * 0.9) * 0.62 + sin(u * 14.0 - t * 1.63 + v * 1.7 + seed) * 0.24;
	fold = (cos(u * 8.5 - t + v * 0.9) * 0.62 + 0.4 * cos(u * 14.0 - t * 1.63 + v * 1.7 + seed)) * k;
	float shrink = 1.0 - 0.72 * smoothstep(0.0, 0.5, down);
	vec3 p;
	p.x = 3.0 + u * size.x * (0.97 - 0.06 * calm) * shrink;
	p.y = -v * size.y * 0.90 - u * u * 26.0 * calm - smoothstep(0.1, 1.0, down) * drop - 22.0 * u * down;
	p.z = wave * 15.0 * k + v * size.y * 0.42 * (0.4 + 0.6 * u) + 6.0 * u;      // the lower edge swings out towards the camera, which looks down steeply
	VERTEX = p;
	NORMAL = normalize(vec3(-fold * 0.95, 0.42, 1.0));
	where = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
}

void fragment() {
	vec4 s = texture(cloth, UV);
	float hole = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	if (s.a < 0.5 || hole < max(0.8 * thin, smoothstep(0.75, 1.0, down))) {
		discard;
	}
	vec4 l = texture(sight, where.xz / map_size);
	vec3 c = s.rgb * (1.0 + 0.30 * fold) * mix(vec3(0.92, 0.94, 1.02), vec3(1.05, 1.02, 0.96), smoothstep(-0.4, 0.5, fold));
	c *= hour(l) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), l.r);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-fold * 0.95, 0.42, 1.0)), 0.0)).xyz);
	ALBEDO = c * 0.42;
	EMISSION = c * 0.55;
	ROUGHNESS = 0.9;
	SPECULAR = 0.1;
}
