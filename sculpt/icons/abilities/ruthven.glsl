// Ruthven's rapier, from the model: the blade up along y from (0,0), a swept hilt below it. And a heart.
float hoop(vec3 p, vec3 a, vec3 b, vec3 c, float r) { float t; return bez(p, a, b, c, r, r, t); }
void rapier(inout Hit h, vec3 p, float long_) {
	float w = .085 * (1. - .62 * p.y / long_), up = long_ - .22; w = p.y > up ? w * max(1. - (p.y - up) / .22, .02) : w;
	float b = edge(p.x, p.z, w, .040) + .012 * exp(-pow(p.x * 46., 2.)) * step(p.y, long_ * .62); add(h, max(b, max(-p.y, p.y - long_)) * .7, STEEL, p);
	add(h, cap(p, vec3(0, -.10, 0), vec3(0, -.50, 0), .060, .050) + .010 * sin(p.y * 90. + 2. * atan(p.x, p.z)), CLOTH, p); add(h, ell(p - vec3(0, -.60, 0), vec3(.095, .105, .095)), GOLD, p);
	float d = hoop(p, vec3(-.46, .12, 0), vec3(-.10, -.10, 0), vec3(.05, -.04, 0), .034); d = smin(d, hoop(p, vec3(-.05, -.04, 0), vec3(.20, -.06, 0), vec3(.42, -.20, 0), .034), .02); d = min(d, length(p - vec3(-.47, .125, 0)) - .060); d = min(d, length(p - vec3(.43, -.21, 0)) - .058);
	d = min(d, hoop(p, vec3(.10, -.06, .02), vec3(.46, -.34, .03), vec3(.03, -.58, .0), .030)); d = min(d, hoop(p, vec3(-.14, -.05, .02), vec3(.0, .10, .34), vec3(.16, -.06, .02), .028)); d = min(d, hoop(p, vec3(-.10, .02, .0), vec3(.0, .28, .26), vec3(.12, .02, .0), .026)); d = min(d, hoop(p, vec3(-.14, -.05, -.02), vec3(.0, .10, -.34), vec3(.16, -.06, -.02), .028));
	add(h, d * .85, GOLD, p); add(h, box(p - vec3(0, -.03, 0), vec3(.085, .055, .060), .02), GOLD, p);
}
float heart(vec3 p, float s, float th) { p /= s; float d = heart2(p.xy + vec2(0, .58)); float z = th * sqrt(clamp(-d * 2.6 + .05, 0., 1.)); return max(smax(d, abs(p.z) - z, .10), -1.) * s * .55; }
