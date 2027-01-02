// Heroes. A painted light with a cool shadow side, metal that mirrors sky and ground, a rim of light along the upper outline,
// and the signs of what is happening to them: power gathering, a hit, a stun, coming and going.
#include "res://shaders/hero.gdshaderinc"
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap;
uniform sampler2D feel_tex : hint_default_white, filter_linear_mipmap; // red: 1 where nothing glows, green: how rough, blue: how metallic
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D sight : hint_default_white, filter_linear;
uniform float map_size = 10400.0;
uniform float painted = 0.6; // how much of the light is already in the texture
uniform vec3 rim : source_color = vec3(1.0, 0.92, 0.74); // which side the hero is on
uniform vec3 magic : source_color = vec3(0.86, 0.9, 1.0); // the colour of the hero's own power
uniform vec3 force : source_color = vec3(0.86, 0.9, 1.0); // the colour of their abilities: the same, or red for an enemy
uniform float power = 0.0;  // 0 at rest, 1 when an ability goes off
uniform float charge = 0.0; // how far a wind-up has come: light climbs the body
uniform vec3 aura : source_color = vec3(1.0, 0.8, 0.25); // a blessing from someone else
uniform float blessed = 0.0;
uniform float hit = 0.0;
uniform float dazed = 0.0;
#ifdef VEILED
uniform sampler2D behind : hint_screen_texture, source_color, repeat_disable, filter_linear;
uniform float paint = 0.3; // how much of the hero's own colours still show
uniform float bend = 1.0;  // how strongly the view behind is warped
uniform float smoke = 0.5; // how dark the mist on the body is
uniform vec4 glint : source_color = vec4(0.87, 0.95, 0.92, 0.8); // the light along the outline, and its strength
#endif
#include "res://shaders/hours.gdshaderinc"
varying vec3 where;
varying vec3 from;
varying flat float seen;
varying flat vec3 day;

void vertex() {
	where = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	from = where - vec3(NODE_POSITION_WORLD.x, 0.0, NODE_POSITION_WORLD.z);
	vec4 s = textureLod(sight, NODE_POSITION_WORLD.xz / map_size, 0.0);
	seen = s.r;
	day = mix(vec3(1.0), hour(s), 0.62);   // heroes stand out in the dark
}

// What polished metal mirrors: warm earth, a bright horizon, blue sky, and the sun.
vec3 around(vec3 r, float rough) {
	float soft = 0.06 + rough * 0.5;
	vec3 c = mix(vec3(0.20, 0.13, 0.09), vec3(0.42, 0.62, 0.95), smoothstep(-soft, soft, r.y - 0.02));
	c += vec3(0.95, 0.88, 0.76) * exp(-pow((r.y - 0.16) / (0.10 + soft), 2.0)) * (1.0 - rough * 0.6);
	return c + vec3(1.6, 1.35, 0.95) * smoothstep(0.80 - rough * 0.3, 1.0, dot(r, normalize(vec3(-0.44, 0.81, 0.39))));
}

void fragment() {
	float left = left_of(from);
	if (left < 0.0) {
		discard;
	}
	vec3 c = texture(albedo_tex, UV).rgb * tint.rgb;
	vec3 f = texture(feel_tex, UV).rgb;
	float lit = smoothstep(0.12, 0.75, 1.0 - f.r);
	float metal = smoothstep(0.35, 0.8, f.b);
	float high = clamp(from.y / 175.0, 0.0, 1.0);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);

	// Richer colour, and darker toward the feet, so the eye goes to the head and shoulders.
	c = max(mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 1.10), 0.0);
	c *= mix(vec3(0.66, 0.64, 0.74), vec3(1.0), smoothstep(0.0, 0.62, high));
	c = mix(c, vec3(dot(c, vec3(0.3, 0.59, 0.11))) * vec3(0.78, 0.80, 0.98), 0.55 * dazed);
	c *= day;
	vec3 e = c * painted * 0.86;
	// Earth lights the undersides, sky the tops.
	e += c * mix(vec3(0.12, 0.07, 0.03), vec3(0.0, 0.03, 0.08), n.y * 0.5 + 0.5);
	// Metal keeps its colour and mirrors what is around it. A gleam crosses it now and then.
	vec3 r = reflect(-v, n);
	float sweep = fract((from.y * 0.7 + from.x + from.z) / 900.0 - TIME * 0.22);
	e += metal * (c * 0.62 + 0.03) * around(r, f.g) * mix(0.75, 0.25, f.g) * (1.0 + 2.2 * exp(-pow((sweep - 0.5) / 0.022, 2.0)));
	// Cloth and hair catch a soft sheen at grazing angles.
	e += (1.0 - metal) * c * pow(edge, 2.5) * 0.22;
	// The rim: along the outline, from above, stronger on the upper body.
	float line = smoothstep(0.50, 0.92, edge) * mix(0.15, 1.0, smoothstep(-0.25, 0.65, n.y)) * mix(0.35, 1.0, high);
	e += rim * line * 0.34;

	// Power: the marks on the hero light up, a rim of the same colour runs along the body, and a wind-up climbs from feet to head.
	float beat = 0.5 + 0.5 * sin(TIME * 2.1);
	e *= 1.0 - 0.35 * max(power, 0.6 * charge) - 0.2 * blessed; // room for the glow to show
	e += lit * (magic * (0.16 + 0.12 * beat) + force * (2.0 * power + 1.3 * charge));
	float front = charge * 1.25 - high;
	float climb = step(0.001, charge) * (smoothstep(0.0, 0.05, front) * exp(-front * 5.0) + 0.16 * smoothstep(0.0, 0.05, front));
	float flow = power + blessed > 0.0 ? 0.6 + 0.4 * sin(from.y * 0.16 - TIME * 13.0 + cloud3(from * 0.05) * 5.0) : 0.0;
	e += force * (climb * (0.35 + 0.9 * edge) + power * (pow(edge, 1.6) * 1.1 * flow + 0.10));
	e += aura * blessed * (pow(edge, 1.7) * 0.95 * flow + 0.07);
	// A blow flashes white, then red.
	e = mix(e, vec3(1.0, 0.88, 0.78), 0.55 * hit * hit) + vec3(0.9, 0.14, 0.05) * hit * pow(edge, 1.4);
	// The burning edge of a hero who is coming or going.
	float burn = smoothstep(0.045, 0.012, left) * step(0.001, gone);
	e = mix(e, mix(magic, vec3(1.0), 0.55 * smoothstep(0.016, 0.0, left)), burn);

	float dim = mix(0.4, 1.0, seen);
	ALBEDO = c * (1.0 - burn) * (1.0 - painted) * (1.0 - 0.35 * metal);
	EMISSION = e * dim;
	ROUGHNESS = clamp(f.g, 0.2, 1.0);
	METALLIC = metal;
	SPECULAR = mix(0.35 * (1.0 - f.g), 1.0, metal);
#ifdef VEILED
	// Gone unseen: what is behind shows through, bent as if by warped glass, with dark mist drifting up the body and light caught on its outline.
	float ripple = cloud3(vec3(from.x, from.y - TIME * 45.0, from.z) * 0.045) - 0.5;
	vec2 to = SCREEN_UV + (vec2(-NORMAL.x, NORMAL.y) * (0.25 + edge) * 0.030 + ripple * 0.016) * bend * vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0);
	vec2 px = 2.2 * bend * veil * VIEWPORT_SIZE.y / 900.0 / VIEWPORT_SIZE;
	vec3 through = 0.25 * (texture(behind, to + px).rgb + texture(behind, to - px).rgb + texture(behind, to + px * vec2(1.0, -1.0)).rgb + texture(behind, to - px * vec2(1.0, -1.0)).rgb);
	float mist = smoothstep(0.30, 0.72, cloud3(vec3(from.x, from.y - TIME * 60.0, from.z) * 0.030));
	vec3 g = mix(through, through * 0.14 + vec3(0.016, 0.016, 0.040), smoke * (0.58 + 0.42 * mist));
	g = mix(g, e * dim, paint);
	g += glint.rgb * glint.a * pow(edge, 2.0) * (0.65 + 0.35 * sin(from.y * 0.09 - TIME * 5.0 + ripple * 9.0));
	g += magic * lit * paint * 1.6;
	EMISSION = mix(EMISSION, g, veil);
	ALBEDO *= 1.0 - veil;
	METALLIC *= 1.0 - veil;
	SPECULAR *= 1.0 - veil;
	ROUGHNESS = mix(ROUGHNESS, 1.0, veil);
#endif
}

// The sun in two soft steps, as a painter would lay it on, and a crisp highlight on whatever is smooth.
void light() {
	float d = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	float s = 0.58 * smoothstep(0.42, 0.62, d) + 0.34 * smoothstep(0.62, 1.0, d);
	DIFFUSE_LIGHT += s * mix(0.25, 1.0, ATTENUATION) * LIGHT_COLOR / PI;
	float tight = mix(90.0, 6.0, ROUGHNESS);
	float h = pow(max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0), tight);
	SPECULAR_LIGHT += smoothstep(0.25, 0.75, h) * (0.55 * pow(1.0 - ROUGHNESS, 2.0) + 0.30 * METALLIC) * ATTENUATION * LIGHT_COLOR / PI;
}
