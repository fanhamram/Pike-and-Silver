shader_type canvas_item;
// A picture with round corners, for frames drawn over it. `corner` is their radius as a share of the picture's side.
uniform float corner = 0.1;

void fragment() {
	vec2 q = abs(UV - 0.5) - 0.5 + corner;
	float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - corner;
	COLOR.a *= 1.0 - smoothstep(-fwidth(UV.x), 0.0, d);
}
