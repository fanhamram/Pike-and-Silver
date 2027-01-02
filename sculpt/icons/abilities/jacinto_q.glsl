// A sword arm pays for what it did.
#define VIEW vec3(.24, .14, -.70)
#define SHIFT vec2(.0, .0)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); float jag = .05 * sin(p.x * 34.) + .03 * sin(p.x * 71. + 1.); float w = .165; vec3 q = p - vec3(0, -.10, 0); add(h, max(edge(q.x, q.z, w, .062), max(-q.y - .40, q.y - .22 - jag)) * .65, STEEL, q); add(h, max(max(abs(q.x) - .035, abs(q.z) - .070), max(-q.y - .38, q.y - .14)) * .7, LEAD, q);
	vec3 t = p - vec3(.20, .34, .05); t.xy = rot(-.50) * t.xy; float w2 = .165 * (1. - sst(.34, .72, t.y)) + .003; add(h, max(edge(t.x, t.z, max(w2, .008), .062), max(-t.y - .0 + .05 * sin(t.x * 34.) + .03 * sin(t.x * 71. + 1.), t.y - .72)) * .62, STEEL, t);
	add(h, box(q - vec3(0, -.45, 0), vec3(.42, .055, .075), .04), GOLD, q.yxz); vec3 e = vec3(abs(q.x) - .43, q.y + .45, q.z); add(h, length(e) - .085, GOLD, e); add(h, cyl(q - vec3(0, -.69, 0), .075 + .009 * sin(q.y * 62.), .20, .02) * .8, CLOTH, q); add(h, length(q - vec3(0, -.94, 0)) - .115, GOLD, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float r = length(p.xy - vec2(.02, .22)); a.glow = HUE * .9 * sst(.30, .02, r); } }
const vec2 HIT = vec2(-.14, .17);
void behind(vec2 u, inout vec3 c) { vec2 b = vec2(.70, -.50); c += (HUE * 1.4 + .25) * streak(u, b, HIT - vec2(.5, -.38), .15) + vec3(1.1) * streak(u, b, HIT, .06); }
void before(vec2 u, inout vec3 c) {
	vec2 k = u - HIT, b = vec2(.70, -.50); c += (HUE * 1.4 + .3) * streak(u, HIT, vec2(-1.3, 1.02), .13) + vec3(1.) * streak(u, HIT, vec2(-.9, .74), .05); c += (HUE + .4) * burst(rot(.2) * k, 11., .46, .07) + vec3(1.4) * burst(rot(.5) * k, 7., .22, .05) + HUE * .5 * exp(-dot(k, k) * 12.);
	float d = length(u - b) - .155; c = mix(c, vec3(.02), sst(.030, .010, d)); vec2 o = (u - b) / .155; float z = sqrt(max(1. - dot(o, o), 0.)), l = clamp(dot(vec3(o, z), normalize(vec3(-.55, .65, .55))), 0., 1.); c = mix(c, vec3(.10, .09, .15) + vec3(.75, .78, .9) * l * l + vec3(1.4) * pow(l, 22.) + HUE * .8 * pow(1. - z, 2.), sst(.008, -.008, d));
	for (int i = 0; i < 9; i++) { float f = float(i), a = f * .7 + .3; vec2 q = HIT + vec2(sin(a), cos(a)) * (.34 + .34 * hash(vec3(f, 1., 1.))); float s = .022 + .030 * hash(vec3(f, 2., 1.)); c = mix(c, vec3(.75, .78, .88) * (.5 + .7 * hash(vec3(f, 3., 1.))), sst(.006, -.006, tri2(rot(f * 2.) * (u - q), vec2(-s, -s), vec2(s, -.4 * s), vec2(0, 1.6 * s)))); }
}
