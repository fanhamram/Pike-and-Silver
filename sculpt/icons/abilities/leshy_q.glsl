// A clump of rot in flight, full of holes, and what it drains going the other way.
#define VIEW vec3(.2, .1, .0)
#define SHIFT vec2(-.06, .04)
#define ZOOM 1.12
const vec2 AT = vec2(.34, -.28);
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.34, -.28, 0); float d = length(q) - .44 - .22 * (fbm(q * 3.1 + 2.) - .5); for (int i = 0; i < 7; i++) { float f = float(i); vec3 o = normalize(vec3(sin(f * 2.4), cos(f * 1.7 + .4), .55 + .5 * sin(f * 3.1))) * .44; d = smin(d, length(q - o) - .11 - .05 * sin(f * 5.), .10); } add(h, d * .7, HERB, q);
	for (int i = 0; i < 5; i++) { float f = float(i) * 1.3; vec3 o = normalize(vec3(sin(f * 1.9 + .6), cos(f * 2.3), .9)) * .47; add(h, length(q - o) - .075 - .025 * sin(f * 4.), MAGIC, q); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == HERB) { float v = fbm(q * 4.); a.c = mix(vec3(.085, .15, .035), vec3(.36, .50, .10), v); a.rough = .25; a.glow = HUE * .5 * sst(.60, .74, v); } if (m == MAGIC) { a.rough = .08; } }
void behind(vec2 u, inout vec3 c) {
	vec2 k = rot(.72) * (u - AT); k = vec2(k.y, -k.x); k.y -= .0; vec2 f = fire(k * vec2(1., 1.), .46, 2.1, 3.); c = mix(c, ghost(HUE, f.x * .85), f.y * .95);
	for (int i = 0; i < 10; i++) { float g = float(i), t = .5 + 1.2 * hash(vec3(g, 1., 1.)); vec2 o = AT + vec2(-.76, .66) * t + vec2(.66, .76) * (hash(vec3(g, 2., 1.)) - .5) * .9; float d = length(u - o) - .018 - .03 * hash(vec3(g, 3., 1.)); c += HUE * 1.4 * sst(.02, -.01, d); }
}
