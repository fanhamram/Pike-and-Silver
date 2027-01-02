// The head of his halberd, the socket at (0,0), its point up along y and its axe to the right. From the model: a long square spike, a gilt collar with a red tassel, an axe with a hollow edge and a beak behind.
void halberd(inout Hit h, vec3 p) {
	float s = .060 * (1. - sst(.62, 1.10, p.y)) + .004; add(h, max(box2(rot(.785) * p.xz, vec2(s), .004), max(.10 - p.y, p.y - 1.10)) * .8, STEEL, p);
	float ax = max(length(p.xy - vec2(.10, .05)) - .56, -(length(p.xy - vec2(.62, .78)) - .50)); ax = max(ax, -(length(p.xy - vec2(.62, -.68)) - .50)); ax = max(ax, -p.x); ax = max(ax, length(p.xy - vec2(-.20, .05)) - .82); float th = .060 * (1. - sst(.30, .60, length(p.xy - vec2(-.02, .05)))) + .004; add(h, ext(ax, p.z, max(th, .006), .004) * .7, STEEL, p);
	vec2 b = p.xy - vec2(0, .10); float bk = tri2(b, vec2(.02, .16), vec2(.02, -.12), vec2(-.52, -.20)) - .005; bk = max(bk, -(length(b - vec2(-.34, -.44)) - .30)); add(h, ext(bk, p.z, .040, .03) * .7, STEEL, p);
	add(h, box(p - vec3(0, .06, 0), vec3(.085, .24, .075), .03), STEEL, p); add(h, ell(p - vec3(0, .33, 0), vec3(.110, .060, .110)), GOLD, p); add(h, ell(p - vec3(0, -.20, 0), vec3(.120, .065, .120)), GOLD, p); add(h, torz(vec3(p.x - .14, p.y - .06, abs(p.z) - .05), .075, .020), GOLD, p);
	vec3 t = fan(p, 11.); float tt; add(h, cap(t, vec3(0, -.25, .06), vec3(0, -.56, .125 + .015 * sin(p.y * 30.)), .040, .034) * .8, CLOTH, t); add(h, cap(p, vec3(0, -.2, 0), vec3(0, -2.6, 0), .060, .060), WOOD, p);
}
