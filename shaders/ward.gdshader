shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, shadows_disabled;
uniform vec4 tint : source_color = vec4(1.0);
void fragment() {
	float bars = 0.55 + 0.45 * sin(UV.x * 40.0 + TIME * 1.5);
	ALBEDO = tint.rgb;
	ALPHA = (1.0 - UV.y) * 0.1 + UV.y * UV.y * (0.3 + 0.35 * bars);
}
