//use abilities/wolfe.glsl
// His hat, and the man who goes under it.
#define VIEW vec3(.34, .20, -.14)
#define SHIFT vec2(.02, -.06)
#define ZOOM .94
const float FELT = 41., QUILL = 42.;
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.10, 0); float dent = .16 * exp(-pow(q.x * 4.5, 2.)) + .05 * sst(.1, -.3, q.z); float crown = cone(q * vec3(1., 1., 1.06) - vec3(0, .18, 0), .40, .49, .34, .10); crown = smax(crown, q.y - .56 + dent, .08); add(h, crown * .8, FELT, q);
	float r = length(q.xz * vec2(1., 1.08)), lift = .30 * pow(abs(q.x), 2.2) - .10 * q.z * q.z * sign(q.z) - .02 * sin(atan(q.x, q.z) * 3.); add(h, max(abs(q.y + .22 - lift) - .030, r - .98) * .6, FELT, q); add(h, length(vec2(r - .97, q.y + .22 - lift)) * .6 - .028, LEATHER, q);
	for (int i = 0; i < 2; i++) { vec3 k = q - vec3(0, -.10 + .085 * float(i), 0); float a = atan(k.x, k.z); add(h, (length(vec2(length(k.xz * vec2(1., 1.06)) - .475 + .018 * float(i), k.y)) - .050 - .008 * sin(a * 40. + k.y * 40.)) * .8, CLOTH, vec3(a * 6.4 + k.y * 7., k.y, 0)); }
	float t; vec3 a = vec3(-.44, .02, .18), b = vec3(-.72, .80, .22), c = vec3(-.10, 1.22, .16); float d = bez(q, a, b, c, .0, .0, t); float w = .135 * sst(.10, .32, t) * sst(1.02, .72, t) + .012; add(h, (length(vec2(max(d - w + .02, 0.), (q.z - .20) * .9)) - .024) * .7, QUILL, vec3(d, t, 0)); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == FELT) { a.c = mix(vec3(.045, .13, .055), vec3(.13, .30, .13), fbm(q * 3.5)); a.rough = .9; a.metal = 0.; a.bump = .004; } if (m == CLOTH) { a.c = mix(vec3(.60, .05, .04), vec3(.85, .78, .66), sst(-.2, .2, sin(q.x * 6.28 * .5))); } if (m == QUILL) { a.c = mix(vec3(.80, .58, .34), vec3(.13, .07, .04), sst(.1, .5, sin(q.y * 95. - q.x * 26.))); a.c = mix(a.c, vec3(.92, .84, .66), sst(.020, .010, q.x)); a.rough = .8; a.metal = 0.; } }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(.0, .02); c += (HUE * 1.3 + .1) * (.5 + fbm(vec3(length(k) * 9., atan(k.x, k.y), 4.))) * (swipe(k, 1.04, 4.0, 1.2, .24) + swipe(k, 1.04, .9, -1.9, .24)); for (int i = 0; i < 2; i++) { float a = i == 0 ? 1.15 : -1.95; vec2 o = vec2(sin(a), cos(a)) * .96; vec2 e = rot(a) * (k - o); c = mix(c, HUE * 1.5 + .35, sst(.012, -.012, tri2(e, vec2(.02, .20), vec2(.02, -.20), vec2(-.30, 0.)))); } }
