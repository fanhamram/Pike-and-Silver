//use abilities/augustine.glsl
// The halberd on its way round.
#define VIEW vec3(.0, .12, -.72)
#define ZOOM .98
Hit map(vec3 p) { Hit h = none(); halberd(h, p * .98 - vec3(0., -.06, 0)); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == WOOD) { a.c = mix(vec3(.42, .05, .03), vec3(.70, .36, .10), sst(.1, .0, abs(fract(p.y * 3.) - .5))); } }
void behind(vec2 u, inout vec3 c) {
	float v = .55 + .9 * fbm(vec3(length(u) * 9., atan(u.x, u.y) * .8, 3.)); c += (HUE * 1.3 + .08) * v * swipe(u, 1.04, -5.9, -.66, .46); c += vec3(1.2, 1.05, .8) * swipe(u, 1.02, -4.6, -.64, .10);
}
