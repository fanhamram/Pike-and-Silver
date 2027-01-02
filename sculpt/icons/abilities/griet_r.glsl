//use abilities/griet.glsl
// The sky falls in.
#define VIEW vec3(.10, .18, .0)
#define SHIFT vec2(0, 0)
#define ZOOM .98
vec3 tilt(vec3 p) { p.xy = rot(.50) * p.xy; return p; }
Hit map(vec3 p) { Hit h = none(); bomb(h, tilt(p - vec3(-.10, .08, .20)), .46); bomb(h, tilt(p - vec3(.66, .58, -.30)), .30); bomb(h, tilt(p - vec3(-.68, .66, -.35)), .27); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); a.glow += vec3(1., .42, .07) * .8 * sst(-.1, -.9, n.y) * sst(.5, -.5, p.y); }
void behind(vec2 u, inout vec3 c) { vec2 d = normalize(vec2(-.50, -.87)); vec2 o[3] = {vec2(-.10, .08), vec2(.66, .58), vec2(-.68, .66)}; float w[3] = {.40, .26, .23}; for (int i = 0; i < 3; i++) { c += mix(vec3(1.3, .55, .12), HUE, .5) * 1.15 * streak(u, o[i], o[i] - d * 1.5, w[i]) + vec3(1.2, 1., .6) * streak(u, o[i], o[i] - d * .95, w[i] * .5); } }
void before(vec2 u, inout vec3 c) {
	vec2 k = u - vec2(.04, -.92); c += vec3(1., .5, .12) * exp(-dot(k, k) * 2.6) * .9;
	for (int i = 0; i < 9; i++) { float f = float(i), x = (f / 8. - .5) * 2.1; vec2 o = vec2(x, -1.02 + .20 * hash(vec3(f, 3., 1.)) + .14 * (1. - x * x)); float R = .22 + .10 * hash(vec3(f, 1., 2.)), r = length(u - o) + .10 * (fbm(vec3(u * 5., f)) - .5) * 2.; vec3 s = mix(vec3(.05, .035, .05), vec3(.44, .36, .30), sst(-.2, .25, (u - o).y)) + vec3(.9, .35, .06) * sst(.5, .0, abs(x - .04)) * .5; c = mix(c, s, sst(R, R - .07, r)); }
	vec2 f = fire(k - vec2(0, .02), .62, .74, 5.); c = mix(c, flame(f.x), f.y); c += vec3(1.4, 1., .5) * burst(rot(.2) * (k - vec2(0, .12)), 13., .60, .12) * .8;
}
