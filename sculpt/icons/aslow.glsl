#define VIEW vec3(-.34, .12, .12)
#define HUE vec3(.30, .72, 1.)
#define SHIFT vec2(0, -.04)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.06, 0); vec3 f = fanz(q, 6.); float d = cap(f, vec3(0, 0, 0), vec3(0, .62, 0), .085, .060); vec3 k = vec3(abs(f.x), f.yz);
	d = min(d, cap(k, vec3(0, .24, 0), vec3(.16, .40, 0), .050, .026)); d = min(d, cap(k, vec3(0, .42, 0), vec3(.14, .57, 0), .044, .022)); float hx = max(fanz(vec3(q.xy * mat2(vec2(.866, .5), vec2(-.5, .866)), q.z), 6.).y - .20, abs(q.z) - .115 + .25 * length(q.xy)); d = min(d, hx); add(h, d * .9, ICE, q);    // a snowflake that does not melt
	add(h, max(abs(length(q.xy) - .76) - .070, abs(q.z) - .060 + .4 * abs(length(q.xy) - .76)) * .8, STEEL, vec3(atan(q.x, q.y), length(q.xy), q.z)); vec3 g = fanz(vec3(q.xy * mat2(vec2(.866, .5), vec2(-.5, .866)), q.z), 6.); add(h, ell(g - vec3(0, .76, .05), vec3(.075, .075, .055)), BLUE, g);
	add(h, torz(p - vec3(0, .84, 0), .085, .038), STEEL, p); vec3 c = p; c.x = abs(c.x); for (int i = 0; i < 7; i++) { float s = float(i); vec3 l = c - vec3(.07 + .135 * s, .93 + .045 * s, 0); l.xy = rot(-.32) * l.xy; l.yz = rot(float(i % 2) * 1.57 + .5) * l.yz; l.x -= clamp(l.x, -.04, .04); add(h, torz(l, .050, .022), STEEL, l); }
	for (int i = 0; i < 5; i++) { float x = -.42 + .21 * float(i); vec3 s = p - vec3(x, -.06 - sqrt(.68 - x * x) + .03, .0); float l = .18 + .11 * fract(float(i) * .62 + .3); add(h, cap(s, vec3(0), vec3(0, -l, 0), .052, .004), ICE, s); }   // icicles
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BLUE) { a.c = vec3(.03, .22, .60); a.rough = .08; a.glow = vec3(.01, .10, .30); a.bump = 0.; } if (m == STEEL) { float w = sst(.50, .66, fbm(p * 4.) + .25 * n.y); a.c = mix(a.c, vec3(.80, .92, 1.), w); a.metal *= 1. - w; a.rough = mix(a.rough, .8, w); } }
vec4 haze(vec3 p) { vec3 k = p * 6.; vec3 i = floor(k); vec3 f = fract(k) - .5 - (vec3(hash(i), hash(i + 5.), hash(i + 9.)) - .5) * .6; float v = fbm(p * 2.4 + 1.); return vec4(vec3(.62, .88, 1.), 22. * step(.955, hash(i + 2.)) * exp(-dot(f, f) * 90.) + .9 * sst(.48, .8, v) * sst(1.2, .4, length(p)) * step(p.z, -.05)); }
