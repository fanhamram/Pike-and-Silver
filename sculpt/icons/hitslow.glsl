#define VIEW vec3(.42, .16, -.30)
#define SHIFT vec2(-.03, .03)
float link(vec3 p, float l, float R, float r) { p.y -= clamp(p.y, -l, l); return torz(p, R, r); }
Hit map(vec3 p) {
	Hit h = none(); p.y += .12; float t, u; float d = bez(p, vec3(-.02, .42, 0), vec3(.03, .05, 0), vec3(-.36, -.14, 0), .075, .095, t);
	d = min(d, bez(p, vec3(-.36, -.14, 0), vec3(-.80, -.42, 0), vec3(-.33, -.80, 0), .095, .105, u)); d = min(d, bez(p, vec3(-.33, -.80, 0), vec3(.28, -1.05, 0), vec3(.58, -.42, 0), .105, .070, u)); d = min(d, cap(p, vec3(.58, -.42, 0), vec3(.66, .02, 0), .070, .004)); d = smin(d, cap(p, vec3(.57, -.36, 0), vec3(.27, -.28, 0), .060, .004), .05);   // the barb
	add(h, d, STEEL, p); add(h, tor(p - vec3(-.02, .36, 0), .085, .045), GOLD, p); add(h, tor(p - vec3(-.03, .22, 0), .085, .035), GOLD, p);
	vec3 q = p - vec3(-.02, .56, 0); add(h, torz(q, .14, .055), IRON, p); q.y -= .25; add(h, link(q.zyx, .09, .115, .047), IRON, p); q.y -= .32; q.x -= .05; add(h, link(q, .09, .115, .047), IRON, p); q.y -= .30; add(h, link(q.zyx, .09, .115, .047), IRON, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float k = sst(.25, .62, p.x + .25 * (fbm(p * 7.) - .5)); a.c = mix(a.c, vec3(.42, .008, .012), k * .92); a.metal *= 1. - .8 * k; a.rough = mix(a.rough, .12, k); } }
