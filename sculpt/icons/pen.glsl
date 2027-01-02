#define VIEW vec3(.30, .10, -.78)
float chip(vec3 p, vec3 c, float a, float b, float s) { p -= c; p.xy = rot(a) * p.xy; p.xz = rot(b) * p.xz; return ext(tri2(p.xy, vec2(-1, -.6) * s, vec2(.9, -.45) * s, vec2(.1, .9) * s), p.z, .024, .008); }
Hit map(vec3 p) {
	Hit h = none(); p.y += .03; vec3 q = p; q.xz = rot(.60) * q.xz;
	float w = .185 * sst(1.20, .20, p.y) * mix(.50, 1., sst(-.20, .20, p.y)) + .004; add(h, max(max(abs(q.x), abs(q.z)) - w, max(p.y - 1.16, -p.y - .18)) * .66, STEEL, p);   // a long square spike, made to go through plate
	add(h, cone(p - vec3(0, -.32, 0), .22, .145, .100, .015), STEEL, p); add(h, tor(p - vec3(0, -.11, 0), .105, .040), GOLD, p); add(h, tor(p - vec3(0, -.53, 0), .145, .040), GOLD, p);
	add(h, cyl(p - vec3(0, -.96, 0), .095, .46, .01), WOOD, p); float s = sin((p.y + atan(p.x, p.z) * .0125) * 78.); add(h, (cyl(p - vec3(0, -.74, 0), .110 + .010 * s, .15, .02)) * .7, CLOTH, p);
	// pieces of the armor it has just gone through
	add(h, chip(p, vec3(.47, .44, .0), .5, .5, .20), IRON, p); add(h, chip(p, vec3(-.46, .34, .1), -.7, -.6, .17), IRON, p); add(h, chip(p, vec3(.62, .02, .1), 1.9, .4, .15), IRON, p); add(h, chip(p, vec3(-.60, -.06, .0), 2.8, .5, .14), IRON, p); add(h, chip(p, vec3(.34, .86, .0), 2.2, -.5, .11), IRON, p); add(h, chip(p, vec3(-.33, .82, .0), .3, .7, .09), IRON, p); add(h, chip(p, vec3(-.42, -.52, .0), .9, .7, .09), IRON, p);
	return h;
}
