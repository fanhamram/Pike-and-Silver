shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
// A dark painted line around a hero, a little wider and coloured when the cursor is on them.
#include "res://shaders/hero.gdshaderinc"
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap;
uniform vec4 line_colour : source_color = vec4(0.05, 0.02, 0.09, 0.0); // alpha: 0 a dark line in the hero's own colours, 1 this colour
uniform float width = 1.1; // in pixels on a 900 pixel high screen
uniform float drawn = 0.0; // 1: the line stays while the hero is unseen, for those who can still see them
varying vec3 from;

void vertex() {
	from = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - vec3(NODE_POSITION_WORLD.x, 0.0, NODE_POSITION_WORLD.z);
	vec4 eye = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	eye.xyz *= 1.0 + 16.0 / length(eye.xyz); // pushed back, so the line runs round the figure and not across it
	vec4 at = PROJECTION_MATRIX * eye;
	vec2 n = (PROJECTION_MATRIX * vec4(normalize(MODELVIEW_NORMAL_MATRIX * NORMAL), 0.0)).xy;
	at.xy += normalize(n * VIEWPORT_SIZE + 1e-5) / VIEWPORT_SIZE * 2.0 * width * VIEWPORT_SIZE.y / 900.0 * at.w;
	POSITION = at;
}

void fragment() {
	if (left_of(from) < 0.02 * step(0.001, gone) || veil * (1.0 - drawn) > 0.35) {
		discard;
	}
	vec3 c = texture(albedo_tex, UV).rgb;
	ALBEDO = mix(c * 0.13 + vec3(0.02, 0.012, 0.035), line_colour.rgb, line_colour.a);
}
