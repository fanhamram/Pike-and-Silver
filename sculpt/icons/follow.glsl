#define VIEW vec3(.28, .08, -.74)
const vec3 SPELL = vec3(.50, .26, 1.);
float rune(vec2 p) { float d = 1e3; p.y = mod(p.y + .05, .30) - .15; d = min(d, seg2(p, vec2(0, -.09), vec2(0, .09))); d = min(d, seg2(p, vec2(0, .05), vec2(.05, .0))); d = min(d, seg2(p, vec2(0, -.02), vec2(-.05, .05))); return d; }
Hit map(vec3 p) {
	Hit h = none(); float w = .165 - .03 * sst(-.2, .7, p.y) - .135 * sst(.70, 1.12, p.y); vec3 q = p;
	float b = max(edge(p.x, p.z, max(w, .01), .065), max(p.y - 1.10, -p.y - .34)) * .7; add(h, b, STEEL, p);
	add(h, box(p - vec3(0, -.40, 0), vec3(.42, .060, .085), .04), GOLD, p.yxz); vec3 e = vec3(abs(p.x), p.yz) - vec3(.43, -.36, 0); add(h, cap(e, vec3(0), vec3(.05, .12, 0), .075, .05), GOLD, p);
	add(h, ell(p - vec3(0, -.40, .07), vec3(.095, .095, .07)), MAGIC, p); add(h, cyl(p - vec3(0, -.68, 0), .072 + .010 * sin(p.y * 60.), .24, .02) * .8, BLUE, p); add(h, length(p - vec3(0, -.97, 0)) - .115, GOLD, p); add(h, ell(p - vec3(0, -.97, .09), vec3(.06, .06, .05)), MAGIC, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { a.c = SPELL * .3; a.glow = SPELL * .7; a.rough = .1; } if (m == STEEL) { float r = rune(p.xy) + 1e3 * step(.78, p.y) + 1e3 * step(p.y, -.3); a.glow += SPELL * (1.05 * sst(.022, .010, r) + .22 * exp(-r * 16.)) ; a.c *= mix(.62, .10, sst(.060, .022, r)); a.rough = mix(a.rough, .6, sst(.05, .02, r)); } }
vec4 haze(vec3 p) { float r = length(p.xz * vec2(1., 1.)), v = fbm(vec3(rot(p.y * 5.) * p.xz * 4., p.y * 2.) + 4.); return vec4(SPELL * vec3(.9, .7, 1.), 2.2 * sst(.40, .15, r) * sst(.48, .72, v) * sst(-.3, .1, p.y) * sst(1.25, .8, p.y)); }
