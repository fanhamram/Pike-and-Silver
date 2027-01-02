// A plumed morion, head first.
#define VIEW vec3(.30, .02, -.20)
#define SHIFT vec2(.16, -.10)
#define ZOOM .76
float feather(vec3 p, vec3 a, vec3 b, vec3 c, float w) { float t; float d = bez(p, a, b, c, .02, .02, t); float k = w * sst(-.10, .34, t) * pow(max(1.03 - t, 0.), .42) * (.90 + .10 * sin(t * 60.) + .12 * sin(t * 23.)); return length(vec2(max(d - k + .05, 0.), abs(p.z - mix(a.z, c.z, t)) * .8)) - .05; }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .02, 0); float bowl = ell(q - vec3(0, -.04, 0), vec3(.54, .58, .46)); add(h, max(bowl, -q.y - .06) * .9, STEEL, q);
	vec2 c = q.xy - vec2(.0, .10); float comb = max(length(c * vec2(.98, 1.)) - .66, -q.y + .12); add(h, ext(comb, q.z, .060 * (1. - .6 * sst(.4, .66, length(c))) + .004, .015) * .8, STEEL, q); add(h, max(length(vec2(length(c * vec2(.98, 1.)) - .655, q.z)) - .042, -q.y + .12) * .8, GOLD, q);
	float lift = .36 * pow(abs(q.x), 3.) - .34 * q.z * q.z; vec3 b = q - vec3(0, -.10 + lift, 0); vec2 e = b.xz / vec2(1.0, .60); float rim = (length(vec2(e.x, e.y * (1. + .55 * e.x * e.x))) - 1.) * .56; add(h, max(rim, abs(b.y) - .024) * .5, STEEL, q); add(h, length(vec2(rim + .02, b.y)) * .6 - .034, GOLD, q);
	vec3 r = fan(q * vec3(.85, 1., 1.) - vec3(0, .06, 0), 11.); add(h, length(r - vec3(0, 0, .465)) - .042, GOLD, r); add(h, max(bowl - .012, abs(q.y - .06) - .065) * .8, GOLD, q);
	add(h, feather(q, vec3(-.44, .02, .10), vec3(-.78, 1.25, .10), vec3(-1.50, .30, .05), .30), CLOTH, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == CLOTH || m == LINEN) { float t, d = bez(q, vec3(-.44, .02, .10), vec3(-.78, 1.25, .10), vec3(-1.50, .30, .05), .0, .0, t); a.c = mix(vec3(.62, .05, .03), vec3(.95, .42, .05), sst(.06, .26, d)) * (.72 + .45 * sst(-.6, .6, sin(t * 60. - d * 24.))); a.c = mix(a.c, vec3(.9, .78, .5), sst(.030, .015, d)); a.rough = .9; } }
void behind(vec2 u, inout vec3 c) {
	vec2 k = rot(.20) * u; for (int i = 0; i < 9; i++) { float f = float(i), y = -.95 + .24 * f + .08 * hash(vec3(f, 2., 1.)), x = .15 + .35 * hash(vec3(f, 3., 1.)); c += (HUE * 1.1 + .05) * streak(k, vec2(x, y), vec2(-1.7, y), .040 + .05 * hash(vec3(f, 4., 1.))); }
	vec2 e = k - vec2(-.08, .04); float r = length(e * vec2(.84, 1.)), a = atan(e.y, e.x); c += (HUE * 1.7 + .25) * sst(.24, .0, abs(r - 1.02 + .0) + .10 * abs(a)) * sst(1.15, .2, abs(a)) * sst(-.06, .10, 1.06 - r) ;
}
