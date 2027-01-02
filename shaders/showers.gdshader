shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, blend_mix;
// Rain: most of the quads are streaks that fall through the air in front of the ground, the rest are the small crowns where drops hit it.
// Like the petals in motes.gdshader they keep their own place in the world, whatever the view does.
uniform vec2 centre = vec2(5200.0);
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/hours.gdshaderinc"
varying flat vec2 look;     // how clearly it shows, and whether it is a crown

void vertex() {
	vec4 k = INSTANCE_CUSTOM;            // four numbers from 0 to 1 of its own
	const vec2 area = vec2(2900.0, 2100.0);
	const float high = 1000.0;
	const vec2 lean = vec2(0.20, 0.10);  // the way the wind drives it
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	bool crown = k.w > 0.72;
	vec3 w;
	if (crown) {
		float beat = TIME * 2.6 + k.z * 20.0;
		vec2 own = fract(sin((k.xy + floor(beat) * 0.137) * mat2(vec2(127.1, 311.7), vec2(269.5, 183.3))) * 43758.5453);
		vec2 at = mod(own * area - centre, area) - area * 0.5 + centre;
		float age = fract(beat);
		w = vec3(at.x, 3.0, at.y) + right * VERTEX.x * (3.0 + 7.0 * age) + up * (VERTEX.y + 1.0) * (2.0 + 5.0 * sin(age * 3.14));
		look = vec2((1.0 - age) * 0.55, 1.0);
	} else {
		float fall = fract(k.z + TIME * (1.75 + 0.5 * k.w));
		float h = high * (1.0 - fall);
		vec2 at = mod(k.xy * area - centre, area) - area * 0.5 + centre + lean * (high * fall - high * 0.5);
		vec3 down = normalize(vec3(lean.x, -1.0, lean.y));
		w = vec3(at.x, h, at.y) + right * VERTEX.x * 1.15 + down * VERTEX.y * (44.0 + 26.0 * k.w);
		look = vec2(0.20 + 0.16 * k.w, 0.0);
	}
	look.x *= rain * step(fract(k.x * 7.0 + k.y * 3.0), rain * 1.02);
	VERTEX = w;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float streak = smoothstep(1.0, 0.1, abs(p.x)) * smoothstep(1.0, 0.3, abs(p.y));
	float bowl = smoothstep(0.35, 0.1, abs(p.y - 1.0 + 1.7 * p.x * p.x));   // drops thrown up on both sides
	ALBEDO = vec3(0.80, 0.90, 1.0) * mix(daylight, vec3(1.0), 0.25);
	ALPHA = look.x * (look.y > 0.5 ? bowl : streak);
}
