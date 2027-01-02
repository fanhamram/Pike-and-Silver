shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, fog_disabled;
// The water of a spring, seen through to the picture on its floor. The floor is only painted, but it is drawn as deep as it should be for whoever looks down at it,
// and the sheet lies a little above the ground, so it hides the feet of whoever wades.
uniform sampler2D bottom : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D marks : filter_linear_mipmap, repeat_enable;   // as for the river. r: web of light, g: foam, b: ripples
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float wide = 221.0;
uniform float deep = 46.0;
uniform float turn = 0.0;       // which way the picture stands
uniform float heal = 0.0;       // brighter while it is healing someone
uniform float wrath = 0.0;      // an enemy is near, or on the terrace: it burns them
uniform vec3 hot : source_color = vec3(1.0, 0.5, 0.1);
uniform float ring = 9.0;       // seconds since somebody last came out of it
uniform vec3 glow : source_color = vec3(0.5, 1.0, 0.8);
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;
varying flat vec3 middle;

void vertex() { where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; middle = NODE_POSITION_WORLD; }

void fragment() {
	vec2 p = where.xz - middle.xz;
	float r = length(p);
	vec4 s = textureLod(sight, middle.xz / map_size, 0.0);
	vec3 look = normalize(where - CAMERA_POSITION_WORLD);
	float rip = textureLod(noise, where.xz / 620.0 + vec2(TIME * 0.031, TIME * 0.019), 2.0).r - 0.5;
	float rip2 = textureLod(noise, where.zx / 540.0 - vec2(TIME * 0.023, TIME * 0.034), 2.0).r - 0.5;
	// Rings spread from the middle, where the water wells up, and a bigger one when somebody steps out of it.
	float beat = r * 0.085 - TIME * 2.1;
	float well = sin(beat) * smoothstep(wide, 20.0, r) * 0.5;
	float front = r - ring * 210.0;
	float wave = exp(-front * front / 900.0) * smoothstep(1.3, 0.2, ring);
	vec2 o = p / max(r, 1.0);
	vec2 bend = vec2(rip, rip2) * 14.0 + o * (well * 1.1 + 15.0 * wave * sin(front * 0.12));

	vec2 through = look.xz / max(-look.y, 0.2);
	vec2 b = p + bend + through * deep * 0.78;   // water bends the line of sight down
	float over = length(b) - (wide - 7.0);
	vec2 g = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * b;
	vec3 c = texture(bottom, g / (2.0 * (wide - 7.0)) + 0.5).rgb;
	// past the edge of the floor we look at the wall of the basin instead
	float down = clamp(over / (deep * 0.78 * max(length(through), 0.01)), 0.0, 1.0);
	vec3 wall = mix(vec3(0.10, 0.34, 0.38), vec3(0.50, 0.74, 0.70), down);
	float side = step(0.0, over);
	c = mix(pow(c, vec3(1.15)), wall, side);
	c *= mix(1.0, 0.62, smoothstep(-34.0, 0.0, over) * (1.0 - side));   // shade at the foot of the wall
	c = mix(c, vec3(0.10, 0.52, 0.56), 0.24);

	float web = min(texture(marks, (b + bend) / 230.0 + vec2(TIME * 0.030, TIME * 0.012)).r, texture(marks, (b.yx - bend) / 200.0 - vec2(TIME * 0.018, TIME * 0.026)).r);
	c += vec3(0.50, 0.82, 0.66) * smoothstep(0.20, 0.85, web) * 0.42;
	c += glow * (0.10 + 0.05 * sin(TIME * 1.4) + 0.28 * heal) * smoothstep(wide, 0.0, r);
	float boil = smoothstep(0.35, 0.9, web + 0.35 * sin(beat * 2.0)) * smoothstep(wide * 1.05, 0.0, r);
	c = mix(c, hot * (0.75 + 0.6 * boil), clamp(wrath * (0.25 + 0.75 * boil) * smoothstep(wide, wide * 0.2, r), 0.0, 1.0));
	float crest = smoothstep(0.80, 1.0, sin(beat)) * smoothstep(wide * 0.95, 30.0, r) * 0.10 + 0.5 * wave;
	float shine = texture(marks, vec2(where.x, where.z * 2.2) / 420.0 + vec2(TIME * 0.018, TIME * 0.007)).b;
	float glint = smoothstep(0.90, 0.985, shine + 0.10 * well);
	c = mix(c, vec3(0.92, 1.0, 0.97), clamp(crest + 0.55 * glint, 0.0, 1.0));
	float lace = texture(marks, where.xz / 150.0 + vec2(TIME * 0.01, 0.0)).g;
	float lap = 2.2 * sin(TIME * 1.1 + atan(p.y, p.x) * 5.0);
	float foam = smoothstep(8.0, 1.0, abs(r - wide + 4.0 + lap)) * smoothstep(0.1, 0.6, lace + 0.2);
	c = mix(c, vec3(0.90, 0.99, 0.95), foam * 0.6);

	float lit = 0.34 * lamps;   // it shines a little by itself at night
	c *= hour(s) * (1.0 - lit) + lit * vec3(0.75, 1.15, 1.05);
	c *= mix(vec3(0.36, 0.42, 0.50), vec3(1.0), s.r);
	ALBEDO = c * 0.94;
	ALPHA = smoothstep(wide + 1.0, wide - 1.5, r) * 0.97;
}
