shader_type spatial;
// Stylised look for every figure and building: painted colour, a soft rim of light, and dark where your team cannot see.
uniform sampler2D albedo_tex : source_color, hint_default_white;
uniform sampler2D feel_tex : hint_default_white; // green: how rough, blue: how metallic
uniform float feel = 0.0; // 1 when the model has such a texture
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float glow = 0.0;
uniform float embers = 0.0; // how brightly the lamps and signs on it burn, where the model marks them
uniform float painted = 0.0; // how much of the light is already in the texture
uniform float shine : hint_range(0.0, 1.0) = 0.15;
instance uniform float hit = 0.0; // a blow flashes white
uniform vec3 theirs : source_color = vec3(1.0, 0.24, 0.13); // the enemy's red, from Marks
instance uniform float foe = 0.0; // 1 for what an enemy's ability makes: whatever glows on it is red
instance uniform float dyed = 0.0; // and how much of all the rest
instance uniform vec4 aura : source_color = vec4(0.0); // a light round a trooper who has the great serpent's strength
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint * vec4(pow(COLOR.rgb, vec3(2.2)), 1.0);
	vec4 s = texture(sight, where.xz / map_size);
	float seen = s.r;
	c.rgb *= mix(vec3(1.0), hour(s), 0.8 - 0.8 * glow) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), seen);
	vec3 f = texture(feel_tex, UV).rgb;
	if (foe > 0.0) {
		float light = dot(c.rgb, vec3(0.3, 0.59, 0.11));
		float lit = smoothstep(0.12, 0.75, 1.0 - f.r) * feel;
		c.rgb = mix(c.rgb, mix(theirs * (light * 2.1 + 0.02), vec3(light * 1.5), smoothstep(0.45, 1.0, light)), max(lit, dyed));
	}
	float burns = smoothstep(0.25, 0.85, 1.0 - f.r) * feel * embers;
	float metal = f.b * feel;
	ALBEDO = c.rgb * (1.0 - painted) * (1.0 - 0.25 * metal);
	ROUGHNESS = mix(1.0 - shine * 0.8, max(f.g, 0.2), feel);
	SPECULAR = mix(shine, mix(0.75 * (1.0 - f.g), 1.0, metal), feel) * (0.3 + 0.7 * seen);
	METALLIC = 0.35 * metal;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = c.rgb * (glow + painted) + c.rgb * rim * mix(0.35, 0.6, metal) * seen;
	EMISSION += texture(albedo_tex, UV).rgb * burns;
	EMISSION += aura.rgb * aura.a * (0.05 + 0.95 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.4)) * seen;
	EMISSION = mix(EMISSION, vec3(1.0, 0.93, 0.84), 0.75 * hit);
	ALBEDO *= 1.0 - 0.75 * hit;
}
