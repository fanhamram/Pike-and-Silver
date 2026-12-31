shader_type canvas_item;
// A shade that unwinds clockwise as an ability recharges.
uniform float left : hint_range(0.0, 1.0) = 0.0;
void fragment() {
	float a = fract(atan(UV.x - 0.5, 0.5 - UV.y) / 6.28318530718 + 1.0);
	COLOR = vec4(0.02, 0.05, 0.04, a > 1.0 - left ? 0.8 : 0.0);
}
