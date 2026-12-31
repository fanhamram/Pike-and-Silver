shader_type spatial;
// Stylised look for every figure and building: painted colour, a soft rim of light, and dark where your team cannot see.
uniform sampler2D albedo_tex : source_color, hint_default_white;
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float glow = 0.0;
uniform float painted = 0.0; // how much of the light is already in the texture
uniform float shine : hint_range(0.0, 1.0) = 0.15;
varying vec3 where;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint * vec4(pow(COLOR.rgb, vec3(2.2)), 1.0);
	float seen = texture(sight, where.xz / map_size).r;
	c.rgb *= mix(vec3(0.34, 0.4, 0.46), vec3(1.0), seen);
	ALBEDO = c.rgb * (1.0 - painted);
	ROUGHNESS = 1.0 - shine * 0.8;
	SPECULAR = shine;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = c.rgb * (glow + painted) + c.rgb * rim * 0.35 * seen;
}
