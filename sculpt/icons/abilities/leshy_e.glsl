// Roots that come up like a hand and close.
#define VIEW vec3(.10, .22, .0)
#define SHIFT vec2(.0, -.06)
#define ZOOM .82
Hit map(vec3 p) {
	Hit h = none(); float d = 1e3, t;
	for (int i = 0; i < 5; i++) { float f = float(i) - 2., x = .34 * f, z = .30 - .09 * f * f; float s = bez(p, vec3(x * .75, -.95, z * .3), vec3(x * 2.1, .10, z + .1), vec3(x * 1.05 + .10 * f * 0., .74 - .09 * f * f, z + .18), .170, .075, t); float u; s = smin(s, bez(p, vec3(x * 1.05, .74 - .09 * f * f, z + .18), vec3(x * .8, .98 - .11 * f * f, z + .28), vec3(x * .28, .66 - .03 * f * f, z + .50), .078, .008, u), .05); s += .022 * sin(atan(p.x - x * 1.5, p.z) * 5. + p.y * 9. + f * 3.) * sst(.9, .4, p.y); d = smin(d, s, .05); }
	for (int i = 0; i < 4; i++) { float f = float(i) * 1.7; float s = bez(p, vec3(.3 * sin(f), -.85, .15), vec3(.9 * sin(f * 1.3 + .5), -.75 + .3 * cos(f), .5), vec3(1.15 * sin(f * 2.1 + 1.), -.55 + .25 * sin(f * 3.), .35), .09, .010, t); d = smin(d, s, .05); }
	add(h, d * .62, WOOD, p); add(h, ell(p - vec3(0, -1.0, 0), vec3(.98, .26, .7)) - .18 * (fbm(p * 4.) - .4), HIDE, p * 2.); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == HIDE) { a.rough = .95; } if (m == WOOD) { float v = fbm(p * vec3(7., 1.6, 7.)); a.c = mix(vec3(.10, .065, .045), vec3(.46, .34, .22), v); a.glow = HUE * 1.1 * sst(.60, .76, fbm(p * vec3(6., 2., 6.) + 3.)) * sst(.9, -.6, p.y); a.bump = .008; } }
void behind(vec2 u, inout vec3 c) { float r = length((u + vec2(0, .05)) * vec2(1., .9)); c += HUE * .5 * exp(-r * r * 3.); }
