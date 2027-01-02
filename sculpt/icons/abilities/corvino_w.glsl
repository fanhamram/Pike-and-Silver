// A clay pot of burning pitch.
#define VIEW vec3(.25, .22, .10)
#define SHIFT vec2(-.02, -.30)
#define ZOOM .96
float pot(vec3 q) { float d = ell(q - vec3(0, -.12, 0), vec3(.60, .54, .60)); d = smin(d, cone(q - vec3(0, .40, 0), .12, .30, .34, .03), .12); return smax(d, -q.y - .58, .04); }
Hit map(vec3 p) {
	Hit h = none(); float d = pot(p); float hole = cone(p - vec3(0, .52, 0), .24, .22, .28, .02); d = max(d, -hole); float a = atan(p.x - .1, p.y + .2), crack = abs(p.x - .22 - .10 * sin(p.y * 9.) - .05 * sin(p.y * 23.)); d = max(d, -max(crack - .018 * sst(-.5, .1, p.y), max(.30 - p.z, p.y - .22))); add(h, d * .8, BREAD, p); add(h, tor(p - vec3(0, .52, 0), .315, .055), BREAD, p); add(h, pot(p) + .05, MAGIC, p);
	vec3 m = vec3(abs(p.x), p.yz); float t; add(h, bez(m, vec3(.30, .44, 0), vec3(.84, .50, 0), vec3(.56, .02, 0), .060, .070, t), BREAD, m); vec3 b = p - vec3(0, .30, 0); add(h, max(pot(p) - .03, abs(p.y - .22) - .050) * .8, ROPE, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BREAD) { a.c = mix(vec3(.34, .13, .06), vec3(.56, .25, .12), fbm(p * 3.)) * (1. - .55 * sst(.45, .8, p.y + .4 * fbm(p * 5.) - .2)); a.rough = .6; a.bump = .004; } if (m == MAGIC) { a.c = vec3(.1, .03, .01); a.glow = vec3(1.8, .55, .06); } }
void smoke(vec2 u, inout vec3 c, float seed, float k0) {
	float y = (u.y - .12) / 1.05, w = .20 + .80 * pow(clamp(y, 0., 1.), .55); vec2 k = u; k.x += .12 * sin(u.y * 4. + seed); float best = 0., lit = 0.;
	for (int i = 0; i < 16; i++) { float f = float(i), t = (f + .5) / 16.; vec2 o = vec2((hash(vec3(f, seed, 1.)) - .5) * 1.7 * (.10 + t), .10 + 1.05 * t); float R = .20 + .24 * t; vec2 e = k - o; float r = length(e) / R + .34 * (fbm(vec3(k * 4., seed + f)) - .5); float s = sst(1., .78, r); float sh = clamp(.52 + .70 * (-e.x * .5 + e.y * .85) / R + .7 * (fbm(vec3(k * 6., seed)) - .5), 0., 1.); lit = mix(lit, sh, s); best = max(best, s); }
	c = mix(c, mix(vec3(.045, .032, .065), HUE * .42 + .24, lit) + vec3(.9, .28, .05) * .55 * exp(-pow(max(u.y - .15, 0.) * 3.2, 2.)) * exp(-k.x * k.x * 7.), best * k0);
}
void behind(vec2 u, inout vec3 c) { smoke(u, c, 2., 1.); }
void before(vec2 u, inout vec3 c) { vec2 f = fire(u - vec2(-.01, .16), .22, .48, 3.); c = mix(c, flame(f.x), f.y * .95); }
