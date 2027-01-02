#define VIEW vec3(.30, .26, .0)
#define HUE vec3(.74, .20, .78)
#define SHIFT vec2(0, -.16)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.14, 0); float b = smax(ell(q - vec3(0, .12, 0), vec3(.72, .46, .72)), q.y - .12, .03); b = max(b, -ell(q - vec3(0, .20, 0), vec3(.62, .42, .62))); add(h, b * .85, IRON, q); add(h, tor(q - vec3(0, .12, 0), .69, .060), GOLD, q);
	vec3 f = fan(q, 3.); float t; add(h, bez(f, vec3(0, -.10, .56), vec3(0, -.40, .34), vec3(0, -.90, .66), .075, .060, t), IRON, f); add(h, ell(f - vec3(0, -.88, .70), vec3(.10, .06, .13)), GOLD, f); vec3 e = fan(q, 9.); add(h, cap(e, vec3(0, .12, .70), vec3(0, .34, .84), .055, .006), IRON, e);      // three legs, and claws round the rim
	add(h, tor(q - vec3(0, -.48, 0), .36, .030), IRON, q); vec3 c = q - vec3(0, .02, 0); c.xz = rot(.3) * c.xz; vec3 k = fan(c, 7.); add(h, box(k - vec3(0, .03, .34), vec3(.13, .10, .13), .05), EMBER, k + floor(atan(c.x, c.z) * 1.1)); add(h, box(c - vec3(0, .08, 0), vec3(.20, .11, .19), .06), EMBER, c); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.glow += vec3(1., .12, .03) * .55 * sst(-.55, .05, p.y) * sst(.52, .72, fbm(p * 4.)); } }
vec4 haze(vec3 p) {
	float y = p.y + .06; vec3 s = p; s.x += .13 * sin(y * 4.2 + 1.) * sst(0., 1., y); float up = clamp(y / 1.22, 0., 1.), w = mix(.62, .03, up) * (1. + .5 * sin(up * 3.1)), v = fbm(vec3(s.x * 3.8, y * 2.1 - 2., s.z * 3.8)), r = length(s.xz) + .60 * (v - .5), d = sst(w, w * .4, r) * sst(-.1, .05, y) * sst(1.25, 1.1, y), k = sst(w * .9, .0, r + .10 * y);
	return vec4(mix(mix(vec3(.72, .04, .02), vec3(1., .20, .01), sst(.0, .5, k)), vec3(1., .66, .16), sst(.45, 1., k)), 6. * d);
}
