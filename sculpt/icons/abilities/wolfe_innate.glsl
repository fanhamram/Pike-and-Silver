//use abilities/wolfe.glsl
// He has the scent, and it is fresh.
#define VIEW vec3(-.42, .24, .10)
#define SHIFT vec2(.16, .04)
#define ZOOM .98
Hit map(vec3 p) { Hit h = none(); wolf(h, p, .0); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { beast(m, q, p, a); }
void before(vec2 u, inout vec3 c) {   // blood, a long way off
	for (int i = 0; i < 2; i++) { float f = float(i), z = 1. - .30 * f; vec2 k = (u - vec2(-.80 + .16 * f * f * .6, -.58 + .0 * f) - vec2(.28, -.13) * f) / z; k = rot(-.1) * k; float y = clamp((k.y + .22) / .60, 0., 1.), w = .215 * sqrt(max(1. - pow(1. - min(y * 2.4, 1.), 2.), 0.)) * (1. - pow(y, 1.5)); float d = max(abs(k.x) - w, max(-k.y - .22, k.y - .36));
		c = mix(c, vec3(.02, .0, .0), sst(.032, .012, d)); c = mix(c, mix(vec3(.16, .0, .005), vec3(.62, .015, .02), sst(.26, .0, length(k - vec2(-.05, -.03)))), sst(.008, -.008, d)); c += vec3(.8) * sst(.040, .015, length((k - vec2(-.080, .01)) * vec2(1.5, .8))); }
}
