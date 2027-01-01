shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
// The wall of Kratt's storm: torn bands of air, dust and chaff that wind up and round an open funnel.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 air : source_color = vec3(0.87, 0.95, 0.92);
uniform vec3 chaff : source_color = vec3(0.94, 0.76, 0.34);
uniform vec3 dust : source_color = vec3(0.60, 0.48, 0.32);
uniform float strength = 1.0;
uniform float age = 0.0; // seconds it has been turning
uniform float way = 1.0;

void fragment() {
	float up = 1.0 - UV.y;
	float round_ = UV.x * 3.0 + age * 1.9 * way + up * 0.9;
	float wide = texture(noise, vec2(round_ * 0.33, up * 0.55 - age * 0.35)).r;
	float fine = texture(noise, vec2(round_ * 0.34, up * 3.1 - age * 0.5 + wide * 0.25)).r;
	float band = smoothstep(0.46, 0.60, fine * 0.62 + wide * 0.38);
	float fleck = smoothstep(0.62, 0.68, texture(noise, vec2(round_ * 1.3, up * 6.0 + age * 0.4)).r);
	float ends = smoothstep(0.0, 0.10, up) * (1.0 - smoothstep(0.55, 1.0, up));
	float facing = abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALBEDO = mix(mix(dust, air, smoothstep(0.02, 0.45, up + fine * 0.25)), chaff, fleck);
	ALPHA = clamp((band * 0.85 + fleck * 0.9) * ends * mix(1.0, 0.7, facing), 0.0, 1.0) * strength;
}
