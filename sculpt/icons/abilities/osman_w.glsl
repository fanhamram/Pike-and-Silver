// The big copper drum that went to war on a camel, and both sticks on it.
#define VIEW vec3(.20, .42, .0)
#define SHIFT vec2(.0, -.14)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.10, 0); float b = smax(ell(q - vec3(0, .28, 0), vec3(.80, .98, .80)), q.y - .28, .03); add(h, b * .9, BRONZE, q); add(h, smax(ell(q - vec3(0, .28, 0), vec3(.80, .18, .80)) , -q.y + .24, .02) * .8, PAPER, q); add(h, tor(q - vec3(0, .26, 0), .80, .060), CLOTH, q * 2.); add(h, tor(q - vec3(0, .10, 0), .795, .030), ROPE, q);
	vec3 f = fan(q, 14.); float y = q.y - .10; float R = .80 * sqrt(max(1. - pow((q.y - .28) / .98, 2.), .02)); vec3 k = vec3(abs(f.x) - .175 * sst(-.55, .10, q.y) * R * .98, y, f.z - R - .01); add(h, max(length(k.xz) - .024, max(-q.y - .50, q.y - .10)) * .6, ROPE, q); add(h, cone(q - vec3(0, -.72, 0), .08, .30, .22, .03), BRONZE, q);
	for (int i = 0; i < 2; i++) { float s = i == 0 ? 1. : -1.; vec3 t = vec3(.24 * s, .30 + .20 * step(s, 0.), .15), e = vec3(.95 * s, .98 + .10 * step(s, 0.), .28); add(h, cap(q, t, e, .046, .036), WOOD, q); add(h, ell(q - t, vec3(.125, .11, .125)), CLOTH, q); add(h, length(q - e) - .065, GOLD, q); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == PAPER) { float r = length(q.xz - vec2(.24, .15)); a.c *= mix(1., .72, sst(.8, .5, length(q.xz))); a.glow = HUE * (1.4 * sst(.05, .0, abs(r - .20)) + .8 * sst(.04, .0, abs(r - .38)) + .8 * sst(.12, .0, r)); } }
void behind(vec2 u, inout vec3 c) { vec2 k = (u - vec2(.06, .36)) * vec2(.80, 1.15); float r = length(k); for (int i = 0; i < 3; i++) { float R = .52 + .26 * float(i); c += (HUE * 1.25 + .1) * (1. - .24 * float(i)) * sst(.060, .01, abs(r - R)) * sst(-.25, .4, u.y - .1); } }
