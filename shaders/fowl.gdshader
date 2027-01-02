shader_type spatial;
render_mode cull_disabled;
// The birds of scripts/critters.gd. Each vertex says what it belongs to, and moves by itself: wings beat and fold, legs are drawn in, the head pecks.
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;

void vertex() {
	float fly = INSTANCE_CUSTOM.x;       // 0 on the ground, 1 in the air
	float beat = INSTANCE_CUSTOM.y;      // where it is in the beat of its wings, in radians
	float peck = INSTANCE_CUSTOM.z;      // how far the head is down
	float part = UV2.y;                  // 0 body, 1 wing, 2 leg, 3 head and neck
	if (part > 0.5 && part < 1.5) {
		float out_ = UV2.x;              // 0 at the shoulder, 1 at the tip
		float side = sign(VERTEX.x);
		float span = abs(VERTEX.x);
		float a = (0.80 * sin(beat) + 0.08) * fly;
		float b = 0.55 * sin(beat - 1.1) * fly * out_;   // the tip follows a little later
		vec3 open = vec3(side * span * cos(a), VERTEX.y + span * sin(a + b), VERTEX.z);
		vec3 shut = vec3(side * (2.6 + 1.6 * out_) * INSTANCE_CUSTOM.w, VERTEX.y - 2.5 * out_, VERTEX.z * 0.55 - span * 0.42);
		VERTEX = mix(shut, open, smoothstep(0.0, 0.5, fly));
		NORMAL = normalize(vec3(-side * 0.5 * sin(a), 1.0, 0.0));   // the light shines through them
	} else if (part > 1.5 && part < 2.5) {
		VERTEX.yz = mix(VERTEX.yz, vec2(UV2.x, VERTEX.z - (UV2.x - VERTEX.y) * 0.9), fly);   // trailing behind
	} else if (part > 2.5) {
		float a = -peck * (1.0 - fly) * 1.5;
		vec2 hinge = vec2(UV2.x, COLOR.a * 64.0 - 16.0);   // height and place along the body of the neck's foot
		vec2 d = vec2(VERTEX.y, VERTEX.z) - hinge;
		VERTEX.yz = hinge + vec2(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a));
	}
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 s = texture(sight, where.xz / map_size);
	vec3 c = pow(COLOR.rgb, vec3(1.5)) * hour(s) * mix(vec3(0.34, 0.4, 0.46), vec3(1.0), s.r);
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	ALBEDO = c * 0.55;
	EMISSION = c * 0.38;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
