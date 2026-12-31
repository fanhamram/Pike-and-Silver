shader_type canvas_item;
uniform sampler2D sight : filter_linear;
void fragment() { COLOR = vec4(texture(TEXTURE, UV).rgb * mix(0.5, 1.0, texture(sight, UV).r), 1.0); }
