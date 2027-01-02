//use abilities/greenman.glsl
// A fist the size of a log, coming straight down.
#define VIEW vec3(-.26, .10, -.16)
#define SHIFT vec2(.02, .0)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.02, -.06, .05); float d = box(q - vec3(.0, .10, -.10), vec3(.46, .34, .26), .16);                 // the palm, toward you, knuckles at the bottom
	d = smin(d, cap(q, vec3(.02, .36, -.06), vec3(.06, 1.45, -.10), .285, .40), .12); float ar = atan(q.x - .05, q.z), g = fbm(vec3(ar * 1.6, q.y * 1.2, 2.)); d += .05 * (abs(fract(g * 5.) - .5) - .25) * sst(.2, .5, q.y); add(h, d * .7, BARK, q * 1.8);
	for (int i = 0; i < 4; i++) { float f = float(i), x = -.375 + .250 * f, l = .02 * sin(f * 2.1 + .5); float s = cap(q, vec3(x, -.34 - l, -.10), vec3(x, -.34 - l, .15), .140, .138); s = smin(s, cap(q, vec3(x, -.32 - l, .19), vec3(x * .98, .02, .24), .132, .112), .04); s -= .012 * sin(q.y * 30. + f * 2.) * sst(-.3, .0, q.y); add(h, s * .8, BARK, q.yxz * 1.8 + f * 2.); }
	float t; add(h, cap(q, vec3(-.50, .34, .10), vec3(-.36, .14, .37), .150, .135) * .8, BARK, q * 1.8 + 5.); add(h, cap(q, vec3(-.36, .14, .37), vec3(.06, .01, .44), .130, .105) * .8, BARK, q.yxz * 1.8 + 7.);           // the thumb across them
	float w = q.y - .62 - .16 * sin(ar + 1.); add(h, (length(vec2((fract(w / .36 + .5) - .5) * .36, cap(q, vec3(.02, .36, -.06), vec3(.06, 1.45, -.10), .285, .40) - .01)) - .050) * .5 + 9. * step(q.y, .42), VINE, q);
	for (int i = 0; i < 2; i++) { float f = float(i); vec3 k = p - (i == 0 ? vec3(-.30, .72, .34) : vec3(.42, .84, .26)); k.xy = rot(i == 0 ? -2.0 : 2.4) * k.xy; k.yz = rot(-.2) * k.yz; add(h, autumn(k / .46, .25) * .46 * .8, LEAF + .15 + .5 * f, k / .46); }
	vec2 o = p.xz - vec2(0, .1); float r = length(o), a = atan(o.x, o.y), cr = abs(sin(a * 3.5 + 1.2 * sin(r * 6.))) * r * .30; float e = p.y + .62 - .05 * (fbm(p * 4.) - .5) - .16 * sst(.25, .0, abs(r - .98)) * (.5 + fbm(vec3(a * 3., 1., 1.))); e = max(e, -max(cr - .045 * sst(1.6, .2, r), -p.y - .93)); add(h, e * .5, STONE, p * 1.5); add(h, p.y + .84, MAGIC, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { wood(m, q, p, a); if (m == BARK) { a.c = a.c * 2.1 + .01; } if (m == STONE) { a.c *= vec3(.52, .40, .30); a.glow = HUE * .22 * sst(1.1, .1, length(p.xz)); } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 7; i++) { float f = float(i), x = -.95 + .32 * f; c += (HUE * .5) * streak(u, vec2(x, -.2 + .2 * sin(f * 4.)), vec2(x + .1, 1.5), .05); } }
void before(vec2 u, inout vec3 c) {
	vec2 k = (u - vec2(0, -.64)) * vec2(1., 4.0); float r = length(k); c += (HUE * 1.3 + .15) * sst(.10, .0, abs(r - 1.10)) * sst(.35, -.3, k.y); vec2 e = u - vec2(.0, -.66); c += (HUE * 1.2 + .35) * .9 * burst(e * vec2(.7, 1.3), 15., .60, .30) * sst(.0, -.14, e.y) * .6 + HUE * .55 * exp(-dot(e * vec2(1., 2.6), e * vec2(1., 2.6)) * 5.);
	for (int i = 0; i < 12; i++) { float f = float(i), s = f < 5.5 ? -1. : 1.; vec2 o = vec2(s * (.62 + .36 * hash(vec3(f, 4., 8.))), -.55 + .62 * hash(vec3(f, 1., 8.))); float q = .035 + .045 * hash(vec3(f, 2., 8.)); float t = tri2(rot(f * 1.7) * (u - o), vec2(-q, -q), vec2(q * 1.2, -q * .6), vec2(0, q * 1.3)); c = mix(c, vec3(.02), sst(.022, .004, t) * .8); c = mix(c, vec3(.20, .14, .09) * (.8 + hash(vec3(f, 3., 8.))), sst(.006, -.008, t)); }
}
