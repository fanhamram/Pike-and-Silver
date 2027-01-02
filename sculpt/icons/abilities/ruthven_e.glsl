//use abilities/ruthven.glsl
// The glove on its way into somebody's face.
#define VIEW vec3(-.30, .42, .62)
#define ZOOM .96
#define SHIFT vec2(.04, .02)
float finger(vec3 p, vec3 a, float side, float l, float b) { vec3 m = a + vec3(side * .5, .30 * l, .03), e = m + vec3(side * .4, .26 * l * cos(b), -.26 * sin(b)), f = e + vec3(side * .1, .20 * l * cos(b * 1.9), -.20 * sin(b * 1.9)); return smin(smin(cap(p, a, m, .105, .098), cap(p, m, e, .098, .090), .03), cap(p, e, f, .090, .078), .03); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.06, 0); float d = box(q - vec3(0, .02, 0), vec3(.34, .30, .13), .12); d = smin(d, ell(q - vec3(0, -.30, 0), vec3(.27, .22, .15)), .10);
	d = smin(d, finger(q, vec3(-.26, .26, 0), -.16, .80, .9), .03); d = smin(d, finger(q, vec3(-.09, .30, 0), -.05, 1., .5), .03); d = smin(d, finger(q, vec3(.09, .30, 0), .05, 1.02, .8), .03); d = smin(d, finger(q, vec3(.26, .26, 0), .15, .88, .35), .03);
	d = smin(d, cap(q, vec3(.24, -.12, 0), vec3(.50, .10, -.06), .115, .10), .06); d = smin(d, cap(q, vec3(.50, .10, -.06), vec3(.58, .32, -.16), .10, .085), .03); vec3 s = vec3(abs(abs(q.x) - .06) - .06, q.yz); d = smin(d, cap(s, vec3(0, -.20, .135), vec3(.02, .22, .13), .012, .012), .02); add(h, d * .9, PAPER, q);
	float v = -q.y - .36, R = .25 + .46 * v + .10 * v * v, r = length(vec2(q.x, q.z * 1.45)), a = atan(q.x, q.z * 1.45); add(h, max(abs(r - R - .015 * sin(a * 6.)) - .028, abs(v - .29) - .29) * .6, LINEN, vec3(a, v, r - R)); add(h, max(abs(r - R) - .036 - .012 * sin(a * 44.), abs(v - .61) - .055) * .55, GOLD, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == PAPER) { a.c = vec3(.86, .74, .52) * (.9 + .25 * fbm(q * 5.)); a.rough = .5; }
	if (m == LINEN) { float w = sin(q.x * 6.); vec3 g = vec3(1., .62, .14); a.c = vec3(.90, .86, .78); float k = max(sst(.040, .022, abs(q.y - .29 - .12 * w)), max(sst(.034, .022, abs(q.y - .05)), sst(.030, .018, abs(q.y - .52)))); a.c = mix(a.c, g * .85, k); vec2 o = vec2((fract(q.x * 6. / 6.2832 + .25) - .5), q.y - .29); a.c = mix(a.c, vec3(.52, .02, .08), sst(.13, .10, length(o * vec2(1., 1.4)))); if (q.z < -.001) { a.c = vec3(.35, .02, .05); } }
}
void behind(vec2 u, inout vec3 c) { vec2 d = normalize(vec2(-.78, -.66)); for (int i = 0; i < 7; i++) { float f = float(i) - 3., k = hash(vec3(f, 1., 8.)); vec2 o = vec2(d.y, -d.x) * f * .23; c += (HUE * .8 + .05) * streak(u, o + d * (.0 + .3 * k), o + d * (1.3 + .4 * k), .085 - .012 * abs(f)); } }
