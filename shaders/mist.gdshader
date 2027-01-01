shader_type canvas_item;
// Dark mist round the edge of the view while your hero is unseen. It glows like embers while an enemy is close enough to see them.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float strength = 0.0;
uniform float spotted = 0.0;

void fragment() {
	vec2 at = UV - 0.5;
	float drift = texture(noise, at * vec2(1.1, 0.7) + vec2(TIME * 0.020, TIME * 0.035)).r * 0.6 + texture(noise, at * vec2(2.3, 1.5) - vec2(TIME * 0.030, 0.0)).r * 0.4;
	float far = length(at * vec2(1.0, 0.95)) * 1.42 + (drift - 0.5) * 0.45;
	float a = smoothstep(0.62, 1.05, far);
	COLOR = vec4(mix(vec3(0.035, 0.045, 0.075), vec3(0.42, 0.13, 0.03), spotted * smoothstep(0.75, 1.0, far)), a * 0.80 * strength);
}
