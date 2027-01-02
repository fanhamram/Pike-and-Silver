// A bear trap, set.
#define VIEW vec3(.34, .58, .04)
#define ZOOM .88
#define SHIFT vec2(.0, -.10)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; q.y += .28; vec3 j = vec3(q.x, q.y, abs(q.z) - .07); j.yz = rot(-.72) * j.yz;    // one of the two jaws, standing up
	float R = .80, bar = max(length(vec2(length(j.xy) - R, j.z) * vec2(.62, 1.)) - .058, -j.y); add(h, bar * .8, IRON, j);
	vec3 t = fanz(j, 20.); float y0 = step(-.02, j.y); add(h, mix(1., cap(t, vec3(0, R - .02, -.02), vec3(0, R - .17, -.27), .085, .006), y0) * .75, STEEL, t);
	vec3 s = vec3(abs(q.x) - .97, q.yz); add(h, box(s, vec3(.20, .035, .13), .03), IRON, s); add(h, box(s - vec3(-.02, .11 - .22 * s.x, 0), vec3(.20, .028, .12), .02), STEEL, s); add(h, length(vec3(abs(q.x) - .80, q.y, abs(q.z) - .09)) - .095, BRONZE, q);
	add(h, box(q - vec3(0, -.03, 0), vec3(.98, .030, .10), .02), IRON, q); add(h, box(q - vec3(0, -.03, 0), vec3(.09, .030, .60), .02), IRON, q); add(h, cyl(q - vec3(0, .035, 0), .27, .035, .02), BRONZE, q); add(h, tor(q - vec3(0, .07, 0), .17, .022), BRONZE, q);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.c = mix(a.c, vec3(.36, .12, .05), .65 * sst(.45, .68, fbm(p * 4.))); } if (m == STEEL) { a.c *= 1.15; } }
