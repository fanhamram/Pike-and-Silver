// The third pass: brush strokes. Each spot takes the calmest of four patches round it, which keeps edges sharp and flattens the rest.
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D pic : filter_linear, repeat_disable;
uniform float px = .002;
void fragment() {
	vec3 best = vec3(0); float low = 1e9;
	for (int q = 0; q < 4; q++) {
		vec2 s = vec2(q % 2 == 0 ? 1. : -1., q < 2 ? 1. : -1.); vec3 m = vec3(0), v = vec3(0);
		for (int i = 0; i <= 3; i++) { for (int j = 0; j <= 3; j++) { vec3 c = texture(pic, UV + s * vec2(float(i), float(j)) * px).rgb; m += c; v += c * c; } }
		m /= 16.; v = abs(v / 16. - m * m); float e = v.x + v.y + v.z; if (e < low) { low = e; best = m; }
	}
	vec3 c = mix(texture(pic, UV).rgb, best, .8), soft = vec3(0);
	for (int i = 0; i < 12; i++) { float a = float(i) * .5236; soft += max(texture(pic, UV + vec2(cos(a), sin(a)) * px * (i % 2 == 0 ? 9. : 18.)).rgb - .66, 0.); }
	COLOR = vec4(c + soft / 12. * .5, 1.);   // bright places bleed a little
}
