shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled, skip_vertex_transform;
// A painted flame on a card that turns about its own upright toward the camera: tongues with clean edges, in three tones.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform vec2 size = vec2(70.0, 120.0);
uniform float heat = 0.0;
uniform float seed = 0.0;
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.62);
uniform vec3 mid : source_color = vec3(1.0, 0.62, 0.12);
uniform vec3 rim : source_color = vec3(0.86, 0.16, 0.05);

void vertex() {
	vec3 c = NODE_POSITION_WORLD;
	vec3 to = CAMERA_POSITION_WORLD - c;
	vec3 x = normalize(vec3(to.z, 0.0, -to.x));
	vec3 up = normalize(mix(vec3(0.0, 1.0, 0.0), normalize(cross(to, x)) * sign(cross(to, x).y), 0.45)); // leaning back a little, or the steep camera would flatten it
	float k = 1.0 + 0.45 * heat;
	VERTEX = (VIEW_MATRIX * vec4(c + x * VERTEX.x * size.x * k + up * (VERTEX.y + 0.5) * size.y * k, 1.0)).xyz;
}

void fragment() {
	float t = TIME * (1.0 + 0.5 * heat) + seed;
	float h = 1.0 - UV.y;
	float x = (UV.x - 0.5) * 2.0;
	float n = texture(noise, vec2(x * 0.16 + seed, h * 0.20 - t * 0.42)).r * 0.65 + texture(noise, vec2(x * 0.38 - seed, h * 0.42 - t * 0.75)).r * 0.35;
	x += (n - 0.5) * 0.9 * h + 0.10 * sin(t * 5.0 + h * 5.0) * h;
	float licks = 0.20 * sin(x * 7.0 + seed * 9.0 + t * 1.3) * sin(h * 6.0 - t * 6.0 + x * 3.0);
	float shape = 0.78 * pow(1.0 - h, 0.75) * sqrt(smoothstep(-0.02, 0.28, h)) - abs(x) + ((n - 0.5) * 0.9 + licks) * smoothstep(0.1, 0.6, h);
	shape -= 0.5 * smoothstep(0.80, 1.0, max(abs(UV.x - 0.5) * 2.0, h));
	float a = smoothstep(0.0, 0.05, shape);
	vec3 c = mix(rim, mid, smoothstep(0.08, 0.13, shape));
	c = mix(c, core, smoothstep(0.27, 0.34, shape));
	float seen = texture(sight, NODE_POSITION_WORLD.xz / map_size).r;
	ALBEDO = c * mix(0.45, 1.1 + 0.2 * heat, seen);
	ALPHA = a * 0.95;
}
