// The stake, and everything they piled round it.
#define VIEW vec3(.20, .16, .0)
#define SHIFT vec2(.0, -.06)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); add(h, cap(p, vec3(0, -.9, 0), vec3(0, .78, 0), .125, .105), WOOD, p); add(h, cap(p, vec3(-.05, .80, 0), vec3(.02, .92, 0), .10, .03), WOOD, p); for (int i = 0; i < 3; i++) { vec3 b = p - vec3(0, .26 + .085 * float(i), 0); b.xy = rot(.12 - .08 * float(i)) * b.xy; add(h, tor(b, .125, .045), ROPE, b); }
	for (int j = 0; j < 2; j++) { float n = j == 0 ? 9. : 7., g = float(j); vec3 q = p; q.xz = rot(.4 * g) * q.xz; vec3 f = fan(q, n); add(h, cap(f, vec3(.05, -1.02 + .10 * g, .86 - .22 * g), vec3(-.03, .02 + .28 * g, .08), .105, .075) * .9, WOOD, f.zyx + g + floor(atan(q.x, q.z) * n / 6.28 + .5) * 3.); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == WOOD) { float k = sst(.30, .62, fbm(p * 4.5)) * sst(.9, -.4, p.y); a.c *= mix(.9, .10, k); a.glow = vec3(1.7, .45, .04) * k * sst(.5, .68, fbm(p * 8. + 2.)) + vec3(.35, .05, .0) * k; } a.glow += vec3(.08, .02, .0); }
void behind(vec2 u, inout vec3 c) { c *= .75; vec2 f = fire(u + vec2(.0, .92), 1.05, 2.15, 5.), g = fire(u + vec2(-.06, .92), .85, 1.75, 9.); c = mix(c, flame(f.x * .62), f.y); c = mix(c, flame(.2 + .8 * g.x), g.y * .9); }
void before(vec2 u, inout vec3 c) { vec2 f = fire(u + vec2(-.50, 1.02), .36, .85, 12.), g = fire(u + vec2(.52, 1.02), .36, .72, 15.); f = max(f, g); c = mix(c, flame(.1 + .9 * f.x), f.y * .88); g = fire(u + vec2(.02, 1.14), .7, .52, 18.); c = mix(c, flame(.2 + .8 * g.x), g.y * .85); for (int i = 0; i < 14; i++) { float k = float(i); vec2 o = vec2(1.9 * (hash(vec3(k, 1., 5.)) - .5), .0 + 1. * hash(vec3(k, 2., 5.))); c += vec3(1.7, .7, .15) * sst(.022, .005, length(u - o)); } }
