// What a dead man's arrows look like from underneath.
#define VIEW vec3(.0, .0, .0)
const vec2 DIR = vec2(-.34, -.94);
void arrow(inout Hit h, vec3 p, vec3 tip, float s) {   // flying down and to the left
	vec3 a = (p - tip) / s; a.xy = rot(.347) * a.xy; float w = .125 * sst(.0, .30, a.y) * (1. - .8 * sst(.28, .36, a.y)) + .003; Hit k = none(); add(k, max(edge(a.x, a.z, max(w, .006), .045), max(-a.y, a.y - .38)) * .6, STEEL, a); add(k, cap(a, vec3(0, .34, 0), vec3(0, 1.45, 0), .034, .030), WOOD, a); add(k, cyl(a - vec3(0, .40, 0), .050, .06, .01), BRONZE, a);
	vec3 v = a; v.xz = rot(.5) * v.xz; v = fan(v - vec3(0, 1.26, 0), 3.); add(k, max(max(abs(v.x) - .014, abs(v.y - .5 * v.z) - .20), v.z - .135) * .7, CLOTH, v); k.d *= s; if (k.d < h.d) { h = k; }
}
Hit map(vec3 p) { Hit h = none(); arrow(h, p, vec3(-.22, -.84, .3), 1.05); arrow(h, p, vec3(.44, -.50, .0), .86); arrow(h, p, vec3(-.70, -.22, -.2), .80); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == CLOTH) { a.c = vec3(.62, .05, .04) * (.7 + .5 * sst(-.4, .4, sin(q.y * 60. + q.z * 30.))); } a.glow += HUE * .30 * sst(.35, .0, q.y) * step(-.5, -abs(m - STEEL)); }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 3; i++) { vec2 t = i == 0 ? vec2(-.22, -.84) : i == 1 ? vec2(.44, -.50) : vec2(-.70, -.22); float s = i == 0 ? 1.05 : .84; c += (HUE * 1.4 + .1) * streak(u, t - DIR * .35 * s, t - DIR * 2.3 * s, .17 * s) + HUE * .3 * exp(-dot(u - t, u - t) * 9.); }
	for (int i = 0; i < 9; i++) { float f = float(i); vec2 o = vec2(-.95 + .26 * f, -.9 + 1.2 * hash(vec3(f, 4., 2.))); c += HUE * .55 * streak(u, o, o - DIR * (.5 + .5 * hash(vec3(f, 5., 2.))), .030); } }
