//use abilities/greenman.glsl
//use leaf.glsl
// Cut down to a stump, and up again.
#define VIEW vec3(.20, .24, .0)
#define SHIFT vec2(.0, -.08)
#define ZOOM .84
Hit map(vec3 p) {
	Hit h = none(); float a = atan(p.x, p.z), r = length(p.xz); float R = .50 + .26 * sst(-.35, -.95, p.y) * (.6 + .5 * sin(a * 5. + 1.)) + .030 * sin(a * 11. + 2. * sin(p.y * 3.)); float top = -.16 + .05 * sin(p.x * 8.) + .10 * sst(.25, .5, p.x); add(h, max((r - R) * .8, p.y - top) * .6, BARK, p * 1.6); add(h, max((r - R + .06) * .8, p.y - top - .012) * .6, WOOD, p); 
	float t; add(h, bez(p, vec3(.0, -.2, .05), vec3(-.10, .30, .15), vec3(.06, .78, .05), .075, .042, t), HERB, p); add(h, bez(p, vec3(.0, .18, .10), vec3(.20, .36, .15), vec3(.40, .40, .12), .040, .024, t), HERB, p); add(h, bez(p, vec3(-.03, .05, .10), vec3(-.25, .22, .18), vec3(-.42, .22, .16), .038, .022, t), HERB, p);
	for (int i = 0; i < 4; i++) { vec3 o = i == 0 ? vec3(.40, .40, .12) : i == 1 ? vec3(-.42, .22, .16) : i == 2 ? vec3(.06, .76, .05) : vec3(.05, .76, .05); float an = i == 0 ? .35 : i == 1 ? 2.75 : i == 2 ? .95 : 2.25, l = i < 2 ? .30 : .27; vec3 q = p - o; q.xy = rot(-an) * q.xy; q.yz = rot(-1.05 * (an > 1.57 ? -1. : 1.)) * q.yz; add(h, leaf(q - vec3(l, 0, 0), l, l * .55) * .8, HERB + .2, q); }
	add(h, (p.y + .86 - .10 * (fbm(p * 4.) - .5) - .10 * sst(1.2, .4, r)) * .6, HIDE, p * 2.); for (int i = 0; i < 3; i++) { float f = float(i); vec3 k = p - (i == 0 ? vec3(-.90, -.72, .45) : i == 1 ? vec3(.86, -.70, .50) : vec3(.30, -.74, .85)); k.xz = rot(f * 2. + .5) * k.xz; k.yz = rot(1.15) * k.yz; add(h, autumn(k / .42, .2) * .42 * .8, LEAF + fract(f * .37 + .3), k / .42); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	wood(m, q, p, a); if (m == HERB) { a.c = vec3(.30, .52, .09); a.glow = vec3(.08, .16, .02); } if (m > HERB && m < HERB + .4) { float v = min(abs(q.z), abs(fract(q.x * 14. - abs(q.z) * 9.) - .5) * .06); a.c = mix(vec3(.34, .66, .10), vec3(.66, .90, .30), sst(.020, .006, v)); a.glow = a.c * .22; a.rough = .4; a.metal = 0.; a.bump = 0.; }
	if (m == WOOD) { float r = length(p.xz - vec2(.04, .0)); a.c = mix(vec3(.80, .52, .24), vec3(.46, .24, .10), sst(.25, .5, abs(fract(r * 13. + .6 * fbm(p * 5.)) - .5))); a.glow = (HUE + vec3(.1, .3, .0)) * .7 * sst(.34, .0, length(p.xz)); a.bump = 0.; } if (m == HIDE) { a.rough = .95; }
}
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(.0, .35); float r = length(k); c += (vec3(.35, .75, .12) * .30 + HUE * .08) * exp(-r * r * 2.6); }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 16; i++) { float f = float(i); vec2 o = vec2(1.7 * (hash(vec3(f, 1., 6.)) - .5), -.25 + 1.3 * hash(vec3(f, 2., 6.))); float r = .012 + .018 * hash(vec3(f, 3., 6.)); c += vec3(1.2, 1.3, .45) * sst(r, r * .3, length(u - o)) + vec3(.35, .45, .08) * .5 * exp(-dot(u - o, u - o) * 260.); } }
