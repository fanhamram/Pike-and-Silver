shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled, fog_disabled;
// Burning ground: a charred patch with fire running through its cracks.
// INSTANCE_CUSTOM: x: 0 round, 4 a strip with round ends, z: how hot the cracks are, w: how far it has spread, 0 to 1
// The instance's colour is white for natural fire, and red for an enemy's.
#include "res://shaders/side.gdshaderinc"
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
varying flat vec4 k;
varying flat vec2 size;
varying vec2 at;
varying vec2 map;

void vertex() {
	k = INSTANCE_CUSTOM;
	size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz)) * 0.5;
	at = (UV * 2.0 - 1.0) * size;
	map = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float r = size.y;
	float d = k.x > 2.0 ? length(vec2(max(abs(at.x) - (size.x - r), 0.0), at.y)) : length(at);
	float rough = texture(noise, map / 420.0).r - 0.5;
	float in_ = (r * k.w - d) / min(r, 90.0) + rough * 0.7 * smoothstep(0.0, 1.0, d / r);
	float patch_ = smoothstep(0.0, 0.22, in_);
	float web = abs(texture(noise, map / 300.0 + 0.3).r - 0.5) + abs(texture(noise, map / 130.0 - 0.2).r - 0.5) * 0.45;
	float beat = 0.75 + 0.25 * sin(TIME * 3.0 + map.x * 0.02 + map.y * 0.017);
	float crack = smoothstep(0.085, 0.02, web) * beat * k.z;
	float heat = smoothstep(0.24, 0.0, web) * 0.45 * k.z + smoothstep(0.35, 0.02, in_) * 0.5 * k.z;
	vec3 glow = blaze(COLOR.rgb, 1.0) * heat + mix(blaze(COLOR.rgb, 2.0), blaze(COLOR.rgb, 3.0), crack) * crack;
	float a = patch_ * 0.66 * COLOR.a;
	ALBEDO = (vec3(0.07, 0.03, 0.03) * a + glow * patch_ * COLOR.a);
	ALPHA = a;
}
