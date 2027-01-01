shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled, skip_vertex_transform;
// The second tower's beam: a white-hot core in the colour of its side, with cords of light winding round it. It widens and quickens as it heats.
uniform vec3 a;  // from here, in the world
uniform vec3 b;  // to here
uniform float wide = 20.0;
uniform float heat = 0.0;
uniform float age = 0.0;
uniform float strength = 1.0;
uniform vec3 core : source_color = vec3(1.0, 0.97, 0.86);
uniform vec3 glow : source_color = vec3(1.0, 0.5, 0.1);
uniform vec3 hem : source_color = vec3(0.75, 0.08, 0.02); // deep enough to show on bright sand
varying float far;

void vertex() {
	vec3 p = mix(a, b, VERTEX.x + 0.5);
	vec3 side = normalize(cross(b - a, CAMERA_POSITION_WORLD - p));
	VERTEX = (VIEW_MATRIX * vec4(p + side * VERTEX.z * wide * 4.0, 1.0)).xyz;
	far = UV.x * length(b - a);
}

float cord(float y, float phase, float swing, float thick) {
	return smoothstep(thick, 0.0, abs(y - swing * sin(phase)));
}

void fragment() {
	float y = (UV.y - 0.5) * 8.0; // 1 is the edge of the beam itself
	float t = age * mix(9.0, 20.0, heat);
	float ends = smoothstep(0.0, 26.0, far) * 0.35 + 0.65;
	float ripple = 1.0 + 0.16 * sin(far * 0.055 - t * 2.1) + 0.10 * sin(far * 0.14 - t * 3.3);
	float d = abs(y) / ripple;
	float white = smoothstep(0.62, 0.30, d);
	float body = smoothstep(1.15, 0.55, d);
	float halo = exp(-max(d - 0.6, 0.0) * mix(1.7, 1.15, heat));
	float swing = mix(1.1, 1.9, heat);
	float cords = max(cord(y, far * 0.030 - t, swing, 0.30), cord(y, far * 0.030 - t + 3.14159, swing, 0.30)) * mix(0.25, 1.0, heat);
	cords = max(cords, cord(y, far * 0.019 - t * 0.7 + 1.0, swing * 1.25, 0.22) * heat);
	vec3 c = mix(hem, glow, clamp(halo * 1.5 - 0.35, 0.0, 1.0));
	c = mix(c, glow * 1.15, cords);
	c = mix(c, glow * 1.3, body);
	c = mix(c, core * 1.25, white);
	ALBEDO = c;
	ALPHA = clamp(max(max(halo * mix(0.34, 0.60, heat), cords * 0.85), body), 0.0, 1.0) * ends * strength;
}
