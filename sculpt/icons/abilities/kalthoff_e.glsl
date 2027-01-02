//use abilities/kalthoff.glsl
// Two kilos of the coarse sort, and a short fuse.
#define VIEW vec3(.34, .36, .36)
#define SHIFT vec2(.02, -.13)
#define ZOOM .99
Hit map(vec3 p) {
	Hit h = none(); float y = p.y, R = .60 - .30 * y * y, a = atan(p.x, p.z), n = 15., g = abs(fract(a * n / 6.2832) - .5) * 2.; float r = length(p.xz); add(h, max(r - R + .022 * sst(.86, 1., g), abs(y) - .72) * .85, WOOD, vec3(a * 4., y, r)); add(h, max(r - R + .075, abs(y) - .64), WOOD + .2, p); float lid = max(abs(r - R + .04) - .045, abs(abs(y) - .72) - .03); add(h, lid * .85, WOOD + .2, p);
	for (int i = 0; i < 2; i++) { float s = float(i) * .36 + .25; add(h, max(abs(r - R) - .030, abs(abs(y) - s) - .060) * .85, IRON, p); } vec3 z = vec3(fract(a * 4. / 6.2832 * 1.) - .5, 0, 0); float t; add(h, cyl(p - vec3(0, .68, 0), .085, .06, .02), STEEL, p); add(h, bez(p, vec3(0, .70, 0), vec3(-.02, 1.02, .02), vec3(.26, 1.02, .10), .038, .030, t), ROPE, p * 2.); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == WOOD) { a.c = mix(vec3(.17, .070, .025), vec3(.46, .22, .085), fbm(vec3(floor(q.x * 15. / 25.13) * 3.1 + q.x * 2., q.y * 1.6, q.x * 5.))); a.c *= .8 + .35 * hash(vec3(floor(q.x / 4. * 15. / 6.2832), 2., 1.)); a.rough = .6; } if (m > WOOD && m < WOOD + .4) { a.c = vec3(.24, .12, .055) * (.7 + .6 * fbm(p * vec3(9., 2., 3.))); a.rough = .7; a.metal = 0.; } if (m == ROPE) { a.c = mix(a.c, vec3(.06, .04, .03), sst(.12, .24, p.x)); } a.glow += vec3(.9, .42, .08) * .22 * sst(.75, .1, length(p - vec3(.30, 1.05, .12))); }
const vec2 LIT = vec2(.52, .74);
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 4; i++) { float f = float(i); vec2 o = vec2(.10 - .17 * f + .1, -.66 + .42 * f); c += (HUE + .1) * (.8 - .1 * f) * streak(u, o, o + vec2(-.95, -.55), .085); } }
void before(vec2 u, inout vec3 c) { vec2 k = u - LIT; c += vec3(1.0, .55, .15) * .8 * exp(-dot(k, k) * 14.) + vec3(1.5, 1.1, .55) * burst(rot(.25) * k, 11., .40, .07) + vec3(1.6) * burst(rot(.6) * k, 6., .18, .06); for (int i = 0; i < 12; i++) { float f = float(i), a = 6.28 * hash(vec3(f, 1., 3.)), R = .22 + .32 * hash(vec3(f, 2., 3.)); c += vec3(1.6, .9, .3) * sst(.030, .006, length(k - R * vec2(sin(a), cos(a)))); } }
