//use drops.glsl
#define VIEW vec3(.15, .06, -.55)
#define HUE vec3(.90, .07, .06)
#define SHIFT vec2(-.06, .02)
#define ZOOM 1.16
Hit map(vec3 p) {
	Hit h = none(); p -= vec3(.05, .05, 0); vec3 c = p - vec3(-1.28, -.30, 0); float R = length(c.xy), a = atan(c.y, c.x);   // the blade is a piece of a ring
	float s = (a + .03) / .80; float w = .155 * (1. - .25 * s) * (1. - sst(.80, 1.02, s)) + .006; float x = R - 1.38 + .05 * s; add(h, max(max(edge(x, p.z, w, .055), -a - .05), a - .80) * .62, STEEL, vec3(x, a * 1.4, p.z));
	add(h, max(max(length(vec2(x + .02, (abs(p.z) - .045) * 1.)) - .030 * (1. - s), -a), a - .62) * .7, BLOOD, p);
	vec3 g = p - vec3(.10, -.36, 0); g.xy = rot(-.08) * g.xy; vec3 b = vec3(abs(g.x), g.yz);   // a guard like a bat's wings
	float wing = length(b.xy - vec2(.22, -.22)) - .36; wing = max(wing, -(length(b.xy - vec2(.17, -.27)) - .155)); wing = max(wing, -(length(b.xy - vec2(.43, -.22)) - .145)); wing = max(wing, -(length(b.xy - vec2(.15, .25)) - .17)); wing = max(wing, -b.y - .28);
	add(h, ext(wing, g.z + .25 * b.x * b.x, .045, .02) * .8, GOLD, g); add(h, ell(g - vec3(0, .02, .06), vec3(.10, .12, .08)), BLOOD, g);
	vec3 k = g - vec3(0, -.38, 0); k.x += .10 * k.y * k.y; add(h, cyl(k, .078 + .010 * sin(k.y * 50. + atan(k.x, k.z)), .26, .02) * .8, HIDE, k); add(h, ell(g - vec3(-.02, -.68, 0), vec3(.12, .10, .11)), GOLD, g); 
	return h;
}
