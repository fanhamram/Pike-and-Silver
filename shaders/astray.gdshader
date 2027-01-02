shader_type canvas_item;
// What the Fairy Tune does to the eyes of whoever hears it: everything swims, each thing is seen twice, and there is a green and rosy light at the edge of it. Only the player it happens to sees this.
uniform sampler2D view : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 eye = vec2(0.5);      // where their hero stands, in shares of the screen
uniform float swim = 0.0;          // how far gone they are, from 0 to 1
uniform vec3 one : source_color = vec3(0.77, 0.95, 0.29);
uniform vec3 two : source_color = vec3(0.93, 0.59, 0.96);

void fragment() {
	float wide = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec2 d = (SCREEN_UV - eye) * vec2(wide, 1.0);
	float r = length(d);
	float turn = swim * 0.075 * sin(TIME * 2.3) * smoothstep(0.05, 0.75, r) + swim * 0.018 * sin(r * 17.0 - TIME * 5.0);   // the whole world rocks, and ripples run out through it
	d = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * d * (1.0 - 0.030 * swim * (1.0 + sin(TIME * 1.7)));
	vec2 at = eye + d / vec2(wide, 1.0) + swim * 0.0045 * vec2(sin(SCREEN_UV.y * 14.0 + TIME * 3.1), cos(SCREEN_UV.x * 17.0 - TIME * 2.7));
	float a = TIME * 1.9;
	vec2 apart = vec2(cos(a) / wide, 0.6 * sin(a)) * 0.011 * swim;
	vec3 c = mix(texture(view, at + apart).rgb, texture(view, at - apart).rgb, 0.45);
	float edge = smoothstep(0.34, 0.98, r + 0.05 * sin(atan(d.y, d.x) * 5.0 + TIME * 2.0));
	vec3 light = mix(one, two, 0.5 + 0.5 * sin(atan(d.y, d.x) * 3.0 - TIME * 1.6 + r * 6.0));
	COLOR = vec4(mix(c, c * 0.45 + light * 0.42, edge * 0.62 * swim), 1.0);
}
