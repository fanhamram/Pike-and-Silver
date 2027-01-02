//use drops.glsl
#define VIEW vec3(.25, .10, -.76)
#define HUE vec3(.85, .10, .07)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .18, 0); q.x += .10 * sin(q.y * 4.6) * sst(-.4, .2, q.y);   // a wavy blade
	float w = .175 * (1. - pow(sst(-.2, 1.02, q.y), 2.2)) + .002; add(h, max(edge(q.x, q.z, max(w, .008), .065), max(-q.y - .55, q.y - .96)) * .62, STEEL, q);
	add(h, max(max(abs(q.x) - .035 * (1. - sst(.3, .7, q.y)), abs(q.z) - .075), max(-q.y - .5, q.y - .66)) * .7, BLOOD, q);          // the channel the blood runs down
	float t; add(h, bez(p, vec3(-.46, -.18, 0), vec3(0, -.52, 0), vec3(.46, -.18, 0), .05, .05, t) - .045 * sst(.35, .0, abs(t - .5)), BRONZE, p); add(h, length(p - vec3(-.47, -.15, 0)) - .085, BRONZE, p); add(h, length(p - vec3(.47, -.15, 0)) - .085, BRONZE, p);
	add(h, length((p - vec3(0, -.35, .07)) * vec3(1, 1, 1.3)) * .8 - .085, BLOOD, p);
	vec3 g = p - vec3(0, -.64, 0); add(h, cyl(g, .082 + .012 * sin(g.y * 46. + atan(g.x, g.z)), .24, .02) * .8, HIDE, g); add(h, length(p - vec3(0, -.93, 0)) - .125, BRONZE, p);
	return h;
}
