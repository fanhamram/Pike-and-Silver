// A heart plated in steel. Arrows stay in it, and he will feel them later.
#define VIEW vec3(-.22, .10, .06)
#define SHIFT vec2(.02, -.06)
#define ZOOM .98
float heart(vec3 p, float fat) { float d = heart2(vec2(p.x, p.y + .78) / 1.28) * 1.28; return length(vec2(max(d + .34, 0.), p.z * 1.05)) - .34 - fat; }
void arrow(inout Hit h, vec3 p, vec3 at, float lean, float back, float feather) {
	vec3 a = p - at; a.xy = rot(lean) * a.xy; a.yz = rot(back) * a.yz; add(h, cap(a, vec3(0, -.05, 0), vec3(0, .74, 0), .030, .028), WOOD, a); vec3 v = fan(a - vec3(0, .62, 0), 3.); add(h, max(max(abs(v.x) - .014, abs(v.y) - .17), v.z - .125 + .22 * max(v.y, 0.)) * .7, feather, v);
}
Hit map(vec3 p) {
	Hit h = none(); float d = heart(p, 0.), seam = min(abs(p.x - .03 * sin(p.y * 2.)), abs(p.y - .12 + .25 * p.x * p.x)); d = smax(d, -(length(vec2(seam, d)) - .016), .02); add(h, d * .8, STEEL, p);
	float o = heart2(vec2(p.x, p.y + .78) / 1.28) * 1.28; add(h, max(heart(p, .035), -(o + .085)) * .8, GOLD, p); add(h, max(heart(p, .030), abs(p.y - .12 + .25 * p.x * p.x) - .060) * .8, GOLD, p);                                 // bound round the edge and across
	vec3 r = vec3(mod(p.x + .11, .22) - .11, p.y - .12 + .25 * p.x * p.x, p.z); float z = sqrt(max(.1156 - pow(max(o + .34, 0.), 2.), 0.)) / 1.05 + .035; add(h, max(length(vec3(r.xy, p.z - z)) - .028, o + .09) * .5, GOLD, p);
	arrow(h, p, vec3(-.36, .34, .22), -.60, -.75, CLOTH); arrow(h, p, vec3(.30, -.10, .26), .95, -.60, LINEN); arrow(h, p, vec3(.10, .36, .24), .12, -.70, CLOTH); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float c = min(length(p.xy - vec2(-.36, .34)), min(length(p.xy - vec2(.30, -.10)), length(p.xy - vec2(.10, .36)))); a.glow = HUE * .9 * sst(.16, .03, c); } }
