//use abilities/ruthven.glsl
// His blade upright, and another that came at him from the right and stops there.
#define VIEW vec3(.15, .12, -.20)
#define ZOOM .90
#define SHIFT vec2(.02, .04)
const vec2 AT = vec2(.06, .46);
Hit map(vec3 p) {
	Hit h = none(); rapier(h, p - vec3(-.08, -.44, .10), 1.52); vec3 q = p - vec3(.02, .44, -.02); q.xy = rot(-1.02) * q.xy;
	add(h, max(edge(q.x, q.z, .105 * (1. - .25 * sst(-.2, 1.1, -q.y)) * (q.y > .30 ? max(1. - (q.y - .30) / .34, .02) : 1.), .040), max(q.y - .64, -q.y - 1.5)) * .7, IRON, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.c *= 1.5; } }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(.0, -.1); c += (HUE * .7 + vec3(.05, .07, .22)) * swipe(k, 1.06, -1.5, .75, .30); c += vec3(1.1) * swipe(k, 1.04, -1.0, .75, .08); }
void before(vec2 u, inout vec3 c) { vec2 k = u - AT - vec2(.05, .02); c += vec3(1.6, 1.5, 1.35) * burst(rot(.2) * k, 9., .44, .05) + vec3(1.6) * burst(k, 6., .22, .05) + HUE * .45 * exp(-dot(k, k) * 12.);
	for (int i = 0; i < 9; i++) { float f = float(i), a = -1.9 + .42 * f; vec2 o = vec2(sin(a), cos(a)) * (.42 + .30 * hash(vec3(f, 4., 1.))); c += vec3(1.7, 1.3, .7) * sst(.028, .006, length(k - o)); } }
