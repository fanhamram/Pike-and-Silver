#define VIEW vec3(.5, .62, .42)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); float b = box(p - vec3(0, -.1, 0), vec3(.92, .20, .40), .05) + .035 * exp(-pow(p.x * 1.6, 2.)) * step(0., p.y);   // hollowed by years of use
	add(h, b, STONE, p.yxz + 3.); add(h, box(p - vec3(0, -.36, 0), vec3(1.0, .12, .48), .04), WOOD, p.yxz);
	vec3 k = p - vec3(.05, .20, .0); k.xz = rot(-1.05) * k.xz; k.xy = rot(-.06) * k.xy;    // the knife being drawn along it
	float w = .15 * (1. - sst(.35, .98, k.x)) + .004; add(h, max(max(edge(k.z + .15 - w, k.y, max(w, .01), .035), -k.x - .42), k.x - .98) * .7, STEEL, k.yxz);
	add(h, box(k - vec3(-.45, 0, -.01), vec3(.045, .065, .19), .03), GOLD, k); add(h, ell(k - vec3(-.80, 0, 0), vec3(.36, .075, .10)), HIDE, k.yxz); add(h, length(k - vec3(-1.13, 0, 0)) - .10, GOLD, k);
	return h;
}
