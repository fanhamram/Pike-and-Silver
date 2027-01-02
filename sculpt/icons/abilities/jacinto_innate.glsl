// Nothing done in front of him goes unseen.
#define VIEW vec3(.12, .06, .0)
#define SHIFT vec2(.0, -.06)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); vec2 A = vec2(0, .96), B = vec2(-.94, -.66), C = vec2(.94, -.66); float t = tri2(p.xy, A, B, C); add(h, ext(abs(t + .10) - .085, p.z, .085, .035) * .85, GOLD, p); add(h, ext(abs(t + .10) - .030, p.z - .05, .060, .02) * .85, BLUE, p); add(h, ext(t + .12, p.z + .07, .03, .01), HIDE, p);
	vec3 e = p - vec3(0, -.17, -.10); vec3 m = vec3(e.x, abs(e.y), e.z); float lid = length(vec3(e.x, m.y + .44, e.z * .9)) - .72; float ball = length(e) - .365; float skin = smax(ell(e, vec3(.60, .38, .34)), -(length(vec2(e.x, m.y + .37)) - .545), .03); add(h, ball, LINEN, e); add(h, skin * .7, GOLD + .2, e); for (int i = 0; i < 3; i++) { float s = e.y > 0. ? 1. : -1.; vec2 k = e.xy; float d = abs(length(vec2(k.x, m.y + .37)) - .575 - .0) ; add(h, max(length(vec2(d, e.z - .30 + .55 * e.x * e.x)) - .030, abs(k.x) - .47) * .7, GOLD, e); }
	vec3 w = p - vec3(0, .32, .0); add(h, bez(w, vec3(-.30, -.02, .12), vec3(0, .16, .16), vec3(.30, -.02, .12), .040, .040, t) * .9, GOLD, w); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == LINEN) { float r = length(q.xy - vec2(.0, .0)); float an = atan(q.x, q.y); vec3 iris = mix(HUE * 1.3, HUE * .35, abs(sin(an * 13.)) * .5 + sst(.08, .19, r) * .3); a.c = mix(vec3(.90, .86, .84), vec3(.75, .45, .45), .5 * sst(.24, .36, r)); a.rough = .12; a.bump = 0.; if (r < .20) { a.c = iris * .4; a.glow = iris * 1.1; } if (r < .085) { a.c = vec3(.01); a.glow = vec3(0.); } a.c *= mix(.2, 1., sst(.0, .015, abs(r - .20))); a.glow += vec3(1.5) * sst(.050, .03, length(q.xy - vec2(-.09, .10))); }
	if (m > GOLD && m < GOLD + .4) { a.c = vec3(.40, .22, .10); a.metal = .6; a.rough = .4; } if (m == HIDE) { a.c = vec3(.05, .025, .08); a.glow = HUE * .10; } if (m == GOLD) { a.glow = vec3(.10, .05, .01); }
}
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(0, -.10); float r = length(k), a = atan(k.x, k.y), v = abs(fract(a * 22. / 6.2832) - .5) * 2., l = .80 + .34 * abs(fract(a * 11. / 6.2832) - .5) * 2.; c += (vec3(1., .74, .32) * .9 + HUE * .2) * sst(.35, .75, v) * sst(l + .35, l - .3, r); }
