//use abilities/osman.glsl
// The horse-tail standard, as it stands in the game: a moon with a skull in its arms, over the heads of those it called before.
#define VIEW vec3(-.20, .08, .05)
#define SHIFT vec2(-.12, .0)
#define ZOOM .86
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(-.46, -.06, 0); add(h, cap(q, vec3(0, -1.6, 0), vec3(0, .72, 0), .060, .055), WOOD, q); add(h, length(q - vec3(0, .80, 0)) - .125, GOLD, q); add(h, cyl(q - vec3(0, .66, 0), .095, .035, .02), GOLD, q); vec2 c = q.xy - vec2(0, 1.10); float cr = max(length(c) - .215, -(length(c - vec2(0, .075)) - .170)); add(h, ext(cr, q.z, .030, .015) * .8, GOLD, q);
	vec3 f = fan(q, 6.); float t; add(h, (bez(f, vec3(0, .64, .05), vec3(0, .60, .24), vec3(.0, -.02, .15), .060, .050, t) + .012 * sin(f.x * 90.)) * .7, HIDE, f * 2.);          // horse tails
	float x = q.x - .05, wave = .10 * sin(x * 4.4 + 1. + .4 * q.y) * sst(0., .5, x); vec2 k = vec2(x, q.y - .12 + .08 * x - .03 * sin(x * 5.)); float fl = box2(k - vec2(.72, 0), vec2(.72, .50), .02); fl = max(fl, -tri2(k, vec2(1.60, .26), vec2(1.60, -.26), vec2(1.02, 0.))); fl = max(fl, -(length((k - vec2(1.08, -.50)) * vec2(1., .6)) - .06)); fl = max(fl, -(length((k - vec2(.52, -.52)) * vec2(1., .5)) - .06)); add(h, ext(fl, p.z - wave, .022, .01) * .6, CLOTH, vec3(k, -fl));
	add(h, (p.y + 1.02 - .30 * exp(-length(p.xz - vec2(-.1, .1)) * 1.6) - .16 * (fbm(p * 4.) - .5)) * .6, HIDE + .2, p * 2.);
	for (int i = 0; i < 3; i++) { vec3 o = i == 0 ? vec3(-.02, -.62, .48) : i == 1 ? vec3(.66, -.70, .30) : vec3(-.82, -.66, .30); float s = i == 0 ? 2.7 : 3.1; vec3 b = p - o; b.xz = rot(i == 0 ? .25 : i == 1 ? -.35 : .5) * b.xz; b.xy = rot(i == 1 ? -.2 : .12) * b.xy; add(h, skull(b * s) / s, BONE, b * s); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	dead(m, q, p, a); if (m == BONE) { sockets(q, a); }
	if (m == CLOTH) {
		vec2 c = q.xy - vec2(.56, 0), s = c - vec2(.05, .015); float moon = max(length(c) - .310, -(length(c - vec2(.075, .02)) - .245)); float head = min(length((s - vec2(0, .03)) * vec2(1., 1.05)) - .120, box2(s + vec2(0, .10), vec2(.065, .060), .02)), eye = min(length(vec2(abs(s.x) - .050, s.y - .01)) - .034, length((s + vec2(0, .055)) * vec2(1.4, 1.)) - .018);
		float e = q.z, gilt = max(sst(.012, -.006, moon), sst(.018, .008, abs(e - .085))); a.c = mix(vec3(.50, .022, .02) * (.75 + .5 * fbm(p * 5.)), vec3(.03, .13, .30), sst(.085, .075, e)); a.c = mix(a.c, vec3(.95, .68, .25), gilt); a.c = mix(a.c, vec3(.88, .80, .62), sst(.008, -.008, head)); a.c = mix(a.c, vec3(.03, .02, .04), sst(.008, -.006, eye)); a.glow = HUE * 1.2 * sst(.0, -.02, eye) * step(.0, s.y + .03);
	}
	if (m == HIDE) { a.c = vec3(.16, .05, .03) * (.6 + 1.2 * noise(vec3(q.x * 40., q.y * 2., q.z * 40.))) * 1.6; } if (m > HIDE && m < HIDE + .4) { a.rough = .95; }
}
void behind(vec2 u, inout vec3 c) { vec2 f = fire((u - vec2(.08, -.92)), 1.0, 1.25, 4.); c = mix(c, ghost(HUE, f.x * .5), f.y * .8); }
