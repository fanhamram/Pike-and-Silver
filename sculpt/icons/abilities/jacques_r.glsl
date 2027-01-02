// The ball that the devil loaded: it has his horns and his grin, and it follows you.
#define VIEW vec3(-.30, .10, .10)
#define SHIFT vec2(.08, -.16)
#define ZOOM 1.06
Hit map(vec3 p) {
	Hit h = none(); vec3 q = vec3(abs(p.x), p.yz); float d = length(p) - .56 - .02 * (fbm(p * 5.) - .5);
	d = smin(d, cap(q, vec3(.05, .07, .55), vec3(.36, .27, .42), .065, .075), .09);                                               // scowling brow
	vec3 e = q - vec3(.215, .045, .52); e.xy = rot(-.48) * e.xy; d = smax(d, -ell(e, vec3(.150, .075, .20)), .03);
	vec2 g = q.xy - vec2(0, .02); float grin = max(abs(length(g - vec2(0, .22)) - .50 - .02) - .085 * sst(.44, .18, q.x), g.y + .12); d = smax(d, -max(grin, -(p.z - .30)), .02);
	add(h, d * .8, LEAD, p); vec3 t = vec3(mod(p.x + .055, .11) - .055, p.yz); float ty = -.285 + .72 * p.x * p.x; add(h, max(ell(t - vec3(0, ty + .045, .46 - .5 * p.x * p.x), vec3(.050, .075, .05)), abs(p.x) - .32) * .7, BONE, p); add(h, max(ell(t - vec3(.0, ty - .060, .46 - .5 * p.x * p.x), vec3(.050, .070, .05)), abs(p.x) - .30) * .7, BONE, p);
	add(h, length(p - vec3(0, 0, .02)) - .46, MAGIC, p); float k; float horn = bez(q, vec3(.33, .36, .12), vec3(.74, .48, .12), vec3(.56, 1.02, .22), .155, .010, k); horn += .012 * sin(k * 46.); add(h, horn * .8, IRON, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { a.c = vec3(.1); a.glow = HUE * 1.9 + .35; } if (m == IRON) { a.c = vec3(.10, .085, .10) * (1. + fbm(p * 6.)); a.metal = .2; a.rough = .35; } if (m == BONE) { a.glow = HUE * .12; } }
void behind(vec2 u, inout vec3 c) { vec2 k = rot(.55) * (u - vec2(.02, .0)); k.y += .20; vec2 f = fire(k, .60, 2.0, 5.), g = fire(k * vec2(1.2, 1.2), .60, 1.8, 9.); c = mix(c, ghost(HUE, f.x * .8), f.y); c = mix(c, ghost(HUE, .2 + .7 * g.x), g.y * .85); }
