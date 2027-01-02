#define VIEW vec3(.2, .24, -.20)
#define HUE vec3(.16, .38, 1.)
#define SHIFT vec2(0, -.02)
float flask(vec3 p) { float d = smin(length(p - vec3(0, -.24, 0)) - .60, cyl(p - vec3(0, .40, 0), .175, .36, .02), .16); return smax(d, -p.y - .76, .05); }
float glass(vec3 p) { return min(flask(p), max(tor(p - vec3(0, .74, 0), .185, .055), -1.)); }
Hit map(vec3 p) {
	Hit h = none(); float in_ = flask(p) + .050; vec3 u = p; u.xy = rot(-.20) * u.xy; float top = u.y - .08 - .020 * sin(u.x * 9.) * sin(u.z * 8.); add(h, max(in_, top) * .9, MAGIC, p); 
	for (int i = 0; i < 6; i++) { float f = float(i); vec3 c = vec3(.28 * sin(f * 2.4), .12 + .075 * f, .25 * cos(f * 1.7)) * vec3(1. - f * .13, 1., 1. - f * .13); add(h, length(p - c) - .045 - .018 * sin(f * 3.), MAGIC, p); }
	add(h, cone(p - vec3(0, .86, 0), .13, .135, .175, .03), BREAD, p); add(h, tor(p - vec3(0, .30, 0), .195, .030), GOLD, p); add(h, tor(p - vec3(0, .22, 0), .205, .030), GOLD, p);
	vec3 t = p - vec3(.14, .10, .55); t.xy = rot(-.35) * t.xy; add(h, max(ext(star2(t.xy, .15, .07, 4.), t.z, .018, .006), 0. * t.x - 1.), GOLD, t); add(h, cap(p, vec3(.05, .27, .19), vec3(.13, .20, .50), .012, .012), GOLD, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == MAGIC) { float v = fbm(vec3(rot(p.y * 3.) * p.xz * 3.4, p.y * 2.6) + 3.); a.c = vec3(.01, .05, .30); a.glow = mix(vec3(.010, .055, .46), vec3(.20, .62, 1.3), sst(.44, .74, v)) * mix(.55, 1.15, sst(-.8, .1, p.y)); a.rough = .1; if (n.y > .75) { a.glow = vec3(.16, .46, 1.1); } }
	if (m == BREAD) { a.c = vec3(.40, .22, .10) * (.7 + .6 * noise(q * 30.)); a.rough = .9; }
}
