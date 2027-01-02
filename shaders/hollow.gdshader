shader_type spatial;
render_mode cull_front, unshaded, fog_disabled, shadows_disabled;
// The inside of a statue that has come apart: dark, with a last glow in it that dies away.
uniform vec3 magic : source_color = vec3(1.0, 0.55, 0.15);
uniform float ember = 1.0;

void fragment() {
	float edge = 1.0 - abs(dot(NORMAL, VIEW));
	ALBEDO = mix(vec3(0.13, 0.095, 0.085) * (0.6 + 0.8 * edge), magic * 1.3, ember * (0.55 + 0.45 * edge));
}
