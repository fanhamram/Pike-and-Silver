#define VIEW vec3(.0, .10, .0)
#define SHIFT vec2(0, -.03)
float plume(vec3 p, float a, float l, float w, float bend) { p.xy = rot(-a) * p.xy; p.y += bend * p.x * p.x; p.z += .15 * p.x; return ell(p - vec3(l, 0, 0), vec3(l, w, .045)) * .8; }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.04, .05); float egg = ell(vec3(q.x, q.y * (1. - .14 * q.y), q.z), vec3(.37, .50, .37)); vec3 f = fan(q, 6.);
	float rib = max(abs(egg) - .032, abs(f.x) - .032); add(h, rib * .8, GOLD, q); add(h, max(abs(egg) - .034, abs(q.y + .02) - .032) * .8, GOLD, q); add(h, egg + .05, EMBER, q * 1.2);      // a cage of gold round an egg that is still alight
	add(h, cone(p - vec3(0, -.66, .05), .09, .34, .16, .03), GOLD, p); add(h, cyl(p - vec3(0, -.80, .05), .42, .055, .03), GOLD, p); add(h, tor(p - vec3(0, -.53, .05), .22, .045), GOLD, p);
	add(h, cone(p - vec3(0, .51, .05), .05, .17, .07, .02), GOLD, p); vec3 c = fan(p - vec3(0, .55, .05), 5.); add(h, cap(c, vec3(0, 0, .03), vec3(0, .25, .11), .035, .010), GOLD, c); add(h, ell(p - vec3(0, .68, .05), vec3(.060, .12, .060)), BLOOD, p);
	vec3 w = vec3(abs(p.x) - .24, p.y + .12, p.z + .10); for (int i = 0; i < 5; i++) { float k = float(i); add(h, plume(w - vec3(0, .035 * k, -.03 * k), 1.28 - .30 * k, .44 - .045 * k, .080, .34), GOLD, w.yxz * 2.); }   // wings
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == EMBER) { float v = fbm(vec3(p.x * 4., p.y * 2.2 - 1., p.z * 4.)); a.c = vec3(.35, .03, .01); a.glow = mix(vec3(.40, .025, .005), vec3(1.25, .36, .04), sst(.40, .72, v + .16 * exp(-p.y * p.y * 9.) - .06)); a.rough = .12; a.bump = 0.; } if (m == GOLD && abs(p.x) > .40 && p.y > -.5) { a.c = mix(a.c, vec3(.95, .16, .04), sst(.35, .95, length(p.xy - vec2(0, -.1)))); a.glow = vec3(.9, .14, .01) * sst(.5, 1.05, length(p.xy - vec2(0, -.1))) * .5; } }
vec4 haze(vec3 p) { float v = fbm(vec3(p.x * 3., p.y * 2. - 3., p.z * 3. + 1.)), r = length(p.xy * vec2(.9, .8) - vec2(0, .1)); return vec4(mix(vec3(1., .07, .01), vec3(1., .34, .05), sst(.45, .74, v)), 3.0 * sst(.45, .70, v) * sst(1.0, .25, r) * sst(.15, -.15, p.z)); }
