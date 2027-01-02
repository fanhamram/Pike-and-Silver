//use abilities/golem.glsl
// Somebody who was standing there a moment ago, in a hand as big as he is.
#define VIEW vec3(.22, .06, -.14)
#define SHIFT vec2(.02, -.02)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); vec3 w = p - vec3(.02, .02, .02); w.xy = rot(-.16) * w.xy; float sx = abs(w.x); vec3 q = vec3(sx, w.yz);
	float d = cap(w, vec3(0, .24, .0), vec3(0, -.42, .0), .25, .22); add(h, d, CLOTH, w); add(h, ell(w - vec3(0, .60, .05), vec3(.165, .205, .175)), FLESH, w); vec3 k = w - vec3(0, .74, .0); k.xy = rot(-.14) * k.xy; float br = length(k.xz); add(h, max(ell(k, vec3(.20, .20, .20)), -k.y - .02), STEEL, k); add(h, max(abs(k.y + .02 + .30 * (br - .2)) - .018, br - .34) * .7, STEEL, k);      // his helmet
	add(h, cap(q, vec3(.19, .36, .02), vec3(.52, .66, .12), .085, .070), CLOTH, w); add(h, cap(q, vec3(.52, .66, .12), vec3(.46, .94, .22), .068, .055), CLOTH, w); add(h, ell(q - vec3(.45, 1.01, .24), vec3(.062, .075, .06)), FLESH, w);
	for (int i = 0; i < 2; i++) { float s = i == 0 ? -1. : 1.; vec3 a = vec3(s * .11, -.44, .0), b = vec3(s * .24, -.78, .16 + .10 * s), e = vec3(s * .30, -1.08, .0 - .05 * s); add(h, smin(cap(w, a, b, .105, .085), cap(w, b, e, .080, .065), .03), LINEN, w); add(h, cap(w, mix(b, e, .55), e + vec3(s * .02, -.06, .13), .078, .062), LEATHER, w); }      // kicking
	float t; d = 1e3; for (int i = 0; i < 4; i++) { float f = float(i), y = .30 - .215 * f, l = f == 3. ? .88 : 1.; vec3 a = vec3(.60, y + .02, -.16), b = vec3(.50, y, .42), e = vec3(-.02 * l, y - .03, .46), g = vec3(-.28 * l, y - .04, .28); float s = smin(cap(w, a, b, .135, .135), cap(w, b, e, .130, .118), .03); s = smin(s, cap(w, e, g, .115, .095), .03); add(h, s * .8, CLAY, w * 1.2 + f * 3.); add(h, ell(w - vec3(.555, y + .01, .39), vec3(.10, .095, .115)), COBBLE, w * 2. + f); }
	d = box(w - vec3(.46, -.06, -.30), vec3(.34, .46, .20), .15); d = smin(d, cap(w, vec3(.62, -.16, -.34), vec3(1.9, -.95, -.40), .33, .48), .12); add(h, d * .75, CLAY, w * 1.1 + 11.);
	d = smin(cap(w, vec3(.20, .40, -.30), vec3(-.30, .44, -.05), .15, .14), cap(w, vec3(-.30, .44, -.05), vec3(-.26, .30, .32), .135, .105), .03); add(h, d * .8, CLAY, w * 1.2 + 17.); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { clay(m, q, p, a); if (m == FLESH) { a.c = vec3(.72, .42, .28); a.rough = .6; float e = length((vec2(abs(q.x) - .055, q.y - .62)) * vec2(1., .8)); a.c = mix(a.c, vec3(.95), sst(.036, .028, e) * step(0., q.z)); a.c = mix(a.c, vec3(.03), sst(.017, .010, e) * step(0., q.z)); a.c = mix(a.c, vec3(.10, .01, .01), sst(.035, .025, length((q.xy - vec2(0, .525)) * vec2(1., .8))) * step(0., q.z)); } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 10; i++) { float a = float(i) * .628 + .2; vec2 d = vec2(sin(a), cos(a)); c += (HUE * .9 + .1) * streak(u - vec2(-.02, .05), d * .78, d * 1.5, .055); } }
