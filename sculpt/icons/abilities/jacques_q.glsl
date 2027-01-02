// The ball in flight, and the rings of air it has gone through.
#define VIEW vec3(.3, .2, .0)
const vec2 BALL = vec2(.42, -.34);
Hit map(vec3 p) { Hit h = none(); vec3 q = p - vec3(.42, -.34, 0) * 1.; float d = length(q) - .36; d += .016 * sst(.05, .0, abs(q.y + .05 * sin(q.x * 9.))) - .014 * (fbm(q * 5.) - .5); add(h, d * .85, LEAD, q); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { a.c *= 1.25; a.glow = HUE * .55 * sst(.1, .9, -n.x * .8 + n.y * .5); }
void rings(vec2 u, inout vec3 c, float side) {
	vec2 k = rot(.70) * (u - BALL); for (int i = 0; i < 3; i++) { float x = -.42 - .44 * float(i), R = .40 - .05 * float(i); vec2 e = vec2((k.x - x) / .34, k.y); float r = length(e) - R, half_ = step(0., e.x * side); c += (HUE + .15) * (1.15 - .25 * float(i)) * sst(.050, .0, abs(r) * mix(.6, 1., abs(e.x) / R)) * half_; }
}
void behind(vec2 u, inout vec3 c) {
	rings(u, c, -1.); float v = fbm(vec3(rot(.70) * u * vec2(1.3, 9.), 2.)); c += (HUE * 1.3 + .1) * streak(u, BALL, vec2(-1.35, 1.15), .40) * (.35 + 1.3 * v) + vec3(1.3) * streak(u, BALL, vec2(-.95, .82), .13);
}
void before(vec2 u, inout vec3 c) { vec3 k = vec3(0); rings(u, k, 1.); c += k * sst(.33, .40, length(u - BALL)); }
