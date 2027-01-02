// Both at once.
#define VIEW vec3(-.62, .22, .80)
#define SHIFT vec2(-.24, -.22)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); for (int i = 0; i < 2; i++) { float s = float(i) * 2. - 1.; vec3 b = p - vec3(.165 * s, 0, 0); float R = .150 + .030 * sst(.28, .34, b.y) * step(b.y, .50); float oct = max(abs(b.x), abs(b.z)) , oc2 = (abs(b.x) + abs(b.z)) * .7071; float d = max(mix(length(b.xz), max(oct, oc2), .8) - R, b.y - .50); d = max(d, -(length(b.xz) - .092)); add(h, max(d, -b.y - 2.) * .8, IRON, b); add(h, max(abs(length(b.xz) - .118) - .020, abs(b.y - .50) - .018) * .8, STEEL, b); add(h, max(length(b.xz) - .091, b.y - .30), HIDE, b); }
	for (int i = 0; i < 3; i++) { float y = .10 - .55 * float(i); add(h, box(p - vec3(0, y, 0), vec3(.345, .055, .185), .06), GOLD, p); } add(h, box(p - vec3(0, -1.05, -.20), vec3(.22, .98, .16), .10), WOOD, p); add(h, cap(p, vec3(0, .42, .17), vec3(0, .42, .25), .035, .022), GOLD, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == HIDE) { a.c = vec3(.02); a.glow = vec3(2., 1., .35); } if (m == IRON) { a.c *= .8; a.glow = vec3(.9, .35, .1) * sst(.15, .50, p.y) * .6; } if (m == WOOD) { float r = length(fract(p.xy * vec2(2.6, 1.8) + .3) - .5); a.c = mix(a.c * .6, vec3(.9, .6, .2), sst(.05, .02, abs(r - .28)) * step(.2, n.z)); } }
void before(vec2 u, inout vec3 c) {
	for (int i = 0; i < 2; i++) { vec2 o = i == 0 ? vec2(.27, .44) : vec2(.45, .25), d = normalize(vec2(.76, .66)); vec2 k = u - o; vec2 r = vec2(dot(k, vec2(d.y, -d.x)), dot(k, d)); vec2 f = fire(r + vec2(0, .02), .20, .68, 3. + float(i) * 4.); c = mix(c, mix(flame(.3 + .7 * f.x), HUE * 1.3 + .3, .25), f.y); c += vec3(1.3, .9, .5) * burst(rot(.3) * (k - d * .05), 9., .30, .07) + vec3(.9, .5, .25) * .5 * exp(-dot(k, k) * 16.); vec2 b = o + d * (.66 + .06 * float(i)); float e = length(u - b) - .115; c += (HUE + .3) * streak(u, b, o, .10); c = mix(c, mix(vec3(.10, .10, .13), vec3(.75, .78, .85), sst(.13, -.02, length(u - b - vec2(-.035, .045)))), sst(.012, -.012, e)); c *= mix(1., .2, sst(.022, .008, abs(e - .012))); }
}
