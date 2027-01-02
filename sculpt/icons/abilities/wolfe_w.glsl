// Twice the powder, out of a brass mouth.
#define VIEW vec3(-.52, .18, .96)
#define SHIFT vec2(-.28, -.20)
#define ZOOM 1.04
Hit map(vec3 p) {
	Hit h = none(); float y = p.y, R = .135 + .030 * sst(-1.2, .0, -y) * 0. + .215 * pow(sst(-.15, .52, y), 1.8); float r = length(p.xz); float d = max((r - R) * .8, y - .50); d = max(d, -max((r - R + .045) * .8, -y + .05)); add(h, max(d, -y - 1.9) * .85, GOLD, p); add(h, tor(p - vec3(0, .50, 0), .330, .038), GOLD, p); add(h, max(abs(y - .05) - .045, r - R - .030) * .8, GOLD, p); add(h, max(abs(y + .35) - .060, r - .185) * .8, STEEL, p); add(h, max((r - R + .035) * .8, abs(y - .2) - .2), HIDE, p);
	vec3 q = p - vec3(0, -1.0, -.15); add(h, box(q, vec3(.15, .84, .17), .10), WOOD, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == GOLD) { a.glow = vec3(.30, .12, .02) * sst(.0, .5, p.y); a.glow += vec3(1.8, .8, .2) * step(length(p.xz), .30) * step(dot(n.xz, p.xz), 0.) * sst(.0, .5, p.y); } if (m == HIDE) { a.glow = vec3(2., 1.1, .4); } }
void before(vec2 u, inout vec3 c) {
	vec2 o = vec2(.38, .26), d = normalize(vec2(.80, .58)), k = u - o; vec2 r = vec2(dot(k, vec2(d.y, -d.x)), dot(k, d)); float spread = .22 + .55 * max(r.y, 0.); float v = fbm(vec3(r * vec2(3.4, 2.) - vec2(0, 1.), 4.)), b = sst(1.05, .55, abs(r.x) / spread + .6 * (v - .5)) * sst(-.06, .04, r.y) * sst(1.25, .55, r.y + .5 * (v - .5)); c = mix(c, mix(vec3(.30, .22, .18), flame(.35 + .65 * v), sst(.95, .35, r.y)), b * .9);
	vec2 f = fire(r + vec2(0, .04), .36, .95, 6.); c = mix(c, flame(.25 + .75 * f.x), f.y); c += vec3(1.6, 1.2, .7) * burst(rot(.3) * (k - d * .05), 11., .42, .12) + vec3(1.2, .7, .3) * .5 * exp(-dot(k, k) * 12.);
	for (int i = 0; i < 9; i++) { float g = float(i), a = -.50 + .125 * g; vec2 w = d * cos(a) + vec2(d.y, -d.x) * sin(a); vec2 q = o + w * (.50 + .42 * hash(vec3(g, 2., 2.))); c += vec3(1.3, .8, .3) * streak(u, q, q - w * .40, .035); float e = length(u - q) - .045; c = mix(c, mix(vec3(.04), vec3(.7, .7, .75), sst(.05, -.01, length(u - q - vec2(-.014, .018)))), sst(.008, -.008, e)); }
}
