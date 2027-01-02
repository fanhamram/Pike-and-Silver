// A bundle of sticks, tied, lit and thrown.
#define VIEW vec3(.30, .20, .78)
#define SHIFT vec2(-.16, -.20)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; for (int i = 0; i < 9; i++) { float f = float(i), a = f * 2.4, r = .10 * sqrt(f); vec2 o = vec2(sin(a), cos(a)) * r * 1.05; float fl = 1. + .55 * q.y * q.y; vec3 k = vec3(q.x - o.x * fl, q.y, q.z - o.y * fl); float l = .62 + .12 * sin(f * 5.); add(h, max(length(k.xz) - .080 - .010 * sin(f * 3. + q.y * 8.), abs(q.y + .05 * sin(f * 2.)) - l) * .8, WOOD, k + f); }
	for (int i = 0; i < 2; i++) { float y = -.16 + .30 * float(i); vec3 b = q - vec3(0, y, 0); for (int j = 0; j < 2; j++) { vec3 c = b - vec3(0, .055 * float(j) - .03, 0); add(h, tor(c, .315 + .09 * y * y, .038), ROPE, c); } } float t; add(h, bez(q, vec3(.05, -.10, .33), vec3(.35, -.15, .55), vec3(.22, -.45, .42), .030, .022, t), ROPE, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { float k = sst(.10, .72, p.y + .30 * (fbm(p * 5.) - .5)); if (m == WOOD) { a.c = mix(a.c * 1.2, vec3(.03, .02, .02), k); a.glow = vec3(1.6, .40, .03) * sst(.45, .70, fbm(p * 7.)) * k + vec3(.5, .07, .0) * k; } a.glow += vec3(.16, .04, .0) * sst(-.5, .5, p.y); }
void behind(vec2 u, inout vec3 c) { vec2 k = rot(-.30) * (u - vec2(-.10, .02)); vec2 f = fire(k, .72, 1.75, 2.), g = fire(k * 1.15 - vec2(.08, .0), .6, 1.3, 6.); c *= .8; c = mix(c, flame(f.x * .75), f.y); c = mix(c, flame(.2 + .8 * g.x), g.y * .8); }
void before(vec2 u, inout vec3 c) { vec2 k = rot(-.30) * (u - vec2(-.30, .16)); vec2 f = fire(k, .42, .95, 11.); c = mix(c, flame(f.x), f.y * .9); k = rot(-.30) * (u - vec2(.06, .24)); f = fire(k, .30, .75, 13.); c = mix(c, flame(f.x), f.y * .85); for (int i = 0; i < 9; i++) { float g = float(i); vec2 o = vec2(-.7 + 1.5 * hash(vec3(g, 1., 1.)), .2 + .9 * hash(vec3(g, 2., 1.))); c += vec3(1.6, .6, .1) * sst(.022, .005, length(u - o)); } }
