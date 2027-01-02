// Towers and guardians: a painted light like the troops', polished metal, and glowing parts that heat up while it gathers a shot or burns someone.
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap;
uniform sampler2D feel_tex : hint_default_white, filter_linear_mipmap; // red: 1 where nothing glows, green: how rough, blue: how metallic
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float painted = 0.62; // how much of the light is already in the texture
uniform vec3 magic : source_color = vec3(1.0, 0.55, 0.15);
uniform float heat = 0.0; // 0 at rest, 1 at its hottest
uniform float hit = 0.0;
uniform float life = 1.0; // 0: whatever glowed has gone out for good
#include "res://shaders/hours.gdshaderinc"
#ifdef THINS
uniform float thin = 0.0;             // how far it gives way where it hides the player's hero
uniform vec3 hero = vec3(-9999.0);    // where they stand
#endif
varying vec3 where;
varying flat float seen;
varying flat vec3 day;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 s = textureLod(sight, NODE_POSITION_WORLD.xz / map_size, 0.0);
	seen = s.r;
	day = mix(daylight, hour(s), 0.45);   // its own fire lights it from above and leaves the rest to the moon
}

void fragment() {
#ifdef THINS
	if (thin > 0.0) {
		vec3 h = (VIEW_MATRIX * vec4(hero, 1.0)).xyz;
		float gone = thin * 0.86 * smoothstep(0.12, 0.06, length(VERTEX.xy / VERTEX.z - h.xy / h.z));
		if (fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715)))) < gone)
			discard;
	}
#endif
	vec3 c = texture(albedo_tex, UV).rgb * tint.rgb;
	vec3 f = texture(feel_tex, UV).rgb;
	float lit = smoothstep(0.12, 0.75, 1.0 - f.r) * life;
	float metal = f.b;
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	c *= mix(vec3(0.34, 0.4, 0.46), vec3(1.0), seen);
	float live = seen * lit;
	c *= mix(day, vec3(1.0), live);
	float beat = 0.5 + 0.5 * sin(TIME * 2.3 + where.y * 0.03);
	float quiver = 0.9 + 0.1 * sin(TIME * 31.0) * heat;
	vec3 e = c * painted * (1.0 - 0.45 * live);
	e += c * edge * edge * edge * mix(0.35, 0.6, metal) * seen;
	// What glows keeps its painted colour at rest, then goes to the colour of its magic, then white.
	e += live * mix(c, magic, 0.35 + 0.4 * heat) * (0.62 + 0.22 * beat + 1.5 * heat) * quiver;
	e += live * vec3(0.9) * smoothstep(0.55, 1.0, heat) * smoothstep(0.5, 1.0, lit);
	// and lights the stone and gold beneath it
	e += seen * magic * heat * (1.0 - lit) * (0.04 + 0.07 * max(n.y, 0.0) + 0.16 * edge * edge) * smoothstep(110.0, 330.0, where.y);
	e = mix(e, vec3(1.0, 0.9, 0.82), 0.16 * hit);
	ALBEDO = c * (1.0 - painted) * (1.0 - 0.25 * metal) * (1.0 - live);
	ROUGHNESS = max(f.g, 0.2);
	SPECULAR = mix(0.75 * (1.0 - f.g), 1.0, metal) * (0.3 + 0.7 * seen);
	METALLIC = 0.35 * metal;
	EMISSION = e;
}
