#define VIEW vec3(.72, .38, .0)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.08, 0); float r = length(q.yz), a = atan(q.z, q.y); float sp = fract(r / .105 - a / (2. * PI)); float end = .80 - .05 * sst(.28, .0, abs(sp - .5) * -1. + .5) ;   // rolled up tight: the ends show the turns
	add(h, max(r - .485 - .020 * noise(q * vec3(4., 6., 6.)), abs(q.x) - end) * .75, CLOTH, q); vec3 f = q - vec3(0, -.40, .30); add(h, box(f, vec3(.79, .035, .24), .03), CLOTH, q);
	for (int i = 0; i < 2; i++) { vec3 s = q - vec3(i == 0 ? -.42 : .42, 0, 0); add(h, max(abs(r - .505) - .032, abs(s.x) - .085), LEATHER, s.zxy); float an = .55; vec3 b = s; b.yz = rot(-an) * b.yz; b -= vec3(0, .0, .55); add(h, max(box(b, vec3(.135, .115, .030), .03), -box(b, vec3(.082, .062, .2), .02)), GOLD, b); add(h, cap(b, vec3(0, .0, .03), vec3(-.10, 0, .02), .018, .018), GOLD, b); }
	float t; add(h, bez(q, vec3(-.42, .50, 0), vec3(0, 1.08, 0), vec3(.42, .50, 0), .050, .050, t), LEATHER, q);   // to carry it by
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == CLOTH) { float r = length(q.yz), t = atan(q.z, q.y), end = sst(.5, .8, abs(n.x)); float s = sst(.09, .05, abs(abs(q.x) - .64)) + sst(.025, .012, abs(abs(q.x) - .52)); vec3 wool = vec3(.10, .24, .10) * (.75 + .6 * noise(q * vec3(30., 30., 30.))); a.c = mix(wool, vec3(.72, .58, .30), clamp(s, 0., 1.) * (1. - end)); float sp = abs(fract(r / .105 - t / (2. * PI)) - .5) * 2.; a.c = mix(a.c, mix(vec3(.55, .46, .28), vec3(.05, .09, .04), sst(.45, .85, sp)), end * step(r, .50)); }
}
