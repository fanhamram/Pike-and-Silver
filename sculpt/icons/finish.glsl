#define VIEW vec3(.32, .10, -.50)
#define HUE vec3(.95, .22, .08)
#define SHIFT vec2(.02, .0)
float head2(vec2 p) { float d = max(length(p - vec2(.02, .0)) - .74, -(length(p - vec2(.36, .76)) - .60)); d = max(d, -(length(p - vec2(.30, -.74)) - .56)); return max(d, p.x - .12); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.14, .42, 0); float e = head2(q.xy); float th = mix(.028, .125, sst(-.72, .10, q.x)); add(h, max(e, abs(q.z) - min(th, .02 + max(-e, 0.) * .42)) * .7, STEEL, q.yxz);
	vec3 k = q - vec3(.16, 0, 0); add(h, box(k, vec3(.155, .24, .15), .04), IRON, k); float sp = cap(k, vec3(.1, 0, 0), vec3(.56, .05, 0), .12, .003); add(h, sp, IRON, k);
	add(h, box(vec3(k.x, abs(k.y) - .22, k.z), vec3(.17, .035, .165), .02), GOLD, k); vec3 s = p - vec3(.30, -.1, 0); add(h, cyl(s, .078, 1.0, .03), WOOD, s); add(h, cyl(s - vec3(0, -.62, 0), .092 + .010 * sin(s.y * 48. + atan(s.x, s.z)), .28, .02) * .8, CLOTH, s); add(h, cone(s - vec3(0, 1.0, 0), .10, .10, .0, .0), GOLD, s); add(h, ell(s - vec3(0, -1.0, 0), vec3(.13, .09, .13)), GOLD, s);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == STEEL) {
		vec2 u = p.xy - vec2(.14, .42); float r = length(u - vec2(.02, 0)), k = sst(.60, .68, r + .16 * (fbm(vec3(u * 8., 1.)) - .5) + .05 * sin(u.y * 30.)); a.c = mix(a.c * .8, vec3(.38, .010, .014), k); a.metal *= 1. - .8 * k; a.rough = mix(.34, .10, k);
		float o = min(abs(r - .36), abs(r - .41)) + sst(.34, .36, abs(u.y)); a.c = mix(a.c, vec3(1., .55, .15), sst(.014, .006, o)); a.c = mix(a.c, vec3(1., .55, .15), sst(.01, .0, star2(u - vec2(-.16, 0), .12, .045, 4.)));
	}
}
