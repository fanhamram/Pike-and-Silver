//use abilities/griet.glsl
// A bagful of musket balls, all at once.
#define VIEW vec3(-.50, .40, .84)
#define SHIFT vec2(-.36, -.36)
#define ZOOM 1.04
Hit map(vec3 p) { Hit h = none(); mortar(h, p - vec3(0, .16, 0), 2.); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == BRONZE) { a.glow = vec3(.9, .40, .08) * sst(-.10, .16, p.y) * .35; } if (m == BORE) { a.glow = vec3(2.2, 1.2, .35); } }
void before(vec2 u, inout vec3 c) {
	vec2 o = vec2(.12, .12), d = normalize(vec2(.76, .74)); vec2 k = u - o;
	c += vec3(1.5, 1.05, .5) * burst(rot(.3) * (k - d * .08), 11., .50, .13) + vec3(.9, .55, .2) * .45 * exp(-dot(k, k) * 9.);
	for (int i = 0; i < 9; i++) {
		float f = float(i), a = (f / 8. - .5) * 1.50, far = .72 + .34 * hash(vec3(f, 2., 5.)) + .16 * mod(f, 2.); vec2 w = rot(a) * d, b = o + w * far; float R = .100 + .036 * hash(vec3(f, 7., 1.)), e = length(u - b) - R;
		c += (HUE * .7 + .25) * streak(u, b, o + w * .18, R * .95); c = mix(c, mix(vec3(.07, .07, .10), vec3(.74, .76, .84), sst(R * 1.1, -.02, length(u - b - vec2(-.030, .038)))), sst(.012, -.012, e)); c *= mix(1., .12, sst(.022, .006, abs(e - .010)));
	}
}
