// The second pass: a dark line round the thing so that it stands off the wall, and a little light spilling past it.
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D pic : filter_linear, repeat_disable;
uniform float px = .002;
uniform float tier = 1.;
void fragment() {
	vec4 c = texture(pic, UV); vec3 o = c.rgb;   // alpha is 1 on the thing, and up to a half where light hangs in the air
	if (c.a < .98) {
		float near = 99., wide = 0., turn = fract(sin(dot(UV, vec2(127.1, 311.7))) * 43758.5);
		for (int i = 0; i < 24; i++) {
			float a = (float(i) + turn) * .2618; vec2 d = vec2(cos(a), sin(a));
			for (int j = 1; j <= 8; j++) { float r = float(j) * 3.; if (texture(pic, UV + d * r * px).a > .75) { near = min(near, r); break; } }
			for (int j = 0; j < 4; j++) { wide += step(.75, texture(pic, UV + d * px * (float(j) + fract(turn * 7. + float(i) * .618)) * 20.).a); }
		}
		float ink = .62 * smoothstep(9., 4., near) + .30 * smoothstep(26., 5., near), air = clamp(c.a * 2., 0., 1.); o *= mix((1. - ink) * (1. + wide / 96. * (.20 + .24 * tier)), 1., air * .85);
	}
	COLOR = vec4(o, 1.);
}
