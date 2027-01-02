#define VIEW vec3(-.55, .78, .30)
#define ZOOM 1.08
#define SHIFT vec2(.03, -.02)
Hit map(vec3 p) {
	Hit h = none(); add(h, box(p - vec3(0, 0, -.05), vec3(.115, .11, .98), .03), WOOD, p.xzy); add(h, box(p - vec3(0, .12, -.05), vec3(.05, .03, .96), .01), IRON, p.xzy);
	vec3 q = vec3(abs(p.x), p.yz); float t; float limb = bez(q, vec3(.0, .02, .62), vec3(.62, .02, .66), vec3(.94, .02, .18), .125, .060, t); add(h, limb, WOOD, q.yxz); add(h, tor(vec3(q.y, q.x - .30, q.z - .60), .11, .034), GOLD, p); add(h, tor(vec3(q.y, q.x - .60, q.z - .51), .095, .030), GOLD, p); add(h, length(q - vec3(.95, .02, .16)) - .085, GOLD, p);
	add(h, cap(q, vec3(.94, .05, .16), vec3(0, .15, -.42), .020, .020), ROPE, q); add(h, box(p - vec3(0, 0, .62), vec3(.18, .17, .12), .03), IRON, p);
	vec3 b = p - vec3(0, .22, 0); add(h, cyl(b.xzy - vec3(0, .18, 0), .055, .62, .01), WOOD, b.xzy); vec3 a = b - vec3(0, 0, .98); float w = .17 * sst(.34, -.16, a.z) + .003; add(h, max(max(abs(a.x) + abs(a.y) - w, a.z - .33), -a.z - .15) * .6, STEEL, a.xzy);   // the bolt
	vec3 f = fanz(b - vec3(0, 0, -.32), 3.); add(h, max(box(f - vec3(0, .09, 0), vec3(.016, .10, .16), .01), -(f.z + .25 - f.y)) * .8, CLOTH, f);
	for (int i = 0; i < 2; i++) { vec3 w2 = p - vec3(0, -.02, -.78); w2.x = abs(w2.x) - .22; add(h, cyl(w2.yxz, .15, .035, .02), IRON, w2); vec3 s = fanz(w2.zyx, 4.); add(h, cap(s, vec3(0), vec3(0, .25, 0), .028, .034), WOOD, s); }   // the winch
	return h;
}
