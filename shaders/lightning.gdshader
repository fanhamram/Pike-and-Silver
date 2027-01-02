shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix, shadows_disabled, fog_disabled, skip_vertex_transform;
// A stroke of lightning between two places, always facing the camera. It jumps to a new path many times a second.
uniform vec3 a;
uniform vec3 b;
uniform float wide = 16.0;      // half the width of the white-hot part
uniform float jagged = 1.0;     // 0: a smooth lash of light
uniform float age = 0.0;
uniform float strength = 1.0;
uniform float seed = 0.0;
uniform vec3 core : source_color = vec3(1.0, 0.97, 0.86);
uniform vec3 glow : source_color = vec3(1.0, 0.5, 0.1);
varying float far;
varying flat float long;

void vertex() {
	vec3 p = mix(a, b, VERTEX.x + 0.5);
	vec3 side = normalize(cross(b - a, CAMERA_POSITION_WORLD - p));
	VERTEX = (VIEW_MATRIX * vec4(p + side * VERTEX.z * wide * 16.0, 1.0)).xyz;
	long = length(b - a);
	far = UV.x * long;
}

float pick(float n, float s) { return fract(sin(n * 127.1 + s * 311.7) * 43758.5453) - 0.5; }
float kinks(float x, float every, float s) { float i = floor(x / every); return mix(pick(i, s), pick(i + 1.0, s), fract(x / every)); }
float path(float x, float s) {
	float held = smoothstep(0.0, 90.0, x) * smoothstep(0.0, 70.0, long - x);
	return held * (jagged * (kinks(x, 104.0, s) * 7.0 + kinks(x, 37.0, s + 3.0) * 3.2 + kinks(x, 13.0, s + 5.0) * 1.0) + (1.0 - jagged) * 2.6 * sin(x * 0.016 - age * 16.0 + s));
}

void fragment() {
	float y = (UV.y - 0.5) * 16.0;
	float s = seed + floor(age * 17.0) * 7.3;
	float d = abs(y - path(far, s));
	float twig = abs(y - path(far, s) - jagged * (kinks(far, 58.0, s + 9.0) * 6.0 + 1.5 * sign(pick(1.0, s))) * smoothstep(0.1, 0.5, UV.x) * smoothstep(1.0, 0.8, UV.x)) + 0.25;
	d = min(d, mix(9.0, twig, step(0.02, jagged) * step(-0.12, pick(floor(far / 58.0), s + 21.0))) * 1.9);
	float white = smoothstep(1.0, 0.45, d);
	float halo = exp(-d * 0.85);
	ALBEDO = mix(glow, core * 1.3, clamp(white + halo * halo * 0.5, 0.0, 1.0));
	ALPHA = clamp(white + halo * 0.85, 0.0, 1.0) * strength * smoothstep(8.0, 5.0, abs(y));
}
