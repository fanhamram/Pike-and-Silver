#define VIEW vec3(-.28, .10, -.36)
#define ZOOM .90
#define SHIFT vec2(.0, .07)
float finger(vec3 p, vec3 a, vec3 b, vec3 c, float r) { return smin(cap(p, a, b, r, r * .95), cap(p, b, c, r * .95, r * .80), .02); }
float hand(vec3 p) {
	float d = box(p - vec3(0, .0, 0), vec3(.325, .33, .145), .13);
	d = smin(d, finger(p, vec3(-.235, .25, .02), vec3(-.30, .55, .06), vec3(-.32, .73, .17), .092), .035);
	d = smin(d, finger(p, vec3(-.075, .30, .02), vec3(-.095, .67, .06), vec3(-.10, .88, .18), .098), .035);
	d = smin(d, finger(p, vec3(.095, .29, .02), vec3(.125, .62, .06), vec3(.14, .81, .18), .095), .035);
	d = smin(d, finger(p, vec3(.245, .22, .02), vec3(.325, .45, .06), vec3(.36, .60, .16), .083), .035);
	return smin(d, finger(p, vec3(-.22, -.14, .06), vec3(-.48, .08, .14), vec3(-.55, .31, .21), .108), .08);
}
Hit map(vec3 p) {
	Hit h = none(); p.y += .04; add(h, hand(p), LEATHER, p); vec3 q = p - vec3(0, -.68, 0); q.z *= 1.25;
	float cuff = cone(q, .32, .50, .275, .03); cuff = max(cuff, -cone(q - vec3(0, -.04, 0), .32, .45, .225, .02)) * .8; add(h, cuff, CLOTH, p);
	add(h, tor(q - vec3(0, -.32, 0), .485, .042) * .8, GOLD, p); add(h, tor(q - vec3(0, .31, 0), .280, .048) * .8, GOLD, p);
	for (int i = 0; i < 4; i++) { float x = -.235 + .157 * float(i); vec3 k = p - vec3(x * 1.05, .27 - abs(x + .06) * .22, .135); add(h, ell(k, vec3(.040, .040, .050)), GOLD, k); }   // studs
	vec3 w = p - vec3(.10, -.66, .40); for (int i = 0; i < 4; i++) { vec3 f = w - vec3(0, -.085 * float(i) + .10, .02 * float(3 - i)); f.xy = rot(.95 - .24 * float(i)) * f.xy; float l = .40 - .065 * float(i); f.y += .30 * f.x * (f.x - .3); add(h, ell(f - vec3(l, 0, 0), vec3(l, .078, .032)), GOLD, f.yxz * 2.); }   // a wing, for speed
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == LEATHER) { float s = 1e3; s = min(s, abs(p.x + .155 - .03 * p.y)); s = min(s, abs(p.x - .01)); s = min(s, abs(p.x - .17 - .05 * p.y)); a.c *= 1. - .55 * sst(.016, .004, s) * step(0., n.z) * sst(.20, .12, p.y) * sst(-.3, -.1, p.y); }
}
