//use abilities/piper.glsl
// The third hand, with his sword in it: arms that slope toward the point and end in four rings.
#define VIEW vec3(-.30, .12, .62)
#define SHIFT vec2(-.06, -.10)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); float w = .165 - .05 * sst(.2, 1.5, p.y); float tip = sst(1.35, 1.62, p.y); w *= 1. - tip; add(h, max(edge(p.x, p.z, w + .002, .045), max(-p.y + .22, p.y - 1.62)) * .8, STEEL, p); vec3 m = vec3(abs(p.x), p.yz);
	add(h, cap(m, vec3(0, .20, 0), vec3(.50, .38, 0), .070, .052) * .9, STEEL, m); for (int i = 0; i < 4; i++) { float a = float(i) * 1.5708 + .78; add(h, torz(m - vec3(.60 + .085 * cos(a), .42 + .085 * sin(a), 0), .055, .026), STEEL, m); } add(h, cap(p, vec3(0, .18, 0), vec3(0, -.62, 0), .070, .060), LEATHER, p); add(h, ell(p - vec3(0, -.70, 0), vec3(.16, .15, .11)), STEEL, p);
	vec3 g = p - vec3(0, -.22, 0); float d = smin(box(g - vec3(-.20, 0, -.10), vec3(.16, .28, .15), .12), cap(g, vec3(-.30, -.10, -.10), vec3(-.55, -.36, -.16), .18, .12), .14); float t;
	for (int i = 0; i < 4; i++) { float y = .24 - .155 * float(i); d = smin(d, cap(g, vec3(-.14, y, .10), vec3(.13, y - .01, .17), .088, .082), .025); d = smin(d, cap(g, vec3(.13, y - .01, .17), vec3(.19, y - .02, -.02), .080, .070), .02); } d = smin(d, bez(g, vec3(-.24, .20, .05), vec3(-.10, .44, .22), vec3(.10, .36, .24), .095, .070, t), .03);
	for (int i = 0; i < 3; i++) { float f = float(i) - 1.; d = smin(d, bez(g, vec3(-.50, -.34 + .04 * f, -.14), vec3(-.78 + .12 * f, -.46 - .10 * f, -.1), vec3(-.86 + .34 * f, -.98 + .12 * abs(f), -.1), .11, .012, t), .08); } add(h, d * .85, MAGIC, g); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { float l = .5 + .5 * n.y * .7 + .35 * n.z; a.c = HUE * .25; a.glow = mix(HUE * HUE * .28, HUE * 1.0 + .10, sst(.25, 1.05, l)) * (.85 + .3 * fbm(q * 5.)); a.rough = .3; } if (m == STEEL && p.y > .2 && abs(p.x) < .16) { a.glow = HUE * .22 * sst(1., .2, p.y); } }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.1, -.1); float r = length(k), a = atan(k.x, k.y); c += HUE * (.55 * exp(-r * r * 2.2) + .30 * sst(.45, .8, fbm(vec3(r * 3. - a * .8, a * 1.6, 2.)))); }
