shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled, skip_vertex_transform;
// A burst of light that always faces the camera: where a beam leaves the tower and where it lands.
uniform float size = 60.0;
uniform float age = 0.0;
uniform float strength = 1.0;
uniform float near = 0.0;
uniform float rays = 1.0; // 0: only a round glow
uniform vec3 core : source_color = vec3(1.0, 0.97, 0.86);
uniform vec3 glow : source_color = vec3(1.0, 0.5, 0.1);

void vertex() {
	vec4 c = VIEW_MATRIX * vec4(NODE_POSITION_WORLD, 1.0);
	VERTEX = (c.xyz + vec3(VERTEX.x, VERTEX.y, 0.0) * size * 2.0) * (1.0 - near / length(c.xyz)); // a little nearer, so that the body it lands on does not cut it in half
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float star = pow(abs(sin(a * 3.0 + age * 1.7)), 7.0) * 0.6 + pow(abs(sin(a * 2.0 - age * 2.6 + 1.0)), 11.0) * 0.5;
	float k = exp(-r * 4.6) + rays * star * exp(-r * 2.9) * 0.75;
	k *= 1.0 + 0.18 * sin(age * 37.0) * rays;
	k *= smoothstep(1.0, 0.75, r);
	ALBEDO = mix(glow, core * 1.2, smoothstep(0.28, 0.62, k));
	ALPHA = clamp(k * 2.3, 0.0, 1.0) * strength;
}
