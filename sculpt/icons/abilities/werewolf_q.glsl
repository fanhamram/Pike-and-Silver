//use abilities/wolfe.glsl
// Off the ground, claws first.
#define VIEW vec3(-.14, .08, -.22)
#define SHIFT vec2(-.06, .04)
#define ZOOM .90
float claws(vec3 p, vec3 at, vec3 way) { float d = 1e3; for (int i = 0; i < 3; i++) { vec3 s = at + vec3(0, .03 * (float(i) - 1.), .055 * (float(i) - 1.)); d = min(d, cap(p, s, s + way * .17 + vec3(0, .02 * (1. - float(i)), 0), .036, .005)); } return d; }
Hit map(vec3 p) {
	Hit h = none(); vec3 w = p - vec3(.66, .34, .0); w.xy = rot(.12) * w.xy; w = vec3(-w.z * .86 + w.x * .50, w.y, w.x * .86 + w.z * .50); w.yz = rot(.05) * w.yz; Hit k = none(); wolf(k, w / .50, .55); k.d *= .50; h = k;
	float d = cap(p, vec3(-.42, -.02, 0), vec3(.26, .10, 0), .200, .285), t; d = smin(d, cap(p, vec3(.22, .12, 0), vec3(.58, .26, -.02), .25, .21), .10); d = smin(d, ell(p - vec3(-.44, -.04, 0), vec3(.25, .24, .22)), .08);
	d = smin(d, smin(cap(p, vec3(.26, -.04, .17), vec3(.50, -.36, .22), .135, .100), cap(p, vec3(.50, -.36, .22), vec3(.88, -.46, .24), .100, .085), .05), .07); d = smin(d, smin(cap(p, vec3(.30, -.02, -.17), vec3(.66, -.22, -.20), .125, .095), cap(p, vec3(.66, -.22, -.20), vec3(1.02, -.20, -.18), .095, .080), .05), .07);
	d = smin(d, smin(cap(p, vec3(-.46, -.08, .14), vec3(-.50, -.44, .20), .175, .110), cap(p, vec3(-.50, -.44, .20), vec3(-.94, -.50, .20), .095, .070), .05), .07); d = smin(d, smin(cap(p, vec3(-.50, -.04, -.14), vec3(-.78, -.30, -.18), .165, .100), cap(p, vec3(-.78, -.30, -.18), vec3(-1.14, -.22, -.18), .090, .065), .05), .07);
	d = smin(d, bez(p, vec3(-.60, .06, 0), vec3(-.92, .10, .02), vec3(-1.12, .42, .04), .085, .150, t), .06); d = smin(d, cap(p, vec3(-1.10, .38, .04), vec3(-1.14, .64, .04), .140, .010), .06);
	float n = fbm(vec3(p.x * 4. + p.y * 3., p.y * 9. - p.x * 2., p.z * 7.)); d -= .11 * (n - .5); for (int i = 0; i < 7; i++) { float f = float(i); vec3 o = vec3(-.44 + .17 * f, .14 + .035 * f, .0); d = smin(d, cap(p, o, o + vec3(-.20, .20, .02), .085, .008), .05); } add(h, d * .62, FUR + .2, p);
	float c = min(claws(p, vec3(.92, -.47, .24), vec3(.95, -.28, .05)), claws(p, vec3(1.06, -.20, -.18), vec3(.98, -.10, .05))); c = min(c, min(claws(p, vec3(-.98, -.51, .20), vec3(-.85, -.45, .1)), claws(p, vec3(-1.18, -.21, -.18), vec3(-.9, -.35, .1)))); add(h, c * .9, BONE + .2, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { beast(m, q, p, a); if (m > FUR && m < FUR + .4) { float v = fbm(vec3(p.x * 4. + p.y * 3., p.y * 11. - p.x * 2., p.z * 9.)); a.c = mix(vec3(.04, .036, .046), vec3(.20, .185, .19), v); a.rough = .8; a.metal = 0.; } if (m > BONE && m < BONE + .4) { a.c = vec3(.8, .74, .62); a.rough = .3; a.metal = 0.; } }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(.10, -.95); float v = .45 + fbm(vec3(length(k) * 9., atan(k.x, k.y), 3.)); c += (HUE * 1.3 + .08) * v * swipe(k, 1.50, -1.45, .55, .70); c += vec3(1.1, .8, .45) * swipe(k, 1.48, -1.3, .30, .09); }
