shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_premul_alpha, shadows_disabled, fog_disabled, skip_vertex_transform;
// Painted fire: tongues cut from drifting noise, in flat colours with a bright heart. Every flame is a card that turns to the camera.
// It stands on the middle of its lower edge. INSTANCE_CUSTOM:
//   x: kind (0 flame, 1 glow, 2 spark, 3 a flame lying the way it is laid, 4 a fan of fire blown along the ground) + a number of its own from 0 to 1,  y: how hot, 0 dying to 1,  z, w: how far its tip leans along x and z, in heights,
//   or for a fan how far its front has come (1 is all the way, more is how long ago that was) and half its width in radians
// White is fire in its natural colours, anything else an enemy's: see side.gdshaderinc.
#include "res://shaders/side.gdshaderinc"
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 alone = vec4(-1.0); // the same four numbers for a single flame that is not one of many
uniform vec4 alone_colour : source_color = vec4(1.0);
varying flat vec4 k;
varying flat vec4 tint;

void vertex() {
	bool one = alone.x >= 0.0;
	k = one ? alone : INSTANCE_CUSTOM;
	tint = one ? alone_colour : COLOR;
	vec2 size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	vec2 q = vec2(UV.x - 0.5, 1.0 - UV.y);
	vec3 up = normalize(mix(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[1].xyz, 0.45));
	vec3 at = MODEL_MATRIX[3].xyz;
	if (k.x >= 3.0) {
		at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	} else if (k.x >= 1.0) { // glows and sparks hang round their middle
		at += INV_VIEW_MATRIX[0].xyz * q.x * size.x + INV_VIEW_MATRIX[1].xyz * (q.y - 0.5) * size.y;
	} else {
		at += INV_VIEW_MATRIX[0].xyz * q.x * size.x + up * (q.y - 0.10) * size.y + vec3(k.z, 0.0, k.w) * q.y * q.y * size.y;
	}
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float kind = floor(k.x);
	float own = fract(k.x);
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	if (kind > 1.5 && kind < 2.5) {
		float d = length(UV * 2.0 - 1.0);
		float a = smoothstep(1.0, 0.6, d) * k.y;
		ALBEDO = mix(tint.rgb, vec3(1.0, 0.95, 0.7), smoothstep(0.6, 0.0, d)) * a;
		ALPHA = a * 0.8;
	} else if (kind > 0.5 && kind < 1.5) {
		float d = length(UV * 2.0 - 1.0);
		ALBEDO = tint.rgb * pow(max(1.0 - d, 0.0), 1.8) * k.y * tint.a;
		ALPHA = 0.0;
	} else if (kind > 3.5) {
		vec2 f = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
		float far = length(f);
		float turn = atan(f.x, f.y);
		float t = k.z * 0.5 + own * 9.0;
		float bend = (texture(noise, vec2(turn * 0.35 + own, far * 0.45 - t * 0.6)).r - 0.5) * 0.35 * far;
		float streak = texture(noise, vec2((turn + bend) * 0.62 + own * 3.0, far * 0.26 - t * 0.55)).r - 0.5;
		float fine = texture(noise, vec2((turn + bend) * 1.5 + own * 5.0, far * 0.62 - t * 1.1)).r - 0.5;
		float tips = texture(noise, vec2((turn + bend) * 1.15 + own * 7.0, own + t * 0.12)).r - 0.5;
		float front = min(k.z, 1.0) * (0.90 + tips * 0.55);
		float behind = max(k.z - far, 0.0);                          // how long the fire has been past here
		float edge = (k.w * (0.97 + fine * 0.30) - abs(turn)) * far;   // how far inside the fan
		float deep = min(min((front - far) * 2.6, edge * 3.4), 0.62);
		deep += 0.10 + streak * 1.0 + fine * 0.5 - max(behind - 0.42, 0.0) * 0.80;
		deep = min(deep, min((front - far) * 9.0, edge * 12.0)) * smoothstep(0.03, 0.10, far);
		float e = fwidth(deep) + 0.015;
		vec3 c = blaze(tint.rgb, 0.0);
		c = mix(c, blaze(tint.rgb, 1.0), smoothstep(0.10 - e, 0.10 + e, deep));
		c = mix(c, blaze(tint.rgb, 2.0), smoothstep(0.30 - e, 0.30 + e, deep));
		c = mix(c, blaze(tint.rgb, 3.0), smoothstep(0.56 - e, 0.56 + e, deep));
		c = mix(c, blaze(tint.rgb, 4.0), smoothstep(0.84 - e, 0.84 + e, deep));
		float a = smoothstep(0.0, e * 2.0, deep);
		ALBEDO = c * a;
		ALPHA = a * mix(0.6, 0.97, smoothstep(0.05, 0.4, deep));
	} else {
		float t = TIME * 0.9 + own * 17.0;
		float big = texture(noise, vec2(p.x * 0.10 + own * 3.7, p.y * 0.16 - t * 0.34)).r - 0.5;
		float fine = texture(noise, vec2(p.x * 0.30 + own * 7.1, p.y * 0.34 - t * 0.72)).r - 0.5;
		float x = p.x + (big * 1.5 + fine * 0.5) * p.y + sin(t * 5.0 + p.y * 4.0) * 0.10 * p.y;
		float wide = 0.80 * pow(max(1.0 - p.y, 0.0), 0.72) * smoothstep(-0.02, 0.20, p.y);
		float deep = 1.0 - abs(x) / max(wide, 0.001);               // 0 at the edge of the flame, 1 down its middle
		deep = min(deep, 1.0 - p.y * 0.35) + fine * 0.9 * (0.25 + p.y) - (1.0 - k.y) * (0.35 + p.y * 0.9) - p.y * 0.18;
		float e = fwidth(deep) + 0.015;
		vec3 c = blaze(tint.rgb, 0.0);
		c = mix(c, blaze(tint.rgb, 1.0), smoothstep(0.13 - e, 0.13 + e, deep));
		c = mix(c, blaze(tint.rgb, 2.0), smoothstep(0.31 - e, 0.31 + e, deep));
		c = mix(c, blaze(tint.rgb, 3.0), smoothstep(0.52 - e, 0.52 + e, deep));
		c = mix(c, blaze(tint.rgb, 4.0), smoothstep(0.74 - e, 0.74 + e, deep));
		float a = smoothstep(0.0, e * 2.0, deep) * tint.a;
		ALBEDO = c * a;
		ALPHA = a * mix(0.55, 0.96, smoothstep(0.05, 0.4, deep));
	}
}
