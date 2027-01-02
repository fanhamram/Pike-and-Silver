// His leaves: a maple's, the stalk at (0,0) and about 1 long, lying flat and facing you.
float leaf2(vec2 p) { p.x = abs(p.x); float d = 1e3; for (int i = 0; i < 3; i++) { float a = i == 0 ? 0. : i == 1 ? .80 : 1.65, l = i == 0 ? 1. : i == 1 ? .82 : .50, w = i == 0 ? .20 : i == 1 ? .17 : .12; vec2 q = rot(a) * p; d = min(d, edge(q.x, q.y - l * .46, w, l * .54)); q.x = abs(q.x); vec2 b = rot(.62) * (q - vec2(.0, l * .44)); d = min(d, edge(b.x, b.y - l * .15, .055, l * .20)); } return smin(d, length(p - vec2(0, .24)) - .16, .05); }
float autumn(vec3 p, float fold) { float z = p.z - fold * abs(p.x) + .30 * p.y * p.y - .016 * cos(atan(p.x, p.y) * 14.); return max(leaf2(p.xy), abs(z) - .016) * .6; }
float veins(vec2 p) { p.x = abs(p.x); float d = p.x; for (int i = 0; i < 2; i++) { vec2 q = rot(i == 0 ? .80 : 1.65) * p; d = min(d, abs(q.x) + 9. * step(q.y, 0.)); } return d; }
const float LEAF = 40., BARK = 30., VINE = 31.;      // LEAF + 0 to 1 goes from yellow to red
void wood(float m, vec3 q, vec3 p, inout Mat a) {
	if (m >= LEAF - .01) { float k = m - LEAF; vec3 c = mix(vec3(1., .60, .06), mix(vec3(.92, .28, .03), vec3(.62, .05, .03), sst(.5, 1., k)), sst(.0, .5, k)); c = mix(c, c * vec3(1.15, 1.5, 1.2), sst(.35, .05, length(q.xy - vec2(0, .3)))); a.c = c * (.75 + .5 * fbm(q * 5.)); a.c = mix(a.c, a.c * 1.5 + vec3(.10, .07, .0), sst(.022, .008, veins(q.xy))); a.rough = .5; a.metal = 0.; a.glow = a.c * .10; }
	if (m == BARK) { float v = abs(fract(fbm(q * vec3(3.4, 1.1, 3.4)) * 6.) - .5) * 2.; a.c = mix(vec3(.10, .055, .035), vec3(.42, .25, .13), v); a.rough = .85; a.bump = .012; a.metal = 0.; }
	if (m == VINE) { a.c = mix(vec3(.16, .085, .04), vec3(.40, .26, .10), fbm(q * vec3(9., 2., 9.))); a.rough = .6; a.metal = 0.; a.bump = .005; }
}
