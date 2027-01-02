shader_type canvas_item;
render_mode unshaded;
// What is behind the face in a portrait: one plain colour, and on a killstreak a light in the colour of the hero's power, with slow rays.
uniform vec3 plain : source_color = vec3(0.2, 0.25, 0.3);
uniform vec3 tint : source_color = vec3(1.0, 0.6, 0.2);
uniform vec2 heart = vec2(0.5, 0.42);          // where the light comes from
uniform float power : hint_range(0.0, 1.2) = 0.0;
uniform float flash = 0.0;

void fragment() {
	vec2 p = UV - heart;
	float r = length(p);
	float a = atan(p.y, p.x);
	float rays = smoothstep(-0.25, 0.25, sin(a * 9.0 + TIME * 0.35)) * 0.6 + smoothstep(-0.3, 0.3, sin(a * 5.0 - TIME * 0.22)) * 0.4;
	vec3 dark = tint * 0.13;
	vec3 lit = mix(tint * 0.62, dark, smoothstep(0.0, 0.85, r)) + tint * rays * 0.20 * smoothstep(0.05, 0.3, r) * smoothstep(1.0, 0.35, r);
	lit += tint * flash * 0.5 * exp(-r * 3.0);
	COLOR = vec4(mix(plain, lit, min(power, 1.0)), 1.0);
}
