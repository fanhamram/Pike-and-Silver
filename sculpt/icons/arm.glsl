//use cuirass.glsl
#define VIEW vec3(.42, .10, -.06)
#define ZOOM .86
#define RIM .35
#define SHIFT vec2(0, -.04)
float spike(vec3 p, vec3 a, vec3 d, float l, float r) { return cap(p, a, a + normalize(d) * l, r, .004); }
Hit map(vec3 p) {
	Hit h = none(); plate(h, p, IRON, BRONZE); vec3 q = vec3(abs(p.x), p.yz);
	vec3 s = q - vec3(.68, .52, .0); float pa = max(abs(length(s / vec3(1., .86, 1.)) - .36) - .025, -s.y - .16 + .2 * s.x) * .8; add(h, pa, IRON, s); add(h, max(abs(length(s / vec3(1., .86, 1.)) - .37) - .035, abs(s.y + .14 - .2 * s.x) - .035) * .8, BRONZE, s);   // shoulder plates
	add(h, spike(s, vec3(.10, .26, .05), vec3(.35, 1., .1), .40, .085), STEEL, s); add(h, spike(s, vec3(.28, .12, .10), vec3(1., .55, .3), .36, .080), STEEL, s); add(h, spike(s, vec3(.10, .12, .28), vec3(.25, .5, 1.), .34, .080), STEEL, s);
	for (int i = 0; i < 3; i++) { float y = .40 - .34 * float(i); add(h, spike(p, vec3(0, y, .44 - .07 * float(i)), vec3(.0, .75, 1.), .38, .088), STEEL, p); add(h, spike(q, vec3(.32 - .03 * float(i), y - .10, .38 - .06 * float(i)), vec3(.55, .55, 1.), .35, .080), STEEL, p); }
	return h;
}
