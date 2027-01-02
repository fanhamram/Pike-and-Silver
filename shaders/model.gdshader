shader_type spatial;
// Stylised look for every figure and building: painted colour, a soft rim of light, and dark where your team cannot see.
uniform sampler2D albedo_tex : source_color, hint_default_white;
uniform sampler2D feel_tex : hint_default_white; // green: how rough, blue: how metallic
uniform float feel = 0.0; // 1 when the model has such a texture
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float glow = 0.0;
uniform float painted = 0.0; // how much of the light is already in the texture
uniform float shine : hint_range(0.0, 1.0) = 0.15;
instance uniform float hit = 0.0; // a blow flashes white
uniform vec3 yours : source_color = vec3(0.18, 0.69, 1.0); // the colours of the two sides, from Marks
uniform vec3 theirs : source_color = vec3(1.0, 0.24, 0.13);
instance uniform float side = 0.0; // for what an ability makes: 1 your side's, -1 the enemy's. Red cloth and whatever glows is dyed
instance uniform float dyed = 0.0; // how much of all the rest is dyed too
varying vec3 where;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV) * tint * vec4(pow(COLOR.rgb, vec3(2.2)), 1.0);
	float seen = texture(sight, where.xz / map_size).r;
	c.rgb *= mix(vec3(0.34, 0.4, 0.46), vec3(1.0), seen);
	vec3 f = texture(feel_tex, UV).rgb;
	if (side != 0.0) {
		float light = dot(c.rgb, vec3(0.3, 0.59, 0.11));
		float cloth = smoothstep(0.55, 0.85, (c.r - max(c.g, c.b)) / max(c.r, 0.001));
		float lit = smoothstep(0.12, 0.75, 1.0 - f.r) * feel;
		vec3 dye = side > 0.0 ? yours : theirs;
		dye = mix(dye * (light * 2.1 + 0.02), vec3(light * 1.5), smoothstep(0.45, 1.0, light));
		c.rgb = mix(c.rgb, dye, max(max(cloth, lit), dyed));
	}
	float metal = f.b * feel;
	ALBEDO = c.rgb * (1.0 - painted) * (1.0 - 0.25 * metal);
	ROUGHNESS = mix(1.0 - shine * 0.8, max(f.g, 0.2), feel);
	SPECULAR = mix(shine, mix(0.75 * (1.0 - f.g), 1.0, metal), feel) * (0.3 + 0.7 * seen);
	METALLIC = 0.35 * metal;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = c.rgb * (glow + painted) + c.rgb * rim * mix(0.35, 0.6, metal) * seen;
	EMISSION = mix(EMISSION, vec3(1.0, 0.93, 0.84), 0.75 * hit);
	ALBEDO *= 1.0 - 0.75 * hit;
}
