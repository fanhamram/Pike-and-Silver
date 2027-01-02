//use abilities/golem.glsl
// He never stopped growing.
#define VIEW vec3(.24, .02, .0)
#define SHIFT vec2(-.02, -.20)
#define ZOOM 1.02
#define RIM .8
Hit map(vec3 p) {
	Hit h = none(); vec3 q = vec3(abs(p.x), p.yz); float d = smin(ell(p - vec3(0, .14, -.05), vec3(.37, .41, .40)), box(q - vec3(0, -.18, .05), vec3(.27, .27, .28), .13), .12);
	d = smin(d, box(p - vec3(0, .055, .33), vec3(.30, .050, .085), .045), .05); d = smin(d, cap(p, vec3(0, .03, .37), vec3(0, -.155, .46), .060, .085), .05); d = smax(d, -ell(q - vec3(.145, -.045, .385), vec3(.090, .052, .09)), .03); d = smax(d, -box(p - vec3(0, -.285, .36), vec3(.135, .022, .10), .02), .03);      // brow, nose, eyes, mouth
	float w = word((p.xy - vec2(0, .215)) / vec2(.235, .30)) * .25; d = smax(d, -max(w - .020, .12 - p.z), .012); add(h, d * .8, CLAY, p * 1.15 + 3.); add(h, ell(p - vec3(0, .14, -.05), vec3(.345, .385, .375)), MAGIC, p); add(h, ell(q - vec3(.145, -.045, .335), vec3(.075, .040, .045)), GEM, p);
	vec3 k = p - vec3(.045, -.375, .415); k.yz = rot(.12) * k.yz; add(h, box(k, vec3(.058, .105, .012), .010), WHITE, k);
	d = smin(cap(q, vec3(0, -.72, -.14), vec3(.52, -.70, -.14), .36, .34), ell(q - vec3(.80, -.72, -.05), vec3(.33, .34, .34)), .06); add(h, d * .8, CLAY, p * 1.1);
	for (int i = 0; i < 9; i++) { float f = float(i), r = floor(f / 3.), c = mod(f, 3.) - 1. + .5 * mod(r, 2.) - .25; vec3 t = q - vec3(.84 + .17 * c, -.48 - .17 * r, .22 + .09 * r - .10 * c * c); t.yz = rot(.62 - .22 * r) * t.yz; t.xz = rot(-.30 * c) * t.xz; add(h, tile(t, .105) * .7, TILE, vec3(f, 3., c)); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { clay(m, q, p, a); if (m == GEM) { a.c = vec3(.1); a.glow = vec3(2.2, 1.0, .18); } if (m == MAGIC) { a.glow = vec3(1.35, .36, .03); } if (m == CLAY && p.z > .05 && p.y > -.45) { float e = word((p.xy - vec2(0, .215)) / vec2(.235, .30)) * .25; a.glow *= sst(.03, .10, length(max(abs(p.xy - vec2(0, .2)) - vec2(.24, .1), 0.))); a.c = mix(a.c, vec3(.05, .03, .03), sst(.032, .022, e)); } }
float bust(vec2 u) { float d = length((u - vec2(0, .12)) / vec2(.92, 1.)) - .40; d = smin(d, box2(u - vec2(0, -.16), vec2(.29, .30), .12), .08); return smin(d, box2(u - vec2(0, -1.0), vec2(1.10, .62), .34), .06); }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 3; i++) { float k = 1.28 + .30 * float(i), d = bust((u - vec2(0, -.70)) / k + vec2(0, -.70)) * k; c += (HUE * 1.1 + .10) * (1. - .25 * float(i)) * (sst(.035, .0, abs(d)) + .22 * sst(.02, -.3, d)); } }
