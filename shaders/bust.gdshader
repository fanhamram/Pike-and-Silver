shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// A hero who leans out of the frame of their portrait: free above, and cut off by its sides further down.
uniform vec2 sides = vec2(0.25, 0.75); // where the frame's two sides are, in shares of the picture's width
uniform float above = 0.42;            // and where they begin to hold the hero, in shares of its height
uniform vec2 soft = vec2(0.006, 0.10);
void fragment() {
	float in_ = smoothstep(sides.x - soft.x, sides.x + soft.x, UV.x) * smoothstep(sides.y + soft.x, sides.y - soft.x, UV.x);
	float free = smoothstep(above + soft.y, above, UV.y) * smoothstep(0.0, 0.05, UV.x) * smoothstep(1.0, 0.95, UV.x) * smoothstep(0.0, 0.05, UV.y);
	COLOR *= max(in_ * smoothstep(0.0, 0.05, UV.y), free);
}
