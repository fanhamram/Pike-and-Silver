shader_type spatial;
// The ground, painted from the lane map: road, grass, clearings, base paving. Broad flat colours with soft edges.
uniform sampler2D lane_map : filter_linear, repeat_disable;   // r: distance to the road / 1200, g: clearings, b: trees overhead
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float base_r = 2150.0;
varying vec3 where;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

vec3 paving(vec2 p, vec2 corner, vec3 a, vec3 b, float n) {
	vec2 q = p - corner;
	float r = length(q);
	float row = floor(r / 150.0);
	float ring = fract(r / 150.0);
	float along = fract(atan(q.y, q.x) * (row + 0.5) + row * 0.37);
	float gap = 1.0 - smoothstep(0.0, 0.05, min(min(ring, 1.0 - ring), min(along, 1.0 - along) * 1.2));
	vec3 c = mix(a, b, step(0.5, fract(sin(row * 12.9 + floor(atan(q.y, q.x) * (row + 0.5) + row * 0.37) * 78.2) * 437.5)) * 0.35 + n * 0.2);
	return mix(c, b * 0.72, gap * 0.75);
}

void fragment() {
	vec2 p = where.xz;
	vec2 uv = p / map_size;
	float n1 = texture(noise, p / 2600.0).r;
	float n2 = texture(noise, p / 620.0).r;
	float n3 = texture(noise, p / 170.0).r;
	vec4 m = texture(lane_map, uv);
	float road = m.r * 1200.0 + (n2 - 0.5) * 90.0 + (n3 - 0.5) * 14.0;
	float east = smoothstep(-0.35, 0.35, uv.x - uv.y + (n1 - 0.5) * 0.35);
	vec3 g1 = mix(vec3(0.34, 0.50, 0.25), vec3(0.55, 0.50, 0.26), east);
	vec3 g2 = mix(vec3(0.42, 0.59, 0.30), vec3(0.67, 0.59, 0.32), east);
	vec3 grass = mix(g1, g2, smoothstep(0.44, 0.54, n2 * 0.85 + n3 * 0.15));
	grass *= mix(1.0, 0.72, m.b);
	vec3 dirt = mix(vec3(0.64, 0.53, 0.38), vec3(0.73, 0.62, 0.45), smoothstep(0.42, 0.56, n3 * 0.2 + n2 * 0.8));
	float ruts = smoothstep(26.0, 8.0, abs(abs(m.r * 1200.0) - 62.0)) * 0.1;
	vec3 c = mix(grass, dirt * 0.92, smoothstep(0.3, 0.7, m.g + (n3 - 0.5) * 0.5));
	c = mix(c, dirt * (1.0 - ruts), 1.0 - smoothstep(150.0, 172.0, road));
	c = mix(c, c * 0.8, smoothstep(12.0, 0.0, abs(road - 172.0)));
	float r0 = length(p - vec2(0.0, map_size));
	float r1 = length(p - vec2(map_size, 0.0));
	if (r0 < base_r) c = mix(paving(p, vec2(0.0, map_size), vec3(0.80, 0.76, 0.69), vec3(0.68, 0.63, 0.56), n2), dirt * 0.95, (1.0 - smoothstep(120.0, 150.0, road)) * 0.55);
	if (r1 < base_r) c = mix(paving(p, vec2(map_size, 0.0), vec3(0.82, 0.68, 0.45), vec3(0.70, 0.55, 0.33), n2), dirt * 0.95, (1.0 - smoothstep(120.0, 150.0, road)) * 0.55);
	vec2 past = max(max(-p, p - map_size), vec2(0.0));
	c = mix(c, grass / mix(1.0, 0.72, m.b) * 0.9, smoothstep(0.0, 30.0, max(past.x, past.y)));
	c *= 0.9 + n1 * 0.2;
	float seen = texture(sight, uv).r;
	ALBEDO = pow(c, vec3(2.2)) * mix(vec3(0.42, 0.47, 0.54), vec3(1.0), seen);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
