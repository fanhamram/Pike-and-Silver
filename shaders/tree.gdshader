shader_type spatial;
// Trees sink out of the way when they would hide your hero.
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform vec3 hero = vec3(-9999.0);
varying vec3 where;

void vertex() {
	vec2 d = MODEL_MATRIX[3].xz - hero.xz;
	float hide = smoothstep(170.0, 90.0, abs(d.x)) * smoothstep(-100.0, -20.0, d.y) * smoothstep(280.0, 180.0, d.y);
	VERTEX.y *= 1.0 - 0.78 * hide;
	VERTEX.xz *= 1.0 - 0.35 * hide;
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float seen = texture(sight, where.xz / map_size).r;
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), seen);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
