shader_type canvas_item;
uniform sampler2D sight : filter_linear;
global uniform vec3 daylight;
void fragment() { COLOR = vec4(texture(TEXTURE, UV).rgb * mix(vec3(1.0), daylight, 0.6) * mix(0.5, 1.0, texture(sight, UV).r), 1.0); }
