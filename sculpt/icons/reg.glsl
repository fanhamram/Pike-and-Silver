//use leaf.glsl
#define VIEW vec3(.25, .52, .06)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.22, 0); float pot = smin(ell(q, vec3(.72, .50, .72)), cyl(q - vec3(0, .36, 0), .52, .12, .04), .12); pot = smax(pot, -q.y - .40, .04); pot = max(pot, -cyl(q - vec3(0, .46, 0), .44, .30, .04));
	add(h, pot * .85, LINEN, q); add(h, tor(q - vec3(0, .49, 0), .495, .062), BONE, q);
	float r = length(q.xz), a = atan(q.x, q.z); vec3 s = q - vec3(0, .40, 0); float sw = s.y - .30 * sst(.46, .0, r) - .035 * sin(a * 2. + r * 15.); add(h, max(max(sw * .55, r - .455), -s.y - .15), HERB, q * 1.4);     // the salve, swirled up to a point
	vec3 l = p - vec3(-.44, -.50, .62); l.xz = rot(-.5) * l.xz; add(h, leaf(l, .50, .20), HERB, l); l = p - vec3(.50, -.52, .58); l.xz = rot(.7) * l.xz; add(h, leaf(l, .42, .18), HERB, l); l = p - vec3(.30, .48, -.28); l.xy = rot(-.95) * l.xy; l.zy = rot(.35) * l.zy; add(h, leaf(l.yxz * vec3(1, 1, 1), .46, .18), HERB, l);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == LINEN) { a.rough = .16; a.c = vec3(.80, .78, .70) * (1. + .2 * (fbm(q * 4.) - .5)); float t = atan(q.x, q.z); float d = min(abs(q.y - .17) - .018, abs(q.y + .24) - .018); vec2 u = vec2(fract(t / (2. * PI) * 8.) - .5, (q.y + .03) * 2.2); d = min(d, star2(u, .34, .13, 4.)); a.c = mix(a.c, vec3(.03, .17, .07), sst(.012, .0, d)); }   // green on white glaze
	if (m == BONE) { a.c = vec3(.03, .17, .07); a.rough = .16; }
	if (m == HERB && length(p.xz) < .47 && p.y > .0 && p.z > -.47) { a.c = mix(vec3(.10, .42, .07), vec3(.50, .82, .18), sst(.10, .34, q.y / 1.4 - .36)); a.rough = .22; a.glow = vec3(.03, .12, .01); }
}
