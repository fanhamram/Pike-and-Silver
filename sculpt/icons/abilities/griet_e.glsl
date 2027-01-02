//use abilities/griet.glsl
// Up, over, and down on their heads.
#define VIEW vec3(.30, .30, .62)
#define SHIFT vec2(.16, -.20)
#define ZOOM 1.0
Hit map(vec3 p) { Hit h = none(); bomb(h, p, .62); float t; add(h, bez(p, vec3(0, .78, 0), vec3(-.02, 1.00, .02), vec3(.12, 1.08, .06), .040, .034, t), ROPE, p * 2.); vec3 m = vec3(abs(p.x), p.yz); add(h, torz(m - vec3(.44, .52, 0), .12, .038), SHOT, m); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); a.glow += vec3(.9, .45, .08) * .30 * sst(.85, .1, length(p - vec3(.14, 1.12, .08))); }
const vec2 LIT = vec2(.72, .90);
void behind(vec2 u, inout vec3 c) {
	float R = 1.25; vec2 k = u - vec2(.02, -1.02); c += (HUE + .12) * 1.1 * swipe(k - vec2(-.10, -.14), 1.32, -1.35, .12, .34);
	for (int i = 0; i < 7; i++) { float f = float(i), t = -.10 - .17 * f; vec2 o = vec2(-.08, -1.16) + 1.28 * vec2(sin(t), cos(t)); float w = .17 - .012 * f, r = length(u - o) + .07 * (fbm(vec3(u * 6., f)) - .5) * 2.; c = mix(c, HUE * .20 + mix(.10, .42, sst(-.15, .2, (u - o).y - (u - o).x)), sst(w, w - .06, r) * (.85 - .09 * f)); }
}
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(.60, .80); c += vec3(1., .6, .18) * .8 * exp(-dot(k, k) * 12.) + vec3(1.5, 1.15, .55) * burst(rot(.25) * k, 11., .36, .07) + vec3(1.6) * burst(rot(.6) * k, 6., .17, .06); for (int i = 0; i < 10; i++) { float f = float(i), a = 6.28 * hash(vec3(f, 1., 3.)), R = .22 + .28 * hash(vec3(f, 2., 3.)); c += vec3(1.6, 1., .35) * sst(.028, .006, length(k - R * vec2(sin(a), cos(a)))); } }
