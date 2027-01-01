shader_type canvas_item;
// Red closing in from the edges of the screen when you are hit.
uniform float strength = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float edge = smoothstep(0.72, 1.35, length(p * vec2(0.95, 1.0)));
	COLOR = vec4(0.72, 0.05, 0.03, edge * strength * 0.75);
}
