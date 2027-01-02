//use cuirass.glsl
// Spears from every side, and the breastplate that turns them.
#define VIEW vec3(.20, .06, .0)
#define ZOOM .86
Hit map(vec3 p) {
	Hit h = none(); vec3 b = (p - vec3(0, -.02, -.1)) * 1.55; Hit k = none(); plate(k, b, STEEL, GOLD); k.d /= 1.55; h = k;
	for (int i = 0; i < 5; i++) {
		float a = -2.1 + 1.05 * float(i) + .10 * sin(float(i) * 3.); vec3 q = p - vec3(0, -.02, .22); q.xy = rot(a) * q.xy; q.yz = rot(.20) * q.yz; q.y -= .56 + .05 * sin(float(i) * 5.);      // each points at the middle
		float w = .135 * sst(.0, .36, q.y) * (1. - sst(.34, .52, q.y) * .62) + .004; add(h, max(edge(q.x, q.z, w, .045), max(-q.y, q.y - .50)) * .6, IRON, q); add(h, cap(q, vec3(0, .48, 0), vec3(0, 1.6, 0), .050, .050), WOOD, q); add(h, cyl(q - vec3(0, .52, 0), .065, .06, .01), BRONZE, q);
	}
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.c *= 1.9; } }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 5; i++) { float a = -2.1 + 1.05 * float(i) + .10 * sin(float(i) * 3.); vec2 o = vec2(sin(a), cos(a)) * (.56 + .05 * sin(float(i) * 5.)) - vec2(.02, .02); c += (HUE + .3) * 1.1 * burst(rot(float(i)) * (u - o), 7., .15, .03); } }
