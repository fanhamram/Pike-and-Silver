#define VIEW vec3(.30, .10, -.08)
#define HUE vec3(.22, .80, .92)
#define SHIFT vec2(0, .03)
#define SHINE .45
float crest(vec2 p) { p.x = abs(p.x); return smax(smax(length(p - vec2(-.44, .16)) - .98, p.y - .50, .05), -(length(p - vec2(.27, .76)) - .28), .05); }
float glyph(vec2 p) { float d = seg2(p, vec2(0, -.30), vec2(0, .30)); d = min(d, seg2(vec2(abs(p.x), p.y), vec2(0, .02), vec2(.20, .24))); d = min(d, seg2(vec2(abs(p.x), p.y), vec2(0, -.10), vec2(.14, -.24))); return d; }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; float d = crest(q.xy); add(h, smax(d + .10, abs(q.z) - .17 + .30 * length(q.xy), .06) * .8, GEM, q); add(h, max(ext(d, q.z, .085, .035), -d - .115) * .8, GOLD, q);
	add(h, torz(p - vec3(0, .62, 0), .095, .040), GOLD, p); vec3 k = vec3(abs(q.x), q.yz); add(h, ell(k - vec3(.51, .42, .03), vec3(.085, .085, .09)), BLUE, q); add(h, ell(k - vec3(0., -.88, .02), vec3(.075, .11, .08)), BLUE, q); add(h, ell(k - vec3(.47, -.28, .03), vec3(.06, .06, .08)), BLUE, q);
	float t; add(h, bez(k, vec3(.0, .70, 0), vec3(.10, .98, .0), vec3(.70, 1.30, -.1), .030, .030, t), GOLD, k); for (int i = 0; i < 5; i++) { float u = .16 + .19 * float(i); vec3 b = mix(mix(vec3(.0, .70, 0), vec3(.10, .98, .0), u), mix(vec3(.10, .98, .0), vec3(.70, 1.30, -.1), u), u); add(h, length(k - b) - .052, GOLD, k); }
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == BLUE) { a.c = vec3(.50, .03, .08); a.rough = .07; a.bump = 0.; a.glow = vec3(.10, .0, .01); }
	if (m == GEM) { float g = glyph(p.xy - vec2(0, -.06)); a.c = vec3(.01, .16, .22); a.glow = vec3(.01, .10, .15) * (1. + 2. * sst(.45, .75, fbm(q * 4.))) + HUE * (sst(.042, .018, g) * 1.3 + .35 * exp(-max(g, 0.) * 11.)) + sst(.02, .0, g) * .35; }
}
float glass(vec3 p) { return length(p - vec3(0, -.10, 0)) - .93; }
